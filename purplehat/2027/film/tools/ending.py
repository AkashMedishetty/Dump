"""The end of a film that is already finished: a question, PurpleHat Events is the answer, one button. For the films from before ten/CTA.md.
python tools/ending.py <film> [look]      look: only a few pictures of the new end
python tools/ending.py <film> frames <folder>      the same end on finished frames of any size (<folder>/film/0000.jpg ...), for the 4K masters; the closing shot of the short reels is expected in <folder>/../card/film
Two ways: the closing logo is held longer and question and button are laid over it (its music gets the same bars more), or, for the short reels, the shared closing shot ten/card/ follows the punchline."""
import os, sys, json, glob, shutil, subprocess as sp, numpy as np; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); os.chdir(H)
W = '/opt/phe/work/cta/'; PY = [sys.executable, '-W', 'ignore']; READY = '../ready-to-post/'; SR = 48000; SND = '/opt/phe/work/snd/'
D_ = ('D2', 'D3', 'A3', 'F#4', 'A4', 'D5'); KEY_D = dict(ask=('A4', 'D5', 'B4', 'F#5'), sent=('A5', 'D6'))
T = dict(
 inn=dict(file='inn-youre-in', wav='/opt/phe/work/ten/inn/final.wav', hold=(642, 686), at=686, more=72, chord=('D2', 'D3', 'A3', 'F#4', 'A4', 'C5'), q=['Who runs', 'your front desk?'], t0=688, o=dict(y=516, cx=576, yb=1456, at=18, press=34), **KEY_D),
 call=dict(file='call-give-us-a-call', wav='/opt/phe/work/ten/call/final.wav', hold=(612, 640), at=640, more=78, chord=('F2', 'C3', 'A3', 'D#4', 'G4', 'C5'), q=['Who runs', 'your conference?'], t0=641, o=dict(y=1330, px=80, yb=1470, at=40, press=52, k0=.86, bf='BLU', bt='WHI', btn='Call +91 94913 35814'), swap=dict(at=28, y=1332), wipe=(196, 1276, 884, 1490, 578), ink=1, ask=('C5', 'F5', 'D5', 'A5'), sent=('C6', 'F6')),
 line=dict(file='0-drop-us-a-line', wav='/opt/phe/work/line/s4.wav', hold=(676, 706), at=706, more=60, chord=('G1', 'G2', 'D3', 'B3', 'D4', 'F#4'), q=['Who do you', 'drop a line?'], t0=700, halo=0, o=dict(y=440, yb=1330, at=16, press=30), **KEY_D),
 room=dict(file='0-give-us-an-empty-room', wav=SND+'reels/room.wav', hold=(688, 704), at=704, more=72, chord=D_, q=['Who fills', 'your empty room?'], t0=700, lift=(156, 684, 14, 12), o=dict(y=648, yb=1398, at=22, press=40), **KEY_D),
 film=dict(file='0-remember-this-chair', wav=SND+'mix.wav', hold=(562, 590), at=582, more=24, again=1, q=['Who remembers', 'your guests?'], t0=564, o=dict(y=450, yb=1450, at=12, press=30, bf='IND', bt='WHI'), ink=1, **KEY_D),
 name=dict(file='1-remember-this-name', wav=SND+'reels/name.wav', cut=276, q=['Who gets every', 'name right?']), cup=dict(file='2-remember-this-cup', wav=SND+'reels/cup.wav', cut=216, q=['Who keeps', 'the chai coming?']), cable=dict(file='3-remember-this-cable', wav=SND+'reels/cable.wav', cut=240, q=['Who tapes down', 'every cable?']),
 chairs=dict(file='4-count-the-chairs', wav=SND+'reels/chairs.wav', cut=264, q=['Who counts', 'every chair?']), switch=dict(file='5-remember-this-switch', wav=SND+'reels/switch.wav', cut=288, q=['Who presses', 'the button?']))
