"""Generate a separate nonverbal, lip-free switch for shared action/resume INFO."""
from build_voice import ROOT, XCHECK, encode, dependency, run, sha, table
from tempfile import TemporaryDirectory
from pathlib import Path
import struct
import json
import shutil


def main():
    ffmpeg = dependency('FFMPEG', 'ffmpeg.exe')
    destination = ROOT / 'bridge/Silence.fuz'
    destination.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as staging:
        folder = Path(staging)
        raw = bytes(2*11025)
        stream = encode(raw, folder)
        clip = folder / 'assets/Silence.fuz'
        clip.parent.mkdir()
        clip.write_bytes(struct.pack('<4sII', b'FUZE', 1, 0) + stream)
        body = clip.read_bytes()
        assert struct.unpack_from('<4sII', body) == (b'FUZE', 1, 0)
        assert body[12:16] == b'RIFF' and stream[38:42] == b'dpds'
        check = run([str(ffmpeg), '-hide_banner', '-loglevel', 'error', '-xerror',
                     '-f', 'xwma', '-i', 'pipe:0', '-f', 's16le', '-acodec', 'pcm_s16le', 'pipe:1'],
                    folder, body[12:])
        size, pcmbytes = struct.unpack_from('<II', stream, 42)
        assert size == 4 and not check.stderr and pcmbytes == len(check.stdout) and not any(check.stdout)
        duration = len(check.stdout)/88200
        assert .25 <= duration <= .4
        (folder/'log.tsv').write_bytes(run([str(XCHECK)], folder).stdout)
        result, = table(folder/'log.tsv')
        assert result['LineID'] == 'Silence' and result['StreamEnd'] == '1'
        assert result['Error'] == '00000000' and result['BuffersQueued'] == '0'
        assert int(result['ExpectedSamples']) == pcmbytes//2
        shutil.copyfile(clip, destination)
        record = dict(sha256=sha(destination), size=len(body), lip_bytes=0, decoded_nonzero=0,
                      seconds=round(duration,5), native=result, scope='Audio only. No in-game dialogue test.')
        (destination.parent/'check.json').write_text(json.dumps(record,indent=2)+'\n', encoding='utf-8',newline='\n')
        print(json.dumps(record))


if __name__ == '__main__':
    main()
