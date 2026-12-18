"""Read-only M0 integrity checks. Writes reports only beside this script."""
import argparse
import hashlib
import json
import mmap
from pathlib import Path, PurePosixPath
import struct
import sys
from zipfile import ZipFile
import zlib

HERE = Path(__file__).resolve().parent
WORK = HERE.parent.parent
V17 = WORK / "Nivea_Follower_V0_1_7"
V16 = WORK / "Nivea_Follower_V0_1_6"
MOD = "NiveaFollower.esp"
NIF = "meshes/Nivea01/Nivea.nif"
MO2 = Path("D:/V6.1/iniRePather-Skyrim")
LIB = Path.home() / "Documents/Codex/2026-11-21/ca/work/follower01/lib/io_scene_nifly"
MANIFEST = HERE / "baseline.sha256"


def require(ok, context):
    if not ok:
        raise ValueError(context)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(name, content):
    (HERE / name).write_text(json.dumps(content, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def snapshot(initialize=False):
    files = sorted(f for root in (V17, WORK / "Rollback_0.1.5", WORK / "Rollback_0.1.6")
                   for f in root.rglob("*") if f.is_file())
    require(len(files) > 2 and V17.exists(), "baseline missing")
    data = "".join(f"{digest(f)}  {f.relative_to(WORK).as_posix()}\n" for f in files)
    if initialize:
        # A pre-existing manifest must never be overwritten, including on failure.
        with MANIFEST.open("x", encoding="utf-8", newline="\n") as out:
            out.write(data)
    require(data == MANIFEST.read_text(encoding="utf-8"), "baseline or rollback set changed")
    print("Protected files verified:", len(files))


def archive(path, check_dds=False):
    entries = {}
    seen = set()
    with ZipFile(path) as z:
        for item in z.infolist():
            if item.is_dir():
                continue
            name = item.filename
            parts = PurePosixPath(name)
            require("\\" not in name and not parts.is_absolute() and ":" not in name
                    and ".." not in parts.parts and name.lower() not in seen, name)
            seen.add(name.lower())
            data = z.read(item)  # zipfile verifies the CRC when reading to EOF.
            entry = dict(bytes=len(data), crc32=f"{item.CRC:08x}", sha256=hashlib.sha256(data).hexdigest())
            if name.lower().endswith(".dds") and check_dds:
                height, width = struct.unpack_from("<II", data, 12)
                mips = struct.unpack_from("<I", data, 28)[0]
                fmt, dim, _, count = struct.unpack_from("<4I", data, 128)
                require(data[:4] == b"DDS " and data[84:88] == b"DX10"
                        and (fmt, dim, count) == (98, 3, 1) and width == height > 0
                        and mips == width.bit_length(), name)
                expected = 148 + sum(16 * (((width >> i) + 3) // 4)**2 for i in range(mips))
                require(len(data) == expected, name)
                entry.update(width=width, height=height, mips=mips, format="BC7_UNORM")
            entries[name] = entry
    return dict(name=path.name, sha256=digest(path), members=entries)


def hashes(members):
    return {name: data["sha256"] for name, data in members.items()}


def selected_records(data, wanted=None, start=0, end=None):
    """Skip unrequested ESM bodies. Validate group and record boundaries."""
    pos = start
    if end is None:
        end = len(data)
    while pos < end:
        require(end - pos >= 24, ("truncated header", pos))
        sig, size, flags, fid = struct.unpack_from("<4sIII", data, pos)
        if sig == b"GRUP":
            require(24 <= size <= end - pos, ("group size", pos))
            yield from selected_records(data, wanted, pos + 24, pos + size)
            pos += size
            continue
        pos += 24
        require(pos + size <= end, ("record size", pos))
        if wanted is None or fid in wanted:
            body = data[pos:pos+size]
            if flags & 0x40000:
                uncompressed = struct.unpack_from("<I", body)[0]
                body = zlib.decompress(body[4:])
                require(len(body) == uncompressed, fid)
            yield fid, sig.decode("ascii"), body
        pos += size


def fields(data):
    offset = 0
    while offset < len(data):
        tag, size = struct.unpack_from("<4sH", data, offset)
        offset += 6
        if tag == b"XXXX":
            size, tag = struct.unpack_from("<I4s", data, offset)
            offset += 10
        require(offset + size <= len(data), (offset, tag))
        yield tag, data[offset:offset+size]
        offset += size


def inspect_links(esp, master, mutagen):
    require(mutagen["SHA256"].lower() == hashlib.sha256(esp).hexdigest(), "Mutagen source differs")
    needed = {int(k.split(":")[0], 16) for k in mutagen["Links"] if k.endswith(":Skyrim.esm")}
    needed.add(0x165A3)
    local = {int(k.split(":")[0], 16) for k in mutagen["Links"] if k.endswith(":" + MOD)}
    records = {}
    for fid, sig, body in selected_records(esp):
        subs = list(fields(body))
        edid = dict(subs).get(b"EDID", b"").rstrip(b"\0").decode()
        records[f"{fid:08X}"] = dict(type=sig, editor=edid)
        if sig == "CELL":
            records[f"{fid:08X}"]["nameUTF8"] = dict(subs)[b"FULL"].rstrip(b"\0").decode()
        if sig == "RACE":
            records[f"{fid:08X}"]["phwt"] = sum(t == b"PHWT" for t, _ in subs)
    require(all(f"{0x01000000 | k:08X}" in records for k in local), "unresolved local link")
    resolved = {}
    with master.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
        for fid, sig, body in selected_records(data, needed):
            edid = next((v for t, v in fields(body) if t == b"EDID"), b"")
            resolved[f"{fid:08X}"] = dict(type=sig, editor=edid.rstrip(b"\0").decode("utf8"))
    require(len(resolved) == len(needed), "unresolved Skyrim.esm link")
    return dict(masterSha256=digest(master), plugin=records, master=resolved,
                linkedLocal=len(local), linkedMaster=len(needed - {0x165A3}))


def inspect_nif(path, lib, members):
    sys.path.insert(0, str(lib))
    from pyn.pynifly import NifFile
    dll = lib / "NiflyDLL.dll"
    NifFile.Load(str(dll))
    nif = NifFile(str(path))
    require(nif.game == "SKYRIMSE", "NIF game")
    shapes = []
    all_textures = set()
    for shape in nif.shapes:
        textures = {k: v.replace("\\", "/") for k, v in shape.textures.items() if v}
        require("Diffuse" in textures and "Normal" in textures, shape.name)
        all_textures.update(textures.values())
        n = len(shape.verts)
        triangles = shape.tris
        require(n > 0 and len(triangles) and all(0 <= i < n for t in triangles for i in t), shape.name)
        row = dict(name=shape.name, vertices=n, triangles=len(triangles), textures=textures,
                   bones=shape.bone_names)
        if shape.name.endswith("_face"):
            row["positiveWeights"] = {k: sum(w > 0 for _, w in pts)
                                      for k, pts in shape.bone_weights.items()}
        shapes.append(row)
    dds = {n for n in members if n.endswith(".dds")}
    require(all_textures <= dds, ("missing DDS", sorted(all_textures - dds)))
    require(len(shapes) == 78 and sum(r["triangles"] for r in shapes) == 245040, "shape totals")
    return dict(library=str(dll), librarySha256=digest(dll), game=nif.game,
                vertices=sum(r["vertices"] for r in shapes), triangles=sum(r["triangles"] for r in shapes),
                textureCount=len(all_textures), unreferencedDDS=sorted(dds - all_textures),
                shapeCount=len(shapes), nodes=list(nif.nodes), shapes=shapes)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--initialize", action="store_true", help="one-time creation, refuses overwrite")
    parser.add_argument("--mo2", type=Path, default=MO2)
    parser.add_argument("--nif-lib", type=Path, default=LIB)
    parser.add_argument("--package", type=Path, help="check V0.2.0 ZIP with ESP at archive root")
    parser.add_argument("--assets-only", action="store_true", help="skip master/MO2/PyNifly readback")
    args = parser.parse_args()
    snapshot(args.initialize)
    full_path = V17 / "NiveaFollower_SE_0.1.7_Full.zip"
    full = archive(full_path, True)
    patch = archive(V17 / "NiveaFollower_SE_0.1.7_Patch.zip", True)
    prior = archive(V16 / "NiveaFollower_SE_0.1.6_Full.zip")
    fh = hashes(full["members"])
    ph = hashes(patch["members"])
    old = hashes(prior["members"])
    require(len(fh) == 13 and MOD in fh and NIF in fh, "unexpected Full layout")
    require(len(ph) == 3 and (old | ph) == fh, "0.1.6 + Patch differs from Full")
    rollback = {k: digest(WORK / "Rollback_0.1.6" / k) for k in ph}
    require((fh | rollback) == old, "rollback differs from 0.1.6")
    print("Full/Patch and reverse overlay checks passed (in memory)")
    if args.package:
        candidate = archive(args.package)
        actual = hashes(candidate["members"])
        require(MOD in actual and actual[MOD] != fh[MOD], "missing or unchanged plugin")
        assets = lambda d: {k: v for k, v in d.items() if k.lower().endswith((".nif", ".dds"))}
        require(assets(actual) == assets(fh), "NIF/DDS delta")
        print("Candidate:", candidate["name"], candidate["sha256"], "12/12 assets identical")
    if args.assets_only:
        return
    install = args.mo2 / "mods/NiveaFollower_SE_0.1_TEST"
    installed = {f.relative_to(install).as_posix(): digest(f)
                 for f in sorted(install.rglob("*")) if f.is_file() and f.name != "meta.ini"}
    require(installed == fh, "installed baseline differs from Full")
    with ZipFile(full_path) as z:
        esp = z.read(MOD)
    mutagen = json.loads((HERE / "mutagen.json").read_text(encoding="utf-8-sig"))
    links = inspect_links(esp, args.mo2 / "StockGame/Data/Skyrim.esm", mutagen)
    nif = inspect_nif(install / NIF, args.nif_lib, fh)
    save("archives.json", dict(full=full, patch=patch, priorFullSha256=prior["sha256"],
                               rollback=rollback, installedRoot=str(install), installed=installed))
    save("records.json", links)
    save("shapes.json", nif)
    print("Installed files:", len(installed), "Links:", links["linkedLocal"], links["linkedMaster"])
    print("NIF:", nif["shapeCount"], nif["vertices"], nif["triangles"], nif["textureCount"])


if __name__ == "__main__":
    main()
