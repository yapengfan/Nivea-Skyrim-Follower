"""Dialogue carried over from 0.2.2. Stable local IDs, self-contained bilingual text."""
from esp import *
import csv, hashlib
ROOT=Path(__file__).resolve().parent
PLUGIN='NiveaFollower.esp'
QUEST='Niv02Dlg'
VOICE='Niv02Voice'
def sha(b): return hashlib.sha256(b).hexdigest()
npc=0x01000803
actor=0x01000805
vt=0x01000806
quest=0x01000807
current=0x5C84E
possible=0x5C84D
count=0xBCC98
player=0x14
# CTDA (function, comparison value, first argument, operator, explicit subject)
def c(fn,value=1,arg=0,op='=',ref=0):return (fn,value,arg,op,ref)
def cond(t):
    fn,value,arg,op,ref=t
    return P('IfIIIIII',('=','!=','>','>=','<','<=').index(op)<<5,value,fn,arg,0,2 if ref else 0,ref,0xffffffff)
identity=[c(72,1,npc),c(136,1,actor),c(426,1,vt)]
outside=[c(453,0),c(73,0,current,'<')]
joined=[c(453),c(71,1,current),c(73,0,current,'>=')]
new=outside+[c(58,20,quest,'<')]
former=outside+[c(58,20,quest,'>=')]
# NFF checks membership and physical capacity when the player commits.
free=[c(289,0),c(289,0,ref=player)]
following=joined+[c(14,0,95)]
waiting=joined+[c(14,1,95)]
active=[c(249)]
noScene=[c(249,0),c(590,0),c(590,0,ref=player),c(1,1100,player,'<'),c(46,0,ref=player)]
calm=noScene+[c(289,0),c(289,0,ref=player),c(323,0),c(323,0,ref=player),c(91,0),c(286,0,ref=player)]
outdoor=following+calm+[c(300,0),c(300,0,ref=player)]
def vmad(script,at_end=False):
    def w(s): return P('H',len(s))+s.encode('ascii')
    return P('HHH',5,2,1)+w(script)+P('BHBB',0,0,2,2 if at_end else 1)+w(script)+b'\x01'+w(script)+w('Fragment_0')
# Key suffixes do not depend on source-table ordering.
ids={f'{name}_{i:03}':base+i for name,base,maximum in [('GREETING',0,4),('INTRO',10,4),('RECRUIT',20,2),('FOLLOW',30,6),('TALK',40,9),('COMBAT',50,6),('ENV',60,4)] for i in range(1,maximum+1)}
def fid(key):return 0x01000a00+ids[key]
def tid(index):return 0x01000900+index
def bid(index):return 0x01000820+index
def response(key,checks,links=(),flags=0,script=False,gate=False,end=False):
    return dict(key=key,id=fid(key)+(0x80 if gate else 0),checks=identity+checks,links=links,flags=flags,
        script='Niv02_'+key if script else None,end=end,gate=gate)
