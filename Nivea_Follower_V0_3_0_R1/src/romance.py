"""Independent R01 adapter. Original D2 package is the only plugin input."""
from pathlib import Path
import sys,json,hashlib,struct,csv,re
from zipfile import ZipFile
from collections import Counter,defaultdict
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
DIST,QA,DATA,HAND=[ROOT/k for k in ('dist','qa','build/Data','baseline/baseline/data/handoff')]
BASE=ROOT/'inputs/NiveaFollower_SE_0.2.7_D2_NFF_EN_ZH_TEST_Full.zip'
BASESHA='81afa4ccb254da13ad384b02ae629b25957189929aeace772cee8848eee6d4e8'
CTRL='Scripts/NivD1Controller.pex'
FULL='NiveaFollower_SE_0.2.8_R01_D2_NFF_EN_ZH_TEST_Full.zip'
SOURCE='NiveaFollower_SE_0.2.8_R01_Source.zip'
DEMO='Nivea_Romance_01_Audition.html'
E={int(x['EdgeID'][1:]):x for x in read(HAND/'Routes.tsv')}
L={x['LineID']:x for x in read(HAND/'Lines.tsv')}
S={x['GroupID']:x for x in read(HAND/'Scenes.tsv')}
times={r['LineID']:r for r in read(ROOT/'baseline/baseline/voice/fuz-check.tsv')}
d2={x['LineID']:x for x in read(ROOT/'d2/integration.tsv')}
slots={r['ExternalLineID']:int(d2[r['ExternalLineID']]['Slot']) for r in read(HAND/'ReadOnly.tsv')}
ORD={k:j for j,k in enumerate(L,1)}
STATES=list(dict.fromkeys(e[k] for n,e in E.items() if n<=74 for k in ('From','To')))
NODES={s:j for j,s in enumerate(STATES)}
NORMAL=[n for n,e in E.items() if e['Kind'] in ('PLAYER','EVENT')]
TOP={19:('早。','Morning.'),22:('这几天，你过得怎么样？','How have you been?'),33:('来，咱们打水漂吧。','Ready to skip some stones?'),36:('咱们逛逛这个摊子？','Shall we look around this stall?'),39:('坐这儿喝点什么吧。','Let’s sit here and have a drink.'),42:('今天玩得开心吗？','Did you have a good time?'),76:('你想怎么称呼我？','What would you like to call me?'),88:('刚才那本书，你也在看？','Were you reading that book too?'),102:('想给家里写封信吗？','Feel like writing home?'),110:('现在没有公事了。','That’s enough business for now.'),112:('戒指戴着合适吗？','Does the ring fit?')}
IDLE=[n for n in NORMAL if n not in TOP and E[n]['Kind']=='EVENT']
PARENTS={n:next(i for i in NORMAL if E[i]['To']==e['From']) for n,e in E.items() if e['From'].startswith('S_')}
def key(n):return E[n]['LineID']
def prompt(n):return TOP.get(n,(E[n]['PlayerZH'],E[n]['PlayerEN']))
def gid(n):return 0x01003300+n
def iid(n):return 0x01003000+n
def branch(n):return 0x01003100+n
def topic(n):return 0x01003200+n
def ed(n):return 'NR8Idle' if n in IDLE else f'NR8T{n:03}'
def frag(n):return f'NivR8I{n:03}'
def voice(n):return wavpath('NivD1',ed(n),iid(n))[:-4]+'.fuz'
def verify():
    with ZipFile(ROOT/'inputs/Nivea_Romance_01.zip') as z:
        require(all(z.read(n)==(ROOT/'data'/n).read_bytes() for n in z.namelist()),'attachment changed')
    spec=json.loads((HAND/'Base.json').read_text(encoding='utf-8-sig'))
    require(sha((ROOT/'inputs/Nivea_Daily_02.zip').read_bytes())==spec['baseline_zip_sha256'],'source mismatch')
    require(sha(BASE.read_bytes())==BASESHA==json.loads((ROOT/'d2/package.json').read_text())['sha256'],'D2 mismatch')
    require(list(slots.values())==[211,212,213,193,174] and not set(L)&set(d2),'read-only drift')
    require(len(NORMAL)==109 and len(set(map(key,NORMAL)))==96 and len(E)==117 and set(times)==set(L) and len(L)==100,'route counts')
    with ZipFile(BASE) as z:
        for k,x in d2.items():
            require(sha(z.read(x['FUZ']))==x['FuzSHA256'],'D2 '+k)
    for k,v in times.items():
        require(v['VoiceEN']==L[k]['VoiceEN'] and sha((ROOT/'voice/assets'/(k+'.fuz')).read_bytes())==v['FuzSHA256'],k)
    write(QA/'read-only.tsv',[dict(LineID=k,Slot=i,INFO=d2[k]['INFO'],Policy='D2Heard only') for k,i in slots.items()])
    write(QA/'nodes.tsv',[dict(Index=j,Node=s) for j,s in enumerate(STATES)])
