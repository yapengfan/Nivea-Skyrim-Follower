"""只读检查。Python 3.9+ 标准库。可在命令行附上 D2.1 原始交接压缩包。"""
from pathlib import Path
from collections import defaultdict,Counter,deque
import csv,json,sys,zipfile,hashlib,io,re
root=Path(__file__).resolve().parent.parent
h=root/'handoff'
db=json.loads((h/'R01.json').read_text(encoding='utf8'))
base=json.loads((h/'Base.json').read_text(encoding='utf8'))
for name,k in [('Lines','lines'),('Routes','edges'),('ReadOnly','requires'),('Scenes','groups')]:
 with (h/(name+'.tsv')).open(encoding='utf-8-sig') as f:
  assert list(csv.DictReader(f,delimiter='\t'))==db[k],name
def norm(s):return re.sub(r'[\W_]+','',s.lower())
if len(sys.argv)>1:
 p=Path(sys.argv[1])
 with zipfile.ZipFile(p) as z:
  b=z.read('handoff/Nivea_Daily_02.tsv')
  assert hashlib.sha256(b).hexdigest()==base['baseline_tsv_sha256'],'核对更新后的 D2 列映射'
  older=list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
  assert len(older)==220 and sum(bool(x['PlayerZH']) for x in older)==88
  for k in ['LineID','VoiceEN','ResponseZH']:
   assert {norm(x[k]) for x in older}.isdisjoint({norm(x[k]) for x in db['lines']}),k
  assert set(base['readOnly'])<={x['LineID'] for x in older}
  print('D2.1 input matches. ZIP bytes identical:',hashlib.sha256(p.read_bytes()).hexdigest()==base['baseline_zip_sha256'])
L={x['LineID']:x for x in db['lines']};E=db['edges']
assert len(L)==len(db['lines'])==100
assert len(set(x['GroupID'] for x in L.values()))==len(db['groups'])==38
assert {x['GroupID'] for x in db['groups']}=={x['GroupID'] for x in L.values()}
assert len(set(t['EdgeID'] for t in E))==len(E)==117
assert {t['LineID'] for t in E if t['LineID']}==set(L)
assert {x['ExternalLineID'] for x in db['requires']}==set(base['readOnly'])
assert all(s.startswith('NV_R01_') for s in L)
for k in ('VoiceEN','ResponseZH'):
 assert all(x[k].strip() for x in L.values())
 assert len(set(norm(x[k]) for x in L.values()))==len(L)
opts=set()
for e in E:
 assert (e['Kind']=='ENGINE')==(e['LineID']=='')==bool(e['EventZH'])
 assert (e['Kind']=='PLAYER')==bool(e['PlayerZH'])==bool(e['PlayerEN'])
 if e['PlayerZH']:opts.add((e['PlayerZH'],e['PlayerEN']))
assert len(opts)==68
m=defaultdict(list)
for e in E:m[e['From']].append(e)
assert set(x[1:] for x in m if x.startswith('@'))=={a['entry'] for a in db['side']}
for x in db['side']:
 e=m['@'+x['entry']];assert len(e)==1
 start=e[0]['To'];assert start=='S_'+x['entry']
 assert all(e['To']=='RETURN' for e in m.get(start,[]))
assert not m.get('FRIEND') and not m.get('END')
# 主线只沿有效来源、最近婚礼结果和已提交决定前进。遍历全部分支与循环的有限状态。
start=('START','','','',False,'',False)
q=deque([start]);seen={start};walked=set();ending=set()
while q:
 state,origin,choice,date,replied,booked,wed=q.popleft()
 for e in m.get(state,[]):
  g=e['Guard'];to=e['To'];eff=e['OnComplete']
  if g.startswith('ORIGIN_') and g!=origin:continue
  if g=='MISS_KNOWN' and booked!='MISSED':continue
  if g=='CANCEL_OR_UNKNOWN' and booked not in ['MISSED','CANCEL']:continue
  if state=='START':assert eff in ['ORIGIN_A','ORIGIN_B','ORIGIN_N']
  if state in ['THINK','AGAIN','ANSWER','ASK','FIRE','OLD_A','OLD_B']:assert not replied
  if to=='PAIR':assert eff=='PAIR_START' and e['Kind']=='PLAYER'
  if to=='FRIEND':assert eff=='PLATONIC'
  if to in ['ENGAGED','PLAN','BOOKED']:assert replied and date
  if to=='MARRIED':assert state=='BOOKED' and eff=='NATIVE_CONFIRMED' and g=='SPOUSE_NV' and e['Kind']=='ENGINE'
  if to in ['WHISPER','WORDS','PROMISE','HOME','END']:assert wed
  if to=='END':
   assert e['LineID'][-1]==origin[-1]
   ending.add((origin,date))
  if to.startswith('AT_'):assert choice=='PLAN_'+to[3:]
  if to=='ONDATE':assert eff.startswith('DATE_'+state[3:]+'_')
  o=eff if eff.startswith('ORIGIN_') else origin
  c=eff if eff.startswith('PLAN_') else ('' if eff=='CLEAR_PLAN' else choice)
  d=eff if eff.startswith('DATE_') else date
  b=eff if eff in ['MISSED','CANCEL','NATIVE_BOOKED','NATIVE_CONFIRMED'] else booked
  t=(to,o,c,d,replied or eff=='PAIR_START',b,wed or eff=='NATIVE_CONFIRMED')
  walked.add(e['EdgeID'])
  if t not in seen:seen.add(t);q.append(t)
assert len(ending)==18
assert walked=={x['EdgeID'] for x in E if not x['From'].startswith(('@','S_'))}
print('OK:',len(L),'lines,',len(opts),'unique prompt pairs,',len(E),'routes,',len(walked),'main transitions,',len(ending),'origin/date endings,',len(db['side']),'side scenes.')
print('Design data only. No plugin, native event or save testing.')
