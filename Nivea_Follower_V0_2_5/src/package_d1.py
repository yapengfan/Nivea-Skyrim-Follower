"""Make a deployable full package and a separate offline audition library."""
from dialog import *
import argparse
import json
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

DIST=ROOT/'dist'
LIB='Nivea_Daily_01_VoiceLibrary_NOT_A_MOD.zip'
DEMO='Nivea_Daily_01_Audition.html'
def checksum(name):
    return sha((DIST/name).read_bytes())
def save(filename,content):
    DIST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BUILD) as folder:
        out=Path(folder)/filename
        with ZipFile(out,'w') as z:
            for k,b in sorted(content.items()):
                i=ZipInfo(k,(2026,12,20,0,0,0))
                i.create_system=0
                i.external_attr=32
                z.writestr(i,b,compress_type=ZIP_DEFLATED,compresslevel=6)
        with ZipFile(out) as z:
            require(z.namelist()==sorted(content) and all(z.read(k)==b for k,b in content.items()),filename+' readback')
        out.replace(DIST/filename)
    print(filename,checksum(filename))

def catalogue():
    verify_source()
    checks={r['LineID']:r for r in read(ROOT/'voice/fuz-check.tsv')}
    audio={r['LineID']:r for r in read(ROOT/'voice/xaudio2.tsv')}
    sources={r['LineID']:r for r in read(ROOT/'voice/sources.tsv')}
    require(set(slot)==set(checks)==set(audio)==set(sources),'Missing audio')
    rows=[]
    library={}
    for n,r in sorted(D.items()):
        k=r['LineID']
        file=ROOT/'voice/assets'/(k+'.fuz')
        b=file.read_bytes()
        data=checks[k]
        require(sources[k]['VoiceEN']==r['VoiceEN']==data['VoiceEN'],'Wrong EN source '+k)
        require(sha(b)==data['FuzSHA256'] and b[:8]==b'FUZE'+U(1),k)
        cut=12+I(b,8)
        require(cut>12 and sha(b[12:cut])==data['LipSHA256'] and b[cut:cut+4]==b'RIFF' and
                b[cut+8:cut+12]==b'XWMA' and I(b,cut+4)+8==len(b)-cut,k)
        require(float(data['Correlation'])>0.98 and float(data['DecodedRMS_dBFS'])>-50 and
                audio[k]['StreamEnd']=='1' and audio[k]['Error']=='00000000' and
                audio[k]['ExpectedSamples']==data['DecodedSamples'],k)
        library['by-line-id/'+file.name]=b
        if n in LIVE:
            state='接入测试'
            why=('原版问候候选' if n in HELLO else '原闲聊入口候选' if n in TALK else
                 '只在听完开口后主动接话' if n in REPLY else '已选答复的情境后续' if n in AFTER else
                 '目击与情境检查，等待空闲窗口')
        else:
            state='保留关闭'
            why=('真实挚友关系未实现' if r['MinBond']=='挚友' else '未核实黎明守卫事件' if r['Check']=='DLC_EVENT' else
                 '前句或组内共用触发器未接入' if r['RequiresHeard'] else '待核实地点、时间与目击条件' if r['Category']=='九城见闻' else '尚无足够可靠的事件或场景证据')
        rows.append(dict(Slot=n,LineID=k,State=state,Reason=why,INFO=f'{iid(n)&0xffffff:06X}' if n in LIVE else '',
                         FUZ=voice_path(n) if n in LIVE else '',FuzSHA256=sha(b),Seconds=data['DecodedSeconds'],
                         RequiresHeard=r['RequiresHeard'],PlayerZH=r['PlayerZH'],ResponseZH=r['ResponseZH'],VoiceEN=r['VoiceEN']))
    write(REPORT/'integration.tsv',rows)
    for rel in ('data/Nivea_Daily_01.tsv','data/先读我.md','data/slots.tsv','qa/integration.tsv',
                'voice/sources.tsv','voice/fuz-check.tsv','voice/xaudio2.tsv'):
        library[rel]=(ROOT/rel).read_bytes()
    library['README.txt']='仅供开发试听。按 LineID 整理 174 组临时合成音和口型。不要将本压缩包安装到 MO2。\n'.encode('utf-8')
    return library

