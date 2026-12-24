# Rendering "On a break." on any machine

After `tools/setup.sh`, from `purplehat/2027/film`:

```bash
export FILM=onbreak; mkdir -p /opt/phe/work/ten/onbreak/f1; cp ten/onbreak/plan.json /opt/phe/work/ten/onbreak/f1/; nohup nice -n 5 bash tools/film.sh render > /opt/phe/work/ten/onbreak/render.log 2>&1 &
```

About one to two hours on four cores. If the machine stops, the same command goes on where it was. When `rendered` stands in the log:

```bash
FILM=onbreak MAX=34000000 bash tools/film.sh finish
```

Then `final.mp4` becomes `ready-to-post/sitcom-on-a-break.mp4`, and frame 470 of `/opt/phe/work/ten/onbreak/fc` its cover (`sitcom-on-a-break.jpg`, 1080 x 1920, quality 92).
