from components import D,components
from brocade import cells,pad
import numpy as np,pickle
# indices refer to connected regions of the V0.1.5 exported geometry
def recover(n,l,t):
 lut={};new=[]
 for j in np.array(t).ravel():
  i,no,uv=l[j];key=(i,tuple(round(x,5) for x in no),uv)
  if key not in lut:lut[key]=len(lut);new.append(i)
 item=next(m for m in D if m[0]==n)
 assert len(lut)==len(item[1]),n
 f=np.array(new)[np.array(item[2])]
 assert np.all(np.sort(f,axis=1)==np.sort(np.array([l[k][0] for k in np.array(t).ravel()]).reshape(-1,3),axis=1)),n
 return f
SOURCE={n:recover(n,l,t) for a in ['braid','jewel'] for n,v,w,l,t in pickle.load(open('../'+a+'.p','rb')) if n.startswith(('Blossom','Bodice','Garter','Couture'))}
targets=[16,*range(19,38),*range(41,54)]
def span(x):
 return (x-x.min())/max(1e-7,np.ptp(x))
def angle(a,b):return np.arctan2(a,b)/(2*np.pi)+.5
def tile(k,u,v):
 x,y,w,h=cells[k]
 return np.stack(((x+w*(pad+u*(1-2*pad)))/4,1-(y+h*(pad+v*(1-2*pad)))/4),axis=-1)
def wrap(x):
 y=x.copy();idx=np.ptp(y,axis=1)>.5
 if np.any(idx):
  b=y[idx]
  c=(b-b[:,0,None]+.5)%1-.5+b[:,0,None]
  c-=np.floor(c.mean(1))[:,None]
  y[idx]=np.clip(c,-.047,1.047)
 return y
