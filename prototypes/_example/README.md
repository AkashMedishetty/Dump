# Gather — reference piece for `_kit`

A field of drifting dots, like a slow constellation, fills the wall. When someone steps in, the dots gather around them into a pill (the brand's "people" shape), and each hand holds a small circle of dots (the "places" shape). When two or more people stand in the space together, every dot sweeps left to right into the PhE mark. The line *People + places = experiences* appears for a moment, then the mark dissolves back into everyone's pills. Gather is the brand idea made physical: the mark only appears when people come together.

It is also the **reference implementation of the kit**: stage, clock, input (pose, pointer, mic, phone and synthetic), states, themes (PhE, gallery and client JSON: the mark is replaced by any client SVG), operator panel params, audio, UI, and the capture contract.

## Run

```bash
cd prototypes && python3 -m http.server     # http://localhost:8000/_example/
# ?demo=1 synthetic people · ?theme=gallery · ?theme=../_kit/themes/example-client.json · ?output=portrait
node _tools/check.mjs _example 5000 demo=1
node _tools/capture.mjs _example             # showcase.mp4, poster.jpg, preview.png
```

## Controls

- **Camera (pose):** each person is a pill and each raised hand a circle. Two or more people held for 0.6 s triggers the payoff.
- **Touch or mouse:** each touch is a person. Use two fingers for the payoff.
- **Phones (optional):** run `node _kit/relay/server.mjs` and enable "Phone controllers" in the panel.
- **Operator panel: C** (or triple-tap top-left).
  - Kit sections: output, input, calibration, theme, idle and volume.
  - Piece params: density, drift speed, constellation lines, accent share, mic shimmer (the dots swell with room sound).

## Venue setup

- **Display:** a 1920×1080 LED wall, or a 6,000+ lumen laser projector (short throw, 0.8:1, about 3 m image from 2.4 m). The dark background suits projection.
- **Camera:** a USB webcam (1080p30, wide FOV) centred under the image at 1.1 m, angled slightly up, with people 2–4 m away. Set the camera ROI in the panel (Calibration) so the active floor area fills the frame. Mirror stays on.
- **PC:** any laptop with a recent integrated or discrete GPU and Chrome in kiosk mode (`--kiosk --autoplay-policy=no-user-gesture-required`). The piece is 2D canvas only. Adaptive quality reduces the particle count if the frame rate drops.
- **Install:**
  1. Serve the `prototypes/` folder locally.
  2. Open the piece and press C.
  3. Set the corner pin (drag the handles), the camera ROI and the idle timeout. Turn on kiosk fullscreen.
  4. Export the settings JSON as a backup.

## Serves

The PurpleHat installations *living-swarm* and *collective-heartbeat* (a group-presence payoff), brand moments at PhE events, and client pitches. Swap in the client theme JSON, and their logo forms instead of the PhE mark.

## Credits

Original code. The PhE mark geometry comes from `purplehat/brand/logo-geom.js` and is used as data, not retraced. DM Sans is under the SIL OFL. Tone.js is MIT and MediaPipe Tasks is Apache-2.0, both vendored in `_lib/`.
