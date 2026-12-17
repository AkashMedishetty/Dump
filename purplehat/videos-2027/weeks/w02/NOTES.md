# Week 2 · Conferences & PCO (Anatomy · Fig. 01 / 07)

PhE 2027 Instagram calendar, week 2 (Fri 8 Jan 2027). 18.0 s, 1080x1920, 30 fps, 120 bpm. Medium: hairline isometric machine (it reuses `mediums/isometric`).

## Caption

What does a PCO actually do?

PCO = Professional Conference Organiser. One partner for the whole conference: the programme, the delegates, the hall and everything between.

01 Programme & abstracts
02 Registration & badging
03 Hall, stage & AV
04 Speakers & sessions
05 Delegate journey

Fig. 01 of 07: the services of PurpleHat Events, drawn one at a time.

We compose experiences.

#PurpleHatEvents #ConferenceOrganiser #HyderabadEvents #EventProfs #EventManagement

## The film

- **0–1.7 s, hook:** "What a PCO / actually / does." in display type on white. The full stop is the blue dot: it drops in and lands as the full stop. Beneath it, the pen is already plotting the registration desk.
- **1.7–2.3 s:** the question lifts away. The full stop hops out of the sentence and lands on the arrival pad: it is the delegate.
- **01 Programme & abstracts (2.5 s):** the content line. Abstracts drop into a hopper on half beats, ride a belt under a review stamp (each press flashes blue) and hop into the programme board, three days by four sessions. The remaining slots snap in on 16ths.
- **02 Registration & badging (4.5 s):** the people line. The delegate rolls to the desk, the badge printer stamps, a badge slides out, and the gate lifts.
- **03 Hall, stage & AV (6.5 s):** the plenary. Stage, screen, truss with three lamps, PA stacks and the FOH desk. The other delegates (hollow rings) fill the rows on 16ths. Ours rolls down the aisle and hops into its seat on the beat. The screen scans on, and the lamps find the room.
- **04 Speakers & sessions (9 s):** a session leaves the programme board along its rail to the ready room. The speaker hops to the lectern, the lamps follow, and the slide builds on the screen.
- **05 Delegate journey (11 s):** pull back to the whole figure. A hotel and a lunch table plot in, and the delegate's own route is drawn as a blue dashed line: hotel → arrival → desk → gate → seat, then on to lunch.
- **12.75 s, signature:** the machine folds and the pen lifts, sweeping in toward the delegate's seat. The delegate is left alone on white, then hops into the PhE mark as the E dot (kit `EndCard`: master geometry, P and h dots on the beat). Last come "PurpleHat Events", "We compose experiences." and the URL. The completed card holds for about 2.7 s.

The idea is that two inputs meet in one room. Content (abstracts → programme → sessions) and people (arrival → badge → seat) are two lines of one machine, and the PCO runs both.

## Craft notes

- **Kernel:** the hairline isometric kernel is imported from `mediums/isometric/iso.ts` (camera, rounded hull solids, one crease line, paper-filled plates painted back to front, partial-polyline plotting). The line hierarchy is the same as the medium film: violet 2 px silhouettes, 48% violet creases, a dash-dot centre line on the aisle, and dashed lamp beams.
- **Guest dot:** RG = 3.4 units, against the earlier isometric film's 12.75, so about a quarter to a third of its size. On screen it is 9 px as the full stop and about 12–20 px in the machine. It is the only blue dot. Other blue is stroke only, and only on the part in use at that moment: the stamp, the kiosk, the badge, the gate, the screen frame, the session sheet, the laptop and the lectern. The 05 route is a blue dashed line.
- **Figure labels:** the read-out is "FIG. 01 / 07" with "CONFERENCES & PCO", fixed in the same place for the whole figure. Every callout has the same anatomy: a leader from a ring on the part, a blue number label, an h3 title and one line of body. While labels are up, the drawing is kept inside a figure field (y 336–1226) so no line runs under type. Safe zones hold: no text above 220 or below 1500, with 90 px margins.
- **Ground:** White (per the calendar), with a faint static paper tooth (SVG turbulence multiplied at 12%). There are no gradients, glows or blur, and no violet ground.
- **Sound** (`weeks/w02/score.py`): the instruments and the −14 LUFS normaliser are imported from `mediums/isometric/score.py`, so the series shares one sound family. New here are a soft marimba arpeggio on 8ths over Dmaj7 · Bm7 · Gmaj7 · A6 (spec progression), a sine pad, a felted kick on 1, off-beat hats from 03, and paper foley. Foley is cut to the animation's own events: stop tick and thump, marble knocks on landing, paper drops, stamp presses, pitched tocks as abstracts slot in, the gate clack, seat-fill knocks per 16th, the seat landing, the screen scan, lamp relays and the fold cascade. The end card has music-box dot landings and a small bell. Measured at −14.0 LUFS integrated, peak −2.5 dBFS.

## Facts

There are no clients, numbers, venues or events in this film, only the generic services of a PCO. The callout copy follows `reels-2027/specs/w02.json`. The 02 and 05 lines were reworded slightly to match what the drawing shows: "through the gate without a queue", and "Stays, meals and the way in: the conference around the hall."

## To confirm before posting

- `purplehatevents.in` (the end-card URL) is still to be confirmed with the client.

## Files

- `reel.mp4` (with sound, 8.6 MB), `reel-silent.mp4`, `cover.png` (frame 46: the question over the plotted desk), `sheet.jpg` (12 stills).
- Source is in `purplehat/studio/src/purplehat/weeks/w02/`: `timeline.ts` (beat sheet and cues), `scene.ts` (the machine), `PheWeek02.tsx` (the film), `Root.tsx` and `entry.ts` (a dev root), `score.py`.
- The composition `PheWeek-02` is registered in `src/phe/PheRoot.tsx` through `<W02Compositions />`.

Rebuild (from `purplehat/studio`):

```bash
BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
node --no-warnings -e 'import("./src/purplehat/weeks/w02/timeline.ts").then(m=>console.log(JSON.stringify(m.cues())))' > /tmp/w02-cues.json
python3 src/purplehat/weeks/w02/score.py /tmp/w02-cues.json /tmp/w02.wav
npx remotion render src/phe/entry.ts PheWeek-02 /tmp/w02.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --crf=18
ffmpeg -i /tmp/w02.mp4 -i /tmp/w02.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart reel.mp4
```
