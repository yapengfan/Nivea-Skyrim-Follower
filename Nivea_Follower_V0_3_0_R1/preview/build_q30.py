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
TEMPLATE = ROOT / 'data/review/Nivea_Quest_030_Lite.html'
SOURCE = ROOT / 'data/handoff/quest.json'
DEST = ROOT / 'dist/Nivea_Quest_030_Audition.html'

def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    lookup = {r['LineID']: r for r in rows}
    check(len(lookup) == len(rows) == 125, 'Line count ' + path.name)
    return lookup


def render_audio(voice, slot, mp3):
    key = voice['LineID']
    check(re.fullmatch('NV_PQ_[A-Z0-9_]+', key), key)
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


def embed(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')


def main():
    db = json.loads(SOURCE.read_text(encoding='utf-8-sig'))
    check(db['version'] == '0.3.0-lite.design.1', 'Unexpected quest revision')
    script = {v['LineID']:v for v in db['voices']}
    mp3 = read(ROOT / 'voice/mp3.tsv')
    check(len(script) == len(db['voices']) == 125 and set(script) == set(mp3), 'Voice pool mismatch')
    check(len(db['nodes']) == 51 and len(db['routes']) == 71 and len(db['parts']) == 153, 'Route count')
    check({p['ref'] for p in db['parts'] if p['type']=='line'} |
          {m['variant'] for m in db['memories']} == set(script), 'Unreachable line')
    check(len(db['captions']) == 11 and not ({c['id'] for c in db['captions']} & set(script)), 'Text-only speaker')
    clips = {k:render_audio(r, i, mp3[k]) for i,(k,r) in enumerate(script.items(),1)}
    # The supplied artwork and base typography are reused, never the embedded script or preview story.
    head = TEMPLATE.read_text(encoding='utf-8-sig').split('<main>')[0]
    check(digest(head.encode()) == '97c1f41d24c59a1a47abe7b776c8d32204fe943afb9b724dfa17d8c31494c262',
          'Review the visual template before use')
    check('<script' not in head and 'onclick' not in head and db['title'] in head, 'Use the visual header only')
    head = head.replace('</title>', ' · 互动试听</title>').replace('轻量版　·　五章互动台本　·　十八份旅途文稿', '五章旅程　·　125 句英语试音　·　18 份旅途文稿')
    head = head.replace('data-l="z"', 'data-l="both"')
    head = head.replace('</style>', (HERE/'q30.css').read_text(encoding='utf-8-sig')+'\n</style>')
    body = (HERE/'q30.html').read_text(encoding='utf-8-sig')
    behavior = (HERE/'q30.js').read_text(encoding='utf-8-sig')
    page = (head + body
            + '\n<script type="application/json" id="data">' + embed(db) + '</script>'
            + '\n<script type="application/json" id="clips">' + embed(clips) + '</script>'
            + '\n<script>\n' + behavior + '\n</script></body></html>\n')
    DEST.parent.mkdir(exist_ok=True)
    DEST.write_bytes(page.encode('utf-8'))
    print(DEST.name, len(clips), digest(DEST.read_bytes()))


if __name__ == '__main__':
    main()
