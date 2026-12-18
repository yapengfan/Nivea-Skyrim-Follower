from dressmesh import *
from arms import TARGETS,weights,correct
from seams import split
from sk import NifFile
import json,struct
from PIL import Image
R=pickle.load(open('readback','rb'))
f=NifFile(str(Path('Data/meshes/Nivea01/Nivea.nif').resolve()))
assert len(R)==len(D)==len(f.shapes)==78
def corners(v,t,u,w):
 a=np.c_[v,u,weights({k:w[k] for k in sorted(w)},len(v))]
 return a[np.array(t)]
print('SSE 0.1.7 - exported mesh validation')
for i,(old,new,h) in enumerate(zip(D,R,f.shapes)):
 assert old[0]==new[0] and old[4]==new[4] and sorted(old[5])==sorted(new[5])
 assert len(old[2])==len(new[2])
 for m in ['Diffuse','Normal']:
  assert (Path('Data')/h.textures[m]).is_file()
 if i not in TARGETS:
  assert old==new,old[0]
  continue
 n,v,t,u,file,w=old;v=np.array(v);t=np.array(t);u=np.array(u)
 a=np.array(v);norm=np.zeros_like(a);norm[:,1]=1.
 v,N,w=correct(i,v,t,norm,w)
 def cross(v):
  q=v[t];return np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
 assert not np.any((cross(a)*cross(v)).sum(1)<0)
 if i in [0,2,3,4]:
  U=u[t]
  v,t,u,N,w=split(i,v,t,u,N,w)
  area=lambda b:np.linalg.det(b[:,1:]-b[:,:1])
  assert not np.any((area(U)!=0)&(area(U)*area(u[t])<=0))
  assert u.min()>=0 and u.max()<=1
 _,V,T,B,_,W=new
 left=corners(v,t,u,w)
 right=corners(V,T,B,W)
 def matches(a,b):
  return np.all(np.logical_or.reduce([(np.abs(a-np.roll(b,r,axis=1))<=np.array([1.e-5]*3+[1.e-6]*2+[.0006]*(a.shape[-1]-5))).all((1,2)) for r in range(3)]))
 assert matches(left,right),n
 print('OK',i,n,len(T))
print('Unchanged meshes:',len(D)-len(TARGETS))
print('Total shapes, vertices, triangles:',len(R),sum(len(a[1]) for a in R),sum(len(a[2]) for a in R))
for n in ['silk','silk_n']:
 a=Path('Data/textures/Nivea01/'+n+'.dds').read_bytes()
 assert a[:4]==b'DDS ' and struct.unpack_from('<II',a,12)==(4096,4096) and struct.unpack_from('<I',a,28)[0]==13 and struct.unpack_from('<I',a,128)[0]==98
 assert len(a)==22369796
 print(n,'4096x4096 BC7 13 mips')
m=np.load('coverage.npy').reshape(1024,4,1024,4).any((1,3))
get=lambda n:np.frombuffer(Path(n).read_bytes(),offset=148,dtype='uint8',count=4096**2).reshape(1024,1024,16)
assert not np.any(get('Data/textures/Nivea01/silk.dds')[~m]!=get('../fit16/Data/textures/Nivea01/silk.dds')[~m])
print('Unchanged diffuse blocks outside patch:',int((~m).sum()))
print('UV face offsets:',sum((abs(a).sum(1)>0).sum() for a in np.load('shifts.npz').values()))
print('All NIF texture references verified. No gameplay test.')