def vm(n):
    s=frag(n);w=first.w
    return first.script(s)+P('BB',2,3)+w(s)+b''.join(b'\x01'+w(s)+w('Fragment_'+v) for v in '01')
def status(n):
    a=identity+[c(74,1,gid(n)),c(1,620,player,'<'),first.slot_gate(4)]
    for ref in (0,player):a+=[c(k,0,ref=ref) for k in (46,289,323,91,286,590)]
    if n in IDLE:a+=[c(249,0),first.slot_gate(3)]
    return a
def info(n,prev):
    a=[('VMAD',vm(n)),('ENAM',P('HH',512 if n in IDLE else 0,0)),('PNAM',prev),('CNAM',b'\0'),
       ('TRDT',P('IIIIII',0,30,0,1,0,1)),('NAM1',L[key(n)]['ResponseZH']),('NAM2',''),('NAM3','')]
    return record('INFO',iid(n),a+[('CTDA',cond(z)) for z in status(n)])
def topics():
    br,tt=[],[]
    for i,nums in [(0,IDLE)]+[(n,[n]) for n in NORMAL if n not in IDLE]:
        a=[('EDID',ed(nums[0]))]
        if i:
            br.append(record('DLBR',branch(i),[('EDID',ed(i)+'Branch'),('QNAM',Q),('TNAM',0),('DNAM',1),('SNAM',topic(i))]))
            a.extend([('FULL',prompt(i)[0]),('PNAM',P('f',(94 if i<75 or i in PARENTS else 71)-i*.01)),('BNAM',branch(i))])
        else:a.append(('PNAM',P('f',40.0)))
        a.extend([('QNAM',Q),('DATA',P('BBH',0,0,0) if i else P('BBH',0,7,94)),('SNAM',b'CUST' if i else b'IDLE'),('TIFC',len(nums))])
        body=b''.join(info(n,iid(nums[j-1]) if j else 0) for j,n in enumerate(nums))
        tt.append(record('DIAL',topic(i),a)+group(topic(i),body,7))
    gl=b''.join(record('GLOB',gid(n),[('EDID',f'NivR8Gate{n:03}'),('FNAM',b'f'),('FLTV',P('f',0.0))]) for n in NORMAL)
    return {'GLOB':gl,'DLBR':b''.join(br),'DIAL':b''.join(tt)}
def extend(b,native):
    pos=24+I(b,4); groups={}
    while pos<len(b):
        k=b[pos+8:pos+12].decode()
        end=pos+I(b,pos+4)
        require(k not in groups and pos+24<=end<=len(b),'group '+k)
        groups[k]=b[pos+24:end];pos=end
    for new in [topics(),native]:
        for k,v in new.items():groups[k]=groups.get(k,b'')+v
    body=b''.join(group(k,x) for k,x in groups.items())
    rec=list(records(body)); parents={g[:j] for *_,g in rec for j in range(1,len(g)+1)}
    require(len({i for k,i,*_ in rec})==len(rec),'id collision')
    return record('TES4',0,[('HEDR',P('fII',1.7,len(rec)+len(parents),max(i&0xffffff for k,i,*_ in rec if i>=0x01000000)+1)),
        ('CNAM','Nivea'),('SNAM','Nivea Follower SE 0.2.8 - Romance 01 / Daily 02 / NFF EN TEST'),('MAST','Skyrim.esm'),('DATA',bytes(8))])+body
