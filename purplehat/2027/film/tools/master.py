"""4K masters (2160 x 3840) of the films, on Linux, Windows or a Mac, with the graphics card if there is one that Blender can use. How to set up a computer: ../MASTER-4K.md
python tools/master.py check                     what this computer has and what is missing
python tools/master.py speed <film> <frame>      one frame in 4K and how long it takes
python tools/master.py piece <film> <a> <b>      frames a to b as a finished piece in 4K, with words and sound: the look, the speed and every step, before the hours are spent
python tools/master.py <film> [<film> ...]       the whole master: frames, motion between them, words, sound, encoding. What exists is kept, so it can be stopped and started again
python tools/master.py all                       every film that is ready for it, one after the other
A film is ready when its plan (which frames need rendering: ten/<film>/plan.json, reels/plans/<film>.json) and the finished 1080 film, or its draft with the sound, are there.
Made for each: the 4K master, a version for Instagram out of it, and the cover. Labels come from ../films.json.
Settings (environment): CPU=1 leaves the graphics card alone, N=<workers>, M4=<samples factor>, PHE_WORK=<folder for frames, about 12 GB a film>, MASTERS=<folder for the finished films>, KEEP=1 keeps the frames."""
import sys, os, json, re, shutil, subprocess as sp, time, glob
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(H); sys.path.insert(0, H); PY = [sys.executable, '-W', 'ignore']; FILMS = json.load(open(H+'/../films.json', encoding='utf-8'))['films']; BY = {x['folder']: x for x in FILMS}
PHE = os.path.abspath('/opt/phe'); WORK = os.environ.get('PHE_WORK', PHE+'/work/master'); DONE = os.environ.get('MASTERS', os.path.join(os.path.expanduser('~'), 'PurpleHat 2027 films in 4K')); NCPU = os.cpu_count() or 4
ORDER = 'year27 inn hi call lookup lamp way touch firstpaper dot1 wall floor handled clicker allset company dot2 mark ramzan app pivot name holi cup cable ugadi chairs changeover switch meet dot3 onbreak twomm follow formation dot4 planb waveback bonalu dot5 independence ask ganesh invisible bathukamma dasara dot6 diwali strike dot7 brief line room film twoam committee miccheck season'.split()                 # as they are posted
def ffmpeg():
    if shutil.which('ffmpeg'): return 'ffmpeg'
    try: import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError: return None
def card():
    """The name of the graphics card Blender can use, or None."""
    if os.environ.get('CPU'): return None
    r = sp.run(PY+['-c', "import sys; sys.path.insert(0, '.'); from phe3d import core; import bpy; sc = core.reset(); core.setup(); core.gpu(sc)"], env={**os.environ, 'GPU': '1'}, capture_output=True, text=True); m = re.search(r'graphics card: (.*)', r.stdout); return m.group(1) if m else None
