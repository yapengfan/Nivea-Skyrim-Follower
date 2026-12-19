"""Post-install readback. Emits JSON only. Run with Python 3.11+ and --mo2 ROOT."""
from pathlib import Path
from collections import Counter
from hashlib import file_digest, sha256
import argparse
import json
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
NEW = "NiveaFollower_SE_0.2.5_D1_NFF_EN_ZH_TEST"
OLD = "NiveaFollower_SE_0.2.4_NFF_EN_ZH_TEST"
PROFILE = "Nivea01Test"
PLUGIN = "NiveaFollower.esp"
NFF = "nwsFollowerFramework.esp"
TYPES = {".esp": 1, ".seq": 1, ".dds": 16, ".nif": 1, ".fuz": 73, ".pex": 45}
PREVIOUS = {
    "0.1_TEST": "cac8e44600b3283920537e65b525f946829de1ddbd305d3220753c59c443c3e1",
    "0.2.0_EN_ZH_TEST": "5e2160371bed885adad4d8240c075abfa94d1f90c352cb9311d595cc44b8195f",
    "0.2.1_V54_Model": "76a21f46ca28919b48dae99e9e2e11dc8e8cf8afc4a58e4e9ce0817d8b98468a",
    "0.2.1a_HairFit": "106435cb26d9bad35580e6924529bd3f8b66da4e4e66fbe5b23caea4f0dc9be9",
    "0.2.2_NFF_EN_ZH_TEST": "13a27d2a265721f00f1e909f0efc2e19e81a55e832d29ac153b0fda87e5a9b95",
    "0.2.3_NFF_EN_ZH_TEST": "f95901058aa58ffcccec4eeb3ae559e1569293d03ecc18475222693f69c08958",
    "0.2.3a_NeckFit": "c3c598275ca7d384080ad3f5c73bc9d8c7d1c8555644638cbcb0dfffa49d3e8d",
    "0.2.3b_NeckSupport": "7db2fb3779ffcbcc342580338780bfebebb24256c34777b7ad6e8a5fb4d0d54e",
    "0.2.4_NFF_EN_ZH_TEST": "349affd26e881a7861366be281ae695dfd3a7993a1d03ac12700cbcd28bfa179",
}
DEPENDENCIES = {
    NFF: "ce41d1cf8e8deeaf9584c6533a4522b3e860b299c97161c023f1951b007bb5a5",
    "Scripts/nwsFollowerControllerScript.pex": "56978adf0975177773ea1ce8e212d774bc3df154b8ffe970e2eac0bedd3011c5",
    "Scripts/DialogueFollowerScript.pex": "9ddbc43b888b0751e0fc218b059a938adaf8a36abeba8e4b64e9ca58e69dfca2",
    "Scripts/FollowerAliasScript.pex": "c8350fc9b5dc0102cec8889e1e2b53a045239a47178aa74fb828f92ed9a5e692",
    "SKSE/Plugins/po3_PapyrusExtender.dll": "ad1f18cb01577019e54f4e69deacbd5ad5daa0cc8d21809d926eb139d8e5edee",
    "Scripts/PO3_Events_Form.pex": "e19e912170bb3e46c5799e4d13a7cd679701f1c22dcda57ee5ccd5d360d39f2c",
    "Scripts/PO3_SKSEFunctions.pex": "8bf70c0c57293ac1e555d58aaa9a7cc414a959230b61c95553fc7afcedd37b62",
    "SKSE/Plugins/version-1-5-97-0.bin": "1d7530d001139ca58f462ea0210a8055868159057ba8b5ebc624fc5e9c4f5e9a",
    "Scripts/SKSE.pex": "06471aa1828d3d229f88eda4fdbdcb3985ec5044e45e58558c1dc6abedd5695b",
}
SKSE = {
    "skse64_loader.exe": "fecc9f5d9a8f19b5244d514dd2649feacdc4f0ca1ef89b390c571d861f4605fd",
    "skse64_1_5_97.dll": "20627f8f5a16f868a0b59df5639c5d9a7ba25d1c0aae14b979b5a832c5ba1044",
    "skse64_steam_loader.dll": "09ccbc7c1dee0f19a2d5530cae0933db44bd80298ac95d2b4e279b8a05afa0ce",
}


class Mismatch(Exception):
    pass


def require(test, label):
    if not test:
        raise Mismatch(label)


def sha(path):
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def walk(root):
    def fail(exc):
        raise exc
    for folder, _, names in os.walk(root, onerror=fail):
        for name in names:
            yield Path(folder) / name


def tree(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in walk(root)
            if p.relative_to(root).as_posix().casefold() != "meta.ini"}


