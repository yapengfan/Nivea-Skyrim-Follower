import bpy,numpy as np,os,pickle,json
from pathlib import Path
out=Path(os.environ['OUT'])/'work';out.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene;s.frame_set(1)
rig=s.objects['Dragon Girl | Rig']
rig.data.pose_position='REST'
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
data={}
for name in json.loads((Path(os.environ['V'])/'checks/visible_meshes.json').read_text(encoding='utf8')):
 n=name['name'];o=s.objects[n]
 if not n.startswith(('Hand','Blossom','Couture |','Silver filaments','V48 |','417 |','418 |','Garter |','550 |','Tail |','Wing_','Horn.')): continue
 e=o.evaluated_get(dg);m=e.data; m.calc_loop_triangles()
 v=np.array([tuple(e.matrix_world@x.co) for x in m.vertices])
 ix=np.array([x.vertex_index for x in m.loops])
 t=np.array([x.loops[:] for x in m.loop_triangles])
 mat=[a.name for a in m.materials]
 mi=np.array([x.material_index for x in m.loop_triangles])
 uvs={a.name:np.array([q.uv[:] for q in a.data]) for a in m.uv_layers}
 no=np.array([tuple((e.matrix_world.to_3x3().inverted().transposed()@x.normal).normalized()) for x in m.loops])
 data[n]=(v,ix,t,mi,mat,uvs,no)
 print(n,len(v),len(t),list(uvs),np.unique(mi,return_counts=True),flush=True)
pickle.dump(data,open(out/'donor.p','wb'),protocol=4)
print('Read V6.8:',len(data),len(rig.data.bones),flush=True)
