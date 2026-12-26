"""Rebuild only the skin records in the sealed 0.3.0 R1 SE mesh (NIF block reader adapted from neck_fit.py)."""
from pathlib import Path
import sys,os,struct,hashlib
root=Path(__file__).resolve().parents[1]
p=Path(os.environ['PORT'])
sys.path[:0]=[str(p/d) for d in ['deps','local17','lib/io_scene_nifly']]
import numpy as np
from pyn.pynifly import NifFile
NifFile.Load(str(p/'lib/io_scene_nifly/NiflyDLL.dll'))
rel=Path('Data/meshes/Nivea01/Nivea.nif')
src=Path(os.environ['NIF'])
if not src.is_file():src=Path(os.environ['MOD'])/Path(*rel.parts[1:])
dst=root/rel
assert hashlib.sha256(src.read_bytes()).hexdigest()=='451040a7b204a7514fdbb8e40b31e925c68598496a663fb2e054da26e07e854d'
nf=NifFile(str(src))
H='NPC Head [Head]';N='NPC Neck [Neck]';S='NPC Spine2 [Spn2]'
b=src.read_bytes();read=lambda f,o:struct.unpack_from('<'+f,b,o)[0]
i=b.find(b'\n')+1+4+1+4
nb=read('I',i);i+=8
for _ in range(3):i+=1+b[i]
nt=read('H',i);i+=2;ty=[]
for _ in range(nt):
 n=read('I',i);i+=4;ty.append(b[i:i+n].decode());i+=n
ids=np.frombuffer(b,'<u2',nb,i);i+=2*nb
ioff=i;sizes=np.frombuffer(b,'<u4',nb,i);i+=4*nb
ns=read('I',i);i+=8
for _ in range(ns):i+=4+read('I',i)
assert read('I',i)==0;i+=4
offset=np.r_[0,np.cumsum(sizes)].astype(int)+i
blocks=[b[o:f] for o,f in zip(offset,offset[1:])]

def info(h):
 inst=h.properties.skinInstanceID
 data,part=struct.unpack_from('<II',blocks[inst])
 assert [ty[ids[i]] for i in (inst,data,part)]==['BSDismemberSkinInstance','NiSkinData','NiSkinPartition']
 return inst,data,part
def record(h):
 _,a,_=info(h);s=blocks[a];cur=57;rec={}
 for name,id in zip(h.bone_names,h.bone_ids):
  num=struct.unpack_from('<H',s,cur+68)[0]
  rec[name]=(id,s[cur:cur+52],s[cur:cur+70+num*6])
  cur+=70+num*6
 assert cur==len(s)
 return rec
bones=record(nf.shapes[0])
def pack(s,*a):return struct.pack('<'+s,*a)
