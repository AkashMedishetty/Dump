"""The film "Lanyards on holiday.": season's greetings for 24 December 2027. A box of lanyards has its last day of work: they pour out, run over the floor like water and climb into a tree of three metres; a blue dot sits down on its tip.
24 fps, a beat is 13 frames (110.8 to the minute), a bar 52. 468 frames = 19.5 s. The last frame flows into the first."""
BEAT, BAR, END = 13, 52, 468
CUTS = (('s01_box', 0, 52), ('s02_climb', 52, 182), ('s03_tree', 182, 286), ('s04_top', 286, 364), ('s05_mark', 364, 442), ('s06_inside', 442, 468))
SET = dict(s03_tree='s02_climb', s04_top='s02_climb', s05_mark='s02_climb', s06_inside='s01_box')
NAME = {}
STILL = ((384, 424),)
HITS = ((58, .7), (66, .4), (351, .35)); CALM = ((0, 1), (467, 468))
INK = {k: 0 for k, _, _ in CUTS}
TIP, ON, GO, HOPS = 58, 250, 325, 6                                                           # the box lies down; the bulbs light up from here; the dot jumps; in so many hops, a third of a beat each
