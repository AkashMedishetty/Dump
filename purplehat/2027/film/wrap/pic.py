"""A small renderer made for one thing: a frozen picture in layers, letters between them, a wave of light, one moving lens. About forty times faster than a path tracer, and without noise.
World: metres, the phone at 0, 0, 0, looking along +y, z up. A picture is the mean of K looks through the lens while the shutter is open, each a little beside the other: that gives motion blur and smooth edges at once.
Order of drawing: far to near. Every layer lies over what is behind it with its own soft edge."""
import numpy as np, math
from numba import njit
NEAR = .03; TAU = 2*math.pi
@njit(fastmath=True, cache=True)
def project(P, R, o, fx, cx, cy, Q):
    """R: the lens's right, up and back as columns; Q: x, y in the picture, 1 / distance."""
    for i in range(P.shape[0]):
        x, y, z = P[i, 0]-o[0], P[i, 1]-o[1], P[i, 2]-o[2]; d = -(R[0, 2]*x+R[1, 2]*y+R[2, 2]*z)
        if d < NEAR: Q[i, 2] = 0.; continue
        w = 1./d; Q[i, 0] = cx+fx*(R[0, 0]*x+R[1, 0]*y+R[2, 0]*z)*w; Q[i, 1] = cy-fx*(R[0, 1]*x+R[1, 1]*y+R[2, 1]*z)*w; Q[i, 2] = w
