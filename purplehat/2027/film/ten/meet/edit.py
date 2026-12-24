"""The film "Who should you meet?": installation study 2. Two name badges hang side by side and do not know each other. A thread of light looks for a match all over the house, and it was the one next door.
24 fps, a beat is 13 frames (110.8 to the minute), a bar 52. 520 frames = 21.7 s. The last frame flows into the first."""
BEAT, BAR, END = 13, 52, 520
CUTS = (('m01_two', 0, 52), ('m02_say', 52, 91), ('m02_look', 91, 182), ('m03_match', 182, 273), ('m04_clink', 273, 364), ('m05_mark', 364, 520))
SET = dict(m01_two='pair', m02_say='pair', m02_look='forest', m03_match='forest', m04_clink='pair', m05_mark='pair')
NAME = {}
STILL = ((398, 486),)
HITS = ((13, .25), (195, .35), (338, .5)); CALM = ((0, 8), (276, 330), (380, 490), (512, 520))
INK = {s: 0 for s, a, b in CUTS}
