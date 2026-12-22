"""Shot 1, 0 to 84. Out of the blue cap; the last chair snaps open; 'Nobody remembers the chair.'; it shuts, and two hundred and thirty-nine others after it."""
from the_chair.world import *
X0, Y0 = DOT['P']; OPEN, SHUT = 4, 48                                                      # the clack of the hero is on 10 (OPEN+6), its fold starts on the beat
HERO = 0                                                                                    # first column, front row
def wave(l, k):
    """Frame on which the chair at arc length l, row k, starts to shut: slow start, then it runs."""
    return SHUT+3+27*(l/98)**.62+k*.9
def act(i, c, k, l, f):
    if i == HERO: return open_pose(f-OPEN) if f < SHUT-4 else fold_pose(f-SHUT)
    return fold_pose(f-wave(l, k)-.8*hash1(i))
def view(f):
    loc = spline(f, [(0, (X0+.6, Y0-1.2, 7.5)), (4, (X0+1.2, Y0-3.6, 8.6)), (12, (X0+6.6, Y0-15.5, 13.5)), (22, (X0+9.6, Y0-19.5, 19.0)), (50, (X0+9.9, Y0-17.4, 20.6)), (62, (X0+16, Y0-2, 21)), (74, (X0+33, Y0+18, 19)), (84, (X0+54, Y0+27, 15))])
    at_ = spline(f, [(0, (X0+.2, Y0+.4, 1.5)), (4, (X0+.4, Y0+2.0, 1.2)), (12, (X0+3.2, Y0+9.0, .8)), (22, (X0+6.2, Y0+12.6, .5)), (50, (X0+6.6, Y0+13.4, .5)), (62, (X0+8, Y0+27, .4)), (74, (X0+31, Y0+35, .3)), (84, (X0+55, Y0+36, .3))])
    roll = float(spline(f, [(0, 0), (12, -4), (22, -8), (50, -6), (66, 10), (84, 4)])); foc = spline(f, [(0, (X0, Y0, 2.1)), (5, (X0, Y0+3, 1)), (11, (X0+2, Y0+11, 1)), (50, (X0+5, Y0+12.4, .3)), (64, (X0+8, Y0+30, .5)), (84, (X0+55, Y0+37, .3))])
    return dict(loc=(loc[0]+drift(f, 1, .10), loc[1]+drift(f, 2, .08), loc[2]+drift(f, 3, .10)), at=at_, roll=roll+drift(f, 4, .25), lens=float(spline(f, [(0, 60), (22, 66), (50, 68), (66, 46), (84, 46)])), fstop=.075, focus=foc)
def build(frames):
    w = World(); w.day(el=25, at_=(X0, Y0+20, 0)); w.chairs(act, frames); switch(w.M, loc=(X0, Y0, 0)); badges(w.M); cable(w.M); w.words(['Nobody', 'remembers', 'the chair'], X0+5.3, Y0+16.2, 1.72); w.camera(view, frames); w.sun.data.energy = 9.0
    return None, lambda f: dict(bloom=.06, thr=1.3, halo=.02, grain_amt=.012, vig=.24, ca=.5)
