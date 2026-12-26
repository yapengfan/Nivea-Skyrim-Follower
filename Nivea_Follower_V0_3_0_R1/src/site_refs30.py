"""Read-only Nivea01Test name, door and dry NAVM checks. Runtime pathfinding still needs play testing."""
from pathlib import Path
from collections import defaultdict
import csv, argparse, sys, mmap, zlib, struct
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'r1/vendor'))
from esp import name,fields,I

import re,math,json
from collections import deque
# All records below are Skyrim.esm local IDs. Child records are intentionally
# read under WRLD and CELL as well as the corresponding top-level groups.
IDS = {
    0x3C,0x1A26F,0x165A3,0x13A7F,0x1605E,0x18A50,0x1F86D,0x1F871,0x20065,0xC2EED,
    0x1A274,0x1A276,0x8ED4,0x8EB5,0x8F15,0x8E78,0x8E79,0x8E98,0x8E97,0x1773A,
    0xC2EEC,0x16072,0x1A6F4,0x13D41,0x17636,0x1A704,0x102F40,0x102F41,0x102F4E,0x102F4F,
    0x97576,0x103618,0x1689A,0x3C06D,0x664BF,0xFEAE7,0x10CD66,0xC9064,0xDCDE4,0x5A193,0x5A196,
    0x8EB6,0x8ED5,0x8EB7,0x8EF7,0x8EF6,0x8ED6,0x8ED7,0x8F16,0x10377B,0x168CE,0x168D4,
    0x168D5,0xF6ED6,0x10362F,0x1035FC,0x2D339,0x9C8BC,0xE662F,0xE6633,0x6CFA0,0x6CF9F,
    0x84963,0x84964,0x84965,0x84966,0x68A22,0xC2EEB,0xECBF6,0xECBF3,0x10362C,0xECBF4,
    0x97575,0x103613,0x103612,0x8EF4,0x8EF5,0x8F14,0x8F13,
}
TYPES = {b'WRLD',b'CELL',b'NAVM',b'REFR',b'ACHR',b'LCTN'}
def lines(path):
    return [line.strip() for line in path.read_text(encoding='utf-8-sig').splitlines() if line.strip() and not line.startswith('#')]
def active(root):
    prof = root/'profiles/Nivea01Test'
    base = root/'StockGame'
    paths = [root/'overwrite']+[root/'mods'/n[1:] for n in lines(prof/'modlist.txt') if n.startswith('+')]+[base/'Data']
    files={}
    for folder in paths:
        if folder.is_dir():
            for f in folder.iterdir():
                if f.suffix.casefold() in ('.esm','.esp','.esl') and f.is_file():
                    files.setdefault(f.name.casefold(),f)
    frozen=['Skyrim.esm','Update.esm','Dawnguard.esm','HearthFires.esm','Dragonborn.esm']+lines(base/'Skyrim.ccc')
    load=lines(prof/'loadorder.txt')
    enabled={n.casefold() for n in frozen if n.casefold() in files}
    enabled.update(n[1:].casefold() for n in lines(prof/'plugins.txt') if n.startswith('*'))
    ordered=[n.casefold() for n in load if n.casefold() in enabled]
    assert set(ordered)==enabled and len(ordered)==len(enabled), sorted(enabled-set(ordered))
    return [files[n] for n in ordered]

def overrides(path):
    with path.open('rb') as stream, mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ) as data:
        assert data[:4]==b'TES4',path
        start=24+I(data,4)
        masters=[v.rstrip(b'\0').lower() for k,v in fields(data[24:start]) if k=='MAST']
        if path.name.casefold()=='skyrim.esm':offset=0
        elif b'skyrim.esm' in masters:offset=masters.index(b'skyrim.esm')
        else:return
        p=start
        while p<len(data):
            t,size,flags,fid=struct.unpack_from('<4sIII',data,p)
            if t==b'GRUP':
                assert size>=24 and p+size<=len(data),path
                if fid==0 and data[p+8:p+12] not in TYPES:p+=size
                else:p+=24
                continue
            p+=24
            if fid>>24==offset and (fid & 0xffffff) in IDS and t in TYPES:
                blob=data[p:p+size]
                if flags & 0x40000:blob=zlib.decompress(blob[4:])
                yield fid&0xffffff,t.decode(),flags,blob
            p+=size
        assert p==len(data),path


