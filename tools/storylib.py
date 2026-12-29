"""*_Story.dat codec. Layout: u32 table end, u32 n, n * (u32 event id, u32 offset), events.
An event is a run of records  FF len8 op16 dist16 len16 args  padded to 4 bytes (dist16 = distance to the previous record,
0 for the first one; op 0518 has wrong dist/len16 fields in the original, kept as a 4th item member) with text between them: bitwise-inverted Shift-JIS / ASCII, padded with 00 to 4 bytes.
parse(bytes) -> [(event id, [item...])], item = ('op', op, args) or ('t', str); build() is the exact inverse."""
import struct
INV = bytes(255 - i for i in range(256))
def dec(b): return b.translate(INV).decode('cp932')
def enc(s): return s.encode('cp932').translate(INV)
def pad4(n): return (n + 3) & ~3
def is_lead(d): b = d ^ 255; return 0x81 <= b <= 0x9f or 0xe0 <= b <= 0xfc
def parse_event(d, o, e):
    items = []; txt = bytearray()
    while o < e:
        if d[o] == 0xff:
            if txt: items.append(('t', dec(bytes(txt)))); txt = bytearray()
            l8, op, dist, ln = struct.unpack_from('<BHHH', d, o + 1)
            if op == 0x518: items.append(('op', op, d[o + 8:o + l8], (dist, ln))); o += pad4(l8); continue
            assert ln >= 8 and ln & 255 == l8, (hex(o), op, ln)
            items.append(('op', op, d[o + 8:o + ln])); o += pad4(ln)
        elif d[o] == 0:
            if txt: items.append(('t', dec(bytes(txt)))); txt = bytearray()  # two runs with a gap stay two items
            o += 1
        elif is_lead(d[o]): txt += d[o:o + 2]; o += 2
        else: txt += d[o:o + 1]; o += 1
    if txt: items.append(('t', dec(bytes(txt))))
    return items
def build_event(items):
    b = bytearray(); last = None
    for it in items:
        if it[0] == 't': b += enc(it[1]); b += bytes(pad4(len(b)) - len(b))
        else:
            ln = 8 + len(it[2]); p = len(b)
            dist, l16 = it[3] if len(it) > 3 else (0 if last is None else p - last, ln)
            b += struct.pack('<BBHHH', 0xff, ln & 255, it[1], dist, l16) + it[2]; last = p
            b += bytes(pad4(len(b)) - len(b))
    return bytes(b)
def parse(d):
    end, n = struct.unpack_from('<2I', d); T = [struct.unpack_from('<2I', d, 8 + 8 * i) for i in range(n)]
    assert end == 8 + 8 * n == T[0][1]
    return [(T[i][0], parse_event(d, T[i][1], T[i + 1][1] if i + 1 < n else len(d))) for i in range(n)]
def build(ev):
    n = len(ev); o = 8 + 8 * n; t = struct.pack('<2I', o, n); b = b''; parts = []
    for i, items in ev: p = build_event(items); t += struct.pack('<2I', i, o); o += len(p); parts.append(p)
    return t + b''.join(parts)
def pages(items):
    """[(first index, last index)] of the text blocks: op 0003 ... op 0004 (or 0002 / end of event)"""
    out = []; s = None
    for k, it in enumerate(items):
        if it[0] == 'op' and it[1] == 3: s = k
        elif it[0] == 'op' and it[1] in (4, 2) and s is not None: out.append((s, k)); s = None
    if s is not None: out.append((s, len(items) - 1))
    return out
if __name__ == '__main__':
    import glob, sys
    from collections import Counter
    sys.stdout.reconfigure(encoding='utf-8'); C = Counter(); cc = Counter(); outside = Counter(); tot = Counter()
    for p in sorted(glob.glob('work/source/unpacked/DATA0*/*_Story.dat')) + ['work/source/unpacked/START.DAT/story.dat']:
        d = open(p, 'rb').read(); ev = parse(d); r = build(ev); did = open(p[:-3] + 'did', 'rb').read(); np = 0
        for i, items in ev:
            pg = pages(items); np += len(pg); ins = set()
            for a, b in pg:
                ins.update(range(a, b + 1))
                for it in items[a:b + 1]:
                    if it[0] == 'op': C[it[1]] += 1; cc[it[2].hex()] += it[1] == 0xcc
                    else: tot['chars'] += len(it[1])
            for k, it in enumerate(items):
                if k not in ins and it[0] == 't': outside[it[1]] += 1
        diff = next((k for k in range(min(len(d), len(r))) if d[k] != r[k]), None)
        print(p[21:], 'roundtrip', d == r, len(d), len(r), 'first diff', diff, 'pages', np, 'did', struct.unpack_from('<I', did)[0])
    print({'%04x' % k: v for k, v in C.most_common()}); print('cc', +cc); print('text outside pages', outside.most_common(12)); print(tot)
