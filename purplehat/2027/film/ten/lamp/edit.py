"""The film "The lamp.": at the opening of a conference the brass lamp will not light. Two matches, one candle, an air conditioner; then somebody has a lighter in the ribbon of a bouquet, and nobody sees it.
24 fps, a beat is 14 frames (103 a minute), a bar is 56. 840 frames = 35 s = 15 bars. The scratch of a match at the end is the first frame."""
BEAT, BAR, END = 14, 56, 840
CUTS = (('a_match', 0, 84), ('b_candle', 84, 154), ('c_field', 154, 294), ('d_bow', 294, 364), ('e_click', 364, 382), ('e_wicks', 382, 410), ('e_clap', 410, 434), ('f_list', 434, 518), ('g_mark', 518, 826), ('z_again', 826, 840))
SET = dict(z_again='a_match', e_clap='c_field')
WORD, NAME = {}, {}
STILL = ((24, 46), (300, 330), (470, 516), (640, 755))
HITS = ((4, .25), (8, .5), (62, .3), (136, .25), (217, .35), (350, .25), (371, .35), (393, .3), (412, .4), (462, .25)); CALM = ((640, 760),)
INK = {s: 0 for s, a, b in CUTS}
FLOOR = dict(f_list=(1120, 1330, .80))          # under the words the list goes into the dark
LOOK = dict(clean=1., desat=.05)          # flames keep their gold
