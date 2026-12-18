from sk import *
from pathlib import Path
from dressmesh import D
from arms import correct
from seams import split


import pickle,json,numpy as np
src=NifFile(os.path.abspath('../fit16/Data/meshes/Nivea01/Nivea.nif'))
game=NifFile();out=Path('Data/meshes/Nivea01/Nivea.nif').resolve()
game.initialize('SKYRIMSE',str(out),'NiNode','Nivea')

log=[]
def write(name,n,V,T,U,N,W,file):
 satin=file=='satin.dds'
 V=np.array(V).tolist();T=np.array(T).tolist();U=(np.array(U)*[1,-1]+[0,1]).tolist();N=np.array(N).tolist()
 V,T,U,N=[list(map(tuple,k)) for k in (V,T,U,N)]
 assert len(V)<65535 and len(W)<=80
 h=game.createShapeFromData(name,V,T,U,N,use_type=PynBufferTypes.BSTriShapeBufType)
 h.skin();h.set_global_to_skin(TransformBuf())
 for bn in W:h.add_bone(bn,ref.get_node_xform_to_global(bn))
 for bn,wt in W.items():
  tr=ref.get_node_xform_to_global(bn);R=np.array(tr.rotation).T
  iv=TransformBuf();iv.store(-R@np.array(tr.translation)/tr.scale,R,[1/tr.scale]*3)
  h.set_skin_to_bone_xform(bn,iv);h.setShapeWeights(bn,wt)
 h.set_partitions([SkyPartition(part_id=32,flags=257,name='SBP_32_BODY')],[32]*len(T))
 S=h.shader.properties
 S.Shader_Flags_1=0x80400303
 S.Shader_Flags_2=0x11
 S.Glossiness=42. if satin else 25.;S.Spec_Str=.43 if satin else .18
 if file=='silk.dds' and n.startswith(('GPT_','Dress','Sleeve')):S.Glossiness=33.;S.Spec_Str=.245
 if file=='finery.dds':S.Glossiness=47.;S.Spec_Str=.46
 h.save_shader_attributes()
 h.set_texture('Diffuse','textures/Nivea01/'.replace('/',chr(92))+file)
 h.set_texture('Normal','textures/Nivea01/'.replace('/',chr(92))+('finery_n.dds' if file=='finery.dds' else 'satin_n.dds' if satin else 'silk_n.dds'))
 log.append((name,n,len(V),len(T),len(W)))
for j,(n,v,t,u,file,w) in enumerate(D):
 h=src.shapes[j];no=np.array(h.normals)
 v,no,w=correct(j,np.array(v),np.array(t),no,w)
 if j in (0,2,3,4):v,t,u,no,w=split(j,v,np.asarray(t),u,no,w)
 write(h.name,n,v,t,u,no,w,file)
game.save()
json.dump(log,open('shapes.json','w'),indent=1)
print('saved',out)
