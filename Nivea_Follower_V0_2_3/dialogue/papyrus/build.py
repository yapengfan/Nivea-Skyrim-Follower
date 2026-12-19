"""Build the V0.2.2 NFF-specific Nivea TopicInfo fragments. No CK or installed mod is modified."""
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parent
ACTIONS = ('GREETING_001','GREETING_003','RECRUIT_001','FOLLOW_002','FOLLOW_003',
           'FOLLOW_004','FOLLOW_005','FOLLOW_006')


def fragment(action):
    """Target the installed NFF controller; never write its alias slots directly."""
    lines = []
    recruit = action in ('RECRUIT_001','FOLLOW_006')
    nff_file = 'nwsFollowerFramework.esp'
    no_nff = 'Nivea: NFF controller unavailable.'
    inconsistent = 'Nivea: check NFF follower status.'
    full = 'Nivea: no free NFF follower slot.'
    def emit(*seq):
        lines.extend(seq)
    def trace(text):
        emit(f'Debug.Trace("[Niv022] {action} {text}", 0)')
    def stop_if(test, reason, message=None):
        emit('If '+test)
        trace('STOP '+reason)
        if recruit and message:
            emit(f'Debug.Notification("{message}")')
        emit('Return', 'EndIf')
    def require(var, message=None):
        stop_if('!'+var, 'missing '+var, message)
    def find(cls, name, formid, plugin=None, message=None):
        if plugin:
            emit(f'rawForm = Game.GetFormFromFile({formid}, "{plugin}")')
        else:
            emit(f'rawForm = Game.GetForm({formid})')
        emit(f'{cls} {name} = rawForm As {cls}')
        require(name, message)
    def current():
        emit('isMate = speaker.IsPlayerTeammate()', 'rank = speaker.GetFactionRank(currentFaction)')
    def member_check():
        stop_if('!memberSlot', 'no NFF member alias', inconsistent)
        emit('ObjectReference memberRef = memberSlot.GetReference()')
        stop_if('memberRef != akSpeakerRef', 'NFF member mismatch', inconsistent)
        stop_if('!isMate', 'not teammate', inconsistent)
        stop_if('rank < 0', 'current faction rank negative', inconsistent)
    def stage(num):
        emit(f'If stageNow < {num}',f'Bool recorded = owner.SetStage({num})')
        stop_if('!recorded',f'stage {num} not recorded','Nivea: check quest stage.')
        trace(f'wrote stage {num}')
        emit('EndIf')

    trace('begin')
    emit('Form rawForm')
    find('ObjectReference','expectedRef','0x805','NiveaFollower.esp')
    stop_if('expectedRef != akSpeakerRef', 'wrong reference')
    emit('Actor speaker = akSpeakerRef As Actor')
    require('speaker')
    emit('Bool unavailable = speaker.IsDead()')
    stop_if('unavailable','dead')
    emit('unavailable = speaker.IsInCombat()')
    stop_if('unavailable','in combat','Nivea: try after combat.')
    emit('Quest owner = Self.GetOwningQuest()')
    require('owner','Nivea: dialogue quest unavailable.')
    emit('Int stageNow = owner.GetStage()')
    if action == 'GREETING_001':
        stage(10)
        trace('done')
        return lines
    find('Faction','currentFaction','0x5C84E',message=inconsistent)
    emit('Bool isMate','Int rank')
    current()
    if recruit:
        if action=='RECRUIT_001':
            emit('If stageNow != 0')
            stop_if('stageNow != 10','not stage 0 or 10','Nivea: reopen dialogue.')
            emit('EndIf')
        else:
            stop_if('stageNow != 20','not stage 20','Nivea: reopen dialogue.')
        stop_if('isMate','already teammate',inconsistent)
        stop_if('rank >= 0','already in current faction',inconsistent)

    find('Quest','nffQuest','0x434F',nff_file,no_nff)
    emit('Bool running = nffQuest.IsRunning()')
    stop_if('!running','NFF quest not running',no_nff)
    emit('nwsFollowerControllerScript controller = nffQuest As nwsFollowerControllerScript')
    require('controller',no_nff)
    # NFF SearchAlias clamps its own max global if above 10. Do not trigger that path.
    find('GlobalVariable','maxFollowers','0x38895D',nff_file,no_nff)
    emit('Float limit = maxFollowers.GetValue()')
    stop_if('limit < 1.0','NFF max below 1',full)
    stop_if('limit > 10.0','unsupported NFF max above 10','Nivea: unsupported NFF slot limit.')
    emit('ReferenceAlias memberSlot = controller.SearchAlias(speaker, 1)')
    if recruit:
        stop_if('memberSlot','already managed by NFF',inconsistent)
        emit('ReferenceAlias vacancy = controller.SearchAlias(speaker, 0)')
        stop_if('!vacancy','NFF capacity reached',full)
        emit('ObjectReference occupant = vacancy.GetReference()')
        stop_if('occupant','NFF vacancy occupied',full)
        # NFF's own OnUpdate dispatches RecruitAction(actor, 1, -1).
        # -1 rechecks availability instead of forcing a numeric slot.
        trace('NFF RecruitAction auto-slot')
        emit('controller.RecruitAction(speaker, 1, -1)',
             'memberSlot = controller.SearchAlias(speaker, 1)')
        current()
    member_check()
    if recruit or action=='GREETING_003':
        stage(20)
    elif action=='FOLLOW_004':
        trace('open inventory')
        emit('speaker.OpenInventory(False)')
    elif action in ('FOLLOW_002','FOLLOW_003'):
        wait = action=='FOLLOW_002'
        before,after = ('0.0','1.0') if wait else ('1.0','0.0')
        emit('Float waiting = speaker.GetActorValue("WaitingForPlayer")')
        stop_if('waiting != '+before,'unexpected wait state')
        trace('NFF wait' if wait else 'NFF resume')
        emit('controller.FollowerWaitHere(speaker, 0, 0)' if wait
             else 'controller.FollowerFollowMe(speaker, 0)')
        emit('waiting = speaker.GetActorValue("WaitingForPlayer")')
        stop_if('waiting != '+after,'wait state unchanged')
    elif action=='FOLLOW_005':
        trace('NFF RemoveFollower')
        emit('controller.RemoveFollower(speaker, 0, 0)',
             'memberSlot = controller.SearchAlias(speaker, 1)')
        stop_if('memberSlot','still managed by NFF')
        current()
        stop_if('isMate','still teammate')
        stop_if('rank >= 0','still in current faction')
    else:
        raise ValueError(action)
    trace('done')
    return lines


