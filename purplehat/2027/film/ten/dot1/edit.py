"""Dot study 1, "Staircase.": an endless loop. Three balls, the dots of the mark, run down a white stair, a step a beat, every contact a note. When the lens comes into line with the sun,
the broken shadows on the steps turn out to be the mark, and the balls land as its dots. Then the step throws them on. 24 fps, 120 beats a minute, 288 frames = 12 s = 24 beats = 19 steps.
Frame 288 is frame 0, 19 steps further down: stair, wall, rail and shadows repeat after 19 steps, so nobody finds the join."""
BEAT, BAR, END = 12, 48, 288
CUTS = (('d01_stair', 0, 288),)
WORD, NAME = {}, {}
STILL = ()                                          # the leaves sway: every frame is rendered
HITS = (); CALM = ((-60, 360),)                     # no hand on the camera: it would not loop
INK = dict(d01_stair=1)
LOOK = dict(clean=1.)
# ---- the balls: contact number k of ball i is at frame T[i][k], on step k. They hit one after another, a third of a beat apart, and together on step 16
STEPS, LAND, JUMP = 19, 192, 244                    # steps a loop, the moment the mark is complete, the moment they are thrown on
T = [[12*k-o for k in range(16)]+[LAND]+[JUMP+12+4*j+12*n for n in range(3)] for j, o in enumerate((8, 4, 0))]
