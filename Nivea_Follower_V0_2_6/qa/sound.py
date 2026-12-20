"""Read-only D1 voice audit. Decode all extracted XWMA through pipes.

The only written file is qa/sound.json. No speech synthesis or LIP generation.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import wave

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
VOICE = ROOT / 'voice'
sys.dont_write_bytecode = True
sys.path.insert(0, str(VOICE / 'toolkit'))
from prepare import dependency, interpolate, samples, sha, table
from fuz import split_lip, unpack


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def indexed(file):
    rows = table(file)
    mapping = {r['LineID']: r for r in rows}
    check(len(mapping) == len(rows) == 174, file.name + ' count or duplicate')
    check(all(re.fullmatch(r'NV_D1_[A-Z0-9_]+', k) for k in mapping), file.name + ' identifiers')
    return mapping


def call(tool, args, data=b''):
    env = dict(os.environ)
    env.pop('FFREPORT', None)
    result = subprocess.run([str(tool), '-nostdin', *args], input=data, capture_output=True,
                            env=env, timeout=30, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    check(result.returncode == 0 and not result.stderr, result.stderr.decode(errors='replace'))
    return result.stdout


def inspect_line(tool, row, src, proof, slot):
    key = row['LineID']
    voice = row['VoiceEN']
    check(voice == src['VoiceEN'] == proof['VoiceEN'], 'English text')
    check(voice.translate(str.maketrans({'“':'', '”':'', '…':'...'})) == proof['LipText'], 'LIP transcript')
    master = VOICE / 'master' / (key + '.wav')
    check(sha(master) == proof['MasterSHA256'] == src['MasterSHA256'].lower(), 'master SHA-256')
    signal = samples(master, 22050)
    reference = interpolate(signal)
    check(np.array_equal(signal, reference[::2]), 'master samples')
    # Reconstruct the exact historical 44100 Hz working WAV in memory.
    memory = io.BytesIO()
    with wave.open(memory, 'wb') as w:
        w.setparams((1, 2, 44100, 0, 'NONE', 'not compressed'))
        w.writeframes(reference.tobytes())
    check(digest(memory.getvalue()) == proof['WavSHA256'], 'working WAV SHA-256')
    fuz = (VOICE / 'assets' / (key + '.fuz')).read_bytes()
    check(len(fuz) == int(proof['FuzBytes']) and digest(fuz) == proof['FuzSHA256'], 'FUZ SHA-256')
    lip = split_lip(fuz)
    check(digest(lip) == proof['LipSHA256'], 'LIP SHA-256')
    stream, packets, expected = unpack(fuz, lip)
    check(packets == int(proof['Packets']), 'packet count')
    raw = call(tool, ['-hide_banner', '-loglevel', 'error', '-xerror', '-f', 'xwma',
                      '-i', 'pipe:0', '-map', '0:a:0', '-f', 's16le', '-acodec', 'pcm_s16le', 'pipe:1'], stream)
    decoded = np.frombuffer(raw, dtype='<i2').astype(float)
    check(len(decoded) == expected == int(proof['DecodedSamples']), 'dpds sample count')
    check(abs(len(decoded) - len(reference)) <= 2048, 'duration outside one encoder frame')
    check(abs(len(decoded)/44100 - float(proof['DecodedSeconds'])) < .00001, 'fragment duration')
    check(np.any(decoded), 'silence')
    rms = float(20*np.log10(np.sqrt(np.mean(decoded**2))/32768))
    ref = reference.astype(float)
    n = min(len(decoded), len(ref))
    # No time shifting, no peak alignment. Include any unmatched tail in the denominator.
    corr = float(np.sum(decoded[:n]*ref[:n]) / np.sqrt(np.sum(decoded**2)*np.sum(ref**2)))
    check(corr > .98 and rms > -45, f'correlation={corr}, RMS={rms}')
    return {'slot':slot, 'id':key, 'fuz_sha256':digest(fuz), 'lip_sha256':digest(lip),
            'master_sha256':proof['MasterSHA256'], 'decoded_pcm_sha256':digest(raw),
            'lip_bytes':len(lip), 'fuz_bytes':len(fuz), 'packets':packets, 'samples':expected,
            'master_samples_22050':len(signal), 'correlation':round(corr, 8), 'rms_dbfs':round(rms, 4)}


def audit(tool):
    script = indexed(ROOT / 'data/Nivea_Daily_01.tsv')
    sources = indexed(VOICE / 'sources.tsv')
    proofs = indexed(VOICE / 'fuz-check.tsv')
    slots = {k:int(v['Slot']) for k,v in indexed(ROOT / 'data/slots.tsv').items()}
    check(set(script) == set(sources) == set(proofs) == set(slots), 'catalogue key mismatch')
    check(set(slots.values()) == set(range(1,175)), 'slot allocation')
    for folder, ext in [('assets','.fuz'), ('master','.wav')]:
        check({p.stem for p in (VOICE / folder).glob('*'+ext)} == set(script), folder + ' inventory')
    version = call(tool, ['-version']).decode(errors='replace').splitlines()[0]
    print(version, flush=True)
    def verify(key):
        try:
            return inspect_line(tool, script[key], sources[key], proofs[key], slots[key])
        except Exception as exc:
            raise RuntimeError(key + ' ' + str(exc)) from exc
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(verify, sorted(slots, key=slots.get)))
    for key in ('fuz_sha256','lip_sha256','master_sha256','decoded_pcm_sha256'):
        check(len({r[key] for r in rows}) == len(rows), 'duplicate ' + key)
    return {'status':'PASS', 'version':'0.2.6', 'ffmpeg':version, 'ffmpeg_sha256':sha(tool),
            'decoded':len(rows), 'matched_lips':len(rows), 'matched_masters':len(rows),
            'dpds_matches':len(rows), 'channels':1, 'hz':44100,
            'total_fuz_bytes':sum(r['fuz_bytes'] for r in rows),
            'total_decoded_seconds':round(sum(r['samples'] for r in rows)/44100, 3),
            'minimum_correlation':min(r['correlation'] for r in rows),
            'min_rms_dbfs':min(r['rms_dbfs'] for r in rows),
            'max_rms_dbfs':max(r['rms_dbfs'] for r in rows),
            'scope':'Existing FUZE v1 assets, LIP headers and hashes, FFmpeg XWMA decode, '
                    'zero-lag comparison to verified WAV references. No new XAudio2 or game run.',
            'lines':rows}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ffmpeg', type=Path, help='FFmpeg executable, otherwise use FFMPEG or PATH')
    args = parser.parse_args()
    output = ROOT / 'qa/sound.json'
    try:
        result = audit(dependency('FFMPEG', 'ffmpeg.exe' if os.name == 'nt' else 'ffmpeg', args.ffmpeg))
    except Exception as exc:
        output.write_text(json.dumps({'status':'FAIL','reason':str(exc)},indent=2)+'\n',encoding='utf-8')
        raise
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8', newline='\n')
    print(json.dumps({k:v for k,v in result.items() if k!='lines'}, indent=2))
