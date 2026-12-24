"""The film "Hello, wall.": an installation study. Six thousand discs, white on one side and electric blue on the other, see you and wave back, a beat late.
24 fps, 120 beats a minute: a beat is 12 frames, a bar is 48. 504 frames = 21 s. The last frame is the first one."""
BEAT, BAR, END = 12, 48, 504
CUTS = (('w01_disc', 0, 60), ('w02_wave', 60, 168), ('w03_own', 168, 264), ('w04_five', 264, 336), ('w05_mark', 336, 504))
SET = dict(w01_disc='wall', w02_wave='wall', w03_own='wall', w04_five='wall', w05_mark='wall')
NAME = {}
STILL = ((380, 462),)
HITS = ((12, .35), (24, .3), (300, .9), (342, .3)); CALM = ((0, 9), (494, 504))
SOFT = ((284, 328, .55),)          # the high five: the light of large areas is evened out a little, below three flashes a second
INK = {s: 1 for s in ('w01_disc', 'w02_wave', 'w03_own', 'w04_five', 'w05_mark')}
