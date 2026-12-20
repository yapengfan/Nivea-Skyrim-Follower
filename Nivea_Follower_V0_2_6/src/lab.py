"""Build a separate test-only PEX and two command globals. No change to production."""
from package_d1 import *
from compile import compile_all, PexReader

LAB='NiveaFollower_SE_0.2.6_R1_QA_ONLY.zip'
LABFILE='NiveaD1Lab.esp'
CTRL='Scripts/NivD1Controller.pex'
def inject(s):
    header,func=(ROOT/'modules/lab.inc').read_text('ascii').split('; FUNCTIONS')
    s=s.replace('extends Quest\n','extends Quest\n'+header+'\n',1)
    s=s.replace('; LAB_TICK','LabTick()')
    for name in ('Eligible','ContextOK'):
        sig=f'Bool Function {name}(Int n)\n'
        require(sig in s,name)
        s=s.replace(sig,sig+'    If LabMatch(n)\n        Return True\n    EndIf\n')
    s=s.replace('        d6Manual = n','        If labTarget == n\n            labTarget = 0\n        EndIf\n        d6Manual = n')
    s=s.replace('        Stamp(n, dayOfLine)','        Stamp(n, dayOfLine)\n        If !IsOpener(n) && LabMatch(n)\n            labTarget = 0\n        EndIf')
    s+=func
    (BUILD/'Lab').mkdir(exist_ok=True,parents=True)
    (BUILD/'Lab/NivD1Controller.psc').write_text(s,encoding='ascii')
    return s
def plugin():
    data=b''.join(record('GLOB',0x01000800+i,[('EDID','NivLab'+key),('FNAM',b'f'),('FLTV',P('f',0.0))]) for i,key in enumerate(['Bond','Line']))
    return record('TES4',0,[('HEDR',P('fII',1.7,3,0x802)),('CNAM','Nivea'),('SNAM','Disposable QA saves only'),('MAST','Skyrim.esm'),('DATA',bytes(8))])+group('GLOB',data)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--mo2',required=False,type=Path)
    parser.add_argument('--compiler',default=ROOT/'local/tools/Caprica.exe',type=Path)
    opts=parser.parse_args()
    original=(DATA/CTRL).read_bytes()
    compile_all(opts.mo2.resolve() if opts.mo2 else None,opts.compiler.resolve(),inject)
    pex=(BUILD/'Lab'/CTRL).read_bytes()
    require(b'NiveaD1Lab.esp' in pex and b'NiveaD1Lab.esp' not in original and original==(DATA/CTRL).read_bytes(),'QA leak')
    require([name(d) for k,i,f,d,g in records(plugin()) if k=='GLOB']==['NivLabBond','NivLabLine'],'lab controls')
    save(LAB,{LABFILE:plugin(),CTRL:pex})
if __name__=='__main__':main()
