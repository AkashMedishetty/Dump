"""The New Year films in 4K (2160 x 3840), piece by piece, as guests of the helper on the computer with the graphics card (ten/small/guest.py). Started in purplehat/2027/film with the Python of /opt/phe/b3d.
    python ten/big.py shots <room|late|small> <from> <to>      renders these pictures of the film; what is there stays
    python ten/big.py film <room|late|small>                  words, drawn shots, sound, and the film into the folder "PurpleHat 2027 films in 4K"
    python ten/big.py state <room|late|small>                 how much is there
Every shot has a folder with the number of its take, so a correction in the small version only costs that shot here. Settings: PCT (200), WORK, DONE."""
import sys, os, json, glob, shutil, subprocess as sp; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path[:0] = [R]
PCT = int(os.environ.get('PCT', 200)); WORK = os.environ.get('WORK4', '/opt/phe/work/4k'); DONE = os.environ.get('DONE4', os.path.join(os.path.expanduser('~'), 'PurpleHat 2027 films in 4K')); PY = [sys.executable, '-W', 'ignore']; NAME = dict(room='The next room', small='It starts small', late="Sorry we're late"); FILM = dict(room='nextroom', small='small', late='late'); END = dict(room=912, small=1128, late=1200)
def read(p): return json.load(open(H+'/'+p, encoding='utf-8'))
def shots(film):
    """(shot, first, last+1, folder, command, how much further the pictures are numbered in the folder than in the film)"""
    d = lambda s, t: '%s/%s/%s-%s' % (WORK, film, s, t)
    if film == 'room': return [(S['shot'], *S['frames'], d(S['shot'], S['take']), lambda a, b, o, S=S: ['ten/nextroom/laptop.py', 'shot', S['shot'], str(a), str(b), str(PCT), str(max(1, int(int(S['run'][6])*.7+.5))), o], 0) for S in read('nextroom/laptop.json')['shots']]
    T = read('small/takes.json'); q = str(int(T['samples']*.75+.5)); old = lambda s: (lambda x, y, o: ['ten/small/run.py', s, str(x), str(y), str(PCT), q, o]); new = lambda s: (lambda x, y, o: ['ten/late/run.py', s, str(x), str(y), str(PCT), q, o])
    if film == 'late': from ten.late.edit import CUTS, SRC; return [(s, a, b, d(SRC[s][0], T['shots'].get(SRC[s][0], 1)), old(SRC[s][0]), SRC[s][1]-a) if s in SRC else (s, a, b, d(s, T['shots'].get('nr-late-'+s, 1)), new(s), 0) for s, a, b in CUTS]
    from ten.small.edit import CUTS; return [(s, a, b, d(s, T['shots'].get(s, 1)), old(s), 0) for s, a, b in CUTS if s[:3] != 'nr-']
def there(d, a, b, off=0): return [f for f in range(a, b) if os.path.exists('%s/%04d.jpg' % (d, f+off))]
def env(film, **k): return {**os.environ, 'FILM': FILM[film], 'PYTHONUTF8': '1', 'PYTHON': sys.executable, 'BLOCK': '999', **({} if 'NODE_PATH' in os.environ else {'NODE_PATH': os.path.abspath('/opt/phe/fonts/node_modules')}), **k}
def render(film, f0, f1):
    free = shutil.disk_usage(os.path.dirname(os.path.abspath(WORK)) if not os.path.isdir(WORK) else WORK).free/1e9
    if free < 25 and PCT > 100: raise SystemExit('ONLY %.0f GB FREE, 4K stops here' % free)
    bad = 0
    for s, a, b, d, cmd, off in shots(film):
        x, y = max(a, f0), min(b, f1)
        if x >= y or len(there(d, x, y, off)) == y-x: continue
        os.makedirs(d, exist_ok=True); [os.rmdir(q) for q in glob.glob(d+'/.[0-9]*') if os.path.isdir(q)]; bad |= sp.run(PY+cmd(x+off, y+off, d), env=env(film), cwd=R, stdin=sp.DEVNULL).returncode; bad |= len(there(d, x, y, off)) < y-x
    return bad
