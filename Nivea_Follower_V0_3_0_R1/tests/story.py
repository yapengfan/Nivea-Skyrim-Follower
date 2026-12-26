"""Drive actual compiled INFO fragments. Scene and external marriage facts are separate fixtures."""
from pathlib import Path
import sys,unittest,os,json,io,copy
from functools import lru_cache
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'src'),str(root/'qa')]
from romance import *
import runtime as vm

spoken=set()
@lru_cache(None)
def pex(n):return vm.load(frag(n))
class Stage(vm.Engine):
    def __init__(self):
        self.status=1
        self.site=set()
        self.privacy=True
        self.retry=True
        self.missed=False
        self.settling=False
        super().__init__()
        self.s.update(b6Level=3,clock=200)
        self.run('BondSync')
        self.facts.update(getcurrentgametime=20.85)
    def run(self,fn,*args,**kw):
        if fn in ('N8Init','N8Sync'):return None
        if fn=='N8Status':return self.status
        if fn=='N8Settling':return self.settling
        if fn in ('N8Ring','N8Home'):return self.status==3
        if fn=='N8MissKnown':return self.missed
        if fn=='N8CanRetry':return self.retry
        if fn=='R8Private':return self.privacy
        if fn=='R8Scene':return args[0] in self.site
        return super().run(fn,*args,**kw)
    def available(self,*scene):
        self.site=set(scene)
        self.run('R8Sync')
        self.run('R8Publish')
        return {n for n in NORMAL if self.globals.get(gid(n)&0xffffff,0)}
    def start(self,n):
        self.s['clock']+=180
        if n in IDLE:
            self.menus.clear()
            self.facts.pop('getdialoguetarget',None)
        else:
            self.menus.add('Dialogue Menu')
            self.facts['getdialoguetarget']=0x805
        choices=self.available(n,PARENTS.get(n,0))
        assert n in choices,(n,self.s['r8Node'],self.s['r8Side'],self.s['r8Authority'],choices)
        self.run('Fragment_0',0x805,pex=pex(n))
        assert self.s['line']==2000+n,(n,self.s['line'])
    def end(self,n,skipped=False):
        self.facts['getcurrentrealtime']+=0.01 if skipped else float(times[key(n)]['DecodedSeconds'])
        self.run('Fragment_1',0x805,pex=pex(n))
    def play(self,*steps):
        for n in steps:
            if n in (58,59,60,61):
                self.status={58:2,59:3,60:4,61:4}[n]
                self.missed=n==60
                self.run('R8Sync')
                assert self.s['r8Edges'][n],n
                continue
            before=self.s['r8Epoch']
            if n in PARENTS:self.s['clock']-=180
            self.start(n)
            self.end(n)
            assert self.s['r8Epoch']>before and self.s['r8Edges'][n] and self.s['r8Heard'][ORD[key(n)]],n
            assert self.s['line']==-1
            if n<=74:assert self.s['r8Node']==NODES[E[n]['To']],n
            spoken.add(n)
        return self
    def old(self,num,now=False):
        self.run('D2Stamp',211,8)
        self.run('D2Stamp',num,8)
        if now:self.s['r8Recent']=num
        return self
