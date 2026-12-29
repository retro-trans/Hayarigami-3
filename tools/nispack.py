"""NISPACK archive reader. Prints the header of an archive or unpacks all archives in the ISO.
usage: python tools/nispack.py unpack <iso> <iso_files.tsv> <outdir>"""
import sys, os, struct
from concurrent.futures import ThreadPoolExecutor

def entries(b):
    assert b[:8] == b'NISPACK\0', b[:8]
    n = struct.unpack_from('<I', b, 12)[0]
    out = []
    for i in range(n):
        o = 16 + i * 44
        name = b[o:o+32].split(b'\0')[0].decode('cp932')
        off, size, ts = struct.unpack_from('<III', b, o + 32)
        out.append((name, off, size, ts))
    return out

if __name__ == '__main__':
    _, _, isop, tsv, outd = sys.argv
    files = [l.rstrip('\n').split('\t') for l in open(tsv, encoding='utf-8')]
    def one(r):
        lba, size, path = int(r[0]), int(r[1]), r[2]
        with open(isop, 'rb') as f:
            f.seek(lba * 2048); b = f.read(size)
        base = os.path.basename(path)
        if b[:8] != b'NISPACK\0':
            if size < 9000000:
                os.makedirs(outd + '/raw', exist_ok=True)
                open(outd + '/raw/' + path.strip('/').replace('/', '__'), 'wb').write(b)  # full path: UPDATE/ has its own EBOOT.BIN
            return base, None
        es = entries(b); d = outd + '/' + base; os.makedirs(d, exist_ok=True)
        for n, o, s, t in es:
            assert o + s <= size, (base, n, o, s, size)
            open(d + '/' + n.replace('/', '_'), 'wb').write(b[o:o+s])
        return base, es
    from collections import Counter
    with ThreadPoolExecutor(4) as ex:
        for base, es in ex.map(one, files):
            if es is None: continue
            c = Counter(os.path.splitext(e[0])[1].lower() for e in es)
            print(base, len(es), dict(c), [e[0] for e in es[:6]])
