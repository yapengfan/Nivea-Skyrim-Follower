"""Run all offline suites against the release candidate. Native events use fixtures."""
import subprocess,sys,os,re,json,hashlib
from pathlib import Path
from zipfile import ZipFile
root=Path(__file__).resolve().parents[1]
qa=root/'qa'
def data(k):return json.loads((qa/(k+'.json')).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
package=data('package')
count={}
logs=[]
for script in ('qa/regression.py','qa/check_d2.py','tests/event_bus.py','qa/scenes.py','tests/story.py','tests/s8scenes.py','tests/n8native.py','tests/journey.py'):
    cmd=[sys.executable,'-B',script]
    if script=='tests/n8native.py' and len(sys.argv)>1:cmd.extend(['--mo',sys.argv[1]])
    p=subprocess.run(cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',env={**os.environ,'PYTHONUTF8':'1'})
    if p.returncode:
        print(p.stdout[-3200:]);raise RuntimeError(script)
    logs.extend([script,p.stdout])
    if script=='qa/regression.py':
        n=data('regression')['total']
    elif script=='qa/scenes.py':
        s=data('sensors')
        assert s['sha256']==package['controller'] and not s['missing'] and s['completed']==220
        n=sum(s['passed'].values())
    else:
        assert '\nOK' in p.stdout and 'skipped=' not in p.stdout
        n=int(re.search(r'Ran (\d+) tests?',p.stdout)[1])
    print(script,n,flush=True)
    count[script]=n
assert list(count.values())[:4]==[246,11,8,90] and sum(count.values())>=409
assert package['controller']==data('story')['sha256']==data('compiled')['scripts']['NivD1Controller']['sha256']
assert len(data('story')['spoken'])==109 and package['unbound']==['NV_R01_STILL']
assert package['esp'].upper() in (qa/'mutagen.txt').read_text(encoding='utf-8')
assert package['sha256']==digest(next((root/'dist').glob('*Full.zip')))
assert data('r01preview')['html_sha256']==digest(root/'dist/Nivea_Romance_01_Audition.html')
assert data('r01sound')['decoded']==data('r01sound')['matched_lips']==data('r01sound')['xaudio2_completed']==100
assert data('r01preview')['status']==data('r01sound')['status']=='PASS'
(qa/'run.txt').write_text('\n'.join(logs),encoding='utf-8',newline='\n')
(qa/'results.json').write_text(json.dumps(dict(total=sum(count.values()),tests=count,controller=package['controller'],package=package['sha256'],
   game=False,save=False,scope='Offline PEX subset interpreter with controlled engine facts. D1 editorial tests and D1/D2 old QA overlays are part of regression only.'),indent=2)+'\n')
print('PASS',sum(count.values()))
