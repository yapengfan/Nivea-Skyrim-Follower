"""Replay real INFO begin/end PEX. The routing suite substitutes only the two scene sensors.
The isolated lab and the actual sensor tests are reported separately."""
from pathlib import Path
import sys, json, unittest
from unittest.mock import patch
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'qa')]

from d2 import *
import runtime as vm
from lab2 import LAB
from runtime import Engine
from assemble2 import combat_length
from functools import lru_cache
@lru_cache(None)
def f(n):return vm.load(frag(n))
def play(e,n,skip=False):
    p=f(n)
    e.run('Fragment_0',0x805,pex=p)
    seconds=float(times[D[n]['LineID']]['DecodedSeconds']) if n<=220 else combat_length(n)
    e.facts['getcurrentrealtime']+=0.05 if skip else seconds
    e.run('Fragment_1',0x805,pex=p)
def ready(e,n):
    e.run('D2Offer',n)
    if n in TALK:
        require(e.run('D2TalkOK'),('talk',n))
        e.run('Manual')
        require(e.globals[0xc02]==tag(n),('menu',n))
        e.facts['getdialoguetarget']=0x805
        e.menus.add('Dialogue Menu')
        e.run('OnMenuOpen','Dialogue Menu')
    else:
        e.run('Refresh')
        require(e.globals[0xc03]==tag(n),('idle',n,e.s['request']))
def close(e):
    e.menus.discard('Dialogue Menu')
    e.facts.pop('getdialoguetarget',None)
    e.run('OnMenuClose','Dialogue Menu')
class Routing(Engine):
    def run(self,fn,*a,**kw):
        if fn in ('S7Valid','Q7Valid'):return self.valid
        return super().run(fn,*a,**kw)
    def __init__(self,stage=3):
        self.valid=True
        super().__init__()
        self.s['b6Level']=stage
        self.run('BondSync')
        self.facts['getcurrentgametime']=20.5
