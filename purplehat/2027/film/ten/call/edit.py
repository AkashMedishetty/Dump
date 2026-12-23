"""The film "Give us a call." for conferences and PCO work. One electric-blue desk telephone and its cord. The word that stays: call.
24 fps, 13 frames to a beat (110.8 a minute), 52 to a bar, 14 bars = 728 frames = 30.3 s. The last frame is the first one."""
BEAT, BAR, END = 13, 52, 728
CUTS = (('g01_ring', 0, 78), ('g02_papers', 78, 156), ('g03_roll', 156, 234), ('g04_wake', 234, 312), ('g05_conf', 312, 416), ('g06_close', 416, 520), ('g07_good', 520, 728))
SET = dict(g07_good='g01_ring')
NAME = dict(g02_papers='Abstracts', g03_roll='Registration', g04_wake='Delegate communications', g05_conf='Programmes', g06_close='Operations', g07_good='Conferences & PCO')
HITS = ((26, .5), (130, .9), (143, .5), (260, .9), (351, .5), (468, .9), (546, 1.)); CALM = ((0, 20), (708, 728))
INK = dict(g01_ring=1, g02_papers=0, g03_roll=0, g04_wake=0, g05_conf=0, g06_close=lambda t: 1. if t < 21 else 0. if t < 54.5 else 1., g07_good=1)
LOOK = dict(clean=1.)
STILL = ((692, 728),)
SOFT = ((74, 110, .5),)                          # the papers at the lens: tools/film.sh finish and tools/master.py even out their light
