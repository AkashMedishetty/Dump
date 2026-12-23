"""The film "Everyone looks up." for Sankranti, the kite festival in January. One breathless ride along a kite string: from a spool on a parapet in Hyderabad up into a sky full of kites, a cut, a fall, and up again. The word that stays: up.
24 fps, 144 beats a minute: a beat is 10 frames, a bar is 40. 480 frames = 20 s = 12 bars. The last frame is the first one."""
BEAT, BAR, END = 10, 40, 480
CUTS = (('u1_wind', 0, 50), ('u2_straight', 50, 130), ('u3_caught', 130, 172), ('u4_saw', 172, 210), ('u5_snap', 210, 240), ('u6_down', 240, 350), ('u7_all', 350, 462), ('u8_spool', 462, 480))
SET = dict(u5_snap='u4_saw', u8_spool='u1_wind')
WORD = {}; NAME = {}
STILL = ((390, 445),)
HITS = ((210, 1.1), (352, .5)); CALM = ((0, 8), (384, 450), (472, 480))
INK = dict(u1_wind=lambda t: float(min(1, max(0, (36-t)/6))), u2_straight=0, u3_caught='auto', u4_saw=0, u5_snap=0, u6_down=0, u7_all=0, u8_spool=lambda t: float(min(1, max(0, (t-6)/4))))
FLOOR = dict(u6_down=(1120, 1500, .20), u2_straight=(1180, 1420, .16))          # ten/caps.py: below the words the picture steps back