def effective_strings(root):
    prof=root/'profiles/Nivea01Test'
    raw=(prof/'Skyrim.ini').read_text(encoding='utf-8-sig',errors='replace')
    language=re.search(r'(?im)^\s*sLanguage\s*=\s*(\w+)',raw)[1].lower()
    folders=[root/'overwrite']+[root/'mods'/n[1:] for n in lines(prof/'modlist.txt') if n.startswith('+')]+[root/'StockGame/Data']
    leaf='Strings/Skyrim_'+language+'.strings'
    path=next(p/leaf for p in folders if (p/leaf).is_file())
    b=path.read_bytes()
    start=8+8*I(b)
    offsets={i:start+offset for i,offset in struct.iter_unpack('<II',b[8:start])}
    def lookup(i):
        p=offsets[i]
        return b[p:b.index(b'\0',p)].decode('utf-8')
    return lookup,path.relative_to(root).as_posix()

def xyz(blob):
    return struct.unpack_from('<3f',blob)

def fmt(point):
    return ' '.join(str(round(v)) for v in point)

def dry_graph(objects,level):
    # Use reciprocal adjacency, including external triangle references across cells.
    # Reject links with traversal markers and all triangles with a low vertex.
    skip=[xyz(objects[k]['DATA']) for k in (0x9C8BC,0xE662F,0xE6633,0x6CFA0,0x6CF9F,0x84963,0x84964,0x84965,0x84966)]
    candidate=defaultdict(set)
    coords={}
    counts={}
    for k in sorted(objects):
        if 'NVNM' not in objects[k]:continue
        raw=objects[k]['NVNM']
        assert I(raw)==12,(k,'unexpected NAVM version')
        n=I(raw,16)
        at=20+n*12
        verts=list(struct.iter_unpack('<3f',raw[20:at]))
        end=at+4+16*I(raw,at)
        tris=list(struct.iter_unpack('<3H3hHH',raw[at+4:end]))
        external=list(struct.iter_unpack('<IIH',raw[end+4:end+4+10*I(raw,end)]))
        counts[k]=(len(verts),len(tris))
        for idx,row in enumerate(tris):
            pts=[verts[v] for v in row[:3]]
            if row[6]&0x200 or min(q[2] for q in pts)<=level+10:continue
            mid=tuple(sum(v)/3 for v in zip(*pts))
            if any(math.dist(mid[:2],p[:2])<900 for p in skip):continue
            here=(k,idx)
            coords[here]=mid
            for j,edge in enumerate(row[3:6]):
                if edge<0:continue
                if row[6] & (1<<j):
                    marker,nav,tri=external[edge]
                    if marker:continue
                    target=nav,tri
                else:
                    assert edge<len(tris)
                    target=k,edge
                candidate[here].add(target)
    links={k:sorted(j for j in a if k in candidate.get(j,())) for k,a in candidate.items()}
    return coords,links,counts

def walk(links,start,target):
    q=deque([start])
    prev={start:None}
    while q:
        p=q.popleft()
        if p==target:
            path=[]
            while p is not None:
                path.append(p)
                p=prev[p]
            return path[::-1]
        for n in links[p]:
            if n not in prev:
                prev[n]=p
                q.append(n)
    raise RuntimeError(f'No dry reciprocal triangle chain {start} -> {target}')

