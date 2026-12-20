"""Merge the frozen Daily 02 package with romance INFO and reviewed marriage bindings."""
from romance import *
from zipfile import ZipInfo,ZIP_DEFLATED
import tempfile,os,argparse
def save(file,items):
    require(len({k.casefold() for k in items})==len(items),'path collision')
    DIST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT/'build') as tmp:
        temp=Path(tmp)/file
        with ZipFile(temp,'w') as z:
            for k in sorted(items):
                require(not Path(k).anchor and '..' not in Path(k).parts and ':' not in k,'unsafe path')
                ent=ZipInfo(k,(2026,12,20,0,0,0))
                ent.create_system=0
                ent.external_attr=32
                z.writestr(ent,items[k],compress_type=ZIP_DEFLATED,compresslevel=6)
        with ZipFile(temp) as z:
            require(z.namelist()==sorted(items) and all(z.read(k)==items[k] for k in items),file)
        os.replace(temp,DIST/file)
    print(file,len(items),sha((DIST/file).read_bytes()))
def build(mo):
    from r8native import native
    verify()
    with ZipFile(BASE) as z:base={k:z.read(k) for k in z.namelist()}
    groups,sounds=native(mo)
    require(all(k not in base and k.endswith('.fuz') and v in L for k,v in sounds.items()),'native routes')
    files=dict(base)
    files[PLUGIN]=extend(base[PLUGIN],groups)
    DATA.mkdir(exist_ok=True,parents=True)
    (DATA/PLUGIN).write_bytes(files[PLUGIN])
    for k in [CTRL]+['Scripts/'+frag(n)+'.pex' for n in NORMAL]:
        files[k]=(DATA/k).read_bytes()
    for k in files:
        if k.endswith('.pex') and k in base and k!=CTRL:(DATA/k).write_bytes(files[k])
    paths={voice(n):key(n) for n in NORMAL}
    for k,v in {**paths,**sounds}.items():files[k]=(ROOT/'voice/assets'/(v+'.fuz')).read_bytes()
    require({k for k in base if base[k]!=files.get(k)}=={CTRL,PLUGIN},'D2 files')
    def index(blob):
        return {i:(k,f,d,g) for k,i,f,d,g in records(blob) if i}
    old=index(base[PLUGIN]);after=index(files[PLUGIN])
    require(len(old)==773 and all(after[k]==v for k,v in old.items()),'D2 records')
    for k,v in files.items():
        if k.endswith('.pex'):
            p=PexReader(v)
            require(p.script==Path(k).stem and b'NiveaD1Lab' not in v and b'D2LabTick' not in v,k)
    a,b=PexReader(base[CTRL]),PexReader(files[CTRL])
    require({v[:2] for v in a.vars}<={v[:2] for v in b.vars} and set(a.funcs)<=set(b.funcs),'upgrade fields')
    require('N8Stage' in {f for _,f in b.funcs} and len(b.funcs)>356,'incomplete adapter')
    table=[];nativepaths=defaultdict(list)
    for path,k in sounds.items():
        nativepaths[k].append(path)
    for n,e in E.items():
        k=key(n);row=L.get(k,{})
        fuz=''
        if n in NORMAL:
            typ,f,d,g=after[iid(n)]
            t=after[I(g[-1][0])][2]; q=after[I(dict(fields(t))['QNAM'])][2]
            fuz=wavpath(name(q),name(t),iid(n))[:-4]+'.fuz'
            require(fuz==voice(n) and typ=='INFO' and files[fuz][:4]==b'FUZE',e)
            sub=dict(fields(d))
            require(sub['NAM1']==Z(row['ResponseZH']) and sub['VMAD']==vm(n),'mapping '+fuz)
            if n not in IDLE:require(dict(fields(t))['FULL']==Z(prompt(n)[0]),prompt(n))
            require(sha(files[fuz])==times[k]['FuzSHA256'],'FUZ '+k)
            require([v for key8,v in fields(d) if key8=='CTDA']==[cond(a8) for a8 in status(n)],'CTDA')
            require(after[gid(n)][0]=='GLOB','gate')
            p=PexReader(files['Scripts/'+frag(n)+'.pex'])
            for j,method in enumerate(['R8Begin','R8End']):
                code=p.funcs['','Fragment_'+str(j)]['code']
                call=next(x for x in code if x[0]=='callmethod' and x[1]==method)
                require(call[5]==n and (not j or abs(call[7]-float(times[k]['DecodedSeconds']))<.001),frag(n))
        elif k:fuz=' | '.join(sorted(nativepaths[k]))
        scene=S.get(row.get('GroupID'),{})
        state='主控与专属记录已接入' if n in NORMAL else '原版结果监听' if not k else '原版发言位置，待引擎验证' if fuz else '未绑定，原版无独立暂缓轮次'
        table.append(dict(**e,Ordinal=ORD.get(k,''),Trigger=scene.get('TriggerZH',''),Suppress=scene.get('SuppressZH',''),Subtitle=row.get('ResponseZH',''),EN=row.get('VoiceEN',''),
            MenuZH=prompt(n)[0],MenuEN=prompt(n)[1],INFO=f'{iid(n)&0xffffff:06X}' if n in NORMAL else '',Gate=f'{gid(n)&0xffffff:06X}' if n in NORMAL else '',
            FUZ=fuz,Seconds=times.get(k,{}).get('DecodedSeconds',''),SHA256=times.get(k,{}).get('FuzSHA256',''),Implementation=state,Game='未实测'))
    write(QA/'integration.tsv',table)
    write(QA/'voices.tsv',[dict(Ordinal=ORD[k],**r,Edges=' '.join(e['EdgeID'] for e in E.values() if e['LineID']==k),Installed=sum(v==k for v in [*paths.values(),*sounds.values()]),Native=' | '.join(sorted(nativepaths.get(k,[]))),FuzSHA256=times[k]['FuzSHA256']) for k,r in L.items()])
    available=set(paths.values())|set(sounds.values())
    unbound=sorted(set(L)-available)
    require(unbound==['NV_R01_STILL'],'unexpected bindings '+str(unbound))
    save(FULL,files)
    report=dict(status='PASS',sha256=sha((DIST/FULL).read_bytes()),esp=sha(files[PLUGIN]),controller=sha(files[CTRL]),files=len(files),
        types=dict(Counter(Path(k).suffix.lower() for k in files)),base_unchanged=len(base)-2,identical_records=len(old),records=len(after),
        installed_unique_lines=len(available),private=96,unbound=unbound,normal_info=len(NORMAL),native_paths=len(sounds),idle=len(IDLE),
        event_prompts=len(TOP),player_edges=83,unique_options=len({prompt(i) for i in NORMAL if E[i]['Kind']=='PLAYER'}),
        scope='Package, references and bytecode. No game, native quest execution or saves.')
    (QA/'package.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'files.sha256').write_text(''.join(sha(v)+'  '+k+'\n' for k,v in sorted(files.items())),newline='\n')
    print(report)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--mo2',type=Path)
    build(ap.parse_args().mo2)
