# Five reels: "Remember this."

The film plays a memory test on the viewer. The reels go on playing. Each one is a small game with one real thing from an event, in the same two halls,
the blue one and the white one. People watch a game twice, and they write the answer in the comments.

**The rules.** 10 to 12 seconds. First an order, then a game on the beat, then a question in complete silence, then a dry answer that says what we do.
Every reel loops without a seam. No two end the same way, and the mark sits where it would really be: on a badge, a napkin, a cable, a roll of tape, the back of a chair.
120 beats a minute, every noise recorded from a real thing, no synthesiser.

| Post | Reel | Length | What happens | The answer |
|---|---|---|---|---|
| 1 | **Remember this name.** | 12 s | One badge. Twelve more slam down in front of it, then 660 around them. She turns her back: "What was the name?" | Zoya |
| 2 | **Remember this cup.** | 10 s | Seven cups of chai change places, then the tray spins twice. "Which one is yours?" | Bottom right, exactly where it started. Every move is real and can be followed |
| 3 | **Remember this cable.** | 11 s | One dark cable among nine loses its colour and runs into a tangle. "Which one was it?" | The fourth from the right |
| 4 | **Count the chairs.** | 12 s | They land one a beat, then faster than you can count. "How many?" | 44. The 45th was missing, front row, on the right |
| 5 | **Remember this switch.** | 12 s | 300 switches play like a drum machine. "Which one was it?" | The only one that never moved. It turns off the sun |

Posted in this order the grid alternates blue and white. "Drop us a line." is pinned first, then "Remember this chair." and "Give us an empty room."

## The brand film: "Drop us a line."

32 seconds. You drop us a line, and one blue line, the text cursor, runs through a whole event: outline, headline, online, airline, power line, skyline,
bassline, lifeline, line-up, deadline, finish line. The poster says "Save the date.", the clock counts down from 12 weeks to 3 seconds, the wall in the hall says "Today."
Then the picture folds into a line, the line writes the mark, and the message is typed again: the film loops without a seam.
How it is made: [film/line/README.md](film/line/README.md).

Caption: **You send one line. We do the other eleven.** Outline, headline, online, airline, power line, skyline, bassline, lifeline, line-up, deadline, finish line.

## The services film: "Give us an empty room."

30 seconds, for everything we do. A hall stands empty, then all of it goes in, one line on every fourth beat, and each line is made of the thing it talks about:
sunlight, ink, truss, a glowing wire, sand on a loudspeaker, flip-dots, a wall of rods, satin, brass on velvet, a biscuit, a ribbon. The last line gives the room back.
All sets, materials and files: [film/room/README.md](film/room/README.md).

Caption: **Give us an empty room.** We draw it, build it, light it, tune it, code it, wake it, dress it, seat it, feed it, open it. Then we give it back.
The dots in the middle are a real QR code. Pause and scan it.

## Captions

- **"Drop us a line."** You send one line. We do the other eleven.
- **The film, "Remember this chair."** One chair. Then badges, a carpet, cables, a queue, a sign and chai. Did you still have the chair at the end? We did.

1. **Name.** 673 badges. You only had to keep one name. What was it?
2. **Cup.** Seven cups of chai. Every move is real, so you can win this one. Top, middle or bottom?
3. **Cable.** Nine cables, and they all look the same. Which one was it? We label them.
4. **Chairs.** Say a number before it ends. Then count again.
5. **Switch.** 300 switches. One of them never moved. Did you see which?

The answer goes into the first comment a day later, not into the caption.

## Posting

- 1080 × 1920, 24 pictures a second, sound at -14 LUFS. Words stay clear of the buttons and the caption.
- Finished films and their covers are in `ready-to-post/`, numbered in the order above; the three films to pin have a 0, "Remember this chair." also as 15 and 6 seconds. The words of every cover are inside the 3:4 crop of the profile grid.
- Nobody on screen is a real person: the names on the badges are made up.

## Making them again

```bash
python film/reels/reel.py cup 36 4 preview/cup            # every frame, small (a quarter of an hour with four workers)
python film/reels/sound.py sound cup                      # the sound, half a minute
python film/reels/quick.py plan cup preview/cup final/cup # which frames the final needs
python film/reels/quick.py render cup final/cup           # start as many as there are processors
python film/reels/quick.py join cup final/cup             # computes the frames between, enlarges, grades
python film/reels/quick.py check cup preview/cup final/cup # names the computed frames that differ from the preview
```

Python here is the one Blender's `bpy` 5.3 is installed in. A final takes 30 to 60 minutes on four processors instead of two and a half hours: in the holds
only every third to sixth frame is rendered, and the ones between are computed along the motion. `check` compares those with the preview:
a fine even pattern, such as the wall of rods, can fool the motion estimate. Give such a frame samples in `plan.json`, render and join it again.

## Next in the series

- **Sign.** "Remember this way." Arrows turn, the hall turns with them. "Which way was it?" "Ask us."
- Short films from real events with the same rule: one thing, in the sun, and what it took. These need the footage.
