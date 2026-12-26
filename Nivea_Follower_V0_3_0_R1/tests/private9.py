"""Drive release INFO fragments through actual controllers and simulated engine observations."""
from journey import Trip,vm,N as NIV,HERO,F,M,C,W
from sites9 import Place
from talks9 import *
import runtime as vm
from functools import lru_cache
import copy,unittest
from unittest.mock import patch
@lru_cache(None)
def script(n):return vm.load(frag(n))
times=timings()
class Play(Trip):
    move,tick,place,hour,stall=Place.move,Place.tick,Place.place,Place.hour,Place.stall
    def __init__(self,t=0):
        super().__init__()
        self.people={62:[NIV]}
        self.closest={}
        self.handlers['findallreferencesofformtype']=lambda _,center,kind,radius:self.people.get(kind,[])
        self.handlers['findclosestreferenceoftypefromref']=lambda _,base,center,radius:self.closest.get(base)
        self.s['b6Level']=2 if t<=9 else 3
        if t:self.stage(t)
    def wed(self,who=NIV):
        self.running.add(F);self.actors[F,0]=who
        self.factions.update({(who,M),(HERO,M)})
        self.run('R8Sync')
    def stage(self,t):
        if t>=11:self.wed()
        if t==9:self.hour(13)
        if t==12:
            self.move();self.place(0x35F47,0x123456);self.tick(2)
        elif t!=11:
            Place.stage(self,t)
        else:
            self.menu(True)
            for n in (17,18,20):self.play(n)
            self.menu(False)
            self.at(11.5)
        if t==12:self.run('R8Sync')
        self.run('T9Tick')
        self.menu(True)
    def gate(self,t):return int(self.globals.get(0x4100+t,0))
    def start(self,n):
        self.run('Fragment_0',NIV,pex=script(n))
        if n in V:
            assert self.s['t9Playing']==n and self.s['line']==3000+n,(n,self.s['t9Playing'],self.s['t9Focus'],self.gate(OWNER[n]),self.s['t9Cursor'],self.run('T9Priority'),self.run('T9Can',OWNER[n]))
    def end(self,n):
        self.facts['getcurrentrealtime']+=float(times[n]['DecodedSeconds'])
        self.run('Fragment_1',NIV,pex=script(n))
        assert self.s['t9Played'][n],('no commit',n,self.s['t9Cursor'],self.run('T9Priority'),self.run('T9Can',OWNER[n]))
    def play(self,n):
        self.start(n)
        if n in V:self.end(n)
    def reopen(self,t,code,restore=True):
        self.menu(False)
        if restore:
            self.run('Restore')
            self.run('R8Tick')
            if t==8:Place.stage(self,t)
        self.menu(True)
        assert self.gate(t)==code,(t,self.gate(t),code,self.s['t9Cursor'],self.run('T9Bond',t),self.run('T9Priority'),self.run('T9Common'),self.run('T9Site',t))
def paths(n):
    if not links(n):yield [n]
    else:
        for m in links(n):
            for tail in paths(m):yield [n]+tail
sequences=[(t,seq) for t,n in ROOTS.items() for seq in paths(n)]

def run_routes(restore):
    checks=[];covered=set();heard=set();prompts=set();codes=set()
    for t,seq in sequences:
        e=Play(t);s=e.s
        assert e.gate(t)==1
        snapshot=tuple(s[k] for k in ('r8Node','r8Accepted','r8Wedding','b6Points','b6Travel','b6Level','r8Friends'))
        route=set();previous=set(i for i,v in enumerate(s['t9Taken']) if v)
        for n in seq:
            if n in inbound:
                r=inbound[n];route.add(r);prompts.add(n)
                assert not s['t9Taken'][r]
            if n in V and restore:
                e.start(n)
                assert s['t9Cursor'][t]==n and not s['t9Played'][n]
                # Skip halfway. The selected answer must not become available again.
                e.facts['getcurrentrealtime']+=0.55
                e.run('Fragment_1',NIV,pex=script(n))
                assert not s['t9Played'][n] and not s['t9Done'][t]
                if n in inbound:
                    assert s['t9Taken'][r]
                    for sibling in choices[next(a for a,b in choices.items() if n in b)]:
                        if sibling!=n:
                            assert not e.run('T9Expected',t,sibling)
                e.reopen(t,1 if n==ROOTS[t] else 100+n)
                if n!=ROOTS[t]:codes.add(100+n)
            e.play(n)
            if n in V:
                heard.add(n)
                if AUTO.get(n):route.add(AUTO[n])
                if n in ends:route.add(ends[n])
                if n in choices:
                    assert s['t9Cursor'][t]==-n and not s['t9Done'][t]
                    if restore:
                        e.reopen(t,200+n)
                        codes.add(200+n)
                if n in successor:assert s['t9Cursor'][t]==successor[n]
            assert {i for i,v in enumerate(s['t9Taken']) if v}==previous|route
        assert s['t9Done'][t]==e.run('Today') and not s['t9Cursor'][t]
        assert set(n for n in V if OWNER[n]==t and s['t9Played'][n])==set(seq)&set(V)
        covered.update(route)
        e.reopen(t,0,restore=restore)
        assert snapshot==tuple(s[k] for k in ('r8Node','r8Accepted','r8Wedding','b6Points','b6Travel','b6Level','r8Friends'))
        if t==12:
            assert (s['t9Time'],s['t9Wish'],s['t9Map'])==({46:1,52:2,53:3}[seq[1]],{47:1,48:2}.get(seq[2],0),{56:1,54:2,55:3}[seq[-1] if seq[-1]==56 else seq[-2]])
        checks.append(dict(topic=t,parts=seq,routes=sorted(route),day=s['t9Done'][t],memory=[s['t9Time'],s['t9Wish'],s['t9Map']]))
    assert len(checks)==28 and covered==set(E) and heard==set(V) and prompts==set(inbound)
    if restore:assert len(codes)==62
    return dict(paths=checks,voices=len(heard),routes=len(covered),choices=len(prompts),resume=sorted(codes))

