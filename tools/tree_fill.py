"""Fill the branch tree of a case: prompts and choices come from the story choices with the same Japanese, the rest from stdin.
  python tools/tree_fill.py <case> < lines "id|english"     (id without the case; stdin overrides the story)
A choice keeps the blank or icon cells at its start.  Lists what is missing or too long."""
import sys, os, json, re; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); R = os.path.dirname(H)
import containers
sys.stdin.reconfigure(encoding='utf-8'); sys.stdout.reconfigure(encoding='utf-8')
c = sys.argv[1]; J = lambda p: json.load(open(R + '/work/' + p, encoding='utf-8'))
norm = lambda s: re.sub(r'<w>|[\s/㌻㌍㊤㊥㊦「」『』（）…・。、？！]|\{[^}]*\}', '', s); lead = lambda s: re.match('[㌻㌍]*', s)[0]
en = J('translation/en/story_%s.json' % c); M = {}
for r in J('source/text/story_%s.json' % c):
    if r[0] in en: M.setdefault(norm(r[1]), re.sub(r'<w>|<br>', ' ', re.sub(r'\{\w+\}', '', en[r[0]])))
O = dict(l.rstrip('\n').split('|', 1) for l in sys.stdin if l.strip()); p = R + '/work/translation/en/tree.json'; T = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}; S = J('source/text/tree.json')
for i, t, room in S:
    if not i.startswith(c + '.'): continue
    k = i[3:]; e = O.pop(k, None) or (M.get(norm(t)) if not k.endswith('.t') else None)
    if not e: print('MISSING', k, t); continue
    e = (lead(t) if k[-2] == 'c' else '') + e.replace("'", '’'); n = len(containers.code(e)); T[i] = e
    if n > room: print('TOO LONG', k, n, 'of', room, e)
for k in O: print('UNKNOWN', k)
T = {r[0]: T[r[0]] for r in S if r[0] in T}; json.dump(T, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print('tree', len(T), 'of', len(S))