SAMPLES={
    'WH':(0xDCDE4,374), 'WH-alt':(0x5A196,4),
    'WPOST':(0xC9064,153), 'WPOST-alt':(0x664BF,226),
    'DPOST':(0x10CD66,3), 'DPOST-alt':(0x103618,19),
    'BEACH/ROCK':(0x102F4F,100), 'BEACH/ROCK-alt':(0x102F4E,208),
    'RUIN':(0x97576,516), 'RUIN-alt':(0x97576,112),
}
def main(root):
    sites=json.loads((ROOT/'data/handoff/quest.json').read_text(encoding='utf-8'))['places']
    assert [s['id'] for s in sites]==['WH','WPOST','TRIP','DPOST','BEACH','RUIN','ROCK']
    files=active(root)
    lookup,source=effective_strings(root)
    hits=defaultdict(list)
    for path in files:
        for k,t,f,b in overrides(path):hits[k].append((path.name,t,f,b))
    assert set(hits)==IDS, sorted(IDS-set(hits))
    assert all(not(h[-1][2]&0x20) for h in hits.values()),'Deleted reference or mesh'
    objects={k:dict(fields(h[-1][3])) for k,h in hits.items()}
    for left,right in [(0x16072,0x1A6F4),(0x13D41,0x17636)]:
        assert I(objects[left]['XTEL'])==right and I(objects[right]['XTEL'])==left
    sea=struct.unpack_from('<ff',objects[0x3C]['DNAM'])[1]
    assert sea==-14000
    for k in (0x8E97,0x8E98):
        assert struct.unpack('<f',objects[k]['XCLW'])[0]>1e30
    coords,links,counts=dry_graph(objects,sea)
    samples=defaultdict(list)
    for tag,(k,i) in SAMPLES.items():samples[k].append(tag)
    evidence=defaultdict(list)
    for src,dst in [('DPOST-alt','BEACH/ROCK'),('BEACH/ROCK','BEACH/ROCK-alt'),
                    ('DPOST-alt','RUIN'),('RUIN','RUIN-alt')]:
        path=walk(links,SAMPLES[src],SAMPLES[dst])
        evidence[SAMPLES[dst][0]].append(f'from {src} dry triangles={len(path)}')
        print(src,'->',dst,'dry reciprocal triangles',len(path))
    rows=[]
    for k,h in sorted(hits.items()):
        filename,t,flags,blob=h[-1]
        a=objects[k]
        label=''
        second=other=''
        pos=''
        target=''
        if 'FULL' in a:
            if filename.casefold()=='skyrim.esm':
                label=lookup(I(a['FULL']))
                evidence[k].append(source)
            else:
                assert a['FULL'][-1]==0
                label=a['FULL'].rstrip(b'\0').decode('utf-8')
        if t in ('REFR','ACHR'):
            pos=fmt(xyz(a['DATA']))
            target=f"{I(a['NAME']):06X}"
            if 'XTEL' in a:evidence[k].append(f"door -> {I(a['XTEL']):06X}")
        if t=='CELL':
            if 'XCLC' in a:evidence[k].append('grid=%d,%d'%struct.unpack_from('<ii',a['XCLC']))
            if 'XLCN' in a:target=f"{I(a['XLCN']):06X}"
        if k==0x3C:evidence[k].append('world water='+str(sea))
        if t=='NAVM':
            evidence[k].append('vertices=%d triangles=%d'%counts[k])
            if k in samples:
                tag=samples[k][0]
                pos=fmt(coords[SAMPLES[tag]])
                if len(samples[k])==2:
                    second=samples[k][1]
                    other=fmt(coords[SAMPLES[second]])
                for tname in samples[k]:
                    evidence[k].append(tname+' triangle[0..]='+str(SAMPLES[tname][1]))
        rows.append([f'{k:06X}',t,name(blob),label,filename,target,samples.get(k,[''])[0],pos,second,other,
                     f'{flags:08X}',' | '.join(evidence[k]),' > '.join(r[0] for r in h)])
    with (ROOT/'qa/site_refs30.tsv').open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out,delimiter='\t',lineterminator='\n')
        writer.writerow(('ID','Kind','EditorID','DisplayText','WinningPlugin','BaseOrLocation','Site','Coordinates','Site2','Coordinates2','Flags','Evidence','PluginHistory'))
        writer.writerows(rows)
    print(len(files),'enabled files,',len(hits),'anchors,',len(counts),'NAVM,',len(SAMPLES),'samples,',source)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mo',type=Path)
    main(parser.parse_args().mo)
