"""The film "Flower by flower." for Bathukamma, the flower festival of Telangana. One brass plate; ring on ring it becomes a tower of flowers, one of many, and then a light on the water.
24 fps, 120 beats a minute: a beat is 12 frames, a sixteenth 3, a bar 48. 480 frames = 20 s = 10 bars. The last frame is the first one."""
BEAT, BAR, END = 12, 48, 480
CUTS = (('b01_plate', 0, 48), ('b02_rings', 48, 192), ('b03_circle', 192, 288), ('b04_water', 288, 384), ('b05_mark', 384, 465), ('b06_open', 465, 480))
SET = dict(b02_rings='b01_plate', b06_open='b01_plate')
NAME = {}
HITS = ((48, .25), (144, .5), (192, .5)); CALM = ((0, 132), (384, 480))
INK = dict(b01_plate=0, b02_rings=0, b03_circle=0, b04_water=0, b05_mark=0, b06_open=0)
STILL = ((402, 450),)
LOOK = dict(clean=1.)
