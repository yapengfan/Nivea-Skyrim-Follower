"""FUZE v1 and xWMA packet layout from the V0.2.2 local encoder."""
import struct

import numpy as np


FORMAT = struct.pack('<HHIIHHH', 0x0161, 1, 44100, 6000, 2230, 16, 0)


def chunk(tag, payload):
    if len(tag) != 4 or len(payload) % 2:
        raise ValueError('Unaligned RIFF chunk')
    return tag + struct.pack('<I', len(payload)) + payload


def split_lip(fuz):
    magic, version, size = struct.unpack_from('<4sII', fuz)
    if (magic, version) != (b'FUZE', 1) or not 12 < size < len(fuz)-12:
        raise ValueError('Bad FUZE header or LIP extent')
    lip = fuz[12:12+size]
    lip_version, payload, flags = struct.unpack_from('<III', lip)
    if lip_version != 1 or not payload or not flags & 1 or len(set(lip[12:])) <= 32:
        raise ValueError('Bad LIP header or empty animation')
    return lip


def unpack(fuz, expected_lip):
    lip = split_lip(fuz)
    if lip != expected_lip:
        raise ValueError('LIP mismatch')
    xwm = fuz[12+len(lip):]
    if struct.unpack_from('<4sI4s', xwm) != (b'RIFF', len(xwm)-8, b'XWMA'):
        raise ValueError('Bad XWMA header')
    parts = {}
    pos = 12
    while pos < len(xwm):
        tag, n = struct.unpack_from('<4sI', xwm, pos)
        if tag in parts or n % 2 or pos+8+n > len(xwm):
            raise ValueError('Bad RIFF chunk')
        parts[tag] = xwm[pos+8:pos+8+n]
        pos += 8+n
    if list(parts) != [b'fmt ', b'dpds', b'data'] or parts[b'fmt '] != FORMAT:
        raise ValueError('Unexpected XWMA stream format')
    dpds = np.frombuffer(parts[b'dpds'], dtype='<u4').astype(np.int64)
    if (not len(dpds) or dpds[0] <= 0 or np.any(np.diff(dpds) <= 0) or
            np.any(dpds % 2) or len(dpds)*2230 != len(parts[b'data'])):
        raise ValueError('Bad XWMA packet offsets')
    return xwm, len(dpds), int(dpds[-1])//2
