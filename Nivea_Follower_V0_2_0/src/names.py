"""Validate the naming rule against existing paired local ESP + voice files.
Reads record metadata and filenames, not anyone else's audio or dialogue."""
from build import *
from collections import Counter
def filenames(esp):
    quests={}
    responses=[]
    for k,i,f,d,g in records(esp,choose={'DIAL','QUST'}):
        if k=='DIAL':
            parent=I(dict(fields(d)).get('QNAM',U(0)))
            dial=name(d)
        if k=='INFO':
            for subtag,buf in fields(d):
                if subtag=='TRDT':responses.append((parent,dial,i,buf[12]))
        if k=='QUST':quests[i]=name(d)
    return {Path(wavpath(quests[q],d,i,n)).stem.lower() for q,d,i,n in responses if q in quests}
def verify():
    mo=Path('D:/V6.1/iniRePather-Skyrim')
    rule=(mo/'StockGame/SSEEdit 4.1.5f/Edit Scripts/Export dialogues.pas').read_bytes()
    assert b'InfoFormID and $FFFFFF' in rule and b'qlen + dlen > 25' in rule
    details=['SSEEdit Export dialogues.pas SHA256 '+sha(rule)]
    n=0
    for addon in ['FDE Jordis.esp','FDE Brelyna.esp','FDE Illia.esp','FDE Aranea.esp']:
        plugin=next((mo/'mods').glob('*/'+addon),None)
        if not plugin:continue
        known=filenames(plugin.read_bytes())
        found={p.stem.lower() for folder in (mo/'mods').glob('*/sound/voice/'+addon) for p in folder.glob('*/*.fuz')}
        if found:
            n+=len(found&known)
            details.append(f'{addon} | {len(found&known)} matched unique stems / {len(found)} installed | {len(known)} local candidates')
    assert n>=10,n
    ours=filenames((DATA/PLUGIN).read_bytes())
    generated={p.stem.lower() for p in (DATA/'Sound'/'Voice'/PLUGIN/VOICE).glob('*.wav')}
    assert len(ours)==31 and ours==generated
    details.append(f'{PLUGIN} | {len(ours)} ESP response names agree with WAV names. File name check only. Not CK export or playback.')
    (REPORTS/'naming-check.txt').write_text('\n'.join(details)+'\n',encoding='utf-8')
    print('\n'.join(details))
if __name__=='__main__':verify()

