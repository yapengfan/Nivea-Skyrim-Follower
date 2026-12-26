"""Python 3.9+ · 仅核对交接数据及叙事路径。无游戏操作。"""
from pathlib import Path
import csv,json,re
from collections import Counter,defaultdict
home=Path(__file__).resolve().parent.parent
h=home/'handoff'
g=json.loads((h/'talks.json').read_text(encoding='utf8'))
for name in ['nodes','parts','routes','voices','texts','talks']:
 if not g[name]:continue
 with (h/(name+'.tsv')).open(encoding='utf-8-sig')as f:assert list(csv.DictReader(f,delimiter='\t'))==[{k:str(v)for k,v in r.items()} for r in g[name]],name
def by(a,k):
 b={x[k]:x for x in g[a]};assert len(b)==len(g[a]);return b
N=by('nodes','key');V=by('voices','LineID');T=by('texts','item');S=by('talks','topic');R=by('routes','route')
parts=defaultdict(list);edges=defaultdict(list)
for p in g['parts']:
 assert p['type']=='line';assert p['key']in N;assert p['seq']==len(parts[p['key']])+1
 assert p['ref']in (V if p['type']=='line' else T);parts[p['key']].append(p)
for e in g['routes']:
 assert e['src'] in N and (e['dst'] in N or e['dst'] in ['DONE','SIDE_END'])
 assert e['zh']and e['en'];edges[e['src']].append(e)
for t in S.values():
 assert t['root']in N and t['unlockAfter']==''
 assert not t['requires'] or t['requires'] in N
 assert t['openZH'] and t['openEN']
for column,bound in [('VoiceEN',120),('ResponseZH',48)]:
 assert all(0<len(v[column])<=bound for v in V.values())
 assert len(set(re.sub(r'[\W_]+','',r[column].lower()) for r in V.values()))==len(V)
assert len(set((t['zh'],t['en']) for t in R.values() if t['kind']=='P')|set((t['openZH'],t['openEN'])for t in S.values()))==42
seen=set();heard=set();read=set();walked=set();ends=Counter();issues=Counter()
def walk(k,values,path,first):
 if k=='SIDE_END':
  ends[first]+=1
  if first=='M10':
   assert values['time'] in {'short','long','unknown'}
   short=values['time']=='short'
   assert short==('M14'in path)==('M11'in path)==('M13'in path)==('wish'in values)
   assert (not short)==('M15'in path)==('M12'in path)
   assert values['map'] in (['marked'] if short else ['sea','hers'])
  else:
   assert first+'C' in path
   assert (first+'A' in path)!=(first+'B' in path)
  return
 assert k not in path and edges[k],k
 path=path|{k};seen.add(k)
 grouped=Counter();tested=set()
 for p in parts[k]:
  if p['guard']:
   field,val=p['guard'].split('=')
   assert field in values,field
   tested.add((field,p['type']))
   if values[field]!=val:continue
   grouped[field,p['type']]+=1
  if p['type']=='line':
   assert V[p['ref']]['Node']==k and V[p['ref']]['Guard']==p['guard']
   heard.add(p['ref'])
 assert all(grouped[x]==1 for x in tested),(k,grouped)
 for e in edges[k]:
  dest=e['dst'];new=values.copy()
  if e['write']:
   f,v=e['write'].split('=');assert f not in new;new[f]=v
  walked.add(e['route']);walk(dest,new,path,first)

assert not T and len(N)==50 and len(V)==55 and len(R)==65 and len(S)==12
assert all(k[0] in 'XM' for k in N)
assert all(x['dst']!='DONE' for x in R.values())
assert Counter(t['minimum'] for t in S.values())=={'FRIEND':9,'LOVER_OR_SPOUSE':1,'SPOUSE':2}
assert all(t['requires']==('XSTAIRC' if t['root']=='XTWOSTEP' else '') for t in S.values())
assert Counter(e['kind'] for e in R.values())=={'P':30,'I':2,'F':33}
assert all(word not in str(g) for word in ['路书','主线完成','守风者','三声钟','信袋','DONE','A15','B18','E18'])
for t in S.values():walk(t['root'],{},set(),t['root'])
assert sum(ends.values())==28 and ends['M10']==6
assert all(ends[t['root']]==2 for t in S.values() if t['root']!='M10')

assert seen==set(N) and heard==set(V) and walked==set(R) and read==set(T)
print('Design graph verified',g['version'],sum(ends.values()),'paths')
print('Nodes',len(seen),'edges',len(walked),'voices',len(heard),'texts',len(read))
print('Roles',dict(Counter(v['Speaker']for v in V.values())))
print('Data and narrative paths only. No game, audio or saves tested.')
