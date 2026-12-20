"""Install D1 in Nivea01Test or switch back to the retained 0.2.5 folder."""
from pathlib import Path
import argparse
from datetime import datetime
from hashlib import file_digest
import json
import os
import subprocess
import tempfile
from uuid import uuid4
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
PREV = ROOT.parent / "Nivea_Follower_V0_2_5"
PROFILE = "Nivea01Test"


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def closed():
    check(os.name == "nt", "Windows only")
    running = subprocess.check_output(["tasklist.exe", "/FO", "CSV", "/NH"]).lower()
    for name in (b"modorganizer", b"skyrimse", b"skyrimselauncher", b"skse64_loader",
                 b"sseedit", b"sseedit64", b"loot", b"usvfs_proxy_x64", b"creationkit"):
        check(b'"' + name + b'.exe"' not in running, "Close " + name.decode() + " before switching")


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


OLD = "NiveaFollower_SE_0.2.5_D1_NFF_EN_ZH_TEST"
NEW = "NiveaFollower_SE_0.2.6_D1_NFF_EN_ZH_TEST"
ARCHIVE = ROOT / "dist" / (NEW + "_Full.zip")
BACKUPS = ROOT / "deployment"


def sha(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def manifest(root):
    idx = root / "files.sha256"
    if root == PREV and not idx.exists():
        idx = ROOT / "inputs/v025.sha256"
    entries = idx.read_text(encoding="utf-8-sig").splitlines()
    result = {path: digest for digest, path in (s.split("  ", 1) for s in entries)}
    check(len(result) == len(entries) == len(set(k.casefold() for k in result)), "Duplicate paths")
    check(all(not Path(k).anchor and ".." not in Path(k).parts and ":" not in k for k in result),
          "Unsafe archive path")
    return result


def validate_tree(folder, expected):
    check(folder.is_dir() and folder.resolve() == folder, "Unexpected folder: " + folder.name)
    actual = {p.relative_to(folder).as_posix(): sha(p) for p in folder.rglob("*")
              if p.is_file() and p != folder / "meta.ini"}
    check(actual == expected, "Folder differs from manifest: " + folder.name)


def change(raw, rollback):
    rows = raw.decode("utf-8").splitlines(keepends=True)
    current, target = (NEW, OLD) if rollback else (OLD, NEW)
    active = [s[1:].rstrip("\r\n") for s in rows if s.lower().startswith("+niveafollower_se_")]
    check(active == [current], "Unexpected active versions: " + str(active))
    existing = {}
    for i, row in enumerate(rows):
        key = row[1:].rstrip("\r\n")
        if key.casefold() in (NEW.casefold(), OLD.casefold()):
            check(key in (NEW, OLD) and key not in existing and row[0] in "+-", "Ambiguous row " + key)
            existing[key] = i
    i = existing[current]
    rows[i] = "-" + rows[i][1:]
    if target in existing:
        j = existing[target]
        rows[j] = "+" + rows[j][1:]
    else:
        check(not rollback, "Missing rollback entry")
        rows.insert(i, rows[i].replace("-" + OLD, "+" + NEW, 1))
    return "".join(rows).encode("utf-8")


def protected(root, listing):
    paths = [p for p in (root / "profiles").glob("*/*") if p.is_file() and p != listing]
    for folder in (root / "mods").glob("NiveaFollower_SE_*"):
        if folder.name != NEW:
            paths.extend(p for p in folder.rglob("*") if p.is_file())
    return {p.relative_to(root).as_posix(): sha(p) for p in paths}


def preflight(root, raw, name, files):
    directory = root / "profiles" / PROFILE
    for filename, prefix in [("plugins.txt", "*"), ("loadorder.txt", "")]:
        rows = (directory / filename).read_text(encoding="utf-8-sig").lower().splitlines()
        check("*nivead1lab.esp" not in rows, "Disable QA before switching")
        keys = [prefix + k for k in ("nwsfollowerframework.esp", "niveafollower.esp")]
        check(all(rows.count(k) == 1 for k in keys) and rows.index(keys[0]) < rows.index(keys[1]), filename)
    active = [s[1:] for s in raw.decode("utf-8-sig").splitlines() if s.startswith("+")]
    roots = [root / "overwrite", *(root / "mods" / k for k in active), root / "StockGame/Data"]
    before = roots[:active.index(name)+1]
    check(not any((p/"NiveaD1Lab.esp").is_file() for p in roots), "Disable QA before switching")
    for k in files:
        check(not any((p/k).exists() for p in before), "Higher-priority file " + k)
    if name == NEW:
        for k in ("Scripts/PO3_Events_Form.pex", "Scripts/PO3_SKSEFunctions.pex", "SKSE/Plugins/po3_PapyrusExtender.dll"):
            check(any((p/k).is_file() for p in roots), "Missing dependency " + k)
    check(any((p/"nwsFollowerFramework.esp").is_file() for p in roots), "Missing NFF")


def run(root, rollback, apply):
    closed()
    mods = root / "mods"
    path = root / "profiles" / PROFILE / "modlist.txt"
    check(mods.resolve() == mods and path.resolve() == path, "Unexpected path redirection")
    old, new = manifest(PREV), manifest(ROOT)
    check((len(old), len(new)) == (137, 417), "Manifest counts")
    validate_tree(mods / OLD, old)
    raw = path.read_bytes()
    updated = change(raw, rollback)
    target = OLD if rollback else NEW
    expected = old if rollback else new
    preflight(root, updated, target, expected)
    if rollback:
        validate_tree(mods / NEW, new)
    else:
        if (mods / NEW).exists():
            validate_tree(mods / NEW, new)
        else:
            check(sha(ARCHIVE) == "80780140cfcc61ee105d79497b1b9a6aa7ff19ac91a50cacb74637234aaa9d09", "Unexpected D1 archive")
            with ZipFile(ARCHIVE) as z:
                check(sorted(z.namelist()) == sorted(new), "Unexpected ZIP entries")
                for key in new:
                    with z.open(key) as f:
                        check(file_digest(f, "sha256").hexdigest() == new[key], key)
    print("Apply" if apply else "Preview", PROFILE, "->", target)
    if not apply:
        return
    keep = protected(root, path)
    folder = BACKUPS / (PROFILE + "-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    folder.mkdir(parents=True)
    print("Backup:", folder)
    (folder / "modlist.before.txt").write_bytes(raw)
    (folder / "modlist.after.txt").write_bytes(updated)
    (folder / "preserved.json").write_text(json.dumps(keep, indent=2), encoding="utf-8")
    if not (mods / target).exists():
        check(not rollback, "Missing 0.2.5")
        stage = mods / (".nivea-stage-" + uuid4().hex)
        stage.mkdir()
        with ZipFile(ARCHIVE) as z:
            check(sorted(z.namelist()) == sorted(new), "Unexpected ZIP entries")
            z.extractall(stage)
        validate_tree(stage, new)
        closed()
        stage.rename(mods / NEW)
    validate_tree(mods / target, expected)
    atomic_change(path, raw, updated)
    try:
        check(path.read_bytes() == updated, "Unexpected profile readback")
        preflight(root, path.read_bytes(), target, expected)
        validate_tree(mods / target, expected)
        check(protected(root, path) == keep, "An older version or profile file changed")
        receipt = dict(active=target, rollback=rollback, files=len(expected), preserved=len(keep),
                       before=sha(folder / "modlist.before.txt"), after=sha(path))
        (folder / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        print("PASS", receipt)
    except BaseException:
        if path.read_bytes() == updated:
            atomic_change(path, updated, raw)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mo2", required=True, type=Path)
    parser.add_argument("--rollback", action="store_true")
    parser.add_argument("--apply", action="store_true", help="Default is a read-only preview")
    args = parser.parse_args()
    run(args.mo2.resolve(), args.rollback, args.apply)
