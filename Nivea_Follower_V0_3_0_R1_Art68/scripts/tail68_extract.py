"""Read the unmodified Scale course and Nacre field from the packed donor."""
import bpy, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
m=bpy.context.scene.objects['Tail | scales'].data
tex=m.uv_layers['560 | Scale course']
mask=m.attributes['560 | Nacre field']
assert mask.domain=='POINT'
tt=np.array([f.loops[:] for f in m.loop_triangles])
idx=np.array([q.vertex_index for q in m.loops])
uv=np.array([q.uv[:] for q in tex.data])
field=np.array([q.value for q in mask.data])
print('Mesh',len(m.vertices),len(tt),uv.min(0),uv.max(0),field.min(),field.max())
np.savez(root/'work/tail_source.npz',ids=idx[tt],uv=uv[tt],field=field)
for n in m.materials[0].node_tree.nodes:
 print(n.label,n.type,[(i.name, i.links[0].from_node.label if i.is_linked else str(getattr(i,'default_value',''))) for i in n.inputs if (i.is_linked or n.type in ['MATH','MIX_RGB'])])
