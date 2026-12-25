# Rendering "2 mm." on any machine

After `tools/setup.sh`, from `purplehat/2027/film`:

```bash
export FILM=twomm; mkdir -p /opt/phe/work/ten/twomm/f1; cp ten/twomm/plan.json /opt/phe/work/ten/twomm/f1/; nohup nice -n 5 bash tools/film.sh render > /opt/phe/work/ten/twomm/render.log 2>&1 &
```

About 75 minutes on four cores. If the machine stops, the same command goes on where it was. When `rendered` stands in the log:

```bash
FILM=twomm MAX=34000000 bash tools/film.sh finish
```

Then `final.mp4` becomes `ready-to-post/japanese-2-mm.mp4`, and frame 104 of `/opt/phe/work/ten/twomm/fc` its cover (`japanese-2-mm.jpg`, 1080 x 1920, quality 92).
