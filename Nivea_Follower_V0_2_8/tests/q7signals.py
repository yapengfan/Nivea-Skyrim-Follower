"""Event-to-offer PEX replays. Native game signals and prior memories are fixtures."""
from pathlib import Path
import sys, unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'qa'),str(ROOT/'src')]
from runtime import Engine
from d2 import FOLLOW, REPLY, STAGE
ENTRIES = [n for n in range(1,111) if n not in REPLY]

def replay(n):
    e = Engine()
    r,s,f = e.run,e.s,e.facts
    s['clock'] = 300
    s['b6Level'] = STAGE[n]
    if n in FOLLOW:r('D2Stamp', FOLLOW[n], 7)
    f.update(isrunning=False, getitemcount=0, getstage=0, findallreferencesofformtype=[0x805,0x14])
    f[0x807,'getstage'] = 20
    inventory, sites, dist, aliases, props, factions = {}, set(), {}, {}, set(), set()
    e.handlers.update(getitemcount=lambda a,k:inventory.get(k,0),
        isinlocation=lambda a,k:k in sites,
        isinfaction=lambda a,k:k in factions, getdistance=lambda a,b:dist.get(b,180),
        getaliasbyid=lambda a,k:aliases.get((a,k)),getactorreference=lambda x:x,
        findclosestreferenceoftypefromref=lambda g,k,center,radius:k+3000000 if k in props else None,
        getbaseobject=lambda a:a-3000000 if a and a>3000000 else a,
        isequipped=lambda a,k:k in inventory)
    def cell(room,world=None):
        f.update(getparentcell=room,getworldspace=world,isininterior=world is None)
    def stage(q,v):
        f[q,'getstage']=v
        r('Q7Stage',q,v)
    def talk(a):
        f['getdialoguetarget']=a
        r('Q7Menu','Dialogue Menu',True)
    def finish():
        f['getcurrentrealtime']+=10
        f['getdialoguetarget']=None
        r('Q7Menu','Dialogue Menu',False)
    def tick(delta=2):
        s['clock']+=delta
        r('Q7Tick')
    def combat():
        f['isincombat']=True
        tick()
        f['isincombat']=False
    def loot(k,source=None):
        inventory[k]=1
        r('Q7Loot',k,1,None,source)
    def money():
        loot(15)
    if n==1:
        cell(0x371DD); loot(0xDF202,900)
    elif n==2:
        f[0x2610C,'getstage']=65
        combat()
        stage(0x2610C,90)
        f[0x2610C,'isrunning']=True
        aliases[0x2610C,39]=777
        dist[0xD907D]=1100
    elif n in (3,6,7):
        f['findallreferenceswithkeyword']=[899]
        f[899,'isdead']=True
        r('Q7Soul',1.0)
    elif n==8:
        cell(901,0x3C)
        e.handlers['findclosestreferenceoftypefromref']=lambda g,k,center,radius:loc if k==0x23DD0 else None
        e.handlers['getbaseobject']=lambda a:0x23DD0
        for loc in (901,902,903):
            f[loc,'getpositionz']=11000.0+(loc-901)*500
            tick(6)
    elif n==11:
        cell(900,0x3C)
        f[0x2F7B7,'isplaying']=True; f[0x242BA,'getstage']=130
        r('Q7Shout',0x2F7BA)
        stage(0x242BA,140)
        f[0x2F7B7,'isplaying']=False
    elif n==12:
        cell(0x152AA)
        f[0x242BA,'getstage']=180
        r('Q7Read',0x3031F)
    elif n==15:
        cell(900,0x3C)
        f[0x32DA3,'isplaying']=True
        tick(); tick()
        f[0x32DA3,'isplaying']=False; f[0x32D9F,'isdead']=True
        stage(0x32926,160)
    elif n==18:
        cell(901,0x35699)
        stage(0x36192,180);stage(0x36192,185);stage(0x36192,200)
    elif n==19:
        cell(0x161EB); stage(0x36192,230)
        f[0x16FA7,'isplaying']=True;tick()
        f[0x16FA7,'isplaying']=False;stage(0x36192,280)
    elif n==20:
        cell(901,0x3C);props.add(0x9700F)
        r('Q7Shout',0x3CD34);stage(0x2D515,90)
    elif n==21:
        sites.add(0x192BB);talk(0x3C57D);finish();sites.clear()
    elif n==24:
        cell(0x2D4E3);loot(0x2D513);f['getpositionx']=420
    elif n==25:
        cell(901,0x3C);sites.add(0x192BB)
        stage(0x36193,20);stage(0x36193,100);combat();stage(0x36193,220)
    elif n==26:
        cell(905,0x46033);stage(0x44C56,200);stage(0x46EF0,10)
    elif n==27:
        cell(905,0x46033);stage(0x46EF0,55);r('Q7Away')
        stage(0x46EF0,100);stage(0x46EF2,200);stage(0x46EF3,5)
        cell(901,0x3C)
    elif n==30:
        f.update(getsitstate=3,getcurrentgametime=10.9)
    elif n==31:
        cell(902,0x1A26F);tick();cell(900,0x3C)
    elif n==32:
        props.add(0x3171C);tick(6);tick(6)
    elif n in (35,36):
        f[888,'isdead']=True;e.keywords.add(0x35D59)
        e.handlers['getactorvalue']=lambda a,k: 350 if k=='CarryWeight' else 0
        loot(0x3ADA4 if n==35 else 0x3ADA3,888)
    elif n==39:
        cell(902,0x3C);r('Q7Shout',0x2F7BA);f['getpositionx']=540
    elif n==40:
        cell(902,0x3C);s['wet']=10;f['getclassification']=2;r('Q7Shout',0x3CD34);f['getclassification']=0
    elif n in (41,57,68):
        cell(901,0x3C)
        if n==68:r('D2Stamp',41,7)
        q=0x9D5A0 if n==57 else 0x105173
        aliases[q,16]=701;aliases[q,17 if n==57 else 34]=702
        f[q,'isrunning']=True;f[701,'isrunning']=True;f[702,'isrunning']=True
        tick();dist[701]=1650;dist[702]=1500
        e.handlers['getdistance']=lambda a,b:150 if a==702 else dist.get(b,180)
        tick(6)
    elif n in (44,49,50,75):
        cell(901,0x3C); tick();cell(801)
        props.update({0x33761,0x4C3C8,0x2F239,0x31941,0x1F24A})
        if n==49:
            e.keywords.add(0xFC1A3)
            f['getfactionowner']=0xDB1
    elif n==45:
        cell(901,0x3C); props.add(0x3AF9D)
        f[0x14,'isrunning']=True
    elif n==46:
        cell(901,0x1691D);sites.add(0x18A57)
        e.globals[0x23A43]=1;f[0x96E71,'isrunning']=True
        combat();stage(0xD1444,340);stage(0x29940,255)
        sites.clear();cell(903,0x3C)
    elif n in (51,54,60,70):
        side=2 if n==54 else 1
        q=0xD517A if side==1 else 0xE2D29
        cell(0x213A0 if side==1 else 0x1677C)
        f[q,'isrunning']=True; talk(0x198BA if side==1 else 0x1B133)
        stage(q,200);e.globals[0x23A43]=side;finish()
        cell(902,0x3C)
        if n in (60,70):
            cell(0x2954C);loot(0xDA750,0xE8CAE);cell(901,0x3C)
            if n==70:
                cell(0x1677C);r('Q7Give',0xDA750,1,None,0x1B131)
                e.globals[0x23A43]=2;inventory.clear();cell(902,0x1691D)
    elif n in (63,64):
        q=0xD517A if n==63 else 0xE2D29
        sites.add(0x19181);aliases[0xE2D29,1]=778
        f[q,'isrunning']=True;f[q,'getstage']=1;combat();stage(q,100)
    elif n==65:
        cell(0x165A3);e.globals[0x23A43]=2;f[0xD661C,'isrunning']=True
        stage(0xD661C,10);r('Q7Give',0x13983,1,None,0x1A677)
        stage(0xD661C,20);loot(0x13983);stage(0xD661C,50);cell(902,0x1A26F)
    elif n==66:
        cell(901,0x3C);f[0x96E71,'isrunning']=True;f[0x954E1,'isrunning']=True
        e.globals[0x23A43]=1;combat();stage(0x96E71,9000)
        cell(900,0x1A26F);f[0x954E1,'isrunning']=False
    elif n==67:
        cell(0x165A3);e.globals[0x23A43]=2;f[0x20FA1,'isplaying']=True;tick()
        cell(900,0x1A26F);f[0x20FA1,'isplaying']=False
    elif n==69:
        cell(901,0x3C);q=0x5E93E;f[q,'isrunning']=True
        aliases[q,16]=700;aliases[q,17]=701
        f[700,'isincombat']=f[701,'isincombat']=f[700,'ishostiletoactor']=True
        tick();f[700,'isincombat']=False;f[700,'isdead']=True;f[701,'isincombat']=False
    elif n==71:
        cell(0x1380E);f[0x1F251,'getstage']=50
        r('Q7Ward',0x1C1A1,0x9152C);stage(0x1F251,200)
    elif n==74:
        f[700,'ishostiletoactor']=True;f['isincombat']=True
        r('Q7Ward',700,0x12FD0);f['isincombat']=False
    elif n==76:
        f[0x53511,'getstage']=125;talk(0x198CB);stage(0x53511,135);finish()
    elif n in (79,80):
        cell(0x16A04);stage(0x53511,150);f[0x5351E,'isplaying']=True
        tick();tick();stage(0x53511,175);f[0x5351E,'isplaying']=False
        cell(902,0x37EDF)
    elif n==81:
        sites.add(0x76F3A);f[0x1F258,'getstage']=200;factions.add(0x103372);inventory[0x7C932]=1
    elif n in (84,100,102,110):
        task,who,form,pre,post={84:(0x4B2D9,0x1A683,0x9F25C,30,40),102:(0x4B2D9,0x1A697,0x13955,40,50),100:(0x266F1,0x1C1A1,0x26C31,10,200),110:(0xD9431,0x198CC,0xDABA7,40,200)}[n]
        sites.add(0x76F3A);stage(task,pre);loot(form)
        if n==100:stage(task,20)
        talk(who);r('Q7Give',form,1,None,who);inventory.clear();stage(task,post);finish()
        if n==102:stage(task,100);dist[who]=820
    elif n==87:
        cell(0x165B5);factions.update({0x1070DD,0x48362});stage(0x1CEF6,200)
        f['findallreferencesofformtype']=[706,707]
    elif n==90:
        cell(0x16BD9);f[0x1F326,'isrunning']=True;tick()
        f[0x4D110,'isplaying']=True;f[0xA0306,'getcurrentdestructionstage']=3;tick()
        f[0x4D110,'isplaying']=False;cell(902,0x3C)
    elif n==93:
        factions.add(0x1BDB3);stage(0x1EA51,200);inventory[0xD2844]=1
    elif n==96:
        stage(0x934FB,40);talk(0x4BCC5);money();stage(0x934FB,200);finish();dist[0x4BCC5]=1300
    elif n==99:
        cell(901,0x3C);stage(0x1F251,20);r('Q7Spell',0x43323);stage(0x1F251,30)
    elif n==101:
        cell(902,0x1A26F)
    elif n==103:
        cell(0x165B5);f[0xBC0BD,'isrunning']=True;f[0xBC0BE,'isplaying']=True
        f[0x1A6D6,'isincombat']=f[0x1A6DA,'isincombat']=True;tick()
        f[0xBC0BE,'isplaying']=f[0x1A6D6,'isincombat']=f[0x1A6DA,'isincombat']=False
    elif n==104:
        cell(901,0x3C);sites.add(0x18E32);stage(0x2154E,40);tick()
        e.globals[0x5247C]=1;tick();sites.clear();dist[0x25D92]=4800
    elif n==105:
        cell(0x16BCF);loot(0x19958);talk(0x1DA41);inventory.clear()
        r('Q7Give',0x19958,1,None,0x1DA41);money();finish()
    elif n==106:
        cell(0x16BCF);e.keywords.add(0x10CD09);talk(0xB882A);finish()
        r('Q7Menu','BarterMenu',True);r('Q7Give',899,1,None,905)
        r('Q7Menu','BarterMenu',False);dist[0xB882A]=920
    elif n==107:
        stage(0x1EA4F,10);talk(0x1A6B2);stage(0x1EA4F,50);finish();dist[0x1A6B2]=920
    elif n==108:
        q=0x1EA5A;f[q,'isrunning']=True;aliases[q,3]=880;aliases[q,2]=881
        factions.add(0x1BDB3);stage(q,20);talk(880);money();stage(q,30);finish();dist[880]=1400
    elif n==109:
        cell(901,0x37EDF);f[0x6C0EB,'isplaying']=True;f[0x1037D4,'isdisabled']=True
        tick();f[0x1037D4,'isdisabled']=False;tick();f[0x6C0EB,'isplaying']=False
    tick()
    return e

