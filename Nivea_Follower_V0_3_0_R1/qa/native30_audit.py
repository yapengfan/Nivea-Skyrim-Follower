"""Probe local master data and mesh paths without deploying to a profile.
Pass the MO2 root, or omit it to check an existing report independently of Skyrim.
"""
from pathlib import Path
from collections import defaultdict
import json, mmap, struct, sys
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import site_refs30 as sites
from native30 import MODEL, ART
from esp import I,fields,records,P,U,name
REPORT=ROOT/'qa/native30_refs.json'
LOW='meshes\\'+MODEL.lower()
HIGH=r'meshes\clutter\books\book01\character assets\journalbasic.nif'

def bsa_paths(p):
    # Skyrim SE BSA v105 uses 24-byte folder records and a trailing filename table.
    with p.open('rb') as stream,mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ) as b:
        head,ver,first,flags,folders,count,n1,n2,types=struct.unpack_from('<4s8I',b,0)
        assert head==b'BSA\0' and ver==105 and flags&3==3
        pos=first+24*folders
        entries=[]
        for i in range(folders):
            n=I(b,first+24*i+8)
            length=b[pos]
            parent=b[pos+1:pos+length].decode('ascii')
            pos+=1+length
            for j in range(n):
                size,offset=I(b,pos+8)&0x3FFFFFFF,I(b,pos+12)
                entries.append((parent,size,offset))
                pos+=16
        names=b[pos:pos+n2].rstrip(b'\0').split(b'\0')
        assert len(entries)==len(names)==count
        for filename,(folder,size,offset) in zip(names,entries):
            full=(folder+'\\'+filename.decode('ascii')).lower()
            if full in (LOW,HIGH):
                assert size>0 and pos+n2<=offset<=len(b)-size
                yield full,dict(archive=p.name,size=size,offset=offset)

def scan(mo):
    files=sites.active(mo)
    hits=defaultdict(list)
    with patch.object(sites,'IDS',{0x937A2,ART,0x19514}),patch.object(sites,'TYPES',{b'KYWD',b'STAT',b'BOOK'}):
        for file in files:
            for fid,tag,status,payload in sites.overrides(file):
                props=dict(fields(payload))
                hits[f'{fid:06X}'].append(dict(plugin=file.name,type=tag,deleted=bool(status&32),edid=name(payload),
                    mesh=props.get('MODL',b'').rstrip(b'\0').decode('ascii'),art=I(props['INAM']) if 'INAM' in props else None))
    base=mo/'StockGame/Data'
    folders=[mo/'overwrite']+[mo/'mods'/x[1:] for x in sites.lines(mo/'profiles/Nivea01Test/modlist.txt') if x.startswith('+')]+[base]
    paths={a:row for j in (0,1) for a,row in bsa_paths(base/f'Skyrim - Meshes{j}.bsa')}
    for path in paths:paths[path]['loose']=[f.name for f in folders if (f/path).is_file()]
    merged=0
    examples=defaultdict(list)
    script_hits=[]
    with (base/'Skyrim.esm').open('rb') as stream,mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ) as b:
        for tag,fid,flags,d,parents in records(b,choose={'DIAL','QUST','BOOK','MESG'}):
            def note(k):examples[k].append(f'{fid:06X}')
            if tag in ('QUST','BOOK','MESG'):
                rows=list(fields(d))
                a=dict(rows)
                if tag=='QUST':
                    if a['DNAM']==P('HBBII',256,30,0,0,8):note('journal_flags')
                    if not a['DNAM'][0]&1 and a['DNAM'][1]&1 and a['DNAM'][8]==8 and ('QSDT',b'\x01') in rows:note('sidequest_completion')
                    if 'QOBJ' in a and 'QSTA' not in a:note('unmarked_objectives')
                    if 'QOBJ' in a and 'ALST' not in a and 'ALLS' not in a:note('no_alias_objectives')
                if tag=='BOOK':
                    if a.get('MODL',b'').lower()==MODEL.lower().encode()+b'\0' and a.get('INAM')==U(ART):note('journal_model')
                    if a.get('DATA')==P('BBHiIf',0,0,0,-1,0,0.0) and 'DESC' in a:note('book_data')
                if tag=='MESG':
                    tags=[k for k,v in rows]
                    n=tags.count('ITXT')
                    if n in (2,3) and tags==['EDID','DESC','INAM','DNAM']+['ITXT']*n and a['DNAM']==U(1) and a['INAM']==U(0):note(f'buttons_{n}')
            if tag!='INFO':continue
            a=dict(fields(d))
            vm=a.get('VMAD',b'')
            if b'Fragment_' not in vm:continue
            enabled=a.get('ENAM',b'\0')[0]&64
            if enabled and 'TCLT' in a and 'DNAM' in a:merged+=1
            if vm[8:8+int.from_bytes(vm[6:8],'little')]==b'TIF__0002E11A':
                script_hits.append(f'{fid:06X}')
    return dict(profile='Nivea01Test',enabled=len(files),book_source='Skyrim.esm only; the quest never edits DB07Journal',
                references=hits,models=paths,examples={k:dict(count=len(v),records=v[:2]) for k,v in examples.items()},
                vanilla_invisible_DNAM_TCLT_fragment=merged,vanilla_shared_TIF_0002E11A=script_hits,game=False)

def check(data):
    ref=data['references']
    assert ref['019514'][0]['mesh'].lower()==MODEL.lower() and ref['019514'][0]['art']==ART
    assert 'meshes\\'+ref['0B7E3D'][-1]['mesh'].lower()==HIGH and ref['0B7E3D'][-1]['type']=='STAT' and not ref['0B7E3D'][-1]['deleted']
    assert ref['0937A2'][-1]['edid']=='VendorItemBook' and ref['0937A2'][-1]['type']=='KYWD' and not ref['0937A2'][-1]['deleted']
    assert set(data['models'])=={LOW,HIGH}
    assert data['vanilla_invisible_DNAM_TCLT_fragment']>0 and len(data['vanilla_shared_TIF_0002E11A'])>1
    assert data['game'] is False
    assert len(data['examples'])==8 and all(v['count']>0 for v in data['examples'].values())
    print('PASS',data['enabled'],'active plugins, book model, journal art, book keyword and vanilla dialogue patterns')
if __name__=='__main__':
    if len(sys.argv)==2:
        data=scan(Path(sys.argv[1]))
        check(data)
        REPORT.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')
    else:check(json.loads(REPORT.read_text(encoding='utf-8')))
