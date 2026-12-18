"""Test FaceFX only for the three selected en-US lines in both Zira presets."""
import hashlib
import json
import shutil
import struct
import subprocess
import wave
from pathlib import Path
from prepare import ROOT, IDS, VOICES, read_table, write_table

MODS = Path('D:/V6.1/iniRePather-Skyrim/mods')
EXE = MODS / 'Mantella/Sound/Voice/Processing/FaceFXWrapper.exe'
CDF = MODS / 'FonixData_File_Mod_Manager_Install/Sound/Voice/Processing/FonixData.cdf'
OUT = ROOT / 'probe'


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def probe():
    assert digest(EXE) == '114ff87a4e1ffa19c96a76488c8fad27afdb3ee1fd47baebc9a62dedecbaa6f1'
    assert digest(CDF) == 'f9edcecf534f1c1bf187ee5ebf62b2856c574af441f1a6b83a7fb639c6d27974'
    english = {r['LineID']: r['Nivea_EN'] for r in read_table(ROOT.parent / 'localization/en.tsv')}
    inputs = {(r['LineID'], r['Candidate']): r for r in read_table(ROOT / 'sources.tsv')}
    checks = {r['path']: r for r in read_table(ROOT / 'wave-check.tsv')}
    target = next(OUT / str(n) for n in range(1, 1000) if not (OUT / str(n)).exists())
    target.mkdir(parents=True)
    report = dict(exe_sha256=digest(EXE), cdf_sha256=digest(CDF), verified_in_game=False,
                  alignment_verified=False, runs=[])
    pairs = []
    for name in VOICES:
        for line_id in IDS:
            source = inputs[line_id, name]
            text = source['Text']
            assert text == english[line_id] and text.isascii()
            assert source['SHA256'].lower() == digest(ROOT / name / (line_id + '.wav'))
            wav = f'ck44100/{name}/{line_id}.wav'
            assert checks[wav]['sha256'] == digest(ROOT / wav)
            resampled = f'{name}_{line_id}_16k.wav'
            lip = f'{name}_{line_id}.lip'
            arguments = [str(EXE), 'Skyrim', 'USEnglish', str(CDF), '../../' + wav,
                         resampled, lip, text]
            result = subprocess.run(arguments, cwd=target, timeout=30, capture_output=True,
                                    creationflags=subprocess.CREATE_NO_WINDOW, check=False)
            report['runs'].append(dict(parameters=arguments, exit_code=result.returncode,
                                       stdout=result.stdout.decode(errors='replace'),
                                       stderr=result.stderr.decode(errors='replace')))
            (target / 'result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
            result.check_returncode()
            with wave.open(str(target / resampled)) as wf:
                assert (wf.getframerate(), wf.getsampwidth(), wf.getnchannels()) == (16000, 2, 1)
                seconds = wf.getnframes() / wf.getframerate()
            assert abs(seconds - float(checks[wav]['seconds'])) < 0.001
            data = (target / lip).read_bytes()
            version, size, flags = struct.unpack_from('<III', data)
            assert version == 1 and size > 0 and flags & 1 and len(data) > 64 and len(set(data[12:])) > 32
            deploy = wav[:-4] + '.lip'
            shutil.copyfile(target / lip, ROOT / deploy)
            assert digest(target / lip) == digest(ROOT / deploy)
            row = dict(LineID=line_id, Candidate=name, Wav=wav, Lip=deploy, Text=text,
                       Subtitle_ZH=source['Subtitle_ZH'], Seconds=checks[wav]['seconds'],
                       WavSHA256=checks[wav]['sha256'], LipSHA256=digest(ROOT / deploy),
                       LipBytes=len(data), HeaderVersion=version, HeaderSize=size, HeaderFlags=flags,
                       Seconds16k=seconds, Source16kSHA256=digest(target / resampled),
                       Report=(target / 'result.json').relative_to(ROOT).as_posix(),
                       InGameVerified='no')
            pairs.append(row)
            print(name, line_id, 'LIP', len(data), 'bytes /', round(seconds, 3), 's')
    assert len(pairs) == len({r['LipSHA256'] for r in pairs}) == 6
    write_table('lip-check.tsv', pairs)


if __name__ == '__main__':
    probe()
