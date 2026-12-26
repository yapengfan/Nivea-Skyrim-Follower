"""Portable local project with audio inputs and tests. Never include host executables or a live MO2 profile."""
from package30 import *
def main():
    p=json.loads((QA/'results.json').read_text())
    require(p['package']==sha((DIST/FULL).read_bytes()) and p['controller']==sha((DATA/CTRL).read_bytes()),'stale tests')
    require(p['total']==471 and p['negative_mutations']==19 and p['navigation']['objectives']==8 and not p['game'] and not p['save'],'unverified release')
    files={}
    for f in ROOT.rglob('*'):
        rel=f.relative_to(ROOT)
        if rel.parts[0] in ('SHA256SUMS','rebuild','local','build','dist','.git','deployment') or not f.is_file():continue
        if set(('obj','bin','__pycache__','work','probe'))&set(rel.parts) or f.suffix.lower() in ('.dll','.exe','.log','.pyc','.obj','.tmp','.ess','.skse'):continue
        files[rel.as_posix()]=f.read_bytes()
    require({'docs/导航与验收.md','modules/q30nav.inc','qa/nav30_sites.json','qa/nav30_sites.py','qa/v030/files.sha256','qa/v030/original.esp.bin','tests/navigation30.py','docs/任务地点.md','docs/任务原生记录.md','voice/bridge/check.json','voice/bridge/Silence.fuz','qa/check/Story30.cs','qa/site_refs30.tsv','baseline/files.sha256','inputs/'+BASE.name,'qa/results.json'}<=set(files),'source inputs')
    require({'README.md','docs/实机测试.md','data/qa/游戏验收.tsv','docs/安装与回滚.md','docs/离线报告.md','preview/build_q30.py','Build.ps1'}<=set(files),'docs')
    for name in ('master','assets'):
        require(len([k for k in files if k.startswith('voice/'+name+'/')])==125,'audio source files')
    require(len([k for k in files if k.startswith('preview/audio/')])==125,'mp3')
    require(all('Nivea01Test-' not in k for k in files),'local deployment path')
    forbidden=('.cdf','.pdb','.sav','.dmp','.bat','.cmd','.bsa')
    require(not any(k.lower().endswith(forbidden) for k in files),'unexpected tools')
    save(SOURCE,files)
    (DIST/'SHA256SUMS.txt').write_text(''.join(sha((DIST/n).read_bytes())+'  '+n+'\n' for n in [FULL,DEMO,LAB,SOURCE]),encoding='utf-8',newline='\n')
if __name__=='__main__':main()
