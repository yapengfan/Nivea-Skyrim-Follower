"""Preview, apply or roll back the verified three-layer to single-mod migration."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

from package import FULL, ROOT, verify
from qa.verify_install import (ART, BASE, HAIR, NEW, check, effective, merged_sources,
                               profile_state, sha, source_layer)

PROFILE = "Nivea01Test"
OLD = (HAIR, ART, BASE)
LEGACY = ("NiveaFollower_SE_0.2.0_EN_ZH_TEST", "NiveaFollower_SE_0.1_TEST")


def closed():
    check(os.name == "nt", "Windows only")
    running = subprocess.check_output(["tasklist.exe", "/FO", "CSV", "/NH"]).lower()
    for name in (b"modorganizer", b"skyrimse", b"skyrimselauncher", b"skse64_loader",
                 b"sseedit", b"sseedit64", b"loot", b"usvfs_proxy_x64"):
        check(b'"' + name + b'.exe"' not in running, f"Close {name.decode()} before switching")


def snapshot(root, listing):
    files = [p for p in (root / "profiles").glob("*/*") if p.is_file() and p != listing]
    for key in (*OLD, *LEGACY):
        folder = root / "mods" / key
        check(folder.is_dir(), f"Missing rollback folder: {key}")
        files.extend(p for p in folder.rglob("*") if p.is_file())
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(files)}


def replacement(raw, rollback):
    rows = raw.decode("utf-8").splitlines(keepends=True)
    index = {}
    for i, row in enumerate(rows):
        key = row[1:].rstrip("\r\n")
        if row[:1] in ("+", "-") and key in (*OLD, NEW, *LEGACY):
            check(key not in index, f"Duplicate row: {key}")
            index[key] = i
    for name in (*OLD, *LEGACY):
        expected = "-" if rollback or name in LEGACY else "+"
        check(name in index and rows[index[name]][0] == expected, f"Unexpected state: {name}")
    check(index[HAIR] < index[ART] < index[BASE], "Old layer priority changed")
    for name in OLD:
        i = index[name]
        rows[i] = ("+" if rollback else "-") + rows[i][1:]
    if NEW in index:
        i = index[NEW]
        check(rows[i][0] == ("+" if rollback else "-"), "Unexpected 0.2.3 state")
        rows[i] = ("-" if rollback else "+") + rows[i][1:]
    else:
        check(not rollback, "Not installed")
        i = index[HAIR]
        rows.insert(i, rows[i].replace("-" + HAIR, "+" + NEW, 1))
    return "".join(rows).encode("utf-8")


def atomic_change(path, expected, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        tmp.write(data)
    try:
        closed()
        check(path.read_bytes() == expected, "Mod list changed during operation")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def run(root, rollback, apply):
    closed()
    mods = root / "mods"
    target = mods / NEW
    listing = root / "profiles" / PROFILE / "modlist.txt"
    check(listing.resolve() == listing and mods.resolve() == mods, "Unexpected profile or mod redirection")
    phase, result = ("after", "before") if rollback else ("before", "after")
    old = listing.read_bytes()
    new = replacement(old, rollback)
    files, owners = merged_sources(mods)
    protected = snapshot(root, listing)
    effective(profile_state(root, PROFILE, phase), files, owners, phase)
    if target.exists() or rollback:
        check(source_layer(mods, NEW) == files, "Refusing to use a different installation")
    else:
        verify(FULL)
    print(("Apply" if apply else "Preview"), PROFILE, "->", "HairFit + V54 + 0.2.2" if rollback else NEW)
    print("Preserving", len(protected), "existing mod and profile files")
    if not apply:
        return
    folder = ROOT / "deployment" / (PROFILE + "-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    folder.mkdir(parents=True)
    (folder / "modlist.before.txt").write_bytes(old)
    (folder / "modlist.after.txt").write_bytes(new)
    (folder / "preserved.json").write_text(json.dumps(protected, indent=2), encoding="utf-8")
    print("Backup:", folder)
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=mods, prefix=".nivea-stage-") as temp:
            stage = Path(temp) / NEW
            with ZipFile(FULL) as archive:
                check(sorted(archive.namelist()) == sorted(files), "Unexpected archive entries")
                archive.extractall(stage)
            check(source_layer(Path(temp), NEW) == files, "Extraction mismatch")
            closed()
            stage.rename(target)  # On Windows, fails if the destination already exists.
    check(source_layer(mods, NEW) == files, "Installed files differ")
    atomic_change(listing, old, new)
    try:
        check(listing.read_bytes() == new, "Mod list readback failed")
        effective(profile_state(root, PROFILE, result), files, owners, result)
        check(snapshot(root, listing) == protected, "Protected files changed")
    except BaseException:
        if listing.read_bytes() == new:
            atomic_change(listing, new, old)
        raise
    receipt = dict(profile=PROFILE, rollback=rollback, preserved=len(protected),
                   before=sha(folder / "modlist.before.txt"), after=sha(listing),
                   files=len(files), verified=True)
    (folder / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps(receipt))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mo2", type=Path, required=True, help="MO2 root with mods and profiles")
    parser.add_argument("--rollback", action="store_true")
    parser.add_argument("--apply", action="store_true", help="Without this flag the check is read-only")
    args = parser.parse_args()
    run(args.mo2.resolve(), args.rollback, args.apply)