class D2Checks(unittest.TestCase):
    def test_every_slot(self):
        for n in D:
            e=Routing()
            self.assertEqual(e.run('D2Bond',n),STAGE[n])
            self.assertEqual(e.run('D2Parent',n),REPLY.get(n,0))
            self.assertEqual(e.run('D2Follow',n),FOLLOW.get(n,0))
            self.assertEqual(e.run('D2Opening',n),n in OPEN)
            self.assertEqual(e.run('D2Rare',n),n in RARE)
            self.assertEqual(e.run('D2Manual',n),n in TALK)
            for stage in range(1,4):
                e.s['b6Level']=stage
                yes=stage>=STAGE[n] and n not in REPLY and n not in FOLLOW and n not in CROSS
                self.assertEqual(e.run('D2Eligible',n),yes,(n,stage))
    def test_actual_turns(self):
        spoken=set()
        for n in [x for x in D if x not in REPLY and x not in FOLLOW]:
            for answer in OPEN.get(n,[0]):
                e=Routing()
                if n in CROSS:e.run('Stamp',CROSS[n],10)
                ready(e,n); play(e,n)
                self.assertTrue(e.run('D2Heard',n),n)
                self.assertFalse(e.run('D2Eligible',n),n)
                spoken.add(n)
                if not answer:continue
                self.assertEqual(e.globals[0xc04],tag(n))
                if n not in TALK:
                    e.facts['getdialoguetarget']=0x805
                    e.menus.add('Dialogue Menu');e.run('OnMenuOpen','Dialogue Menu')
                play(e,answer)
                self.assertEqual(e.globals[0xc04],0)
                self.assertTrue(e.run('D2Heard',answer),answer)
                other=next(x for x in OPEN[n] if x!=answer)
                play(e,other)
                self.assertFalse(e.run('D2Heard',other),other)
                self.assertFalse(e.run('D2Eligible',other),other)
                spoken.add(answer)
                close(e)
                if answer==97:self.assertEqual(e.s['nextBark']-e.s['clock'],300)
                e.facts['getcurrentgametime']+=1
                e.s['clock']+=360
                e.run('OnPlayerLoadGame',pex=vm.A)
                self.assertTrue(e.run('D2Heard',answer))
                for m,required in FOLLOW.items():
                    if required not in OPEN[n]:continue
                    self.assertEqual(e.run('D2Eligible',m),required==answer,m)
                    if required==answer:
                        ready(e,m);play(e,m)
                        self.assertTrue(e.run('D2Heard',m),m)
                        self.assertFalse(e.run('D2Eligible',m),m)
                        spoken.add(m)
        self.assertEqual(set(D),spoken)
    def test_cross_volume(self):
        for n,dependency in CROSS.items():
            e=Routing()
            e.run('Stamp',dependency-1,10)
            self.assertFalse(e.run('D2Eligible',n))
            e.run('Stamp',dependency,10)
            self.assertTrue(e.run('D2Eligible',n))
            if n>=217:
                e.run('Stamp',42 if dependency==40 else 40,10)
                self.assertFalse(e.run('D2Eligible',n))
    def test_interrupt_and_late_answer(self):
        for n,pair in OPEN.items():
            e=Routing()
            ready(e,n);play(e,n,True)
            self.assertFalse(e.run('D2Heard',n))
            self.assertFalse(e.globals[0xc04])
            e=Routing();ready(e,n);play(e,n);play(e,pair[0],True)
            self.assertFalse(e.run('D2Heard',pair[0]))
            self.assertFalse(e.globals[0xc04])
            e=Routing();ready(e,n);play(e,n)
            e.s['clock']+=90;e.run('Refresh')
            self.assertEqual(e.s['opened'],0)
            play(e,pair[0]);self.assertFalse(e.run('D2Heard',pair[0]))
    def test_reload(self):
        e=Routing();ready(e,3);play(e,3)
        e.run('OnPlayerLoadGame',pex=vm.A)
        self.assertEqual(e.globals[0xc04],0)
        self.assertTrue(e.run('D2Heard',3))
        for n in D:e.run('D2Stamp',n,n+9)
        e.run('Restore')
        self.assertTrue(all(e.run('D2Heard',n)==n+9 for n in D))
        self.assertTrue(all(not e.run('Heard',n) for n in first.D))
    def test_priority_and_cooldown(self):
        e=Routing()
        e.run('Offer',145);e.run('D2Offer',35);e.run('D2Offer',2);e.run('D2Offer',36)
        self.assertEqual(e.s['request'],1002)
        e.run('Refresh');play(e,2);self.assertTrue(e.run('D2Heard',2))
        self.assertTrue(90<=e.s['nextBark']-e.s['clock']<=150)
        e.run('Offer',145);e.run('Refresh');self.assertFalse(e.globals[0xc03])
        e.run('D2Offer',3);e.run('Refresh');self.assertFalse(e.globals[0xc03])
        e=Routing();e.run('D2Offer',68);e.valid=False;e.run('Refresh')
        self.assertFalse(e.globals[0xc03])
        for key in ('isincombat','issneaking','isalerted','isinmenumode','getcurrentscene','isdead'):
            e=Routing();e.facts[key]=True;e.run('D2Offer',2);e.run('Refresh')
            self.assertFalse(e.globals.get(0xc03),key)
    def test_repeat(self):
        for n in RARE:
            e=Routing();ready(e,n);play(e,n)
            e.facts['getcurrentgametime']+=2;e.s['lastAuto']=1
            self.assertFalse(e.run('D2Eligible',n))
            e.facts['getcurrentgametime']+=1
            self.assertTrue(e.run('D2Eligible',n))
            e.s['lastAuto']=tag(n)
            self.assertFalse(e.run('D2Eligible',n))
    def test_combat_proof(self):
        for hp,skip,expected in [(1,False,False),(.2,True,False),(.2,False,True)]:
            e=Routing();e.facts.update(isincombat=True,getactorvaluepercentage=hp)
            with patch.object(e,'run',wraps=e.run) as calls:
                play(e,221,skip)
                self.assertEqual(any(a.args[0]=='S7Worry' for a in calls.call_args_list),expected)
    def test_ward(self):
        e=Routing()
        e.s['d2Listening']=True
        with patch.object(e,'run',wraps=e.run) as calls:
            for status in [0,1,2]:e.run('OnWardHit',91,121,status,pex=vm.A)
            self.assertEqual(sum(a.args[0]=='Q7Ward' for a in calls.call_args_list),1)
    def test_migration(self):
        with ZipFile(BASE) as z:
            old=PexReader(z.read(CTRL))
        e=Routing()
        oldfields={k for k,*_ in old.vars}
        e.s['b6Level']=2;e.s['b6Travel']=11200;e.s['b6Points']=199
        e.run('Stamp',40,5)
        e.s['d2PageOne']=None;e.s['d2PageTwo']=None
        e.run('OnPlayerLoadGame',pex=vm.A)
        self.assertEqual((e.s['b6Level'],e.s['b6Travel'],e.s['b6Points'],e.run('Heard',40)),(2,11200,199,5))
        self.assertEqual([e.s[k] for k in ['tuneFriendTime','tuneTrustTime']],[10800,54000])
        self.assertTrue(oldfields<=set(e.s))
    def test_lab_isolated(self):
        with ZipFile(DIST/LAB) as z:lab=PexReader(z.read(CTRL))
        self.assertNotIn(('','D2LabTick'),vm.C.funcs)
        with patch.object(vm,'C',lab):
            for n in D:
                e=Engine();e.globals.update({0x800:3,0x801:tag(n)})
                e.run('D2LabTick')
                self.assertEqual(e.globals[0x801],0)
                gate=0xc04 if n in REPLY else 0xc02 if n in TALK else 0xc03
                self.assertEqual(e.globals[gate],tag(REPLY.get(n,n)),n)
                play(e,n);self.assertTrue(e.run('D2Heard',n),n)
if __name__=='__main__':unittest.main(verbosity=2)
