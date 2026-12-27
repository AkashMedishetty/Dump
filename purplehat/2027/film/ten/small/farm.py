"""Renders the New Year film "It starts small." on a computer with a graphics card, and goes on for as long as corrections come in.
    python ten/small/farm.py            (started in purplehat/2027/film, with the Python of /opt/phe/b3d; everything it needs is in ../MASTER-4K.md, section 2)
What it does, over and over: git pull; read ten/small/takes.json; render what is missing of every shot (a shot whose number there has gone up is made anew, the others stay); put small previews and a short report on the branch claude/laptop-previews;
when all shots are there: words, sound, and the finished film in 1080 x 1920 in the folder "PurpleHat 2027 films in 4K" of the person's home folder. It can be stopped (Ctrl+C) and started again at any time: finished frames stay. {"stop": true} in takes.json ends it.
It only writes into /opt/phe/cache, /opt/phe/work/small and that one folder. Settings (environment): CPU=1 leaves the graphics card alone, ONCE=1 ends after one round, NOPUSH=1 sends nothing."""
import os, sys, json, subprocess as sp, time, glob, shutil, re
H = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(H); sys.path.insert(0, H); ME = 'ten/small/'; PY = [sys.executable, '-W', 'ignore']; PHE = os.path.abspath('/opt/phe'); WORK = os.environ.get('SMALL_WORK', PHE+'/work/small').replace('\\', '/'); DONE = os.path.join(os.path.expanduser('~'), 'PurpleHat 2027 films in 4K'); OUT = WORK+'/send'; TITLE = 'PurpleHat 2027 - New Year - It starts small'
GPU = not os.environ.get('CPU'); ENV = {**os.environ, 'FILM': 'small', 'PYTHONUTF8': '1', 'PYTHON': sys.executable, 'NODE_PATH': os.environ.get('NODE_PATH', PHE+'/fonts/node_modules'), 'THREADS': str(max(2, (os.cpu_count() or 4)//2 if GPU else (os.cpu_count() or 4))), **({'GPU': '1'} if GPU else {})}; REPORT = dict(shots={}, notes=[], seconds={})
THINGS = 'hdri:overcast_soil_puresky:4k hdri:docklands_01:4k hdri:goegap:4k hdri:snowy_field:4k tex:fabric_leather_02:2k tex:asphalt_02:2k tex:mud_cracked_dry_03:4k tex:mud_cracked_dry_03:2k tex:snow_02:2k tex:decrepit_wallpaper:2k tex:old_wood_floor:2k tex:damaged_plaster:2k tex:pavement_03:2k model:vintage_pocket_watch:4k model:dutch_ship_large_01:1k model:rubber_duck_toy:2k model:Rockingchair_01:2k model:quiver_tree_01:1k model:dead_quiver_trunk:1k model:flower_ursinia:1k model:flower_gazania:1k model:flower_empodium:1k model:CoffeeCart_01:1k model:brass_pan_01:1k model:food_lime_01:1k model:yellow_onion:1k model:wheelchair_01:1k'.split()
def say(*a): t = time.strftime('%H:%M ')+' '.join(map(str, a)); print(t, flush=True); REPORT['notes'] = (REPORT['notes']+[t])[-40:]
def ffmpeg():
    if shutil.which('ffmpeg'): return 'ffmpeg'
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def git(*a, cwd=None): r = sp.run(['git', *a], cwd=cwd, capture_output=True, text=True, stdin=sp.DEVNULL); return r.returncode, (r.stdout+r.stderr).strip()
def pull(t=[0.]):
    if os.environ.get('NOPULL') or time.time()-t[0] < 45: return
    t[0] = time.time(); k, o = git('pull', '--ff-only', '-q'); k and say('git pull did not work:', o[-300:])
def takes(): return json.load(open(os.environ.get('TAKES', ME+'takes.json'), encoding='utf-8'))
def cuts():
    r = sp.run(PY+['-c', "import sys, json; sys.path.insert(0, '.'); from ten.small.edit import CUTS, END; print(json.dumps([CUTS, END]))"], capture_output=True, text=True, env=ENV, check=True); C, E = json.loads(r.stdout.strip().split('\n')[-1]); return [tuple(c) for c in C], E
def folder(s, T): return '%s/%s-%d' % (WORK, s, T['shots'].get(s, 1))
def have(d): return {int(os.path.basename(f)[:-4]) for f in glob.glob(d+'/[0-9]*.jpg')}
def clip(d, a, b, out, h=960, crf=27, sound=None):
    x = ['-framerate', '24', '-start_number', str(a), '-i', d+'/%04d.jpg']+(['-i', sound] if sound else [])+['-frames:v', str(b-a), '-vf', 'scale=-2:%d:in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p' % h, '-c:v', 'libx264', '-preset', 'slow' if h > 1000 else 'medium', '-crf', str(crf), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']+(['-c:a', 'aac', '-b:a', '256k' if h > 1000 else '128k'] if sound else [])+['-movflags', '+faststart', out]; r = sp.run([ffmpeg(), '-v', 'error', '-y', *x], capture_output=True, text=True, stdin=sp.DEVNULL); r.returncode and say('film piece failed', out, r.stderr[-300:]); return r.returncode == 0
def send(why, L=[0]):
    """The previews and the report go to a branch of their own, always as one single commit."""
    os.makedirs(OUT, exist_ok=True); json.dump({**REPORT, 'time': time.strftime('%Y-%m-%d %H:%M:%S')}, open(OUT+'/report.json', 'w', encoding='utf-8'), indent=1)
    if os.environ.get('NOPUSH'): return
    if not os.path.isdir(OUT+'/.git'): git('init', '-q', cwd=OUT); git('remote', 'add', 'origin', git('remote', 'get-url', 'origin')[1], cwd=OUT)
    git('checkout', '-q', '--orphan', 'x%d' % time.time(), cwd=OUT); git('add', '-A', cwd=OUT); git('-c', 'user.name=laptop', '-c', 'user.email=laptop@localhost', 'commit', '-q', '-m', 'Previews: '+why, cwd=OUT); k, o = git('push', '-q', '-f', 'origin', 'HEAD:refs/heads/claude/laptop-previews', cwd=OUT)
    if k: say('PUSH FAILED (the previews stay in %s):' % OUT, o[-300:])
    else: print('  sent:', why, flush=True)
def card():
    """The name of the graphics card Blender can use, or None."""
    r = sp.run(PY+['-c', "import sys; sys.path.insert(0, '.'); from phe3d import core; import bpy; sc = core.reset(); core.setup(); core.gpu(sc)"], env={**os.environ, 'GPU': '1'}, capture_output=True, text=True); m = re.search(r'graphics card: (.*)', r.stdout); return m.group(1) if m else None
def get_things():
    if os.path.exists(WORK+'/things-1'): return
    say('fetching skies, surfaces and scanned things (about 1 GB, once)'); r = sp.run(PY+[ME+'ph.py', *THINGS], env=ENV); 
    if r.returncode: raise SystemExit('the things could not be fetched')
    os.makedirs(WORK, exist_ok=True); open(WORK+'/things-1', 'w').close()
def shot(s, a, b, T, C=30):
    """Renders what is missing, a piece at a time, so that a correction can come in between."""
    d = folder(s, T); k = T.get('keep', {}).get(s)                                            # [old take, first, last+1]: pictures a correction does not touch are taken over from an older take
    if k and k[0] != T['shots'].get(s, 1) and not os.path.isdir(d) and os.path.isdir('%s/%s-%d' % (WORK, s, k[0])):
        o = '%s/%s-%d' % (WORK, s, k[0]); os.makedirs(d+'/m', exist_ok=True)
        for g in range(k[1], k[2]):
            for x in ('%04d.jpg' % g, 'm/%04d.png' % g): os.path.exists(o+'/'+x) and shutil.copyfile(o+'/'+x, d+'/'+x)
        say('%s: took over %d pictures from take %d' % (s, len(have(d)), k[0]))
    os.makedirs(d, exist_ok=True); [os.rmdir(x) for x in glob.glob(d+'/.[0-9]*') if os.path.isdir(x)]; miss = sorted(set(range(a, b))-have(d))
    if not miss: return False
    x = miss[0]; y = min(b, x+C); t = time.time(); n = len(have(d)); log = '%s/%s.log' % (WORK, s); r = sp.run(PY+[ME+'run.py', s, str(x), str(y), str(T['size']), str(T['samples']), d], env={**ENV, 'BLOCK': '999'}, stdout=open(log, 'w'), stderr=sp.STDOUT); m = len(have(d))-n
    if r.returncode or not m: REPORT['shots'][s] = 'FAILED'; tail = open(log, encoding='utf-8', errors='ignore').read()[-1500:]; say(s, 'stopped with an error:', tail); send(s+' failed'); BAD[s] = (T['shots'].get(s, 1), BAD.get(s, (0, 0))[1]+1); return True
    q = (time.time()-t)/m; REPORT['seconds'][s] = round(q, 1); REPORT['shots'][s] = '%d of %d' % (len(have(d)), b-a); say('%s: %d of %d frames, %.1f s a frame' % (s, len(have(d)), b-a, q))
    if len(have(d)) >= b-a: REPORT['shots'][s] = 'take %d finished' % T['shots'].get(s, 1); [os.remove(f) for f in glob.glob(OUT+'/%s-*.mp4' % s)]; os.makedirs(OUT, exist_ok=True); clip(d, a, b, '%s/%s-%d.mp4' % (OUT, s, T['shots'].get(s, 1))); send(s)
    else: send('%s %d of %d' % (s, len(have(d)), b-a))
    return True
BAD = {}
def film(T, C, END):
    """All shots are there: one folder, the words, the sound, the film."""
    F = WORK+'/film'; key = json.dumps([T, C]); K = WORK+'/film.key'
    if os.path.exists(K) and open(K).read() == key: return
    say('all shots are there, putting the film together'); shutil.rmtree(F, ignore_errors=True); os.makedirs(F+'/jpg/m')
    for s, a, b in C:
        d = folder(s, T)
        for f in range(a, b): shutil.copyfile('%s/%04d.jpg' % (d, f), '%s/jpg/%04d.jpg' % (F, f)); m = '%s/m/%04d.png' % (d, f); os.path.exists(m) and shutil.copyfile(m, '%s/jpg/m/%04d.png' % (F, f))
    w = str(1080*T['size']//100); N = max(2, min(6, (os.cpu_count() or 4)//2)); P = [(END*i//N, END*(i+1)//N) for i in range(N)]
    for js in (lambda a, b: ['node', 'ten/type/type.js', F+'/words', w, str(a), str(b)], lambda a, b: PY+['ten/caps.py', F+'/jpg', F+'/words', F+'/out', '%d-%d' % (a, b)]):
        Q = [sp.Popen(js(a, b), env={**ENV, 'MATTE': F+'/jpg/m'}) for a, b in P]
        if any([q.wait() for q in Q]): say('the words did not work'); return
    snd = ME+'look/sound.m4a'; os.makedirs(DONE, exist_ok=True); n = TITLE+' - film %d - 1080x1920.mp4' % T['film']; clip(F+'/out', 0, END, F+'/film.mp4', 1920, 17, snd) and shutil.copyfile(F+'/film.mp4', os.path.join(DONE, n)); clip(F+'/out', 0, END, OUT+'/film.mp4', 960, 25, snd); r = sp.run(PY+['tools/flicker.py', F+'/out', str(END)], env=ENV, capture_output=True, text=True); REPORT['flicker'] = r.stdout[-400:]; open(K, 'w').write(key); say('the film is ready:', os.path.join(DONE, n)); send('film %d' % T['film'])
def others(T):
    """Other films that use the same helper. takes.json: "others": ["ten/nextroom/laptop.json"]. In that file:
    {"film": "nextroom", "prepared": 1, "prepare": [[command after python], ...], "finish": [[command], ...], "result": "film.mp4", "title": "...", "shots": [{"shot": "n01_send", "take": 1, "frames": [0, 54], "run": ["ten/run.py", "n01_send", "{a}", "{b}", "100", "24"], "out": "/opt/phe/...", "piece": 30}, ...]}
    A shot is made anew when its take changes. A prepare or finish command that begins with ! is not a Python file but a program (node, ffmpeg)."""
    def go(c, J, log): c = [ffmpeg() if w == '!ffmpeg' else w[1:] if w[:1] == '!' else w for w in c]; return sp.run(c if os.path.basename(c[0]).split('.')[0] in ('node', 'ffmpeg') or 'ffmpeg' in c[0] else PY+c, env={**ENV, 'FILM': J.get('film', 'small'), **J.get('env', {})}, stdin=sp.DEVNULL, stdout=open(log, 'w'), stderr=sp.STDOUT).returncode
    end = lambda log: open(log, encoding='utf-8', errors='ignore').read()[-1500:]
    for p in T.get('others', []):
        if not os.path.exists(p): continue
        J = json.load(open(p, encoding='utf-8')); tag = os.path.basename(os.path.dirname(p)); mark = '%s/%s-prepared-%s' % (WORK, tag, J.get('prepared', 1))
        if not os.path.exists(mark):
            if BAD.get(mark, (0, 0))[1] >= 2: continue
            for i, c in enumerate(J.get('prepare', [])):
                say(tag, 'prepares:', ' '.join(c)[:120])
                if go(c, J, '%s/%s-prepare%d.log' % (WORK, tag, i)): say(tag, 'could not be prepared:', end('%s/%s-prepare%d.log' % (WORK, tag, i))); BAD[mark] = (0, BAD.get(mark, (0, 0))[1]+1); send(tag+' prepare failed'); return True
            open(mark, 'w').close()
        for S in J['shots']:
            n, tk, (a, b), d = tag+'-'+S['shot'], S.get('take', 1), S['frames'], S['out']; tf = d+'/take.txt'; os.makedirs(d, exist_ok=True)
            if (open(tf).read() if os.path.exists(tf) else '') != str(tk): [os.remove(f) for q in (d, S.get('mask')) if q for f in glob.glob(q+'/[0-9]*.*')]; open(tf, 'w').write(str(tk))
            miss = sorted(set(range(a, b))-have(d))
            if not miss or (BAD.get(n, (0, 0))[0] == tk and BAD[n][1] >= 2): continue
            x = miss[0]; y = min(b, x+S.get('piece', 30)); t = time.time(); h = len(have(d)); log = '%s/%s.log' % (WORK, n); k = go([w.replace('{a}', str(x)).replace('{b}', str(y)) for w in S['run']], J, log); m = len(have(d))-h
            if k or not m: REPORT['shots'][n] = 'FAILED'; say(n, 'stopped with an error:', end(log)); BAD[n] = (tk, BAD.get(n, (0, 0))[1]+1); send(n+' failed'); return True
            q = (time.time()-t)/m; REPORT['seconds'][n] = round(q, 1); w = len(set(range(a, b)) & have(d)); REPORT['shots'][n] = '%d of %d' % (w, b-a); say('%s: %d of %d frames, %.1f s a frame' % (n, w, b-a, q))
            if w >= b-a: REPORT['shots'][n] = 'take %d finished' % tk; os.makedirs(OUT, exist_ok=True); [os.remove(f) for f in glob.glob(OUT+'/%s-*.mp4' % n)]; clip(d, a, b, '%s/%s-%d.mp4' % (OUT, n, tk))
            send('%s %d of %d' % (n, w, b-a)); return True
        key = json.dumps(J); K = '%s/%s.key' % (WORK, tag)
        if J.get('finish') and all(len(set(range(*S['frames']))-have(S['out'])) == 0 for S in J['shots']) and (open(K).read() if os.path.exists(K) else '') != key:
            open(K, 'w').write(key)
            for i, c in enumerate(J['finish']):
                if go(c, J, '%s/%s-finish%d.log' % (WORK, tag, i)): say(tag, 'could not be finished:', end('%s/%s-finish%d.log' % (WORK, tag, i))); send(tag+' finish failed'); return True
            r = J.get('result')
            if r and os.path.exists(r): os.makedirs(DONE, exist_ok=True); shutil.copyfile(r, os.path.join(DONE, J.get('title', tag)+'.mp4')); sp.run([ffmpeg(), '-v', 'error', '-y', '-i', r, '-vf', 'scale=540:-2', '-c:v', 'libx264', '-crf', '25', '-c:a', 'aac', '-b:a', '128k', OUT+'/%s-film.mp4' % tag], stdin=sp.DEVNULL)
            say(tag, 'is ready'); send(tag+' film'); return True
    return False
def main():
    os.makedirs(WORK, exist_ok=True); pull(); REPORT['computer'] = '%s, %s, %d processors, %.0f GB free' % (os.environ.get('COMPUTERNAME', ''), card() or 'NO GRAPHICS CARD FOUND', os.cpu_count() or 0, shutil.disk_usage(WORK).free/1e9); say('started on', REPORT['computer']); send('started'); get_things(); send('things are there'); idle = 0
    own = open(ME+'farm.py', encoding='utf-8').read()
    while True:
        pull(); T = takes(); C, END = cuts(); did = False
        if open(ME+'farm.py', encoding='utf-8').read() != own: say('the helper itself has been corrected, starting again'); os.environ['AGAIN'] = '1'; sys.exit(sp.call(PY+[ME+'farm.py'], env={**os.environ}))
        if T.get('stop'): return say('stop is set in takes.json, good bye')
        for s, a, b in sorted(C, key=lambda c: T.get('first', []).index(c[0]) if c[0] in T.get('first', []) else 99):
            if BAD.get(s, (0, 0))[0] == T['shots'].get(s, 1) and BAD[s][1] >= 2: continue               # it failed twice as it is: wait for a correction
            if shot(s, a, b, T): did = True; break
        if did: idle = 0; continue
        if all(len(have(folder(s, T))) >= b-a for s, a, b in C): film(T, C, END)
        if others(T): idle = 0; continue
        if os.environ.get('ONCE'): return
        idle += 1; idle == 1 and say('nothing to do, waiting for corrections'); time.sleep(60)
if __name__ == '__main__': main()
