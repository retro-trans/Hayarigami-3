"""Merge translated lines into work/translation/en/<name>.json.  python tools/put.py <name> [id prefix] < lines "id|english"   (// = line break in notes)
Refuses unknown ids, reports what fails the checks and how much of the file is done."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); R = os.path.dirname(H)
sys.stdin.reconfigure(encoding='utf-8'); sys.stdout.reconfigure(encoding='utf-8')
n = sys.argv[1]; pre = sys.argv[2] if len(sys.argv) > 2 else ''; src = {r[0]: r for r in json.load(open(R + '/work/source/text/%s.json' % n, encoding='utf-8'))}
p = R + '/work/translation/en/%s.json' % n; T = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}; new = []
for l in sys.stdin:
    l = l.rstrip('\n')
    if not l.strip(): continue
    i, t = l.split('|', 1); i = pre + i
    if i not in src: print('UNKNOWN ID', i); continue
    if t[0] == '~':  # typewriter pages: spread the inline codes evenly over the letters
        import re; out = []; J = src[i][1].split('\n'); L = t[1:].split('<br>'); assert len(J) == len(L), 'lines'
        for j, u in zip(J, L):
            lead = re.match(r'(?:㌻|\{\d+\w*(?::\w+)?\})*', j)[0]; k = re.findall(r'\{(\d+)', j[len(lead):]); pos = [q for q, ch in enumerate(u) if ch != ' ']; cut = {}
            for m, x in enumerate(k): cut.setdefault(pos[m * len(pos) // len(k)], []).append('{%s}' % x)
            out.append(''.join('{%s}' % x for x in re.findall(r'\{(\d+)', lead)) + ''.join(''.join(cut.get(q, [])) + ch for q, ch in enumerate(u)))
        t = '<br>'.join(out)
    t = t.replace('"', '“', 1) if t.count('"') == 1 else t; T[i] = t.replace("'", '’').replace('//', '\n') if not n.startswith('story') else t.replace("'", '’'); new.append(i)
    if len(src[i]) > 2 and src[i][2] and len(T[i]) > src[i][2]: print('TOO LONG', i, len(T[i]), 'of', src[i][2], T[i])
T = {k: T[k] for k in src if k in T}; json.dump(T, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if n.startswith('story_0') and len(n) == 8:
    import story; bad = 0; c = n[-2:]; K = set(new)
    st = story.translate(c, {k: v for k, v in T.items() if k in K}, lambda r, m: print(r, m, '|', T[r]))[1]
print(n, len(new), 'lines put,', len(T), 'of', len(src))
