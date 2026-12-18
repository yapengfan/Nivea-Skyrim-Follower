"""Readback tests. Evaluate actual CTDAs as pure predicates on stated fixtures.
NO Skyrim VM or AI execution. Only metadata and synthetic states are tested."""
from build import *
from collections import defaultdict
import itertools
def unpack(b):
    return b.rstrip(b'\0').decode('utf8')
def read(b):
    rr=list(records(b)); assert len(rr)==len(set(r[1] for r in rr))
    head=dict(fields(rr[0][3])); ver,total,nid=st.unpack('<fII',head['HEDR'])
    paths={g[:n] for k,i,f,d,g in rr for n in range(1,len(g)+1)}
    assert total==len(rr)-1+len(paths) and nid>max((i&0xffffff) for k,i,f,d,g in rr if i>>24==1)
    return {i:(k,list(fields(d)),g) for k,i,f,d,g in rr}
def verify():
    log=[]
    def ok(test):log.append('PASS  '+test)
    raw=(DATA/PLUGIN).read_bytes()
    db=read(raw)
    def get(i,k):return [v for s,v in db[i][1] if k==s]
    def one(i,k):
        a=get(i,k);assert len(a)==1,(hex(i),k)
        return a[0]
    with zipfile.ZipFile(BASE) as z:
        base=read(z.read(PLUGIN))
        for f in z.namelist():
            if f!=PLUGIN:assert (DATA/f).read_bytes()==z.read(f)
    for i in base.keys()-{0,npc}:
        assert db[i]==base[i]
    assert base[npc][1]==[(k,U(0x13add) if k=='VTCK' else v) for k,v in db[npc][1]]
    assert get(0,'MAST')==[Z('Skyrim.esm')] and one(npc,'VTCK')==U(vt) and one(vt,'DNAM')==b'\x02'
    assert one(quest,'DNAM')[0]&1 and (DATA/'SEQ/NiveaFollower.seq').read_bytes()==U(quest)
    assert [int.from_bytes(d[:2],'little') for d in get(quest,'INDX')]==[0,10,20]
    ok('Header, SEQ, master, 7 inherited records. NPC changed only VTCK. 1 NIF + 11 DDS byte-identical.')
    topic={}; infos=defaultdict(list);choices=set();mapping={};seen=set()
    for i,(k,ff,g) in db.items():
        if k=='DLBR':
            assert I(one(i,'QNAM'))==quest
            start=I(one(i,'SNAM')); assert I(one(start,'BNAM'))==i and one(i,'DNAM')==U(1)
            choices.add(start)
        if k=='DIAL':
            assert I(one(i,'QNAM'))==quest
            topic[i]=unpack(one(i,'EDID'))
        if k!='INFO':continue
        parent=I(g[-1][0]); assert g[-1][1]==7
        assert one(i,'PNAM')==U(infos[parent][-1] if infos[parent] else 0)
        infos[parent].append(i)
        for dest in get(i,'TCLT'):
            assert db[I(dest)][0]=='DIAL' and one(I(dest),'BNAM')==one(parent,'BNAM')
        responseNo=one(i,'TRDT')[12]
        assert responseNo==1
        text=unpack(one(i,'NAM1'))
        path=wavpath(unpack(one(quest,'EDID')),topic[parent],i,responseNo)
        assert path.lower() not in seen;seen.add(path.lower())
        with wave.open(str(DATA/path),'rb') as wav:
            assert (wav.getnchannels(),wav.getsampwidth(),wav.getframerate())==(1,2,44100)
            assert wav.getnframes()>=2*44100
        if text:
            key,=[key for key,row in lines.items() if row['妮薇娅台词']==text]
            assert key not in mapping
            mapping[key]=(i,parent,topic[parent],path)
        else:
            assert one(i,'ENAM')==U(64) and len(get(i,'VMAD'))==len(get(i,'TCLT'))==1
    assert len(mapping)==26 and len(seen)==31 and len(choices)==10
    for t in topic:
        assert len(infos[t])==I(one(t,'TIFC'))
        if t in choices:assert unpack(one(t,'FULL'))
    reachable=choices|{t for t in topic if not get(t,'BNAM')}
    for _ in topic:
        reachable.update({I(l) for t in reachable for i in infos[t] for l in get(i,'TCLT')})
    assert reachable==set(topic)
    ok('26/37 source lines verbatim. 5 silent commands. 31 unique PCM files. All 26 DIAL reachable. No duplicate ID or dangling link.')
    F=lambda ix:0x01000900+ix
    def state(stage=0,team=False,wait=False,full=False):
        return {(72,0x01000803,0):1,(136,0x01000805,0):1,(426,0x01000806,0):1,(58,0x01000807,0):stage,
                (453,0,0):int(team),(71,0x5c84e,0):int(team),(73,0x5c84e,0):0 if team else -1,
                (71,0x5c84d,0):1,(74,0xbcc98,0):int(team or full),(14,95,0):int(wait),
                (249,0,0):1,(1,0x14,0):200,(18,0,0):12}
    def matches(info,s):
        for data in get(info,'CTDA'):
            op,val,fn,arg,unused,mode,ref,tail=st.unpack('<IfIIIIII',data)
            assert not (op&31) and unused==0 and mode==(2 if ref else 0) and tail==0xffffffff
            x=s.get((fn,arg,ref),0)
            if not [x==val,x!=val,x>val,x>=val,x<val,x<=val][op>>5]:return False
        return True
    def menu(s):return sorted(t-F(0) for t in choices if any(matches(i,s) for i in infos[t]))
    def selected(t,s):return next((i for i in infos[F(t)] if matches(i,s)),None)
    def links(i,s):return [I(v)-F(0) for v in get(i,'TCLT') if any(matches(j,s) for j in infos[I(v)])]
    S=[state(),state(10),state(20,True),state(20,True,True),state(20)]
    for s,expected,greeting in zip(S,[[11,12,13,14],[11,12,13,14],[32,34,35,47],[33,34,35,47],[36]],[1,2,3,3,4]):
        assert menu(s)==expected
        assert selected(1,s)==mapping['GREETING_%03d'%greeting][0]
        assert selected(1,s|{(249,0,0):0}) is None
    ok('Unmet / known / following / waiting / dismissed menus and active greetings. No passive hello.')
    assert links(selected(14,S[1]),S[1])==[21,22]
    assert links(selected(14,S[1]),state(10,full=True))==[22]
    assert not get(selected(22,S[1]),'VMAD') and I(one(selected(22,S[1]),'ENAM'))&1 and menu(state(20,full=True))==[]
    assert links(selected(47,S[2]),S[2])==[41,42,43,45,46]
    assert selected(45,S[2])==mapping['TALK_005'][0]
    assert selected(45,S[2]|{(147,0,0):0.8})==mapping['TALK_004'][0]
    assert selected(45,S[2]|{(147,0,0):0.8,(300,0,0):1})==mapping['TALK_005'][0]
    ok('Plans, invitation, decline, full-slot denial, repeat invitation, chat submenu and weather fallback.')
    for t,initial,done in [(21,1,2),(32,2,3),(33,3,2),(35,2,4),(35,3,4),(36,4,2)]:
        gate=selected(t,S[initial])
        assert get(gate,'VMAD') and not links(gate,S[initial]) and links(gate,S[done])==[t+80]
        reply=selected(t+80,S[done])
        assert I(one(reply,'ENAM'))&1 and not get(reply,'VMAD')
        assert unpack(one(t+80+F(0),'EDID')).endswith('OK')
    ok('6 command transitions. Failed/no-change outcomes cannot select success replies in the condition model.')
    trials=0
    for stage,team,wait,full in itertools.product([0,10,20],[True,False],[True,False],[True,False]):
        s=state(stage,team,wait,full)
        for guard in [(72,npc,0),(136,actor,0),(426,vt,0)]:
            bad=s|{guard:0}
            assert not any(matches(i,bad) for a in infos.values() for i in a)
            trials+=sum(map(len,infos.values()))
    ok(f'{trials} negative identity tests (different base, reference or voice).')
    cold=S[2]|{(249,0,0):0,(75,0,0):1}
    assert selected(61,cold)==mapping['ENV_001'][0]
    for fn,ref in [(286,player),(289,player),(289,0),(249,0),(590,0),(590,player),(300,0),(300,player)]:
        assert selected(61,cold|{(fn,0,ref):1}) is None
    night=cold|{(75,0,0):0,(18,0,0):22,(266,0,0):1}
    assert selected(61,night)==mapping['ENV_002'][0] and not selected(61,night|{(18,0,0):12})
    combat=cold|{(289,0,0):1,(323,0,0):1}
    assert selected(51,combat) and not selected(55,combat) and selected(55,cold) and not selected(51,cold)
    for t in (51,55,61):
        for i in infos[F(t)]:assert I(one(i,'ENAM'))&4
    ok('One-shot detection/ambient pilot. Snow, late clear sky, stealth, scene, dialogue, combat and interior suppression.')
    log.append('Scope: byte readback + offline predicate fixtures. No live script execution, AI, sound, face or save validation.')
    output='\n'.join(log)+'\n'
    (REPORTS/'tests.txt').write_text(output,encoding='utf-8')
    print(output)
    return mapping,db
if __name__=='__main__':verify()


