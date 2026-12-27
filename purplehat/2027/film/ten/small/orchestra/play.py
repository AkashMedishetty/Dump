"""Lets Google's open music model Magenta RealTime 2 (code Apache 2.0, weights CC BY 4.0, (c) 2026 Google LLC) play notes in a described sound, 25 steps a second.
python play.py <job.json> <out.wav>    job: {"model","seed","temperature","top_k","frames", "styles": [[frame, {"text": weight, ...}], ...], "cfg": [[frame, style, notes, drums], ...], "drums": [[frame, -1|0|1], ...], "notes": [[pitch, first frame, last frame+1], ...], "free": -1 or 0 (what the other pitches are: open or off)}"""
import sys, json, time, os, hashlib; os.environ.setdefault('MAGENTA_HOME', '/opt/phe/mrt/home'); os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '3')
import numpy as np, soundfile as sf
CACHE = '/opt/phe/mrt/styles.json'
def embed(texts):
    C = json.load(open(CACHE)) if os.path.exists(CACHE) else {}; new = [t for t in texts if t not in C]
    if new:
        from magenta_rt import musiccoca; m = musiccoca.MusicCoCa()
        for t in new: C[t] = np.asarray(m.embed(t, use_mapper=True, seed=0)).round(6).tolist()
        json.dump(C, open(CACHE, 'w'))
    return {t: np.array(C[t], np.float32) for t in texts}
def at(L, f):
    o = L[0]
    for q in L:
        if q[0] <= f: o = q
    return o
def main(job, out):
    J = json.load(open(job)) if isinstance(job, str) else job; import jax, jax.numpy as jnp, sequence_layers.jax as sl, functools; from magenta_rt import musiccoca; from magenta_rt.jax import system as S
    E = embed(sorted({t for _, w in J['styles'] for t in w})); mc = musiccoca.MusicCoCa(); n = J['frames']; ST = []
    for f, w in J['styles']: v = sum(E[t]*k for t, k in w.items()); v = v/np.linalg.norm(v); ST.append((f, [int(i) for i in mc.tokenize(v)][:12]))
    t0 = time.time(); M = S.MagentaRTSystem(size=J.get('model', 'mrt2_small'), style_model=mc, temperature=J.get('temperature', 1.1), top_k=J.get('top_k', 40)); print('ready after %.0f s' % (time.time()-t0), flush=True)
    R = np.full((n, 128), J.get('free', 0), int)
    for p, a, b in J['notes']: a = max(0, a); b = min(n, max(b, a+1)); R[a:b, p] = np.maximum(R[a:b, p], 1); R[a, p] = 2
    s = J.get('seed', 0); st = M._jit_init_state(M._params, {}); 
    if s: st = jax.tree.map(lambda x: x, st)
    o = []; t0 = time.time(); temp = J.get('temps', [[0, J.get('temperature', 1.1)]])
    for f in range(n):
        c = at(J['cfg'], f); block, const = M._build_conditioning({'mulan_tokens_25hz': at(ST, f)[1], 'pianoroll_with_onsets_tokens': R[f].tolist(), 'drum_pianoroll_tokens': [int(at(J['drums'], f)[1])]}, dict(musiccoca=c[1], notes=c[2], drums=c[3]), at(temp, f)[1], J.get('top_k', 40))
        y, st, _ = M._jit_streaming_step(M._params, block, const, st); o.append(np.asarray(jax.device_get(y.values[0])).astype(np.float32)/32768.)
        if f in (24, 100, 400, 800): print('%d frames, %.2f s a frame' % (f+1, (time.time()-t0)/(f+1)), flush=True)
    x = np.concatenate(o); sf.write(out, x, 48000, subtype='PCM_24'); print('%d frames in %.0f s -> %s %s' % (n, time.time()-t0, out, x.shape), flush=True)
if __name__ == '__main__': main(*sys.argv[1:3])
