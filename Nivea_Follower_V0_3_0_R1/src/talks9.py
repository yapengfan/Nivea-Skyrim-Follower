"""Build the private conversations as a separate page on the existing NivD1 quest."""
from pathlib import Path
import sys,json,csv,struct,hashlib,re
from collections import Counter,defaultdict
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
R1=ROOT/'r1'
sys.path[:0]=[str(R1/'src'),str(R1/'vendor'),str(R1/'vendor/papyrus')]
import dialog as first
from routes import P,U,Z,I,record,records,group,fields,name,c,cond,identity,player,quest,PLUGIN
from plugin import wavpath
from catalog import read,write,require,sha
from inspect_pex import PexReader
from assemble import predicate,mapping
Q=first.Q
DIST,QA,DATA,HAND=[ROOT/k for k in ('dist','qa','build/Data','baseline/data/handoff')]
BASE=ROOT/'baseline/inputs/NiveaFollower_SE_0.2.8_R01_D2_NFF_EN_ZH_TEST_Full.zip'
BASESHA='38ecc76d3fda5b126c4c7015a9af030d2df48b72f48a1a36bc0d342677f27b75'
CTRL='Scripts/NivD1Controller.pex'
FULL='NiveaFollower_SE_0.2.9_Talks_NFF_EN_ZH_TEST_Full.zip'
SOURCE='NiveaFollower_SE_0.2.9_Talks_Source.zip'
DEMO='Nivea_Talks_029_Audition.html'
LAB='NiveaFollower_SE_0.2.9_Talks_QA_ONLY.zip'
LABFILE='NiveaTalksLab.esp'
G=json.loads((HAND/'talks.json').read_text('utf8'))
T=dict(enumerate(G['talks'],1))
V=dict(enumerate(G['voices'],1))
E=dict(enumerate(G['routes'],1))
N={a['key']:a for a in G['nodes']}
ID={v['LineID']:n for n,v in V.items()}
BY=defaultdict(list);OUT=defaultdict(list)
for part in G['parts']:BY[part['key']].append(ID[part['ref']])
for r,e in E.items():OUT[e['src']].append(r)
def key(n):return V[n]['Node']
def gid(t):return 0x01004100+t
def branch(t):return 0x01004200+t
def dial(n):return 0x01004300+n
def iid(n):return 0x01004400+n
def resume(code):return 0x01004600+code
def frag(n):return f'NivT9I{n:03}'
def ed(n):return f'NT9T{n:03}'
def path(n):return wavpath('NivD1',ed(n),iid(n))[:-4]+'.fuz'
def sound(n):return ROOT/'voice/assets'/(V[n]['LineID']+'.fuz')
def timings():return {ID[r['LineID']]:r for r in read(ROOT/'baseline/voice/fuz-check.tsv')}
def action(r):return 56+list(ACTIONS).index(r)
ACTIONS={r:e for r,e in E.items() if e['kind']=='I'}
SIL=58
ALL=range(1,58)
ROOTS={t:BY[x['root']][0] for t,x in T.items()}
OWNER={};inbound={};successor={};ends={};choices={};route_target={}
def assign(t,node):
    for n in BY[node]:OWNER[n]=t
    for r in OUT[node]:
        e=E[r];dst=e['dst']
        if e['kind']=='I':
            result=action(r); OWNER[result]=t
        elif dst=='SIDE_END':
            for n in BY[node]:ends[n]=r
            continue
        else:
            valid=[n for n in BY[dst] if not V[n]['Guard'] or V[n]['Guard']==e['write']]
            result=valid[0]
            for a,b in zip(valid,valid[1:]):successor[a]=b
            assign(t,dst)
        route_target[r]=result
        if e['kind']=='F':
            for n in BY[node]:successor[n]=result
        else:inbound[result]=r
for t,x in T.items():assign(t,x['root'])
for n in V:
    if n not in successor and n not in ends:
        choices[n]=[route_target[r] for r in OUT[key(n)]]
        require(all(E[r]['kind'] in ('P','I') for r in OUT[key(n)]),n)
AUTO={a:next((r for r in OUT[key(a)] if E[r]['kind']=='F'),0) for a in successor}
def links(n):return [successor[n]] if n in successor else choices.get(n,[])
def title(n):
    if n in ROOTS.values():return T[OWNER[n]]['openZH']
    if n in inbound:
        e=E[inbound[n]]
        return '〔'+e['zh']+'〕' if e['kind']=='I' else e['zh']
    return ''
def verify(audio=True):
    require(sha(BASE.read_bytes())==BASESHA,'0.2.8 archive changed')
    require(sha((ROOT/'baseline/baseline/NivD1Controller.psc').read_bytes())=='db8c0e5e962bb02d3fd449ea454bde092c26b30cf915d2bd6fadd07c732d63c5','source drift')
    with ZipFile(ROOT/'baseline/inputs/Nivea_Talks_029_Design.zip') as z:
        require(all(z.read(n)==(ROOT/'baseline/data'/n).read_bytes() for n in z.namelist()),'handoff changed')
    require(len(T)==12 and len(choices)==19 and len(successor)==25 and len(ends)==11 and len(E)==65,'graph sizes')
    require(len(V)==len(ID)==55 and len(inbound)==32 and set(OWNER)==set(ALL),'all prompts')
    require(set(successor.values())|set(inbound)|set(ROOTS.values())==set(ALL),'reachability')
    require(len([s for s in AUTO.values() if s])==22 and len(ACTIONS)==2,'continuations')
    require(list(ROOTS.values())==[1,5,9,13,17,29,33,37,41,21,25,45],'topic order')
    require(all(x['unlockAfter']=='' for x in T.values()),'chapter gates')
    if not audio:return
    times=timings()
    require(set(times)==set(V),'voice count')
    for n,row in V.items():
        require(times[n]['VoiceEN']==row['VoiceEN'] and sha(sound(n).read_bytes())==times[n]['FuzSHA256'],row['LineID'])