class QuestSignals(unittest.TestCase):
    def test_tower_preemption(self):
        e=replay(2)
        e.facts['findallreferenceswithkeyword']=[890]
        e.facts[890,'isdead']=True
        e.run('Q7Soul',1.0)
        self.assertFalse(e.run('Q7Valid',3))
        e.run('D2Stamp',2,11)
        e.run('Q7Confirm',2)
        self.assertFalse(e.s['q7SeenSoul'])
        e.s['clock']+=200
        e.run('Q7Soul',1.0)
        self.assertFalse(e.run('Q7Valid',3))
        e.facts['findallreferenceswithkeyword']=[891]
        e.facts[891,'isdead']=True
        e.run('Q7Soul',1.0)
        self.assertTrue(e.run('Q7Valid',3))
        e.run('Q7Tick')
        self.assertIn(1003,e.calls)
        e.run('D2Stamp',3,11)
        e.run('Q7Confirm',3)
        self.assertTrue(e.s['q7SeenSoul'])

    def test_other_inn_after_empty_dining_room(self):
        e=Engine()
        e.s['b6Level']=2
        e.run('D2Stamp',48,7)
        e.facts['isrunning']=False
        e.run('Q7Tick')
        e.facts['getparentcell']=810
        e.run('Q7Tick')
        self.assertFalse(e.run('Q7Valid',50))
        e.s['clock']+=215
        e.facts.update(getparentcell=920,isininterior=False)
        e.run('Q7Tick')
        e.handlers['findclosestreferenceoftypefromref']=lambda g,k,who,radius:k if k in (0x2F239,0x31941) else None
        e.handlers['getbaseobject']=lambda ref:ref
        e.facts.update(getparentcell=811,isininterior=True)
        e.run('Q7Tick')
        self.assertTrue(e.run('Q7Valid',50))
        self.assertIn(1050,e.calls)

    def test_axe_needs_both_transfers(self):
        for give,receive,late,ok in [(False,True,False,False),(True,False,False,False),(True,True,True,True)]:
            e=Engine()
            e.s['clock']=30
            e.facts['getparentcell']=0x165A3
            e.globals[0x23A43]=2
            e.facts[0xD661C,'isrunning']=True
            if give:e.run('Q7Give',0x13983,1,None,0x1A677)
            e.run('Q7Stage',0xD661C,20)
            if receive and not late:e.run('Q7Loot',0x13983,1,None,None)
            e.facts[0xD661C,'getstage']=50
            e.run('Q7Stage',0xD661C,50)
            if receive and late:e.run('Q7Loot',0x13983,1,None,None)
            e.facts['getparentcell']=800
            self.assertEqual(bool(e.run('Q7Valid',65)),ok)
    def test_no_backfill(self):
        e=Engine()
        e.s['b6Level']=3
        for key in (0x2610C,0x36192,0xD1444,0x29940,0x53511,0x1F251,0x934FB):
            e.facts[key,'getstage']=300
        e.run('Restore')
        e.run('Q7Tick')
        for n in (2,18,19,46,71,76,96):
            self.assertFalse(e.run('Q7Valid',n),n)
    def check_replay(self,n):
        e=replay(n)
        self.assertTrue(e.run('Q7Valid',n),f'{n} invalid; pending {e.s["q7Pending"]}')
        if n==30:self.assertEqual(e.s['d2TalkSlot'],n)
        else:self.assertIn(n+1000,e.calls)
        e.facts['isincombat']=True
        self.assertFalse(e.run('Q7Valid',n))
        e.facts['isincombat']=False
        e.facts['isplayerteammate']=False
        self.assertFalse(e.run('Q7Valid',n))
        e.facts['isplayerteammate']=True
        e.s['clock']+=2500
        self.assertFalse(e.run('Q7Valid',n))
for number in ENTRIES:
    setattr(QuestSignals,f'test_d2_{number:03d}',lambda self,n=number:self.check_replay(n))
if __name__=='__main__':
    unittest.main()
