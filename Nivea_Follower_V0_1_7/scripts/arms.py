"""SSE 0.1.7 arm fit. Input uses the untouched V0.1.6 vertex order.
+Y is anterior on both sides. No skeleton or inverse bind changes.
"""
import numpy as np
from functools import lru_cache
import pickle
from pathlib import Path
SLEEVES={2,3,4,25,30,35,36,44,45}
HANDS={14,15,17,18}
CUFFS={22,29}
TARGETS={0,8,51}|SLEEVES|HANDS|CUFFS

def smooth(x,a,b):
 t=np.clip((x-a)/(b-a),0.,1.)
 return t*t*(3-2*t)
def lift(t):
 # Displace the elbow out towards the SSE joint, easing into shoulder and cuff.
 s=np.array([-4.,0.,5.,10.,16.,19.,22.,26.,31.,35.,42.])
 d=np.array([[0,0,0],[.74,-.17,.15],[2.26,-.61,.64],[3.61,-1.05,1.10],
             [4.98,-1.56,1.52],[5.12,-1.69,1.60],[4.44,-1.44,1.47],
             [2.71,-.87,1.05],[.62,-.03,.28],[0,.19,0],[0,.19,0]])
 b=np.zeros_like(d)
 b[1:-1]=(d[2:]-d[:-2])/(s[2:]-s[:-2])[:,None]
 j=np.clip(np.searchsorted(s,t)-1,0,len(s)-2)
 h=(s[j+1]-s[j])[:,None]
 r=np.clip((t-s[j])[:,None]/h,0,1)
 return d[j]+(d[j+1]-d[j])*(3.-2*r)*r*r+h*r*(1-r)*((1-r)*b[j]-r*b[j+1])
def warp(p,cloth,hand,weight):
 x,y,z=p.T;sign=np.sign(x);u=np.abs(x)
 t=.555*(u-8)+.832*(102-z)
 v=lift(t)
 # Drape leaves the underside of the sleeve but should hang free of the wrist.
 h=smooth(z,66,84)
 v[cloth]*=h[cloth,None]
 scale=smooth(u,4.4,9.85)*(1-smooth(y,.4,3.)*smooth(z,92,96))
 f=np.where(cloth,1.,scale)*weight
 v*=f[:,None]
 v[:,0]*=sign
 # Keep the bracelet seated, hinge both palms in the same sagittal plane.
 # Ease to a slight inward curl through the knuckles, respecting the nail meshes.
 if np.any(hand):
  j=hand
  r=smooth(z[j],74.8,71.8)
  s=smooth(z[j],72.,65.6)
  a=np.deg2rad(21.5+3.2*s)*r
  b=np.deg2rad(6.7+2.4*s)*r
  dx=u[j]-28.94;dy=y[j]-1.79;dz=z[j]-72.8
  Y=np.cos(a)*dy-np.sin(a)*dz
  Z=np.sin(a)*dy+np.cos(a)*dz
  X=np.cos(b)*dx+np.sin(b)*Z
  Z=np.cos(b)*Z-np.sin(b)*dx
  v[j]=np.c_[sign[j]*(X-dx),Y-dy+.19+.17*s,Z-dz-.2*s]
 return p+v
def _index(keys,term):
 return [i for i,k in enumerate(keys) if term in k]
def _sum(a,keys,term):
 return a[:,_index(keys,term)].sum(1)
def weights(w,n):
 a=np.zeros((n,len(w)))
 for j,pairs in enumerate(w.values()):
  if pairs:
   ix,val=zip(*pairs);a[list(ix),j]=val
 return a
