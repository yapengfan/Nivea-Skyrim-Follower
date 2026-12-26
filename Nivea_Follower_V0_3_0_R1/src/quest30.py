"""Only quest.json is a story input. All old records are copied as opaque bytes."""
from talks9 import ROOT,QA,DATA,DIST,CTRL,first,PLUGIN,records,record,fields,group,P,U,I,guard,response,wavpath,read,write,require,sha,PexReader,Q,Counter,defaultdict,Path,ZipFile,mapping,predicate,json,sys,re,struct
import talks9 as old9
HAND=ROOT/'data/handoff'
G=json.loads((HAND/'quest.json').read_text(encoding='utf-8'))
def table(name):return dict(enumerate(G[name],1))
T,V,E,TX,C,UI,M=(table(a) for a in ('nodes','voices','routes','texts','captions','ui','memories'))
def ids(rows,col):return {v[col]:k for k,v in rows.items()}
ND,VID,TI,CI,UIID,LOC=ids(T,'key'),ids(V,'LineID'),ids(TX,'item'),ids(C,'id'),ids(UI,'id'),ids(table('places'),'id')
VARIANT={VID[m['base']]:(j,VID[m['variant']]) for j,m in M.items()}
STEPS={n:[] for n in T}; OUT={n:[] for n in T}
for x in G['cues']:STEPS[ND[x['node']]].append((400+UIID[x['before']],''))
for p in G['parts']:
    location,offset={'line':(VID,0),'page':(TI,200),'caption':(CI,300)}[p['type']]
    STEPS[ND[p['key']]].append((location[p['ref']]+offset,p['guard']))
VALUES=defaultdict(list)
for r,e in E.items():
    OUT[ND[e['src']]].append(r)
    if e['write']:
        k,v=e['write'].split('=')
        if v not in VALUES[k]:VALUES[k].append(v)
STATE={k:i for i,k in enumerate(VALUES,1)}
def assignment(s):
    k,v=s.split('=')
    return STATE[k],VALUES[k].index(v)+1
ONCE={k:i for i,k in enumerate(dict.fromkeys(e['once'] for e in E.values() if e['once']),1)}
AUTO=next(r for r,e in E.items() if e['kind']=='F')
TRAVEL={ND[E[r]['src']]:100+r for r in (9,23,28,56)}
BASE=ROOT/'inputs/NiveaFollower_SE_0.2.9_Talks_NFF_EN_ZH_TEST_Full.zip'
FULL='NiveaFollower_SE_0.3.0_R1_Lite_NFF_EN_ZH_TEST_Full.zip'
SOURCE='NiveaFollower_SE_0.3.0_R1_Lite_Source.zip'
LAB='NiveaFollower_SE_0.3.0_R1_Lite_QA_ONLY.zip'
LABFILE='NiveaQuestLab.esp'
DEMO='Nivea_Quest_030_Audition.html'
BASESHA='80b7725bdca8bd2854af275540436c6de5e3f613c015f56e6bcdc1b6d6e61b1a'
DESIGNSHA='ad9b3b8c008b238ea48e22e2dbeb88383f2d9735ae7ae532cf1f50ff7be51ab4'
SPEECH='NivQ30Speech'
CHOICE='NivQ30Action'
GATE=0x01006801
ARCH=GATE+1
def branch(i):return 0x01006810+i
def dial(i):return 0x01006900+i
def iid(i):return 0x01007000+i
def tag(i):return f'NQ30T{i:03}'
def path(i):return wavpath('NivD1',tag(i),iid(i))[:-4]+'.fuz'
def sound(i):return ROOT/'voice/assets'/(V[i]['LineID']+'.fuz')
def timings():return {VID[r['LineID']]:r for r in read(ROOT/'voice/fuz-check.tsv')}
def verify():
    assert G['version']=='0.3.0-lite.design.1' and not G['talks'] and len(T)==51 and len(V)==125 and len(E)==71
    assert len(C)==11 and len(TX)==18 and len(ONCE)==11 and len(VARIANT)==3 and AUTO==21
    assert all(len({e['at'] for e in map(E.get,rows)})==1 for rows in OUT.values())
    assert all(len(rows)<=3 for rows in OUT.values())
    zfile=ROOT/'inputs/Nivea_Quest_030_Lite_Codex.zip'
    require(sha(zfile.read_bytes())==DESIGNSHA and sha(BASE.read_bytes())==BASESHA,'pinned inputs')
    with ZipFile(zfile) as z:
        assert all(z.read(k)==(ROOT/'data'/k).read_bytes() for k in z.namelist())
    assert sha((ROOT/'baseline/scripts/NivD1Controller.psc').read_bytes())=='6242dbf91674ead9c0407dc564e3bbfb66946b8db5a0c6f43f48d2c40d19dc60'
    assert [old9.V[i]['Node'] for i in (20,6,8,44)]==['XSTAIRC','XTEAA','XTEAC','XSOCKSC']
    assert not set(VID)&set(old9.ID)
    base=json.loads((ROOT/'baseline/qa/results.json').read_text())
    assert base['total']==436 and base['package']==BASESHA
    evidence=timings()
    assert len(evidence)==125 and all(v['VoiceEN']==evidence[i]['VoiceEN'] and sha(sound(i).read_bytes())==evidence[i]['FuzSHA256'] for i,v in V.items())
    assert all(v['Speaker']=='妮薇娅' for v in V.values())
    assert all(LOC[T[n]['site']] for n in T)
