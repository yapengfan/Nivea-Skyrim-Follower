"""Append D1 without reserializing the inherited character, legacy scripts or art."""
from catalog import *
from routes import (P, U, Z, I, record, group, records, fields, name, c, cond, identity,
                    joined, following, waiting, player, quest, actor, npc, vt, tid, PLUGIN)
from plugin import wavpath

Q=0x01000C00
GLOBALS={1:'Greeting',2:'Chat',3:'Bark',4:'Reply',5:'Quiet',6:'Bond',7:'Points'}
DATA=BUILD/'Data'
SEQ='SEQ/NiveaFollower.seq'
def gid(n):return Q+n
def iid(n):return 0x01001000+n
def branch(n):return 0x01001100+n
def topic(n):return 0x01001200+n
def frag(n):return f'NivD1I{n:03}'
def edid(n):return f'ND1R{n:03}'
def voice_path(n):
    tag = 'Niv02Hello' if n in HELLO else 'Niv02Chat' if n in TALK else edid(n) if n in REPLY else 'ND1Idle'
    q='Niv02Dlg' if n in HELLO+TALK else 'NivD1'
    return wavpath(q,tag,iid(n))[:-4]+'.fuz'
def w(s):return P('H',len(s))+s.encode('ascii')
def script(s):return P('HHH',5,2,1)+w(s)+P('BH',0,0)
def vm(n):
    tag=frag(n)
    return script(tag)+P('BB',2,3)+w(tag)+b''.join(b'\x01'+w(tag)+w('Fragment_'+i) for i in '01')
def controller():
    vmad=script('NivD1Controller')+P('BHHH',2,0,0,1)+P('HHI',0,0,Q)+script('NivD1Player')
    return record('QUST',Q,[('EDID','NivD1'),('VMAD',vmad),('DNAM',P('HBBII',0x111,64,0xff,0,0)),
        ('CTDA',cond(identity[0])),('NEXT',b''),('INDX',P('HBB',0,2,0)),('ANAM',1),
        ('ALST',0),('ALID','Player'),('FNAM',0),('ALFR',player),('VTCK',0),('ALED',b'')])
def slot_gate(g,n=0): return c(74,n,gid(g))
def status(n):
    # NPC identity is checked independently of saved conversation state.
    checks=identity+(waiting if n==4 else joined if n in TALK else following)
    checks += [c(58,20,quest,'>='),c(46,0),c(46,0,ref=player),c(1,650,player,'<')]
    for ref in [0,player]:
        checks += [c(289,0,ref=ref),c(323,0,ref=ref),c(590,0,ref=ref),c(91,0,ref=ref),c(286,0,ref=ref)]
    if n in IDLE:
        checks += [c(249,0),slot_gate(3,n),slot_gate(4)]
    elif n in REPLY:
        checks += [slot_gate(4,REPLY[n])]
    elif n in HELLO:
        checks += [c(249),slot_gate(1,n)]
        if n==1:checks += [c(18,5,0,'>='),c(18,12,0,'<')]
        if n==3:checks += [c(300,0),c(300,0,ref=player)]
    else:
        checks += [slot_gate(2,n)]
        if n==8:checks += [c(18,18,0,'>='),c(300),c(300,ref=player)]
    if n in FRIEND: checks.append(c(74,2,gid(6),'>='))
    return checks

def info(n,previous=0):
    parts=[('VMAD',vm(n)),('ENAM',P('HH',512 if n in IDLE else 0,0)),('PNAM',previous),('CNAM',b'\0')]
    if n in TALK:parts += [('TCLT',tid(k)) for k in (41,42,43,45,46)]
    parts += [('TRDT',P('IIIIII',0,30,0,1,0,1)),('NAM1',D[n]['ResponseZH']),('NAM2',''),('NAM3','')]
    return record('INFO',iid(n),parts+[('CTDA',cond(t)) for t in status(n)])
