"""Another film as a guest of the helper that renders this one (farm.py): its shots appear in the list of cuts under names that begin with nr-, their pictures are numbered from 2000 on.
run.py hands such a name over to main(). nr-try is one picture of every shot, to see whether everything runs on that computer; nr-film puts the finished film together; nr-fps is the flight through the telephone in 60 pictures a second, to compare (../smooth.py); nr-post is the version to post (post.py); nr-4k-room, nr-4k-late and nr-4k-small are the films in 4K (../big.py), nr-4k-room-film and so on put them together, nr-4k-room-send and so on deliver them; nr-4k-week-send delivers "Which week is yours?", which tools/master.py finished in 4K on that computer long ago."""
import sys, os, json, glob, shutil, subprocess as sp, time; H = os.path.dirname(os.path.abspath(__file__)); OFF, TRY, FILM, FPS, POST = 2000, 3000, 4000, 5000, 6000; BIG = dict(room=(10000, 912), small=(20000, 1128), late=(40000, 1200)); LATE = (('l01_door', 0, 96), ('l12_light', 828, 888), ('l13_in', 888, 960), ('l16_ducks', 1116, 1200)); LN = 30000; SEND = dict(room='PhE-The-next-room-38s-4K.mp4', late='PhE-Sorry-were-late-50s-4K.mp4', week='PhE-Which-week-is-yours-33s-4K.mp4'); LIST = H+'/../nextroom/laptop.json'; TAG = 'nr'
def jobs(): return json.load(open(LIST, encoding='utf-8'))
def cuts(which):
    """What the helper sees: which = 'try', 'shots' or 'film'."""
    J = jobs(); o = []
    if 'try' in which: o.append(('nr-try', TRY, TRY+len(J['shots'])))
    if 'shots' in which: o += [('nr-'+S['shot'], OFF+S['frames'][0], OFF+S['frames'][1]) for S in J['shots']]
    if 'film' in which: o.append(('nr-film', FILM, FILM+1))
    if 'fps' in which: o.append(('nr-fps', FPS, FPS+210))
    if 'post' in which: o.append(('nr-post', POST, POST+1))
    if 'late' in which: o += [('nr-late-'+s, LN+a, LN+b) for s, a, b in LATE]+[('nr-late-film', LN+5000, LN+5001)]
    for k, (n, m) in BIG.items(): o += [('nr-4k-'+k, n, n+m), ('nr-4k-%s-film' % k, n+5000, n+5001)]+([('nr-4k-%s-send' % k, n+6000, n+6001)] if k in SEND else []) if '4k-'+k in which else []
    if '4k-week' in which: o.append(('nr-4k-week-send', 50000, 50001))
    return tuple(o)
def call(c, log): return sp.run([sys.executable, '-W', 'ignore', *c], env={**os.environ, **jobs().get('env', {}), 'PYTHONUTF8': '1'}, stdin=sp.DEVNULL, stdout=open(log, 'w'), stderr=sp.STDOUT).returncode
def tail(log): return open(log, encoding='utf-8', errors='ignore').read()[-1800:]
def finished(title):
    """The 4K master of a film that tools/master.py has made on this computer, or '' and what was found instead."""
    F = 'PurpleHat 2027 films in 4K'; D = [d for d in [os.environ.get('MASTERS', ''), os.path.join(os.path.expanduser('~'), F)]+[c+':/'+F for c in 'CDEFGH' if os.name == 'nt'] if d and os.path.isdir(d)]; M = [f for d in D for f in sorted(glob.glob(glob.escape(d)+'/*4K 2160x3840.mp4'))]
    return next((f for f in M if title in os.path.basename(f)), ''), 'NOT DELIVERED: %d folders "%s" here, %d films in 4K in them, none is called "%s"' % (len(D), F, len(M), title)
