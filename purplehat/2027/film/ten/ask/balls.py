"""Where every ball is in every frame. 401 balls: flight from the seat by plain ballistics, the pouring into the tubes by a small simulation (balls, walls, the lens itself), the fountain at the end by ballistics again.
The result is kept in $PHE/work/ten/ask/balls.npz; python ten/ask/prepare.py makes it on another machine (half a minute)."""
import os, math, numpy as np
from numba import njit
F0, F1 = -3, 524; BR = 9.; RI, RO = 30.5, 34.; X0 = 122.; ZB, ZT = 46., 546.; H = ZT-ZB; G = 2.45                       # ball; tube inside, outside; axis at +-X0; glass from ZB to ZT; gravity in cm / frame^2
ROWS, COLS, RP, CP, Y1 = 17, 26, 94., 64., -800.; RISE = 19.; FLOOR = -60.; HERO = 0; LASTB = 400
LAND = 222                                                                                # the last ball touches the rail
def seat(r, c):
    """The middle of a seat cushion's top, where its ball waits."""
    x = (c-(COLS-1)/2)*CP; x += 34. if x > 0 else -34.; return np.array([x, Y1-r*RP, FLOOR+max(r-1, 0)*RISE+47.])
def ramp(t, a, b): return min(1., max(0., (t-a)/(b-a)))
def smooth(u): u = min(1., max(0., u)); return u*u*(3-2*u)
CAM = [(108, 640.), (113, 425.), (118, 176.), (123, 100.), (130, 112.), (140, 152.), (150, 208.), (160, 270.), (170, 336.), (180, 392.), (190, 442.), (197, 520.), (204, 640.)]        # height of the lens while it is in the left tube
def lens_z(f):
    from scipy.interpolate import PchipInterpolator as P
    k = np.array(CAM); return float(P(k[:, 0], k[:, 1])(min(max(f, 108), 204)))
AZ = [(108, -90.), (118, -90.), (130, -62.), (150, -18.), (172, -14.), (190, -50.), (206, -88.)]        # and where it looks (compass)
def lens_az(f):
    from scipy.interpolate import PchipInterpolator as P
    k = np.array(AZ); return float(P(k[:, 0], k[:, 1])(min(max(f, 108), 206)))
def lens_xy(f):
    """The lens keeps its back to the glass."""
    a = math.radians(lens_az(f)); return -X0-13.*math.cos(a), -13.*math.sin(a)
@njit(cache=True)
def step(P, V, on, side, x0, br, ri, zb, zt, g, dt, cx, cy, cz, cr, it):
    n = len(P); Q = P.copy()
    for i in range(n):
        if on[i]: V[i, 2] -= g*dt; Q[i] = P[i]+V[i]*dt
    for _ in range(it):
        for i in range(n):
            if not on[i]: continue
            for j in range(i+1, n):
                if not on[j] or side[i] != side[j]: continue
                dz = Q[i, 2]-Q[j, 2]
                if abs(dz) > 2*br: continue
                dx, dy = Q[i, 0]-Q[j, 0], Q[i, 1]-Q[j, 1]; d2 = dx*dx+dy*dy+dz*dz
                if 1e-9 < d2 < 4*br*br: d = math.sqrt(d2); k = (2*br-d)/d*.5; Q[i, 0] += dx*k; Q[i, 1] += dy*k; Q[i, 2] += dz*k; Q[j, 0] -= dx*k; Q[j, 1] -= dy*k; Q[j, 2] -= dz*k
        for i in range(n):
            if not on[i]: continue
            ax = side[i]*x0
            if side[i] < 0 and cr > 0:                                                    # the lens is in the way
                dx, dy = Q[i, 0]-cx, Q[i, 1]-cy; dz = Q[i, 2]-min(max(Q[i, 2], cz-10), cz+120); d = math.sqrt(dx*dx+dy*dy+dz*dz)          # a shield before and above it: what falls goes by at the sides
                if d < cr+br: k = (cr+br-d)/max(d, .01); Q[i, 0] += dx*k; Q[i, 1] += dy*k; Q[i, 2] += dz*k*.3
            dx, dy = Q[i, 0]-ax, Q[i, 1]; d = math.sqrt(dx*dx+dy*dy)
            if Q[i, 2] < zt+4 and d > ri-br: k = (ri-br)/d; Q[i, 0] = ax+dx*k; Q[i, 1] = dy*k
            if Q[i, 2] < zb+br: Q[i, 2] = zb+br
    for i in range(n):
        if on[i]:
            for k in range(3): V[i, k] = (Q[i, k]-P[i, k])/dt*(.9965 if k == 2 else .994)
            V[i, 2] = min(max(V[i, 2], -58.), 9.); V[i, 0] = min(max(V[i, 0], -14.), 14.); V[i, 1] = min(max(V[i, 1], -14.), 14.)
            P[i] = Q[i]
