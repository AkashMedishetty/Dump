# The next room.

A New Year film for everyone, 1080 x 1920, 24 pictures a second, 120 beats a minute (a beat is 12 frames), 912 frames = 38 seconds.

**In one sentence:** at midnight your "Happy new year, Ma" flies once around the world, only to arrive in the next room.

First you are amazed, then you laugh, then you have a lump in your throat. Nobody is ever shown: no Ma, no you, only things, light and shadow. So everybody sees their own. The name of the company appears only at the very end.

## The film

| Shot | Frames | What happens | Words |
|---|---|---|---|
| `n01_send` | 0-54 | The first picture is a telephone screen that fills the whole frame, as if it were the one in your own hand. "Happy new y" is being typed, one key after the other (loud: the clicks are the set-up of the joke). The lens pulls back: a dark bedroom, the phone leans on the blanket. Behind it a door, with a line of warm light under it (it is Ma, all along). Frame 24: 12:00, the first firework throws the bars of the window on the door. Frame 30: Send goes in. From 33 the button swallows the room: phone, blanket, bed, rug, floor, door, window, even the fireworks behind it, one layer after the other, as if all of it were one cloth drawn through a ring. Behind it is nothing but dark blue and running light. The blue disc opens. | on the phone "Happy new year, Ma"; caption "You press send." |
| `n02_pixels` | 54-84 | Through the glass. The letters are towers of red, green and blue bars; we fall between them. | caption "Then this happens." |
| `n03_line` | 84-168 | The bars become a city of chips: gold roads, lamps that run. The ground ahead curls up, the city closes over us and is a tunnel. Every message of the world flies along with ours, in 25 languages. | the greetings |
| `n04_midnights` | 168-228 | Five places, a beat each. The phone does not move, the world around it turns over: auto dashboard, hospital night desk, tea stall, truck, train berth. | on the phone the same greeting: Telugu, Malayalam, Hindi, Punjabi, Bengali |
| `n05_deep` | 228-276 | Through the last screen into the sea. Our light runs through the cable on the ground, jellyfish open and close on the beat. One shoots up, its threads become a trail, it breaks the surface. | |
| `n06_burst` | 276-372 | The trail climbs, frame 290: the largest firework ever, over the sea. Time stops, the lens goes round it. 170,000 sparks hang in the air, then each one drifts to its own town: the firework is the Earth at night. | "Every light is a town." |
| `n07_around` | 372-456 | Down, and once around the world with midnight itself. A whip across the oceans, slow motion over Europe, over the east of America, over Japan, on every second beat, while everything below goes up in fireworks. | "Once around the world." |
| `n08_roti` | 456-528 | Back to the whole Earth with its thin blue line of air. The line starts to flicker. It is a gas flame. The Earth bakes from its edge to the middle and puffs up: it is Ma's roti, its continents are the brown spots. The stars are the mica in the black granite of the counter. | |
| `n09_ping` | 528-576 | Silence, only the flame. A phone on the counter lights up. Ma's letters are huge: one word a line. | "Happy / new / year, / Ma" |
| `n10_reply` | 576-648 | "typing..." for far too long. | "I can hear you typing." |
| `n11_rise` | 648-708 | The lens goes straight up, through where the ceiling would be, and turns by a quarter. A wall, cut open, bricks. Behind it your bed, thrown open, your phone in the light of the moon. A line runs from phone to phone, and a number rattles down on it: 40,075 km ... 58 km ... 314 m ... 5 m. | "She's in the next room." |
| `n12_walk` | 708-768 | At eye height through the dark room to the door with the light under it. One step a beat. The only countdown that matters. | 5 m, 4 m, 3 m, 2 m, 1 m |
| `n13_door` | 768-816 | The door opens and we walk in: one lamp, blue cupboards, the red gas cylinder, 31 December on the wall, the flame, the roti, two cups of tea. | "Happy new year, Ma." (as if said) |
| `n14_two` | 816-912 | Straight down on the counter once more. Two telephones side by side; the counter says 0 km. Your screen goes dark, then hers. The lens glides on over the black stone, and the words glide with it, as far as two cups of tea with glucose biscuits. | "Happy 2027. Say it in person.", mark, "PurpleHat Events", "Send this to someone in the next room." and under it the blue Send button of the first picture, pressed once |

