"""Text outside the story: keyword names, branch tree, deduction notes and options, occult database, case titles.
  python tools/containers.py export   work/source/text/{keyword,tree,logic,occult,title}.json: [[id, japanese, max bytes or null], ...]
  python tools/containers.py check    unchanged import must give identical files; also lists problems in the English files
Text is stored as English in work/translation/en/<name>.json {id: english}. See docs/formats.md for the structures."""
import sys, os, json, struct, re; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import font
R = os.path.dirname(H); U = R + '/work/source/unpacked/'; CASES = ['02', '03', '04', '05', '06', '08', '09']
inv = lambda b: bytes(x ^ 255 for x in b)
def z(b, i=False): b = b.split(b'\0')[0]; return (inv(b) if i else b).decode('cp932')
def src(c, k): return open(U + {'Selecter': 'TITLE%s.DAT/%s_Selecter.dat'}.get(k, 'DATA%s.DAT/%s_' + k + '.dat') % (c, c), 'rb').read()
def code(s): return font.enc(s).encode('cp932')
def put(b, o, room, s, i=False):
    """fixed field: text, NUL padding; one byte always stays NUL"""
    e = code(s); assert len(e) < room, (s, len(e), room - 1); b[o:o + room] = (inv(e) if i else e) + bytes(room - len(e))
# keyword list: u32 n, n x 28 bytes {u16 id, u16 len, u32 name, u32 case, u16 len reading 1, u16 len reading 2, u32 reading 1, u32 reading 2, u32 chars of the surname}
def kw(d): return [struct.unpack_from('<HHIIHHIII', d, 4 + 28 * i) for i in range(struct.unpack_from('<I', d)[0])]
def kw_rows(c, d): return [['%s.k%x' % (c, e[0]), z(d[e[2]:]), None] for e in kw(d) if e[0]]
def kw_import(c, d, T):
    """names are re-laid; the furigana readings of a translated name are removed"""
    K = kw(d); head = bytearray(d[:4]); body = b''; base = 4 + 28 * len(K); pool = lambda s: s + bytes(4 - len(s) % 4) if len(s) % 4 else s + bytes(4)
    if not any('%s.k%x' % (c, e[0]) in T for e in K): return d
    for e in K:
        en = T.get('%s.k%x' % (c, e[0])); e = list(e); name = code(en) if en else d[e[2]:].split(b'\0')[0]; r1 = b'' if en else d[e[6]:].split(b'\0')[0] if e[6] else b''; r2 = b'' if en else d[e[7]:].split(b'\0')[0] if e[7] else b''
        e[1] = len(name) if en else e[1]; e[2] = base + len(body); body += pool(name)
        if en: e[4] = e[5] = 0; e[8] = 0
        e[6] = base + len(body); body += pool(r1); e[7] = base + len(body); body += pool(r2); head += struct.pack('<HHIIHHIII', *e)
    return bytes(head) + body
# branch tree: 'TRE2', u32 n, n x u32 pointer at 0x14, nodes with title 0x2c (32), prompt 0x4c, choices 0x8c 0xcc 0x10c (64 each)
SLOT = {'t': (0x2c, 32), 'p': (0x4c, 64), 'c1': (0x8c, 64), 'c2': (0xcc, 64), 'c3': (0x10c, 64)}
JP = re.compile(r'[\u2010-\u33ff\u4e00-\u9fff\uff00-\uff60]')
def tree(d):
    n = struct.unpack_from('<I', d, 4)[0]; P = struct.unpack_from('<%dI' % n, d, 0x14); seen = set()
    for k, o in enumerate(P):
        for s, (off, room) in SLOT.items():
            if o + off + room > len(d) or o + off in seen or s != 't' and off + room > min([q for q in P if q > o] + [len(d)]) - o + 0x40: continue
            try: t = z(d[o + off:o + off + room])
            except UnicodeDecodeError: continue
            if len(t) > 1 and all(JP.match(ch) for ch in t): seen.add(o + off); yield '%d.%s' % (k, s), o + off, room, t