def schedule():
    """When each ball drops into a mouth (frame) and into which: left ahead, right ahead, equal at the end."""
    a, b = 97., 199.; cum = lambda u, s: 200*(u**1.12)+s*13*math.sin(2*math.pi*u*1.5)*(1-u)**.6; out = []
    for s in (-1, 1):
        U = np.linspace(0, 1, 2000); C = np.maximum.accumulate([cum(u, -s*1.) for u in U]); C = C/C[-1]*200
        for k in range(200): out.append((a+(b-a)*float(np.interp(k+.5, C, U)), s))
    lt = [t for t, s in out if s < 0]; keep = [t for k, t in enumerate(lt) if not 98.5 < t < 121 or k % 7 == 0]; n = len(lt)-len(keep); late = [121.5+52*((k+.5)/n)**1.1 for k in range(n)]; L_ = sorted(keep+late)          # while we fall in, nearly nobody else does
    return [(t, -1) for t in L_]+[(t, s) for t, s in out if s > 0]
def mark_slots():
    """Beads on the strokes of the mark, one ball wide, and its three dots. Middle at 0, 0; cm. Returns points and the width of the mark."""
    from reels.kit import path, W, DOT
    k = 2*BR*1.10/W; pts = []
    for id_ in ('P', 'h-stem', 'h-arch', 'E-top', 'E-bowl'):
        u, q, t, n = path(id_, 4.); q = np.asarray(q)*k; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = max(2, int(round(d[-1]/(2*BR*1.03)))+1)
        for v in np.linspace(0, d[-1], m):
            p = np.array([np.interp(v, d, q[:, 0]), np.interp(v, d, q[:, 1])])
            if all(np.linalg.norm(p-o) > 2*BR*.93 for o in pts): pts.append(p)
    for c in DOT.values(): pts.append(np.array(c[:2])*k)
    return np.array(pts), 840*k
MARKY = -400.
def bend(P, side, th):
    """The tube bows inwards: th is the angle of its mouth. Works on any points of the tube, x y z in the hall."""
    P = np.asarray(P, float); 
    if abs(th) < 1e-6: return P.copy()
    u = (P[..., 0]-side*X0)*-side; h = np.maximum(P[..., 2]-ZB, 0); a = th*h/H; R = H/th; q = P.copy(); q[..., 0] = side*X0-side*(R*(1-np.cos(a))+u*np.cos(a)); q[..., 2] = np.where(P[..., 2] > ZB, ZB+R*np.sin(a)-u*np.sin(a), P[..., 2]); return q
TH1 = next(t for t in np.linspace(.05, .8, 3000) if bend(np.array([X0-RO-3.2, 0, ZT+2.]), 1, t)[0] <= 0.)          # here the two rims touch
def bow(f):
    """Angle of the bow: slow, a pause of respect, and on; back up when everything flies."""
    if f < 312: return 0.
    if f < 366: return TH1*(smooth(ramp(f, 316, 351))-.012*math.exp(-max(f-351, 0)/2.5)*math.sin(max(f-351, 0)*1.5))
    u = ramp(f, 364, 384); return TH1*(1-u)**3*math.cos(u*6.0) if u < 1 else 0.
