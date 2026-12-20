"""Run controller, native adapter, menu, guards, events and fragments together.
Only native Skyrim observations and progression of external quests are simulated."""
from story import vm,pex,NORMAL,key,times,unittest
N=0x805
HERO=0x14
C=0x74793
W=0x7404e
F=0x21382
M=0xc6472
K=0x19809
class Trip(vm.Engine):
    def __init__(self):
        super().__init__()
        self.running={C}
        self.actors={}
        self.factions=set()
        self.stages=set()
        self.facts.update(getrelationshiprank=3,isplayerteammate=False, getactualwaterlevel=-250.0)
        self.facts[N,'isplayerteammate']=True
        self.handlers['isrunning']=lambda who:who in self.running
        self.handlers['getalias']=lambda q,n:q*100+n if (q,n) in self.actors else None
        self.handlers['getactorreference']=lambda alias:self.actors[alias//100,alias%100]
        self.handlers['getstagedone']=lambda q,s:(q,s) in self.stages
        self.handlers['isinfaction']=lambda who,faction:(who,faction) in self.factions
        self.handlers['addtofaction']=lambda who,faction:self.factions.add((who,faction))
        self.handlers['removefromfaction']=lambda who,faction:self.factions.remove((who,faction))
        self.handlers['findallreferencesofformtype']=lambda _,center,kind,radius:[N] if kind==62 else []
        self.handlers['findclosestreferenceoftypefromref']=lambda _,base,center,radius:0x1000000+base if base==0xA2967 else None
        self.facts[0x10A2967,'getbaseobject']=0xA2967
        self.s.update(b6Level=3,clock=300)
        self.run('Restore')
        self.keywords.add(self.s['innTag'])
        self.keywords.discard(self.s['houseTag'])
        self.at(10.88)
    def at(self,t):
        self.facts['getcurrentgametime']=t
        self.s['clock']+=10
        self.run('R8Tick')
    def menu(self,on):
        if on:self.menus.add('Dialogue Menu')
        else:self.menus.discard('Dialogue Menu')
        self.facts['getdialoguetarget']=N if on else None
        self.facts[N,'getdialoguetarget']=HERO if on else None
        self.run('OnMenuOpen' if on else 'OnMenuClose','Dialogue Menu')
    def visible(self):
        return [n for n in NORMAL if self.globals.get(0x3300+n,0)]
    def say(self,*steps):
        for n in steps:
            assert n in self.visible(),(n,self.visible(),self.s['r8Node'],self.s['r8Authority'],self.run('R8Private'),self.run('R8Scene',n),self.run('R8Common'))
            rev=self.s['r8Epoch']
            self.run('Fragment_0',N,pex=pex(n))
            self.facts['getcurrentrealtime']+=float(times[key(n)]['DecodedSeconds'])
            self.run('Fragment_1',N,pex=pex(n))
            assert self.s['r8Epoch']>rev and self.s['r8Edges'][n],('commit',n)
    def plan(self):
        self.menu(True)
        self.say(8,9,11)
        self.menu(False)
        self.at(12.5)
        self.menu(True);self.say(22)
        assert 23 not in self.visible()
        self.menu(False);self.menu(True)
        self.say(23,24);self.menu(False)
        self.facts.update(isininterior=False,getworldspace=0x3C,getparentcell=0x9733,getpositionx=14061,getpositiony=-47273,getpositionz=-230)
        self.at(12.56)
        self.menu(True)
        self.say(33,34)
        self.menu(False)
        self.facts.update(getpositionx=16061)
        self.at(12.7)
        self.menu(True)
        self.say(42,43)
        assert 45 not in self.visible()
        self.menu(False)
        self.at(13.6)
        self.menu(True)
        self.say(45,47,53)
        self.menu(False)
class Travel(unittest.TestCase):
    def test_native_handoff(self):
        e=Trip()
        e.plan()
        self.assertEqual(e.globals[0x3800],1)
        self.assertEqual(e.factions,{(N,K)})
        e.actors[C,0]=N;e.stages.add((C,20))
        e.at(13.62)
        self.assertFalse(e.visible())
        self.assertEqual(e.s['r8Authority'],0)
        e.running.add(W)
        e.actors[W,0]=N;e.stages.add((C,30))
        e.facts[N,'isplayerteammate']=False
        e.at(14.5)
        self.assertEqual(e.s['r8Node'],28)
        self.assertTrue(e.run('S8Present'))
        e.stages.add((W,100))
        e.at(14.6)
        self.assertFalse(e.run('R8Spouse'))
        e.running.add(F)
        e.actors[F,0]=N
        e.factions.update({(N,M),(HERO,M)})
        e.at(14.7)
        self.assertTrue(e.run('R8Spouse'))
        self.assertFalse(e.run('Member'))
        e.menu(True)
        e.say(66,67,69,71)
        e.menu(False)
        e.run('Restore')
        e.at(15.5);e.menu(True)
        self.assertIn(74,e.visible())
        self.assertNotIn(72,e.visible())
        e.say(74)
        self.assertEqual(e.s['r8Node'],36)
    def test_native_conflict(self):
        e=Trip()
        e.menu(True)
        e.say(8,9)
        self.assertIn(11,e.visible())
        e.running.add(F)
        e.actors[F,0]=0x12345
        e.run('Fragment_0',N,pex=pex(11))
        self.assertFalse(e.s['r8Active'])
        self.assertFalse(e.s['r8Accepted'])
        self.assertFalse(e.visible())
    def test_restore_or_cancel(self):
        e=Trip();e.plan()
        e.menu(True);e.say(57,54,55)
        self.assertFalse(e.factions)
        self.assertEqual(e.globals[0x3800],0)
        self.assertTrue(e.run('R8Pair'))
        e.menu(False);e.run('Restore');e.at(16.25)
        self.assertIn(52,e.visible())
        self.assertNotIn(45,e.visible())
    def test_friend_exit(self):
        e=Trip()
        e.menu(True)
        e.say(8,9,12)
        self.assertNotIn(18,e.visible())
        e.menu(False);e.menu(True)
        e.say(18,17)
        self.assertFalse(e.visible())
        self.assertFalse(e.s['r8Accepted'])
        self.assertTrue(e.run('Together'))
if __name__=='__main__':unittest.main(verbosity=2)