def small(film, f0, f1, out, off, w=540):
    """Small copies, numbered from off on: that is what the helper counts and shows."""
    import cv2; n = 0
    for s, a, b, d, _, o_ in shots(film):
        for f in range(max(a, f0), min(b, f1)):
            p = '%s/%04d.jpg' % (d, f+o_); q = '%s/%04d.jpg' % (out, off+f)
            if os.path.exists(p): im = cv2.imread(p); os.path.exists(q) or cv2.imwrite(q, cv2.resize(im, (w, w*16//9), interpolation=cv2.INTER_AREA)); n += 1
    return n
def many(cmd, film, n, **k):
    Q = [sp.Popen(cmd(i), env=env(film, NUMBA_NUM_THREADS='1', **k), cwd=R, stdin=sp.DEVNULL, stdout=sp.PIPE, stderr=sp.STDOUT, text=True) for i in range(n)]; T = [q.communicate()[0] for q in Q]
    if any(q.returncode for q in Q): raise SystemExit('stopped: '+'\n'.join(t[-900:] for t, q in zip(T, Q) if q.returncode))
def finish(film, n=3):
    """All pictures of the film into one folder (as links, so they need no room), the words at this size, the film."""
    import numpy as np, cv2; E = END[film]; W = 1080*PCT//100; F = '%s/%s/film' % (WORK, film); [shutil.rmtree(F+x, ignore_errors=True) for x in ('/jpg', '/out')]; os.makedirs(F+'/jpg/m'); os.makedirs(F+'/words', exist_ok=True)
    def give(p, q):
        try: os.link(p, q)
        except OSError: shutil.copyfile(p, q)
    for s, a, b, d, _, off in shots(film):
        k = there(d, a, b, off)
        if len(k) < b-a: raise SystemExit('%s: %d pictures are missing' % (s, b-a-len(k)))
        for f in k: give('%s/%04d.jpg' % (d, f+off), '%s/jpg/%04d.jpg' % (F, f)); m = '%s/m/%04d.png' % (d, f+off); os.path.exists(m) and give(m, '%s/jpg/m/%04d.png' % (F, f))
    if film == 'room': r = sp.run(PY+['-c', "import sys; sys.path.insert(0, '.'); import numpy as np; from ten.nextroom import fx; [fx.picture(np.zeros((192, 108, 3), np.float32), s, t, None) for s, t in (('n06_burst', 30), ('n07_around', 30), ('n08_roti', 20))]"], env=env(film, NUMBA_NUM_THREADS='1'), cwd=R, stdin=sp.DEVNULL, capture_output=True, text=True); r.returncode and sys.exit(r.stderr[-900:])
    have = lambda x: all(os.path.exists('%s/%s/%04d.png' % (F, x, f)) for f in range(E))
    have('words') or many(lambda i: [shutil.which('node') or 'node', 'ten/type/type.js', F+'/words', str(W), str(i), str(E), str(n)], film, n); print('words', flush=True)
    many(lambda i: PY+['ten/caps.py', F+'/jpg', F+'/words', F+'/out', '%d-%d' % (i, E), str(n)], film, n, **(dict(MATTE=F+'/jpg/m') if film in ('small', 'late') else {})); print('layer of the words', flush=True); miss = [f for f in range(E) if not os.path.exists('%s/out/%04d.jpg' % (F, f))]
    if miss: raise SystemExit('PICTURES WITH WORDS ARE MISSING: %d, the first is %04d' % (len(miss), miss[0]))
    from ten.nextroom.laptop import ffmpeg
    snd = H+'/%s/look/sound.m4a' % FILM[film]; o = '%s/%s/film.mp4' % (WORK, film); v = 'scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p'
    r = sp.run([ffmpeg(), '-v', 'error', '-y', '-framerate', '24', '-start_number', '0', '-i', F+'/out/%04d.jpg', '-i', snd, '-frames:v', str(E), '-vf', v, '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', '-metadata', 'title='+NAME[film], '-metadata', 'comment=New Year 2027. %d x %d, 24 pictures a second. PurpleHat Events, purplehatevents.in' % (W, W*16//9), o], capture_output=True, text=True, stdin=sp.DEVNULL)
    if r.returncode: raise SystemExit('ffmpeg stopped: '+r.stderr[-600:])
    os.makedirs(DONE, exist_ok=True); p = os.path.join(DONE, 'PurpleHat 2027 - New Year - %s - 4K %dx%d.mp4' % (NAME[film], W, W*16//9)); shutil.copyfile(o, p); print('the film is ready:', p, '%.0f MB' % (os.path.getsize(p)/1e6), flush=True); shutil.rmtree(F+'/words'); shutil.rmtree(F+'/out')
if __name__ == '__main__':
    c, film = sys.argv[1:3]
    if c == 'shots': sys.exit(render(film, int(sys.argv[3]), int(sys.argv[4])))
    if c == 'film': finish(film)
    if c == 'state': [print(s, a, b, len(there(d, a, b, off)), d) for s, a, b, d, _, off in shots(film)]