def unit(x):return x/np.linalg.norm(x)
def maps(i,j,g,pts,tri,normal):
 n=D[i][0];p=pts[tri[g]];q=np.unique(p.reshape(-1,3),axis=0)
 x,y,z=p.transpose(2,0,1)
 a,b,c=(p-q.mean(0)).transpose(2,0,1)
 vx,vy,vz=normal[tri[g]].transpose(2,0,1)
 if i>=41 or i in [16,19,35,36]:
  ids=SOURCE[n][g];ids=ids-ids.min()
  if i>=41:
   assert ids.max()==480
   return tile('braid',(ids//13)/36,wrap(ids%13/13))
  if (i in (35,36)) or (i in (16,19) and j<2):
   long=(ids//8).astype(float)
   long=wrap(long/(long.max()+1)) if i in (35,36) else span(long)
   return tile('cord',long,wrap(ids%8/8))
 if (i,j) in [(21,3),(27,0),(27,1)]:
  # Curved ribbon. Trace the inclined edges across the instep.
  u=span(.91*y-.45*abs(x))
  r=z-np.polyval(np.polyfit(u.ravel(),z.ravel(),2),u)
  v=np.where(r>0,.04,.96)+np.clip(-r*.045,-.03,.03)
  return tile('band',u,v)
 if (i,j) in [(21,0),(22,0)]:
  axis=unit(np.array([-.10,.08,1]) if i==21 else np.array([-.56,-.04,.83]))
  ey=unit(np.cross(axis,[1.,0,0]));ex=np.cross(ey,axis)
  u=wrap(angle((p-q.mean(0))@ex,(p-q.mean(0))@ey))
  h=(p-q.mean(0))@axis
  if i==21:
   A=np.c_[q[:,:2],np.ones(len(q))]
   m=np.linalg.lstsq(A,q[:,2],rcond=None)[0]
   h=z-x*m[0]-y*m[1]-m[2]
   v=np.where(h>0,.03,.97)-h*.025
  else:v=1-span(h)
  return tile('band',u,v)
 if (i==21 and j in [4,5]) or (i==23 and j in [1,2]) or (i==28 and j in [3,7,8,9,10,11]) or (i,j)==(31,0):
  L=61.15 if (i,j)==(28,3) else q[:,2].max()
  mask=q[:,2]<=L
  top=q[mask & (q[:,2]>L-.26*(L-q[:,2].min()))]
  bot=q[q[:,2]<q[:,2].min()+.23*(L-q[:,2].min())]
  T=top.mean(0);B=bot.mean(0)
  axis=unit(T-B)
  h=p@axis
  v=1-np.clip((h-(q@axis).min())/((q[mask]@axis).max()-(q@axis).min()),0,1)
  d=p-B-(h-B@axis)[:,:,None]*axis
  u=wrap(angle(d[:,:,0],d[:,:,1]))
  if (i,j)==(28,3):
   # top section also carries a diamond and connector
   r=tile('fringe',u,v)
   pick=z.mean(1)>61.23
   r[pick]=tile('cut',np.clip(.5+(x+11.68)*.20+(y-7.93)*.22,0,1),np.clip(.5-(z-63.12)*.265,0,1))[pick]
   return r
  return tile('fringe',u,v)
 if i in (22,29) and j==(1 if i==22 else 0):
  v=1-span(z);u=span(x)
  return np.where((z.mean(1)<q[:,2].min()+4.3)[:,None,None],tile('drop',u,np.clip((q[:,2].min()+4.41-z)/4.41,0,1)),tile('silver',u,v))
 if (i,j)==(28,20):
  return tile('cut',np.clip(.5+(x+11.61)*.22+(y-7.68)*.21,0,1),np.where(z.mean(1)[:,None]<67.5,.5-(z-65.99)/2.08,.5-(z-69.09)/3.4).clip(0,1))
 if (i,j) in [(21,2),(27,2)]:
  return tile('cut',span(x),np.clip(np.where(z.mean(1)[:,None]<9.55,.5-(z-8.9)/2.42,.5-(z-10.8)/2.7),0,1))
 if i in (32,33,34) or i in (20,26) or (i==19 and j>=2) or (i==16 and j>=2) or (i==21 and j in (1,6)) or (i,j) in [(23,5),(28,4),(28,21),(22,4),(29,3)]:
  basis=np.linalg.svd(q-q.mean(0),full_matrices=False)[2]
  A,B=basis[:2]
  if abs(A[2])<abs(B[2]):A,B=B,A
  u=span(p@B*(1 if B[0]>=0 else -1));v=span(p@A*(-1 if A[2]>=0 else 1))
  if (i in (32,33,34) and j==0) or (i,j)==(16,2):return tile('silver',u,v)
  return tile('cut' if i not in [20,26] else 'drop',u,v)
 if i==31 and j!=0:
  if j in (1,3,4,5,6,7,8,9):
   basis=np.linalg.svd(q-q.mean(0),full_matrices=False)[2]
   return tile('drop' if j in (1,4,7,9) else 'silver',span(p@basis[1]),span(-z))
 if (i,j) in [(22,3),(29,2),(28,13),(28,22)]:
  return tile('silver',span(x+.31*y),1-span(z))
 if i==28 and j in (0,1,2,12,23):
  return tile('silver',span(x+.1*y),.5-.43*vz)


 if (i==28 and j in (5,6,14,15,16,17,18,19)) or (i==21 and j in (7,8,9)) or (i==23 and j in (0,3,4)) or (i,j) in [(31,2),(22,2),(29,1)]:
  return tile('pearl',wrap(angle(a,b)),1-span(z))
 if (i,j)==(24,0):
  return tile('chain',wrap(angle(x,y)),.5-.47*vz)
 if i in (24,31) or (i==28 and j in (12,13,22)) or (i,j) in [(23,6),(23,7),(22,3),(29,2)]:
  return tile('chain',span(z+.067*x+.04*y)*.34,.5-.47*vx)
 return tile('silver',span(x+y*.31),.5-.47*vz)
def remap(i,V,T,N,W):
 V,T,N=map(np.asarray,(V,T,N));st=np.empty((len(T),3,2))
 for j,g in enumerate(components(D[i])):st[g]=maps(i,j,g,V,T,N)
 assert np.all(np.isfinite(st)) and st.min()>=0 and st.max()<=1
 # Ensure a finite tangent frame on end caps and slivers after half-precision export.
 tmp=st.copy();tmp[:,:,1]=1-tmp[:,:,1];tmp=tmp.astype('f2').astype(float)
 d=tmp[:,1:]-tmp[:,:1]
 bad=np.abs(np.linalg.det(d))<1.e-10

 if bad.any():
  patch=st[bad].copy()
  for row in patch:
   r,s,t=row
   a=s-r;b=t-r
   if np.linalg.norm(a)<.001:
    if np.linalg.norm(b)<.001:row[2,1]+= .0015
    b=t-r
    row[1]+=unit(np.array([-b[1],b[0]]))*.0012
   else:row[2]+=unit(np.array([-a[1],a[0]]))*.0012
  st[bad]=patch
 # Collapse only legacy splits whose geometry, UV, normal and every skin weight agree.
 weights=np.zeros((len(V),len(W)))
 for j,pairs in enumerate(W.values()):
  idx,vals=zip(*pairs);weights[list(idx),j]=vals
 base=np.c_[V,N,weights]
 _,weld=np.unique(base,axis=0,return_inverse=True)
 M,first,ids=np.unique(np.c_[weld.ravel()[T.ravel()],st.reshape(-1,2).round(7)],axis=0,return_index=True,return_inverse=True)
 index=T.ravel()[first]
 newW={}
 for j,key in enumerate(W):
  L=weights[index,j]
  newW[key]=[(int(k),float(L[k])) for k in np.flatnonzero(L)]
 return V[index],ids.reshape(-1,3),M[:,1:],N[index],newW

