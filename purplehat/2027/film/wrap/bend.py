"""Transformations of splat clouds, as the lens sees them (X right, Y ahead, Z up). Every one leads from the room (k = 0) to a shape (k = 1) that all rooms have in common, so one room can turn into the next.
1 marble: the room draws itself together into a crystal ball      2 globe: the picture becomes a sheet, curls up and is a planet that turns      3 roll: it rolls up like a carpet
4 tube: it closes round the lens, which flies through      5 galaxy: a disc of stars that turns      6 warp: every point flies past the lens      7 burst: everything flies apart, slowly      8 letters or any other set of places
Called for a splat's middle and for both its edges, so that the splats follow the bending."""
import math, numpy as np
from numba import njit
HW, HH = .36, .64
@njit(inline='always')
def ha(i, n): x = math.sin(i*12.9898+n*78.233)*43758.5453; return x-math.floor(x)
@njit(inline='always')
def q5(x): x = min(1., max(0., x)); return x*x*x*(x*(6*x-15)+10)
@njit(inline='always')
def st(x): x = min(1., max(0., x)); return x*x*(3-2*x)
@njit(inline='always')
def own(kind, a, b, i, k, A):
    """How far this splat is. In the scattered shapes the rim goes first and the middle last (burst: from the point that was hit)."""
    ro = math.sqrt((a/HW)**2+(b/HH)**2)/1.414
    if kind == 1: return q5(k*1.45-.45*(.75*(1-min(1., ro))+.25*ha(i, 1)))
    if kind == 4: return q5(k*1.25-.25*min(1., ro))
    if kind == 5: return q5(k*1.95-.95*(.78*(1-min(1., ro))+.22*ha(i, 1)))
    if kind == 6: return q5(k*1.6-.6*(.5*(1-min(1., ro))+.5*ha(i, 1)))
    if kind == 7: d = min(1., math.sqrt((a-A[6])**2+(b-A[7])**2)/.75); return q5(k*1.9-.9*(.80*d+.20*ha(i, 1)))
    if kind == 8: return q5(k*1.9-.9*(.72*(1-min(1., ro))+.28*ha(i, 1)))
    return q5(k)
@njit(fastmath=True, cache=True)
def when(kind, P, idx, k, A, out):
    for j in range(P.shape[0]): Y = max(.03, float(P[j, 1])); out[j] = own(kind, P[j, 0]/Y, P[j, 2]/Y, idx[j], k, A)
@njit(fastmath=True, cache=True)
def loose(E, P, U, W, r, g0, s1, k1):
    """Splats that have left the surface: larger at first (g0), then small round points (s1: size per metre of distance)."""
    for j in range(E.shape[0]):
        e = float(E[j]); d = math.sqrt(P[j, 0]**2+P[j, 1]**2+P[j, 2]**2); q = st((e-.02)/.30); g = g0*(1-q); s = s1*d*((1-.45*e)+1.1*e*r[j]**5)*q*k1
        for c in range(3): U[j, c] *= g; W[j, c] *= g
        U[j, 0] += s; W[j, 2] += s
