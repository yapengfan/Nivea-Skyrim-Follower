"""Check sealed zip files and emulate layer selection without touching MO2 or any save."""
from package import *
def check():
    output=[]
    def passed(x):output.append('PASS  '+x)
    paths={}
    for row in (DIST/'SHA256SUMS.txt').read_text().splitlines():
        digest,filename=row.split('  ')
        p=DIST/filename;assert p.is_file() and sha(p.read_bytes())==digest
        paths[filename]=digest
    assert len(paths)==3
    def openmod(suffix):
        name=STEM+'_'+suffix+'.zip';assert name in paths
        with zipfile.ZipFile(DIST/name) as z:
            assert z.testzip() is None
            assert len(z.infolist())==len({n.casefold() for n in z.namelist()})
            return {n:z.read(n) for n in z.namelist()}
    full=openmod('TEST_EN_ZH_Full')
    silent=openmod('TEST_Full')
    overlay=openmod('LOCAL_Reserved_TEST')
    assert len(full)==56 and len(silent)==53 and len(overlay)==6
    assert set(overlay)=={n for n in full if full[n]!=silent.get(n)}
    assert all(n.startswith('Sound/Voice/NiveaFollower.esp/Niv02Voice/') for n in overlay)
    passed('3 zip SHA256 + CRC. 56/53/6 unique paths; slow-voice layer restricted to 3 WAV + 3 LIP.')
    with zipfile.ZipFile(BASE) as z:initial={n:z.read(n) for n in z.namelist()}
    assert all(initial[n]==full[n] for n in initial if n!=PLUGIN)
    assert all(k in full for k in initial)
    validated=json.loads((ROOT/'papyrus/verified-local.json').read_text())
    assert validated['local_game_and_nff_signatures_checked'] and validated['mock_scenarios_passed']>=91
    expected={'Scripts/'+r['name']+'.pex':r['pex_sha256'] for r in validated['files']}
    actual={n:sha(data) for n,data in full.items() if n.lower().endswith('.pex')}
    assert len(actual)==8 and actual==expected
    assert sha(full[PLUGIN]).upper() in (REPORTS/'mutagen.txt').read_text(encoding='utf-8-sig')
    passed('12 unchanged graphics assets. Exact Mutagen-checked ESP and 8 signature-checked PEX hashes.')
    db=read(full[PLUGIN])
    def table(path):return list(csv.DictReader(path.read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'))
    captions=table(REPORTS/'lines.tsv')
    source=table(ROOT/'voice_en/sources.tsv')
    assert len(captions)==37 and len(source)==9 and len(set(r['LineID'] for r in source))==6
    prompts=0;responses=0
    for r in captions:
        k=r['LineID'][3:]
        assert lines[k]['妮薇娅台词']==r['妮薇娅台词'] and not r['正式文件名']
        if not r['INFO']:continue
        info=int(r['INFO'],16)
        assert unpack(dict(db[info][1])['NAM1'])==r['妮薇娅台词']
        t=int(r['TopicID'],16)
        if r['命令入口INFO']:t=I(db[int(r['命令入口INFO'],16)][2][-1][0])
        prompt=dict(db[t][1]).get('FULL')
        if prompt:
            assert unpack(prompt)==r['玩家选项或触发']
            prompts+=1
        responses+=1
        if k not in SAMPLES:continue
        for name,files in [('Natural',full),('Reserved',full|overlay)]:
            f=ROOT/'voice_en/ck44100'/name
            wav=r['测试WAV']
            assert files[wav]==(f/(r['LineID']+'.wav')).read_bytes()
            assert files[wav[:-4]+'.lip']==(f/(r['LineID']+'.lip')).read_bytes()
            entry,=[x for x in source if x['Candidate']==name and x['LineID']==r['LineID']]
            assert entry['Text']==r['Nivea_EN'] and entry['Subtitle_ZH']==r['妮薇娅台词'] and entry['Culture']=='en-US'
    assert responses==26
    passed(f'37 bilingual rows. {responses} Chinese INFO responses. {prompts} Chinese player-prompt references checked. 6 en-US WAV/LIP pairings match sources.')
    # Model separate mod directories. Disabling a layer cannot leave loose files behind.
    layers={'stable':initial,'english':full,'B':overlay}
    def active(*order):return {k:v for mod in order for k,v in layers[mod].items()}
    assert active('english','B')!=full and active('english')==full
    assert active('stable')==initial and len(initial)==13
    assert not any(n.startswith(('Sound/','SEQ/','Scripts/')) for n in active('stable'))
    passed('Independent directory model: B off returns to English A, both test layers off and baseline on returns to the 13 original files.')
    output.append('Not a live MO2 installation or rollback. No game, animation, NPC package AI or save compatibility result.')
    (REPORTS/'sealed.txt').write_text('\n'.join(output)+'\n',encoding='utf-8')
    print('\n'.join(output))
if __name__=='__main__':check()

