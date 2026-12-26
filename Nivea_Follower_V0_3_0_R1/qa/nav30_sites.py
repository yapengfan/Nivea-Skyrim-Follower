"""R1 navigation evidence. Pass an MO2 root to read Nivea01Test and refresh this
report. Omit it to verify only the bundled JSON, with no installation required.
"""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT/'qa/nav30_sites.json'
sys.path.insert(0, str(ROOT/'src'))
import site_refs30 as sites
from esp import fields, I

# Existing exterior references (or the planned shore point), expected base,
# position, containing dry triangle, site centre and radius from q30sites.inc.
TARGETS = {
    'WPOST': (0x1A6F4, 0x252C7, (25725.068, -7631.204, -3189.469),
              (0x664BF,239), (25725,-7631,760)),
    'DPOST': (0x31805, 0x3B, (29344.420, 102538.461, -13302.932),
              (0x3C06D,103), (29358,102030,750)),
    'RUIN': (0xC2EEB, 0x34, (18336.381, 91466.805, -11901.898),
             (0x97576,613), (18219,91471,820)),
    'BEACH/ROCK': (None, 0x3B, (24682.667, 109546.667, -13807.667),
                   (0x102F4F,100), (24683,109547,880)),
}
BASES = {0x252C7:('DOOR','WRDragonDoor01'), 0x34:('STAT','XMarkerHeading'), 0x3B:('STAT','XMarker')}
BOUNDARY = ('Static evidence only. Shore is a planned XMarker position. Runtime alias filling, '
            'collision, AI pathfinding, quest tracking, map and compass require in-game checks.')

def require(ok, message):
    if not ok:
        raise ValueError(message)

def fid(n):
    return f'{n:08X}'

def triangle(raw, index):
    start = 20 + 12*I(raw,16)
    require(index < I(raw,start), 'NAVM index out of range')
    ids = struct.unpack_from('<3H', raw, start+4+index*16)
    return [list(struct.unpack_from('<3f',raw,20+12*i)) for i in ids]

