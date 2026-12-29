"""Let the game play itself: taps through a case from the scenario select, picks choices at random (seeded) and watches for trouble.
python tools/play.py [--state NAME] [--min 10] [--seed 1] [--iso work/output/test.iso]      run in the background, one HG_EMU instance per run
Every 10 s: screenshot work/ui/shots/play_<instance>_NNN.png and a log line. Stops at a crash or when the picture has not changed for 90 s;
saves the state play_<instance> every minute, so a run can go on from there."""
import sys, os, time, random, hashlib; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H))
import emu, walk, dbg, ppsspp_ctl as P
A = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
st = A('--state', 'select'); T = float(A('--min', '10')) * 60; random.seed(int(A('--seed', '1'))); os.environ['HG_STATE'] = os.path.join(dbg.ST, st + '.ppst'); I = emu.INST; log = 'work/emulator/headless/%s.log' % I
import shutil; iso = 'work/emulator/play_%s.iso' % I; shutil.copyfile(A('--iso', 'work/output/test.iso'), iso)  # own copy: the build can go on
emu.start(iso); time.sleep(3); ws = P.connect(10); walk.run(ws, ['w1', 'circle', 'w2.5'] if st == 'select' else ['w1'])
t = last = saved = time.time(); n = 0; old = None; since = t
while time.time() - t < T:
    for _ in range(10): walk.tap(ws, 'circle', .03)
    stuck = time.time() - since
    if stuck > 15: [walk.tap(ws, random.choice(['up', 'down', 'left', 'right', 'circle', 'cross', 'cross']), .1) for _ in range(4)]
    elif random.random() < .5: walk.tap(ws, random.choice(['up', 'down']), .04)
    if random.random() < .04: walk.tap(ws, 'cross', .1); walk.tap(ws, 'up', .1); walk.tap(ws, 'circle', .1)  # leave the deduction board, a list or a menu
    if time.time() - last > 10:
        last = time.time(); n += 1; p = 'work/ui/shots/play_%s_%03d.png' % (I, n); P.shot(ws, p); h = hashlib.md5(open(p, 'rb').read()).hexdigest()
        if h != old: old, since = h, last
        crash = open(log, 'rb').read().count(b'SIGSEGV'); print('%4d s  shot %d%s%s' % (last - t, n, '  same picture %d s' % (last - since) if last > since else '', '  CRASH' if crash else ''), flush=True)
        if crash or last - since > 90: break
    if time.time() - saved > 60: saved = time.time(); ws.call('game.state.save', path=os.path.join(dbg.ST, 'play_%s.ppst' % I))
ws.call('game.state.save', path=os.path.join(dbg.ST, 'play_%s.ppst' % I)); print('end after %d s' % (time.time() - t)); emu.stop()
