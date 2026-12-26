"""Port v6.8 structure to R1 rest coordinates via face incidence and parametric rails."""
from skin68 import *
from scipy.spatial import cKDTree
import pickle,json
out=root
port=Path(os.environ['PORT'])
s54=Path(os.environ['S54'])
names=[r[1] for r in json.loads((s54/'reports/shapes.json').read_text(encoding='utf8'))]
by=dict(zip(names,nf.shapes))
old={q[0]:q for a in ('silk','face','jewel','braid','locks') for q in pickle.load(open(port/(a+'.p'),'rb'))}
new=pickle.load(open(s54/'work/eye/source.p','rb'))
def xyz(v):return np.asarray(v)[:,[1,0,2]]*[-134,134,134]+np.array([-.01222,-.124,.5])*134

d68=pickle.load(open(out/'work/donor.p','rb'))
def refs(n):
 if n.startswith(('417','418')):return new[n][0],new[n][1][new[n][2]]
 _,x,_,l,t=old[n]
 return np.asarray(x),np.array([a[0] for a in l])[np.array(t)]
def signatures(t):
 s=[[] for i in range(t.max()+1)]
 for i,f in enumerate(t):
  for k in f:s[k].append(i)
 return [tuple(a) for a in s]
def match(n):
 x,t=refs(n)
 h=by[n];v=np.array(h.verts);p=np.array(h.tris)
 vs,ii,inv=np.unique(v,axis=0,return_index=True,return_inverse=True)
 gt=inv.reshape(-1)[p]
 if len(t)!=len(gt):return None
 m={k:i for i,k in enumerate(signatures(t))}
 vi=np.array([m.get(k,-1) for k in signatures(gt)])
 return vi[inv.reshape(-1)]

def wrap(x):
 # Per face unwrap the radial seam. End caps get separate planar charts.
 r=x.copy()
 cross=np.ptp(r,axis=1)>.5
 r[cross]+=r[cross]<.5
 return r
def chart(u,v,i):
 # Existing finery panels
 x,y,w,h=[(2,1,2,1),(0,3,2,1)][i]
 return np.stack([(x+w*(.06+.88*u))/4,1-(y+h*(.06+.88*v))/4],-1)
def metal(a,k):
 tile=np.stack([k%4,1-k//4],1)
 return (tile[:,None,:]+(16.5+479*np.clip(a,0,1))/512)/[4,2]
def cap(uv,sel,j):
 angle=j[sel]*np.pi*2
 uv[sel]=np.stack([.75+.014*np.cos(angle),.625+.028*np.sin(angle)],-1)
def tris(n):
 a,ix,t,mi,ma,u,no=d68[n]
 return a,ix[t],mi,next(iter(u.values()))[t]
def params(n,h,mapping,T):
 # Pick shading splits by surface orientation and reuse each corner of identical faces.
 v=np.asarray(h.verts);src=np.asarray(h.tris);rev=mapping[src]
 assert (mapping>=0).all() and np.array_equal(np.sort(rev,1),np.sort(refs(n)[1],1))
 uniques,ids,cnt=np.unique(mapping,return_index=True,return_counts=True)
 assert np.array_equal(uniques,np.arange(len(uniques)))
 dst=ids[T]
 if cnt.max()>1:
  X=v[dst];normal=norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]))
  no=np.array(h.normals)
  order=np.argsort(mapping);p=np.cumsum(cnt)-cnt
  sub=cnt[T]>1
  jj,kk=np.where(sub)
  ix=T[sub]
  cand=order[(p[ix,None]+np.arange(cnt.max()))%len(order)]
  sc=np.einsum('ijk,ik->ij',no[cand],normal[jj])
  sc[mapping[cand]!=ix[:,None]]=-10
  dst[sub]=cand[np.arange(len(ix)),sc.argmax(1)]
 return dst
def original(h,mapping,T):
 # Restore old UV islands for identical retained triangles.
 src=np.asarray(h.tris);rev=mapping[src]
 idx={tuple(sorted(r)):i for i,r in enumerate(rev)}
 faces=np.array([idx[tuple(sorted(r))] for r in T])
 return np.take_along_axis(src[faces],np.argmax(T[:,:,None]==rev[faces,None,:],2),axis=1)
