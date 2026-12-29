"""See one event in game: python tools/scene.py 20281 [walk steps]     Builds a preview, boots into the state 'select' (scenario select,
made with tools/to.py; remake it when the EBOOT changes) and starts the case there. Only case 0 is unlocked in that state.
Several shots (s:name) are also put together in work/ui/shots/_sheet.png. The preview image is work/emulator/scene_<instance>.iso; test.iso stays the normal build"""
import sys, os, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H)); os.environ['HG_SCENE'] = sys.argv[1]
import emu, build, walk, ppsspp_ctl as P, dbg
ISO = 'work/emulator/scene_%s.iso' % emu.INST; emu.stop(); build.main(ISO)  # own image per emulator: scenes can run side by side with HG_EMU=headless_2 ...
os.environ['HG_STATE'] = os.path.join(dbg.ST, 'select.ppst'); emu.start(ISO); time.sleep(3)
ws = P.connect(10); walk.run(ws, ['w1', 'circle', 'w2.5'] + sys.argv[2:]); n = [s[2:] for s in sys.argv[2:] if s.startswith('s:')]
if len(n) > 1: walk.sheet(n, 'work/ui/shots/_sheet_%s.png' % sys.argv[1])
print('crashes:', open('work/emulator/headless/%s.log' % emu.INST, 'rb').read().count(b'SIGSEGV'))
