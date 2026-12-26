import bpy,pickle,bmesh,sys,numpy as np
from pathlib import Path
from mathutils import Vector
before='before' in sys.argv
import os,json
loc=Path(__file__).resolve().parent
os.chdir(loc)
P=Path(os.environ['PORT'])
src=loc.parent
decode=src/'work/decode'
renders=loc.parent/'renders'
prefix='before_' if before else 'after_'
bpy.ops.wm.read_factory_settings(use_empty=True);renders.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=14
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
  folder=src/'work/skin' if not before and f in ('silk.png','pumps.png') else decode
  im=bpy.data.images.load(str((folder/f).resolve()))
  if raw:im.colorspace_settings.name='Non-Color';im.alpha_mode='CHANNEL_PACKED'
  im.pack();tx.image=im
  return tx
 tx=tex(Path(file).stem+'.png',340)
 connect(tx.outputs[0],a.inputs['Base Color'])
 if file=='lash54.dds':
  gate=n.new('ShaderNodeMath');gate.operation='GREATER_THAN';gate.inputs[1].default_value=30./255
  mult=n.new('ShaderNodeMath');mult.operation='MULTIPLY'
  connect(tx.outputs[1],gate.inputs[0]);connect(tx.outputs[1],mult.inputs[0]);connect(gate.outputs[0],mult.inputs[1]);connect(mult.outputs[0],a.inputs['Alpha'])
 if file in ('iris54.dds','lash54.dds'):
  a.inputs['Specular IOR Level'].default_value=.07

 a.inputs['Roughness'].default_value={'jewel.dds':.32,'braid.dds':.28,'pumps.dds':.52}.get(file,.46)
 a.inputs['Metallic'].default_value=.35 if file in ('braid.dds','jewel.dds') else 0.
 if file in ('bridal54.dds','satin.dds','finery.dds','silk.dds','tail68.dds','tassel68.dds','glint68.dds','ivory68.dds','wing68.dds'):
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
  if file=='silk.dds':
   rough.inputs[3].default_value=.508;rough.inputs[4].default_value=.267
   a.inputs['Coat Weight'].default_value=.026
  if file=='finery.dds':
   rough.inputs[3].default_value=.52;rough.inputs[4].default_value=.205
   metal=n.new('ShaderNodeMapRange');metal.location=(-425,-570)
   metal.inputs[1].default_value=.22;metal.inputs[2].default_value=.89
   metal.inputs[3].default_value=.04;metal.inputs[4].default_value=.42
   connect(nm.outputs[1],metal.inputs[0]);connect(metal.outputs[0],a.inputs['Metallic'])
 if 'albedo' in sys.argv:
  emission=n.new('ShaderNodeEmission')
  connect(tx.outputs[0],emission.inputs[0]);outnode=next(l for l in n if l.type=='OUTPUT_MATERIAL')
  if file=='lash54.dds':
   mix=n.new('ShaderNodeMixShader');tr=n.new('ShaderNodeBsdfTransparent')
   connect(tx.outputs[1],mix.inputs[0]);connect(tr.outputs[0],mix.inputs[1]);connect(emission.outputs[0],mix.inputs[2])
   emission=mix
  connect(emission.outputs[0],outnode.inputs[0])
 return mat
