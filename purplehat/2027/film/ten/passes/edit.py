"""A row of blank conference passes on their lanyards: the way from one to the next. The lens comes out of the window of one pass, travels along the row, the next one swings in, stands still long enough to be read, and the lens goes in through its window.
Four variations of 48 frames. What is printed on the passes and what is seen through the windows is laid in later (track.py writes where every corner is, eight times a frame).
24 fps, 120 beats a minute: 48 frames are four beats."""
BEAT, BAR, STEP, N = 12, 48, 48, 4; END = STEP*N
CUTS = tuple(('p%d' % (i+1), i*STEP, (i+1)*STEP) for i in range(N)); SET = {'p%d' % (i+1): 'row' for i in range(N)}
NAME = {}; WORD = {}; HITS = (); CALM = ((0, END),); STILL = (); INK = {}; LOOK = dict(clean=1.)
# geometry of a pass in cm: width, height, corner; the printed face; the window (9:16) inside it, measured from the middle of the pass
W, H, R = 9.6, 22.4, .75; WIN = (8.0, 8.0*16/9); WIN_Y = -1.15; TOP = 1.7          # TOP: the strip with the slot stays white
GAP = 14.2                                                                         # from pass to pass
