"""Menu tour from a cold boot at normal speed: HG_EMU=headless_7 python tools/tour.py IMAGE OUTDIR step step ...     (steps as in walk.py; s:name takes a shot into OUTDIR)
Prints the shots; makes OUTDIR/_sheet.png"""
import sys, os, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H))
import emu, go, walk
iso, out = sys.argv[1:3]; out = out.rstrip('/') + '/'; ws = go.boot(iso); walk.run(ws, ['v100'] + sys.argv[3:], out); n = [s[2:] for s in sys.argv[3:] if s.startswith('s:')]; walk.sheet(n, out + '_sheet.png', 3, out); emu.stop()
