"""The film "Plan B is a plan.": a company dinner in a garden, a cloud, and furniture that has rehearsed. One drop, one look, and everything walks into the glasshouse; one chair forgot the time.
24 fps, a beat is 14 frames (102.9 to the minute). From 140 on it is a slow waltz: a bar is 42 frames. 728 frames = 30.3 s. The last frame is the first one."""
BEAT, BAR, END = 14, 42, 728
CUTS = (('p01_drop', 0, 56), ('p02_look', 56, 140), ('p03_ready', 140, 182), ('p03_march', 182, 245), ('p03_ride', 245, 287), ('p03_steps', 287, 350), ('p04_door', 350, 434), ('p05_one', 434, 518), ('p05_mat', 518, 560), ('p06_mark', 560, 704), ('p07_again', 704, 728))
SET = dict(p07_again='p01_drop')
NAME = {}
STILL = ((16, 24), (612, 692))
HITS = ((14, .10), (392, .55)); CALM = ((0, 12), (434, 470), (580, 728))
INK = {**{s: 0 for s, a, b in CUTS}, 'p01_drop': 1}
LOOK = dict(clean=1.)
