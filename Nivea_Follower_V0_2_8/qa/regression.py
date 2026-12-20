"""Run the R1 assertions against the installed-package candidate and retained D1 fixtures."""
from pathlib import Path
import sys, unittest, json, io
import runtime as vm
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'r1/tests'),str(root/'r1/simulation')]
import core,world,cities,people,systems,test_daily
def main():
    report={}
    log=io.StringIO()
    for module in (core,world,cities,people,systems,vm,test_daily):
        suite=unittest.defaultTestLoader.loadTestsFromModule(module)
        result=unittest.TextTestRunner(stream=log,verbosity=2,failfast=True).run(suite)
        if not result.wasSuccessful() or result.skipped:
            print(log.getvalue()[-1900:]);raise RuntimeError(module.__name__)
        report[module.__name__]=result.testsRun
        print(module.__name__,result.testsRun,flush=True)
    assert sum(report.values())==246
    (root/'qa/regression.txt').write_text(log.getvalue(),encoding='utf-8')
    report.update(total=246,version='0.2.8',notes='The original D1 Lab command case reads the frozen R1 lab overlay. D2 QA has a separate test. The editorial cases are independent of PEX.')
    (root/'qa/regression.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
