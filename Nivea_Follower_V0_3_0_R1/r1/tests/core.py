"""Replay ordinary engine inputs through the actual controller, Player alias and INFO fragments."""
import unittest
from runtime import Engine, A, C, OPEN, REPLY, FRIEND, AFTER, HELLO, TALK, D, IDLE, ROOT, PexReader,baseline

def outdoor(e):
    e.facts.update(getworldspace=0x3c,isininterior=False,getparentcell=401,isrunning=False)
    e.keywords.clear()
def home(e):
    e.facts.update(getfactionowner=0xdb1,isininterior=True,getparentcell=700,isrunning=False)
    e.keywords={0xfc1a3,0x937a2}
def friend(e):
    e.s['b6Level']=2
    e.run('BondSync')
def object_near(e,base,ref):
    e.handlers['findclosestreferenceoftypefromref']=lambda obj,k,center,r:ref if k==base else None
    e.facts[ref,'getbaseobject']=base
def tick(e,count):
    for _ in range(count):
        e.facts['getcurrentrealtime']+=2.0
        e.run('OnUpdate')
def elapsed(e,t=180):
    e.s['clock']+=t;e.facts['getcurrentrealtime']+=t
def cast(e,slot):
    e.run('Refresh')
    k=0xc01 if slot in HELLO else 0xc02 if slot in TALK else 0xc04 if slot in REPLY else 0xc03
    assert e.globals.get(k)==REPLY.get(slot,slot),(slot,e.globals.get(k),e.calls[-10:])
    e.play(slot)
    assert e.run('Heard',slot)>0,(slot,'not heard')
def reply(e,slot,n):
    cast(e,slot)
    e.facts['getdialoguetarget']=0x805
    e.facts[0x805,'getdialoguetarget']=0x14
    e.facts['getsitstate']=0
    e.menus.add('Dialogue Menu');e.run('OnMenuOpen','Dialogue Menu')
    cast(e,n)
    e.facts.pop('getdialoguetarget');e.facts.pop((0x805,'getdialoguetarget'))
    e.menus.clear();e.run('OnMenuClose','Dialogue Menu')
    assert not e.run('Eligible',slot)
    alt=next(k for k in OPEN[slot] if k!=n)
    e.play(alt)
    assert not e.run('Heard',alt) and not e.run('Eligible',alt)
    elapsed(e)
    e.run('Restore')
