"""Puts "Sorry we're late." together: python ten/late/film.py <folder of the old shots, {s} is the shot> <folder of the new shots> <folder to work in> <out.mp4> [width of the words, 1080] [height of the film, 1920]
or on the computer with the graphics card: python ten/late/film.py laptop"""
import sys, os, json, glob, shutil, subprocess as sp; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H)); sys.path[:0] = [R]
from ten.late.edit import CUTS, SRC, END
SOUND = H+'/look/sound.m4a'
def make(old, new, F, out, W=1080, HT=1920, n=3, loose=False):
    """loose: a missing picture is replaced by the one before (drafts)."""
    from ten.nextroom.laptop import ffmpeg
    [shutil.rmtree(F+x, ignore_errors=True) for x in ('/jpg', '/out')]; os.makedirs(F+'/jpg/m'); os.makedirs(F+'/words', exist_ok=True); miss = {}; last = None
    def give(p, q):
        try: os.link(os.path.realpath(p), q)
        except OSError: shutil.copyfile(p, q)
    for s, a, b in CUTS:
        for f in range(a, b):
            (d, k) = (old.replace('{s}', SRC[s][0]), SRC[s][1]+f-a) if s in SRC else (new.replace('{s}', s), f); p = '%s/%04d.jpg' % (d, k)
            if not os.path.exists(p): miss[s] = miss.get(s, 0)+1; p = last
            if p is None: continue
            last = p; give(p, '%s/jpg/%04d.jpg' % (F, f)); m = '%s/m/%s.png' % (os.path.dirname(p), os.path.basename(p)[:-4]); os.path.exists(m) and give(m, '%s/jpg/m/%04d.png' % (F, f))
    if miss and not loose: raise SystemExit('PICTURES ARE MISSING: '+json.dumps(miss))
    first = next(f for f in range(END) if os.path.exists('%s/jpg/%04d.jpg' % (F, f))); [give('%s/jpg/%04d.jpg' % (F, first), '%s/jpg/%04d.jpg' % (F, f)) for f in range(first)]
    env = {**os.environ, 'FILM': 'late', 'PYTHONUTF8': '1', 'PYTHON': sys.executable, 'MATTE': F+'/jpg/m', 'NUMBA_NUM_THREADS': '1'}; env.setdefault('NODE_PATH', os.path.abspath('/opt/phe/fonts/node_modules'))
    if 'NODE_PATH' in os.environ or not os.path.isdir('/opt/phe/fonts/node_modules'): env.pop('NODE_PATH', None) if not os.environ.get('NODE_PATH') else None
    def many(cmd):
        Q = [sp.Popen(cmd(i), env=env, cwd=R, stdin=sp.DEVNULL, stdout=sp.PIPE, stderr=sp.STDOUT, text=True) for i in range(n)]; T = [q.communicate()[0] for q in Q]
        if any(q.returncode for q in Q): raise SystemExit('stopped: '+'\n'.join(t[-900:] for t, q in zip(T, Q) if q.returncode))
    many(lambda i: [shutil.which('node') or 'node', 'ten/type/type.js', F+'/words', str(W), str(i), str(END), str(n)]); many(lambda i: [sys.executable, '-W', 'ignore', 'ten/caps.py', F+'/jpg', F+'/words', F+'/out', '%d-%d' % (i, END), str(n)])
    def clip(o, h, crf, br): v = 'scale=-2:%d:in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p' % h; r = sp.run([ffmpeg(), '-v', 'error', '-y', '-framerate', '24', '-start_number', '0', '-i', F+'/out/%04d.jpg', *(['-i', SOUND] if os.path.exists(SOUND) else []), '-frames:v', str(END), '-vf', v, '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', *(['-c:a', 'aac', '-b:a', br] if os.path.exists(SOUND) else []), '-movflags', '+faststart', o], capture_output=True, text=True, stdin=sp.DEVNULL); r.returncode and sys.exit('ffmpeg stopped: '+r.stderr[-600:])
    clip(out, HT, 17 if HT > 1000 else 21, '256k' if HT > 1000 else '160k'); print('ready:', out, 'missing' if miss else '', miss or '', flush=True); return clip
def laptop():
    T = json.load(open(H+'/../small/takes.json', encoding='utf-8'))['shots']; W = '/opt/phe/work/small'; F = '/opt/phe/work/late'; send = W+'/send'; os.makedirs(F, exist_ok=True)
    class Old(str):
        def replace(s, a, b): return '%s/%s-%d' % (W, b, T.get(b, 1))
    clip = make(Old('{s}'), F+'/{s}-%s' % '1', F+'/film', F+'/film.mp4', 1080, 1920, 4); clip(send+'/late-film.mp4', 960, 25, '160k'); d = os.path.join(os.path.expanduser('~'), 'PurpleHat 2027 films in 4K'); os.makedirs(d, exist_ok=True); shutil.copyfile(F+'/film.mp4', os.path.join(d, "PurpleHat 2027 - New Year - Sorry we're late - film %d - 1080x1920.mp4" % T.get('nr-late-film', 1)))
    from ten.small.post import post; from ten.nextroom.laptop import ffmpeg; post(ffmpeg(), F+'/film/out', END, SOUND, send+'/late-film-full.mp4')                            # the one to post, under 40 MB
if __name__ == '__main__': laptop() if sys.argv[1] == 'laptop' else make(*sys.argv[1:5], *(int(x) for x in sys.argv[5:7]), loose=True)
