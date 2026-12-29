"""Plays from a cold boot like a person would: new game, prologue, then on until the case menu comes back (a case was finished) or the time is up.
HG_EMU=headless_10 python tools/natural.py IMAGE OUTDIR --min 40 --seed 1 [--state NAME]     (--state: go on from a state of the same image)
Every picture whose layout is new goes to OUTDIR; a state nat_<instance> is kept every minute. Prints a line every 30 s."""
import sys, os, time, random; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H))
import emu, go, walk, dbg, to, numpy as np, ppsspp_ctl as P; from PIL import Image
A = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
iso, out = sys.argv[1:3]; T = float(A('--min', '40')) * 60; random.seed(int(A('--seed', '1'))); I = emu.INST; log = 'work/emulator/headless/%s.log' % I; os.makedirs(out, exist_ok=True); N = 0; seen = []; board = False; bref = None
ref = np.asarray(Image.open('work/ui/select_reference.png').convert('L').crop((70, 60, 412, 90))).astype(float)
bref = np.asarray(Image.open('work/ui/board_reference.png')).astype(float)
def shot(name=None):
    p = '%s/%s.png' % (out, name or '_now'); P.shot(ws, p); return p
def grab():
    """screenshot; kept when its layout was not seen yet. Returns True at the case menu"""
    global N; p = shot(); g = Image.open(p).convert('L'); s = np.asarray(g.resize((24, 14), Image.BOX)).astype(float)
    if all(np.abs(s - q).mean() > 9 for q in seen): seen.append(s); N += 1; os.replace(p, '%s/%s_%04d.png' % (out, I, N)); 
    global board; board = np.abs(np.asarray(g.crop((0, 0, 64, 13))).astype(float) - bref).mean() < 8
    return np.abs(np.asarray(g.crop((70, 60, 412, 90))).astype(float) - ref).mean() < 6
def save(n): ws.call('game.state.save', path=os.path.join(dbg.ST, n + '.ppst'))
st = A('--state', None)
if st: os.environ['HG_STATE'] = os.path.join(dbg.ST, st + '.ppst'); emu.start(iso); time.sleep(3); ws = P.connect(10)
else:
    ws = go.boot(iso); shot('boot_1'); walk.run(ws, 'x3:cross w2'.split()); shot('boot_2'); walk.run(ws, 'x5:circle w1 circle w1 circle w1 circle w1'.split()); shot('boot_3'); to.name(ws); shot('boot_4')
    for i in range(2): walk.tap(ws, 'start', 1.2); shot('boot_%d' % (5 + i)); print('name accepted', to.yes(ws), flush=True); time.sleep(1.5)
t = said = saved = moved = time.time(); prev = None; left = st is not None and not grab()
while time.time() - t < T:
    for _ in range(6): walk.tap(ws, 'circle', .02)
    at = grab(); now = time.time(); h = seen and Image.open('%s/_now.png' % out).tobytes() if os.path.exists('%s/_now.png' % out) else None
    if h != prev: prev, moved = h, now
    if at:
        if left and now - t > 60: time.sleep(1.5); shot('menu_after_case'); save('nat_%s_done' % I); print('CASE MENU after %d s' % (now - t), flush=True); break
    elif now - t > 90: left = True
    if board:  # deduction board: square = slot mode, a keyword for every slot (the first entry means blank), triangle = done, Yes
        shot('board_%d_a' % (now - t)); walk.run(ws, ['v100', 't:square', 'w.6'])
        for _ in range(14): walk.run(ws, ['t:circle', 'w.6'] + ['t:down'] * random.randint(1, 3) + ['t:circle', 'w.6', 't:rtrigger', 'w.4'])
        shot('board_%d_b' % (now - t)); walk.run(ws, ['t:triangle', 'w1.5']); shot('board_%d_c' % (now - t)); print('board filled, yes:', to.yes(ws), flush=True); walk.run(ws, ['w1.5']); shot('board_%d_d' % (now - t)); walk.run(ws, ['v600']); moved = now
    if now - moved > 12: [walk.tap(ws, random.choice(['up', 'down', 'left', 'right', 'circle', 'cross', 'cross']), .1) for _ in range(4)]
    elif random.random() < .4: walk.tap(ws, random.choice(['up', 'down']), .04)
    if random.random() < .04: walk.tap(ws, 'cross', .1); walk.tap(ws, 'up', .1); walk.tap(ws, 'circle', .1)
    if now - said > 30:
        said = now; c = open(log, 'rb').read().count(b'SIGSEGV'); print('%5d s  %d layouts%s' % (now - t, N, '  CRASH' if c else ''), flush=True)
        if c or now - moved > 120: shot('stopped'); break
    if now - saved > 60: saved = now; save('nat_%s' % I)
save('nat_%s' % I); print('end after %d s, %d layouts' % (time.time() - t, N)); emu.stop()
