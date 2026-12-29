"""Prepare a fresh clone.  python tools/setup.py [decrypted EBOOT]
Needs the Japanese image '*(Japan)*.iso' in the project folder and, the first time, the decrypted program (see below).
Unpacks the disc to work/source, exports the Japanese text there (it stays on your computer), and copies the English *.en.json files
to the *.json files that the other tools read. Existing *.json files are kept.
The decrypted program: in the developer tools of PPSSPP turn on the option to dump the decrypted EBOOT.BIN, start the
Japanese game once and take PSP/SYSTEM/DUMP/ULJS00204_EBOOT.BIN from the PPSSPP memory stick folder."""
import glob, hashlib, os, shutil, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H))
import isolib
ISO_SHA1 = '3af9ab0442d7c4c2b0956eb2b920f66cafedb79d'; EBOOT_SHA1 = '4e73e291c9f373a1a4598e4be7215a90b2a279e5'
def sha1(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()
def run(*a): print('>', *a); subprocess.run([sys.executable, *a], check=True, env=dict(os.environ, PYTHONUTF8='1'))
if __name__ == '__main__':
    iso = glob.glob('*(Japan)*.iso'); iso or sys.exit('put the Japanese image here first; its name must contain (Japan) and end in .iso')
    if sha1(iso[0]) != ISO_SHA1: sys.exit('%s is not the supported image (SHA-1 %s)' % (iso[0], ISO_SHA1))
    dec = 'work/source/eboot/EBOOT.dec.bin'; os.makedirs(os.path.dirname(dec), exist_ok=True); os.makedirs('work/source/text', exist_ok=True); os.makedirs('work/output', exist_ok=True); os.makedirs('work/art/en', exist_ok=True)
    src = sys.argv[1] if len(sys.argv) > 1 else dec
    if not os.path.exists(src): sys.exit('the decrypted program is missing.\n' + __doc__)
    if sha1(src) != EBOOT_SHA1: sys.exit('%s is not the decrypted program of ULJS-00204 1.01 (SHA-1 %s)' % (src, EBOOT_SHA1))
    if src != dec: shutil.copyfile(src, dec)
    with open(iso[0], 'rb') as f: R = isolib.records(f)
    with open('work/source/iso_files.tsv', 'w', encoding='utf-8', newline='\n') as f: f.writelines('%d\t%d\t%s\n' % (l, s, p) for p, (_, l, s) in sorted(R.items(), key=lambda x: x[1][1]))
    run('tools/nispack.py', 'unpack', iso[0], 'work/source/iso_files.tsv', 'work/source/unpacked')
    run('tools/story.py', 'export'); run('tools/containers.py', 'export'); run('tools/eboot_text.py', 'work/source/text/eboot.json')
    for p in sorted(glob.glob('work/translation/en/*.en.json')):
        q = p[:-8] + '.json'
        if not os.path.exists(q): shutil.copyfile(p, q)
    run('tools/art.py', 'board')
    print('ready: python tools/build.py')
