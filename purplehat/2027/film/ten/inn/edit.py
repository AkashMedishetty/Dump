"""The film "You're in." for on-site registration. One card: an invitation. It is signed, scanned, printed, clipped on, held against a gate, and at last it lies in its place among all the others. The word that stays: in.
24 fps, 120 beats a minute: a beat is 12 frames, a bar is 48. 720 frames = 30 s = 15 bars. The last frame is the first one."""
BEAT, BAR, END = 12, 48, 720
CUTS = (('i01_invited', 0, 72), ('i02_sign', 72, 120), ('i03_scan', 120, 192), ('i04_check', 192, 240), ('i05_drop', 240, 288), ('i06_clip', 288, 336), ('i07_tap', 336, 384), ('i08_walk', 384, 468), ('i09_all', 468, 540), ('i10_in', 540, 720))
SET = dict(i04_check='i03_scan', i08_walk='i07_tap', i10_in='i01_invited')          # these go on in the set before (or come back to it)
WORD = dict(i02_sign='sign', i03_scan='scan', i04_check='check', i05_drop='drop', i06_clip='clip', i07_tap='tap', i08_walk='walk', i09_all='all')
NAME = dict(i02_sign='Online registration', i03_scan='QR passes', i04_check='Self check-in', i05_drop='Walk-ins', i06_clip='Badges & lanyards', i07_tap='Access control', i08_walk='No queue', i09_all='On-site registration')
STILL = ((0, 20), (96, 119), (170, 191), (220, 239), (270, 287), (318, 335), (366, 383), (520, 539), (580, 600), (640, 719))          # reels/quick.py: here the final may compute more frames
HITS = ((24, .5), (180, .4), (192, .9), (242, .55), (254, .55), (266, .55), (278, .7), (306, .9), (350, .35), (528, 1.0)); CALM = ((0, 18), (700, 720))
INK = dict(i01_invited=1, i02_sign=1, i03_scan='auto', i04_check='auto', i05_drop=0, i06_clip='auto', i07_tap=0, i08_walk=lambda t: float(min(1, max(0, (t-57)/5))), i09_all='auto', i10_in=0)          # ten/caps.py