# Only link to a line if every possible state for that source lands on this exact audio.
def following(n,offset,known=''):
    for code,flag in STEPS[n][offset:]:
        if flag and flag!=known:
            if known and flag.split('=')[0]==known.split('=')[0]:continue
            return 0
        return code if code in V and code not in VARIANT else 0
    return 0
NEXT={}
for node,steps in STEPS.items():
    for index,(a,g) in enumerate(steps):
        if a in V:
            NEXT[a]=following(node,index+1,g)
            if a in VARIANT:NEXT[VARIANT[a][1]]=NEXT[a]
LEAD={}
for r,e in E.items():
    dst=ND.get(e['dst'])
    if dst and T[dst]['site'] in (e['at'],'TRIP') and r!=AUTO:LEAD[r]=following(dst,0,e['write'])
    else:LEAD[r]=0
def message(code):
    if 200<code<300:return 0x6100+code-200
    if 300<code<400:return 0x6200+code-300
    if 400<code<500:return 0x6300+code-400
    raise ValueError(code)
TEXTS=sorted({v for l in STEPS.values() for v,_ in l if 200<v<500})
def vmad(script,firstfn,endfn=None):
    names=[firstfn]+([endfn] if endfn else [])
    return first.script(script)+P('BB',2,3 if endfn else 1)+first.w(script)+b''.join(b'\x01'+first.w(script)+first.w(fn) for fn in names)
def speakfn(i,part):return 'Fragment_'+str(i*2+part)
def actfn(i):return 'Fragment_'+str(i)
def checks(code):
    return guard(0)+([('CTDA',first.cond(first.c(74,1 if code==-1 else code,ARCH if code==-1 else GATE)))] if code else [])
def info(idx,prev,code,title='',link=0,vm=None,spoken=None):
    attrs=[] if not vm else [('VMAD',vm)]
    attrs+=[('ENAM',P('HH',64 if link else 0,0)),('PNAM',prev),('CNAM',b'\0')]
    if link:attrs.append(('TCLT',dial(link)))
    attrs+=response(spoken) if spoken else [('DNAM',old9.iid(old9.SIL))]
    attrs+=checks(code)
    if title:attrs.append(('RNAM',title))
    return record('INFO',iid(idx),attrs)
