"""The frame feels the drum: a ring runs out from the skin through the whole picture."""
from ten.fx import *
def ring(A, x, y, d, k=1.): return wave(A, x, y, 60+135*d, 100+6*d, 32*k*np.exp(-d/6.), .20*k*np.exp(-d/5.))
def behind(A, k):
    """A soft deep blue shade on the confetti, only where the words stand."""
    h, w = A.shape[:2]; q = w/1080; X, Y = np.meshgrid(np.arange(w, dtype=np.float32)/q, np.arange(h, dtype=np.float32)/q); m = np.clip(1.25-np.hypot(np.maximum(np.abs(X-250)-150, 0)/330, (Y-1362)/190), 0, 1); m = (m*m*(3-2*m)*k*.74)[..., None]; return A*(1-m)+np.float32([6, 62, 176])*m
def picture(A, s, t, P=None):
    if s in ('m03_two', 'm04_dhol'): n = 34 if s == 'm03_two' else 27; k = min(ramp(t, -1, 2), 1-ramp(t, n-4, n)); A = behind(A, k) if k > 0 else A
    if s == 'm04_dhol':
        for h, k in ((20, 1.), (40, .7)):
            if h <= t < h+12: A = ring(A, 330, 720, t-h, k)
    if s == 'm10_through' and 9 < t < 22:                                                    # the golden hall goes by in half a second: its gold a little deeper, the blue in it lighter, so that nothing flashes
        g, b = np.clip((A[..., :1]-A[..., 2:]-15)/60, 0, 1), np.clip((A[..., 2:]-A[..., :1]-20)/70, 0, 1); A = A*(1-np.float32([.09, .26, .62])*g); A = A*(1-.5*b)+BLUE*.5*b
    if s == 'm09_other' and 10 <= t < 22: A = ring(A, 130, 400, t-10, 1.)
    if s == 'm02_one' and 30 <= t < 40: A = ring(A, 640, 1150, t-30, .8)
    return A
