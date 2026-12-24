# Rendering "Pivot." on any machine

After `tools/setup.sh`, from `purplehat/2027/film`:

```bash
export FILM=pivot; mkdir -p /opt/phe/work/ten/pivot/f1; cp ten/pivot/plan.json /opt/phe/work/ten/pivot/f1/; nohup nice -n 5 bash tools/film.sh render > /opt/phe/work/ten/pivot/render.log 2>&1 &
```

About three hours on four cores. If the machine stops, the same command goes on where it was. When `rendered` stands in the log:

```bash
FILM=pivot MAX=34000000 bash tools/film.sh finish
```

Then `final.mp4` becomes `ready-to-post/sitcom-pivot.mp4`, and frame 118 of `/opt/phe/work/ten/pivot/fc` its cover (`sitcom-pivot.jpg`, 1080 x 1920, quality 92).
