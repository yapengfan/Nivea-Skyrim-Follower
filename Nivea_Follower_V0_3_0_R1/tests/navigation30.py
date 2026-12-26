"""Read the shipped QUST and run the compiled controller. Skyrim UI and native API effects are fixtures."""
import hashlib, struct, unittest, json
from pathlib import Path
from zipfile import ZipFile
from q30trip import Walk, LOG, HERO
from story30 import plan, state
from places30 import at_site, SITES
from native30 import records, fields, Q30

ROOT=Path(__file__).resolve().parents[1]
QA=ROOT/'qa'
DATA=ROOT/'build/Data'
SAMPLES=json.loads((QA/'nav30_sites.json').read_text(encoding='utf8'))['sites']
SLOTS=(0x1A6F4,0x31805,0xC2EEB,None)
ROOMS=(0x1605E,0x13A7F)
EXPECTED={109:0,14:1,123:3,128:1,23:2,33:3,156:1,46:0}
NAMES=('WPOST','DPOST','RUIN','BEACH/ROCK')
DYNAMIC=-16777194 # FF000016, signed Papyrus Int
def sha(x):return hashlib.sha256(x).hexdigest()
def index(blob):return {i:(k,f,b,g) for k,i,f,b,g in records(blob)}
packed=(DATA/'NiveaFollower.esp').read_bytes()
rows=list(fields(index(packed)[Q30][2]))
def decode():
    anchors={};goals={};hide={};all_ids=[]
    for tag,d in rows:
        if tag=='QOBJ':
            idx=struct.unpack('<H',d)[0];all_ids.append(idx)
        elif tag=='QSTA':
            slot,flags=struct.unpack('<II',d)
            assert idx not in goals and flags==0
            goals[idx]=slot
        elif tag=='CTDA':
            zero,v,fun,cell,unused,run,player,x=struct.unpack('<IfIIIIIi',d)
            assert (zero,v,fun,unused,run,player,x)==(0,0.0,67,0,2,20,-1)
            assert idx in goals and idx not in hide
            hide[idx]=cell
        elif tag=='ALST':
            k=int.from_bytes(d,'little');anchors[k]=None
        elif tag=='ALFR':
            anchors[k]=int.from_bytes(d,'little')
    return all_ids,goals,hide,anchors
IDS,GOALS,HIDE,ANCHORS=decode()

class GuideWalk(Walk):
    """Native alias, world and temporary object responses. All decisions come from PEX."""
    def __init__(self):
        self.slots=dict(ANCHORS)
        self.ops=[];self.failure=None;self.history=[]
        self.origin=SAMPLES['RUIN']['position']
        super().__init__()
        self.coords(0xC2EEB,self.origin)
    def coords(self,obj,xyz,world=0x3C):
        self.facts[obj,'getworldspace']=world
        for key,v in zip('xyz',xyz):self.facts[obj,'getposition'+key]=float(v)
    def external(self,obj,fn,args):
        f=fn.lower()
        if obj==LOG and f=='getalias':
            assert args[0] in range(4)
            return None if self.failure=='noalias' else 500000+args[0]
        if isinstance(obj,int) and 500000<=obj<500004 and f in ('getreference','forcerefto','clear'):
            slot=obj-500000
            if f=='getreference':return self.slots[slot]
            self.ops.append((f,slot,*args))
            if f=='clear':
                assert slot==3 and self.slots[3]==DYNAMIC
                self.slots[slot]=None
            else:
                assert self.slots[slot] is None
                assert args[0]==(SLOTS[slot] if slot<3 else DYNAMIC)
                if self.failure!='bind':self.slots[slot]=args[0]
            return None
        if f=='placeatme':
            assert obj==HERO and args==[0x3B,1,False,False],(obj,args)
            self.ops.append((f,))
            if self.failure=='create':return None
            self.facts[DYNAMIC,'getbaseobject']=0x3B
            self.coords(DYNAMIC,[0,0,0],None)
            return DYNAMIC
        if f in ('moveto','disablenowait','delete'):
            assert obj==DYNAMIC
            self.ops.append((f,))
            if f=='moveto':
                assert args[0]==0xC2EEB and not args[-1]
                if self.failure!='move':self.coords(obj,[v+d for v,d in zip(self.origin,args[1:4])])
            else:
                assert self.slots[3]!=DYNAMIC
            return None
        if obj==LOG and f=='setobjectivedisplayed' and args[1] and args[0] in GOALS:
            self.history.append((args[0],self.slots[GOALS[args[0]]]))
        return super().external(obj,fn,args)
    def count(self,k):return sum(op[0]==k for op in self.ops)
    def marker(self,tracked=True):
        if not tracked or not self.objectives:return None
        goal=next(iter(self.objectives))
        if goal not in GOALS or self.facts.get('getparentcell')==HIDE.get(goal,-1):return None
        return self.slots[GOALS[goal]]
    def to_goal(self,goal):
        for _ in range(200):
            if self.objectives=={goal}:return
            self.advance(plan(0))
        raise AssertionError(goal)

