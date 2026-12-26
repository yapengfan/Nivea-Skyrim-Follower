"""Project a clean thigh tint onto the exposed 4K leg panels. Only intersecting
BC7 blocks can change. Both original texture names are scoped to Nivea01."""
import garter68 as ga
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt,maximum_filter
from textiles import root,target,port
import os,subprocess,json
game=Path(os.environ['MOD'])/'textures/Nivea01'
def smooth(a,b,t):
 v=np.clip((t-a)/(b-a),0,1)
 return v*v*(3-2*v)
report={}
def repair(n,h,K):
 stem=Path(h.textures['Diffuse']).stem
 assert stem in ('silk','pumps')
 source=game/(stem+'.dds');dest=target/source.name
 v=np.array(h.verts)[K];uv=np.asarray(h.uvs)[K]
 ids=np.array([ga.ref.get(ga.signature(q),-1) for q in uv])
 sel=(ids>=0)&np.isin(ga.mat[ids],[4,12])&(v[:,:,0].mean(1)>0)&(v[:,:,1].max(1)>-.2)&(v[:,:,2].min(1)<60)
 im=np.array(Image.open(source).convert('RGB'))
 size=im.shape[0];assert size==im.shape[1]==4096
 # Reproject using the physical height across both game materials to avoid an
 # atlas seam. The original front-of-knee warmth is retained below the clasp.
 color=np.zeros_like(im);mask=np.zeros((size,size),dtype='f')
 for t,p in zip(uv[sel],v[sel]):
  t=t*size-.5;a=np.c_[t,np.ones(3)]
  if abs(np.linalg.det(a))<1.e-8:continue
  l,b=np.floor(t.min(0)).astype(int);r,d=np.ceil(t.max(0)).astype(int)
  y,x=np.mgrid[b:d+1,l:r+1]
  w=np.stack([x,y,np.ones_like(x)],axis=2)@np.linalg.inv(a);valid=w.min(2)>=-1.e-7
  y,x=y[valid],x[valid];X,Y,Z=(w[valid]@p).T
  fade=smooth(.35,2.35,Y)*smooth(38.45,41.45,Z)*smooth(58.,53.,Z)
  warm=smooth(52,39,Z);tint=smooth(1,5,Y)
  rgb=np.stack([156.+27*warm+4*tint,146.+24*warm+1*tint,151.+20*warm+1.5*tint],axis=1)
  color[y,x]=np.round(rgb).astype('u1');mask[y,x]=fade
 # Replicate the border by a few texels, respecting the original gutters.
 use=mask>0
 y,x=np.where(use)
 y0,x0=y.min()-5,x.min()-5;y1,x1=y.max()+6,x.max()+6
 box=np.s_[y0:y1,x0:x1]
 dist,idx=distance_transform_edt(~use[box],return_indices=True)
 near=(dist>0)&(dist<=2.1)
 q=tuple(idx[:,near])
 color[box][near]=color[box][q];mask[box][near]=mask[box][q]
 use=mask>0
 a=mask[use,None]
 im[use]=np.rint(im[use]*(1-a)+color[use]*a).astype('u1')
 path=root/'work'/(stem+'.png')
 Image.fromarray(im).save(path,compress_level=1)
 tmp=root/'work/recompress';tmp.mkdir(exist_ok=True)
 subprocess.run([str(port/'texconv.exe'),'-y','-l','--ignore-srgb','-f','BC7_UNORM','-bc','q','-o',str(tmp),str(path)],check=True,stdout=subprocess.DEVNULL)
 raw=bytearray(source.read_bytes());alt=(tmp/source.name).read_bytes()
 assert len(raw)==len(alt) and raw[128:132]==alt[128:132]
 off=148;edits=[];w=size
 for mip in range(13):
  side=max(1,w//4);s=(side,side,16)
  base=np.frombuffer(raw,'u1',side*side*16,off).reshape(s)
  new=np.frombuffer(alt,'u1',side*side*16,off).reshape(s)
  if w>=64:
   active=use.reshape(side,4,side,4).any((1,3))
   base[active]=new[active];edits.append(int(active.sum()))
   use=use.reshape(w//2,2,w//2,2).any((1,3))
  off+=side*side*16;w=max(1,w//2)
 assert off==len(raw)
 dest.write_bytes(raw)
 report[stem]={'target_faces':int(sel.sum()),'bc7_blocks_by_mip':edits,'upper_bound_changed_bytes':sum(edits)*16,'total_bytes':len(raw)}
for n,K in ga.result.items():
 h=next(h for h in ga.nf.shapes if h.name==('Niv00_silk' if n==ga.name else 'Niv00_pumps'))
 repair(n,h,K)
print(report)
(root/'reports/thigh.json').write_text(json.dumps(report,indent=2),encoding='utf8')