def source(action):
    result = ['Scriptname Niv02_'+action+' Extends TopicInfo Hidden', '',
              'Function Fragment_0(ObjectReference akSpeakerRef)']
    indent = 1
    for line in fragment(action):
        word = line.split()[0]
        if word in ('Else','EndIf','EndWhile'): indent -= 1
        assert indent > 0
        result.append('    '*indent+line)
        if word in ('Else','If','While'): indent += 1
    assert indent == 1
    return '\n'.join(result+['EndFunction',''])


# This is a compact assembler for only the PSC constructs used above, not a
# replacement for the Bethesda compiler. It rejects unsupported expressions.
def literal(token, names):
    if token in names: return token
    if token in ('True','False'): return token=='True'
    if token.startswith('"') and token.endswith('"'): return token
    if '.' in token: return float(token)
    return int(token,0)


def assemble(src):
    lines = [s.strip() for s in src.splitlines() if s.strip()]
    assert re.fullmatch(r'Scriptname Niv02_\w+ Extends TopicInfo Hidden', lines[0])
    assert lines[1]=='Function Fragment_0(ObjectReference akSpeakerRef)'
    assert lines[-1]=='EndFunction'
    name = lines[0].split()[1]
    args = [('akSpeakerRef','ObjectReference')]
    local = {'::NoneVar':'None', '::cmp':'Bool'}
    code, blocks = [], []
    def operand(text):
        return literal(text, set(local)|{'akSpeakerRef'})
    def patch(pos, dest):
        code[pos] = (*code[pos][:-1],dest-pos)
    for line in lines[2:-1]:
        if line == 'Return':
            code.append(('return',None))
        elif line.startswith(('If ','While ')):
            start = len(code)
            kind, cond = line.split(' ',1)
            if ' ' in cond:
                a, op, b = cond.split()
                inst = {'==':'eq','!=':'eq','>=':'gte','<':'lt','>':'gt'}[op]
                code.append((inst,'::cmp',operand(a),operand(b)))
                jump, var = ('jmpt' if op=='!=' else 'jmpf'), '::cmp'
            else:
                jump, var = ('jmpt' if cond.startswith('!') else 'jmpf'), operand(cond.lstrip('!'))
            blocks.append((kind,start,len(code)))
            code.append((jump,var,0))
        elif line == 'Else':
            kind,start,jump = blocks.pop()
            assert kind=='If'
            patch(jump,len(code)+1)
            blocks.append(('Else',start,len(code)))
            code.append(('jmp',0))
        elif line in ('EndIf','EndWhile'):
            kind,start,jump = blocks.pop()
            if line=='EndWhile':
                assert kind=='While'
                code.append(('jmp', start-len(code)))
            else:
                assert kind in ('If','Else')
            patch(jump,len(code))
        else:
            if ' = ' in line:
                left, expr = line.split(' = ',1)
            elif '(' in line:
                left, expr = '::NoneVar', line
            else:
                left, expr = line, None
            if ' ' in left:
                typ, dest = left.split()
                assert dest not in local
                local[dest] = typ
            else:
                dest = left
                assert dest in local
            if expr is None: continue
            if ' As ' in expr:
                srcname, casttype = expr.split(' As ')
                assert local[dest] == casttype
                code.append(('cast',dest,operand(srcname)))
            elif ' + ' in expr:
                a,b = expr.split(' + ')
                code.append(('iadd',dest,operand(a),operand(b)))
            elif '(' in expr:
                owner, method, rawargs = re.fullmatch(r'(\w+)\.(\w+)\((.*)\)',expr).groups()
                values = [operand(arg) for arg in rawargs.split(', ')] if rawargs else []
                if method=='SetStage' and dest=='::NoneVar': dest='::cmp'
                if owner in ('Game','Debug'):
                    code.append(('callstatic',owner,method,dest,len(values),*values))
                else:
                    assert owner in local or owner=='Self'
                    code.append(('callmethod',method,owner,dest,len(values),*values))
            else:
                code.append(('assign',dest,operand(expr)))
    assert not blocks
    code.append(('return',None))
    return name, args, list(local.items()), code


