# Ten films, one per service

Each about 30 seconds, 1080 × 1920, 24 frames a second, full 3D, with sound. They are made in the way of the brand film "Drop us a line." (`../line/`), which the client loves. That film and "You're in." (`inn/`) set the level. Look at both before anything else: `ref/line.jpg`, `ref/inn.jpg`, then the code of `inn/`.

| Folder | Film | Service | Beat (frames) | The word that stays |
|---|---|---|---|---|
| `inn` | You're in. | On-site registration | 12 | in |
| `call` | Give us a call. | Conferences & PCO | 13 | call |
| `way` | Right this way. | MICE | 11 | way |
| `touch` | Please touch. | Experiential tech | 14 | touch |
| `wall` | Off the wall. | Projection mapping | 15 | wall |
| `handled` | Handled. | Event management | 10 | handled |
| `allset` | All set. | Stage, light & LED | 12 | set |
| `company` | In good company. | Corporate events | 13 | company |
| `mark` | Make your mark. | Branding & design | 16 | mark |
| `app` | There's an app in applause. | Websites & apps | 9 | app |

Every film has a `TREATMENT.md`. Follow its idea and order. Where you find a stronger picture for a shot, take it.

## What makes them work

1. **One everyday phrase, one word that never leaves.** The word stands at the same place in every shot; only what stands beside it changes, and it *acts out* what it means (falls, is stamped, melts, is typed). A new idea every 2 to 3 seconds.
2. **One object or one path goes through the whole film** and turns into the next thing. No shot begins from nothing: it is a match cut, a dive into something, a whip pan, a wipe by an object.
3. **The lens is a character.** It rides, dives, circles, ducks under things. Never a slow push at a still life. But every important word gets at least 20 calm frames (.8 s) in which it can be read.
4. **A pill at the top left** (x 90, y 226) tells a small dry joke of its own through the film.
5. **The frame itself plays along** once or twice (`fx.py`): letterbox jaws that snap shut, a ring that bends the picture, a halftone smear, a colour inversion.
6. **Each film earns the logo in its own way**, then the last frame is the first frame: it loops without a seam.

The client's words: "something very premium, story and camera motion and motion graphics", "full 3D scene and full-on camera motions and some nice quirky effects in the middle". The dislikes: "too childish", "AI slop" (purple neon), "too slow".

## The look

- **Colours:** electric blue `#2563EB` (surfaces: `#1F5BEA`, `#1C55EE`), clean white, indigo `#2A0D6E` for ink and words; warm gold sunlight; oiled walnut, chrome, brass, glass. Nothing else: no purple, pink, violet or neon glow, no beige, no grey plinths.
- **The recipe that makes a scene pop:** a large electric-blue surface or wall in hard, low, warm sun, with the shadow of a window and leaves on it (`daylight` + `gobo`), white and blue things on it, one honest material (wood, chrome, glass). Cool blue sky in the shade. Bright and clean. Two scenes at most may be dark, and then with strong light in them.
- **Real size.** 1 unit = 1 cm, everything life size, real thicknesses, bevels, weight. Never models, toys, tiny people or cartoon faces. People only as hands, or as a crowd in the dark or against the light. No empty horizon: fill the frame or bring a wall close.
- **Macro is good:** ink, fibres, threads, scratches, steam. Shallow focus (macro needs f/8 to f/16, or everything blurs).
- **Physics:** things accelerate, overshoot, settle, knock into their neighbours. Everything important lands on a beat.
- **Banned:** particles or snow for their own sake, clutter, strobing, long black, theatre cues ("standby", "go"), weddings, exclamation marks, hype, invented clients, numbers presented as results, logos of others. Names, dates and counters inside a scene are invented and harmless (first names, 12.03.27).

## Words

- Electric-blue pill, white or indigo words (whatever reads), face Anek Latin Expanded, always sentence case or lower case. The changing word and the staying word stand on one line, right edge x 930, baseline y 1392, 142 to 172 px (`FS`); the service name under it, 46 px. Safe area: nothing to read above y 220, below y 1500, left of x 90, right of x 950. The grid shows only y 240 to 1680.
- **Never cover the subject with the words,** and never put the subject where the words stand. Build each shot with its subject in the upper two thirds.
- `ten/<film>/words.js` draws them (see `inn/words.js` for how it is done, `type/type.html` for the helpers: `letter word pre stay small burst ring finder pill roll mark say kick`, and `capBox capLines capTag` for captions on white labels where the picture behind the words changes, see `clicker/words.js`). `edit.py` says when each is white or indigo (`INK`).
- Company, exactly: **PurpleHat Events** · **We compose experiences.** · +91 94913 35814 · info@purplehatevents.in · purplehatevents.in · @purplehatevents. The mark is the "PhE" of `flat_mark` / `core.mark` / `type/mark.json`; never redraw it, never any other logo. On blue, indigo or pictures it is all white; on white: indigo strokes, blue dots.

