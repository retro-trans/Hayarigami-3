"""One command: stop this project's emulator, build work/output/test.iso, boot it muted and headless, walk to the prologue, then run
walk.py steps.  python tools/go.py [walk steps ...]"""
import sys, os, subprocess, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H))
import emu, build, walk, ppsspp_ctl as P
ISO = 'work/output/test.iso'
def boot(iso=ISO):
    emu.start(iso); t = time.time(); log = 'work/emulator/headless/%s.log' % emu.INST
    while time.time() - t < 60 and b'09_Story.did' not in open(log, 'rb').read(): time.sleep(.3)  # printed when the system data is read
    time.sleep(2); return P.connect(10)
if __name__ == '__main__':
    emu.stop(); build.main(ISO); ws = boot()
    walk.run(ws, 'x3:cross w2 x5:circle w1 circle w1 circle w1 circle w1'.split() + sys.argv[1:]); n = [s[2:] for s in sys.argv[1:] if s.startswith('s:')]
    if len(n) > 1: walk.sheet(n, 'work/ui/shots/_sheet.png')
    print('crashes:', open('work/emulator/headless/%s.log' % emu.INST, 'rb').read().count(b'SIGSEGV'))
