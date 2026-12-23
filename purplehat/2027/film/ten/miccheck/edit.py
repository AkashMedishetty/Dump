"""The film "Mic check." One microphone that never moves. Every word of the test sets off a bigger piece of show. Then it is the wrong hall, and the other one is just as ready.
24 fps, 144 beats a minute: a beat is 10 frames, a bar is 40. 760 frames = 31.7 s = 19 bars. The last frame leads into the first one."""
BEAT, BAR, END = 10, 40, 760
CUTS = (('m01_tap', 0, 60), ('m02_one', 60, 120), ('m03_two', 120, 180), ('m04_dhol', 180, 240), ('m05_haze', 240, 270), ('m05b_garland', 270, 300),
        ('m06a_bubbles', 300, 320), ('m06b_curtain', 320, 340), ('m06c_ball', 340, 360), ('m06d_chairs', 360, 380), ('m06e_carpet', 380, 400), ('m06f_sparks', 400, 420), ('m06g_banner', 420, 440),
        ('m07_hush', 440, 500), ('m08_turn', 500, 560), ('m09_other', 560, 600), ('m10_through', 600, 744), ('m11_loop', 744, 760))
SET = dict(m05b_garland='m05_haze', m06a_bubbles='m06_more', m06b_curtain='m06_more', m06c_ball='m06_more', m06d_chairs='m06_more', m06e_carpet='m06_more', m06f_sparks='m06_more', m06g_banner='m06_more', m08_turn='m07_hush', m09_other='m07_hush', m11_loop='m01_tap')
WORD, NAME = {}, {}
STILL = ((104, 118), (512, 540), (666, 726))                                               # here the final may compute more frames
HITS = ((40, .5), (90, 1.3), (140, .5), (200, 1.1), (220, .8), (278, .5), (380, .3), (398, .8), (440, .0), (570, 1.2)); CALM = ((0, 8), (440, 560), (664, 726), (750, 760))
INK = dict(m01_tap=lambda t: 1. if t >= 39.5 else 0.)
FLOOR = dict(m03_two=(1060, 1300, .46), m04_dhol=(1060, 1300, .46))
