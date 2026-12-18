"""Build only in this project. No game writes. MO2 archives are allow-listed."""
from validate import *
from localize import bilingual
from names import verify as check_names
import json
DIST=ROOT/'dist'
STEM='NiveaFollower_SE_0.2.0'
SAMPLES=['GREETING_001','FOLLOW_002','COMBAT_001']
def tsv(path,values):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,list(values[0]),delimiter='\t')
        w.writeheader();w.writerows(values)
def archive(suffix,items):
    assert len({s.lower() for s in items})==len(items)
    dest=DIST/(STEM+'_'+suffix+'.zip')
    tmp=dest.with_suffix('.tmp')
    with zipfile.ZipFile(tmp,'w') as z:
        for path,data in sorted(items.items()):
            assert not path.startswith('/') and '..' not in path and ':' not in path and '\\' not in path
            f=zipfile.ZipInfo(path,(2026,12,18,0,0,0));f.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(f,data)
    with zipfile.ZipFile(tmp) as z:
        assert set(z.namelist())==set(items)
        assert not z.testzip()
        for n in items:assert z.read(n)==items[n]
    tmp.replace(dest)
    print(dest.name,len(items),'files',dest.stat().st_size,sha(dest.read_bytes()))
    return dest
def show_conditions(ff):
    fns={1:'GetDistance',14:'GetActorValue',18:'GetCurrentTime',46:'GetDead',58:'GetStage',62:'IsRaining',
         71:'GetInFaction',72:'GetIsID',73:'GetFactionRank',74:'GetGlobalValue',75:'IsSnowing',91:'GetIsAlerted',
         136:'GetIsReference',147:'GetWindSpeed',249:'IsInDialogueWithPlayer',266:'IsPleasant',286:'IsSneaking',
         289:'IsInCombat',300:'IsInInterior',323:'GetCombatState',426:'GetIsVoiceType',453:'GetPlayerTeammate',590:'IsInScene'}
    code=[]
    for s,b in ff:
        if s!='CTDA':continue
        op,x,fn,arg,_,mode,ref,_=st.unpack('<IfIIIIII',b)
        left=('Player.' if ref==0x14 else '')+fns[fn]
        if arg:left+='('+('WaitingForPlayer' if fn==14 else f'{arg:08X}')+')'
        code.append(left+['==','!=','>','>=','<','<='][op>>5]+f'{x:g}')
    return ' AND '.join(code)
