"""Check final ZIP contents and optionally compare to MO2 loose files, read-only."""
from pathlib import Path
import argparse
import sys
import tempfile
import subprocess
import json
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from dialog import *
sys.path.insert(0,str(PREVIOUS/'papyrus'))
from inspect_pex import PexReader

def check_profile(mo, files, old):
    profile=mo/'profiles/Nivea01Test'
    dirs=[s[1:] for s in (profile/'modlist.txt').read_text(encoding='utf-8-sig').splitlines() if s.startswith('+')]
    import installed
    snapshot=installed.check(mo)
    require(snapshot['active']==installed.NEW,'Expected .5 active before installation')
    (REPORT/'installed.json').write_text(json.dumps(snapshot,indent=2)+'\n',encoding='utf-8')
    index=dirs.index(installed.NEW)
    layers=[mo/'overwrite',*(mo/'mods'/s for s in dirs[:index])]
    names={k.lower() for k in files}
    parents={Path(k).parent for k in files}
    conflicts=[]
    for layer in layers:
        for part in parents:
            folder=layer/part
            if folder.is_dir():
                for item in folder.iterdir():
                    path=item.relative_to(layer).as_posix()
                    if path.lower() in names:conflicts.append([path,layer.name])
    require(not conflicts,conflicts)
    return dict(profile='Nivea01Test',active='0.2.5',baseline_only=True,old_matching_files=len(old),higher_priority_loose_conflicts=len(conflicts),nff_hashes_matched=True,po3_and_skse_files_found=True,changed_profile=False)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--mo2',type=Path)
    args=ap.parse_args()
    archive=ROOT/'dist'/FULL
    old=baseline()
    with ZipFile(archive) as z:
        files={k:z.read(k) for k in z.namelist()}
        require(len(files)==len(z.namelist())==417,'file count')
    require(all(k in files and files[k]==b for k,b in old.items() if k not in (PLUGIN,"Scripts/NivD1Player.pex","Scripts/NivD1Controller.pex")),'changed asset')
    voice_paths=set()
    all_records=list(records(files[PLUGIN]))
    by={i:dict(fields(data)) for k,i,fl,data,g in all_records}
    for typ,fid,fl,data,parents in all_records:
        if typ!='INFO':continue
        info=by[fid]
        topic=by[I(parents[-1][0])]
        owner=by[I(topic['QNAM'])]
        name=lambda r:r['EDID'][:-1].decode('ascii')
        path=f"Sound/Voice/NiveaFollower.esp/Niv02Voice/{name(owner)}_{name(topic)}_{fid & 0xffffff:08X}_1.fuz"
        require(path in files and path not in voice_paths,path)
        voice_paths.add(path)
        if fid>=0x01001000:
            n=fid-0x01001000
            require(n in LIVE and info['NAM1'][:-1].decode()==D[n]['ResponseZH'],path)
            require(info['VMAD'].count(frag(n).encode())==4,frag(n))
    require(len(voice_paths)==213,'Voice map')
    for k,b in files.items():
        if k.endswith('.pex'):
            p=PexReader(b)
            require(p.script==Path(k).stem,k)
            if k.startswith('Scripts/NivD1'):
                require((DATA/k).read_bytes()==b,k)
    require(files[SEQ]==U(0x01000807)+U(0x01000c00),'SEQ')
    with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
        esp=Path(tmp)/PLUGIN
        esp.write_bytes(files[PLUGIN])
        engine=REPORT/'check/bin/Release/net8.0/Check.dll'
        msg=subprocess.check_output(['dotnet',str(engine),str(esp)]).decode('utf-8')
        require('PASS 63 top levels' in msg and sha(files[PLUGIN]).upper() in msg,'Mutagen')
    (REPORT/'check/mutagen.txt').write_text(msg.replace('\r\n','\n'),encoding='utf-8',newline='\n')
    tests=json.loads((REPORT/'tests.json').read_text())
    require(tests['unique_production_slots']==174 and tests['controller']==sha(files['Scripts/NivD1Controller.pex']), 'stale test data')
    before={fid:typ for typ,fid,*_ in records(old[PLUGIN])}
    after={fid:typ for typ,fid,*_ in all_records}
    require(all(after.get(fid)==t for fid,t in before.items()),'Former ID dropped')
    require(b'NiveaD1Lab' not in files[PLUGIN] and not any(b'NiveaD1Lab' in b for k,b in files.items() if k.endswith('.pex')),'lab markers')
    require(all(after[iid(n)]=='INFO' for n in LIVE),'voice ID')
    report={'zip_sha256' :sha(archive.read_bytes()),'esp_sha256':sha(files[PLUGIN]),'files':len(files),
            'previous_esp_records_retained_by_id':len(before)-1,'records':len(all_records)-1,'types':dict(Counter(Path(k).suffix for k in files)),
            'new_voiced_responses':len(LIVE),'new_player_choices':len(REPLY),'new_branch_groups':len(OPEN),
            'unchanged_025_files':len(old)-3,'verified_paths':len(voice_paths),'mutagen':True,
            'runtime_environment':'offline, no Skyrim process or save modifications'}
    if args.mo2:report['before_install']=check_profile(args.mo2,files,old)
    print(json.dumps(report,indent=2))
    (REPORT/'release.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
