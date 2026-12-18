"""Decode built PEX, compare API contracts to local game files and test guarded calls."""
from dataclasses import dataclass, field
import argparse
import hashlib
import json

import build
from inspect_pex import Scripts, PexReader, ROOT as GAME_ROOT, Path


def verify_structure(game):
    functions = {}
    methods = set()
    files = []
    if game:
        base = game.load('TIF__0005C83B')
        nff = game.nff()
        assert base.parent == 'TopicInfo'
        assert nff.funcs['','SpeakerREF']['code'][0][-2:] == (0x434F, '"nwsFollowerFramework.esp"')
        assert nff.funcs['','SpeakerREF']['code'][2][-1] == 2
    for action in build.ACTIONS:
        name = 'Niv02_'+action
        psc = build.ROOT/'Source'/(name+'.psc')
        pex = build.ROOT/'Scripts'/(name+'.pex')
        raw = pex.read_bytes()
        text = psc.read_text(encoding='ascii')
        assert text == build.source(action)
        assert raw == build.pack_pex(*build.assemble(text))
        p = PexReader(raw)
        assert p.script == name and p.parent == 'TopicInfo' and p.filename == psc.name
        assert p.user_flags == 1 and not p.initial and not p.props and not p.vars
        assert set(p.funcs) == {('','Fragment_0'), ('','GotoState'), ('','GetState')}
        fn = p.funcs['','Fragment_0']
        assert fn['args']==[('akSpeakerRef','ObjectReference')] and fn['ret']=='None'
        if game:
            for key in ('GetState','GotoState'):
                assert p.funcs['',key]==base.funcs['',key]
            for key in ('args','ret','flags','user_flags'):
                assert fn[key]==base.funcs['','Fragment_0'][key]
        functions[action] = fn['code']
        locals_ = dict(fn['locals']+fn['args'])
        locals_['Self'] = 'TopicInfo'
        def typ(v):
            if isinstance(v,str) and not v.startswith('"'): return locals_[v].lower()
            return {str:'string',bool:'bool',int:'int',float:'float'}[type(v)]
        for i,(op,*args) in enumerate(fn['code']):
            if op.startswith('jmp'):
                assert 0 <= i+args[-1] < len(fn['code'])
            elif op in ('eq','gte','lt'):
                assert typ(args[0])=='bool' and typ(args[1])==typ(args[2])
            elif op in ('callmethod','callstatic'):
                cls,method=(locals_[args[1]],args[0]) if op=='callmethod' else args[:2]
                assert method not in {'ForceRefTo','Clear','SetValue','SetPlayerTeammate','SetFactionRank'}
                methods.add(f'{cls}.{method}')
                if game:
                    refs = [game.load(cls)] + ([nff] if cls=='DialogueFollowerScript' else [])
                    for ref in refs:
                        sig = ref.funcs['',method]
                        assert len(sig['args'])==args[3]==len(args)-4
                        assert sig['flags']&1 == int(op=='callstatic')
                        assert sig['ret'].lower()==typ(args[2])
                        assert [a[1].lower() for a in sig['args']]==list(map(typ,args[4:]))
        files.append({'name':name,'bytes':len(raw),'instructions':len(fn['code']),
                      'pex_sha256':hashlib.sha256(raw).hexdigest(),
                      'psc_sha256':hashlib.sha256(psc.read_bytes()).hexdigest()})
    return functions, files, sorted(methods)


