# Drop us a line.

The PurpleHat brand film for 2027. 31.7 seconds, 9:16, 24 frames a second, 144 beats a minute. It loops: the last frame is the first frame.

**The idea.** Somebody drops us a line: a message, typed on a phone. The text cursor falls out of the phone as one blue line, and that line becomes everything we do. The word "line" never leaves the screen. Only what stands in front of it changes.

**The story** runs through one event, from "12 weeks to go" to "Live". What the poster promises ("Save the date.") the wall in the hall says at the end: "Today."

| Frames | Word | What happens | Service | To go |
|---|---|---|---|---|
| 0–60 | Drop us a line | a phone on a desk in the sun; the cursor pours off the table | | |
| 60–100 | outline | the line draws gates on paper, they stand up, the lens flies through them | Event design | 12 weeks |
| 100–140 | headline | a squeegee pulls the poster; the lens dives into one of its dots | Branding | 8 weeks |
| 140–190 | off/online | the poster is a phone in front of a sunlit blue wall; form, seat, ticket and map stand in the air | Websites & apps | 6 weeks |
| 190–230 | airline | the line is the stripe of an aircraft over the clouds | MICE | 2 days |
| 230–270 | power line | a plug goes in; the lamps come up | Stage & production | 1 day |
| 270–310 | skyline | a city of light tubes over black water, a visitor in the gate | Light & LED | 12 hours |
| 310–350 | bassline | the line is a string over loudspeakers; the drops jump on the hits | Sound | 3 hours |
| 350–400 | lifeline | a flat line, then a pulse; a hand wakes a field of light | Experiential installations | 1 hour |
| 400–440 | line-up | a table of microphones and name cards; then everything turns over | Conferences & PCO | 10 minutes |
| 440–520 | deadline | time stops, everything hangs in the air; three ticks, and it all lands | Event management | 3 seconds, now |
| 520–620 | finish line | the doors, the aisle, the hall, "Today." | Corporate events, brand activations | live |
| 620–760 | the PhE mark | the picture folds into a line, the line writes the mark, the blue closes to the profile picture, the message is typed again | | |

The event, its date, the names on the cards and the flight are invented.

## Files

- `edit.py` which set plays when. `kit.py`, `props.py` tools, light and things. `l01_drop.py` to `l12_finish.py`, one file a set. `crowd.py` the audience.
- `ui/` the pictures on the phone, the cards and the poster (`make.sh` draws them).
- `type/` the words, drawn in a browser canvas: `node type.js <out> <width> <first> <last+1>`. Red is for words, green for service names, blue is the brand's blue, white is always white; `caps.py` gives them their ink.
- `depth.py`, `stand.py` where each word stands in the scene: what is nearer than the word passes in front of it. `depth.py pop` finds the things that reach over the frame.
- `fx.py` the frame plays along: a slanted slit around the plug, a flat line that opens with a pulse, blue bars that close a step with every tick of the clock, and the last bass hit as a print.
- `end.py` the last 140 frames. `caps.py` the last pass: the brand's blue kept blue, then the words. `sound.py` the music and every noise, from recorded instruments and things.

## What to watch

- Things that pass the lens in a row need five frames each, an eighth note: closer together they strobe. No area of the picture may flash more than three times in a second.
- In `fx.py`, `LY` says where the flat line lies. Work it out again when the camera of `l09_life.py` changes: the points (x, 0, 0) through `world_to_camera_view`.

## Render

```bash
cd purplehat/2027/film/line && bash ui/make.sh                                   # the pictures, once
python run.py all 0 620 26 7 <draft>                                             # moving draft
cd ../reels && python quick.py plan line <draft> <out>                           # then: render, join (see ../../REELS.md)
cd ../line && python depth.py matte <mattes> 0-620 50 8 && python depth.py pop <pops> 0-620 50 8
node type/type.js <words> 1080 0 760 && MATTE=<mattes> POP=<pops> python caps.py <out>/jpg <words> <finished>
python sound.py <film.wav>
```
