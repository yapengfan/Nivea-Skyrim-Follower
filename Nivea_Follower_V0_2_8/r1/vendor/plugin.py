"""Preserve plugin identity and existing dialogue records. No game writes."""
from routes import *

def info(r,prev):
    data=[]
    if r['script']:data.append(('VMAD',vmad(r['script'],r['end'])))
    data += [('ENAM',P('HH',r['flags'],0)),('PNAM',prev),('CNAM',b'\0')]
    data += [('TCLT',tid(ix)) for ix in r['links']]
    line=spoken(r['key'])
    data += [('TRDT',P('IIIIII',0,30,0,1,0,1)),('NAM1',line),('NAM2',''),('NAM3','')]
    data += [('CTDA',cond(t)) for t in r['checks']]
    return record('INFO',r['id'],data)
def dialog(t):
    major=tid(t['ix'])
    a,b,subtype=t['category']
    fields=[('EDID',t['tag'])]
    if t['title']: fields.append(('FULL',t['title']))
    fields.append(('PNAM',P('f',t['priority'])))
    if t['branch']:fields.append(('BNAM',bid(t['branch'])))
    fields += [('QNAM',quest),('DATA',P('BBH',0,a,b)),('SNAM',subtype.encode()),('TIFC',len(t['responses']))]
    prev=0
    parts=[]
    for r in t['responses']:
        parts.append(info(r,prev))
        prev=r['id']
    return record('DIAL',major,fields)+group(major,b''.join(parts),7)
def dialogue_groups():
    topics=layout()
    br=[i for i,t in topics.items() if t['branch']==i]
    groups={}
    groups['VTYP']=group('VTYP',record('VTYP',vt,[('EDID',VOICE),('DNAM',b'\x02')]))
    fields=[('EDID',QUEST),('DNAM',P('HBBII',0x111,65,0xff,0,0))]
    fields+=[('CTDA',cond(x)) for x in identity[:1]]
    fields+=[('NEXT',b''),('INDX',P('HBB',0,2,0)),('INDX',10),('QSDT',b'\0'),('INDX',20),('QSDT',b'\0'),('ANAM',0)]
    groups['QUST']=group('QUST',record('QUST',quest,fields))
    groups['DLBR']=group('DLBR',b''.join(record('DLBR',bid(i),[
        ('EDID',topics[i]['tag']+'Branch'),('QNAM',quest),('TNAM',0),('DNAM',1),('SNAM',tid(i))]) for i in br))
    groups['DIAL']=group('DIAL',b''.join(map(dialog,topics.values())))
    return groups


def make_esp(original):
    groups={}
    p=24+I(original,4)
    while p<len(original):
        assert original[p:p+4]==b'GRUP'
        n=I(original,p+4); k=original[p+8:p+12].decode()
        assert 24<=n<=len(original)-p
        groups[k]=original[p:p+n];p+=n
    old=sub('VTCK',0x13add)
    assert groups['NPC_'].count(old)==1
    groups['NPC_']=groups['NPC_'].replace(old,sub('VTCK',vt))
    groups.update(dialogue_groups())
    # Preserve every existing group byte for byte except the NPC's single VTCK link.
    body=b''.join(groups[k] for k in 'RACE ARMO NPC_ CELL DIAL QUST VTYP ARMA RELA DLBR'.split())
    major=list(records(body))
    paths={g[:n] for k,i,f,d,g in major for n in range(1,len(g)+1)}
    assert len(set(i for k,i,f,d,g in major))==len(major)
    header=record('TES4',0,[('HEDR',P('fII',1.7,len(major)+len(paths),1+max(i&0xffffff for k,i,f,d,g in major))),
        ('CNAM','Nivea'),('SNAM','Nivea Follower SE 0.2.2 - NFF EN TEST'),('MAST','Skyrim.esm'),('DATA',bytes(8))])
    return header+body
def wavpath(q,d,i,no=1):
    # xEdit Export dialogues.pas / InfoFileName. Keep all our Q + D IDs within 25 chars.
    if len(q)+len(d)>25:q=q[:10];d=d[:25-len(q)]
    return f'Sound/Voice/{PLUGIN}/{VOICE}/{q}_{d}_{i&0xffffff:08X}_{no}.wav'
