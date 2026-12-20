"""Build one offline page from the D1 script, stable slots and actual game gates."""
import base64
import csv
import hashlib
import json
import os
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
INTEGRATION = ROOT/'qa/integration.tsv'


def load(path):
    with path.open('r', encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))

def attach_gates(entries):
    slots = {r['LineID']:int(r['Slot']) for r in load(ROOT/'data/slots.tsv')}
    assert len(slots) == 174 and set(slots.values()) == set(range(1,175))
    mapping = load(INTEGRATION) if INTEGRATION.is_file() else []
    active = bool(mapping and 'GateZH' in mapping[0])
    if active:
        assert len(mapping) == len(slots)
        assert {r['LineID']:int(r['Slot']) for r in mapping} == slots
        assert all(r['GateZH'].strip() for r in mapping)
        gates = {r['LineID']:r for r in mapping}
    elif '--require-gates' in sys.argv:
        raise ValueError('Build qa/integration.tsv with GateZH first')
    for row in entries:
        k = row['LineID']
        row['Slot'] = slots[k]
        if active:
            for field in ('GroupID','Subject','Node','MinBond','PlayerZH','VoiceEN','ResponseZH'):
                if field in gates[k]:
                    assert gates[k][field] == row[field], (k,field)
        row['GateZH'] = gates[k]['GateZH'].strip() if active else row['TriggerZH']
        row['Route'] = gates[k]['Route'] if active else row['Mode']
        row['Integrated'] = active
    print('Gate source:', 'qa/integration.tsv' if active else 'design preview only')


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
        ffmpeg = os.environ.get('FFMPEG') or shutil.which('ffmpeg')
        if not ffmpeg:
            raise FileNotFoundError('Missing MP3 cache for '+key+'. Install FFmpeg or set FFMPEG to its executable.')
        cmd = [str(ffmpeg),'-nostdin','-loglevel','error','-xerror','-i',str(src),'-map_metadata','-1',
               '-ar','22050','-ac','1','-codec:a','libmp3lame','-b:a','64k','-write_id3v1','0',
               '-id3v2_version','0','-f','mp3',str(dest)]
        subprocess.run(cmd,check=True,capture_output=True,timeout=20,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    return {**row,'seconds':durations,'peaks':peaks,'mp3':base64.b64encode(dest.read_bytes()).decode('ascii')}


if __name__ == '__main__':
    entries = load(INPUT)
    INDEX = {r['LineID']:r for r in load(ROOT/'voice/fuz-check.tsv')}
    assert len(entries) == len(INDEX) == 174
    assert set(INDEX) == {r['LineID'] for r in entries}
    assert len({r['GroupID'] for r in entries if r['PlayerZH']}) == 26
    assert sum(bool(r['PlayerZH']) for r in entries) == 52
    attach_gates(entries)
    (HERE/'audio').mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(prepare,entries))
    print('Prepared',len(rows),'MP3 clips at 22050 Hz/64k mono')
    if '--audio' not in sys.argv:
        source = (HERE/'reader.html').read_text(encoding='utf-8')
        assert source.count('___DATA___') == 1
        data = json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
        OUTPUT.parent.mkdir(exist_ok=True)
        OUTPUT.write_text(source.replace('___DATA___',data), encoding='utf-8', newline='\n')
        print(OUTPUT.name,OUTPUT.stat().st_size,hashlib.sha256(OUTPUT.read_bytes()).hexdigest())
