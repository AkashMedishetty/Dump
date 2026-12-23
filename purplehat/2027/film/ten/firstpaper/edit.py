"""The film "First paper.": told through hands, things and light. A young doctor gives her first talk, her mother knows every word of it, and the crew saves three things that neither of them sees.
24 fps, 90 beats a minute: a beat is 16 frames, a bar is 64. 1088 frames = 45.3 s = 17 bars. The last frame is the first one."""
BEAT, BAR, END = 16, 64, 1088
CUTS = (('p01_drive', 0, 96), ('p02_row', 96, 192), ('p03_wall', 192, 240), ('p04_desk', 240, 272), ('p05_snap', 272, 304), ('p06_mic', 304, 400), ('p07_thumb', 400, 512), ('p08_flight', 512, 604), ('p09_lap', 604, 704), ('p10_thanks', 704, 728), ('p11_seat', 728, 768), ('p12_wave', 768, 800), ('p13_drawer', 800, 896), ('p14_mark', 896, 1072), ('p15_again', 1072, 1088))
SET = dict(p05_snap='p03_wall', p10_thanks='p08_flight', p12_wave='p14_mark', p15_again='p01_drive')          # these go on in the set before (or come back to it)
WORD, NAME = {}, {}
STILL = ((636, 700), (1004, 1056))          # reels/quick.py: here the final may compute more frames
HITS = ((272, .35), (736, .25), (768, .35)); CALM = ((0, 6), (1000, 1052), (1076, 1088))
INK = dict(p01_drive=0)          # ten/caps.py: white words everywhere
LOOK = dict(clean=.85)          # skin keeps its red
