"""Offline N8 checks. Run tests/n8native.py [--mo D:/.../MO2] after building.
Mock only engine state and observe the production controller bytecode.
"""
import sys,unittest,argparse,hashlib,struct
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'qa'),str(ROOT/'r1/vendor')]
import runtime as vm
from r8native import (COURT,WED,FIN,BREAK,native,BASE,OWNER,HOUSES,VOW,
                       VOW_TOPIC,bindings,FALLBACK,records,fields,I,U,group,identity,cond)

NIV, HERO, OTHER, TEMPLE = 0x805,0x14,0xA2C94,0x2264E
MARRIED, CANDIDATE, EXCLUDE = 0xC6472,0x19809,0x47A01
PURCHASE, PARENT = 0xA7B33,0x42B0
MO=None

class Game(vm.Engine):
    def __init__(self):
        super().__init__()
        self.groups=set()
        self.live={COURT}
        self.facts["getrelationshiprank"]=3
        self.done=defaultdict(set)
        self.alias={}
        self.writes=[]
        self.handlers.update(
            isrunning=lambda q:q in self.live,
            getstage=lambda q:max(self.done[q],default=0),
            getstagedone=lambda q,n:n in self.done[q],
            getalias=lambda q,n:(q,n),
            getactorreference=lambda a:self.alias.get(a),
            getlocation=lambda a:self.alias.get(a),
            isinfaction=lambda a,f:(a,f) in self.groups,
            addtofaction=lambda a,f:self.write(a,f,True),
            removefromfaction=lambda a,f:self.write(a,f,False))
        self.s.update(b6Level=3,clock=1000)
        self.sync()
    def write(self,a,f,adding):
        assert (a,f)==(NIV,CANDIDATE),(a,f)
        self.writes.append(adding)
        (self.groups.add if adding else self.groups.remove)((a,f))
    def sync(self):
        self.run('R8Sync')
        return self.s['r8Authority']
    def plan(self):
        self.s.update(r8Accepted=True,r8Node=26,r8Origin=1)
        return self.sync()
    def register(self):
        self.plan()
        self.alias[COURT,0]=NIV
        self.done[COURT].update([5,10,20])
        return self.sync()
    def book(self):
        self.register()
        self.done[COURT].add(30)
        self.live.add(WED)
        self.alias[WED,0]=NIV
        self.done[WED]={0}
        self.run('N8Stage',WED,0)
        return self.sync()
    def stage(self,n):
        self.done[WED].add(n)
        self.run('N8Stage',WED,n)
        return self.sync()
    def marry(self):
        self.live.discard(COURT)
        self.done[WED].update([100,500])
        self.live.add(FIN)
        self.alias[FIN,0]=NIV
        self.groups.update([(NIV,MARRIED),(HERO,MARRIED)])
        return self.sync()
    def fail(self):
        self.stage(150)
        self.stage(200)
        self.live.discard(WED)
        self.done[WED].add(500)
        self.live.add(BREAK)
        self.alias[BREAK,0]=NIV
        self.done[COURT].add(250)
        return self.sync()

