# It starts small.

The New Year film of PurpleHat Events for the whole world. 47 seconds, 1080 x 1920, 24 pictures a second, 120 beats a minute (a beat is 12 frames), 1128 frames.

**In one sentence:** a butterfly flaps its wings once, a whole year falls out of it, with every genre a year has, and at the end nobody is alone.

**The message:** "Not alone." and "Get together." It says what the company does without selling anything.

| Shot | Frames | What happens | Words |
|---|---|---|---|
| `s01_wing` | 0-120 | One minute to midnight on an old watch. A small blue opens its wings. One flap. | This is how 2026 ends. |
| `s02_storm` | 120-180 | The flap was enough: a galleon comes over the crest of a monster wave towards us. | You fought. |
| `s03_duck` | 180-300 | The ship is gone. Silence. Then a rubber duck as big as a mountain shoots up, the ship on its head like a hat. Lightning, time stops, once all the way round. Into its eye. | You went under. / And came back up. |
| `s04_fall` | 300-360 | A year off its hinges: a street rolled up into a tube, flowers all the way round, snow and empty chairs. The butterfly at the end; we touch it. | It got weird. |
| `s05_ride` | 360-374 | Half a second at full speed, the lens bolted to the delivery rider's bicycle. | |
| `s05_work` | 374-492 | He hits the puddle, and time stands still. One long curved dolly past the people who keep the world going: rider, builder, the one who is late, medics, cook, everybody. | You showed up anyway. |
| `s06_ball`, `s06_caps`, `s06_moon` | 492-600 | The best of 2026, frozen: the goal of the year, everybody's caps in the air, the first people round the Moon in more than fifty years. | You won some. |
| `s07_love` | 600-660 | Two rocking chairs in the flowering desert, hand in hand. | You loved someone. |
| `s08_loss` | 660-708 | The lens passes a tree; on its other side it is winter and one chair is empty. The hand lies where the other hand was. | You lost someone. |
| `s09_panic` | 708-768 | A corridor out of a bad dream. 14 missed calls. And there she stands. | You panicked. |
| `s10_snap` | 768-828 | The snap: everything the year put in the way turns to dust, and in the middle, back to back, stand those who got through it. The lens goes round them. | And you made it through all of it. |
| `s11_hole` | 828-912 | A black hole takes everything, the duck last. | |
| `s12_black` | 912-972 | Nothing. One small light. One flap. Then thousands. | Not alone. |
| `s13_bang` | 972-1032 | They burst into daylight and form the number. | Happy 2027 |
| `s14_end` | 1032-1128 | From straight above: people with umbrellas come together as our mark, three blue umbrellas are its dots. | Get together. / We compose experiences. |

## Rules

- **Nothing dreamy** (the client): one hard light from one direction, shadows with edges, deep blacks, no glow, no haze, little background blur, a short shutter. In code: `HARD` and `crisp()` in `world.py`.
- Real things: skies, surfaces and objects are photographed or scanned (Poly Haven, CC0). People: Microsoft Rocketbox (MIT licence). Land outlines: Natural Earth (public domain). Everything else (butterfly, bicycle, water, coffee, net, ball, Moon, spaceship, umbrellas, black hole) is made in code.
- Words stand in the picture where they can: behind the duck, behind the rider, behind the heads; at the end they lie on the ground.
- The music is seven notes. They start as a slow piano, and everything there is plays them at the end (`sound.py`, instruments in `gear.py`: recorded, CC0; guitar and keyboard are worked out).

## Make it

- `edit.py` says when everything happens. One file per shot, `build(F)` gives `each(f)` and the grade. `run.py` renders frames. `auto.sh` renders the whole film on this computer, `farm.py` on a computer with a graphics card (it also puts the words and the sound on and keeps waiting for corrections; `takes.json` says which take of a shot is wanted).
- `python ph.py kind:id:resolution` fetches from Poly Haven; the people come by themselves (`people.py`).
