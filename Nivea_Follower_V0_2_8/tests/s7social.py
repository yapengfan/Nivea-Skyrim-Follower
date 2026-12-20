"""Page-two observer tests against the compiled controller.
The fixtures supply engine observations, previous choices and rank, never set
a candidate, never call S7Mark or D2Offer. These tests end at the scheduler.
"""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'qa'))
from runtime import Engine

def fixture(*past):
    e = Engine()
    e.s.update(clock=300, b6Level=3)
    e.facts.update(isrunning=False, findallreferencesofformtype=[0x805],
                   isplayerteammate=False, getitemcount=0)
    e.facts[0x805,'isplayerteammate'] = True
    for n in past:
        e.run('D2Stamp', n, 10)
        e.run('S7Confirm', n)
    return e

def step(e, seconds=2):
    e.s['clock'] += seconds
    e.facts['getcurrentrealtime'] += seconds
    e.run('S7Tick')

def location(e, room, world=None):
    e.facts.update(getparentcell=room, getworldspace=world, isininterior=not world)

def house(e):
    location(e,0x165a8)
    e.keywords={0xfc1a3,0x937a2}
    e.facts.update(getfactionowner=0xdb1)

def focus(e, who):
    e.facts['getdialoguetarget']=who
    e.run('S7Menu','Dialogue Menu',True)

def close(e):
    e.facts.update(getdialoguetarget=None)
    e.facts['getcurrentrealtime']+=5
    e.run('S7Menu','Dialogue Menu',False)

def far(e):
    e.handlers['getdistance']=lambda obj,target:180 if target in (0x14,0x805) else 1200

def objects(e, *ids):
    e.handlers['findclosestreferenceoftypefromref']=lambda obj,base,center,radius:base+10000000 if base in ids else None
    for i in ids:e.facts[i+10000000,'getbaseobject']=i

def war(e):
    e.facts['isincombat']=True
    step(e);step(e,6)
    e.facts['isincombat']=False
    step(e)