def layout():
    topics={}
    def add(ix,tag,branch,priority,responses,prompt=None,category=(0,0,'CUST')):
        assert ix not in topics and len(tag)+len(QUEST)<=25
        topics[ix]=dict(ix=ix,tag=tag,branch=branch,priority=priority,responses=responses,
            title=lines[prompt]['玩家选项或触发'] if prompt else None,category=category)
    def choice(key,tag,checks,priority,branch=None,links=(),flags=0,script=False):
        i=ids[key]
        add(i,tag,branch or i,priority,[response(key,checks,links,flags,script,end=script)],key)
    def command(key,tag,pre,post,priority,branch=None):
        i=ids[key]
        # Begin on a short silent response. Only the linked topic can speak a confirmation.
        add(i,tag+'Cmd',branch or i,priority,[response(key,pre,(i+80,),64,True,True)],key)
        add(i+80,tag+'OK',branch or i,priority,[response(key,post,flags=1)])
    add(1,'Niv02Hello',None,90,[
        response('GREETING_001',outside+active+[c(58,0,quest)],script=True),
        response('GREETING_002',outside+active+[c(58,10,quest)]),
        response('GREETING_003',joined+active,script=True),
        response('GREETING_004',former+active)],category=(7,79,'HELO'))
    # The four questions are already eligible at stage 0. Dialogue availability is
    # evaluated before the first hello's Begin fragment on some game builds.
    choice('INTRO_001','Niv02Who',new,90)
    choice('INTRO_002','Niv02Why',new,85)
    choice('INTRO_003','Niv02Origin',new,80)
    choice('INTRO_004','Niv02Plans',new,75,links=(21,22))
    command('RECRUIT_001','Niv02Invite',new+free,joined,75,14)
    choice('RECRUIT_002','Niv02Farewell',new,60,14,flags=1)
    command('FOLLOW_002','Niv02Wait',following,waiting,96)
    command('FOLLOW_003','Niv02Resume',waiting,following,96)
    choice('FOLLOW_004','Niv02Trade',joined,90,script=True)
    command('FOLLOW_005','Niv02Dismiss',joined,former,15)
    command('FOLLOW_006','Niv02Rejoin',former+free,joined,93)
    choice('TALK_007','Niv02Chat',joined,75,links=(41,42,43,45,46))
    for i,tag in [(1,'Likes'),(2,'Magic'),(3,'Road'),(6,'Books')]:
        choice('TALK_%03d'%i,'Niv02'+tag,joined,70-i,47)
    add(45,'Niv02How',47,65,[response('TALK_004',joined+[c(300,0),c(147,0.50,0,'>=')]),
        response('TALK_005',joined)],'TALK_005')
    # Dedicated top-level recruitment in addition to the plans submenu.
    command('FOLLOW_001','Niv02Join',new+free,joined,100)
    topics[31]['title']='【招募】我们结伴同行吧。'
    topics[36]['title']='【再招募】愿意再次同行吗？'
    topics[36]['priority']=100
    # All six commands start with voiced, nonempty text. Never require the
    # post-action state for a response to be available before the action.
    for idx,phrase in [(21,'INVITE'),(31,'INVITE'),(32,'WAIT'),(33,'RESUME'),(35,'DISMISS'),(36,'REJOIN')]:
        cmd=topics[idx]['responses'][0]
        if idx==31:
            cmd['script']='Niv02_RECRUIT_001'
        cmd['key']='GATE_'+phrase
        # Fallback remains eligible only while the original state is unchanged.
        # The success path remains first, and is guarded by the new live state.
        failure=dict(cmd,key='GATE_BUSY',id=0x01000b00+idx,flags=1,
                     script=None,links=(),gate=False,end=False)
        topics[idx+80]['responses'].append(failure)
    # One opportunity per save for each pilot bark. No polling, no random repeats.
    for key,tag,cat,checks in [
        ('COMBAT_001','Niv02Threat',(5,59,'NOTC'),following+noScene+[c(289),c(323,1)]),
        ('COMBAT_005','Niv02Safe',(5,61,'COTN'),following+calm)]:
        add(ids[key],tag,None,80,[response(key,checks,flags=516)],category=cat)
    add(61,'Niv02Wild',None,20,[
        response('ENV_001',outdoor+[c(75)],flags=516),
        response('ENV_002',outdoor+[c(266),c(75,0),c(62,0),c(18,21,0,'>=')],flags=516)],category=(7,94,'IDLE'))
    return topics

def readtable(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))
lines={r['LineID'][3:]:r for r in readtable(ROOT/'lines.tsv')}
extra={r['LineID'][3:]:r for r in readtable(ROOT/'gates.tsv')}
assert len(lines)==37 and len(extra)==6
en={key:r['Nivea_EN'] for key,r in (lines|extra).items()}
def spoken(key):
    return (extra if key.startswith('GATE_') else lines)[key]['妮薇娅台词']
