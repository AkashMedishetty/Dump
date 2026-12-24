"""The film "First paper.": told through hands, things and light. A young doctor gives her first talk, her mother knows every word of it, and the crew saves three things that neither of them sees.
24 fps, 90 beats a minute: a beat is 16 frames, a bar is 64. 1152 frames = 48 s = 18 bars. The last frame is the first one."""
BEAT, BAR, END = 16, 64, 1152
CUTS = (('p01_drive', 0, 96), ('p02_row', 96, 192), ('p03_wall', 192, 240), ('p04_desk', 240, 272), ('p05_snap', 272, 304), ('p06_mic', 304, 400), ('p07_thumb', 400, 512), ('p08_flight', 512, 604), ('p09_lap', 604, 704), ('p10_thanks', 704, 728), ('p11_seat', 728, 768), ('p12_wave', 768, 800), ('p13_drawer', 800, 896), ('p14_mark', 896, 1136), ('p15_again', 1136, 1152))
SET = dict(p05_snap='p03_wall', p10_thanks='p08_flight', p12_wave='p14_mark', p15_again='p01_drive')          # these go on in the set before (or come back to it)
WORD, NAME = {}, {}
STILL = ((636, 700), (986, 1120))          # reels/quick.py: here the final may compute more frames
HITS = ((272, .35), (736, .25), (768, .35)); CALM = ((0, 6), (984, 1120), (1140, 1152))
INK = dict(p01_drive=0)          # ten/caps.py: white words everywhere
LOOK = dict(clean=.85)          # skin keeps its red
TURN = 16          # the finished film begins at this frame (the hand is already on its way) and the frames before it follow at its end; picture and sound, after ten/caps.py
