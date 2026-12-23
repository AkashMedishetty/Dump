"""What the frame does: hot air above a flame bends the picture; the bars of a wide film close in for the slow part, and open when the bouquet comes."""
from ten.fx import *
def hot(A, x, y, w, h, t, amp):
    """Heat over a flame at x, y (pixels of 1080 x 1920): the picture behind it swims, w wide, h high above that point."""
    H, W = A.shape[:2]; q = W/1080; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); u, v = (X/q-x)/w, (y-Y/q)/h; m = np.exp(-u*u*1.5)*np.clip(v*4, 0, 1)*np.clip(1-v, 0, 1); dx = amp*q*m*(np.sin(v*17-t*1.1+u*3)+.6*np.sin(v*31-t*1.9)); dy = amp*q*.6*m*np.sin(v*23-t*1.4+u*5); return np.clip(cv2.remap(A.astype(np.float32), X+dx.astype(np.float32), Y+dy.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), 0, 255)
def picture(A, s, t, P=None):
    f = dict(a_match=0, b_candle=84, c_field=154, d_bow=294, e_click=364).get(s, 9999)+t
    if s == 'a_match' and 14 <= t <= 50: A = hot(A, 540, 640, 150, 520, t, 5*ramp(t, 14, 20)*(1-ramp(t, 44, 50)))
    if s == 'e_click' and t > 8: A = hot(A, 530, 620, 150, 480, t, 5*ramp(t, 8, 12))
    if 154 <= f < 304:                                                                       # the tragedy gets the format of a great film
        k = out3(ramp(f, 154, 170))*(1-out3(ramp(f, 292, 302)))
        if k > .002: hh = 960-215*k; A = bars(A, lambda q_: (960, 960-215*(out3(ramp(f+q_-t, 154, 170))*(1-out3(ramp(f+q_-t, 292, 302)))), 0.), t, NIGHT*.35)
    if s == 'f_list':                                                                        # the list goes down into the half-dark, and the words stand there
        h = A.shape[0]; y = (np.arange(h, dtype=np.float32)+.5)/h*1920; k = np.clip((y-900)/460, 0, 1); k = (k*k*(3-2*k)*.90)[:, None, None]; A = A.astype(np.float32); A = A*(1-k)+(A*np.float32([.10, .14, .34])+np.float32([5, 13, 52]))*k
    return A
