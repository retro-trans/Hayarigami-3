"""Story text <-> rows. A row is one page (32,878 of them) or one choice. Row id: case.event.page[.cN]
  python tools/story.py export            work/source/text/story_NN.json: [[id, japanese], ...] in file order
  python tools/story.py check  [NN]       validate work/translation/en/story_NN.json against the source
Text marks (Japanese side and English side):
  <w>   wait for a button, then go on in a new line          {S} {G} player's surname / given name (Kazami / Jun'ya)
  \\n    line break (Japanese only: English is wrapped by pixel width; write <br> for a forced break)
  <c>   at the start of an English row: centre every line
  ␣     fixed space (hand-indented title pages of cases 08 and 09)
  {1} {2:hint} ...  other inline code (voice, timing, keyword link, icon); keep every number once, write it without the hint
  base《reading》  furigana, dropped in English
Everything before the first and after the last printed character of a page is kept from the original untouched."""
import sys, os, glob, json, struct, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import storylib as S, font
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); U = R + '/work/source/unpacked/'
CASES = ['01', '02', '03', '04', '05', '06', '08', '09']; WIDTH = 444; LINES = 4
NAMES = {'S': 'Kazami', 'G': 'Junya'}
def path(c): return U + ('START.DAT/story.dat' if c == '01' else 'DATA%s.DAT/%s_Story.dat' % (c, c))
STR = {0x579: 4, 0x51e: 2, 0x7dd: 3, 0x3e9: 8}  # opcodes with an inverted string: staff credits, save prompts, database link, name entry; offset of the string
def op_rows(c):
    """(id, item index, opcode, japanese) of the strings inside opcodes; database links take the translated title of their entry"""
    for i, items in S.parse(open(path(c), 'rb').read()):
        n = 0
        for k, it in enumerate(items):
            if it[0] == 'op' and it[1] in STR: yield '%s.%d.o%d' % (c, i, n), i, k, it[1], S.dec(bytes(it[2])[STR[it[1]]:].split(b'\0')[0]); n += 1
def op_set(it, en):
    op, a = it[1], bytes(it[2]); e = S.enc(font.enc(en)); assert len(e) < 250
    if op == 0x7dd: a = a[:2] + bytes([len(e)]) + e + b'\0'
    elif op == 0x3e9: a = a[:2] + b'\x08' + a[3:8] + e + b'\0\0'  # 8 letters instead of 5
    elif op == 0x51e: a = struct.pack('<H', len(e)) + e + b'\0\0'
    else: a = a[:4] + e + b'\0\0'
    return (it[0], op, a + bytes(len(a) % 2)) + tuple(it[3:])
