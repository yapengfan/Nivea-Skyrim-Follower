"""Assemble the effective 0.2.3 + NeckFit + NeckSupport loose files into one mod."""
import argparse
import hashlib
import json
import sys
import tempfile
from datetime import datetime
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / 'Nivea_Follower_V0_2_3'
sys.path.insert(0, str(BASE))
from qa import verify_install as qa
from qa.verify_install import sha, check, digest_tree, NIF, NFF, PLUGIN
from switch_profile import closed, atomic_change, PROFILE

DIST = ROOT / 'dist'
A = 'NiveaFollower_SE_0.2.3a_NeckFit'
B = 'NiveaFollower_SE_0.2.3b_NeckSupport'
OLD = (B, A, qa.NEW)
NEW = 'NiveaFollower_SE_0.2.4_NFF_EN_ZH_TEST'
FULL = DIST / (NEW + '_Full.zip')
ROLLBACK = DIST / 'NiveaFollower_SE_pre-0.2.4_RollbackLayers.zip'
PINS = {
    qa.NEW: qa.PINS[qa.NEW],
    A: 'c3c598275ca7d384080ad3f5c73bc9d8c7d1c8555644638cbcb0dfffa49d3e8d',
    B: '7db2fb3779ffcbcc342580338780bfebebb24256c34777b7ad6e8a5fb4d0d54e',
    NEW: '349affd26e881a7861366be281ae695dfd3a7993a1d03ac12700cbcd28bfa179',
}
SOURCES = [
    (qa.NEW, '', '_Full.zip', 'e4c909c391b10d1b3ce8ae4f6914f18d399bc36a41c2e642fc0c285923ea101e'),
    (A, 'a', '_Patch.zip', '1750061f54a807954e98470c903bc55b5d2faeaf000315de69f28799edd060c4'),
    (B, 'b', '_Patch.zip', '65169ec2e2898754a3fe0fe1dfd1ff27c3da2caf55f4a2dd70787192d433e8cc'),
]


def pack(path, entries, method):
    DIST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DIST) as tmp:
        dest = Path(tmp) / path.name
        with ZipFile(dest, 'w', method, compresslevel=6) as z:
            for key, content in sorted(entries.items()):
                item = ZipInfo(key, (2026, 12, 19, 0, 0, 0))
                item.create_system, item.external_attr = 0, 32
                z.writestr(item, content, compress_type=method, compresslevel=6)
        with ZipFile(dest) as z:
            check(z.namelist() == sorted(entries) and all(z.read(k) == v for k, v in entries.items()),
                  'ZIP readback failed')
        if path.exists():
            check(sha(dest) == sha(path), 'Existing archive differs: ' + path.name)
        else:
            dest.rename(path)


def verify(path):
    with ZipFile(path) as z:
        files = {k: hashlib.sha256(z.read(k)).hexdigest() for k in z.namelist()}
        check(len(files) == len(z.namelist()) == 66 and digest_tree(files) == PINS[NEW], 'Wrong ZIP contents')
    check(sha(ROOT / 'files.sha256') == PINS[NEW], 'Wrong release manifest')
    print('Verified', path.name, sha(path))
    return files


def build(inputs):
    raw, assets = {}, {}
    for name, suffix, kind, pin in SOURCES:
        folder = inputs or Path(str(BASE) + suffix) / 'dist'
        path = folder / (name + kind)
        check(sha(path) == pin, 'Input differs: ' + path.name)
        raw[path.name] = path.read_bytes()
        with ZipFile(path) as z:
            if suffix:
                check(z.namelist() == [NIF], 'Expected a mesh-only patch')
            part = {k: z.read(k) for k in z.namelist()}
        check(digest_tree({k: hashlib.sha256(v).hexdigest() for k,v in part.items()}) == PINS[name], name)
        assets.update(part)
    manifest = {k: hashlib.sha256(v).hexdigest() for k, v in assets.items()}
    check(digest_tree(manifest) == PINS[NEW], 'MO2 reference differs')
    pack(FULL, assets, ZIP_DEFLATED)
    pack(ROLLBACK, raw, ZIP_STORED)
    (ROOT / 'files.sha256').write_text(''.join(f'{manifest[k]}  {k}\n' for k in sorted(manifest)),
                                      encoding='ascii', newline='\n')
    (ROOT / 'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in [FULL, ROLLBACK]),
                                    encoding='ascii', newline='\n')
    verify(FULL)


def tree(folder, name):
    files = {f.relative_to(folder).as_posix(): sha(f) for f in folder.rglob('*')
             if f.is_file() and f.relative_to(folder).as_posix().lower() != 'meta.ini'}
    check(digest_tree(files) == PINS[name], 'Modified or missing layer: ' + name)
    return files


