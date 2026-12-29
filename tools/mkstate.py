"""Build, boot from scratch and save the state 'select' (scenario select after the prologue) used by tools/scene.py. About 45 s.
python tools/mkstate.py [image name]: another image (a scene_ preview, whose changed START.DAT an old state would hide) and its own state
of the same name."""
import sys, os, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H))
import emu, build, go, to, walk, dbg, ppsspp_ctl as P
NAME = sys.argv[1] if len(sys.argv) > 1 else 'select'
if NAME != 'select': go.ISO = 'work/emulator/%s.iso' % NAME
emu.stop(); build.main(go.ISO); ws = go.boot(go.ISO); walk.run(ws, 'x3:cross w2 x5:circle w1 circle w1 circle w1 circle w1'.split()); to.name(ws)
for i in range(2): walk.tap(ws, 'start', 1.2); print('yes', to.yes(ws)); time.sleep(1.5)
from PIL import Image, ImageChops, ImageStat
def there():
    """the heading of the case menu is on screen (compared with work/ui/select_reference.png)"""
    P.shot(ws, 'work/ui/shots/select.png'); b = (70, 60, 412, 90); a, r = (Image.open(p).convert('RGB').crop(b) for p in ('work/ui/shots/select.png', 'work/ui/select_reference.png')); return max(ImageStat.Stat(ImageChops.difference(a, r)).mean) < 6
for i in range(40):
    if there(): break
    walk.tap(ws, 'circle', 1.2)
else: sys.exit('the case menu did not come up: see work/ui/shots/select.png')
time.sleep(1); assert there(); print(ws.call('game.state.save', path=os.path.join(dbg.ST, NAME + '.ppst')))