def knot(n):
 # V6.8 six solid emblems. Preserve all seven minor emblems as relief, not decals.
 _,t,mi,_=tris('Blossom | Occipital')
 I=np.arange(2886).reshape(6,37,13)[:,[0,3,5,7,9,10,11,12,15,18,20,22,24,26,28,29,31,32,33,34,36],:][:,:,[0,2,6,8,9,12]].reshape(-1)
 T=I[t];q=T%481;uv=chart((q//13)/36,wrap(q%13/13),0)
 cap(uv,np.ptp(q//13,axis=1)==0,q%13/13)
 return T,uv
def links():
 # 21 closed silver links. Keep a closed tube instead of the plane and alpha used in 6.8.
 T=[];uv=[]
 rows=[0,2,4,5,6,8,10,12,14,15,16,18,20]
 for k in range(21):
  for r,s in zip(rows,rows[1:]):
   for j in range(0,8,2):
    q=np.array([[r,j],[r,j+2],[s,j+2],[s,j]])
    ids=k*160+q[:,0]%20*8+q[:,1]%8
    for inds in [[0,1,2],[0,2,3]]:
     T.append(ids[inds]);uv.append(q[inds]/[20,8])
 return np.array(T),metal(np.array(uv),np.ones(len(T),int))
def garter(n,h,mapping):
 a,t,mi,f=tris(n);d,ix=cKDTree(refs(n)[0]).query(a)
 assert d.max()<.00006 and len(np.unique(ix))==len(a)
 T=ix[t];K=params(n,h,mapping,T);uv=np.zeros((*T.shape,2))
 main=T.max(1)<72
 K[main]=original(h,mapping,T[main])
 uv[main]=np.array(h.uvs)[K[main]]*[1,-1]+[0,1]
 q=(T-72)%1160
 uv[~main]=chart((q[~main]//8)/144,wrap(q[~main]%8/8),1)
 cap(uv,(~main)&(np.ptp(q//8,axis=1)==0),q%8/8)
 return K,uv
def other(n,h,mapping):
 a,t,mi,f=tris(n)
 x,_=refs(n)
 if n.startswith('417 | Piping'):
  assert len(a)*8==len(x)*3
  T=np.arange(len(x)).reshape(-1,8)[:,[0,3,5]].ravel()[t]
  K=params(n,h,mapping,T)
  # Choose the diagonal with the smoother bend on tightly folded quads.
  v=np.array(h.verts);no=np.array(h.normals)
  def score(q):
   X=v[q];c=norm(np.cross(X[:,:,1]-X[:,:,0],X[:,:,2]-X[:,:,0]))
   return np.sum(c*no[q].mean(2),-1).min(1)
  q=K.reshape(-1,2,3)
  switched=(q[:,0,0]!=q[:,1,0])
  assert np.array_equal(q[~switched][:,0,[0,2]],q[~switched][:,1,[0,1]])
  assert np.array_equal(q[switched][:,0,[1,2]],q[switched][:,1,[0,2]])
  def alternate(a):return a[:,[0,0,0,1],[0,1,2,2]][: ,[[0,1,3],[1,2,3]]]
  swap=(score(alternate(q))>score(q)+.035)&~switched
  q[swap]=alternate(q)[swap]
  assert (score(q)>0).all()
  f=f.copy().reshape(-1,2,3,2);f[swap]=alternate(f)[swap]
  return q.reshape(-1,3),metal(f.reshape(-1,3,2),np.full(len(T),5)),None
 d,ix=cKDTree(x).query(a)
 assert d.max()<.00006 and len(np.unique(ix))==len(ix),(n,d.max(),len(np.unique(ix)),len(ix))
 T=ix[t]
 K=params(n,h,mapping,T)
 if n.startswith('Silver'):
  return original(h,mapping,T),None,None
 if n.startswith('V48'):
  from textiles import strips
  return K,strips(n,h,mapping,T),'glint68'
 if n.startswith('Couture'):
  return K,chart(f[:,:,0],f[:,:,1],1),None
 if n.startswith('418 | Silk trim'):
  # Use stock silver caps and adjacent 6.8 silk sections in separate panels.
  uv=f.copy()
  uv[mi==0]=(.012+.976*f[mi==0])*[1,.5]+[0,.5]
  lip=mi==1
  K[lip]=original(h,mapping,T[lip])
  g=np.array(h.uvs)[K[lip]]*[1,-1]+[0,1]
  uv[lip]=(g-[.25,.5])*[4.,1.]
  return K,uv,'tassel68'
 if n.startswith('418 | Waist'):
  uv=metal(f,np.where(mi==1,2,1));bad=(abs(det(uv))<1.e-9)
  if bad.any():
   p0=np.array(h.verts)[K[bad]]
   ax=np.argsort(abs(np.cross(p0[:,1]-p0[:,0],p0[:,2]-p0[:,0])),axis=1)[:,:2]
   flat=np.take_along_axis(p0,ax[:,None,:],axis=2)
   uv[bad]=metal(.25+.5*(flat-flat.min(1,keepdims=True))/np.maximum(np.ptp(flat,axis=1,keepdims=True),1e-8),np.where(mi[bad]==1,2,1))
  return K,uv,None
 raise ValueError(n)
def pumps(h):
 # Sample the existing satin panels. Preserve the rolled upper and sole transition,
 # mirroring every kept rail on the bottom panel to avoid creating T-junctions.
 v=np.array(h.verts);assert len(v)==5059
 x=v[:42*97].reshape(42,97,3)
 err=np.linalg.norm(x[:,1::2]-.5*(x[:,0:-2:2]+x[:,2::2]),axis=-1).max(0)
 keep=np.where(np.maximum(err,err[::-1])>.034)[0]*2+1
 cols=np.union1d(np.arange(0,97,2),keep)
 def panel(start,w,rows,cols,under=False):
  grid=start+np.outer(rows,[w])+np.array(cols)
  k=np.stack([grid[:-1,:-1],grid[:-1,1:],grid[1:,:-1],grid[1:,1:]],-1).reshape(-1,4)
  t=k[:,[[0,2,1],[2,3,1]] if under else [[0,1,2],[1,3,2]]].reshape(-1,3)
  if under:
   x=v[t];t=t[np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)>1e-7]
  return t
 upper=[0,1,2,3,4,5,7,9,11,13,15,17,19,21,23,25,26,27,28,29,30,31]
 t=np.vstack([panel(0,97,upper,cols),panel(3104,97,range(10),cols),
              panel(4074,5,cols[cols<=48],range(5),True),panel(4319,37,range(20),range(0,37,2))])
 return t if h.name.endswith('_R') else t[:,[0,2,1]]
def select(n,h):
 if n in ['GPT_Body_Hair_Costume','Shoe | pumps and calves']:
  return np.load(out/'work/leg68.npz')[n],None,None
 if n.startswith('Mouth |'):
  from portrait68 import lips
  return lips(n,h)
 if n in ('Wing_L','Wing_R'):return np.array(h.tris),np.load(out/'work/wing68.npz')[n],'wing68'
 if n.startswith('Shoe | Pearl satin.'):
  return pumps(h),None,None
 if n.startswith('Horn.'):
  a,ix,t,mi,ma,u,no=d68[n];K=np.array(h.tris);m=match(n)[K]
  assert np.array_equal(np.sort(m,1),np.sort(ix[t],1))
  uv=u['V4.4 | Dragon surface'][t]
  return K,np.take_along_axis(uv,np.argmax(m[:,:,None]==ix[t][:,None,:],2)[:,:,None],axis=1),'ivory68'
 if n=='Tail | scales':
  return np.array(h.tris),np.load(out/'work/tail_uv.npy'),'tail68'
 if n in ['Hand.L','Hand.R']:
  return np.load(out/'work/hands68.npz')[n[-1]],None,None
 if not n.startswith(('Blossom','Garter','417 | Piping','Couture','Silver filaments','V48 |','418 | Waist','418 | Silk trim')) or 'Wrist' in n:return None
 mapping=match(n)
 if n.startswith('Blossom') or 'interlocked' in n:
  T,uv=knot(n) if n.startswith('Blossom') else links()
  return params(n,h,mapping,T),uv,None
 if n.startswith('Garter'):
  K,uv=garter(n,h,mapping);return K,uv,None
 return other(n,h,mapping)
if __name__=='__main__':
 from textiles import finish
 import portrait68 as face
 face.prepare(by,match,refs,new,xyz)
 qc={};corr={}
 for n,h in by.items():
  if n==face.head:
   K=np.array(h.tris);keep=np.arange(len(h.verts));tex=None
  else:
   op=select(n,h)
   if op is None:continue
   K,uv,tex=op
   keep=rewrite(h,K,uv,tex)
  face.edit(n,h,keep)
  corr[h.name]=keep
  qc[n]=[h.name,len(h.verts),len(keep),len(h.tris),len(K),tex]
  print(n,qc[n][3:],flush=True)
 finish()
 save()
 np.savez(out/'work/keep.npz',**corr)
 np.savez(out/'work/contacts.npz',**face.recorded)
 (out/'work/parts.json').write_text(json.dumps(qc,indent=1,ensure_ascii=False),encoding='utf8')
 print('total',sum(len(h.tris) for h in nf.shapes)-sum(row[3]-row[4] for row in qc.values()),dst.stat().st_size)
