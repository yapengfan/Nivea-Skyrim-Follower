"""Decode built PEX, compare API contracts to local game files and test guarded calls."""
from dataclasses import dataclass, field
import hashlib
import json

from . import build
from .inspect_pex import Scripts, PexReader


def verify_structure(game, nff, read):
    functions = {}
    methods = set()
    files = []
    if game:
        base = game.load('TIF__0005C83B')
        wrapper = game.nff()
        assert base.parent == 'TopicInfo'
        assert wrapper.funcs['','SpeakerREF']['code'][0][-2:] == (0x434F, '"nwsFollowerFramework.esp"')
        assert nff.script=='nwsFollowerControllerScript' and nff.parent=='Quest'
        assert any(i[1:2]==('RecruitAction',) and i[-2:]==(1,-1) for i in nff.funcs['','OnUpdate']['code'])
    for action in build.ACTIONS:
        name = 'Niv02_'+action
        psc = build.ROOT/'Source'/(name+'.psc')
        text = psc.read_text(encoding='ascii')
        assert text == build.source(action)
        assembled = build.pack_pex(*build.assemble(text))
        raw = read('Scripts/'+name+'.pex') if read else assembled
        assert raw == assembled, name+' bytecode mismatch'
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
            elif op in ('eq','gte','lt','gt'):
                assert typ(args[0])=='bool' and typ(args[1])==typ(args[2])
            elif op in ('callmethod','callstatic'):
                cls,method=(locals_[args[1]],args[0]) if op=='callmethod' else args[:2]
                assert method not in {'ForceRefTo','Clear','SetValue','SetPlayerTeammate','SetFactionRank'}
                methods.add(f'{cls}.{method}')
                if game:
                    refs = [nff] if cls==nff.script else [game.load(cls)]
                    for ref in refs:
                        sig = ref.funcs['',method]
                        assert len(sig['args'])==args[3]==len(args)-4
                        assert sig['flags']&1 == int(op=='callstatic')
                        assert sig['ret'].lower()==typ(args[2])
                        assert [a[1].lower() for a in sig['args']]==list(map(typ,args[4:]))
        files.append({'name':name,'bytes':len(raw),'instructions':len(fn['code']),
                      'pex_sha256':hashlib.sha256(raw).hexdigest(),
                      'psc_sha256':hashlib.sha256(text.replace('\n','\r\n').encode('ascii')).hexdigest()})
    return functions, files, sorted(methods)


