import sys,pickle,numpy as np
sys.path[:0]=['../deps','../local17']
from pathlib import Path
from scipy.sparse.csgraph import connected_components,dijkstra
from scipy.sparse import coo_matrix
D=pickle.load(open('../fit16/readback','rb'))
K=pickle.load(open('../fit15/kinds','rb'))
def part(i):
 n,v,t,u,f,w=D[i]
 return np.array(v),np.array(t),np.array(u),np.array(K[i])
def surface(V,T):
 P,inv=np.unique(V.round(4),axis=0,return_inverse=True)
 T=inv.ravel()[T]
 E,c=np.unique(np.sort(T[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0,return_counts=True)
 A=coo_matrix((np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1),E.T),shape=(len(P),)*2).tocsr()
 return P,T,inv.ravel(),A,E[c==1]
if __name__=='__main__':
 for i in [0,2,3]:
  v,t,u,k=part(i)
  P,T,r,A,B=surface(v,t)
  _,labels=connected_components(A,directed=False)
  def report(ids):
   q=P[ids];return (len(q),np.round(q.min(0),2),np.round(q.max(0),2))
  import collections
  print('islands',i,len(B))
  for j,c in collections.Counter(labels).most_common(13):
   if c<10:break
   print(' ',j,report(labels==j),collections.Counter(k[labels[r]==j]))
  G=coo_matrix((np.ones(len(B)),B.T),shape=A.shape)
  _,lab=connected_components(G,directed=False)
  print('seams')
  for j,c in collections.Counter(lab).most_common(17):
   if c<4:break
   print(' ',j,report(lab==j))

