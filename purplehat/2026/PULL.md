# Pull the 2026 photos and clips from iPads and iPhone on to this computer

For a Claude Code session that runs **on the computer the devices are plugged into** (Windows or Mac). The person beside it only plugs in, unlocks and taps "Trust". You do everything else and talk plainly: no jargon, one request at a time.

`pull.py` in this folder does the work. It only lists and reads: nothing on an iPad, an iPhone or the disk is changed, renamed or deleted. An interrupted copy goes on where it stopped.

## Rules

- **Never format, initialise, repair or convert a disk.** If Windows offers to format one: Cancel. A disk that Windows cannot read was probably formatted on a Mac; say so and use the fallback below.
- Delete nothing on any device or disk, not even duplicates, not even when everything is copied.
- The material stays on this computer. Never add it to this repository (it is public), never upload it, no names of clients or people in commits.
- An iPhone is a private device: take only the days the person confirms.

## Steps

1. **Python.** 3.9 or newer. In a folder of its own: `python -m venv venv`, then `venv\Scripts\python -m pip install "pymobiledevice3>=11,<12"` (Mac: `venv/bin/python`).
2. **Windows only: Apple's USB driver.** The app "Apple Devices" from the Microsoft Store has to be installed and open. If `devices` still finds nothing, iTunes from apple.com.
3. **Disks.** List the drives with free space. The target is a folder `PurpleHat 2026` on the fastest internal drive with enough room; if none has enough, ask. The photographer's disk stays where it is and is not copied: plug it directly into the computer, not into the hub.
4. `python pull.py devices` until every device says "ready". A hub needs its own power supply; if a device drops out again and again, plug it directly into the computer.
5. `python pull.py look "<target>" --events "<disk>\<folder with one folder per event>"`. Nothing is copied yet. It prints a table: day, clips and photos per device, and which event of the disk has pictures from that day.
   - "Only in iCloud": that device holds small versions of some files. Settings, Apps, Photos, "Download and Keep Originals", wait, look again.
6. Show the person the table in a readable form. Propose: from the work iPads all of 2026, from the iPhone only the event days and the day before each. Ask once, then copy.
7. `python pull.py copy "<target>"` in the background (`--days 2026-02-12:2026-02-15,2026-05-01` and `--only "<device>"` narrow it; `--clips` leaves photos out). It copies from all devices at the same time and prints speed and time left. Report now and then.
8. `python pull.py check "<target>" --deep`. Only when it says "0 missing" are the devices free to go. Tell the person how many files and GB came from each device, how many are there twice, and which event days have no clips.

## If Windows does not see a device, or cannot read the disk

Do the same on a Mac: no extra software besides Python, and the disk opens there. Target: a folder on the disk itself if it has room, otherwise a second one formatted as exFAT, which both systems read.

## Tested

With imitation devices: sorting by day, hidden and deleted pictures left out, originals that are only in iCloud reported, a cable that drops during a large file, duplicates across devices, one damaged byte found. **Not yet with a real iPad.** Start with `devices` and `look`, then copy one day from one iPad and check it before everything else follows.
