import pickle,numpy as np
D=pickle.load(open('../fit15/readback','rb'))
def components(item):
 n,v,t,u,f,w=item
 v=np.array(v);t=np.array(t);u=np.array(u)
 _,k=np.unique(v.round(4),axis=0,return_inverse=True);k=k.ravel()
 p=list(range(k.max()+1))
 def root(i):
  while p[i]!=i:p[i]=p[p[i]];i=p[i]
  return i
 for a,b,c in k[t]:
  p[root(a)]=root(b);p[root(b)]=root(c)
 groups={}
 for j,i in enumerate(k[t[:,0]]):groups.setdefault(root(i),[]).append(j)
 return sorted([np.array(a) for a in groups.values()],key=lambda a:-len(a))
if __name__=='__main__':
 for i in [16,*range(19,38),41,46]:
  n,v,t,u,f,w=D[i];v=np.array(v);t=np.array(t)
  gs=components(D[i]);print(i,n,len(gs),np.round(v.min(0),2),np.round(v.max(0),2))
  for j,g in enumerate(gs[:1 if i in [16,19,35,36,37,41,46] else 13]):
   q=v[t[g]].reshape(-1,3)
   print(' ',j,len(g),*np.round((q.min(0)+q.max(0))*.5,2),'size',*np.ptp(q,axis=0).round(2))

