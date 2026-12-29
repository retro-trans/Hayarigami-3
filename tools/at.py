"""Run walk steps from a saved state: python tools/at.py <state> <steps...>     (state = file name in work/emulator/states without .ppst; image work/output/test.iso, or HG_ISO; HG_WAIT=15 when the disk is busy)"""
import sys, os, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H))
import emu, walk, dbg, ppsspp_ctl as P
os.environ['HG_STATE'] = os.path.join(dbg.ST, sys.argv[1] + '.ppst'); emu.start(os.environ.get('HG_ISO', 'work/output/test.iso')); time.sleep(float(os.environ.get('HG_WAIT', 3))); ws = P.connect(10); walk.run(ws, ['w1'] + sys.argv[2:]); n = [s[2:] for s in sys.argv[2:] if s.startswith('s:')]
if len(n) > 1: walk.sheet(n, 'work/ui/shots/_sheet_at.png')
emu.stop()
