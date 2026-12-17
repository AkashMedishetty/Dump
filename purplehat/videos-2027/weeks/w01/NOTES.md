# W01 · 2027. Standby... GO. (Moments · New Year)

PhE 2027 reel, week 1 (Fri 1 Jan 2027) · 16.0 s · 1080x1920 · 30 fps · 120 bpm · four-ink riso print

## Caption

Standby... GO. 2027 starts the way every show does: on a call.

Here's to a year of rooms worth gathering in. Happy New Year from PurpleHat Events, Hyderabad.

Follow for a new cue every Friday.

#PurpleHatEvents #HyderabadEvents #EventProfs #HappyNewYear2027 #Risograph

## The film

A riso gig-poster run, printed live in four inks (cool grey, Violet, Electric Blue, Night Ink) on warm stock. The cuts are sheets coming off the press on the beat. Each sheet lands slightly askew on the stack, and the last one lands square.

| t (s) | Sheet | Picture | Sound |
|---|---|---|---|
| 0.0–2.5 | Standby | The poster prints as you watch: the violet drum passes over "Stand / by" and the flat grey disc of a cue lamp. The cue light (the one blue dot, top right of the header) blinks twice, then stays on. | Room tone, a soft sub pulse, two cue ticks, the roller |
| 2.5 / 3.0 / 3.5 | 3 · 2 · 1 | One sheet a beat. Each huge figure has a different overprint (violet over a grey halftone shadow; grey with paper pinstripes over violet; violet over grey). The light stays on. | Paper slide and a ka-chunk; a rising mallet (A, B, C#) |
| 4.0–5.0 | GO | On the cue the blue drum floods the sheet down to the trim. GO is the paper left unprinted. | Cue tone, kick, D major stab, low "fwump" |
| 5.0–9.5 | 2027 | The cue dot drops in. Each touch-down on the beat stamps one figure of 2 0 / 2 7 (violet, grey halftone shadow, a little ink gain on impact). "Fifty-two Fridays. / Every one called" prints, and the dot hops in to be its full stop. | Four stamps D-F#-A-D, groove (kick, shaker, plucked bass, marimba 8ths, vibes D / Bm7 / Gmaj7) |
| 9.5–16.0 | Poster | The drums swing from heavy misregistration into register (they lock at 10.6 s) as the PhE mark draws. Its three dots land on the beat, then "PurpleHat Events", "We compose experiences." and purplehatevents.in. Header: "Happy New Year · 2027". 3.4 s hold. | Spin-up and latch, three pitched pops with the brand's two soft rebounds, Asus4 to Dmaj9 vibes, bell |

## Brand checks

- Grounds: warm paper only. The one Electric Blue moment is the 1 s GO flood, which is printed ink with mottle and drum streaks, not a digital fill. There is no violet ground and no gradients, glows, blur or 3D. All texture comes from the press: halftone, misregistration, ink mottle, fibre voids and drum specks.
- One accent dot per composition: the cue light, then the cue dot, then the logo's own three dots.
- Logo: master geometry via `drawCanvas` from `src/phe/brand/phe-logo.js` and `drawDropPose`, with uniform scale only. Strokes and wordmark are separated onto the violet drum and dots onto the blue drum. It is in perfect register before the dots land.
- Type: DM Sans 500 (the Satoshi stand-in). Headlines use tight tracking; labels are caps with wide tracking.
- Safe zones: all text sits between y 240 and 1500, inside x 90–990. Only the printer's marks, the grey disc and the blue flood bleed.
- Facts: only the date (Friday 1 January 2027, the post date), "Fifty-two Fridays" (the 52-week calendar) and the city. No clients or numbers are invented. The URL purplehatevents.in is **still to confirm**.
- Sound: original, synthesised in numpy (`score.py`). −14.0 LUFS integrated, true peak −3.6 dBTP. Every hit is placed from `timeline.json`, the same file the picture reads.

## Technique and sources

- The press is imported unchanged from the riso medium (`studio/src/purplehat/mediums/riso/press.ts`). It simulates each pixel per frame: drum masters, AM halftone at each drum's angle, multiply overprint, misregistration, mottle and paper. The film's sheets, compositor, feed and score are new, in `studio/src/purplehat/weeks/w01/`.
- Library references: `entries/animation-pipeline-riso.md` (the idea of a riso simulation where "light is paper"; the repo has no licence, so nothing was copied) and `entries/gbro-collage-broll.md` (the stop-motion idea of pieces locking in rather than fading).

## Files

- `reel.mp4`: with sound, 12.3 MB, H.264 2-pass with tune grain, AAC 192k
- `reel-silent.mp4`: picture only
- `cover.png`: frame 262 (2027 with both lines and the full-stop dot). Its title area sits inside the centre 1080x1440.
- `sheet.jpg`: 12 stills, one at each beat section

Rebuild (from `purplehat/studio`):

```bash
python3 src/purplehat/weeks/w01/score.py            # writes src/purplehat/weeks/w01/score.wav (-14 LUFS)
BX=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render src/phe/entry.ts PheWeek-01 out.mp4 --browser-executable=$BX --concurrency=2 --codec=h264 --audio-codec=aac
node src/purplehat/weeks/w01/stills.mjs <outdir> 40 168 470    # QA stills (muted)
```

The composition `PheWeek-01` is registered in `src/phe/PheRoot.tsx`.