@dataclass
class Scenario:
    speaker: str = 'nivea'
    stage: int = 10
    rank: int = -1
    mate: bool = False
    wait: float = 0.0
    count: float = 0.0
    dead: bool = False
    combat: bool = False
    primary: str | None = None
    nff: bool = False
    nff_speaker: str | None = None
    delay: int = 0
    ticks: int = 0
    calls: list = field(default_factory=list)

    def engine(self, target, method, args):
        if method=='GetFormFromFile':
            return {(0x805,'NiveaFollower.esp'):'nivea',
                    (0x434F,'nwsFollowerFramework.esp'):'nff' if self.nff else None}[args]
        if method=='GetForm': return {0x5C84E:'faction',0x750BA:'followers',0xBCC98:'count'}[args[0]]
        if method=='GetAlias': return {('followers',0):'primary',('nff',2):'nff_speaker'}[target,args[0]]
        if method=='GetReference': return getattr(self,target)
        if method=='IsRunning': return True
        if method=='GetOwningQuest': return 'owner'
        if method=='GetStage': return self.stage
        if method=='GetValue': return self.count
        if method=='SetStage':
            assert target=='owner' and self.stage<args[0]
            self.stage = args[0]
            self.calls.append('stage'+str(self.stage))
            return True
        if method=='WaitMenuMode':
            assert 0 < args[0] <= 0.201
            self.ticks += 1
            if self.ticks == self.delay: self.mate,self.rank=True,0
            return
        if method in ('SetFollower','FollowerWait','FollowerFollow','DismissFollower'):
            assert target=='followers'
            if method=='SetFollower':
                assert not self.primary and not self.count and args==('nivea',)
                if self.delay==0: self.mate,self.rank=True,0
            else:
                assert (self.nff_speaker if self.nff else self.primary)=='nivea'
                if method=='DismissFollower': assert args==(0,0)
            self.calls.append(method)
            return
        assert target=='nivea', (method,target)
        if method=='OpenInventory':
            assert args==(False,)
            self.calls.append(method)
            return
        if method=='GetActorValue': assert args==('WaitingForPlayer',)
        if method=='GetFactionRank': assert args==('faction',)
        return {'IsDead':self.dead,'IsInCombat':self.combat,'IsPlayerTeammate':self.mate,
                'GetActorValue':self.wait,'GetFactionRank':self.rank}[method]

    def run(self,code):
        env = {'akSpeakerRef':self.speaker,'Self':'info'}
        def val(v):
            if not isinstance(v,str): return v
            if v.startswith('"'): return v[1:-1]
            return env[v]
        pc=0
        for _ in range(350):
            op,*argv=code[pc]
            nxt=pc+1
            a=argv[0]
            if op=='return': return
            if op=='jmp': nxt=pc+a
            elif op=='jmpt' and val(a): nxt=pc+argv[1]
            elif op=='jmpf' and not val(a): nxt=pc+argv[1]
            elif op in ('jmpt','jmpf'): pass
            elif op in ('assign','cast'): env[a]=val(argv[1])
            elif op=='eq': env[a]=val(argv[1])==val(argv[2])
            elif op=='gte': env[a]=val(argv[1])>=val(argv[2])
            elif op=='lt': env[a]=val(argv[1])<val(argv[2])
            elif op=='iadd': env[a]=val(argv[1])+val(argv[2])
            elif op in ('callmethod','callstatic'):
                target,method=(val(argv[1]),a) if op=='callmethod' else (a,argv[1])
                env[argv[2]]=self.engine(target,method,tuple(map(val,argv[4:])))
            else: raise ValueError(op)
            pc=nxt
        raise AssertionError('instruction limit')


def simulate(functions):
    total=0
    def case(action, expected, **params):
        nonlocal total
        s = Scenario(**params)
        s.run(functions[action])
        assert s.calls==expected and s.ticks<=6, (action,params,expected,s)
        total+=1
    case('GREETING_001',['stage10'],stage=0)
    case('GREETING_001',[],stage=20)
    case('GREETING_003',['stage20'],mate=True,rank=0)
    case('GREETING_003',[],mate=True,rank=-1)
    for action in build.ACTIONS:
        for guard in ({'speaker':'other'},{'dead':True},{'combat':True}):
            case(action,[],**guard)
    for action,stage in (('RECRUIT_001',10),('FOLLOW_006',20)):
        success=['SetFollower']+(['stage20'] if stage==10 else [])
        case(action,success,stage=stage)
        for ticks in [1,3,6,7,99]:
            case(action,success if ticks<=6 else ['SetFollower'],stage=stage,nff=True,delay=ticks)
        for guard in ({'count':1.0},{'primary':'other'},{'mate':True},{'rank':0}):
            case(action,[],stage=stage,**guard)
        case(action,[],stage=30-stage)
    for n,cmd in enumerate(['FollowerWait','FollowerFollow','OpenInventory','DismissFollower'],2):
        key=f'FOLLOW_{n:03}'
        params=dict(stage=20,rank=0,mate=True,wait=float(n==3))
        case(key,[cmd],primary='nivea',**params)
        case(key,[cmd],nff=True,nff_speaker='nivea',**params)
        for invalid in ({'rank':-1},{'mate':False},{'combat':True},{'speaker':'other'}):
            case(key,[],primary='nivea',**(params|invalid))
        if n!=4:
            case(key,[],**params)
            case(key,[],primary='other',**params)
            case(key,[],nff=True,nff_speaker='other',**params)
            case(key,[],nff=True,nff_speaker=None,**params)
            case(key,[],nff=True,nff_speaker='nivea',primary='other',**params)
        if n in (2,3):
            case(key,[],primary='nivea',**(params|{'wait':1.0-params['wait']}))
    return total


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--local', type=Path, nargs='?', const=GAME_ROOT, help='Also check installed game and NFF contracts')
    args=ap.parse_args()
    functions, files, methods=verify_structure(Scripts(args.local) if args.local else None)
    cases=simulate(functions)
    report={'files':files,'methods':methods,'mock_scenarios_passed':cases,
            'local_game_and_nff_signatures_checked':bool(args.local),'in_game_tested':False}
    out=build.ROOT/('verified-local.json' if args.local else 'verified-offline.json')
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'{len(files)} PEX verified, {len(methods)} methods, {cases} simulated cases passed, local={bool(args.local)}')

