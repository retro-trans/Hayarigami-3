"""Name plates of the deduction screens (NN_TxpPack.dat: portraits and places).  python tools/plates.py -> work/ui/plates_preview.png
Pack: u32, u32 count, count x {u32 picture id, u32 offset}, TXP pictures. Sizes never change. The plate has room for one name of about 11 letters."""
import sys, os, struct; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import txp, gfx, numpy as np
from PIL import Image, ImageFilter
R = os.path.dirname(H); U = R + '/work/source/unpacked/'; CASES = '02 03 04 05 06 08 09'.split()
NAME = {10: 'Me', 11: 'Bonbon', 20: 'Kogure', 25: 'Haguro', 30: 'Indo Ranko', 40: 'Kamoizumi', 50: 'Mamiya Yuka', 60: 'Suimei', 70: 'Hitomi', 80: 'Sasaki', 90: 'Domyoji', 100: 'Saori', 110: 'Shion', 112: 'Shion', 120: 'Ms. Shono', 130: 'Yoda', 140: 'Ms. Terashita', 150: 'Otsuki', 160: 'Takashima', 170: 'Mayumi', 180: 'Tsukishima', 181: 'Iwasaki', 190: 'Sophie',
 200: 'Kogure Aya', 210: 'Rozu', 220: 'Arakawa', 225: 'Arakawa', 230: 'Akasaka', 235: 'Akasaka', 240: 'Iyori', 245: 'Iyori', 250: 'Kurosaki', 255: 'Kurosaki', 260: 'Kimura', 265: 'Kimura', 269: 'Kimura’s body', 270: 'A ghost...?', 280: 'Test subjects', 300: 'Nakashima', 305: 'Yanai', 310: 'Seo', 315: 'Seo', 320: 'Ide Kiyomi', 325: 'Shibata Ai', 330: 'Igarashi Saya', 335: 'Ide Junko', 340: 'S. Kanae', 350: 'I. Rumi', 360: 'Fujinami',
 400: 'Todoroki', 401: 'Todoroki', 410: 'Oyabu', 420: 'Kondo', 430: 'Niino', 440: 'Sudo', 441: 'Sudo', 450: 'Domoto', 451: 'Domoto', 460: 'Kogami', 470: 'A pet?', 471: 'A pet!', 480: 'Mrs. Todoroki', 485: 'Furuuchi', 486: 'Furuuchi',
 500: 'Father', 501: 'The Director', 502: 'Father', 510: 'Agatsuma', 511: 'Agatsuma', 515: 'Kakei', 516: 'Kakei', 520: 'Kaburagi', 525: 'Takayama', 530: 'Maruho', 535: 'Natsume', 536: 'Natsume', 540: 'Kayama', 541: 'Kayama', 545: 'Morisaku', 546: 'Morisaku', 550: 'Mitsuishi A.', 551: 'Mitsuishi A.', 555: 'Omi', 556: 'Omi', 560: 'Orizuka', 561: 'Orizuka', 565: 'Togoshi', 570: 'Tojo', 575: 'Mitsuishi T.', 580: 'Narumi', 581: 'Narumi', 585: 'Moriya', 586: 'Moriya',
 700: 'Nishimuko', 710: 'Serizawa Itsuki', 711: 'Serizawa Itsuki', 720: 'Serizawa Kenta', 730: 'Serizawa Chieko', 740: 'Serizawa Teruo', 750: 'D.K.', 760: 'My husband', 770: 'My child', 900: 'Kirisaki Emi', 910: 'Tada', 911: 'Tada'}
