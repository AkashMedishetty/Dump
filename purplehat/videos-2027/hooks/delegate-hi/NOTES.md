# PheHook-delegate-hi: "A delegate just typed hi"

14 s, 1080 x 1920, 30 fps, 120 bpm (15 frames a beat). Remotion composition `PheHook-delegate-hi` (src/phe/PheRoot.tsx). Source is in `studio/src/purplehat/hooks/delegate-hi/`.

## The idea

The smallest possible input gets the whole event back. A delegate types two letters, and the badge, the map, the agenda, the live poll and the certificate all arrive in the same chat. Setup: "hi". Payoff: "No app. No queue. Just WhatsApp."

**The through-line is the blue dot.** It starts as the send button the thumb presses. It comes back as the stamp that slams onto the certificate. When the camera pulls out it stays on screen, becomes the full stop of every payoff line, and finally hops into the logo as the E dot. That gives us one accent dot for the whole film, which is also the brand rule.

## The hook (0–1 s)

The first frame already reads as a complete thought. The huge violet line "A delegate just typed" sits over an "h" in a chat bubble. Below it, an extreme macro shows a thumb on the keyboard with the "h" key balloon popped up. On frame 7 the thumb hits "i" and the headline types its own last letter. On beat 1 the thumb presses the blue send button. The headline's "hi" bubble flies down into the phone and becomes the sent message, a type-to-UI match cut. At the same moment the macro window opens to full frame, pushes the headline out, and the camera pulls back to the chat.

The cover (`cover.png`) is frame 9: "hi" typed, the "i" balloon up, and the thumb on its way to send.

## Beat map (frame = beat x 15)

| Time | Frame / beat | Picture | Sound |
|---|---|---|---|
| 0.00 | 0 / 0 | Hook frame, thumb on "h" | Kick + sub hit, key tap |
| 0.23 | 7 / 8th | "i" typed (balloon + headline) | Key tap, small bubble pop |
| 0.50 | 15 / 1 | Send pressed, blue ring, "hi" flies, window opens, camera pulls out | Suck-in, SEND pop, whoosh, 16th hat fill |
| 1.00 | 30 / 2 | 01 Badge + QR lands (sticker "01 Your badge + QR") | Groove starts; message pop; QR build ticks |
| 1.50 | 45 / 3 | Punch-in on the QR, viewfinder, scan line | Scan beep |
| 2.00 | 60 / 4 | "Checked in" chip | Two-note chime |
| 2.50 | 75 / 5 | 02 Hall map lands, walls draw on | Pop, pencil hush |
| 3.00 | 90 / 6 | Punch-in: "You are here" pin drops and bounces twice | Pin landing + two rebounds |
| 3.50 | 105 / 7 | Camera pans along the dotted route to Hall B | Route ticks |
| 4.00 | 120 / 8 | 03 Today's sessions lands | Pop, row ticks |
| 4.50 | 135 / 9 | Push to the 11:00 row: LIVE chip | Pop |
| 5.00 | 150 / 10 | Punch on the "Remind me" capsule toggle, which switches on | Toggle click |
| 5.50 | 165 / 11 | 04 Live poll lands; slow dolly while votes arrive (bars animate) | Vote ticks rising in pitch |
| 6.00 | 180 / 12 | "Sustainable venues" overtakes | Whoosh |
| 6.50 | 195 / 13 | The delegate's own vote checks | Pop + chime |
| 7.00 | 210 / 14 | 05 Certificate (PDF card) lands | Paper swish, pop |
| 7.50 | 225 / 15 | The blue stamp slams down, camera shake | THUD + sub; riser starts |
| 8.00 | 240 / 16 | Slow push into the stamp | Snare roll 8ths, 16ths, 32nds |
| 8.50 | 255 / 17 | Speed-ramp pull-out: slow off the mark, then a violent rush (motion blur) | Big whoosh |
| 8.77 | 263–268 | The phone is flung out of frame; the dot stays and hops | 5 frames of silence |
| 9.00 | 270 / 18 | DROP: "No app." The dot lands as its full stop | Sub boom, crash, kick, impact |
| 9.50 | 285 / 19 | "No queue." pushes "No app." out | Impact |
| 10.00 | 300 / 20 | "Just WhatsApp." | Impact; heavier groove |
| 11.00 | 330 / 22 | Type exits through its masks | Reverse swell |
| 11.50 | 345 / 23 | End card: "WhatsApp event setups", the mark draws on | Resolve to Cmaj9, kick, soft crash |
| 11.73 / 11.87 / 12.00 | 352 / 356 / 360 | P, h and E dots land; E is the hero dot from "WhatsApp." | Three pitched pops with soft rebounds, bell |
| 12.7–14.0 | to 420 | Hold: tagline "We compose experiences." + URL | Pad tail, fade |

## Craft notes

- **Camera:** a world camera with authored keyframes (push, punch-in, pan, whip, roll), handheld drift, and a shake on impacts. Directional motion blur is sampled from the camera's screen velocity over a 180-degree shutter and only switches on above a speed threshold. Chat scrolling gets its own vertical blur.
- **Pops:** each message springs out from its tail with overshoot, timed to peak on the beat.
- **Kinetic labels:** violet capsule stickers ("01 Your badge + QR", and so on) sit on the Warm White under the phone, inside the safe zone.
- **Palette:** Warm White ground, Violet type, Night Ink phone and one Electric Blue dot. There are no gradients or glows, and the ground is never violet. Inside the phone screen the chat uses its own neutral, green-tinted UI colours.
- **Chat UI:** drawn from scratch. It uses no WhatsApp logo, icons, wallpaper or assets, and "WhatsApp" appears only as a descriptive word.
- **Content:** the event "Demo Conference 2027", the delegate "Aarav Mehta" of "Northwind Labs", and every room, time and ID are made up.
- **Safe zones:** all key text sits between 220 px from the top and 420 px from the bottom, with 90 px side margins.
- **Sound:** `score.py` synthesises everything (numpy/scipy, no samples) from `timeline.json`, the same file the picture reads. It runs a kick side-chain on the music bus. Master: -14.1 LUFS integrated, -1.3 dBTP in reel.mp4 (AAC).

## Caption

A delegate typed "hi". The event answered with a badge and QR, a live hall map, today's sessions, a live poll and a certificate, all in the same chat. No app to download, no queue at the desk. We set up WhatsApp journeys for conferences and events.

We compose experiences.

#EventTech #WhatsAppForEvents #ConferenceExperience #EventProfs #PurpleHatEvents

## Files

- `reel.mp4`: with sound, 6.5 MB.
- `reel-silent.mp4`: the same picture with no audio track.
- `cover.png`: frame 9, the hook frame, rendered without motion blur.
- `sheet.jpg`: 12 stills with timecodes.

## Open points

- The end card holds its finished state for about 1.3 s (it settles around frame 380). The kit asks for 2.5 s, but the brief puts the end card at 11.5–14 s, so the full hold doesn't fit.
- The URL `purplehatevents.in` comes from the kit and is still marked "to confirm" there.
- Check with the client that using the word "WhatsApp" descriptively is fine for paid placement.