def main(name, f0, f1, pct, spp, out, *_):
    name = name[3:]; f0, f1 = int(f0), int(f1); os.makedirs(out, exist_ok=True); J = jobs(); send = os.path.join(os.path.dirname(out), 'send'); os.makedirs(send, exist_ok=True); fill = lambda S, a, b: [w.replace('{a}', str(a)).replace('{b}', str(b)) for w in S['run']]
    if name == 'try':
        R = {}
        for i, S in enumerate(J['shots']):
            if not f0 <= TRY+i < f1: continue
            m = sum(S['frames'])//2; log = '%s/%s.log' % (out, S['shot']); t = time.time(); k = call(fill(S, m, m+1), log); p = '%s/%04d.jpg' % (S['out'], m); ok = os.path.exists(p); R[S['shot']] = dict(seconds=round(time.time()-t, 1), ok=ok, error='' if ok else tail(log))
            if ok: shutil.copyfile(p, '%s/%04d.jpg' % (out, TRY+i))
            else: import numpy as np, cv2; cv2.imwrite('%s/%04d.jpg' % (out, TRY+i), np.full((1920, 1080, 3), (30, 30, 200), np.uint8))
            json.dump(R, open(send+'/nr-try.json', 'w'), indent=1); print(S['shot'], R[S['shot']], flush=True)
        return
    if name == 'film':
        log = out+'/film.log'; k = call(['ten/nextroom/laptop.py', 'film'], log); r = J.get('result', '/opt/phe/work/nextroom/film.mp4'); s = J.get('small', '/opt/phe/work/nextroom/film-540.mp4')
        if k or not os.path.exists(r): print(tail(log)); sys.exit(1)
        done = os.path.join(os.path.expanduser('~'), 'PurpleHat 2027 films in 4K'); os.makedirs(done, exist_ok=True); shutil.copyfile(r, os.path.join(done, 'PurpleHat 2027 - New Year - The next room - film %s - 1080x1920.mp4' % json.load(open(H+'/takes.json', encoding='utf-8'))['shots'].get('nr-film', 1))); os.path.exists(s) and shutil.copyfile(s, send+'/nr-film.mp4'); shutil.copyfile(sorted(glob.glob(J['shots'][-1]['out']+'/[0-9]*.jpg'))[-1], '%s/%04d.jpg' % (out, FILM)); return
    if name == 'post':                                                                       # "The next room." in full size, under 40 MB, along with the previews
        from ten.nextroom.laptop import ffmpeg, SOUND; from ten.nextroom.edit import END as E; from ten.small.post import post; F = '/opt/phe/work/nextroom/film/out'
        post(ffmpeg(), F, E, SOUND, send+'/nr-film-full.mp4'); import numpy as np, cv2; cv2.imwrite('%s/%04d.jpg' % (out, f0), np.full((960, 540, 3), (30, 140, 30), np.uint8)); return
    if name[:5] == 'late-':                                                                  # "Sorry we're late." (../late): its four new shots, and the film
        log = out+'/run.log'
        if name == 'late-film':
            r = call(['ten/late/film.py', 'laptop'], log); print(tail(log))
            if not r: import numpy as np, cv2; cv2.imwrite('%s/%04d.jpg' % (out, f0), np.full((960, 540, 3), (30, 140, 30), np.uint8))
            sys.exit(r)
        s = name[5:]; d = '/opt/phe/work/late/%s-1' % s; tk = str(json.load(open(H+'/takes.json', encoding='utf-8'))['shots'].get('nr-late-'+s, 1)); mark = d+'/take.txt'; os.makedirs(d, exist_ok=True)
        if (open(mark).read() if os.path.exists(mark) else '') != tk: [os.remove(q) for q in glob.glob(d+'/[0-9]*.jpg')]; open(mark, 'w').write(tk)
        f1 = min(f1, f0+12); r = call(['ten/late/run.py', s, str(f0-LN), str(f1-LN), '100', '40', d], log); n = 0
        for f in range(f0, f1): p = '%s/%04d.jpg' % (d, f-LN); os.path.exists(p) and shutil.copyfile(p, '%s/%04d.jpg' % (out, f)); n += os.path.exists(p)
        print(tail(log)); sys.exit(1 if r or n < f1-f0 else 0)
    if name[:3] == '4k-':
        k = name.split('-')[1]; n, m = BIG.get(k, (0, 0)); log = out+'/run.log'
        if name.endswith('-send'):                                                             # the finished film into the person's private repository (../deliver.py)
            file, no = finished('Which week is yours') if k == 'week' else (os.environ.get('WORK4', '/opt/phe/work/4k')+'/%s/film.mp4' % k, '')
            if file: r = call(['ten/deliver.py', file, 'films/new-year/4K', SEND[k]], log)
            else: r = 1; open(log, 'w').write(no)
            print(tail(log)); json.dump(dict(film=SEND[k], delivered=not r, note=tail(log)), open(send+'/nr-4k-send.json', 'w'), indent=1)
            if not r: import numpy as np, cv2; cv2.imwrite('%s/%04d.jpg' % (out, f0), np.full((960, 540, 3), (30, 140, 30), np.uint8))
            sys.exit(r)
        if name.endswith('-film'):
            r = call(['ten/big.py', 'film', k], log); print(tail(log))
            if not r: import numpy as np, cv2; cv2.imwrite('%s/%04d.jpg' % (out, f0), np.full((960, 540, 3), (30, 140, 30), np.uint8))
            sys.exit(r)
        f1 = min(f1, f0+10); t = time.time(); r = call(['ten/big.py', 'shots', k, str(f0-n), str(f1-n)], log)      # ten at a time, so that a correction never has to wait long
        json.dump(dict(frames=[f0-n, f1-n], seconds=round((time.time()-t)/(f1-f0), 1), error=tail(log) if r else ''), open(send+'/nr-4k.json', 'w'), indent=1); print(tail(log)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]; from ten import big; w = big.small(k, f0-n, f1-n, out, n); sys.exit(1 if r or w < f1-f0 else 0)
    if name == 'fps':
        d = J['shots'][2]['out']+'-60'; log = out+'/run.log'; k = call(['ten/smooth.py', 'n03_line', str(f0-FPS), str(f1-FPS), '100', '32', d, '60'], log); n = 0; print(tail(log))
        for f in range(f0, f1): p = '%s/%04d.jpg' % (d, f-FPS); os.path.exists(p) and shutil.copyfile(p, '%s/%04d.jpg' % (out, f)); n += os.path.exists(p)
        if n == f1-f0 and f1 == FPS+210: k = call(['ten/smooth.py', 'compare', 'n03_line', J['shots'][2]['out'], d, '60', 'ten/nextroom/look/sound.m4a', send+'/nr-compare.mp4'], log); print(tail(log))
        sys.exit(0 if n == f1-f0 and not k else 1)
    S = next(S for S in J['shots'] if S['shot'] == name); log = '%s/run.log' % out; k = call(fill(S, f0-OFF, f1-OFF), log); n = 0
    for f in range(f0-OFF, f1-OFF):
        p = '%s/%04d.jpg' % (S['out'], f)
        if os.path.exists(p): shutil.copyfile(p, '%s/%04d.jpg' % (out, f+OFF)); n += 1
    print(tail(log)); sys.exit(0 if n == f1-f0 else 1)
if __name__ == '__main__': main(*sys.argv[1:])
