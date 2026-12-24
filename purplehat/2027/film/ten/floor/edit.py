"""The film "The floor that answers.": a floor explained by shoes that walk by themselves. Every pair has its own instrument, and the glass answers each step with light.
24 fps, 120 beats a minute: a beat is 12 frames, a bar is 48. 528 frames = 22 s = 11 bars. The last lit plate is the first frame."""
BEAT, BAR, END = 12, 48, 528
CUTS = (('f01_step', 0, 60), ('f02_run', 60, 96), ('f02_edge', 96, 132), ('f02_stroll', 132, 150), ('f02_jump', 150, 192), ('f03_dance', 192, 240), ('f03_close', 240, 264), ('f03_slide', 264, 300), ('f04_meet', 300, 352), ('f05_mark', 352, 528))
SET = dict(f02_edge='f02_play', f02_run='f02_play', f02_stroll='f02_play', f02_jump='f02_play', f03_close='f03_dance', f03_slide='f03_dance', f05_mark='f04_meet')
WORD, NAME = {}, {}
STILL = ((404, 484),)
SOFT = ((60, 86, .5), (162, 188, .5), (240, 268, .5))          # shoes and light pass each other here: evened out a little (tools/film.sh)
HITS = ((12, .22), (30, .15), (54, .2), (120, .4), (168, .9), (284, .35)); CALM = ((400, 486), (516, 540))
INK = {s: 0 for s, a, b in CUTS}
LOOK = dict(clean=1.)
