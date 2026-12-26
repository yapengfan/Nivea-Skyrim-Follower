"""Unzip Source.zip in an isolated directory, build without MO2, compare artifacts."""
import hashlib,json,os,sys,shutil,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(compiler):
    out=ROOT/'rebuild'
    out.mkdir(exist_ok=True)
    checked={}
    dist=ROOT/'dist'
    source=next(dist.glob('*Source.zip'))
    for row in (dist/'SHA256SUMS.txt').read_text().splitlines():
        h,n=row.split('  ',1)
        assert sha(dist/n)==h,n
    with tempfile.TemporaryDirectory(prefix='Niv30-') as tmp:
        wd=Path(tmp)
        with ZipFile(source) as z:
            assert z.testzip() is None
            for k in z.namelist():
                assert not Path(k).anchor and '..' not in Path(k).parts and ':' not in k and k.split('/')[0] not in ('rebuild','local','build','deployment','dist')
            z.extractall(wd)
            count=len(z.namelist())
        for k in ('qa/native30_negative.json','qa/results.json','qa/package.json','qa/compiled.json','qa/lab.json','qa/journeys30.json','qa/mutagen.txt','qa/integration.tsv','files.sha256','scripts/NivD1Controller.psc','scripts/NivQ30Speech.psc','scripts/NivQ30Action.psc'):
            (wd/k).unlink()
        cmd=[shutil.which('pwsh'),'-NoProfile','-File','Build.ps1','-Python',sys.executable,'-Compiler',str(compiler.resolve()),'-SkipSource']
        result=subprocess.run(cmd,cwd=wd,env={**os.environ,'PYTHONUTF8':'1'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        log=result.stdout.decode('utf8','replace').replace(str(wd),'.').replace('\r','')
        (out/'independent-build.log').write_text(log,encoding='utf8',newline='\n')
        print(log[-1160:])
        assert result.returncode==0
        for p in (wd/'dist').iterdir():
            assert sha(p)==sha(dist/p.name),p.name
            checked[p.name]=sha(p)
        assert len(checked)==3
        for k in ('qa/native30_objectives.tsv','qa/nav30_sites.json','files.sha256','qa/results.json','qa/integration.tsv','qa/parts.tsv','qa/nodes.tsv','qa/routes.tsv','qa/journeys30.json','scripts/NivD1Controller.psc','scripts/NivQ30Speech.psc','scripts/NivQ30Action.psc'):
            assert sha(wd/k)==sha(ROOT/k),k
        report=dict(status='PASS',source=sha(source),files=count,independent=checked,tests=json.loads((wd/'qa/results.json').read_text())['total'],
                    compiler=sha(compiler),mo2=False,saves=False,game=False,scope='Extracted Source.zip, retained masters, PEX signatures and prior decoded audio/web evidence; rebuilt and tested from sources, compared outputs byte-for-byte.')
    (out/'verified.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
    print('PASS independent rebuild',report['tests'],list(checked))
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'local/tools/Caprica.exe')
