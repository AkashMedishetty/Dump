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

**The sound is the same joke.** Every thing plays its own recorded noise; together they play one figure, sixteenths 0, 2, 3, 4, 6
(X . X X X . X .): four strokes and a dot, like the letters. The white half is a tihai: the phrase three times, one letter each, and the
last stroke should land on 450. It does not come. Silence. The logo's three dots are three notes, A, D and F sharp, and the third is
the missing one: the chair's own clack has rung with it since frame 6, and on 498 it plays it. The finished mark plays the whole figure
once more, every part landing on its own note, the three dots last.

## Timeline

Times are frames, 24 a second. A beat is 12 frames and hits fall on 6, 18, 30 ... `edit.py` holds the cuts.

| Frames | Shot | What happens |
|---|---|---|
| 0-50 | s01_chair | The round blue seat fills the frame, swings down, clack on 6, the camera is kicked back: **Remember this chair.** painted on the floor. On 42 the chair snaps shut and falls on the lens: all blue by 48 |
| 50-90 | s02_badges | Out of blue: the first of 335 name badges tips over. The camera runs round to the far end, where rows of names stand in front of the lens and the wave comes at us through them. One card hesitates, then falls on the lens: all white |
| 90-126 | s03_carpet | Out of white: a carpet roll fills the frame from side to side and chases the lens, unrolling a white road to the windows. It runs out, slaps flat on 114, and its cardboard tube swallows the lens |
| 126-162 | s04_cable | Out of the tube, into the middle of twelve racing cables. Some are ahead of us already, three shoot past right under the lens. Out of the dark into the windows; whip right |
| 162-198 | s05_queue | Down the middle of a queue. Belts shoot across from post to post on both sides, eight clicks up a scale (165, 168 ... 186). Shut in. One held breath. Then every belt lets go at once |
| 198-234 | s06_sign | Our backs to the windows, hard sun on a white board, deep blue behind it. One thin line turns into an arrow 2.4 m long. Up. No: right. No: left. It spins and stops: down. The camera obeys every time |
| 234-264 | s07_chai | Straight down on to seven cups of chai on a blue tray. They chatter and walk to the rim. On 258 one ring runs across each cup |
| 264-284 | s08_switch | A brass tumbler switch in white porcelain. On 270, by itself: khat. Black |
| 284-342 | s09_arm | One gold edge in the dark: a forearm. The hairs rise in a wave towards the wrist, where a woven blue band says **Remember this.** |
| 342-450 | s10_mark | White hall, full daylight. The badges stand up in the wave the hairs made. Then P (384), h (408), E (432) slam home, four strokes and a dot each, while the camera climbs and the sun runs round. On 450 the picture turns upright and goes flat |
| 450-498 | s10_mark | It was the mark all along, one dot short: **You forgot the chair.** A dashed ring turns in the gap, in silence. On 482 we fall out of the sky and the light runs back to the morning the film began in |
| 498-540 | s10_mark | The chair drops into the ring and opens: clack. Over the seat: **We didn't.** |
| 540-624 | s10_mark | Back up: **PurpleHat Events / We compose experiences.** On every hit one part of the mark lands and the sun steps on; the three dots come last (594, 597, 600). Then into the last dot, whose blue is frame 0 |

## Making it

```
python film.py <shot|all> <f0> <f1> <percent> <samples> <outdir> [step] [k/n]     # frames; runs in Blender's own Python, skips what exists
python sound/events.py                                                          # after the badges or their camera moved: where each card is heard
python sound/score.py out.wav                                                   # the whole soundtrack, 14 seconds of work
```

The soundtrack is recorded samples only (VSCO 2, VCSL, Kenney, Sonic Pi: all CC0), placed and tuned by `sound/kit.py`. Only the room echo is computed.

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
2. *Into the sun*, or with it raking across. Once, for the sign, with our backs to it: then what is behind must be in deep shade. Never flat light. Three layers in every frame: something soft near the
   lens, the hero in hard sun, a real place behind.
3. *Nothing glides.* Things fall, roll, unroll, snap, spin down, are pulled or are pushed. Falls speed up. Stops overshoot once and settle.
   Starts are never all on the same frame; one member of every group is late.
4. *The camera is thrown by the action* and never quite stops. It arrives two frames before the hit, overshoots 2 %, drifts.
5. *Words stand still*, square to the lens, 50 pixels high or more, inside the safe area: nothing readable in the top 220, bottom 420, left 90
   or right 120 pixels of 1080 x 1920.
6. *Only our colours:* white, electric blue #2563EB, indigo #2A0D6E, ink; plus honest steel, brass, porcelain, chai, cardboard, skin and
   gold light on the arm. No violet, no lilac, no neon glow.
