from components import D
from sk import *
import pickle,struct,numpy as np
from pathlib import Path
B=pickle.load(open('readback','rb'))
targets=[16,*range(19,38),*range(41,54)]
f=NifFile(os.path.abspath('Data/meshes/Nivea01/Nivea.nif'))
assert len(D)==len(B)==len(f.shapes)==78
def corners(row):
 n,v,t,u,file,w=row
 a=np.zeros((len(v),len(w)))
 for j,k in enumerate(sorted(w)):
  idx,val=zip(*w[k])
  a[list(idx),j]=val
 return np.c_[v,a][np.array(t)]
for i,(old,new,h) in enumerate(zip(D,B,f.shapes)):
 assert old[0]==new[0] and sorted(old[-1])==sorted(new[-1])
 for m in ['Diffuse','Normal']:
  p=Path('Data')/h.textures[m]
  assert p.is_file(),p
  if i in targets: assert p.name==('finery.dds' if m=='Diffuse' else 'finery_n.dds')
 if i not in targets:
  assert old==new,(i,new[0])
  continue
 a,b=corners(old),corners(new)
 ok=np.logical_or.reduce([np.isclose(a,np.roll(b,k,axis=1),rtol=0,atol=1.e-6).all((1,2)) for k in range(3)])
 assert ok.all(),(i,new[0],np.count_nonzero(~ok))
 u=np.asarray(new[3])
 assert np.isfinite(u).all() and u.min()>=0 and u.max()<=1
 print('Finery',i,new[0],len(new[2]),'faces, skin & geometry OK')
for p in Path('Data/textures/Nivea01').glob('finery*.dds'):
 data=p.read_bytes()
 assert data[:4]==b'DDS ' and struct.unpack_from('<II',data,12)==(2048,2048) and struct.unpack_from('<I',data,28)[0]==12
 fmt=struct.unpack_from('<I',data,128)[0]
 assert fmt in (98,99)
 print(p.name,'BC7',fmt,'2048x2048, 12 mip levels')
print('78 shapes;',len(targets),'finery shapes; all other 45 unchanged in readback;',sum(len(n[2]) for n in B),'triangles. All texture links OK.')