def topics():
    branches,dialogs=[],[]
    for r in (0,*sorted(REPLY)):
        ed=edid(r) if r else 'ND1Idle'
        parts=[('EDID',ed)]
        nums=(r,) if r else IDLE
        if r:
            branches.append(record('DLBR',branch(r),[('EDID',ed+'Branch'),('QNAM',Q),('TNAM',0),('DNAM',1),('SNAM',topic(r))]))
            parts += [('FULL',D[r]['PlayerZH']),('PNAM',P('f',88.0 if D[r]['Node']=='接话A' else 87.0)),('BNAM',branch(r))]
        else: parts.append(('PNAM',P('f',35.0)))
        parts += [('QNAM',Q),('DATA',P('BBH',0,0,0) if r else P('BBH',0,7,94)),
                  ('SNAM',b'CUST' if r else b'IDLE'),('TIFC',len(nums))]
        prev=0
        children=[]
        for n in nums:
            children.append(info(n,prev))
            prev=iid(n)
        dialogs.append(record('DIAL',topic(r),parts)+group(topic(r),b''.join(children),7))
    return b''.join(branches),b''.join(dialogs)
def patch_topics(original):
    # Insert new candidates before the original fallback and maintain the PNAM chain.
    out=[]
    for k,i,fl,d,g in records(original):
        if k!='DIAL':continue
        a=dict(fields(d))
        tag=name(d)
        add={'Niv02Hello':HELLO,'Niv02Chat':TALK}.get(tag,())
        part=[(key,len(add)+I(v) if key=='TIFC' else v) for key,v in fields(d)]
        children=[]
        prev=0
        for n in add:
            children.append(info(n,prev))
            prev=iid(n)
        for kind,j,flags,body,parents in records(original):
            if kind!='INFO' or parents[-1][0]!=U(i):continue
            subfields=list(fields(body))
            if add and not I(dict(subfields)['PNAM']):
                subfields=[(key,prev if key=='PNAM' else v) for key,v in subfields]
            if tag=='Niv02Wild':
                subfields=[('VMAD',vm(0))]+subfields+[('CTDA',cond(slot_gate(g))) for g in (3,4,5)]
            children.append(record(kind,j,subfields,flags))
        require(len(children)==I(a['TIFC'])+len(add),tag)
        out.append(record(k,i,part,fl)+group(i,b''.join(children),7))
    return b''.join(out)
def make(previous):
    # Reuse the frozen legacy dialogue groups and unchanged 025 assets.
    require(sha(previous)=='8bb84691fb1d540ff36351dc1647d31683ecd7f761c5d0757ee42a3dc90460fd','0.2.5 ESP')
    original=(BASE/'base024.esp').read_bytes()
    require(sha(original)=='cfd0403a3b2053c67a9e9b207d14cca0c01fc6e5c796b779159b1180fd110112','Legacy ESP')
    pos=24+I(original,4)
    groups={}
    while pos<len(original):
        size=I(original,pos+4)
        require(original[pos:pos+4]==b'GRUP' and 24<=size<=len(original)-pos,'Invalid group')
        groups[original[pos+8:pos+12].decode()]=original[pos+24:pos+size]
        pos+=size
    b,d=topics()
    groups['GLOB']=b''.join(record('GLOB',gid(i),[('EDID','NivD1'+s),('FNAM',b'f'),('FLTV',P('f',0.0))]) for i,s in GLOBALS.items())
    groups['QUST']+=controller()
    groups['DLBR']+=b
    groups['DIAL']=patch_topics(group('DIAL',groups['DIAL']))+d
    order='GLOB RACE ARMO NPC_ CELL DIAL QUST VTYP ARMA RELA DLBR'.split()
    require(set(order)==set(groups),'Unexpected inherited group')
    body=b''.join(group(k,groups[k]) for k in order)
    major=list(records(body))
    paths={g[:n] for k,i,fl,x,g in major for n in range(1,len(g)+1)}
    require(len(set(i for k,i,fl,x,g in major))==len(major),'Duplicate FormID')
    header=record('TES4',0,[('HEDR',P('fII',1.7,len(major)+len(paths),1+max(i&0xffffff for k,i,fl,x,g in major))),
        ('CNAM','Nivea'),('SNAM','Nivea Follower SE 0.2.6 - Daily 01 Complete / NFF EN TEST'),('MAST','Skyrim.esm'),('DATA',bytes(8))])
    return header+body

if __name__=='__main__':
    verify_source()
    assets=baseline()
    DATA.mkdir(parents=True,exist_ok=True)
    output=make(assets[PLUGIN])
    (DATA/PLUGIN).write_bytes(output)
    require(assets[SEQ]==U(quest)+U(Q),'Unexpected legacy SEQ')
    (DATA/'SEQ').mkdir(exist_ok=True)
    (DATA/SEQ).write_bytes(assets[SEQ])
    print('ESP:',len(output),sha(output))
