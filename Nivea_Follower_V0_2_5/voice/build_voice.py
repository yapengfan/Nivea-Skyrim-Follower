"""Offline D1 masters -> Skyrim lip and xWMA -> FUZE v1. Writes only under voice/."""
import concurrent.futures as futures
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import wave
import numpy as np

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parents[1] / 'Nivea_Follower_V0_2_2/voicefix'
TSV = ROOT.parent / 'data/Nivea_Daily_01.tsv'
ASSETS = ROOT / 'assets'
sys.dont_write_bytecode = True
sys.path.insert(0, str(OLD))
from prepare import EXE, CDF, sha, table, save, samples
from fuz import FORMAT, FFMPEG, chunk, unpack

ENCODER = OLD / 'encode.exe'
XCHECK = OLD / 'xcheck.exe'
FILT = np.sinc(np.arange(-31.5, 32, 1)) * np.kaiser(64, 9)


def run(args, cwd, data=None):
    return subprocess.run(args, cwd=cwd, input=data, capture_output=True, timeout=45,
                          creationflags=subprocess.CREATE_NO_WINDOW, check=True)


def encode(raw, folder):
    (folder / 'pcm.raw').write_bytes(raw)
    proc = run([str(ENCODER), 'pcm.raw', 'wma.bin'], folder)
    pts = [tuple(map(int, line.split())) for line in proc.stdout.splitlines()]
    data = (folder / 'wma.bin').read_bytes()
    assert len(data) == len(pts) * 2230 and all(n == 2230 for n, t, d in pts)
    dpds = [round((t + d) * 44100 / 10_000_000) * 2 for n, t, d in pts]
    assert dpds[0] > 0 and all(a < b for a, b in zip(dpds, dpds[1:]))
    assert abs(dpds[-1] - len(raw)) <= 8192
    return chunk(b'RIFF', b'XWMA' + chunk(b'fmt ', FORMAT) +
                 chunk(b'dpds', struct.pack('<%dI' % len(dpds), *dpds)) + chunk(b'data', data))


def clip(row, src):
    key, text = row['LineID'], row['VoiceEN']
    assert re.fullmatch(r'NV_D1_[A-Z0-9_]+', key) and text == src['VoiceEN']
    assert src['Token'] == 'TTS_MS_EN-US_ZIRA_11.0' and (src['Rate'], src['Volume']) == ('0', '90')
    master = ROOT / 'master' / (key + '.wav')
    assert sha(master) == src['MasterSHA256'].lower()
    folder = ROOT / 'work' / key
    folder.mkdir(parents=True, exist_ok=True)
    wav, lip = folder / 'input.wav', folder / 'output.lip'
    raw = samples(master, 22050)
    output = np.empty(len(raw) * 2)
    output[::2] = raw
    output[1::2] = np.convolve(raw, FILT / FILT.sum())[32:32 + len(raw)]
    assert np.max(abs(output)) < 32767
    with wave.open(str(wav), 'wb') as w:
        w.setparams((1, 2, 44100, 0, 'NONE', 'not compressed'))
        w.writeframes(np.rint(output).astype('<i2').tobytes())
    pcm = samples(wav)
    assert np.array_equal(pcm[::2], raw)
    # FaceFXWrapper's legacy command-line parser expects ASCII. Only punctuation is changed.
    liptext = text.translate(str.maketrans({'“': '', '”': '', '…': '...'}))
    assert liptext.isascii()
    path = ASSETS / (key + '.fuz')
    meta = folder / 'record.json'
    reuse = False
    if meta.exists() and path.exists() and lip.exists() and (folder / 'resampled.wav').exists():
        prev = json.loads(meta.read_text(encoding='utf-8'))
        reuse = (prev['WavSHA256'], prev['LipText'], prev['LipSHA256'], prev['FuzSHA256']) == (
            sha(wav), liptext, sha(lip), sha(path))
    if not reuse:
        run([str(EXE), 'Skyrim', 'USEnglish', str(CDF), wav.name, 'resampled.wav', lip.name, liptext], folder)
        xwma = encode(pcm.astype('<i2').tobytes(), folder)
        path.write_bytes(struct.pack('<4sII', b'FUZE', 1, lip.stat().st_size) + lip.read_bytes() + xwma)
    resampled = samples(folder / 'resampled.wav', 16000)
    assert abs(len(resampled) / 16000 - len(pcm) / 44100) < .001
    data = lip.read_bytes()
    version, size, flags = struct.unpack_from('<III', data)
    assert version == 1 and size > 0 and flags & 1 and len(set(data[12:])) > 32
    actual, packets, nsamp = unpack(path.read_bytes(), lip.read_bytes())
    proc = run([str(FFMPEG), '-hide_banner', '-loglevel', 'error', '-xerror', '-f', 'xwma',
                '-i', 'pipe:0', '-f', 's16le', '-acodec', 'pcm_s16le', 'pipe:1'], folder, actual)
    assert not proc.stderr, proc.stderr
    decoded = np.frombuffer(proc.stdout, dtype='<i2').astype(float)
    n = min(len(decoded), len(pcm))
    corr = np.sum(decoded[:n] * pcm[:n]) / np.sqrt(np.sum(decoded**2) * np.sum(pcm**2))
    rms = 20 * np.log10(np.mean(decoded**2)**0.5 / 32768)
    assert len(decoded) == nsamp and corr > .98 and rms > -45, (key, len(decoded), nsamp, corr, rms)
    record = dict(LineID=key, SourceSeconds=round(len(pcm) / 44100, 5),
                  DecodedSeconds=round(len(decoded) / 44100, 5), XAudio2Samples=int(nsamp),
                  DecodedSamples=len(decoded), Packets=packets, Correlation=round(corr, 6),
                  DecodedRMS_dBFS=round(rms, 2), MasterSHA256=sha(master), WavSHA256=sha(wav),
                  LipSHA256=sha(lip), FuzSHA256=sha(path), FuzBytes=path.stat().st_size,
                  VoiceEN=text, LipText=liptext, InGameVerified='no')
    meta.write_text(json.dumps(record, indent=2), encoding='utf-8')
    return record


