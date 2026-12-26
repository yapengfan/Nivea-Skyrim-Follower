"""Build or activate the SE R1 Art68 edition. No edits to the two input packages."""
import argparse
import json
import sys
from codecs import BOM_UTF8
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
R1 = HERE.with_name("Nivea_Follower_V0_3_0_R1")
sys.path.insert(0, str(R1 / "deployment"))
import switch as legacy

check, sha = legacy.check, legacy.sha
ORIGINAL = "NiveaFollower_SE_0.3.0_R1_Lite_NFF_EN_ZH_TEST"
MERGED = "NiveaFollower_SE_0.3.0_R1_Lite_Art68_NFF_EN_ZH_TEST"
FULL = MERGED + "_Full.zip"
PATCH = "NiveaFollower_SE_0.3.0_R1_Art68_Patch.zip"
ORIGINAL_ZIP = R1 / "dist" / (ORIGINAL + "_Full.zip")
PROFILE = "Nivea01Test"
DIST = HERE / "dist"
REPORT = HERE / "reports"
OLD_SHA = "8d63675551601c3babf9b8f318048ca4c305a548bdb5d48d9e4751c7e22fcfdd"
PATCH_SHA = "20bcf1d9b5707d2d9fae59bc8e03479f3f32bd699d3a37388ce2c2b8c8a918cc"
OLD_MANIFEST = "8759cd68d55c27649561ea333b5f0f852d9100a591ed8fb3d9631c88758b268c"
PATCH_MANIFEST = "c4b0c2f0df8b6930a6c71542cff40c9d7ce5667e30fe171a440d8ae912120c5c"
REPLACED = ["meshes/Nivea01/Nivea.nif", "textures/Nivea01/pumps.dds", "textures/Nivea01/silk.dds"]


def inputs():
    check(sha(R1 / "files.sha256") == OLD_MANIFEST, "R1 manifest")
    check(sha(REPORT / "files.sha256") == PATCH_MANIFEST, "Patch manifest")
    a = legacy.checksums(R1 / "files.sha256")
    b = legacy.checksums(REPORT / "files.sha256")
    check((len(a), len(b)) == (1327, 15) and sorted(a.keys() & b.keys()) == REPLACED, "Asset scope")
    check(all(p == REPLACED[0] or (p.startswith("textures/Nivea01/") and p.endswith(".dds")) for p in b), "Non-art delta")
    c = a | b
    check(len(set(k.casefold() for k in c)) == 1339, "Case collision")
    check(all(c[k] == v for k,v in a.items() if k not in REPLACED), "Unrelated edits")
    return a, b, c


def verify_zip(path, files):
    with ZipFile(path) as z:
        check(sorted(z.namelist()) == sorted(files), "ZIP inventory " + path.name)
        for k, digest in files.items():
            check(sha256(z.read(k)).hexdigest() == digest, "Bad ZIP member " + k)


def build():
    a, b, c = inputs()
    check(sha(ORIGINAL_ZIP) == OLD_SHA and sha(DIST / PATCH) == PATCH_SHA, "Unrecognized input archive")
    verify_zip(ORIGINAL_ZIP, a)
    verify_zip(DIST / PATCH, b)
    with NamedTemporaryFile(dir=DIST, suffix=".zip.tmp", delete=False) as f:
        tmp = Path(f.name)
    try:
        with ZipFile(ORIGINAL_ZIP) as src, ZipFile(DIST / PATCH) as art, ZipFile(tmp, "w") as z:
            for k in sorted(c):
                info = ZipInfo(k)
                info.create_system = 0
                info.external_attr = 32
                z.writestr(info, (art if k in b else src).read(k), compress_type=ZIP_DEFLATED, compresslevel=6)
        verify_zip(tmp, c)
        final = DIST / FULL
        if final.exists():
            check(sha(tmp) == sha(final), "Existing build differs, retain both before rebuilding")
        else:
            tmp.rename(final)
    finally:
        tmp.unlink(missing_ok=True)
    def write(p, body):
        p.write_text(body, encoding="utf-8", newline="\n")
    write(REPORT / "full.sha256", "".join(f"{c[k]}  {k}\n" for k in sorted(c)))
    write(DIST / "Art68_SHA256SUMS.txt", "".join(f"{sha(DIST / n)}  {n}\n" for n in [FULL, PATCH]))
    summary = dict(base=OLD_SHA, patch=PATCH_SHA, full=sha(final), files=len(c),
                   types=dict(sorted(Counter(Path(k).suffix.lower() for k in c).items())),
                   replaced=REPLACED, added=sorted(b.keys()-a.keys()),
                   unchanged=sum(a[k] == c[k] for k in a), unchanged_plugin=c["NiveaFollower.esp"])
    write(REPORT / "integrated.json", json.dumps(summary, indent=2) + "\n")
    print("Verified Full", summary["full"], summary["types"], flush=True)


