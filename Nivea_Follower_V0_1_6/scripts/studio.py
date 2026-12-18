"""Render the decoded NIF in an identical light rig for both releases.
blender -b -t 8 --factory-startup --python-exit-code 1 -P studio.py -- before
blender -b -t 8 --factory-startup --python-exit-code 1 -P studio.py
"""
import bpy,pickle,bmesh,sys,numpy as np
from pathlib import Path
from mathutils import Vector
before='before' in sys.argv
src=Path('../fit15') if before else Path('.')
prefix='before_' if before else ''
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=True
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=2
s.cycles.sample_clamp_indirect=4.0
s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Skylight')
s.world.color=(.27,.27,.36)
try:
 p=bpy.context.preferences.addons['cycles'].preferences
 p.compute_device_type='OPTIX'
 p.refresh_devices()
 if any(d.type=='OPTIX' for d in p.devices):
  for d in p.devices:d.use=d.type=='OPTIX'
  s.cycles.device='GPU'
except Exception as e:print(e)
M={}
def make(file):
 mat=bpy.data.materials.new(file);mat.use_nodes=True
 t=mat.node_tree;n=t.nodes;connect=t.links.new
 a=next(x for x in n if x.type=='BSDF_PRINCIPLED');a.location=(60,300)
 def tex(f,y,raw=False):
  tx=n.new('ShaderNodeTexImage');tx.location=(-910,y)
  im=bpy.data.images.load(str((src/'decode'/f).resolve()))
  if raw:im.colorspace_settings.name='Non-Color';im.alpha_mode='CHANNEL_PACKED'
  im.pack();tx.image=im
  return tx
 tx=tex(Path(file).stem+'.png',340)
 connect(tx.outputs[0],a.inputs['Base Color'])
 a.inputs['Roughness'].default_value={'jewel.dds':.32,'braid.dds':.28,'pumps.dds':.52}.get(file,.46)
 a.inputs['Metallic'].default_value=.35 if file in ('braid.dds','jewel.dds') else 0.
 if file in ('satin.dds','finery.dds'):
  nm=tex(Path(file).stem+'_n.png',0,True)
  # Convert DirectX tangent Y to Blender convention and read spec strength.
  sep=n.new('ShaderNodeSeparateColor');sep.location=(-615,0)
  inv=n.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;inv.location=(-430,-90)
  comb=n.new('ShaderNodeCombineColor');comb.location=(-240,-5)
  connect(nm.outputs[0],sep.inputs[0])
  connect(sep.outputs[1],inv.inputs[1])
  for j in range(3):connect(inv.outputs[0] if j==1 else sep.outputs[j],comb.inputs[j])
  normal=n.new('ShaderNodeNormalMap');normal.location=(-105,-120)
  connect(comb.outputs[0],normal.inputs['Color']);connect(normal.outputs[0],a.inputs['Normal'])
  rough=n.new('ShaderNodeMapRange');rough.location=(-435,-325)
  rough.inputs[3].default_value=.49;rough.inputs[4].default_value=.21
  connect(nm.outputs[1],rough.inputs[0]);connect(rough.outputs[0],a.inputs['Roughness'])
  a.inputs['Coat Weight'].default_value=.15
  if file=='finery.dds':
   rough.inputs[3].default_value=.52;rough.inputs[4].default_value=.205
   metal=n.new('ShaderNodeMapRange');metal.location=(-425,-570)
   metal.inputs[1].default_value=.22;metal.inputs[2].default_value=.89
   metal.inputs[3].default_value=.04;metal.inputs[4].default_value=.42
   connect(nm.outputs[1],metal.inputs[0]);connect(metal.outputs[0],a.inputs['Metallic'])
 return mat
