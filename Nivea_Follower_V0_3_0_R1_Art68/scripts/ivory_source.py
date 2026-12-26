import bpy,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
mat=bpy.context.scene.objects['Horn.L'].data.materials[0]
for n in mat.node_tree.nodes:
 print(n.type,n.label,[(i.name,i.links[0].from_node.label,i.links[0].from_socket.name) for i in n.inputs if i.is_linked],getattr(n,'uv_map',''))
 if n.type=='TEX_IMAGE':
  im=n.image
  print(im.name,im.filepath,im.size[:],im.colorspace_settings.name,im.alpha_mode)
  a=np.empty(im.size[0]*im.size[1]*4,dtype='f')
  im.pixels.foreach_get(a);a=a.reshape(im.size[1],im.size[0],4)[::-1]
  print(a.min((0,1)),a.max((0,1)))
  np.save(root/'work/keratin.npy',a)
 if n.type=='VALTORGB':print(n.color_ramp.interpolation,[(e.position,e.color[:]) for e in n.color_ramp.elements])
