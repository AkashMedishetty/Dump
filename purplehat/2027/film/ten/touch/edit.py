"""The film "Please touch." for experiential tech. A museum label loses two words, and from then on everything answers when it is touched. The word that stays: touch.
24 fps, a beat is 14 frames (102.9 a minute), a bar is 56. 728 frames = 30.3 s = 13 bars. The last frame is the first one."""
BEAT, BAR, END = 14, 56, 728
CUTS = (('t01_sign', 0, 84), ('t02_soft', 84, 168), ('t03_human', 168, 252), ('t04_magic', 252, 336), ('t05_down', 336, 392), ('t06_finish', 392, 504), ('t07_keep', 504, 728))
SET = dict(t07_keep='t06_finish')
WORD = dict(t02_soft='soft', t03_human='human', t04_magic='magic', t05_down='down', t06_finish='finishing')
NAME = dict(t02_soft='Interactive walls', t03_human='Kinetic displays', t04_magic='Gesture control', t05_down='Launch moments', t06_finish='Experiential tech')
STILL = ((0, 20), (44, 57), (222, 236), (530, 596), (622, 670), (718, 727))          # reels/quick.py: here the final may compute more frames
HITS = ((28, .3), (42, .4), (87, .3), (196, .5), (308, .35), (350, 1.3), (434, .45), (686, .35), (712, .25)); CALM = ((0, 18), (708, 728))
INK = dict(t01_sign=1, t02_soft='auto', t03_human='auto', t04_magic=0, t05_down='auto', t06_finish=0, t07_keep=0)          # ten/caps.py
