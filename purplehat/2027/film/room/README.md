# Give us an empty room.

The PurpleHat services film. 30 seconds, 9:16, 24 frames a second, 120 beats a minute. It loops: at the end the sunlight goes soft, at the start it comes into focus again.

**The idea.** A hall stands empty. Then everything we do goes into it, one line and one beat at a time. At the end the hall is empty again. "It" is always the room, and every line is made of the thing it talks about.

| Frames | Line | Made of | Caption |
|---|---|---|---|
| 0–66 | Give us an empty room. | sunlight on a polished floor | |
| 66–114 | We draw it. | wet ink on cotton paper, a brass compass | Branding & design |
| 114–162 | We build it. | aluminium truss, steel pins | Stage & production |
| 162–210 | We light it. | a glowing wire in clear glass | Light & LED |
| 210–258 | We tune it. | white sand on a loudspeaker | Sound |
| 258–318 | We code it. | 3,315 flip-dots; they turn into a QR code that opens purplehatevents.in | Websites & apps |
| 318–378 | We wake it. | a wall of rods that answers a hand | Experiential installations |
| 378–426 | We dress it. | blue satin over lacquered letters | Brand activations |
| 426–474 | We seat it. | brass on velvet, oak | Conferences & PCO |
| 474–522 | We feed it. | silver, porcelain, a biscuit, chai | Corporate events |
| 522–558 | We open it. | a satin ribbon and a pair of scissors | Exhibitions & MICE |
| 558–618 | (no words) | all of it at once; the rows stand as they were drawn | Event management |
| 618–666 | We give it back. | sunlight | |
| 666–720 | the PhE mark | sunlight | |

## Files

- `edit.py` which set plays when, the lines, the captions. `kit.py` materials and tools. `hallight.py` the empty hall and its sunlight letters. `night.py` the full hall.
- `r01_room.py` to `r14_mark.py`, one file a set.
- `sim_satin.py`, `sim_ribbon.py` the two cloth simulations (own solvers, a minute and half a minute). Run them once before rendering; they write to `/opt/phe/work/sim/`.
- `caps.py` is the last pass over the finished frames: it pulls every violet back to the blue of the brand (and the pink reflections in the bulb back to amber), then lays the captions. A caption is white on blue and dark blue on white or grey, letter by letter. `sound.py` makes the sound.
- `qr.txt` is the pattern of the QR code, one line a row. It was read back from the finished picture with a scanner library, also small and blurred.
- `hand.npz` is made from the generic hand model of the WebXR Input Profiles project (`@webxr-input-profiles/assets` 1.0.20, MIT licence, see `LICENSE-hand.md`).

## Render

```bash
cd purplehat/2027/film/reels
python reel.py room 36 4 <draft folder>            # moving draft
python quick.py plan room <draft folder> <out>     # then: render, join (see ../../REELS.md)
python ../room/caps.py <out>/jpg <captioned folder>
```
