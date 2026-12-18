"""Merge original Chinese and editable English scripts by stable LineID."""
from dialogue import *
def bilingual():
    def read(p):
        with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
    base=ROOT/'localization'
    source=read(base/'en.tsv')
    en={e['LineID']:e for e in source}
    assert len(source)==len(en)==37 and set(en)=={r['LineID'] for r in rows}
    live={r['key'] for t in layout().values() for r in t['responses'] if not r['gate']}
    merged=[]
    for key,r in lines.items():
        speech=en[r['LineID']]['Nivea_EN']; cue=en[r['LineID']]['Player_or_cue_EN']
        assert all(x.strip()==x and x and x.isascii() for x in (speech,cue))
        merged.append({'LineID':r['LineID'],'类别':r['类别'],'中文选项或触发':r['玩家选项或触发'],
                       'Player_or_cue_EN':cue,'中文字幕':r['妮薇娅台词'],'Nivea_EN':speech,
                       '情绪':r['情绪'],'前置条件':r['前置条件'],'试听':r['试听'],
                       'ESP状态':'已接入' if key in live else ('后续版本' if key.startswith('FUTURE') else '储备')})
    dest=base/'Nivea_0.2.0_zh-CN_en-US.tsv'
    with dest.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=merged[0],delimiter='\t')
        writer.writeheader(); writer.writerows(merged)
    assert read(dest)==merged
    sections=['# 妮薇娅 · 双语台词本','',
      '英语用于表演。游戏内的玩家选项和字幕保留交接书中文。表内英文提示只供翻译和录制时理解上下文。',
      '',f'[双语 TSV]({dest.name}) · [英语试听](../voice_en/index.html) · [插件映射](../reports/lines.tsv)','',
      '本表由交接包和 [英文源表](en.tsv) 通过 LineID 合并。维护英文时编辑源表，重跑 `src/localize.py`。更改录音文本后应重新录制对应台词并重新校验。','']
    for category in dict.fromkeys(r['类别'] for r in merged):
        sections.extend(['## '+category,'','| ID 与接入状态 | 玩家选项或触发 | 妮薇娅的字幕与英语表演稿 |','|---|---|---|'])
        for r in merged:
            if r['类别']!=category:continue
            sections.append('| {LineID}<br>{ESP状态} · {情绪} | {中文选项或触发}<br>{Player_or_cue_EN} | {中文字幕}<br>{Nivea_EN} |'.format(**r))
        sections.append('')
    (base/'README.md').write_text('\n'.join(sections),encoding='utf-8')
    return {r['LineID']:r for r in merged}
if __name__=='__main__':print(len(bilingual()),'bilingual pairs; zh-CN preserved')

