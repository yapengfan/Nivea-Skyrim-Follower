"""Deliberate single-field defects in isolated copies. Never write to the plugin or MO2."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import struct,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
QA=ROOT/'qa'
DLL=QA/'check/bin/Release/net8.0/Check.dll'

def main():
    path=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'build/Data/NiveaFollower.esp'
    source=path.read_bytes()
    u=lambda off:struct.unpack_from('<I',source,off)[0]
    index={}
    pos=0
    while pos<len(source):
        if source[pos:pos+4]==b'GRUP':
            pos+=24
            continue
        index[u(pos+12)]=pos
        pos+=24+u(pos+4)
    def field(local,tag,last=False):
        start=index[0x1000000+local]
        off=start+24
        found=[]
        while off<start+24+u(start+4):
            if source[off:off+4]==tag.encode():found.append(off+6)
            off+=6+struct.unpack_from('<H',source,off+4)[0]
        return found[-1 if last else 0]
    defects={
        'legacy_record':(field(0x4101,'FLTV')+2,'record or parent changed'),
        'starts_on_load':(field(0x6000,'DNAM'),'journal isolation'),
        'no_completion':(field(0x6000,'QSDT',True),'stage side effect'),
        'bad_destination':(field(0x6000,'NNAM',True)+2,'objective text'),
        'wrong_target_alias':(field(0x6000,'QSTA'),'navigation target'),
        'wrong_inn_cell':(field(0x6000,'CTDA')+12,'navigation inn condition'),
        'reserved_coast_alias':(field(0x6000,'FNAM',True),'navigation alias identity or flags'),
        'wrong_inn_reference':(field(0x6000,'ALFR'),'navigation reference'),
        'unreadable_proof':(field(0x6001,'DESC')+2,'inventory proof'),
        'wrong_model':(field(0x6001,'MODL')+2,'inventory proof'),
        'one_caption_speaker':(field(0x6201,'DESC')+2,'message 6201'),
        'notification_instead_of_prompt':(field(0x630A,'DNAM'),'message 630A'),
        'wrong_archive_button':(field(0x6401,'ITXT',True)+2,'message 6401'),
        'wrong_subtitle':(field(0x7001,'NAM1')+2,'subtitle'),
        'lost_continuation':(field(0x7001,'ENAM'),'id/flags/prompt'),
        'wrong_first_link':(field(0x70C9,'TCLT'),'continuation'),
        'wrong_gate':(field(0x70C9,'CTDA',True)+6,'CTDA'),
        'wrong_shared_silence':(field(0x70C9,'DNAM'),'shared pause'),
        'wrong_fragment':(source.index(b'Fragment_2',field(0x7001,'VMAD'))+9,'VMAD')
    }
    rejected={}
    with TemporaryDirectory(prefix='Q30isolated-') as tmp:
        dest=Path(tmp)/'NiveaFollower.esp'
        def probe(blob):
            dest.write_bytes(blob)
            return subprocess.run(['dotnet',str(DLL),str(dest),'--plugin-only'],capture_output=True,
                                    encoding='utf-8',cwd=ROOT,timeout=90)
        control=probe(source)
        assert control.returncode==0,control.stderr
        for label,(offset,reason) in defects.items():
            b=bytearray(source)
            b[offset]^=2 if label in ('wrong_first_link','wrong_shared_silence') else 1
            result=probe(b)
            assert result.returncode!=0 and reason in result.stderr,(label,result.stderr)
            rejected[label]=result.stderr.strip()
            print('PASS',label,flush=True)
    assert sha256(path.read_bytes()).digest()==sha256(source).digest()
    out=dict(control_sha256=sha256(source).hexdigest(),mutations=len(rejected),expected_rejections=rejected)
    (QA/'native30_negative.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
if __name__=='__main__':main()