def verify_files(files,original,library):
    require(all(files.get(k)==b for k,b in original.items() if k not in (PLUGIN,SEQ)),'Legacy change')
    require(files[SEQ]==original[SEQ]+U(Q) and files[PLUGIN]==make(original[PLUGIN]),'Plugin/SEQ mismatch')
    require(len({k.casefold() for k in files})==len(files),'Path collision')
    major=list(records(files[PLUGIN]))
    by={i:dict(fields(d)) for k,i,fl,d,g in major}
    voices=set()
    for k,i,fl,d,g in major:
        if k!='INFO':continue
        t=by[I(g[-1][0])]
        q=by[I(t['QNAM'])]
        path=wavpath(q['EDID'][:-1].decode(),t['EDID'][:-1].decode(),i)[:-4]+'.fuz'
        require(path in files and path not in voices,'Missing or repeated voice: '+path)
        voices.add(path)
        if i>=iid(1):
            n=i-iid(0)
            require(n in LIVE and path==voice_path(n) and by[i]['NAM1']==Z(D[n]['ResponseZH']),path)
            require(files[path]==library['by-line-id/'+D[n]['LineID']+'.fuz'],path)
    require(voices=={k for k in files if k.endswith('.fuz')} and len(voices)==39+len(LIVE),'Voice coverage')
    require(set(files)==set(original)|voices|{'Scripts/'+k+'.pex' for k in
            ['NivD1Controller','NivD1Player',frag(0),*map(frag,LIVE)]},'Unexpected payload')
    pex=json.loads((REPORT/'compiled.json').read_text())['scripts']
    require(len(pex)==len(LIVE)+3 and all(sha(files['Scripts/'+k+'.pex'])==v['sha256'] for k,v in pex.items()),'Script mismatch')
    print('PASS',len(files),'files,',len(voices),'voiced INFO records, all 64 unmodified 0.2.4 assets identical.')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    opts=parser.parse_args()
    original=baseline()
    lib=catalogue()
    if not opts.verify:
        merged=dict(original)
        merged[PLUGIN]=(DATA/PLUGIN).read_bytes()
        merged[SEQ]=(DATA/SEQ).read_bytes()
        for t in ['NivD1Controller','NivD1Player',frag(0),*map(frag,LIVE)]:
            rel='Scripts/'+t+'.pex'
            merged[rel]=(DATA/rel).read_bytes()
        for n in LIVE:merged[voice_path(n)]=lib['by-line-id/'+D[n]['LineID']+'.fuz']
        verify_files(merged,original,lib)
        save(FULL,merged)
        save(LIB,lib)
        (ROOT/'files.sha256').write_text(''.join(sha(merged[k])+'  '+k+'\n' for k in sorted(merged)),encoding='ascii',newline='\n')
        (ROOT/'SHA256SUMS').write_text(''.join(checksum(k)+'  '+k+'\n' for k in (FULL,LIB,DEMO)),encoding='ascii',newline='\n')
    for line in (ROOT/'SHA256SUMS').read_text().splitlines():
        h,n=line.split('  ',1)
        require(h==checksum(n),'Artifact mismatch '+n)
    with ZipFile(DIST/LIB) as z:
        require(z.namelist()==sorted(lib) and all(z.read(k)==v for k,v in lib.items()),'Library readback')
    with ZipFile(DIST/FULL) as z:
        files={k:z.read(k) for k in z.namelist()}
        require(len(files)==len(z.namelist()),'Duplicate file')
        require({k:sha(v) for k,v in files.items()}=={n:h for h,n in (line.split('  ',1) for line in (ROOT/'files.sha256').read_text().splitlines())},'Manifest')
        verify_files(files,original,lib)
if __name__=='__main__':main()