class Daily(unittest.TestCase):
    def test_all_manual(self):
        e=Engine();e.facts['getcurrentgametime']=10.3;tick(e,1);cast(e,1);cast(e,2)
        e=Engine();outdoor(e);tick(e,1);cast(e,3)
        e.facts['getactorvalue']=1;tick(e,17);cast(e,4)
        e=Engine();friend(e);e.facts['getcurrentgametime']=10.9;tick(e,1);cast(e,8)
        tick(e,1);cast(e,10)
        e.facts['isplayerteammate']=False;tick(e,1)
        e.facts.update(isplayerteammate=True,getcurrentgametime=14.4)
        tick(e,1);cast(e,11)
    def test_running_pause_and_walk(self):
        for n in [5,135]:
            e=Engine();outdoor(e);e.facts.update(isrunning=True,getcurrentgametime=10.4)
            tick(e,13);e.facts['isrunning']=False
            for x in range(1,5):
                e.facts['getpositionx']=x*60 if n==135 else 0
                tick(e,1)
            cast(e,n)
    def test_window_shop(self):
        for trade in [True,False]:
            e=Engine();e.keywords={0x1cb86};tick(e,1)
            if trade:e.run('OnMenuOpen','BarterMenu');e.run('OnMenuClose','BarterMenu')
            outdoor(e);tick(e,1)
            if trade:self.assertNotIn(6,e.calls)
            else:cast(e,6)
    def test_snow_and_evening(self):
        e=Engine();outdoor(e);e.facts.update(getclassification=3);tick(e,1)
        home(e);tick(e,2);cast(e,7)
        e=Engine();friend(e);outdoor(e);e.facts.update(getcurrentgametime=10.8);tick(e,1)
        home(e);tick(e,1);cast(e,12)
        elapsed(e,260);outdoor(e);tick(e,1);home(e);tick(e,1);cast(e,160)
    def test_workspace(self):
        e=Engine();friend(e);home(e);e.facts.update(getfurniturereference=93,getbaseobject=122)
        e.run('OnMenuOpen','Crafting Menu');elapsed(e,14);e.run('OnMenuClose','Crafting Menu')
        e.facts['getfurniturereference']=None;tick(e,1);cast(e,9)
    def test_read_revisit(self):
        for choice in (14,16):
            e=Engine();e.read_book();reply(e,13,choice);e.facts['getcurrentgametime']+=1
            if choice==14:e.read_book()
            else:e.pie()
            cast(e,choice+1)
            self.assertFalse(e.run('Heard',31-choice))
    def test_rain_revisit(self):
        for choice in (19,21):
            e=Engine();outdoor(e);e.facts.update(getclassification=2);tick(e,6)
            home(e);tick(e,1);reply(e,18,choice)
            if choice==19:
                outdoor(e);tick(e,6);home(e);tick(e,1)
            else:
                tick(e,1);e.facts['getcurrentgametime']=11.3;outdoor(e);tick(e,1)
            cast(e,choice+1)
    def test_wake_revisit(self):
        for choice in (24,26):
            e=Engine();home(e);e.facts['getcurrentgametime']=10.95;tick(e,7);reply(e,23,choice)
            e.run('OnSleepStart',10.97,11.3);e.facts['getcurrentgametime']=11.3;e.run('OnSleepStop',False)
            cast(e,choice+1)
    def test_fork_revisit(self):
        for choice in (29,31):
            e=Engine();outdoor(e);object_near(e,0x3af9d,0x54c2c)
            tick(e,3);reply(e,28,choice)
            if choice==29:
                e.facts.update(getpositionx=1600.0);e.handlers.clear()
            else:e.facts['getcurrentgametime']+=1
            tick(e,3);cast(e,choice+1)
    def test_bread_revisit(self):
        for choice in (34,36):
            e=Engine();friend(e);home(e);object_near(e,0x65c97,672)
            e.facts['getsitstate']=3;tick(e,6);reply(e,33,choice)
            tick(e,2);self.assertNotIn(choice+1,e.calls)
            e.facts['getcurrentgametime']+=1;tick(e,3);cast(e,choice+1)
    def test_quiet_revisit(self):
        for choice in (39,41):
            e=Engine();friend(e);home(e);e.facts.update(getcurrentgametime=10.90,getsitstate=3)
            tick(e,1);reply(e,38,choice)
            if choice==39:e.facts.update(getcurrentgametime=11.8,getsitstate=3)
            else:
                outdoor(e);e.facts.update(getcurrentgametime=11.5,getsitstate=0)
                move(e,92);home(e);e.facts['getsitstate']=3
            tick(e,3);cast(e,choice+1)
    def test_missed_and_resumed(self):
        for interrupt in (0,1,2,3):
            e=Engine();e.read_book();cast(e,13)
            if interrupt==0:elapsed(e)
            if interrupt==1:e.facts['getparentcell']=406
            if interrupt==2:e.play(14,True)
            if interrupt==3:e.run('OnPlayerLoadGame',pex=A)
            e.run('Refresh');self.assertFalse(e.s['opened']);self.assertFalse(e.run('Heard',14))
            self.assertFalse(e.run('Eligible',13))
            e.facts['getcurrentgametime']+=1;elapsed(e);e.read_book()
            cast(e,13);cast(e,16);e.facts['getcurrentgametime']+=4
            self.assertFalse(e.run('Eligible',13))
