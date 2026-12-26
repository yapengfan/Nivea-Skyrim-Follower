"""Map the V6.8 nacre channels to the R1 skinned tail by face incidence.
Run tail68_extract.py in the donor first. PORT, MOD and SOURCE68 are local paths.
Output is UV per triangle corner, using Blender's upward V.
"""
from pathlib import Path
import os, sys, numpy as np, pickle, subprocess, struct, json
from hashlib import sha256
root=Path(__file__).resolve().parents[1]
port=Path(os.environ['PORT'])
sys.path[:0]=[str(port/d) for d in ('deps','local17','lib/io_scene_nifly')]
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt
from pyn.pynifly import NifFile
NifFile.Load(str(port/'lib/io_scene_nifly/NiflyDLL.dll'))
work=root/'work'
dest=root/'Data/textures/Nivea01'
dest.mkdir(exist_ok=True,parents=True)
v68=Path(os.environ.get('SOURCE68',os.environ.get('V','')))
game=Path(os.environ['MOD'])/'meshes/Nivea01/Nivea.nif'
nf=NifFile(str(game))
h=next(q for q in nf.shapes if q.name=='Niv05_silk')
T=np.asarray(h.tris)
V=np.asarray(h.verts)
source=np.load(work/'tail_source.npz')
donor,uv,field=source['ids'],source['uv'],source['field']
with (port/'silk.p').open('rb') as stream:
    _,_,_,loops,tri=next(q for q in pickle.load(stream) if q[0]=='Tail | scales')
old=np.array([c[0] for c in loops])[np.asarray(tri)]
np.testing.assert_array_equal(np.sort(old,1),np.sort(donor,1))
def incidences(t):
    links=[[] for _ in range(t.max()+1)]
    for f,face in enumerate(t):
        for i in face:links[i].append(f)
    return list(map(tuple,links))
