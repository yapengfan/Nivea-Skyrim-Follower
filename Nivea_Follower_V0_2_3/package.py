"""Build the Nivea 0.2.3 single-mod package from the three pinned input archives."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
from hashlib import sha256
import os
import tempfile
from qa.verify_install import NEW, PINS, digest_tree, check, sha

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
FULL = DIST / (NEW + "_Full.zip")
BACKUP = DIST / "NiveaFollower_SE_pre-0.2.3_RollbackLayers.zip"
SOURCES = [
    ("2", "NiveaFollower_SE_0.2.2_NFF_EN_ZH_TEST.zip",
     "cca27b95a82ba18497fc84b7e34c3b09419ac4fa8d067a98420474457caee5b8"),
    ("1", "NiveaFollower_SE_0.2.1_V54_Model_Patch.zip",
     "4dd27d453479f33337a1193ba4bd9a582afac4389bb2a5bb4f2d7d09256f5da9"),
    ("1a", "NiveaFollower_SE_0.2.1a_HairFit.zip",
     "54b5a0b452c14ea699026eaf3a3d4c665add94e5c946c2a2eb9e132b0a0990c6"),
]


def read_layers(directory):
    assets, originals = {}, {}
    for version, name, pin in SOURCES:
        source = directory or ROOT.parent / ("Nivea_Follower_V0_2_" + version) / "dist"
        archive = source / name
        check(sha(archive) == pin, "Unexpected input: " + name)
        originals[name] = archive
        with ZipFile(archive) as z:
            for key in z.namelist():
                assets[key] = z.read(key)
    manifest = {k: sha256(v).hexdigest() for k, v in assets.items()}
    check(digest_tree(manifest) == PINS[NEW], "Files differ from the pre-merge MO2 stack")
    return assets, originals, manifest


def write_checked(target, members, compression):
    with tempfile.NamedTemporaryFile(dir=DIST, delete=False) as tmp:
        temp = Path(tmp.name)
    try:
        with ZipFile(temp, "w") as z:
            for key in sorted(members):
                item = members[key]
                raw = item.read_bytes() if isinstance(item, Path) else item
                info = ZipInfo(key, date_time=(2026, 12, 19, 0, 0, 0))
                info.create_system = 0
                info.external_attr = 0x20
                z.writestr(info, raw, compress_type=compression, compresslevel=6)
        with ZipFile(temp) as z:
            check(z.namelist() == sorted(members), "Unexpected ZIP directory")
            for key, item in members.items():
                raw = item.read_bytes() if isinstance(item, Path) else item
                check(z.read(key) == raw, "ZIP readback error: " + key)
        if target.exists():
            check(sha(target) == sha(temp), "Refusing to replace a different archive: " + target.name)
        else:
            os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    print(target.name, target.stat().st_size, sha(target))


def verify(archive, extract=False):
    manifest = {}
    for line in (ROOT / "files.sha256").read_text(encoding="ascii").splitlines():
        h, path = line.split("  ", 1)
        manifest[path] = h
    check(digest_tree(manifest) == PINS[NEW], "Manifest differs from the pinned file tree")
    with ZipFile(archive) as z:
        check(sorted(z.namelist()) == sorted(manifest), "Unexpected files or duplicate paths")
        for key, h in manifest.items():
            check(sha256(z.read(key)).hexdigest() == h, "Wrong contents: " + key)
        if extract:
            z.extractall(ROOT / "build/Data")
    print("Verified", len(manifest), "files in", archive.name, sha(archive))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--layers", type=Path, help="Folder with the three old ZIPs from RollbackLayers")
    parser.add_argument("--rollback-bundle", action="store_true", help="Also archive all three original ZIPs")
    parser.add_argument("--extract", action="store_true", help="Extract the verified files to build/Data")
    parser.add_argument("--verify", type=Path, metavar="ZIP", help="Check an existing full ZIP without rebuilding")
    args = parser.parse_args()
    if args.verify:
        verify(args.verify, args.extract)
        return
    assets, originals, manifest = read_layers(args.layers)
    DIST.mkdir(exist_ok=True)
    write_checked(FULL, assets, ZIP_DEFLATED)
    (ROOT / "files.sha256").write_text(
        "".join(f"{manifest[k]}  {k}\n" for k in sorted(manifest)), encoding="ascii", newline="\n")
    verify(FULL, args.extract)
    if args.rollback_bundle:
        write_checked(BACKUP, originals, ZIP_STORED)
        (ROOT / "SHA256SUMS").write_text(
            "".join(f"{sha(p)}  {p.name}\n" for p in (FULL, BACKUP)), encoding="ascii", newline="\n")


if __name__ == "__main__":
    main()
