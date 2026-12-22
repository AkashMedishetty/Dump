# Remember this chair.

PurpleHat's 2027 brand film. 26 seconds, 1080 x 1920, 24 frames a second, all 3D.
A memory test played on the viewer.

> Remember this chair.
> *(nine seconds of beautiful distraction)*
> Remember this.
> *(everything that distracted you stands up and becomes the PhE mark, with one dot missing)*
> You forgot the chair.
> We didn't.
> PurpleHat Events. We compose experiences.

**The idea.** Guests remember the feeling, never the chair. Somebody has to. The film tells you to remember one chair, then
makes you forget it, then shows that the last dot of our logo is that chair.

**One movement:** what lies down is forgotten, what stands up is remembered. In the first half everything falls, unrolls, lets
go. Then the hairs on an arm stand up. Then everything stands up.

**Colour tells the story:** an electric-blue hall with white things (what you see), ink and gold (what you feel), a brilliant
white hall with indigo things and three electric-blue dots (what we do: the exact logo, in its own colours).

**The cast**, all life size, each on its own part of the mark: name badges = P, carpet = h stem, cables = h arch,
a direction sign = E top bar, a belt queue = E bowl. The three dots: a tray of Irani chai, a cable reel, and the chair.
It is the only chair in the film.

**The sound is the same joke.** Every thing plays its own recorded noise; together they become a groove. The white half ends on a
tihai: a phrase said three times whose last stroke should land on the one. It does not come. Silence. Then the chair lands,
and that clack is the missing stroke.

## Timeline

| Frames | Shot | What happens |
|---|---|---|
| 0-50 | s01_chair | The round blue seat fills the frame, swings down, clack on 6, camera kicks back: **Remember this chair.** painted on the floor, still from 9 to 41. On 42 the chair snaps shut and falls on the lens: all blue by 48 |
| 50-90 | s02_badges | Out of blue: 335 name badges go down like dominoes round a long bend, camera racing the wave at badge height. The last one hesitates, then falls on the lens: all white |
| 90-126 | s03_carpet | Out of white: a carpet roll chases the lens across the hall, unrolling a white road to the windows. It runs out, slaps flat, the cardboard tube jumps up and swallows the lens |
| 126-162 | s04_cable | Out of the tube: twelve cables race round a bend, blue plugs nose to nose, chasing the lens. Whip right |
| 162-198 | s05_queue | Out of the whip: a belt shoots from post to post, click click click, camera riding the clip. Everything is shut in. Then all belts let go at once |
| 198-234 | s06_sign | One thin white line. It turns: an arrow, 2.4 m long. It spins, points right (camera goes right), changes its mind, points up (camera is thrown at the ceiling), then down: camera drops |
| 234-264 | s07_chai | Straight down on to seven cups of chai on a blue tray. They chatter and walk to the rim. On 258 one ring runs across one cup |
| 264-284 | s08_switch | A brass tumbler switch in white porcelain. On 270, by itself: khat. Black |
| 284-342 | s09_arm | One gold edge in the dark: a forearm. The hairs rise in a wave towards the wrist, where a woven blue band says **Remember this.** |
| 342-378 | s10_rise | On the hit: white hall, full daylight. The badges stand up in the same wave, same line across the frame, now indigo |
| 378-450 | s11_mark | Everything slams home in a tihai while the camera climbs. The mark lies on its side and fills the phone; then a quarter turn sets it upright |
| 450-498 | s12_gap | The last stroke does not come. Silence. One dot is missing, a dashed blue ring on the floor. **You forgot the chair.** |
| 498-546 | s12_gap | The chair falls past the lens into the ring. Clack. The camera drops to its seat: **We didn't.** |
| 546-624 | s12_gap | Back up: the mark is whole. **PurpleHat Events / We compose experiences.** Then into the blue seat, which is frame 0 |

## For whoever builds a shot

1 unit = 1 cm, z up. The mark lies on the floor, 840 wide and 306 deep, centred on (0, 0). The windows are in the back wall at
y = 620; look towards +y and you look into the sun. Global frame numbers everywhere.

- A shot is one file in `shots/` with `build(frames) -> (each, grade)`. `each(f)` runs on every frame (or is `None`); `grade(f)`
  returns options for `phe3d/grade.py:finish3`. Use `from remember.world import *` and read `shots/kit.py`, which moves every part once.
- `World(colour, things, chair, ring, lit, **hall)` builds hall and things. `lit` is a floor point the sunlight is guaranteed to
  reach. `room=False` removes side walls and ceiling, `walls=False` the back wall too (for looking down from high above).
- `floor.py`: `at(id, s, off)` gives a point and heading on a stroke, `DOT` the three dots, `RD` their radius, `W` the stroke width.
- `things.py`: each class says how it is driven. `rig.py`: easings, `bake`, `Cam`, `keys`, `spline`, `drift`, `settle`.
- Everything that moves must be baked (`bake`, `shape_anim`, `bake_value`, `Cam`) so motion blur is true.

**House style**

1. *Life size or nothing.* No models, no little figures, no toys. Big things need deep focus; close things need real detail.
2. *Always into the sun*, or with it raking across. Never flat front light. Three layers in every frame: something soft near the
   lens, the hero in hard sun, a real place behind.
3. *Nothing glides.* Things fall, roll, unroll, snap, spin down, are pulled or are pushed. Falls speed up. Stops overshoot once and settle.
   Starts are never all on the same frame; one member of every group is late.
4. *The camera is thrown by the action* and never quite stops. It arrives two frames before the hit, overshoots 2 %, drifts.
5. *Words stand still*, square to the lens, 50 pixels high or more, inside the safe area: nothing readable in the top 220, bottom 420, left 90
   or right 120 pixels of 1080 x 1920.
6. *Only our colours:* white, electric blue #2563EB, indigo #2A0D6E, ink; plus honest steel, brass, porcelain, chai, cardboard, skin and
   gold light on the arm. No violet, no lilac, no neon glow.
