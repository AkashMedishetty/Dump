"""The film "Pivot.": the sofa for the stage is stuck on the stairs. Three times somebody says the word, and nothing helps. Then the keynote cancels, and the word means something else: not the sofa turns, the building does.
24 fps, 120 beats a minute: a beat is 12 frames, a bar is 48. 480 frames = 20 s. No people, no known faces, no known music: only a sofa, a staircase and one word."""
BEAT, BAR, END = 12, 48, 480
CUTS = (('s01_below', 0, 60), ('s02_corner', 60, 96), ('s03_above', 96, 144), ('s04_phone', 144, 204), ('s05_turn', 204, 324), ('s06_again', 324, 372), ('s07_mark', 372, 480))
SET = dict(s02_corner='s01_below', s03_above='s01_below'); NAME = {}; WORD = {}
TILT, YAW = 34., 10.5                       # how the sofa hangs between the walls, and how far it can turn
# thud: (frame, towards which wall, how hard)
THUDS = ((4, -1, .5), (20, 1, 1.), (40, -1, .7), (74, 1, 1.), (88, -1, .8), (106, 1, 1.), (116, -1, 1.), (124, 1, 1.2))
HITS = tuple((f, .55*k) for f, s, k in THUDS)+((256, .7), (342, .6)); CALM = ((372, 480),)
TURN = (218, 254)                           # the building goes round the sofa
STILL = ((400, 470),); LOOK = dict(clean=1.); INK = dict(s01_below=1, s02_corner=1, s03_above=1, s04_phone=1, s05_turn=lambda t: float(t < 26), s06_again=1, s07_mark=0)