class Native(unittest.TestCase):
    def test_retract_only_added_candidate(self):
        for existing in (True,False):
            e=Game()
            if existing:e.groups.add((NIV,CANDIDATE))
            self.assertEqual(e.sync(),1)
            self.assertEqual(e.plan(),1)
            self.assertIn((NIV,CANDIDATE),e.groups)
            self.assertEqual(e.globals[0x3800],1)
            e.run('N8Init')
            e.sync()
            e.s['r8Node']=24
            self.assertEqual(e.sync(),1)
            self.assertEqual(e.globals[0x3800],0)
            self.assertEqual((NIV,CANDIDATE) in e.groups,existing)
            self.assertEqual(e.writes,[] if existing else [True,False])

    def test_registration_booking_ceremony(self):
        e=Game()
        self.assertEqual(e.register(),0)
        self.assertFalse(e.globals[0x3800])
        self.assertFalse(e.run('R8Guard',57))
        self.assertEqual(e.book(),2)
        self.assertEqual(e.s['r8Booking'],1)
        self.assertEqual(e.s['r8Node'],28)
        self.assertEqual(e.stage(20),2)
        self.assertEqual(e.stage(100),0)
        self.assertFalse(e.s['r8Wedding'])
        self.assertEqual(e.marry(),3)
        self.assertFalse(e.s['r8Legacy'])
        self.assertEqual(e.s['r8Node'],29)
        self.assertEqual(e.writes,[True])
        e.run('N8Init')
        e.sync()
        self.assertEqual(e.s['r8Booking'],1)

    def test_old_couple_and_missing_evidence(self):
        e=Game()
        self.assertEqual(e.marry(),3)
        self.assertTrue(e.s['r8Legacy'])
        self.assertEqual(e.s['r8Node'],36)
        e.groups.remove((HERO,MARRIED))
        self.assertEqual(e.sync(),0)
        e.groups.add((HERO,MARRIED))
        e.alias[FIN,0]=None
        self.assertEqual(e.sync(),0)
        e.alias[FIN,0]=NIV
        e.done[FIN].add(200)
        self.assertEqual(e.sync(),0)

    def test_other_spouse_and_booking_freeze(self):
        for quest in OWNER:
            e=Game()
            e.live.add(quest)
            e.alias[quest,0]=OTHER
            self.assertEqual(e.plan(),5)
            self.assertFalse(e.writes)
        e=Game()
        e.groups.add((NIV,EXCLUDE))
        self.assertEqual(e.plan(),5)
        e=Game()
        e.facts[NIV,'isdead']=True
        self.assertEqual(e.plan(),0)
        self.assertFalse(e.writes)
        e=Game()
        e.live.discard(COURT)
        self.assertEqual(e.plan(),0)

    def test_relationship_and_authority_must_agree(self):
        e=Game()
        e.facts['getrelationshiprank']=0
        self.assertEqual(e.plan(),0)
        e.facts['getrelationshiprank']=3
        e.facts['ishostiletoactor']=True
        self.assertEqual(e.plan(),0)
        e=Game()
        e.book()
        e.marry()
        e.done[WED].add(200)
        self.assertEqual(e.sync(),0)

    def test_unknown_not_missed(self):
        e=Game()
        e.book()
        e.live.discard(WED)
        self.assertEqual(e.sync(),0)
        self.assertEqual(e.s['r8Failure'],0)
        e.live.add(WED)
        self.assertEqual(e.stage(500),0)
        self.assertEqual(e.s['r8Failure'],0)

    def test_neutral_failure_retry_and_second_booking(self):
        e=Game()
        e.book()
        e.stage(20)
        self.assertEqual(e.fail(),4)
        self.assertEqual(e.s['r8Failure'],61)
        self.assertTrue(e.run('N8CanRetry'))
        self.assertFalse(e.globals.get(0x3801))
        e.s['r8Node']=26
        self.assertEqual(e.sync(),4)
        self.assertTrue(e.globals[0x3801])
        e.done[BREAK].add(100)
        e.live.discard(BREAK)
        self.assertEqual(e.sync(),0)
        self.assertFalse(e.globals[0x3801])
        self.assertEqual(e.book(),2)
        self.assertEqual(e.s['r8Booking'],2)
        self.assertFalse(e.s['n8Failed'])

    def test_absence_needs_witness_same_wedding_and_timeout(self):
        for together,passed,admitted,want in [(False,True,False,60),(False,False,False,61),
                                                (True,True,False,61),(False,True,True,61)]:
            e=Game()
            e.book()
            e.facts[NIV,'getcurrentlocation']=TEMPLE
            if together:e.facts[HERO,'getcurrentlocation']=TEMPLE
            e.stage(10)
            if admitted:e.stage(20)
            if passed:e.facts['getcurrentgametime']+=1
            self.assertEqual(e.fail(),4)
            self.assertEqual(e.s['r8Failure'],want)
            e.run('N8Init')
            self.assertEqual(e.run('N8MissKnown'),want==60)
            e.alias[BREAK,0]=OTHER
            self.assertFalse(e.run('N8CanRetry'))

    def test_housing_ownership_safety(self):
        e=Game()
        e.marry()
        e.facts.update(getcurrentlocation=TEMPLE)
        self.assertFalse(e.run('N8Settling'))
        e.done[PURCHASE].add(10)
        e.sync()
        self.assertTrue(e.globals[0x3802])
        self.assertTrue(e.run('N8Settling'))
        e.groups.add((HERO,PARENT))
        e.sync()
        self.assertFalse(e.globals[0x3802])
        e.groups.remove((HERO,PARENT))
        e.done[FIN].add(10)
        e.sync()
        self.assertFalse(e.globals[0x3802])
        self.assertFalse(e.run('N8Settling'))
        for alias,location in enumerate((0x1F86F,0x1F313,0x20555,0x20098,0x5E0FD),4):
            e.facts['getcurrentlocation']=location
            self.assertFalse(e.run('N8Home'))
            e.alias[FIN,alias]=NIV
            self.assertTrue(e.run('N8Home'))
            e.facts[NIV,'getparentcell']=777
            self.assertFalse(e.run('N8Home'))
            del e.facts[NIV,'getparentcell']
            del e.alias[FIN,alias]
        self.assertTrue(e.run('N8Ring'))
        e.facts['getitemcount']=0
        self.assertFalse(e.run('N8Ring'))

    def test_bindings_and_voice_files(self):
        g,v=native(MO)
        self.assertEqual((g,v),native())
        self.assertEqual(len(v),10)
        self.assertEqual(v[FALLBACK],'NV_R01_IDO')
        self.assertNotIn('NV_R01_STILL',v.values())
        for path,key in v.items():
            self.assertIn('/Niv02Voice/',path)
            from zipfile import ZipFile
            from csv import DictReader
            with (ROOT/'baseline/baseline/voice/fuz-check.tsv').open(encoding='utf-8-sig') as f:
                known={r['LineID']:r['FuzSHA256'] for r in DictReader(f,delimiter='\t')}
            with ZipFile(next((ROOT/'dist').glob('*Full.zip'))) as z:audio=z.read(path)
            self.assertEqual(audio[:4],b'FUZE')
            self.assertEqual(hashlib.sha256(audio).hexdigest(),known[key])
        rec={i:(k,d,p) for k,i,_,d,p in records(b''.join(group(k,b) for k,b in g.items()))}
        self.assertEqual([i for i in rec if i<BASE],[VOW])
        self.assertEqual(list(fields(rec[VOW][1])),VOW_TOPIC+[('TIFC',U(2))])
        refs=bindings()
        for n in range(9):
            fid=BASE+0x40+n
            tag,d,p=rec[fid]
            self.assertEqual(tag,'INFO')
            self.assertEqual(I(p[-1][0]),(BASE+0x20+n) if n else VOW)
            self.assertEqual([b for a,b in fields(d)if a=='CTDA'][:3],list(map(cond,identity)))
            self.assertEqual(dict(fields(d)).get('VMAD'),refs.get(([0,0x74DE3,0x74316,0x2E11A]+[x[3] for x in HOUSES])[n]))
            if n>=4:
                self.assertEqual(dict(fields(d))['CIS2'],('::'+HOUSES[n-4][0]+'HouseVar_var\0').encode())
            if n==3:
                self.assertEqual([I(x)for k,x in fields(d) if k=='TCLT'],list(range(BASE+0x24,BASE+0x29)))
        self.assertFalse(any(x[0]=='callmethod' and x[1].lower() in {'setstage','forcerefto','setrelationshiprank','dismissfollower'} for (_,fn),body in vm.C.funcs.items() if fn.startswith('N8') for x in body['code']))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--mo',type=Path)
    MO=parser.parse_args().mo
    print('NivD1Controller.pex',hashlib.sha256((vm.DATA/'Scripts/NivD1Controller.pex').read_bytes()).hexdigest())
    unittest.main(argv=[sys.argv[0]],verbosity=2)