def vm(n):
    s=frag(n); w=first.w; flags=3 if n<=55 else 1
    return first.script(s)+P('BB',2,flags)+w(s)+b''.join(b'\x01'+w(s)+w('Fragment_'+v) for v in ('01' if flags==3 else '0'))
def guard(t,code=None):
    a=identity+[c(1,620,player,'<'),first.slot_gate(4)]
    for ref in (0,player):a+=[c(k,0,ref=ref) for k in (46,289,323,91,286,590)]
    if code is not None:a.append(c(74,code,gid(t)))
    return [('CTDA',cond(z)) for z in a]
def response(zh):
    return [('TRDT',P('IIIIII',0,30,0,1,0,1)),('NAM1',zh),('NAM2',''),('NAM3','')]
def lineinfo(n):
    t=OWNER[n]
    a=[('VMAD',vm(n)),('ENAM',P('HH',64 if n in successor else 0,0)),('PNAM',0),('CNAM',b'\0')]
    a+=[('TCLT',dial(b)) for b in links(n)]
    a+=response(V[n]['ResponseZH']) if n in V else [('DNAM',iid(SIL))]
    a+=guard(t,1 if ROOTS[t]==n else None)
    return record('INFO',iid(n),a)
# Explicit resume prompts. The same child INFO plays the original line, including its own callbacks.
def resumes(t):
    for n in V:
        if OWNER[n]!=t:continue
        if n!=ROOTS[t]:yield 100+n,[n],True
        if n in choices:yield 200+n,choices[n],False
def root_rows(t):
    n=ROOTS[t];prev=iid(n)
    for code,targets,auto in resumes(t):
        a=[('ENAM',P('HH',64 if auto else 0,0)),('PNAM',prev),('CNAM',b'\0')]
        a+=[('TCLT',dial(x)) for x in targets]
        a+=[('DNAM',iid(SIL))]+guard(t,code)+[('RNAM','〔接着聊〕'+T[t]['label'])]
        prev=resume(code)
        yield record('INFO',prev,a)
def topics():
    br=[];tt=[]
    for n in ALL:
        t=OWNER[n];start=n==ROOTS[t];a=[('EDID',ed(n))]
        if start:
            br.append(record('DLBR',branch(t),[('EDID',ed(n)+'Branch'),('QNAM',Q),('TNAM',0),('DNAM',1),('SNAM',dial(n))]))
        if title(n):a.append(('FULL',title(n)))
        rows=[lineinfo(n)]+(list(root_rows(t)) if start else [])
        a.extend([('PNAM',P('f',65.0-n/100)),('BNAM',branch(t)),('QNAM',Q),('DATA',P('BBH',0,0,0)),('SNAM',b'CUST'),('TIFC',len(rows))])
        tt.append(record('DIAL',dial(n),a)+group(dial(n),b''.join(rows),7))
    shared=record('INFO',iid(SIL),[('EDID','NivT9Pause'),('ENAM',P('HH',0,0)),('CNAM',b'\0')]+response(' '))
    tt.append(record('DIAL',dial(SIL),[('EDID',ed(SIL)),('PNAM',P('f',50)),('QNAM',Q),('DATA',P('BBH',0,7,90)),('SNAM',b'IDAT'),('TIFC',1)])+group(dial(SIL),shared,7))
    gl=b''.join(record('GLOB',gid(t),[('EDID',f'NivT9Gate{t:02}'),('FNAM',b'f'),('FLTV',P('f',0.0))]) for t in T)
    return {'GLOB':gl,'DLBR':b''.join(br),'DIAL':b''.join(tt)}
def lab_plugin():
    gl=record('GLOB',0x01000800,[('EDID','NivT9Test'),('FNAM',b'f'),('FLTV',P('f',0.0))])
    return record('TES4',0,[('HEDR',P('fII',1.7,2,0x801)),('CNAM','Nivea'),('SNAM','Private Talks - QA saves only'),('MAST','Skyrim.esm'),('DATA',bytes(8))])+group('GLOB',gl)
def extend(b):
    pos=24+I(b,4); groups={}
    while pos<len(b):
        k=b[pos+8:pos+12].decode()
        end=pos+I(b,pos+4)
        require(k not in groups and pos+24<=end<=len(b),'group '+k)
        groups[k]=b[pos+24:end];pos=end
    for new in [topics()]:
        for k,v in new.items():groups[k]=groups.get(k,b'')+v
    body=b''.join(group(k,x) for k,x in groups.items())
    rec=list(records(body)); parents={g[:j] for *_,g in rec for j in range(1,len(g)+1)}
    require(len({i for k,i,*_ in rec})==len(rec),'id collision')
    return record('TES4',0,[('HEDR',P('fII',1.7,len(rec)+len(parents),max(i&0xffffff for k,i,*_ in rec if i>=0x01000000)+1)),
        ('CNAM','Nivea'),('SNAM','Nivea Follower SE 0.2.9 - Private Talks / NFF EN TEST'),('MAST','Skyrim.esm'),('DATA',bytes(8))])+body
