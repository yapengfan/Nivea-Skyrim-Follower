"""Install 0.2.6 R1 in Nivea01Test or select the retained 0.2.6 or 0.2.5."""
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
ORIGINAL = "NiveaFollower_SE_0.2.6_D1_NFF_EN_ZH_TEST"
NEW = "NiveaFollower_SE_0.2.6_R1_D1_NFF_EN_ZH_TEST"
VERSIONS = (NEW, ORIGINAL, OLD)
CONTROLLER = "Scripts/NivD1Controller.pex"
ORIGINAL_CONTROLLER = "91a5a913b9bcd2a46faa64df8264e6b4bb3babc625a71badb3bb82b7dd21c3b5"
ARCHIVE = ROOT / "dist" / (NEW + "_Full.zip")
BACKUPS = ROOT / "deployment"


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


def manifest(root):
    idx = root / "files.sha256"
    if root == PREV and not idx.exists():
        idx = ROOT / "inputs/v025.sha256"
    return checksums(idx)


def manifests():
    old, new = manifest(PREV), manifest(ROOT)
    check((len(old), len(new)) == (137, 417), "Manifest counts")
    check(CONTROLLER in new and new[CONTROLLER] != ORIGINAL_CONTROLLER, "Expected R1 controller")
    return {NEW: new, ORIGINAL: {**new, CONTROLLER: ORIGINAL_CONTROLLER}, OLD: old}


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
            check(key in VERSIONS and key not in existing and row[0] in "+-", "Ambiguous row " + key)
            existing[key] = i
    check(ORIGINAL in existing and OLD in existing, "Missing 0.2.6 or 0.2.5 rollback entry")
    active = [name for name, i in existing.items() if rows[i].startswith("+")]
    check(len(active) == 1, "Unexpected active versions: " + str(active))
    for name, i in existing.items():
        rows[i] = ("+" if name == target else "-") + rows[i][1:]
    if target == NEW and NEW not in existing:
        i = existing[ORIGINAL]
        ending = rows[i][len(ORIGINAL) + 1:] or "\r\n"
        rows.insert(i, "+" + NEW + ending)
    return bom + "".join(rows).encode("utf-8")


def protected(root, listing, installing=False):
    paths = [p for p in (root / "profiles").glob("*/*") if p.is_file() and p != listing]
    for folder in (root / "mods").glob("NiveaFollower_SE_*"):
        if not installing or folder.name != NEW:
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
    if name in (NEW, ORIGINAL):
        for k in ("Scripts/PO3_Events_Form.pex", "Scripts/PO3_SKSEFunctions.pex", "SKSE/Plugins/po3_PapyrusExtender.dll"):
            check(any((p/k).is_file() for p in roots), "Missing dependency " + k)
    check(any((p/"nwsFollowerFramework.esp").is_file() for p in roots), "Missing NFF")


def run(root, target=NEW, apply=False):
    closed()
    mods = root / "mods"
    path = root / "profiles" / PROFILE / "modlist.txt"
    check(mods.resolve() == mods and path.resolve() == path, "Unexpected path redirection")
    files = manifests()
    for name in (OLD, ORIGINAL):
        validate_tree(mods / name, files[name])
    raw = path.read_bytes()
    updated = change(raw, target)
    expected = files[target]
    preflight(root, updated, target, expected)
    new = files[NEW]
    present = (mods / NEW).exists()
    install = not present and target == NEW
    if install:
        hashes = checksums(ROOT / "SHA256SUMS")
        check(sha(ARCHIVE) == hashes.get(ARCHIVE.name), "Unexpected R1 archive")
        with ZipFile(ARCHIVE) as z:
            check(sorted(z.namelist()) == sorted(new), "Unexpected ZIP entries")
            for key in new:
                with z.open(key) as f:
                    check(file_digest(f, "sha256").hexdigest() == new[key], key)
    elif present:
        validate_tree(mods / NEW, new)
    else:
        check(not any(s[1:] == NEW for s in raw.decode("utf-8-sig").splitlines()), "Missing R1 folder")
    print("Apply" if apply else "Preview", PROFILE, "->", target)
    if not apply or (not install and raw == updated):
        return
    keep = protected(root, path, install)
    folder = BACKUPS / (PROFILE + "-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    folder.mkdir(parents=True)
    print("Backup:", folder)
    (folder / "modlist.before.txt").write_bytes(raw)
    (folder / "modlist.after.txt").write_bytes(updated)
    (folder / "preserved.json").write_text(json.dumps(keep, indent=2), encoding="utf-8")
    if install:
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
    versions = parser.add_mutually_exclusive_group()
    versions.add_argument("--rollback", dest="target", action="store_const", const=OLD, help="Select 0.2.5")
    versions.add_argument("--original", dest="target", action="store_const", const=ORIGINAL, help="Select original 0.2.6")
    parser.set_defaults(target=NEW)
    parser.add_argument("--apply", action="store_true", help="Default is a read-only preview")
    args = parser.parse_args()
    run(args.mo2.resolve(), args.target, args.apply)