def room_for_two():
    """Two workers keep a graphics card busy, but only from about 10 GB of its own memory; with 6 or 8 GB one is safer."""
    try: return int(sp.run(['nvidia-smi', '--query-gpu=memory.total', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.split()[0]) >= 10000
    except (OSError, ValueError, IndexError): return False
def label(x, kind='4K 2160x3840'): return re.sub(r'\s+', ' ', re.sub(r'[\\/:*?"<>|]', '', 'PurpleHat 2027 - %s - %s - %s - %s' % (x['no'], x['title'].rstrip('.?'), x['for'], kind))).strip()
def env(film, gpu): return {**os.environ, **BY.get(film, {}).get('env', {}), 'FILM': film, 'PCT': '200', 'OUT': '2160', 'PYTHON': sys.executable, 'PYTHONUTF8': '1', 'NODE_PATH': os.environ.get('NODE_PATH', PHE+'/fonts/node_modules'), **({'GPU': '1', 'THREADS': str(max(2, NCPU//2)), 'M4': os.environ.get('M4', '1.0')} if gpu else {'THREADS': '1', 'M4': os.environ.get('M4', '.34')})}
def at_once(cmds, e, log, tries=3):
    """Runs the commands side by side; one that fails is started again."""
    P = [[c, None, 0, i] for i, c in enumerate(cmds)]
    def go(p): c, x = p[0] if isinstance(p[0], tuple) else (p[0], {}); p[1] = sp.Popen(c, env={**e, **x}, stdout=open('%s-%d.log' % (log, p[3]), 'a'), stderr=sp.STDOUT); p[2] += 1
    for p in P: go(p); time.sleep(.5)
    while any(p[1] is not None for p in P):
        for p in P:
            if p[1] is not None and p[1].poll() is not None:
                if p[1].returncode and p[2] < tries: print('  a worker stopped, started again: %s-%d.log' % (log, p[3]), flush=True); go(p)
                else:
                    if p[1].returncode: raise SystemExit('stopped %d times, see %s-%d.log' % (tries, log, p[3]))
                    p[1] = None
        yield; time.sleep(5)
def sound(x): return next((p for p in ('../ready-to-post/%s.mp4' % x['file'], 'ten/%s/look/draft.mp4' % x['folder'], 'ten/%s/look/sound.m4a' % x['folder']) if os.path.exists(p)), None)          # the finished film's own sound; until it is there, the draft's
def plan(x): return 'reels/plans/%s.json' % x['reel'] if x.get('reel') else 'ten/%s/plan.json' % x['folder']
def ready(x): return os.path.exists(plan(x)) and bool(sound(x))
def words(x, out, A, B, n, K, cut, e):
    """The words over the finished pictures: out/jpg -> out/film. The films made before the series have their own ways; in some the words stand in the scene."""
    kind, C = x.get('words', 'ten'), [cut(B, i) for i in range(K)]; node = lambda js: [['node', js, out+'/words', '2160', *c.split('-')] for c in C]
    if kind == 'none': return os.path.exists(out+'/film') or os.rename(out+'/jpg', out+'/film')
    if kind == 'room': J = [[PY+['room/caps.py', out+'/jpg', out+'/film', c] for c in C]]
    elif kind == 'line':                                                                          # what passes in front of the words, and over the frame, is rendered on its own; from frame 620 the end is drawn out of frames 0, 12 and 619
        J = [[(PY+['line/depth.py', w, out+'/'+w, '%d-%d' % (A, min(B, n)), '100', '8'], {'PART': '%d/%d' % (i, K)}) for i in range(K)] for w in ('matte', 'pop')]+[node('line/type/type.js'), [(PY+['line/caps.py', out+'/jpg', out+'/words', out+'/film', c], {'MATTE': out+'/matte', 'POP': out+'/pop'}) for c in C]]
    else: J = [node('ten/type/type.js'), [PY+['ten/caps.py', out+'/jpg', out+'/words', out+'/film', c] for c in C]]
    for i, j in enumerate(J):
        for _ in at_once(j, e, '%s/words%d' % (out, i)): pass
    soft = [] if x.get('reel') else json.loads(sp.run(PY+['-c', "import json; from ten import film; print(json.dumps(getattr(film.E, 'SOFT', ())))"], env={**e, 'PYTHONPATH': H}, capture_output=True, text=True, check=True).stdout.split('\n')[-2])          # places that would flash too often: (first, last, strength)
    if soft and (A, B) == (0, n): sp.run(PY+['line/calm.py', out+'/film', out+'/calm', ','.join('%d-%d' % tuple(q[:2]) for q in soft), str(max(q[2] for q in soft))], env={**e, 'WORDS': out+'/words'}, check=True); os.rename(out+'/film', out+'/raw'); os.rename(out+'/calm', out+'/film')
    if kind == 'line' and (A, B) == (0, x['end']):                                                # two places flash more than three times a second without this
        sp.run(PY+['line/calm.py', out+'/film', out+'/calm', '46-104,246-296', '.75'], env=e, check=True); os.rename(out+'/film', out+'/raw'); os.rename(out+'/calm', out+'/film')
def frames(film, reel, out, gpu, e):
    """Renders what is missing of a plan."""
    Q = PY+['reels/quick.py']; need = len(json.load(open(out+'/plan.json'))['spp'])
    have = lambda: len(glob.glob(out+'/exr/*.json'))
    for d in glob.glob(out+'/lock/*'): os.rmdir(d)                                              # left behind by workers that were switched off
    N = int(os.environ.get('N', (1+room_for_two()) if gpu else NCPU)); print('%s: %d of %d frames there, %d workers on %s' % (film, have(), need, N, gpu or 'the processor'), flush=True); t0, h0, t1 = time.time(), have(), 0
    if have() < need:
        for _ in at_once([Q+['render', reel, out]]*N, {**e, 'BLOCK': '8', 'HOURS': '96'}, out+'/render'):
            if time.time()-t1 > 60 and have() > h0: t1 = time.time(); r = (t1-t0)/(have()-h0); print('  %s %d of %d frames, %.1f s a frame, about %.0f minutes to go' % (time.strftime('%H:%M'), have(), need, r, (need-have())*r/60), flush=True)
    if have() < need: raise SystemExit('%d frames are missing, see %s/render-*.log' % (need-have(), out))
def closing(gpu):
    """The shared closing shot of the short reels (ten/card/): rendered once, without its words."""
    out = os.path.join(WORK, 'card'); e = env('card', gpu); Q = PY+['reels/quick.py']
    if len(glob.glob(out+'/film/*.jpg')) == 96: return
    os.makedirs(out, exist_ok=True); shutil.rmtree(out+'/film', ignore_errors=True)
    if not os.path.exists(out+'/plan.json'): sp.run(Q+['master', 'series', 'ten/card/plan.json', out], env=e, check=True)
    frames('card', 'series', out, gpu, e); K = min(int(os.environ.get('NF', 6)), NCPU)
    for _ in at_once([Q+['join', 'series', out, '%d-%d' % (96*i//K, 96*(i+1)//K)] for i in range(K)], e, out+'/join'): pass
    os.rename(out+'/jpg', out+'/film')
def turned(mp4, n):
    """A master from before "turn" was known here: its pictures n frames further on, those before them at its end; the sound was right already."""
    part = mp4[:-4]+'.part.mp4'; sp.run([ffmpeg(), '-v', 'error', '-y', '-i', mp4, '-filter_complex', '[0:v]split[a][b];[a]trim=start_frame=%d,setpts=PTS-STARTPTS[c];[b]trim=end_frame=%d,setpts=PTS-STARTPTS[d];[c][d]concat[v]' % (n, n), '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-map_metadata', '0', '-movflags', '+faststart', part], check=True); os.replace(part, mp4)
def resound(mp4, src):
    """A master from the time when only the draft's sound was there: the finished film's sound goes in, the picture stays as it is."""
    part = mp4[:-4]+'.part.mp4'; sp.run([ffmpeg(), '-v', 'error', '-y', '-i', mp4, '-i', src, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-map_metadata', '0', '-movflags', '+faststart', part], check=True); os.replace(part, mp4)
def small(mp4, x):
    """The version for Instagram, out of the 4K master."""
    ig = os.path.join(DONE, label(x, 'Instagram 1080x1920')+'.mp4'); sp.run([ffmpeg(), '-v', 'error', '-y', '-i', mp4, '-vf', 'scale=1080:1920:flags=lanczos+accurate_rnd', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-map_metadata', '0', '-movflags', '+faststart', ig], check=True)
def master(film, gpu, piece=None):
    x = BY[film]; out = os.path.join(WORK, film+('-%d-%d' % piece if piece else '')); mp4 = os.path.join(DONE, label(x, '4K 2160x3840'+(' piece %d to %d' % piece if piece else ''))+'.mp4'); src = sound(x)
    turn = x.get('turn', 0); mark = os.path.join(WORK, film+'-turned.txt')                   # the finished film begins at this frame, those before it follow at its end; its sound is made that way
    made = os.path.join(WORK, film+'-made.json'); was = json.load(open(made)) if os.path.exists(made) else {}; old = lambda k: not piece and was.get(k, 1) < x.get(k, 1)                    # a film that was changed later has a higher number in films.json: "edition" (make it again) or "sound" (only its sound)
    def note_made(): os.makedirs(WORK, exist_ok=True); json.dump({k: x.get(k, 1) for k in ('edition', 'sound')}, open(made, 'w'))
    if os.path.exists(mp4) and old('edition'): print('changed since its master was made, so it is made again:', film, flush=True)
    elif os.path.exists(mp4):
        if turn and not piece and not os.path.exists(mark): turned(mp4, turn); small(mp4, x); open(mark, 'w').close(); print('sound and picture brought together:', mp4)
        if old('sound') and src: resound(mp4, src); small(mp4, x); note_made(); print('the finished sound put in:', mp4)
        return print('there already:', mp4)
    if not ready(x): return print('not ready yet:', film, '(needs %s, and the finished film or its draft)' % plan(x))
    seen = out+'/pictures.txt'                                                                   # "pictures" in films.json: frames of an older version are not used
    if os.path.isdir(out) and (int(open(seen).read()) if os.path.exists(seen) else 1) < x.get('pictures', 1): glob.glob(out+'/exr/*') and print('  the frames there are from an older version of the film, they are rendered again', flush=True); shutil.rmtree(out)
    os.makedirs(out, exist_ok=True); os.makedirs(DONE, exist_ok=True); open(seen, 'w').write(str(x.get('pictures', 1))); e = env(film, gpu); Q = PY+['reels/quick.py']; T = time.time()
    reel = x.get('reel', 'series'); prep = ('%s/prepare.py' if x.get('reel') else 'ten/%s/prepare.py') % film
    if os.path.exists(prep): sp.run(PY+[prep], env={**e, 'PYTHONPATH': H}, check=True)      # simulations and pictures the sets load
    if not os.path.exists(out+'/plan.json'): sp.run(Q+['master', reel, plan(x), out], env=e, check=True)
    p = json.load(open(out+'/plan.json'))
    if piece:                                                                                   # only the rendered frames this piece needs
        K = sorted(map(int, p['spp'])); lo, hi = max(k for k in K if k <= piece[0]), min([k for k in K if k >= piece[1]-1] or [K[-1]]); p['spp'] = {k: v for k, v in p['spp'].items() if lo <= int(k) <= hi}; json.dump(p, open(out+'/plan.json', 'w'))
    n = p['n']; end = (x.get('end') or n) if x.get('reel') else int(sp.run(PY+['-c', "from ten import film; print(film.END)"], env={**e, 'PYTHONPATH': H}, capture_output=True, text=True, check=True).stdout.split()[-1]); A, B = piece or (0, end); n = min(n, B)
    frames(film, reel, out, gpu, e)
    K = min(int(os.environ.get('NF', 6)), NCPU); cut = lambda m, i: '%d-%d' % (A+(m-A)*i//K, A+(m-A)*(i+1)//K); print('  finishing, words, encoding', time.strftime('%H:%M'), flush=True)
    if not piece: [shutil.rmtree(os.path.join(out, d), ignore_errors=True) for d in ('film', 'raw', 'calm', 'ending', 'turned')]                                  # half finished work of an earlier start
    if not os.path.isdir(out+'/film') or x.get('words') != 'none':
        for _ in at_once([Q+['join', reel, out, cut(n, i)] for i in range(K)], e, out+'/join'): pass
        words(x, out, A, B, n, K, cut, e)
    if not piece:
        for r, k in x.get('calm', ()): sp.run(PY+['line/calm.py', out+'/film', out+'/calm', r, str(k)], env=e, check=True); shutil.rmtree(out+'/film'); os.rename(out+'/calm', out+'/film')          # places that flash more than three times a second
        if x.get('ending'):                                                                     # the question and the button, for the films from before ten/CTA.md
            if x['ending'] == 'card': closing(gpu)
            if x['ending'] == 'own': sp.run(PY+['ten/%s/question.py' % film, out+'/film', out+'/ending'], env=e, check=True); shutil.rmtree(out+'/film'); os.rename(out+'/ending/out', out+'/film'); shutil.rmtree(out+'/ending')
            else: sp.run(PY+['tools/ending.py', film, 'frames', out], env=e, check=True)
            B = len(glob.glob(out+'/film/*.jpg'))
    if turn and not piece: os.rename(out+'/film', out+'/turned'); os.mkdir(out+'/film'); [os.rename('%s/turned/%04d.jpg' % (out, (i+turn) % B), '%s/film/%04d.jpg' % (out, i)) for i in range(B)]; os.rmdir(out+'/turned'); open(mark, 'w').close()
    m = len(glob.glob(out+'/film/*.jpg'))
    if m != B-A: raise SystemExit('%d finished frames instead of %d, see %s' % (m, B-A, out))
    q = [] if piece else [float(v) for v in re.findall(r'most flashes in a second: ([\d.]+)', sp.run(PY+['tools/flicker.py', out+'/film', str(B)], capture_output=True, text=True).stdout)]
    if q: print('  at most %.1f flashes in a second%s' % (max(q), '' if max(q) <= 3 else ': TOO MANY (3 is the limit), tell the person'), flush=True)
    note = '%s. %s. 2160 x 3840, 24 pictures a second, rendered in 4K. PurpleHat Events, purplehatevents.in' % (x['for'], ('For '+x['date']) if x.get('date') else 'Any day'); part = mp4[:-4]+'.part.mp4'
    sp.run([ffmpeg(), '-v', 'error', '-y', '-framerate', '24', '-start_number', str(A), '-i', out+'/film/%04d.jpg', '-ss', '%.5f' % (max(0, A-turn)/24), '-t', '%.5f' % ((B-A)/24), '-i', src, '-map', '0:v', '-map', '1:a', '-vf', 'scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p', '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'medium'), '-crf', os.environ.get('CRF', '17'), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', *(['-c:a', 'aac', '-b:a', '320k'] if piece else ['-c:a', 'copy']), '-metadata', 'title='+x['title'], '-metadata', 'artist=PurpleHat Events', '-metadata', 'date='+(x.get('date') or '2027'), '-metadata', 'comment='+note, '-movflags', '+faststart', part], check=True); os.replace(part, mp4)
    if piece: return print('done in %.1f minutes: %s' % ((time.time()-T)/60, mp4), flush=True)
    small(mp4, x); note_made()
    own = '../ready-to-post/%s.jpg' % x['file']; big = 'cover' in x or not os.path.exists(own); shutil.copy(out+'/film/%04d.jpg' % x.get('cover', B//2) if big else own, os.path.join(DONE, label(x, 'cover')+'.jpg')); print('done in %.0f minutes, %.0f MB: %s' % ((time.time()-T)/60, os.path.getsize(mp4)/1e6, mp4), flush=True)
    if not os.environ.get('KEEP'): [shutil.rmtree(os.path.join(out, d)) for d in ('exr', 'jpg', 'words', 'film', 'raw', 'matte', 'pop') if os.path.basename(out) == film and os.path.isdir(os.path.join(out, d))]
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
        for f in ([f for f in ORDER+[x['folder'] for x in FILMS if x['folder'] not in ORDER] if ready(BY[f])] if a[0] == 'all' else a):
            try: master(f, g)
            except (SystemExit, sp.CalledProcessError, OSError, AssertionError) as x: print('STOPPED', f, str(x)[:400], flush=True)                            # go on with the next one; the same command again picks this one up