# deduction: pointer table at 0x70, see logic()
def logic(d):
    """yield (id, offset, room, text, kind): notes = inverted lines with NUL between; options = 50-byte records {u16 keyword, u16 flags, text[46]}"""
    P = []; o = 0x70
    while not P or o < min(P): P.append(struct.unpack_from('<I', d, o)[0]); o += 4
    Q = sorted(set(P)) + [len(d)]
    for a, b in zip(Q, Q[1:]):
        B = d[a:b]
        if b - a > 52 and B[2:4] == b'\0\0' and 1 < B[1] <= 8 and b - a == (4 + 50 * B[1] + 3) // 4 * 4:
            for i in range(B[1]):
                try: t = z(B[8 + 50 * i:54 + 50 * i], True)
                except UnicodeDecodeError: print('undecoded option', hex(a), i, b - a, B[:16].hex(), file=sys.stderr); continue
                if t: yield 'q%d.%d' % (B[0], i), a + 8 + 50 * i, 46, t, 'option'
        elif b - a >= 24:
            id, n = struct.unpack_from('<HH', B)
            if not 0 < n < 12: continue
            L = B[4:].split(b'\0')[:n]
            try: L = [inv(x).decode('cp932') for x in L]
            except UnicodeDecodeError: continue
            if len(L) == n and all(re.search(r'[\u3040-\u9fff\uff10-\uff5a]', x) or not x for x in L) and any(L): yield 'n%d@%x' % (id, a), a, b - a, '\n'.join(L), 'note'
def logic_import(c, d, T):
    b = bytearray(d); o = 0x70; P = []
    while not P or o < min(P): P.append(struct.unpack_from('<I', d, o)[0]); o += 4
    grow = {}
    for id, a, room, t, k in logic(d):
        en = T.get(c + '.' + id)
        if not en: continue
        if k == 'option': put(b, a, room, en, True)
        else: L = [inv(code(x)) for x in en.split('\n')]; r = d[a:a + 2] + struct.pack('<H', len(L)) + b'\0'.join(L) + b'\0'; grow[a] = r + bytes(-len(r) % 4)
    if not grow: return bytes(b)
    first = min(P); Q = sorted(set(P)) + [len(d)]; out = bytearray(b[:first]); new = {}
    for a, e in zip(Q, Q[1:]): new[a] = len(out); out += grow.get(a, b[a:e])
    for i, p in enumerate(P): struct.pack_into('<I', out, 0x70 + 4 * i, new[p])
    return bytes(out)
# occult database: u32 200, 200 x {u32 id, u32 offset}; entry {u16 category, u16 0, u16 1, u16 lines, title[64] inverted, 20 bytes, lines NUL-separated from 0x5c}
def occult(d):
    n = struct.unpack_from('<I', d)[0]; E = struct.unpack_from('<%dI' % (2 * n), d, 4)
    for id, o in zip(E[::2], E[1::2]): yield id, o, struct.unpack_from('<H', d, o + 6)[0]
def occult_rows(d):
    out = []
    for id, o, n in occult(d):
        L = [inv(x).decode('cp932') for x in d[o + 0x5c:].split(b'\0')[:n]]
        out += [['%d.t' % id, z(d[o + 8:o + 72], True), 64], ['%d.b' % id, '\n'.join(L), None]]
    return out
def occult_import(d, T, wrap):
    n = struct.unpack_from('<I', d)[0]; E = list(struct.unpack_from('<%dI' % (2 * n), d, 4)); S = sorted(E[1::2]) + [len(d)]; tab = []; out = b''; base = 4 + 8 * n
    for id, o, k in occult(d):
        e = bytearray(d[o:S[S.index(o) + 1]]); t, x = T.get('%d.t' % id), T.get('%d.b' % id)
        if t: put(e, 8, 64, t, True)
        if x: L = [''] + wrap(x); r = b''.join(inv(code(q)) + b'\0' for q in L); e = e[:0x5c] + r + bytes(-len(r) % 4); struct.pack_into('<H', e, 6, len(L))
        tab += [id, base + len(out)]; out += bytes(e)
    return struct.pack('<%dI' % (1 + 2 * n), n, *tab) + out
