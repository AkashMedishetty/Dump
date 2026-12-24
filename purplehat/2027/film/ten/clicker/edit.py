"""The film "The clicker.": somebody put the clicker in jelly, two minutes before the start. Everybody in the hall is interviewed. Nobody saw anything, and the show starts on time.
24 fps, 120 beats a minute: a beat is 12 frames, a bar is 48. 672 frames = 28 s. No people, no known faces: only things, a hand-held lens and dry captions."""
BEAT, BAR, END = 12, 48, 672
CUTS = (('k01_jelly', 0, 72), ('k02_chair', 72, 156), ('k03_mic', 156, 240), ('k04_printer', 240, 312), ('k05_fine', 312, 396), ('k06_spare', 396, 432), ('k07_third', 432, 492), ('k08_camera2', 492, 534), ('k09_again', 534, 576), ('k10_mark', 576, 672))
SET = {}; NAME = {}; WORD = {}; HITS = (); CALM = ((576, 672),)
STILL = ((600, 660),); LOOK = dict(clean=1.); RAW = ('k10_mark',)          # RAW: scenes whose indigo stays indigo (ten/caps.py)
INK = dict(k01_jelly=1, k02_chair=1, k03_mic=1, k04_printer=1, k05_fine=1, k06_spare=1, k07_third=1, k08_camera2=0, k09_again=1, k10_mark=1)          # ten/caps.py: 1 = indigo words, 0 = white
KNOCK = 6                       # the table is bumped: the jelly wobbles in the very first pictures
FOLD, SHUT = 124, 552           # the chair folds in a hurry; and later very slowly
PRESS = 470                     # the third clicker is pressed: next slide
