from dressmesh import *
from PIL import Image,ImageDraw
from scipy.ndimage import binary_dilation
from collections import Counter
import json
# Each relocation is a translation in the existing atlas. All weights, normals and original faces are retained.
def corners(u,t,shift):
 q=u[t]*[4096,-4096]+[0,4096]
 q+=shift[:,None]
 return (q/4096).astype('f2').astype(float)*[1,-1]+[0,1]
def split(i,V,T,U,N,W):
 shifts=np.load('shifts.npz')[str(i)]
 if not shifts.any():return V,T,U,N,W
 uv=corners(np.asarray(U),T,shifts)
 originals=np.c_[T.ravel(),uv.reshape(-1,2)]
 uniq,idx=np.unique(originals,axis=0,return_inverse=True)
 ix=uniq[:,0].astype(int)
 out={}
 for bone,pairs in W.items():
  w=np.zeros(len(V));i,j=zip(*pairs);w[list(i)]=j
  a=w[ix];out[bone]=[(int(r),float(a[r])) for r in np.flatnonzero(a)]
 return V[ix],idx.reshape(-1,3),uniq[:,1:],N[ix],out
def prep():
 n=4096
 from damask import dress
 orig=np.array(Image.open('../padded/silk.png').convert('RGB'))
 drawlist=[]
 space=Image.new('L',(n,n));sd=ImageDraw.Draw(space)
 protect=Image.new('L',(n,n));pd=ImageDraw.Draw(protect)
 shifts={}
 for i,(_,v,t,u,f,w) in enumerate(D):
  if f!='silk.dds':continue
  q=(np.array(u)*[n,-n]+[-.5,n-.5])[np.array(t)]
  for tri in q.round().astype(int):sd.polygon(tri.ravel().tolist(),fill=1)
  if i not in [0,2,3,4]:
   for tri in q.round().astype(int):pd.polygon(tri.ravel().tolist(),fill=1)
   continue
  shifts[str(i)]=np.zeros((len(t),2),'i')
  p=np.load('cloth_%d.npy'%i,mmap_mode='r')
  idx=np.argsort(p[:,6],kind='stable');g=np.split(idx,np.cumsum(np.bincount(p[:,6].astype(int),minlength=len(t)))[:-1])
  if i==0:
   sel=np.zeros(len(t),bool)
   for j in range(0,len(p),240000):
    a=np.array(p[j:j+240000]);x,y=a[:,:2].astype(int).T
    sel[a[dress(a,i,orig[y,x].astype('f'))[-1]>.55,6].astype(int)]=True
  else:sel=np.ones(len(t),bool)
  for j,ix in enumerate(g):
   if not sel[j]:
    pd.polygon(q[j].round().astype(int).ravel().tolist(),fill=1)
   elif len(ix):
    a=p[ix];x,y=a[:,:2].astype(int).T
    drawlist.append((len(x),i,j,x,y,q[j],a[:,2:5]))
 occupied=np.array(protect)>0
 pos=np.full((n,n,3),1.e4,'f')
 bad=[]
 for length,i,j,x,y,q,xyz in sorted(drawlist,key=lambda l:-l[0]):
  hit=occupied[y,x]&(np.abs(pos[y,x]-xyz).max(1)>.32)
  if hit.sum()>max(1,length*.006):
   bad.append((i,j,q))
   continue
  occupied[y,x]=True;pos[y,x]=xyz
 print('Relocate',Counter(i for i,j,q in bad),flush=True)
 empty=~np.array(space).reshape(1024,4,1024,4).any((1,3))
 # Free rectangular runs. Reserve a gutter for mip sampling on all sides.
 # Test rectangular regions using run lengths updated only on the affected rows.
 def rowruns(arr):
  x=np.arange(arr.shape[1])
  return np.minimum.accumulate(np.where(arr,1024,x)[:,::-1],axis=1)[:,::-1]-x
 runs=rowruns(empty)
 for i,j,q in sorted(bad,key=lambda l:-np.prod(np.ptp(l[2],axis=0)+14)):
  pad=7
  ext=np.ptp(q,axis=0)
  w,h=np.ceil((ext+2*pad+3)/4).astype(int)
  from scipy.ndimage import minimum_filter1d
  for lo in range(0,1025-h,40):
   sub=runs[lo:lo+40+h-1]
   idx=minimum_filter1d(sub,h,axis=0,origin=-(h//2),mode='constant',cval=0)[:40]>=w
   if idx.any():
    yy,xx=divmod(int(idx.argmax()),1024)
    Y=lo+yy;X=xx
    assert empty[Y:Y+h,X:X+w].all()
    break
  else:raise RuntimeError('No room')
  empty[Y:Y+h,X:X+w]=False
  runs[Y:Y+h]=rowruns(empty[Y:Y+h])
  shift=np.ceil((np.array([X,Y])*4+pad-q.min(0))/2)*2
  shifts[str(i)][j]=shift
 np.savez('shifts.npz',**shifts)
 print('Done',len(bad),'remaining cells',empty.sum())
if __name__=='__main__':prep()

