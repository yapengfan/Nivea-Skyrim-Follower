"""Read-only probe for Skyrim SE's PEX 3.2 and uncompressed script entries in v105 BSAs."""
from pathlib import Path
import io
import struct


OP = ('nop iadd fadd isub fsub imul fmul idiv fdiv imod not ineg fneg assign cast '
      'eq lt lte gt gte jmp jmpt jmpf callmethod callparent callstatic return '
      'strcat propget propset array_create array_length getelement setelement find rfind').split()
ARITY = [0]+[3]*9+[2]*5+[3]*5+[1,2,2,4,3,4,1,3,3,3,2,2,3,3,4,4]


def bsa_scripts(path):
    with path.open('rb') as f:
        magic, version, pos, flags, nd, nf, nl, fl, _ = struct.unpack('<4s8I', f.read(36))
        assert magic == b'BSA\0' and version == 105 and (flags & 3) == 3
        f.seek(pos)
        dirs = [struct.unpack('<QIIQ', f.read(24)) for _ in range(nd)]
        files = []
        for _, count, _, offset in dirs:
            assert f.tell() == offset - fl
            name = f.read(f.read(1)[0])[:-1].decode()
            files.extend([(name,)+struct.unpack('<QII', f.read(16)) for _ in range(count)])
        names = f.read(fl).split(b'\0')
        assert len(files) == nf and len(names) == nf+1
        return {key.decode().lower(): (sz, off) for key, (dirname, _, sz, off) in zip(names, files)
                if dirname == 'scripts' and not flags & 0x104 and sz < (1<<30)}


class PexReader:
    def __init__(self, data):
        self.buf = io.BytesIO(data)
        assert self.buf.read(8) == bytes.fromhex('FA57C0DE03020001')
        self.buf.read(8)
        self.filename, _, _ = [self.string() for _ in range(3)]
        self.names = [self.string() for _ in range(self.short())]
        if self.byte():
            self.buf.read(8)
            for _ in range(self.short()):
                self.buf.read(7)
                self.buf.read(2*self.short())
        self.flags = [(self.name(), self.byte()) for _ in range(self.short())]
        assert self.short() == 1
        self.script = self.name()
        start = self.buf.tell()
        size = self.uint()
        assert start + size == len(data), (start,size,len(data))
        self.parent, self.doc, self.user_flags, self.initial = self.name(), self.name(), self.uint(), self.name()
        self.vars = [(self.name(), self.name(), self.uint(), self.value()) for _ in range(self.short())]
        self.props = []
        for _ in range(self.short()):
            name, typ, doc, flags, kind = self.name(), self.name(), self.name(), self.uint(), self.byte()
            if kind & 4:
                self.props.append((name, typ, self.name()))
            else:
                self.props.append((name, typ, None))
                for mask in (1, 2):
                    if kind & mask:
                        self.function()
        self.funcs = {}
        for _ in range(self.short()):
            state = self.name()
            for _ in range(self.short()):
                name = self.name()
                self.funcs[(state,name)] = self.function()
        assert self.buf.tell() == len(data)

    def byte(self): return self.buf.read(1)[0]
    def short(self): return struct.unpack('>H', self.buf.read(2))[0]
    def uint(self): return struct.unpack('>I', self.buf.read(4))[0]
    def name(self): return self.names[self.short()]
    def string(self): return self.buf.read(self.short()).decode('utf-8',errors='backslashreplace')

    def value(self):
        tag = self.byte()
        if tag == 0: return None
        if tag == 1: return self.name()
        if tag == 2: return '"'+self.name()+'"'
        if tag == 3: return struct.unpack('>i',self.buf.read(4))[0]
        if tag == 4: return struct.unpack('>f',self.buf.read(4))[0]
        if tag == 5: return bool(self.byte())
        raise ValueError(tag)

    def function(self):
        ret, doc, uf, flags = self.name(), self.name(), self.uint(), self.byte()
        args = [(self.name(), self.name()) for _ in range(self.short())]
        locals_ = [(self.name(), self.name()) for _ in range(self.short())]
        code = []
        for _ in range(self.short()):
            opcode = self.byte()
            values = [self.value() for i in range(ARITY[opcode])]
            if 23 <= opcode <= 25:
                values.extend([self.value() for i in range(values[-1])])
            code.append((OP[opcode], *values))
        return dict(ret=ret, args=args, locals=locals_, code=code, flags=flags, user_flags=uf)

    def describe(self, names=(), full=True):
        print(self.script, self.parent, self.flags, self.user_flags)
        for (state,name), func in self.funcs.items():
            if names and name.lower() not in {n.lower() for n in names}: continue
            print(state,name,func['args'],'->',func['ret'])
            if full:
                print('  ', func['locals'])
                for i, inst in enumerate(func['code']):
                    print(' ',i,*inst)


class Scripts:
    def __init__(self, root):
        self.root = root
        matches=list(root.glob('mods/*/Scripts/nwsFollowerControllerScript.pex'))
        if len(matches)!=1:
            raise ValueError('Expected one NFF controller under mods/*/Scripts')
        self.nff_dir=matches[0].parent
        self.bsa = root/'StockGame/Data/Skyrim - Misc.bsa'
        self.entries = bsa_scripts(self.bsa)

    def load(self, name):
        if not name.lower().endswith('.pex'): name += '.pex'
        size, offset = self.entries[name.lower()]
        with self.bsa.open('rb') as f:
            f.seek(offset)
            return PexReader(f.read(size))

    def nff(self):
        path = self.nff_dir/'DialogueFollowerScript.pex'
        return PexReader(path.read_bytes())


    def controller_paths(self):
        directory = self.nff_dir
        return directory/'nwsFollowerControllerScript.pex', directory.parent/'nwsFollowerFramework.esp'
