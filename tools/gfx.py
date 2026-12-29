"""English versions of the pictures that contain lettering.  python tools/gfx.py  -> work/ui/gfx_preview.png + work/ui/ui_elements.json
build() -> {archive: {member: bytes}}.  Sizes and formats never change. DXT pictures: only 4 x 4 blocks that differ are encoded again."""
import sys, os, json, random; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import txp, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
R = os.path.dirname(H); U = R + '/work/source/unpacked/'; ELEMENTS = []; _f = {}
def face(size, w=700, sans=False):
    k = (size, w, sans)
    if k not in _f: f = ImageFont.truetype(H + '/fonts/' + ('NotoSansJP-VF.ttf' if sans else 'NotoSerifJP-VF.ttf'), size); f.set_variation_by_axes([w]); _f[k] = f
    return _f[k]
def enc_dxt(im, old, five):
    w, h = im.size; new = np.asarray(im.convert('RGBA')).astype(int); ref = np.asarray(txp.decode(old)).astype(int); out = bytearray(old); sz = 16 if five else 8; bw = (w + 3) // 4
    ch = (np.abs(new - ref).max(2) > 0)
    for by in range((h + 3) // 4):
        for bx in range(bw):
            s = np.s_[by * 4:by * 4 + 4, bx * 4:bx * 4 + 4]
            if not ch[s].any(): continue
            p = new[s]; q = np.zeros((4, 4, 4), int); q[:p.shape[0], :p.shape[1]] = p; q = q.reshape(16, 4); c = q[:, :3]; use = c[q[:, 3] > 8] if (q[:, 3] > 8).any() else c
            lum = use @ np.array([3, 6, 1]); a, b = use[lum.argmax()], use[lum.argmin()]; to = lambda v: int(round(v[0] * 31 / 255)) << 11 | int(round(v[1] * 63 / 255)) << 5 | int(round(v[2] * 31 / 255))
            c0, c1 = to(a), to(b)
            if c0 < c1: c0, c1 = c1, c0
            f = lambda v: np.array([(v >> 11 & 31) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31]); A, B = f(c0), f(c1)
            P = np.stack([A, B, (2 * A + B) // 3, (A + 2 * B) // 3]) if c0 != c1 else np.stack([A] * 4); i = ((c[:, None] - P[None]) ** 2).sum(2).argmin(1) if c0 != c1 else np.zeros(16, int)
            o = 16 + (by * bw + bx) * sz; out[o:o + 8] = int(sum(int(v) << 2 * k for k, v in enumerate(i))).to_bytes(4, 'little') + c0.to_bytes(2, 'little') + c1.to_bytes(2, 'little')
            if five:
                al = q[:, 3]; hi, lo = int(al.max()), int(al.min()); T = [hi, lo] + [((7 - k) * hi + k * lo) // 7 for k in range(1, 7)] if hi > lo else [hi] * 8
                j = np.abs(al[:, None] - np.array(T)[None]).argmin(1); out[o + 8:o + 14] = int(sum(int(v) << 3 * k for k, v in enumerate(j))).to_bytes(6, 'little'); out[o + 14] = hi; out[o + 15] = lo
    return bytes(out)
def enc_pal(im, old):
    w, h, nc, _, pw, ph, swz, _ = txp.head(old); assert nc == 256
    q = im.convert('RGBA').quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE); pal = np.array(q.getpalette('RGBA'), np.uint8).tobytes().ljust(1024, b'\0'); px = q.tobytes()
    n = len(old) - 16 - 1024; px = px.ljust(n, b'\0')
    if swz: px = txp.unswizzle(px, w, (h + 7) // 8 * 8, inv=True)[:n]
    return old[:16] + pal + px.ljust(n, b'\0')
def encode(im, old): nc = txp.head(old)[2]; return enc_dxt(im, old, nc == 2) if nc in (0, 2) else enc_pal(im, old)
def fill(im, r, grow=2, th=22):
    """remove lettering inside r: pixels that differ from a wide median are replaced by diffusion from their surroundings"""
    x0, y0, x1, y1 = r; m = 10; b = (max(0, x0 - m), max(0, y0 - m), min(im.width, x1 + m), min(im.height, y1 + m)); c = im.crop(b).convert('RGB'); g = np.asarray(c).astype(float)
    med = np.asarray(c.filter(ImageFilter.MedianFilter(19))).astype(float); k = np.abs(g - med).max(2) > th; q = np.zeros_like(k); q[y0 - b[1]:y1 - b[1], x0 - b[0]:x1 - b[0]] = True; k &= q
    k = np.asarray(Image.fromarray((k * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * grow + 1))) > 0; k &= q; v = np.where(k[..., None], med, g)
    for _ in range(60):
        p = np.pad(v, ((1, 1), (1, 1), (0, 0)), 'edge'); s = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4; v = np.where(k[..., None], s, v)
    rng = np.random.RandomState(1); v = np.where(k[..., None], v + rng.normal(0, 3, v.shape[:2])[..., None], v).clip(0, 255)
    im.paste(Image.fromarray(v.astype(np.uint8)), b[:2])
def text(im, xy, s, size, color=(235, 235, 235), w=700, anchor='lm', edge=(0, 0, 0), ew=1, maxw=None, sans=False, glow=None, name=None, angle=0, spacing=2):
    while maxw and max(face(size, w, sans).getlength(l) for l in s.split('\n')) > maxw and size > 8: size -= 1
    L = Image.new('RGBA', im.size, color[:3] + (0,)); D = ImageDraw.Draw(L); f = face(size, w, sans); kw = dict(font=f, anchor=anchor) if '\n' not in s else dict(font=f, anchor=anchor, spacing=spacing, align='center')
    if glow: G = Image.new('L', im.size, 0); ImageDraw.Draw(G).text(xy, s, fill=255, stroke_width=2, **kw); G = G.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: min(255, int(v * 1.6))); g = Image.new('RGBA', im.size, glow + (0,)); g.putalpha(G); im.alpha_composite(g)
    if ew: D.text(xy, s, fill=color, stroke_width=ew, stroke_fill=edge, **kw)
    D.text(xy, s, fill=color, **kw)
    if angle: L = L.rotate(angle, Image.BICUBIC, center=xy)
    im.alpha_composite(L); b = L.getbbox()
    if name and b: ELEMENTS.append(dict(file=name, text=s, x=b[0], y=b[1], w=b[2] - b[0], h=b[3] - b[1]))
def clear(im, r): im.paste((0, 0, 0, 0), r)
LOGIC = dict(zip('9110 9120 9130 9140 9150 9160 9170 9180 9190 9200 9210 9220 9230 9240 9250 9260 9270 9280 9290 9300 9310 9320 9330 9340 9350 9360 9370 9380 9390 9400 9410 9420 9430 9440 9450 9460 9470 9480 9490'.split(),
 ['What Happened?', 'What Is on the Video?', 'Link to Similar Cases', 'Trick or Grudge?', 'The Ghostly Woman', 'Suspicions about Aya', 'Sorting Out the Case', 'What Kurosaki Points To', 'Two Kinds of Drug', 'The Situation So Far', 'Kurosaki Shiori', 'Who Killed Seo?', 'What Is the Red Vest?', 'The Miscarriage', 'The Truth of the Photo', 'The Fetus and a Contradiction', 'The Letter to Ayako', 'Secrets of the Past', 'What Seo Wanted', 'A Clear Contradiction', 'Todoroki’s Words', 'What Lurks in the Sewer', 'What Feels Wrong', 'The Charred Body', 'The Truth of the Case', 'Omi’s Death', 'Who Killed Natsume?', 'The Way Forward', 'Where Are the Children?', 'The Necklace', 'Playing Family', 'Two Bodies', 'Haguro Kaoru', 'Who Is Hanako?', 'The Culprit’s Profile', 'The Photo', 'Kirisaki Emi', 'The List of Taboo Names', 'The Truth of the List']))
MENU = {'bg5569a': ['New\nGame', 'Continue', 'Sharing', 'Extras', 'Options'], 'bg5569b': ['Prologue', 'Scenario\nSelect', 'Demo', 'Trailer', 'Mini\nGame']}
PLATE = {'02': ('Case 0', 'The Vanishing Customers'), '03': ('Case 1', 'A High-Paying Job'), '04': ('Case 2', 'The Red Vest'), '05': ('Case 3', 'The Pet in the Sewer'), '06': ('Final Case', 'Coin Locker Baby'), '08': ('Ranko', 'The Necklace of Death'), '09': ('D.K.', 'The Undying Convict')}
W = (235, 235, 235); GREY = (150, 150, 150)
BAR = [((28, 246, 72, 268), 'Select', 30), ((106, 246, 172, 268), 'Reset', 109), ((240, 246, 338, 268), 'Apply', 243), ((386, 246, 474, 268), 'Cancel', 389)]
SCREEN = {  # file: [(rectangle to clear, text, (x, y), size, anchor)]
 'SelectBG': [((306, 9, 390, 30), 'Total read', (384, 19), 13, 'rm'), ((70, 60, 412, 90), 'Choose a scenario to play', (240, 74), 19, 'mm'), ((42, 174, 138, 198), 'Best rank', (46, 185), 17, 'lm'), ((284, 174, 360, 198), 'Read', (354, 185), 17, 'rm'), ((44, 221, 88, 242), 'OK', (47, 231), 14, 'lm'), ((44, 245, 88, 266), 'Details', (47, 255), 14, 'lm'), ((343, 245, 472, 267), 'Main menu', (347, 255), 15, 'lm')],
 'option_01': [((150, 2, 326, 24), 'Options', (240, 12), 18, 'mm'), ((38, 45, 134, 70), 'Sound', (42, 57), 17, 'lm'), ((95, 76, 246, 94), 'Music volume', (98, 85), 15, 'lm'), ((95, 98, 246, 116), 'Effects volume', (98, 107), 15, 'lm'), ((38, 134, 258, 160), 'Skip unread text', (42, 147), 17, 'lm'), ((322, 136, 348, 160), 'On', (334, 147), 16, 'mm'), ((382, 136, 410, 160), 'Off', (395, 147), 16, 'mm'), ((38, 170, 280, 195), 'Auto play delay', (42, 182), 17, 'lm'), ((356, 171, 384, 195), 'sec', (370, 182), 15, 'mm'), ((38, 203, 188, 229), 'Key config', (42, 215), 17, 'lm')] + [(r, t, (x, 257), 15, 'lm') for r, t, x in BAR],
 'option_02': [((145, 2, 332, 24), 'Key Config', (240, 12), 18, 'mm'), ((189, 31, 266, 46), 'One-handed', (192, 39), 13, 'lm')] + [(r, t, (x, 257), 15, 'lm') for r, t, x in BAR[:2] + [((258, 246, 358, 268), 'Apply', 262)] + BAR[3:]],
 'musicBG': [((326, 14, 392, 40), 'Owned', (330, 27), 16, 'lm'), ((72, 43, 110, 60), 'Name', (91, 51), 13, 'mm'), ((182, 43, 254, 60), 'How to unlock', (218, 51), 12, 'mm')],
 'OFBG0': [((230, 245, 274, 271), 'Back', (234, 257), 16, 'lm'), ((306, 245, 352, 271), 'Info', (310, 257), 16, 'lm'), ((361, 249, 402, 269), 'Found', (364, 258), 12, 'lm')],
 'ci9640': [((108, 54, 372, 82), 'Resume from this point?', (240, 67), 18, 'mm'), ((186, 102, 236, 128), 'Yes', (210, 115), 17, 'mm'), ((248, 102, 322, 128), 'No', (283, 115), 17, 'mm')],
 'ci9650': [((12, 155, 322, 184), 'As for the detective in the lobby—', (16, 169), 18, 'lm'), ((74, 186, 296, 214), 'I have no idea what’s going on...', (77, 199), 18, 'lm'), ((72, 216, 372, 244), 'Is it about the missing politicians?', (77, 229), 18, 'lm'), ((74, 246, 290, 270), 'He’s too hard on a kid.', (77, 259), 18, 'lm')],
 'sg_tutorial': [((34, 5, 106, 27), 'Haguro K.', (69, 15), 13, 'mm'), ((168, 5, 240, 27), 'Haguro K.', (203, 15), 13, 'mm'), ((158, 50, 212, 78), 'Kazami', (186, 64), 14, 'mm')]}
def one(n, im):
    """draw the English on a decoded picture; returns False if nothing is defined for it"""
    b = n[:-4]
    if b in MENU:
        for i, s in enumerate(MENU[b]):
            y = i * 83.2; cy = int(y + 41); old = im.crop((96, int(y), 192, int(y + 83))); clear(im, (0, int(y), 192, min(416, int(y + 83.2))))
            text(im, (47, cy), s, 21, GREY, 800, 'mm', (70, 70, 70), 0, 90, name=n)
            p = np.asarray(old).astype(int); blood = (p[..., 0] > 70) & (p[..., 1] < 40) & (p[..., 2] < 40) & (p[..., 3] > 60); B = Image.fromarray((blood * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(5)); r = Image.new('RGBA', old.size, (128, 0, 0, 0)); r.putalpha(B); im.alpha_composite(r, (96, int(y)))
            text(im, (143, cy), s, 21, (255, 120, 40), 800, 'mm', (255, 225, 190), 0, 88, glow=(255, 190, 140), name=n)
    elif b == 'SelecterC':
        clear(im, (100, 0, 140, 24)); text(im, (116, 12), 'NEW', 13, (190, 240, 255), 800, 'mm', (40, 90, 130), 1, sans=True, name=n)
        for x, y, c, g in ((0, 64, 'S', (255, 60, 170)), (0, 112, 'A', (255, 110, 70)), (0, 160, 'B', (50, 190, 10)), (0, 208, 'C', (60, 120, 255)), (128, 64, 'D', (0, 110, 50)), (128, 112, '—', (110, 110, 110))): clear(im, (x, y, x + 128, y + 48)); text(im, (x + 14, y + 25), 'Class ' + c, 24, (255, 255, 255), 700, 'lm', g, 1, glow=g, name=n)
    elif b[3:] == 'Selecter':
        c, t = PLATE[b[:2]]; ink = (38, 28, 26); g = im.convert('RGB'); al = im.split()[3]; fill(g, (118, 10, 166, 28), 2, 18); fill(g, (10, 28, 226, 68), 2, 26); im.paste(g); im.putalpha(al); a = 2.2 if b[:2] == '02' else 1.0
        text(im, (162, 19), c, 12, ink, 600, 'rm', None, 0, 60, name=n, angle=a); text(im, (14, 50), t, 21, ink, 900, 'lm', None, 0, 208, name=n, angle=a)
        im.putalpha(ImageChops.darker(im.split()[3], al))
    elif b in SCREEN:
        g = im.convert('RGB'); al = im.split()[3]
        for r, s, xy, z, an in SCREEN[b]: fill(g, r, 3, 14)
        im.paste(g); im.putalpha(al)
        for r, s, xy, z, an in SCREEN[b]: text(im, xy, s, z, W if b != 'ci9650' else (255, 255, 255), 700, an, (0, 0, 0), 1, name=n)
        if b == 'musicBG': g = im.convert('RGB'); fill(g, (22, 4, 160, 36), 3, 20); im.paste(g); text(im, (92, 20), 'Sound Archive', 19, (255, 255, 255), 800, 'mm', (60, 0, 0), 1, 132, name=n)
    elif b == 'musicParts':
        for r, s in (((0, 0, 35, 20), 'Play'), ((35, 0, 106, 20), 'Pause'), ((0, 21, 34, 40), 'Stop'), ((0, 41, 34, 60), 'Back')): clear(im, r); text(im, (r[0] + 2, (r[1] + r[3]) // 2), s, 14, (170, 170, 170), 700, 'lm', (40, 40, 40), 1, r[2] - r[0] - 3, name=n)
    elif b == 'sg_system':
        for r, s in (((30, 6, 128, 29), 'OK'), ((30, 31, 128, 54), 'Status'), ((30, 57, 128, 80), 'Cancel'), ((38, 83, 128, 106), 'Menu')): clear(im, r); text(im, (r[0] + 3, (r[1] + r[3]) // 2), s, 16, W, 700, 'lm', name=n)
    elif b == 'sys2':
        for r, s in (((0, 0, 62, 57), 'New\nGame'), ((64, 0, 128, 57), 'Con-\ntinue'), ((128, 130, 202, 190), 'Sound\nArchive'), ((128, 194, 206, 256), 'Options')): clear(im, r); text(im, ((r[0] + r[2]) // 2, (r[1] + r[3]) // 2), s, 17, (255, 120, 40), 800, 'mm', (255, 225, 190), 0, r[2] - r[0] - 8, glow=(200, 60, 30), name=n)
        D = ImageDraw.Draw(im); D.rectangle((5, 101, 39, 114), fill=(60, 56, 56, 255)); text(im, (22, 107), 'End', 12, (210, 210, 210), 700, 'mm', name=n)
    elif b == 'sys1': clear(im, (0, 158, 27, 186)); text(im, (13, 172), 'OK', 15, (210, 30, 30), 900, 'mm', (90, 0, 0), 0, sans=True, name=n)
    elif b in ('ci9104', 'ci9105', 'ci9503', 'ci9504'):
        p = np.asarray(im).astype(int); k = p[..., 3] > 128
        if not k.any(): return False
        c = tuple(int(v) for v in np.median(p[k][:, :3], 0)); s = 'OK' if b in ('ci9104', 'ci9503') else 'NG'; bb = im.split()[3].getbbox(); im.paste((0, 0, 0, 0), (0, 0) + im.size); D = ImageDraw.Draw(im); D.rounded_rectangle((bb[0] + 1, bb[1] + 1, bb[2] - 2, bb[3] - 2), 10, outline=c + (255,), width=5)
        text(im, ((bb[0] + bb[2]) // 2, (bb[1] + bb[3]) // 2 - 1), s, (bb[2] - bb[0]) * 45 // 100, c, 900, 'mm', None, 0, name=n)
    elif b[:2] == 'ci' and b[2:] in LOGIC: clear(im, (0, 0) + im.size); text(im, (394, 16), LOGIC[b[2:]], 21, (250, 240, 235), 800, 'rm', (50, 5, 5), 1, 380, name=n)
    elif b == 'sg_logo':
        clear(im, (0, 0) + im.size)
        for y, s, z, c, g in ((50, 'Mary of the', 40, (160, 110, 240), (60, 20, 110)), (108, 'Old Schoolhouse', 40, (190, 40, 25), (70, 0, 0))): text(im, (168, y), s, z, c, 900, 'mm', (10, 0, 10), 2, 320, glow=g, name=n)
    else: return False
    return True
FICTION = ['This story is', 'a work of fiction.', 'All the names', 'of groups, places,', 'companies, persons', 'and so on in it', 'are made up,', 'and have nothing', 'whatever to do with', 'any real names.']
def pixel(im, xy, s, color, scale=1, edge=None):
    """lettering without smoothing, for the pictures in the style of an old console"""
    G = {'L': '10001000100010001111', 'O': '01101001100110010110', 'U': '10011001100110010110', 'N': '10011101101110011001', 'G': '01111000101110010110', 'E': '11111000111010001111', 'V': '10011001100101100110', 'I': '111010010010111', 'D': '11101001100110011110'}
    x, y = xy; P = []
    for ch in s:
        w = len(G[ch]) // 5
        P += [(x + (i % w + 0) * scale + a, y + i // w * scale + b) for i, v in enumerate(G[ch]) if v == '1' for a in range(scale) for b in range(scale)]; x += (w + 1) * scale
    if edge: [im.putpixel((a + i, b + j), edge) for a, b in P for i in (-1, 0, 1) for j in (-1, 0, 1)]
    for q in P: im.putpixel(q, color)
def animations(pics=None):
    """lettering inside the animation files: result sheet, disclaimer, a few labels -> {member: bytes}"""
    import anm; out = {}
    def do(n, k, i, pi, f, a='DATA.DAT/'):
        b = out.get(n) or open(U + a + n, 'rb').read(); _, o, _, _, _, _, pal, tex = list(anm.texs(b))[k]; im = anm.pic(b, o, tex[i], pal[pi]); f(im, n); out[n] = anm.replace(b, k, i, pi, im)
        if pics is not None: pics.append(('%s_%d_%d' % (n, k, i), anm.pic(out[n], o, tex[i], pal[pi])))
    INK = (22, 18, 18)
    def paper(im, r, th=26): g = im.convert('RGB'); al = im.split()[3]; fill(g, r, 2, th); im.paste(g); im.putalpha(al)
    def sheet(im, n):
        for r in ((38, 357, 112, 379), (205, 357, 249, 379), (44, 414, 326, 450)): paper(im, r, 18)
        text(im, (39, 368), 'Overall grade:', 14, INK, 600, 'lm', None, 0, 110, name=n); text(im, (244, 368), 'Case 0', 14, INK, 600, 'rm', None, 0, name=n); text(im, (48, 434), PLATE['02'][1], 25, INK, 900, 'lm', None, 0, 272, name=n)
    def titles(im, n):
        for y, c in ((1, '03'), (34, '04'), (67, '05'), (100, '06'), (133, '09'), (166, 'H'), (199, '08')):
            paper(im, (67, y, 372, y + 31)); text(im, (72, y + 15), 'Hanako in the Toilet' if c == 'H' else PLATE[c][1], 25, INK, 900, 'lm', None, 0, 296, name=n)
        for y, s in ((1, 'Ranko'), (21, 'Kaoru'), (42, 'D.K.'), (63, 'Final'), (84, 'Case 3'), (105, 'Case 2'), (126, 'Case 1')):
            paper(im, (1, y, 54, y + 20)); text(im, (52, y + 10), s, 14, INK, 600, 'rm', None, 0, 50, name=n)
        clear(im, (0, 150, 22, 174))
    def fiction(im, n):
        g = np.asarray(im).copy(); R0 = np.random.RandomState(3); src = g.copy(); Y = (87, 130, 177, 223, 263, 305, 350, 390, 432, 478)
        for j, y in enumerate(Y):
            x0, x1, h = 72, 402, 23; t = src[6:6 + 2 * h, x0:x1]; t = np.roll(t, 41 * j, 1); t = t[::-1] if j % 2 else t; m = np.ones((2 * h, x1 - x0)); 
            for e in range(8): m[e] = m[-1 - e] = (e + 1) / 9; m[:, e] = np.minimum(m[:, e], (e + 1) / 9); m[:, -1 - e] = np.minimum(m[:, -1 - e], (e + 1) / 9)
            y0 = y - h; y1 = min(512, y + h); k = R0.rand(2 * h, x1 - x0) < m; k = k[:y1 - y0]; d = g[y0:y1, x0:x1]; d[k] = t[:y1 - y0][k]; g[y0:y1, x0:x1] = d
        im.paste(Image.fromarray(g)) # the light edge keeps the grain of the paper off the letters
        for y, s in zip(Y, FICTION): text(im, (82, y), s, 28, (8, 8, 8), 800, 'lm', (226, 226, 226), 2, 318, name=n)
    def numerals(im, n):
        for i in range(8): clear(im, (i * 24, 0, i * 24 + 24, 32))
        for i in range(8): text(im, (i * 24 + 12, 12), str(i), 20, (62, 0, 30), 900, 'mm', (255, 255, 255), 2, name=n)
    def lounge(im, n):
        c = im.getpixel((100, 4)); im.paste(c, (110, 6, 146, 18)); pixel(im, (114, 9), 'LOUNGE', (255, 230, 255, 255), 1, (0, 0, 0, 255))
    def video(im, n):
        b = im.crop((182, 182, 246, 208)); c = max(b.getcolors(9999), key=lambda v: v[0] if v[1][3] > 128 else -1)[1]; clear(im, (182, 182, 246, 208)); pixel(im, (188, 188), 'VIDEO', c, 2)
    do('anm1700.dat', 0, 0, 0, sheet); do('anm1700.dat', 0, 1, 1, titles); do('anm1700.dat', 0, 2, 1, lambda im, n: clear(im, (0, 0, 20, 20))); do('anm1005.dat', 0, 0, 0, fiction)
    do('anm3030.dat', 0, 3, 3, lounge); do('anm5000.dat', 0, 3, 3, video); do('anm9900.dat', 4, 1, 1, numerals); return out
def plate(old, title):
    """database heading 480 x 96: one letter of a word is red, as in the original"""
    im = Image.new('RGBA', txp.head(old)[:2], (0, 0, 0, 0)); size = 30
    while face(size, 800).getlength(title) > 440: size -= 1
    f = face(size, 800); D = ImageDraw.Draw(im); x = 240 - f.getlength(title) / 2; r = random.Random(title); c = [i for i, ch in enumerate(title) if ch.isalnum()]; red = r.choice(c) if c else -1
    for i, ch in enumerate(title): D.text((x + f.getlength(title[:i]), 42), ch, font=f, anchor='lm', fill=(190, 25, 25) if i == red else (225, 220, 215), stroke_width=2, stroke_fill=(15, 10, 10))
    return enc_pal(im, old)
def targets():
    A = {'START.DAT': ['bg5569a', 'bg5569b', 'SelecterC', 'SelectBG', 'option_01', 'option_02', 'musicBG', 'OFBG0', 'musicParts', 'sys1', 'sys2'], 'DATA.DAT': ['SelectBG', 'ci9640', 'ci9650', 'sg_tutorial', 'sg_system', 'sg_logo', 'ci9104', 'ci9105', 'ci9503', 'ci9504'] + ['ci' + k for k in LOGIC]}
    for c in PLATE: A['TITLE%s.DAT' % c] = [c + '_Selecter']
    return A
def build(occult=None, pics=None):
    """cached per input: work/output/.gfx (pictures take ~20 s to encode, and change rarely)"""
    import hashlib, pickle; occult = occult or {}; key = hashlib.sha1(open(__file__, 'rb').read() + json.dumps(sorted((k, v) for k, v in occult.items() if k.endswith('.t'))).encode()).hexdigest(); p = R + '/work/output/.gfx'
    if os.path.exists(p) and pics is None: k, v = pickle.load(open(p, 'rb')); 
    else: k = None
    if k == key: return v
    out = {}; ELEMENTS.clear()
    for a, L in targets().items():
        for b in L:
            old = open(U + a + '/' + b + '.txp', 'rb').read(); im = txp.decode(old)
            if one(b + '.txp', im): out.setdefault(a, {})[b + '.txp'] = encode(im, old); pics is not None and pics.append((b, txp.decode(out[a][b + '.txp'])))
    M = animations(pics); out['DATA.DAT'].update(M); out['START.DAT']['anm9900.dat'] = M['anm9900.dat']
    for i in range(1, 201):
        t = occult.get('%d.t' % i); n = 'oftx%04d.txp' % i
        if t: out['DATA.DAT'][n] = plate(open(U + 'DATA.DAT/' + n, 'rb').read(), t)
    json.dump(ELEMENTS, open(R + '/work/ui/ui_elements.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); pickle.dump((key, out), open(p, 'wb')); return out
if __name__ == '__main__':
    P = []; build(None, P); S = Image.new('RGB', (1500, 3000), (70, 90, 70)); x = y = h = 0
    for n, im in P:
        if x + im.width > 1500: x = 0; y += h + 4; h = 0
        S.paste(im.convert('RGB'), (x, y), im.split()[3]); x += im.width + 4; h = max(h, im.height)
    S.crop((0, 0, 1500, min(3000, y + h))).save(R + '/work/ui/gfx_preview.png'); print(len(P), 'pictures', y + h)
