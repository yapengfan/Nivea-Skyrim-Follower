"""V0.3.0 site fixtures. Only engine observations are simulated, never the site function."""
from pathlib import Path
import csv, json, sys, unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'qa'))
from runtime import Engine

SITES = tuple(r['id'] for r in json.loads((ROOT / 'data/handoff/quest.json').read_text(encoding='utf-8'))['places'])
assert SITES == ('WH','WPOST','TRIP','DPOST','BEACH','RUIN','ROCK')
PLAYER, NIV = 0x14, 0x805
# WorldSpace, Cell, XYZ. Samples are rounded centroids of the winning NAVM triangles.
COAST = ((0x3C,0x8E97,24683,109547,-13811),(0x3C,0x8E98,23595,110123,-13813))
SAMPLES = {
    'WH': ((None,0x165A3,-432,-208,-320),(0x1A26F,0x1A274,27075,375,-1750)),
    'WPOST': ((None,0x1605E,-104,-1031,74),(0x1A26F,0x1A276,25435,-7608,-3341)),
    'TRIP': ((None,0x1605E,-104,-1030,73),(0x3C,0x8E97,24683,109547,-13811)),
    'DPOST': ((None,0x13A7F,1798,-468,0),(0x3C,0x8ED4,29394,102192,-13209)),
    'BEACH': COAST,
    'RUIN': ((0x3C,0x8F15,18219,91471,-11913),(0x3C,0x8F15,17685,92416,-11884)),
    'ROCK': COAST,
}
def at_site(e, site, backup=False):
    """Set companion and player native place observations. No progression, time or menu change."""
    if isinstance(site, int):
        if not 1 <= site <= 7: raise ValueError(site)
        site = SITES[site-1]
    world,cell,x,y,z = SAMPLES[site][int(backup)]
    facts = dict(getworldspace=world, getparentcell=cell, isininterior=world is None,
                 getpositionx=float(x), getpositiony=float(y), getpositionz=float(z),
                 getactualwaterlevel=-14000.0)
    for field in facts:
        for obj in (PLAYER, NIV): e.facts.pop((obj,field),None)
    e.facts.update(facts)
    return e

def visible(e):
    return {site for i,site in enumerate(SITES,1) if e.run('Q30Site',i)}

class Places30(unittest.TestCase):
    def test_all_sites_primary_and_alternates(self):
        e=Engine()
        for i,name in enumerate(SITES,1):
            for backup in (False,True):
                with self.subTest(place=name,alt=backup):
                    at_site(e,i,backup)
                    self.assertTrue(e.run('Q30Site',i))
                    if name=='TRIP':continue
                    target={'TRIP',name}
                    if name in ('BEACH','ROCK'):target.update(('BEACH','ROCK'))
                    if name=='WPOST' and backup:target.add('WH')
                    self.assertEqual(visible(e),target)

    def test_anchors_and_navmesh_samples(self):
        with (ROOT/'qa/site_refs30.tsv').open(encoding='utf-8-sig') as f:
            anchors={int(row['ID'],16):row for row in csv.DictReader(f,delimiter='\t')}
        self.assertEqual(len(anchors),79)
        self.assertEqual(sum(r['Kind']=='NAVM' for r in anchors.values()),29)
        self.assertEqual(anchors[0x1605E]['EditorID'],'WhiterunBanneredMare')
        self.assertEqual(anchors[0x13A7F]['EditorID'],'DawnstarWindpeakInn')
        for a,b in ((0x16072,0x1A6F4),(0x13D41,0x17636)):
            for orig,dest in ((a,b),(b,a)):self.assertIn(f'door -> {dest:06X}',anchors[orig]['Evidence'])
        samples={r['Site']:r for r in anchors.values() if r['Site']}
        samples.update({r['Site2']:dict(r,Coordinates=r['Coordinates2']) for r in anchors.values() if r['Site2']})
        self.assertEqual(len(samples),10)
        for key,r in samples.items():
            tag=key.split('-')[0]
            sample=tuple(map(int,r['Coordinates'].split()))
            for name in tag.split('/'):
                self.assertEqual(sample,SAMPLES[name][int(key.endswith('-alt'))][2:])
            if tag in ('RUIN','BEACH/ROCK'):
                self.assertIn('dry triangles=',r['Evidence'])

    def test_post_points_are_not_generic_inns(self):
        e=Engine()
        for tag in ('WPOST','DPOST'):
            at_site(e,tag)
            e.facts['getparentcell']=0xFFFF
            e.keywords.add(e.s['innTag'])
            self.assertEqual(visible(e),{'TRIP'})
            at_site(e,tag)
            e.facts[NIV,'getparentcell']=0xFFFF
            self.assertEqual(visible(e),{'TRIP'})
            at_site(e,tag,True)
            e.facts['getpositionz']+=850
            self.assertNotIn(tag,visible(e))
            at_site(e,tag,True)
            e.facts['getpositionx']-=1900
            self.assertNotIn(tag,visible(e))

    def test_region_and_water(self):
        e=Engine()
        for backup in (False,True):
            for who in (PLAYER,NIV):
                at_site(e,'BEACH',backup)
                e.facts[who,'isswimming']=True
                self.assertEqual(visible(e),{'TRIP'})
                e.facts.pop((who,'isswimming'))
                e.facts[who,'getpositionz']=-14001.0
                self.assertEqual(visible(e),{'TRIP'})
                at_site(e,'ROCK',backup)
                e.facts['getactualwaterlevel']=-13700.0
                self.assertEqual(visible(e),{'TRIP'})
                e.facts['getactualwaterlevel']=3.402823e38
                self.assertEqual(visible(e),{'BEACH','ROCK','TRIP'})
        for site in ('BEACH','ROCK','RUIN'):
            at_site(e,site)
            e.facts['getworldspace']=0x462D
            self.assertEqual(visible(e),{'TRIP'})
            at_site(e,site)
            e.facts[NIV,'getworldspace']=0x462D
            self.assertEqual(visible(e),{'TRIP'})
            at_site(e,site)
            e.facts['isininterior']=True
            self.assertEqual(visible(e),{'TRIP'})
            at_site(e,site)
            e.facts['getpositionz']+=1200
            self.assertEqual(visible(e),{'TRIP'})

    def test_actual_pedestal_and_harbour_are_not_destinations(self):
        e=Engine()
        for point in [(19638,92750,-11791),(19454,93217,-11527),(19349,92519,-11686),
                      (30808,106138,-13921),(27645,105855,-13798),(22418,112055,-13800)]:
            at_site(e,'RUIN')
            e.facts.update(zip(('getpositionx','getpositiony','getpositionz'),point))
            self.assertEqual(visible(e),{'TRIP'})
        for point in [(18336,91466,-11901),(17743,91358,-11937)]:
            e.facts.update(zip(('getpositionx','getpositiony','getpositionz'),point))
            self.assertIn('RUIN',visible(e))

    def test_pure_query_and_unknown_sites(self):
        e=Engine()
        for code in (-1,0,8,99):self.assertFalse(e.run('Q30Site',code))
        before=repr(e.s),repr(e.globals),repr(e.calls)
        for i in range(1,8):
            at_site(e,i)
            self.assertTrue(e.run('Q30Site',i))
        self.assertEqual((repr(e.s),repr(e.globals),repr(e.calls)),before)
        e.s['niv']=None
        self.assertFalse(visible(e))

if __name__=='__main__':unittest.main(verbosity=2)