def slots():
    # (INFO offset, gate, label, linked hidden voice, action function). One visible option per column.
    cols={k:[] for k in range(5)}
    for i in V:cols[0].append((200+i,i,UI[1 if i==1 else 2]['zh'],i,0))
    for code in TEXTS:
        label=('〔阅读〕'+TX[code-200]['title'] if code<300 else '〔守风者〕继续' if code<400 else '〔继续〕'+G['title'])
        cols[0].append((600+code,code,label,0,code))
    for n,routes in OUT.items():
        for j,r in enumerate(routes):
            if r==AUTO:continue
            e=E[r];title=e['zh'] if e['kind']=='P' else '〔'+e['zh']+'〕'
            cols[1+j].append((400+r,500+n,title,LEAD[r],r))
    for a,text in [(601,'第一封信有回音了吗？'),(602,'第二批信有回音了吗？'),(603,'〔继续〕收好校样')]:
        cols[0].append((1100+a,a,text,0,a))
    cols[4].append((1800,-1,UI[4]['zh'],0,604))
    return cols
def dialogue():
    gl=b''.join(record('GLOB',k,[('EDID',s),('FNAM',b'f'),('FLTV',P('f',0.0))]) for k,s in [(GATE,'NivQ30Gate'),(ARCH,'NivQ30Read')])
    branches=[];tt=[]
    def topic(i,b,rows,name=''):
        attr=[('EDID',tag(i))]
        if name:attr.append(('FULL',name))
        attr.extend([('PNAM',P('f',78-b/10)),('BNAM',branch(b)),('QNAM',Q),('DATA',P('BBH',0,0,0)),('SNAM',b'CUST'),('TIFC',len(rows))])
        tt.append(record('DIAL',dial(i),attr)+group(dial(i),b''.join(rows),7))
    for col,items in slots().items():
        root=200+col
        branches.append(record('DLBR',branch(col),[('EDID',tag(root)+'Branch'),('QNAM',Q),('TNAM',0),('DNAM',1),('SNAM',dial(root))]))
        rows=[];prev=0
        for idx,code,title,link,act in items:
            rows.append(info(idx,prev,code,title,link,vmad(CHOICE,actfn(act)) if act else None))
            prev=iid(idx)
        topic(root,col,rows,items[0][2])
    for i,v in V.items():
        vm=vmad(SPEECH,speakfn(i,0),speakfn(i,1))
        topic(i,0,[info(i,0,0,link=NEXT[i],vm=vm,spoken=v['ResponseZH'])])
    return {'GLOB':gl,'DLBR':b''.join(branches),'DIAL':b''.join(tt)}
def expand(b):
    from native30 import native
    pos=24+I(b,4);groups={}
    while pos<len(b):
        k=b[pos+8:pos+12].decode();end=pos+I(b,pos+4)
        require(k not in groups and pos+24<=end<=len(b),'group '+k)
        groups[k]=b[pos+24:end];pos=end
    for extra in (native(),dialogue()):
        for k,v in extra.items():groups[k]=groups.get(k,b'')+v
    body=b''.join(group(k,x) for k,x in groups.items())
    rec=list(records(body));parents={g[:j] for *_,g in rec for j in range(1,len(g)+1)}
    require(len({i for k,i,*_ in rec})==len(rec),'record collision')
    return record('TES4',0,[('HEDR',P('fII',1.7,len(rec)+len(parents),max(i&0xffffff for k,i,*_ in rec if i>=0x01000000)+1)),
        ('CNAM','Nivea'),('SNAM','Nivea Follower SE 0.3.0 - The Last One Home / NFF EN TEST'),('MAST','Skyrim.esm'),('DATA',bytes(8))])+body
def lab_plugin():
    gl=record('GLOB',0x01000800,[('EDID','NivQ30Test'),('FNAM',b'f'),('FLTV',P('f',0.0))])
    return record('TES4',0,[('HEDR',P('fII',1.7,2,0x801)),('CNAM','Nivea'),('SNAM','Lite Quest - QA saves only'),('MAST','Skyrim.esm'),('DATA',bytes(8))])+group('GLOB',gl)
