"""Portable local project with audio inputs and tests. Never include host executables or a live MO2 profile."""
from package8 import *
def main():
    p=json.loads((QA/'results.json').read_text())
    require(p['package']==sha((DIST/FULL).read_bytes()) and p['controller']==sha((DATA/CTRL).read_bytes()),'stale tests')
    require(p['total']>=409 and not p['game'] and not p['save'],'unverified release')
    files={}
    for f in ROOT.rglob('*'):
        rel=f.relative_to(ROOT)
        if rel.parts[0] in ('SHA256SUMS','local','build','dist','.git','deployment') or not f.is_file():continue
        if set(('obj','bin','__pycache__','work','probe'))&set(rel.parts) or f.suffix.lower() in ('.dll','.exe','.log','.pyc','.obj','.tmp','.ess','.skse'):continue
        files[rel.as_posix()]=f.read_bytes()
    require({'README.md','docs/原版婚姻.md','docs/恋爱场景.md','docs/实机测试.md','docs/逐项验证.csv','docs/安装与回滚.md','docs/离线报告.md','preview/prologue.json','Build.ps1'}<=set(files),'docs')
    save(SOURCE,files)
    (DIST/'SHA256SUMS.txt').write_text(''.join(sha((DIST/n).read_bytes())+'  '+n+'\n' for n in [FULL,DEMO,SOURCE]),encoding='utf-8',newline='\n')
if __name__=='__main__':main()
