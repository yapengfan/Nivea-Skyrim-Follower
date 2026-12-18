"""Run a single, isolated FaceFX format probe. Never place this output in Data."""
import hashlib
import json
from pathlib import Path
import subprocess
import wave

ROOT = Path(__file__).resolve().parent
MODS = Path('D:/V6.1/iniRePather-Skyrim/mods')
EXE = MODS / 'Mantella/Sound/Voice/Processing/FaceFXWrapper.exe'
CDF = MODS / 'FonixData_File_Mod_Manager_Install/Sound/Voice/Processing/FonixData.cdf'
SOURCE = 'ck44100/Huihui/NV_GREETING_001.wav'
TEXT = 'Ni hao, lu ren. Yuan ni jin ri guo de an hao. You shen me shi ma?'
OUT = ROOT / 'probe'


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def probe():
    assert digest(EXE) == '114ff87a4e1ffa19c96a76488c8fad27afdb3ee1fd47baebc9a62dedecbaa6f1'
    assert digest(CDF) == 'f9edcecf534f1c1bf187ee5ebf62b2856c574af441f1a6b83a7fb639c6d27974'
    OUT.mkdir(exist_ok=True)
    # Generate in a fresh subdirectory each run to exclude stale output.
    target = next(OUT / str(n) for n in range(1, 1000) if not (OUT / str(n)).exists())
    target.mkdir()
    arguments = [str(EXE), 'Skyrim', 'USEnglish', str(CDF), '../../' + SOURCE,
                 'resampled.wav', 'NV_GREETING_001.lip', TEXT]
    report = dict(parameters=arguments, exe_sha256=digest(EXE), cdf_sha256=digest(CDF),
                  wav_sha256=digest(ROOT / SOURCE), verified_in_game=False,
                  mandarin_alignment_verified=False)
    try:
        result = subprocess.run(arguments, cwd=target, timeout=30, capture_output=True,
                                creationflags=subprocess.CREATE_NO_WINDOW, check=False)
        report.update(exit_code=result.returncode, stdout=result.stdout.decode(errors='replace'),
                      stderr=result.stderr.decode(errors='replace'))
        for filename in ['resampled.wav', 'NV_GREETING_001.lip']:
            path = target / filename
            if not path.exists():
                continue
            report[filename] = dict(size=path.stat().st_size, sha256=digest(path))
            if path.suffix == '.wav':
                with wave.open(str(path)) as wav:
                    report[filename].update(rate=wav.getframerate(), channels=wav.getnchannels(),
                                            bits=wav.getsampwidth() * 8,
                                            seconds=wav.getnframes() / wav.getframerate())
            else:
                report[filename].update(header_hex=path.read_bytes()[:32].hex())
        if result.returncode or 'NV_GREETING_001.lip' not in report:
            raise RuntimeError('No confirmed output')
    finally:
        text = json.dumps(report, indent=2)
        (target / 'result.json').write_text(text, encoding='utf-8')
        print(text)


if __name__ == '__main__':
    probe()