@njit(fastmath=True, inline='always')
def tri(Q, A, a, b, c, B, W, H, m):
    """One triangle into B: 1 / distance, then m properties times that."""
    wa, wb, wc = Q[a, 2], Q[b, 2], Q[c, 2]
    if wa <= 0. or wb <= 0. or wc <= 0.: return
    xa, ya, xb, yb, xc, yc = Q[a, 0], Q[a, 1], Q[b, 0], Q[b, 1], Q[c, 0], Q[c, 1]; x0, x1, y0, y1 = min(xa, xb, xc), max(xa, xb, xc), min(ya, yb, yc), max(ya, yb, yc)
    if x1 < 0 or y1 < 0 or x0 > W-1 or y0 > H-1: return
    D = (xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
    if abs(D) < 1e-9: return
    i = 1./D; X0, X1, Y0, Y1 = max(0, int(math.ceil(x0))), min(W-1, int(x1)), max(0, int(math.ceil(y0))), min(H-1, int(y1)); e = -1e-5
    for y in range(Y0, Y1+1):
        for x in range(X0, X1+1):
            s = ((x-xa)*(yc-ya)-(xc-xa)*(y-ya))*i; t = ((xb-xa)*(y-ya)-(x-xa)*(yb-ya))*i; r = 1.-s-t
            if s >= e and t >= e and r >= e:
                w = r*wa+s*wb+t*wc
                if w > B[y, x, 0]:
                    B[y, x, 0] = w; ra, sb, tc = r*wa, s*wb, t*wc
                    for k in range(m): B[y, x, k+1] = ra*A[a, k]+sb*A[b, k]+tc*A[c, k]
@njit(fastmath=True, cache=True)
def grid(Q, A, n, k, keep, B, W, H):
    B[:] = 0.
    for r in range(n-1):
        for c in range(k-1):
            if keep[r, c]: a = r*k+c; tri(Q, A, a, a+k, a+k+1, B, W, H, 2); tri(Q, A, a, a+k+1, a+1, B, W, H, 2)
@njit(fastmath=True, cache=True)
def solid(Q, A, F3, B, W, H):
    B[:] = 0.
    for i in range(F3.shape[0]): tri(Q, A, F3[i, 0], F3[i, 1], F3[i, 2], B, W, H, 6)
@njit(fastmath=True, cache=True)
def layer(B, T, F, o, wave, own, relit, rim, lines, tint, blue, lamps, fade, back, N, glow, keep):
    """T: colour (linear) 3, edge, print, normal 3, distance. F: the picture so far (linear). back: how near the returning wave is; behind it one sees N, the next clip, as it will fill the picture. keep: how much of its own colours the layer keeps when time stands still."""
    H, W = F.shape[:2]; th, tw = T.shape[:2]; q = np.zeros(9, np.float32)
    for y in range(H):
        for x in range(W):
            w = B[y, x, 0]
            if w <= 0.: continue
            u, v = B[y, x, 1]/w, B[y, x, 2]/w; u = min(max(u, 0.), tw-1.001); v = min(max(v, 0.), th-1.001); iu, iv = int(u), int(v); a, b = u-iu, v-iv; k0, k1, k2, k3 = (1-a)*(1-b), a*(1-b), (1-a)*b, a*b
            al = (T[iv, iu, 3]*k0+T[iv, iu+1, 3]*k1+T[iv+1, iu, 3]*k2+T[iv+1, iu+1, 3]*k3)*fade
            if al < .004: continue
            for j in range(9): q[j] = T[iv, iu, j]*k0+T[iv, iu+1, j]*k1+T[iv+1, iu, j]*k2+T[iv+1, iu+1, j]*k3
            far = q[8]; d = wave-far; g = 0.; done = 0.
            if d > 0: done = min(1., d/(.05*far+.10)); done = done*done*(3-2*done); g += lines*1.9*math.exp(-5.*d/far)*(.5+.5*math.sin(TAU*math.log2(far)/.085))**26
            e = d/(.016*far+.012)
            if -3. < e < 3.: g += lines*3.4*math.exp(-e*e)
            if back < 1e8:
                d = far-back
                if d > .0:
                    e = d/(.03*far+.01); e = 2.6*math.exp(-e*e); r0, r1, r2 = N[y, x, 0]+e*blue[0], N[y, x, 1]+e*blue[1], N[y, x, 2]+e*blue[2]; F[y, x, 0] += (r0-F[y, x, 0])*al; F[y, x, 1] += (r1-F[y, x, 1])*al; F[y, x, 2] += (r2-F[y, x, 2])*al; continue
                e = -d/(.05*far+.02); g += 2.6*math.exp(-e*e)
            r0, r1, r2 = q[0], q[1], q[2]
            if done > 0:
                p = q[4]; nx, ny, nz = q[5], q[6], q[7]; z = 1./w; L = own; gb = 0.
                if relit > 0 or rim > 0 or glow.shape[0] > 0:
                    # the point in the room, from the lens
                    px, py, pz = B[y, x, 3], B[y, x, 4], B[y, x, 5]; lit = 0.
                    for j in range(lamps.shape[0]): lx, ly, lz = lamps[j, 0]-px, lamps[j, 1]-py, lamps[j, 2]-pz; s2 = lx*lx+ly*ly+lz*lz; c = (lx*nx+ly*ny+lz*nz)/math.sqrt(s2); lit += lamps[j, 3]*max(0., c)/s2
                    vx, vy, vz = o[0]-px, o[1]-py, o[2]-pz; c = abs((vx*nx+vy*ny+vz*nz)/math.sqrt(vx*vx+vy*vy+vz*vz)); g += rim*done*(1-min(1., c))**4; L += relit*lit
                    for j in range(glow.shape[0]): lx, ly, lz = glow[j, 0]-px, glow[j, 1]-py, glow[j, 2]-pz; s2 = lx*lx+ly*ly+lz*lz+.02; gb += glow[j, 3]*max(0., .82*(lx*nx+ly*ny+lz*nz)/math.sqrt(s2)+.18)/s2
                m0, m1, m2 = p*L*(1-.5*tint), p*L*(1-.2*tint), p*L*(1+.6*tint); kc = keep*(.66+.45*min(L-own, .9)); m0 = m0*(1-keep)+r0*kc; m1 = m1*(1-keep)+r1*kc; m2 = m2*(1-keep)+r2*kc; r0 += (m0-r0)*done; r1 += (m1-r1)*done; r2 += (m2-r2)*done; gb = min(gb, 2.5)*(.05+p)*done; r0 += gb*blue[0]; r1 += gb*blue[1]; r2 += gb*blue[2]
            F[y, x, 0] += (r0+g*blue[0]-F[y, x, 0])*al; F[y, x, 1] += (r1+g*blue[1]-F[y, x, 1])*al; F[y, x, 2] += (r2+g*blue[2]-F[y, x, 2])*al
@njit(fastmath=True, cache=True)
def place(B, P, R, o, fx, cx, cy):
    """Where in the room every drawn point of B is (into B 3..5)."""
    H, W = B.shape[:2]
    for y in range(H):
        for x in range(W):
            w = B[y, x, 0]
            if w > 0: z = 1./w; a, b = (x-cx)/fx*z, -(y-cy)/fx*z; B[y, x, 3] = o[0]+R[0, 0]*a+R[0, 1]*b-R[0, 2]*z; B[y, x, 4] = o[1]+R[1, 0]*a+R[1, 1]*b-R[1, 2]*z; B[y, x, 5] = o[2]+R[2, 0]*a+R[2, 1]*b-R[2, 2]*z
@njit(fastmath=True, cache=True)
def letters(B, F, o, base, glow, side, lamps, sheen, fade):
    """A letter of light: its face shines in one colour, its cut sides are dark and catch the lamps. B: normal 3, place in the word 3."""
    H, W = F.shape[:2]
    for y in range(H):
        for x in range(W):
            w = B[y, x, 0]
            if w <= 0.: continue
            z = 1./w; nx, ny, nz, px, py, pz = B[y, x, 1]*z, B[y, x, 2]*z, B[y, x, 3]*z, B[y, x, 4]*z, B[y, x, 5]*z, B[y, x, 6]*z; n = 1./max(1e-6, math.sqrt(nx*nx+ny*ny+nz*nz)); nx *= n; ny *= n; nz *= n; vx, vy, vz = o[0]-px, o[1]-py, o[2]-pz; n = 1./max(1e-6, math.sqrt(vx*vx+vy*vy+vz*vz)); vx *= n; vy *= n; vz *= n
            face = max(0., -ny); face = min(1., max(0., (face-.80)/.17)); k = side+(glow-side)*face; s = 0.; c = nx*vx+ny*vy+nz*vz; rx, ry, rz = 2*c*nx-vx, 2*c*ny-vy, 2*c*nz-vz
            for j in range(lamps.shape[0]): lx, ly, lz = lamps[j, 0]-px, lamps[j, 1]-py, lamps[j, 2]-pz; n = 1./math.sqrt(lx*lx+ly*ly+lz*lz); lx *= n; ly *= n; lz *= n; k += .55*(1-face)*max(0., nx*lx+ny*ly+nz*lz); s += max(0., rx*lx+ry*ly+rz*lz)**22
            s = sheen*(((1-min(1., abs(c)))**5)*(.35+.65*max(0., rz))*.8+.55*s*(1-.85*face)); F[y, x, 0] += (base[0]*k+s*.62-F[y, x, 0])*fade; F[y, x, 1] += (base[1]*k+s*.76-F[y, x, 1])*fade; F[y, x, 2] += (base[2]*k+s-F[y, x, 2])*fade
@njit(fastmath=True, cache=True)
def quad(Q, F, I, k, fade, soft):
    """A flat picture I (linear) on four corners (top left, top right, bottom right, bottom left)."""
    H, W = F.shape[:2]; th, tw = I.shape[:2]
    for h in range(2):
        a, b, c = (0, 1, 2) if h == 0 else (0, 2, 3); ua, va, ub, vb, uc, vc = (0., 0., 1., 0., 1., 1.) if h == 0 else (0., 0., 1., 1., 0., 1.); wa, wb, wc = Q[a, 2], Q[b, 2], Q[c, 2]
        if wa <= 0 or wb <= 0 or wc <= 0: continue
        xa, ya, xb, yb, xc, yc = Q[a, 0], Q[a, 1], Q[b, 0], Q[b, 1], Q[c, 0], Q[c, 1]; D = (xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
        if abs(D) < 1e-9: continue
        i = 1./D; X0, X1, Y0, Y1 = max(0, int(math.ceil(min(xa, xb, xc)))), min(W-1, int(max(xa, xb, xc))), max(0, int(math.ceil(min(ya, yb, yc)))), min(H-1, int(max(ya, yb, yc)))
        for y in range(Y0, Y1+1):
            for x in range(X0, X1+1):
                s = ((x-xa)*(yc-ya)-(xc-xa)*(y-ya))*i; t = ((xb-xa)*(y-ya)-(x-xa)*(yb-ya))*i; r = 1.-s-t
                if (s >= 0. and t >= 0. and r > 0.) if h == 0 else (s > 0. and t >= 0. and r >= 0.):
                    w = r*wa+s*wb+t*wc; u = (r*wa*ua+s*wb*ub+t*wc*uc)/w*tw-.5; v = (r*wa*va+s*wb*vb+t*wc*vc)/w*th-.5; u = min(max(u, 0.), tw-1.001); v = min(max(v, 0.), th-1.001); iu, iv = int(u), int(v); p, q = u-iu, v-iv; k0, k1, k2, k3 = (1-p)*(1-q), p*(1-q), (1-p)*q, p*q
                    for j in range(3): F[y, x, j] += ((I[iv, iu, j]*k0+I[iv, iu+1, j]*k1+I[iv+1, iu, j]*k2+I[iv+1, iu+1, j]*k3)*k-F[y, x, j])*fade
@njit(fastmath=True, cache=True)
def specks(P, C, far, R, o, fx, R2, o2, fx2, cx, cy, wave, F, lo, hi):
    """Points that hang in the air between lo and hi metres; each is a small soft disc, and a thin line while the lens is fast. C: colour 3, radius."""
    H, W = F.shape[:2]
    for i in range(P.shape[0]):
        if far[i] < lo or far[i] >= hi or wave < far[i]: continue
        x, y, z = P[i, 0]-o[0], P[i, 1]-o[1], P[i, 2]-o[2]; d = -(R[0, 2]*x+R[1, 2]*y+R[2, 2]*z); X = cx+fx*(R[0, 0]*x+R[1, 0]*y+R[2, 0]*z)/max(d, .01); Y = cy-fx*(R[0, 1]*x+R[1, 1]*y+R[2, 1]*z)/max(d, .01)
        x, y, z = P[i, 0]-o2[0], P[i, 1]-o2[1], P[i, 2]-o2[2]; d2 = -(R2[0, 2]*x+R2[1, 2]*y+R2[2, 2]*z); X2 = cx+fx2*(R2[0, 0]*x+R2[1, 0]*y+R2[2, 0]*z)/max(d2, .01); Y2 = cy-fx2*(R2[0, 1]*x+R2[1, 1]*y+R2[2, 1]*z)/max(d2, .01)
        if d < .12 or d2 < .12 or X < -20 or Y < -20 or X > W+20 or Y > H+20: continue
        r = C[i, 3]*fx/d; a = min(1., r*r/.8); r = max(r, .9)+.35; n = min(40, 1+int(math.sqrt((X2-X)**2+(Y2-Y)**2)/1.4)); a /= n
        for k in range(n):
            t = k/n; Xk, Yk = X+(X2-X)*t, Y+(Y2-Y)*t
            for yy in range(max(0, int(Yk-r)), min(H, int(Yk+r)+2)):
                for xx in range(max(0, int(Xk-r)), min(W, int(Xk+r)+2)):
                    q = 1.-((xx-Xk)**2+(yy-Yk)**2)/(r*r)
                    if q > 0: q = min(1., q*1.6)*a; F[yy, xx, 0] += (C[i, 0]-F[yy, xx, 0])*q; F[yy, xx, 1] += (C[i, 1]-F[yy, xx, 1])*q; F[yy, xx, 2] += (C[i, 2]-F[yy, xx, 2])*q
@njit(fastmath=True, cache=True)
def tiles(C, X, Y, pic, k, col, order, R, o, fx, cx, cy, F, A0, A1, A2, dim):
    """Small upright pictures in the air, far to near. C: middle, X, Y: half its width and height as arrows, pic: number of the picture, k: how much it has turned into its colour col. A0..A2: the pictures in three sizes."""
    H, W = F.shape[:2]; Q = np.zeros((4, 3), np.float32); sx = (-1., 1., 1., -1.); sy = (1., 1., -1., -1.)
    for i in order:
        ok = True; dist = 0.
        for j in range(4):
            x, y, z = C[i, 0]+sx[j]*X[i, 0]+sy[j]*Y[i, 0]-o[0], C[i, 1]+sx[j]*X[i, 1]+sy[j]*Y[i, 1]-o[1], C[i, 2]+sx[j]*X[i, 2]+sy[j]*Y[i, 2]-o[2]; d = -(R[0, 2]*x+R[1, 2]*y+R[2, 2]*z)
            if d < .10: ok = False; break
            Q[j, 2] = 1./d; Q[j, 0] = cx+fx*(R[0, 0]*x+R[1, 0]*y+R[2, 0]*z)/d; Q[j, 1] = cy-fx*(R[0, 1]*x+R[1, 1]*y+R[2, 1]*z)/d; dist += d*.25
        if not ok: continue
        x0, x1, y0, y1 = min(Q[0, 0], Q[1, 0], Q[2, 0], Q[3, 0]), max(Q[0, 0], Q[1, 0], Q[2, 0], Q[3, 0]), min(Q[0, 1], Q[1, 1], Q[2, 1], Q[3, 1]), max(Q[0, 1], Q[1, 1], Q[2, 1], Q[3, 1])
        if x1 < 0 or y1 < 0 or x0 > W-1 or y0 > H-1: continue
        w_ = math.sqrt((Q[1, 0]-Q[0, 0])**2+(Q[1, 1]-Q[0, 1])**2); I = A0[pic[i]] if w_ > A0.shape[2]*.45 else (A1[pic[i]] if w_ > A1.shape[2]*.45 else A2[pic[i]]); th, tw = I.shape[:2]; m = k[i]; g = math.exp(-dist/dim)
        for h in range(2):
            a, b, c = (0, 1, 2) if h == 0 else (0, 2, 3); ua, va, ub, vb, uc, vc = (0., 0., 1., 0., 1., 1.) if h == 0 else (0., 0., 1., 1., 0., 1.); xa, ya, xb, yb, xc, yc = Q[a, 0], Q[a, 1], Q[b, 0], Q[b, 1], Q[c, 0], Q[c, 1]; wa, wb, wc = Q[a, 2], Q[b, 2], Q[c, 2]; D = (xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
            if abs(D) < 1e-6: continue
            q = 1./D
            for y in range(max(0, int(math.ceil(min(ya, yb, yc)))), min(H-1, int(max(ya, yb, yc)))+1):
                for x in range(max(0, int(math.ceil(min(xa, xb, xc)))), min(W-1, int(max(xa, xb, xc)))+1):
                    s = ((x-xa)*(yc-ya)-(xc-xa)*(y-ya))*q; t = ((xb-xa)*(y-ya)-(x-xa)*(yb-ya))*q; r = 1.-s-t
                    if s >= 0. and t >= 0. and r >= 0.:
                        w = r*wa+s*wb+t*wc; u = (r*wa*ua+s*wb*ub+t*wc*uc)/w*tw; v = (r*wa*va+s*wb*vb+t*wc*vc)/w*th; iu, iv = min(tw-1, max(0, int(u))), min(th-1, max(0, int(v)))
                        for j in range(3): F[y, x, j] = (I[iv, iu, j]*(1-m))*g+col[i, j]*m
