"""TXP texture <-> PNG. Header (16 bytes): u16 width, u16 height, u16 colours (0 = DXT1, 2 = DXT5, both in PSP order: indices first, no swizzle; 16 / 256 = palette), ... palette RGBA, then indices.
usage: python tools/txp.py png <in.txp> <out.png> | info <in.txp>..."""
import sys, struct
from PIL import Image
def head(b): return struct.unpack_from('<8H', b)
def unswizzle(px, bw, h, inv=False):
    """PSP swizzle: blocks of 16 bytes x 8 rows"""
    out = bytearray(len(px)); i = 0
    for by in range(0, h, 8):
        for bx in range(0, bw, 16):
            for y in range(8):
                o = (by + y) * bw + bx
                if o + 16 > len(px) or i + 16 > len(px): i += 16; continue
                if inv: out[i:i+16] = px[o:o+16]
                else: out[o:o+16] = px[i:i+16]
                i += 16
    return bytes(out)
def dxt(b, w, h, five):
    import numpy as np
    n = (w + 3) // 4 * ((h + 3) // 4); sz = 16 if five else 8; a = np.frombuffer(b, np.uint8, n * sz, 16).reshape(n, sz)
    idx = a[:, :4].astype(np.uint32); idx = idx[:, 0] | idx[:, 1] << 8 | idx[:, 2] << 16 | idx[:, 3] << 24; c = a[:, 4:8].copy().view('<u2').astype(int)
    f = lambda v: np.stack([(v >> 11 & 31) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31], 1)
    c0, c1 = f(c[:, 0]), f(c[:, 1]); four = ((c[:, 0] > c[:, 1]) | five)[:, None]
    P = np.stack([c0, c1, np.where(four, (2 * c0 + c1) // 3, (c0 + c1) // 2), np.where(four, (c0 + 2 * c1) // 3, 0)], 1); k = np.arange(16, dtype=np.uint32)
    sel = (idx[:, None] >> (2 * k)) & 3; rgb = P[np.arange(n)[:, None], sel]; al = np.full((n, 16), 255)
    if five:
        q = a[:, 8:16].astype(np.uint64); bits = sum(q[:, i] << np.uint64(8 * i) for i in range(6)); a0, a1 = q[:, 6].astype(int), q[:, 7].astype(int)
        T = [a0, a1] + [np.where(a0 > a1, ((7 - i) * a0 + i * a1) // 7, ((5 - i) * a0 + i * a1) // 5 if i < 5 else (0 if i == 5 else 255)) for i in range(1, 7)]
        T = np.stack(T, 1); al = T[np.arange(n)[:, None], ((bits[:, None] >> (np.uint64(3) * k.astype(np.uint64))) & np.uint64(7)).astype(int)]
    px = np.concatenate([rgb, al[..., None]], 2).reshape((h + 3) // 4, (w + 3) // 4, 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape((h + 3) // 4 * 4, (w + 3) // 4 * 4, 4)
    return Image.fromarray(px[:h, :w].astype(np.uint8), 'RGBA')
def decode(b, swz=None):
    w, h, nc, _, pw, ph, flag, _ = head(b)
    if nc == 16:
        pal = [struct.unpack_from('<4B', b, 16 + 4 * i) for i in range(16)]; o = 16 + 4 * pw * ph  # ph palettes of pw colours
        bw = w // 2; H = (h + 7) // 8 * 8; px = b[o:o + bw * H]
        if flag if swz is None else swz: px = unswizzle(px.ljust(bw * H, b'\0'), bw, H)
        im = Image.new('RGBA', (w, h)); im.putdata([pal[(px[y * bw + x // 2] >> (4 * (x & 1))) & 15] for y in range(h) for x in range(w)]); return im
    if nc == 256:
        pal = [struct.unpack_from('<4B', b, 16 + 4 * i) for i in range(256)]; o = 16 + 1024; H = (h + 7) // 8 * 8; px = b[o:o + w * H]
        if flag if swz is None else swz: px = unswizzle(px.ljust(w * H, b'\0'), w, H)
        im = Image.new('RGBA', (w, h)); im.putdata([pal[px[i]] for i in range(w * h)]); return im
    if nc in (0, 2): return dxt(b, w, h, nc == 2)
    raise ValueError('format %s' % (head(b),))
if __name__ == '__main__':
    if sys.argv[1] == 'png': decode(open(sys.argv[2], 'rb').read()).save(sys.argv[3])
    else:
        for f in sys.argv[2:]: b = open(f, 'rb').read(); print(f, head(b), len(b))
