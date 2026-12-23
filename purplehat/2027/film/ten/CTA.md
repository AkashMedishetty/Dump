# The end of every film: a question, and PurpleHat Events is the answer

Akash's wish (23 December): every reel ends with a call to action, "PurpleHat Events is the answer". It goes into **all** films except the seven dot studies (they are endless loops). `ten/ref/cta.jpg` shows how it looks on "There's an app in applause."

## What happens

1. The mark scene stays as it is: mark, "PurpleHat Events", "We compose experiences.", in festival films also the wish. The wish and the name together read as "… from PurpleHat Events".
2. Then a **question comes in above the mark**. The mark and the name below it are the answer. Nobody says "choose us".
3. Below, a **white button "DM us your date"** pops up and is pressed once. That is the one thing to do. An address or a small line that stood there goes.
4. All of it holds until the film returns to its first frame.

## How

- `cta(t, ['Who builds', 'your event app?'], {...})` in `ten/type/type.html` draws question and button. Call it in `over(f, s, t)` or in the act of the mark scene; `t` = frames since the question comes. Options: `y` (baseline of the first line, 418), `px` (88), `yb` (middle of the button, 1330), `at` (button comes, 16), `press` (36), `out` (gone), `col` (colour of the question: RED follows INK), `bf`, `bt` (button and its text: white and indigo; on a light ground `bf: IND, bt: WHI`), `btn` (its text).
- **Time:** the question comes when name and tagline stand, and holds for at least 56 frames; the button holds for at least 36 and is pressed on a beat. So the mark scene gets **one bar more** (two if the bar is shorter than 40 frames). Move END and all later cuts by that. Render the added frames; if only light and lens drift in that scene, simply stretch the scene's movement over the new length and render from the frame where it changes.
- **Room:** nothing over busy detail, nothing over the mark, inside the safe area (above 1500, right edge 960). If there is no calm place above the mark, move lens or mark a little lower, or put the question below the tagline and the button under it. Type not smaller than 64.
- **Sound:** the closing chord rings one bar longer, nothing new starts. A soft note in the key when the question comes, a small pop for the button, and for the press a dry click with two short rising notes in the key, like a message being sent. Loudness −14 LUFS, peak below −1 dB as always.
- Then the usual checks (frames, loudness, peak, flicker on all frames), `films.json`, `plan.json` and `look/draft.mp4` brought up to date for the 4K master, the same file names in `ready-to-post/`, MP4 at about 40 MB or less, commit, push, report.

## The questions

| Film | Question |
|---|---|
| inn | Who runs / your front desk? |
| call | Who runs / your conference? |
| way | Who gets / everyone there? |
| touch | Who builds / what they touch? |
| wall | Who lights up / your wall? |
| handled | Who handles / your event? |
| allset | Who sets / your stage? |
| company | Who plans / your annual day? |
| mark | Who designs / your event? |
| app | Who builds / your event app? |
| line | Who do you / drop a line? |
| room | Who fills / your empty room? |
| film (Remember this chair.) | Who remembers / your guests? |
| name · cup · cable · chairs · switch | Who gets every / name right? · Who keeps / the chai coming? · Who tapes down / every cable? · Who counts / every chair? · Who presses / the button? |
| hi | Who answers / when they say hi? |
| twoam | Who picks up / at 2 a.m.? |
| miccheck | Who checks / your mic? |
| lamp | Who keeps / your lamp lit? |
| committee | Who counts / your lunches? |
| firstpaper | Who looks after / your speakers? |
| year27 | "Which week is yours?" is the question already; button: DM us your week |
| lookup | Who gets everyone / to look up? |
| ramzan | Who sets / your iftar table? |
| holi | Who brings / the colour? |
| ugadi | Who plans / your new year? |
| formation | Who puts on / your big day? |
| bonalu | Who carries / your celebration? |
| independence | Who brings / everyone together? |
| ganesh | Who starts / with you? |
| bathukamma | Who brings / everybody round? |
| dasara | Who brings / the tools tomorrow? |
| diwali | Who lights / your evening? |
| season | See you / next year. Button: DM us your 2028 date |
| floor | Who builds / a floor like this? |
| changeover | Who turns / your room round? |
| meet | Who introduces / your guests? |
| follow | Who shows / them the way? |
| planb | Who has / your plan B? |
| waveback | Who builds / a wall that waves? |
| ask | Who asks / your room? |
| strike | Who leaves it / as they found it? |
| brief | Who needs / only five lines? |

In festival films the wish always comes first and stays; the question is the quietest line of the film.
