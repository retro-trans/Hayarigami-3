"""List Japanese strings in the decrypted EBOOT's data section with the code/data that points at them.
python tools/eboot_text.py [out.json]"""
import sys, json, re, struct; sys.path.insert(0, __file__.replace('\\', '/').rsplit('/', 1)[0] if '/' in __file__.replace('\\', '/') else '.')
import disasm as D
def allrefs():
    R = {}; hi = {}
    for i, w in enumerate(D.W):
        op = w >> 26; rs = w >> 21 & 31; rt = w >> 16 & 31; im = w & 0xffff
        if op == 15: hi[rt] = (im << 16, i); continue
        if op in (9, 13, 32, 33, 35, 36, 37, 40, 41, 43) and rs in hi and i - hi[rs][1] < 60:
            R.setdefault(hi[rs][0] + (im - 65536 if im > 32767 and op != 13 else im), []).append('c%x' % (D.B + 4 * i))
    for o in range(0xe2cbc - (0xe2cbc - D.OFF) % 4, 0x11e700, 4):
        v = struct.unpack_from('<I', D.D, o)[0]
        if 0x88e6c68 <= v < 0x89226b0: R.setdefault(v, []).append('d%x' % (o - D.OFF + D.B))
    return R
def strings():
    R = allrefs(); out = []; o = 0xe2cbc; E = 0x11e704
    while o < E:
        if D.D[o] == 0: o += 1; continue
        e = D.D.index(b'\0', o); b = D.D[o:e]
        try: s = b.decode('cp932')
        except UnicodeDecodeError: o = e + 1; continue
        va = o - D.OFF + D.B; jp = sum('\u3040' <= c <= '\u30ff' or '\u4e00' <= c <= '\u9fff' or '\uff00' <= c <= '\uff60' or c in '、。「」『』【】' for c in s)
        if jp and jp * 3 >= len(s) and (R.get(va) or len(s) >= 3) or va in (0x88f2fe0, 0x890abcc):  # last two: short menu entry, format string
            cap = e
            while cap < E and D.D[cap] == 0: cap += 1
            out.append(dict(id='eboot:%x' % va, jp=s, bytes=len(b), room=cap - o, refs=R.get(va, [])))
        o = e + 1
    return out
# system dialogs are UTF-8, which the search above does not see; found by hand
UTF8 = """88f399c 88f3a34 88f3ad0 88f3b38 88f3b5c 88f4744 88f47bc 88f4834 88f4938 88f49cc 88f4a68 8901420 8901440 8901488 89014d0 8901550 89015a8
890160c 8901674 89016e0 8901738 890178c 8901af0 8901b10 8901b58 8901ba0 8901c20 8901c78 8901cdc 8901d44 8901db0 8901e08 8901e5c""".split()
def dialogs():
    out = []
    for h in UTF8:
        o = int(h, 16) - D.B + D.OFF; e = D.D.index(b'\0', o); c = e
        while D.D[c] == 0: c += 1
        out.append(dict(id='eboot:' + h, jp=D.D[o:e].decode('utf-8'), bytes=e - o, room=(c - o) & ~3, refs=[], utf8=1))
    return out
if __name__ == '__main__':
    S = strings() + dialogs(); json.dump(S, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=0) if len(sys.argv) > 1 else None
    print(len(S), 'strings,', sum(not s['refs'] for s in S), 'without direct reference,', sum(len(s['jp']) for s in S), 'chars')