def trace(mapping,db):
    corpus=bilingual()
    source=list(csv.DictReader((ROOT/'voice_en/sources.tsv').read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'))
    entries=[];helpers=[]
    for i,(k,ff,g) in db.items():
        if k!='INFO':continue
        a=dict(ff)
        if a['NAM1']!=b'\0':continue
        ii=I(a['TCLT'])
        linked=next(key for key,(x,t,tag,path) in mapping.items() if t==ii)
        helpers.append({'LineID':'NV_'+linked,'命令DIAL':f'{I(g[-1][0]):08X}','静音INFO':f'{i:08X}',
            'Begin':'Niv02_'+linked+'.Fragment_0','条件':show_conditions(ff),
            '确认DIAL':f'{ii:08X}','成功回复INFO':f'{mapping[linked][0]:08X}',
            '命令占位':wavpath(QUEST,unpack(dict(db[I(g[-1][0])][1])['EDID']),i)})
    assert len(helpers)==5
    tsv(REPORTS/'commands.tsv',helpers)
    for key,line in lines.items():
        src=[r for r in source if r['LineID']==line['LineID']]
        en=corpus[line['LineID']]
        for v in src:
            assert v['Text']==en['Nivea_EN'] and v['Subtitle_ZH']==line['妮薇娅台词']
            assert sha((ROOT/'voice_en'/v['Candidate']/(v['LineID']+'.wav')).read_bytes())==v['SHA256'].lower()
        rec=dict(line)
        rec.update({'Player_or_cue_EN':en['Player_or_cue_EN'],'Nivea_EN':en['Nivea_EN'],
          '英语试音':' / '.join(v['Name']+' '+v['Candidate'] for v in src)})
        rec.update({'接入状态':'','Quest':'','QuestID':'','Topic':'','TopicID':'','INFO':'','Response':'',
         'VoiceType':'','测试WAV':'','正式文件名':'','音源':'','口型':'','测试状态':'','命令入口INFO':'','回复条件':''})
        if key in mapping:
            i,t,tag,path=mapping[key]
            ff=db[i][1]
            assert unpack(dict(ff)['NAM1'])==line['妮薇娅台词']
            rec.update({'接入状态':'测试记录','Quest':unpack(dict(db[quest][1])['EDID']),'QuestID':f'{quest:08X}',
            'Topic':tag,'TopicID':f'{t:08X}','INFO':f'{i:08X}','Response':dict(ff)['TRDT'][12],
            'VoiceType':unpack(dict(db[vt][1])['EDID']),'测试WAV':path,
            '音源':'Microsoft Zira Desktop 英语临时音' if key in SAMPLES else '静音占位',
            '口型':'真实英语文本，实验 LIP，运动未验' if key in SAMPLES else '未制作',
            '测试状态':'ESP 及 WAV 回读通过，CK 导出、游戏触发与播放未验',
            '命令入口INFO':next((r['静音INFO'] for r in helpers if r['LineID']==line['LineID']),''),
            '回复条件':show_conditions(ff)})
        else:
            reason={'FOLLOW_001':'与邀请、恢复和再招募入口重叠，保留备用','TALK_008':'深谈开放条件待定','TALK_009':'深谈开放条件待定',
                'ENV_003':'待验证遗迹进入事件','ENV_004':'待验证旅店进入事件','COMBAT_006':'备用战后反馈，未接入随机池'}
            rec['接入状态']=reason.get(key,'未来剧情，本轮排除' if key.startswith('FUTURE') else '待验证战斗威胁或生命阈值')
            rec['测试状态']='未接入'
        entries.append(rec)
    tsv(REPORTS/'lines.tsv',entries)
def main():
    DIST.mkdir(exist_ok=True)
    files=build()
    mapping,db=verify()
    check_names()
    text=(REPORTS/'mutagen.txt').read_text(encoding='utf-8-sig')
    assert 'PASS 10 top levels' in text and sha(files[PLUGIN]).upper() in text
    for i,(k,ff,g) in db.items():
        if k!='INFO' or not dict(ff).get('VMAD'):continue
        data=dict(ff)['VMAD']
        name=data[8:8+int.from_bytes(data[6:8],'little')].decode()
        assert name.startswith('Niv02_') and data==vmad(name,name=='Niv02_FOLLOW_004')
        filename='Scripts/'+name+'.pex'
        source=(ROOT/'papyrus/Source'/(name+'.psc')).read_text(encoding='ascii')
        assert 'Scriptname '+name+' Extends TopicInfo Hidden' in source
        pex=(ROOT/'papyrus'/filename).read_bytes()
        assert pex.startswith(bytes.fromhex('FA57C0DE03020001')) and b'Fragment_0' in pex and name.encode() in pex
        files[filename]=pex
        (DATA/'Scripts').mkdir(exist_ok=True)
        (DATA/filename).write_bytes(pex)
    assert len(files)==53
    trace(mapping,db)
    packages=[archive('TEST_Full',files)]
    for candidate in ['Natural','Reserved']:
        sounds={}
        for k in SAMPLES:
            folder=ROOT/'voice_en/ck44100'/candidate
            path=mapping[k][3]
            buf=(folder/('NV_'+k+'.wav')).read_bytes()
            lip=(folder/('NV_'+k+'.lip')).read_bytes()
            assert path in files and buf!=files[path] and len(lip)>128
            with wave.open(io.BytesIO(buf)) as w:
                assert w.getsampwidth()==2 and w.getframerate()==44100 and w.getnchannels()==1
                assert any(w.readframes(w.getnframes()))
            sounds[path]=buf
            sounds[path[:-4]+'.lip']=lip
        if candidate=='Natural':
            packages.append(archive('TEST_EN_ZH_Full', files | sounds))
        else:
            packages.append(archive('LOCAL_Reserved_TEST',sounds))
    manifest=[]
    for package in packages:
        with zipfile.ZipFile(package) as z:
            manifest.extend({'压缩包':package.name,'文件':n,'字节':z.getinfo(n).file_size,'SHA256':sha(z.read(n))} for n in z.namelist())
    tsv(REPORTS/'manifest.tsv',manifest)
    (DIST/'SHA256SUMS.txt').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in packages),encoding='ascii')
if __name__=='__main__': main()

