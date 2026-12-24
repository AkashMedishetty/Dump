# Who should you meet? (Installation study 2, for Fri 16 April 2027)

BEAT 13 · BAR 52 · END 468 (19.5 s) · 110.8 bpm · E major, two instruments that find each other: clarinet or viola, and marimba. Pill: "Concept study".
A lobby wall that shows who belongs together, told by **badges on their cords**.

| Frames | Shot | Words |
|---|---|---|
| 0–52 `m01_two` | Two name badges hang side by side on a blue wall in warm sun, "Arjun" and "Leela". They do not know each other. One swings a little, bumps into the other, both hang very still again. | Who should you meet? |
| 52–182 `m02_threads` | Behind the badges the wall is alive: a thin thread of light leaves Arjun, wanders, tries out others: "Both love bridges?" no. It passes dozens of badges, each with one small line under the name ("bridges", "bees", "filter coffee", "old maps", "chess"), the lens runs along the thread through the forest of cords. | 1 Say what you like. / 2 The wall looks. |
| 182–286 `m03_match` | Two threads meet and knot: "old maps" and "old maps". Both badges light up, swing, and turn face to face. Then it happens everywhere: hundreds of threads, a sky of stars in lines. | 3 You meet. |
| 286–364 `m04_clink` | Close: Arjun and Leela, who hung side by side from the beginning: their own thread was the shortest. It lights last. They clink together like glasses. | It was the one next to you. |
| 364–468 `m05_mark` | Wide: the net of threads is the PhE mark. Name and tagline, "Experiential tech". The lights go out, two badges hang on a sunlit wall: first frame. | |

## As made

520 frames (21.7 s): the mark scene is one bar longer, for the question "Who introduces / your guests?" and the button.

- **The turn.** In light, "old maps" is written on Arjun's card (57). His thread sets off (73) and runs straight past Leela, who looks after it. It asks Kabir (bridges, 104), Meera (chess, 117) and Imran (filter coffee, 130): each shakes its head. The first match is Zoya and Kiran, both "bees" (195), then light finds light everywhere. At 273 the thread comes home and hangs its head; Leela shows us her back. Quiet until 305. She turns round: "old maps". The thread jumps (320), they swing out and clink (338).
- **Movement** is one small simulation (`act.py`): two pendulums with an intention, a turn and a little play at the hook, that knock into each other. The sound uses the same moments.
- **The thread in the hall** rides with the lens (`things.moving(rig=…)`): without that, motion blur turns it into a wide band.
- **The mark** is made of nine threads to a stroke inside its exact outline, and three coils.
- Files: `pair.py` (the wall: 0–91, 273–520), `forest.py` (the hall: 91–273), `things.py` (card, hook, cord, peg, thread). Nothing to prepare: the code makes everything. `t.sh`, `c.sh`, `row.py`: test pictures.
- Invented: all first names, what they like, the guest numbers.
