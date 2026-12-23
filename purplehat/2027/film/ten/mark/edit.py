"""The film "Make your mark." for branding and design. Every shot makes one mark with one tool in one material. What nobody knows until the end: each is a part of the same logo.
ink = P and its dot, graphite = upright of the h, silk = bar of the E, struck brass = arch of the h and its dot, watermark = bowl of the E, roof ball = dot of the E. The word that stays: mark.
24 fps, 90 beats a minute: a beat is 16 frames, a bar is 64. 704 frames = 29.3 s = 11 bars. The last frame is the first one."""
BEAT, BAR, END = 16, 64, 704
CUTS = (('m01_make', 0, 80), ('m02_question', 80, 144), ('m03_pencil', 144, 224), ('m04_book', 224, 288), ('m05_hall', 288, 352), ('m06_water', 352, 432), ('m07_land', 432, 512), ('m08_trade', 512, 576), ('m09_mark', 576, 704))
SET = dict(m08_trade='m01_make', m09_mark='m01_make')
WORD = dict(m02_question='question', m03_pencil='pencil', m04_book='book', m05_hall='hall', m06_water='water', m07_land='land', m08_trade='trade')
NAME = dict(m02_question='Strategy', m03_pencil='Logo design', m04_book='Brand books & print', m05_hall='Awards & signage', m06_water='Stationery', m07_land='Signage & sets', m08_trade='Branding & design')
STILL = ((0, 18), (122, 141), (190, 214), (262, 280), (326, 350), (400, 428), (486, 504), (556, 574), (600, 640), (692, 703))
HITS = ((32, .35), (320, 1.3), (480, 1.1), (520, .25), (536, .5), (544, .3), (560, .6)); CALM = ((0, 18), (596, 640), (688, 704))
INK = dict(m02_question=1, m03_pencil=1, m04_book=lambda t: float(1-min(1, max(0, (t-22)/6))), m05_hall=lambda t: float(min(1, max(0, (t-39)/3))), m06_water=0, m07_land=lambda t: float(min(1, max(0, (t-22)/6))), m08_trade=1, m09_mark=0)
