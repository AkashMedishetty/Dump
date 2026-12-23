"""The film "In good company." for corporate events. One blue glass, and more and more guests: a table for two that does not end, until three hundred raise the same glass. The word that stays: company.
24 fps, about 111 beats a minute: a beat is 13 frames, a bar is 52. 780 frames = 32.5 s = 15 bars. The last frame is the first one."""
BEAT, BAR, END = 13, 52, 780
CUTS = (('c01_two', 0, 78), ('c02_two', 78, 150), ('c03_secret', 150, 234), ('c04_lunch', 234, 312), ('c05_out', 312, 390), ('c06_gold', 390, 468), ('c07_good', 468, 580), ('c08_mark', 580, 756), ('c09_again', 756, 780))
SET = dict(c02_two='c02_clink', c08_mark='c07_good', c09_again='c01_two')
WORD = dict(c02_two='two\u2019s', c03_secret='secret', c04_lunch='lunch', c05_out='retreat', c06_gold='gold', c07_good='good')
NAME = dict(c02_two='Board dinners', c03_secret='Product launches', c04_lunch='Annual days & dinners', c05_out='Offsites', c06_gold='Awards nights', c07_good='Corporate events')
STILL = ((0, 30), (52, 66), (120, 146), (170, 186), (630, 714), (774, 779))
HITS = ((39, .25), (91, .7), (190, .5), (247, .35), (260, .35), (273, .35), (286, .4), (442, .5), (533, .5)); CALM = ((0, 20), (764, 780))
INK = dict(c01_two=1, c02_two=0, c03_secret=lambda t: float(t >= 34), c04_lunch=1, c05_out=0, c06_gold=1, c07_good=lambda t: float(t < 50), c08_mark=0, c09_again=1)
