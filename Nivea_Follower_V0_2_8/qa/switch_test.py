"""Exercise the real selector on an isolated copy. Read dependencies from the actual installation."""
import sys, shutil, tempfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import switch as deploy

def rehearse(real):
    deploy.closed()
    paths=deploy.manifests()
    before=(real/'profiles'/deploy.PROFILE/'modlist.txt').read_bytes()
    current=deploy.change(before,deploy.R1)
    candidate=deploy.change(before,deploy.NEW)
    assert deploy.change(deploy.change(candidate,deploy.R1),deploy.NEW)==candidate
    assert deploy.change(candidate,deploy.NEW)==candidate
    assert deploy.change(current,deploy.R1)==current
    check=deploy.preflight
    with tempfile.TemporaryDirectory(prefix='Nivea-rehearsal-') as tmp:
        folder=Path(tmp)
        source=real/'profiles'/deploy.PROFILE
        profile=folder/'profiles'/deploy.PROFILE
        profile.mkdir(parents=True)
        (profile/'modlist.txt').write_bytes(current)
        for f in ('plugins.txt','loadorder.txt'):
            shutil.copyfile(source/f,profile/f)
        shutil.copytree(real/'mods'/deploy.R1,folder/'mods'/deploy.R1)
        if (real/'mods'/deploy.NEW).exists():
            shutil.copytree(real/'mods'/deploy.NEW,folder/'mods'/deploy.NEW)
        def verify(_,raw,target,files):check(real,raw,target,files)
        with patch.object(deploy,'BACKUPS',folder/'receipts'),patch.object(deploy,'preflight',verify):
            for name in (deploy.NEW,deploy.R1,deploy.NEW):
                deploy.run(folder,name,True)
                assert (profile/'modlist.txt').read_bytes()==deploy.change(candidate,name)
                for key,manifest in paths.items():deploy.validate_tree(folder/'mods'/key,manifest)
    assert (real/'profiles'/deploy.PROFILE/'modlist.txt').read_bytes()==before
    print('PASS isolated R1 -> V028 -> R1 -> V028')

if __name__=='__main__':rehearse(Path(sys.argv[1]).resolve())
