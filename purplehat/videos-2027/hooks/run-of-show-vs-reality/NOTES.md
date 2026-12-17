# Run of Show vs. Reality

**PurpleHat Events hook reel.** 1080 x 1920, 30 fps, 18.7 s, 120 bpm. Made entirely in code: Remotion for the picture, numpy for the sound, mixed to -14 LUFS. No footage.
**Service:** Conference management & PCO (the end-to-end run of show).

## Concept

The screen is split in two. On the left is the printed run of show that delegates see. On the right is what the crew is dealing with at that same minute.

The schedule on the left is on screen and complete from frame 0, and it never changes a single character. A small "now" playhead steps down it on the kick. The right column stamps in line by line and then scrolls faster and faster. Then the divider wipes the right side off the screen. Only the calm schedule is left, and every time on it gets a blue tick.

**Payoff line:** "You only ever see this side." Its full stop is the reel's one blue dot. That dot hops into the PhE end card and becomes the E dot, followed by "We compose experiences."

## Hook (the first second)

- **0.0 s:** hard cut into the split screen with a punch-in. The headers read "RUN OF SHOW | REALITY", and "9:00 Keynote begins." is lit in violet.
- **0.17 s:** the right side slams in, in blue, with a typewriter clack and a shake: "9:00 Keynote speaker is in an auto on the flyover."
- **Cover:** `cover.png` is frame 50 of the hook. Both sides are on screen, with the auto on the flyover and the venue pin.

## Beats

| Time | What happens |
|---|---|
| 0-4 s | The auto crawls along the flyover and the venue pin pulses on the kick; a horn sounds. At 9:05 the chair stretches the opening remarks: three tally marks, "Anecdotes". |
| 4-8 s | Speed ramp. 9:18: the speaker runs in with a USB-C laptop for an HDMI projector. The plug spins, a "≠" appears, a buzz sounds, then an adapter snaps in on the beat. 10:12: the tea urns are a dashed ghost with an arrow to the vendor. |
| 8-10 s | The crisis stack. Lines land faster and faster with a flat tinted smear and a growing tremor, under a riser. The left column stays perfectly still. |
| 10.0 s | The scroll slams to a stop with "11:00 Panel starts. On time." level with the schedule's "11:00", and a blue line links the two. |
| 10.5 s | The divider sweeps right with a whoosh and erases the chaos. Silence follows. |
| 10.8-11.7 s | The schedule glides to the centre and every time is ticked in blue. A soft chime. |
| 11.9-14 s | "You only ever see this side." The blue full stop drops in. |
| 14-18.7 s | The full stop hops into the PhE end card as the E dot: "We compose experiences." (held 3 s). |

All events are generic. There are no clients, real events or brands, and no invented numbers.

## Caption

You see 9:00 "Keynote begins."
We see the keynote speaker in an auto on the flyover, a USB-C laptop meeting an HDMI projector, and tea urns still at the vendor.
That's the deal: the chaos stays on our side of the line. Your delegates only ever see the schedule, ticked off on time.
Conferences, PCO and the whole run of show, by PurpleHat Events. We compose experiences.

#EventProfs #ConferenceManagement #PCO #EventManagement #HyderabadEvents

## Files

- `reel.mp4`: final reel with sound, h264 + AAC, about 4.2 MB.
- `reel-silent.mp4`: the same picture with no audio track.
- `cover.png`: the hook frame (frame 50).
- `sheet.jpg`: 12 stills at frames 0, 8, 50, 100, 150, 215, 268, 300, 319, 350, 400 and 520.

**Source:** `purplehat/studio/src/purplehat/hooks/run-of-show-vs-reality/`

- `RunOfShow.tsx`: the composition, `PheHook-run-of-show-vs-reality`.
- `timeline.ts`: the beat sheet and the sound cues.
- `score.py`: the sound.
- `render.sh`: rebuilds everything here.

**To confirm before posting:** the end card URL `purplehatevents.in` (the kit still marks it "to confirm").
