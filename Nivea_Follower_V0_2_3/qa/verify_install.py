"""Read-only MO2 verification for the Nivea 0.2.3 consolidation.

python -B verify_install.py --mo2 ROOT --package ZIP --phase before --nif
Repeat with --phase after. An optional --report NAME.json stays in qa/.
No source extraction, MO2 writes, game execution or save inspection.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
import zipfile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
BASE = "NiveaFollower_SE_0.2.2_NFF_EN_ZH_TEST"
ART = "NiveaFollower_SE_0.2.1_V54_Model"
HAIR = "NiveaFollower_SE_0.2.1a_HairFit"
NEW = "NiveaFollower_SE_0.2.3_NFF_EN_ZH_TEST"
LABEL = {BASE: "0.2.2", ART: "V54_Model", HAIR: "HairFit", NEW: "0.2.3"}
PLUGIN = "NiveaFollower.esp"
NIF = "meshes/Nivea01/Nivea.nif"
SEQ = "SEQ/NiveaFollower.seq"
NFF = "nwsFollowerFramework.esp"
# Pins for the independently measured pre-merge file trees. The root-level
# MO2 metadata is excluded; directories and timestamps are deliberately ignored.
PINS = {
    BASE: "13a27d2a265721f00f1e909f0efc2e19e81a55e832d29ac153b0fda87e5a9b95",
    ART: "76a21f46ca28919b48dae99e9e2e11dc8e8cf8afc4a58e4e9ce0817d8b98468a",
    HAIR: "106435cb26d9bad35580e6924529bd3f8b66da4e4e66fbe5b23caea4f0dc9be9",
    NEW: "f95901058aa58ffcccec4eeb3ae559e1569293d03ecc18475222693f69c08958",
}
NFF_PINS = {
    NFF: "ce41d1cf8e8deeaf9584c6533a4522b3e860b299c97161c023f1951b007bb5a5",
    "Scripts/nwsFollowerControllerScript.pex": "56978adf0975177773ea1ce8e212d774bc3df154b8ffe970e2eac0bedd3011c5",
    "Scripts/DialogueFollowerScript.pex": "9ddbc43b888b0751e0fc218b059a938adaf8a36abeba8e4b64e9ca58e69dfca2",
    "Scripts/FollowerAliasScript.pex": "c8350fc9b5dc0102cec8889e1e2b53a045239a47178aa74fb828f92ed9a5e692",
}


class CheckFailed(Exception):
    pass


def check(test, reason):
    if not test:
        raise CheckFailed(reason)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def digest_tree(files):
    text = "".join(f"{files[k]}  {k}\n" for k in sorted(files))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def source_layer(root, layer):
    directory = root / layer
    check(directory.is_dir(), f"Missing layer {LABEL[layer]}")
    files = {p.relative_to(directory).as_posix(): sha(p)
             for p in directory.rglob("*") if p.is_file() and
             p.relative_to(directory).as_posix().casefold() != "meta.ini"}
    check(digest_tree(files) == PINS[layer], f"Layer changed: {LABEL[layer]}")
    return files


def merged_sources(mods):
    files, owners = {}, {}
    for layer in (BASE, ART, HAIR):
        for key, value in source_layer(mods, layer).items():
            files[key] = value
            owners[key] = layer
    check(digest_tree(files) == PINS[NEW], "Merged tree signature")
    check(Counter(owners.values()) == {BASE: 54, ART: 11, HAIR: 1}, "Layer contributions")
    return files, owners


def package_check(path, files, mods, owners):
    with zipfile.ZipFile(path) as z:
        all_entries = z.infolist()
        check(len({e.filename.casefold() for e in all_entries}) == len(all_entries),
              "Duplicate ZIP entry")
        for e in all_entries:
            name = e.filename
            check(not any(token in name for token in (":", "\\")) and
                  all(part not in ("", ".", "..") for part in name.rstrip("/").split("/"))
                  and (e.external_attr >> 16) & 0o170000 != 0o120000,
                  "Unsafe ZIP entry")
        entries = {e.filename: e for e in all_entries if not e.is_dir()}
        check(set(entries) == set(files), "ZIP paths differ from effective old layers")
        for key, entry in entries.items():
            check(entry.file_size == (mods / owners[key] / key).stat().st_size, f"ZIP size: {key}")
            # Reading to EOF checks ZIP CRC as well as the independent SHA-256.
            with z.open(entry) as stream:
                check(hashlib.file_digest(stream, "sha256").hexdigest() == files[key],
                      f"ZIP SHA-256: {key}")


def profile_state(root, profile, phase):
    directory = root / "profiles" / profile
    def lines(name):
        return (directory / name).read_text(encoding="utf-8-sig").splitlines()
    active = [s[1:] for s in lines("modlist.txt") if s.startswith("+")]
    for listing, prefix in (("plugins.txt", "*"), ("loadorder.txt", "")):
        values = [s.casefold() for s in lines(listing)]
        codes = [(prefix + name).casefold() for name in (NFF, PLUGIN)]
        check(all(values.count(c) == 1 for c in codes), f"{listing}: plugin missing or repeated")
        check(values.index(codes[0]) < values.index(codes[1]), f"{listing}: plugin order")
    current = [s for s in active if s.casefold().startswith("niveafollower_se_")]
    check(current == ([HAIR, ART, BASE] if phase == "before" else [NEW]),
          "Unexpected Nivea layer enablement or priority")
    # In MO2's persisted modlist.txt the highest priority loose-file entry comes first.
    return [root / "overwrite", *(root / "mods" / item for item in active), root / "StockGame/Data"]


def effective(layers, files, owners, phase):
    def provider(key):
        for layer in layers:
            if (layer / key).is_file():
                return layer
        raise CheckFailed(f"Missing loose file: {key}")

    nff = provider(NFF)
    check(nff in layers[1:-1], "NFF must come from an enabled mod")
    for key, digest in NFF_PINS.items():
        top = provider(key)
        check(top == nff and sha(top / key) == digest, f"NFF provider or hash: {key}")
    selected = {}
    for key in files:
        layer = provider(key)
        expected = NEW if phase == "after" else owners[key]
        check(layer == layers[0].parent / "mods" / expected, f"Unexpected provider: {key}")
        check(sha(layer / key) == files[key], f"Effective SHA-256: {key}")
        selected[key] = layer / key
    # Check the separate Nivea voice namespace for left-over WAV/LIP overrides,
    # not just files whose relative names match the new FUZ members.
    voice = f"Sound/Voice/{PLUGIN}"
    allowed = {k.casefold() for k in files if k.endswith(".fuz")}
    for layer in layers:
        folder = layer / voice
        if folder.is_dir():
            for p in folder.rglob("*"):
                if p.is_file() and p.suffix.lower() in {".fuz", ".wav", ".lip", ".xwm"}:
                    check(p.relative_to(layer).as_posix().casefold() in allowed,
                          "Unexpected loose voice asset in Nivea namespace")
    return selected


def u32(blob, offset=0):
    return struct.unpack_from("<I", blob, offset)[0]


def plugin_records(blob, start, end, topic=None):
    """Read the small, uncompressed SE records used by this exact plugin."""
    pos = start
    while pos < end:
        check(pos + 24 <= end, "Truncated record header")
        tag, size, flags, fid = struct.unpack_from("<4sIII", blob, pos)
        if tag == b"GRUP":
            check(24 <= size <= end - pos, "Invalid group length")
            yield from plugin_records(blob, pos + 24, pos + size, flags if fid == 7 else topic)
            pos += size
            continue
        check(not flags & 0x40000 and pos + 24 + size <= end, "Unexpected record encoding")
        pos += 24
        stop = pos + size
        fields = {}
        while pos < stop:
            code, length = struct.unpack_from("<4sH", blob, pos)
            pos += 6
            check(pos + length <= stop, "Subrecord overrun")
            fields.setdefault(code.decode(), []).append(blob[pos:pos + length])
            pos += length
        yield tag.decode(), fid, topic, fields


def dialog_check(selected):
    esp = selected[PLUGIN].read_bytes()
    records = list(plugin_records(esp, 0, len(esp)))
    by_id = {fid: fields for _, fid, _, fields in records}
    check(len(records) == len(by_id), "Duplicate FormID")
    def text(fields, name):
        return fields[name][0].rstrip(b"\0").decode("utf-8")
    quest = u32(selected[SEQ].read_bytes())
    voice = u32(by_id[0x01000803]["VTCK"][0])
    qname, vname = text(by_id[quest], "EDID"), text(by_id[voice], "EDID")
    check((qname, vname) == ("Niv02Dlg", "Niv02Voice"), "Quest/voice wiring")
    check(text(by_id[0x01000802], "MOD3").replace("\\", "/") == NIF[7:], "ARMA model path")
    for fid, label in ((0x0100091F, "【招募】"), (0x01000924, "【再招募】")):
        topic = by_id[fid]
        branch = by_id[u32(topic["BNAM"][0])]
        check(text(topic, "FULL").startswith(label) and u32(branch["SNAM"][0]) == fid
              and u32(branch["DNAM"][0]) & 1, "Top-level recruitment branch")
    voices, scripts, topics, unique = set(), set(), set(), set()
    for tag, fid, parent, fields in records:
        if tag != "INFO":
            continue
        topic = by_id[parent]
        topics.add(parent)
        check(u32(topic["QNAM"][0]) == quest and text(fields, "NAM1"), "INFO quest or subtitle")
        check(len(fields["TRDT"]) == 1 and fields["TRDT"][0][12] == 1, "Response number")
        stem = f"{qname}_{text(topic, 'EDID')}_{fid & 0xffffff:08X}_1.fuz"
        key = f"Sound/Voice/{PLUGIN}/{vname}/{stem}"
        check(key in selected and key not in voices, "FUZ mapping")
        voices.add(key)
        data = selected[key].read_bytes()
        lip = u32(data, 8)
        audio = data[12 + lip:]
        check(data[:8] == b"FUZE\x01\0\0\0" and lip > 0 and audio[:4] == b"RIFF"
              and audio[8:12] == b"XWMA" and u32(audio, 4) + 8 == len(audio), f"FUZ header: {stem}")
        unique.add(hashlib.sha256(data).digest())
        if "VMAD" in fields:
            vm = fields["VMAD"][0]
            script = vm[8:8 + int.from_bytes(vm[6:8], "little")].decode("ascii")
            key = f"Scripts/{script}.pex"
            check(key in selected and b"Fragment_0" in vm, "INFO script binding")
            pex = selected[key].read_bytes()
            check(pex.startswith(bytes.fromhex("FA57C0DE03020001"))
                  and script.encode() in pex and b"Fragment_0" in pex, f"PEX header: {script}")
            scripts.add(key)
    check(voices | scripts == {k for k in selected if k.endswith((".fuz", ".pex"))},
          "Unlinked script or FUZ")
    check((len(topics), len(voices), len(scripts), len(unique)) == (28, 39, 8, 33), "Dialogue counts")
    return dict(topics=len(topics), info=len(voices), unique_fuz=len(unique),
                scripts=len(scripts), top_level_join=True, top_level_rejoin=True)


def section(shape):
    # Intersect a +Y ray at X=2.5, Z=119 with the actual triangle surfaces.
    vertices, hits = shape.verts, set()
    for a, b, c in shape.tris:
        va, vb, vc = vertices[a], vertices[b], vertices[c]
        x, z = 2.5 - va[0], 119 - va[2]
        dx, dz = vb[0] - va[0], vb[2] - va[2]
        ex, ez = vc[0] - va[0], vc[2] - va[2]
        det = dx * ez - ex * dz
        if abs(det) < 1e-12:
            continue
        u, v = (x * ez - z * ex) / det, (z * dx - x * dz) / det
        y = va[1] + u * (vb[1] - va[1]) + v * (vc[1] - va[1])
        if min(u, v, 1 - u - v) >= -1e-8 and y > 0:
            hits.add(round(y, 6))
    check(len(hits) == 3, "HairFit section")
    _, inner, forehead = sorted(hits, reverse=True)
    return round(inner - forehead, 6)


def mesh_check(selected, library):
    sys.path.insert(0, str(library))
    from pyn.pynifly import NifFile
    NifFile.Load(str(library / "NiflyDLL.dll"))
    nif = NifFile(str(selected[NIF]))
    shapes = {h.name: h for h in nif.shapes}
    vertices = sum(len(h.verts) for h in shapes.values())
    triangles = sum(len(h.tris) for h in shapes.values())
    check(nif.game == "SKYRIMSE" and (len(shapes), vertices, triangles) == (94, 235853, 344265),
          "HairFit NIF geometry")
    paths = {s.replace("\\", "/") for h in shapes.values() for s in h.textures.values() if s}
    check(paths == {k for k in selected if k.endswith(".dds") and not k.endswith("/braid.dds")},
          "Unexpected or missing NIF texture")
    for name in ("face", "locks", "lid", "iris", "lash"):
        check(any(h.endswith("_" + name) for h in shapes), f"Missing group: {name}")
    gap = section(shapes["Niv37_face"])
    check(abs(gap - 0.975907) < 0.00001, "HairFit forehead section")
    return dict(shapes=len(shapes), vertices=vertices, triangles=triangles,
                directly_referenced_dds=len(paths), forehead_sample_gap=gap)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mo2", required=True, type=Path)
    parser.add_argument("--profile", default="Nivea01Test")
    parser.add_argument("--package", required=True, type=Path)
    parser.add_argument("--phase", choices=("before", "after"), required=True)
    parser.add_argument("--nif", action="store_true", help="also run PyNifly geometry checks")
    parser.add_argument("--nif-lib", type=Path, help="Path to the PyNifly io_scene_nifly directory")
    parser.add_argument("--report", help="optional JSON filename, relative to qa/")
    args = parser.parse_args()
    if args.nif and not args.nif_lib:
        parser.error("--nif requires --nif-lib")
    root = args.mo2.resolve()
    mods = root / "mods"
    files, owners = merged_sources(mods)
    package_check(args.package, files, mods, owners)
    layers = profile_state(root, args.profile, args.phase)
    if args.phase == "after":
        check(source_layer(mods, NEW) == files, "Installed tree differs")
    selected = effective(layers, files, owners, args.phase)
    report = {
        "status": "PASS", "phase": args.phase,
        "scope": "Static loose files, profile order and binary headers only. No game or live USVFS.",
        "zip_sha256": sha(args.package), "merged_sha256": digest_tree(files),
        "file_count": len(files), "extensions": dict(Counter(Path(k).suffix for k in files)),
        "source_layers_sha256": {LABEL[k]: PINS[k] for k in (HAIR, ART, BASE)},
        "nff_hashes": NFF_PINS, "no_stale_voice_paths": True,
        "dialogue": dialog_check(selected),
        "mesh": mesh_check(selected, args.nif_lib.resolve()) if args.nif else "not requested",
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if args.report:
        check(re.fullmatch(r"[a-zA-Z0-9_-]+\.json", args.report), "Use a plain report filename")
        dest = HERE / args.report
        check(not dest.is_symlink() and dest.resolve().parent == HERE, "Invalid report location")
        check(not dest.exists() or dest.stat().st_nlink == 1, "Report path has hard links")
        report["manifest"] = {key: {"sha256": files[key], "source": LABEL[owners[key]],
                                    "active": LABEL[owners[key]] if args.phase == "before" else LABEL[NEW]}
                              for key in sorted(files)}
        dest.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        main()
    except CheckFailed as error:
        sys.exit(f"FAIL: {error}")