def credits(d, small=0.86):
    """staff credits (events 6101-6131): the original places every name for its Japanese width; centre the lines and set the two columns by the English widths"""
    ev = S.parse(d)
    for i, items in ev:
        if not 6100 < i < 6200: continue
        W = {}; P = {}; E = set()  # E = blank spacers of the original
        for it in items:
            if it[0] == 'op' and it[1] == 0x579: a = bytes(it[2]); W[a[0]] = round(font.width(S.dec(a[4:].split(b'\0')[0]), 'B') * (small if a[1] else 1))
            if it[0] == 'op' and it[1] == 0x579 and not S.dec(a[4:].split(b'\0')[0]).strip(): E.add(a[0])
            if it[0] == 'op' and it[1] == 0x57b: a = bytes(it[2]); P[a[8]] = struct.unpack_from('<HH', a)
        ys = [y for k, (x, y) in P.items() if k not in E]; two = [k for k, (x, y) in P.items() if ys.count(y) == 2 and k not in E]; X = {k: 240 - W[k] // 2 for k in P}
        if two:
            l = min(P[k][0] for k in two); L = [k for k in P if P[k][0] == l and (len(two) > 2 or k in two)]; Q = [k for k in two if k not in L]; a = max(W[k] for k in L); b = max(W[k] for k in Q); g = min(24 if len(two) > 2 else 8, 472 - a - b); assert g >= 6, (i, a, b)
            for k in L: X[k] = 240 - (a + g + b) // 2
            for k in Q: X[k] = 240 - (a + g + b) // 2 + a + g
        for n, it in enumerate(items):
            if it[0] == 'op' and it[1] == 0x57b: a = bytes(it[2]); assert X[a[8]] >= 4, (i, X[a[8]]); items[n] = it[:2] + (struct.pack('<H', X[a[8]]) + a[2:],) + tuple(it[3:])
    return S.build(ev)
def printed(it): return it[0] == 't' or it[1] in (0xd5, 0x7d1)
def split(items):
    """page -> [(row suffix, first, last + 1)] of the printed ranges: the prompt and each choice"""
    out = []; a = 0; n = 0
    marks = [k for k, it in enumerate(items) if it[0] == 'op' and it[1] in (0x74, 0x75)]
    end = marks[0] if marks else len(items)
    pr = [k for k in range(end) if printed(items[k])]
    if pr: out.append(('', pr[0], pr[-1] + 1))
    for s, e in zip(marks[::2], marks[1::2]):
        n += 1; pr = [k for k in range(s, e) if printed(items[k])]
        if pr: out.append(('.c%d' % n, pr[0], pr[-1] + 1))
    return out
def hint(it):
    op, a = it[1], it[2]
    if op == 0x7d1: return 'K%x' % struct.unpack('<H', a)[0]
    if op == 0xd9: return 'icon'
    if op == 0x7dd: return 'db'
    if op == 0xca: return 'p' if a == b'\0\0\0\0' else 't'
    return ''
def to_text(items):
    s = ''; n = 0; toks = {}; rb = None
    for it in items:
        if it[0] == 't': s += it[1]; continue
        op, a = it[1], it[2]
        if op == 0xcc and a == b'\0\0': s += '\n'
        elif op == 0xcc and a == b'\1\0': s += '<w>\n'
        elif op == 0xd0: rb = S.dec(a[1:1 + a[0]])
        elif op == 0xd1: s += '《%s》' % (rb or '')
        elif op == 0xd5: s += '{S}' if a[0] == 0 else '{G}'
        else: n += 1; toks[n] = it; h = hint(it); s += '{%d%s}' % (n, ':' + h if h else '')
    return s, toks
def rows(c):
    """yield (row id, items of the event, first, last + 1 in the event)"""
    for i, items in S.parse(open(path(c), 'rb').read()):
        for p, (a, b) in enumerate(S.pages(items)):
            for suf, x, y in split(items[a:b + 1]): yield '%s.%d.%d%s' % (c, i, p, suf), items, a + x, a + y
NL, WAIT = ('op', 0xcc, b'\0\0'), ('op', 0xcc, b'\1\0')
TOK = re.compile(r'(\{\d+\}|\{[SG]\}|<w>|<br>|\s+)')
KW = {}
def kwidth(it, f):
    """width of an inline keyword name (opcode 07D1)"""
    if it[1] == 0xd9: return 36  # icon
    if it[1] != 0x7d1: return 0
    if not KW:
        import containers; T = containers.load('keyword'); KW[0] = ''
        for c in containers.CASES:
            for i, t, _ in containers.kw_rows(c, containers.src(c, 'Keyword')): KW[int(i.split('.k')[1], 16)] = T.get(i, t)
    return 24 + font.width(KW.get(struct.unpack('<H', it[2])[0], ''), f)  # the game draws it in 12 px brackets
def wrap(en, toks, maxw=WIDTH, f='B'):
    """English text -> items, wrapped; returns (items, lines, widest)"""
    out = []; line = ''; lines = 1; widest = 0; cur = ''; words = []; pend = []
    # units: words (a run of characters and inline tokens without a space), breaks
    units = []; w = []
    for t in TOK.split(en):
        if not t: continue
        if t in ('<w>', '<br>'): units.append(w); units.append(t); w = []
        elif t.isspace(): units.append(w); w = []
        else: w.append(t)
    units.append(w); x = 0; sp = font.width(' ', f); first = True; buf = ''
    def flush():
        nonlocal buf
        if buf: out.append(('t', font.enc(buf))); buf = ''
    for u in units:
        if u in ('<w>', '<br>'):
            flush(); out.append(WAIT if u == '<w>' else NL); widest = max(widest, x); x = 0; first = True; lines += 1; continue
        if not u: continue
        ww = sum(font.width(NAMES[t[1]], f) if t in ('{S}', '{G}') else kwidth(toks[int(t[1:-1])], f) if t[0] == '{' and t[1:-1].isdigit() else font.width(t, f) for t in u)
        if not first and ww:
            if x + sp + ww > maxw: flush(); out.append(NL); widest = max(widest, x); x = 0; lines += 1
            else: buf += ' '; x += sp
        for t in u:
            if t in ('{S}', '{G}'): flush(); out.append(('op', 0xd5, b'\0\0' if t == '{S}' else b'\1\0'))
            elif t[0] == '{' and t[1:-1].isdigit(): flush(); out.append(toks[int(t[1:-1])])
            else: buf += t
        x += ww; first = first and not ww
    flush(); return out, lines, max(widest, x)
FULL = {('05', 52102)}  # the flashback of case 3 is written over the whole screen, up to eight lines a page
LONG = {'08.80329.37', '09.90017.21', '09.90021.37', '09.90026.37'}  # single pages that are longer than four lines in the original, too
def problems(jp_items, en):
    _, toks = to_text(jp_items); e = []; used = [int(x) for x in re.findall(r'\{(\d+)\}', en)]
    if sorted(used) != sorted(toks): e.append('tokens %s, expected %s' % (used, sorted(toks)))
    if re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', en): e.append('Japanese left')
    if re.search(r'\{(?!\d+\}|[SG]\})', en): e.append('bad token')
    try: font.enc(re.sub(r'\{\w+\}|<\w+>', '', en)).encode('ascii')
    except UnicodeEncodeError as x: e.append('character %r not in the font' % x.object[x.start:x.end])
    return e
def recenter(pre, src, it):
    """opcode 00D6 = x offset of a line. Where it centred the Japanese line on the page (222), centre the English one"""
    def lines(items, tail=()):
        at = None; w = 0; out = []; L = [(None, x) for x in tail] + [(k, x) for k, x in enumerate(items)]
        for k, x in L + [(None, ('op', 0xcc, b''))]:
            if x[0] == 't': w += font.width(x[1], 'B') if x[1].isascii() or not re.search('[\u3040-\u9fff]', x[1]) else 22 * len(x[1])
            elif x[1] == 0xd6: at = (k, struct.unpack('<H', bytes(x[2]))[0]); w = 0
            elif x[1] == 0xcc:
                if at: out.append((at[0], at[1], w))
                at = None; w = 0
        return out
    tail = pre[-1:] if pre and pre[-1][0] == 'op' and pre[-1][1] == 0xd6 else []
    J, E = lines(src, tail), lines(it, tail)
    for (_, x0, w0), (k, x, w) in zip(J, E):
        if abs(x0 + w0 / 2 - 222) > 40: continue
        v = struct.pack('<H', max(0, round(222 - w / 2)))
        if k is None: pre[-1] = pre[-1][:2] + (v,) + tuple(pre[-1][3:])
        else: it[k] = it[k][:2] + (v,) + tuple(it[k][3:])
def center(it):
    """rows written as "<c>...": every line gets an x offset that centres it (the original indents them with blanks)"""
    out = []; line = []
    def end():
        w = sum(font.width(x[1], 'B') if x[0] == 't' else font.width(NAMES['S'], 'B') if x[1] == 0xd5 else 0 for x in line)
        if w: out.append(('op', 0xd6, struct.pack('<H', max(0, round(222 - w / 2)))))
        out.extend(line); line.clear()
    for x in it:
        if x[0] == 'op' and x[1] == 0xcc: end(); out.append(x)
        else: line.append(x)
    end(); return out
def translate(c, T, report=None, O={}, DB={}):
    """rebuild *_Story.dat with the rows found in T {row id: english}"""
    ev = S.parse(open(path(c), 'rb').read()); st = dict(rows=0, done=0); at = dict((i, items) for i, items in ev)
    for rid, i, k, op, jp in op_rows(c):
        n = struct.unpack_from('<H', bytes(at[i][k][2]))[0] if op == 0x7dd else 0; en = (DB.get('%d.pop' % n) or DB.get('%d.t' % n)) if op == 0x7dd else O.get(rid)  # the pop-up has room for 200 px
        if not en: continue
        m = re.match(r'@(\d+),(\d+) ', en)  # "@x,y text": move the string (its position is the next 057B)
        if m:
            q = next(q for q in range(k, k + 4) if at[i][q][0] == 'op' and at[i][q][1] == 0x57b); a = bytes(at[i][q][2])
            at[i][q] = (at[i][q][0], 0x57b, struct.pack('<HH', int(m[1]), int(m[2])) + a[4:]) + tuple(at[i][q][3:]); en = en[m.end():]
        if op == 0x579 and len(en) > 30: report and report(rid, 'over 30 letters: ' + en); continue
        at[i][k] = op_set(at[i][k], en)
    for i, items in ev:
        new = []; k = 0
        for p, (a, b) in enumerate(S.pages(items)):
            sp = list(split(items[a:b + 1])); room = (8 if (c, i) in FULL or '%s.%d.%d' % (c, i, p) in LONG else LINES) - sum(1 for q in sp if q[0])  # question and choices share the four lines
            for suf, x, y in sp:
                rid = '%s.%d.%d%s' % (c, i, p, suf); st['rows'] += 1; en = T.get(rid)
                if not en: continue
                src = items[a + x:a + y]; mid = en.startswith('<c>'); en = en[3 * mid:]; bad = problems(src, en)
                if bad: report and report(rid, '; '.join(bad)); continue
                it, n, w = wrap(en, to_text(src)[1])
                if report and n > (1 if suf else room): report(rid, '%d lines, room for %d' % (n, 1 if suf else room))
                if report and '.c' in suf and w > 385: report(rid, 'choice %d px wide, room for 385 (406 without a mark behind it)' % w)
                pre = items[k:a + x]; it = center(it) if mid else (recenter(pre, src, it), it)[1]; new += pre + it; k = a + y; st['done'] += 1
        items[:] = new + items[k:]; F = [q for q, x in enumerate(items) if x[0] == 'op' and x[1] in (0xd0, 0xd1)]
        drop = {q for q, z in zip(F, F[1:] + [None]) if items[q][1] == 0xd0 and (z is None or items[z][1] != 0xd1)}  # a reading whose word is English now
        if drop: items[:] = [x for q, x in enumerate(items) if q not in drop]
    return S.build(ev), st
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1] == 'export':
        os.makedirs(R + '/work/source/text', exist_ok=True)
        for c in CASES:
            out = [[rid, to_text(it[a:b])[0]] for rid, it, a, b in rows(c)]
            ops = globals().setdefault('_o', []); ops += [[r, jp] for r, i, k, op, jp in op_rows(c) if op != 0x7dd]
            json.dump(ops, open(R + '/work/source/text/story_ops.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
            json.dump(out, open(R + '/work/source/text/story_%s.json' % c, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
            print(c, len(out), 'rows', sum(len(re.sub(r'\{.*?\}|<w>|《.*?》|\s', '', t)) for _, t in out), 'chars', len({t for _, t in out}), 'distinct')
    else:
        for c in sys.argv[2:] or CASES:
            f = R + '/work/translation/en/story_%s.json' % c
            if os.path.exists(f): print(c, translate(c, json.load(open(f, encoding='utf-8')), lambda r, m: print(r, m))[1])
