"""Measure the delivered NIF independently of the contact patch construction."""
from portrait68 import skin_at
from skin68 import *
import json
labels=np.load(root/'work/head_labels.npz')
T=labels['skin'];bt=labels['bt']
def stats(a):
 return dict(min=float(a.min()),median=float(np.median(a)),max=float(a.max()))
def measure(nif):
 out={}
 objects={h.name:h for h in nif.shapes}
 face=objects['Niv37_face'];xyz=np.asarray(face.verts)
 y,z=np.mgrid[-19:-6.99:.5,326:335.01:.5]
 points=np.stack([(-12.22-y)*.134,y*0,67+z*.134],2)
 samples=skin_at(xyz,T,points.reshape(-1,3)).reshape(y.shape)/.134
 d=np.diff(samples,n=2,axis=1)
 out['rms_second_difference_mm']=float(np.sqrt(np.mean(d*d)))
 brow=xyz[bt]
 p=np.concatenate([brow,brow.mean(1)[:,None],(brow+np.roll(brow,1,axis=1))*.5],axis=1).reshape(-1,3)
 out['brow_mm']=stats((p[:,1]-skin_at(xyz,T,p))/.134)
 for n in ('Niv38_face','Niv39_face'):
  s=objects[n];v=np.array(s.verts)
  g=(v[:,1]-skin_at(xyz,T,v))/.134
  out[n+'_mm']=stats(g)
  if n=='Niv38_face':
   qu=v[np.array(s.tris)].mean(1)
   out['interior_centers_mm']=stats((qu[:,1]-skin_at(xyz,T,qu))/.134)
 return out
g=NifFile(str(dst))
result=dict(before=measure(nf),after=measure(g),units='Equivalent author-space mm, R1 scale 0.134 per mm. Grid Y -19..-7, Z 326..335 in 0.5 mm steps. No facial overlays in the depth test.')
print(json.dumps(result,indent=2))
assert result['after']['rms_second_difference_mm']<.2*result['before']['rms_second_difference_mm']
assert result['after']['Niv38_face_mm']['min']>0 and result['after']['interior_centers_mm']['min']>0
assert result['after']['Niv39_face_mm']['max']<.16
assert result['after']['brow_mm']['min']>0
(root/'reports/contact.json').write_text(json.dumps(result,indent=2),encoding='utf8')
