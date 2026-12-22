"""Remember this name. 12 s.
Out of the blue head of a badge: Zoya. Then twelve more people in three seconds, each badge slamming down between us and the last one and throwing the camera back, until the
lens is flung over a field of 673 names. One push and they all go down, away from us, except the first. She has turned her back: What was the name?"""
from reels.kit import *
N = 288; HIT = [42, 54, 66, 78, 84, 90, 96, 102, 105, 108, 111, 114]; FIELD, PUSH, BACK, ANSWER, IN = 117, 150, 174, 222, 277
WHO = [('Zoya', 'Delegate'), ('Imran', 'Faculty'), ('Dr. Meera', 'Speaker'), ('Joseph', 'Press'), ('Farah', 'Delegate'), ('Arjun', 'Crew'), ('Nisha', 'Guest'), ('Omar', 'Delegate'), ('Dr. Priya', 'Speaker'), ('Samuel', 'Volunteer'), ('Tara', 'Delegate'), ('Dev', 'Crew'), ('Leela', 'Guest')]
MORE = [('Ananya', 'Delegate'), ('Dr. Rahul', 'Speaker'), ('Kiran', 'Delegate'), ('Divya', 'Crew'), ('Dr. Lakshmi', 'Faculty'), ('Dr. Vikram', 'Speaker'), ('Dr. Asha', 'Faculty'), ('Naveen', 'Delegate'), ('Dr. Yusuf', 'Speaker'), ('Ritu', 'Press'), ('Sanjay', 'Delegate'), ('Maria', 'Guest'), ('Rohan', 'Volunteer'), ('Sana', 'Delegate')]
P0, DIR = np.array([-60., -40.]), math.radians(24); D = np.array([math.cos(DIR), math.sin(DIR)]); SIDE = np.array([-D[1], D[0]]); STEP = 8.6; S = [0.]+[41.+STEP*i for i in range(12)]; LENS, NEAR, UPZ, DIP = 28, 26.2, 17.7, 29.4
def view(s, h=UPZ, dip=DIP, side=0., lens=LENS, **k):
    """The lens stands s cm in front of the first badge, h above the floor, looking at her and down by dip degrees."""
    c = P0+D*s+SIDE*side; a = c-D*40; return dict(loc=(c[0], c[1], h), at=(a[0]-SIDE[0]*side*40/max(s, 40), a[1]-SIDE[1]*side*40/max(s, 40), h-40*math.tan(math.radians(dip))), lens=lens, **k)
def field():
    """Everybody else: (s, side, column) on a brick grid, with a clearing round the first badge and the words."""
    G = []
    for c in range(-11, 12):
        for r in range(-13, 17):
            s, d = 41.+STEP*(r+.5*(c % 2)), c*12.4
            if c == 0 and 0 <= r < 12 or abs(d) < 17 and -11 < s < 40: continue
            G.append((s, d, c))
    return G
