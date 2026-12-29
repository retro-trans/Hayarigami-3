"""Adds many screenshots to a playtest gallery in one go:  py -3.11 tools/archive.py RUN BUILD < list      with lines  image|stage|screen|route[|bug|result|note]
(calls gallery.py of the playtest skill once per picture, one after the other)"""
import sys, subprocess, os
G = os.path.expanduser('~/.claude/skills/playtest-retro-trans-game/scripts/gallery.py'); run, build = sys.argv[1:3]; n = 0
for l in sys.stdin.buffer.read().decode('utf-8').splitlines():
    if not l.strip(): continue
    f = l.split('|'); a = [f[0], '--stage', f[1], '--screen', f[2], '--build', build, '--route', f[3]]
    if len(f) > 4 and f[4]: a += ['--bug', f[4], '--result', f[5]]
    if len(f) > 6: a += ['--note', f[6]]
    r = subprocess.run([sys.executable, G, run, 'add'] + a, capture_output=True, text=True); n += r.returncode == 0
    if r.returncode: print(l, r.stderr[-300:])
print('added', n)
