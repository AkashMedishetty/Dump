# The next room.

A New Year film for everyone, 1080 x 1920, 24 pictures a second, 120 beats a minute (a beat is 12 frames), 828 frames = 34.5 seconds.

**In one sentence:** at midnight your "Happy new year, Ma" flies once around the world, only to arrive in the next room.

First you are amazed, then you laugh, then you have a lump in your throat. Nobody is ever shown: no Ma, no you, only things, light and shadow. So everybody sees their own. The name of the company appears only at the very end.

## The film

| Shot | Frames | What happens | Words |
|---|---|---|---|
| `n01_send` | 0-54 | You lie in bed. The phone leans on the blanket, the message is typed. Blue night, the first fireworks light the room from the window. Behind the phone a door, with a line of warm light under it (it is Ma, all along). Frame 24: midnight. Frame 30: the Send button goes in. From 33 the whole room is swallowed by the button: curtain, fan, bed, door, in one turn. | on the phone "Happy new year, Ma"; caption "You press send." |
| `n02_pixels` | 54-84 | Through the glass. The letters are towers of red, green and blue bars; we fall between them. | caption "Then this happens." |
| `n03_line` | 84-168 | The bars become a city of chips: gold roads, lamps that run. The ground ahead curls up, the city closes over us and is a tunnel. Every message of the world flies along with ours, in 25 languages. | the greetings |
| `n04_midnights` | 168-228 | Five places, a beat each. The phone does not move, the world around it turns over: auto dashboard, hospital night desk, tea stall, truck, train berth. | on the phone the same greeting: Telugu, Malayalam, Hindi, Punjabi, Bengali |
| `n05_deep` | 228-276 | Through the last screen into the sea. Our light runs through the cable on the ground, jellyfish open and close on the beat. One shoots up, its threads become a trail, it breaks the surface. | |
| `n06_burst` | 276-372 | The trail climbs, frame 290: the largest firework ever. Time stops. 170,000 sparks hang in the air, then each one drifts to its own town: the firework is the Earth at night. | "Every light is a town." |
| `n07_around` | 372-444 | Down, and once around the world with midnight itself: a wall of fireworks from pole to pole, we ride behind it. | "Once around the world." |
| `n08_roti` | 444-516 | Back to the whole Earth with its thin blue halo. The halo starts to flicker. It is a gas flame. The Earth puffs up: it is Ma's roti, its continents are the brown spots. The stars are the speckles in the black granite. | |
| `n09_ping` | 516-564 | Silence, only the flame. A phone on the counter lights up. Ma's letters are huge: one word a line. | "Happy / new / year, / Ma" |
| `n10_reply` | 564-636 | "typing..." for far too long. | "I can hear you typing." |
| `n11_rise` | 636-696 | The lens goes straight up, through where the ceiling would be. A wall. Behind the wall your bed, your phone, still glowing. | "She's in the next room." |
| `n12_walk` | 696-756 | At eye height through the dark room to the door with the light under it. One step a beat. The only countdown that matters. | 5 m, 4 m, 3 m, 2 m, 1 m |
| `n13_door` | 756-828 | The door opens, warm light pours in. | "Happy new year, Ma." (as if said). End: "Happy 2027. Say it in person.", mark, "PurpleHat Events", button "Send this to someone in the next room" |

**The counter** at the top left is a character of its own: 0 km while you type, then it runs: 3 (chips), 4,200 (tunnel), 9,000 (five places), 14,000 (sea), 18,000 (burst) and exactly **40,075 km**, once around the earth, at frame 444. It stands still until frame 650, then it falls to **5 m**. Then 4, 3, 2, 1 and at the door 0 m.

## How one place becomes the next

1. Room to phone: everything turns and is drawn into the blue button. The last thing left is the button, a blue disc; it opens as the first pixel.
2. Pixels to chips: the bars sink to different heights and are chips.
3. City to tunnel: nothing moves but us. The ground is built flat at first and curls up along the way until it is a tube.
4. Tunnel to places: the light at the end is a phone screen.
5. Sea to sky: the bell of the jellyfish and the head of the rocket have the same place in the picture.
6. Firework to earth: the same sparks. Uniform on a ball, then every one takes the shortest way to a town.
7. Earth to roti: same disc, same place, same size. The halo is drawn by the same rule as the flame, only calm. The land stays where it is and turns from lights into brown spots. The stars keep their places and are mica in the granite.
8. Kitchen to bedroom: one lens, straight up.

## Look

Two worlds: the night is blue (electric blue #2563EB as light, never purple), home is warm (lamp light, brass, steel, wheat). Real materials, shallow focus, blur of movement. Gold only where there is fire. Nothing cute, nothing glossy for its own sake.

## Sound

Bars 1 to 9 rise without a pause: breath in, clock, clicks of relays, drums that get closer, voices are not used. Under water everything is dull. At the burst: nothing, for one bar. Then the drums come back as the wave of midnight. At the roti the music turns into the hiss of the flame; it was the flame all the time. From the ping to the door there is no music at all: flame, a spoon, the fan, slippers. At the door one warm chord.

## True

The towns are all towns with more than 1,000 people (GeoNames, CC BY 4.0, through cities.json), the land is Natural Earth (public domain), how bright a place is at night comes from NASA (public domain). 40,075 km is the length of the equator.

## Made of

`towns.py` made `towns.npz` and `land.png` (once, they lie here). `lights.py` draws points of light with numba; `fx.py` uses it for the shots 06 to 08, so they are as sharp in 4K as in 1080. `flat.py` is the flat, one set for the shots 01 and 08 to 13.
