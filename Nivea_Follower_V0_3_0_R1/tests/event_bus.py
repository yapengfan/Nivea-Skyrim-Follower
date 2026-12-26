"""Full player alias/menu/controller replays, with only engine calls and prior history supplied."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'qa'))
from check_d2 import Engine, vm, play, tag, CROSS, unittest

def party():
    e=Engine()
    e.facts.update(getalias='alias',getcurrentgametime=20.5,isrunning=False)
    e.s['b6Level']=3
    e.run('BondSync')
    return e
def tick(e,count=1):
    for _ in range(count):
        e.facts['getcurrentrealtime']+=2.0
        e.run('OnUpdate')
def home(e):
    e.keywords={0xfc1a3}
    e.facts.update(getparentcell=700,getfactionowner=0xdb1,getsitstate=3,getcurrentgametime=20.85,findallreferencesofformtype=[0x14,0x805])
def menu(e,k,state):
    if state:e.menus.add(k)
    else:e.menus.discard(k)
    e.run('OnMenuOpen' if state else 'OnMenuClose',k)
def manual(e,n):
    assert e.globals[0xc02]==tag(n)
    e.facts['getdialoguetarget']=0x805
    menu(e,'Dialogue Menu',True)
    play(e,n)
    assert e.run('D2Heard',n)
class Events(unittest.TestCase):
    def test_dragonstone(self):
        e=party();e.facts['getparentcell']=0x371dd;tick(e)
        self.assertTrue(e.s['d2Listening'])
        e.run('OnItemAdded',0xdf202,1,None,1221,pex=vm.A);tick(e)
        self.assertEqual(e.globals[0xc03],1001)
        play(e,1);self.assertTrue(e.run('D2Heard',1))
        e.facts['getdistance']=1000;tick(e)
        self.assertFalse(e.s['d2Listening'])
    def test_leave_after_wait(self):
        e=party();tick(e)
        e.facts['getactorvalue']=1;tick(e)
        self.assertFalse(e.s['d2Listening'])
        self.assertFalse(e.s['s7LeaveDay'])
        e.facts['isplayerteammate']=False;tick(e)
        self.assertEqual(e.s['s7LeaveDay'],21)
        e.facts.update(getactorvalue=0,getcurrentgametime=22.5,isplayerteammate=True,findallreferencesofformtype=[0x14,0x805])
        e.s['b6Travel']=90000
        tick(e,9)
        manual(e,201)
    def test_meal_transfer(self):
        e=party();tick(e)
        menu(e,'ContainerMenu',True)
        e.run('OnItemRemoved',255,1,None,0x805,pex=vm.A)
        menu(e,'ContainerMenu',False);tick(e)
        self.assertEqual(e.globals[0xc03],1192)
        play(e,192)
        self.assertTrue(e.run('D2Heard',192))
    def test_combat_observer(self):
        for skip in [True,False]:
            e=party();home(e);tick(e)
            e.facts.update(isincombat=True,getactorvaluepercentage=0.20)
            tick(e,2);play(e,221,skip)
            e.facts.update(isincombat=False,getactorvaluepercentage=1.0);tick(e,2)
            self.assertEqual(e.globals[0xc03]==1206,not skip)
            if not skip:
                play(e,206);self.assertEqual(e.globals[0xc04],1206)
    def test_choice_after_sleep(self):
        e=party();home(e);tick(e)
        e.run('OnSleepStart',20.85,21.3)
        e.facts['getcurrentgametime']=21.3
        e.run('OnSleepStop',False);tick(e,2)
        manual(e,214)
        self.assertFalse(e.globals[0xc03])
        self.assertEqual(e.globals[0xc04],1214)
        play(e,215);self.assertTrue(e.run('D2Heard',215))
        self.assertFalse(e.run('D2Eligible',216))
    def test_cross_quiet(self):
        for n in (217,218):
            e=party();home(e)
            for k in [38,CROSS[n]-1,CROSS[n]]:e.run('Stamp',k,12)
            e.run('OnPlayerLoadGame',pex=vm.A);tick(e,2)
            manual(e,n)
            self.assertFalse(e.run('D2Eligible',435-n))
    def test_cross_snow(self):
        for prior in [False,True]:
            e=party()
            if prior:
                for k in [18,19]:e.run('Stamp',k,10)
            e.facts.update(getworldspace=0x3c,isininterior=False,getparentcell=122,getclassification=3)
            e.keywords=set();tick(e)
            e.facts.update(getparentcell=555,isininterior=True,getworldspace=None,getclassification=0)
            e.keywords={0x1cb87}
            e.handlers['findclosestreferenceoftypefromref']=lambda obj,k,r,rad:51 if k==0x35F4A else None
            e.facts[51,'getbaseobject']=0x35F4A;tick(e,2)
            self.assertEqual(e.globals[0xc03]==1193,prior)
    def test_absorption_and_loot(self):
        e=party()
        e.facts.update(findallreferenceswithkeyword=[1234],getactorvalue=0)
        e.facts[1234,'isdead']=True
        e.keywords.add(0x35d59)
        tick(e)
        menu(e,'ContainerMenu',True)
        for k in (0x3ada4,0x3ada3):e.run('OnItemAdded',k,1,None,1234,pex=vm.A)
        menu(e,'ContainerMenu',False)
        e.run('OnDragonSoulGained',1.0);tick(e)
        self.assertEqual(e.globals[0xc03],1003)
        play(e,3);play(e,4)
        self.assertTrue(e.run('D2Heard',4))
        self.assertFalse(e.run('D2Heard',36))
        e.s['clock']+=260
        e.facts.update(findallreferenceswithkeyword=[3456])
        e.facts[3456,'isdead']=True
        e.run('OnDragonSoulGained',1.0);tick(e)
        self.assertEqual(e.globals[0xc03],1006)
        play(e,6);self.assertFalse(e.run('D2Eligible',7))
if __name__=='__main__':unittest.main(verbosity=2)