def build():
    if not __debug__:
        raise RuntimeError('Checks require running without -O.')
    assert sha(EXE) == '114ff87a4e1ffa19c96a76488c8fad27afdb3ee1fd47baebc9a62dedecbaa6f1'
    assert sha(CDF) == 'f9edcecf534f1c1bf187ee5ebf62b2856c574af441f1a6b83a7fb639c6d27974'
    assert sha(ENCODER) == 'a1a3d4afb69735096de4c94ba1e15c023188c3a68b150ff4adba64f7f01d1fae'
    entries = table(TSV)
    src = {r['LineID']: r for r in table(ROOT / 'sources.tsv')}
    assert len(entries) == len(src) == 174 and set(src) == {r['LineID'] for r in entries}
    ASSETS.mkdir(exist_ok=True)
    done = {}
    errors = []
    with futures.ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {pool.submit(clip, r, src[r['LineID']]): r['LineID'] for r in entries}
        for job in futures.as_completed(jobs):
            key = jobs[job]
            try:
                done[key] = job.result()
                if len(done) % 10 == 0:
                    print('FFmpeg verified', len(done), '/', len(entries), flush=True)
            except Exception as exc:
                print('FAILED', key, repr(exc), flush=True)
                errors.append(key)
    if errors:
        raise RuntimeError(errors)
    results = [done[r['LineID']] for r in entries]
    for key in ('FuzSHA256', 'LipSHA256', 'MasterSHA256'):
        assert len({r[key] for r in results}) == 174, key
    assert set(src) == {p.stem for p in ASSETS.glob('*.fuz')}
    save(ROOT / 'fuz-check.tsv', results)
    print('Finished', len(results), 'FUZE v1 + lip pairs. Source SHA256', sha(TSV), flush=True)
    assert sha(XCHECK) == '1392ca2cc0776e06ae66f7f1b88032e0b508af7bdf32d84474c8b5b18cf8d7d3'
    x = run([str(XCHECK)], ROOT)
    (ROOT / 'xaudio2.tsv').write_bytes(x.stdout)
    native = {r['LineID']: r for r in table(ROOT / 'xaudio2.tsv')}
    assert set(native) == set(done)
    for key, r in native.items():
        expected = done[key]['DecodedSamples']
        assert int(r['ExpectedSamples']) == expected
        assert int(r['PeakObservedBeforeStreamEnd']) + 4096 >= expected
        assert r['Error'] == '00000000' and r['StreamEnd'] == '1' and r['BuffersQueued'] == '0'
    print('XAudio2 stream completion', len(native))


if __name__ == '__main__':
    build()
