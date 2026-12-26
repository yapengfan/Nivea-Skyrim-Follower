"""Remove only the V6.2.1 retired garter relief from the pinned SSE R1.
Resolve the two source polygons groups by original loop connectivity, then
identify the game triangles in both skin partitions by unique half-UV triplets.
The carrier skin must exist behind every sampled point before exporting indices.
"""
from skin68 import nf,root
from pathlib import Path
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from collections import Counter
import pickle,json,os,numpy as np

port=Path(os.environ['PORT'])
s54=Path(os.environ['S54'])
change=port.parents[1]/'outputs/Nivea_V6_2_1/checks/changes621.json'
retired=json.loads(change.read_text(encoding='utf8'))['garter_overlay_faces']
def comp(t):
    # Connect only across manifold edges, as in garter621.py. With per-loop
    # indices this joins only triangles belonging to the same source polygon.
    ij=t[:,[[0,1],[1,2],[2,0]]].reshape(-1,2).astype(np.int64)
    n=t.max()+1
    k=ij.min(1)*n+ij.max(1)
    counts=np.unique(k,return_counts=True)[1]
    idx=np.argsort(k)[np.repeat(counts==2,counts)].reshape(-1,2)//3
    return connected_components(coo_matrix((np.ones(len(idx)),idx.T),shape=(len(t),len(t))),directed=False)[1]
def signature(a):
    return tuple(sorted(map(tuple,a)))

with (port/'silk.p').open('rb') as file:
    name,verts,_,loops,source=pickle.load(file)[0]
assert name=='GPT_Body_Hair_Costume' and len(verts)==7022
source=np.asarray(source)
v0=np.array([a[0] for a in loops])
t0=v0[source]
polys=comp(source)
island=comp(t0)
overlay=np.zeros(len(t0),bool)
for seed,faces,count in [(1134,123,166),(1081,26,32)]:
    target=np.unique(island[(t0==seed).any(1)])
    assert len(target)==1
    part=island==target[0]
    assert part.sum()==count and len(np.unique(polys[part]))==faces
    overlay|=part
assert np.array_equal(np.unique(polys[overlay]),retired)
with (s54/'work/eye/source.p').open('rb') as file:
    _,ix,T,mi,ma,*_=pickle.load(file)[name]
assert np.array_equal(ix,v0)
assert ma[4].startswith('Skin | covered') and ma[12].startswith('Petal | Knee')
index=np.full(len(ix),-1)
index[T]=mi[:,None]
mat=index[source[:,0]]
assert np.all(mat[overlay]==4)
assert len(np.unique(polys[(mat==4)&~overlay]))==360
# These exact signatures are unique across all 12953 original body triangles.
uv=np.array([x[2] for x in loops])[source]*[1,-1]+[0,1]
uv=uv.astype('f2').astype(float)
ref={signature(a):i for i,a in enumerate(uv)}
assert len(ref)==len(source)
removed=[];skin=[];found=[];mats=[];result={}
for label,key,count in [(name,'Niv00_silk',196),('Shoe | pumps and calves','Niv00_pumps',2)]:
    h=next(s for s in nf.shapes if s.name==key)
    tri=np.asarray(h.tris);points=np.asarray(h.verts)[tri]
    ids=np.array([ref.get(signature(a),-1) for a in np.asarray(h.uvs)[tri]])
    remove=(ids>=0)&overlay[ids]
    assert remove.sum()==count
    found.extend(ids[remove])
    removed.extend(points[remove])
    keep=(ids>=0)&~remove&np.isin(mat[ids],[4,12])
    skin.extend(points[keep]);mats.extend(mat[ids[keep]])
    result[label]=tri[~remove].copy()
    print(key,'removed',count,'kept',len(result[label]))
assert np.array_equal(np.sort(found),np.flatnonzero(overlay))
removed=np.array(removed);skin=np.array(skin);mats=np.array(mats)
def check_rays(pts):
    # Radial projection through the right thigh, confined to the two skin materials.
    origin=pts*[0,0,1]+np.array([7.9,.2,0.])
    D=pts-origin;radius=np.linalg.norm(D,axis=1)
    D/=radius[:,None]
    A,B,C=skin.transpose(1,0,2)
    E,F=B-A,C-A
    h=np.cross(D[:,None,:],F);det=(E*h).sum(-1)
    t=origin[:,None,:]-A
    q=np.cross(t,E)
    with np.errstate(divide='ignore',invalid='ignore'):
        a=(t*h).sum(-1)/det;b=(D[:,None,:]*q).sum(-1)/det
        r=(F*q).sum(-1)/det
    mask=(a>=-1e-6)&(b>=-1e-6)&(a+b<=1.+1e-6)&(r>1)&(r<7)
    behind=radius[:,None]-r
    mask&=(behind>=-.0001)&(behind<=.75)
    assert mask.any(1).all(),'No retained leg surface under old relief'
    ix=np.argmin(np.where(mask,abs(behind),np.inf),axis=1)
    print('leg support',len(pts),dict(Counter(int(m) for m in mats[ix])),
          'maximum clearance',float(behind[np.arange(len(ix)),ix].max()))
check_rays(removed.mean(1))
check_rays(np.unique(removed.reshape(-1,3),axis=0))
np.savez(root/'work/leg68.npz',**result)
