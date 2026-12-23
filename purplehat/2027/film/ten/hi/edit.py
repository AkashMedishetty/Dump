"""The story film "Hi.": registration over WhatsApp. A grandmother types two letters, and out of the phone comes paper: badge, seat, way, certificate. One sunny table.
24 fps, a beat is 13 frames, a bar 52. 676 frames = 28.2 s = 13 bars. The last frame is the first one."""
BEAT, BAR, END = 13, 52, 676
CUTS = (('h01_hi', 0, 78), ('h02_badge', 78, 156), ('h03_seat', 156, 260), ('h04_way', 260, 364), ('h05_cert', 364, 442), ('h06_calm', 442, 520), ('h07_mark', 520, 676))
NAME = {}
H, I, SEND = 13, 26, 52                                                                      # the three keys
PULLS = (78, 91, 104)                                                                        # the badge comes in three pulls
HITS = ((H, .6), (I, .6), (SEND, .95), (81, .35), (94, .35), (107, .5), (182, .5), (351, .3), (427, .4), (506, .35), (533, 1.1)); CALM = ((0, 11), (452, 500), (560, 676))
STILL = ((28, 50), (120, 134), (230, 243), (442, 460), (508, 520), (560, 645))
INK = dict(h01_hi='auto', h02_badge='auto', h03_seat='auto', h04_way='auto', h05_cert='auto', h06_calm=0, h07_mark=0)
