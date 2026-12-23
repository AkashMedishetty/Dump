"""The film "Handled." for event management. Something goes wrong. A handle. Handled. A real handle lies at the same place of the picture in every shot; at each cut the world behind it changes. The word that stays: handled.
24 fps, 144 beats a minute: a beat is 10 frames, a bar is 40. 720 frames = 30 s = 18 bars. The last frame is the first one."""
BEAT, BAR, END = 10, 40, 720
CUTS = (('h01_door', 0, 60), ('h02_rain', 60, 130), ('h03_lunch', 130, 200), ('h04_glass', 200, 270), ('h05_sound', 270, 340), ('h06_time', 340, 420), ('h07_crowd', 420, 500), ('h08_all', 500, 580), ('h09_mark', 580, 720))
SET = dict(h09_mark='h01_door')
DONE = dict(h02_rain=20, h03_lunch=40, h04_glass=30, h05_sound=40, h06_time=40, h07_crowd=50, h08_all=30)          # from the start of the scene: the handle is used, the picture stands still for two frames, the word is stamped
WORD = dict(h02_rain='rain', h03_lunch='lunch', h04_glass='glass', h05_sound='sound', h06_time='time', h07_crowd='crowd', h08_all='all')
NAME = dict(h02_rain='Plan B', h03_lunch='Catering', h04_glass='Logistics', h05_sound='Stage & AV', h06_time='Programme', h07_crowd='Registration & crew', h08_all='Event management')
STILL = ((0, 28), (108, 122), (182, 194), (250, 262), (322, 334), (398, 412), (474, 488), (554, 570), (610, 678), (694, 719))
HITS = ((30, .35), (601, .9)); CALM = ((0, 26), (56, 64), (126, 134), (196, 204), (266, 274), (336, 344), (416, 424), (496, 504), (576, 584), (690, 720))
INK = dict(h01_door=0, h02_rain=0, h03_lunch=0, h04_glass=0, h05_sound=0, h06_time=0, h07_crowd=0, h08_all=0, h09_mark=0)
