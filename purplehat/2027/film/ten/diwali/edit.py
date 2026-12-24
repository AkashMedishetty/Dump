"""The film "It starts with one." for Diwali: one unbroken wave of light, from one clay lamp over a floor and a hall to a city, whose lights are the mark; then all of it sinks back into the one flame.
24 fps, 96 beats a minute: a beat is 15 frames, a bar is 60. 540 frames = 22.5 s = 9 bars; the last frame is the first one."""
BEAT, BAR, END = 15, 60, 540
CUTS = (('d01_one', 0, 60), ('d02_next', 60, 150), ('d03_hall', 150, 270), ('d04_city', 270, 360), ('d05_mark', 360, 520), ('d06_again', 520, 540))
SET = dict(d02_next='d01_one', d06_again='d01_one')
WORD, NAME = {}, {}
STILL = ()                                                                            # fire is never guessed from its neighbours
HITS = ((72, .15), (150, .3), (195, .25), (240, .35), (270, .3), (390, .35)); CALM = ((0, 50), (528, 540))
INK = {s: 0 for s, a, b in CUTS}
LOOK = dict(clean=1., desat=.05)
