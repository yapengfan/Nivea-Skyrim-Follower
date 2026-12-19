"""Rebuild only the skin records in the sealed 0.2.3 SSE follower body."""
from pathlib import Path
import sys,os,struct,hashlib
root=Path(__file__).resolve().parents[1]
p=Path(os.environ['PORT'])
sys.path[:0]=[str(p/d) for d in ['deps','local17','lib/io_scene_nifly']]
import numpy as np
from pyn.pynifly import NifFile
NifFile.Load(str(p/'lib/io_scene_nifly/NiflyDLL.dll'))
rel=Path('Data/meshes/Nivea01/Nivea.nif')
src=root.parent/'Nivea_Follower_V0_2_3/build'/rel
if not src.is_file():src=Path(os.environ['MOD'])/Path(*rel.parts[1:])
dst=root/'build'/rel
assert hashlib.sha256(src.read_bytes()).hexdigest()=='d467c5f763d6d182515ef5e4c26fdfd2dac266ab9a01114e0e29f816ff44f0a4'
nf=NifFile(str(src))
H='NPC Head [Head]';N='NPC Neck [Neck]';S='NPC Spine2 [Spn2]'
b=src.read_bytes();read=lambda f,o:struct.unpack_from('<'+f,b,o)[0]
i=b.find(b'\n')+1+4+1+4
nb=read('I',i);i+=8
for _ in range(3):i+=1+b[i]
nt=read('H',i);i+=2;ty=[]
for _ in range(nt):
 n=read('I',i);i+=4;ty.append(b[i:i+n].decode());i+=n
ids=np.frombuffer(b,'<u2',nb,i);i+=2*nb
ioff=i;sizes=np.frombuffer(b,'<u4',nb,i);i+=4*nb
ns=read('I',i);i+=8
for _ in range(ns):i+=4+read('I',i)
assert read('I',i)==0;i+=4
offset=np.r_[0,np.cumsum(sizes)].astype(int)+i
blocks=[b[o:f] for o,f in zip(offset,offset[1:])]

def ease(x):
 q=x.clip(0,1)
 return q*q*(3-2*q)
# Keep every face layer and its attachment on a common blend. Avoid
# distributing a sharp head/neck change across the two rings under the chin.
share=.15625
def fit(name,v,d):
 x,y,z=v.T;zero=z*0
 neck=d.get(N,zero);head=d.get(H,zero);sp=d.get(S,zero)
 # Keep the existing weights at the free ends of the long hair exactly.
 blend=ease((z-90.)/15.)
 hd=head*(1.-(1.-share)*blend);nk=neck+head-hd;st=sp.copy()
 if name in ('Niv00_silk','Niv78_bridal','Niv79_bridal','Niv80_bridal','Niv37_face'):
  use=neck>0 if name=='Niv37_face' else (neck+head)>0
  tot=sp+neck+head
  # Niv37 has the skin tube extending inside the standing collar.
  # The collar is an independent piece and needs much less torque.
  # Blend the adjacent surfaces together at the rim to keep the skin
  # inside the collar even during opposing neck and head rotations.
  skin=name=='Niv37_face'
  follow=ease((z-99.8)/9.8) if skin else .82*ease((z-100.8)/8.7)
  upper=(1. if skin else .72)*ease((z-103.9)/5.65)
  follow=np.minimum(follow*tot,neck+head)
  tip=np.minimum(follow,upper*share*tot) if H in d else zero
  hd=np.where(use,tip,hd);nk=np.where(use,follow-tip,nk);st=np.where(use,tot-follow,st)
 # Fold negligible weights into the strongest influence on this chain.
 cols=np.stack([hd,nk,st],axis=1)
 k=np.argmax(cols,axis=1)
 small=(cols<.00018)
 tiny=(cols*small).sum(1)
 cols[small]=0.
 cols[np.arange(len(z)),k]+=tiny
 for ix,n in enumerate([H,N,S]):
  if n in d or cols[:,ix].max()>0:d[n]=np.where(z>90,cols[:,ix],d.get(n,zero))
 return d
def info(h):
 inst=h.properties.skinInstanceID
 data,part=struct.unpack_from('<II',blocks[inst])
 assert [ty[ids[i]] for i in (inst,data,part)]==['BSDismemberSkinInstance','NiSkinData','NiSkinPartition']
 return inst,data,part
def record(h):
 _,a,_=info(h);s=blocks[a];cur=57;rec={}
 for name,id in zip(h.bone_names,h.bone_ids):
  num=struct.unpack_from('<H',s,cur+68)[0]
  rec[name]=(id,s[cur:cur+52],s[cur:cur+70+num*6])
  cur+=70+num*6
 assert cur==len(s)
 return rec
