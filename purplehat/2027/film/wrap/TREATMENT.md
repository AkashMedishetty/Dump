# The wrap-up of the year

**In one sentence:** every event of the year stands still for a moment, and one camera flies through all of them without a cut. A wrap-up, not a story: the events, their names and the effects lead.

## What happens in a room (1.5 to 2 seconds)

1. A phone clip plays in colour, in HDR, exactly as it was filmed. It hurries, then slows down (or its lines run at different moments, like a wave in time).
2. On the beat time stops. The lens jumps a little nearer, a blue wave runs through the room; behind it the room loses its colours, and the people keep theirs.
3. The name of the event stands in the room in big blue letters, behind the people, behind garlands and chandeliers; a small blue plate says month and place. Light wanders over the letters.
4. Then a way to the next event, never the same twice in a row:
   - **letter, wall, wave**: through the hole of a letter, into a screen, or the blue wave brings the next event;
   - **glass, badge, gallery**: the picture breaks, hangs on a badge that swings round, or hangs in a wall of pictures;
   - **tiles, prism, beams, twist, drum, liquid, kaleido**: light panels that flip in a wave, a billboard of turning columns, a twisting tower, a picture wheel, liquid glass that runs together, a kaleidoscope;
   - **left, right, up, down**: the lens turns fast.
5. The letters arrive in many ways: on the wave, falling, rising, turning, flying, swinging, as **beams** out of the far wall, in **slices** from both sides, with an **echo** of themselves, as a **ring** round somebody.

Then the whole year in four seconds: a tunnel of living pictures, a month on every beat. At its end the number of the year; every digit fills with a clip, and the last one turns into the next year. Through its hole into the dark, where hundreds of small pictures fly together and become the sign. A question, a button.

## How it is made

| Step | File | What it does |
| --- | --- | --- |
| 1 | `see.py` | Depth Anything V2 small (Apache 2.0): how far away every point of a picture is, once with fine edges and once in metres. Robust Video Matting: people (GPL 3.0, only a tool here). |
| 2 | `prep.py`, `layers.py` | Both distances become one; the picture is cut into a few layers with soft edges, and what is hidden behind them is filled in. A hard black and white print. |
| 3 | `film.py`, `pic.py` | The rooms, letters and the lens; a small renderer of its own, forty times faster than Blender for this. (`room.py`, `still.py`: the first test.) |
| 3b | `more.py`, `new.py`, `type3.py`, `tunnel.py` | Letters one by one and as beams, slices, rings; all ways to the next event; the tunnel of the year. |
| 3c | `hdr.py`, `mux.py`, `take.py`, `small.py` | All light is HDR (BT.2020, HLG) from the clip to the film; 60 pictures a second; the film leaves as HDR (HEVC, 10 bit) and as an ordinary one from the same light. |
| 4 | `end.py` | The end: hundreds of small pictures fly together and become the mark. |
| 5 | `notes.py`, `mix.py`, `score.py` | The music, written for a large orchestra and played by the model and recorded players; drums, noises and the real sound of the clips. The music never stops: only the noises say that time stands still. (`sound.py`: the first test.) |

What makes a good clip: one clear thing in front, depth behind it, the phone moves little, faces that look good. Best is a clip that has a natural "now" (a laugh, a handshake, a badge being handed over, light coming on).

## Rules

- No pictures, names of clients or lists of events in this folder; it is public.
- Never patients or operations, no weddings, nobody unflattering.
- Not more than three big changes of light in a second.