def floor_z(pos, vertices):
    x,y,_ = pos
    (ax,ay,az),(bx,by,bz),(cx,cy,cz) = vertices
    det = (by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
    require(det != 0, 'Degenerate NAVM triangle')
    u = ((by-cy)*(x-cx)+(cx-bx)*(y-cy))/det
    v = ((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/det
    require(min(u,v,1-u-v) >= -1e-6, 'Target XY outside NAVM triangle')
    return u*az + v*bz + (1-u-v)*cz

def collect(mo):
    files = sites.active(mo)
    hits = defaultdict(list)
    with patch.object(sites,'IDS',sites.IDS | set(BASES) | {0x31805}), \
         patch.object(sites,'TYPES',sites.TYPES | {b'DOOR',b'STAT'}):
        for file in files:
            for key,kind,flags,blob in sites.overrides(file):
                hits[key].append((file.name,kind,flags,blob))
    def record(key):
        chain = hits[key]
        plugin,kind,flags,_ = chain[-1]
        return dict(id=fid(key),kind=kind,flags=fid(flags),winner=plugin,chain=[r[0] for r in chain])
    objects = {k:dict(fields(h[-1][3])) for k,h in hits.items()}
    sea = struct.unpack_from('<f',objects[0x3C]['DNAM'],4)[0]
    require(struct.unpack_from('<f',objects[0x8E97]['XCLW'])[0]>1e30, 'Local shore water override')
    _,links,counts = sites.dry_graph(objects,sea)
    data = dict(profile='Nivea01Test',plugins=len(files),sea=sea,checked_meshes=len(counts),
                sites={},meshes={},limits=BOUNDARY)
    for tag,(ref,base,point,end,_) in TARGETS.items():
        source = 'WPOST-alt' if tag=='WPOST' else 'DPOST-alt'
        route = sites.walk(links,sites.SAMPLES[source],end)
        reference = None
        if ref is not None:
            obj = objects[ref]
            point = sites.xyz(obj['DATA'])
            reference = dict(record(ref),base=fid(I(obj['NAME'])),enable_parent='XESP' in obj,
                             editor=obj.get('EDID',b'').rstrip(b'\0').decode())
            if tag=='WPOST':
                require(I(obj['XTEL'])==0x16072 and I(objects[0x16072]['XTEL'])==ref,
                        'Bannered Mare door pair changed')
                reference['return_door'] = fid(0x16072)
        vertices = triangle(objects[end[0]]['NVNM'],end[1])
        low = min(p[2] for k,i in route for p in triangle(objects[k]['NVNM'],i))
        for k,i in route:
            if fid(k) not in data['meshes']:
                data['meshes'][fid(k)] = dict(record(k),world=fid(I(objects[k]['NVNM'],8)),triangles=counts[k][1])
        data['sites'][tag] = dict(
            reference=reference,base=dict(record(base),editor=objects[base]['EDID'].rstrip(b'\0').decode()),
            position=list(point),vertices=vertices,ground_z=round(floor_z(point,vertices),4),
            start=source,dry_triangles=len(route),min_vertex_z=low,
            path=[f'{fid(k)}:{i}' for k,i in route])
    return data

def check_record(row,key,kind):
    require(row['id']==fid(key) and row['kind']==kind and not int(row['flags'],16)&0x20, fid(key))
    require(row['chain'][0]=='Skyrim.esm' and row['chain'][-1]==row['winner'] and
            all(not any(c in p for c in '/\\:') for p in row['chain']), 'Invalid plugin chain')

def validate(data):
    require(data['profile']=='Nivea01Test' and data['plugins']>0 and data['sea']==-14000 and
            set(data['sites'])==set(TARGETS) and data['limits']==BOUNDARY, 'Unexpected scope')
    for tag,(ref,base,expected,end,(x,y,r)) in TARGETS.items():
        item = data['sites'][tag]
        kind,editor = BASES[base]
        check_record(item['base'],base,kind)
        require(item['base']['editor']==editor, tag+' base')
        obj = item['reference']
        if ref is not None:
            check_record(obj,ref,'REFR')
            require(int(obj['flags'],16)&0xC00==0x400 and not obj['enable_parent'] and
                    obj['base']==fid(base), tag+' unavailable or changed reference')
            if tag=='DPOST':
                require(obj['editor']=='DawnstarOutsideWindpeakMarker',tag+' marker')
            if tag=='WPOST':
                require(obj['return_door']==fid(0x16072),tag+' door')
        else:
            require(obj is None,'Shore has no vanilla reference')
        pos = item['position']
        ground = floor_z(pos,item['vertices'])
        require(math.dist(pos,expected)<0.01 and math.dist(pos[:2],(x,y))<=r and
                abs(ground-item['ground_z'])<0.001 and abs(pos[2]-ground)<32,tag+' coordinates')
        if ref is None:
            require(abs(pos[2]-ground-3)<0.01 and data['sea']+12<ground<=-13420,'Shore height')
        path = [(int(a,16),int(b)) for a,b in (step.split(':') for step in item['path'])]
        source = 'WPOST-alt' if tag=='WPOST' else 'DPOST-alt'
        require(item['start']==source and path[0]==sites.SAMPLES[source] and path[-1]==end and
                len(path)==len(set(path))==item['dry_triangles'] and item['min_vertex_z']>data['sea']+10,
                tag+' dry path')
        for k,i in path:
            mesh = data['meshes'][fid(k)]
            check_record(mesh,k,'NAVM')
            require(mesh['world']==fid(0x1A26F if tag=='WPOST' else 0x3C) and
                    0<=i<mesh['triangles'],tag+' invalid mesh or triangle')
    return ', '.join(f"{tag}={row['dry_triangles']}" for tag,row in data['sites'].items())

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,allow_nan=False).encode()).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mo',nargs='?',type=Path)
    mo = parser.parse_args().mo
    if mo:
        data = collect(mo)
        validate(data)
        data['sha256'] = digest(data)
        REPORT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    data = json.loads(REPORT.read_text(encoding='utf-8'))
    require(data.pop('sha256')==digest(data),'Changed navigation cache')
    print('Live scan' if mo else 'Cached evidence',data['plugins'],'plugins, dry triangles:',validate(data))

if __name__=='__main__':
    main()
