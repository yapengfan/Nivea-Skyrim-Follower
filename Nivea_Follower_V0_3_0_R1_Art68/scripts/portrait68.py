"""Static SE contact pass on the existing indexed meshes. All values in SSE units."""
from skin68 import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,csgraph
from scipy.ndimage import map_coordinates
from textiles import write
import pickle,json
data=pickle.load(open(root/'work/contact.p','rb'))
seats=json.loads((root/'work/seats68.json').read_text('utf8'))
head='Head and hair | connected shell'
idxs={};targets={};recorded={}
def y68(a):return (a[:,0]-.124)*134.
def dirs(no):return norm(no[:,[1,0,2]]*[-1,1,1])
def skin_at(v,t,q,output=False):
 # Obtain exact interpolated depth from the game triangles along +Y.
 xz=v[:,[0,2]][t]; xx=q[:,[0,2]]
 front=(v[t,1].max(1)>1)&(xz.min(1)<=xx.max(0)+.001).all(1)&(xz.max(1)>=xx.min(0)-.001).all(1)
 xz=xz[front];t=t[front];a=xz[:,1:]-xz[:,:1]
 ok=np.abs(np.linalg.det(a))>1e-11
 t=t[ok];a=np.linalg.inv(a[ok]);xz=xz[ok]
 result=[];ids=[];factors=[]
 for i in range(0,len(q),200):
  p=xx[i:i+200]
  f=np.einsum('ijk,jkl->ijl',p[:,None,:]-xz[None,:,0],a)
  w=np.concatenate([1-f.sum(-1,keepdims=True),f],axis=2)
  depth=(w*v[t,1]).sum(2)
  depth[w.min(2)<-1.e-5]=-np.inf
  j=depth.argmax(1);val=depth.max(1);assert np.isfinite(val).all()
  result.extend(val);ids.extend(t[j]);factors.extend(w[np.arange(len(j)),j])
 if output:return np.array(result),np.array(ids),np.array(factors)
 return np.array(result)
def groups():
 x,t,mi,no=data[head];tt=t[mi==0]
 A=coo_matrix((np.ones(len(tt)*3),(tt.ravel(),np.roll(tt,1,1).ravel())),shape=(len(x),)*2)
 _,labels=csgraph.connected_components(A,directed=False);count=np.bincount(labels)
 return count[labels]==1141,count[labels]==26
def prepare(by,match,refs,new,xyz):
 h=by[head];v=np.array(h.verts);f=np.array(h.tris);N0=np.array(h.normals)
 ids=match(head);skin,brows=groups()
 x,t,mi,no=data[head];pre=data['pre620'][0]
 mask=(abs(x[:,0]-pre[:,0])>1.e-7)
 assert mask.sum()==155 and brows.sum()==52 and np.all(skin[mask])
 A=mask[ids];B=brows[ids];T=f[skin[ids][f].all(1)]
 assert np.max(abs(xyz(pre[ids[A|B]])-v[A|B]))<.00001
 u=v.copy();u[A,1]=y68(x[ids[A]])
 # Keep the original triangles. Use the donor's local repaired split normals
 # and one ring of skin around the contour to avoid leaving a shading seam.
 halo=np.zeros(len(x),bool);halo[t[mask[t].any(1)]]=True
 halo=halo[ids]&skin[ids]
 normal=N0.copy();normal[halo]=dirs(no[ids[halo]])
 # Fit brow islands to the actual R1 forehead using the original 52 vertices.
 # The four-way subdivided evaluation in 6.8 supplies the original vertex relief.
 b=data['brows_on'][0];src=x[ids[B]]
 dist,keep=cKDTree(b[:,1:]).query(src[:,1:])
 assert dist.max()<1.e-7
 u[B,1]=y68(b[keep])
 # Midpoints must remain on the outside of the curved forehead.
 bt=f[B[f].all(1)]
 for _ in range(3):
  a=u[bt]
  samples=np.concatenate([a.mean(1)[:,None],(a+np.roll(a,1,axis=1))*.5],axis=1).reshape(-1,3)
  gap=(samples[:,1]-skin_at(u,T,samples)).reshape(-1,4)
  req=np.maximum(0,.003-gap.min(1))
  add=np.zeros(len(u));np.maximum.at(add,ids[bt].ravel(),np.repeat(req,3))
  u[B,1]+=add[ids[B]]
 # Smooth normals over the refitted brow triangles while retaining visibility.
 face=u[bt];fn=np.cross(face[:,1]-face[:,0],face[:,2]-face[:,0])
 accum=np.zeros_like(u)
 for j in range(3):np.add.at(accum,bt[:,j],fn)
 normal[B]=norm(accum[B])
 assert np.linalg.norm(normal[B],axis=1).min()>.99
 targets[head]=(u,normal,halo|B)
 np.savez(root/'work/head_labels.npz',skin=T,moved=A,brow=B,normal=halo|B,bt=bt)
 print('Head delta',mask.sum(),brows.sum(),abs(u[B,1]-v[B,1]).max(),flush=True)
 # The lids are separate and untouched. Map lip seams by face order, not by
 # nearest point: several corners share XYZ but belong to different panels.
 for n,h in by.items():
  if not n.startswith('Mouth |'):continue
  x0=xyz(new[n][0]);tri=refs(n)[1];g=np.array(h.tris)
  old=np.array(h.verts);poses=np.stack([np.roll(tri,j,1) for j in range(3)])
  err=np.linalg.norm(x0[poses]-old[g],axis=(2,3))
  assert err.min(0).max()<1.e-5
  indices=poses[err.argmin(0),np.arange(len(g))]
  ids=np.full(len(old),-1);ids[g]=indices
  assert (ids>=0).all() and np.array_equal(ids[g],indices)
  idxs[n]=ids
  a,t1,mi,no=data[n];p=old.copy()
  p[:,1]=y68(a[ids])
  depth,inc,w=skin_at(u,T,p,True)
  rim=norm((normal[inc]*w[:,:,None]).sum(1))
  diff=p[:,1]-depth
  print(n,'gap in author mm',np.percentile(diff,[0,50,100])/.134)
  assert np.max(abs(diff))<.022
  target_normal=norm(rim*.91+.09*dirs(no[ids]))
  if 'recess' in n:target_normal=dirs(no[ids])
  targets[n]=(p,target_normal,np.ones(len(p),bool))
 bake()
