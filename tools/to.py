"""Walk by watching memory instead of counting presses.  python tools/to.py name|case0 [walk steps]
name  = from the prologue to the surname screen    case0 = accept both names and go on to case 0"""
import sys, os, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H))
import ppsspp_ctl as P, walk, dbg
def until(ws, key, cond, limit=50, wait=.1):
    t = time.time(); n = 0
    while time.time() - t < limit and not cond(): walk.tap(ws, key, wait); n += 1
    print(key, 'x%d' % n, '%.0fs' % (time.time() - t), 'reached' if cond() else 'NOT REACHED'); return n
def name(ws): until(ws, 'circle', lambda: dbg.read(ws, 0x8acbcd0, 2) == b'\x08\0'); time.sleep(.8)  # length limit, set when the screen opens
def I(ws, a, n=4): return int.from_bytes(dbg.read(ws, a, n), 'little')
def yes(ws):
    """accept an open yes/no window (object at *0x8a8ac74, selection +0x16: 1 = Yes); taps repeat at speed, so look before accepting"""
    for _ in range(20):
        p = I(ws, 0x8a8ac74)
        if p and I(ws, I(ws, p + 4) + 0x16, 2) == 1: walk.tap(ws, 'circle', .3); return True
        walk.tap(ws, 'left', .15)
    return False
if __name__ == '__main__':
    ws = P.connect(10); name(ws)
    if sys.argv[1] == 'case0':
        for i in range(2): walk.tap(ws, 'start', 1.2); print('yes', yes(ws)); time.sleep(1.5)
    n = [s[2:] for s in sys.argv[2:] if s.startswith('s:')]; walk.run(ws, sys.argv[2:])
    if len(n) > 1: walk.sheet(n, 'work/ui/shots/_sheet.png')
