"""Assemble a standalone, offline audition reader. Only the D1 TSV supplies text."""
import base64
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INPUT = ROOT/'data/Nivea_Daily_01.tsv'
OUTPUT = ROOT/'dist/Nivea_Daily_01_Audition.html'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT.parent/'Nivea_Follower_V0_2_2/voicefix'))
from fuz import FFMPEG


def load(path):
    with path.open('r', encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def prepare(row):
    key = row['LineID']
    src = ROOT/'voice/master'/(key+'.wav')
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    assert digest == INDEX[key]['MasterSHA256']
    assert row['VoiceEN'] == INDEX[key]['VoiceEN']
    with wave.open(str(src)) as wav:
        assert (wav.getnchannels(),wav.getsampwidth(),wav.getframerate()) == (1,2,22050)
        data = np.frombuffer(wav.readframes(wav.getnframes()),dtype='<i2').astype(float)
    durations = round(len(data)/22050, 3)
    levels = np.array([np.mean(a*a)**.25 for a in np.array_split(data, 64)])
    peaks = np.clip(np.rint(levels/levels.max()*24), 2, 24).astype(int).tolist()
    dest = HERE/'audio'/(digest+'.mp3')
    if not dest.is_file():
        cmd = [str(FFMPEG),'-nostdin','-loglevel','error','-xerror','-i',str(src),'-map_metadata','-1',
               '-ar','22050','-ac','1','-codec:a','libmp3lame','-b:a','64k','-write_id3v1','0',
               '-id3v2_version','0','-f','mp3',str(dest)]
        subprocess.run(cmd,check=True,capture_output=True,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
    return {**row,'seconds':durations,'peaks':peaks,'mp3':base64.b64encode(dest.read_bytes()).decode('ascii')}


if __name__ == '__main__':
    entries = load(INPUT)
    INDEX = {r['LineID']:r for r in load(ROOT/'voice/fuz-check.tsv')}
    assert len(entries) == len(INDEX) == 174
    assert set(INDEX) == {r['LineID'] for r in entries}
    assert len({r['GroupID'] for r in entries if r['PlayerZH']}) == 26
    assert sum(bool(r['PlayerZH']) for r in entries) == 52
    (HERE/'audio').mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(prepare,entries))
    print('Encoded',len(rows),'MP3 clips at 22050 Hz/64k mono')
    if '--audio' not in sys.argv:
        source = (HERE/'reader.html').read_text(encoding='utf-8')
        assert source.count('___DATA___') == 1
        data = json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
        OUTPUT.write_text(source.replace('___DATA___',data), encoding='utf-8')
        print(OUTPUT.name,OUTPUT.stat().st_size,hashlib.sha256(OUTPUT.read_bytes()).hexdigest())
