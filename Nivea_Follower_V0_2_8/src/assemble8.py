from romance import *
def edit(s,a,b):
    require(s.count(a)==1,'D2 anchor '+a[:90]);return s.replace(a,b)
def candidates():
    out=['Function R8Candidates()','    If r8Side']
    def dispatch(var,groups):
        for no,(state,ns) in enumerate(groups.items()):
            out.append('        '+('ElseIf' if no else 'If')+f' {var} == {state}')
            out.extend(f'            R8Show({n})' for n in ns)
        out.append('        EndIf')
    side=defaultdict(list);main=defaultdict(list)
    for n in NORMAL:
        if n in PARENTS:side[PARENTS[n]].append(n)
        elif n<=74:main[NODES[E[n]['From']]].append(n)
    dispatch('r8Side',side)
    out+=['        Return','    EndIf','    If r8Node != 28']
    dispatch('r8Node',main)
    out+=['    Else','        R8Show(75)','    EndIf','    If R8Pair()']
    out.extend(f'        R8Show({n})' for n in [76,79,80,81,91,92,93,94,95,82,85,88])
    out+=['        If R8Spouse()']
    out.extend(f'            R8Show({n})' for n in NORMAL if n>=96 and n not in PARENTS)
    return '\n'.join(out+['        EndIf','    EndIf','EndFunction'])
def controller():
    s=(ROOT/'d2/NivD1Controller.psc').read_text(encoding='utf-8-sig')
    head=[];funcs=[]
    for key8 in ('r8core','r8scenes','r8native'):
        path=ROOT/'modules'/(key8+'.inc')
        h,fs=path.read_text(encoding='utf-8-sig').split('; FUNCTIONS')
        head.append(h);funcs.append(fs)
    s=edit(s,'Event OnInit()','\n'.join(head)+'\nEvent OnInit()')
    def after(anchor,tail):
        nonlocal s
        s=edit(s,anchor,anchor+'\n'+tail)
    after('    D2Init()\n    DailyClear()','    R8Init()')
    for menu,flag in (('Open','True'),('Close','False')):
        after(f'    D6Menu(menu, {flag})',f'    R8Menu(menu, {flag})')
    for sig,call in [('OnSleepStart(Float start, Float finish)','SleepStart(start)'),('OnSleepStop(Bool aborted)','SleepStop(aborted)'),('OnBookRead(Book item)','Read(item)'),('OnItemCrafted(ObjectReference bench, Location place, Form created)','Craft(bench, created)'),('OnPlayerFastTravelEnd(Float hours)','Reset()')]:
        after('Event '+sig,'    If r8Ready\n        R8Scene'+call+'\n    EndIf')
    after('Event OnQuestStageChange(Quest source, Int stageNumber)','    If r8Ready && source\n        N8Stage(source, stageNumber)\n    EndIf')
    after('    line = n\n    Debug.Trace("[NivD1] begin " + n, 0)','    If n == 1212 || n == 1213\n        r8D2Session = r8Session\n    EndIf')
    after('Function D2Confirm(Int n)','    If (n == 212 || n == 213) && r8D2Session == r8Session && UI.IsMenuOpen("Dialogue Menu") && (Game.GetDialogueTarget() == niv || hero.GetDialogueTarget() == niv || niv.IsInDialogueWithPlayer())\n        r8Recent = n\n    EndIf')
    after('        Debug.Trace("[NivD1] unconfirmed " + n, 0)\n    EndIf\n    line = -1','    If n == 1212 || n == 1213\n        R8Publish()\n    EndIf')
    s=edit(s,'        If !Near() || !Calm(hero) || !Calm(niv) || UI.IsMenuOpen("Book Menu")','        If (line < 2000 && !Near()) || (line >= 2000 && !S8Present()) || !Calm(hero) || !Calm(niv) || UI.IsMenuOpen("Book Menu")')
    after('        If clock >= timeout\n            line = -1','            r8Active = 0')
    s=edit(s,'    If clock < nextBark || line >= 0 || request || opened','    R8Tick()\n    If r8Idle || clock < nextBark || line >= 0 || request || opened')
    for name,values in [('R8Start',[n for n in NORMAL if E[n]['From']=='START']),('R8Opener',sorted(set(PARENTS.values()))),('R8Automatic',IDLE),('R8Once',[n for n in NORMAL if n>=75 and L[key(n)]['Repeat']=='ONCE'])]:
        funcs.append(predicate(name,values))
    for name,items in [('R8Parent',PARENTS),('R8Ordinal',{n:ORD[key(n)] for n in NORMAL})]+[('R8'+k,{n:NODES[E[n][k]] for n in NORMAL if n<=74}) for k in ('From','To')]:
        rev=defaultdict(list)
        for n,v in items.items():rev[v].append(n)
        funcs.append(mapping(name,rev.items()))
    funcs.append(candidates())
    return s+'\n\n'+'\n\n'.join(funcs)+'\n'
def fragment(n):
    seconds=float(times[key(n)]['DecodedSeconds'])
    a=[f'Scriptname {frag(n)} Extends TopicInfo','']
    for j,call in enumerate((f'R8Begin({n}, who)',f'R8End({n}, who, {seconds:.5f})')):
        a += [f'Function Fragment_{j}(ObjectReference who)','    NivD1Controller ctrl = Game.GetFormFromFile(0xC00, "NiveaFollower.esp") As NivD1Controller','    If ctrl',f'        ctrl.{call}','    EndIf','EndFunction','']
    return '\n'.join(a)
def sources():
    scripts={'NivD1Controller':controller(),'NivD1Player':(ROOT/'d2/NivD1Player.psc').read_text(encoding='utf-8-sig')}
    scripts.update({frag(n):fragment(n) for n in NORMAL})
    for k,b in scripts.items():
        p=ROOT/'scripts'/('fragments' if k.startswith('NivR8I') else '')/(k+'.psc')
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_text(b,encoding='utf-8',newline='\n')
    return scripts
