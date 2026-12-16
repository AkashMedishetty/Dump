---
id: motion-control-camera
title: Motion-control camera (MoCo) — repeatable robotic camera moves for product and racing shots
kind: technique
url: https://www.mrmoco.com/case-studies/category/motion-control/
demo: https://www.instagram.com/reel/DcuVT6Fh6Uk/
author: Generic technique; pro rigs by Mark Roberts Motion Control (MRMC, Nikon group), Kessler, XD Motion, Motorized Precision; reel by n.urked
license: n/a
license_notes: Hardware technique. Pro robots are rented with an operator; DIY rig designs on GitHub/GitLab carry their own licenses (check before reuse).
pin:
category: [motion-video, stage-production]
tags: [motion-control, camera-robot, product-shot, car-culture, high-speed, compositing, reels, physical-build]
stack: [camera robot arm or slider, stepper/servo motors, GRBL/Arduino or MRMC Flair, high-speed camera]
runs_in: []
fit: [reels-content, client-pitches, event-stages]
aliases: [MoCo, motion control rig, robotic camera, Bolt cinebot, camera robot arm, high-speed robot shot, robot whip pan]
hook: A camera on a programmable robot repeats the exact same fast move every take — the trick behind hyper-clean car and product reels, multi-pass composites and impossible whip-pans.
source: n.urked (Instagram)
source_ref: https://www.instagram.com/reel/DcuVT6Fh6Uk/
image:
thumb:
added: 2026-12-16
status: inbox
related: [rc-racing-experience, launch-reveal-mechanics, event-opening-motion-intro, shadowbox-frame-working-cars]
---

## What it is

Motion control ("MoCo") means the camera is moved by motors that follow a programmed path, so the move can be played back identically as many times as needed, at any speed. The saved reel is a racing-themed motion-control shot (caption hashtags: race, motioncontrol); the caption has no credits. The look — a camera whipping around a speeding (often scale-model or static) car with perfect framing — is what high-speed camera robots are built for.

## How it works

**Why repeatability matters**
- **Multi-pass compositing:** shoot the same move several times — clean plate, car pass, light pass, smoke/water pass — and stack them in After Effects/Nuke with no tracking.
- **Speed tricks:** the robot runs the move in sync with a high-speed camera (1,000 fps Phantom) so a 0.5 s whip becomes a smooth slow-motion arc; or it runs slowly for a long exposure / miniature and is sped up in post.
- **Miniatures that look full-size:** with die-cast or 1:10 RC cars, a low, fast, repeatable lens move plus motion blur sells scale.

**Pro rigs (rent with operator)**
- MRMC (Nikon group): Bolt High-Speed Cinebot, Bolt Jr+, Bolt X, Cinebot Mini; Flair software. Rental benchmark: a Paris rental listing quotes about €3,400/day (ex-VAT) for a Bolt Jr; European rental houses list the full Bolt around €4,000. No India day rates were found online; ask Indian camera rental houses for a quote.
- Kessler CineShooter (app-driven, kOS software), XD Motion ARCAM (6-axis arm; IO.BOT controls up to 16 robots), Motorized Precision (several arm sizes).
- A pro shoot day typically = robot + track + operator + programmer + high-speed camera; budget a prep day to program moves.

**DIY / mid-range (for tabletop, die-cast, product)**
- Motorised slider + pan/tilt head driven by steppers: Arduino Uno + GRBL shield reading G-code (Andreas Epp's 4-axis rig, Andy's open-source rig on GitLab per PetaPixel 2021), isaac879/Pan-Tilt-Mount (GitHub), ESP32 Wi-Fi sliders, Adafruit 2-axis slider guide, OpenMoco for time-lapse/MoCo electronics.
- Commercial mid-range: Edelkrone (SliderPLUS + HeadPLUS with keyposes), Rhino Arc II, Syrp/Genie — repeatable keyframed moves (prices not checked; roughly mid-five to low-six figures in rupees).
- Cheapest robot option: a used 6-axis cobot (UR/Elite/Dobot) with a camera plate — repeatable but slow; good for product turnarounds, not whip-pans.

**Shot recipe for a "racing" MoCo look with scale cars**
1. Build a 1–2 m tabletop track section (printed asphalt, kerbs) with a die-cast or RC car.
2. Program a low move: start tight on the wheel, arc 90° to a front 3/4 as the car "passes".
3. Pass 1: car pushed on a hidden rod/rail; pass 2: clean plate; pass 3: practical light streaks (LED wand); pass 4: haze.
4. Composite, add motion blur and camera shake, grade, sound design (engine + whoosh).

## Ideas for us

- **Car-launch reel (reels-content, client-pitches):** for automotive clients, a 15 s MoCo teaser of the 1:18 model of their car on a branded diorama track, delivered before the launch event — far cheaper than shooting the real car with a Bolt.
- **Installation hero shots:** repeat the same slow sweep across Living Floor or Mural Wall with the content changing each pass, then cut between passes on beats — a "same move, different world" reel.
- **Rent-a-Bolt pitch (event-stages):** for a premium launch, propose a live camera robot at the reveal: the robot does a programmed whip to the product exactly on the music hit, feeding the LED wall (MRMC robots are used live in sports and broadcast).
- **DIY slider for our studio:** a GRBL/Edelkrone-style 2–3 axis slider gives repeatable passes for tabletop merch shots (LED posters, shadowbox frames, parking dioramas).

## Notes

- Status `inbox`: searched 2026-12-16. The reel creator and the "skypeck" hashtag could not be identified (no matching company found). Pro rig names/rates come from search results (MRMC/Nikon pages, rental listings, newsshooter, CineD); the pages themselves could not be opened here (hosts blocked), and GitHub API access to the DIY repos was not available in this session, so no pins/licenses recorded.
- Safety: industrial robot arms at speed are dangerous — pro operators fence the work cell; never put guests in the robot's reach at an event.
