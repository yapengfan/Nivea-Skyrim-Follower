"""Generate indexed policy functions and shared fragment classes; never patch a live save."""
from quest30 import *
def edit(s,anchor,new):
    assert s.count(anchor)==1,anchor
    return s.replace(anchor,new)
def mapfn(fn,values):
    items=defaultdict(list)
    for k,v in values.items():
        if v:items[v].append(k)
    return mapping(fn,[(v,ks[j:j+10]) for v,ks in items.items() for j in range(0,len(ks),10)])
def policy():
    maps={
     'Q30Stage':{i:int(x['stage']) for i,x in T.items()},
     'Q30BodySite':{i:LOC[x['site']] for i,x in T.items()},
     'Q30ExitSite':{i:LOC[E[r[0]]['at']] for i,r in OUT.items()},
     'Q30Travel':TRAVEL,
     'Q30Source':{r:ND[x['src']] for r,x in E.items()},
     'Q30Dest':{r:ND.get(x['dst'],52) for r,x in E.items()},
     'Q30Stamp':{r:ONCE.get(x['once']) for r,x in E.items()},
     'Q30Field':{r:assignment(x['write'])[0] for r,x in E.items() if x['write']},
     'Q30Value':{r:assignment(x['write'])[1] for r,x in E.items() if x['write']},
     'Q30Next':NEXT,
     'Q30AutoLead':LEAD,
     'Q30Message':{code:message(code) for code in TEXTS},
    }
    s=[mapfn(fn,d) for fn,d in maps.items()]
    for page in range(6):
        a=[f'Int Function Q30Page{page}(Int node, Int pos)']
        for node,rows in STEPS.items():
            if (node-1)//10!=page or not rows:continue
            a.append(f'    If node == {node}')
            for pos,(code,guard) in enumerate(rows,1):
                a.append(f'        If pos == {pos}')
                if guard:
                    f,v=assignment(guard)
                    a+= [f'            If q30Values[{f}] != {v}','                Return -1','            EndIf']
                if code in VARIANT:
                    m,alt=VARIANT[code]
                    a += [f'            If q30Memory[{m}] == 2',f'                Return {alt}','            EndIf']
                a += [f'            Return {code}','        EndIf']
            a.append('    EndIf')
        s.append('\n'.join(a+['    Return 0','EndFunction']))
    s.append('Int Function Q30Lookup(Int node, Int pos)\n'+''.join(f'    If node <= {(i+1)*10}\n        Return Q30Page{i}(node,pos)\n    EndIf\n' for i in range(6))+'    Return 0\nEndFunction')
    return '\n\n'.join(s)
def controller():
    s=(ROOT/'baseline/scripts/NivD1Controller.psc').read_text(encoding='utf-8-sig')
    heads=[];funcs=[]
    for page in ('q30core','q30sites','q30nav'):
        h,fn=(ROOT/'modules'/(page+'.inc')).read_text(encoding='utf-8-sig').split('; FUNCTIONS')
        heads.append(h);funcs.append(fn)
    s=edit(s,'Event OnInit()','\n'.join(heads)+'\nEvent OnInit()')
    def after(anchor,extra):
        nonlocal s
        s=edit(s,anchor,anchor+'\n'+extra)
    after('    T9Init()','    Q30Init()')
    after('    T9Tick()','    Q30Watch()')
    for flag in ('True','False'):after(f'    T9Menu(menu, {flag})',f'    Q30Menu(menu, {flag})')
    for ev in ('OnSleepStart(Float start, Float finish)','OnPlayerFastTravelEnd(Float hours)'):
        after('Event '+ev,'    Q30Release()')
    s=edit(s,'    t9Updating = False\nEndFunction\n\nFunction T9Tick()', '    Q30Publish()\n    t9Updating = False\nEndFunction\n\nFunction T9Tick()')
    s=edit(s,'    If !t9Playing && line < 0 && !t9Focus && T9Priority()','    If !q30Busy && !t9Playing && line < 0 && !t9Focus && T9Priority()')
    s=edit(s,'    If !t9Ready || !ready || t < 1','    If q30Busy || !t9Ready || !ready || t < 1')
    for suffix in ('n','1000 + n','2000 + n'):
        s=edit(s,'(t9Focus || T9SitesHold('+suffix+'))','(q30Busy || t9Focus || T9SitesHold('+suffix+'))')
    s=edit(s,'    If r8Busy || !r8Ready || t9Focus','    If r8Busy || !r8Ready || t9Focus || q30Busy')
    s=edit(s,'    If t9Focus\n        Return','    If t9Focus || q30Busy\n        Return')
    after('    t9Playing = n','    Q30Hide()')
    after('    line = 2000 + n','    Q30Hide()')
    s=edit(s,'    t9Updating = True\n    Int session = t9Visit','    t9Updating = True\n    t9Checking = False\n    Int session = t9Visit')
    s=edit(s,'        t9Checking = False\n        Int t = 1','        Int t = 1')
    return s+'\n\n'+'\n\n'.join(funcs+[policy()])+'\n'