sys.path.insert(0,str(Path('../lib/io_scene_nifly').resolve()))
from pyn.pynifly import NifFile
NifFile.Load(str(Path('../lib/io_scene_nifly/NiflyDLL.dll').resolve()))
nif=NifFile(str((src/'Data/meshes/Nivea01/Nivea.nif').resolve()))
norms=[np.array(h.normals,dtype=np.float32) for h in nif.shapes]
obs=[]
for j,(name,V,T,U,file,W) in enumerate( pickle.load(open(src/'readback','rb'))):
 m=bpy.data.meshes.new(name);m.from_pydata(V,[],T);m.update()
 o=bpy.data.objects.new(name,m);s.collection.objects.link(o);obs.append(o)
 m.polygons.foreach_set('use_smooth',np.ones(len(T),bool))
 m.normals_split_custom_set_from_vertices(norms[j].tolist())
 uv=m.uv_layers.new()
 uv.data.foreach_set('uv',np.array(U,dtype='f')[np.array(T)].flatten())
 for k,w in W.items():
  a=o.vertex_groups.new(name=k)
  for i,v in w:a.add([i],v,'REPLACE')
 if file not in M:M[file]=make(file)
 mat=M[file]
 if name in ('Hand.R','Hand.L') and file=='jewel.dds':
  mat=mat.copy();mat.name='Hands | jewel.dds'
  a=next(x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
  a.inputs['Metallic'].default_value=0.;a.inputs['Roughness'].default_value=.52
 m.materials.append(mat)
exec(Path('rig.inc').read_text())
bpy.ops.object.camera_add();c=s.camera=bpy.context.object;c.data.type='ORTHO';c.data.clip_end=1200
bpy.ops.mesh.primitive_plane_add(size=4000,location=(0,0,-.06))
floor=bpy.context.object;floor.name='Studio | dusk'
floor.data.materials.append(bpy.data.materials.new('Dusk'))
floor.active_material.diffuse_color=(.10,.103,.153,1)
floor.active_material.use_nodes=True
floor.active_material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.042,.051,.092,1)
floor.active_material.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.77
# Broad three point lighting stays consistent in both versions.
bpy.ops.mesh.primitive_plane_add(size=1800,location=(0,-96,74),rotation=(1.5707963,0,0))
wall=bpy.context.object;wall.name='Studio | backdrop'
wall.data.materials.append(floor.active_material)
lights=[]
def softbox(name,offset,size,power,col):
 l=bpy.data.lights.new(name,'AREA');l.energy=power;l.color=col;l.shape='DISK';l.size=size
 o=bpy.data.objects.new(name,l);s.collection.objects.link(o)
 o.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
 lights.append((o,Vector(offset),size,power))
softbox('Silk',(-29,51,48),49,58000,(1,.92,.88))
softbox('Opal',(44,35,14),39,29000,(.79,.86,1))
softbox('Edge',(-28,-40,36),38,76000,(.88,.89,1))
softbox('Fill',(9,29,-4),32,9000,(.85,.86,1))
def show(n,target,direction,width,w,h):
 scale=2.35 if n=='full' else 1
 for o,offset,size,power in lights:
  o.location=Vector(target)+offset*scale
  o.data.size=size*scale;o.data.energy=power*scale**2*(1.5 if n in ("ankle","wrist") and o.name=="Fill" else (0.32 if o.name=="Fill" else 1))
 c.location=Vector(target)+Vector(direction).normalized()*290
 c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler()
 c.data.ortho_scale=width;s.render.resolution_x=w;s.render.resolution_y=h
 s.render.filepath=str(Path(prefix+n+'.png').resolve());bpy.ops.render.render(write_still=True)
show('waist',(-7.4,7.2,68.2),(-.32,1,.06),29,1100,1380)
show('temple',(-6,4,115.4),(-.63,1,.02),20.5,990,1152)
show('bodice',(0,8,96),(.16,1,.14),26,1000,1120)
show('wrist',(27,0,71),(-.56,1,-.18),20,900,1070)
show('ankle',(13,-2,10.1),(.38,1,.04),23,960,1120)
show('full',(0,-3,67),(.08,1,.025),148,1120,1630)
if not before:
 s.render.filepath='//full.png'
 s.cycles.device='CPU'
 bpy.context.preferences.filepaths.save_version=0
 for o in bpy.context.selected_objects:o.select_set(False)
 R.select_set(True);bpy.context.view_layer.objects.active=R
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   a=area.spaces.active;a.region_3d.view_perspective='CAMERA'
   a.shading.type='SOLID';a.shading.color_type='TEXTURE';a.overlay.show_overlays=False
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('Nivea_SE_Readback.blend').resolve()),compress=True)

