# PheHook-speaker-overtime: "20 Minutes, They Said"

18.2 s, 1080 x 1920, 30 fps, 100 bpm. Made entirely in code with Remotion and the PhE kit. There is no filmed footage, and the sound is original, synthesised by `score.py`.
Service: Conference management & PCO (session and programme management).

## Concept

The speaker's timer hits zero and keeps going into negative numbers, while the session chair's cue cards get more and more desperate. Then the programme board reshuffles the afternoon around the overrun, and lunch still lands at 1:00. It makes the point that we plan for the speaker who doesn't stop.

## Hook (first second)

A huge timer reads "0:01", the camera slams back, and it ticks to "0:00" with a buzzer. The ground flickers to alarm blue twice, then the minus sign shoves in on one ominous tick: **"−0:01"**. The cover is this frame.

## Beats

| s | Picture | Sound |
|---|---|---|
| 0.0–1.2 | Timer 0:01 → 0:00 → blue flicker → "−0:01". The blue ground then collapses into a corner chip that keeps counting. | Slam, zero buzzer, flicker zaps, one ominous tick with a sub drop |
| 1.2–3.0 | "Speaker was given **20** minutes." The 20 is struck through in blue. | Clock tick-tock, pizzicato ostinato, impact, marker swipe |
| 3.0–7.0 | Cue cards slap in, held up by the chair's thumb, and the camera pushes in on every slap: "2 MIN (whenever you're ready)" → "WRAP UP" → "PLEASE" → "WE ARE BEGGING" (scrawled) → "LUNCH IS GETTING COLD" (bowl icon). | Paper slap and thump on each card, a rising stab each time, the groove thickening |
| 7.0–9.0 | Speed ramp: the chip's digits blur and race to **−8:12**, the steam dies away (lunch is now cold), then a slam. | Riser, clock ticks accelerating, slam |
| 9.0–10.0 | Hard silence. "…and one final point." Then a single bass hit, and the chip ticks to −8:13. | Digital silence, one bass hit |
| 10.0–12.3 | Whip pan to a split-flap programme board. Q&A trims 20M → 12M and starts at 11:48. Panel and tea swap places (12:00 / 12:45). The LUNCH 1:00 row rattles but holds, gets ringed, and is pinned by the blue dot. "Keynote ran 8:12 over." → "Lunch: still 1:00 PM." | F-major groove returns, a clack on every flap (70), a pin pop with the brand rebounds |
| 12.3–14.5 | "We plan for the speaker who doesn't stop." The pin dot hops in as the full stop. | An impact per line, the hop |
| 14.5–18.2 | End card: "Conferences & PCO" over the PhE lockup. The full stop becomes the E dot, followed by "We compose experiences." and the URL. | Fmaj9 resolve, three dot pops, bell |

The programme maths works: 11:48 + 12 = 12:00, + 45 = 12:45, + 15 = 1:00.

## Caption

We gave the keynote 20 minutes. The keynote had other plans. 🕐

Cue cards ran out of politeness around minute 24. The programme didn't flinch: Q&A trimmed, tea moved, lunch still at 1:00 PM.

That's session management. We plan for the speaker who doesn't stop.

Tag the colleague who has *one final point*.

#ConferenceManagement #PCO #EventPlanning #AcademicConferences #PurpleHatEvents

## Craft notes / deviations

- **Red → alarm blue.** The concept asked for the timer to flick red. The PhE kit's palette has no red (flat violet, blue and warm white only), so the alarm is the kit's sanctioned brief Electric Blue ground moment instead: two flickers, then solid blue. That blue then collapses into the corner timer chip as a match cut.
- **Length is 18.2 s, not 17 s.** The kit requires the end card to hold for at least 2.5 s after it settles, and the payoff line needs about 1.3 s of clean read time. Both are met.
- The event is invented ("Demo Conference 2027"). No real clients, numbers or other brands' logos are used.
- The only blue dot is the through-line: the pin on LUNCH, then the full stop, then the E dot.
- The chair's thumb uses the same flat skin tones as PheHook-delegate-hi.
- Loudness is −14.1 LUFS integrated with a −1.3 dBTP peak. The silence from 9.0 to 9.6 s is true digital silence.
- Safe zones: key text stays out of the top 220, the bottom 420 and the 90 px sides. The exceptions are the cards briefly overscaling during the push and ramp, and the corner chip, which sits at y 240.

## Files

- Source: `purplehat/studio/src/purplehat/hooks/speaker-overtime/` (`SpeakerOvertime.tsx`, `Cards.tsx`, `Board.tsx`, `timeline.json`, `score.py`, `score.wav`, `render.sh`)
- Rebuild: `bash src/purplehat/hooks/speaker-overtime/render.sh` (run from `purplehat/studio`)
