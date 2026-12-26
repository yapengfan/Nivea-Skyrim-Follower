"""Voice-specific adapters for Skyrim's standard Temple of Mara flow.

No quest, scene, alias, faction, NPC or pre-existing INFO is replaced. The
one DIAL with a child added is the unnamed native vow turn. All bind calls
below refer to scripts shipped by the game and properties from that turn.
"""
from pathlib import Path
import csv
from routes import P,U,I,record,records,fields,group,name,identity,c,cond,player
from plugin import wavpath

ROOT = Path(__file__).resolve().parents[1]
COURT, WED, FIN, BREAK = 0x74793, 0x7404E, 0x21382, 0x7431B
OWNER = {COURT:'RelationshipMarriage', WED:'RelationshipMarriageWedding',
         FIN:'RelationshipMarriageFIN', BREAK:'RelationshipMarriageBreakUp'}
BASE = 0x01003800
VOW = 0x74785
FALLBACK = 'Sound/Voice/Skyrim.esm/Niv02Voice/relationsh__0007478e_1.fuz'
# FIN reference alias, native topic, winning HearthFires INFO, native label.
HOUSES = [
    ('Whiterun',4,0xC57E0,0x02003E51,'我们可以住在我在白漫城的房子里。'),
    ('Riften',8,0xC57E1,0xC57FD,'我在裂谷城有栋房子。'),
    ('Markarth',5,0xC57E2,0xC57F0,'我在马卡斯城的房子将会很完美。'),
    ('Windhelm',6,0xC57E3,0xC57FA,'我在风舵城的房子怎么样？'),
    ('Solitude',7,0xC57E5,0xC57F5,'让我们住在我在独孤城的房子里吧。')]
VOW_TOPIC = [('PNAM',P('f',50)),('QNAM',U(WED)),('DATA',P('BBH',0,2,14)),('SNAM',b'SCEN')]

def w(s):
    return P('H',len(s))+s.encode('ascii')

def bind(script, props=(), end=False, fragment=0):
    data = P('HHH',5,2,1)+w(script)+P('BH',0,len(props))
    for key,slot,fid in props:
        data += w(key)+P('BBHHI',1,1,0,slot,fid)
    return data+P('BB',2,2 if end else 1)+w(script)+b'\1'+w(script)+w(f'Fragment_{fragment}')

def bindings():
    result = {
        0x74DE3:bind('TIF__00074DE3',[('MarriageAskedFaction',65535,0xFF7F3),('LoveInterest',0,COURT)],fragment=1),
        0x74316:bind('TIF__00074316',end=True),
        0x2E11A:bind('TIF__0002E11A')}
    for city,slot,topic,info,_ in HOUSES:
        props = [('SolitudeHouse',7,FIN)]
        if slot!=7:props.append((city+'House',slot,FIN))
        if slot==6:props.reverse()
        script = 'BYOH_TIF__01003E51' if slot==4 else f'TIF__{info:08X}'
        result[info] = bind(script,props,end=True)
    return result

def check_sources(mo):
    """Refuse to silently build against a different topic, script or alias schema."""
    data = Path(mo)/'StockGame/Data'
    refs = bindings()
    seen = set()
    for filename in ('Skyrim.esm','HearthFires.esm'):
        for t,k,_,d,p in records((data/filename).read_bytes(),choose=['QUST','DIAL']):
            if t=='QUST' and k in OWNER:
                if name(d)!=OWNER[k]:raise ValueError(hex(k))
                aliases = {}
                for f,b in fields(d):
                    if f in ('ALST','ALLS'):slot=I(b)
                    if f=='ALID':aliases[slot]=b.rstrip(b'\0').decode()
                if aliases[0]!='LoveInterest':raise ValueError((filename,hex(k),aliases[0]))
                if k==FIN and not all(aliases[i]==city+'House' for city,i,*_ in HOUSES):
                    raise ValueError('home alias drift')
                seen.add(k)
            if filename=='Skyrim.esm' and t=='DIAL' and k==VOW:
                if list(fields(d))!=VOW_TOPIC+[('TIFC',U(1))]:raise ValueError('vow topic changed')
                seen.add(k)
            if t=='INFO' and k in refs and (filename=='HearthFires.esm')==(k in {x[3] for x in HOUSES}):
                if dict(fields(d)).get('VMAD')!=refs[k]:raise ValueError(f'native TIF changed {k:X}')
                seen.add(k)
    missing=(set(OWNER)|set(refs)|{VOW})-seen
    if missing:raise ValueError('native bindings missing '+repr(missing))

def stage(q,s,done=1):
    return ('CTDA',P('IfIIIIII',0,done,59,q,s,0,0,0xFFFFFFFF))

