"""522-558. A ribbon of heavy satin across the door, printed "We open it." The scissors close on the beat: the tension lets go, the halves spring apart (sim_ribbon.py), and with the snip the whole hall behind comes on."""
from room.night import *
A = START['r11_open']; SIM = '/opt/phe/work/sim/ribbon.npz'; CUT = 24; EYE = np.array([0., -452., 176.]); D = 92.; XC = 9.6
def cam_open(t):
    s = smooth(ramp(t, 24, 40)); fo = math.exp(mix(math.log(D), math.log(1150.), smooth(ramp(t, 23.5, 31)))); e = out3(ramp(t, -3, 10)); return pose(EYE+np.array([-26*(1-e), -4*(1-e)+34*in2(ramp(t, 22, 46)), 7*(1-e)]), mix(5.6, 0., e)-1.2*s, 46., mix(.75, 2.2, s), fo, -5*(1-e), 90.-14*(1-e))
def scissors(P0, root=None):
    """Polished steel, forged in one piece, blue enamel on the rings. The pivot is the origin, blades up. Returns the two halves."""
    st, bl = chrome('r-blade', '#E4E7EC', .06), coat('r-enamel', '#1048E0', .10, .02, spec=.5); out = []; T = np.array([[1., 0, 0], [0, 0, 1.], [0, 1., 0]]).T
    for sg in (-1, 1):
        O = [(0, -1.4), (0, 5), (0, 12), (-.02, 20.6), (-.35, 20.2), (-.95, 17.5), (-1.55, 13), (-1.95, 8), (-2.15, 3), (-2.0, 0), (-1.2, -1.4)]; O = [(sg*-x*-1, y) if False else (x*-sg*-1, y) for x, y in O]; O = O if sg < 0 else O[::-1]; O = np.array(O)*[1, 1]; V, F_ = plate(O[::-1] if np.sum(np.roll(O[:, 0], -1)*O[:, 1]-O[:, 0]*np.roll(O[:, 1], -1)) > 0 else O, .34, .07); V = np.array(V)@T; V[:, 1] += (1.3 if sg < 0 else -1.64); h = empty('half', tuple(P0), root); b = merged('blade', [(V, F_, 0)], [st], False, h); sx = -sg; ring = [np.array([sx*-1*(3.4+2.9*math.sin(a)), (-1.0 if sg > 0 else 1.0), -13.2-5.0*math.cos(a)]) for a in np.linspace(0, 2*math.pi, 60)]; tube('ring', ring, .62, bl, 24, 6, h); tube('shank', [np.array([p, (1.1 if sg < 0 else -1.1), z]) for p, z in ((sx*.9, .4), (sx*.2, -2.4), (-sx*1.3, -5.6), (-sx*2.4, -8.6))], .82, st, 28, 8, h); out.append(h)
    s = turned('screw', [(0, 1.95), (.95, 1.9), (1.05, 1.65), (1.05, -1.7), (.9, -1.9), (0, -1.9)], brass(), 48, 1, parent=out[1]); s.rotation_euler = (math.pi/2, 0, 0); return out
def build(F):
    FR = list(F); T_ = lambda f: f-A; on = lambda t, r: 0. if t < CUT else out3(ramp(t, CUT+1.1*r, CUT+1.1*r+3)); w, each0 = night_hall(F, A, on, lambda t: smooth(ramp(t, CUT+1, CUT+9)), wave=lambda t: (6*math.sin((t-CUT)*.3), 0)); C0 = np.array([0., EYE[1]+D, EYE[2]+1.6])
    q = np.load(SIM); P = q['P']; NZ_, NX_ = q['n']; f0 = int(q['f0']); cx = int(q['cx']); i = np.arange(NX_*NZ_).reshape(NZ_, NX_); uv = q['uv']; LX_, LZ_ = 104., 12.6; mw, mh = 4160, 504; im = Image.new('L', (mw, mh), 0); d = ImageDraw.Draw(im); px = mw/LX_; fs = 5.25*px; f_ = ImageFont.truetype(TTF % 'ExpandedSemiBold', int(fs)); a, b = 'We open', 'it.'; wa, wb = d.textlength(a, font=f_), d.textlength(b, font=f_); gap = 4.4*px; xa = (XC+LX_/2)*px-gap/2-wa; d.text((xa, mh*.5+fs*.25), a, 255, font=f_, anchor='ls'); d.text(((XC+LX_/2)*px+gap/2, mh*.5+fs*.25), b, 255, font=f_, anchor='ls')
    for y in (.055, .945): d.rectangle([0, mh*y-4, mw, mh*y+4], fill=190)
    m = satin('r-ribbon', '#0B3FE0', '#4C86FF', np.asarray(im, np.float32)/255)
    def seam(t, lo):
        q_ = P[int(clamp(t-f0, 0, len(P)-1))].copy(); I_ = i[:, cx], i[:, cx+1]
        if t < CUT: m_ = (q_[I_[0]]+q_[I_[1]])/2; q_[I_[0]] = q_[I_[1]] = m_
        return q_
    for lo, hi in ((0, cx+1), (cx+1, NX_)):
        j = i[:, lo:hi]; ids = j.ravel(); nx = hi-lo; g = np.arange(nx*NZ_).reshape(NZ_, nx); F_ = np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4); at = lambda t, ids=ids, lo=lo: seam(t, lo)[ids].astype(float); o = mesh_obj('ribbon', at(T_(FR[0])), [tuple(f) for f in F_], m); uvs(o, uv[ids]); o.location = C0; shape_anim(o, FR, [at(T_(f)) for f in FR]); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1; so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness = .05
    sc = empty('scissors', tuple(C0+np.array([XC, 0, -12.2]))); H_ = scissors((0, 0, 0), sc); th = lambda t: 13.*(1-in2(ramp(t, 14, CUT)))+1.5*settle(t, CUT, 2.4, 1.4)*(t >= CUT)
    for h, sg in zip(H_, (-1, 1)): bake(h, FR, [Matrix.Rotation(math.radians(-sg*th(T_(f))), 4, 'Y') for f in FR])
    bake(sc, FR, [Matrix.Translation(C0+np.array([XC+9*in2(ramp(T_(f), CUT+1, CUT+9)), 0, -12.2-34*(1-out3(ramp(T_(f), 1, 13)))-52*in2(ramp(T_(f), CUT+1, CUT+9))])) @ Matrix.Rotation(math.radians(th(T_(f))-16*(1-out3(ramp(T_(f), 1, 13)))-20*in2(ramp(T_(f), CUT+1, CUT+9))), 4, 'Y') for f in FR])
    kl = area('door', tuple(C0+[-52, -66, 58]), tuple(C0), 70, 3.4e5, '#FFFFFF', 40); kr = area('doorr', tuple(C0+[70, -30, 20]), tuple(C0), 40, 7e4, '#FFD9A8', 90); [setattr(o, 'visible_glossy', False) for o in (kr,)]; pl = Place(tuple(C0), 90.); mirror(pl, (24, -150, -6), (XC, 0, -4), 170, 120, 1.7, '#F2F6FF', .5); e0, e1 = kl.data.energy, kr.data.energy
    def each(f): each0(f); t = T_(f); k = 1-.45*smooth(ramp(t, CUT, CUT+6)); kl.data.energy, kr.data.energy = e0*k, e1*k
    w.camera(lambda f: cam_open(f-A), F); return each, grade(w, bloom=.12, thr=1.0, fade=.02)
