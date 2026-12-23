# The films in 4K, on a computer with a graphics card

For the Claude Code session that runs **on** that computer. The person there wants every 2027 film of PurpleHat Events rendered in true 4K (2160 × 3840) and clearly labelled. You set the computer up, measure one frame, then let it render. Everything is prepared; you do not need to change the films' code.

Result: in the folder `PurpleHat 2027 films in 4K` in the person's home folder, for each film a 4K master, a version for Instagram made from it, and the cover, for example `PurpleHat 2027 - Service 01 - You're in - On-site registration - 4K 2160x3840.mp4`.

## 1. Get the code (about 200 MB)

In the folder the person gave you:

```bash
git clone --filter=blob:none --no-checkout --depth 1 -b claude/festive-mccarthy-bfsd76 https://github.com/AkashMedishetty/Dump phe
cd phe
git sparse-checkout set purplehat/brand purplehat/2027
git checkout
```

## 2. Set the computer up (once, about 3 GB)

The films look for their tools in `/opt/phe`. On Windows that is the folder `\opt\phe` **on the drive the code is on**, for example `C:\opt\phe`. Create it with the folders `fonts`, `ttf` and `work` in it.

1. Python 3.13 with Blender 5.3.1 as a module, in an environment of its own (`uv`: https://docs.astral.sh/uv, or `pip install uv`):

```bash
uv venv --python 3.13 /opt/phe/b3d
```

```bash
uv pip install --python /opt/phe/b3d bpy==5.3.1 numpy scipy pillow opencv-python-headless OpenEXR numba scikit-image soundfile soxr fonttools brotli imageio-ffmpeg
```

2. Node (LTS), then in `/opt/phe/fonts` the typeface and the browser that draws the words:

```bash
npm i @fontsource-variable/anek-latin playwright
```

```bash
npx playwright install chromium
```

3. Cut the typeface, then check. The Python of the environment is `/opt/phe/b3d/bin/python`, on Windows `\opt\phe\b3d\Scripts\python.exe`. Always start it in `purplehat/2027/film`:

```bash
python tools/typeface.py
```

```bash
python tools/master.py check
```

`check` names what is missing and the graphics card Blender can use (NVIDIA through OptiX; driver 535 or newer). If it finds none, update the NVIDIA driver first.

## 3. Measure

```bash
python tools/master.py speed call 60 300
```

It renders two frames in 4K and prints the seconds. Look at the pictures it names. Tell the person the measured time, and what follows for a film (400 to 730 frames have to be rendered).

Then one finished piece of two seconds, with words and sound, through every step a whole film goes through. Show it to the person before the long render:

```bash
python tools/master.py piece call 286 334
```

## 4. Render

```bash
python tools/master.py all
```

It takes every film that is ready, one after the other (first the eight that are finished in 1080, then the new ones), keeps what exists and can be stopped and started again at any time. More films become ready every hour: `git pull`, then the same command again. A film needs about 12 GB of free disk while it is being made; that is freed when it is done. Start it in the background, look at its output now and then, and report each finished film with its file name.

- One worker is the default, two on a card with 10 GB or more. Out of graphics memory: start it with `N=1`.
- The computer must not go to sleep while it renders. Ask the person to set that, do not change their power settings yourself.
- When a film is done, look at five of its frames (cut some out with ffmpeg) before you call it finished: words readable, no black or broken frames, sound there.
- If a film stops with an error, go on with the next and tell the person which one and why.

## Rules

Change nothing in the repository, do not push and do not commit. Touch no other files of this computer. Install only what is listed here.
