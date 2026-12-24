"""Quiet blue: a curtain that breathes a little, and one shaft of light."""
from ten.invisible.things import *
BOUNCES = (3, 1)
def build(F):
    FR = list(F); sd, T = times(FR); cam = begin(50); world('#1E55FF', '#0C2FA8', .30); drape(900, 900, 0, folds=22, amp=15, seed=4, move=lambda f: T[f]*.05, FR=FR); a = area('key', (-330, -260, 760), (40, 0, 330), 120, 5.0e6, '#CFE0FF'); area('warm', (380, -200, 120), (120, 0, 260), 90, 7e5, '#FFC98A')
    Cam(cam, lambda f: dict(loc=(6-.2*T[f], -900+1.1*T[f], 430), at=(0, 0, 430), lens=50., fstop=8.), FR); return None, lambda f: dict(bloom=.06, vig=.22, contrast=1.08, sat=1.02, clean=.6)