def inspect(root, merged, library):
    profile = root / 'profiles' / PROFILE
    mods = root / 'mods'
    active = [s[1:] for s in (profile / 'modlist.txt').read_text(encoding='utf-8-sig').splitlines()
              if s.startswith('+')]
    stack = [NEW] if merged else list(OLD)
    check([s for s in active if s.lower().startswith('niveafollower_se_')] == stack, 'Unexpected priority')
    for key, prefix in [('plugins.txt','*'), ('loadorder.txt','')]:
        lines = (profile / key).read_text(encoding='utf-8-sig').lower().splitlines()
        n, p = [(prefix + k).lower() for k in [NFF, PLUGIN]]
        check(lines.count(n) == lines.count(p) == 1 and lines.index(n) < lines.index(p), key)
    files, owners = {}, {}
    for name in reversed(stack):
        layer = tree(mods / name, name)
        files.update(layer)
        owners.update(dict.fromkeys(layer, name))
    check(digest_tree(files) == PINS[NEW], 'Effective tree differs')
    qa.package_check(FULL, files, mods, owners)
    layers = [root/'overwrite', *(mods / s for s in active), root/'StockGame/Data']
    # The earlier checker uses the explicit owner map in its before mode.
    selected = qa.effective(layers, files, owners, 'before')
    report = dict(phase='after' if merged else 'before', profile=PROFILE, package_sha256=sha(FULL),
                  files=len(files), tree_sha256=digest_tree(files), mesh_sha256=files[NIF],
                  sources={s: sum(x == s for x in owners.values()) for s in stack},
                  types=dict(Counter(Path(k).suffix for k in files)), nff_checked=True,
                  dialogue=qa.dialog_check(selected), mesh=qa.mesh_check(selected, library) if library else None)
    print(json.dumps(report, ensure_ascii=False))
    return report


def change(raw, rollback):
    rows = raw.decode('utf-8').splitlines(keepends=True)
    for name in OLD:
        prev = ('-' if rollback else '+') + name
        check(sum(r.strip()[1:] == name for r in rows) == 1, 'Duplicate or missing ' + name)
        i = next(i for i,r in enumerate(rows) if r.strip() == prev)
        rows[i] = ('+' if rollback else '-') + rows[i][1:]
    ids = [i for i,r in enumerate(rows) if r.strip()[1:] == NEW]
    if ids:
        check(len(ids) == 1 and rows[ids[0]][0] == ('+' if rollback else '-'), 'Wrong new layer state')
        rows[ids[0]] = ('-' if rollback else '+') + rows[ids[0]][1:]
    else:
        check(not rollback, 'Missing new layer')
        i = next(i for i,r in enumerate(rows) if r.strip() == '-' + B)
        rows.insert(i, rows[i].replace('-' + B, '+' + NEW))
    return ''.join(rows).encode('utf-8')


def switch(root, rollback, apply, library):
    closed()
    profile = root / 'profiles' / PROFILE
    listing = profile / 'modlist.txt'
    mods = root / 'mods'
    target = mods / NEW
    check(listing.resolve() == listing and mods.resolve() == mods, 'MO2 path redirection')
    raw = listing.read_bytes()
    protected = {f: sha(profile / f) for f in ('plugins.txt', 'loadorder.txt')}
    verify(FULL)
    before = inspect(root, rollback, library)
    replacement = change(raw, rollback)
    for name in OLD:
        tree(mods / name, name)
    if target.exists():
        tree(target, NEW)
    print('Target', OLD if rollback else NEW)
    if not apply:
        return
    backup = ROOT / 'deployment' / datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backup.mkdir(parents=True)
    (backup / 'modlist.before.txt').write_bytes(raw)
    (backup / 'modlist.after.txt').write_bytes(replacement)
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=mods, prefix='.nivea-stage-') as tmp:
            stage = Path(tmp) / NEW
            with ZipFile(FULL) as z:
                z.extractall(stage)
            tree(stage, NEW)
            closed()
            stage.rename(target)
    atomic_change(listing, raw, replacement)
    try:
        after = inspect(root, not rollback, library)
        check(listing.read_bytes() == replacement, 'List changed during deployment')
        check(all(sha(profile / f) == h for f,h in protected.items()), 'Plugin settings changed')
        for name in OLD:
            tree(mods / name, name)
        (backup/'receipt.json').write_text(json.dumps(dict(before=before, after=after,
                                            protected=protected), indent=2), encoding='utf-8')
    except BaseException:
        if listing.read_bytes() == replacement:
            atomic_change(listing, replacement, raw)
        raise
    print('Verified. Backup:', backup)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--build', action='store_true')
    mode.add_argument('--verify', type=Path)
    mode.add_argument('--mo2', type=Path)
    ap.add_argument('--inputs', type=Path)
    ap.add_argument('--nif-lib', type=Path)
    ap.add_argument('--rollback', action='store_true')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    if args.build:
        build(args.inputs)
    elif args.verify:
        verify(args.verify)
    else:
        switch(args.mo2.resolve(), args.rollback, args.apply, args.nif_lib)
