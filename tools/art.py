"""English lettering inside the illustrations. Codex (image model) draws the lettering, everything else of a picture stays the original.
python tools/art.py draw A+B C D+E ...  one Codex call each: enlarges the pictures onto a canvas (work/art/in), adds the texts of work/art/texts.json,
                                        saves work/art/codex/A_B.png (a repeated call saves A_B_v2.png ...)
python tools/art.py out [all]           cuts the newest canvases apart, lines them up with the originals, takes over only the pixels that changed -> work/art/en/*.png
build() -> {archive: {member: bytes}} from work/art/en, for build.py"""
import sys, os, json, glob, re; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import txp, numpy as np; from PIL import Image, ImageFilter
R = os.path.dirname(H); W = R + '/work/art/'; U = R + '/work/source/unpacked/'
# sign canvases: cells of 768 x 512; name -> box in the 480 x 272 background, and the versions (night ...) that get the same lettering
SIGNS = {'signs1': [('bg0100', (76, 84, 244, 196), ['bg0101']), ('bg2110', (225, 85, 405, 205), ['bg2111']), ('bg4000', (160, 30, 262, 98), ['bg4001', 'bg4002']), ('bg6020', (35, 85, 155, 165), [])],
         'signs2': [('bg4040', (150, 0, 438, 192), []), ('bg4050', (0, 0, 288, 192), ['bg4051']), ('bg7000', (180, 90, 378, 222), []), ('bg2010', (20, 25, 110, 85), ['bg2011'])]}
