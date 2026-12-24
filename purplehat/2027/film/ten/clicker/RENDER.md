# Rendering "The clicker." on any machine

After `tools/setup.sh`, from `purplehat/2027/film`:

```bash
export FILM=clicker; mkdir -p /opt/phe/work/ten/clicker/f1; cp ten/clicker/plan.json /opt/phe/work/ten/clicker/f1/; nohup nice -n 5 bash tools/film.sh render > /opt/phe/work/ten/clicker/render.log 2>&1 &
```

About two hours on four cores. If the machine stops, the same command goes on where it was. When `rendered` stands in the log:

```bash
FILM=clicker MAX=34000000 bash tools/film.sh finish
```

Then `final.mp4` becomes `ready-to-post/sitcom-the-clicker.mp4`, and frame 384 of `/opt/phe/work/ten/clicker/fc` its cover (`sitcom-the-clicker.jpg`, 1080 x 1920, quality 92).
