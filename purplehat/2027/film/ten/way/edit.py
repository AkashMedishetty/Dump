"""The film "Right this way." for MICE: meetings, incentives, conferences, exhibitions. One flight forward along one blue path, from an enamel sign over runway, highway, hallway, water and walkway up on to the stage. The word that stays: way.
24 fps, 131 beats a minute: a beat is 11 frames, a bar is 44. 704 frames = 29.3 s = 16 bars. The last frame is the first one."""
BEAT, BAR, END = 11, 44, 704
CUTS = (('w01_sign', 0, 66), ('w02_run', 66, 132), ('w03_high', 132, 198), ('w04_hall', 198, 264), ('w05_water', 264, 330), ('w06_walk', 330, 396), ('w07_half', 396, 440), ('w08_all', 440, 528), ('w09_mark', 528, 650), ('w10_back', 650, 704))
SET = dict(w07_half='w08_all', w10_back='w01_sign')          # these belong to the set after, or come back to the first one
WORD = dict(w02_run='run', w03_high='high', w04_hall='hall', w05_water='water', w06_walk='walk', w07_half='half', w08_all='all the')
NAME = dict(w02_run='Flights', w03_high='Transfers', w04_hall='Stay', w05_water='Incentives', w06_walk='Exhibitions', w08_all='MICE')
STILL = ((0, 20), (590, 632), (694, 703))
HITS = ((22, .5), (33, .8), (154, .25), (165, .25), (176, .3), (253, .5), (325, .5), (396, 1.1), (440, .8), (484, .5), (495, .6), (506, .9)); CALM = ((0, 16), (560, 640), (690, 704))
INK = dict(w01_sign=0, w02_run=lambda t: float(min(1, max(0, (t-57.5)/2.5))), w03_high=lambda t: float(min(1, max(0, (3.5-t)/2))), w04_hall=0, w05_water=lambda t: float(min(1, max(0, (t-50)/4))*(t < 62)), w06_walk=lambda t: float(min(1, max(0, (t-3)/3))), w07_half=0, w08_all=lambda t: float(min(1, max(0, (t-41)/3))), w09_mark=1, w10_back=1)          # ten/caps.py
FLOOR = dict(w06_walk=(1120, 1420, .20))