def checks(*items):
    return [('CTDA',cond(x)) for x in items]

def native(mo=None):
    if mo is not None:check_sources(mo)
    with (ROOT/'baseline/baseline/data/handoff/Lines.tsv').open(encoding='utf-8-sig') as f:
        zh={row['LineID']: row['ResponseZH'] for row in csv.DictReader(f,delimiter='\t')}
    refs=bindings()
    voices={FALLBACK:'NV_R01_IDO'}
    topics=[]
    branches=[]
    globs=[record('GLOB',BASE+i,[('EDID','NivR8Native'+key),('FNAM',b'f'),('FLTV',P('f',0.0))])
           for i,key in enumerate(['Proposal','Reconcile','Housing'])]

    def topic(idx,owner,turn,label,guard,binding=None,root=None,links=()):
        info=BASE+0x40+idx
        tag='N8'+str(idx)
        key='NV_R01_'+turn
        if idx==0:
            tag=''
            fields8=VOW_TOPIC+[('TIFC',2)]
            tid=VOW
        else:
            tid=BASE+0x20+idx
            branch=BASE+0x10+(root or idx)
            if root is None:
                # Same post-wedding blocking greeting as the native FIN branch.
                flags=2 if idx==3 else 1
                branches.append(record('DLBR',branch,[('EDID','NivR8NativeBranch'+str(idx)),
                    ('QNAM',owner),('TNAM',0),('DNAM',flags),('SNAM',tid)]))
            fields8=[('EDID',tag)]
            if label:fields8.append(('FULL',label))
            fields8.extend([('PNAM',P('f',50 if root else 96)),('BNAM',branch),('QNAM',owner),
                            ('DATA',P('BBH',0,0,0)),('SNAM',b'CUST'),('TIFC',1)])
        attrs=[('VMAD',refs[binding])] if binding else []
        attrs += [('ENAM',P('HH',0 if links or idx==0 else 1,0)),('PNAM',0),('CNAM',b'\0')]
        attrs += [('TCLT',BASE+0x20+j) for j in links]
        attrs += [('TRDT',P('IIIIII',0,30,0,1,0,1)),('NAM1',zh[key]),('NAM2',''),('NAM3','')]
        attrs += checks(*identity)+guard
        body=record('INFO',info,attrs)
        topics.append(record('DIAL',tid,fields8)+group(tid,body,7))
        voices[wavpath(OWNER[owner],tag,info)[:-4]+'.fuz']=key

    # LoveInterest's turn within the unmodified priest scene. No result fragment.
    alias=checks(c(566,1,0))
    topic(0,WED,'IDO',None,alias+[stage(WED,100,0),stage(WED,200,0)])
    unmarried=checks(c(71,0,0xC6472,ref=player),c(71,0,0xC6472),c(71,0,0x47A01))
    ask=checks(c(74,1,BASE),c(56,0,WED),c(56,0,FIN),c(56,0,BREAK),
               c(182,1,0xC891B,ref=player),c(403,1,player,'>='),c(71,1,0x19809),c(71,0,0x7431A))
    topic(1,COURT,'KEEP','我戴上了玛拉护符。我们这就请玛拉莫安排婚礼，好吗？',
          ask+unmarried+[stage(COURT,10),stage(COURT,20,0),stage(COURT,30,0)],0x74DE3)
    topic(2,BREAK,'KEEP','是我错了，我们能重新开始吗？',
          checks(c(74,1,BASE+1),c(58,0,BREAK),c(71,1,0x19809))+alias+unmarried+
          [stage(BREAK,100,0),stage(BREAK,200,0)],0x74316)

    married=checks(c(74,1,BASE+2),c(71,1,0xC6472,ref=player),c(71,1,0xC6472))+alias
    married += [stage(WED,100),stage(WED,200,0),stage(FIN,10,0),stage(FIN,200,0)]
    # The original HousePurchase script uses one variable per city. Require
    # at least one actual selectable destination even before the greeting.
    def purchased(city,or_next=False):
        return [('CTDA',P('IfIIIIII',96+int(or_next),1,629,0xA7B33,0,0,0,0xFFFFFFFF)),
                ('CIS2','::'+city+'HouseVar_var')]
    any_house=sum((purchased(h[0],i+1<len(HOUSES)) for i,h in enumerate(HOUSES)),[])
    topic(3,FIN,'WHERE',None,married+any_house,0x2E11A,links=range(4,9))
    for num,(city,_,_,key,label) in enumerate(HOUSES,4):
        topic(num,FIN,'MOVE',label,married+purchased(city),key,root=3)
    return {'GLOB':b''.join(globs),'DLBR':b''.join(branches),'DIAL':b''.join(topics)},voices