## Files of a film

`edit.py` (BEAT, BAR, END, CUTS, SET, WORD, NAME, HITS, CALM, INK, STILL) · one file per set (`x01_name.py`) · `words.js` · `fx.py` · `sound.py`. Copy the structure of `inn/`.

**A set** has `build(F)`: builds everything for the global frames `F`, returns `(each, gr)`: `each` is a function called before every frame or `None`; `gr(f)` returns the finishing values (`bloom, vig, contrast, sat, exposure`, …). Time in a set: `t = f - START['x01_name']`. Animate with `bake(obj, F, matrices[, visible])`, `bake_value`, `shape_anim`, `glow`; the lens with `Cam(cam, fn, F)` and `path_cam` keys `(t, loc, at, roll, lens, f-stop[, focus])`. `WHERE = {name: (object, (x, y, z))}` lets `ten/where.py` print pixel positions for the word layer. Optional: `BOUNCES = (4, 2)`, `TREE = True` (many lamps).

**The kit** (`from ten.kit import *` brings all of it): `begin daylight gobo paper ink_blue walnut Line bez ribbon path_cam cut_sheet bake_vis whip before_lens` (line/kit.py) · `screen slab phone tape_roll chai clip notebook pencil branch` (line/props.py) · `principled emission mesh_obj tube ball rbox lathe text area sun aim` (phe3d/core.py) · `chrome brass velvet twill softbox mirror coat fresh` (room/kit.py) · `flat_mark card` (reels/kit.py) · `clamp ramp smooth quint out3 out5 in2 in3 back mix hash1 spline bake` (remember/rig.py) · `Badges Carpet Cable weave uvs rounded` (remember/things.py) · `square turned_ glow solid advance` (ten/kit.py). A hand: `line/l09_life.py`, `room/r07_wake.py`. A hall with a crowd and an LED wall: `line/l12_finish.py`, `line/crowd.py`. Lamps, beams, truss: `phe3d/stage.py`, `room/night.py`. Gates and a light corridor: `ten/inn/i07_tap.py`. Read what you use; borrow freely; do not change shared files (copy the function into your film's own `things.py` instead).

**Good to know:** `text()` with depth d reaches from −d to +d, so a solid letter lying on a table stands at height d. Half the picture's height at distance D is D·18/lens, half its width .5625 of that. Never put scale and rotation on the same baked object (use an empty for one). `spline` with plain numbers returns one value: `float(spline(t, keys))`. Instance repeated things (one mesh, many objects); above some hundreds use one merged mesh or few objects. A frame should cost under 45 s on one core at final quality: simple materials and hard sun are cheap, `paper()`, glass and many area lamps are dear. Fast-passing things need 5 frames each, or they strobe.

## Story films

The story ads and the two dated films (`hi twoam miccheck lamp committee firstpaper year27 lookup`) use the same tools, look, checks and steps as the ten. What is different:

- **Things act, not people.** A microphone bends, a chair leans forward, a sheet falls. Character comes only from movement and timing: no faces, no eyes, no cartoon. Hands at most, and only good ones (or their shadow).
- **Played completely straight.** The first second is strange. Every beat goes one step further than the last, then comes silence, then the twist. Silence is a joke too: let it stand.
- **Lines are captions,** set like good subtitles, one thought at a time: Anek Latin Expanded SemiBold, 66 to 84 px, sentence case, at most two lines of about 19 letters, x 90 to 950, last baseline y 1400; the words come in the rhythm of speech; white, or indigo on light ground. Who speaks stands above in a small blue pill (36 px). Every line stays at least .35 s a word and never less than a second.
- **Nobody has a voice, everybody has an instrument.** A line is played on one recorded instrument, a note for a syllable, in the melody of the sentence: a muted trumpet for a client on the phone, a trombone for an angry man, a solo violin for a sad one. Never synthetic speech.
- **Place and time** stand in the pill at the top left (x 90, y 226).
- The film ends in its own way with the PhE mark, PurpleHat Events, We compose experiences., at least 2.5 seconds, and loops.

## The second batch: the rest of 2027

How to work on one of them: `HELPER.md`. From the 52-week calendar. Each has its `TREATMENT.md`; lengths 12 to 26 seconds; same tools, look, checks and steps. Greetings are respectful and need no jokes; the studies and craft films are story films (see above).

| Folder | Film | For |
|---|---|---|
| `ramzan` | The first sip. | 5 March |
| `floor` | The floor that answers. | 5 February |
| `dots1` | Dot studies Staircase, Up, Seven (three loops) | 29 January, 30 April, 12 October |
| `dots2` | Dot studies Orbit, Monsoon, Cradle, Count-in (four loops) | 26 February, 18 June, 6 August, 26 November |
| `holi` | In our colours. | 19 March |
| `ugadi` | Six tastes, one year. | 2 April |
| `changeover` | Same room, 15 minutes later. | 9 April |
| `meet` | Who should you meet? | 16 April |
| `follow` | Follow your dot. | 21 May |
| `formation` | 2 June. | 28 May |
| `planb` | Plan B is a plan. | 25 June |
| `waveback` | Hello, wall. | 2 July |
| `bonalu` | Carry the light. | 16 July |
| `independence` | Free to gather. | 13 August |
| `ask` | Ask the room. | 20 August |
| `ganesh` | First, this. | 3 September |
| `bathukamma` | Flower by flower. | 1 October |
| `dasara` | A day off for the tools. | 8 October |
| `diwali` | It starts with one. | 29 October |
| `strike` | Handed back. | 5 November |
| `brief` | Five lines. | 3 December |
| `season` | Lanyards on holiday. | 24 December |

Dates that follow the moon are never written into a picture.

## The two films for New Year's Eve 2026

Made after the year films, in a way of their own: full 3D like a feature film, orchestra, a story. Each folder has a `TREATMENT.md` and a `POST.md` (day, time, cover, caption, alt text).

| Folder | Film | Length | When |
|---|---|---|---|
| `late` | Sorry we're late. | 50 s | 31 December, 16:30 |
| `nextroom` | The next room. | 38 s | 31 December, 21:30 |

`small` ("It starts small.") is not a film that goes out: it holds the sets of the year scenes that `late` uses, and `farm.py`, the helper on the computer with the graphics card. What it renders stands in `small/takes.json`: raise the number of a shot, push, and it is rendered again there; the previews come back on the branch `claude/laptop-previews`. `guest.py` lets the two films ride along, `big.py` makes them in 4K, `small/post.py` makes the file to post.

```bash
cd purplehat/2027/film; P="/opt/phe/b3d/bin/python -W ignore"
$P ten/late/run.py l01_door 0 96 50 12 <folder/l01_door>       # the four new shots: shot, from, to, size in percent, samples, folder
$P ten/small/run.py s03_duck 180 300 50 8 <folder/s03_duck>    # the scenes of the year, numbered as in small/edit.py
$P ten/late/film.py '<old folder>/{s}' '<new folder>/{s}' <work> <out.mp4> 540 960
```

In `late/hide.py` 27 ducks hide in the scenes of the year. They have to stand in the same place in every piece of a shot, so they ask `cam_at()` where the lens is, never the keys of the camera.

## Sound

`ten/band.py`: drums, double bass, piano, marimba, harp, strings, brass, hand chimes and hundreds of recorded noises, all real recordings, no synthesiser. `inn/sound.py` shows how a film is scored. Tempo from the beat (`band.tempo(BEAT/4)`), a key of its own, a groove from the second scene on, a noise for every visible action exactly on its frame, silence before the big hit, a loop at the end. Loudness −14 LUFS, peak below −1 dB (`write` does this). Nobody can listen here: check with numbers and place noises by the frame.

## Steps

```bash
cd purplehat/2027/film && bash tools/setup.sh                 # once per machine, about 5 GB
export FILM=way
bash tools/film.sh test t1 w01_sign 8                          # a few pictures of one scene, then of all: look, correct, repeat
bash tools/film.sh draft 1                                     # the whole film, small, with words and sound; prints flicker and loudness
bash tools/film.sh plan /opt/phe/work/ten/way/d1               # the final: which frames need rendering
nohup bash tools/film.sh render > /opt/phe/work/ten/way/render.log 2>&1 &
bash tools/film.sh finish                                      # after the render: join, words, encode, checks
```

Drafts take 10 to 25 minutes, finals 2 to 3 hours on four cores. **While something renders, never end your turn:** the machine is switched off when nobody works on it. Wait with foreground commands of up to nine minutes (`timeout 540 bash -c 'until [ -f x ]; do sleep 5; done'`), and use the time for words, sound or the next scene. Do not edit a set that a running render still needs. Commit and push your code often.

## Before you call a draft done, look at it and ask

- Would this stop my thumb in the first second? Is there a new idea every 2 to 3 seconds? Does each shot flow into the next?
- Is every picture bright, crisp, real, expensive? Would it hold as a poster? Is anything toy-like, empty, muddy, grey, burnt out or hidden behind the words?
- Can every word and service name be read, at the size of a phone, in the time it is there? Is the object of the shot clear at once?
- Does the lens really travel? Is anything through a wall, floating, or without a shadow?
- Flicker at most 3.0. Loudness −14, peak below −1. First and last frame the same.

Fix what fails, then show it.