@dataclass
class Scenario:
    speaker: str = 'nivea'
    stage: int = 10
    rank: int = -1
    mate: bool = False
    wait: float = 0.0
    dead: bool = False
    combat: bool = False
    limit: float = 3.0
    slots: dict = field(default_factory=dict)
    nff: bool = True
    running: bool = True
    controller: bool = True
    failure: str = ''
    calls: list = field(default_factory=list)
    log: list = field(default_factory=list)
    messages: list = field(default_factory=list)
    search_code: dict | None = None

    def search(self, mode):
        assert 1.0 <= self.limit <= 10.0
        expected=None
        for i in range(2+int(self.limit)):
            if (mode and self.slots.get(i)=='nivea') or (not mode and i>1 and i not in self.slots):
                expected=f'slot{i}'
                break
        if self.search_code:
            env={'myActor':'nivea','myVal':mode,'::varScript_var':'config'}
            actual=self.run(self.search_code['code'],env,dict(self.search_code['locals']))
            assert expected==actual, (expected,actual,self.slots,mode)
        return expected

    def engine(self, target, method, args):
        if method=='Trace':
            assert args[0].startswith('[Niv022] ') and args[1]==0
            self.log.append(args[0])
            return
        if method=='Notification':
            self.messages.append(args[0])
            return
        if method=='GetFormFromFile':
            return {(0x805,'NiveaFollower.esp'):'nivea',
                    (0x434F,'nwsFollowerFramework.esp'):'nff' if self.nff else None,
                    (0x38895D,'nwsFollowerFramework.esp'):'max'}[args]
        if method=='GetForm': return {0x5C84E:'faction'}[args[0]]
        if method=='GetAlias':
            assert target=='followers'
            return f'slot{args[0]}'
        if method=='GetReference':
            assert target.startswith('slot')
            actor=self.slots.get(int(target[4:]))
            if self.failure=='last_second_collision' and not actor and not self.in_search:
                return 'other'
            return actor
        if method=='IsRunning': return self.running
        if method=='GetOwningQuest': return 'owner'
        if method=='GetStage': return self.stage
        if method=='GetValue':
            assert target=='max'
            return self.limit
        if method=='SetStage':
            assert target=='owner' and self.stage<args[0]
            if self.failure=='stage': return False
            self.stage=args[0]
            self.calls.append('stage'+str(self.stage))
            return True
        if target=='nff':
            assert args[0]=='nivea'
            if method=='SearchAlias':
                self.in_search=True
                result=self.search(args[1])
                self.in_search=False
                return result
            self.calls.append(method)
            if method=='RecruitAction':
                assert args==('nivea',1,-1)
                assert self.search(1) is None
                slot=self.search(0)
                assert slot and int(slot[4:])>=2 and int(slot[4:]) not in self.slots
                if self.failure=='refuse': return
                self.slots[int(slot[4:])]='nivea'
                self.mate=self.failure!='teammate'
                self.rank=-1 if self.failure=='faction' else 0
                return
            slot=self.search(1)
            assert slot and self.slots[int(slot[4:])]=='nivea'
            if method=='RemoveFollower':
                assert args==('nivea',0,0)
                if self.failure=='refuse': return
                del self.slots[int(slot[4:])]
                self.mate,self.rank,self.wait=False,-1,0.0
            elif method=='FollowerWaitHere':
                assert args==('nivea',0,0)
                if self.failure!='refuse': self.wait=1.0
            elif method=='FollowerFollowMe':
                assert args==('nivea',0)
                if self.failure!='refuse': self.wait=0.0
            else: raise ValueError(method)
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

    def run(self,code,env=None,locals_=None):
        if env is None: env={'akSpeakerRef':self.speaker,'Self':'info'}
        def val(v):
            if not isinstance(v,str): return v
            if v.startswith('"'): return v[1:-1]
            return env[v]
        pc=0
        for _ in range(1000):
            op,*argv=code[pc]
            nxt=pc+1
            a=argv[0]
            if op=='return': return val(a)
            if op=='jmp': nxt=pc+a
            elif op=='jmpt' and val(a): nxt=pc+argv[1]
            elif op=='jmpf' and not val(a): nxt=pc+argv[1]
            elif op in ('jmpt','jmpf'): pass
            elif op=='propget':
                assert val(argv[1])=='config'
                env[argv[2]]={'nwsFollowerMaxCount':'max','DialogueFollower':'followers'}[a]
            elif op=='assign': env[a]=val(argv[1])
            elif op=='cast':
                value=val(argv[1])
                if locals_:
                    value={'bool':bool,'int':int}.get(locals_[a].lower(),lambda x:x)(value)
                if a=='controller' and not self.controller: value=None
                env[a]=value
            elif op=='not': env[a]=not val(argv[1])
            elif op=='eq': env[a]=val(argv[1])==val(argv[2])
            elif op=='gte': env[a]=val(argv[1])>=val(argv[2])
            elif op=='gt': env[a]=val(argv[1])>val(argv[2])
            elif op=='lt': env[a]=val(argv[1])<val(argv[2])
            elif op=='iadd': env[a]=val(argv[1])+val(argv[2])
            elif op in ('callmethod','callstatic'):
                target,method=(val(argv[1]),a) if op=='callmethod' else (a,argv[1])
                env[argv[2]]=self.engine(target,method,tuple(map(val,argv[4:])))
            else: raise ValueError(op)
            pc=nxt
        raise AssertionError('instruction limit')