def u16(n): return struct.pack('>H',n)
def u32(n): return struct.pack('>I',n)
def string(s):
    data=s.encode('utf-8')
    return u16(len(data))+data


def pack_pex(name,args,locals_,code):
    index = {}
    def ref(s):
        return u16(index.setdefault(s,len(index)))
    def value(v):
        if v is None: return b'\0'
        if isinstance(v,bool): return struct.pack('>BB',5,v)
        if isinstance(v,int): return struct.pack('>Bi',3,v)
        if isinstance(v,float): return struct.pack('>Bf',4,v)
        if v.startswith('"'): return b'\2'+ref(v[1:-1])
        return b'\1'+ref(v)
    opcodes={'iadd':1,'assign':13,'cast':14,'eq':15,'lt':16,'gt':18,'gte':19,
             'jmp':20,'jmpt':21,'jmpf':22,'callmethod':23,'callstatic':25,'return':26}
    def instr(commands):
        return u16(len(commands))+b''.join(bytes([opcodes[op]])+b''.join(map(value,vs)) for op,*vs in commands)
    def decl(items):
        return u16(len(items))+b''.join(ref(k)+ref(v) for k,v in items)
    def func(fn,ret,parameters,variables,body):
        return (ref(fn)+ref(ret)+ref('')+u32(0)+b'\0'+decl(parameters)+decl(variables)+instr(body))
    script=ref(name)
    flags=u16(2)+ref('hidden')+b'\0'+ref('conditional')+b'\1'
    content=(ref('TopicInfo')+ref('')+u32(1)+ref('')+u16(0)+u16(0)+u16(1)+ref('')+u16(3)
             +func('GetState','String',[],[],[('return','::State')])
             +func('GotoState','None',[('newState','String')],[('::NoneVar','None')],
                   [('callmethod','onEndState','self','::NoneVar',0),('assign','::State','newState'),
                    ('callmethod','onBeginState','self','::NoneVar',0)])
             +func('Fragment_0','None',args,locals_,code))
    # Fixed build stamp, no workstation or user metadata.
    header=(bytes.fromhex('FA57C0DE03020001')+struct.pack('>Q',1797724800)
            +string(name+'.psc')+string('Nivea')+string('Offline'))
    table=u16(len(index))+b''.join(map(string,index))
    return header+table+b'\0'+flags+u16(1)+script+u32(len(content)+4)+content


if __name__=='__main__':
    (ROOT/'Scripts').mkdir(exist_ok=True)
    (ROOT/'Source').mkdir(exist_ok=True)
    for act in ACTIONS:
        text=source(act)
        parsed=assemble(text)
        data=pack_pex(*parsed)
        (ROOT/'Source'/(parsed[0]+'.psc')).write_text(text,encoding='ascii',newline='\r\n')
        (ROOT/'Scripts'/(parsed[0]+'.pex')).write_bytes(data)
        print(parsed[0],len(parsed[-1]),'instructions',len(data),'bytes')
