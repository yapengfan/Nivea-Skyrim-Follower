"""System invariants and old save layout. QA tests are isolated from production fixtures."""
from runtime import Engine, A, C, ROOT, DATA, baseline, D, HELLO, TALK, FRIEND, AFTER, REPLY, OPEN, PexReader, unittest, ZipFile
from core import move, tick, outdoor, elapsed, cast, friend
from lab import LAB, CTRL, LABFILE, plugin
from unittest.mock import patch
import runtime

def battle(e,seconds=6):
    e.facts['isincombat']=True
    for _ in range(seconds//2):
        elapsed(e,2);e.run('BondTick')
    e.facts['isincombat']=False
    elapsed(e,2);e.run('BondTick')

class Systems(unittest.TestCase):
    def test_normal_promotion(self):
        e=Engine();self.assertEqual(e.run('GetBondStage'),1)
        for i in range(4):
            e.facts['getcurrentlocation']=101+i
            move(e,61)
        self.assertEqual(e.run('GetBondStage'),2)
        self.assertEqual(e.globals[0xc06],2)
        self.assertEqual(e.s['b6Places'],4)
        battle(e)
        e.facts['getcurrentgametime']+=1
        e.facts['getcurrentlocation']=112
        move(e,80);battle(e);move(e,940)
        self.assertEqual(e.run('GetBondStage'),3)
        self.assertEqual(e.globals[0xc07],e.run('GetBondPoints'))
        self.assertEqual(e.s['b6Battles'],2)
        before=e.run('GetBondPoints')
        for _ in range(4):e.run('OnPlayerLoadGame',pex=A)
        e.facts['isplayerteammate']=False;tick(e,2);e.facts['isplayerteammate']=True;tick(e,2)
        self.assertEqual((e.run('GetBondStage'),e.run('GetBondPoints')),(3,before))
    def test_first_join(self):
        with patch.object(Engine,'external',lambda self,obj,fn,args:False if fn.lower()=='isplayerteammate' else orig(self,obj,fn,args)):
            e=Engine();tick(e,2);self.assertEqual(e.run('GetBondStage'),0)
        tick(e,1);self.assertEqual(e.run('GetBondStage'),1)
    def test_no_time_farming(self):
        e=Engine()
        move(e,140,0);move(e,140,10000)
        for i in range(30):
            e.run('OnMenuOpen','Sleep/Wait Menu')
            e.facts['getcurrentgametime']+=1
            e.run('OnMenuClose','Sleep/Wait Menu')
            move(e,1)
            e.run('OnPlayerFastTravelEnd',4.0);move(e,1)
            e.run('OnSleepStart',10.3,11.3);move(e,1);e.run('OnSleepStop',True)
            e.play(2)
        self.assertEqual((e.run('GetBondPoints'),e.s['b6Travel']),(0,0))
        for key in ('isinmenumode','getcurrentscene','getactorvalue','isdead'):
            e=Engine();e.facts[key]=True;move(e,100)
            self.assertEqual(e.s['b6Travel'],0,key)
    def test_place_caps_and_talk(self):
        e=Engine()
        for i in range(12):
            e.facts['getcurrentlocation']=101+i;move(e,28)
        self.assertEqual(e.s['b6Places'],4)
        p=e.s['b6Points']
        for _ in range(16):e.play(2)
        self.assertEqual(e.s['b6Points'],p+1)
        elapsed(e,245);e.play(2)
        self.assertEqual(e.s['b6Points'],p+1)
        move(e,28);self.assertEqual(e.s['b6Places'],4)
    def test_battle_cooldown(self):
        e=Engine();battle(e,2);self.assertEqual(e.s['b6Battles'],0)
        battle(e);battle(e);self.assertEqual(e.s['b6Battles'],1)
        elapsed(e,130);battle(e);self.assertEqual(e.s['b6Battles'],2)
    def test_milestones(self):
        e=Engine()
        for ch in range(6):
            self.assertTrue(e.run('RecordStoryMilestone',ch))
            self.assertFalse(e.run('RecordStoryMilestone',ch))
        self.assertEqual(e.s['b6Level'],1)
        self.assertEqual(e.s['b6Points'],24)
        self.assertFalse(e.run('RecordStoryMilestone',3))
        e.facts['isplayerteammate']=False;self.assertFalse(e.run('RecordStoryMilestone',6))
    def test_friend_lock(self):
        e=Engine()
        for n in FRIEND:self.assertFalse(e.run('Eligible',n))
        self.assertEqual(len(FRIEND),14)
    def test_migration(self):
        old=PexReader(baseline()[CTRL])
        now={name:t for name,t,_,_ in C.vars}
        for name,t,_,_ in old.vars:self.assertEqual(now[name],t)
        e=Engine();e.s['d6Middle']=None;e.s['b6Log']=None
        e.s['lastDay'][70]=7;e.s['lastDay'][104]=9;e.s['lastDay'][54]=4
        e.s['lastDay'][14]=3;e.s['lastDay'][13]=3
        e.run('OnPlayerLoadGame',pex=A)
        self.assertEqual([e.run('Heard',n) for n in [130,164,54,14,70,104]],[7,9,4,3,0,0])
        self.assertTrue(e.run('Eligible',15));self.assertFalse(e.run('Eligible',16))
        for n in D:e.run('Stamp',n,n+2)
        e.run('Restore')
        self.assertTrue(all(e.run('Heard',n)==n+2 for n in D))
    def test_registrations(self):
        e=Engine();regs=[]
        e.handlers['addinventoryeventfilter']=lambda obj,k:regs.append(k)
        e.run('OnInit',pex=A)
        for _ in range(5):e.run('OnPlayerLoadGame',pex=A)
        self.assertCountEqual(regs,[0x6f993,0x64b43,0x77e1c])
    def test_priority(self):
        for order in [[5,145,104,13,52,15],[15,52,13,104,145,5]]:
            e=Engine();e.run('Stamp',14,10)
            for n in order:e.run('Offer',n)
            self.assertEqual(e.s['request'],15)
        e=Engine();e.handlers['randomint']=lambda obj,a,b:b
        e.run('Offer',145);e.run('Offer',146)
        self.assertEqual(e.s['request'],145)
        e=Engine();e.run('Offer',145);e.run('Offer',146)
        self.assertEqual(e.s['request'],146)
    def test_timing(self):
        for pick in (0,1):
            e=Engine();e.handlers['randomint']=lambda obj,*bounds:bounds[pick]
            e.play(0);self.assertEqual(e.s['nextBark'],[90,150][pick])
            e.facts['isinmenumode']=True;tick(e,10);self.assertEqual(e.s['clock'],0)
            e.facts['isinmenumode']=False;tick(e,2);self.assertEqual(e.s['clock'],4)
    def test_menu_and_interrupt(self):
        for menu in ('Dialogue Menu','Book Menu','InventoryMenu','Crafting Menu','BarterMenu','Training Menu','ContainerMenu','Lockpicking Menu','Sleep/Wait Menu','Loading Menu','MapMenu'):
            e=Engine();e.read_book();e.menus.add(menu);e.run('Refresh')
            self.assertEqual(e.globals[0xc03],0)
        e=Engine();e.read_book();e.run('BeginLine',13,0x805)
        e.facts['isincombat']=True;tick(e,1)
        e.facts.update(isincombat=False,getcurrentrealtime=54.0);e.run('EndLine',13,0x805,4.0)
        self.assertFalse(e.run('Heard',13))
    def test_fail_closed_actions(self):
        for n in [137,138,140,163]:
            e=Engine();e.facts[91,'getbaseobject']=0xbad0d if n==138 else 222
            e.facts.update(ispoison=n==137,isfood=n==163)
            if n!=140:e.run('OnItemCrafted',91,101,992)
            else:e.run('OnItemAdded',0x6f993,6,None,None,pex=A)
            tick(e,2);self.assertNotIn(n,e.calls)
    def test_all_branches(self):
        e=Engine()
        for n in D:
            self.assertEqual(e.run('ParentLine',n),REPLY.get(n,0))
            self.assertEqual(e.run('FollowLine',n),AFTER.get(n,0))
            self.assertEqual(e.run('IsOpener',n),n in OPEN)
            self.assertEqual(e.run('FriendLine',n),n in FRIEND)
            self.assertEqual(e.run('ManualLine',n),n in HELLO+TALK)
            self.assertEqual(e.run('Rare',n),D[n]['Repeat']=='RARE')
        for n in REPLY:
            e=Engine();friend(e);self.assertFalse(e.run('Eligible',n))
            e.run('Stamp',REPLY[n],3);self.assertTrue(e.run('Eligible',n))
            e.run('Stamp',n,4);self.assertTrue(e.run('Answered',REPLY[n]))
            for k in OPEN[REPLY[n]]:self.assertFalse(e.run('Eligible',k))
            self.assertFalse(e.run('Eligible',REPLY[n]))
            for k,v in AFTER.items():self.assertEqual(e.run('Eligible',k),v==n)

orig=Engine.external
class IsolatedLab(unittest.TestCase):
    def test_commands(self):
        with ZipFile(ROOT/'dist'/LAB) as z:
            self.assertCountEqual(z.namelist(),[LABFILE,CTRL])
            self.assertEqual(z.read(LABFILE),plugin())
            p=PexReader(z.read(CTRL))
        self.assertNotIn('LabTick',{k[1] for k in C.funcs})
        self.assertNotIn(b'NiveaD1Lab',(DATA/CTRL).read_bytes())
        with patch.object(runtime,'C',p):
            for n in D:
                e=Engine();e.globals.update({0x800:2,0x801:n})
                if n==4:e.facts['getactorvalue']=1
                tick(e,1)
                self.assertEqual(e.globals[0xc06],2)
                cast(e,n)
                self.assertEqual(e.globals[0x801],0)
            e=Engine();e.globals[0x801]=174;e.facts['isincombat']=True;tick(e,1)
            self.assertFalse(e.globals[0xc03])
            e.globals[0x801]=-1;tick(e,1);self.assertFalse(e.s['labTarget'])
