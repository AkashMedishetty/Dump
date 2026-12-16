# Open: touch-cube launch trigger

**A launch gimmick PurpleHat can rent out.** VIPs place their palms on a glowing cube on stage. Light runs down the cube's edges, along the floor and into the LED wall. When every palm is down, the cube counts down 3·2·1 in step with the lighting desk and lasers. Then the cube on the screen **unfolds flat and opens onto the reveal**: the client's mark, or their launch film.

The piece has four parts:
- a physical cube: firmware, wiring and BOM;
- a show-screen build to the production standard;
- a zero-dependency show bridge that turns the moment into lighting, laser, media and DMX cues;
- a software simulator of the cube, for rehearsals and pitches.

There is also a TouchDesigner kit for shows that run on TD.

## Experience design

**Concept.** Two vendor reels show this gimmick: a cube on stage that you touch, and LED chases that run from it to the screen and fire the brand content. PurpleHat's version uses one visual idea: *the cube is the box the launch comes in*. On screen, a drawn twin of the real cube stands on a floor of LED pixels. Palms light its pads. When the count reaches zero, the box opens: its six faces unfold into a flat net, the camera rises to look straight down, and the net slides away to reveal what was inside.

**Target output and venue.** The main LED wall or projection at 1920×1080. Use the panel's Custom output for any LED processor pixel map, such as 3840×1080 or 5760×1080, and it recomposes. The physical cube stands centre stage on a 450 mm plinth, about 1 m tall in total. A floor LED run goes from the cube to the foot of the wall, so the energy visibly travels from the hands to the screen.

| Phase | On the wall | On the cube | Cues |
|---|---|---|---|
| **Attract** (standby, loops forever) | The cube turns slowly above a floor of LED pixels, a single light chases its edges, and a few pixels shimmer. Event title top-left, prompt *Place your palms on the cube*. | Edges breathe at 6–22 %, one comet circles the frame, and the pad rings rotate a single violet dot. | `attract` |
| **Engage** (palms land) | The cube settles to a three-quarter view. Each palm fills its pad and sends ripples across the top face. Light runs from the pad down the nearest edge and out across the floor matrix. The four vertical edges fill bottom-up as more palms join (*2 of 4 palms*). With every pad held, the top edge loop closes (*Hold still*). | Pad rings go full warm white with a rotating ripple. The vertical edges fill, and comets leave along the floor run toward the wall. | `first-palm`, `palm`, `all-palms` |
| **Payoff** (count, GO, reveal) | The cube steps back, and large numerals 3·2·1 take the upper frame. Each beat sends a square pulse through the floor matrix and a fan of chases outward. At GO the cube unfolds flat while the camera rises to top-down. The six faces flash in sequence like LED panels, then the net expands away and the mark wipes open from the centre. *Now open* and the brand line follow. | Count: every edge flashes per beat, and the floor run fills toward the wall. GO: a double strobe, six comets race to the screen, and the dry GO contact closes for 500 ms (ARM key on). | `count3`, `count2`, `count1`, `go`, `reveal` |
| **Reset** | After *Hold reveal* (or the operator presses R), the net folds back into the cube and the scene returns to Attract. | Fades back to attract. | `reset` |

