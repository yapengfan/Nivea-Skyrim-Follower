"""Read-only comparison of a serialized R1 Art68 NIF against its pinned source.
Usage: py -3.12 -B scripts/audit68.py with PORT, NIF set as for port68.py.
"""
from skin68 import *
import json
from collections import Counter
from pathlib import PureWindowsPath

def u16(x,i):return struct.unpack_from('<H',x,i)[0]
def digest(x):return hashlib.sha256(x).hexdigest()
def count(x):return int(np.count_nonzero(x))
def data(path):
 raw=path.read_bytes()
 assert raw[:ioff]==b[:ioff], 'unexpected header, block sequence or class'
 n=np.frombuffer(raw,'<u4',nb,ioff)
 bounds=np.r_[offset[0],offset[0]+np.cumsum(n)].astype(int)
 assert raw[ioff+4*nb:bounds[0]]==b[ioff+4*nb:offset[0]] and raw[bounds[-1]:]==b[offset[-1]:]
 return [raw[i:j] for i,j in zip(bounds,bounds[1:])]

def part(h,p):
 n,t,m=len(h.verts),len(h.tris),len(h.bone_names)
 q=20+40*n;l=u16(p,q);vm=q+10+2*m;off=vm+2*l+2;ft=off+16*l;ib=ft+6*t+2
 assert struct.unpack_from('<III',p)==(1,40*n,40)
 assert struct.unpack_from('<5H',p,q)==(l,t,m,0,4)
 assert len(p)==ib+4*l+10+6*t and p[vm]==p[off-1]==p[ft]==p[ib-1]==1
 assert np.array_equal(np.frombuffer(p,'<u2',m,q+10),np.arange(m))
 rows=np.frombuffer(p,'<u2',l,vm+1)
 tri=np.array(h.tris)
 assert np.all(np.diff(rows.astype(int))>0) and np.array_equal(rows,np.unique(tri))
 for i in [ft+1,ib+4*l+10]:
  assert np.array_equal(np.frombuffer(p,'<u2',3*t,i).reshape(-1,3),tri)
 st=np.frombuffer(p,'u1',40*n,20).reshape(n,40)
 w=np.frombuffer(p,'<f4',4*l,off).reshape(-1,4)
 idx=np.frombuffer(p,'u1',4*l,ib).reshape(-1,4)
 assert np.isfinite(w).all() and w.min()>=0 and np.max(abs(w.sum(1)-1))<.0006
 assert (idx[w>0]<m).all() and np.array_equal(st[:,:12].copy().view('<f4'),h.verts)
 assert np.array_equal(st[:,16:20].copy().view('<f2'),h.uvs)
 return st,rows,w,idx,(p[8:20],p[ib+4*l:ib+4*l+10])

def weights(h):
 a=np.zeros((len(h.verts),len(h.bone_names)))
 for j,key in enumerate(h.bone_names):
  i,w=zip(*h.bone_weights[key]);a[list(i),j]=w
 return a

