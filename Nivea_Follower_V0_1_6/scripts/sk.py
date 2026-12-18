import sys,os
sys.path.insert(0,'../lib/io_scene_nifly')
from pyn.pynifly import *
NifFile.Load(os.path.abspath('../lib/io_scene_nifly/NiflyDLL.dll'))
ref=NifFile(os.path.abspath('../lib/io_scene_nifly/skeletons/Skyrim/skeleton_female.nif'))
if __name__=='__main__':
 for n in ref.nodes:
  if 'NPC ' in n and not ' R ' in n:print(n,list(ref.get_node_xform_to_global(n).translation))

