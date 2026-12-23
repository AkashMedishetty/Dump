"""4K masters (2160 x 3840) of the films, on Linux, Windows or a Mac, with the graphics card if there is one that Blender can use. How to set up a computer: ../MASTER-4K.md
python tools/master.py check                     what this computer has and what is missing
python tools/master.py speed <film> <frame>      one frame in 4K and how long it takes
python tools/master.py piece <film> <a> <b>      frames a to b as a finished piece in 4K, with words and sound: the look, the speed and every step, before the hours are spent
python tools/master.py <film> [<film> ...]       the whole master: frames, motion between them, words, sound, encoding. What exists is kept, so it can be stopped and started again
python tools/master.py all                       every film that is ready for it, one after the other
A film is ready when ten/<film>/plan.json (which frames need rendering) and the finished 1080 film, or its draft with the sound, are there.
Made for each: the 4K master, a version for Instagram out of it, and the cover. Labels come from ../films.json.
Settings (environment): CPU=1 leaves the graphics card alone, N=<workers>, M4=<samples factor>, PHE_WORK=<folder for frames, about 12 GB a film>, MASTERS=<folder for the finished films>, KEEP=1 keeps the frames."""
import sys, os, json, re, shutil, subprocess as sp, time, glob
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(H); sys.path.insert(0, H); PY = [sys.executable, '-W', 'ignore']; FILMS = json.load(open(H+'/../films.json', encoding='utf-8'))['films']; BY = {x['folder']: x for x in FILMS}
PHE = os.path.abspath('/opt/phe'); WORK = os.environ.get('PHE_WORK', PHE+'/work/master'); DONE = os.environ.get('MASTERS', os.path.join(os.path.expanduser('~'), 'PurpleHat 2027 films in 4K')); NCPU = os.cpu_count() or 4
def ffmpeg():
    if shutil.which('ffmpeg'): return 'ffmpeg'
    try: import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError: return None
def card():
    """The name of the graphics card Blender can use, or None."""
    if os.environ.get('CPU'): return None
    r = sp.run(PY+['-c', "import sys; sys.path.insert(0, '.'); from phe3d import core; import bpy; sc = core.reset(); core.setup(); core.gpu(sc)"], env={**os.environ, 'GPU': '1'}, capture_output=True, text=True); m = re.search(r'graphics card: (.*)', r.stdout); return m.group(1) if m else None
