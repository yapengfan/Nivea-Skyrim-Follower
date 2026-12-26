"""Subset and repack SSE skin streams, with optional per-corner UV charts."""
from blocks68 import *
def norm(v):
 return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-18)
def det(uv):
 d=uv[:,1:]-uv[:,:1];return d[:,0,0]*d[:,1,1]-d[:,1,0]*d[:,0,1]
def fix_uv(uv):
 # SSE stores half floats. Nudge a corner by one representable step as needed.
 raw=np.asarray(uv)*[1,-1]+[0,1]
 target=det(raw)
 q=raw.astype('<f2').astype(float)
 for i in np.flatnonzero((det(q)*target<=0)|(abs(det(q))<1.e-12)):
  if abs(target[i])<1.e-16:
   c=q[i].mean(axis=0)
   q[i]=(c+np.array([[-.0006,0],[.0006,0],[0,.0006]])).astype('f2')
   continue
  for _ in range(4):
   if target[i]*det(q[i:i+1])[0]>0:break
   a=q[i]
   opts=np.broadcast_to(a,(12,3,2)).copy()
   for j in range(12):
    u,k=(j//4,(j//2)%2);opts[j,u,k]=np.nextafter(np.float16(a[u,k]),np.float16(1 if j%2 else -1))
   q[i]=opts[np.argmax(np.sign(target[i])*det(opts))]
 assert np.isfinite(q).all() and (abs(det(q))>0).all()
 return q
def tspace(st,t):
 # Skyrim stores dP/dV in the three consecutive bytes. dP/dU is split across X,Y,Z.
 v=st[:,:12].copy().view('<f4').astype(float);uv=st[:,16:20].copy().view('<f2').astype(float)
 n=norm(st[:,20:23]/127.5-1)
 duv=uv[t[:,1:]]-uv[t[:,:1]];d=v[t[:,1:]]-v[t[:,:1]]
 f=norm(np.linalg.solve(duv,d))
 acc=np.zeros((len(v),2,3))
 for j in range(3):np.add.at(acc,t[:,j],f)
 tv=acc[:,1];tv-=n*(tv*n).sum(1)[:,None]
 tk=norm(np.cross(n,acc[:,0]))
 bad=np.linalg.norm(tv,axis=1)<1e-6;tv[bad]=tk[bad]
 tv=norm(tv);tu=norm(np.cross(n,tv));tu[(tu*acc[:,0]).sum(1)<0]*=-1
 assert (np.linalg.norm(tv,axis=1)>.99).all()
 enc=lambda a:np.clip(np.rint((a+1)*127.5),0,255).astype('u1')
 st[:,24:27]=enc(tv);st[:,12:16]=tu[:,0].astype('<f4').view('u1').reshape(-1,4);st[:,[23,27]]=enc(tu[:,1:])
def texture(h,stem):
 idx=h.shader.properties.textureSetID
 assert ty[ids[idx]]=='BSShaderTextureSet'
 block=blocks[idx]
 for kind,suffix in [('Diffuse','.dds'),('Normal','_n.dds')]:
  a=h.textures[kind].encode();b=('textures'+chr(92)+'Nivea01'+chr(92)+stem+suffix).encode()
  old=pack('I',len(a))+a
  assert block.count(old)==1
  block=block.replace(old,pack('I',len(b))+b)
 blocks[idx]=block
def rewrite(h,K,uv=None,tex=None):
 # K is the triangle list in old R1 indices. New vertices are seam copies only.
 K=np.asarray(K,dtype=int)
 n=len(h.verts);count=len(h.tris);m=len(h.bone_names)
 assert K.min()>=0 and K.max()<n and K.shape[1]==3
 _,di,pi=info(h);p=blocks[pi];sd=blocks[di]
 q=20+n*40;l=struct.unpack_from('<H',p,q)[0];vm=q+10+2*m
 off=vm+2*l+2;ft=off+16*l;ib=ft+6*count+2
 assert struct.unpack_from('<III',p)==(1,40*n,40)
 assert p[ft]==p[ib-1]==1 and len(p)==ib+4*l+10+6*count
 assert np.array_equal(np.frombuffer(p,'<u2',count*3,ft+1).reshape(-1,3),h.tris)
 if uv is None:
  keep,t=np.unique(K,return_inverse=True)
 else:
  u=fix_uv(uv);sgn=np.sign(det(u))
  key=np.column_stack([K.ravel(),u.reshape(-1,2),sgn.repeat(3)])
  key,t=np.unique(key,axis=0,return_inverse=True);keep=key[:,0].astype(int)
 t=t.reshape(-1,3)
 a=len(keep);b=len(t)
 assert a<65535 and b<65535
 tri=t.astype('<u2').tobytes()
 st=np.frombuffer(p,'u1',40*n,20).reshape(n,40)[keep].copy()
 if uv is not None:
  st[:,16:20]=key[:,1:3].astype('<f2').view('u1').reshape(-1,4)
  tspace(st,t)
 vmold=np.frombuffer(p,'<u2',l,vm+1)
 rows=np.searchsorted(vmold,keep)
 assert np.array_equal(vmold[rows],keep)
 wt=np.frombuffer(p,'V16',l,off)[rows].tobytes();idx=np.frombuffer(p,'V4',l,ib)[rows].tobytes()
 blocks[pi]=(p[:4]+pack('I',40*a)+p[8:20]+st.tobytes()+pack('HH',a,b)+p[q+4:vm+1]+
             np.arange(a,dtype='<u2').tobytes()+b'\x01'+wt+b'\x01'+tri+b'\x01'+idx+p[ib+4*l:ib+4*l+10]+tri)
 dt=[('i','<u2'),('w','<f4')];skin=sd[:57]
 for nm,(_,_,rec) in record(h).items():
  srcwt=np.frombuffer(rec,dt,offset=70)
  f=np.zeros(n,dtype='<f4');f[srcwt['i']]=srcwt['w']
  live=np.flatnonzero(f[keep]>0)
  assert len(live), (h.name,nm)
  vals=np.empty(len(live),dt);vals['i']=live;vals['w']=f[keep[live]]
  skin+=rec[:68]+pack('H',len(live))+vals.tobytes()
 blocks[di]=skin
 if tex:texture(h,tex)
 return keep
def save():
 dst.parent.mkdir(parents=True,exist_ok=True)
 dst.write_bytes(b[:ioff]+np.asarray([len(q) for q in blocks],'<u4').tobytes()+b[ioff+4*nb:offset[0]]+b''.join(blocks)+b[offset[-1]:])
