# Where the film stands and how it goes on

(Working notes for whoever builds the next step. The story is in TREATMENT.md.)

## State

All 14 shots are built, lit and looked at in small moving tests. `laptop.json` lists them for the computer with the graphics card; `laptop.py film` puts the film together. If a shot changes, raise its number in `TAKE` (laptop.py) and run `python ten/nextroom/laptop.py list`.

Settled in the second round: the quilt (printed cotton, no moire: weaves end where they would be finer than a pixel), the avenue between the letters "M" and "a" (first picture is the blue of the button), greetings only in blue and dark blue and the light behind the lens (white cards and a light beside the lens flashed), jellyfish with a current, the change of the five rooms (a table that leaves is hidden, or it covers the telephone), Ma's kitchen, the two telephones at the end.

## Rules that cost time to learn

- Light: small, hard, from one side; real black; bloom at most .02; no haze.
- Every random number in a set must be drawn in the same order whatever frames are rendered, and a set must not be cut to the frames of a block, or it looks different from block to block.
- In shot 01 the outside sky must not throw a shadow, or no moon gets in. Ceilings are there for the light and invisible to the lens.
- `swallow.py`: never raise a tiny negative number to a power (it tears holes), leave away what is gone (or a frame takes minutes).
- Glass objects that hold something: switch their shadow off, or the tea inside is black.
- Flashes: `tools/flicker.py` on all frames, at most 3 in a second.
- Python on Windows cannot always join Indian or Arabic letters: whatever has such letters is painted here and kept in `painted/`.

## Credits (for the post and for anyone who asks)

| What | From | Licence |
|---|---|---|
| Music, half of the players | Magenta RealTime 2 (Google), our notes in `score.py` | weights CC BY 4.0: name it |
| Music, the other half; drums | VSCO-2-CE and VCSL by Versilian Studios | CC0 |
| Noises | VCSL, Kenney, Sonic Pi samples | CC0 |
| 170,055 towns | GeoNames, through cities.json | CC BY 4.0: name it |
| Land outlines | Natural Earth | public domain |
| How bright a place is at night | NASA | public domain |
| Letters | Anek (Ek Type), Noto (Google) | SIL OFL |
| Pictures of Poly Haven | none in this film; every surface is made in code | |

Captions, cover, alt text and time of posting: `POST.md`.
