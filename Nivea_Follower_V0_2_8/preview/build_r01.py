"""Build a single-file offline audition sheet. Leave the original review HTML intact."""
import base64
import csv
import hashlib
import json
from pathlib import Path
import re
import wave
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEMPLATE = ROOT / 'data/review/Nivea_Romance_01.html'
SOURCE = ROOT / 'data/handoff/Lines.tsv'
DEST = ROOT / 'dist/Nivea_Romance_01_Audition.html'

def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    lookup = {r['LineID']: r for r in rows}
    check(len(lookup) == len(rows) == 100, 'Line count ' + path.name)
    return lookup


def render_audio(voice, slot, mp3):
    key = voice['LineID']
    check(re.fullmatch('NV_R01_[A-Z0-9_]+', key), key)
    check(voice['VoiceEN'] == mp3['VoiceEN'], 'Changed transcript ' + key)
    master = ROOT / 'voice/master' / (key + '.wav')
    check(digest(master.read_bytes()) == mp3['MasterSHA256'], 'WAV mismatch ' + key)
    with wave.open(str(master), 'rb') as wav:
        check((wav.getnchannels(),wav.getsampwidth(),wav.getframerate()) == (1,2,22050), key)
        x = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(float)
    levels = np.array([np.mean(y*y)**.25 for y in np.array_split(x, 80)])
    peaks = np.clip(np.rint(levels / levels.max()*28), 2, 28).astype(int).tolist()
    audio = (HERE / 'audio' / (key + '.mp3')).read_bytes()
    check(digest(audio) == mp3['MP3SHA256'], 'MP3 mismatch ' + key)
    return dict(number=slot, seconds=round(len(x)/22050, 5), peaks=peaks,
                mp3=base64.b64encode(audio).decode('ascii'))


def main():
    script = read(SOURCE)
    mp3 = read(ROOT / 'voice/mp3.tsv')
    route = json.loads((ROOT/'data/handoff/R01.json').read_text(encoding='utf-8-sig'))
    check(list(script.values()) == route['lines'] and set(script) == set(mp3), 'Line mismatch')
    doc = TEMPLATE.read_text(encoding='utf-8-sig')
    check(digest(doc.encode()) == '91d66dfd5d6cc436a39c6d1eab3c9c8e513e89b3cc3d362270c18b8e0a02feb9',
          'Recheck template before changing the audition page')
    source = json.loads(doc.split('<script id="data" type="application/json">')[1].split('</script>')[0])
    check(source['lines'] == script and source['names'] == route['labels'] and
          source['edges'] == route['edges'][:74], 'Text review and handoff disagree')
    source['edges'] = route['edges']
    source['side'] = route['side']
    check(len(source['edges']) == 117 and len(source['side']) == 27, 'Route mismatch')
    check({e['LineID'] for e in source['edges'] if e['LineID']} == set(script), 'Unreferenced lines')
    book = doc.split('<script id="data"')[0]
    check(doc.count('class="entry" data-id="') == 100, 'Duplicate response')
    check(set(re.findall(r'class="entry" data-id="(\w+)"',book)) == set(script), 'Missing library row')
    clips = {k:render_audio(r, i, mp3[k]) for i,(k,r) in enumerate(script.items(),1)}
    references = (HERE/'prologue.json').read_text(encoding='utf-8')
    check(digest(references.encode()) == '635256a0b5415e835abce9ca21e3d2185193eb9cb8b3f966b28f1cb9e4ebb8e7',
          'Cached D2 reference audio changed')
    old = json.loads(references)
    check(len(old) == 3, 'Expected three prologue clips')
    for ref in source['ref'].values():
        key = ref['LineID']
        clip = old[key]
        check((ref['VoiceEN'],ref['ResponseZH']) == (clip['voice'],clip['text']), key)
        check(digest(base64.b64decode(clip['mp3'],validate=True)) == clip['mp3_sha256'], key)
        clips[key] = clip
    check(len(clips) == 103, 'New and prologue identifiers overlap')

    def change(marker, replacement):
        nonlocal book
        check(book.count(marker)==1, marker)
        book = book.replace(marker,replacement)

    change('</title>', ' · 恋爱篇英语试听</title>')
    change('</style>', '\n'+(HERE/'r01.css').read_text(encoding='utf-8')+'\n</style>')
    change('·　 R01</small>', '·　 V0.2.8</small>')
    change('100 句新对白', '100 句英语试音')
    change('data-lang="zh"', 'data-lang="both"')
    change('<option value="both">','<option value="both" selected>')
    change('<div class="sheet" id="scene"', '<div class="listen">'
           '<label><input type="checkbox" id="follow"> 选择后播放回应</label>'
           '<button class="soft" id="listenStory">连听这段对话</button></div>'
           '<div class="sheet" id="scene"')
    change('这是文字预演。', '点击波形可以跳到想听的位置。')
    change('搜台词、场景或编号', '搜台词、场景或编号，如 #97')
    change('<div id="tally"></div>', '<div class="listen"><div id="tally" aria-live="polite"></div>'
           '<button id="listenList" class="soft">连播当前列表</button></div>')
    change('妮薇娅 · 第二辑独立追加稿　 /　 英文表演稿与简体中文字幕。这里没有音频，也不会读写游戏存档。',
           'Microsoft Zira 英语测试配音　 /　 序章另含第二辑的 3 句原声。此页仅预演台本，实际触发以游戏为准，不读写游戏存档。')
    change('</main>', '</main><audio id="audition" preload="none"></audio><div id="error" role="alert" hidden></div>')
    for name,payload in [('data',source),('clips',clips)]:
        text = json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
        book += f'<script id="{name}" type="application/json">{text}</script>\n'
    book += '<script>\n' + (HERE/'r01.js').read_text(encoding='utf-8') + '</script>\n</body></html>\n'
    check(not re.search(r'\b(?:src|href)="(?:https?:|file:)',book), 'External resource')
    DEST.parent.mkdir(exist_ok=True)
    DEST.write_text(book, encoding='utf-8', newline='\n')
    print('Romance audition HTML', len(script), 'new clips,', len(old), 'D2 references,', DEST.stat().st_size,'bytes')


if __name__ == '__main__':
    main()
