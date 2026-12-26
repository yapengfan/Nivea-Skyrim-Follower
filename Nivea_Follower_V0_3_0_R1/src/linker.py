from compiler2 import *
def build(compiler, mo, scripts, lab=False):
    output=(ROOT/'build/Lab' if lab else DATA)/'Scripts'
    output.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(prefix='NivQ30-') as tmp:
        tmp=Path(tmp)
        for k in ('src','out','api'):(tmp/k).mkdir()
        for tag,src in scripts.items():
            (tmp/'src'/(tag+'.psc')).write_text(src,encoding='utf-8')
        api=contracts(mo,tmp/'api','\n'.join(scripts.values()),persist=not lab)
        (tmp/'Q30.flg').write_text('Flag Hidden 0\nFlag Conditional 1\n',encoding='ascii')
        run=subprocess.run([compiler,'--game=skyrim','--allow-unknown-events=1','--ignorecwd','-f','Q30.flg','-i','api','-i','src','-o','out','-q','src'],cwd=tmp,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        log=run.stdout.decode('utf-8',errors='replace')
        (ROOT/('build/lab-compile.log' if lab else 'build/compile.log')).write_text(log,encoding='utf-8')
        if run.returncode or 'error:' in log.lower():
            print(log[:4300]);raise RuntimeError('Caprica failed')
        compiled={}
        for key in sorted(scripts):
            result=normalize((tmp/'out'/(key+'.pex')).read_bytes(),key+'.psc')
            p=PexReader(result)
            require(p.script==key and p.filename==key+'.psc',key)
            (output/(key+'.pex')).write_bytes(result)
            compiled[key]=dict(sha256=sha(result),parent=p.parent,functions=len(p.funcs),fields=len(p.vars))
        report={'api':api,'scripts':compiled,'compiler_sha256':sha(compiler.read_bytes())}
        (QA/('lab.json' if lab else 'compiled.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print(len(compiled),'compiled scripts',len(api),'signatures',compiled['NivD1Controller'])
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--mo2',type=Path)
    ap.add_argument('--compiler',default=ROOT/'local/tools/Caprica.exe',type=Path)
    opt=ap.parse_args()
    verify()
    scripts=sources()
    build(opt.compiler.resolve(),opt.mo2.resolve() if opt.mo2 else None,scripts)
    build(opt.compiler.resolve(),None,lab_sources(scripts),True)
