"""What a computer with a graphics card needs for "The next room." Started in purplehat/2027/film with the Python of /opt/phe/b3d; works on Windows, Linux and Mac.
    python ten/nextroom/laptop.py prepare                                               once: the painted pictures into the cache, then roti, tiles, blankets and telephones (a minute)
    python ten/nextroom/laptop.py shot <name> <from> <to> <percent> <samples> <folder>   frames that exist are kept
    python ten/nextroom/laptop.py film [<folder with all pictures> <folder for the film>]   words, the drawn shots, sound, film.mp4 (1080 x 1920) and film-540.mp4
    python ten/nextroom/laptop.py list                                                  writes laptop.json
Everything with Indian, Arabic or East Asian letters is painted already (folder painted): Python on Windows cannot always join such letters correctly."""
import os, sys, json, glob, shutil, subprocess as sp; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]; os.environ['FILM'] = 'nextroom'; os.environ.setdefault('NUMBA_CACHE_DIR', '/opt/phe/cache/numba')
SAMPLES = dict(n01_send=40, n02_pixels=32, n03_line=32, n04_midnights=40, n05_deep=40, n06_burst=1, n07_around=1, n08_roti=32, n09_ping=28, n10_reply=24, n11_rise=40, n12_walk=40, n13_door=40, n14_two=32)
TAKE = dict(n04_midnights=3)                                                                                  # shot: number; the others are at 2; a number that has gone up means: make it anew
def prepare():
    from ten.nextroom import prepare as P
    os.makedirs(P.CACHE, exist_ok=True); [shutil.copyfile(f, P.CACHE+os.path.basename(f)) for f in glob.glob(H+'/painted/*.png')]; P.main(); print('ready:', len(os.listdir(P.CACHE)), 'files in', P.CACHE)
