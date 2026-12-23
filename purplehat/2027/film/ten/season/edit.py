"""The film "Lanyards on holiday.": season's greetings for 24 December 2027. A box of lanyards has its last day of work: they pour out, run over the floor like water and climb into a tree of three metres; a blue dot sits down on its tip.
24 fps, a beat is 13 frames (110.8 to the minute), a bar 52. 520 frames = 21.7 s. The last frame flows into the first."""
BEAT, BAR, END = 13, 52, 520
CUTS = (('s01_box', 0, 52), ('s02_climb', 52, 182), ('s03_tree', 182, 286), ('s04_top', 286, 364), ('s05_mark', 364, 494), ('s06_inside', 494, 520))
SET = dict(s03_tree='s02_climb', s04_top='s02_climb', s05_mark='s02_climb', s06_inside='s01_box')
import os
YEAR = int(os.environ.get('YEAR', '2027'))                                                 # YEAR=2026: the version for 24 December 2026
NAME = dict(year=str(YEAR), next=str(YEAR+1))                                                  # no scenes: words.js reads the two years here
STILL = ((380, 478),)
HITS = ((58, .7), (66, .4), (351, .35)); CALM = ((0, 1), (519, 520))
SOFT = ((46, 100, .75), (474, 519, .75))                                                       # evened out: the rush and the way into the box would flash more than three times a second
INK = {k: 0 for k, _, _ in CUTS}
TIP, ON, GO, HOPS = 58, 250, 325, 6                                                           # the box lies down; the bulbs light up from here; the dot jumps; in so many hops, a third of a beat each
