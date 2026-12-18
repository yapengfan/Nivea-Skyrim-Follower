import zipfile,shutil,hashlib
from pathlib import Path
out=Path('../../../outputs/Nivea_Follower_V0_1_6')
files={p.relative_to('Data').as_posix():p for p in Path('Data').rglob('*') if p.is_file()}
patch={k:p for k,p in files.items() if not (Path('../fit15')/p).exists() or p.read_bytes()!=(Path('../fit15')/p).read_bytes()}
assert len(files)==13 and set(patch)=={'meshes/Nivea01/Nivea.nif','textures/Nivea01/finery.dds','textures/Nivea01/finery_n.dds'}
out.mkdir(exist_ok=True)
for mode,d in [('Full',files),('Patch',patch)]:
 name=out/f'NiveaFollower_SE_0.1.6_{mode}.zip'
 with zipfile.ZipFile(name,'w',8) as z:
  for k,p in sorted(d.items()):z.write(p,k)
 with zipfile.ZipFile(name) as z:
  assert set(z.namelist())==set(d) and all(z.read(k)==p.read_bytes() for k,p in d.items())
 print(name,len(d),hashlib.sha256(name.read_bytes()).hexdigest())
for n in ['waist','temple','wrist','ankle','bodice','full']:
 for a in ['before_','']:shutil.copy2(a+n+'.png',out)
for n in ['Nivea_SE_Readback.blend','README.md','check.log','shapes.json']:
 shutil.copy2(n,out)
(out/'scripts').mkdir(exist_ok=True)
for n in ['components.py','sk.py','layout.py','brocade.py','build.py','studio.py','check.py','audit.py','package.py','rig.inc','joints.json']:
 shutil.copy2(n,out/'scripts')
(out/'textures').mkdir(exist_ok=True)
for n in ['finery.png','finery_n.png']:shutil.copy2(n,out/'textures')
