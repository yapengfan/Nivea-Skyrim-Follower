"""V0.3.0 native journal, reading dialogs and the single inventory proof.
The controller, not the journal, owns branching, deadlines and receipt data.
"""
import csv
import json
from talks9 import ROOT, P, record, fields, records, group

G30=json.loads((ROOT/'data/handoff/quest.json').read_text(encoding='utf-8'))
assert G30['version']=='0.3.0-lite.design.1'
Q30=0x01006000
BOOK30=Q30+1
UI={v['id']:v for v in G30['ui']}
PROOF=next(a for a in G30['texts'] if a['item']=='PROOF')
MODEL=r'Clutter\Books\JournalLowPoly01.nif'
ART=0xB7E3D
SITE={'WH':'白漫城','WPOST':'白漫城·战旗母马旅店','TRIP':'同行途中','DPOST':'晨星城·风岳旅店','BEACH':'晨星城西北岸石滩','RUIN':'迎风遗址西南或西侧','ROCK':'晨星城西北岸'}
# Only the eight travel prompts are navigable. Keep alias indexes equal to IDs.
WAYPOINTS = ((109, 0), (14, 1), (123, 3), (128, 1), (23, 2), (33, 3), (156, 1), (46, 0))
NAV = dict(WAYPOINTS)
ANCHORS = (('NivQ30Whiterun', 0x1A6F4), ('NivQ30Dawnstar', 0x31805),
           ('NivQ30Windward', 0xC2EEB), ('NivQ30Coast', None))
INNS = {0: 0x1605E, 1: 0x13A7F}
# The origin is complete before the destination is reached.
TRAVEL={
    'A15':'到白漫城的战旗母马旅店，和妮薇娅翻开传阅本。',
    'B11':'从晨星城西矿场绕过山脊，到西北岸石滩和妮薇娅查看邮袋痕迹。',
    'B15':'回晨星城的风岳旅店，和妮薇娅交还整袋信。',
    'D16':'回晨星城的风岳旅店，陪妮薇娅整理书稿。'}
AT_NODE={
    'A20':'与妮薇娅一同更正北行传阅本。',
    'B10':'寄出满两日，到晨星城的风岳旅店向妮薇娅问信。',
    'B11':'和妮薇娅读送信人留下的字条。',
    'B15':'与妮薇娅商量如何送回整袋信。',
    'C10':'在迎风遗址标记西南或西侧外沿和妮薇娅核对拓印，无需靠近基座。',
    'D10':'从晨星城西矿场绕过山脊，回西北岸的干地和妮薇娅核对拓片。',
    'E15':'第二次寄出满两日，到白漫城的战旗母马旅店和妮薇娅取信。'}
AT_EN={
    'A20':'Review the northbound copy with Nivea.',
    'B10':'Two days after posting, ask Nivea about the mail at the Windpeak Inn in Dawnstar.',
    'B11':'Read the courier’s note with Nivea.',
    'B15':'Talk to Nivea about returning the entire mailbag.',
    'C10':'Compare the rubbing with Nivea west or southwest of the Windward Ruins marker. Stay clear of the pedestal.',
    'D10':'Go around the ridge by Dawnstar’s western mine. Check the rubbing with Nivea on dry land on the northwest shore.',
    'E15':'Two days after the second post, collect the mail with Nivea at the Bannered Mare in Whiterun.'}
TRAVEL_EN={
    'A15':'Open the circulating copy with Nivea at the Bannered Mare in Whiterun.',
    'B11':'Go around the ridge by Dawnstar’s western mine. Check the northwest shingle for signs of the mailbag with Nivea.',
    'B15':'Take the whole mailbag back to the Windpeak Inn in Dawnstar with Nivea.',
    'D16':'Help Nivea sort her papers back at the Windpeak Inn in Dawnstar.'}
JOURNAL={
    10:'妮薇娅正在看一张龙临堡旧页的摹本。我想知道上面写了什么。',
    50:'我们把信和改稿寄了出去。等过上两日，到晨星城的风岳旅店问问妮薇娅有没有回信。',
    100:'伊尔莎留下了一张旧拓印。我们要去晨星城西南的迎风遗址，看看能不能补全缺失的那一截。',
    130:'拓片背面画着两块海岩。我答应陪妮薇娅到晨星城外的海岸去。',
    170:'我们听见了那声回音。妮薇娅想把这一路记下来。',
    210:'北路的勘误已经寄出，妮薇娅把我们两人的校样交给了我。末尾那一页还空着。'}
def objectives30():
    result=[]
    for i,n in enumerate(G30['nodes'],1):
        text=AT_NODE.get(n['key'],SITE[n['site']]+' · '+n['objective'])
        result.append((i,n['key'],n['site'],text,n['objectiveEN']))
    for i,r in enumerate(G30['routes'],1):
        if r['src'] in TRAVEL:
            result.append((100+i,r['route'],r['at'],TRAVEL[r['src']],r['en']))
    assert [x[0] for x in result[51:]]==[109,123,128,156]
    return result