sys.path.insert(0,str((P/'lib/io_scene_nifly').resolve()))
from pyn.pynifly import NifFile
NifFile.Load(str((P/'lib/io_scene_nifly/NiflyDLL.dll').resolve()))
nif=NifFile(os.environ['NIF'] if before else str(src/'Data/meshes/Nivea01/Nivea.nif'))
norms=[np.array(h.normals,dtype=np.float32) for h in nif.shapes]
obs=[]
label=json.loads((Path(os.environ['S54'])/'reports/shapes.json').read_text(encoding='utf8'))
for j,h in enumerate(nif.shapes):
 assert label[j][0]==h.name
 name=label[j][1];V=h.verts;T=h.tris;U=[(a,1-b) for a,b in h.uvs];file=Path(h.textures['Diffuse']).name;W=h.bone_weights

 m=bpy.data.meshes.new(name);m.from_pydata(V,[],T);m.update()
 o=bpy.data.objects.new(name,m);s.collection.objects.link(o);obs.append(o)
 if not (h.shader.properties.Shader_Flags_1 & (1<<9)):o.visible_shadow=False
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
 scale=2.35 if n in ('side','full','flex','back','bend') else 1.55 if n in ('bodice','hem','arm','drape') else 1
 for o,offset,size,power in lights:
  o.location=Vector(target)+offset*scale
  o.data.size=size*scale;o.data.energy=power*scale**2*(1.5 if n in ("ankle","wrist") and o.name=="Fill" else (0.32 if o.name=="Fill" else 1))
 axis=Vector((direction[0],direction[1],0)).normalized()
 wall.location=Vector((0,0,73))-axis*(159 if scale>2 else 123)
 wall.rotation_euler=axis.to_track_quat('Z','Y').to_euler()
 c.location=Vector(target)+Vector(direction).normalized()*290
 c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler()
 c.data.ortho_scale=width;s.render.resolution_x=w;s.render.resolution_y=h
 s.render.filepath=str((renders/(('pigment_' if 'albedo' in sys.argv else '')+prefix+n+'.png')).resolve());bpy.ops.render.render(write_still=True)
views={
'portrait':((-1,4,116),(-.31,1,.01),31,840,800),
'wing':((-22,-18,85),(-.9,.52,.04),46,810,790),
'leg':((8,5,46),(.17,1,.04),25,760,810),
'tilt':((0,4,114),(.59,1,.03),25,775,840),
'detail':((-4,7,70),(-.13,1,-.02),32,850,716),
'tail':((-24,-36,45),(-1,-.55,.06),54,810,930),
'hand':((-28,6,68),(-.35,1,.07),27,730,840),
'shoe':((12,1,6),(.39,1,.18),23,800,695),
'garter':((8,5,46),(.17,1,.04),25,760,810),
'braid':((-7.7,3.8,119.5),(-1,.6,.03),10,760,720),
'face':((0,3,115),(.038,1,.025),26,920,920),
'mouth':((.1,4.77,111.55),(-.22,1,.01),6.3,840,560),
'profile':((.1,4.77,111.95),(.86,.52,-.01),7.0,780,640),
'brow':((.1,4.6,117),(-.63,1,.12),16,840,512),
'relief':((.1,4.68,111.75),(-.56,1,.03),6.6,840,560),
'turn':((0,3,114.8),(.72,1,.05),27,920,920),
'close':((.12,3.92,115.7),(.015,1,.005),16,1120,480),
'bodice':((0,6,93),(.11,1,.045),39,900,985),
'waist':((0,5,69),(-.32,1,.045),50,1050,920),
'hem':((-5,9,27),(-.31,1,.075),54,940,1020),
'full':((0,-3,67),(.04,1,.025),148,1110,1500),
'back':((0,-8,65),(-.26,-1,.06),148,920,1260),
'flex':((0,-1,66),(.71,1,.072),150,945,1260)}
for view in sys.argv[sys.argv.index('--')+1:]:
 if view not in views:continue
 for ob in obs:
  if ob.name.startswith('Mouth |'):ob.hide_render=(view=='relief')
  if ob.name.startswith('Garter |'):ob.hide_render=(view=='garter')
 s.frame_set(11 if view in ('flex','tilt') else 1)
 show(view,*views[view])
for ob in obs:ob.hide_render=False
if 'save' in sys.argv:
 s.frame_set(1)
 s.render.filepath='//renders/after_full.png'
 s.cycles.device='CPU'
 bpy.context.preferences.filepaths.save_version=0
 for o in bpy.context.selected_objects:o.select_set(False)
 R.select_set(True);bpy.context.view_layer.objects.active=R
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   a=area.spaces.active;a.region_3d.view_perspective='CAMERA'
   a.shading.type='SOLID';a.shading.color_type='TEXTURE';a.overlay.show_overlays=False
 bpy.ops.wm.save_as_mainfile(filepath=str(loc.parent/'Nivea_030R1_Art68_SE_Readback.blend'),compress=True)