@njit(fastmath=True, cache=True)
def bend(kind, P, idx, k, A, T, out):
    """P: places, idx: numbers of the splats (their chance numbers), k: how far, A: up to eight numbers of the shape, T: places for kind 8."""
    for j in range(P.shape[0]):
        i = idx[j]; X, Y, Z = float(P[j, 0]), max(.03, float(P[j, 1])), float(P[j, 2]); a, b = X/Y, Z/Y; ro = math.sqrt((a/HW)**2+(b/HH)**2)/1.414
        if kind == 1:                                                                  # A: distance, radius, turn
            e = own(1, a, b, i, k, A); cy, R = A[0], A[1]; u, v = a/HW, b/HH; m = max(abs(u), abs(v), 1.); u /= m; v /= m; x1 = u*math.sqrt(1-v*v/2); z1 = v*math.sqrt(1-u*u/2); l = math.sqrt(x1*x1+z1*z1)+1e-6; t = min(2.95, l*m*1.5708); rr = R*(1+.09*max(-1., min(1.2, math.log(cy/Y)))); st_ = math.sin(t)*rr
            x, y, z = st_*x1/l, -math.cos(t)*rr, st_*z1/l; w = A[2]*e; c, s = math.cos(w), math.sin(w); x, y = x*c-y*s, x*s+y*c; w = (1-e)*math.exp(-3.2*e); X, Y, Z = x*(1-w)+X*w, (cy+y)*(1-w)+Y*w, z*(1-w)+Z*w
        elif kind == 2:                                                                # A: radius, turn, distance of the front at the end, lean
            R = A[0]; D = .96*math.pi*R/HW; e1 = q5(k/.45); e2 = q5((k-.12)/.88); y = math.exp((1-e1)*math.log(Y)+e1*math.log(D)); x, z = a*y, b*y; h = max(-1.2, min(1.4, math.log(D/Y)))*.13*R*e2
            if e2 > 1e-4: r = R/e2; lon = x/r+A[1]*e2; lat = z*(1-.715*e2)/r; q = r+h; f = D*(1-e2)+A[2]*e2; cl = math.cos(lat); x = q*math.sin(lon)*cl; yy = f+r-q*math.cos(lon)*cl; z = q*math.sin(lat); w = A[3]*e2; c, s = math.cos(w), math.sin(w); x, z = x*c-z*s, x*s+z*c; y = yy if e1 >= 1 else y*(1-e2)+yy*e2 if e2 < 1 else yy
            X, Y, Z = x, y, z
        elif kind == 3:                                                                # A: distance of the sheet, radius, front (-1..1), side (0: is rolled up, 1: is under it), level (0: upwards, 1: to the right)
            D, r0 = A[0], A[1]; e = q5(k/.30) if A[3] < .5 else 1.; y = math.exp((1-e)*math.log(Y)+e*math.log(D*(1-.05*max(-1., min(1.5, math.log(D/Y)))))); x, z = a*y, b*y; p, lim = (z, HH*D) if A[4] < .5 else (x, HW*D); t = A[2]*lim*1.12
            if A[3] < .5 and p < t: s = t-p; r = r0*(1+.02*s/r0); w = s/r; p = t-r*math.sin(w); y = y-r*(1-math.cos(w))
            if A[4] < .5: z = p
            else: x = p
            X, Y, Z = x, y, z
        elif kind == 4:                                                                # A: radius of the tube, travelled, turn, length
            e = own(4, a, b, i, k, A); r = math.sqrt(X*X+Z*Z)+1e-6; w = math.atan2(Z, X); wt = -a/HW*math.pi*.985-math.pi/2; rt = A[0]*(1-.10*max(-1., min(1.5, math.log(3./Y)))); yt = .8+(b/HH*.5+.5)*A[3]; d = wt-w; d -= 2*math.pi*math.floor((d+math.pi)/(2*math.pi)); w += d*e+A[2]*e; r = r*(1-e)+rt*e; y = Y*(1-e)+yt*e-A[1]; X, Y, Z = r*math.cos(w), y, r*math.sin(w)
        elif kind == 5:                                                                # A: distance, radius, turn, lean
            e = own(5, a, b, i, k, A); r = math.sqrt(X*X+Z*Z)+1e-6; w = math.atan2(Z, X); h1, h2, h3 = ha(i, 2), ha(i, 3), ha(i, 4); rt = A[1]*(.06+.94*h1**.62); arm = math.floor(h2*3)*2.0944; wt = arm+2.1*math.log(rt+.05)+(h3-.5)*1.5*(.35+rt/A[1]*.5); d = wt-w; d -= 2*math.pi*math.floor((d+math.pi)/(2*math.pi)); w = w+d*e+A[2]*e*(1.25-.45*rt/A[1]); r = r*(1-e)+rt*e; hz = (ha(i, 5)-.5)*.16*math.exp(-rt/A[1]*2.2)*A[1]*2
            tx, tz = r*math.cos(w), r*math.sin(w); c, s = math.cos(A[3]), math.sin(A[3]); gx, gy, gz = tx, A[0]+tz*s+hz*c, tz*c-hz*s; X = tx; Y = Y*(1-e)+gy*e; Z = tz*(1-e)+gz*e
        elif kind == 6:                                                                # A: spread, travelled, side (0: leaves, 1: arrives)
            e = own(6, a, b, i, k, A); s = math.exp(e*(A[0]*ha(i, 2)-.35)); X, Y, Z = X*s, Y*s, Z*s; Y = Y-A[1]*(.55+.9*ha(i, 3)) *(1 if e > 0 else 0) if A[2] < .5 else Y+A[1]*(.55+.9*ha(i, 3))
        elif kind == 7:                                                                # A: centre x, y, z, strength, fall, time
            e = own(7, a, b, i, k, A); x, y, z = X-A[0], Y-A[1], Z-A[2]; r = math.sqrt(x*x+y*y+z*z)+.15; g = A[3]*(.35+1.3*ha(i, 2)**2)*e; n1 = math.sin(1.7*Z+2.3*Y+A[5])+.5*math.sin(4.1*Z-3.1*X); n2 = math.sin(1.9*X+2.1*Z+1.3+A[5])+.5*math.sin(3.7*X+2.9*Y); n3 = math.sin(1.6*Y-2.2*X+2.6+A[5])+.5*math.sin(4.4*Y+2.3*Z)
            X = X+(x/r+.55*n1+.5*(ha(i, 3)-.5))*g; Y = Y+(y/r*.8-.25+.55*n2+.5*(ha(i, 4)-.5))*g; Z = Z+(z/r+.55*n3+.5*(ha(i, 5)-.5))*g-A[4]*e*e
        else:                                                                          # A: swing
            e = own(8, a, b, i, k, A); s = math.sin(math.pi*e)*A[0]; X = X*(1-e)+T[j, 0]*e+s*(ha(i, 2)-.5)*1.6; Y = Y*(1-e)+T[j, 1]*e-s*(.25+.9*ha(i, 3)); Z = Z*(1-e)+T[j, 2]*e+s*(ha(i, 4)-.5)*1.6
        out[j, 0] = X; out[j, 1] = Y; out[j, 2] = Z
