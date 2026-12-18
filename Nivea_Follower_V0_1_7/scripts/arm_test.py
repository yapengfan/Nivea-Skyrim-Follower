import numpy as np,pickle,json
from arms import *
D=pickle.load(open('../fit16/readback','rb'))
J=json.load(open('joints.json'))
def pose(p,w,ang):
 keys=list(w);a=weights(w,len(p))
 cs=np.cos(np.deg2rad(ang));sn=np.sin(np.deg2rad(ang))
 q=p.copy()
 for k,x in w.items():
  if not any(h in k for h in ('Hand','Forearm','Finger')):continue
  origin=np.array(J['NPC R Forearm [RLar]' if ' R ' in k else 'NPC L Forearm [LLar]'][0])
  i,f=zip(*x);i=list(i)
  r=p[i]-origin
  q[i]+=(r@np.array([[1,0,0],[0,cs,-sn],[0,sn,cs]]).T-r)*np.array(f)[:,None]
 return q
def assess(P,Q,T):
 E=np.vstack((T[:,[0,1]],T[:,[0,2]],T[:,[1,2]]))
 U=lambda A:np.linalg.norm(A[E[:,0]]-A[E[:,1]],axis=1)
 a=U(P);b=U(Q)
 ix=(a>.03)&(abs(b-a)>1e-3)
 if not ix.any():return 'no'
 c=b[ix]/a[ix];j=E[ix][np.argmax(c)]
 return np.round(np.percentile(c,[0,5,95,100]),3),P[j].mean(0).round(2)
def vec(p,T):
 d=p[T[:,1:]]-p[T[:,0,None]]
 return np.cross(d[:,0],d[:,1])
for i in sorted(TARGETS):
 n,v,t,u,f,w=D[i]
 v=np.array(v);t=np.array(t)
 q,M,b=correct(i,v,t,np.full_like(v,.57),w)
 assert np.isfinite(M).all()
 assert len(b)==len(w),(n,list(b))
 A=weights(b,len(v))
 assert (A>0).sum(1).max()<=4
 assert abs(A.sum(1)-1).max()<.002
 print(i,n,np.round(np.max(abs(q-v),axis=0),2),'flips',np.sum((vec(v,t)*vec(q,t)).sum(1)<0),assess(v,q,t))
 if i in (0,3,14,15):
  for deg in [45,90]:
   print('bend',deg,assess(v,pose(v,w,deg),t),assess(q,pose(q,b,deg),t))
 if i in [14,15]:
  for s in ['Hand','Finger12','Finger22','Finger42']:
   k=next(k for k in w if s in k)
   d,x=zip(*w[k]);print(s,np.average(v[list(d)],0,x).round(2),np.average(q[list(d)],0,x).round(2))
