"""Merge the frozen V0.2.9 package with the five-chapter journal."""
from quest30 import *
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


def table30(times):
    voices=[];nodes=[];routes=[];parts=[]
    for i,v in V.items():
        n=ND[v['Node']];row=T[n]
        old=next((m for m in M.values() if v['LineID'] in (m['base'],m['variant'])),None)
        condition=''
        if old:condition=('完整听过 ' if old['variant']==v['LineID'] else '缺少完整证据 ')+old['needsAll']
        voices.append(dict(Ordinal=i,**v,Chapter=row['chapter'],Site=row['site'],Conditions=row['check'],Variant=condition,Hint=row['objective'],
            DIAL=f'{dial(i)&0xffffff:06X}',INFO=f'{iid(i)&0xffffff:06X}',Entry=f'{iid(200+i)&0xffffff:06X}',Gate=i,
            Callback=SPEECH+'.'+speakfn(i,0)+' / '+speakfn(i,1),AutomaticNext=NEXT[i] or '',FUZ=path(i),Seconds=times[i]['DecodedSeconds'],
            SHA256=times[i]['FuzSHA256'],Integrated='是',Normal='正式条件离线可达',Voiced='英语试音',Lip='有',Game='未实测'))
    for n,x in T.items():
        site=E[OUT[n][0]]['at']
        nodes.append(dict(Ordinal=n,**x,StageID=x['stage'],Objective=n,TravelObjective=TRAVEL.get(n,''),ExitSite=site,ExitGate=500+n if n!=13 else '自动',Parts=' '.join(str(code)for code,flag in STEPS[n]),Routes=' '.join(E[r]['route'] for r in OUT[n]),State='q30Node='+str(n),Game='未实测'))
        for seq,(code,flag) in enumerate(STEPS[n],1):
            k=('line' if code in V else 'page' if code<300 else 'caption' if code<400 else 'cue')
            ref=V[code]['LineID'] if code in V else TX[code-200]['item'] if code<300 else C[code-300]['id'] if code<400 else UI[code-400]['id']
            parts.append(dict(Node=x['key'],Cursor=seq,Type=k,Ref=ref,Guard=flag,Value=code,Alternate=VARIANT[code][1] if code in VARIANT else '',Record=f'{iid(code)&0xffffff:06X}' if code in V else f'{message(code):06X}',Game='未实测'))
    for r,e in E.items():
        f,v=assignment(e['write']) if e['write'] else ('','')
        routes.append(dict(Ordinal=r,**e,From=ND[e['src']],To=ND.get(e['dst'],52),INFO=f'{iid(400+r)&0xffffff:06X}' if r!=AUTO else '',Callback=CHOICE+'.'+actfn(r) if r!=AUTO else 'Q30Normalize',ChoiceSlot=ND[e['src']],Field=f,Value=v,Receipt=ONCE.get(e['once'],''),LinkedVoice=LEAD[r] or '',Game='未实测'))
    for tag,rows in [('integration',voices),('nodes',nodes),('routes',routes),('parts',parts)]:write(QA/(tag+'.tsv'),rows)
