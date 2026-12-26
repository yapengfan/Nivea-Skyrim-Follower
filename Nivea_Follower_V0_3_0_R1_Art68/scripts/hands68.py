"""Project Blender V6.8 first-level hand cages onto the R1 NIF by topology only."""
from pathlib import Path
import os,pickle,numpy as np
from pyn.pynifly import NifFile
out=Path(__file__).resolve().parents[1];port=Path(os.environ['PORT']);NifFile.Load(str(port/'lib/io_scene_nifly/NiflyDLL.dll'))
game=NifFile(os.environ.get('NIF',str(Path(os.environ.get('MOD',''))/'meshes/Nivea01/Nivea.nif')))
result={}
with (out/'work/donor.p').open('rb') as f:donor=pickle.load(f)
with (port/'jewel.p').open('rb') as f:old={a[0]:a[1:] for a in pickle.load(f)}
for side,name in [('L','Niv14_jewel'),('R','Niv13_jewel')]:
 h=next(q for q in game.shapes if q.name==name)
 o,w,l,y=old['Hand.'+side];o=np.asarray(o);fy=np.array([a[0] for a in l])[np.array(y)];uy=np.array([a[2] for a in l])[np.array(y)]
 v,ix,t,mi,mat,uvs,no=donor['Hand.'+side];tri=ix[t];tv=np.asarray(h.verts);tt=np.asarray(h.tris);tu=np.asarray(h.uvs)
 def incidence(tr,N):
  ls=[[] for i in range(N)]
  for j,face in enumerate(tr):
   for i in face:ls[i].append(j)
  d={tuple(y):i for i,y in enumerate(ls)}
  assert len(d)==N
  return d
 def quad(tr):
  a=np.c_[tr[0::2],tr[1::2,2]]
  bad=(tr[0::2,0]!=tr[1::2,0])
  a[bad,2]=tr[1::2,1][bad];a[bad,3]=tr[0::2,2][bad]
  return a
 k,r=((403,1276) if side=='L' else (469,1458));q=3*r-2*k
 qc=quad(tri);qh=quad(fy)
 cnt=np.bincount(qc[qc>=r]-r)
 f=q+np.r_[0,(cnt*2+1).cumsum()[:-1]] +4*(cnt==4)
 mapping=np.r_[np.arange(k),k+1+3*np.arange(r-k),f]
 unique,re=np.unique(tv,axis=0,return_inverse=True);newtt=re.reshape(-1)[tt];oldi=incidence(fy,len(o));newi=incidence(newtt,len(unique))
 rem=np.empty(len(unique),int)
 for s,i in newi.items():rem[i]=oldi[s]
 ofs=np.argmax(rem[newtt]==fy[:,0:1],axis=1)
 tgame=np.take_along_axis(tt,(ofs[:,None]+np.arange(3))%3,axis=1)
 assert np.array_equal(rem[re.reshape(-1)[tgame]],fy)
 selected=np.zeros(len(o),bool);selected[mapping]=True
 assert (selected[qh].sum(1)==1).all()
 idx=selected[qh].argmax(axis=1)
 qh=np.take_along_axis(qh,(idx[:,None]+np.arange(4))%4,axis=1)
 from collections import defaultdict
 subs=defaultdict(dict)
 for hix,(a,b,c,d) in enumerate(qh):subs[c][a]=hix
 byset={frozenset(v):c for c,v in subs.items()}
 mq=mapping[qc]
 cen=np.array([byset[frozenset(x)] for x in mq])
 fi=np.array([[subs[c][a] for a in arr] for arr,c in zip(mq,cen)])
 bm=qh[fi]
 assert np.array_equal(np.roll(bm[:,:,3],-1,axis=1),bm[:,:,1])
 def gameindices(i,ids):
  return [tgame.reshape(-1,6)[i,j] for j in range(6) if fy.reshape(-1,6)[i,j]==ids]
 cg=np.array([[gameindices(i,a)[0] for a,i in zip(arr,ii)] for arr,ii in zip(mq,fi)])
 sg=np.array([[gameindices(i,a)[0] for a,i in zip(arr,ii)] for arr,ii in zip(bm[:,:,1],fi)])
 gg=np.array([[gameindices(i,a)[0] for i in ii] for a,ii in zip(cen,fi)])
 def area3(x):return np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])
 def area2(x):
  u=x[:,1]-x[:,0];z=x[:,2]-x[:,0];return u[:,0]*z[:,1]-u[:,1]*z[:,0]



 sd=np.array([[gameindices(i,a)[0] for a,i in zip(arr,ii)] for arr,ii in zip(bm[:,:,3],fi)])
 W=np.zeros((len(tv),len(h.bone_names)))
 for j,nm in enumerate(h.bone_names):
  for i,wt in h.bone_weights[nm]:W[i,j]=wt
 def midpoint(x):
  return .5*(x[cg]+np.roll(x[cg],-1,axis=1))
 # A donor quad corresponds to four source quads. Preserve the entire patch at
 # chart cuts, flipped/zero-area legacy UVs and any ambiguous interior seam.
 oldF=tgame.reshape(-1,2,3)[fi].reshape(-1,8,3)
 N0=area3(tv[tgame]).reshape(-1,2,3)[fi].sum((1,2))
 N0/=np.maximum(1.e-12,np.linalg.norm(N0,axis=1,keepdims=True))
 oldUV=area2(tu[oldF.reshape(-1,3)]).reshape(-1,8)
 full=(np.roll(sd,-1,1)!=sg).any(1)|(gg!=gg[:,0,None]).any(1)|(oldUV>=0).any(1)
 assert np.array_equal(np.sort(fi.ravel()),np.arange(len(qh)))
 def valid(ff):
  pts=tv[ff.reshape(-1,3)]
  no=area3(pts).reshape(*ff.shape[:-1],3)
  uv=area2(tu[ff.reshape(-1,3)]).reshape(ff.shape[:-1])
  ln=np.linalg.norm(no,axis=-1)
  return (uv<0)&(ln>1.e-9)&((no*N0[:,None,:]).sum(-1)>.8*ln)
 # A fine midpoint belongs to exactly one donor edge. Lock all chart edges
 # and open wrist boundaries. Also keep sharp bends and skin weight gradients.
 mid=bm[:,:,1]
 allid=rem[re.reshape(-1)]
 fcount=np.bincount(allid,minlength=len(o))
 edgecnt=np.bincount(mid.ravel(),minlength=len(o))
 lock=(edgecnt!=2)|(fcount!=1)
 err=np.linalg.norm(tv[sg]-midpoint(tv),axis=-1)
 wg=np.abs(W[sg]-midpoint(W)).sum(-1)
 lock[mid[(err>.056)|(wg>.025)]]=True
 # If a retained center cannot span a simplified edge without flipping its UV,
 # keep that edge subdivided. Apply each constraint to both adjacent quads.
 nextCorner=np.roll(cg,-1,1)
 span=np.stack([cg,nextCorner,gg],axis=2)
 left=np.stack([cg,sg,gg],axis=2)
 right=np.stack([sg,nextCorner,gg],axis=2)
 badSpan=~valid(span)
 badKeep=~valid(left)|~valid(right)
 centerbad=(np.linalg.norm(tv[gg[:,0]]-tv[cg].mean(1),axis=-1)>.065)|(np.abs(W[gg[:,0]]-W[cg].mean(1)).sum(-1)>.025)
 # Preserve the actual donor diagonal (one left-hand quad has a different split).
 low=cg[:,[0,1,2,0,2,3]].reshape(-1,2,3)
 alt=tri[::2,0]!=tri[1::2,0]
 low[alt]=cg[alt][:,[0,1,3,1,2,3]].reshape(-1,2,3)
 badlow=(~valid(low)).any(1)|centerbad
 while True:
  state=full.sum(),lock.sum()
  lock[mid[full].ravel()]=True
  fan=(~full)&(badlow|lock[mid].any(1))
  lock[mid[fan[:,None]&badSpan]]=True
  full |= (lock[mid]&badKeep).any(1)
  if state==(full.sum(),lock.sum()):break
 coarse=~(full|fan)
 mask=fan[:,None]&lock[mid]
 pieces=[oldF[full].reshape(-1,3),low[coarse].reshape(-1,3),span[fan[:,None]&~lock[mid]],left[mask],right[mask]]
 output=np.concatenate(pieces)
 def edges(t):
  e=np.sort(t[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1)
  a,b=np.unique(e,axis=0,return_counts=True)
  return a[b!=2]
 for idx in (np.arange(len(tv)),allid):
  assert np.array_equal(edges(idx[output]),edges(idx[tt])),side
 nuv=area2(tu[output])
 assert np.count_nonzero(nuv>=0)==np.count_nonzero(oldUV>=0)
 assert (np.linalg.norm(area3(tv[output]),axis=-1)>1e-10).all()
 assert len(np.unique(np.sort(allid[output],axis=1),axis=0))==len(output)
 print(side,len(tt),len(output),full.sum(),fan.sum(),coarse.sum(),'UV inherited',np.count_nonzero(nuv==0),np.count_nonzero(nuv>0),'wrist boundary',len(edges(allid[tt])),'max mid dist',err[~lock[mid]].max(),'werr',wg[~lock[mid]].max())
 result[side]=output.astype(np.int32)
np.savez(out/'work/hands68.npz',**result)
