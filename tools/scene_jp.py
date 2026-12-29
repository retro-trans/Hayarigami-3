"""The same preview as scene.py with the unpatched Japanese game, to tell our bugs from the game's own behaviour.
python tools/scene_jp.py 29048 [walk steps]     boots from scratch (about 45 s); shots go to work/ui/shots/jp_*.png as named in the steps"""
import sys, os, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H)); os.environ['HG_SCENE'] = sys.argv[1]
import emu, build, isolib, go, to, walk
c = '0' + str({2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 8: 8, 9: 9}[int(sys.argv[1]) // 10000]); out = 'work/emulator/scene_jp_%s.iso' % emu.INST; emu.stop()
with open(build.ISO, 'rb') as f: rec = {k.rsplit('/', 1)[1]: k for k in isolib.records(f) if 'UPDATE' not in k}
p = rec['DATA%s.DAT' % c]; d = open('work/source/unpacked/DATA%s.DAT/%s_Story.dat' % (c, c), 'rb').read()
files = {p: isolib.pack(build.disc(p), {c + '_Story.dat': build.scene(d, c, out)}), '/PSP_GAME/SYSDIR/EBOOT.BIN': open('work/source/eboot/EBOOT.dec.bin', 'rb').read()}
isolib.patch(build.ISO, out, files); ws = go.boot(out); walk.run(ws, 'x3:cross w2 x5:circle w1 circle w1 circle w1 circle w1'.split())
to.until(ws, 'circle', lambda: to.dbg.read(ws, 0x8acbcd0, 2) == b'\x05\0'); time.sleep(.8)
for i in range(2): walk.tap(ws, 'start', 1.2); print('yes', to.yes(ws)); time.sleep(1.5)
walk.run(ws, 'x10:circle w1.5 circle w2.5'.split() + sys.argv[2:]); n = [s[2:] for s in sys.argv[2:] if s.startswith('s:')]
if len(n) > 1: walk.sheet(n, 'work/ui/shots/_sheet_jp.png')
