"""The film "On a break.": 11:15, the hall is empty, 300 delegates are gone. An investigation among tea cups. Everybody was where the best session of the day is, and at 11:30 all 300 are back.
24 fps, 120 beats a minute: a beat is 12 frames, a bar is 48. 576 frames = 24 s. No people, no known faces, no known music: only chairs, cups, an urn and a bell."""
BEAT, BAR, END = 12, 48, 576
CUTS = (('b01_gone', 0, 72), ('b02_clue', 72, 120), ('b03_lineup', 120, 192), ('b04_lamp', 192, 264), ('b05_urn', 264, 324), ('b06_foyer', 324, 396), ('b07_bell', 396, 420), ('b08_full', 420, 480), ('b09_mark', 480, 576))
SET = {}; NAME = {}; WORD = {}; HITS = ((404, .8), (482, .5)); CALM = ((480, 576),); STILL = ((505, 565),); LOOK = dict(clean=1.)
INK = dict(b01_gone=0, b02_clue=0, b03_lineup=1, b04_lamp=0, b05_urn=1, b06_foyer=0, b07_bell=0, b08_full=0, b09_mark=0)
RING = 404                                  # the bell