contact=dict(np.load(root/'work/contacts.npz'))
def check_shape(h,g,K,old,new):
 assert (h.bone_names,h.bone_ids)==(g.bone_names,g.bone_ids)
 assert len(K)==len(g.verts) and K.min()>=0 and K.max()<len(h.verts)
 mask=np.zeros(len(K),bool)
 if h.name in contact:
  c=contact[h.name];assert np.unique(c[:,0]).size==len(c)
  mask[c[:,0].astype(int)]=True
  assert np.array_equal(np.array(g.verts)[mask],c[:,1:4])
  delta=np.array(g.verts)-np.array(h.verts)[K]
  if h.name in ['Niv37_face','Niv38_face','Niv39_face']:
   assert (delta[:,[0,2]]==0).all() and abs(delta).max()<.45
   if h.name=='Niv37_face':
    patch=np.load(root/'work/head_labels.npz')
    assert np.array_equal(mask,patch['normal']) and not np.any(delta[~(patch['brow']|patch['moved'])])
    assert np.unique(np.array(h.verts)[patch['moved']],axis=0).shape[0]==155
  else:
   assert mask.all() and np.max(np.ptp(delta,axis=0))<1.e-5 and np.linalg.norm(delta[0])<.4
   assert np.array_equal(np.array(h.normals)[K],g.normals)
 for key in ['verts','normals']:
  assert np.array_equal(np.asarray(getattr(h,key))[K][~mask],np.array(getattr(g,key))[~mask]),key
 wh=weights(h);wg=weights(g)
 assert np.array_equal(wh[K],wg) and np.isfinite(wg).all() and wg.min()>=0
 assert (wg>0).sum(1).max()<=4 and np.max(abs(wg.sum(1)-1))<.0006
 _,di,pi=info(h)
 a,am,aw,ai,ap=part(h,old[pi]);z,zm,zw,zi,zp=part(g,new[pi])
 assert ap==zp
 j=np.searchsorted(am,K[zm])
 assert np.array_equal(am[j],K[zm]) and np.array_equal(aw[j],zw) and np.array_equal(ai[j],zi)
 # Every 40-byte stream record is preserved except UV, tangent and bitangent.
 assert np.array_equal(a[K][:,28:40],z[:,28:40])
 assert np.array_equal(a[K][~mask][:,np.r_[0:12,20:23]],z[~mask][:,np.r_[0:12,20:23]])
 if mask.any():assert np.array_equal(z[mask,20:23],c[:,4:7])
 assert new[di][:57]==old[di][:57]
 q=57;dt=[('i','<u2'),('w','<f4')]
 for _,_,rec in record(h).values():
  buf=new[di];assert rec[:68]==buf[q:q+68]
  srcw=np.frombuffer(rec,dt,offset=70);oldw=np.zeros(len(h.verts));oldw[srcw['i']]=srcw['w']
  k=u16(buf,q+68);v=np.frombuffer(buf,dt,k,q+70)
  assert k and np.array_equal(np.flatnonzero(oldw[K]>0),v['i']) and np.array_equal(oldw[K][v['i']],v['w'])
  q+=70+6*k
 assert q==len(buf)
 uvchange=not np.array_equal(np.asarray(h.uvs)[K],g.uvs)
 if not uvchange:
  assert np.array_equal(a[K][~mask],z[~mask]),'unexpected tangent edits'
  if 'face' not in h.name:assert np.array_equal(a[K,12:],z[:,12:])
 else:
  tangent=z[:,24:27]/127.5-1
  bitangent=np.column_stack([z[:,12:16].copy().view('<f4'),z[:,[23,27]]/127.5-1])
  n=z[:,20:23]/127.5-1
  for axis in (tangent,bitangent):
   assert np.max(abs(np.linalg.norm(axis,axis=1)-1))<.012
   assert np.max(abs((axis*n).sum(1)))<.018
 return uvchange

