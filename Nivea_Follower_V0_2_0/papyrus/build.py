"""Build the eight original Nivea TopicInfo fragments. No CK or installed mod is modified."""
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parent
ACTIONS = ('GREETING_001','GREETING_003','RECRUIT_001','FOLLOW_002','FOLLOW_003',
           'FOLLOW_004','FOLLOW_005','FOLLOW_006')


def fragment(action):
    # Deliberately keep an explicit variable at each conversion and engine boundary.
    lines = []
    def emit(*seq):
        lines.extend(seq)
    def stop_if(test):
        emit('If '+test, 'Return', 'EndIf')
    def require(var):
        stop_if('!'+var)
    def find(cls, name, formid, plugin=None):
        if plugin:
            emit(f'rawForm = Game.GetFormFromFile({formid}, "{plugin}")')
        else:
            emit(f'rawForm = Game.GetForm({formid})')
        emit(f'{cls} {name} = rawForm As {cls}')
        require(name)
    def current():
        emit('isMate = speaker.IsPlayerTeammate()', 'rank = speaker.GetFactionRank(currentFaction)')
    def confirm(checked=False):
        if not checked:
            require('isMate')
            stop_if('rank < 0')
        emit('stageNow = owner.GetStage()', 'If stageNow < 20', 'owner.SetStage(20)', 'EndIf')
    emit('Form rawForm')
    find('ObjectReference', 'expectedRef', '0x805', 'NiveaFollower.esp')
    stop_if('expectedRef != akSpeakerRef')
    emit('Actor speaker = akSpeakerRef As Actor')
    require('speaker')
    emit('Bool unavailable = speaker.IsDead()')
    stop_if('unavailable')
    emit('unavailable = speaker.IsInCombat()')
    stop_if('unavailable')
    emit('Quest owner = Self.GetOwningQuest()')
    require('owner')
    emit('Int stageNow = owner.GetStage()')
    if action == 'GREETING_001':
        emit('If stageNow == 0', 'owner.SetStage(10)', 'EndIf')
        return lines
    find('Faction', 'currentFaction', '0x5C84E')
    emit('Bool isMate', 'Int rank')
    current()
    if action == 'GREETING_003':
        confirm()
        return lines
    recruit = action in ('RECRUIT_001','FOLLOW_006')
    if recruit:
        stop_if('stageNow != '+('10' if action=='RECRUIT_001' else '20'))
        stop_if('isMate')
        stop_if('rank >= 0')
    else:
        require('isMate')
        stop_if('rank < 0')
    if action == 'FOLLOW_004':
        emit('speaker.OpenInventory(False)')
        return lines
    if action in ('FOLLOW_002','FOLLOW_003'):
        emit('Float waiting = speaker.GetActorValue("WaitingForPlayer")')
        stop_if('waiting != '+('0.0' if action=='FOLLOW_002' else '1.0'))
    find('Quest','followerQuest','0x750BA')
    emit('Bool running = followerQuest.IsRunning()')
    require('running')
    emit('DialogueFollowerScript controller = followerQuest As DialogueFollowerScript')
    require('controller')
    emit('Alias slot = followerQuest.GetAlias(0)', 'ReferenceAlias primarySlot = slot As ReferenceAlias')
    require('primarySlot')
    emit('ObjectReference occupant = primarySlot.GetReference()')
    if recruit:
        stop_if('occupant')
        find('GlobalVariable', 'countGlobal', '0xBCC98')
        emit('Float countNow = countGlobal.GetValue()')
        stop_if('countNow != 0.0')
        emit('controller.SetFollower(akSpeakerRef)', 'Int attempts = 0',
             'While attempts < 6')
        current()
        emit('If isMate','If rank >= 0')
        confirm(checked=True)
        emit('Return','EndIf','EndIf','Utility.WaitMenuMode(0.2)',
             'attempts = attempts + 1','EndWhile')
        current()
        confirm()
        return lines
    # Stock DialogueFollowerScript uses Alias 0. NFF uses a speaker alias populated
    # on activation. Read it only, with no fallback to a different follower.
    emit('If occupant')
    stop_if('occupant != akSpeakerRef')
    emit('EndIf', 'rawForm = Game.GetFormFromFile(0x434F, "nwsFollowerFramework.esp")',
         'Quest nff = rawForm As Quest','If nff',
         'running = nff.IsRunning()')
    require('running')
    emit('slot = nff.GetAlias(2)', 'ReferenceAlias speakerSlot = slot As ReferenceAlias')
    require('speakerSlot')
    emit('ObjectReference nffSpeaker = speakerSlot.GetReference()')
    stop_if('nffSpeaker != akSpeakerRef')
    emit('Else')
    require('occupant')
    emit('EndIf')
    emit({'FOLLOW_002':'controller.FollowerWait()', 'FOLLOW_003':'controller.FollowerFollow()',
          'FOLLOW_005':'controller.DismissFollower(0, 0)'}[action])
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
                inst = {'==':'eq','!=':'eq','>=':'gte','<':'lt'}[op]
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
                if owner in ('Game','Utility'):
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
    opcodes={'iadd':1,'assign':13,'cast':14,'eq':15,'lt':16,'gte':19,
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
    header=(bytes.fromhex('FA57C0DE03020001')+struct.pack('>Q',1797552000)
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

