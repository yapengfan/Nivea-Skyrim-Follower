"""Build a MO2 asset-only override with deterministic paths. No runtime scripts."""
import hashlib,json,zipfile,os,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1];stage=root/'Data';dist=root/'dist';dist.mkdir(exist_ok=True)
report=root/'reports';work=root/'work'
def sha(blob):return hashlib.sha256(blob).hexdigest()
def digest(file):return sha(file.read_bytes())
a=json.loads((report/'audit.json').read_text())
c=json.loads((report/'contact.json').read_text())
assert a['ok'] and not a['warnings'] and a['retained_reversed']==a['new_zero_uv']==0
assert c['after']['rms_second_difference_mm']<.02
source=Path(os.environ['MOD'])
donor=Path(os.environ['V'])/'Nivea_V6.8.blend'
assert digest(donor)=='0e73d94204391260455b443f3586fbc9bd8666d45e00520c8d05570d5ec33abc'
files={'meshes/Nivea01/Nivea.nif':a['sha256']}
for n,record in a['textures'].items():
 if record['overlay']:
  f=Path(n).as_posix()
  files[f]=digest(stage/f)
assert len(files)==15 and sorted(files)==sorted(p.relative_to(stage).as_posix() for p in stage.rglob('*') if p.is_file())
for n,d in {'silk':'02b19a79153430abc11e434465ee066b35deaa0adfc6b0a37a7f15dd55881a5f','pumps':'dc2eb5760ac4e009bf67638d21f9f2104ec5bf3293183e56625f2c2f8cc3d70b'}.items():
 assert digest(source/f'textures/Nivea01/{n}.dds')==d
zipname='NiveaFollower_SE_0.3.0_R1_Art68_Patch.zip'
path=dist/zipname
with zipfile.ZipFile(path,'w') as z:
 for name,d in sorted(files.items()):
  b=(stage/name).read_bytes();assert sha(b)==d
  info=zipfile.ZipInfo(name);info.create_system=0;info.external_attr=32
  z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
with zipfile.ZipFile(path) as z:
 assert sorted(z.namelist())==sorted(files) and z.testzip() is None
 for n,d in files.items():assert sha(z.read(n))==d
for f in ('parts.json','tail_report.json','wing68.json','seats68.json'):shutil.copyfile(work/f,report/f)
(report/'files.sha256').write_text(''.join(f'{d}  {k}\n' for k,d in sorted(files.items())),encoding='utf8')
(dist/'SHA256SUMS.txt').write_text(digest(path)+'  '+zipname+'\n',encoding='utf8')
print('ZIP',path.stat().st_size,digest(path),'added texture bytes',sum(r['bytes'] for k,r in a['textures'].items() if r['overlay'] and not (source/k).exists()))
