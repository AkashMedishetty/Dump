"""The film "2 June." for Telangana Formation Day. The Deccan's own monuments, granite boulders; standing stones; and the sun, which writes the date with their shadows.
24 fps, 90 beats a minute: a beat is 16 frames, a bar 64. 512 frames = 21.3 s = 8 bars. The last frame is the first one."""
BEAT, BAR, END = 16, 64, 512
CUTS = (('f01_rock', 0, 96), ('f02_shadow', 96, 192), ('f03_date', 192, 288), ('f04_mark', 288, 512))
SET = dict(f03_date='f02_shadow')          # the same stones, seen from above
WORD, NAME = {}, {}
STILL = ((216, 262), (380, 486))
HITS = ((208, .5),); CALM = ((0, 10), (190, 290), (330, 512))
INK = dict(f01_rock=0, f02_shadow=0, f03_date=0, f04_mark=0)
