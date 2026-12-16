# TouchDesigner kit: touch-cube launch trigger

Use this kit when the show already runs on TouchDesigner, for example when TD drives the LED wall and the reveal content. TD then replaces both the web show screen and `bridge/show-bridge.mjs`. The cube firmware is unchanged: it speaks the same OSC and serial protocol to either one.

Files:
- `show_ext.py` — the show state machine as a TD extension (states, timings, heartbeat to the cube, cue firing).
- `cube_osc_callbacks.py` — OSC In DAT callbacks (Ethernet cube, plus `/show/go /show/reset /show/arm`).
- `cube_serial_callbacks.py` — Serial DAT callbacks (USB cube).
- `floor_matrix.glsl` — GLSL TOP: the LED floor matrix with its square pulse rings, in flat colour.

## Network (operator spec)

```
/project1
├── show                    Base COMP · Extension: ShowExt (show_ext.py), Promote Extension ON
│   ├── custom pars         Pads (Int, 4, 1..6) · Armed (Toggle, On) · Holdtime (Float, 1.0 s)
│   │                       Countfrom (Int, 3) · Countstep (Float, 1.0 s) · Revealhold (Float, 9 s; 0 = until Reset)
│   │                       Go (Pulse → op('show').Go()) · Reset (Pulse → op('show').Reset())
│   ├── oscin_cube          OSC In DAT · Network Port 9000 · Callbacks DAT = cube_osc_callbacks
│   ├── serial_cube         Serial DAT (optional) · 115200 · One Per Line · Callbacks = cube_serial_callbacks
│   ├── oscout_cube         OSC Out DAT · 10.0.0.50 : 9001
│   ├── oscout_lighting     OSC Out DAT · desk IP : port  (grandMA3 8000, Eos 8000, Chamsys 8000)
│   ├── oscout_laser        OSC Out DAT · Pangolin Beyond / laser QLab
│   ├── oscout_media        OSC Out DAT · media server (if TD isn't the media server)
│   ├── cues                Table DAT: name | target | address | args   (args split on "|")
│   ├── out_chop            Constant CHOP: state_id, count, open, reveal, held, hold_p
│   └── frame_exec          Execute DAT · onFrameStart: op('show').Frame()
├── visuals
│   ├── state_in            Select CHOP ← /project1/show/out_chop
│   ├── open_lag            Lag CHOP (0.85 s up, 1.0 s down) on `open` → drives unfold + camera
│   ├── rings               Script CHOP: on each count change / GO append (t0, speed, width, amp) → 8 slots
│   ├── floor               GLSL TOP · floor_matrix.glsl · 1920×1080 · uniforms below
│   ├── cube_geo            Geometry COMP: 6 Grid SOPs (1×1) as faces, transforms from open_lag (hinge rotate)
│   │                       · Line MAT for edges (width 2 px @1080) · Constant MAT faces (flat, ground +3–9 % ink)
│   ├── cam                 Camera COMP · pitch = lerp(23°, 90°, open) · dist = lerp(5.6, 6.7, open)
│   ├── render              Render TOP 1920×1080, 8× MSAA, no lights (flat)
│   ├── numerals            Text TOP · DM Sans 600 · 0.42 H · visible while state_id == 4 (COUNT)
│   ├── reveal              Movie File In TOP (client film) or logo SVG → Text/Shape TOP, wipe from centre
│   └── out                 Over TOP stack → Null → Window COMP to the LED processor
└── perform                 Window COMP (Perform mode, borderless, the LED wall's output)
```

## Floor GLSL uniforms

| Uniform | Type | Value |
|---|---|---|
| `uTime` | float | `absTime.seconds` |
| `uPitchPx` | float | LED pitch in output px. 30 at 1920×1080 for the top-down reveal; scale with output height. |
| `uDim` | float | 1 in attract and count, 0.28 behind the reveal (lag 1.2 s) |
| `uRings[8]` | vec4 array | (t0, speed px/s, width px, amp). Count: (t, 1400, 94, 0.85). GO: (t, 1030, 170, 1), (t+0.55, 790, 112, 0.7), (t+1.9, 1125, 131, 0.9) — main.js values × 187.5 px per world unit. |
| `uInk` / `uBg` | vec3 | Theme ink `#F4F1EB` and ground `#07060A` (PhE). Swap them for the client theme. |

## Cue table (same names as the web bridge)

| name | fires when | typical action |
|---|---|---|
| `attract` | back to idle | desk: house look (Seq 101 Cue 1) |
| `first-palm` | first palm on the cube | desk: tighten specials on the cube |
| `palm` | each palm | (optional) sound sting |
| `all-palms` | every pad held | desk: build, haze up |
| `count3` `count2` `count1` | each beat | desk cue + laser beam fan per count |
| `go` | zero | desk: blackout hit to reveal look · laser: GO effect · DMX relay ch 1 (confetti request) |
| `reveal` | 2.4 s after GO, once the cube has opened | media: start the client film |
| `reset` | operator reset or idle | desk: back to house |

## Parameter table

| Parameter | Default | Range | Note |
|---|---|---|---|
| Pads | 4 | 1–6 | Must match `PADS` in the firmware's `config.h`. |
| Armed | on | | Off = touches light the cube but can't trigger (use until the MC's cue) |
| Holdtime | 1.0 s | 0.2–4 | Everyone holds this long before the count. This leaves time for the photographers. |
| Countfrom | 3 | 0–10 | 0 = straight to GO |
| Countstep | 1.0 s | 0.5–2 | Lock it to the music tempo if the count is on beat (e.g. 0.923 s at 130 bpm × 2) |
| Revealhold | 9 s | 0–120 | 0 holds the reveal until Reset |

TouchDesigner can't run in this cloud session, so these files haven't been tested inside TD. The Python syntax is checked, and the logic is the same as the tested web build and simulator.
