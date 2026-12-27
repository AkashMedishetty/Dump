# GO LIVE: one logo, 16 seconds

A 9:16 logo film for PurpleHat Events, built on the grammar of [this reel](https://www.instagram.com/reel/DhcxsIGRHi7/) (THE VIRAL GARAGE, a Netflix concept film). It borrows the structure and pacing only: every frame, sound and line of code here is ours. 120 BPM, every cut on a beat, loops.

The structure became the life of an event: **build → house lights down → GO LIVE → the show → STRIKE** ("strike" is crew language for taking the set down).

| Time | Shot |
|---|---|
| 0.0 | The cursor draws the PhE mark from its own geometry; three dots click in |
| 2.0 | A HOUSE LIGHTS fader takes the room from Electric Blue to black |
| 3.0 | The h is picked out and pulled down; menu; silence; **GO LIVE** |
| 4.5 | The h lands as a solid slab, the other letters join as clear slabs, square up, shrink |
| 7.5 | Wordmark on its construction grid; colour flips on the beat |
| 9.5 | Giant extruded wordmark slides behind the clear mark |
| 10.5 | The four brand colours as capsules, which fold into the logo |
| 12.0 | Flat colour bands run through the slab |
| 13.0 | One dot becomes a crowd |
| 14.0 | The stage builds, the crowd drops in; **STRIKE**; everything falls; loop |

**Look:** flat brand colour only. No neon, bloom, glow or gradients (Akash rejected a neon version of this film on 27 Dec 2026).

## Files
- `film.py`: the whole film, in vector (Skia). `vec.py`: easing, flat 3D slabs, type, cursor, menu. `geom.py`: the mark, read from `brand/logo.json`.
- `b3d.py`: the stage shot (Blender 5.3, Cycles).
- `score.py`: music and sound design. `fonts/`: static cuts of DM Sans (SIL OFL), the stand-in for Satoshi.

## Rebuild
```bash
pip install bpy skia-python uharfbuzz shapely opencv-python-headless OpenEXR numpy scipy soundfile soxr pedalboard pyloudnorm   # Python 3.13
python b3d.py stage out/stage                                     # 60 frames, about 25 min on 4 cores; resumes if stopped
STAGE=out/stage python film.py render out/png                     # 480 frames. Quick look: python film.py sheet sheet.png 0 16 4 16
VCSL=/path/to/vcsl SONICPI=/path/to/sonic-pi/etc/samples python score.py out/score.wav
ffmpeg -framerate 30 -i out/png/%04d.png -i out/score.wav -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset slow -crf 14 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart go-live.mp4
```
Samples: [VCSL](https://github.com/sgossner/VCSL) and the [Sonic Pi sample set](https://github.com/sonic-pi-net/sonic-pi/tree/dev/etc/samples), both CC0. No licence obligations.