class Social(unittest.TestCase):
    def offered(self,e,n):
        self.assertTrue(e.run('S7Valid',n),n)
        self.assertTrue(e.run('D2Eligible',n),n)
        if e.run('D2Manual',n):self.assertEqual(e.s['d2TalkSlot'],n)
        else:self.assertIn(1000+n,e.calls)
        e.facts['isincombat']=True
        self.assertFalse(e.run('S7Valid',n))
        e.facts['isincombat']=False

    def test_tree_requires_presence(self):
        e=fixture()
        e.handlers['getstagedone']=lambda o,n:n==105
        location(e,11,0x3a9d6)
        e.run('S7Stage',0x1c48e,55)
        location(e,0x165a7)
        e.run('S7Stage',0x1c48e,105)
        self.assertFalse(e.run('S7Live',111))
        focus(e,0x1a69f);e.run('S7Stage',0x1c48e,105);close(e)
        location(e,12,0x1a26f);far(e);step(e);self.offered(e,111)
        step(e,125);self.assertFalse(e.run('S7Valid',111))
        e=fixture(112);e.handlers['getstagedone']=lambda o,n:n==105
        location(e,12,0x1a26f);objects(e,0x461d7);step(e);self.offered(e,114)
        e=fixture(113);focus(e,21);e.menus.add('BarterMenu')
        e.facts['getitemcount']=500;e.run('S7Menu','BarterMenu',True)
        e.run('S7Loot',0x3eadd,1,None,21)
        e.facts['getitemcount']=478;e.menus.clear();e.run('S7Menu','BarterMenu',False)
        close(e);step(e);self.offered(e,115)

    def test_theft_chain(self):
        def theft(stolen):
            e=fixture();location(e,0x133c9)
            e.facts.update(getcurrentcrosshairref=345,getbaseobject=0x3133b,getfactionowner=0x35d42,querystat=5)
            step(e)
            e.facts.update(querystat=stolen,getitemcount=1)
            e.run('S7Loot',0x3133b,1,345,None)
            location(e,78,60);far(e);step(e);return e
        e=theft(5);self.assertFalse(e.run('S7Valid',116))
        e=theft(6);self.offered(e,116)
        e.run('D2Stamp',117,11);self.assertFalse(e.run('S7Valid',119))
        e.facts['getitemcount']=0;e.facts[0x13487,'getitemcount']=1
        e.run('S7Give',0x3133b,1,None,0x13487)
        step(e);self.offered(e,119)
        e=theft(6);e.run('D2Stamp',117,11);e.menus.add('BarterMenu')
        e.facts['getitemcount']=0;e.facts[0x13487,'getitemcount']=1
        e.run('S7Give',0x3133b,1,None,0x13487)
        self.assertFalse(e.s['s7Returned'])
        e=theft(6);e.run('D2Stamp',118,11)
        e.facts['getcurrentgametime']=11.2;step(e,8);self.offered(e,120)
        e.facts['getcurrentgametime']=12.2;self.assertFalse(e.run('S7Valid',120))
        e.facts.update(getcurrentgametime=11.2,querystat=7)
        self.assertFalse(e.run('S7Valid',120))

    def test_expired_or_lost_goods_allow_a_new_witness(self):
        e=fixture();location(e,0x133c9)
        e.facts.update(getcurrentcrosshairref=345,getbaseobject=0x3133b,getfactionowner=0x35d42,querystat=5)
        for serial in (6,7,8):
            e.facts.update(getitemcount=0)
            step(e)
            e.facts.update(querystat=serial,getitemcount=1)
            e.run('S7Loot',0x3133b,1,345,None)
            self.assertEqual(e.s['s7Stolen'],serial)
            if serial==6:e.run('S7Give',0x3133b,1,None,None)
            if serial==7:step(e,111)
        e.run('D2Stamp',116,11);e.run('D2Stamp',118,11)
        e.run('S7Give',0x3133b,1,None,None)
        step(e)
        self.assertEqual(e.s['s7Taken'],0x3133b)
        self.assertTrue(e.s['s7Lost'])
        self.assertEqual(e.run('D2Heard',118),11)

    def test_unrelated_transfers_are_cheap(self):
        e=fixture()
        e.handlers['getquestitems']=lambda *args:self.fail('Unrelated transfer queried inventory')
        for dest in (None,31,0x805):
            e.run('S7Give',0x3eadd,1,None,dest)
        self.assertFalse(e.s['s7Bag'])

    def test_specific_quest_branches(self):
        for actor,quest,stage,n in [(0x13488,0x74a83,220,121),(0x13488,0x74a83,240,121),(0x13487,0x39645,100,133),
                                     (0x1a6a8,0x4ec52,20,137),(99,0xb8169,100,139)]:
            with self.subTest(n=n,stage=stage):
                e=fixture();location(e,0x133c9);e.facts[99,'getactorbase']=0xb816e
                focus(e,actor);e.run('S7Stage',quest,stage);close(e);far(e)
                e.facts[actor,'isintimidated']=n==137
                location(e,78,60);step(e);self.offered(e,n)
                if n==139:
                    e.facts[actor,'isintimidated']=True
                    self.assertFalse(e.run('S7Valid',139))
        e=fixture();focus(e,0x13488);e.run('S7Stage',0x74a83,230);close(e);far(e)
        self.assertFalse(e.run('S7Valid',121))
        e=fixture();location(e,12,0x3a9d6);e.run('S7Stage',0x1c48e,70)
        e.facts.update(isincombat=True,findallreferencesofformtype=[50])
        e.facts[50,'getactorbase']=0x2b710;e.facts[50,'ishostiletoactor']=True
        e.handlers['getstagedone']=lambda o,n:n==70
        step(e);e.facts['isincombat']=False;location(e,2,60);step(e);self.offered(e,134)

    def test_witnessed_outcomes(self):
        e=fixture();e.handlers['getstagedone']=lambda o,n:n==175
        e.facts.update(hasmagiceffect=True,isinlocation=True)
        step(e);focus(e,0x41856);e.run('S7Stage',0x1cf25,201);close(e)
        e.facts['isinlocation']=False;far(e);step(e);self.offered(e,124)
        e.facts[0x41856,'isdead']=True
        self.assertFalse(e.run('S7Valid',124))
        e=fixture();location(e,0x1605e)
        e.facts[0x41856,'isdead']=True;e.facts[0x41856,'getkiller']=0x14
        step(e);self.assertFalse(e.s['s7Killed'])
        e=fixture();location(e,0x41777);e.facts['isincombat']=True
        e.facts[0x41856,'ishostiletoactor']=True;step(e)
        e.facts[0x41856,'isdead']=True;e.facts[0x41856,'getkiller']=0x14
        e.facts['isincombat']=False;step(e)
        location(e,0x1605e)
        focus(e,0xd7505);e.run('S7Stage',0x1cf25,200);close(e)
        location(e,2,0x1a26f);far(e);step(e);self.offered(e,135)
        e=fixture();focus(e,0x3828a);e.run('S7Stage',0x211d5,90);close(e)
        e.facts[0x38295,'isplaying']=True;step(e);e.run('S7Stage',0x211d5,100)
        far(e);self.assertFalse(e.run('S7Valid',130))
        e.facts[0x38295,'isplaying']=False;step(e);self.offered(e,130)

    def test_transfers(self):
        for n,item in ((140,0x721e8),(192,30)):
            e=fixture();e.facts[0x805,'getitemcount']=1;e.menus.add('ContainerMenu')
            e.run('S7Menu','ContainerMenu',True);e.run('S7Give',item,1,None,0x805)
            self.assertFalse(e.run('S7Valid',n))
            e.menus.clear();e.run('S7Menu','ContainerMenu',False);step(e)
            self.offered(e,n)
        e=fixture();house(e);e.keywords.add(0xd824);e.facts[50,'ischild']=True
        e.facts[50,'isinfaction']=True;e.facts[50,'getitemcount']=1
        e.run('S7Give',0xc1de,1,None,50);far(e);step(e);self.offered(e,138)

    def test_lydia_stays_home(self):
        e=fixture();house(e);e.facts[0xa2c94,'getparentcell']=0x165a8
        step(e);focus(e,0xa2c94);close(e)
        location(e,9,0x1a26f);step(e);self.offered(e,141)
        e.facts[0xa2c94,'isplayerteammate']=True;self.assertFalse(e.run('S7Valid',141))
        e.facts[0xa2c94,'isplayerteammate']=False
        e.run('D2Stamp',142,11);e.run('S7Confirm',142)
        e.facts[0x1a6f9,'getdistance']=950;e.facts['getopenstate']=3
        e.handlers['getdistance']=lambda obj,t:900 if t==0x1a6f9 else 170
        step(e,8);e.handlers.pop('getdistance');step(e,8);self.offered(e,144)
        e.facts['getopenstate']=1;self.assertFalse(e.run('S7Valid',144))
        e=fixture(143);location(e,9,0x1a26f);step(e);house(e);step(e);self.offered(e,145)
        e.facts[0xa2c94,'isdead']=True;self.assertFalse(e.run('S7Valid',145))

    def test_party_conversations(self):
        for n,who in [(151,0xd95ea),(154,0x656e2),(157,0xb9986),(160,0x1c1a3),(168,0xcd92d)]:
            with self.subTest(n=n):
                e=fixture()
                if n==151:e.facts[who,'isplayerteammate']=True
                if n==157:location(e,0x16bdf)
                if n==160:
                    e.facts['isinlocation']=True
                    e.run('OnAnimationEvent',who,'MLh_SpellFire_Event')
                if n==168:
                    objects(e,0x85fe4);e.facts[who,'isinfaction']=True
                focus(e,who)
                if n in (154,157):
                    e.facts['getstring']='锄地者' if n==154 else '为了这个价钱'
                    e.menus.add('Dialogue Menu');step(e);e.menus.clear()
                close(e)
                if n!=151:far(e)
                step(e);self.offered(e,n)
        e=fixture();focus(e,0x656e2);close(e);far(e);step(e)
        self.assertFalse(e.run('S7Valid',154))

    def test_serana_visits(self):
        e=fixture();e.facts[0x2b74,'isplayerteammate']=True
        step(e);e.s['b6Travel']+=65;focus(e,0x2b74);close(e);far(e);step(e);self.offered(e,146)
        for n in (149,150):
            e=fixture(n-2)
            if n==150:e.handlers['getdistance']=lambda obj,t:510 if t==0x2b74 else 115
            step(e);self.offered(e,n)
            e.facts[0x2b74,'getdialoguetarget']=41
            self.assertFalse(e.run('S7Valid',n))

    def test_voice_before_panic(self):
        e=fixture();war(e)
        self.assertFalse(e.run('S7Valid',206))
        e.facts['isincombat']=True;e.facts[0x14,'getactorvaluepercentage']=0.20
        e.run('D2CombatBegin',221,0x805);e.facts['getcurrentrealtime']+=3
        e.run('D2CombatEnd',221,0x805,3.0);self.assertFalse(e.run('S7Valid',206))
        e.facts[0x14,'getactorvaluepercentage']=1.0;e.facts['isincombat']=False
        step(e);self.offered(e,206)
        e=fixture(207);war(e);self.offered(e,209)
        e=fixture(208);location(e,80,60);e.facts.update(isrunning=True)
        step(e);self.offered(e,210)
        e.facts['iscleared']=True;self.assertFalse(e.run('S7Valid',210))

    def test_combat_and_recovery(self):
        e=fixture();e.facts[0xa2c94,'isplayerteammate']=True
        e.facts[0xa2c94,'getactorvaluepercentage']=0.81;war(e);self.offered(e,163)
        e.facts[0xa2c94,'getactorvaluepercentage']=1.0;self.assertFalse(e.run('S7Valid',163))
        e=fixture();war(e);e.facts['getcurrentcrosshairref']=700
        e.facts[0x14,'getactorvaluepercentage']=0.77;e.facts[700,'getactorvaluepercentage']=0.81
        e.facts[700,'isplayerteammate']=True;e.run('S7Spell',0x12fd2)
        step(e);self.assertFalse(e.run('S7Valid',127))
        e.facts[700,'getactorvaluepercentage']=1.0;step(e);self.offered(e,127)
        e=fixture();location(e,80,60);e.facts.update(isincombat=True,getsurfacematerialtype='Grass')
        e.facts[0x1348c,'isplayerteammate']=True
        step(e);e.run('OnAnimationEvent',0x1348c,'arrowRelease')
        e.facts['isincombat']=False;step(e,6);self.offered(e,169)

    def test_sneak_and_dog(self):
        e=fixture();e.facts[0x1a697,'isplayerteammate']=True;e.facts['issneaking']=True
        for _ in range(3):step(e)
        e.facts['issneaking']=False;step(e);self.offered(e,166)
        e=fixture();location(e,13,60);e.facts[0xd95ea,'isplayerteammate']=True
        e.facts.update(isrunning=True,getclassification=2)
        for d in (970,570,200):
            e.handlers['getdistance']=lambda obj,t:d if t==0xd95ea else 140
            e.facts[0xd95ea,'isrunning']=True;step(e);e.facts['isrunning']=False
        self.offered(e,136)
        location(e,55);step(e);self.offered(e,165)
        e=fixture();location(e,13,0x16bb4);e.facts['getclassification']=2;step(e)
        e.facts.update(getclassification=0,getsurfacematerialtype='MaterialWoodMedium');step(e,6)
        self.assertFalse(e.run('S7Valid',167))
        e.facts['getsurfacematerialtype']='MaterialWaterPuddle';step(e,6);self.offered(e,167)

    def test_whole_song_only(self):
        for n in (170,164):
            e=fixture();location(e,0x133c6)
            e.facts[0x2b74,'is3dloaded']=n==164
            step(e)
            song=e.s['songs'][0]
            e.facts[song,'isplaying']=True
            if n==170:e.facts[0x13491,'getcurrentscene']=song
            step(e);step(e,12);step(e,13);self.assertFalse(e.run('S7Valid',n))
            e.facts[song,'isplaying']=False;e.facts[0x13491,'getcurrentscene']=None
            step(e);self.offered(e,n)
            e.s['c6Town']=1;location(e,80,0x1a26f);step(e);self.offered(e,189)
        e=fixture();e.facts[song,'isplaying']=True;step(e);step(e,15);step(e,15)
        e.facts[song,'isplaying']=False;step(e);self.assertFalse(e.run('S7Valid',170))

    def test_roads_and_stops(self):
        for n in (171,174,175,219):
            with self.subTest(n=n):
                e=fixture(*({174:[172],175:[173],219:[171]}.get(n,[])))
                location(e,84,60)
                e.facts.update(getcurrentgametime=10.9,getobjectunderfeet=300,getbaseobject=0x1c42f)
                if n==219:
                    for _ in range(3):war(e)
                e.facts.update(getanimationvariablefloat=20,getheadingangle=160)
                e.handlers['getdistance']=lambda obj,t:300
                for _ in range(5):step(e)
                e.handlers['getdistance']=lambda obj,t:165
                if n in (171,219):e.facts['getanimationvariablefloat']=0
                if n==174:e.facts['getheadingangle']=90
                step(e);self.offered(e,n)
                e.facts['findallreferencesofformtype']=[0x805,890]
                self.assertFalse(e.run('S7Valid',n))

    def test_books_and_letter(self):
        for n in (176,179):
            e=fixture(*([177] if n==179 else []))
            e.facts['getitemcount']=1;e.menus.add('Book Menu')
            e.run('S7Read',0xf456d);self.assertFalse(e.run('S7Valid',n))
            e.menus.clear();e.run('S7Menu','Book Menu',False);step(e);self.offered(e,n)
            e.run('S7Break');self.assertFalse(e.run('S7Valid',n))
        e=fixture(178);objects(e,0xdc9e7)
        e.facts.update(getnumitems=1,getnthform=902,gettype=27);step(e);self.offered(e,180)
        e=fixture();e.facts['getsitstate']=3;e.s['c6Trips'][1]=1
        step(e);self.assertFalse(e.run('S7Valid',181))
        e.s['c6Trips'][2]=1;step(e,8);self.offered(e,181)
        e=fixture(182);e.facts.update(getlightlevel=65,getwornform=None);step(e);self.offered(e,184)
        e.facts['getwornform']=80;self.assertFalse(e.run('S7Valid',184))
        e=fixture(183);location(e,0x165a3);step(e);location(e,77,0x1a26f);step(e);self.offered(e,185)

    def test_meal_stall_and_fire(self):
        e=fixture();objects(e,0x64b3d);e.facts.update(findallreferencesofformtype=[765])
        e.facts[765,'getbaseobject']=0x24cb9;e.facts[765,'getpositionz']=-65
        step(e);self.offered(e,186)
        e=fixture();location(e,2,0x1a26f);objects(e,0x5b2a7)
        e.facts['getoffersservices']=True;e.facts[0x954e1,'isrunning']=False
        step(e);self.offered(e,194)
        e=fixture();location(e,13,60);e.facts['getclassification']=3;step(e)
        objects(e,0x35f49);location(e,66);step(e)
        self.assertNotIn(1193,e.calls)
        e.run('Stamp',19,10);step(e);self.offered(e,193)

    def test_home_journey(self):
        e=fixture();location(e,12,0x1a26f);step(e)
        house(e);e.facts['getcurrentgametime']=10.82;objects(e,0x3b6e8,0x3b420,0xb9522)
        step(e,6);self.offered(e,195)
        e.facts['isfurnitureinuse']=True;self.assertFalse(e.run('S7Valid',195))
        e.facts.update(isfurnitureinuse=False,getcurrentgametime=11.28)
        e.s.update(sleepAt=0x165a8,sleepStart=10.85);e.run('S7Sleep',False)
        step(e,6);self.offered(e,214)
        e.run('D2ResetTalk');e.facts['isfood']=True;e.run('S7Give',0x65c97,1,None,None);self.assertFalse(e.run('S7Valid',214))
        location(e,77,0x1a26f);step(e)
        e.facts['getcurrentgametime']=11.81
        e.handlers['getdistance']=lambda obj,target:930 if target==0x1a6f9 else 125
        step(e);e.handlers.pop('getdistance');e.s['b6Travel']+=330
        step(e,6);self.offered(e,196)
        e.run('D2Stamp',197,12);e.run('S7Confirm',197)
        house(e);e.facts['getsitstate']=3;step(e)
        self.assertFalse(e.run('S7Valid',199))
        self.offered(e,211)
        location(e,77,0x1a26f);step(e);house(e);step(e);self.offered(e,199)
        e=fixture(198);house(e);e.facts.update(getcurrentgametime=10.9,getsitstate=3,findallreferencesofformtype=[65])
        import json
        seats=Path(__file__).resolve().parents[1]/'r1/data/seats.json'
        e.facts[65,'getbaseobject']=int(json.loads(seats.read_text(encoding='utf-8'))[0][0],0)
        step(e);self.offered(e,200)

    def test_rejoin_and_goat(self):
        for n,days in ((201,2),(205,1)):
            e=fixture(*([203] if n==205 else []));e.s['b6Travel']=100
            e.facts[0x805,'isplayerteammate']=False;e.run('S7Away')
            e.facts[0x805,'isplayerteammate']=True;e.facts['getcurrentgametime']+=days
            step(e);self.assertFalse(e.run('S7Valid',n))
            step(e,12);self.offered(e,n)
        e=fixture(202);location(e,77,60);e.facts['findallreferencesofformtype']=[80]
        e.facts[80,'getactorbase']=0x2ebe2
        step(e);self.offered(e,204)
        e.facts[80,'isdead']=True;self.assertFalse(e.run('S7Valid',204))

    def test_d1_and_hall(self):
        for n,old in ((217,40),(218,42)):
            e=fixture();house(e);e.facts.update(getcurrentgametime=10.85,getsitstate=3)
            e.run('Stamp',old,10);step(e);self.offered(e,n)
            e.run('Stamp',82-old,10);self.assertFalse(e.run('D2Eligible',n))
        e=fixture();e.keywords.clear();e.facts.update(getpositionx=-153,getpositiony=52,getpositionz=-316)
        for _ in range(2):
            location(e,13,0x1a26f);step(e)
            location(e,0x165a3);step(e);step(e,4)
        self.offered(e,220)
        e.facts['getpositionx']=4200;self.assertFalse(e.run('S7Valid',220))

if __name__ == '__main__':
    unittest.main()
