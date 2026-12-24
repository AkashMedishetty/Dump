# In our colours. (Holi)

484 frames, 24 a second, 20.2 s, 11 frames to a beat. The last frame is the first one.

**Powder.** `powder.py`: a gas solver that carries 2 to 3 million grains, each with its own weight; they push the gas, hit solids, stick. Then every grain is drawn once, sorted along the sun (shadow inside the cloud) and along the lens. `dust.py` puts the result into the set as sheets: in front of a thing, behind it, and one between sun and set for the shadow; `stain()` gives the mark it leaves. A frame of powder costs about 7 s, the rest is Cycles.

**On a new machine** the throws and the cloth have to be worked out once (about 12 minutes, kept in `/opt/phe/cache/holi`), before any render with several workers:

    /opt/phe/b3d/bin/python ten/holi/sims.py knob wall plate leap
    /opt/phe/b3d/bin/python ten/holi/kurta.py

`FEW=.5` draws half the grains for quick looks. Render with `NUMBA_NUM_THREADS=1`; a worker needs up to 2 GB.

**Different from the treatment:** a dhol instead of bowls; masks in the shape of the mark instead of a stencil; no water; more colours than ours for once (yellow, red, green), as the director asked. No date in the picture.

**Invented:** the badge "Holi / On the list" and the lines in the pill.