class Navigation(unittest.TestCase):
    def test_original_delta(self):
        manifest=(QA/'v030/files.sha256').read_bytes()
        self.assertEqual(sha(manifest),'9b6372ed247f4cecff86afa0e08a8d6c2a71f4327595931ed9fe35bd21a9733e')
        base={k:h for h,k in (r.split('  ',1) for r in manifest.decode().splitlines())}
        with ZipFile(next((ROOT/'dist').glob('*Full.zip'))) as z:
            self.assertEqual(len(z.namelist()),1327)
            self.assertEqual(set(base),set(z.namelist()))
            self.assertEqual({n for n,h in base.items() if sha(z.read(n))!=h},{'NiveaFollower.esp','Scripts/NivD1Controller.pex'})
            self.assertEqual(z.read('NiveaFollower.esp'),packed)
        old=(QA/'v030/original.esp.bin').read_bytes()
        self.assertEqual(sha(old),base['NiveaFollower.esp'])
        a,b=index(old),index(packed)
        self.assertEqual(a.keys(),b.keys())
        self.assertEqual(len(a),1955) # TES4 and 1954 records
        self.assertEqual({i for i in a if a[i]!=b[i]},{Q30})
        original=list(fields(a[Q30][2]))
        stripped=[(t,d) for t,d in rows[:next(i for i,r in enumerate(rows) if r[0]=='ANAM')] if t not in ('QSTA','CTDA')]
        self.assertEqual(original,stripped+[('ANAM',bytes(4))])
    def test_target_binary(self):
        self.assertEqual(GOALS,EXPECTED)
        self.assertEqual(len(set(IDS)-GOALS.keys()),47)
        self.assertEqual(ANCHORS,dict(enumerate(SLOTS)))
        self.assertEqual(HIDE,{k:ROOMS[s] for k,s in EXPECTED.items() if s<2})
    def test_positions_match_actual_site_predicates(self):
        e=GuideWalk()
        for key,slot in EXPECTED.items():
            site='ROCK' if key==33 else 'BEACH' if slot==3 else NAMES[slot]
            at_site(e,site,slot<2)
            pt=SAMPLES[NAMES[slot]]['position']
            for k,x in zip('xyz',pt):e.facts['getposition'+k]=x
            self.assertTrue(e.run('Q30Site',SITES.index(site)+1),site)
    def test_four_complete_routes_and_restore(self):
        for j in range(4):
            e=GuideWalk()
            self.assertFalse(e.marker())
            for _ in range(200):
                if e.finished:break
                before=len(e.history)
                e.advance(plan(j))
                if len(e.history)>before:
                    idx,ref=e.history[-1]
                    self.assertEqual(ref,SLOTS[EXPECTED[idx]] or DYNAMIC)
                    self.assertEqual(e.run('Q30Wanted'),{0:2,1:4,2:6,3:7 if idx==33 else 5}[EXPECTED[idx]])
                    snap=state(e);e.reopen()
                    self.assertEqual(snap,state(e))
                    self.assertEqual(e.objectives,{idx})
                    self.assertIsNone(e.marker(False))
                    if e.facts['getparentcell']!=HIDE.get(idx):self.assertEqual(e.marker(),ref)
                if e.head()>33:self.assertIsNone(e.s['q30Beacon'])
            self.assertTrue(e.finished)
            self.assertEqual([k for k,v in e.history],list(EXPECTED))
            self.assertEqual(e.grants,1)
            self.assertFalse(e.objectives)
            self.assertEqual(e.ops,[('placeatme',),('moveto',),('forcerefto',3,DYNAMIC),('clear',3),('disablenowait',),('delete',)])
            e.reopen();self.assertIsNone(e.marker())
            self.assertIsNone(e.slots[3])
    def test_inn_suppression_and_early_post(self):
        e=GuideWalk()
        for goal in (109,14,128,156,46):
            e.to_goal(goal)
            s=GOALS[goal]
            e.walk(NAMES[s])
            self.assertIsNone(e.marker())
            if goal in (14,46):self.assertEqual(e.gate(),601 if goal==14 else 602)
            e.walk(NAMES[1-s]);self.assertEqual(e.marker(),SLOTS[s])
            e.walk(NAMES[s],True);self.assertEqual(e.marker(),SLOTS[s])
    def test_legacy_missing_alias_recovery(self):
        e=GuideWalk();e.slots=dict.fromkeys(ANCHORS)
        for k in (109,14,23):
            e.to_goal(k);s=GOALS[k]
            self.assertEqual(e.slots[s],SLOTS[s])
            e.slots[s]=None;e.reopen()
            self.assertEqual(e.slots[s],SLOTS[s])
    def test_dynamic_restore_without_duplication(self):
        e=GuideWalk();e.to_goal(123)
        for k,x in zip('xyz',SAMPLES['BEACH/ROCK']['position']):
            self.assertAlmostEqual(e.facts[DYNAMIC,'getposition'+k],x,places=2)
        for i in range(4):
            e.slots[3]=None
            e.reopen()
            self.assertEqual(e.marker(),DYNAMIC)
        e.to_goal(33);self.assertEqual(e.marker(),DYNAMIC)
        self.assertEqual(e.count('placeatme'),1)
    def test_missing_alias_keeps_story_playable(self):
        e=GuideWalk();e.failure='noalias'
        e.to_goal(123);self.assertIsNone(e.marker())
        e.to_goal(156);self.assertFalse(e.ops)
    def test_failed_creation_and_recovery(self):
        e=GuideWalk();e.failure='create';e.to_goal(123)
        self.assertIsNone(e.marker());self.assertIsNone(e.s['q30Beacon'])
        e.failure=None;e.reopen();self.assertEqual(e.marker(),DYNAMIC)
    def test_failed_position_suppresses_bad_arrow(self):
        e=GuideWalk();e.failure='move';e.to_goal(123)
        self.assertIsNone(e.marker());self.assertIsNone(e.s['q30Beacon'])
        self.assertEqual(e.ops,[('placeatme',),('moveto',),('disablenowait',),('delete',)])
    def test_failed_binding_and_recovery(self):
        e=GuideWalk();e.failure='bind';e.to_goal(123)
        self.assertIsNone(e.marker());e.failure=None;e.reopen()
        self.assertEqual(e.marker(),DYNAMIC);self.assertEqual(e.count('placeatme'),1)
    def test_external_reference_never_mutated(self):
        e=GuideWalk()
        e.slots[3]=0x31805;e.run('Q30Guide',123)
        self.assertFalse(e.ops)
        e.slots[3]=None
        for ref,base in ((0x31805,0x3B),(DYNAMIC,0x1234)):
            e.s['q30Beacon']=ref;e.facts[ref,'getbaseobject']=base
            e.run('Q30RetireBeacon')
            self.assertFalse(e.ops)

if __name__=='__main__':unittest.main(verbosity=2)
