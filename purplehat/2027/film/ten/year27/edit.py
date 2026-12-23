"""The film "Which week is yours?": the whole of 2027 in half a minute, for New Year's Day. Twelve months, two seconds each; in every month the number 2027 is built at real size from what that month brings.
24 fps, 120 beats a minute: a beat is 12 frames, a bar is 48. 744 frames = 31 s. The digits stand at the same place in every picture (things.py), the lens circles round them and never stops, so every cut is a match cut. The last frame flows into the first."""
BEAT, BAR, END = 12, 48, 744
CUTS = (('y00_enamel', 0, 60), ('y01_kites', 60, 108), ('y02_badges', 108, 156), ('y03_powder', 156, 204), ('y04_mango', 204, 252), ('y05_tent', 252, 300), ('y06_rain', 300, 348), ('y07_chairs', 348, 396), ('y08_silk', 396, 444), ('y09_flowers', 444, 492), ('y10_lamps', 492, 540), ('y11_mics', 540, 588), ('y12_gala', 588, 636), ('y13_planner', 636, 732), ('y14_again', 732, 744))
SET = dict(y14_again='y00_enamel')
MONTH = dict(y01_kites='January', y02_badges='February', y03_powder='March', y04_mango='April', y05_tent='May', y06_rain='June', y07_chairs='July', y08_silk='August', y09_flowers='September', y10_lamps='October', y11_mics='November', y12_gala='December')
NAME = dict(y01_kites='Kites up', y02_badges='Conference season', y03_powder='Holi, 22 March', y04_mango='Product launches', y05_tent='Offsites', y06_rain='Rain. Plan B is ready.', y07_chairs='Annual days', y08_silk='Reveals', y09_flowers='Ganesh Chaturthi, 4 September', y10_lamps='Diwali, 29 October', y11_mics='Conferences, again', y12_gala='Gala night')
STILL = ((684, 728),)
HITS = ((24, .35), (36, .8), (156, .5), (360, .5), (662, .45), (732, .7)); CALM = ((0, 1), (743, 744))
INK = {k: 0 for k, _, _ in CUTS}; INK['y03_powder'] = 'auto'; INK['y08_silk'] = 'auto'
