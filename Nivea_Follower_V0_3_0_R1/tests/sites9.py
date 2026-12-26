"""Compiled T9 site checks. Native observations are fixtures, no live game or save access."""
from pathlib import Path
import sys, unittest, csv

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'qa'))
from runtime import Engine

PLAYER,NIV=0x14,0x805
STALLS=((0x1691D,0x1B12E,0x1411F,0xA3F0E,0xA3F0D,0xA3F0C,0x3A974,19),
        (0x16D71,0x284AD,0x284AC,0x9437F,0x9437D,0x9437C,0x18B50,20))
PRIV={4,6,9,10,11,12}

class Place(Engine):
    """Use the shipped controller, including prior scene and follower helpers."""
    def __init__(self):
        super().__init__()
        self.s.update(clock=250,b6Level=3,r8Authority=1)
        self.facts.update(isrunning=False,isplayerteammate=False)
        self.facts[NIV,'isplayerteammate']=True
        self.people={62:[NIV]}
        self.closest={}
        self.scans=[]
        def scan(_,center,kind,radius):
            self.scans.append((center,kind,radius))
            return self.people.get(kind,[])
        self.handlers['findallreferencesofformtype']=scan
        self.handlers['findclosestreferenceoftypefromref']=lambda _,base,center,radius:self.closest.get(base)
    def move(self,world=0x3C):
        self.facts.update(isininterior=False,getworldspace=world,getparentcell=314)
    def tick(self,n=1):
        for _ in range(n):
            self.s['clock']+=2
            self.facts['getcurrentrealtime']+=2
            self.run('T9SitesTick')
    def place(self,base,ref):
        self.closest[base]=ref
        self.facts[ref,'getbaseobject']=base
    def menu(self,opening=True):
        if opening:self.menus.add('Dialogue Menu')
        else:self.menus.discard('Dialogue Menu')
        self.facts.update(getdialoguetarget=NIV if opening else None)
        self.facts[NIV,'getdialoguetarget']=PLAYER if opening else None
        self.run('T9Menu','Dialogue Menu',opening)
    def hour(self,h):
        self.facts['getcurrentgametime']=10+h/24
    def site(self,t):
        return self.run('T9Private',t) and self.run('T9Site',t)
    def stall(self,n=0):
        w,seller,_,shop,chest,_,mark,_=STALLS[n]
        self.move(w)
        self.people[62]=[NIV,seller]
        self.facts[seller,'getdialoguetarget']=None
        self.facts[shop,'getbuyselllist']=0x914F0
        self.facts[shop,'isvendor']=True
        self.facts[shop,'getvendorradius']=256
        self.facts[shop,'getvendorstarthour']=8
        self.facts[shop,'getvendorendhour']=STALLS[n][-1]
        self.dist={frozenset((seller,PLAYER)):510,frozenset((seller,NIV)):460,
                   frozenset((mark,PLAYER)):490,frozenset((mark,seller)):80}
        self.handlers['getdistance']=lambda origin,dest:self.dist.get(frozenset((origin,dest)),155)
        self.handlers['getoffersservices']=lambda _,who:who==seller
        self.handlers['getvendorfaction']=lambda _,who:shop if who==seller else None
        self.handlers['getvendorfactioncontainer']=lambda _,fac:chest if fac==shop else None
        self.goods={0x64B31:2}
        self.handlers['getitemcount']=lambda obj,item:self.goods.get(item,0) if obj==chest else int(obj==PLAYER)
    def stage(self,t):
        if t==1:
            self.move();self.place(0x71C47,0x71DFC)
        elif t==3:
            self.move(0x37EDF)
        elif t==4:
            self.move();self.tick();self.move(0x1A26F);self.tick()
        elif t==5:
            self.hour(21)
        elif t==8:
            self.move();self.facts['getanimationvariablefloat']=63.;self.tick(2)
            self.facts['getanimationvariablefloat']=0.;self.tick()
        elif t==9:
            self.stall()
        elif t==10:
            self.s.update(r8Accepted=True,r8Node=21)
        elif t>=11:
            self.s.update(r8Wedding=9,r8Authority=3,r8Node=36)
            if t==11:
                self.s['t9Played'][20]=self.s['t9Done'][5]=3
            else:
                self.move();self.place(0x35F47,0x123456);self.tick(2)

