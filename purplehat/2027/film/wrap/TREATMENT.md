# The wrap-up: "You were there."

**In one sentence:** every event of the year stands still for a moment, and one camera flies through all of them without a cut.

## What happens in a room (1.5 to 2.5 seconds)

1. A phone clip plays, in colour, exactly as it was filmed.
2. On the beat time stops. A blue wave runs from the phone through the whole room; behind it everything is black and white and dark.
3. The camera leaves the place where the phone was and flies into the frozen moment.
4. Big blue letters stand in the room, behind people, behind chandeliers. The words are short and speak to the viewer: "You came." "You met." "You laughed."
5. In the hole of a letter (the 0 of 2026, the o of You) the next clip is already playing. The camera flies through it, and that is the next event.

At the end: "You were there.", and through the o to the sign.

## Why it is not a slide show

- One idea carries all of it, so any clip can take part, also a shaky one.
- No cut anywhere: the eye never gets a chance to leave.
- Only one colour, so the words are read at any speed.
- It ends where it can begin again: the last o can show the first hall.

## How it is made

| Step | File | What it does |
| --- | --- | --- |
| 1 | `see.py` | Depth Anything V2 small (Apache 2.0): how far away every point of a picture is, once with fine edges and once in metres. Robust Video Matting: people (GPL 3.0, only a tool here). |
| 2 | `prep.py`, `layers.py` | Both distances become one; the picture is cut into a few layers with soft edges, and what is hidden behind them is filled in. A hard black and white print. |
| 3 | `film.py`, `pic.py` | The rooms, letters and the lens; a small renderer of its own, forty times faster than Blender for this. (`room.py`, `still.py`: the first test.) |
| 4 | `end.py` | The end: hundreds of small pictures fly together and become the mark. |
| 5 | `score.py` | The music: the band stops every time the picture stops. (`sound.py`: the first test.) |

What makes a good clip: one clear thing in front, depth behind it, the phone moves little, faces that look good. Best is a clip that has a natural "now" (a laugh, a handshake, a badge being handed over, light coming on).

## Rules

- No pictures, names of clients or lists of events in this folder; it is public.
- Never patients or operations, no weddings, nobody unflattering.
- Not more than three big changes of light in a second.
