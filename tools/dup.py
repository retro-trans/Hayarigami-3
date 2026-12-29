"""Fill rows whose Japanese text is identical to a row already translated in the same case. python tools/dup.py <case> [write]   (8 characters or more; prints what it would fill)"""
import sys, os, json; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.stdout.reconfigure(encoding='utf-8')
c = sys.argv[1]; S = json.load(open(R + '/work/source/text/story_%s.json' % c, encoding='utf-8')); p = R + '/work/translation/en/story_%s.json' % c; T = json.load(open(p, encoding='utf-8')); by = {}; clash = 0
for r in S:
    if r[0] in T: by.setdefault(r[1], []).append(T[r[0]])
new = {r[0]: by[r[1]][0] for r in S if r[0] not in T and r[1] in by and len(r[1]) >= 8 and len(set(by[r[1]])) == 1}
rest = [r for r in S if r[0] not in T and r[0] not in new]; print(len(new), 'rows can be filled;', len(rest), 'left, of which', len({r[1] for r in rest}), 'different')
if len(sys.argv) > 2: T.update(new); json.dump({r[0]: T[r[0]] for r in S if r[0] in T}, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
