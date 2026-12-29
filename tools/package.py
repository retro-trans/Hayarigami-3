"""Patch file for a build.  python tools/package.py 0.1.0     (builds first; about 1-3 minutes)
Writes work/output/Hayarigami 3 (English) v0.1.0.iso, .xdelta and .json, applies the patch to the original and compares checksums.
Keeps the full image of this version only, and the ten newest xdelta files. Publishes nothing."""
import hashlib, json, os, sys, time
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / 'tools')); sys.path.insert(0, os.environ.get('RETRO_TRANS_TOOLS', str(R.parent / 'retro-trans-tools')))
from retro_trans.core import ensure_engine, cache_directory, encode, decode
SOURCE = '3af9ab0442d7c4c2b0956eb2b920f66cafedb79d'
def sha(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()
if __name__ == '__main__':
    import build
    v = sys.argv[1]; src = next(R.glob('*(Japan)*.iso')); O = R / 'work/output'; name = 'Hayarigami 3 (English) v' + v; iso = O / (name + '.iso'); out = O / (name + '.xdelta'); t = time.time(); os.environ.pop('HG_SCENE', None)
    s = sha(src); assert s == SOURCE, 'wrong source image'
    build.main(str(iso)); d = sha(iso); size = iso.stat().st_size; assert size <= 1_800_000_000, 'larger than a UMD'
    out.unlink(missing_ok=True) if sys.version_info >= (3, 8) else None; e = ensure_engine(None, cache_directory()); tmp = R / 'work/emulator/verify.iso'
    try: encode(e, src, iso, out); tmp.unlink(missing_ok=True); decode(e, src, out, tmp, size); ok = sha(tmp) == d; tmp.unlink()
    finally: e.unlink(missing_ok=True); e.parent.rmdir()
    assert ok, 'patched copy differs'
    json.dump(dict(version=v, source_sha1=s, output_sha1=d, output_size=size, patch=out.name, patch_size=out.stat().st_size, patch_sha1=sha(out)), open(out.with_suffix('.json'), 'w'), indent=1)
    for p in O.glob('Hayarigami 3 (English) v*.iso'):
        if p != iso:
            try: p.unlink()
            except PermissionError: print('still open in an emulator, delete it later:', p.name)
    for p in sorted(O.glob('Hayarigami 3 (English) v*.xdelta'), key=lambda p: p.stat().st_mtime)[:-10]: p.unlink(); p.with_suffix('.json').unlink(missing_ok=True)
    print('verified', out.name, out.stat().st_size, 'bytes,', round(time.time() - t), 's')
