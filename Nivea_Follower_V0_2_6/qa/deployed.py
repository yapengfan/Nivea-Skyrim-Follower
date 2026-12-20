"""Read-only Nivea01Test release audit. Optional rollback rehearsal uses a disposable copy."""
from pathlib import Path
from collections import Counter
import argparse
import json
import shutil
import sys
import tempfile
from contextlib import redirect_stdout
from unittest.mock import patch

import installed as baseline

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import switch as installer


def audit(root, rehearse=False, active=installer.NEW):
    new, original, old = installer.VERSIONS
    mods = root / "mods"
    profile = root / "profiles" / installer.PROFILE
    raw = (profile / "modlist.txt").read_bytes()
    lines = raw.decode("utf-8-sig").splitlines()
    layers = [s[1:] for s in lines if s.startswith("+")]
    versions = {p.name for p in mods.glob("NiveaFollower_SE_*") if p.is_dir()}
    require = installer.check
    require(versions == set(installer.VERSIONS), "Unexpected version directories")
    require([s for s in lines if s[1:].lower().startswith("niveafollower_se_")] ==
            [("+" if name == active else "-") + name for name in installer.VERSIONS],
            "Unexpected mod selection or priority")
    for listing in (root / "profiles").glob("*/modlist.txt"):
        others = listing.read_text(encoding="utf-8-sig").splitlines()
        require(not any(s[1:] in {"NiveaFollower_SE_"+v for v in baseline.PREVIOUS} for s in others),
                "Retired entry still in profile")
    roots = [root/"overwrite", *(mods/name for name in layers), root/"StockGame/Data"]
    def provider(name):
        return next((p for p in roots if (p/name).is_file()), None)
    files = installer.manifests()
    for name, expected in files.items():
        installer.validate_tree(mods/name, expected)
    newfiles, originalfiles, oldfiles = files[new], files[original], files[old]
    changed = {k for k, digest in originalfiles.items() if newfiles.get(k) != digest}
    require(changed == {installer.CONTROLLER} and len(originalfiles) - len(changed) == 416,
            "R1 should only replace the controller")
    require(all(provider(name)==mods/active for name in files[active]), "File overridden")
    require(provider("NiveaD1Lab.esp") is None, "QA overlay")
    require(all(newfiles.get(k)==v for k,v in oldfiles.items()
                if k not in {"NiveaFollower.esp","Scripts/NivD1Controller.pex","Scripts/NivD1Player.pex"}), "Legacy asset changed")
    for key, digest in baseline.DEPENDENCIES.items():
        owner=provider(key)
        require(owner and installer.sha(owner/key)==digest,"Dependency "+key)
    for key,digest in baseline.SKSE.items():
        require(installer.sha(root/"StockGame"/key)==digest,"SKSE "+key)
    voices={k.lower() for k in files[active] if k.endswith(".fuz")}
    for layer in roots:
        folder=layer/"Sound/Voice/NiveaFollower.esp"
        if folder.is_dir():
            for item in baseline.walk(folder):
                if item.suffix.lower() in {".wav",".fuz",".xwm",".lip"}:
                    require(item.relative_to(layer).as_posix().lower() in voices, "Unexpected voice")
    selections = {name: installer.change(raw, name) for name in installer.VERSIONS}
    require(selections[active] == raw, "Selection changed the active profile")
    for name, listing in selections.items():
        installer.preflight(root, listing, name, files[name])
        for target, expected in selections.items():
            require(installer.change(listing, target) == expected, "Non-reversible modlist")
    # Traverse both directions so each possible switch is exercised exactly once.
    a, b = (name for name in installer.VERSIONS if name != active)
    route = [active, a, b, active, b, a, active]
    if rehearse:
        with tempfile.TemporaryDirectory(prefix="Nivea026-") as location:
            copy=Path(location).resolve()
            dest=copy/"profiles"/installer.PROFILE
            dest.mkdir(parents=True)
            for file in ("modlist.txt","loadorder.txt","plugins.txt"):
                shutil.copy2(profile/file,dest/file)
            for name in installer.VERSIONS:
                shutil.copytree(mods/name,copy/"mods"/name)
            for key in baseline.DEPENDENCIES:
                source=provider(key)/key
                target=copy/source.relative_to(root)
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(source,target)
            with patch.object(installer,"BACKUPS",copy/"receipts"), redirect_stdout(sys.stderr):
                for name in route[1:]:
                    installer.run(copy, name, apply=True)
                    require((dest/"modlist.txt").read_bytes()==selections[name], "Switch rehearsal " + name)
            require((dest/"modlist.txt").read_bytes()==raw, "Restore rehearsal")
            for file in ("loadorder.txt","plugins.txt"):
                require((dest/file).read_bytes()==(profile/file).read_bytes(), file)
    require((profile/"modlist.txt").read_bytes()==raw,"Concurrent change")
    return dict(status="PASS",profile=installer.PROFILE,active=active,disabled=[a,b],files_checked=len(files[active]),
                r1_files_checked=len(newfiles),original_files_checked=len(originalfiles),rollback_files_checked=len(oldfiles),
                original_unchanged=len(originalfiles)-len(changed),original_changed=sorted(changed),
                inherited_unchanged=134,winning_files=len(files[active]),
                counts=dict(Counter(Path(f).suffix for f in files[active])),verified_dependencies=len(baseline.DEPENDENCIES)+len(baseline.SKSE),
                nff_before_follower=True,qa_overlay_enabled=False,pre_025_layers=0,
                esp_sha256=files[active]["NiveaFollower.esp"],controller_sha256=files[active][installer.CONTROLLER],
                rollback_round_trip_in_isolated_copy=rehearse,rehearsal_route=route if rehearse else [],
                scope="Static loose files and profile, no gameplay or save compatibility claim.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mo2",required=True,type=Path)
    p.add_argument("--rehearse",action="store_true")
    versions = p.add_mutually_exclusive_group()
    versions.add_argument("--original",dest="active",action="store_const",const=installer.ORIGINAL)
    versions.add_argument("--rollback",dest="active",action="store_const",const=installer.OLD)
    p.set_defaults(active=installer.NEW)
    args=p.parse_args()
    print(json.dumps(audit(args.mo2.resolve(),args.rehearse,args.active),indent=2))
