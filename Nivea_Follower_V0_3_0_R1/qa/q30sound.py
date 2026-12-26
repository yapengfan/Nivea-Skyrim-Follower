"""Q30 voice audit. Decode every xWMA and MP3, compare to source, check XAudio2 records.

The only written file is qa/q30sound.json. No speech synthesis or LIP generation.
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
    check(len(mapping) == len(rows) == 125, file.name + ' count or duplicate')
    check(all(re.fullmatch(r'NV_PQ_[A-Z0-9_]+', k) for k in mapping), file.name + ' identifiers')
    return mapping


def call(tool, args, data=b''):
    env = dict(os.environ)
    env.pop('FFREPORT', None)
    result = subprocess.run([str(tool), '-nostdin', *args], input=data, capture_output=True,
                            env=env, timeout=30, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    check(result.returncode == 0 and not result.stderr, result.stderr.decode(errors='replace'))
    return result.stdout


def inspect_line(tool, row, src, proof, slot, mp3, native):
    key = row['LineID']
    voice = row['VoiceEN']
    check(voice.strip() and voice == src['VoiceEN'] == proof['VoiceEN'] == mp3['VoiceEN'], 'English text')
    check((src['Token'], src['Rate'], src['Volume']) == ('TTS_MS_EN-US_ZIRA_11.0', '0', '90'), 'Zira settings')
    check(voice.translate(str.maketrans({'“':'', '”':'', '…':'...', '’': "'"})) == proof['LipText'], 'LIP transcript')
    master = VOICE / 'master' / (key + '.wav')
    check(sha(master) == proof['MasterSHA256'] == src['MasterSHA256'].lower(), 'master SHA-256')
    signal = samples(master, 22050)
    reference = interpolate(signal)
    check(np.array_equal(signal, reference[::2]), 'master samples')
    # Reconstruct the exact 44100 Hz working WAV in memory.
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
    check(int(native['ExpectedSamples']) == int(proof['XAudio2Samples']) == len(decoded), 'XAudio2 dpds')
    check(native['StreamEnd'] == '1' and native['BuffersQueued'] == '0' and native['Error'] == '00000000',
          'XAudio2 completion')
    check(int(native['PeakObservedBeforeStreamEnd']) + 4096 >= len(decoded), 'XAudio2 playback count')
    clip = ROOT / 'preview/audio' / (key + '.mp3')
    check(sha(clip) == mp3['MP3SHA256'] and clip.stat().st_size == int(mp3['MP3Bytes']), 'MP3 hash')
    check(sha(master) == mp3['MasterSHA256'] and abs(len(signal)/22050 - float(mp3['Seconds'])) < .00001,
          'MP3 source')
    playback = call(tool, ['-hide_banner', '-loglevel', 'error', '-xerror', '-f', 'mp3',
                           '-i', str(clip), '-map', '0:a:0', '-f', 's16le', '-acodec', 'pcm_s16le', 'pipe:1'])
    mp = np.frombuffer(playback, dtype='<i2').astype(float)
    # Some MP3 decoders retain a short tail of encoder padding. Require exact zeroes
    # within two milliseconds, full coverage of the input and no start offset.
    padding = len(mp) - len(signal)
    check(0 <= padding <= 44 and not np.any(mp[len(signal):]), 'audition duration')
    match = float(np.sum(mp[:len(signal)]*signal) / np.sqrt(np.sum(mp**2)*np.sum(signal**2)))
    check(match > .98, 'audition waveform mismatch')
    return {'slot':slot, 'id':key, 'fuz_sha256':digest(fuz), 'lip_sha256':digest(lip),
            'mp3_sha256':sha(clip), 'mp3_trailing_zeros':padding, 'mp3_correlation':round(match, 8),
            'xAudio2_peak':int(native['PeakObservedBeforeStreamEnd']),
            'master_sha256':proof['MasterSHA256'], 'decoded_pcm_sha256':digest(raw),
            'lip_bytes':len(lip), 'fuz_bytes':len(fuz), 'packets':packets, 'samples':expected,
            'master_samples_22050':len(signal), 'correlation':round(corr, 8), 'rms_dbfs':round(rms, 4)}


def audit(tool):
    sources = indexed(VOICE / 'sources.tsv')
    proofs = indexed(VOICE / 'fuz-check.tsv')
    mp3 = indexed(VOICE / 'mp3.tsv')
    native = indexed(VOICE / 'xaudio2.tsv')
    data = json.loads((ROOT / 'data/handoff/quest.json').read_text(encoding='utf-8-sig'))
    script = {v['LineID']:v for v in data['voices']}
    check(list(script.values()) == data['voices'], 'catalogue JSON mismatch')
    check(set(script) == set(sources) == set(proofs) == set(mp3) == set(native),
          'catalogue key mismatch')
    slots = {key:i for i,key in enumerate(script, 1)}
    labels = {'Taya':'塔娅', 'Pinecone':'松果', 'Frostscales':'霜鳞族', 'Windkeeper':'守风的', 'Nivea':'妮薇娅',
              'Whiterun':'白漫城', 'Bannered Mare':'母马横幅', 'Windpeak Inn':'风峰客栈', 'Dawnstar':'晨星城', 'Mum':'娘'}
    names = {}
    for token,label in labels.items():
        ids = [key for key,row in script.items() if token in row['VoiceEN']]
        check(ids and all(label in script[key]['ResponseZH'] and token in proofs[key]['LipText'] for key in ids),
              'proper name mismatch ' + token)
        names[token] = ids
    check(not ({r['id'] for r in data['captions']} & set(script)), 'captions cannot be voiced')
    check(all('守风者' == r['speaker'] and 'Windkeeper' == r['speakerEN'] for r in data['captions']), 'caption attribution')
    check({p['ref'] for p in data['parts'] if p['type']=='line'}|{m['variant'] for m in data['memories']} == set(script), 'dialogue part voice IDs')
    check({s['Speaker'] for s in script.values()} == {'妮薇娅'}, 'unexpected speaker')
    check(len(data['nodes']) == 51 and len(data['captions'])==11 and not data['talks'], 'quest scope')
    check({p.stem for p in (ROOT/'preview/audio').glob('NV_PQ_*.mp3')} == set(script), 'MP3 inventory')
    for folder, ext in [('assets','.fuz'), ('master','.wav')]:
        check({p.stem for p in (VOICE / folder).glob('*'+ext)} == set(script), folder + ' inventory')
    version = call(tool, ['-version']).decode(errors='replace').splitlines()[0]
    print(version, flush=True)
    def verify(key):
        try:
            return inspect_line(tool, script[key], sources[key], proofs[key], slots[key], mp3[key], native[key])
        except Exception as exc:
            raise RuntimeError(key + ' ' + str(exc)) from exc
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(verify, sorted(slots, key=slots.get)))
    for key in ('fuz_sha256','lip_sha256','mp3_sha256','master_sha256','decoded_pcm_sha256'):
        check(len({r[key] for r in rows}) == len(rows), 'duplicate ' + key)
    return {'status':'PASS', 'version':'0.3.0', 'ffmpeg':version, 'ffmpeg_sha256':sha(tool),
            'decoded':len(rows), 'nodes':len(data['nodes']), 'matched_lips':len(rows), 'matched_masters':len(rows),
            'verified_mp3':len(rows), 'xaudio2_completed':len(rows),
            'punctuation_adjusted_for_lip':sum(v['LipText'] != v['VoiceEN'] for v in proofs.values()),
            'mp3_padded_count':sum(r['mp3_trailing_zeros'] > 0 for r in rows),
            'mp3_max_padding_samples':max(r['mp3_trailing_zeros'] for r in rows),
            'mp3_minimum_correlation':min(r['mp3_correlation'] for r in rows),
            'total_lip_bytes':sum(r['lip_bytes'] for r in rows),
            'total_mp3_bytes':sum(int(x['MP3Bytes']) for x in mp3.values()),
            'min_decoded_seconds':round(min(r['samples'] for r in rows)/44100, 3),
            'max_decoded_seconds':round(max(r['samples'] for r in rows)/44100, 3),
            'total_master_seconds':round(sum(r['master_samples_22050'] for r in rows)/22050, 3),
            'dpds_matches':len(rows), 'channels':1, 'hz':44100,
            'total_fuz_bytes':sum(r['fuz_bytes'] for r in rows),
            'total_decoded_seconds':round(sum(r['samples'] for r in rows)/44100, 3),
            'minimum_correlation':min(r['correlation'] for r in rows),
            'min_rms_dbfs':min(r['rms_dbfs'] for r in rows),
            'max_rms_dbfs':max(r['rms_dbfs'] for r in rows),
            'scope':'Existing FUZE v1 assets, LIP headers and hashes, FFmpeg XWMA decode, '
                    'MP3 decode, zero-lag comparison to verified WAV references and muted XAudio2 logs. No game run.',
            'name_occurrences':names,'named_captions':len(data['captions']),'lines':rows}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ffmpeg', type=Path, help='FFmpeg executable, otherwise use FFMPEG or PATH')
    args = parser.parse_args()
    output = ROOT / 'qa/q30sound.json'
    try:
        result = audit(dependency('FFMPEG', 'ffmpeg.exe' if os.name == 'nt' else 'ffmpeg', args.ffmpeg))
    except Exception as exc:
        output.write_text(json.dumps({'status':'FAIL','reason':str(exc)},indent=2)+'\n',encoding='utf-8')
        raise
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8', newline='\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('lines','name_occurrences')}, indent=2))
