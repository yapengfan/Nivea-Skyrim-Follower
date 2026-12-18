"""Little endian SE plugin structures. Only the new records are serialized."""
import struct as st, zlib
from pathlib import Path
P = lambda fmt,*items: st.pack('<'+fmt,*items)
I = lambda b,p=0: st.unpack_from('<I',b,p)[0]
U = lambda i: P('I',i)
Z = lambda s: s.encode('utf-8')+b'\0'
def sub(k,b):
    if isinstance(b,str): b=Z(b)
    if isinstance(b,int): b=U(b)
    return k.encode()+P('H',len(b))+b
def record(k,i,parts,f=0):
    data=b''.join(sub(key,v) for key,v in parts)
    return k.encode()+P('IIIIHH',len(data),f,i,0,44,0)+data
def group(k,data,t=0):
    return b'GRUP'+U(24+len(data))+(k.encode() if isinstance(k,str) else U(k))+P('III',t,0,0)+data
def records(b,p=0,end=None,parents=(),choose=None):
    if end is None: end=len(b)
    while p<end:
        tag=b[p:p+4].decode('ascii'); n=I(b,p+4); fid=I(b,p+12)
        if tag=='GRUP':
            assert n>=24 and p+n<=end
            label=b[p+8:p+12]
            if not choose or parents or label.decode() in choose:
                yield from records(b,p+24,p+n,parents+((label,fid),),choose)
            p+=n
        else:
            flags=I(b,p+8); data=b[p+24:p+24+n]; p+=24+n
            if flags&0x40000:
                size=I(data); data=zlib.decompress(data[4:]); assert len(data)==size
            yield tag,fid,flags,data,parents
    assert p==end
def fields(d):
    p=0
    while p<len(d):
        k=d[p:p+4].decode(); n=st.unpack_from('<H',d,p+4)[0]; p+=6
        if k=='XXXX': n=I(d,p); k=d[p+4:p+8].decode(); p+=10
        yield k,d[p:p+n]; p+=n
    assert p==len(d)
def name(d):
    return d[6:6+int.from_bytes(d[4:6],'little')].rstrip(b'\0').decode(errors='ignore') if d[:4]==b'EDID' else ''

