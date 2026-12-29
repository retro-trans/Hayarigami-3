"""Functions that nothing refers to: no jump, branch, pointer word or address built in code, anywhere in the file.
python tools/find_cave.py [min instructions]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import disasm as D
W, A = D.W, D.ALL; n = len(W); used = set(); B = D.B; end = B + 4 * n
for i, w in enumerate(A):
    pc = B + 4 * i; op = w >> 26
    if op in (2, 3): used.add((pc & 0xf0000000) | (w & 0x3ffffff) << 2)
    elif op in (1, 4, 5, 6, 7, 20, 21, 22, 23) or op == 17 and w >> 21 & 31 == 8: im = w & 0xffff; used.add(pc + 4 + ((im - 65536 if im > 32767 else im) << 2))
    if B <= w < end: used.add(w)
his = [None] * 32
for i, w in enumerate(A):  # any lui in the last 400 instructions with any 16-bit offset, all registers: over-estimates on purpose
    op = w >> 26; rs = w >> 21 & 31; rt = w >> 16 & 31; im = w & 0xffff
    if op == 15: his[rt] = (im << 16, i)
    elif op in (9, 13) and his[rs] and i - his[rs][1] < 400: used.add(his[rs][0] + (im - 65536 if im > 32767 and op == 9 else im))
starts = [0]
for i in range(n - 1):
    if W[i] == 0x03e00008: starts.append(i + 2)
def leaf(a, b): return not any(B + 4 * i in used for i in range(a, b) if i == a) 
m = int(sys.argv[1]) if len(sys.argv) > 1 else 36
for a, b in zip(starts, starts[1:]):
    while a < b and W[a] == 0: a += 1
    if b - a < m: continue
    outside = [i for i in range(a, b) if B + 4 * i in used]
    ext = B + 4 * a in used
    if not ext: print(hex(B + 4 * a), b - a, 'instructions, inner targets', len(outside))