class Sites9(unittest.TestCase):
    def test_all_gateways_remain_valid_inside_own_menu_and_on_reopen(self):
        for t in range(1,13):
            with self.subTest(topic=t):
                e=Place();e.stage(t)
                self.assertTrue(e.run('T9Can',t))
                e.menu();self.assertEqual(e.globals.get(0x4100+t),1)
                part=e.run('T9First',t)
                e.s.update(t9Focus=t,t9Playing=part,line=3000+part,nextBark=9999)
                e.globals[e.s['quiet']]=1
                e.facts['isinmenumode']=True
                self.assertTrue(e.run('T9Can',t))
                e.facts['isinmenumode']=False
                e.menu(False);self.assertFalse(e.s['t9Focus'])
                e.menu();self.assertEqual(e.globals.get(0x4100+t),1)

    def test_conditions_rechecked_between_publications(self):
        e=Place();e.run('T9Publish')
        self.assertEqual(e.globals[0x4102],1)
        self.assertEqual(e.scans,[(PLAYER,62,860.)])
        e.facts['isincombat']=True;e.run('T9Publish')
        self.assertFalse(any(e.globals.get(0x4100+t) for t in range(1,13)))
        e.facts['isincombat']=False;e.run('T9Publish')
        self.assertEqual(e.globals[0x4102],1)
        e.facts['isalerted']=True
        self.assertFalse(e.run('T9Can',2))

    def test_interruption_and_controls(self):
        for key in ('isincombat','issneaking','isalerted','isweaponDrawn'.lower(),'isarrested',
                    'isplaying','isonmount','getcurrentscene','isbleedingout',
                    'isdead','isdisabled','ishostiletoactor','isswimming','getactorvalue',
                    'istrespassing','getdialoguetarget','isinmenumode'):
            with self.subTest(key=key):
                e=Place();e.facts[key]=1
                self.assertFalse(e.run('T9Private',2))
        for menu in ('Loading Menu','BarterMenu','Crafting Menu','ContainerMenu','InventoryMenu',
                     'MapMenu','Training Menu','Sleep/Wait Menu','Book Menu','Lockpicking Menu','Dialogue Menu'):
            with self.subTest(menu=menu):
                e=Place();e.menus.add(menu)
                self.assertFalse(e.run('T9Private',6))
        for key in ('haslos','is3dloaded','ismovementcontrolsenabled','isactivatecontrolsenabled'):
            e=Place();e.facts[key]=False;self.assertFalse(e.run('T9Private',2))
        e=Place();e.menu();e.facts[NIV,'getdialoguetarget']=22
        self.assertFalse(e.run('T9Private',7))

    def test_same_space_current_teammate_range(self):
        for key,value in [('getparentcell',111),('getdistance',451),('isplayerteammate',False),
                          ('getactorvalue',1),('isdead',True),('haslos',False),('getfactionrank',-1)]:
            with self.subTest(key=key):
                e=Place();e.facts[NIV,key]=value
                if key=='getdistance':e.facts[PLAYER,key]=value
                self.assertFalse(e.run('T9Private',6))
        e=Place();e.move();e.facts[NIV,'getparentcell']=111
        self.assertTrue(e.run('T9Private',6))
        e.facts[NIV,'getworldspace']=0x1691D
        self.assertFalse(e.run('T9Private',6))

    def test_privacy_teammate_listener_and_cache(self):
        e=Place();e.people[62].append(123)
        for t in range(1,13):self.assertEqual(e.run('T9Private',t),t not in PRIV)
        self.assertEqual(len(e.scans),1)
        e.facts[123,'getsleepstate']=3;e.tick()
        self.assertTrue(e.run('T9Private',6))
        e.facts[123,'getsleepstate']=0;e.facts[123,'getdistance']=611
        e.facts[123,'isplayerteammate']=True;e.tick()
        self.assertFalse(e.run('T9Private',6))
        e.people={62:[],43:[NIV]};e.tick()
        self.assertTrue(e.run('T9Private',10))
        e.people={};e.tick()
        self.assertFalse(e.run('T9Private',10))

    def test_wood_cloak_ownership_and_real_placements(self):
        e=Place();self.assertFalse(e.site(1));self.assertFalse(e.site(3))
        e.keywords={0xFC1A3}
        self.assertFalse(e.site(1));self.assertFalse(e.site(3))
        e.facts['getfactionowner']=0xDB1
        self.assertTrue(e.site(1));self.assertTrue(e.site(3))
        e.stage(1);self.assertTrue(e.site(1))
        e.facts[0x71DFC,'isdisabled']=True;self.assertFalse(e.site(1))
        e.stage(3);self.assertTrue(e.site(3))
        e.facts[0xF0A19,'is3dloaded']=False;self.assertFalse(e.site(3))
        e.facts.update(isininterior=True,getparentcell=0x16A0F);e.keywords.clear()
        self.assertFalse(e.site(3))

    def test_rest_inn_road_and_night(self):
        e=Place();self.assertTrue(e.site(2));self.assertTrue(e.site(7));self.assertFalse(e.site(5))
        e.hour(23);self.assertTrue(e.site(5));e.hour(4);self.assertTrue(e.site(5))
        e.hour(5.02);self.assertFalse(e.site(5));e.hour(23)
        e.facts['isrunning']=True
        for t in (2,5,7):self.assertFalse(e.site(t))
        e=Place();e.move();self.assertFalse(e.site(2));self.assertFalse(e.site(7))
        e.facts.update(getobjectunderfeet=99);e.facts[99,'getbaseobject']=0x1C42F
        self.assertTrue(e.site(7));e.facts[99,'getbaseobject']=7;self.assertFalse(e.site(7))
        e.facts['getsitstate']=3;self.assertTrue(e.site(2))

    def test_whiterun_joint_return_and_reload(self):
        e=Place();e.move(0x1A26F);e.tick()
        self.assertFalse(e.site(4))
        e.facts.update(isininterior=True,getparentcell=0x165A3);e.tick()
        e.move(0x1A26F);e.tick();self.assertFalse(e.site(4))
        e.move();e.facts['isinlocation']=True;e.tick();self.assertFalse(e.s['t9LeftCity'])
        e.facts['isinlocation']=False;e.tick();self.assertTrue(e.s['t9LeftCity'])
        e.run('T9SitesInit');e.move(0x1A26F)
        e.facts[NIV,'is3dloaded']=False;e.tick();self.assertFalse(e.site(4))
        e.facts[NIV,'is3dloaded']=True;e.tick();self.assertTrue(e.site(4))
        e.run('T9SitesInit');e.move();self.assertTrue(e.site(4))
        e.facts[e.s['p6Siege'],'isrunning']=True;self.assertFalse(e.site(4))

    def test_no_credit_for_solo_return_or_waiting_or_first_contact(self):
        for key,val in [('getactorvalue',1),('isplayerteammate',False),('is3dloaded',False)]:
            e=Place();e.move();e.tick();e.move(0x1A26F)
            e.facts[NIV,key]=val;e.tick(8)
            e.facts[NIV,key]=not val;e.tick()
            self.assertFalse(e.site(4));self.assertFalse(e.s['t9Returned'])
        e=Place();e.facts['getstage']=10;e.move();e.tick()
        e.facts['getstage']=20;e.move(0x1A26F);e.tick()
        self.assertFalse(e.site(4))

    def test_shared_stroll_lease_expires_outside_current_conversation(self):
        e=Place();e.move();e.tick(2);self.assertFalse(e.site(8))
        e.facts[PLAYER,'getanimationvariablefloat']=65;e.tick(3);self.assertFalse(e.site(8))
        e.facts[NIV,'getanimationvariablefloat']=65;e.tick();self.assertFalse(e.site(8))
        e.tick();self.assertTrue(e.site(8))
        e.menu();e.s.update(t9Focus=8);e.tick(11);self.assertTrue(e.site(8))
        e.menu(False);self.assertFalse(e.site(8))
        e=Place();e.stage(8);e.run('T9SitesBreak');self.assertFalse(e.site(8))
        e=Place();e.stage(8);e.facts['getpositionx']=1250;self.assertFalse(e.site(8))
        e=Place();e.stage(8);e.facts['isrunning']=True;e.tick();self.assertFalse(e.site(8))

    def test_map_requires_later_quiet_lit_fire_no_house(self):
        e=Place();e.move();e.place(0x35F49,91);e.tick(3)
        self.assertFalse(e.site(12));e.s.update(r8Wedding=7,r8Authority=3,r8Node=29)
        e.menu();e.tick(3);self.assertFalse(e.site(12));e.menu(False)
        e.tick();self.assertFalse(e.site(12));e.tick();self.assertTrue(e.site(12))
        e.facts[91,'isdisabled']=True;self.assertFalse(e.site(12))
        e.facts.update(isininterior=True,getworldspace=None)
        self.assertFalse(e.site(12));e.place(0x35F4A,92);self.assertTrue(e.site(12))
        e.facts['isrunning']=True;self.assertFalse(e.site(12))
        e.s.update(r8Authority=5);e.tick();self.assertFalse(e.s['t9LaterVisit'])

    def test_both_stalls_require_goods_in_linked_selling_container(self):
        for idx,(_,seller,_,shop,chest,_,mark,closing) in enumerate(STALLS):
            with self.subTest(seller=seller):
                e=Place();e.stall(idx);self.assertTrue(e.site(9))
                e.goods.clear();self.assertFalse(e.site(9)) # The player still has every cheese.
                for food in range(0x64B31,0x64B37):
                    e.goods={food:1};self.assertTrue(e.site(9))
                e.hour(7.5);self.assertFalse(e.site(9))
                e.hour(closing+.02);self.assertFalse(e.site(9))
                e.hour(closing-.02);self.assertTrue(e.site(9))
                e.facts[shop,'getbuyselllist']=77;self.assertFalse(e.site(9))
                e.facts[shop,'getbuyselllist']=0x914F0
                for who,key in ((seller,'isdead'),(seller,'isincombat'),(seller,'getcurrentscene'),
                                (seller,'isplayerteammate'),(seller,'getdialoguetarget'),
                                (seller,'ishostiletoactor'),(chest,'isdisabled'),(mark,'isdisabled')):
                    e.facts[who,key]=True;self.assertFalse(e.site(9));e.facts.pop((who,key))
                for kind in ('getoffersservices','getvendorfaction','getvendorfactioncontainer'):
                    save=e.handlers[kind];e.handlers[kind]=lambda *_:None
                    self.assertFalse(e.site(9));e.handlers[kind]=save
                for key,value in (((seller,mark),500),((seller,PLAYER),200),((seller,NIV),300),((mark,PLAYER),850)):
                    pair=frozenset(key);old=e.dist[pair];e.dist[pair]=value
                    self.assertFalse(e.site(9));e.dist[pair]=old
                self.assertTrue(e.site(9))

    def test_markarth_initial_scene_and_live_shop_rules(self):
        e=Place();e.stall(1);shop=STALLS[1][3]
        e.facts[0xAF75F,'isrunning']=True;self.assertFalse(e.site(9))
        e.facts[0xAF75F,'isrunning']=False
        e.handlers['getstagedone']=lambda obj,stage:obj==0xAF75F and stage==100
        self.assertFalse(e.site(9))
        e.handlers['getstagedone']=lambda obj,stage:obj==0xAF75F and stage in (100,500)
        self.assertTrue(e.site(9))
        for field,value in [('isvendor',False),('isnotsellbuy',True),('getvendorradius',75),
                            ('getvendorstarthour',13),('getvendorendhour',12)]:
            old=e.facts.get((shop,field),False)
            e.facts[shop,field]=value;self.assertFalse(e.site(9));e.facts[shop,field]=old
        self.assertTrue(e.site(9))

    def test_trade_and_market_date_exclusion(self):
        e=Place();e.move(0x1A26F);self.assertFalse(e.site(9))
        e.stall(0);self.assertTrue(e.site(9))
        for key,val in [('r8Node',14),('r8Node',17),('r8Plan',25),('r8Active',36),('r8Idle',92)]:
            e.s[key]=val;self.assertFalse(e.site(9));e.s[key]=0
        e.run('T9SitesMenu','BarterMenu',True);e.run('T9SitesMenu','BarterMenu',False)
        e.run('T9SitesInit');self.assertFalse(e.site(9))
        e.move();e.tick();e.stall(0);self.assertTrue(e.site(9))

    def test_similar_subjects_are_cooldowns_never_unlocks(self):
        for t,id in ((1,129),(2,82),(2,124),(3,108),(4,1220),(4,1185),(5,67),(9,2092),
                     (10,1181),(10,2102),(11,67)):
            with self.subTest(topic=t,old_line=id):
                e=Place();e.stage(t);self.assertTrue(e.site(t))
                e.run('T9SitesHeard',id);self.assertFalse(e.site(t))
                e.run('T9SitesInit');e.s['clock']+=149;self.assertFalse(e.site(t))
                e.s['clock']+=1;self.assertTrue(e.site(t))
                e.run('T9SitesCommit',t);self.assertTrue(e.run('T9SitesHold',id))
                e.s['clock']+=150;self.assertFalse(e.run('T9SitesHold',id))
        e=Place();e.stage(4)
        e.s['d2TalkSlot']=220;self.assertFalse(e.site(4))
        e.s['d2TalkSlot']=0;e.s['request']=1185;self.assertFalse(e.site(4))
        e.run('T9SitesCommit',10)
        for key in (1182,1183,2103,2104,2037):self.assertFalse(e.run('T9SitesHold',key))

    def test_winning_profile_record_paths(self):
        with (ROOT/'qa/site_refs9.tsv').open(encoding='utf-8-sig') as f:
            refs={int(x['ID'],16):x for x in csv.DictReader(f,delimiter='\t')}
        def links(k):
            self.assertFalse(int(refs[k]['Flags'],16)&0x820,hex(k))
            return [int(n,16) for n in refs[k]['BaseOrTargets'].split()]
        self.assertEqual(refs[0xAF75F]['EditorID'],'MS01IntroWorldScene')
        self.assertEqual(refs[0x18B4B]['EditorID'],'MS01')
        self.assertIn('quest=018B4B var=::MarkarthMarket_var',refs[0x9437F]['Evidence'])
        for _,vendor,base,shop,chest,container,mark,end in STALLS:
            self.assertIn(f'begin=8 end={end} radius=256',refs[shop]['Evidence'])
            self.assertEqual(links(vendor),[base])
            self.assertIn(shop,links(base))
            self.assertEqual(links(shop),[0x914F0,chest,mark])
            self.assertEqual(links(chest),[container])
            self.assertIn(0x98E5F,links(container))
        self.assertIn(0x8CDEA,links(0x914F0))
        self.assertTrue({0x64B31,0x64B32}.issubset(links(0x98E5F)))
        for cheese in range(0x64B31,0x64B37):self.assertIn(0x8CDEA,links(cheese))
        self.assertEqual(links(0xF0A19),[0xF0A1A])
        self.assertEqual(links(0x71DFC),[0x71C47])
        self.assertEqual(links(0x05565C),[0x71C47])

if __name__=='__main__':unittest.main(verbosity=2)