def make():
    g = np.random.default_rng(5); S = schedule(); N = 401; FR = np.arange(F0, F1+1); B = np.zeros((len(FR), N, 3), np.float32); seats = [(r, c) for r in range(ROWS) for c in range(COLS)]; g.shuffle(seats); hero_seat = (5, 10)
    order = sorted(range(400), key=lambda i: S[i][0]); L = [i for i in order if S[i][1] < 0]; h = min(L, key=lambda i: abs(S[i][0]-108.5)); S[h] = (108.5, -1); S[0], S[h] = S[h], S[0]                      # ball 0 is the one we ride on
    seats.remove(hero_seat); far = [s for s in seats if s[0] >= 1]; pick_ = [hero_seat]+far[:399]; pick_ += [(9, 14)] if (9, 14) not in pick_ else [next(s for s in seats if s not in pick_)]
    side = np.array([s for _, s in S]+[0]); tin = np.array([t for t, _ in S]+[1e9]); P0 = np.array([seat(*s)+[0, 0, BR*.62] for s in pick_]); mouth = np.array([[s*X0+g.uniform(-9, 9), g.uniform(-15, 6), ZT+BR] for s in side]); mouth[0] = [-X0, -8, ZT+BR]
    apex = np.array([max(780., 700+g.uniform(0, 260)) for _ in range(N)]); apex[0] = 880.; up = np.sqrt(2*(apex-P0[:, 2])/G); dn = np.sqrt(2*(apex-mouth[:, 2])/G); T = up+dn; t0 = tin-T; vz = G*up; vxy = (mouth[:, :2]-P0[:, :2])/T[:, None]
    print('first start %.1f, hero starts %.1f' % (t0[:400].min(), t0[0]))
    ONE = {'p': np.zeros((400, 3)), 'v': np.zeros((400, 3)), 'on': np.zeros(400, np.bool_)}; sub = 20; sd = side[:400].astype(np.int64)
    for k, f in enumerate(FR):
        if f <= 236:
            for q in range(sub):
                ft = f-1+(q+1)/sub; new = (tin[:400] <= ft) & ~ONE['on']
                for i in np.where(new)[0]: ONE['on'][i] = True; ONE['p'][i] = mouth[i]; ONE['v'][i] = [vxy[i, 0]*.35, vxy[i, 1]*.35, -G*dn[i]]
                cz = lens_z(ft); lx, ly = lens_xy(ft); a_ = math.radians(lens_az(ft)); step(ONE['p'], ONE['v'], ONE['on'], sd, X0, BR, RI, ZB, ZT, G, 1/sub, lx+13*math.cos(a_), ly+13*math.sin(a_), cz, 12.6 if 112 <= ft <= 200 else 0., 5)
        for i in range(400):
            if ONE['on'][i]: B[k, i] = ONE['p'][i]
            else: t = f-t0[i]; B[k, i] = P0[i] if t <= 0 else [P0[i, 0]+vxy[i, 0]*t, P0[i, 1]+vxy[i, 1]*t, P0[i, 2]+vz[i]*t-.5*G*t*t]
    REST = ONE['p'].copy(); print('levels', REST[sd < 0, 2].max(), REST[sd > 0, 2].max())
    # ------------------------------------------------ the last one: over the rail, left, right, stop
    zr = ZT+13.8; K = [(LAND, -16., 0.), (229, -25., 0.), (237, -37., 0.), (249, 34., 0.), (259, -12., 0.), (266, 3., 0.), (272, 0., 0.)]; from scipy.interpolate import PchipInterpolator as PC; px = PC([q[0] for q in K], [q[1] for q in K]); a = 47.; TT = 0; z0 = P0[400]; up4 = math.sqrt(2*(860-z0[2])/G); dn4 = math.sqrt(2*(860-zr)/G); s4 = LAND-up4-dn4; v4 = np.array([-16.-z0[0], 0-z0[1]])/(up4+dn4)
    tip = lambda th: bend(np.array([X0-RO-3.2, 0, ZT+2.]), 1, th)[2]
    for k, f in enumerate(FR):
        t = f-s4
        if t <= 0: p = z0
        elif f < LAND: p = [z0[0]+v4[0]*t, z0[1]+v4[1]*t, z0[2]+G*up4*t-.5*G*t*t]
        else:
            d = f-LAND; hop = 0
            for a_, b_, h_ in ((0, 7, 15.), (7, 11.5, 5.), (11.5, 14, 1.2)):
                if a_ <= d < b_: u = (d-a_)/(b_-a_); hop = 4*h_*u*(1-u)
            p = [float(px(min(f, 272))), 0., zr+hop]
            if f > 312: u = bow(f)/TH1; p = [.8*math.sin((f-351)*.55)*math.exp(-(f-351)/7.) if f > 351 else 0., 0., (1-smooth(ramp(u, .0, 1.)))*zr+smooth(ramp(u, 0, 1))*(tip(TH1)+7.6)]
        B[k, 400] = p
    # ------------------------------------------------ the fountain: 40 find their place, the others fly past us and out
    M, mw = mark_slots(); m = len(M); near = np.argsort([-REST[i, 2] for i in range(400)]); hold = near[8:8+m]; ang = np.argsort(M[:, 0]); LF = [i for i in hold]; LF.sort(key=lambda i: REST[i, 0]); slot = {i: M[j] for i, j in zip(LF, ang)}; rank = np.empty(400); 
    for s in (-1, 1): I = np.where(sd == s)[0]; rank[I[np.argsort(-REST[I, 2])]] = np.arange(len(I))
    for i in range(401):
        r = REST[i] if i < 400 else None; s = side[i] if i < 400 else 1
        for k, f in enumerate(FR):
            if f <= 312 and i < 400 and f > 236: B[k, i] = r
            if f <= 312: continue
            if i == 400:
                if f >= 364: t = min(f-364, 60); B[k, i] = [6*t, -30*t, tip(TH1)+7.6+46*t-.5*G*t*t]
                continue
            t1 = 364.+rank[i]*.088; q = bend(r, s, bow(f)); 
            if f < t1: B[k, i] = q; continue
            rise = 4.; t = f-t1; top = bend(np.array([s*X0, 0, ZT+BR]), s, bow(t1+rise)*1.)
            if t < rise: u = (t/rise)**1.6; z = r[2]+(ZT+BR-r[2])*u; B[k, i] = bend(np.array([s*X0+(r[0]-s*X0)*(1-u*.6), r[1]*(1-u*.6), min(z, ZT+BR)]), s, bow(f)); continue
            t -= rise; h1 = np.random.default_rng(1000+i)
            if i in slot: tgt = np.array([slot[i][0], MARKY+slot[i][1], BR*.9]); az = h1.uniform(560, 700)
            else:
                an = h1.uniform(0, 2*math.pi); rr = h1.uniform(560, 1500); tgt = np.array([math.cos(an)*rr*.8, MARKY+math.sin(an)*rr, BR])
                if tgt[1] > 250: tgt[1] = 250-(tgt[1]-250)
                if abs(tgt[0]) < 330 and -860 < tgt[1] < 0: tgt[0] = math.copysign(h1.uniform(360, 900), tgt[0]+s)
                az = h1.uniform(620, 1050)
            az = max(az, top[2]+30); t_u = math.sqrt(2*(az-top[2])/G); t_d = math.sqrt(2*(az-tgt[2])/G); TF = t_u+t_d; v = (tgt[:2]-top[:2])/TF
            if t < TF: B[k, i] = [top[0]+v[0]*t, top[1]+v[1]*t, top[2]+G*t_u*t-.5*G*t*t]
            else:
                d = t-TF
                if i in slot:
                    hop = 0
                    for a_, b_, h_ in ((0, 7, 11.), (7, 11, 3.2), (11, 13.5, .8)):
                        if a_ <= d < b_: u = (d-a_)/(b_-a_); hop = 4*h_*u*(1-u)
                    out = max(0., f-(486+5*h1.random())); an = math.atan2(slot[i][1], slot[i][0]+.01)+h1.uniform(-.5, .5); e = 1.4*out*out; B[k, i] = [tgt[0]+math.cos(an)*e, tgt[1]+math.sin(an)*e, tgt[2]+hop]
                else:
                    zf = lambda x, y: BR if y > -720 else -900.; e = v*d*.75; x, y = tgt[0]+e[0], tgt[1]+e[1]; n_ = (d % 9)/9; B[k, i] = [x, y, BR+max(0, 40-3*d)*4*n_*(1-n_)*(y > -720)]
    return dict(B=B, side=side, tin=tin, t0=np.r_[t0[:400], s4], seats=np.array(pick_), REST=REST, slots=M, mw=mw)
def load():
    p = os.path.join(os.environ.get('PHE', '/opt/phe'), 'work/ten/ask/balls.npz'); os.makedirs(os.path.dirname(p), exist_ok=True); src = os.path.getmtime(__file__)
    if not os.path.exists(p) or os.path.getmtime(p) < src: d = make(); q = '%s.%d.npz' % (p, os.getpid()); np.savez_compressed(q, **d); os.replace(q, p)
    return dict(np.load(p))
