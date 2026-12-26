"""Evaluate the donor at the neutral frame. Retain 620/621 relief, record brow geometry separately."""
from pathlib import Path
import numpy as np,bpy,pickle
out=Path(__file__).resolve().parents[1]/'work'
s=bpy.context.scene;s.frame_set(1)
h=s.objects['Head and hair | connected shell']
data={}
def extract(o,n):
 bpy.context.view_layer.update()
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.data;m.calc_loop_triangles()
 x=np.array([tuple(e.matrix_world@v.co) for v in m.vertices])
 t=np.array([p.vertices[:] for p in m.loop_triangles]);mi=np.array([p.material_index for p in m.loop_triangles])
 no=np.array([tuple((e.matrix_world.to_3x3().inverted().transposed()@v.normal).normalized()) for v in m.vertices])
 data[n]=(x,t,mi,no)
 print(n,len(x),len(t),x.min(0),x.max(0))
for o in [h]+[o for o in s.objects if o.name.startswith('Mouth |')]:
 print(o.name,[(m.name,m.show_viewport) for m in o.modifiers])
 print([(k.name,round(k.value,4)) for k in o.data.shape_keys.key_blocks if k.value])
 extract(o,o.name if o!=h else 'brows_on')
 if o!=h:
  m=o.data
  pigments={}
  for a in m.color_attributes:
   print(a.name,a.domain)
   pts=np.array([v.color[:] for v in a.data])
   if a.domain=='CORNER':
    idx=np.array([l.vertex_index for l in m.loops])
    val=np.zeros((len(m.vertices),4));val[idx]=pts
    print('split pigment max',np.max(abs(val[idx]-pts)))
    pts=val
   pigments[a.name]=pts
   print(pts.min(0),pts.max(0),pts[:6])
  data[o.name+'/pigment']=pigments
  for mat in m.materials:
   for a in mat.node_tree.nodes:
    print(mat.name,a.type,getattr(a,'blend_type',''),getattr(a,'layer_name',''),[(k.name,k.links[0].from_node.label or k.links[0].from_node.type if k.is_linked else (str(k.default_value) if k.name in ('Fac','Base Color','Strength') else '-')) for k in a.inputs if k.is_linked or k.name in ('Fac','Base Color','Strength')])
h.modifiers['621 | Brow contact'].show_viewport=False
extract(h,h.name)
for k in ['620 | Perioral contour','620 | Subnasal transition']:
 a=h.data.shape_keys.key_blocks[k]
 print(k,a.value)
 a.mute=True
extract(h,'pre620')
pickle.dump(data,open(out/'contact.p','wb'),protocol=4)
