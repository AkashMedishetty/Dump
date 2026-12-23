# Making one film of this series on your own machine

You own one film from the first set to the finished MP4. The session that started you directs the series; its id is in your first message.

## Start

1. In the background: `bash purplehat/2027/film/tools/setup.sh` (one to two minutes: Blender as a Python module, fonts, recorded instruments).
2. Read in this order: `ten/README.md` (the brief: look, rules, kit, sound, steps, checks), your `ten/<folder>/TREATMENT.md` (the script), the pictures `ten/ref/line.jpg` and `ten/ref/inn.jpg` (the level to reach), then the code of two finished films, `ten/inn/` and `ten/call/` (edit.py, the sets, words.js, fx.py, sound.py), `ten/film.py`, `ten/kit.py`, `line/kit.py`, `tools/film.sh`. Read a kit file only where you use it.

## Work

- **Pictures and camera moves matter more than anything else.** Render small test pictures early and often and look at them closely: would this pass as a still from an expensive commercial? Rebuild what does not. Get the main object right first, in hard sun, close up.
- The treatment gives the idea, the order and the timing. Where you find a stronger picture, take it.
- When all sets stand: a contact sheet (JPG, under 1.5 MB) in `ten/<folder>/look/`, commit, push. Then words, frame effects, sound.
- Draft: check it against the list at the end of the README, correct it, push `ten/<folder>/look/draft.mp4` (under 9 MB) with a sheet, and report. Do not wait for an answer: start the final render. Notes may arrive at any time; work them in as long as the frames concerned are not rendered yet.
- Final: 1080 x 1920, 24 fps, with sound, `purplehat/2027/ready-to-post/<name>.mp4` (at most about 27 MB; `film.sh finish` sees to it) and a cover `<name>.jpg`. Look at sheets of the finished frames before you call it done. The name is in your first message.
- **Report** with the tool `send_message` (server claude-code-remote) to the director's session id, twice: with the draft and with the final. Branch, commit id, paths, measured values (frames, size, loudness, peak, flicker), what is invented in it, what you are unsure about. Short.

## Rules

- Work alone, without subagents and web research; be economical with long outputs. Decide open questions yourself; do not ask the user. No pull request.
- Change only `ten/<folder>/` and your two files in `ready-to-post/`. Add files to git by path, never `git add -A` (large old videos are left out of this checkout and would look deleted). Commit and push to your own branch after every finished scene: the machine can disappear.
- While something renders, stay in your turn: wait with foreground commands of up to nine minutes and use the time. The machine is switched off when nobody works on it.
- The repository is public: no real client names, no private data, no pictures of other people's work.

## What the first sixteen films taught us

- **Frame 0 is the poster.** Never black, never empty; something already moves in it.
- **Nothing toy-like.** Buildings, streets and halls look like models as soon as the lens hangs above them: go down to eye or street height, close, with haze, reflections in the panes, small irregularities. Never a wide view of simple boxes.
- **Hands:** the cuff overlaps the wrist by 2 to 3 cm in every frame, fingers have nails and creased joints, roughness about .5, a little subsurface. A finger that reads as a cylinder ruins the shot; then rather no hand.
- **No flat frames.** Plain blue or white for more than 3 frames looks like a fault. Show fibres, grain, a shadow.
- **Small things in a large empty room** are the most common weakness. Go close: the object of the shot fills a third of the picture.
- **Ceilings, floors, curtains** are often half the frame: beams, bands of sun, folds, gloss.
- **Dark scenes** always turn out too dark. Lift them until the shadows are clearly blue.
- **Match cuts** only work if size, height and place are the same to the pixel (`ten/where.py`).
- **Captions never on top of numbers, faces of things, or busy detail.** Move the lens, not the words.
- **The mark holds** 48 to 72 frames, and something lives in it: a shadow travels over it, the lens drifts by 4 to 5 percent.
- **Flicker:** two white things that pass the lens within a second are enough to break the limit, and so are halls that change between bright and dark on every beat. Measure on the draft (`film.sh` prints it), take out the one that is too many.
- **Shakes** need about 6 Hz with the extremes on even frames, otherwise motion blur hides them.
- A worker keeps the scene code it loaded: after a change, render that scene's frames again (move the old JPGs away first).