def listing(raw, target):
    check(target in (ORIGINAL, MERGED), "Target version")
    rows = raw.decode("utf-8-sig").splitlines(keepends=True)
    pos = {}
    for i, line in enumerate(rows):
        key = line[1:].rstrip("\r\n")
        if key in (ORIGINAL, MERGED):
            check(key not in pos and line[0] in "+-", "Duplicate or invalid mod list entry")
            pos[key] = i
        elif line.startswith("+") and "niveafollower" in key.casefold():
            raise RuntimeError("Unexpected active Nivea layer: " + key)
    check(ORIGINAL in pos and sum(rows[i].startswith("+") for i in pos.values()) == 1, "Expected exactly one active release")
    for key, i in pos.items():
        rows[i] = ("+" if key == target else "-") + rows[i][1:]
    if target == MERGED and target not in pos:
        ref = rows[pos[ORIGINAL]]
        rows.insert(pos[ORIGINAL], "+" + MERGED + (ref[len(ORIGINAL)+1:] or "\r\n"))
    return (BOM_UTF8 if raw.startswith(BOM_UTF8) else b"") + "".join(rows).encode("utf-8")


def tree(folder, expected):
    check(folder.is_dir() and folder.resolve() == folder, "Check folder " + folder.name)
    files = {p.relative_to(folder).as_posix(): p for p in folder.rglob("*") if p.is_file() and p != folder / "meta.ini"}
    check(files.keys() == expected.keys(), "Unexpected files in " + folder.name)
    with ThreadPoolExecutor(max_workers=6) as pool:
        for k, digest in zip(files, pool.map(sha, files.values())):
            check(digest == expected[k], "Changed installed file " + k)


def switch(root, target, apply):
    a, _, c = inputs()
    mods = root / "mods"
    path = root / "profiles" / PROFILE / "modlist.txt"
    check(path.resolve() == path and mods.resolve() == mods, "Unexpected redirection")
    legacy.closed()
    raw = path.read_bytes()
    new = listing(raw, target)
    versions = {ORIGINAL: a, MERGED: c}
    folder = mods / MERGED
    tree(mods / ORIGINAL, a)
    if folder.exists():
        tree(folder, c)
    else:
        check(MERGED.encode() not in raw, "Missing installed directory")
    if target == MERGED:
        verify_zip(DIST / FULL, c)
    def validate(profile):
        for key, expected in versions.items():
            active = listing(profile, key)
            legacy.preflight(root, active, key, expected)
            check(listing(active, key) == active, "Non-idempotent switch")
    validate(new)
    install = target == MERGED and not folder.exists()
    print("Apply" if apply else "Preview", PROFILE, target, "install", install, "list change", raw != new, flush=True)
    if not apply or (not install and raw == new):
        return
    config = {f:sha(f) for f in (root / "profiles").glob("*/*") if f.is_file() and f != path and
              f.name.lower() in ("modlist.txt","plugins.txt","archives.txt","loadorder.txt","lockedorder.txt","skyrim.ini","skyrimprefs.ini")}
    backup = HERE / "deployment" / (PROFILE + "-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    backup.mkdir(parents=True)
    (backup / "modlist.before.txt").write_bytes(raw)
    (backup / "modlist.after.txt").write_bytes(new)
    for key in ("plugins.txt","loadorder.txt"):
        (backup/key).write_bytes((path.parent/key).read_bytes())
    if install:
        # Same-volume rename only. No files are written into the old installation.
        stage = backup / "staging"
        check(stage.resolve().parent == backup and folder.resolve().parent == mods and not folder.exists(), "Unexpected destination")
        stage.mkdir()
        with ZipFile(DIST / FULL) as z:
            check(sorted(z.namelist()) == sorted(c), "Archive changed")
            z.extractall(stage)
        tree(stage, c)
        legacy.closed()
        check(path.read_bytes() == raw and not folder.exists(), "MO2 changed")
        stage.rename(folder)
    tree(mods / target, versions[target])
    legacy.atomic_change(path, raw, new)
    try:
        live = path.read_bytes()
        check(live == new and listing(live,target) == live, "Profile readback")
        validate(live)
        tree(mods / ORIGINAL, a)
        if folder.exists():
            tree(folder, c)
        check(all(sha(f) == d for f,d in config.items()), "Other profile data changed")
        other = ORIGINAL if target == MERGED else MERGED
        check(listing(listing(live,other),target) == live, "Rollback simulation failed")
        receipt = dict(profile=PROFILE,active=target,disabled=other,files=len(versions[target]),
                       protected_config_files=len(config),plugin_order_unchanged=True,rollback_simulated=True,
                       before=sha256(raw).hexdigest(),after=sha(path),nif=versions[target][REPLACED[0]],
                       game_started=False)
        (backup / "receipt.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
        print("Verified",receipt,"backup",backup.name,flush=True)
    except BaseException:
        if path.read_bytes() == new:
            legacy.atomic_change(path,new,raw)
        raise


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build",action="store_true")
    p.add_argument("--mo2",type=Path)
    p.add_argument("--rollback",action="store_true")
    p.add_argument("--apply",action="store_true")
    args = p.parse_args()
    if not (args.build or args.mo2) or (args.rollback or args.apply) and not args.mo2:
        p.error("Use --build or --mo2 PATH [--rollback] [--apply]")
    if args.build:
        build()
    if args.mo2:
        switch(args.mo2.resolve(), ORIGINAL if args.rollback else MERGED,args.apply)
