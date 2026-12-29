"""What a build changed: python tools/compare.py IMAGE      every file and archive member against the original disc; pictures must keep size and format"""
import sys, os, glob, collections, struct; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.chdir(os.path.dirname(H))
import isolib; from nispack import entries
src = next(iter(glob.glob('*(Japan)*.iso'))); a, b = open(src, 'rb'), open(sys.argv[1], 'rb')
norm = lambda r: {k: v for k, v in (r.items() if isinstance(r, dict) else [(x[0], x) for x in r])}
A, B = norm(isolib.records(a)), norm(isolib.records(b)); print(len(A), 'files; missing', sorted(set(A) - set(B)), 'new', sorted(set(B) - set(A))); same = 0
for k in sorted(A):
    x, y = isolib.read(a, A[k]), isolib.read(b, B[k])
    if x == y: same += 1; continue
    if not k.split(';')[0].endswith('.DAT') or x[:4] != b'NISP'[:4]: print('  changed', k, len(x), len(y)); continue
    e, f = {q[0]: x[q[1]:q[1] + q[2]] for q in entries(x)}, {q[0]: y[q[1]:q[1] + q[2]] for q in entries(y)}; assert list(e) == list(f), k
    d = [n for n in e if e[n] != f[n]]; t = [n for n in d if n.lower().endswith('.txp')]; bad = [n for n in t if len(e[n]) != len(f[n]) or e[n][:16] != f[n][:16]]
    print('  %s: %d of %d members changed (%d pictures%s): %s' % (k, len(d), len(e), len(t), ', SIZE OR FORMAT DIFFERS ' + str(bad) if bad else '', ' '.join(d)))
print(same, 'files identical')