# signs: nothing outside these rectangles is taken over
AREA = {'bg0100': [(146, 90, 176, 190)], 'bg2110': [(262, 100, 381, 146)], 'bg4000': [(176, 40, 236, 62)], 'bg6020': [(40, 90, 150, 140)], 'bg4050': [(38, 2, 68, 106), (132, 68, 282, 130)]}
KEEP = {'ci4080': [(120, 28, 174, 92)], 'ci4320': [(0, 0, 124, 128), (372, 0, 480, 128)]}  # areas that stay the original whatever Codex did
def orig(n): return txp.decode(open(U + 'DATA.DAT/%s.txp' % n, 'rb').read()).convert('RGB')
def layout(names):
    """[(name, box in the picture, box on the canvas)], canvas size"""
    if names[0] in SIGNS: return [(n, b, (k % 2 * 768, k // 2 * 512, k % 2 * 768 + 768, k // 2 * 512 + 512)) for k, (n, b, _) in enumerate(SIGNS[names[0]])], (1536, 1024)
    if len(names) == 1: return [(names[0], (0, 0, 480, 272), (0, 0, 1536, 870))], (1536, 870)
    return [(n, (0, 0, 480, 128), (0, y, 1536, y + 410)) for n, y in zip(names, (68, 546))], (1536, 1024)
def canvas(names):
    L, z = layout(names); C = Image.new('RGB', z)
    for n, b, c in L: C.paste(orig(n).crop(b).resize((c[2] - c[0], c[3] - c[1]), Image.LANCZOS), c[:2])
    return C
def prompt(names):
    T = json.load(open(W + 'texts.json', encoding='utf-8')); s = open(W + 'prompt_common.txt', encoding='utf-8').read(); a = 'It is a canvas with two separate still images from a video game, one above the other, on black.'; assert a in s
    if names[0] in SIGNS: return s.replace(a, 'It is a canvas with four separate details of video game backgrounds, in two rows of two.') + '\n' + '\n\n'.join('%s image: %s' % (p, T[n]) for p, (n, _, _) in zip(('UPPER LEFT', 'UPPER RIGHT', 'LOWER LEFT', 'LOWER RIGHT'), SIGNS[names[0]])) + '\n'
    if len(names) == 1: return s.replace(a, 'It is a still image from a video game.') + '\nThe picture shows ' + T[names[0]] + '\n'
    return s + '\nUPPER image: ' + T[names[0]] + '\n\nLOWER image: ' + T[names[1]] + '\n'
def draw(groups):
    import subprocess
    for g in groups:
        n = g.split('+'); f = '_'.join(n); canvas(n).save(W + 'in/%s.png' % f); o = W + 'codex/%s.png' % f; k = 2
        while os.path.exists(o): o = W + 'codex/%s_v%d.png' % (f, k); k += 1
        r = subprocess.run([sys.executable, '-I', os.path.expanduser('~/.claude/skills/codex-image/scripts/codex_image.py'), '-i', os.path.abspath(W + 'in/%s.png' % f), '-o', os.path.abspath(o)], input=prompt(n).encode(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT); print(f, r.stdout.decode(errors='replace').strip()[-300:], flush=True)
def mask(a, b):
    """pixels that really changed (lettering), with a margin; faint differences of the grain do not count. In dark corners smaller differences count"""
    d = np.abs(a - b).max(2); th = np.clip(3 + .17 * box(np.maximum(a, b).mean(2)[..., None], 5)[..., 0], 6, 26); k = Image.fromarray((d > th).astype(np.uint8) * 255); near = np.asarray(k.filter(ImageFilter.BoxBlur(2))).astype(int)
    k = Image.fromarray(((near > 30) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)); return np.asarray(k.filter(ImageFilter.GaussianBlur(.8))).astype(float)[..., None] / 255
def box(v, r):
    """box blur of a float array (h, w, c), three passes"""
    for _ in range(3):
        for ax in (0, 1):
            q = np.cumsum(np.pad(v, [(r + 1, r) if k == ax else (0, 0) for k in range(3)], 'constant'), ax); n = v.shape[ax]; v = (np.take(q, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(q, range(n), ax)) / (2 * r + 1)
    return v
def tone(i, a, m):
    """takes back shifts of brightness and colour, measured on the unchanged pixels around"""
    w = 1 - np.minimum(m * 4, 1); return i + box((a - i) * w, 7) / np.maximum(box(w, 7), .02)
def out():
    os.makedirs(W + 'en', exist_ok=True); new = {}
    for p in sorted(glob.glob(W + 'codex/*.png'), key=os.path.getmtime):  # the newest canvas of a picture wins
        f = re.sub(r'_v\d+$', '', os.path.basename(p)[:-4]); names = [f] if f in SIGNS else f.split('_'); L, z = layout(names); C = Image.open(p).convert('RGB')
        for n, b, c in L: new[n] = (C, z, b, c, os.path.basename(p))
    var = {n: v for s in SIGNS.values() for n, _, v in s}
    for n, (C, z, b, c, src) in sorted(new.items()):
        e = W + 'en/%s.png' % n
        if 'all' not in sys.argv and os.path.exists(e) and os.path.getmtime(e) > os.path.getmtime(W + 'codex/' + src): continue  # up to date
        o = orig(n); w, h = b[2] - b[0], b[3] - b[1]; a = np.asarray(o.crop(b)).astype(float); fx, fy = C.width / z[0], C.height / z[1]; best = None
        for dx in range(-6, 7, 2):
            for dy in range(-6, 7, 2):
                i = C.resize((w, h), Image.LANCZOS, box=(max(0, (c[0] + dx) * fx), max(0, (c[1] + dy) * fy), min(C.width, (c[2] + dx) * fx), min(C.height, (c[3] + dy) * fy))); e = np.minimum(np.abs(np.asarray(i).astype(float) - a), 30).mean()
                if best is None or e < best[0]: best = (e, dx, dy, i)
        i = np.asarray(best[3].filter(ImageFilter.UnsharpMask(.8, 25, 2))).astype(float); f = np.asarray(best[3]).astype(float); m = mask(a, f)
        for _ in range(2): m = mask(a, tone(f, a, m))
        i = tone(i, a, m)
        for x0, y0, x1, y1 in KEEP.get(n, []): m[y0 - b[1]:y1 - b[1], x0 - b[0]:x1 - b[0]] = 0
        if n in AREA:
            k = np.zeros_like(m)
            for r in AREA[n]: k[max(0, r[1] - b[1]):r[3] - b[1], max(0, r[0] - b[0]):r[2] - b[0]] = 1
            m = m * k
        for v in [n] + var.get(n, []):
            q = orig(v); g = np.asarray(q.crop(b)).astype(float); t = i
            if v != n:  # night version: same lettering, colours carried over from what the two originals look like at the sign
                s = m[..., 0] > .05; t = np.stack([np.polyval(np.polyfit(a[s][:, k], g[s][:, k], 1), i[..., k]) for k in range(3)], 2)
            q.paste(Image.fromarray((g * (1 - m) + t * m).clip(0, 255).astype(np.uint8)), b[:2]); q.save(W + 'en/%s.png' % v)
        print('%-8s %-24s shift %d,%d  error %.1f  changed %d %%' % (n, src, best[1], best[2], best[0], 100 * (m > .5).mean()))
def stripes(im):
    """the screen without its print: slow light + the pattern of the horizontal stripes + the grain of the free pixels"""
    g = np.asarray(im.convert('RGB')).astype(float); f = np.ones(g.shape[:2] + (1,)); low = g
    for _ in range(4):
        low = box(g * f, 14) / np.maximum(box(f, 14), .02); r = g - low; row = np.stack([[np.median(r[y][f[y, :, 0] > 0], 0) if (f[y] > 0).mean() > .4 else np.zeros(3)] for y in range(len(g))]).reshape(len(g), 1, 3)
        d = (low + row - g).mean(2); k = Image.fromarray(((d > 13) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)); f = (np.asarray(k) == 0).astype(float)[..., None]
    O = np.where(f > 0, g, low + row); full = (f > 0).mean(axis=(1, 2)) > .4; w = O.mean(axis=(1, 2)); e = len(O)  # last rows full of print: go on with the stripes from above
    while e > 60 and not full[max(0, e - 6):e].all(): e -= 1
    e -= 4; P_ = min(range(16, 31), key=lambda q: np.abs(np.diff(w[e - 40:e]) - np.diff(w[e - 40 - q:e - q])).mean())
    if e < len(O) - 4:
        for y in range(e, len(O)): O[y] = O[y - P_]
        f[e:] = 0
    low, row = O, 0
    n = np.random.RandomState(1).normal(0, 2.5, g.shape[:2])[..., None]; return Image.fromarray(np.where(f > 0, g, low + row + n).clip(0, 255).astype(np.uint8)).convert('RGBA')
def board():
    """the two message board pictures: plain print on a striped screen, set with the fonts of the project (Codex' content filter refuses these texts)"""
    import gfx; C = (52, 52, 52); A = 3.3
    for n, rows in (('ci0160', [(26, 33, '[LIVE] Ugly Bitch Hunting Game [Part 1]'), (28, 57, 'I’m off to kill an ugly piece of trash who lives in XX Ward, Tokyo.'), (29, 72, 'I’m a poor victim, this woman toyed with me and dumped me.'),
                                (30, 95, 'She said she had some trauma so I was nice to her, and it'), (31, 110, 'turned out she was dating three guys at once.')]),
                    ('ci0161', [(71, 31, 'Is this for real?'), (74, 88, 'And now, the surprise: how she died!'), (75, 103, 'So this is how the bitch ended up lolololololololol')])):
        im = orig(n).convert('RGBA'); clean = im.copy(); clean = stripes(clean); M = Image.new('L', im.size, 255); from PIL import ImageDraw; D = ImageDraw.Draw(M)
        for x0, x1, y in ([(20, 222, 19)] if n == 'ci0160' else [(66, 300, 1), (68, 284, 61)]): t = np.tan(np.radians(A)); D.polygon([(x0, y - 9), (x1, y - 9 - (x1 - x0) * t), (x1, y + 6 - (x1 - x0) * t), (x0, y + 6)], fill=0)  # lines in Latin letters stay
        im.paste(clean, (0, 0), M)
        big = Image.new('RGBA', (im.width, im.height + 60)); big.paste(im, (0, 0)); size = im.size; im = big  # room below, so that the last line is cut by the edge only
        for x, y, s in rows: gfx.text(im, (x, y), s, 13, C, 500, 'lm', ew=0, maxw=440, sans=True, angle=A)
        im.crop((0, 0) + size).convert('RGB').save(W + 'en/%s.png' % n)
def encode(im, old):
    """palette pictures keep the original palette, so untouched pixels stay the same bytes"""
    import gfx; w, h, nc = txp.head(old)[:3]
    if nc != 256: return gfx.enc_dxt(im, old, nc == 2)
    ref = np.asarray(txp.decode(old)).astype(int)[..., :3]; new = np.asarray(im.convert('RGB')).astype(int); pal = np.frombuffer(old, np.uint8, 1024, 16).reshape(256, 4).astype(int)[:, :3]
    px = old[16 + 1024:]; H8 = (h + 7) // 8 * 8; swz = txp.head(old)[6]; flat = bytearray(txp.unswizzle(px.ljust(w * H8, b'\0'), w, H8) if swz else px); ch = np.argwhere(np.abs(ref - new).max(2) > 0); v = new[ch[:, 0], ch[:, 1]]
    idx = np.concatenate([((v[k:k + 2000, None] - pal[None]) ** 2).sum(2).argmin(1) for k in range(0, len(v), 2000)]) if len(v) else []
    for (y, x), q in zip(ch, idx): flat[y * w + x] = int(q)
    r = txp.unswizzle(bytes(flat), w, H8, inv=True)[:len(px)] if swz else bytes(flat); r = old[:16 + 1024] + r.ljust(len(px), b'\0'); assert len(r) == len(old); return r
def build():
    import hashlib, pickle; F = sorted(glob.glob(W + 'en/*.png')); O = {}; c = R + '/work/output/.art'; old = {}  # cache: picture -> its members, by content
    if os.path.exists(c): old = pickle.load(open(c, 'rb'))
    K = {p: hashlib.sha1(open(p, 'rb').read() + open(H + '/gfx.py', 'rb').read() + open(__file__, 'rb').read()).hexdigest() for p in F}; new = {}
    for p in F: new[K[p]] = old[K[p]] if K[p] in old else members(p)
    if set(new) != set(old): pickle.dump(new, open(c, 'wb'))
    for v in new.values():
        for a, n, b in v: O.setdefault(a, {})[n] = b
    return O
def members(p):
        O = []; n = os.path.basename(p)[:-4] + '.txp'; done = {}
        for q in glob.glob(U + '*/' + n):
            old = open(q, 'rb').read(); done.setdefault(old, None)
            if done[old] is None: done[old] = encode(Image.open(p), old)
            O.append((os.path.basename(os.path.dirname(q)), n, done[old]))
        return O
if __name__ == '__main__': {'draw': lambda: draw(sys.argv[2:]), 'out': out, 'board': board}[sys.argv[1]]()
