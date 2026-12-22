# Logo files

| Name | Use it when |
|---|---|
| `phe-mark-*` | people already know who we are: our own pages, badges, shirts, the end of a film |
| `phe-name-*` | they may not: the mark with "PurpleHat Events" under it |
| `phe-full-*` | it is the only thing on the page: with "We compose experiences." |
| `phe-line-*` | there is little height: the name stands beside the mark |
| `phe-icon-*` | the space is a small square: app, browser tab, profile picture |

`colour` goes on white and pale blue, `dark` on ink, `white` on electric blue, indigo and photographs, `indigo` and `black` for one-ink print.
Never put `colour` on indigo. Smallest size: 72 px or 20 mm wide.

# The logo's arrival (`motion/out/`)

Five strokes fall, one knock each. Three dots fall, one note each: A, D, F sharp. With every hit the light from the window moves on.

| File | Length | For |
|---|---|---|
| `phe-sting-white-*`, `phe-sting-blue-*` | 3 s | the end of our own videos |
| `phe-sting-name-*` | 4.5 s | the same, with name and line |
| `phe-sting-colour-*.mov` | 3 s, clear background | on light footage |
| `phe-sting-light-*.mov` | 3 s, clear background | on dark footage |
| `sting.wav`, `sting-name.wav` | | the sound alone |

Sizes: `9x16`, `1x1`, `16x9`. Open `motion/sting.html` in a browser to see it play; add `?tone=blue&name=1` to change it.
To make them again: `python motion/make_page.py`, `python motion/sound.py <folder>`, `motion/export.sh <folder> <out>`.