class Actions(unittest.TestCase):
    def test_books(self):
        e=Engine();e.keywords={0x937a2};e.read_book();cast(e,130)
        e=Engine();home(e);e.facts['getcurrentgametime']=10.08;e.read_book();cast(e,13)
        elapsed(e);e.run('Refresh');e.read_book();cast(e,165)
    def test_overloaded(self):
        e=Engine();e.run('CheckWeight')
        e.handlers['getactorvalue']=lambda obj,key: 100 if key=='CarryWeight' else 111 if obj==20 and key=='InventoryWeight' else 0
        e.run('OnMenuClose','InventoryMenu');cast(e,131)
        e.run('CheckWeight');self.assertEqual(e.calls.count(131),1)
    def test_flower_pie(self):
        e=Engine();e.run('OnItemHarvested',0x77e1c);e.run('OnItemAdded',0x77e1c,1,None,None,pex=A);cast(e,132)
        e=Engine();e.pie();cast(e,159)
    def test_lockpick(self):
        for owned in [True,False]:
            e=Engine();e.facts.update(getcurrentcrosshairref=632,getbaseobject=989,gettype=28,islocked=True,getactorowner=3 if owned else None)
            e.run('OnMenuOpen','Lockpicking Menu');e.facts['islocked']=False;e.run('OnMenuClose','Lockpicking Menu')
            if owned:self.assertNotIn(133,e.calls)
            else:cast(e,133)
    def test_swim_sneak(self):
        for key,n in [('isswimming',134),('issneaking',141)]:
            e=Engine();e.facts[key]=True;tick(e,6);e.facts[key]=False;tick(e,1);cast(e,n)
    def test_work(self):
        for n in (136,137,138,140,163):
            e=Engine();e.keywords.clear();e.facts.update(getfurniturereference=93)
            e.facts[93,'getbaseobject']={138:0xbad0d,136:0x6e9c2}.get(n,44)
            if n==140:e.keywords.add(0x72dfb)
            e.run('OnSit',93,pex=A)
            if n==140:e.run('OnItemAdded',0x6f993,6,None,None,pex=A)
            else:
                e.menus.add('Crafting Menu');e.run('OnMenuOpen','Crafting Menu')
                if n==138:
                    e.facts['istextinputenabled']=True;e.run('OnKeyDown',33);e.facts['istextinputenabled']=False
                if n!=136:
                    e.facts['isfood']=n==163;e.run('OnItemCrafted',93,101,0xf431e if n==163 else 777)
                e.menus.clear();e.run('OnMenuClose','Crafting Menu')
            e.facts['getfurniturereference']=None;tick(e,1);cast(e,n)
    def test_enchant_stat_fallback(self):
        for show,delta in [(True,1),(True,0),(False,1)]:
            e=Engine();e.facts.update(getfurniturereference=93,querystat=20)
            e.facts[93,'getbaseobject']=0xbad0d
            e.menus.add('Crafting Menu');e.run('OnMenuOpen','Crafting Menu')
            e.facts.update(istextinputenabled=show);e.run('OnKeyDown',33)
            e.facts.update(querystat=20+delta,istextinputenabled=False)
            e.menus.clear();e.run('OnMenuClose','Crafting Menu')
            e.facts['getfurniturereference']=None;tick(e,1)
            if show and delta:cast(e,138)
            else:self.assertNotIn(138,e.calls)
    def test_give_and_rent(self):
        for n in (139,154):
            e=Engine();e.facts.update(getdialoguetarget=222,getitemcount=20,hasspell=True)
            e.handlers['isinfaction']=lambda obj,f:f==(0x60028 if n==139 else 0x9cc97)
            e.globals[0x9cc98]=10
            e.run('OnMenuOpen','Dialogue Menu');e.facts.update(getdialoguetarget=None,getitemcount=19 if n==139 else 10)
            e.run('OnMenuClose','Dialogue Menu')
            e.handlers['getdistance']=lambda obj,who:900 if who==222 else 180
            tick(e,1);cast(e,n)
    def test_overnight(self):
        e=Engine();e.run('OnSleepStart',10.94,11.3);e.facts['getcurrentgametime']=11.3;e.run('OnSleepStop',False);cast(e,164)
    def test_music_seat(self):
        e=Engine();e.facts['isplaying']=True;tick(e,7);self.assertFalse(e.s['request'])
        e.facts['isplaying']=False;tick(e,3);cast(e,155)
        e=Engine();e.facts.update(getbaseobject=0x10e42f,getsitstate=3,findallreferencesofformtype=[721])
        tick(e,1);cast(e,156)

def move(e,count,step=100):
    for _ in range(count):
        elapsed(e,2);e.facts['getcurrentgametime']+=0.00046
        e.facts['getpositionx']=e.facts.get('getpositionx',0)+step
        e.run('BondTick')