def fragment(script,entries):
    a=[f'Scriptname {script} Extends TopicInfo','']
    for func,call in entries:
        a += [f'Function {func}(ObjectReference who)','    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller','    If ctrl',f'        ctrl.{call}','    EndIf','EndFunction','']
    return '\n'.join(a)
def sources():
    times=timings()
    voice=[(speakfn(i,j),call) for i in V for j,call in enumerate([f'Q30Begin({i}, who, {float(times[i]["DecodedSeconds"]):.5f})',f'Q30End({i}, who)'])]
    other=[(actfn(a),f'Q30Select({a}, who)') for rows in slots().values() for _,_,_,_,a in rows if a]
    assert len({k for k,_ in other})==len(other)
    scripts={'NivD1Controller':controller(),'NivD1Player':(ROOT/'baseline/scripts/NivD1Player.psc').read_text(encoding='utf-8-sig'),SPEECH:fragment(SPEECH,voice),CHOICE:fragment(CHOICE,other)}
    for k,b in scripts.items():
        p=ROOT/'scripts'/(k+'.psc');p.parent.mkdir(exist_ok=True,parents=True)
        p.write_text(b,encoding='utf-8',newline='\n')
    return scripts
def lab_sources(production):
    s=production['NivD1Controller']
    h,f=(ROOT/'modules/q30lab.inc').read_text().split('; FUNCTIONS')
    s=edit(s,'Event OnInit()',h+'\nEvent OnInit()')
    s=edit(s,'    Q30Watch()','    Q30Watch()\n    Q30LabTick()')
    s=edit(s,'    Return Q30Site(wanted)','    Return q30TestMode || Q30Site(wanted)')
    s=edit(s,'    Return b6Level >= 2 && Together()', '    Return (q30TestMode || b6Level >= 2) && Together()')
    s=edit(s,'Function Q30Snapshot(Int node)', '''Function Q30Snapshot(Int node)
    If q30TestMemory
        If node == 6 && !q30Memory[1]
            q30Memory[1] = q30TestMemory
        ElseIf node == 24 && !q30Memory[2]
            q30Memory[2] = q30TestMemory
        ElseIf node == 51 && !q30Memory[3]
            q30Memory[3] = q30TestMemory
        EndIf
    EndIf''')
    seed=['Function Q30Seed(Int node)']
    for i in list(T)[1:]:
        route=next(r for r,e in E.items() if e['dst']==T[i]['key'])
        seed+=[f'    If node == {i}',f'        Q30Seed({ND[E[route]["src"]]})', f'        Q30Fake({route})', '        Return', '    EndIf']
    s+='\n'+f+'\n'+'\n'.join(seed+['EndFunction',''])
    p=ROOT/'scripts/qa/NivD1Controller.psc';p.parent.mkdir(exist_ok=True,parents=True);p.write_text(s,encoding='utf8',newline='\n')
    return {'NivD1Controller':s,'NivD1Player':production['NivD1Player']}
