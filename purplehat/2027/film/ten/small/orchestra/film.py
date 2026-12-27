"""film.py <model> <out folder> <parts, e.g. pno:1,str:1,str:2> [score module] [first film frame] [last]: a score played part by part, all parts side by side. str:2 is a second take of the strings."""
import sys; sys.path[:0] = ['/opt/phe/mrt', '/home/user/Dump/purplehat/2027/film']; from fast import *; import importlib, subprocess; from play import embed; from magenta_rt import musiccoca; import styles as SY
size, out = sys.argv[1:3]; PARTS = [tuple(w.split(':')) for w in sys.argv[3].split(',')]; SC = importlib.import_module(sys.argv[4] if len(sys.argv) > 4 else 'ten.small.score'); END = getattr(SC, 'END', 1128); a, b = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, END); os.makedirs(out, exist_ok=True); r25 = lambda f: int(round((f-a)*25/24)); n = r25(b)+(38 if b >= END else 0); STYLE = getattr(SC, 'STYLE', None) or getattr(SY, os.environ.get('STYLESET', 'STYLE'))
E = embed(sorted({t for L in STYLE.values() for _, w in L for t in w})); mc = musiccoca.MusicCoCa(); C = {}
def tok(w):
    k = json.dumps(w, sort_keys=True)
    if k not in C: v = sum(E[t]*q for t, q in w.items()); C[k] = [int(i) for i in mc.tokenize(v/np.linalg.norm(v))][:12]
    return C[k]
def at(L, f): o = L[0]; [o := q for q in L if q[0] <= f]; return o
B = len(PARTS); R = np.zeros((n, B, 128), int); D = np.zeros((n, B), int)
MERGE = dict(tut=('str', 'ost', 'brs', 'cho'))                                                # the whole orchestra in one room
for i, (q, _) in enumerate(PARTS):
    for m, f, d in sorted([(m, f, d) for q2, m, f, d in SC.NOTES if q2 in MERGE.get(q, (q,)) and a <= f < b], key=lambda x: x[1]): x, y = r25(f), max(r25(f)+1, min(n, r25(f+d))); R[x:y, i, m] = 1; R[x, i, m] = 2
    if q in ('drm', 'all', 'tut'):
        for f, g, big in SC.HIT:
            if a <= f < b: D[r25(f):r25(f)+(2 if q == 'drm' else 3), i] = 1
p = Player(size, B); X = np.stack([p.cond(np.array([tok(at(STYLE[q], a+f*24/25+5)[1]) for q, _ in PARTS]), R[f], D[f], [SY.CFG.get(q, SY.CFG['*']) for q, _ in PARTS]) for f in range(n)])
T = p.play(X, np.array([[SY.TEMP.get(q, SY.TEMP['*']) for q, _ in PARTS]]*n), [40]*B, int(os.environ.get('SEED', 1))); name = out+'/'+'_'.join('%s-%s' % w for w in PARTS)+'.npy'; np.save(name, T); print('tokens', name, flush=True)
