from sk import *
import pickle,json,numpy as np
from pathlib import Path
f=NifFile(os.path.abspath('Data/meshes/Nivea01/Nivea.nif'))
D=[];log=json.load(open('shapes.json'))
assert len(f.shapes)==78
for h,(name,n,nv,nt,nb) in zip(f.shapes,log):
 assert h.name==name and len(h.verts)==nv and len(h.tris)==nt and len(h.bone_names)==nb
 assert h.partitions[0].id==32 and len(h.partition_tris)==nt
 W=h.bone_weights
 tot=np.zeros(nv);counts=tot.copy()
 for k,val in W.items():
  xf=ref.get_node_xform_to_global(k);iv=h.get_shape_skin_to_bone(k)
  assert np.linalg.norm(np.array(xf.translation)+np.array(xf.rotation)@np.array(iv.translation)*xf.scale)<.003
  assert np.linalg.norm(np.array(xf.rotation)@np.array(iv.rotation)*xf.scale*iv.scale-np.eye(3))<.002
  for i,w in val:tot[i]+=w;counts[i]+=1
 assert np.abs(tot-1).max()<.003 and counts.max()<=4,(n,tot.min(),tot.max(),counts.max())
 assert np.isfinite(h.normals).all() and np.min(np.linalg.norm(h.normals,axis=1))>.9
 D.append((n,h.verts,h.tris,[(u,1-v) for u,v in h.uvs],h.textures['Diffuse'].split(chr(92))[-1],W))
print('ok',len(D),sum(t[2] for t in log),sum(t[3] for t in log))
pickle.dump(D,open('readback','wb'))

