"""The film "2 a.m.": a client calls at night to change a font. Everything is ready before the phone rings, and the old version is never thrown away.
24 fps, a beat is 11 frames (131 a minute), a bar is 44. 704 frames = 29.3 s = 16 bars. The last frame is the first one."""
BEAT, BAR, END = 11, 44, 704
CUTS = (('n01_night', 0, 176), ('h02_frame', 176, 220), ('p03_fan', 220, 242), ('p04_print', 242, 275), ('p05_roll', 275, 286), ('p06_squeegee', 286, 297), ('p07_punch', 297, 308), ('p08_clock', 308, 319), ('h09_hoist', 319, 330), ('h10_nice', 330, 440), ('h11_old', 440, 484), ('h12_store', 484, 489), ('h13_round', 489, 682), ('n09_moon', 682, 704))
SET = dict(**{k: 'p03_shop' for k in ('p03_fan', 'p04_print', 'p05_roll', 'p06_squeegee', 'p07_punch', 'p08_clock')}, n09_moon='n01_night', h09_hoist='h02_frame', h10_nice='h02_frame', h11_old='h02_frame', h12_store='h02_frame', h13_round='h02_frame')
NAME = {}
STILL = ((204, 218), (560, 652))
HITS = ((55, .8), (66, .15), (143, .5), (198, .9), (231, .4), (275, .4), (302, 1.0), (330, .6), (446, 1.4), (506, .3)); CALM = ((0, 12), (146, 176), (330, 438), (560, 704))
INK = dict(n01_night=lambda t: float(152 <= t < 176), h10_nice=1); FLOOR = dict(n01_night=(1080, 1500, .22), h11_old=(1100, 1500, .30), h12_store=(1100, 1500, .30), h13_round=(1050, 1500, .18))
