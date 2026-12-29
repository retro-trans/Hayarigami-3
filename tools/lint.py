"""Accuracy helper for the review: python tools/lint.py <case>     compares names, numbers and marks of every row with the Japanese.
It only points at rows to read again: a pronoun for a name is fine, a name that is missing without a pronoun is not."""
import sys, os, json, re; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.stdout.reconfigure(encoding='utf-8')
c = sys.argv[1]; J = lambda p: json.load(open(R + '/work/' + p, encoding='utf-8')); en = J('translation/en/story_%s.json' % c); G = J('glossary/names.json') if os.path.exists(R + '/work/glossary/names.json') else {}
PRO = re.compile(r"\b(he|she|him|her|his|hers|they|them|their|theirs|it|its|you|your|we|us|our|I|me|my|two|both|everyone|who|whose|that|this|girl|mother|daughter|man|woman|himself|herself)\b", re.I); n = 0
NUM = str.maketrans('０１２３４５６７８９', '0123456789'); W = {'1': 'one|first|a |once', '2': 'two|second|twice|both', '3': 'three|third', '4': 'four', '5': 'five|fifth', '6': 'six', '7': 'seven', '8': 'eight', '9': 'nine', '10': 'ten', '12': 'twelve', '14': 'fourteen', '20': 'twent', '30': 'thirty|half past'}
for r in J('source/text/story_%s.json' % c):
    k, j = r[0], re.sub(r'\s', '', r[1])
    if k not in en: continue
    e = en[k]; out = []
    for jp, eng in G.items():
        a, b = jp in j, any(x in e for x in eng.split('|'))
        if a and not b and not PRO.search(e): out.append('no ' + eng)
        if b and not a and len(jp) > 1 and not any(o in j for o, v in G.items() if v == eng): out.append('added ' + eng) if '--added' in sys.argv else None
    for x in re.findall(r'\d+', re.sub(r'\{[^}]*\}|<[^>]*>', '', j).translate(NUM)):
        if x not in e and not re.search(W.get(x, x), e, re.I): out.append('number ' + x)
    if j.count('「') != e.count('“') and '（' not in j and abs(j.count('「') - e.count('“')) > 0 and '『' not in j: out.append('quotes %d/%d' % (j.count('「'), e.count('“')))
    if re.search(r'[.!?”](?=[A-Za-z“])(?!\w*\.\w)', re.sub(r'<\w+>', ' ', e)) and not re.search(r'\w\.\w\.|www|\.\.\.', e): out.append('missing space')
    if re.search(r'\b(\w{3,}) \1\b', e, re.I) and not re.search(r'no no|you you|day (by|after) day', e): out.append('double word')
    if out: n += 1; print(k, '; '.join(out), '|', r[1].replace('\n', '/')[:90], '|', e[:150])
print(n, 'rows to look at')
