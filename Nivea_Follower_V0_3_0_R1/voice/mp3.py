"""Render the 125 indexed Zira masters as offline Q30 audition clips."""
import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
AUDIO = ROOT.parent / 'preview/audio'
SCRIPT = ROOT.parent / 'data/handoff/quest.json'
sys.path.insert(0, str(ROOT / 'toolkit'))
from prepare import dependency, sha, table, save, samples


def render(tool, row, source):
    key = row['LineID']
    if not re.fullmatch('NV_PQ_[A-Z0-9_]+', key) or row['VoiceEN'] != source['VoiceEN']:
        raise ValueError('Invalid identifier or transcript for ' + key)
    master = ROOT / 'master' / (key + '.wav')
    if sha(master) != source['MasterSHA256'].lower():
        raise ValueError('Wrong master for ' + key)
    duration = round(len(samples(master, 22050)) / 22050, 5)
    dest = AUDIO / (key + '.mp3')
    # Output to a seekable file so the encoder writes gapless metadata.
    with tempfile.TemporaryDirectory(dir=AUDIO) as tmp:
        out = Path(tmp) / dest.name
        cmd = [str(tool), '-nostdin', '-hide_banner', '-loglevel', 'error', '-xerror',
               '-i', str(master), '-map_metadata', '-1', '-ar', '22050', '-ac', '1',
               '-codec:a', 'libmp3lame', '-b:a', '64k', '-write_id3v1', '0',
               '-id3v2_version', '0', '-f', 'mp3', str(out)]
        result = subprocess.run(cmd, capture_output=True, timeout=30, check=True,
                                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        if result.stderr or out.stat().st_size < 1024:
            raise ValueError('MP3 encode error for ' + key)
        out.replace(dest)
    return dict(LineID=key, MasterSHA256=sha(master), Seconds=duration, MP3Bytes=dest.stat().st_size,
                MP3SHA256=sha(dest), VoiceEN=row['VoiceEN'])


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--ffmpeg', type=Path)
    opts = arg.parse_args()
    tool = dependency('FFMPEG', 'ffmpeg.exe' if os.name == 'nt' else 'ffmpeg', opts.ffmpeg)
    script, src = json.loads(SCRIPT.read_text(encoding='utf8'))['voices'], table(ROOT / 'sources.tsv')
    by_id = {row['LineID']:row for row in src}
    if len(src) != 125 or len(script) != 125 or len(by_id) != 125 or set(by_id) != {r['LineID'] for r in script}:
        raise ValueError('Q30 source mismatch')
    AUDIO.mkdir(exist_ok=True, parents=True)
    def clip(row):
        return render(tool, row, by_id[row['LineID']])
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(clip, script))
    if len({r['MP3SHA256'] for r in results}) != 125:
        raise ValueError('Repeated MP3 file')
    save(ROOT / 'mp3.tsv', results)
    print(len(results), 'Q30 audition files,', sum(r['MP3Bytes'] for r in results), 'bytes')


if __name__ == '__main__':
    main()