TITLE = {'long': (0x58, 32), 'short': (0x78, 16)}
def wrap(s, w, f='A'):
    """plain text -> lines; an empty line or a leading space in the English is kept"""
    out = []
    for p in s.split('\n'):
        cur = ''
        for word in p.split(' '):
            t = word if not cur else cur + ' ' + word
            if cur.strip() and font.width(t, f) > w: out.append(cur); cur = word
            else: cur = t
        out.append(cur)
    return out
def rows():
    X = {'keyword': [], 'tree': [], 'logic': [], 'title': []}
    for c in CASES:
        X['keyword'] += kw_rows(c, src(c, 'Keyword')); X['tree'] += [['%s.%s' % (c, i), t, r - 1] for i, o, r, t in tree(src(c, 'Tree'))]
        X['logic'] += [['%s.%s' % (c, i), t, r - 1 if k == 'option' else None] for i, o, r, t, k in logic(src(c, 'Logic'))]
        X['title'] += [['%s.%s' % (c, k), z(src(c, 'Selecter')[o:o + r], True), r - 1] for k, (o, r) in TITLE.items()]
    X['occult'] = occult_rows(open(U + 'START.DAT/OccultFile.dat', 'rb').read()); return X
def load(n):
    p = R + '/work/translation/en/%s.json' % n; return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
def build(T=None):
    """{archive: {member: bytes}}"""
    own = T is None; T = T or {n: load(n) for n in ('keyword', 'tree', 'logic', 'title', 'occult')}; out = {}
    if own: T['occult'] = dict(T['occult'], **{k + '.t': v for k, v in load('popup').items()})  # list and pop-up have room for 200 px; the entry page shows the full title as a picture
    for c in CASES:
        m = out.setdefault('DATA%s.DAT' % c, {}); m[c + '_Keyword.dat'] = kw_import(c, src(c, 'Keyword'), T['keyword']); m[c + '_Logic.dat'] = logic_import(c, src(c, 'Logic'), T['logic'])
        b = bytearray(src(c, 'Tree'))
        for i, o, r, t in tree(bytes(b)):
            if T['tree'].get('%s.%s' % (c, i)): put(b, o, r, T['tree']['%s.%s' % (c, i)])
        m[c + '_Tree.dat'] = bytes(b); b = bytearray(src(c, 'Selecter'))
        for k, (o, r) in TITLE.items():
            if T['title'].get('%s.%s' % (c, k)): put(b, o, r, T['title']['%s.%s' % (c, k)], True)
        out['TITLE%s.DAT' % c] = {c + '_Selecter.dat': bytes(b)}
    out['START.DAT'] = {'OccultFile.dat': occult_import(open(U + 'START.DAT/OccultFile.dat', 'rb').read(), T['occult'], lambda s: wrap(s, 440))}
    return out
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1] == 'export':
        for n, r in rows().items():
            json.dump(r, open(R + '/work/source/text/%s.json' % n, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
            print(n, len(r), 'rows', sum(len(x[1]) for x in r), 'chars', len({x[1] for x in r}), 'distinct')
    else:
        E = {n: {} for n in ('keyword', 'tree', 'logic', 'title', 'occult')}; bad = 0
        for a, m in build(E).items():
            for n, b in m.items(): o = open(U + a + '/' + n, 'rb').read(); bad += b != o; b != o and print('DIFFERS', a, n, len(b), len(o))
        print('identity:', 'pass' if not bad else 'FAIL'); build(); print('English files import without error')