class Private(unittest.TestCase):
    def test_every_path_and_interruption(self):
        clean=run_routes(False);reopened=run_routes(True)
        self.assertEqual(clean['paths'],reopened['paths'])
        (QA/'reachability.json').write_text(json.dumps(dict(controller=sha((DATA/CTRL).read_bytes()),straight=clean,interrupted=reopened,game=False),indent=2)+'\n')
    def test_friendship_only_and_deferred(self):
        e=Play(6)
        for lvl in (0,1,2,3):
            e.s.update(b6Level=lvl,r8Friends=True,r8Node=8)
            self.assertEqual([e.run('T9Bond',t) for t in T],[lvl>=2]*9+[False]*3)
        for node in (0,7,8):
            e.s.update(r8Node=node,r8Friends=node==8,r8Accepted=False)
            self.assertFalse(e.run('T9Bond',10))
        e.s.update(r8Node=24,r8Friends=False,r8Accepted=True)
        self.assertTrue(e.run('T9Bond',10))
        self.assertFalse(e.run('T9Bond',12))
        e.wed(0xBAD)
        self.assertFalse(any(e.run('T9Bond',t) for t in (10,11,12)))
        self.assertTrue(e.run('T9Bond',6))
    def test_cross_day_unfinished_and_pre_marriage(self):
        e=Play(5)
        e.play(17);e.play(19);e.start(20);e.menu(False)
        e.at(11.89);e.wed()
        self.assertFalse(e.run('T9Bond',11))
        self.assertFalse(e.s['t9Played'][20])
        e.menu(True);self.assertEqual(e.gate(5),120)
        e.play(20)
        self.assertFalse(e.run('T9Bond',11))
        e.menu(False);e.at(12.1);e.menu(True);self.assertEqual(e.gate(11),1)
        e=Play(5)
        for n in (17,18,20):e.play(n)
        e.menu(False);e.at(18.5)
        self.assertFalse(e.run('T9Bond',11))
        e.wed();e.menu(True)
        self.assertEqual(e.gate(11),1)
    def test_other_spouse_after_map(self):
        e=Play(12);e.play(45);e.play(52)
        e.menu(False);e.wed(0xAAAA);e.menu(True)
        self.assertFalse(e.gate(12))
        self.assertFalse(e.run('T9Bond',12))
        self.assertEqual(e.s['t9Cursor'][12],-52)
        self.assertEqual(e.s['t9Map'],0)
    def test_action_requires_click(self):
        e=Play(12)
        for n in (45,46,47,49,50,51):e.play(n)
        self.assertFalse(e.s['t9Done'][12])
        e.reopen(12,251)
        self.assertFalse(e.s['t9Map'])
        e.run('Fragment_0',NIV,pex=script(57))
        self.assertFalse(e.s['t9Done'][12])
        e.run('Fragment_0',HERO,pex=script(56))
        self.assertFalse(e.s['t9Done'][12])
        e.play(56)
        snapshot=copy.deepcopy(e.s['t9Taken'])
        e.at(17.4);e.play(56)
        self.assertEqual(e.s['t9Taken'],snapshot)
    def test_real_menu_and_automatic_handoff(self):
        e=Play(5)
        for n,m in [(17,19),(19,20)]:
            if n==17:e.start(n)
            e.facts['getcurrentrealtime']+=float(times[n]['DecodedSeconds'])
            e.start(m)
            e.run('Fragment_1',NIV,pex=script(n))
            self.assertEqual(e.s['t9Playing'],m)
        e.end(20)
        self.assertEqual(e.s['t9Done'][5],11)
        self.assertGreaterEqual(e.s['nextBark']-e.s['clock'],90)
    def test_separate_topics_and_dismissal(self):
        e=Play(5);e.play(17)
        e.reopen(5,217)
        e.play(5);e.menu(False)
        e.facts[NIV,'isplayerteammate']=False
        e.run('OnUpdate');e.menu(True)
        self.assertEqual((e.gate(2),e.gate(5)),(0,0))
        e.menu(False);e.facts[NIV,'isplayerteammate']=True
        e.run('OnUpdate');e.menu(True)
        self.assertEqual((e.gate(2),e.gate(5)),(205,217))
    def test_no_hijack_at_old_prompt(self):
        e=Play(5)
        e.s.update(d6ManualAt=e.facts['getcurrentrealtime'],r8SideUntil=e.s['clock']+30,r8SideCell=100)
        for field,n in [('opened',13),('r8Active',16),('r8Side',76),('r8Node',4),('r8Node',28),('r8Node',33),('d6Manual',2)]:
            old=e.s[field];e.s[field]=n
            e.run('T9Publish');self.assertFalse(e.gate(5))
            self.assertEqual(e.s[field],n)
            e.s[field]=old
        e.globals[e.s['reply']]=13;e.run('T9Publish')
        self.assertFalse(e.gate(5));self.assertEqual(e.globals[e.s['reply']],13)
    def test_greeting_and_expired_answer(self):
        e=Play(5)
        e.s.update(d6Manual=1,d6ManualAt=e.facts['getcurrentrealtime'])
        e.run('T9Publish');self.assertEqual(e.gate(5),1)
        e.s.update(d6Manual=2,r8Side=76,r8SideUntil=e.s['clock']-1)
        e.run('T9Publish');self.assertEqual(e.gate(5),0)
        e.facts['getcurrentrealtime']+=26
        e.run('T9Publish');self.assertEqual(e.gate(5),1)
        e.s['r8Live'][0]=36;e.s['r8Count']=1
        e.run('T9Publish');self.assertEqual(e.gate(5),0)
    def test_closing_and_bad_targets(self):
        e=Play(5)
        e.run('Fragment_0',HERO,pex=script(17))
        self.assertFalse(e.s['t9Cursor'][5])
        e.start(17);e.facts['isincombat']=True
        e.run('OnUpdate')
        e.facts['isincombat']=False
        e.facts['getcurrentrealtime']+=float(times[17]['DecodedSeconds'])
        e.run('Fragment_1',NIV,pex=script(17))
        self.assertFalse(e.s['t9Played'][17]);self.assertFalse(e.s['t9Done'][5])
        e.reopen(5,1)
    def test_upgrade_and_lab_isolation(self):
        e=Play(5);e.menu(False)
        self.assertNotIn(('', 'T9LabTick'),vm.C.funcs)
        e.globals[0x800]=12;e.run('T9Tick')
        self.assertFalse(e.gate(12))
        self.assertEqual((e.s['tuneFriendTime'],e.s['tuneTrustTime']),(10800,54000))
        for k in ('t9Played','t9Done','t9Cursor','t9Taken','t9Gates'):e.s[k]=None
        e.s.update(t9Version=0,b6Travel=12345,b6Points=26,r8Friends=True,r8Node=8)
        e.run('Restore')
        self.assertEqual(e.s['b6Travel'],12345);self.assertEqual(e.s['b6Points'],26)
        self.assertTrue(e.s['r8Friends']);self.assertEqual(e.s['r8Node'],8)
        self.assertEqual(e.s['t9Played'],[0]*56)
        with patch.object(vm,'C',PexReader((ROOT/'build/OldLab'/CTRL).read_bytes())):
            e=Play()
            for t in T:
                e.globals[0x800]=t;e.run('T9Tick')
                self.assertEqual(e.gate(t),1)
                self.assertEqual(e.globals[0x800],0)
            self.assertFalse(e.run('R8Spouse'))
            e.menu(True)
            for n in (45,52,55,57):e.play(n)
            self.assertTrue(e.s['t9Done'][12]);e.menu(False)
            e.globals[0x800]=12;e.run('T9Tick')
            self.assertFalse(e.s['t9Done'][12])
            self.assertFalse(any(e.s['t9Taken']))
            e.s['clock']+=241;e.run('T9Tick')
            self.assertFalse(e.gate(12))
if __name__=='__main__':unittest.main(verbosity=2)
