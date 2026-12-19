"""Decode the final ESP and test the engine-facing menu predicates, independent of route generation."""
from collections import defaultdict
from itertools import product
from plugin import *
from operator import eq, ne, gt, ge, lt, le

def decode(b, packaged=True):
    rr=list(records(b))
    assert len(rr)==len(set(i for k,i,f,d,g in rr))
    groups={g[:n] for k,i,f,d,g in rr for n in range(1,len(g)+1)}
    if packaged:
        _,total,nid=st.unpack('<fII',dict(fields(rr[0][3]))['HEDR'])
        assert total==len(rr)-1+len(groups)
        assert nid>max(i&0xffffff for k,i,f,d,g in rr if i>>24==1)
    return {i:(k,list(fields(d)),g) for k,i,f,d,g in rr}
def string(b):return b.rstrip(b'\0').decode('utf8')
def verify(raw=None):
    notes=[]
    def ok(s):notes.append('PASS '+s)
    groups=dialogue_groups()
    combined=b''.join(groups.values())
    assert sha(combined)=='e9174a9546df1114790561068ec1a2dc61519e3e5190fa8d96e81aeadaf46143'
    db=decode(combined, packaged=False)
    if raw is not None:
        assert sha(raw)=='cfd0403a3b2053c67a9e9b207d14cca0c01fc6e5c796b779159b1180fd110112'
        actual=decode(raw)
        assert all(actual[i]==entry for i,entry in db.items())
        assert all(raw.count(g)==1 for g in groups.values())
        db=actual
        ok('Integrated ESP hash and four complete dialogue groups match.')
    else:
        ok('In-memory source records only. No installed plugin required.')
    def get(i,name):return [v for k,v in db[i][1] if k==name]
    def one(i,k):
        v,=get(i,k)
        return v
    def form(i,k):return I(one(i,k))
    if raw is not None: assert get(0,'MAST')==[Z('Skyrim.esm')] and form(npc,'VTCK')==vt
    assert one(quest,'DNAM')[0]&1
    roots=set(); topics={}; replies=defaultdict(list); trace=[]; routes={}
    sounds={spoken(key):key for key in list(lines)+list(extra)}
    for i,(kind,ff,g) in db.items():
        if kind=='DLBR':
            child=form(i,'SNAM')
            assert form(i,'DNAM')==1 and form(i,'QNAM')==quest and form(child,'BNAM')==i
            roots.add(child)
        if kind=='DIAL':
            assert form(i,'QNAM')==quest
            topics[i]=string(one(i,'EDID'))
        if kind!='INFO':continue
        t=I(g[-1][0]); assert g[-1][1]==7
        assert form(i,'PNAM')==(replies[t][-1] if replies[t] else 0)
        replies[t].append(i)
        for d in get(i,'TCLT'):
            assert db[I(d)][0]=='DIAL' and form(I(d),'BNAM')==form(t,'BNAM')
        text=string(one(i,'NAM1'))
        assert text and one(i,'TRDT')[12]==1
        key=sounds[text];routes[i]=key
        assert not any(I(a,8)==74 and I(a,12)==0xbcc98 for a in get(i,'CTDA'))
        script=''
        if get(i,'VMAD'):
            v=one(i,'VMAD');script=v[8:8+int.from_bytes(v[6:8],'little')].decode()
            assert v==vmad(script,script=='Niv02_FOLLOW_004')
        path=wavpath(string(one(quest,'EDID')),topics[t],i)
        trace.append(dict(LineID='NV_'+key,Topic=topics[t],TopicID=f'{t:08X}',INFO=f'{i:08X}',Script=script,
                          Option=string(dict(db[t][1]).get('FULL',b'')),ZH=text,English=en[key],Path=path[:-4]+'.fuz'))
    assert len(trace)==len({r['Path'].casefold() for r in trace})==39
    assert len({r['LineID'] for r in trace})==33
    assert len(roots)==11 and len(topics)==28
    assert all(form(t,'TIFC')==len(replies[t]) for t in topics)
    visible=roots|{t for t in topics if not get(t,'BNAM')}
    for _ in topics:
        visible.update({I(k) for t in visible for i in replies[t] for k in get(i,'TCLT')})
    assert visible==topics.keys()
    ok('39/39 non-empty responses reachable. 11 root choices. No PlayerFollowerCount menu condition.')
    def S(stage,team=0,wait=0,vanilla=0):
        return {(72,npc,0):1,(136,actor,0):1,(426,vt,0):1,(58,quest,0):stage,
                (453,0,0):team,(71,current,0):team,(73,current,0):team-1,(71,possible,0):1,
                (74,count,0):vanilla,(14,95,0):wait,(249,0,0):1,(1,player,0):200,(18,0,0):12}
    def match(i,state):
        for a in get(i,'CTDA'):
            op,x,fn,arg,zero,mode,ref,tail=st.unpack('<IfIIIIII',a)
            assert op&31==0 and not zero and mode==(2 if ref else 0) and tail==0xffffffff
            if not (eq,ne,gt,ge,lt,le)[op>>5](state.get((fn,arg,ref),0),x):return False
        return True
    def pick(idx,s):return next((i for i in replies[tid(idx)] if match(i,s)),None)
    def menu(s):return {t-tid(0) for t in roots if pick(t-tid(0),s)}
    for stage,vanilla in product((0,10),(0,1,2,10)):
        s=S(stage,vanilla=vanilla)
        assert menu(s)=={11,12,13,14,31} and pick(21,s)
        assert [I(v) for v in get(pick(14,s),'TCLT')]==[tid(21),tid(22)]
        for n in (21,31):
            assert one(pick(n,s),'VMAD')==vmad('Niv02_RECRUIT_001')
        assert not get(pick(22,s),'VMAD')
        assert not pick(31,s|{(289,0,0):1}) and not pick(21,s|{(289,0,player):1})
    assert '招募' in string(one(tid(31),'FULL'))
    assert st.unpack('<f',one(tid(31),'PNAM'))[0]==100
    ok('First contact and returning visitor: direct invitation plus plans submenu under vanilla counts 0, 1, 2, 10. No combat recruitment.')
    states=[S(0),S(10),S(20,1),S(20,1,1),S(20,vanilla=1)]
    assert [menu(s) for s in states[2:]]==[{32,34,35,47},{33,34,35,47},{36}]
    for s,k in zip(states,[1,2,3,3,4]):
        assert routes[pick(1,s)]=='GREETING_%03d'%k and not pick(1,s|{(249,0,0):0})
    for n,a,b in ((21,1,2),(31,0,2),(31,1,2),(32,2,3),(33,3,2),(35,2,4),(35,3,4),(36,4,2)):
        entry=pick(n,states[a]); assert form(entry,'ENAM')&64
        assert form(entry,'TCLT')==tid(n+80)
        success=pick(n+80,states[b]); failure=pick(n+80,states[a])
        assert success and failure and routes[failure]=='GATE_BUSY' and not routes[success].startswith('GATE_')
        assert not match(success,states[a]) and not match(failure,states[b])
    assert one(pick(34,states[2]),'VMAD')==vmad('Niv02_FOLLOW_004',True)
    ok('Five states, rejoin, trade and eight success/failure transitions; no false confirmations in unchanged fixtures.')
    checks=0
    for s in states:
        for key in [(72,npc,0),(136,actor,0),(426,vt,0)]:
            for i in routes:
                assert not match(i,s|{key:0})
                checks+=1
    ok(f'{checks} non-target identity cases excluded.')
    assert trace==readtable(ROOT/'mapping.tsv'), 'Mapping differs from dialogue responses'
    print('\n'.join(notes))
    return trace
