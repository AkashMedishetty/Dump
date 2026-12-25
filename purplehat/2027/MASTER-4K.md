# The films in 4K, on a computer with a graphics card

For the Claude Code session that runs **on** that computer. The person there wants every film of PurpleHat Events for 2027 rendered in true 4K (2160 × 3840) and clearly labelled. You set the computer up, measure one frame, then let it render. Everything is prepared; you do not need to change the films' code.

**The person has already said yes to the long render.** Do not wait for another approval after measuring. Rendering costs no tokens, you do: the allowance is shared and small. Look rarely, say little, look at few pictures, and use plain, short words.

Result: in the folder `PurpleHat 2027 films in 4K` in the person's home folder, for each film a 4K master, a version for Instagram made from it, and the cover, for example `PurpleHat 2027 - Service 01 - You're in - On-site registration - 4K 2160x3840.mp4`.

## 1. Get the code (about 2 GB, the finished 1080 films are in it)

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

```bash
python tools/master.py all
```

It makes every film, in the order in which they are posted; `python tools/master.py check` names them. If a film stops with an error it goes on with the next one and says so.

**All 58 films are finished in the repository**, the last one, "2 mm.", since 25 December. If your copy is older: stop the render, `git pull` once, and start the same command again (the pull brings about 700 MB, so run it in the background and wait for its end). What is done stays, frames that are there are used, and only what is new or was changed is made.

- **Repaired on 24 December, in the repository:** "The lamp." (doubled line in `words.js`), "Hi.", "Five lines." and "2 a.m." (they make their own pictures now, `prepare.py`), "It starts with one." (newer flame), "First paper." (sound and picture are brought together, also in a master that exists already). Do not repair these by hand. Every film has since been tried in a fresh copy with empty folders.
- **Changed since the first copy:** "The clicker.", "Pivot.", "On a break." and "Six tastes, one year." have new words or pictures; "Dot study 1" and "First, this." have their final sound. You do not have to look for them: the command makes those masters again if they were made before the change, or puts the new sound in (the numbers `edition`, `pictures` and `sound` in `films.json`).
- **If `git pull` refuses because of a file you changed yourself:** `git checkout -- <that file>` for the files of the films named above (a file you added yourself there: move it away), then pull. Keep your other changes with `git stash`, `git pull`, `git stash pop`. If `tools/master.py` is then in conflict: `git checkout HEAD -- tools/master.py`, and put your own repair in again by hand.

It keeps what exists and can be stopped and started again at any time. A film needs about 12 GB of free disk while it is being made; that is freed when it is done.

- **Samples:** before the long render, take the same frame with `M4=1` and `M4=0.5` (share of the samples). If you see no difference at 100 % in 4K, render with `M4=0.5`: half the time.
- **Start it as a process of its own** that survives this session and every time limit for background commands (Windows: `Start-Process` with a hidden window, output into a log file).
- **The computer must not go to sleep.** Do not change its power settings: keep it awake from inside a small helper process (Windows: `SetThreadExecutionState` with `ES_CONTINUOUS | ES_SYSTEM_REQUIRED`) that ends with the render. On battery: ask the person to plug it in.
- One worker is the default, two on a card with 10 GB or more. Out of graphics memory, or the card above 87 °C for long: `N=1`.
- **Check** five frames of the first film (cut some out with ffmpeg): words readable, no black or broken frames, sound there. After that, look at the log about once an hour, and at two frames of each finished film.
- A film that stopped (`STOPPED` in the log): find out why, repair it, and start the same command again when the others are done.
- **Tell the person first**, right after measuring: seconds a frame, the honest estimate for one film and for all of them, the free space, and the folder with the results. Then one line for each finished film.

The code was written for Windows too, but has never run there. If something fails, repair it in your local copy without changing how the films look, and note each change in `CHANGES.txt` next to the clone.

## Rules

Do not push and do not commit. Touch no other files of this computer. Install only what is listed here, inside its own folders; if something needs administrator rights (a driver, for example), ask the person in one sentence and say why.