WAVE = lambda f, s, j: 90-(90-4.6)*clamp((s-(158-(f-PUSH)*12.5)-3*j)/62.)**2.05 if f > PUSH else 90.
def drop(f, h, top=34., n=6): return top*(1-ramp(f, h-n, h)**2) if f < h else .55*abs(math.sin((f-h)*1.25))*math.exp(-(f-h)/1.6)
OVER = [(131, (230., 124., 29.5, -12., 26.)), (151, (219., 114., 29.5, -4., 26.)), (160, (150., 52., 23., 6., 26.)), (168, (58., 24., 24.5, 2., 27.)), (BACK, (NEAR, UPZ, DIP, 0., 28.))]
def build(F):
    w = World('blue', (), ring=False, lit=(P0[0]+4, P0[1]), at_u=.27, fill=1.25); r = rng_(4); yaw = DIR+math.pi; lo, hi = min(F), max(F)
    for m, k in ((w.C['gloss'], .16), (w.C['band'], .10)): q = nodes(m); q.inputs['Emission Color'].default_value = (1, .985, .955, 1) if m is w.C['gloss'] else (*lin(BLUE), 1); q.inputs['Emission Strength'].default_value = k
    jit = r.normal(0, 1, (13, 3)); me = [card(n, ro, w.C) for n, ro in WHO]
    for i, o in enumerate(me):
        h = HIT[i-1] if i else 6; M = []
        for f in F:
            p = P0+D*S[i]+(SIDE*jit[i, 0]*.45 if i else 0); y = yaw+(math.radians(3.2)*jit[i, 1] if i else math.radians(-7)); ph, sp, z = 90-6.5*settle(f, h, 1.35, 2.4)*(f > h), 0., 0.
            if i: z = drop(f, h); ph = WAVE(f, S[i], 0) if f > PUSH else ph
            else: ph = 90+7*math.sin(math.pi*ramp(f, 0, 6)) if f < 6 else ph; sp = 540*out3(ramp(f, BACK-9, BACK))+9*settle(f, BACK, 1.5, 2.6)*(f > BACK)+540*out3(ramp(f, ANSWER-8, ANSWER))-9*settle(f, ANSWER, 1.5, 2.6)*(f > ANSWER)
            M.append(stand(p, y, ph, sp, z))
        bake(o, F, M, None if i == 0 else [f >= h-7 for f in F])
    if hi > FIELD-8:
        ms = [o.data for o in me[1:]]+[link_out(card(n, ro, w.C)) for n, ro in MORE]; G = field(); r = rng_(11); last = -1
        for s, d, c in G:
            j = int(r.integers(len(ms))); j = (j+1) % len(ms) if j == last else j; last = j; a, b, e = r.normal(0, 1, 3); h = FIELD+3*min(3, abs(c)//3)+(1 if e > 1.2 else 0)+(9 if abs(c) < 3 and s > 100 else 0); p = P0+D*(s+.25*a)+SIDE*(d+.3*b); y = yaw+math.radians(2.2)*e; o = inst('b', ms[j])
            bake(o, F, [stand(p, y, WAVE(f, s, a), 0, drop(f, h, 46., 6)) for f in F], [f >= h-6 for f in F])
    k = view(NEAR); A = say(w, k, ['Remember', 'this name'], .655, 148); B = say(w, k, ['What was', 'the name?'], .655, 148, dot=False); C_ = say(w, k, ['This is why', 'we print them'], .655, 116)
    motes(220, (P0[0]-140, P0[0]+90, P0[1]-90, P0[1]+90, 2, 60), (.02, .07), 5, 2.2, (.30, -.14, .08), F)
    def cam(f):
        s = 0.; j = sum(settle(f, h, 2.2, 1.8, .34) for h in [6]+HIT+[BACK, ANSWER] if f >= h); d = np.array([drift(f, 1, .24), drift(f, 3, .12), drift(f, 2, .18)]); fo = NEAR+1.6; st = .34; roll = j*.8
        for i, h in enumerate(HIT): n = 5 if i < 4 else 3; s += (S[i+1]-S[i])*out3(ramp(f, h-n+1, h+3 if i < 8 else h+2))
        if f < 115: q = view(s+NEAR)
        elif f < BACK:
            v = spline(f, [(114, (S[-1]+NEAR, UPZ, DIP, 0., 28.)), (121, (196., 66., 30., -5., 27.))]+OVER) if f < 133 else spline(f, OVER); q = view(v[0], v[1], v[2], v[3], v[4]); roll += float(keys(f, [(114, 0), (122, -4), (132, -1.5), (151, 0), (161, 5), (BACK, 0)], smooth)); fo = float(keys(f, [(114, NEAR+1.6), (122, 150.), (132, 200.), (151, 200.), (160, 96.), (168, 50.), (BACK, NEAR+1.6)], smooth)); st = float(keys(f, [(114, .34), (122, 1.6), (150, 2.0), (160, .8), (BACK, .34)], smooth))
        else: q = view(NEAR)
        l, a = np.array(q['loc']), np.array(q['at']); t = (1-out5(ramp(f, 0, 9))) if f < 10 else quint(ramp(f, IN-4, N-1))**1.25                      # out of the blue head of the badge, and back into it
        if t > 0: c = P0+SIDE*3.1; e = np.array([*(c+D*1.9), 12.85]); g = np.array([*c, 12.85]); l = l+(e-l)*t; a = a+(g+(g-e)*6-a)*t; fo = mix(fo, 1.9, t); roll *= 1-t
        return dict(loc=l+d*(1-t)+np.array([0, 0, j*.5*(1-t)]), at=a+d*.5*(1-t), lens=q['lens'], roll=roll, fstop=mix(st, 1.2, t), focus=fo)
    w.camera(cam, F); g = grade(w); return shown([(A, 0, HIT[0]+3), (B, BACK-1, ANSWER-3), (C_, ANSWER-3, N)]), g
CUTS = [(build, 0, N)]; STILL = [(8, 42), (176, 222), (224, 276)]          # the holds: here the final may compute frames (see quick.py)
