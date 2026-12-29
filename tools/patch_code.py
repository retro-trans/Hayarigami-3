"""EBOOT code patches (fixed-address ELF, so addresses are final; every site is checked against its original first word).
What they do: strings may mix packed one-byte ASCII with two-byte Shift-JIS, and ASCII is always proportional.
  GETCH   helper in an unused libc open() wrapper (0x88043d4; tools/find_cave.py: no jump, branch, pointer or built address reaches it)
  DRAW A  0x885cb50 string drawer, font A    DRAW N  0x885cd18 the same with a fixed white colour    DRAW B  0x885d23c font B
  MEASURE 0x885cf50 string width, font A; 0x885d000 font B             PAGE    0x885680c page text is already positioned: draw flag 2 = raw x
  TREE    0x887d144 titles, prompts and choices of the branch tree: read by GETCH instead of two bytes at a time
  QUOTE   0x885832c copies the shown page into the description of a save: one byte per ASCII letter
  OCCULT  0x886f564 one line of a database entry: read by GETCH, letters advance by their own width
  NOTES   0x8884e94 one line of a note on the deduction screen: the same
  SPACE   ASCII space takes its width from the font's trim table (glyph 0) instead of a fixed 12 of 24
apply(bytearray) patches a decrypted EBOOT in memory."""
import struct
from keystone import Ks, KS_ARCH_MIPS, KS_MODE_MIPS32, KS_MODE_LITTLE_ENDIAN
B, OFF = 0x08804000, 0x54
ks = Ks(KS_ARCH_MIPS, KS_MODE_MIPS32 | KS_MODE_LITTLE_ENDIAN)
GETCH = 0x88043d4
def draw(mono, ptr, L, adv, exit_, size, full, xs, args, metric, blit):
    """loop body shared by the three drawers; mono/ptr/size/full/xs are the registers the function keeps those values in"""
    return f"""
    move ${full}, $v0
loop:
    jal {GETCH}
    move $a0, ${ptr}
    beqz $a0, exit
    move ${ptr}, $v1
    sw $a0, 0($sp)
    move $t0, ${size}
    addiu $a1, $sp, {L}
    addiu $a2, $sp, {L - 4}
    jal {metric}
    addiu $a3, $sp, {adv}
    lw $a0, 0($sp)
    sltiu $v1, $a0, 0x80
    subu $v1, $v1, ${mono}
    bltz $v1, nosub
    sw $v1, 4($sp)
    lw $v0, {L}($sp)
    subu ${xs}, ${xs}, $v0
nosub:
{args}
    lw $v1, 4($sp)
    lw $a0, {L}($sp)
    bgez $v1, prop
    lw $v1, {adv}($sp)
    jal 0x8865dfc
    lw $a0, 0($sp)
    beqz $v0, loop
    addu ${xs}, ${xs}, ${full}
    subu ${xs}, ${xs}, ${full}
    lw $a0, {L}($sp)
    lw $v1, {adv}($sp)
prop:
    addu $v1, $a0, $v1
    b loop
    addu ${xs}, ${xs}, $v1
exit:
"""
def args(t1, t2, x, y, z, t3, blit, t0): return f"""    move $t1, ${t1}
    move $t2, ${t2}
    move $a1, ${x}
    move $a2, ${y}
    move $a3, ${z}
    {t3}
    jal {blit}
    {t0}"""