def checksum(files):
    return sha256("".join(f"{files[k]}  {k}\n" for k in sorted(files)).encode()).hexdigest()


def manifest(version):
    root = ROOT.parent / ("Nivea_Follower_V0_2_" + version)
    path = root / "files.sha256"
    rows = path.read_text(encoding="utf-8-sig").splitlines()
    data = {k: h for h, k in (line.split("  ", 1) for line in rows)}
    require(len({k.casefold() for k in data}) == len(rows), "duplicate_manifest_path")
    return data


def check(mo):
    profile = mo / "profiles" / PROFILE
    mods = mo / "mods"
    def read(filename):
        return (profile / filename).read_text(encoding="utf-8-sig").splitlines()
    lines = read("modlist.txt")
    active = [s[1:] for s in lines if s.startswith("+")]
    require([k for k in active if k.lower().startswith("niveafollower_se_")] == [NEW],
            "active_version")
    require(lines.count("-" + OLD) == 1 and "-" + NEW not in lines, "rollback_layer")
    for name, prefix in (("plugins.txt", "*"), ("loadorder.txt", "")):
        order = [k.lower() for k in read(name)]
        keys = [(prefix + k).lower() for k in (NFF, PLUGIN)]
        require(all(order.count(k) == 1 for k in keys) and order.index(keys[0]) < order.index(keys[1]),
                "plugin_order_" + name)
    old_counts = {}
    for suffix, signature in PREVIOUS.items():
        files = tree(mods / ("NiveaFollower_SE_" + suffix))
        require(checksum(files) == signature, "old_layer_" + suffix)
        version = suffix.split("_")[0]
        if version in ("0.2.3", "0.2.4"):
            require(files == manifest(version[-1]), "old_manifest_" + version)
        old_counts[suffix] = len(files)
    previous = manifest("4")
    current = manifest("5")
    require(len(current) == 137 and Counter(Path(k).suffix for k in current) == TYPES, "file_types")
    require(tree(mods / NEW) == current, "installed_path_or_hash")
    require({k for k in previous if previous[k] != current.get(k)} == {PLUGIN, "SEQ/NiveaFollower.seq"},
            "legacy_changes")
    release = json.loads((ROOT / "qa/release.json").read_text(encoding="utf-8-sig"))
    require(current[PLUGIN] == release["esp_sha256"] and release["files"] == 137, "release_esp")
    roots = [mo / "overwrite", *(mods / n for n in active), mo / "StockGame/Data"]
    def winner(name):
        for directory in roots:
            if (directory / name).is_file():
                return directory
        raise Mismatch("missing_provider")
    require(all(winner(k) == mods / NEW for k in current), "loose_file_override")
    voices = {k.casefold() for k in current if k.endswith(".fuz")}
    for root in roots:
        folder = root / "Sound/Voice" / PLUGIN
        if folder.is_dir():
            for file in walk(folder):
                if file.suffix.casefold() in {".fuz", ".wav", ".lip", ".xwm"}:
                    require(file.relative_to(root).as_posix().casefold() in voices, "stale_voice")
    providers = {}
    for k, expected in DEPENDENCIES.items():
        providers[k] = winner(k)
        require(sha(providers[k] / k) == expected, "dependency_" + k)
    for group in (list(DEPENDENCIES)[:4], list(DEPENDENCIES)[4:7]):
        require(len({providers[k] for k in group}) == 1 and providers[group[0]] in roots[1:-1],
                "mixed_dependency_providers")
    for key, expected in SKSE.items():
        require(sha(mo / "StockGame" / key) == expected, "skse_" + key)
    return dict(status="PASS", profile=PROFILE, active=NEW, disabled_rollback=OLD,
                old_files_verified=sum(old_counts.values()), previous_layers=old_counts,
                installed_count=len(current), installed_tree_sha256=checksum(current),
                types=TYPES, inherited_unchanged=64, provider_matches=len(current),
                esp_sha256=current[PLUGIN], mesh_sha256=current["meshes/Nivea01/Nivea.nif"],
                stale_voice_files=0, dependency_hashes_verified=len(DEPENDENCIES) + len(SKSE),
                nff_before_nivea=True, nff=True, po3=True, skse=True, address_library=True,
                scope="Profile, loose files and dependency hashes. No live USVFS, save or game checks.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mo2", type=Path, required=True)
    try:
        result = check(parser.parse_args().mo2.resolve())
    except Mismatch as error:
        result = {"status": "FAIL", "check": str(error)}
    except Exception as error:
        result = {"status": "FAIL", "error": type(error).__name__}
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["status"] == "PASS" else 1)