weld=np.unique(V,axis=0,return_inverse=True)[1].ravel()
ix={key:i for i,key in enumerate(incidences(old))}
inc=incidences(weld[T])
assert len(ix)==len(inc)==len(set(inc))==1499
lookup=np.array([ix[k] for k in inc])[weld]
ids=lookup[T]
shifts=np.array([np.all(ids==np.roll(donor,k,axis=1),axis=1) for k in range(3)])
assert shifts.shape==(3,2978) and np.all(shifts.sum(0)==1)
uv=np.stack([np.roll(uv,k,axis=1) for k in range(3)])[shifts.argmax(0),np.arange(len(T))]
def det(a):return np.linalg.det(a[:,1:]-a[:,:1])
f=field[ids]
flat=(f.max(1)==0)
assert (det(uv)[~flat]>0).all()
# Inactive blade and tip faces use unpatterned ivory; give them their own
# non-overlapping tiny UV triangles above the last row of patterned scales.
i=np.arange(flat.sum())
base=np.column_stack((.015+.030*(i%32),.915+.0055*(i//32)))
uv[flat]=base[:,None,:]+np.array([[0.,0.],[.018,0.],[0.,.004]])
# Match the binary16 storage of Skyrim SE. Shift only a single corner when
# a narrow face would otherwise collapse or reverse after quantization.
def rounded(u):
    a=u.copy()
    a[...,1]=1.-a[...,1]
    a=a.astype('f2').astype(float)
    a[...,1]=1.-a[...,1]
    return a
new=rounded(uv)
bad=np.where(det(new)<1.e-8)[0]
for i in bad:
    off=np.arange(-4,5)
    grid=np.array(np.meshgrid(off,off)).reshape(2,-1).T/4096
    cand=np.tile(new[i],(3,len(grid),1,1))
    for j in range(3):cand[j,:,j]=uv[i,j]+grid
    cand=rounded(cand.reshape(-1,3,2))
    cost=np.sum(((cand-uv[i])*[2048,4096])**2,axis=(1,2))
    cost[det(cand)<1.e-8]=np.inf
    assert np.isfinite(cost.min())
    new[i]=cand[cost.argmin()]
assert np.min(det(new))>0
np.save(work/'tail_uv.npy',new)
print('UV ready',new.shape,'flat',flat.sum(),'repaired',len(bad),'unique corners',len(np.unique(np.c_[T.ravel(),new.reshape(-1,2)],axis=0)),flush=True)
# Rasterize the original point mask. Along the seam U wraps periodically.
file=v68/'textures/tail_pearl56.png'
assert sha256(file.read_bytes()).hexdigest()=='26b202fbde172cc0fb05f62883298840b42de95873ed58b17af005e73175b0fa'
raw=np.asarray(Image.open(file)).astype('f')/255.
H,W,_=raw.shape
assert (H,W)==(4096,2048)
mask=np.full((H,W),-1,dtype='f')
samples=0
for tex,values in zip(new[~flat],f[~flat]):
    p=tex*[W,-H]+[-.5,H-.5]
    x0,y0=np.floor(p.min(0)).astype(int)
    x1,y1=np.ceil(p.max(0)).astype(int)
    y,x=np.ogrid[y0:y1+1,x0:x1+1]
    a,b=np.linalg.inv(p[1:]-p[0]).T
    u=a[0]*(x-p[0,0])+a[1]*(y-p[0,1])
    v=b[0]*(x-p[0,0])+b[1]*(y-p[0,1])
    yy,xx=np.nonzero((u>=0)&(v>=0)&(u+v<=1))
    if not len(yy):continue
    samples+=1
    ff=values[0]+u[yy,xx]*(values[1]-values[0])+v[yy,xx]*(values[2]-values[0])
    sl=(yy+y0,(xx+x0)%W)
    mask[sl]=np.maximum(mask[sl],ff)
# Dilate only the scalar coverage. Pattern and relief are already periodic.
coverage=float((mask>=0).mean())
a=np.pad(mask,((0,0),(32,32)),mode='wrap')
dist,ix=distance_transform_edt(a<0,return_indices=True)
m=np.where(dist<=28,a[ix[0],ix[1]],0)[:,32:-32]
del dist,ix,a,mask
m=gaussian_filter(m,1.05,mode='wrap').astype('f')
pigment=.708+m*(raw[:,:,0]-.708)
height=.5+m*(raw[:,:,1]-.5)
gloss=raw[:,:,2];coat=raw[:,:,3]
# Recreate the 560 ramp, then match exposure to the existing silver silk.
stops=[.012,.585,.965]
pal=np.array([[.257,.189,.381],[.727,.669,.882],[1.,.989,1.]])
col=np.stack([np.interp(pigment,stops,row).astype('f') for row in pal.T],-1)
rgb=255*(1.055*np.power(col,1./2.4)-.055)
rgb*=np.array([.915,.906,.902],dtype='f')
# Derive tangent normals in DirectX orientation. More physical texels fit
# around U than along V. Preserve the tiny ridges without harsh black creases.
filt=gaussian_filter(height,.85,mode='wrap')
dx=(np.roll(filt,-1,axis=1)-np.roll(filt,1,axis=1))*1.80
dy=np.gradient(filt,axis=0)*2.65
inv=127./np.sqrt(1.+dx*dx+dy*dy)
spec=np.clip(94.+m*(142.*(gloss-.44)+68.*(coat-.16)),36.,184.)
normal=np.stack([128.-dx*inv,128.-dy*inv,128.+inv,spec],axis=-1)
report={'mesh':h.name,'triangles':len(T),'welded_points':len(inc),'smooth_faces':int(flat.sum()),'patterned_faces':int((~flat).sum()),'rasterized_centres':samples,'half_uv_fixes':len(bad),'min_oriented_double_area':float(det(new).min()),'coverage':coverage,'dds':{}}
for tag,pix in [('tail68',rgb),('tail68_n',normal)]:
    png=work/(tag+'.png')
    Image.fromarray(np.uint8(np.rint(np.clip(pix,0,255)))).save(png,compress_level=1)
    subprocess.run([str(port/'texconv.exe'),'-y','-l','--ignore-srgb','-m','0','-wrap','-sepalpha','-f','BC7_UNORM','-bc','q','-o',str(dest),str(png)],check=True)
    out=dest/(tag+'.dds')
    blob=out.read_bytes()
    assert blob[:4]==b'DDS ' and struct.unpack_from('<II',blob,12)==(H,W) and struct.unpack_from('<I',blob,28)[0]==13 and struct.unpack_from('<I',blob,128)[0]==98
    assert len(blob)==148+sum(((max(1,W>>n)+3)//4)*((max(1,H>>n)+3)//4)*16 for n in range(13))
    result=np.array(Image.open(out).convert('RGBA'))
    pos=new.mean(1)*[W,-H]+[0,H]
    s=result[pos[:,1].astype(int),pos[:,0].astype(int)%W]
    report['dds'][tag]=dict(bytes=len(blob),mips=13,sha256=sha256(blob).hexdigest(),mean=np.round(s.mean(0),2).tolist(),percentiles=np.round(np.quantile(s,[.05,.95],axis=0),2).tolist())
    if tag.endswith('_n'):
        assert s[:,2].min()>174 and 50<s[:,3].mean()<156
    else:assert s[:,3].min()>248 and 173<s[:,0].mean()<234
(work/'tail_report.json').write_text(json.dumps(report,indent=2))
print(report)
