"""Shows every translated picture in the game: python tools/pictures.py OUTDIR      (builds nothing; needs HG_SCENE=gallery build.py work/emulator/scene_<instance>.iso first)
Takes a screenshot every 0.3 s of the 1.1 s per picture and keeps each picture once, named after it, with how far it is from the drawing (10 to 13 is normal: the game shows everything a little brighter)."""
import sys, os, time, glob; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H))
import emu, dbg, walk, numpy as np, ppsspp_ctl as P; from PIL import Image
out = sys.argv[1]; os.makedirs(out, exist_ok=True); os.environ['HG_STATE'] = os.path.join(dbg.ST, 'select.ppst'); N = sorted(os.path.basename(p)[:-4] for p in glob.glob('work/art/en/*.png'))
os.environ['HG_SPEED'] = '100'; emu.start('work/emulator/scene_%s.iso' % emu.INST); time.sleep(3); ws = P.connect(10); walk.run(ws, ['circle']); t = time.time(); F = []
while time.time() - t < float(os.environ.get('HG_SEC', len(N) * 1.12 + 12)): p = '%s/_%03d.png' % (out, len(F)); P.shot(ws, p); F.append(p); time.sleep(.25)
emu.stop(); G = lambda im: np.asarray(im.convert('L').resize((120, im.height * 120 // im.width), Image.BOX)).astype(float); A = np.stack([G(Image.open(p)) for p in F])
for n in N:
    w = G(Image.open('work/art/en/%s.png' % n)); h = len(w); E = np.stack([np.abs(A[:, y:y + h] - w).mean((1, 2)) for y in range(0, A.shape[1] - h + 1)], 1); i, y = np.unravel_index(E.argmin(), E.shape)
    Image.open(F[i]).save('%s/%s.png' % (out, n)); print('%-7s difference %5.1f  y %d  shot %d%s' % (n, E.min(), y * 4, i, '' if E.min() < 14 else '  NOT SEEN'))
if '--keep' not in sys.argv: [os.remove(p) for p in F]