@njit(fastmath=True, cache=True)
def place(P, U, V, L, u, v, F0, F1, k, S0, S1, f, M, o, sel, out, Uo, Vo, edges):
    """The chosen splats where they were at a moment between two pictures of the clip, as the lens (M: right, ahead, up as columns; o: place) sees them. F0, F1: tracks of the nearest layer on a grid of a quarter of the size, S0, S1: even motion of all that stands still."""
    h, w = F0.shape[:2]; j = 1-k
    for q in range(sel.shape[0]):
        i = sel[q]; x, y = u[i], v[i]; Z = P[i, 1]
        if L[i] < 2:
            a = min(max(x*.25, 0.), w-1.001); b = min(max(y*.25, 0.), h-1.001); iu, iv = int(a), int(b); a -= iu; b -= iv; q0, q1, q2, q3 = (1-a)*(1-b), a*(1-b), (1-a)*b, a*b
            mx = (F0[iv, iu, 0]*q0+F0[iv, iu+1, 0]*q1+F0[iv+1, iu, 0]*q2+F0[iv+1, iu+1, 0]*q3)*j+(F1[iv, iu, 0]*q0+F1[iv, iu+1, 0]*q1+F1[iv+1, iu, 0]*q2+F1[iv+1, iu+1, 0]*q3)*k; my = (F0[iv, iu, 1]*q0+F0[iv, iu+1, 1]*q1+F0[iv+1, iu, 1]*q2+F0[iv+1, iu+1, 1]*q3)*j+(F1[iv, iu, 1]*q0+F1[iv, iu+1, 1]*q1+F1[iv+1, iu, 1]*q2+F1[iv+1, iu+1, 1]*q3)*k
        else: mx = (x*S0[0, 0]+y*S0[1, 0]+S0[2, 0])*j+(x*S1[0, 0]+y*S1[1, 0]+S1[2, 0])*k; my = (x*S0[0, 1]+y*S0[1, 1]+S0[2, 1])*j+(x*S1[0, 1]+y*S1[1, 1]+S1[2, 1])*k
        X, Y, W = P[i, 0]+mx/f*Z-o[0], Z-o[1], P[i, 2]-my/f*Z-o[2]
        for c in range(3): out[q, c] = X*M[0, c]+Y*M[1, c]+W*M[2, c]
        if edges:
            for c in range(3): Uo[q, c] = U[i, 0]*M[0, c]+U[i, 1]*M[1, c]+U[i, 2]*M[2, c]; Vo[q, c] = V[i, 0]*M[0, c]+V[i, 1]*M[1, c]+V[i, 2]*M[2, c]
@njit(fastmath=True, cache=True)
def tint(C, L, W, sel, still, dark, own, out):
    """Light of the chosen splats. still: how far time stands still (0..1): what lies behind the people becomes darker (dark) and loses its colours; own: light on the people."""
    for q in range(sel.shape[0]):
        i = sel[q]; r, g, b = C[i, 0], C[i, 1], C[i, 2]
        if L[i] >= 2: y = .2627*r+.6780*g+.0593*b; k = still*.72; m = 1-still*(1-dark); r = (r*(1-k)+y*.80*k)*m; g = (g*(1-k)+y*.92*k)*m; b = (b*(1-k)+y*1.38*k)*m
        else: m = 1+(own-1)*still; r *= m; g *= m; b *= m
        out[q, 0] = r; out[q, 1] = g; out[q, 2] = b
@njit(fastmath=True, cache=True)
def window(C, W, u, v, sel, box, T, k, out):
    """Inside the people another picture T (light): k how much. box: left, top, right, bottom of the people in the picture."""
    h, w = T.shape[:2]; bw, bh = max(1., box[2]-box[0]), max(1., box[3]-box[1]); s = max(bw/w, bh/h)*1.45; cx, cy = (box[0]+box[2])/2, (box[1]+box[3])/2
    for q in range(sel.shape[0]):
        i = sel[q]
        if W[i] < 8: continue
        m = k*min(1., W[i]/200.); a = min(max((u[i]-cx)/s+w/2, 0.), w-1.001); b = min(max((v[i]-cy)/s+h*.55, 0.), h-1.001); iu, iv = int(a), int(b); a -= iu; b -= iv
        for c in range(3): t = (T[iv, iu, c]*(1-a)+T[iv, iu+1, c]*a)*(1-b)+(T[iv+1, iu, c]*(1-a)+T[iv+1, iu+1, c]*a)*b; out[q, c] = out[q, c]*(1-m)+t*m