def shot(name, a, b, pct, spp, out):
    a, b, pct, spp = int(a), int(b), int(pct), int(spp); os.makedirs(out, exist_ok=True)
    if name in ('n06_burst', 'n07_around'):                                                  # drawn later, by fx.py under the words: here only black pictures of the right size
        import numpy as np, cv2; Z = np.zeros((1920*pct//100, 1080*pct//100, 3), np.uint8); [cv2.imwrite('%s/%04d.jpg' % (out, f), Z) for f in range(a, b) if not os.path.exists('%s/%04d.jpg' % (out, f))]; return
    from ten.nextroom.prepare import CACHE
    if not os.path.exists(CACHE+'theirs-0.png'): prepare()
    from ten import run; run.run(name, list(range(a, b)), pct, spp, out)
WORK, SOUND = '/opt/phe/work/nextroom', H+'/look/sound.m4a'
def ffmpeg():
    if shutil.which('ffmpeg'): return 'ffmpeg'
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def clip(d, n, out, h, crf):
    v = 'scale=-2:%d:in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p' % h
    r = sp.run([ffmpeg(), '-v', 'error', '-y', '-framerate', '24', '-start_number', '0', '-i', d+'/%04d.jpg', '-i', SOUND, '-frames:v', str(n), '-vf', v, '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k' if h > 1000 else '160k', '-movflags', '+faststart', out], capture_output=True, text=True, stdin=sp.DEVNULL)
    if r.returncode: raise SystemExit('ffmpeg stopped at %s: %s' % (out, r.stderr[-600:]))
def film(src=None, out=None):
    """The pictures of all shots, the words, the drawn shots, the sound: the film. Stops if anything is missing."""
    from ten.nextroom.edit import CUTS, END
    J = json.load(open(H+'/laptop.json', encoding='utf-8')); out = out or WORK; D = {q['shot']: src or q['out'] for q in J['shots']}; miss = {s: [f for f in range(a, b) if not os.path.exists('%s/%04d.jpg' % (D[s], f)) and s not in ('n06_burst', 'n07_around')] for s, a, b in CUTS}; miss = {s: m for s, m in miss.items() if m}; node = shutil.which('node')
    if miss: raise SystemExit('PICTURES ARE MISSING: '+', '.join('%s: %d (the first is %04d, looked for in %s)' % (s, len(m), m[0], D[s]) for s, m in miss.items()))
    if not os.path.exists(SOUND): raise SystemExit('THE SOUND IS MISSING: '+SOUND)
    if not node: raise SystemExit('NODE IS MISSING: it draws the words')
    F = out+'/film'; [shutil.rmtree(F+x, ignore_errors=True) for x in ('/jpg', '/words', '/out')]; os.makedirs(F+'/jpg'); import numpy as np, cv2; size = cv2.imread('%s/%04d.jpg' % (D[CUTS[0][0]], 0)).shape
    for s, a, b in CUTS:
        for f in range(a, b): p, q = '%s/%04d.jpg' % (D[s], f), '%s/jpg/%04d.jpg' % (F, f); shutil.copyfile(p, q) if os.path.exists(p) else cv2.imwrite(q, np.zeros(size, np.uint8))
    env = {**os.environ, 'FILM': 'nextroom', 'PYTHONUTF8': '1', 'PYTHON': sys.executable, 'NUMBA_NUM_THREADS': '1'}; m = os.path.abspath('/opt/phe/fonts/node_modules'); N = int(os.environ.get('WORKERS', 4))
    if 'NODE_PATH' not in env and os.path.isdir(m): env['NODE_PATH'] = m
    os.makedirs(F+'/words', exist_ok=True); os.makedirs(os.path.abspath('/opt/phe/cache/numba'), exist_ok=True); r = sp.run([sys.executable, '-W', 'ignore', '-c', "import sys; sys.path.insert(0, '.'); import numpy as np; from ten.nextroom import fx; [fx.picture(np.zeros((192, 108, 3), np.float32), s, t, None) for s, t in (('n06_burst', 30), ('n07_around', 30), ('n08_roti', 20))]"], env=env, cwd=os.path.dirname(os.path.dirname(H)), stdin=sp.DEVNULL, capture_output=True, text=True)       # one process compiles, before four want the same
    if r.returncode: raise SystemExit('the drawn shots do not work here: '+r.stderr[-900:])
    for what, cmd in (('the words', lambda i: [node, 'ten/type/type.js', F+'/words', '1080', str(i), str(END), str(N)]), ('the layer of the words', lambda i: [sys.executable, '-W', 'ignore', 'ten/caps.py', F+'/jpg', F+'/words', F+'/out', '%d-%d' % (i, END), str(N)])):   # every N-th picture each, because the drawn shots take longer than the others
        Q = [sp.Popen(cmd(i), env=env, cwd=os.path.dirname(os.path.dirname(H)), stdin=sp.DEVNULL, stdout=sp.PIPE, stderr=sp.STDOUT, text=True) for i in range(N)]; T = [q.communicate()[0] for q in Q]
        if any(q.returncode for q in Q): raise SystemExit('%s stopped: %s' % (what, '\n'.join(t[-900:] for t, q in zip(T, Q) if q.returncode)))
        print(what, 'done', flush=True)
    miss = [f for f in range(END) if not os.path.exists('%s/out/%04d.jpg' % (F, f))]
    if miss: raise SystemExit('PICTURES WITH WORDS ARE MISSING: %d, the first is %04d' % (len(miss), miss[0]))
    clip(F+'/out', END, out+'/film.mp4', 1920, 17); clip(F+'/out', END, out+'/film-540.mp4', 960, 25); print('the film is ready:', out+'/film.mp4', flush=True)
def write():
    from ten.nextroom.edit import CUTS, END
    L = [dict(shot=s, take=TAKE.get(s, 2), frames=[a, b], run=['ten/nextroom/laptop.py', 'shot', s, '{a}', '{b}', '100', str(SAMPLES[s]), '/opt/phe/work/nextroom/%s-%d' % (s, TAKE.get(s, 2))], out='/opt/phe/work/nextroom/%s-%d' % (s, TAKE.get(s, 2)), mask=None) for s, a, b in CUTS]
    json.dump(dict(film='nextroom', title='New Year - The next room.', end=END, env=dict(FILM='nextroom'), sound='ten/nextroom/look/sound.m4a', prepared=1, prepare=[['ten/nextroom/laptop.py', 'prepare']], finish=[['ten/nextroom/laptop.py', 'film']], result=WORK+'/film.mp4', small=WORK+'/film-540.mp4', shots=L), open(H+'/laptop.json', 'w'), indent=1); print(len(L), 'shots')
if __name__ == '__main__': {'prepare': prepare, 'shot': shot, 'film': film, 'list': write}[sys.argv[1]](*sys.argv[2:])
