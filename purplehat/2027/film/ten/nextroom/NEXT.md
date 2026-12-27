# Where the film stands and how it goes on

(Working notes for whoever builds the next step. The story is in TREATMENT.md.)

## Done, looked at, good

- `n06_burst`, `n07_around` (drawn by `fx.py`), `n08_roti`, `n11_rise`, `n01_send` with `swallow.py`: moving tests in hard light. Bases at 50 percent, 12 to 14 samples: 35 s a frame on one core; the swallowing (frames 33 to 53) 40 to 70 s and 1 GB.
- The telephones: yours with a keyboard that is typed on (`ui.STROKES`), Ma's with giant letters and her answer letter by letter (`ui.HERS`).

## Written, needs looking at

- `n09_ping`, `n10_reply` (same counter, the lens goes down to the phone: `moves.reading_`): seen small, good as they are. `n12_walk`: seen small, very good (the moon through the bars, the line of light). `n13_door`: works, and with `flat.kitchen_wall()` (tiles, tins, ladles, clock, calendar 31, gas) it is a home. To do: the steel tins look scratched, the whole a little too bright and even; for the words at the end a darker, calmer picture or indigo words. In the final render `kitchen_wall()` belongs into `n11_rise` too.
- `city.py`, `n02_pixels`, `n03_line`: one world from the pixels to the end of the tunnel. Seen small (25 percent, 6 samples, 6 s a frame): "Ma ▶" of pixel towers, the fall between them, the chip city that curls up, greetings in 26 languages. To do: the first picture must have the blue of the last one of `n01` (#2563EB); the street between the towers (frames 77 to 83) is still dark; the tunnel after frame 145 is empty and needs an end: a telephone's screen that grows into the place where the phone stands in `n04`.
- Fonts for the greetings: `/opt/phe/ttf/greet/` (Anek for the Indian scripts, Noto for the rest, all OFL, from github.com/google/fonts). They have to be fetched on every new machine.

## Still to build

- `n04_midnights` (168-228), `five.py`: seen small, all five places read at once; to be looked at in motion and large. The phone is fixed in the picture, the world is a wheel round it with five rooms, 72 degrees apart; on every beat it turns on by one in 4 frames. Close sets, three to five things each, one hard light each: auto (handlebar, meter with red digits, marigolds, street lamps that pass), hospital desk at night (files, stethoscope, monitor with a green line), tea stall (glasses in their wire carrier, kettle, jar; no flame, the flame belongs to Ma), truck (steering wheel, painted dashboard, lemon and chillies, headlights), train (barred window, folding table, tiffin). Greetings on the phone in Telugu, Malayalam, Hindi, Punjabi, Bengali.
- `n05_deep` (228-276), `deep.py`: seen small once, works; sand and bells changed since then, not looked at again. Black water, jellyfish lit hard from the side as in a good aquarium photograph (sharp, not dreamy), our light in the cable on the ground, one jellyfish shoots up and becomes the rocket of `n06` (same place in the picture: its head at frame 276 is at x 540, y 1500 of 1080 x 1920).
- `words.js` is written and drawn once on a plain ground (`FILM=nextroom node ten/type/type.js <out> 1080 0 912`): counter, captions, "Ma is typing", the steps to the door, the end with the Send button. To be checked over the pictures. No caption over the giant letters.
- `sound.py`: written, plays (38 s, -14 LUFS, true peak -1.1 dB), not judged by ear. `python ten/nextroom/sound.py <out.wav>`, 20 seconds.

## The chain, tried on five frames

`ten/run.py` (bases, 50 percent) → `node ten/type/type.js <words> 1080 0 912` → `FILM=nextroom python ten/caps.py <bases> <words> <out>` (lays `fx.py` and the words over them, 1080 x 1920) → MP4 with `ten/nextroom/sound.py`. Finished bases of `n01`, `n08`, `n11` lie in `/opt/phe/work/ten/nextroom/b01, b08, b11` (file names are the film's frames), `n06` and `n07` are drawn by `caps.py` over black pictures. Missing: 54-276, 528-648, 708-912 = 462 frames, about 3 hours on one core.

Seen, to be mended: fine vertical lines (moire) in the weave of the blanket at full size, frame 28; the caption in `n11` stands on the kitchen floor now, clear of both telephones: keep it there.

## Rules that cost time to learn

- Light: small, hard, from one side; real black; bloom at most .02; no haze (NEW from the client, see TREATMENT.md).
- In shot 01 the outside sky must not throw a shadow, or no moon gets in. Ceilings are there for the light and invisible to the lens.
- `swallow.py`: never raise a tiny negative number to a power (it tears holes), leave away what is gone (or a frame takes minutes).
- Two workers at a time while another film is made on the same machine; the swallowing and other films together can fill the 15 GB.
