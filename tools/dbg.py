"""Debugger helpers for the running emulator (import, or: python tools/dbg.py save NAME | load NAME | ram out.bin | speed PCT | membp ADDR SIZE r|w [n] | bp ADDR [n])"""
import sys, os, base64, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ppsspp_ctl as P
ST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', 'emulator', 'states')
def read(ws, a, n):
    out = b''
    while n: k = min(n, 1 << 20); out += base64.b64decode(ws.call('memory.read', address=a, size=k)['base64']); a += k; n -= k
    return out
def write(ws, a, d): return ws.call('memory.write', address=a, base64=base64.b64encode(d).decode())
def regs(ws):
    c = ws.call('cpu.getAllRegs')['categories'][0]; return dict(zip(c['registerNames'], c['uintValues']))
def hits(ws, n, fn=None, timeout=8):
    """collect n breakpoint stops: [(pc, regs)]"""
    R = []
    for _ in range(n):
        e = P.wait_event(ws, 'cpu.stepping', timeout)
        if not e: break
        r = regs(ws); R.append((e.get('pc'), r)); fn and fn(ws, r); ws.send({'event': 'cpu.resume'}); P.wait_event(ws, 'cpu.resume')
    return R
def bt(ws):
    t = [x for x in ws.call('hle.thread.list')['threads'] if x.get('isCurrent')][0]; return [(hex(f['entry']), hex(f['pc'])) for f in ws.call('hle.backtrace', thread=t['id']).get('frames', [])]
if __name__ == '__main__':
    ws = P.connect(5); c, a = sys.argv[1], sys.argv[2:]
    if c in ('save', 'load'): print(ws.call('game.state.' + c, path=os.path.join(ST, a[0] + '.ppst')))
    elif c == 'ram': open(a[0], 'wb').write(read(ws, 0x08800000, 0x1800000))
    elif c == 'speed': print(ws.call('game.speed.set', speed=int(a[0])))
    elif c in ('membp', 'bp'):
        ad = int(a[0], 16); n = int(a[-1]) if len(a) > (2 if c == 'membp' else 1) + (c == 'membp') else 6
        if c == 'membp': ws.call('memory.breakpoint.add', address=ad, size=int(a[1], 16), enabled=True, read='r' in a[2], write='w' in a[2])
        else: ws.call('cpu.breakpoint.add', address=ad)
        try:
            for pc, r in hits(ws, n, lambda w, r: print(bt(w))): print('%x' % pc, {k: '%x' % v for k, v in r.items() if k in ('a0', 'a1', 'a2', 'a3', 't0', 'ra', 'v0', 's0')})
        finally:
            if c == 'membp': ws.call('memory.breakpoint.remove', address=ad, size=int(a[1], 16))
            else: ws.call('cpu.breakpoint.remove', address=ad)
            ws.send({'event': 'cpu.resume'})
