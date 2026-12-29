"""Write a patched ISO: archives are rebuilt from replaced members; a file that outgrows its sectors moves to the end of the image.
patch(src, dst, {disc path: bytes}); pack(original archive bytes, {member: bytes}) -> archive bytes"""
import struct, shutil, os
from nispack import entries
def pack(b, repl):
    es = entries(b); out = bytearray(b[:min(e[1] for e in es)]); order = sorted(range(len(es)), key=lambda i: es[i][1]); left = dict(repl)
    for i in order:
        n, o, s, t = es[i]; d = left.pop(n, None); d = b[o:o + s] if d is None else d
        out += bytes(-len(out) % 16 if o % 2048 else -len(out) % 2048)
        struct.pack_into('<II', out, 16 + i * 44 + 32, len(out), len(d)); out += d
    assert not left, left.keys()
    return bytes(out)
def records(f):
    """{path: (dir record position, lba, size)}"""
    f.seek(16 * 2048 + 156); r = f.read(34); R = {}
    def walk(lba, size, path):
        f.seek(lba * 2048); d = f.read(size); p = 0
        while p < size:
            if not d[p]: p = (p // 2048 + 1) * 2048; continue
            r = d[p:p + d[p]]; name = r[33:33 + r[32]]; e, s = struct.unpack_from('<I', r, 2)[0], struct.unpack_from('<I', r, 10)[0]
            if name not in (b'\0', b'\1'):
                q = path + '/' + name.decode('ascii').split(';')[0]
                if r[25] & 2: walk(e, s, q)
                else: R[q] = (lba * 2048 + p, e, s)
            p += d[p]
    walk(struct.unpack_from('<I', r, 2)[0], struct.unpack_from('<I', r, 10)[0], ''); return R
def read(f, rec): f.seek(rec[1] * 2048); return f.read(rec[2])
def patch(src, dst, files, reuse=False):
    """reuse: dst is an earlier test build with the same files replaced: only directory, tail and files are written again (fast).
    Never for a release: sectors a moved file once used may hold older data."""
    size0 = os.path.getsize(src); tmp = dst if reuse and os.path.exists(dst) and os.path.getsize(dst) >= size0 else dst + '.tmp'
    if tmp != dst: shutil.copyfile(src, tmp)
    with open(src, 'rb') as s, open(tmp, 'r+b') as f:
        R = records(s); end = size0; assert end % 2048 == 0
        if tmp == dst:
            f.truncate(end)
            for q in {r[0] // 2048 for r in R.values()}: s.seek(q * 2048); f.seek(q * 2048); f.write(s.read(2048))
        for p, d in files.items():
            pos, lba, size = R[p]
            if len(d) > (size + 2047) // 2048 * 2048: lba = end // 2048; end += (len(d) + 2047) // 2048 * 2048
            f.seek(lba * 2048); f.write(d + bytes(-len(d) % 2048))
            f.seek(pos + 2); f.write(struct.pack('<I', lba) + struct.pack('>I', lba) + struct.pack('<I', len(d)) + struct.pack('>I', len(d)))
        f.seek(16 * 2048 + 80); f.write(struct.pack('<I', end // 2048) + struct.pack('>I', end // 2048))
    if tmp != dst: os.replace(tmp, dst)