**The counter** at the top left is a character of its own: 0 km while you type, then it runs: 3 (chips), 4,200 (tunnel), 9,000 (five places), 14,000 (sea), 18,000 (burst) and exactly **40,075 km**, once around the earth, at frame 456. It stands still until the lens rises, then it falls to **5 m**. Then 4, 3, 2, 1. When the two telephones lie side by side it is back at **0 km**, where it began.

## How one place becomes the next

1. Room to phone: the room itself is geometry that flows into the Send button (`swallow.py`), near things first. The last thing left is the button, a blue disc; it opens as the first pixel.
2. Pixels to chips: the bars sink to different heights and are chips.
3. City to tunnel: nothing moves but us. The ground is built flat at first and curls up along the way until it is a tube.
4. Tunnel to places: the light at the end is a phone screen.
5. Sea to sky: the bell of the jellyfish and the head of the rocket have the same place in the picture.
6. Firework to earth: the same sparks. Uniform on a ball, then every one takes the shortest way to a town.
7. Earth to roti: same disc, same place, same size. The line of air is drawn by the same rule as the flame, only calm. The land stays where it is and turns from lights into brown spots. The stars keep their places and are mica in the granite.
8. Kitchen to bedroom: one lens, straight up.

## Look

Two worlds: the night is blue (electric blue #2563EB, never purple), home is warm (lamp light, brass, steel, wheat).

**Light (a rule of the client: nothing dreamy).** Every light is small, hard and comes from one direction: one bulb under an enamel shade in the kitchen, the moon and other people's fireworks through the bars of the bedroom window, the telephone, the gas. So every shadow has an edge and what is not lit is black. No glow round bright things, no haze, no soft golden light. Bloom at most .02. The background stays readable (f/9 to f/16). The shutter is short (.28), so that movement is crisp.

Real materials, nothing cute, nothing glossy for its own sake.

## Sound

One piece for orchestra from the first to the last second, in D, one theme of five notes ("Hap-py new year, Ma": A D F# E A). It begins as a slow piano under the clicks of the keyboard, strings join, then horns, choir and large drums, in one long arc up to the burst (frame 290) and once more to the end of the journey (456). In Ma's kitchen the piano is alone again. The last note of the theme is kept back: it comes home to D only when the door opens (780). Nothing stops hard; a quiet place is played quietly. Under water the same music is dull. No synthesisers. The noises (keys, wind, the sea, rockets, the telephone humming on stone, steps, the door) stay under the music, and only those the picture needs.

`score.py` holds the notes, an open music model (Magenta RealTime 2, CC BY 4.0) and recorded players (CC0) play them, `desk.py` mixes.

## True

The towns are all 170,055 places with more than 1,000 people (GeoNames, CC BY 4.0, through cities.json), the land is Natural Earth (public domain), how bright a place is at night comes from NASA (public domain). 40,075 km is the length of the equator. The counter is Black Galaxy, a granite from Andhra Pradesh whose golden mica really does look like stars. The two telephones in the set are exactly 5.00 m apart.

## Made of

- `towns.py` made `towns.npz` and `land.png` (once, they lie here). `lights.py` draws points of light with numba; `fx.py` uses it for the shots 06 to 08, so they are as sharp in 4K as in 1080, and draws what lies over the rendered pictures: the button, the flame, the line of five metres.
- `flat.py` is the flat, one set for the shots 01 and 08 to 13. `moves.py` says where the lens is; Blender and `fx.py` both read it.
- `swallow.py` is the room as one cloth. `ui.py` paints the telephones, `prepare.py` the roti, the tiles and the blankets (into `/opt/phe/cache/nextroom`, by `python ten/nextroom/prepare.py`).
- On a computer with a graphics card: `python ten/nextroom/laptop.py prepare`, `... shot <name> ...`, `... film` (list of all shots: `laptop.json`; everything with letters is painted already, `painted/`).
- By hand: `FILM=nextroom THREADS=1 python ten/run.py <shot> <from> <to> <percent> <samples> <folder> 1 <k>/<n>`; then `fx.picture()` and the words are laid over them by `ten/caps.py`.