PLACE = {155: (3, 13, 'SHUUU'), 165: (10, 12, 'K*Orlaya'), 185: (162, 104, 'Disappearances'), 290: (3, 14, 'The lab?'), 295: (3, 14, 'Lab staff'), 370: (3, 13, 'Aiba Academy'), 380: (3, 107, 'The Red Vest'), 490: (3, 14, 'Housing, 2F'), 590: (162, 9, 'House of Light'), 591: (162, 9, 'House of Light'), 592: (162, 104, 'Forensics lab'), 593: (6, 8, 'Inui Station'), 595: (6, 9, 'The seminar'), 780: (3, 13, 'The Serizawas'), 785: (3, 13, 'The Indos'), 920: (3, 91, '“Mermaid” sect')}
def keep(im, b):
    """encode with the palette of the original; pixels that did not change keep their index"""
    w, h, nc, _, pw, ph, swz, _ = txp.head(b); a = np.asarray(txp.decode(b).convert('RGBA')).astype(int); q = np.asarray(im).astype(int); H8 = (h + 7) // 8 * 8; raw = b[16 + 1024:]
    px = np.frombuffer((txp.unswizzle(raw, w, H8) if swz else raw).ljust(w * H8, b'\0'), np.uint8).copy()[:w * H8].reshape(H8, w); pal = np.frombuffer(b[16:16 + 1024], np.uint8).reshape(256, 4).astype(int)
    ch = np.abs(q - a).max(2) > 0; c = q[ch]; px[:h][ch] = ((c[:, None] - pal[None]) ** 2).sum(2).argmin(1); r = px.tobytes()
    return b[:16 + 1024] + (txp.unswizzle(r, w, H8, inv=True) if swz else r)[:len(raw)]
def draw(b, x, y, s):
    """x, y = left top corner of the plate (87 x 17): the coloured tab stays, the paper is cleaned and written on"""
    im = txp.decode(b).convert('RGBA'); r = (x + 13, y + 2, x + 85, y + 15); al = im.split()[3]; big = im.crop((r[0] - 0, r[1] - 1, r[2] + 0, r[3] + 1)).convert('RGB')
    m = big.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2)); g = np.asarray(big).astype(float); q = np.asarray(m).astype(float); g = np.where((q - g).max(2, keepdims=True) > 14, q - 6, g); im.paste(Image.fromarray(g.clip(0, 255).astype(np.uint8)), (r[0], r[1] - 1)); im.putalpha(al)
    gfx.text(im, ((r[0] + r[2]) // 2, (r[1] + r[3]) // 2), s, 12, (92, 22, 18), 700, 'mm', None, 0, 70, sans=True); return keep(im, b)
def pack(c, pics=None):
    d = bytearray(open(U + 'DATA%s.DAT/%s_TxpPack.dat' % (c, c), 'rb').read()); n = struct.unpack_from('<I', d, 4)[0]; E = [struct.unpack_from('<II', d, 8 + 8 * i) for i in range(n)]
    for (i, o), e in zip(E, [x[1] for x in E[1:]] + [len(d)]):
        w, h = txp.head(d[o:e])[:2]
        if i in PLACE: x, y, s = PLACE[i]
        elif i in NAME: x, y, s = 5, h - 21 if h > 24 else 3, NAME[i]
        else: continue
        new = draw(bytes(d[o:e]), x, y, s); assert len(new) == e - o; d[o:e] = new; pics is not None and pics.setdefault((i, c), (bytes(new), w))
    return bytes(d)
def build():
    """cached like the other pictures (about 10 s)"""
    import hashlib, pickle; p = R + '/work/output/.plates'; key = hashlib.sha1(open(__file__, 'rb').read() + open(gfx.__file__, 'rb').read()).hexdigest()
    if os.path.exists(p):
        k, v = pickle.load(open(p, 'rb'))
        if k == key: return v
    v = {'DATA%s.DAT' % c: {c + '_TxpPack.dat': pack(c)} for c in CASES}; pickle.dump((key, v), open(p, 'wb')); return v
if __name__ == '__main__':
    b = open(U + 'DATA02.DAT/02_TxpPack.dat', 'rb').read()[34080:47408]; assert keep(txp.decode(b).convert('RGBA'), b) == b
    P = {}; [pack(c, P) for c in CASES]; seen = {}
    for (i, c), (b, w) in sorted(P.items()): seen.setdefault(i, (b, w))
    A = [v[0] for v in seen.values() if v[1] < 200]; B = [v[0] for v in seen.values() if v[1] > 200]; S = Image.new('RGB', (1500, (len(A) + 9) // 10 * 40 + (len(B) + 4) // 5 * 134), (90, 30, 90))
    for k, b in enumerate(A): m = txp.decode(b).convert('RGBA'); m = m.crop((0, max(0, m.height - 24), 96, m.height)).resize((144, 36), Image.LANCZOS); S.paste(m, (k % 10 * 150, k // 10 * 40), m)
    y = (len(A) + 9) // 10 * 40
    for k, b in enumerate(B): m = txp.decode(b).convert('RGBA'); S.paste(m, (k % 5 * 260, y + k // 5 * 134), m)
    S.save(R + '/work/ui/plates_preview.png'); print(len(seen), 'plates')
