"""The film "Drop us a line.": one blue line falls out of a phone message and becomes everything PurpleHat does.
24 fps, 144 beats a minute: a beat is 10 frames, a bar is 40. 760 frames = 31.7 s = 19 bars. Every cut falls on a beat."""
BEAT, BAR = 10, 40
CUTS = (('l01_drop', 0, 60), ('l02_out', 60, 100), ('l03_head', 100, 140), ('l04_on', 140, 190), ('l05_air', 190, 230), ('l06_power', 230, 270), ('l07_sky', 270, 310), ('l08_bass', 310, 350), ('l09_life', 350, 400), ('l10_up', 400, 440), ('l11_dead', 440, 520), ('l12_finish', 520, 620), ('l13_drop', 620, 760))
END = 760; START = {s: a for s, a, b in CUTS}
# what is typed in front of "line" (or behind it), the service, and how long there is to go
WORD = dict(l02_out='out', l03_head='head', l04_on='on', l05_air='air', l06_power='power ', l07_sky='sky', l08_bass='bass', l09_life='life', l10_up='-up', l11_dead='dead', l12_finish='finish ')
NAME = dict(l02_out='Event design', l03_head='Branding', l04_on='Websites & apps', l05_air='MICE', l06_power='Stage & production', l07_sky='Light & LED', l08_bass='Sound', l09_life='Experiential installations', l10_up='Conferences & PCO', l11_dead='Event management', l12_finish='Corporate events')
