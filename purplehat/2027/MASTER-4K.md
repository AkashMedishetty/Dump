# The films in 4K, on a computer with a graphics card

For the Claude Code session that runs **on** that computer. The person there wants every 2027 film of PurpleHat Events rendered in true 4K (2160 × 3840) and clearly labelled. You set the computer up, measure one frame, then let it render. Everything is prepared; you do not need to change the films' code.

**The person has already said yes to the long render.** Do not wait for another approval after measuring. Rendering costs no tokens, you do: the allowance is shared and small. Look rarely, say little, look at few pictures, and use plain, short words.

Result: in the folder `PurpleHat 2027 films in 4K` in the person's home folder, for each film a 4K master, a version for Instagram made from it, and the cover, for example `PurpleHat 2027 - Service 01 - You're in - On-site registration - 4K 2160x3840.mp4`.

## 1. Get the code (about 200 MB)

Leave the folder this session started in alone if it holds another project. Make one new folder, `phe-4k`, in the home folder or on the drive with the most free space, and work there:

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
python tools/master.py speed year27 60 300
```

It renders two frames in 4K and prints the seconds. Look at the pictures it names. Tell the person the measured time, and what follows for a film (400 to 730 frames have to be rendered).

Then one finished piece of two seconds, with words and sound, through every step a whole film goes through. Look at three of its frames yourself, then go on:

```bash
python tools/master.py piece year27 60 108
```

## 4. Render

In this order, the order in which the films are posted:

```bash
python tools/master.py year27 lookup hi lamp way firstpaper dot1 touch wall handled dot2 mark company app dot3 dot4 waveback dot5 bathukamma dot6 strike dot7 twoam committee miccheck clicker pivot onbreak
```

Then, with `YEAR=2026` set in the environment, `python tools/master.py season`.

**Not yet:** `line room film name cup cable chairs switch inn call allset ugadi`. Their new endings (a question and "DM us your date") are not in the 4K tool yet, so picture and sound would not match. This list gets shorter: when everything else is done, `git pull` and read this section again.

It keeps what exists and can be stopped and started again at any time. A film needs about 12 GB of free disk while it is being made; that is freed when it is done.

- **Samples:** before the long render, take the same frame with `M4=1` and `M4=0.5` (share of the samples). If you see no difference at 100 % in 4K, render with `M4=0.5`: half the time.
- **Start it as a process of its own** that survives this session and every time limit for background commands (Windows: `Start-Process` with a hidden window, output into a log file).
- **The computer must not go to sleep.** Do not change its power settings: keep it awake from inside a small helper process (Windows: `SetThreadExecutionState` with `ES_CONTINUOUS | ES_SYSTEM_REQUIRED`) that ends with the render. On battery: ask the person to plug it in.
- One worker is the default, two on a card with 10 GB or more. Out of graphics memory, or the card above 87 °C for long: `N=1`.
- **Check** five frames of the first film (cut some out with ffmpeg): words readable, no black or broken frames, sound there. After that, look at the log about once an hour, and at two frames of each finished film.
- If a film stops with an error, go on with the next one and tell the person which one and why.
- **Tell the person first**, right after measuring: seconds a frame, the honest estimate for one film and for all of them, the free space, and the folder with the results. Then one line for each finished film.

The code was written for Windows too, but has never run there. If something fails, repair it in your local copy without changing how the films look, and note each change in `CHANGES.txt` next to the clone.

## Rules

Do not push and do not commit. Touch no other files of this computer. Install only what is listed here, inside its own folders; if something needs administrator rights (a driver, for example), ask the person in one sentence and say why.
