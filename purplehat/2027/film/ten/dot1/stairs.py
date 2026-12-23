"""Numbers of the stair, the sun, the resting lens and the slide between sun and stair. Everything repeats along V (19 steps)."""
import os, math, numpy as np
from ten.dot1.edit import *
GO, UP, R = 30., 17., 5.5                           # tread, riser, radius of a ball, in cm
WALL, LEFT, TH = 134., -120., 27.                    # y of the blue wall, y of the open side, thickness of a step
G = 980./576.                                       # cm per frame squared
V = STEPS*np.array([GO, 0., -UP])
AZ, EL = math.radians(-66.), math.radians(53.)      # the sun: 0 = straight in front of the stair, minus = from the open side
S = np.array([math.cos(EL)*math.cos(AZ), math.cos(EL)*math.sin(AZ), math.sin(EL)])          # towards the sun
SINK = 1.6                                          # how deep the step lies under the three balls
# ---- the resting lens looks down along the sun; the picture is turned so that the edges of the steps lie level
MARK_W, MARK_X, MARK_Y = 760., 540., 830.                         # the mark in the picture (1080 x 1920): width, middle, height of its own zero line
LENS_H = 42.; F_PX = LENS_H/36*1920; D_H = R*840/(24.397*MARK_W)*F_PX       # so far away that a ball is as large as a dot of the mark
FWD = -S; RIGHT = np.array([0, 1., 0])-FWD[1]*FWD; RIGHT /= np.linalg.norm(RIGHT); UPV = np.cross(RIGHT, FWD)
DOTS = {'P': (-395.603, -111.499), 'h': (108.581, -128.529), 'E': (395.603, -128.529)}; m_ = MARK_W/840
def step_top(k): return -UP*k
MID = np.array([GO*LAND/12+17., 0., step_top(LAND//12)-SINK+R])                              # about the middle of the row of dots
_px = np.array([MARK_X+m_*np.mean([v[0] for v in DOTS.values()]), MARK_Y-m_*DOTS['h'][1]])
LOC_H = MID-D_H*(FWD+RIGHT*(_px[0]-540)/F_PX-UPV*(_px[1]-960)/F_PX)
def ray(px, py): d = FWD+RIGHT*(px-540)/F_PX-UPV*(py-960)/F_PX; return d
def project(P): q = np.asarray(P, float)-LOC_H; z = q @ FWD; return 540+F_PX*(q @ RIGHT)/z, 960-F_PX*(q @ UPV)/z, z
def on_step(name):
    """Where the ball has to lie on its step to be seen as this dot."""
    d = ray(MARK_X+m_*DOTS[name][0], MARK_Y-m_*DOTS[name][1]); t = (MID[2]-LOC_H[2])/d[2]; return LOC_H+t*d
REST = [on_step(n) for n in 'PhE']
AT_H = LOC_H+FWD*D_H
# ---- where the balls touch the steps: they weave through each other like a plait
def lane(i, k):
    """(across, along the tread) for step k of the loop: a narrow plait that opens before step 16, where they lie as wide apart as the dots, and closes again after it."""
    a = 2*math.pi*(3*k/STEPS+i/3.); y = 8+21*math.cos(a); q = {13: .12, 14: .34, 15: .66, 17: .62, 18: .26}.get(k, 0.); return y+(REST[i][1]-y)*q, 15.+.4*math.sin(2*a+i)
def touch(i, k):
    n, k0 = divmod(k, STEPS)
    if k0 == LAND//12: p = REST[i].copy()
    else: y, x = lane(i, k0); p = np.array([GO*k0+x+(4.5, 0, -4.5)[i], y, step_top(k0)+R])
    return p+n*V
def when(i, k): n, k0 = divmod(k, STEPS); return T[i][k0]+n*END if k0 < STEPS else None
def ball_at(i, f):
    """Middle of ball i at frame f: exact fall between two contacts."""
    k = 0
    while when(i, k) > f: k -= 1
    while when(i, k+1) <= f: k += 1
    a, b, pa, pb = when(i, k), when(i, k+1), touch(i, k), touch(i, k+1)
    if k % STEPS == LAND//12:                                                                 # lies on the step until it is thrown
        leave = JUMP+(k//STEPS)*END
        if f <= leave: p = pa.copy(); p[2] = step_top(k)+R+dip(k, f); return p
        a = leave; pa = pa.copy(); pa[2] = step_top(k)+R+dip(k, a)
    if (k+1) % STEPS == LAND//12: pb = pb.copy(); pb[2] = step_top(k+1)+R                    # it comes down on the step before that gives way
    u, L = f-a, b-a; p = pa+(pb-pa)*u/L; p[2] = pa[2]+(pb[2]-pa[2])*u/L+.5*G*u*(L-u); return p
def dip(k, f):
    """How a step gives way: a short knock at every contact, a slow deep one under the three together, then it throws them."""
    n, k0 = divmod(k, STEPS); z = 0.; g = f-n*END
    for shift in (-END, 0, END):
        h = g-shift
        if k0 == LAND//12:
            if LAND <= h < JUMP-7: d = h-LAND; z += -SINK*(1-math.exp(-d/2.2)*math.cos(d*.62))
            elif JUMP-7 <= h < JUMP: u = (h-JUMP+7)/7.; z += -SINK-1.7*math.sin(math.pi*.5*u)**2*(1 if u < .75 else (1-u)/.25)+(SINK+1.4)*max(0, (u-.75)/.25)
            elif h >= JUMP: d = h-JUMP; z += 1.4*math.exp(-d/3.)*math.cos(d*.75)
        else:
            for i in range(3):
                d = h-T[i][k0]
                if 0 <= d < 60: z += -1.9*math.exp(-d/3.4)*math.sin(min(d*.95, math.pi/2) if d < 1.7 else d*.62+.55)
    return z
# ---- the slide: a pane between sun and stair, 19 steps long, with leaves and the strokes of the mark, computed so that from the resting lens it is the mark, exactly
V_S = V-(V @ S)*S; LEN = float(np.linalg.norm(V_S)); EV = V_S/LEN; EU = np.cross(EV, S)       # EU: about -y .. +y
if EU[1] < 0: EU = -EU
U0, U1 = -330., 330.; PX = 5.                                                               # width of the pane, pixels per cm
V0 = float(MID @ EV)-LEN*.62                                                                 # where a pane begins
def first_hit(u, v):
    """The spot of the stair that the sun ray through (u, v) lights. Arrays."""
    P0 = u[..., None]*EU+v[..., None]*EV+900*S; best = np.full(u.shape, 1e9)
    for k in range(6, 26):
        z = step_top(k)-(SINK if k == LAND//12 else 0); t = (P0[..., 2]-z)/S[2]; x = P0[..., 0]-t*S[0]; ok = (x >= GO*k) & (x < GO*(k+1)); best = np.where(ok & (t < best), t, best)
        t = (P0[..., 0]-GO*(k+1))/S[0]; z = P0[..., 2]-t*S[2]; ok = (z >= step_top(k+1)-3) & (z < step_top(k)-(SINK if k == LAND//12 else 0)); best = np.where(ok & (t < best), t, best)
    return P0-best[..., None]*S, best < 1e8
def leaf(g, u, v, r, th): a = np.linspace(0, 2*math.pi, 25)[:-1]; e = np.stack([np.cos(a)*r, np.sin(a)*r*.36*(1-.42*np.cos(a))], 1); c, s = math.cos(th), math.sin(th); return e @ np.array([[c, s], [-s, c]])+[u, v]
def slide(folder='/opt/phe/work/ten/dot1'):
    """Two panes: the leaves, which sway, and the strokes of the mark, which stand still."""
    path = [folder+'/leaves.png', folder+'/strokes.png']
    if all(os.path.exists(p) for p in path): return path
    import cv2; from reels.kit import flat_mark
    H, W = round(LEN*PX), round((U1-U0)*PX); g = np.random.default_rng(11); lv = np.zeros((H, W), np.uint8); q = lambda P: np.round((np.asarray(P)-[U0, 0])*PX*16).astype(np.int32)
    um, vm = float(MID @ EU), float(MID @ EV)-V0
    def twig(u, v, th, L, n, size):                                                           # a branch with leaves on both sides, drawn three times so that it runs over the join
        p = np.array([u, v], float); P = [p.copy()]
        for j in range(n):
            th += g.normal(0, .10); p = p+L/n*np.array([math.cos(th), math.sin(th)]); P.append(p.copy()); r = size*g.uniform(.75, 1.2)*(1-.35*j/n)
            for sd in (-1, 1):
                if g.random() < .86: a = th+sd*g.uniform(.5, 1.05); c = p+r*.95*np.array([math.cos(a), math.sin(a)]); Q = leaf(g, *c, r, a); [cv2.fillPoly(lv, [q(Q+[0, o])], 255, cv2.LINE_AA, 4) for o in (-LEN, 0, LEN)]
        for o in (-LEN, 0, LEN): cv2.polylines(lv, [q(np.array(P)+[0, o])], False, 255, max(2, int(PX*.55)), cv2.LINE_AA, 4)
    for u, v, th, L, n, s in ((-70, -LEN*.30, .5, 150, 11, 13), (150, -LEN*.16, 2.7, 190, 13, 14), (-150, LEN*.02, .15, 90, 7, 13), (-160, LEN*.30, -.35, 150, 11, 13), (190, LEN*.24, 2.9, 130, 9, 14), (40, LEN*.40, 1.2, 120, 9, 12), (210, LEN*.02, 2.2, 90, 7, 13), (-60, LEN*.55, .2, 170, 12, 13), (270, -LEN*.36, 2.4, 160, 11, 15), (300, LEN*.45, 2.8, 170, 11, 15)): twig(um+u, vm+v, th, L, n, s)
    a = lv.astype(np.float32)[..., None]/255
    # the strokes: a picture of the mark as the resting lens has to see it, thrown back on to the stair and from there to the pane
    k = 3; M = np.zeros((1920*k, 1080*k), np.uint8)
    for P, F, kind in flat_mark(MARK_W, 0, 0):
        if kind == 'stroke':
            P = np.stack([MARK_X+P[:, 0], MARK_Y-P[:, 1]], 1); [cv2.fillPoly(M, [np.round(P[list(f)]*k*16).astype(np.int32)], 255, cv2.LINE_8, 4) for f in F]
    M = cv2.GaussianBlur(M, (0, 0), k*.6).astype(np.float32)/255; uu, vv = np.meshgrid(U0+(np.arange(W)+.5)/PX, V0+(np.arange(H)+.5)/PX); X, ok = first_hit(uu, vv); x, y, _ = project(X); m = cv2.remap(M, (x*k).astype(np.float32), (y*k).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)*ok; m = m[..., None]
    clear = cv2.GaussianBlur((cv2.dilate((m[..., 0] > .3).astype(np.uint8), np.ones((int(PX*76),)*2, np.uint8))).astype(np.float32), (0, 0), PX*2)[..., None]; a = a*(1-np.clip(clear*1.6-.3, 0, 1))
    leafc, inkc = np.array([.030, .045, .11], np.float32), np.array([.030, .012, .16], np.float32); os.makedirs(folder, exist_ok=True)
    for p, k_, c in ((path[0], a, leafc), (path[1], m, inkc)): tmp = p[:-4]+'.%d.png' % os.getpid(); cv2.imwrite(tmp, np.round(np.clip(1-k_+c*k_, 0, 1)[..., ::-1]*65535).astype(np.uint16)); os.replace(tmp, p)
    return path
def sway(f): a = 2*math.pi*f/END; return 2.3*math.sin(2*a+.4)+1.*math.sin(5*a), 1.5*math.sin(3*a+1.)+.6*math.sin(7*a)          # cm, across and along; a light wind that is back where it was after a loop
if __name__ == '__main__':
    print('sun', S, 'V along the sun', V @ S, 'pane', LEN); print('rest', [np.round(p, 2).tolist() for p in REST]); print('dots', [np.round(project(p), 1).tolist() for p in REST])
    B = np.array([[ball_at(i, f/4) for i in range(3)] for f in range(0, END*4)]); print('closest two balls come:', min(np.linalg.norm(B[:, a]-B[:, b], axis=1).min() for a, b in ((0, 1), (0, 2), (1, 2))).round(1), 'cm; loop error', max(np.abs(ball_at(i, 288)-V-ball_at(i, 0)).max() for i in range(3)))
    print('highest above its step', [round(max(ball_at(i, f)[2]-(-UP*((ball_at(i, f)[0])/GO)) for f in range(END)), 1) for i in range(3)]); print(slide())
