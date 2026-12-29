"""python tools/trace.py <addr>[:reg=len,...] ... [--n N]   stop at each address N times, print a0-a3 t0-t3 v0 ra and memory at the given registers
(read while the CPU is stopped). Always removes its breakpoints and resumes."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ppsspp_ctl as P, dbg
def trace(ws, spec, n=2, timeout=2):
    a = int(spec.split(':')[0], 16); mem = [m.split('=') for m in spec.split(':')[1].split(',')] if ':' in spec else []
    def show(w, r):
        print(hex(a), ' '.join('%s=%x' % (k, r[k]) for k in ('a0', 'a1', 'a2', 'a3', 't0', 't1', 't2', 't3', 'v0', 's0', 'ra')))
        for g, l in mem:
            q = ws.call('memory.read', address=r[g], size=int(l)); import base64
            print('   ', g, base64.b64decode(q['base64']).hex(' ') if 'base64' in q else q)
    ws.call('cpu.breakpoint.add', address=a)
    try: h = dbg.hits(ws, n, show, timeout)
    finally: ws.call('cpu.breakpoint.remove', address=a); ws.send({'event': 'cpu.resume'})
    if not h: print(hex(a), 'not hit')
if __name__ == '__main__':
    A = sys.argv[1:]; n = int(A[A.index('--n') + 1]) if '--n' in A else 2; A = A[:A.index('--n')] if '--n' in A else A
    for s in A: ws = P.connect(5); trace(ws, s, n); ws.close()
