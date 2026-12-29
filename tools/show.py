"""Japanese and English side by side. Run tools/setup.py first.
python tools/show.py 02 20001.0 20      20 rows of case file 02 from row 20001.0 (01 prologue, 02 Case 0, 03-05 Cases 1-3, 06 Final Case, 08 Ranko, 09 D.K.)
python tools/show.py grep "Kirisaki"    every story row whose English contains the words
python tools/show.py left               rows without English"""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.stdout.reconfigure(encoding='utf-8'); L = lambda p: json.load(open(p, encoding='utf-8'))
def case(c): return L(R + '/work/source/text/story_%s.json' % c), L(R + '/work/translation/en/story_%s.json' % c)
def put(i, j, e): print('[%s]\n  %s\n  %s' % (i, re.sub('《.*?》', '', j).replace('\n', ' / '), (e or '(none)').replace('\n', ' / ')))
if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    a = sys.argv[1]; all_ = [os.path.basename(p)[6:8] for p in sorted(glob.glob(R + '/work/source/text/story_0*.json'))]
    if a == 'grep':
        for c in all_:
            S, T = case(c)
            for i, j in S:
                if sys.argv[2].lower() in T.get(i, '').lower(): put(i, j, T[i])
    elif a == 'left':
        for c in all_:
            S, T = case(c)
            for i, j in S:
                if i not in T: put(i, j, None)
    else:
        S, T = case(a); k = 0
        if len(sys.argv) > 2: k = next((n for n, r in enumerate(S) if r[0] == a + '.' + sys.argv[2]), None)
        if k is None: sys.exit('no row %s.%s' % (a, sys.argv[2]))
        for i, j in S[k:k + int(sys.argv[3]) if len(sys.argv) > 3 else k + 20]: put(i, j, T.get(i))
