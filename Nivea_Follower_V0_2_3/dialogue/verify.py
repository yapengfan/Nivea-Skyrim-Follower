"""Offline dialogue and script checks. No game installation or network access required."""
import argparse
from pathlib import Path
from zipfile import ZipFile

from routes import ROOT, PLUGIN, VOICE, quest, readtable, sha, U, I
from verify_dialogue import verify
from plugin import make_esp
from papyrus.verify import run as check_scripts

DATA = ROOT.parent / "build" / "Data"
FULL = ROOT.parent / "dist" / "NiveaFollower_SE_0.2.3_NFF_EN_ZH_TEST_Full.zip"
ESP_SHA = "cfd0403a3b2053c67a9e9b207d14cca0c01fc6e5c796b779159b1180fd110112"


def indexed(filename):
    rows = readtable(ROOT / filename)
    by_id = {row["LineID"]: row for row in rows}
    assert len(by_id) == len(rows) == 33, filename
    return by_id


def check_audio(trace, read):
    """Check historical decode/playback measurements and the exact delivered bytes if supplied."""
    sounds, play = indexed("fuz-check.tsv"), indexed("xaudio2.tsv")
    assert set(sounds) == set(play) == {row["LineID"] for row in trace}
    assert len({r["FuzSHA256"] for r in sounds.values()}) == 33
    for key, row in sounds.items():
        x = play[key]
        assert row["DecodedSamples"] == row["XAudio2Samples"] == x["ExpectedSamples"], key
        assert int(row["DecodedSamples"]) > 0 and float(row["Correlation"]) > 0.98, key
        assert float(row["DecodedRMS_dBFS"]) > -50, key
        assert (x["StreamEnd"], x["BuffersQueued"], x["Error"]) == ("1", "0", "00000000"), key
    print("PASS 33 historical FUZ decode and XAudio2 measurement pairs")
    if read:
        for row in trace:
            path = row["Path"]
            fuz = read(path)
            m = sounds[row["LineID"]]
            assert sha(fuz) == m["FuzSHA256"] and len(fuz) == int(m["FuzBytes"]), path
            assert fuz[:8] == b"FUZE" + U(1), path
            offset = 12 + I(fuz, 8)
            assert sha(fuz[12:offset]) == m["LipSHA256"], path
            assert fuz[offset:offset+4] == b"RIFF" and fuz[offset+8:offset+12] == b"XWMA", path
        print("PASS 39 packaged FUZ paths, complete hashes, LIP hashes and xWMA headers")


def check(read, names, mo2):
    raw = read(PLUGIN) if read else None
    trace = verify(raw)
    scripts = check_scripts(read, mo2)
    assert scripts == {r["Script"] for r in trace if r["Script"]}
    if read:
        assert read("SEQ/NiveaFollower.seq") == U(quest)
        prefix = f"Sound/Voice/{PLUGIN}/{VOICE}/".casefold()
        assert {n for n in names if n.casefold().startswith(prefix)} == {r["Path"] for r in trace}
    check_audio(trace, read)


def main():
    if not __debug__:
        raise SystemExit("Assertions are required. Run without -O / PYTHONOPTIMIZE.")
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--source-only", action="store_true", help="Do not search for packaged files.")
    group.add_argument("--data", type=Path, help="Directory containing NiveaFollower.esp")
    group.add_argument("--zip", type=Path, help="Complete 0.2.3 installation ZIP")
    parser.add_argument("--mo2", type=Path, help="Optional MO2 root with the matching StockGame and NFF")
    parser.add_argument("--baseline", type=Path, help="Optional 0.1.7 Full ZIP for in-memory ESP rebuild")
    args = parser.parse_args()
    if args.baseline:
        with ZipFile(args.baseline) as z:
            assert sha(make_esp(z.read(PLUGIN))) == ESP_SHA
        print("PASS entire dialogue plugin reproduced from 0.1.7 ESP")
    if not (args.source_only or args.data or args.zip):
        if DATA.is_dir():
            args.data = DATA
        elif FULL.is_file():
            args.zip = FULL
    if args.data:
        names = [p.relative_to(args.data).as_posix() for p in args.data.rglob("*") if p.is_file()]
        check(lambda n: (args.data / n).read_bytes(), names, args.mo2)
    elif args.zip:
        with ZipFile(args.zip) as z:
            names = [n for n in z.namelist() if not n.endswith("/")]
            assert len(names) == len({n.casefold() for n in names}), "Duplicate archive paths"
            check(z.read, names, args.mo2)
    else:
        check(None, (), args.mo2)
        print("SOURCE ONLY: no packaged ESP, SEQ, scripts or voice payloads read.")


if __name__ == "__main__":
    main()
