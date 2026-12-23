"""The film "There's an app in applause." for websites and apps. One glass tile with "app" in it: it is slid, shoved, stood up, bitten, bent, and in the end it claps. The word that stays, at the left: app.
24 fps, 160 beats a minute: a beat is 9 frames, a bar is 36. 720 frames = 30 s = 20 bars. The last frame is the first one."""
BEAT, BAR, END = 9, 36, 720
CUTS = (('p01_clap', 0, 72), ('p02_apply', 72, 144), ('p03_approve', 144, 198), ('p04_appear', 198, 270), ('p05_appetite', 270, 342), ('p06_approach', 342, 414), ('p07_happy', 414, 486), ('p08_applause', 486, 594), ('p09_mark', 594, 690), ('p10_again', 690, 720))
SET = dict(p10_again='p01_clap')
WORD = dict(p02_apply='apply', p03_approve='approve', p04_appear='appear', p05_appetite='appetite', p06_approach='approach', p07_happy='happy', p08_applause='applause')
NAME = dict(p02_apply='Registration sites', p03_approve='Abstract portals', p04_appear='Event websites', p05_appetite='Meals & preferences', p06_approach='Wayfinding', p07_happy='Live polls & feedback', p08_applause='Websites & apps')
STILL = ((0, 16), (108, 134), (176, 194), (244, 262), (304, 336), (462, 482), (640, 682), (712, 719))
HITS = ((18, .9), (76, .8), (162, .7), (234, .35), (297, .9), (306, .7), (477, .4), (504, .8), (513, .6), (594, .6), (684, .9)); CALM = ((0, 14), (640, 680), (708, 720))
_down = lambda a, b: (lambda t: float(1-min(1, max(0, (t-a)/(b-a)))))
INK = dict(p02_apply=0, p03_approve=0, p04_appear='auto', p05_appetite=_down(33, 37), p06_approach=1, p07_happy=1, p08_applause=_down(24, 29), p09_mark=0)
NAMES = dict(p05_appetite=_down(26, 30))
FLOOR = dict(p07_happy=(1170, 1290, .66), p06_approach=(1200, 1320, .30))
