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
for script in ('qa/regression.py','qa/check_d2.py','tests/event_bus.py','qa/scenes.py','tests/story.py','tests/s8scenes.py','tests/n8native.py','tests/journey.py','tests/sites9.py','tests/private9.py','tests/places30.py','tests/story30.py','tests/navigation30.py'):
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
assert list(count.values())[:4]==[246,11,8,90] and list(count.values())[4:8]==[14,26,10,4] and list(count.values())[8:]==[16,11,6,17,12] and sum(count.values())==471
assert package['controller']==data('story')['sha256']==data('compiled')['scripts']['NivD1Controller']['sha256']
assert len(data('story')['spoken'])==109 and package['unbound']==['NV_R01_STILL']


import csv
def rows(f):
    with f.open(encoding="utf-8-sig") as fp:return list(csv.DictReader(fp,delimiter='\t'))
msg=(qa/'mutagen.txt').read_text(encoding='utf-8')
assert package['esp'].upper() in msg
for term in ['PASS T9 57 PEX headers','PASS 1406 inherited records + 548 new records','PASS Q30 42 stages','PASS Q30 8 navigation targets','PASS Q30 FUZ, LIP','PASS SEQ contains only','PASS Q30 231 VMAD']:
    assert term in msg,term
neg=data('native30_negative')
assert neg['control_sha256']==package['esp'] and neg['mutations']==len(neg['expected_rejections'])==19
assert package['sha256']==digest(next((root/'dist').glob('*Full.zip')))
assert package['qa_only']==digest(next((root/'dist').glob('*QA_ONLY.zip')))
reach=data('reachability')
assert reach['controller']==package['controller'] and reach['straight']['paths']==reach['interrupted']['paths']
assert len(reach['straight']['paths'])==28 and len(reach['interrupted']['resume'])==62
assert reach['straight']['voices']==55 and reach['straight']['routes']==65
e=data('journeys30')
assert len(e['straight'])==len(e['interrupted'])==4 and e['controller']==package['controller'] and e['restores']>=600
for suite in (e['straight'],e['interrupted']):
    for key,num in [('nodes',51),('routes',71),('voices',125)]:
        assert len({n for run in suite for n in run[key]})==num
    assert all(x['grants']==1 and not x['goals_after'] and x['stages'][-1]==210 for x in suite)
preview=data('q30preview')
assert preview['html_sha256']==digest(root/'dist/Nivea_Quest_030_Audition.html')
assert preview['decoded']==preview['bilingual_text']==preview['reachable_lines']==125 and not preview['errors']
assert len(preview['slots_per_viewport'])==4 and all(x['coverage']==dict(keys=51,lines=125,actions=71,words=11,pages=18,cues=3) for x in preview['slots_per_viewport'].values())
sound=data('q30sound')
assert sound['decoded']==sound['matched_lips']==sound['xaudio2_completed']==sound['verified_mp3']==125
assert preview['status']==sound['status']=='PASS'
assert len(data('compiled')['scripts'])==4 and len(data('compiled')['api'])==229
assert data('compiled')['compiler_sha256']==data('lab')['compiler_sha256']
assert len(rows(qa/'nodes.tsv'))==51 and len(rows(qa/'routes.tsv'))==71 and len(rows(qa/'parts.tsv'))==156
assert len(rows(qa/'native30_messages.tsv'))==53 and len(rows(qa/'native30_objectives.tsv'))==55
assert len(rows(qa/'site_refs30.tsv'))==79
with ZipFile(next((root/'dist').glob('*Full.zip'))) as archive:
    assert archive.testzip()==None
    idx=rows(qa/'integration.tsv')
    assert len(idx)==len(set(x['FUZ'] for x in idx))==125
    assert all(hashlib.sha256(archive.read(x['FUZ'])).hexdigest()==x['SHA256'] for x in idx)
    for tag in ('NivQ30Speech','NivQ30Action','NivD1Controller'):
        assert hashlib.sha256(archive.read('Scripts/'+tag+'.pex')).hexdigest()==data('compiled')['scripts'][tag]['sha256']
    assert all(archive.read(k)==(root/'build/Data'/k).read_bytes() for k in archive.namelist())
    assert set(archive.namelist())=={p.relative_to(root/'build/Data').as_posix() for p in (root/'build/Data').rglob('*') if p.is_file()}
with ZipFile(next((root/'dist').glob('*QA_ONLY.zip'))) as lab:
    assert sorted(lab.namelist())==['NiveaQuestLab.esp','Scripts/NivD1Controller.pex']
    assert hashlib.sha256(lab.read('Scripts/NivD1Controller.pex')).hexdigest()==data('lab')['scripts']['NivD1Controller']['sha256']
with ZipFile(root/'inputs/Nivea_Quest_030_Lite_Codex.zip') as handoff:
    assert all(handoff.read(k)==(root/'data'/k).read_bytes() for k in handoff.namelist())
    assert len(rows(root/'data/qa/游戏验收.tsv'))==31
(qa/'run.txt').write_text('\n'.join(logs),encoding='utf-8',newline='\n')
(qa/'results.json').write_text(json.dumps(dict(total=sum(count.values()),tests=count,controller=package['controller'],package=package['sha256'],
    lab=package['qa_only'],esp=package['esp'],preview=preview['html_sha256'],normal_paths=4,interrupted_paths=4,restore_simulations=e['restores'],unique_lines=125,negative_mutations=19,navigation=dict(objectives=8,aliases=4,doors=5,unmarked=47,route_runs=4,changed_files_from_030=2,changed_records_from_030=1),game=False,save=False,
    scope='Release PEX subset interpreter and controlled native inputs. Offline evidence, not in-game testing. D1 editorial tests and older debug overlays only used for regression.'),indent=2)+'\n')
print('PASS',sum(count.values()),'suites incl 436 legacy cases, 8 story journeys and',e['restores'],'restores')
