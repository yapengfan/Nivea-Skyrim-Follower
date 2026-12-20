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


def audit(root, rehearse=False):
    new, old = installer.NEW, installer.OLD
    mods = root / "mods"
    profile = root / "profiles" / installer.PROFILE
    raw = (profile / "modlist.txt").read_bytes()
    lines = raw.decode("utf-8-sig").splitlines()
    layers = [s[1:] for s in lines if s.startswith("+")]
    versions = {p.name for p in mods.glob("NiveaFollower_SE_*") if p.is_dir()}
    require = installer.check
    require(versions == {new,old}, "Unexpected version directories")
    require([s for s in lines if s[1:].lower().startswith("niveafollower_se_")] == ["+"+new, "-"+old],
            "Unexpected mod selection or priority")
    for listing in (root / "profiles").glob("*/modlist.txt"):
        others = listing.read_text(encoding="utf-8-sig").splitlines()
        require(not any(s[1:] in {"NiveaFollower_SE_"+v for v in baseline.PREVIOUS} for s in others),
                "Retired entry still in profile")
    roots = [root/"overwrite", *(mods/name for name in layers), root/"StockGame/Data"]
    def provider(name):
        return next((p for p in roots if (p/name).is_file()), None)
    newfiles, oldfiles = installer.manifest(ROOT), installer.manifest(installer.PREV)
    require(len(newfiles)==417 and len(oldfiles)==137, "Counts")
    installer.validate_tree(mods/new,newfiles)
    installer.validate_tree(mods/old,oldfiles)
    installer.preflight(root,raw,new,newfiles)
    require(all(provider(name)==mods/new for name in newfiles), "File overridden")
    require(provider("NiveaD1Lab.esp") is None, "QA overlay")
    require(all(newfiles.get(k)==v for k,v in oldfiles.items()
                if k not in {"NiveaFollower.esp","Scripts/NivD1Controller.pex","Scripts/NivD1Player.pex"}), "Legacy asset changed")
    for key, digest in baseline.DEPENDENCIES.items():
        owner=provider(key)
        require(owner and installer.sha(owner/key)==digest,"Dependency "+key)
    for key,digest in baseline.SKSE.items():
        require(installer.sha(root/"StockGame"/key)==digest,"SKSE "+key)
    voices={k.lower() for k in newfiles if k.endswith(".fuz")}
    for layer in roots:
        folder=layer/"Sound/Voice/NiveaFollower.esp"
        if folder.is_dir():
            for item in baseline.walk(folder):
                if item.suffix.lower() in {".wav",".fuz",".xwm",".lip"}:
                    require(item.relative_to(layer).as_posix().lower() in voices, "Unexpected voice")
    previous=installer.change(raw,True)
    require(installer.change(previous,False)==raw, "Non-reversible modlist")
    installer.preflight(root,previous,old,oldfiles)
    if rehearse:
        with tempfile.TemporaryDirectory(prefix="Nivea026-") as location:
            copy=Path(location).resolve()
            dest=copy/"profiles"/installer.PROFILE
            dest.mkdir(parents=True)
            for file in ("modlist.txt","loadorder.txt","plugins.txt"):
                shutil.copy2(profile/file,dest/file)
            for name in (new,old):
                shutil.copytree(mods/name,copy/"mods"/name)
            for key in baseline.DEPENDENCIES:
                original=provider(key)/key
                target=copy/original.relative_to(root)
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(original,target)
            with patch.object(installer,"BACKUPS",copy/"receipts"), redirect_stdout(sys.stderr):
                installer.run(copy,True,True)
                require((dest/"modlist.txt").read_bytes()==previous, "Rollback rehearsal")
                installer.run(copy,False,True)
                require((dest/"modlist.txt").read_bytes()==raw, "Restore rehearsal")
            for file in ("loadorder.txt","plugins.txt"):
                require((dest/file).read_bytes()==(profile/file).read_bytes(), file)
    require((profile/"modlist.txt").read_bytes()==raw,"Concurrent change")
    return dict(status="PASS",profile=installer.PROFILE,active=new,disabled=old,files_checked=len(newfiles),
                rollback_files_checked=len(oldfiles),inherited_unchanged=134,winning_files=len(newfiles),
                counts=dict(Counter(Path(f).suffix for f in newfiles)),verified_dependencies=len(baseline.DEPENDENCIES)+len(baseline.SKSE),
                nff_before_follower=True,qa_overlay_enabled=False,pre_025_layers=0,
                esp_sha256=newfiles["NiveaFollower.esp"],rollback_round_trip_in_isolated_copy=rehearse,
                scope="Static loose files and profile, no gameplay or save compatibility claim.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mo2",required=True,type=Path)
    p.add_argument("--rehearse",action="store_true")
    args=p.parse_args()
    print(json.dumps(audit(args.mo2.resolve(),args.rehearse),indent=2))