def geometry(h):
 v=np.asarray(h.verts);t=np.asarray(h.tris);n=np.asarray(h.normals);u=np.asarray(h.uvs)
 assert min(len(v),len(t))>0 and max(len(v),len(t))<65535 and t.min()>=0 and t.max()<len(v)
 assert all(np.isfinite(a).all() for a in (v,n,u))
 a,b,c=v[t].transpose(1,0,2);cross=np.cross(b-a,c-a);area=np.linalg.norm(cross,axis=1)
 angular=(cross*n[t].mean(1)).sum(1)/np.maximum(area,1e-15)
 # Weld positions only for diagnostics; split UV vertices have duplicate XYZ.
 pts,weld=np.unique(v,axis=0,return_inverse=True);wt=weld.reshape(-1)[t]
 ed=wt[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
 keys=ed.min(1)*len(pts)+ed.max(1)
 _,inv,num=np.unique(keys,return_inverse=True,return_counts=True)
 balance=np.bincount(inv.reshape(-1),weights=np.sign(ed[:,1]-ed[:,0]))
 return dict(vertices=len(v),triangles=len(t),area_zero=count(area<=1e-10),uv_zero=count(det(u[t])==0),
             open_edges=count(num==1),multi_edges=count(num>2),winding_conflicts=count((num==2)&(abs(balance)>1)),
             normal_disagreements=count(angular<0)),np.flatnonzero(angular<0).tolist()

def retained_reversed(h,g,K):
 # Exact orientation is only comparable when a triangle survives the simplification.
 def canon(t):
  t=t.astype(np.int64,copy=False)
  i=np.argmin(t,axis=1)
  a=np.take_along_axis(t,(i[:,None]+np.arange(3))%3,axis=1)
  return (a[:,0]*65536+a[:,1])*65536+a[:,2]
 f=np.asarray(h.tris,dtype=np.int64)
 a=canon(f)
 faces=np.asarray(g.tris)
 t=K[faces]
 keep=np.isin(canon(t),a)
 # A lower total of bad UVs must not hide newly degenerate triangles.
 oldbad=a[det(np.array(h.uvs)[f])==0]
 newbad=canon(t[det(np.array(g.uvs)[faces])==0])
 return count(keep),count(~keep & np.isin(canon(t[:,::-1]),a)),count(~np.isin(newbad,oldbad))

def dds(name):
 ref=PureWindowsPath(name)
 assert not ref.is_absolute() and not ref.drive and '..' not in ref.parts and ref.parts[:2]==('textures','Nivea01') and ref.suffix.lower()=='.dds'
 paths=[(root/'Data').joinpath(*ref.parts),src.parents[2].joinpath(*ref.parts)]
 path=next(x for x in paths if x.is_file())
 with path.open('rb') as f:header=f.read(148)
 assert header[:8]==b'DDS |\0\0\0' and header[84:88]==b'DX10'
 h,w=struct.unpack_from('<II',header,12);level=struct.unpack_from('<I',header,28)[0]
 fmt,resource,flags,arr,_=struct.unpack_from('<5I',header,128)
 assert fmt in (98,99) and resource==3 and arr==1 and not flags and min(w,h)>0 and max(w,h).bit_length()==level
 expected=148+sum(16*((max(1,w>>i)+3)//4)*((max(1,h>>i)+3)//4) for i in range(level))
 assert expected==path.stat().st_size
 return dict(size=[w,h],mips=level,dxgi=fmt,overlay=path==paths[0],bytes=expected)

def audit():
 g=NifFile(str(dst));raw=data(dst)
 with np.load(root/'work/keep.npz') as d:keep={k:v.astype(np.int64) for k,v in d.items()}
 assert nf.game==g.game=='SKYRIMSE' and [s.name for s in nf.shapes]==[s.name for s in g.shapes]
 assert set(keep)<=set(h.name for h in nf.shapes)
 allowed=set();touched={i for i in range(nb) if raw[i]!=blocks[i]}
 errors=[];warnings={};changed={};tex=set();before=Counter();after=Counter();retained=flips=uvnew=0
 for h,s in zip(nf.shapes,g.shapes):
  key=h.name;K=keep.get(key,np.arange(len(h.verts)))
  try:
   ta=h.shader.properties.textureSetID
   if key in keep:allowed.update(info(h)[1:]);allowed.add(ta)
   if h.textures!=s.textures:
    assert key in keep and set(h.textures)==set(s.textures)
    assert all(h.textures[f]==s.textures[f] for f in h.textures if f not in ('Diffuse','Normal'))
   tex.update(s.textures.values())
   uv=check_shape(h,s,K,blocks,raw)
   old,_=geometry(h);cur,neg=geometry(s)
   before.update(old);after.update(cur)
   n,f,u=retained_reversed(h,s,K);retained+=n;flips+=f;uvnew+=u
   if u:errors.append(f'{key}: {u} newly collapsed UVs')
   if key not in keep:assert old==cur and not uv and not f
   else:
    changed[key]=dict(before=old,after=cur,new_uv=uv,retained=n,reversed=f)
    if f:errors.append(key+': retained triangle reversal')
    for k in ['area_zero','uv_zero','multi_edges','winding_conflicts']:
     if cur[k]>old[k]:errors.append(key+': increased '+k)
    if cur['normal_disagreements']>old['normal_disagreements']:
     warnings[key]=dict(old=old['normal_disagreements'],negative_normal_indices=neg)
    if cur['open_edges']>old['open_edges'] and not (s.shader.properties.Shader_Flags_2&16):
     warnings.setdefault(key,{})['single_sided_open_growth']=cur['open_edges']
  except Exception as exc:
   import traceback
   frame=traceback.extract_tb(exc.__traceback__)[-1]
   errors.append(f'{key} {type(exc).__name__} {exc} {frame.name} line {frame.lineno}')
 if touched-allowed:errors.append('Unexpected NIF blocks '+str(sorted(touched-allowed)))
 resolved={}
 for file in sorted(x for x in tex if x):
  try:resolved[file]=dds(file)
  except Exception as exc:errors.append(file+': invalid or missing DDS '+str(exc))
 return dict(ok=not errors,errors=errors,warnings=warnings,sha256=digest(dst.read_bytes()),
             shapes=len(g.shapes),changed_shapes=len(changed),bones=len({n for h in g.shapes for n in h.bone_names}),
             block_count=nb,blocks_changed=dict(Counter(ty[ids[k]] for k in touched)),
             before=dict(before),after=dict(after),retained=retained,retained_reversed=flips,
             new_zero_uv=uvnew,dds=len(resolved),textures=resolved,changes=changed)

if __name__=='__main__':
 result=audit()
 folder=root/'reports';folder.mkdir(exist_ok=True)
 (folder/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
 print(json.dumps({k:v for k,v in result.items() if k not in ('textures','changes')},indent=2))
 sys.exit(0 if result['ok'] else 1)
