"""Python 3.9+ | Verify the narrative export. No access to the game or saves."""
import csv,json,re,itertools
from collections import defaultdict,Counter
from pathlib import Path
if not __debug__: raise RuntimeError('Please run without -O')
h=Path(__file__).resolve().parent.parent/'handoff'
g=json.loads((h/'quest.json').read_text(encoding='utf-8'))
for name,rows in g.items():
 if type(rows)!=list or not rows:continue
 with (h/(name+'.tsv')).open(encoding='utf-8-sig',newline='') as f:
  assert list(csv.DictReader(f,delimiter='\t'))==[{k:str(v) for k,v in r.items()} for r in rows],name
def idx(name,col):
 d={r[col]:r for r in g[name]}
 assert len(d)==len(g[name]) and all(d)
 return d
N,V,C,T,R,M,L,U=[idx(a,b) for a,b in [('nodes','key'),('voices','LineID'),('captions','id'),('texts','item'),('routes','route'),('memories','base'),('places','id'),('ui','id')]]
E=defaultdict(list);P=defaultdict(list)
assert [len(x)for x in (N,V,C,T,R,M)]==[51,125,11,18,71,3]
assert not g['talks'] and not set(C)&set(V)
assert Counter(r['kind']for r in R.values())=={'P':34,'I':36,'F':1}
for col,limit in [('VoiceEN',120),('ResponseZH',48)]:
 assert all(0<len(x[col])<=limit and x['Speaker']=='妮薇娅' for x in V.values())
 assert len(set(re.sub(r'[\W_]+','',x[col].lower()) for x in V.values()))==len(V)
assert all(t['zh']and t['en']and t['zh'].count('~')==t['en'].count('~')for t in T.values())
assert all(t['speaker']=='守风者'and t['zh']and t['en'] for t in C.values())
for c in g['cues']:assert c['node']in N and c['before'] in U
for k,n in N.items():
 assert n['site'] in L and n['objective'] and n['objectiveEN']and n['chapter']==k[0] and k[0] in 'ABCDE'
for p in g['parts']:
 k=p['key'];ref=p['ref'];assert k in N and len(P[k])+1==p['seq']
 if p['type']=='line':assert V[ref]['Node']==k and V[ref]['Guard']==p['guard']
 elif p['type']=='caption':assert C[ref]['node']==k and not p['guard']
 else:assert p['type']=='page' and ref in T
 P[k].append(p)
for id,r in R.items():
 k=r['src'];d=r['dst']
 assert k in N and r['at']in L and r['zh']and r['en'] and r['kind'] in ('P','I','F')
 assert d in N and int(N[d]['stage'])>=int(N[k]['stage']) or k=='E18' and d=='DONE'
 assert r['afterHours']=={'B10':'post1+48','E15':'post2+48'}.get(k,'')
 assert r['at']=={'A15':'WPOST','B10':'DPOST','B11':'BEACH','B15':'DPOST','D16':'DPOST','E15':'WPOST'}.get(k,N[k]['site'])
 E[k].append(r)
assert {x for x in E}==set(N)
assert {m['flag']:m['needsAll']for m in M.values()}=={'step':'XSTAIRC','bubble':'XTEAA+XTEAC','cheese':'XSOCKSC'}
for base,m in M.items():
 assert V[base]['Node']==V[m['variant']]['Node']==m['snapshot']and V[base]['Guard']==V[m['variant']]['Guard']
 assert m['onMissing']=='base' and all(x['ref']!=m['variant']for x in g['parts'])
for stair,tea,cheese in itertools.product([False,True],['none','XTEAA','XTEAC','XTEAB+XTEAC','XTEAA+XTEAC'],[False,True]):
 flags=set(tea.split('+'))|({'XSTAIRC'}if stair else set())|({'XSOCKSC'}if cheese else set())
 for base,m in M.items():
  use=all(x in flags for x in m['needsAll'].split('+'))
  assert use==dict(step=stair,bubble=tea=='XTEAA+XTEAC',cheese=cheese)[m['flag']]
  if m['flag']=='cheese':assert V[m['variant']]['Guard']=='future=walk'
# Walk complete decision paths. Do not model positioning, time passage or real storage.
seen=set();edges=set();refs=set();paths=Counter()
def walk(k,state,history,receipts):
 if k=='DONE':
  assert receipts=={'post1','note1','recover','return','sign','tap','issue','post2','note2','errata','reward'}
  assert all(state[x]=='yes'for x in ['fixed','aligned','traced','fit','issued','sent2','received','corrected','complete'])
  assert state['sent']=='first'and state['errata']=='sent' and state['returned']==state['recovered']=='bag'
  assert state['credit']=='taya' and state['answer']=='one' and state['presence']=='breath'
  assert {'A10','B10','C10','D10','E10','E16A','E16B','E18'}<=history
  for flag,val,a,b in [('find','paws','B13','B14'),('method','lamp','C12','C13'),('edition','desk','E12','E13')]:
   assert (state[flag]==val)==(a in history)!=(b in history)
  assert ('E10L'in history)==('familyRead'in state)
  assert ('A25'in history)==('A26'in history)==(state['lights']=='listen')==('window'in state)
  paths[state['edition']]+=1
  return
 assert k not in history and E[k]
 seen.add(k);hist=history|{k}
 checks=Counter()
 for p in P[k]:
  if p['guard']:
   f,v=p['guard'].split('=');checks[f,p['type']]+=0
   if state[f]!=v:continue
   checks[f,p['type']]+=1
  ref=p['ref'];refs.add(ref)
  if ref in ('BOOKDESK','DESKNOTE'):assert state['edition']=='desk'
  if ref in ('BOOKROAD','ROADNOTE'):assert state['edition']=='road'
  if ref=='MOTHER':assert state['family']=='ask'
  if ref=='REPLY':assert state['returned']=='bag'
  if ref=='CORRECT':assert state['credit']=='taya'
  if ref=='PROOF':assert 'errata'in receipts
 assert all(c==1 for c in checks.values()),k
 for r in E[k]:
  st=state.copy();edges.add(r['route']);rc=receipts.copy()
  if r['afterHours']:assert r['afterHours'].split('+')[0] in rc
  if r['once']:
   assert r['once']not in rc;rc.add(r['once'])
  if r['write']:
   f,v=r['write'].split('=');assert f not in st;st[f]=v
  walk(r['dst'],st,hist,rc)
walk('A10',{},set(),set())
assert seen==set(N) and edges==set(R)
assert refs|{x['variant']for x in M.values()}==set(V)|set(T)|set(C)
assert paths['desk']==paths['road']==98304
print('PASS',len(N),'nodes',len(R),'edges',sum(paths.values()),'branch combinations',dict(paths))
print('Nivea',len(V),'including',len(M),'alternatives. Windkeeper',len(C),'text only. Pages',len(T))
print('Narrative design data only. No game, audio, save or plugin tests.')