**Art direction.**
- **Colour:** the PhE theme only. A projection-safe black ground (#07060A), warm white ink (#F4F1EB) for every line, dot and numeral, and flat face shading at 3–9 % ink. There are no gradients, glows or violet grounds. The only blue is the prompt dot, plus the mark's own three dots at the reveal.
- **Type:** DM Sans. Numerals are 600 weight at 42 % of output height, which reads from the back of a ballroom.
- **Motion:** authored eases. A critically damped yaw settle, an inOutCubic unfold with the top face lagging its hinge face by a quarter, and staggered face flashes.
- **Sound** (Tone.js, optional): a pluck per palm in E major, a membrane hit plus a falling bell per count, and a low hit, bell arpeggio and pad chord at GO. In a real show the house PA plays the music cue from the desk, so the piece's audio is for pitches and rehearsals.
- **Client themes:** a client theme JSON swaps colours, font, logo and copy. A theme without a logo reveals the event name as a title.

## Run

```bash
cd prototypes && python3 -m http.server                      # http://localhost:8000/touch-cube-launch-trigger/
#   ?demo=1  synthetic VIPs place their palms (pitch mode)   ?theme=gallery | ../_kit/themes/example-client.json
#   ?output=3840x1080  LED processor pixel map
# cube simulator (rehearse without hardware; same browser = linked automatically):
#   http://localhost:8000/touch-cube-launch-trigger/sim.html   (?pads=4&count=3&step=1&bridge=ws://host:8790/ws)
node bridge/show-bridge.mjs [--dry]                          # Ethernet cube + lighting/laser/media cues (Node ≥ 18)
node _tools/check.mjs touch-cube-launch-trigger 5000 demo=1  # no console errors
node _tools/capture.mjs touch-cube-launch-trigger            # showcase.mp4, poster.jpg, preview.png
```

## Controls

- **Real cube:** palms on the pads. The show screen accepts pads from three transports at once:
  - USB serial (Chrome/Edge Web Serial, *Connect cube (USB)…* once; it reconnects automatically after that);
  - the show bridge (the Ethernet cube over OSC);
  - the simulator tab.
- **Keys (operator):**
  - **1–6** hold a pad;
  - **Space** GO now (the backup trigger if the sensor fails);
  - **R** reset to standby;
  - **A** arm or disarm;
  - **C** panel;
  - **F** fullscreen.
- **Touch or mouse:** each finger is a palm (for a touchscreen kiosk version or a pitch laptop).
- **Remote:** the stage manager's QLab or desk sends OSC `/show/go`, `/show/reset` or `/show/arm 0|1` to the bridge.
- **Operator panel (C):**
  - Kit sections: output and pixel map, corner pin, theme, idle, volume.
  - **Cube:** pads (1–6), *Armed*, hold time, bridge URL, connect USB, open simulator, GO, reset.
  - **Show:** count from, count interval (lock it to the music tempo), hold reveal (0 = until reset), reveal film URL.
  - **Look:** chases per palm, idle shimmer, idle rotation.
  - The status line shows fps, state, palms, armed state and the cube link (usb, bridge, simulator, firmware).

**Launch-night workflow:**
1. Disarm (A) before doors. Guests can touch the cube for photos and it lights up, but nothing fires.
2. On the MC's cue, arm.
3. The VIPs place their palms, hold for 1 s, and the count runs.
4. The bridge fires the desk, laser and DMX cues on each beat. The media server gets `reveal` and rolls the film, or the piece plays it with *Reveal film*.
5. Keep *Hold reveal* at 0 so the reveal stays up until the show caller resets.

## Hardware

- **Wiring:** [`hardware/wiring.svg`](hardware/wiring.svg).
- **BOM and build notes:** [`hardware/BOM.md`](hardware/BOM.md). Parts cost about €690.
- **Firmware:** [`firmware/cube_trigger/`](firmware/cube_trigger/), for ESP32 + LAN8720 (WT32-ETH01 or Olimex ESP32-POE). It reads 4 palm pads through an MPR121 (raw registers, no library), drives three LED outputs with FastLED (MIT), and talks USB serial and OSC/UDP. The LED patterns are a line-for-line port of [`cube-core.js`](cube-core.js), which the simulator runs. **Standalone fallback:** if the show PC goes silent for 5 s, the cube judges the hold, counts down and fires the GO contact itself.

**Protocol** (serial 115200 or OSC, same meaning):

| | Serial | OSC |
|---|---|---|
| cube → host | `HELLO fw pads` · `PAD i 0/1` · `HB ms mask` | `/cube/hello s i` · `/cube/pad i i` · `/cube/hb i i` · `/cube/go` (standalone) |
| host → cube | `STATE NAME [n]` · `PING` | `/cube/state s [i]` · `/cube/ping` |

States: `STANDBY ATTRACT ENGAGE HOLD COUNT GO REVEAL RESET`. The screen re-sends its state at 1 Hz as a heartbeat.

## Venue setup

- **Display:** the client's LED wall, through its processor (HDMI or DP from the show PC), or a 10k+ lumen projector for a gauze or screen reveal. Set Output → Custom to the processor's canvas. Keystone with corner pin if projecting.
- **Show PC:** any recent laptop with Chrome or Edge in kiosk mode (`--kiosk --autoplay-policy=no-user-gesture-required`). It serves `prototypes/` locally and runs `node bridge/show-bridge.mjs`. The piece is 2D canvas only, and adaptive quality protects 60 fps.
- **Network:** one show VLAN (10.0.0.0/24):

  | Device | Address |
  |---|---|
  | cube | 10.0.0.50 |
  | show PC | 10.0.0.10 |
  | lighting desk | 10.0.0.20 |
  | media | 10.0.0.30 |
  | laser | 10.0.0.40 |

  Edit `bridge/config.json` for the venue's IPs and the desk's cue syntax.
- **Cube placement:** centre stage, about 2 m downstage of the wall. The floor run comes off the plinth's stage-right side and ends at the foot of the wall. Light the cube with a tight special. The opal acrylic reads well on camera.
- **Install and calibration:**
  1. Power the cube and check `/cube/hello` in the bridge log.
  2. Open the piece and press C. Set the output, the bridge URL (`ws://10.0.0.10:8790/ws`) and Pads.
  3. Touch each pad and check that the panel status counts it. Tune `TOUCH_TH` if sleeves trigger it.
  4. Run `node bridge/show-bridge.mjs --dry` and walk the cue list with the LD.
  5. Rehearse twice with the real VIP count and the real music. Set the count interval to the music's tempo.
  6. Export the panel settings JSON.
- **Failure plan:**
  - Sensor dead: the operator presses Space, or the SM sends `/show/go`.
  - Show PC dead: the cube runs standalone and its GO contact fires the media server's or SFX's hardware trigger.
  - Network dead: switch the cube to the USB cable and click Connect cube (USB).

## Serves

- **Event stages:** product launches, inaugurations, award openers, conference keynotes. It is a re-usable rental asset: the same cube and firmware with a new client theme JSON each time.
- **Client pitches:** `showcase.mp4` plus `sim.html` show the full moment without hardware.
- **TouchDesigner shows:** see [`td/README.md`](td/README.md).
- **Collective Heartbeat:** "everyone's hands together starts the moment" is the same group trigger.

## Credits and licences

The idea comes from two vendor reels:
- **theexpbox** (Experiential Box), an interactive touch cube for launch events: *every touch triggers dynamic running LED lights that connect with the big screen*.
- **The Big G** (thebigg_my, Kota Kinabalu), a palm-activated LED cube with a laser countdown and synchronised stage lighting and sound (KKIMD 2026).

No code or design came from either vendor. All code here is original. FastLED (MIT) is the only firmware library. Tone.js (MIT) is vendored in `_lib/`. DM Sans is SIL OFL. The PhE mark is drawn from the brand geometry.
