"""Run production scripts first. Never include debug commands or editorial assertions in line coverage."""
import sys,subprocess,unittest,io,contextlib,collections
from pathlib import Path
from runtime import Engine,C,ROOT,REPORT,DATA,D,sha,json,require,write,OPEN,REPLY,AFTER,HELLO,TALK,frag,load
sys.path[:0]=[str(ROOT/'tests'),str(ROOT/'simulation')]
import runtime,core,world,people,cities,systems,test_daily
def main():
    require(__debug__, 'Do not disable assertions')
    out=io.StringIO()
    traces=collections.defaultdict(set)
    offered=collections.defaultdict(set)
    stats={}
    names=[]
    current=''
    original=Engine.run
    def log(self,name,*args,**kw):
        trace=name=='Stamp' and args[0] in D
        result=original(self,name,*args,**kw)
        if trace:traces[args[0]].add(current)
        if name=='Offer':offered[args[0]].add(current)
        return result
    class Result(unittest.TextTestResult):
        def startTest(self,test):
            nonlocal current
            current=test.id()
            names.append(current)
            super().startTest(test)
    def check(key,unit):
        loader=unittest.defaultTestLoader
        cases=loader.loadTestsFromModule(unit) if not isinstance(unit,type) else loader.loadTestsFromTestCase(unit)
        runner=unittest.TextTestRunner(stream=out,verbosity=2,resultclass=Result)
        r=runner.run(cases)
        if not r.wasSuccessful() or r.skipped:
            print(out.getvalue()[-4400:]);raise RuntimeError(key)
        stats[key]=r.testsRun
        print(key,r.testsRun)
    Engine.run=log
    try:
        for unit in (core,world,cities,people):check(unit.__name__,unit)
    finally:Engine.run=original
    missing=set(D)-set(traces)
    require(not missing,'No production completion '+str(missing))
    require(set(D)-set(HELLO+TALK)-set(REPLY)<=set(offered),'Missing Offer')
    for k in ('Stamp','Offer'):
        require(not any(('run("'+k+'"') in p.read_text(encoding='utf-8') or ("run('"+k+"'") in p.read_text(encoding='utf-8') for p in (ROOT/'tests').glob('*.py') if p.stem in ('core','world','cities','people')),'direct event injection in production scenarios')
    evidence=[]
    for n in D:
        evidence.append(dict(Slot=n,LineID=D[n]['LineID'],INFO=frag(n),OfferCases=len(offered[n]),ConfirmedCases=len(traces[n]),Cases=' | '.join(sorted(traces[n]))))
    write(REPORT/'reachability.tsv',evidence)
    check('system',systems.Systems)
    check('legacy_pex',runtime.Tests)
    check('editorial',test_daily)
    check('lab_isolated',systems.IsolatedLab)
    require(stats['legacy_pex']==17 and stats['editorial']==19,'regression counts')
    (REPORT/'cases.txt').write_text(out.getvalue(),encoding='utf-8')
    report=dict(version='0.2.6-r1',controller=sha((DATA/'Scripts/NivD1Controller.pex').read_bytes()),passed=sum(stats.values()),
        failed=0,skipped=0,groups=stats,unique_production_slots=len(traces),options=len(set(traces)&set(REPLY)),
        groups_answered_both=sum(set(pair)<=set(traces) for pair in OPEN.values()),memories=len(set(traces)&set(AFTER)),
        scope='Production PEX under native fixtures. 174 is the union of alternate runs, excluding QA and source-only simulation. No Skyrim VM, dialogue UI, save, NFF or live audio test.')
    (REPORT/'tests.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(report)
if __name__=='__main__':main()
