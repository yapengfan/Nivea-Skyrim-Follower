import json,math
from mathutils import Matrix
J=json.load(open('joints.json'))
A=bpy.data.armatures.new('SE | Simplified deformation check')
R=bpy.data.objects.new('Nivea | SE Preview',A);s.collection.objects.link(R)
bpy.context.view_layer.objects.active=R;R.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for k,(x,p) in J.items():
 b=A.edit_bones.new(k);b.head=x;b.tail=next((v for n,(v,u) in J.items() if u==k),Vector(x)+Vector((0,0,1.5)))
for k,(x,p) in J.items():
 if p:A.edit_bones[k].parent=A.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
A.display_type='STICK';R.show_in_front=False
for o in s.objects:
 if o.type=='MESH':o.modifiers.new('SE | Linear weights','ARMATURE').object=R
s.frame_end=40
for fr,deg in [(1,0),(11,18),(21,0),(31,-18),(40,0)]:
 for b in R.pose.bones:
  side=1 if ' L ' in b.name else -1
  r=deg*side
  angle=r if 'Thigh' in b.name else -max(0,r*.85) if 'Calf' in b.name else -r*.8 if 'UpperArm' in b.name else abs(deg)*1.6 if 'Forearm' in b.name else deg*.43 if 'Head' in b.name else 0
  rot=b.bone.matrix_local.to_quaternion()
  b.rotation_quaternion=rot.inverted()@Matrix.Rotation(math.radians(angle),4,'Z' if 'Head' in b.name else 'X').to_quaternion()@rot
  b.keyframe_insert(data_path='rotation_quaternion',frame=fr)
R.animation_data.action.name='Offline | joint sweep only'
s.frame_set(1)
