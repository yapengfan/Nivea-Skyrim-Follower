import zipfile,shutil,hashlib,sys
from pathlib import Path
out=Path(sys.argv[1])/'Nivea_Follower_V0_1_7'
files={p.relative_to('Data').as_posix():p for p in Path('Data').rglob('*') if p.is_file()}
patch={k:p for k,p in files.items() if not (Path('../fit16')/p).exists() or p.read_bytes()!=(Path('../fit16')/p).read_bytes()}
assert len(files)==13 and set(patch)=={'meshes/Nivea01/Nivea.nif','textures/Nivea01/silk.dds','textures/Nivea01/silk_n.dds'}
assert 'All NIF texture references verified' in Path('check.log').read_text(encoding='utf-8')
out.mkdir(exist_ok=False)
for mode,d in [('Full',files),('Patch',patch)]:
 name=out/f'NiveaFollower_SE_0.1.7_{mode}.zip'
 with zipfile.ZipFile(name,'w',8,compresslevel=5) as z:
  for k,p in sorted(d.items()):z.write(p,k)
 with zipfile.ZipFile(name) as z:
  assert set(z.namelist())==set(d) and all(z.read(k)==p.read_bytes() for k,p in d.items())
 print(mode,len(d),hashlib.sha256(name.read_bytes()).hexdigest())
for n in ['arm','side','flex','back','bend','bodice','hem','drape','full']:
 for a in ['before_','']:shutil.copy2(a+n+'.png',out)
for n in ['Nivea_SE_Readback.blend','README.md','check.log','arm_report.txt','shapes.json']:
 shutil.copy2(n,out)
(out/'scripts').mkdir()
for n in ['arms.py','arm_test.py','arm_roles.npy','sk.py','dressmesh.py','clothmap.py','needle.py','damask.py','seams.py','shifts.npz','halfprecision.py','weave.ps1','keepblocks.py','build.py','studio.py','verify.py','audit.py','package.py','rig.inc','joints.json']:
 shutil.copy2(n,out/'scripts')
(out/'textures').mkdir()
for n in ['silk.png','silk_n.png']:shutil.copy2(n,out/'textures')