Z = 1                                                                             # 1: 1080 x 1920, 2: 2160 x 3840
def run(cmd, **k): r = sp.run(cmd, capture_output=True, text=True, **k); (r.returncode == 0) or sys.exit(' '.join(map(str, cmd))[:300]+'\n'+r.stdout[-800:]+r.stderr[-1500:]); return r.stdout
def words(film, e, a, b, out, ink=0, halo=1):
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out); env = dict(os.environ, FILM=film, ENDING=json.dumps(e), INK=str(ink), HALO=str(halo), NODE_PATH=os.environ.get('NODE_PATH', '/usr/local/lib/node_modules_global')); K = 3; P = [sp.Popen(['node', 'ten/type/type.js', out, str(1080*Z), str(a+(b-a)*i//K), str(a+(b-a)*(i+1)//K)], env=env, stdout=sp.DEVNULL) for i in range(K)]; assert all(p.wait() == 0 for p in P); return env
def lay(src, w, out, a, b, env): K = 3; P = [sp.Popen(PY+['ten/caps.py', src, w, out, '%d-%d' % (a+(b-a)*i//K, a+(b-a)*(i+1)//K)], env=env) for i in range(K)]; assert all(p.wait() == 0 for p in P)
def loud(x): import soundfile as sf; p = W+'l%d.wav' % os.getpid(); sf.write(p, x, SR); o = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; os.remove(p); return float(o.split('I:')[-1].split('LUFS')[0])
def play(name, code, frames):
    """A few notes from the recorded band, as a picture of sound: float array, frames long."""
    import soundfile as sf; p = W+name+'.wav'; env = dict(os.environ); run([sys.executable, '-W', 'ignore', '-c', 'import sys; sys.path.insert(0, %r)\nfrom ten.band import *\nfrom ten import band\ndef film():\n    band.tempo(3.)\n    %s\nwrite(film, %d, ((0, 0),), out=%r)' % (H, code, frames, p)], env=env); x, s = sf.read(p, dtype='float32'); assert s == SR; return x
def rms(x): return float(np.sqrt(np.mean(np.square(x))+1e-12))
def sound(f, t, out):
    import soundfile as sf; x, s = sf.read(t['wav'], dtype='float32'); assert s == SR; q = SR//24; F = lambda n: int(round(n*SR/24))
    if 'cut' in t:
        c, s = sf.read('/opt/phe/work/ten/card/sound.wav', dtype='float32'); X = t['cut']; y = np.zeros((F(X+96), 2), np.float32); e = F(7); y[:F(X)] = x[:F(X)]; r = x[F(X):F(X)+e]; y[F(X):F(X)+len(r)] += r*(np.linspace(1, 0, len(r))**2)[:, None]; y[F(X):] += c[:F(96)]*.92; z = F(1.5); y[-z:] *= np.linspace(1, .25, z)[:, None]; sf.write(out, y, SR, subtype='PCM_24'); return X+96
    A, M = t['at'], t['more']; n = F(4)
    if t.get('again'): ins = x[F(A)-F(M):F(A)].copy(); pre, post = x[:F(A)], x[F(A):]; k = F(.12); y = np.concatenate([pre, ins, post])
    else:
        c = play(f+'-chord', "chord(0, %d, %r, -8, .35, .9); keys(0, %r, %d, -14, .5, -7)" % (M+8, t['chord'], t['chord'][:3], M), M+16)[:F(M)+2*n]; c = c*min(3., rms(x[F(A)-F(14):F(A)])/rms(c[F(6):F(30)])); w = np.linspace(0, 1, n)[:, None]; c[:n] *= np.sin(w*np.pi/2); c[-n:] *= np.cos(w*np.pi/2); y = np.zeros((len(x)+F(M), 2), np.float32); y[:F(A)] = x[:F(A)]; y[F(A):F(A)+n] += x[F(A):F(A)+n]*np.cos(w*np.pi/2); y[F(A):F(A)+len(c)] += c[:len(y)-F(A)]; p = x[F(A):].copy(); p[:n] *= np.sin(w*np.pi/2); y[F(A+M):F(A+M)+len(p)] += p
    o, a, s_ = t['o'], t['ask'], t['sent']; at, pr = o['at'], o['press']; g = play(f+'-ask', "harp(0, %r, -7, -.3); harp(3, %r, -8, -.1); harp(8, %r, -8, .1); harp(11, %r, -9, .3); pop(%d, 7, -6); mar(%d, %r, -8); put('click', (K('ui/switch7', cut=.08), %d, -2, 0, -10), (K('metalClick', semis=7, cut=.06), %d, -12, .1, -10)); chime(%d, %r, -7, -.15, .9); chime(%d, %r, -5, .15, 1.2)" % (*a, at, at, a[1], pr, pr, pr+2, s_[0], pr+5, s_[1]), pr+40)
    g *= 10**(-5/20); i = F(t['t0']); g = g[:len(y)-i]; y[i:i+len(g)] += g; y *= 10**(min(1.5, -14.1-loud(y))/20); sf.write(out, y, SR, subtype='FLOAT'); return int(round(len(y)/SR*24))                          # enc.sh limits the peaks
def picture(f, D, n, card):
    """The frames of the whole film with its new end: <D>/src -> <D>/out. Returns how many there are."""
    import cv2; t = T[f]
    S = lambda i: D+'src/%04d.jpg' % i; O = lambda i: D+'out/%04d.jpg' % i; link = lambda a, b: os.link(a, b)
    if 'cut' in t:
        X = t['cut']; total = X+96; A, B = (0, 90)
        env = words('card', dict(q=t['q']), A, B, D+'w'); os.makedirs(D+'c', exist_ok=True); [os.remove(p) for p in glob.glob(D+'c/*.jpg')]; lay(card, D+'w', D+'c', A, B, env)
        for i in range(X): link(S(i), O(i))
        for i in range(96): link(D+'c/%04d.jpg' % max(0, i-6), O(X+i)) if i >= 6 else shutil.copy(D+'c/0000.jpg', O(X+i))
    else:
        h0, h1 = t['hold']; M = t['more']; total = n+M; t0 = t['t0']; end = h1+M; e = dict(t0=t0, q=t['q'], o={**t['o'], 'out': end-t0}); t.get('swap') and e.update(swap=t['swap']); wipe = t.get('wipe')
        if wipe:                                                                           # the ground without words: a frame from just before they appear, fitted to each frame of the hold
            x0, y0, x1, y1 = [v*Z for v in wipe[:4]]; clean = wipe[4]; q_ = 2*Z; P0 = cv2.imread(S(clean)).astype(np.float32); MASK = np.zeros((1920*Z, 1080*Z, 1), np.float32); MASK[y0:y1, x0:x1] = 1; MASK = cv2.GaussianBlur(MASK, (0, 0), 6*Z)[..., None]; H = {}; Y0, Y1 = y0-150*Z, y1+150*Z
            g = lambda a: cv2.resize(cv2.cvtColor(np.uint8(np.clip(a[Y0:Y1], 0, 255)), cv2.COLOR_BGR2GRAY), None, fx=1/q_, fy=1/q_, interpolation=cv2.INTER_AREA); FREE = np.full((Y1-Y0, 1080*Z), 255, np.uint8); FREE[y0-12*Z-Y0:y1+12*Z-Y0, x0-12*Z:x1+12*Z] = 0; HALF = cv2.resize(FREE, None, fx=1/q_, fy=1/q_, interpolation=cv2.INTER_NEAREST); G0 = g(P0)
            def plate(i, a):
                if i not in H:
                    m = H[min(H, key=lambda k: abs(k-i))].copy() if H else np.eye(2, 3, dtype=np.float32)
                    try: m = cv2.findTransformECC(g(a), G0, m, cv2.MOTION_AFFINE, (3, 60, 1e-5), HALF, 5)[1]
                    except cv2.error: print('no fit, frame', i)
                    H[i] = m
                m = H[i].copy(); m[:, 2] = m[:, 2]*q_+(q_-1)/2*(m[:, 0]+m[:, 1]-np.float32([1, 1])); q = a.copy(); u = cv2.warpAffine(P0[Y0:Y1], m, (1080*Z, Y1-Y0), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101); r = FREE > 0; r[:130*Z] = False; r[-130*Z:] = False; q[Y0:Y1] = u+(a[Y0:Y1][r]-u[r]).mean(0); return q
        def read(i, w=0.):
            a = cv2.imread(S(i)).astype(np.float32)
            if wipe and w > 0:
                a = a*(1-(m := MASK*w))+plate(i, a)*m
            return a
        for i in range(total):
            if i < h0: link(S(i), D+'new/%04d.jpg' % i); continue
            if i >= end: link(S(i-M), D+'new/%04d.jpg' % i); continue
            x = h0+(i-h0)*(h1-h0)/(h1-h0+M); j = int(x); w = x-j; v = 0. if not wipe or i < t0-4 else min(1., (i-t0+4)/4, max(0., (end-i)/6)); a = read(j, v); a = a if w < .004 else a*(1-w)+read(j+1, v)*w; cv2.imwrite(D+'new/%04d.jpg' % i, np.uint8(np.clip(a, 0, 255)+.5), [cv2.IMWRITE_JPEG_QUALITY, 96, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
        if 'lift' in t:                                                                    # the lens tilts down a little: room for the button. Below the picture the floor goes on
            px, a0, up, back = t['lift']; sm = lambda u: (lambda v: v*v*(3-2*v))(min(1., max(0., u)))
            for i in range(a0, total):
                d = Z*px*sm((i-a0)/up)*(1-sm((i-(total-back))/(back-1))); q = D+'new/%04d.jpg' % i
                if d < .3: continue
                a = cv2.imread(q).astype(np.float32); a = cv2.warpAffine(a, np.float32([[1, 0, 0], [0, 1, -d]]), (1080*Z, 1920*Z), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101); os.remove(q); cv2.imwrite(q, np.uint8(np.clip(a, 0, 255)+.5), [cv2.IMWRITE_JPEG_QUALITY, 96, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
        env = words('ending', e, t0, end, D+'w', t.get('ink', 0), t.get('halo', 1)); lay(D+'new', D+'w', D+'out', t0, end, dict(env, RAW='1'))
        for i in range(total): os.path.exists(O(i)) or link(D+'new/%04d.jpg' % i, O(i))
    return total
def main(f, look=False):
    import cv2; t = T[f]; D = W+f+'/'; [os.makedirs(D+k, exist_ok=True) for k in ('src', 'new', 'out')]; mp4 = READY+t['file']+'.mp4'; n = int(run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', mp4]).strip().strip(','))
    keep = W+'before/'+t['file']+'.mp4'; os.makedirs(W+'before', exist_ok=True); os.path.exists(keep) or shutil.copy(mp4, keep)          # always start from the film as it was
    if len(glob.glob(D+'src/*.jpg')) != n: run(['ffmpeg', '-v', 'error', '-y', '-i', keep, '-fps_mode', 'passthrough', '-start_number', '0', '-q:v', '1', '-pix_fmt', 'yuvj444p', D+'src/%04d.jpg'])
    for k in ('new', 'out'): [os.remove(p) for p in glob.glob(D+k+'/*.jpg')]
    total = picture(f, D, n, '/opt/phe/work/ten/card/f'); O = lambda i: D+'out/%04d.jpg' % i
    assert len(glob.glob(D+'out/*.jpg')) == total, (len(glob.glob(D+'out/*.jpg')), total); m = sound(f, t, D+'s.wav'); assert m == total, (m, total)
    F = np.linspace(total-104 if 'cut' in t else t['t0']-6, total-1, 9).astype(int); I = [cv2.resize(cv2.imread(O(i)), (270, 480), interpolation=cv2.INTER_AREA) for i in F]; cv2.imwrite(W+f+'.jpg', np.hstack(I), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(f, total, 'frames, sound', round(loud(__import__('soundfile').read(D+'s.wav')[0]), 1), 'LUFS')
    if not look: run(['bash', 'tools/enc.sh', D+'out', D+'s.wav', W+t['file']+'.mp4', t.get('crf', '15')]); print(W+t['file']+'.mp4', os.path.getsize(W+t['file']+'.mp4')//10**5/10, 'MB')
def frames(f, folder):
    """<folder>/film gets the new end, whatever its size; the frames as they were stay in <folder>/ending/src until the end is there."""
    global Z; import cv2; D = os.path.join(folder, 'ending')+'/'; shutil.rmtree(D, ignore_errors=True); [os.makedirs(D+k) for k in ('new', 'out')]; os.rename(os.path.join(folder, 'film'), D+'src'); n = len(glob.glob(D+'src/*.jpg')); Z = max(1, round(cv2.imread(D+'src/0000.jpg').shape[1]/1080))
    try: total = picture(f, D, n, os.path.join(folder, '..', 'card', 'film'))
    except BaseException: os.rename(D+'src', os.path.join(folder, 'film')); raise
    assert len(glob.glob(D+'out/*.jpg')) == total, (len(glob.glob(D+'out/*.jpg')), total); os.rename(D+'out', os.path.join(folder, 'film')); shutil.rmtree(D); print(f, n, '->', total, 'frames')
if __name__ == '__main__': frames(sys.argv[1], sys.argv[3]) if sys.argv[2:3] == ['frames'] else main(sys.argv[1], len(sys.argv) > 2)
