"""Distribute only the local project, its immutable inputs and authored media. Never read live saves."""
from package_d1 import *
from lab import LAB
import csv
SOURCE='NiveaFollower_SE_0.2.6_R1_Source.zip'
ARTIFACTS=[FULL,LAB,DEMO,LIB]
def cases():
    with (ROOT/'docs/实机逐句记录.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['编号','版本','话题','阶段','方式','条件','选项','中文字幕','英语台词','实机触发','字幕核对','声音','口型','互斥或回忆','备注','QA专用指令'])
        for r in read(REPORT/'integration.tsv'):
            w.writerow([r['Slot'],r['State'],r['Subject'],r['MinBond'],r['Route'],r['GateZH'],r['PlayerZH'],r['ResponseZH'],r['VoiceEN'],'','','','','','','set NivLabLine to '+r['Slot']])
def make_source():
    picked={}
    for d in ['src','vendor','modules','interfaces','data','docs','qa','preview','scripts','tests','voice','simulation','inputs']:
        for p in (ROOT/d).rglob('*'):
            if not p.is_file():continue
            rel=p.relative_to(ROOT)
            if {'__pycache__','work','bin','obj','probe','node_modules'} & set(rel.parts):continue
            if p.suffix.lower() not in ('.md','.tsv','.json','.py','.psc','.cs','.csproj','.cpp','.ps1','.cjs','.inc','.mp3','.wav','.fuz','.html','.txt','.csv','.sha256','.zip','.esp'):continue
            if p.suffix.lower() in ('.esp','.zip') and p.parent!=BASE:continue
            picked[rel.as_posix()]=p.read_bytes()
    for fn in ['README.md','Build.ps1','switch.py','files.sha256','.gitignore','.gitattributes']:
        picked[fn]=(ROOT/fn).read_bytes()
    for ext,count in [('.mp3',174),('.wav',174),('.fuz',174),('.esp',1),('.zip',1),('.inc',9)]:
        require(sum(k.endswith(ext) for k in picked)==count,ext)
    require(len([k for k in picked if k.startswith('scripts/fragments/')])==175,'fragments')
    for key in ['voice/toolkit/encode.cpp','voice/toolkit/xcheck.cpp','interfaces/contracts.json','docs/people.md','docs/world.md','docs/cities.md','qa/tests.json','qa/release.json']:
        require(key in picked,key)
    save(SOURCE,picked)
    return len(picked)
if __name__=='__main__':
    cases()
    outputs=list(ARTIFACTS)
    if '--outputs' not in sys.argv:
        print(make_source(),'source entries')
        outputs.append(SOURCE)
    (ROOT/'SHA256SUMS').write_text(''.join(checksum(k)+'  '+k+'\n' for k in outputs),encoding='ascii',newline='\n')