def bake():
 sheet=np.zeros((512,512,3));charts={}
 def panel(n,j,lo,hi,grid):
  pigments=data[n+'/pigment'];col=pigments['Nivea pigment'][:,:3]
  if 'Rose glaze' in pigments:col=.22*col+.78*pigments['Rose glaze'][:,:3]
  if j==2:col=np.tile([1.,.8468732,.8148466],(len(col),1))
  dye=col[grid]
  h,w=grid.shape
  y,x=np.mgrid[lo:hi,:512]
  coords=np.stack([np.clip((x-12)/487,0,1)*(h-1),np.clip((y-lo-9)/(hi-lo-19),0,1)*(w-1)])
  sheet[lo:hi]=np.stack([map_coordinates(ch,coords,order=1,mode='nearest') for ch in dye.transpose(2,0,1)],2)
  for r in range(h):
   for c in range(w):
    charts[n].setdefault(grid[r,c],[]).append((12.5+487*r/(h-1),lo+9.5+(hi-lo-19)*c/(w-1)))
 for n in idxs:
  charts[n]={}
  if 'vermilion' in n:
   panel(n,0,0,128,np.arange(222).reshape(37,6))
   panel(n,0,128,256,np.arange(222,444).reshape(37,6))
  else:
   panel(n,0,256,384,np.vstack([np.zeros((1,10),int),np.arange(1,371).reshape(37,10),np.full((1,10),371)]))
   panel(n,2,384,448,np.arange(372,528).reshape(39,4))
   tongue=np.vstack([[528,529,530,530,529,528],np.arange(531,753).reshape(37,6),[753,754,755,755,754,753]])
   panel(n,1,448,512,tongue[:,[0,1,2,3,4,5,0]])
 global uvsets
 uvsets=charts
 write('rose68',255*(1.055*sheet**(1/2.4)-.055))
 write('rose68_n',np.broadcast_to([128.,128.,255.,10.],(32,32,4)))
def lips(n,h):
 K=np.asarray(h.tris);ids=idxs[n][K];tab=uvsets[n]
 uv=np.array([[tab[k][0] for k in row] for row in ids])
 for i,row in enumerate(ids):
  # Resolve the closing strip and pinched cap of each panel independently.
  if all(len(tab[k])==1 for k in row):continue
  valid=[tab[k][0][1] for k in row if len(tab[k])==1]
  if not valid:continue
  y=np.mean(valid)
  for j,k in enumerate(row):
   if len(tab[k])>1:
    if len(tab[k])==10:uv[i,j,1]=y
    else:uv[i,j]=min(tab[k],key=lambda a:abs(a[1]-y))
 return K,uv/[512,-512]+[0,1],'rose68'
def edit(n,h,keep):
 if n not in targets and n not in seats:return
 j=info(h)[2];s=blocks[j];count=len(keep)
 st=np.frombuffer(s,'u1',40*count,20).reshape(-1,40).copy()
 if n in seats:
  p=np.asarray(h.verts)[keep]+np.array(seats[n])
  st[:,:12]=p.astype('<f4').view('u1').reshape(-1,12)
  sel=np.ones(count,bool)
 else:
  p,no,mask=targets[n];sel=mask[keep]
  st[:,4:8]=p[keep,1].astype('<f4').view('u1').reshape(-1,4)
  enc=lambda a:np.clip(np.rint((a+1)*127.5),0,255).astype('u1')
  st[sel,20:23]=enc(no[keep[sel]])
  # Parallel transport the old tangent direction over the corrected patch.
  normal=norm(st[sel,20:23]/127.5-1)
  tv=norm(st[sel,24:27]/127.5-1)
  tu=np.column_stack([st[sel,12:16].copy().view('<f4'),st[sel][:,[23,27]]/127.5-1])
  tv=norm(tv-normal*(normal*tv).sum(1)[:,None])
  alt=norm(np.cross(normal,tv));alt[(tu*alt).sum(1)<0]*=-1
  st[sel,24:27]=enc(tv);st[sel,12:16]=alt[:,0].astype('<f4').view('u1').reshape(-1,4)
  st[np.ix_(sel,[23,27])]=enc(alt[:,1:])
 recorded[h.name]=np.c_[np.where(sel)[0],st[sel,:12].copy().view('<f4'),st[sel,20:23]]
 blocks[j]=s[:20]+st.tobytes()+s[20+40*count:]