def simulate(functions,nff):
    total=0
    def case(action, expected, stopped=False, notice=False, **params):
        nonlocal total
        params['slots']=dict(params.get('slots',{}))
        others={k:v for k,v in params['slots'].items() if v!='nivea'}
        s=Scenario(**params, search_code=nff.funcs['','SearchAlias'] if nff else None)
        s.run(functions[action])
        assert s.calls==expected, (action,params,expected,s.calls,s.log)
        assert others=={k:v for k,v in s.slots.items() if v!='nivea'}
        assert s.log[0]==f'[Niv022] {action} begin'
        assert (' STOP ' in s.log[-1])==stopped
        assert bool(s.messages)==notice
        total+=1
    case('GREETING_001',['stage10'],stage=0)
    case('GREETING_001',[],stage=20)
    case('GREETING_003',['stage20'],mate=True,rank=0,slots={2:'nivea'})
    case('GREETING_003',[],True,mate=True,rank=-1,slots={2:'nivea'})
    for action in build.ACTIONS:
        for guard in ({'speaker':'other'},{'dead':True},{'combat':True}):
            case(action,[],True,'combat' in guard and action in ('RECRUIT_001','FOLLOW_006'),**guard)
    for action,stage in (('RECRUIT_001',0),('RECRUIT_001',10),('FOLLOW_006',20)):
        success=['RecruitAction']+(['stage20'] if stage!=20 else [])
        case(action,success,stage=stage)
        for capacity in range(1,11):
            # Simulate other party members even when vanilla Alias 0 is filled.
            full={i:'other'+str(i) for i in range(capacity+2)}
            case(action,[],True,True,stage=stage,slots=full,limit=float(capacity))
            for free in range(2,capacity+2):
                slots={k:v for k,v in full.items() if k!=free}
                case(action,success,stage=stage,slots=slots,limit=float(capacity))
        for guard in ({'nff':False},{'running':False},{'controller':False},{'mate':True},{'rank':0},
                      {'limit':0.0},{'limit':11.0},{'slots':{0:'nivea'}},{'slots':{2:'nivea'}},
                      {'failure':'last_second_collision'}):
            case(action,[],True,True,stage=stage,**guard)
        for fail in ('refuse','teammate','faction'):
            case(action,['RecruitAction'],True,True,stage=stage,failure=fail)
        if stage!=20: case(action,['RecruitAction'],True,True,stage=stage,failure='stage')
        case(action,[],True,True,stage=20 if stage!=20 else 0)
    for n,cmd in enumerate(['FollowerWaitHere','FollowerFollowMe','OpenInventory','RemoveFollower'],2):
        key=f'FOLLOW_{n:03}'
        params=dict(stage=20,rank=0,mate=True,wait=float(n==3),slots={0:'other',2:'third',3:'nivea'})
        case(key,[cmd],**params)
        for invalid in ({'rank':-1},{'mate':False},{'combat':True},{'speaker':'other'},
                        {'nff':False},{'controller':False},{'slots':{0:'other',2:'other2'}}):
            case(key,[],True,**(params|invalid))
        if n in (2,3):
            case(key,[],True,**(params|{'wait':1.0-params['wait']}))
        if n!=4: case(key,[cmd],True,**params,failure='refuse')
    return total


def run(read=None, mo2=None):
    game=Scripts(mo2) if mo2 else None
    hashes={}
    nff=None
    if game:
        controller,esp=game.controller_paths()
        nff=PexReader(controller.read_bytes())
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (controller,esp)}
        assert hashes['nwsFollowerFramework.esp']=='ce41d1cf8e8deeaf9584c6533a4522b3e860b299c97161c023f1951b007bb5a5'
        assert hashes['nwsFollowerControllerScript.pex']=='56978adf0975177773ea1ce8e212d774bc3df154b8ffe970e2eac0bedd3011c5'
    functions,files,methods=verify_structure(game,nff,read)
    cases=simulate(functions,nff)
    report=json.loads((build.ROOT/'verified-local.json').read_text(encoding='utf-8'))
    assert files==report['files'] and methods==report['methods']
    assert cases==307==report['mock_scenarios_passed']
    if game: assert hashes==report['nff_sha256']
    print(f'PASS {len(files)} PEX, {len(methods)} calls, {cases} simulations, local NFF signatures={bool(game)}')
    return {row['name'] for row in files}
