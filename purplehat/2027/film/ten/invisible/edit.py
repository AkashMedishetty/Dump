"""The film "Invisible.": a perfect gala, shown twice. First what the guests saw. Then the same pictures again, and the lens goes on to the other side: tape, a cable tie, a book, a folding chair. It holds, and nobody ever knew.
24 fps, 160 beats a minute: a beat is 9 frames, a bar of the waltz 27. 792 frames = 33 s. No people. The last frame leads into the first one."""
BEAT, BAR, END = 9, 27, 792
CUTS = (('p1', 0, 54), ('p2', 54, 108), ('p3', 108, 162), ('p4', 162, 216), ('p5', 216, 288), ('r5', 288, 294), ('r4', 294, 299), ('r3', 299, 304), ('r2', 304, 309), ('r1', 309, 315),
        ('b1', 315, 360), ('b2', 360, 414), ('b3', 414, 450), ('b4', 450, 504), ('b5', 504, 549), ('b6', 549, 585), ('q5', 585, 621), ('heart', 621, 684), ('mark', 684, 783), ('p0', 783, 792))
_S = dict(zip('123456', ('g1_carpet', 'g2_glasses', 'g3_light', 'g4_stage', 'g5_door', 'g6_lectern')))
SET = {c[0]: _S[c[0][1]] for c in CUTS if c[0][0] in 'prbq' and c[0] != 'p0'}; SET.update(p0='g1_carpet', heart='g7_heart', mark='g8_mark')
FREEZE = 257                                                                                # the perfect evening stands still
NAME = {}; WORD = {}; STILL = ((258, 287), (630, 680), (720, 780)); LOOK = dict(clean=.6); RAW = ()
HITS = ((258, .3), (315, .5), (450, .35), (504, .3)); CALM = ((256, 288), (612, 792))
INK = dict(mark=1)
