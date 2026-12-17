# Walkie-Talkie Decoder (PheHook-walkie-decoder)

**Service:** event management and production (on-ground crew and show calling)
**Format:** 1080x1920, 30 fps, 18.0 s (540 frames). Fully code-made in Remotion with the PhE kit. Original sound made in code, mastered to -14 LUFS (true peak about -1.9 dBTP after AAC).

## Concept
Subtitles for crew radio. What was said (violet) against what it actually means (Electric Blue, with a blue strike through the radio line).

## Hook (0.0-1.3 s)
Frame 0 is a static burst with "Copy that." already filling the frame and glitch-sliced. It snaps clean, then the subtitle "(it is absolutely not copied)" snaps in, and the decoder's blue pen strikes "Copy that." out. cover.png is frame 32.

## Beats
- 1.3-8.6 s: five decoded lines. Each cut lands on a radio roger beep with a one-frame static key-up, a whip move and a small camera roll. The walkie icon pulses, the antenna arcs fire and the waveform comes alive on every transmission. Hats subdivide each line, so the beat speeds up as the cuts get shorter. Each translation has its own small gag:
  - "We're good." becomes "We are not good.", with "not" landing last.
  - "Two minutes." becomes "Eleven minutes.", with "Eleven" landing last.
  - "Holding." becomes "Panicking quietly.", and the translation trembles.
  - "Can someone check the green room?" becomes "The speaker has vanished.", and "vanished." shrinks to nothing.
  - "Small change in the run of show." becomes "Everything has moved.", and the words fly in from the wrong places.
- 8.6-10.7 s: "Doors in five." The pen starts to strike it, then backs off. The translation reads "Doors in five." and the walkie shrugs "(that one's true)". Then a hard beat of silence.
- 10.7-13.4 s: whoosh and impact as the camera pushes into the radio. A hand grabs it, and a speed-ramped dolly out reveals the crew member at the edge of a lit ballroom of calm, smiling delegates. The radio still chirps, small and far away. A warm pad swells. "They never hear the radio. That's the job."
- 13.6-18.0 s: the room drops away. The walkie's LED (the one blue dot) leaps out and becomes the E dot of the logo. The end card reads "We compose experiences." and holds for 2.5 s.

## Caption
Crew radio, with subtitles.
Every show runs on a channel the room never hears. "We're good." "Two minutes." "Holding." The guests just see a calm, beautiful evening. That's the job.
Tag the crew member who says "copy that" the most.

#EventProfs #EventProduction #CrewLife #ShowCalling #PurpleHatEvents

## Notes
- No real clients, numbers or other brands' marks appear. The radio chatter is synthesised gibberish, not real speech.
- The reel runs 18 s rather than the brief's 16 s, because the kit requires a 2.5 s hold on the finished end card.
- The URL on the end card (purplehatevents.in) still needs to be confirmed with the client, as the kit notes.
- Source: studio/src/purplehat/hooks/walkie-decoder/ (timeline.json, WalkieDecoder.tsx, world.tsx, score.py). Audio: studio/public/phe/hooks/walkie-decoder/walkie-decoder.wav.