def correct(i,V,T,N,W):
 if i not in TARGETS:return V,N,W
 V=np.asarray(V,dtype=float);N=np.asarray(N,dtype=float)
 x,y,z=V.T;u=np.abs(x);n=len(x);k=list(W)
 a=weights(W,n);b=a.copy()
 ua=_sum(a,k,'UpperArm');fa=_sum(a,k,'Forearm')
 # The left bracelet is partly integral to the main shape. Treat it precisely
 # like the independent right bracelet. Long falls use the original region tags.
 hand=np.full(n,i in HANDS,dtype=bool)
 if i==0:
  labels=pickle.load(open(Path(__file__).resolve().parent.parent/'fit15'/'kinds','rb'))[0]
  assert len(labels)==n
  drape=np.array(labels)=='drape'
  cloth=drape | ((z>=79.8)&(z<90.)&(ua>.94)&(fa<.032))
  mask=np.maximum(smooth(ua+fa+_sum(a,k,'Clavicle'),0,.37),cloth.astype(float))
  mask=np.maximum(mask, np.clip(_sum(a,k,'Clavicle')*1.16,0,1))
  mask=np.maximum(mask, _sum(a,k,'Hand')>0)
 else:
  cloth=np.full(n,i in SLEEVES,dtype=bool)
  drape=np.full(n,i in (3,8,51),dtype=bool)
  mask=np.full(n,float(i not in (8,51)),dtype=float)
 # Transform split normals by the inverse transpose of the local deformation.
 def move(p):return warp(p,cloth,hand,mask)
 Q=move(V)
 affected=np.any(np.abs(Q-V)>1.e-8,axis=1)
 M=N.copy()
 if np.any(affected):
  J=np.stack([(move(V+delta)-move(V-delta))/.002 for delta in .001*np.eye(3)],axis=-1)[affected]
  inv=np.linalg.inv(J)
  h=np.einsum('ni,nij->nj',N[affected],inv)
  M[affected]=h/np.linalg.norm(h,axis=1,keepdims=True)
 if i==0:
  # Reduce deltoid weight leaking onto the front of the corset.
  front=smooth(y,-.65,2.65)*smooth(z,93,97)*(1-smooth(u,8.,10.))
  reduction=(ua+.45*_sum(a,k,'Clavicle'))*front*.95
  b[:,_index(k,'UpperArm')]*=(1-.95*front[:,None])
  b[:,_index(k,'Clavicle')]*=(1-.95*.45*front[:,None])
  b[:,_index(k,'Spine2')[0]]+=reduction
  # Redistribute the skin transition over the true elbow neighbourhood.
  # Keep inner elbow on the bending segment and grade both outside edges.
  region=(ua+fa>.98)&(~cloth)&(z>78)&(z<93)
  t=.555*(u-8)+.832*(102-z)
  q=smooth(t,14.45,23.2)
  for side in [' L ',' R ']:
   j=region & ((x<0) if side==' L ' else (x>0))
   upper=_index(k,side+'UpperArm')[0]
   lower=_index(k,side+'Forearm')[0]
   f=(ua+fa)*(.11*fa+.89*q)
   b[j,lower]=f[j];b[j,upper]=(ua+fa)[j]-f[j]
 if i in (0,3,8,51):
  # Waist-height cloth should progressively transfer to the body, even when
  # the hand is raised. Retain the old leg and pelvis ratios at the hem.
  q=np.where(i==51,33.74,z)
  ar=_index(k,'UpperArm')+_index(k,'Forearm')
  old=b[:,ar].sum(1)
  decay=(.045+.955*smooth(q,43,81))
  j=drape&(q<79.8)&(old>0)
  if np.any(j):
   b[np.ix_(j,ar)]*=decay[j,None]
   lost=old-b[:,ar].sum(1)
   pelvic=_index(k,'Pelvis')[0]
   rest=_index(k,'Thigh')+_index(k,'Calf')+[pelvic]
   mix=b[:,rest].copy()
   # Anchor upper drape to the waist before letting legs drive the train.
   mix[:,rest.index(pelvic)]+=.1+.62*smooth(q,45,70)
   mix/=mix.sum(1,keepdims=True)
   b[:,rest]+=mix*lost[:,None]
 if i in HANDS or i in CUFFS or i==0:
  # Keep original finger weighting, smooth the forearm-to-hand transition.
  if _index(k,'Hand') and _index(k,'Forearm'):
   h=_index(k,'Hand')[0];f=_index(k,' L Forearm' if i==0 else 'Forearm')[0];sumw=a[:,h]+a[:,f]
   j=(z>70.)&(sumw>.90)&((u>24.) if i==0 else True)
   along=.36*(u-28.94)+.32*(y-1.79)-.875*(z-72.8)
   mix=smooth(along,-2.1,2.6)
   delta=(mix*sumw-a[:,h])*(.79 if i in HANDS else .30)
   b[j,h]+=delta[j];b[j,f]-=delta[j]
 change=np.any(abs(a-b)>1.e-8,axis=1)
 if not change.any():return Q,M,W
 order=np.argsort(-b,axis=1)
 b[np.nonzero(change)[0][:,None],order[change,4:]]=0
 b[change]=np.where(b[change]>.0001,b[change],0)
 b[change]/=b[change].sum(1,keepdims=True)
 out={}
 for j,name in enumerate(k):
  ids=np.flatnonzero(b[:,j])
  if len(ids):out[name]=list(zip(ids.tolist(),b[ids,j].tolist()))
 return Q,M,out


