"""One film of the series of ten for quick.py (finals): FILM=inn python reels/quick.py half series <draft folder> <out>, then render, join and so on. The film itself is in ../ten/<film>."""
from ten import film
CUTS = [(film.build(s), a, min(b, film.LAST)) for s, a, b in film.CUTS if a < film.LAST]; N = film.LAST
STILL = getattr(film.E, 'STILL', [])                                                    # the holds: here the final may compute frames (see quick.py)
LOOK = getattr(film.E, 'LOOK', dict(clean=1.))
