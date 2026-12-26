"""Install V0.3.0 R1 or switch back to retained V0.2.9 in Nivea01Test."""
from codecs import BOM_UTF8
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

ROOT = Path(__file__).resolve().parents[1]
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


OLD = "NiveaFollower_SE_0.2.9_Talks_NFF_EN_ZH_TEST"
NEW = "NiveaFollower_SE_0.3.0_R1_Lite_NFF_EN_ZH_TEST"
VERSIONS = (NEW, OLD)
FULL_SHA = "8d63675551601c3babf9b8f318048ca4c305a548bdb5d48d9e4751c7e22fcfdd"
ARCHIVE = ROOT / "dist" / (NEW + "_Full.zip")
BACKUPS = ROOT / "deployment"
LABS = ("NiveaD1Lab.esp", "NiveaTalksLab.esp", "NiveaQuestLab.esp")


def sha(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def checksums(idx):
    entries = idx.read_text(encoding="utf-8-sig").splitlines()
    result = {path: digest for digest, path in (s.split("  ", 1) for s in entries)}
    check(len(result) == len(entries) == len(set(k.casefold() for k in result)), "Duplicate paths")
    check(all(k and not Path(k).anchor and ".." not in Path(k).parts and ":" not in k for k in result),
          "Unsafe archive path")
    check(all(len(d) == 64 and all(c in "0123456789abcdef" for c in d) for d in result.values()),
          "Invalid SHA256 in " + idx.name)
    return result


def manifests():
    paths = {OLD: ROOT / "baseline" / "files.sha256", NEW: ROOT / "files.sha256"}
    check(sha(paths[OLD]) == "d1fae846f102a2cdaca9808f77035d78c400a47192f9b04c4df36b4d63d017fb" and
          sha(paths[NEW]) == "8759cd68d55c27649561ea333b5f0f852d9100a591ed8fb3d9631c88758b268c", "Changed manifest")
    files = {name: checksums(idx) for name, idx in paths.items()}
    check(len(files[OLD]) == 1200 and len(files[NEW]) == 1327, "Manifest counts")
    return files


def validate_tree(folder, expected):
    check(folder.is_dir() and folder.resolve() == folder, "Unexpected folder: " + folder.name)
    actual = {p.relative_to(folder).as_posix(): sha(p) for p in folder.rglob("*")
              if p.is_file() and p != folder / "meta.ini"}
    check(actual == expected, "Folder differs from manifest: " + folder.name)


def change(raw, target):
    check(target in VERSIONS, "Unknown target")
    bom = BOM_UTF8 if raw.startswith(BOM_UTF8) else b""
    rows = raw.decode("utf-8-sig").splitlines(keepends=True)
    existing = {}
    for i, row in enumerate(rows):
        key = row[1:].rstrip("\r\n")
        if key.casefold().startswith("niveafollower_se_"):
            if key not in VERSIONS and row.startswith("-"):
                continue
            check(key in VERSIONS and key not in existing and row[0] in "+-", "Ambiguous row " + key)
            existing[key] = i
    check(OLD in existing, "Missing retained V0.2.9 entry")
    active = [name for name, i in existing.items() if rows[i].startswith("+")]
    check(len(active) == 1, "Unexpected active versions: " + str(active))
    for name, i in existing.items():
        rows[i] = ("+" if name == target else "-") + rows[i][1:]
    if target == NEW and NEW not in existing:
        i = existing[OLD]
        ending = rows[i][len(OLD) + 1:] or "\r\n"
        rows.insert(i, "+" + NEW + ending)
    return bom + "".join(rows).encode("utf-8")


def protected(root, listing, installing=False):
    paths = [p for p in (root / "profiles").glob("*/*") if p.name.lower() in {"archives.txt","modlist.txt","plugins.txt","loadorder.txt","lockedorder.txt","skyrim.ini","skyrimprefs.ini"} and p.is_file() and p != listing]
    for folder in (root / "mods").glob("NiveaFollower_SE_*"):
        if not installing or folder.name != NEW:
            paths.extend(p for p in folder.rglob("*") if p.is_file())
    return {p.relative_to(root).as_posix(): sha(p) for p in paths}


def preflight(root, raw, name, files):
    directory = root / "profiles" / PROFILE
    for filename, prefix in [("plugins.txt", "*"), ("loadorder.txt", "")]:
        rows = (directory / filename).read_text(encoding="utf-8-sig").lower().splitlines()
        check(not any("*" + lab.lower() in rows for lab in LABS), "Disable QA before switching")
        keys = [prefix + k for k in ("nwsfollowerframework.esp", "niveafollower.esp")]
        check(all(rows.count(k) == 1 for k in keys) and rows.index(keys[0]) < rows.index(keys[1]), filename)
    active = [s[1:] for s in raw.decode("utf-8-sig").splitlines() if s.startswith("+")]
    roots = [root / "overwrite", *(root / "mods" / k for k in active), root / "StockGame/Data"]
    before = roots[:active.index(name)+1]
    check(not any((p/lab).is_file() for p in roots for lab in LABS), "Disable QA before switching")
    for k in files:
        check(not any((p/k).exists() for p in before), "Higher-priority file " + k)
    if name in VERSIONS:
        for k in ("Scripts/PO3_Events_Form.pex", "Scripts/PO3_SKSEFunctions.pex", "SKSE/Plugins/po3_PapyrusExtender.dll"):
            check(any((p/k).is_file() for p in roots), "Missing dependency " + k)
    check((root/"StockGame/Data/HearthFires.esm").is_file(), "Missing HearthFires")
    check(any((p/"nwsFollowerFramework.esp").is_file() for p in roots), "Missing NFF")


def run(root, target=NEW, apply=False):
    closed()
    mods = root / "mods"
    path = root / "profiles" / PROFILE / "modlist.txt"
    check(mods.resolve() == mods and path.resolve() == path, "Unexpected path redirection")
    files = manifests()
    validate_tree(mods / OLD, files[OLD])
    raw = path.read_bytes()
    updated = change(raw, target)
    expected = files[target]
    preflight(root, updated, target, expected)
    new = files[NEW]
    present = (mods / NEW).exists()
    install = not present and target == NEW
    if install:
        check(sha(ARCHIVE) == FULL_SHA, "Unexpected V0.3.0 R1 archive")
        with ZipFile(ARCHIVE) as z:
            check(sorted(z.namelist()) == sorted(new), "Unexpected ZIP entries")
            for key in new:
                with z.open(key) as f:
                    check(file_digest(f, "sha256").hexdigest() == new[key], key)
    elif present:
        if target == NEW:
            validate_tree(mods / NEW, new)
    else:
        check(not any(s[1:] == NEW for s in raw.decode("utf-8-sig").splitlines()), "Missing 0.3.0 R1 folder")
    print("Apply" if apply else "Preview", PROFILE, "->", target)
    if not apply or (not install and raw == updated):
        return
    keep = protected(root, path, install)
    folder = BACKUPS / (PROFILE + "-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    folder.mkdir(parents=True)
    print("Backup:", folder)
    for k in ("loadorder.txt", "plugins.txt"):
        (folder / k).write_bytes((path.parent / k).read_bytes())
    (folder / "modlist.before.txt").write_bytes(raw)
    (folder / "modlist.after.txt").write_bytes(updated)
    (folder / "preserved.json").write_text(json.dumps(keep, indent=2), encoding="utf-8")
    if install:
        stage = folder / ("staging-" + uuid4().hex)
        check(stage.resolve().is_relative_to(BACKUPS.resolve()) and (mods / NEW).resolve().parent == mods, "Unsafe destination")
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
        check(protected(root, path, install) == keep, "A retained version or profile file changed")
        receipt = dict(active=target, rollback=target != NEW, files=len(expected), preserved=len(keep),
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
    parser.add_argument("--rollback", dest="target", action="store_const", const=OLD, help="Enable retained V0.2.9")
    parser.set_defaults(target=NEW)
    parser.add_argument("--apply", action="store_true", help="Default is a read-only preview")
    args = parser.parse_args()
    run(args.mo2.resolve(), args.target, args.apply)
