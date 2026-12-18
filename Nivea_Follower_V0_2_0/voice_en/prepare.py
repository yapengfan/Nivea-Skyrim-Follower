"""Prepare 44.1k copies and check 6 English technical auditions. Python 3.12 + NumPy."""
import csv
import hashlib
import math
import wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
TABLE = ROOT.parents[1] / 'Nivea_Follower_V0_2_0_Design' / 'NIVEA_V0.2.0_台词库.tsv'
IDS = ('NV_GREETING_001', 'NV_FOLLOW_002', 'NV_COMBAT_001')
VOICES = ('Natural', 'Reserved')
EXTRA = ('NV_TALK_002', 'NV_TALK_003', 'NV_TALK_008')


def read_table(path):
    with path.open('r', encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def write_table(name, rows):
    with (ROOT / name).open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter='\t')
        writer.writeheader()
        writer.writerows(rows)


def read_audio(path, rate):
    with wave.open(str(path), 'rb') as stream:
        assert (stream.getnchannels(), stream.getsampwidth(), stream.getframerate(),
                stream.getcomptype()) == (1, 2, rate, 'NONE'), path
        pcm = np.frombuffer(stream.readframes(stream.getnframes()), dtype='<i2').astype(float)
        assert len(pcm) == stream.getnframes()
        return pcm


def upsample(data):
    # The original sample points remain exact. Sinc interpolate odd samples.
    grid = np.arange(-31.5, 32, 1)
    h = np.sinc(grid) * np.kaiser(len(grid), 9)
    out = np.empty(len(data) * 2)
    out[::2] = data
    out[1::2] = np.convolve(data, h / h.sum())[32:32 + len(data)]
    assert np.max(np.abs(out)) < 32767, 'upsampled signal would clip'
    return np.rint(out).astype('<i2')


def stats(file, rate, pcm, name, line_id):
    active = np.flatnonzero(np.abs(pcm) >= 104)  # about -50 dBFS
    rms = math.sqrt(float(np.mean(pcm ** 2)))
    peak = np.max(np.abs(pcm))
    assert len(active) > rate * 0.05 and rms > 100 and peak < 32767
    assert 0.5 < len(pcm) / rate < 30
    return dict(LineID=line_id, candidate=name, path=file.relative_to(ROOT).as_posix(),
                format='PCM16 mono', sample_rate=rate, seconds=round(len(pcm) / rate, 4),
                peak_dBFS=round(20 * math.log10(peak / 32768), 2),
                rms_dBFS=round(20 * math.log10(rms / 32768), 2),
                head_ms=round(1000 * active[0] / rate),
                tail_ms=round(1000 * (len(pcm) - active[-1] - 1) / rate),
                sha256=hashlib.sha256(file.read_bytes()).hexdigest())


def prepare():
    rows = [row for row in read_table(TABLE) if row['试听'] == '是']
    assert len(rows) == len({r['LineID'] for r in rows}) == 10
    english = {r['LineID']: r['Nivea_EN'] for r in read_table(ROOT.parent / 'localization/en.tsv')}
    sources = read_table(ROOT / 'sources.tsv')
    lookup = {(row['LineID'], row['Candidate']): row for row in sources}
    assert len(lookup) == len(sources) == 9
    metrics = []
    for row in rows:
        line_id = row['LineID']
        row['Nivea_EN'] = english[line_id]
        row['试音状态'] = ('同一英语女声，两种语速' if line_id in IDS else
                           '仅自然档试听，未生成口型' if line_id in EXTRA else '待定')
        for name in VOICES:
            ready = line_id in IDS or (line_id in EXTRA and name == 'Natural')
            row[name] = f'{name}/{line_id}.wav' if ready else ''
            if not ready:
                continue
            source = lookup[line_id, name]
            assert source['Text'] == english[line_id] and source['Subtitle_ZH'] == row['妮薇娅台词']
            assert source['Culture'] == 'en-US' and source['Token'] == 'TTS_MS_EN-US_ZIRA_11.0'
            file = ROOT / row[name]
            raw = read_audio(file, 22050)
            record = stats(file, 22050, raw, name, line_id)
            assert record['sha256'].upper() == source['SHA256']
            metrics.append(record)
            if line_id in EXTRA:
                continue
            dest = ROOT / 'ck44100' / row[name]
            dest.parent.mkdir(exist_ok=True, parents=True)
            with wave.open(str(dest), 'wb') as wavefile:
                wavefile.setparams((1, 2, 44100, 0, 'NONE', 'not compressed'))
                wavefile.writeframes(upsample(raw).tobytes())
            output = read_audio(dest, 44100)
            assert np.array_equal(output[::2], raw) and len(output) == len(raw) * 2
            metrics.append(stats(dest, 44100, output, name, line_id))
    assert len(metrics) == len(set(item['sha256'] for item in metrics)) == 15
    write_table('auditions.tsv', rows)
    write_table('wave-check.tsv', metrics)
    print('Checked', len(metrics), 'WAV files and', len(rows), 'audition rows.')


if __name__ == '__main__':
    prepare()