P = [  # name, address, end of the room, expected first word, source
 ('getch', GETCH, GETCH + 36 * 4, 0x27bdffd0, """
    move $v1, $a0
    lbu $a0, 0($v1)
    beqz $a0, end
    sltiu $v0, $a0, 0x80
    bnez $v0, end
    addiu $v1, $v1, 1
    lbu $v0, 0($v1)
    addiu $v1, $v1, 1
    sll $v0, $v0, 8
    or $a0, $a0, $v0
end:
    jr $ra
    nop"""),
 ('draw A', 0x885cbcc, 0x885cc70, 0x10000022, draw('s2', 's1', 0x3c, 0x34, 0x885cc70, 's0', 'fp', 's5',
     args('s6', 's0', 's5', 's4', 's3', 'lbu $t3, 0x40($sp)', 0x8864a60, 'move $t0, $s7'), 0x886535c, 0)),
 ('draw N', 0x885cd68, 0x885ce18, None, """    addiu $v1, $zero, -1
    sw $v1, 0x3c($sp)
""" + draw('s1', 's0', 0x38, 0x30, 0x885ce18, 's2', 's7', 's5',
     args('s6', 's2', 's5', 's4', 's3', 'addiu $t3, $zero, 3', 0x8864a60, 'addiu $t0, $sp, 0x3c'), 0x886535c, 0)),
 ('draw B', 0x885d298, 0x885d338, None, draw('s2', 's1', 0x3c, 0x34, 0x885d338, 's0', 'fp', 's5',
     args('s6', 's0', 's5', 's4', 's3', 'addiu $t3, $zero, 4', 0x8864b98, 'move $t0, $s7'), 0x88655c4, 0)),
 ('measure', 0x885cf84, 0x885cfdc, None, f"""
    move $s0, $v0
loop:
    jal {GETCH}
    move $a0, $s2
    beqz $a0, exit
    move $s2, $v1
    addiu $v0, $zero, 1
    bne $s3, $v0, prop
    sltiu $v1, $a0, 0x80
    bnez $v1, prop
    nop
    b loop
    addu $s1, $s1, $s0
prop:
    jal 0x8864d2c
    move $a1, $s4
    b loop
    addu $s1, $s1, $v0
exit:
"""), ('measure B', 0x885d034, 0x885d08c, None, f"""
    move $s0, $v0
loop:
    jal {GETCH}
    move $a0, $s2
    beqz $a0, exit
    move $s2, $v1
    addiu $v0, $zero, 1
    bne $s3, $v0, prop
    sltiu $v1, $a0, 0x80
    bnez $v1, prop
    nop
    b loop
    addu $s1, $s1, $s0
prop:
    jal 0x8864f6c
    move $a1, $s4
    b loop
    addu $s1, $s1, $v0
exit:
"""),
 ('tree text', 0x887d198, 0x887d200, 0x02f62821, f"""
    jal {GETCH}
    addu $a0, $s7, $s6
    .word 0x10800061  # beqz $a0, 0x887d328 (end of the function)
    lw $ra, 0x2c($sp)
    subu $s6, $v1, $s7
    andi $s0, $a0, 0xffff
    addiu $v1, $sp, 0x3c
    addiu $v0, $zero, 0x20
clear:
    sb $zero, 0($v1)
    addiu $v0, $v0, -1
    bnez $v0, clear
    addiu $v1, $v1, 1
    addiu $v0, $zero, 0x6987"""),
 ('page quote', 0x88584e8, 0x8858538, None, """
    bnel $v1, $v0, last
    ori $v0, $zero, 0x8b87
    lui $a1, 0x890
    b sign
    addiu $a1, $a1, 0x3b28
last:
    bne $v1, $v0, raw
    addu $a0, $s3, $s1
    lui $a1, 0x890
    addiu $a1, $a1, 0x3b2c
sign:
    jal 0x8815180
    addu $a0, $s3, $s1
    b done
    addiu $s1, $s1, 2
raw:
    sb $v1, 0($a0)
    srl $v1, $v1, 8
    sb $v1, 1($a0)
    sltu $v1, $zero, $v1
    addu $s1, $s1, $v1
    addiu $s1, $s1, 1
done:"""),
 ('database page', 0x886f5bc, 0x886f608, 0x03d22821, f"""
loop:
    jal {GETCH}
    addu $a0, $fp, $s2
    .word 0x1080004a  # beqz $a0, 0x886f6f0 (end of the function)
    lw $ra, 0x2c($sp)
    subu $s2, $v1, $fp
    andi $s0, $a0, 0xffff
    .word 0x1000000c  # b 0x886f608 (player's name codes)
    addiu $v0, $zero, 0x6c87
tail:
    sltiu $v1, $s0, 0x80
    xori $v1, $v1, 1
    sll $v1, $v1, 1
    addu $s1, $s1, $v0
    b loop
    subu $s1, $s1, $v1"""),
 ('database page, advance', 0x886f6d0, 0x886f6f0, 0x02002021, """
    move $a0, $s0
    move $a1, $s3
    sltiu $a2, $s0, 0x80
    jal 0x885d0dc
    xori $a2, $a2, 1
    .word 0x1000ffbd  # b 0x886f5dc (tail)
    nop"""),
 ('deduction notes', 0x8884ee8, 0x8884f34, 0x02f22821, f"""
    jal {GETCH}
    addu $a0, $s7, $s2
    .word 0x10800044  # beqz $a0, 0x8885004 (end of the function)
    lw $ra, 0x2c($sp)
    subu $s2, $v1, $s7
    andi $s0, $a0, 0xffff
    .word 0x1000000c  # b 0x8884f34 (player's name codes)
    addiu $v0, $zero, 0x6c87"""),
]
W = [  # single words: address, old, new
 (0x885680c, 0x240a0001, 0x240a0002, 'page glyphs: raw x'),
 (0x88653dc, None, 0x00000000, 'space, metrics A'), (0x88653e0, None, 0x00000000, 'its delay slot'),
 (0x8865644, None, 0x00000000, 'space, metrics B'), (0x8865648, None, 0x00000000, 'its delay slot'),
 (0x8865194, None, 0x10000003, 'space, left trim: always skip the 0x20 case'), (0x886528c, None, 0x10000003, 'space, right trim'),
 (0x887d324, 0x26d60002, 0x00000000, 'tree text: GETCH already moved on'),
 (0x8885000, 0x26520002, 0x00000000, 'deduction notes: GETCH already moved on'), (0x886f654, 0x10000024, 0x1000ffd9, 'database page: straight back to the loop'), (0x886f6a8, 0x1000000f, 0x1000ffc4, 'the same'),
 (0x886f658, None, 0x24710000, 'database page: names are proportional'), (0x886f6ac, None, 0x24710000, 'the same'),
 # system dialogs (save, notice, network, minigame): language 1 = English instead of 0 = Japanese. The lui after each store repeated the register it already had
(0x881aee0, 0xac4040b4, 0x24030001, 'dialog language'), (0x881aee4, 0x3c020892, 0xac4340b4, 'its store'), (0x881bad4, 0xac603d28, 0x24040001, 'dialog language'), (0x881bad8, 0x3c030892, 0xac643d28, 'its store'), (0x8888fb4, 0xac40eb48, 0x24030001, 'dialog language'), (0x8888fb8, 0x3c0208b5, 0xac43eb48, 'its store'), (0x88891f0, 0xac40eb98, 0x24030001, 'dialog language'), (0x88891f4, 0x3c0208b5, 0xac43eb98, 'its store'),
 # name entry: 8 characters instead of 5, cells 16 px apart instead of 28, opens on the Latin page
 (0x8866b1c, 0x24040005, 0x24040008, 'surname length, options'), (0x8866bc8, 0x24040005, 0x24040008, 'given name length, options'),
 (0x8874e98, 0x2673001c, 0x26730010, 'cursor pitch'), (0x8874ea8, 0x2631001c, 0x26310010, 'letter pitch'), *[(a, 0x2631001c, 0x26310010, 'letter pitch, confirm windows') for a in (0x8875968, 0x8875af0, 0x8875c74)],
 (0x88740a4, 0xa060befa, 0x24080002, 'first page = 2 (Latin)'), (0x88740a8, 0x3c0308ad, 0xa068befa, 'selected tab (the lui was redundant)'), (0x88740b4, 0xa060bccc, 0xa068bccc, 'shown page'),
 (0x8864d80, None, 0x1000000d, 'space, width A: always skip the 0x20 case'), (0x8864fc0, None, 0x1000000d, 'space, width B'),
]
def word(e, a): return struct.unpack_from('<I', e, a - B + OFF)[0]
def apply(e):
    done = []; k = GETCH >> 2 & 0x3ffffff  # the cave must be dead code: static initialisers after .text count too
    assert not [i for i, w in enumerate(struct.unpack_from('<%dI' % ((len(e) - OFF) // 4), e, OFF)) if w >> 26 in (2, 3) and w & 0x3ffffff == k], 'cave has callers'
    for name, a, end, first, src in P:
        assert first is None or word(e, a) == first, (name, hex(word(e, a)))
        code = bytes(ks.asm('.set noreorder\n.set noat\n' + src + '\nnop', a)[0])[:-4]; assert len(code) <= end - a, (name, len(code) // 4, (end - a) // 4)
        code += bytes(end - a - len(code)); o = a - B + OFF; e[o:o + len(code)] = code; done.append((name, a, len(code)))
    for a, old, new, why in W:
        assert old is None or word(e, a) == old, (why, hex(word(e, a))); struct.pack_into('<I', e, a - B + OFF, new); done.append((why, a, 4))
    for i in range(80):  # letters typed on the Latin page: one-byte ASCII, so they are proportional like the rest of the text
        o = 0x8908590 + i * 3 - B + OFF; c = e[o:o + 2].decode('cp932'); n = ord(c) - 0xfee0 if 0xff01 <= ord(c) <= 0xff5e else 0x2d if c in '－\u2212' else 0
        if n: e[o:o + 2] = bytes([n, 0])
    for a, old, new in ((0x890505c, '風海', 'Kazami'), (0x89086b0, '＊', '_'), (0x890536c, '流行り神３', 'Hayarigami3'), (0x89051d4, '使用しない', 'Not Used'), (0x88fd418, '廊下', 'Hallway'), (0x890a354, '風海', 'Kazami')):  # surname default, blank in the name, title of a save
        o = a - B + OFF; old = old.encode('cp932'); assert e[o:o + len(old)] == old, hex(a); room = {'_': 4, 'Kazami': 8, 'Hallway': 8}.get(new, 12); e[o:o + room] = new.encode().ljust(room, b'\0')
    for a, old, new in ((0x88f398c, '新規作成', 'New Save'), (0x88f4930, '確認', 'OK'), (0x8901418, '確認', 'OK'), (0x8901ae8, '確認', 'OK')):  # UTF-8 strings of the system dialogs that eboot_text.py takes for noise
        o = a - B + OFF; old = old.encode('utf-8'); assert e[o:o + len(old) + 1] == old + b'\0', hex(a); e[o:o + len(old)] = new.encode().ljust(len(old), b'\0')
    return done
def late(e):
    """after eboot_import: a name one letter too long for its place goes into the unused end of a 50-byte help slot, and its pointer follows"""
    a, p = 0x890e6bc, 0x890a398; o = a - B + OFF; assert not any(e[o - 4:o + 12]) and word(e, p) == 0x890a36c; e[o:o + 9] = b'Kirisaki\0'; struct.pack_into('<I', e, p - B + OFF, a)
if __name__ == '__main__':
    e = bytearray(open('work/source/eboot/EBOOT.dec.bin', 'rb').read()); print(apply(e)); open('work/source/eboot/test.bin', 'wb').write(e)