def quest30():
    a=[('EDID','NivQ30'),('FULL',G30['title']),('DNAM',P('HBBII',256,30,0,0,8)),('NEXT',b'')]
    for stage in sorted({int(x['stage']) for x in G30['nodes']}|{210}):
        a+=[('INDX',P('HBB',stage,0,0)),('QSDT',P('B',int(stage==210)))]
        if stage in JOURNAL:a.append(('CNAM',JOURNAL[stage]))
    for i,key,site,text,en in objectives30():
        a+=[('QOBJ',P('H',i)),('FNAM',0),('NNAM',text)]
        if i in NAV:
            slot = NAV[i]
            a.append(('QSTA', P('II',slot,0)))
            if slot in INNS:
                # Suppress the exterior pointer while the player is already in the correct inn.
                # GetInCell(cell) == 0, run on explicit PlayerRef. Never a gate on quest progress.
                a.append(('CTDA', P('IfIIIIIi',0,0.0,67,INNS[slot],0,2,0x14,-1)))
    a.append(('ANAM',len(ANCHORS)))
    for slot,(name,ref) in enumerate(ANCHORS):
        # Optional | AllowReserved. No presets, reservations, VMAD, packages, or map edits.
        a += [('ALST',slot),('ALID',name),('FNAM',0x202)]
        if ref is not None: a.append(('ALFR',ref))
        a += [('VTCK',0),('ALED',b'')]
    return record('QUST',Q30,a)

def book30():
    # Ordinary, removable journal. No spell, skill, quest item, VMAD or placed reference.
    return record('BOOK',BOOK30,[
        ('EDID','NivQ30Proof'),('OBND',P('6h',-6,-9,0,6,8,1)),
        ('FULL',PROOF['title']),('MODL',MODEL),('DESC',PROOF['zh'].replace('~','\r\n\r\n')),
        ('KSIZ',1),('KWDA',0x937A2),('DATA',P('BBHiIf',0,0,0,-1,0,0.0)),('INAM',ART),('CNAM','')])

def messages30():
    # Keep the speaker/title inside DESC. It remains visible even when a UI ignores FULL.
    action=[UI[k]['zh'] for k in ('next','back')]
    for i,page in enumerate(G30['texts'],1):
        body=page['title']+'\r\n\r\n'+page['zh'].replace('~','\r\n')
        english=page['titleEN']+'~'+page['en']
        yield 0x6100+i,'Page',page['item'],body,english,action
    for i,c in enumerate(G30['captions'],1):
        yield 0x6200+i,'Caption',c['id'],c['speaker']+'\r\n\r\n'+c['zh'],c['speakerEN']+'~'+c['en'],action
    for i,m in enumerate(G30['ui'],1):
        if i<8: continue
        yield 0x6300+i,'Cue',m['id'],m['zh'],m['en'],action
    for i,page in enumerate(G30['texts'],1):
        body=page['title']+'\r\n\r\n'+page['zh'].replace('~','\r\n')
        yield 0x6400+i,'Archive',page['item'],body,page['titleEN']+'~'+page['en'],['下一页',UI['prev']['zh'],UI['back']['zh']]

def message30(local,kind,key,body,en,buttons):
    return record('MESG',0x01000000+local,[
        ('EDID',f'NivQ30{kind}{local&255:02d}'),('DESC',body),('INAM',0),('DNAM',1),
        *(('ITXT',b) for b in buttons)])

def native():
    rows=list(messages30())
    assert len(rows)==len({r[0] for r in rows})==53
    assert not any('%' in r[3] or '~' in r[3] for r in rows)
    return {'QUST':quest30(),'BOOK':book30(),'MESG':b''.join(message30(*m) for m in rows)}

def report30():
    directory=ROOT/'qa'
    directory.mkdir(exist_ok=True)
    with (directory/'native30_messages.tsv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['LocalID','Role','Key','ZH','EN','Buttons','Game'])
        for local,kind,key,body,en,buttons in messages30():
            w.writerow([f'{local:06X}',kind,key,body.replace('\r\n','~'),en,' | '.join(buttons),'未实测'])
    with (directory/'native30_objectives.tsv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['Index','NodeOrRoute','Site','GameZH','SourceEN','ReferenceEN','SourceZH','Game'])
        places={k['id']:k['whereEN'] for k in G30['places']}
        for row in objectives30():
            index,key,site,text,en=row
            reference=TRAVEL_EN[G30['routes'][index-101]['src']] if index>=100 else AT_EN.get(key,places[site]+' · '+en)
            original=G30['routes'][index-101]['zh'] if index>=100 else G30['nodes'][index-1]['objective']
            w.writerow([*row,reference,original,'未实测'])
    print('NivQ30 journal',len(objectives30()),'objectives,',len(list(messages30())),'messages, one proof book')
if __name__=='__main__':report30()
