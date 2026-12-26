"""Production sensor fixtures through selection, generated INFO, commit and both answers."""
from pathlib import Path
import sys, unittest, json, copy, io
from unittest.mock import patch
from check_d2 import *
sys.path.insert(0,str(ROOT/'tests'))
import q7signals as q
import s7social as social

def exercise(e,n):
    g=copy.deepcopy(e)
    g.run('BondSync')
    if n in TALK:
        g.run('Manual')
        g.facts['getdialoguetarget']=0x805
        g.menus.add('Dialogue Menu')
        g.run('OnMenuOpen','Dialogue Menu')
        require(g.globals[0xc02]==tag(n),('manual',n,g.globals.get(0xc02)))
    else:
        g.run('Refresh')
        require(g.globals[0xc03]==tag(n),('idle',n,g.s['request'],g.globals.get(0xc03),g.run('Safe'),g.run('Music'),g.s['nextBark']))
    require(g.globals.get(0xc06,0)>=STAGE[n],('stage',n))
    play(g,n)
    require(g.run('D2Heard',n)>0,('unconfirmed',n))
    heard=[n]
    if n in OPEN:
        for a in OPEN[n]:
            x=copy.deepcopy(g)
            if n not in TALK:
                x.facts['getdialoguetarget']=0x805
                x.menus.add('Dialogue Menu')
                x.run('OnMenuOpen','Dialogue Menu')
            require(x.globals[0xc04]==tag(n),('reply gate',n,a))
            play(x,a)
            require(x.run('D2Heard',a)>0 and x.globals[0xc04]==0,('answer',a))
            require(not any(x.run('D2Eligible',m) for m in OPEN[n]),('mutual exclusion',n))
            heard.append(a)
    return heard
def main():
    log=io.StringIO()
    covered={}
    trouble={}
    def trace(e,n):
        try:
            for slot in exercise(e,n):covered[slot]=n
        except Exception as err:
            trouble[n]=str(err)
    for n in q.ENTRIES:trace(q.replay(n),n)
    orig=social.Social.offered
    def intercept(self,e,n):
        trace(e,n)
        return orig(self,e,n)
    counts={}
    with patch.object(social.Social,'offered',intercept):
        for group in (q,social):
            tests=unittest.defaultTestLoader.loadTestsFromModule(group)
            r=unittest.TextTestRunner(stream=log,verbosity=2).run(tests)
            if not r.wasSuccessful() or r.skipped:
                print(log.getvalue()[-1900:])
                raise AssertionError(group.__name__)
            counts[group.__name__]=r.testsRun
    missing=sorted(set(D)-set(covered))
    print('Production INFO completed',len(covered),'missing',missing,'errors',trouble)
    write(QA/'reachability.tsv',[dict(Slot=n,LineID=D[n]['LineID'],EventSlot=covered.get(n,''),Controller='Q7Tick' if n<=110 else 'S7Tick',CompletedPEX='yes' if n in covered else 'unconfirmed',InGame='untested') for n in D])
    (QA/'sensors.txt').write_text(log.getvalue(),encoding='utf-8')
    report=dict(passed=counts,completed=len(covered),scenes=len(set(covered)&(set(OPEN)|{n for n in D if D[n]['Node']=='单句'})),
                options=len(set(covered)&set(REPLY)),echo=len(set(covered)&set(FOLLOW)),missing=missing,
                sha256=sha((DATA/CTRL).read_bytes()),scope='Each synthetic scene is replayed individually against the production PEX with fixture natives, event inputs and past history. No in-game tests.')
    (QA/'sensors.json').write_text(json.dumps(report,indent=2)+'\n')
    require(not missing and not trouble,'incomplete D2 scenes')
if __name__=='__main__':main()
