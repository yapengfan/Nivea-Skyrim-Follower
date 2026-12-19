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
    original='NiveaFollower_SE_0.2.4_NFF_EN_ZH_TEST'
    require([s for s in dirs if s.startswith('NiveaFollower_SE_')]==[original],'Expected 0.2.4 enabled alone')
    index=dirs.index(original)
    raw=mo/'StockGame/Data'
    layers=[mo/'overwrite',*(mo/'mods'/s for s in dirs),raw]
    def provider(k):return next((p for p in layers if (p/k).is_file()),None)
    nff=json.loads((PREVIOUS/'papyrus/verified-local.json').read_text())['nff_sha256']
    for name,digest in nff.items():
        k='Scripts/'+name if name.endswith('.pex') else name
        p=provider(k)
        require(p and sha((p/k).read_bytes())==digest,k)
    for k in ('Scripts/PO3_Events_Form.pex','Scripts/PO3_SKSEFunctions.pex','SKSE/Plugins/po3_PapyrusExtender.dll'):
        p=provider(k)
        require(p and 'Papyrus Extender' in p.name,k)
    for f in ('Game','UI','Actor','Form'):
        require(provider('Scripts/'+f+'.pex')==raw,f)
    require((mo/'StockGame/skse64_1_5_97.dll').is_file(),'SKSE')
    require(all((mo/'mods'/original/k).read_bytes()==b for k,b in old.items()),'0.2.4 drift')
    for k in files:
        require(not any((p/k).is_file() for p in layers[:index+1]),'Higher priority loose file '+k)
    for listing,prefix in [('plugins.txt','*'),('loadorder.txt','')]:
        lines=(profile/listing).read_text(encoding='utf-8-sig').splitlines()
        nffkey=prefix+'nwsFollowerFramework.esp'
        require(lines.count(prefix+PLUGIN)==lines.count(nffkey)==1 and lines.index(nffkey)<lines.index(prefix+PLUGIN),listing)
    return dict(profile='Nivea01Test',active='0.2.4',old_matching_files=len(old),higher_priority_loose_conflicts=0,
                nff_hashes_matched=True,po3_and_skse_files_found=True,changed_profile=False)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--mo2',type=Path)
    args=ap.parse_args()
    archive=ROOT/'dist'/FULL
    old=baseline()
    with ZipFile(archive) as z:
        files={k:z.read(k) for k in z.namelist()}
        require(len(files)==len(z.namelist())==137,'file count')
    require(all(k in files and files[k]==b for k,b in old.items() if k not in (PLUGIN,SEQ)),'changed asset')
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
    require(len(voice_paths)==73,'Voice map')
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
        require('PASS 19 top levels' in msg and sha(files[PLUGIN]).upper() in msg,'Mutagen')
    report={'zip_sha256':sha(archive.read_bytes()),'esp_sha256':sha(files[PLUGIN]),'files':len(files),
            'records':len(all_records)-1,'types':dict(Counter(Path(k).suffix for k in files)),
            'new_voiced_responses':len(LIVE),'new_player_choices':len(REPLY),'new_branch_groups':len(OPEN),
            'unchanged_024_files':len(old)-2,'verified_paths':len(voice_paths),'mutagen':True,
            'runtime_environment':'offline, no Skyrim process or save modifications'}
    if args.mo2:report['before_install']=check_profile(args.mo2,files,old)
    print(json.dumps(report,indent=2))
    (REPORT/'release.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
