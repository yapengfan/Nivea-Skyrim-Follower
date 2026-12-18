import numpy as np
from dressmesh import part
from seams import corners
L=dict(np.load('shifts.npz'))
for i in (0,2,3,4):
 v,t,u,k=part(i);S=L[str(i)]
 def signed(a):return np.linalg.det(a[:,1:]-a[:,:1])
 before=signed(u[t]);after=signed(corners(u,t,S))
 for j in np.flatnonzero((before!=0)&(after*before<=0)):
  assert S[j].any()
  for dx,dy in [(-2,0),(2,0),(0,-2),(0,2),(-2,-2),(2,-2),(2,2)]:
   offset=S[j]+[dx,dy]
   trial=signed(corners(u,t[j:j+1],offset[None]))
   if trial[0]*before[j]>0:
    S[j]=offset;print('new offset',i,j,offset);break
  else:raise ValueError(j)
 assert not np.any((before!=0)&(before*signed(corners(u,t,S))<=0))
np.savez('shifts.npz',**L)

