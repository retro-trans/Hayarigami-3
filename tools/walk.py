"""Input scripts. python tools/walk.py <steps> with steps like: cross circle down w1.5 s:name (shot to work/ui/shots/name.png)
x5:cross repeats. Prints nothing else."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ppsspp_ctl as P
def tap(ws, k, w=.12):
    ws.call('input.buttons.send', buttons={k: True}); time.sleep(.05); ws.call('input.buttons.send', buttons={k: False}); time.sleep(w)
def run(ws, steps, d='work/ui/shots/'):
    os.makedirs(d, exist_ok=True)
    for s in steps:
        if s[0] == 'w' and s[1:].replace('.', '').isdigit(): time.sleep(float(s[1:]))
        elif s[0] == 'v' and s[1:].isdigit(): ws.call('game.speed.set', speed=int(s[1:]))  # v100 = real speed: menus do not repeat a tap
        elif s.startswith('t:'): ws.call('input.buttons.send', buttons={s[2:]: True}); time.sleep(.018); ws.call('input.buttons.send', buttons={s[2:]: False}); time.sleep(.4)  # one frame: moves a menu one entry at v100
        elif s.startswith('s:'): P.shot(ws, d + s[2:] + '.png')
        elif s[0] == 'x' and ':' in s: [tap(ws, s.split(':')[1]) for _ in range(int(s[1:].split(':')[0]))]
        elif s == 'yes': import to; print('yes', to.yes(ws)); time.sleep(1.5)  # accept an open yes/no window
        elif s.startswith('save:'): import dbg; ws.call('game.state.save', path=os.path.join(dbg.ST, s[5:] + '.ppst')); time.sleep(1)
        else: tap(ws, s)
def sheet(names, out, cols=3, d='work/ui/shots/'):
    from PIL import Image
    im = [Image.open(d + n + '.png').convert('RGB') for n in names]; W, H = im[0].size
    S = Image.new('RGB', (W * cols, (len(im) + cols - 1) // cols * H)); [S.paste(x, (i % cols * W, i // cols * H)) for i, x in enumerate(im)]; S.save(out)
if __name__ == '__main__':
    ws = P.connect(10); run(ws, sys.argv[1:]); n = [s[2:] for s in sys.argv[1:] if s.startswith('s:')]
    if len(n) > 1: sheet(n, 'work/ui/shots/_sheet.png')
