"""Latin glyphs and spacing.
The first 95 cells of FontA000 (gothic) and FontB000 (mincho) are ASCII, 24 x 24 px, 16 per row, 4 bits: 0 clear, 1-7 dark outline
(rising alpha), 8-15 fill (dark to white). They are redrawn from Noto Sans / Noto Serif JP (SIL OFL 1.1) in a narrower cut.
The .ftd tables hold (left, right) trims per glyph in 24ths of the cell: advance = 24 - left - right, so any width is possible.
Cells of ASCII characters the script never needs carry typographic ones, see SPECIAL: enc() maps them.
build() -> {file name: bytes};  width(text, font) in px at 100 %"""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import txp
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.join(os.path.dirname(H), 'work/source/unpacked/START.DAT/')
SPECIAL = {'\u201c': '`', '\u201d': '|', '\u2014': '^', '\u2026': '}', '\u00e9': '{', '\u2019': "'", '\u2018': "\\"}
BACK = {v: k for k, v in SPECIAL.items()}
FACE = {'A': ('NotoSansJP-VF.ttf', 18, 500), 'B': ('NotoSerifJP-VF.ttf', 17.75, 600)}
SPACE = {'A': 5, 'B': 5}; GAP = {'A': 1, 'B': 0}; BASE = 19  # baseline row inside the cell
_c = {}
def enc(s):
    s = s.replace('\u2423', ' ')  # fixed space: the wrapper leaves it alone
    for a, b in SPECIAL.items(): s = s.replace(a, b)
    return s
def render(f):
    """{cell: (24 x 24 index rows, left, right)}"""
    out = {}; S = 4; n, size, wght = FACE[f]
    big = ImageFont.truetype(os.path.join(H, 'fonts', n), int(size * S)); big.set_variation_by_axes([wght])
    for g in range(1, 0x5f):
        c = BACK.get(chr(32 + g), chr(32 + g)); c = '...' if c == '\u2026' else c  # the font's own ellipsis is a raised, full-width one
        im = Image.new('L', (48 * S, 24 * S), 0); ImageDraw.Draw(im).text((12 * S, BASE * S), c, font=big, fill=255, anchor='ls')
        x0, _, x1, _ = im.getbbox(); x0 = x0 // S * S; w = -(-(x1 - x0) // S); pad = 1
        im = im.crop((x0 - pad * S, 0, x0 - pad * S + 24 * S, 24 * S)).resize((24, 24), Image.BOX)
        sh = im.filter(ImageFilter.MaxFilter(3)).load(); px = im.load(); w = min(w, 22)
        rows = [[(8 + min(7, int(px[x, y] / 255 * 1.25 * 7.99))) if px[x, y] > 40 else (0 if sh[x, y] < 30 else 2 + min(4, sh[x, y] // 52)) for x in range(24)] for y in range(24)]
        out[g] = (rows, pad, 24 - pad - w - GAP[f])
    return out
def build():
    if _c: return _c['files']
    files = {}
    for f in 'AB':
        G = render(f); b = bytearray(open(U + 'Font%s000.txp' % f, 'rb').read()); t = bytearray(open(U + 'Font%s.ftd' % f, 'rb').read()); o = 16 + 1024
        l = (24 - SPACE[f]) // 2; struct.pack_into('<bb', t, 2, l, 24 - SPACE[f] - l)
        for g, (rows, l, r) in G.items():
            struct.pack_into('<bb', t, 2 + 2 * g, l, r)
            for y in range(24):
                for x in range(0, 24, 2): b[o + (g // 16 * 24 + y) * 192 + (g % 16 * 24 + x) // 2] = rows[y][x] | rows[y][x + 1] << 4
        files['Font%s000.txp' % f] = bytes(b); files['Font%s.ftd' % f] = bytes(t); _c[f] = bytes(t)
    _c['files'] = files; return files
def glyph(c):
    o = ord(c)
    if 0x20 <= o < 0x7f: return o - 0x20
    a, b = c.encode('cp932'); return (a - (0x81 if a < 0xa0 else 0xc1)) * 192 + 0x5f + b - 0x40
def width(s, f='B'):
    build(); t = _c[f]; w = 0
    for c in enc(s):
        if c == '\u3000': w += 6; continue
        l, r = struct.unpack_from('<bb', t, 2 + 2 * glyph(c)); w += 24 - l - r
    return w
if __name__ == '__main__':
    F = build(); T = '\u201cHello,\u201d said Kazami. \u201cWait\u2014don\u2019t go\u2026 The quick brown fox jumps over the lazy dog, 0123456789 times!\u201d'
    bg = Image.new('RGBA', (960, 260), (40, 36, 60, 255))
    for i, f in enumerate('AB'):
        im = txp.decode(F['Font%s000.txp' % f]); bg.alpha_composite(im.crop((0, 0, 384, 144)), (i * 400, 0)); x = 4; t = _c[f]
        for c in enc(T):
            g = glyph(c); l, r = struct.unpack_from('<bb', t, 2 + 2 * g)
            if g: bg.alpha_composite(im.crop((g % 16 * 24, g // 16 * 24, g % 16 * 24 + 24, g // 16 * 24 + 24)), (max(0, x - l), 160 + 40 * i))
            x += 24 - l - r
        print(f, len(T), width(T, f), 'px', round(444 / (width(T, f) / len(T)), 1), 'chars per 444 px')
    bg.save(sys.argv[1] if len(sys.argv) > 1 else 'work/ui/font_preview.png')