def build():
    verify()
    with ZipFile(BASE) as z:base={k:z.read(k) for k in z.namelist()}
    checks=(ROOT/'baseline/files.sha256').read_text(encoding='utf-8-sig').splitlines()
    assert len(checks)==len(base)==1200 and all(sha(base[k])==h for h,k in (s.split('  ',1) for s in checks))
    files=dict(base)
    files[PLUGIN]=expand(base[PLUGIN])
    for name in ('NivD1Controller',SPEECH,CHOICE):
        key='Scripts/'+name+'.pex'
        files[key]=(DATA/key).read_bytes()
    for i in V:files[path(i)]=sound(i).read_bytes()
    assert len(files)==1327 and {k for k in base if files[k]!=base[k]}=={CTRL,PLUGIN}
    def index(b):return {i:(k,f,d,g) for k,i,f,d,g in records(b) if i}
    before=index(base[PLUGIN]);after=index(files[PLUGIN])
    assert len(before)==1406 and len(after)==1954 and all(after[i]==x for i,x in before.items())
    additions=Counter(after[k][0] for k in after.keys()-before.keys())
    assert additions==dict(INFO=356,DIAL=130,DLBR=5,BOOK=1,QUST=1,GLOB=2,MESG=53)
    assert all(0x01006000<=k<0x01008000 for k in after.keys()-before.keys())
    for k,v in files.items():
        if k.endswith('.pex'):
            p=PexReader(v)
            assert p.script==Path(k).stem and not any(x in v for x in (b'NiveaD1Lab',b'D2LabTick',b'T9LabTick',b'NiveaTalksLab',b'NiveaQuestLab',b'Q30LabTick',b'q30TestMode'))
        dest=DATA/k
        if not dest.is_file() or dest.read_bytes()!=v:
            dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(v)
    a,b=PexReader(base[CTRL]),PexReader(files[CTRL])
    assert {v[:2]for v in a.vars}<={v[:2]for v in b.vars} and set(a.funcs)<=set(b.funcs)
    # Exact receivers and events for the only permitted world/reference operations.
    nav_ops = {
        ('Q30Guide', 'forcerefto', 'waypoint'), ('Q30CoastTarget', 'forcerefto', 'coast'),
        ('Q30CoastTarget', 'placeatme', 'hero'), ('Q30CoastTarget', 'moveto', 'q30Beacon'),
        ('Q30RetireBeacon', 'clear', 'coast'), ('Q30RetireBeacon', 'disablenowait', 'q30Beacon'),
        ('Q30RetireBeacon', 'delete', 'q30Beacon')
    }
    observed=[]
    for (_,fn),body in b.funcs.items():
        if fn.startswith('Q30'):
            for op in body['code']:
                if op[0]=='callmethod':
                    assert op[1].lower() not in {'setrelationshiprank','setplayerteammate','forcealias','setactorvalue','addtofaction','registerforupdate','registerforsingleupdate','setcurrentstageid','dismissfollower','setactive','setposition','enable','disable','deletewhenable'}
                    if op[1].lower() in {k[1] for k in nav_ops}:
                        observed.append((fn,op[1].lower(),op[2]))
    assert Counter(observed)==Counter(nav_ops),observed
    times=timings()
    speech,act=(PexReader(files['Scripts/'+s+'.pex']) for s in (SPEECH,CHOICE))
    def call(p,fn,name,n):
        code=p.funcs['',fn]['code']
        ops=[op for op in code if op[0]=='callmethod']
        assert len(ops)==1 and ops[0][1]==name and ops[0][5:7]==(n,'who')
        assert any(op[0]=='callstatic' and op[1].lower()=='game' and op[2]=='GetFormFromFile' and op[5]==0xC00 and PLUGIN in op[6] for op in code)
        return ops[0]
    for i in V:
        op=call(speech,speakfn(i,0),'Q30Begin',i)
        assert abs(op[7]-float(times[i]['DecodedSeconds']))<0.00001
        call(speech,speakfn(i,1),'Q30End',i)
    for col,rows in slots().items():
        for idx,code,title,link,cmd in rows:
            if cmd:call(act,actfn(cmd),'Q30Select',cmd)
    lab=(ROOT/'build/Lab'/CTRL).read_bytes()
    assert b'Q30LabTick' in lab and b'NiveaQuestLab.esp' in lab and b'NiveaQuestLab' not in files[PLUGIN]
    lab9=ROOT/'build/OldLab'/CTRL;lab9.parent.mkdir(exist_ok=True,parents=True)
    with ZipFile(next((ROOT/'baseline').glob('*QA_ONLY.zip'))) as z:lab9.write_bytes(z.read(CTRL))
    table30(times)
    save(FULL,files);save(LAB,{LABFILE:lab_plugin(),CTRL:lab})
    report=dict(status='PASS',sha256=sha((DIST/FULL).read_bytes()),esp=sha(files[PLUGIN]),controller=sha(files[CTRL]),files=len(files),
        types=dict(Counter(Path(k).suffix.lower() for k in files)),base_unchanged=len(base)-2,identical_records=len(before),added_records=dict(additions),records=len(after),base_sha=BASESHA,
        installed=125,total_responses=712,nodes=len(T),stages=len({x['stage']for x in T.values()})+1,routes=dict(Counter(e['kind'] for e in E.values())),
        base_variables=len(a.vars),current_variables=len(b.vars),sku='0.3.0-r1-lite',caption_count=len(C),pages=len(TX),unbound=['NV_R01_STILL'],qa_only=sha((DIST/LAB).read_bytes()),game=False)
    (QA/'package.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'files.sha256').write_text(''.join(sha(v)+'  '+k+'\n' for k,v in sorted(files.items())),newline='\n')
    print(report)
if __name__=='__main__':build()
