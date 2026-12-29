"""Build the English ISO.  python tools/build.py [out.iso]   (default work/output/test.iso)
Reads work/translation/en/*.json, never writes to the source ISO. Prints problems and coverage."""
import struct, sys, os, glob, json, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); R = os.path.dirname(H); os.chdir(R)
import story, font, patch_code, isolib, containers, eboot_import, gfx, art, plates
EN = 'work/translation/en/'; ISO = glob.glob('*(Japan)*.iso')[0]
def load(n): return json.load(open(EN + n, encoding='utf-8')) if os.path.exists(EN + n) else {}
def disc(p):
    with open(ISO, 'rb') as f: return isolib.read(f, isolib.records(f)[p])
def gallery(d):
    """test builds only: HG_SCENE=gallery makes Case 0 open with every translated picture, 1.1 s each at normal speed, shown by the game's own commands"""
    import storylib as S, struct, glob; ev = S.parse(d); it = ev[0][1] if ev[0][0] == 20001 else [i for k, i in ev if k == 20001][0]; op = lambda n, *v: ('op', n, struct.pack('<%dH' % len(v), *v))
    k = [q for q, x in enumerate(it) if x[0] == 'op' and x[1] == 0x2bd][0]; P_ = [i for q, i in ev if q == 20401][0]; new = [x for x in it[:k] if x[1] < 0x386 and x[1] not in (0x191, 0x193, 0x133, 0xc9)] + list(P_[1:[q for q, x in enumerate(P_) if x[0] == 't'][0] - 1])  # the setup of an ordinary scene; new = [x if len(x) == len(it[0]) else x + tuple(it[0][len(x):]) for x in new]
    for n in sorted(os.path.basename(p)[:-4] for p in glob.glob('work/art/en/*.png')):
        v = int(n[2:])
        new += ([op(0x89c, 0, 0, 0, 3), op(0x191, v, 0), op(0x193, 0x8080, 0x8080, 0, 0)] if n[:2] == 'bg' else [op(0x191, 10, 0), op(0x89c, 0, 0, 0, 3), op(0x899, v, 3), op(0x89a, 3), op(0x89b, 0, 0 if v == 7100 else 32, 15000, 0, 3), op(0x89c, 0x8080, 0x8080, 0, 3)]) + [op(0xc9, 66)]
    new = [x if len(x) == len(it[0]) else x + tuple(it[0][len(x):]) for x in new]; it[:] = new + [op(0xc9, 120) if len(it[0]) == 3 else op(0xc9, 120) + tuple(it[0][3:])] + list(P_[1:]); return S.build(ev)
def scene(d, c, out):
    """test builds only: HG_SCENE=20281 makes that case start at the event (its first event becomes a jump, opcode 0065)"""
    if os.environ.get('HG_SCENE') == 'gallery': return gallery(d) if c == '02' and 'scene_' in out else d
    e = int(os.environ.get('HG_SCENE', 0)); first = {'02': 20001, '03': 30001, '04': 40001, '05': 50001, '06': 60001, '08': 80001, '09': 90001}
    cr = e == 6001 and c == os.environ.get('HG_CASE')  # HG_CASE=06 HG_SCENE=6001: staff credits
    if not e or c not in first or 'scene_' not in out or not (cr or first[c] // 10000 == e // 10000): return d
    import storylib as S, struct; ev = S.parse(d); assert cr or e in [i for i, _ in ev], 'no such event'
    for i, items in ev:
        if i == first[c]: J = [x for _, it in ev for x in it if x[0] == 'op' and x[1] == 0x65][0]; items[:] = [x for x in items if x[0] == 'op' and x[1] in (1, 0x7d7, 0x7d8, 0x7dc)] + [J[:2] + (struct.pack('<I', e),) + tuple(J[3:]), items[-1]]  # 07d8 loads the deduction data
    print('SCENE PREVIEW: case', c, 'starts at', e); return S.build(ev)
def swap(files, rec, out):
    """test builds only: HG_CASE=03 puts that case in the place of case 0, so that every case can be played without unlocking it"""
    c = os.environ.get('HG_CASE')
    if not c or 'scene_' not in out: return
    import storylib as S; from nispack import entries
    b = files[rec['DATA%s.DAT' % c]]; n, o, z, _ = [e for e in entries(b) if e[0].endswith('Story.dat')][0]; ev = S.parse(b[o:o + z]); f = int(c) * 10000 + 1
    b = bytearray(isolib.pack(b, {n: S.build([(20001, [i for k, i in ev if k == f][0])] + list(ev))}))
    for k in range(struct.unpack_from('<I', b, 12)[0]):
        if b[16 + k * 44:19 + k * 44] == c.encode() + b'_': b[16 + k * 44:18 + k * 44] = b'02'
    files[rec['DATA02.DAT']] = bytes(b).ljust(len(disc(rec['DATA02.DAT'])) + 4096, b'\0');  # as in test.iso, the file must move to the end of the image: saved states know its place
    print('CASE PREVIEW: case', c, 'in the place of case 0')
def main(out):
    t = time.time(); files = {}; bad = []; tot = {}
    with open(ISO, 'rb') as f: rec = {k.rsplit('/', 1)[1]: k for k in isolib.records(f) if 'UPDATE' not in k}
    e = bytearray(open('work/source/eboot/EBOOT.dec.bin', 'rb').read()); patch_code.apply(e); ui = eboot_import.apply(e, load('eboot.json'), lambda *a: bad.append(a)); patch_code.late(e)
    arch = containers.build(); arch['START.DAT'].update(font.build())
    DB = load('occult.json')
    for a, m in list(gfx.build(DB).items()) + list(plates.build().items()) + list(art.build().items()): arch.setdefault(a, {}).update(m)
    DB = dict(DB, **{k + '.pop': v for k, v in load('popup.json').items()})
    for c in story.CASES:
        T = load('story_%s.json' % c)
        if not T and not DB: tot[c] = (0, len(json.load(open('work/source/text/story_%s.json' % c, encoding='utf-8')))); continue
        d, st = story.translate(c, T, lambda r, m: bad.append((r, m)), load('story_ops.json'), DB); tot[c] = (st['done'], st['rows'])
        d = story.credits(d) if c == '01' else d; d = scene(d, c, out); a, n = ('START.DAT', 'story.dat') if c == '01' else ('DATA%s.DAT' % c, '%s_Story.dat' % c); arch.setdefault(a, {})[n] = d
    for a, m in arch.items(): files[rec[a]] = isolib.pack(disc(rec[a]), m)
    files['/PSP_GAME/SYSDIR/EBOOT.BIN'] = bytes(e)
    sfo = bytearray(disc('/PSP_GAME/PARAM.SFO')); old = '流行り神３'.encode(); o = sfo.index(old); sfo[o:o + 15] = b'Hayarigami 3'.ljust(15, b'\0'); files['/PSP_GAME/PARAM.SFO'] = bytes(sfo)  # name in the console menu
    swap(files, rec, out); isolib.patch(ISO, out, files, reuse=out.endswith('test.iso') or 'scene_' in out)
    for b in bad: print('PROBLEM', *b)
    print('ui strings', ui, '| story rows', ' '.join('%s:%d/%d' % (c, *v) for c, v in tot.items()), '| %.1fs' % (time.time() - t), '|', out)
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else 'work/output/test.iso')
