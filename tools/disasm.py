"""Disassembler for the fixed-address EBOOT (load address 0x08804000, file offset = vaddr - 0x08804000 + 0x54).
usage: python tools/disasm.py <vaddr> [n]        disassemble n instructions
       python tools/disasm.py refs <vaddr> ...   code (lui+addiu/ori/load) and data words that build an address
       python tools/disasm.py callers <vaddr>    jal sites
       python tools/disasm.py find <ascii>       string address, then its references"""
import sys, struct
from capstone import Cs, CS_ARCH_MIPS, CS_MODE_32, CS_MODE_LITTLE_ENDIAN
B, OFF = 0x08804000, 0x54
import os
D = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work/source/eboot/EBOOT.dec.bin'), 'rb').read()
TEND = B + 0xe1580
W = struct.unpack_from('<%dI' % (0xe1580 // 4), D, OFF)
md = Cs(CS_ARCH_MIPS, CS_MODE_32 | CS_MODE_LITTLE_ENDIAN); md.skipdata = True
def dis(a, n=60):
    for i in md.disasm(D[a - B + OFF:a - B + OFF + 4 * n], a): print('%08x  %-8s %s' % (i.address, i.mnemonic, i.op_str))
def refs(t):
    out = []
    hi = {}
    for i, w in enumerate(ALL):
        op = w >> 26; rs = w >> 21 & 31; rt = w >> 16 & 31; im = w & 0xffff
        if op == 15: hi[rt] = (im << 16, i); continue
        if op in (9, 13, 32, 33, 35, 36, 37, 40, 41, 43, 49, 57) and rs in hi and i - hi[rs][1] < 60:
            v = hi[rs][0] + (im - 65536 if im > 32767 and op != 13 else im)
            if v == t: out.append(('code', hex(B + 4 * i)))
    for o in range(TEND - B + OFF, 0x11e704, 4):
        if struct.unpack_from('<I', D, o)[0] == t: out.append(('data', hex(o - OFF + B)))
    return out
ALL = struct.unpack_from('<%dI' % ((len(D) - OFF) // 4), D, OFF)  # static initialisers (0x891b...) lie after .text: search the whole file
def callers(t): k = t >> 2 & 0x3ffffff; return [hex(B + 4 * i) for i, w in enumerate(ALL) if w >> 26 in (2, 3) and w & 0x3ffffff == k]
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'refs': [print(x, refs(int(x, 16))) for x in a[1:]]
    elif a[0] == 'callers': [print(x, callers(int(x, 16))) for x in a[1:]]
    elif a[0] == 'find':
        o = -1
        while (o := D.find(a[1].encode(), o + 1)) >= 0: print(hex(o - OFF + B), D[o:o+40].split(b'\0')[0], refs(o - OFF + B))
    else: dis(int(a[0], 16), int(a[1]) if len(a) > 1 else 60)
