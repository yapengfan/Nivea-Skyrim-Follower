"""Compile the donor textile channels and rebake the R1 hair atlas over folded ribbons."""
from pathlib import Path
import os,subprocess
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
root=Path(__file__).resolve().parents[1]
target=root/'Data/textures/Nivea01';target.mkdir(parents=True,exist_ok=True)
port=Path(os.environ['PORT'])
source=Path(os.environ['V'])/'textures'
def write(stem,data):
 src=root/'work'/(stem+'.png')
 Image.fromarray(np.clip(data+.5,0,255).astype('uint8')).save(src,compress_level=1)
 subprocess.run([str(port/'texconv.exe'),'-y','-l','--ignore-srgb','-f','BC7_UNORM','-bc','q','-o',str(target),str(src)],check=True,stdout=subprocess.DEVNULL)
def sample(im,uv):
 h,w,_=im.shape
 coord=[(1-uv[...,1])*h-.5,uv[...,0]*w-.5]
 return np.stack([map_coordinates(c,coord,order=1,mode='nearest') for c in im.transpose(2,0,1)],-1)
def relief(H,S,p):
 dy,dx=np.gradient(H)
 v=np.stack([-p*dx,-p*dy,np.ones_like(H)],-1)
 return np.dstack([127.5+127.5*v/np.linalg.norm(v,axis=-1,keepdims=True),S])
def tassels():
 # 630 input is packed dye, height, roughness and coverage. No blended alpha in-game.
 f=np.asarray(Image.open(source/'630_Tassel.png').convert('RGBA'),float)/255
 y,x=np.mgrid[0:512,0:1024]
 uv=np.stack([np.clip((x/1023-.012)/.976,0,1),1-np.clip((y/511-.012)/.976,0,1)],-1)
 a=sample(f,uv);d,h,r=a[:,:,:3].transpose(2,0,1)
 delta=65*(d-.73)+13*(h-.6)
 col=np.array([218,210,234])+delta[:,:,None]
 no=relief(h,38+90*(1-r),.84)
 # Keep the silver collars on a second panel separated from the dye by guard bands.
 q=Image.open(Path(os.environ['S54'])/'work/decode/bridal54.png').convert('RGB')
 z=Image.open(Path(os.environ['S54'])/'work/decode/bridal54_n.png').convert('RGBA')
 def lip(im):
  return np.asarray(im.crop((512,0,1024,512)).resize((1024,512),Image.Resampling.LANCZOS))
 write('tassel68',np.vstack([col,lip(q)]));write('tassel68_n',np.vstack([no,lip(z)]))
sheet=np.zeros((512,1024,3),float);sheet[:]=[217,210,229]
idx=0
def strips(n,h,m,T):
 global idx
 # Sample the faces of each rail before folding. Old smart UVs have seams mid-ribbon.
 src=np.asarray(h.tris);uv=np.asarray(h.uvs)[src]*[1,-1]+[0,1]
 q=m[src];z=q//8
 r0=z.min(1);r1=z.max(1)
 assert np.all(r1-r0==1)
 breaks=np.setdiff1d(np.arange(z.max()+1),r0)
 image=np.asarray(Image.open(Path(os.environ['S54'])/'work/decode/locks.png').convert('RGB'))
 pigment=sample(image,uv.mean(1))
 lo=0;dest=np.zeros((*T.shape,2))
 for hi in breaks:
  member=(T[:,0]//8>=lo)&(T[:,0]//8<=hi)
  count=hi-lo; mask=(r0>=lo)&(r0<hi)&((q%8).max(1)<=4)
  assert mask.sum()==8*count and np.all((T[member]//8>=lo)&(T[member]//8<=hi))
  section=np.zeros((count,4,3))
  np.add.at(section,(r0[mask]-lo,(q[mask]%8).min(1)),pigment[mask]/2.)
  u,v=np.mgrid[0:512,0:48];length=np.clip((u-10)/491,0,1);width=np.clip((v-7)/33,0,1)
  shade=sample(gaussian_filter(section,(.55,.42,0)),np.stack([width,1-length],-1))
  streak=2.4*np.sin(38*width+2.2*length)+2*np.cos(13*width-2*length)
  sheet[:,idx*48:idx*48+48]=shade+streak[:,:,None]
  dest[member]=np.stack([(idx*48+7.5+33*(T[member]%8)/4)/1024,1-(10.5+491*(T[member]//8-lo)/count)/512],-1)
  lo=hi+1;idx+=1
 return dest
def finish():
 assert idx==21
 write('glint68',sheet)
 write('glint68_n',np.broadcast_to([128.,128.,255.,22.],(32,32,4)))
 tassels()
