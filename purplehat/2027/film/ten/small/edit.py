"""The film "It starts small.": a butterfly flaps once, and a whole year falls out of it, with every genre a year has. 24 fps, 120 beats a minute (a beat is 12 frames)."""
BEAT, BAR, END = 12, 48, 1128
CUTS = (('s01_wing', 0, 120), ('s02_storm', 120, 180), ('s03_duck', 180, 300), ('s04_fall', 300, 360), ('s05_ride', 360, 374), ('s05_work', 374, 492), ('s06_ball', 492, 528), ('s06_caps', 528, 564), ('s06_moon', 564, 600), ('s07_love', 600, 660), ('s08_loss', 660, 708), ('s09_panic', 708, 768), ('s10_snap', 768, 828), ('s11_hole', 828, 912), ('s12_black', 912, 972), ('s13_bang', 972, 1032), ('s14_end', 1032, 1128))
NAME = {}; SET = {}; HITS = ((110, .3), (122, 1.2), (150, .8), (170, .6), (210, 1.3), (301, .8), (360, .5), (492, .6), (661, .2), (741, .9), (769, .6), (972, 1.5)); CALM = ((0, 106), (182, 206), (232, 296), (600, 738), (912, 971), (992, 1128)); STILL = (); LOOK = dict(clean=0.); INK = {}
FLAP, POP, FREEZE, BANG = 108, 208, 228, 972
SAY = ((14, 104, 'This is how 2026 ends.'), (132, 178, 'You fought.'), (182, 206, 'You went under.'), (222, 290, 'And came back up.'), (312, 358, 'It got weird.'), (372, 484, 'You showed up anyway.'), (498, 596, 'You won some.'), (608, 658, 'You loved someone.'), (668, 706, 'You lost someone.'), (718, 764, 'You panicked.'), (774, 826, 'And you made it through all of it.'), (924, 968, 'Not alone.'), (1036, 1070, 'Get together.'), (1076, 1128, 'We compose experiences.'))
def _guests():
    """The helper on the computer with the graphics card (farm.py) asks for the cuts with python -c. If guests.json is there, e.g. ["try"] or ["shots", "film"], the shots of the other film ride along (guest.py)."""
    import os, sys, json; g = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guests.json')
    if sys.argv[0] == '-c' and os.environ.get('THREADS') and os.path.exists(g): from ten.small.guest import cuts; return cuts(json.load(open(g)))
    return ()
CUTS = CUTS+_guests()