bones=record(nf.shapes[0])
def pack(s,*a):return struct.pack('<'+s,*a)
def change(h):
 if N not in h.bone_names and H not in h.bone_names:return
 v=np.array(h.verts);n=len(v);t=len(h.tris)
 ii,di,pi=info(h);instance,data,part=[blocks[k] for k in (ii,di,pi)]
 rec=record(h);num=len(rec)
 q=20+n*40
 assert struct.unpack_from('<III',part)==(1,n*40,40)
 assert struct.unpack_from('<5H',part,q)==(n,t,num,0,4)
 assert np.array_equal(np.frombuffer(part,'<u2',num,q+10),np.arange(num))
 vm=q+10+num*2
 assert np.array_equal(np.frombuffer(part,'<u2',n,vm+1),np.arange(n))
 off=vm+2*n+2
 ft=off+16*n
 ib=ft+6*t+2
 assert part[ft]==part[ib-1]==1 and len(part)==ib+4*n+10+6*t
 weights=np.frombuffer(part,'<f',n*4,off).reshape(n,4)
 index=np.frombuffer(part,'u1',n*4,ib).reshape(n,4)
 # The full partition sorts weights by value. The interleaved SSE stream
 # and the bone records use the original bone order and binary16 values.
 vis=np.ndarray((n,4),'B',part,56,(40,1))
 vw=np.ndarray((n,4),'<f2',part,48,(40,2))
 d={nm:np.where(vis==i,vw,0.).sum(1).astype(float) for i,nm in enumerate(rec)}
 for i,nm in enumerate(rec):
  assert np.max(abs(np.where(index==i,weights,0.).sum(1)-d[nm]))<.0006
 old=d.copy();d=fit(h.name,v,d)
 a=np.stack(list(d.values()),axis=1)
 altered=np.any(a!=np.stack([old.get(key,np.zeros(n)) for key in d],axis=1),axis=1)
 if not altered.any():return
 assert (a>0).sum(1).max()<=4 and abs(a.sum(1)-1).max()<.0006 and a.min()>=-1e-7
 allowed=[i for i,key in enumerate(d) if key in (H,N,S)]
 largest=np.asarray(allowed)[a[:,allowed].argmax(1)]
 a[altered,largest[altered]]+=1.-a[altered].sum(1)
 a=a.astype('<f2').astype(float)
 for i,key in enumerate(d):d[key]=a[:,i]
 m=len(d)
 # Maintain the original four-weight SSE vertex layout. Index numbers are
 # relative to this partition, not global skeleton node IDs.
 newidx=np.argsort(-a,axis=1,kind='stable')[:,:4].astype('u1')
 newwt=np.take_along_axis(a,newidx,1).astype('<f4')
 if m<4:
  newidx=np.pad(newidx,((0,0),(0,4-m)))
  newwt=np.pad(newwt,((0,0),(0,4-m)))
 newidx[newwt==0]=0
 newwt[~altered]=weights[~altered]
 newidx[~altered]=index[~altered]
 stream=bytearray(part[:q])
 np.ndarray((n,4),'<f2',stream,48,(40,2))[altered]=newwt[altered]
 np.ndarray((n,4),'B',stream,56,(40,1))[altered]=newidx[altered]
 # Only the extra full-precision table is normalized. Dividing the GPU
 # stream again would round some unrelated clavicle weights twice.
 newwt[altered]/=newwt[altered].sum(1,keepdims=True)
 assert np.array_equal(np.ndarray((n,3),'<f4',stream,20,(40,4)),v)
 blocks[pi]=bytes(stream)+pack('5H',n,t,m,0,4)+np.arange(m,dtype='<u2').tobytes()+part[vm:off]+newwt.tobytes()+part[ft:ib]+newidx.tobytes()+part[ib+4*n:]
 boneids=[];skin=data[:52]+pack('IB',m,1)
 for key,w in d.items():
  bid,bind,original=rec[key] if key in rec else bones[key]
  boneids.append(bid)
  if key in old and np.array_equal(old[key],w):
   skin+=original;continue
  live=np.where(w>0)[0]
  assert len(live)
  # Sphere in bind-bone local space. Conservative bounds cover all vertices.
  tr=np.frombuffer(bind,'<f4').astype(float)
  pts=v[live]@tr[:9].reshape(3,3).T*tr[12]+tr[9:12]
  center=(pts.max(0)+pts.min(0))*.5
  radius=np.linalg.norm(pts-center,axis=1).max()+.001
  pairs=np.empty(len(live),dtype=[('i','<u2'),('w','<f4')])
  pairs['i']=live;pairs['w']=w[live]
  skin+=bind+pack('4fH',*center,radius,len(live))+pairs.tobytes()
 blocks[di]=skin
 blocks[ii]=instance[:12]+pack('I',m)+np.asarray(boneids,dtype='<u4').tobytes()+instance[16+num*4:]
if __name__=='__main__':
 for h in nf.shapes:change(h)
 out=b[:ioff]+np.asarray([len(q) for q in blocks],dtype='<u4').tobytes()+b[ioff+4*nb:offset[0]]+b''.join(blocks)+b[offset[-1]:]
 dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(out)
 print(len(out),hashlib.sha256(out).hexdigest())
