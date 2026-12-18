"""Measure each actual hem in mesh space, then bake edge distance/length into the existing atlas."""
from dressmesh import *
from scipy.ndimage import gaussian_filter1d
import collections
def path(P,edges):
 g=collections.defaultdict(list)
 for i,j in edges:g[i].append(j);g[j].append(i)
 q=[min(g,key=lambda i:len(g[i]))];stack=[]
 while q:
  a=q[-1]
  if not g[a]:stack.append(q.pop());continue
  b=g[a].pop();g[b].remove(a);q.append(b)
 assert len(stack)==len(edges)+1
 return np.array(stack)
def paintmap(i,relocate=False):
 V,F,U,K=part(i)
 P,T,r,A,B=surface(V,F)
 _,lab=connected_components(coo_matrix((np.ones(len(B)),B.T),shape=A.shape),directed=False)
 _,cc=connected_components(A,directed=False)
 if relocate:
  from seams import corners
  coords=corners(U,F,np.load('shifts.npz')[str(i)])
 else:coords=U[F]
 tris=coords*[4096,-4096]+[-.5,4095.5]
 caches=[]
 for j,(label,count) in enumerate(collections.Counter(lab).most_common(2 if i==0 else 1)):
  chain=path(P,B[lab[B[:,0]]==label])
  starts=chain[:-1];ends=chain[1:]
  arc=np.r_[0,np.cumsum(np.linalg.norm(P[starts]-P[ends],axis=1))]
  close=chain[0]==chain[-1]
  print('boundary',i,label,count,round(arc[-1],3),close,flush=True)
  dist=dijkstra(A,directed=False,indices=chain,limit=24.)
  dist=np.where(np.isfinite(dist),dist,999)
  near=dist.argmin(0)
  caches.append((P[starts],P[ends]-P[starts],arc,near,dist.min(0),close))
 # Determine path ID using connected component, garment labels, and surface distance.
 idx=(np.array([c[4][T].mean(1) for c in caches])).argmin(0)
 if i==0:
  idx[(K[F]=='cloth').sum(1)>1]=0
  idx[(K[F]=='drape').sum(1)>1]=1
  idx[np.isin(K[F],['cloth','drape']).sum(1)==0]=-1
  sleeve=(V[F,0].mean(1)>10.7)&(V[F,2].mean(1)>76)&(V[F,2].mean(1)<93)&(caches[1][4][T].mean(1)<8.7)
  idx[sleeve]=1
 pixels=[]
 for j,abc in enumerate(tris):
  if i==0 and ((K[F[j]]=='leg').sum()>=2 or cc[T[j,0]]!=0):continue
  a,b,c=abc
  x0,y0=np.maximum(np.ceil(abc.min(0)).astype(int),0)
  x1,y1=np.minimum(np.floor(abc.max(0)).astype(int)+1,4096)
  if x1<=x0 or y1<=y0 or abs(np.linalg.det([b-a,c-a]))<1e-7:continue
  Y,X=np.mgrid[y0:y1,x0:x1]
  h,k=((np.stack((X,Y),2)-a).reshape(-1,2)@np.linalg.inv([b-a,c-a])).T
  w=np.stack([1-h-k,h,k],1);sel=w.min(1)>=-1.e-6
  if not sel.any():continue
  pix=np.zeros((sel.sum(),11),'f')
  pix[:,0]=X.ravel()[sel];pix[:,1]=Y.ravel()[sel]
  pix[:,2:5]=w[sel]@V[F[j]]
  pix[:,5]=idx[j];pix[:,6]=j;pix[:,8]=100;pix[:,9]=1
  pix[:,10]=w[sel]@np.isin(K[F[j]],['cloth','drape']).astype(float)
  pixels.append(pix)
 pix=np.vstack(pixels)
 for j,(orig,delta,s,near,d,closed) in enumerate(caches):
  I=np.flatnonzero((pix[:,5]==j)&(d[T[pix[:,6].astype(int)]].min(1)<9))
  seg=np.diff(s);N=len(seg)
  for low in range(0,len(I),16000):
   at=I[low:low+16000];t=T[pix[at,6].astype(int)]
   x=pix[at,2:5];h=near[t]
   offs=np.arange(-3,3)
   f=(h[:,:,None]+offs).reshape(len(x),-1)
   f=f%N if closed else f.clip(0,N-1)
   # Prefer endpoints reachable over the surface, not across neighbouring ruffles.
   vec=x[:,None]-orig[f];dot=(vec*delta[f]).sum(2)
   frac=np.clip(dot/seg[f]**2,0,1)
   length=np.sqrt(np.maximum((vec*vec).sum(2)-2*frac*dot+(frac*seg[f])**2,0.))
   first=length.argmin(1)
   L=s[f]+frac*seg[f]
   m=L[np.arange(len(x)),first,None]
   a=L-m
   if closed:a=(a+.5*s[-1])%s[-1]-.5*s[-1]
   dist=length.min(1)
   weight=np.exp(-1.55*(length-dist[:,None])**2-.32*a*a)
   tangent=dot/seg[f]-frac*seg[f]
   along=m.ravel()+((a+tangent.clip(-2.5,2.5))*weight).sum(1)/weight.sum(1)
   pix[at,7]=along;pix[at,8]=dist;pix[at,9]=s[-1]
 np.save(('relocated_%d.npy' if relocate else 'cloth_%d.npy')%i,pix)
 print(i,len(pix),flush=True)
if __name__=='__main__':
 for i in [2,4,3,0]:paintmap(i,'--relocate' in sys.argv)

