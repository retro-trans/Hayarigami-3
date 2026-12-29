"""English EBOOT strings, written over the Japanese ones (same address, so no pointer changes).  work/translation/en/eboot.json {"eboot:<vaddr>": english}
Room of a string = distance to the next string or data; the last byte stays NUL. python tools/eboot_import.py lists problems."""
import sys, os, json, re; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import font
R = os.path.dirname(H); B, OFF = 0x08804000, 0x54
def apply(e, T, report=print):
    src = {r['id']: r for r in json.load(open(R + '/work/source/text/eboot.json', encoding='utf-8'))}; n = 0
    for id, en in T.items():
        r = src[id]; a = int(id.split(':')[1], 16) - B + OFF; b = b'' if r.get('utf8') else font.enc(en).encode('cp932'); pre = 1 + max([k for k, ch in enumerate(r['jp']) if ch in '\x80\uf8f0\uf8f1\uf8f2\uf8f3'], default=-1)  # colours or numbers stored right before the text
        b = r['jp'][:pre].encode('cp932') + b if not r.get('utf8') else en.encode('utf-8')  # system dialogs are UTF-8
        old = r['jp'].encode('utf-8' if r.get('utf8') else 'cp932'); assert e[a:a + len(old)] == old, id
        r['room'] = 50 if r['room'] > 56 and r['bytes'] <= 50 else r['room']  # help text: 50-byte slots, empty slots follow
        if len(b) > r['room'] - 1: report(id, 'too long: %d of %d' % (len(b), r['room'] - 1), en); continue
        if re.findall('%[0-9]*[sd]', r['jp']) != re.findall('%[0-9]*[sd]', en): report(id, 'format codes differ', en); continue
        e[a:a + r['room']] = b + bytes(r['room'] - len(b)); n += 1
    return n
if __name__ == '__main__':
    p = R + '/work/translation/en/eboot.json'; T = json.load(open(p, encoding='utf-8')); print(apply(bytearray(open(R + '/work/source/eboot/EBOOT.dec.bin', 'rb').read()), T), 'of', len(T))
