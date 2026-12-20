"""V0.2.2 voice helpers, scoped to the D1 assets in this project."""
import csv
import hashlib
import os
from pathlib import Path
import shutil
import wave

import numpy as np


def dependency(variable, name, override=None):
    """Resolve only the selected tool. Read-only checks need just FFmpeg."""
    chosen = override or os.environ.get(variable)
    if chosen:
        path = Path(chosen).expanduser().resolve()
    else:
        path = Path(__file__).resolve().parent / name
        if not path.is_file() and name != 'FonixData.cdf':
            command = shutil.which(name)
            if command:
                path = Path(command).resolve()
    if not path.is_file():
        raise FileNotFoundError(f'Set {variable} to the full path of {name}')
    return path


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def table(file):
    with file.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def save(file, rows):
    with file.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t')
        writer.writeheader()
        writer.writerows(rows)


def samples(file, rate=44100):
    with wave.open(str(file), 'rb') as w:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (rate, 1, 2):
            raise ValueError(f'Expected mono PCM16 at {rate} Hz for {file.name}')
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(float)
        if len(pcm) != w.getnframes():
            raise ValueError(f'Truncated WAV for {file.name}')
    if len(pcm) <= rate/3 or np.max(np.abs(pcm)) >= 32767 or np.mean(pcm**2) <= 10000:
        raise ValueError(f'Check duration, clipping or silence for {file.name}')
    return pcm


def interpolate(master):
    """Double a mono 22050-Hz signal without changing its original samples."""
    filt = np.sinc(np.arange(-31.5, 32, 1)) * np.kaiser(64, 9)
    output = np.empty(len(master)*2)
    output[::2] = master
    output[1::2] = np.convolve(master, filt / filt.sum())[32:32+len(master)]
    if np.max(np.abs(output)) >= 32767:
        raise ValueError('Clipping after interpolation')
    return np.rint(output).astype('<i2')
