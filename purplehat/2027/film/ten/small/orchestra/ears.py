"""ears.py <wav> [<wav> ...]: how close does it sound to these descriptions? (MusicCoCa puts sound and words into one space; the numbers only mean something next to each other.)"""
import sys, os, json; os.environ.setdefault('MAGENTA_HOME', '/opt/phe/mrt/home'); sys.path.insert(0, '/opt/phe/mrt'); import numpy as np, soundfile as sf; from magenta_rt import musiccoca, audio
GOOD = ['epic orchestral film score, grand hollywood orchestra', 'massive cinematic trailer music with choir, brass and strings', 'emotional orchestral build up', 'professional studio recording of a symphony orchestra', 'triumphant heroic orchestra']; BAD = ['cheap general midi synthesizer orchestra', 'broken glitchy distorted audio', 'experimental noise collage', 'video game chiptune', 'amateur lo-fi demo recording']; OTHER = ['solo piano', 'jazz saxophone', 'rock band with electric guitar', 'electronic dance music', 'horror film sound design', 'percussion only', 'ambient drone', 'choir', 'string orchestra', 'brass section']
m = musiccoca.MusicCoCa(); C = '/opt/phe/mrt/words.json'; W = json.load(open(C)) if os.path.exists(C) else {}
for t in GOOD+BAD+OTHER:
    if t not in W: W[t] = np.asarray(m.embed(t)).round(6).tolist()
json.dump(W, open(C, 'w')); E = lambda L: np.array([W[t] for t in L])
for p in sys.argv[1:]:
    x, sr = sf.read(p, dtype='float32', always_2d=True); V = np.asarray(m.embed(audio.Waveform(x, sr), pool_across_time=False, hop_length=5.)); V = V.reshape(-1, V.shape[-1]); a = V.mean(0); a /= np.linalg.norm(a); g, b, o = E(GOOD) @ a, E(BAD) @ a, E(OTHER) @ a
    print('%-44s grand %.3f  cheap/broken %.3f  difference %+.3f | %s' % (p[-44:], g.mean(), b.mean(), g.mean()-b.mean(), ', '.join('%s %.2f' % (OTHER[i], o[i]) for i in np.argsort(-o)[:4]))); print('   every 5 s, difference: '+' '.join('%+.2f' % ((E(GOOD) @ v).mean()-(E(BAD) @ v).mean()) for v in V), ' best:', GOOD[int(np.argmax(g))], '| worst:', BAD[int(np.argmax(b))])