def label(x, kind='4K 2160x3840'): return re.sub(r'\s+', ' ', re.sub(r'[\\/:*?"<>|]', '', 'PurpleHat 2027 - %s - %s - %s - %s' % (x['no'], x['title'].rstrip('.?'), x['for'], kind))).strip()
def env(film, gpu): return {**os.environ, 'FILM': film, 'PCT': '200', 'OUT': '2160', 'PYTHON': sys.executable, 'PYTHONUTF8': '1', 'NODE_PATH': os.environ.get('NODE_PATH', PHE+'/fonts/node_modules'), **({'GPU': '1', 'THREADS': str(max(2, NCPU//2)), 'M4': os.environ.get('M4', '1.0')} if gpu else {'THREADS': '1', 'M4': os.environ.get('M4', '.34')})}
def at_once(cmds, e, log, tries=3):
    """Runs the commands side by side; one that fails is started again."""
    P = [[c, None, 0, i] for i, c in enumerate(cmds)]
    def go(p): p[1] = sp.Popen(p[0], env=e, stdout=open('%s-%d.log' % (log, p[3]), 'a'), stderr=sp.STDOUT); p[2] += 1
    for p in P: go(p); time.sleep(.5)
    while any(p[1] is not None for p in P):
        for p in P:
            if p[1] is not None and p[1].poll() is not None:
                if p[1].returncode and p[2] < tries: print('  a worker stopped, started again: %s-%d.log' % (log, p[3]), flush=True); go(p)
                else:
                    if p[1].returncode: raise SystemExit('stopped %d times, see %s-%d.log' % (tries, log, p[3]))
                    p[1] = None
        yield; time.sleep(5)
def sound(x): return next((p for p in ('../ready-to-post/%s.mp4' % x['file'], 'ten/%s/look/draft.mp4' % x['folder']) if os.path.exists(p)), None)          # the finished film's own sound; until it is there, the draft's
def ready(x): return os.path.exists('ten/%s/plan.json' % x['folder']) and bool(sound(x))
def master(film, gpu, piece=None):
    x = BY[film]; out = os.path.join(WORK, film+('-%d-%d' % piece if piece else '')); mp4 = os.path.join(DONE, label(x, '4K 2160x3840'+(' piece %d to %d' % piece if piece else ''))+'.mp4'); src = sound(x)
    if os.path.exists(mp4): return print('there already:', mp4)
    if not ready(x): return print('not ready yet:', film, '(needs ten/%s/plan.json, and the finished film or its draft)' % film)
    os.makedirs(out, exist_ok=True); os.makedirs(DONE, exist_ok=True); e = env(film, gpu); Q = PY+['reels/quick.py']; T = time.time()
    if os.path.exists('ten/%s/prepare.py' % film): sp.run(PY+['ten/%s/prepare.py' % film], env={**e, 'PYTHONPATH': H}, check=True)      # simulations and pictures the sets load
    if not os.path.exists(out+'/plan.json'): sp.run(Q+['master', 'series', 'ten/%s/plan.json' % film, out], env=e, check=True)
    p = json.load(open(out+'/plan.json'))
    if piece:                                                                                   # only the rendered frames this piece needs
        K = sorted(map(int, p['spp'])); lo, hi = max(k for k in K if k <= piece[0]), min([k for k in K if k >= piece[1]-1] or [K[-1]]); p['spp'] = {k: v for k, v in p['spp'].items() if lo <= int(k) <= hi}; json.dump(p, open(out+'/plan.json', 'w'))
    n, need = p['n'], len(p['spp']); E = json.loads(sp.run(PY+['-c', "import json; from ten import film; print(json.dumps(dict(end=film.END, last=film.LAST)))"], env={**e, 'PYTHONPATH': H}, capture_output=True, text=True, check=True).stdout); A, B = piece or (0, E['end']); n = min(n, B)
    have = lambda: len(glob.glob(out+'/exr/*.json'))
    for d in glob.glob(out+'/lock/*'): os.rmdir(d)                                              # left behind by workers that were switched off
    N = int(os.environ.get('N', 2 if gpu else NCPU)); print('%s: %d of %d frames there, %d workers on %s' % (film, have(), need, N, gpu or 'the processor'), flush=True); t0, h0, t1 = time.time(), have(), 0
    if have() < need:
        for _ in at_once([Q+['render', 'series', out]]*N, {**e, 'BLOCK': '8', 'HOURS': '96'}, out+'/render'):
            if time.time()-t1 > 60 and have() > h0: t1 = time.time(); r = (t1-t0)/(have()-h0); print('  %s %d of %d frames, %.1f s a frame, about %.0f minutes to go' % (time.strftime('%H:%M'), have(), need, r, (need-have())*r/60), flush=True)
    if have() < need: raise SystemExit('%d frames are missing, see %s/render-*.log' % (need-have(), out))
    K = min(int(os.environ.get('NF', 6)), NCPU); cut = lambda m, i: '%d-%d' % (A+(m-A)*i//K, A+(m-A)*(i+1)//K); print('  finishing, words, encoding', time.strftime('%H:%M'), flush=True)
    for _ in at_once([Q+['join', 'series', out, cut(n, i)] for i in range(K)], e, out+'/join'): pass
    for _ in at_once([['node', 'ten/type/type.js', out+'/words', '2160', *cut(B, i).split('-')] for i in range(K)], e, out+'/words'): pass
    for _ in at_once([PY+['ten/caps.py', out+'/jpg', out+'/words', out+'/film', cut(B, i)] for i in range(K)], e, out+'/caps'): pass
    m = len(glob.glob(out+'/film/*.jpg'))
    if m != B-A: raise SystemExit('%d finished frames instead of %d, see %s' % (m, B-A, out))
    note = '%s. %s. 2160 x 3840, 24 pictures a second, rendered in 4K. PurpleHat Events, purplehatevents.in' % (x['for'], ('For '+x['date']) if x.get('date') else 'Any day'); part = mp4[:-4]+'.part.mp4'
    sp.run([ffmpeg(), '-v', 'error', '-y', '-framerate', '24', '-start_number', str(A), '-i', out+'/film/%04d.jpg', '-ss', '%.5f' % (A/24), '-t', '%.5f' % ((B-A)/24), '-i', src, '-map', '0:v', '-map', '1:a', '-vf', 'scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p', '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'medium'), '-crf', os.environ.get('CRF', '17'), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', *(['-c:a', 'aac', '-b:a', '320k'] if piece else ['-c:a', 'copy']), '-metadata', 'title='+x['title'], '-metadata', 'artist=PurpleHat Events', '-metadata', 'date='+(x.get('date') or '2027'), '-metadata', 'comment='+note, '-movflags', '+faststart', part], check=True); os.replace(part, mp4)
    if piece: return print('done in %.1f minutes: %s' % ((time.time()-T)/60, mp4), flush=True)
    ig = os.path.join(DONE, label(x, 'Instagram 1080x1920')+'.mp4'); sp.run([ffmpeg(), '-v', 'error', '-y', '-i', mp4, '-vf', 'scale=1080:1920:flags=lanczos+accurate_rnd', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-map_metadata', '0', '-movflags', '+faststart', ig], check=True)
    shutil.copy(out+'/film/%04d.jpg' % x.get('cover', B//2), os.path.join(DONE, label(x, 'cover')+'.jpg')); print('done in %.0f minutes, %.0f MB: %s' % ((time.time()-T)/60, os.path.getsize(mp4)/1e6, mp4), flush=True)
    if not os.environ.get('KEEP'): [shutil.rmtree(os.path.join(out, d)) for d in ('exr', 'jpg', 'words', 'film') if os.path.basename(out) == film and os.path.isdir(os.path.join(out, d))]
def check():
    def ok(name, good, hint=''): print(('ok      ' if good else 'MISSING ')+name+('' if good else '   -> '+hint)); return good
    import importlib.util as u; A = [ok('Python module '+m, u.find_spec(m) is not None, 'pip install '+q) for m, q in (('bpy', 'bpy==5.3.1'), ('cv2', 'opencv-python-headless'), ('numpy', 'numpy'), ('scipy', 'scipy'), ('PIL', 'pillow'), ('OpenEXR', 'OpenEXR'), ('numba', 'numba'), ('skimage', 'scikit-image'))]
    A += [ok('typeface', all(os.path.exists('%s/ttf/AnekLatin-%s.ttf' % (PHE, k)) for k in ('ExpandedExtraBold', 'ExpandedSemiBold', 'SemiBold', 'Medium', 'CondensedSemiBold', 'ExpandedMedium')), 'see MASTER-4K.md'), ok('ffmpeg', ffmpeg(), 'pip install imageio-ffmpeg'), ok('node', shutil.which('node'), 'nodejs.org')]
    e = env('call', None); A += [ok('Playwright with its Chromium', shutil.which('node') and sp.run(['node', '-e', "require('playwright').chromium.launch().then(b=>b.close())"], env=e, capture_output=True).returncode == 0, 'npm i playwright && npx playwright install chromium, in '+PHE+'/fonts')]
    g = card() if A[0] else None; print(('ok      graphics card: '+g) if g else 'none    graphics card for Blender: the processor will do it, much slower'); print('free: %.0f GB for the frames in %s' % (shutil.disk_usage(os.path.splitdrive(PHE)[0]+os.sep).free/1e9, WORK)); print('ready for a master:', ' '.join(x['folder'] for x in FILMS if ready(x)) or 'none yet'); return all(A)
if __name__ == '__main__':
    a = sys.argv[1:] or ['check']
    if a[0] == 'check': sys.exit(0 if check() else 1)
    g = card(); print('graphics card:', g or 'none, using the processor', flush=True)
    if a[0] == 'speed':
        for f in map(int, a[2:]):
            o = os.path.join(WORK, 'speed'); q = '%s/%04d.jpg' % (o, f)
            if os.path.exists(q): os.replace(q, q[:-4]+'-before.jpg')
            t = time.time(); r = sp.run(PY+['ten/run.py', 'all', str(f), str(f+1), '200', '8' if g else '3', o], env=env(a[1], g), capture_output=True, text=True); print(f, '%.0f s with start-up;' % (time.time()-t), next((l for l in r.stdout.splitlines() if 'a frame' in l), r.stderr[-1500:]), q)
    elif a[0] == 'piece': master(a[1], g, tuple(map(int, '-'.join(a[2:]).split('-'))))
    else:
        for f in ([x['folder'] for x in FILMS if ready(x)] if a[0] == 'all' else a): master(f, g)