def pair():return Stage().play(8,9,11)
def dated(place=24,response=34):return pair().play(22,23,place,{24:33,25:36,26:39}[place],response,42,43)
def booked():return dated().play(45,47,53,58)
def married():return booked().play(59,66,67,69,70)
class Story(unittest.TestCase):
    def test_complete_story(self):
        for i in range(3):
            for n in (34,35,37,38,40,41):
                a=Stage()
                if i==0:a.old(212).play(1,4,7)
                if i==1:a.old(213).play(2,6,7)
                if i==2:a.play(8,9)
                a.play(10,19,20,23,24+(n-34)//3,33+(n-34)//3*3,n,42,44,46,50,53,58,59,66,68,69,71)
                self.assertEqual(a.available(72,73,74),{72+i})
                a.play(72+i)
                self.assertEqual((a.s['r8Date'],a.s['r8Promise'],a.s['r8Origin']),(n,2,1+i))
                self.assertTrue(a.run('R8Spouse'))
    def test_d2_readonly(self):
        e=Stage()
        e.s['b6Level']=2
        self.assertFalse(e.available(8))
        e.s['b6Level']=3
        e.s['opened']=1211
        self.assertFalse(e.available(8))
        e.s['opened']=0
        e.old(213,True)
        self.assertEqual(e.available(1,2,3,5,8),{5})
        e.run('OnMenuClose','Dialogue Menu')
        self.assertEqual(e.available(1,2,3,5,8),{2})
        e.run('D2Stamp',213,21)
        self.assertFalse(e.available(1,2,3,5,8))
        e.run('D2Stamp',212,19)
        self.assertEqual(e.available(1,2,3,5,8),{8})
        d=copy.deepcopy(e.s['d2PageTwo'])
        e.play(8,9,12,18,15)
        self.assertEqual(e.s['d2PageTwo'],d)
        self.assertTrue(e.run('R8Pair'))
    def test_friends(self):
        for n in (13,14,16,17):
            e=Stage().old(212,True).play(3,7)
            if n>=16:e.play(12,18)
            e.play(n)
            e.run('Restore')
            self.assertFalse(e.run('R8Pair'))
            self.assertTrue(e.s['r8Friends'])
            self.assertFalse(e.available(*NORMAL))
            self.assertEqual(e.s['b6Level'],3)
            self.assertTrue(e.run('Member'))
    def test_interrupt(self):
        e=Stage().old(213,True).play(5,7)
        e.start(10);e.end(10,True)
        self.assertFalse(e.s['r8Accepted'])
        e.start(11)
        e.run('OnMenuClose','Dialogue Menu');e.end(11)
        self.assertFalse(e.s['r8Accepted'])
        e.run('Restore')
        self.assertEqual(e.s['r8Node'],4)
        e.start(11);e.status=5;e.end(11)
        self.assertFalse(e.s['r8Accepted'])
        e.status=1;e.play(11)
        e.end(11)
        self.assertEqual(e.s['r8Node'],6)
    def test_swap(self):
        e=pair().play(19,21,23,24,27,25,28,26,29,24,33,30,25,36,31,26,39,32)
        self.assertEqual(e.s['r8Plan'],0)
        self.assertFalse(e.available(34,35,37,38,40,41))
        self.assertEqual(e.s['r8PlanVersion'],12)
    def test_pause_and_retry(self):
        for decision in (48,49,51):
            e=dated().play(46 if decision==51 else 45,decision)
            self.assertEqual(e.available(45,46,52),{52})
            e.play(52,54,56,53,57,54,55)
            self.assertFalse(e.run('R8Planning'))
        for failed in (60,61):
            e=booked().play(75)
            self.assertFalse(e.available(75))
            e.play(failed)
            self.assertEqual(e.available(62,63),{failed+2})
            e.play(failed+2);e.retry=False
            self.assertFalse(e.available(64,65))
            e.retry=True
            if failed==60:e.play(64,58,75)
            else:e.status=1;e.play(65)
    def test_choice_and_restore(self):
        e=pair().play(76)
        e.run('Restore')
        self.assertEqual(e.available(76,77,78),{77,78})
        e.play(77,80,79,81)
        self.assertEqual(e.s['r8Nick'],1)
        self.assertFalse(e.available(76,77,78,79,81))
        self.assertEqual(e.s['r8Node'],6)
        self.assertFalse(e.available(94,95))
        e.run('D2Stamp',193,20);e.run('D2Stamp',174,20)
        e.play(94,95)
    def test_other_spouse(self):
        e=Stage()
        for status in (0,5,4):
            e.status=status
            self.assertFalse(e.available(*NORMAL))
        e.status=3;e.settling=True
        self.assertFalse(e.available(*NORMAL))
        e.settling=False
        self.assertTrue(e.s['r8Legacy'])
        self.assertFalse(e.available(66,67,68,69,70,71,72,73,74,109,110))
        e.play(112)
        e.status=1
        self.assertFalse(e.available(*NORMAL))
    def test_parent_gate(self):
        e=pair().play(82)
        self.assertFalse(e.available(83,84))
        self.assertFalse(e.s['r8Side'])
        e=pair().play(85)
        e.s['clock']+=91
        self.assertFalse(e.available(86,87))
        self.assertEqual(e.available(85,86,87),{86,87})
        self.assertFalse(e.s['r8Side'])
    def test_all_side_recovery(self):
        for n in sorted(set(PARENTS.values())):
            e=married().play(n)
            e.run('Restore')
            self.assertFalse(e.available(n+1,n+2))
            self.assertEqual(e.available(n,n+1,n+2),{n+1,n+2})
            e.play(n+1)
            self.assertFalse(e.available(n,n+1,n+2))
    def test_late_d2_end(self):
        import check_d2
        for late in (True,False):
            e=Stage()
            e.s.update(opened=1211,until=500,context=100)
            e.run('D2Stamp',211,10)
            e.menus.add('Dialogue Menu')
            e.facts['getdialoguetarget']=0x805
            e.run('OnMenuOpen','Dialogue Menu')
            script=check_d2.f(213)
            e.run('Fragment_0',0x805,pex=script)
            e.facts['getcurrentrealtime']+=float(check_d2.times[check_d2.D[213]['LineID']]['DecodedSeconds'])
            if late:check_d2.close(e)
            e.run('Fragment_1',0x805,pex=script)
            self.assertTrue(e.run('D2Heard',213))
            self.assertEqual(e.run('R8Entry'),0 if late else 5)
            if not late:check_d2.close(e)
            self.assertFalse(e.available(1,2,3,5,8))
    def test_event_arbitration(self):
        e=pair()
        e.s['clock']+=200
        e.menus.clear();e.facts.pop('getdialoguetarget',None)
        e.s['request']=1012
        self.assertFalse(e.available(82,85))
        e.s['request']=0;e.privacy=False
        self.assertFalse(e.available(82,85))
        e.privacy=True
        self.assertEqual(len(e.available(82,85)),1)
        e.play(82)
        self.assertFalse(e.available(85))
    def test_booking_disappeared(self):
        e=booked()
        for status in (1,0,1,5,1):
            e.status=status
            e.s['clock']+=90
            e.available(52)
            self.assertEqual(e.s['r8Node'],28)
        e.s['clock']+=60
        self.assertEqual(e.available(52),{52})
        self.assertFalse(e.s['r8Edges'][60] or e.s['r8Edges'][61])
    def test_sides(self):
        for idx in (0,1):
            e=married()
            for n in sorted(set(PARENTS.values())):e.play(n,n+1+idx)
            if idx==0:e.play(111,113)
            e.play(108,110,112)
            self.assertFalse(e.available(109))
        booked().play(59,66,67,69,71,109)
        for i,n in enumerate((34,37,41)):
            e=dated(24+i,n);e.s['clock']+=200
            e.menus.clear();e.facts.pop('getdialoguetarget',None)
            self.assertEqual(e.available(91,92,93),{91+i})
            e.play(91+i)
if __name__=='__main__':
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Story))
    assert r.wasSuccessful()
    assert set(NORMAL)==spoken,sorted(set(NORMAL)-spoken)
    print('PEX all',len(spoken),'dialogue edges and 4 authority transitions / 18 endings')
    (QA/'story.json').write_text(json.dumps(dict(tests=r.testsRun,spoken=sorted(spoken),sha256=sha((DATA/CTRL).read_bytes()),scope='Controlled R8Scene, R8Private and N8 facts. Production PEX and fragments.'),indent=2)+'\n')
