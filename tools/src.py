"""Source text for translating: python tools/src.py <case> <first row> [count]   (ruby dropped, / = line break). Skips nothing; marks rows already done with *"""
import sys, os, json, re; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.stdout.reconfigure(encoding='utf-8')
c = sys.argv[1]; S = json.load(open(R + '/work/source/text/story_%s.json' % c, encoding='utf-8')); p = R + '/work/translation/en/story_%s.json' % c
T = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}; K = {i.split('.k')[1]: t for i, t, _ in json.load(open(R + '/work/source/text/keyword.json', encoding='utf-8')) if i.startswith(c + '.')}
k = [i for i, r in enumerate(S) if r[0] == c + '.' + sys.argv[2]][0] if len(sys.argv) > 2 and sys.argv[2] != 'next' else 0
if len(sys.argv) > 2 and sys.argv[2] == 'next': S = [r for r in S if r[0] not in T and r[1].strip('\n \u3000\u333b')]   # only rows still to do, blank ones left out
for r in S[k:k + int(sys.argv[3]) if len(sys.argv) > 3 else k + 150]:
    t = re.sub('《.*?》', '', r[1]).replace('\n', '/').replace('㊤㊥㊥㊥', '……').replace('㊤㊦', '──'); t = re.sub(r':K(\w+)\}', lambda m: ':' + K.get(m[1], m[1]) + '}', t); print(('*' if r[0] in T else '') + r[0][3:], t)
