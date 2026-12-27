"""The film "The next room.": at midnight a "Happy new year, Ma" flies once around the world, only to arrive in the next room. 24 fps, 120 beats a minute: a beat is 12 frames. Everything about it: TREATMENT.md."""
BEAT, BAR, END = 12, 48, 912
CUTS = (('n01_send', 0, 54), ('n02_pixels', 54, 84), ('n03_line', 84, 168), ('n04_midnights', 168, 228), ('n05_deep', 228, 276), ('n06_burst', 276, 372), ('n07_around', 372, 456), ('n08_roti', 456, 528), ('n09_ping', 528, 576), ('n10_reply', 576, 648), ('n11_rise', 648, 708), ('n12_walk', 708, 768), ('n13_door', 768, 816), ('n14_two', 816, 912))
SET = {}; NAME = {}; WORD = {}; HITS = (); CALM = ((0, 912),); STILL = (); LOOK = dict(clean=1.)
INK = {}
MIDNIGHT, SEND, SWALLOW, BURST, FLAME = 24, 30, 33, 290, 474            # frames of the film
START_, START_W = 528, 708                                       # where the lens's way over Ma's telephone begins, and the walk to the door
