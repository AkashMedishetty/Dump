"""Magenta RealTime 2 on an ordinary processor: several parts at once, first the tokens, then the sound in one go."""
import os, sys, time, json, dataclasses, functools; os.environ.setdefault('MAGENTA_HOME', '/opt/phe/mrt/home'); os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '3')
import jax, jax.numpy as jnp, numpy as np, sequence_layers.jax as sl, flax.traverse_util as fu
from magenta_rt import paths, config as K
from magenta_rt.jax import system as S, model as MC, spectrostream as SS
from safetensors import safe_open
class Tok(sl.SerialCombinatorMixin, sl.Emitting):
    @dataclasses.dataclass(frozen=True)
    class Config(sl.SequenceLayerConfig):
        depthformer: object; name: str | None = None
        def make(self): return Tok(self, name=self.name)
    cfg: Config
    def setup(self): self.depthformer = self.cfg.depthformer.make(); self.layers = [self.depthformer.get_sampler_sequence_layer()]
class Dec(sl.SerialCombinatorMixin, sl.Emitting):
    @dataclasses.dataclass(frozen=True)
    class Config(sl.SequenceLayerConfig):
        spectrostream: object; name: str | None = None
        def make(self): return Dec(self, name=self.name)
    cfg: Config
    def setup(self):
        self.soundstream = self.cfg.spectrostream.make(); q = self.soundstream.quantizer
        self.layers = [sl.Lambda.Config(functools.partial(S.convert_from_unique_codes, codebook_size=self.cfg.spectrostream.quantizer.num_embeddings), expected_input_spec=sl.ShapeDType((12,), jnp.int32), mask_required=False).make(), q.codes_to_embeddings_layer, self.soundstream.embeddings_to_waveform_layer]
def weights(path, prefix, dt=np.float32):
    o = {}
    with safe_open(path, 'np') as f:
        for k in f.keys():
            if prefix in k: v = f.get_tensor(k); o[tuple(k.split('/'))] = jnp.asarray(v, dt) if v.dtype.kind == 'f' else jnp.asarray(v)
    return fu.unflatten_dict(o)
def weights16(prefix='depthformer', base='/opt/phe/mrt/base'):
    """The large model from its compact file."""
    import ml_dtypes; J = json.load(open(base+'.json')); F = open(base+'.bin', 'rb'); o = {}
    for k, v in J.items():
        if prefix in k: dt = dict(bf16=ml_dtypes.bfloat16, I32=np.int32, I64=np.int64, F16=np.float16)[v['dtype']]; n = int(np.prod(v['shape'], dtype=np.int64)); F.seek(v['at']); o[tuple(k.split('/'))] = jnp.array(np.fromfile(F, dt, n).reshape(v['shape']))
    return fu.unflatten_dict(o)
class Player:
    def __init__(s, size='mrt2_small', batch=1, dtype=jnp.float32, pdtype=jnp.float32):
        cls = MC.get_model_class(size); s.m = dataclasses.replace(cls(), compute_dtype=dtype, param_dtype=pdtype) if dataclasses.is_dataclass(cls) else cls(); 
        if not dataclasses.is_dataclass(cls): s.m.compute_dtype = dtype; s.m.param_dtype = pdtype
        pdtype = jnp.bfloat16 if size == 'mrt2_base' else pdtype; s.m.param_dtype = pdtype
        s.B = batch; p = str(paths.checkpoints_dir()/(size+'.safetensors')); s.path = p; s.tok = Tok.Config(depthformer=s.m.depthformer_config()).make(); s.P = weights16() if size == 'mrt2_base' else weights(p, 'depthformer', pdtype); s.nc = sum(c.rvq_truncation_level for c in s.m.input_configs); s.off = np.concatenate([[c.token_offset]*c.rvq_truncation_level for c in s.m.input_configs]); r = {'params': jax.random.PRNGKey(42), 'random': jax.random.PRNGKey(0)}
        s.init = jax.jit(lambda P, k: s.tok.apply(P, batch, jax.ShapeDtypeStruct([s.nc], jnp.int32), constants={}, training=False, rngs={'params': k, 'random': k}, method=s.tok.get_initial_state))
        s.step = jax.jit(lambda P, x, c, st: s.tok.apply(P, x=x, state=st, constants=c, training=False, rngs=r, method=s.tok.step_with_emits)[:2], donate_argnums=(3,))
    def cond(s, style, notes, drums, cfg):
        """style (B, 12), notes (B, 128), drums (B,), cfg (B, 3) -> (B, 1, channels)"""
        o = []
        for c in s.m.input_configs:
            if c.key == K.MUSICCOCA.key: o.append(np.asarray(style))
            elif c.key == K.PIANOROLL_WITH_ONSETS.key: o.append(np.asarray(notes))
            elif c.key == K.DRUM_PIANOROLL.key: o.append(np.asarray(drums).reshape(-1, 1))
            elif c.cfg_scale_keys: o.append(np.array([[S.discretize_cfg(q[dict(musiccoca=0, notes=1, drums=2)[k]], c.step, c.codebook_size-1, c.cfg_min) for k in c.cfg_scale_keys] for q in cfg]))
            else: raise ValueError(c.key)
        return (np.concatenate(o, 1).astype(np.int32)+s.off).reshape(s.B, 1, -1)
    def play(s, X, temp, top_k, seed=0, every=100):
        """X (T, B, 1, channels), temp (T, B) -> tokens (B, T, 12)"""
        st = s.init(s.P, jax.random.PRNGKey(seed)); o = []; t = time.time()
        for f in range(len(X)):
            y, st = s.step(s.P, sl.Sequence.from_values(jnp.asarray(X[f])), {'temperature': jnp.asarray(temp[f], jnp.float32), 'top_k': jnp.asarray(top_k, jnp.int32)}, st); o.append(np.asarray(y.values))
            if f == 0: print('compiled after %.0f s' % (time.time()-t), flush=True); t = time.time()
            elif f % every == 0: print('%d frames, %.2f s a frame' % (f, (time.time()-t)/f), flush=True)
        return np.concatenate(o, 1)
    def sound(s, T): return decode(T, s.path)
def decode(T, path=None, part=150, lap=40):
    """Tokens (B, frames, 12) to sound, in pieces of six seconds that overlap, so that it fits into little memory."""
    c = SS.stft_spectrostream_40ms_generic_48khz_stereo_config(rvq_truncation_level=12, use_unique_codes=False); d = Dec.Config(spectrostream=c).make(); P = weights(path or str(paths.checkpoints_dir()/'mrt2_small.safetensors'), 'soundstream'); r = {'params': jax.random.PRNGKey(1), 'random': jax.random.PRNGKey(0)}
    f = jax.jit(lambda P, x: d.apply(P, sl.Sequence.from_values(x), training=False, rngs=r, method=d.layer).values); B, n, _ = T.shape; H = 1920; W = part+2*lap; out = np.zeros((B, n*H, 2), np.float32); X = np.concatenate([np.repeat(T[:, :1], lap, 1), T, np.repeat(T[:, -1:], W, 1)], 1)
    for b in range(0, B, 2):
        for s in range(0, n, part):
            y = np.asarray(f(P, jnp.asarray(X[b:b+2, s:s+W]))).astype(np.float32); m = min(part, n-s); out[b:b+2, s*H:(s+m)*H] = y[:, lap*H:(lap+m)*H]
    return out
