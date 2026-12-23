from ten.allset.things import *
def build(F):
    v=int(list(F)[2]); cam = begin(24); H=hall(F, lambda f: MORN, shafts=v!=1); c=bpy.context.scene.cycles
    if v==2: c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 3, 1, 2
    if v==3:
        for l in [o for o in bpy.data.objects if o.name.startswith('win')]: l.hide_render=True
    Cam(cam, lambda f: dict(loc=(60, -420, 95), at=(-20, 900, 330), roll=0., lens=24., fstop=11., focus=(0, 700, 100)), F); return None, lambda f: dict(bloom=.10, vig=.10, contrast=1.08, sat=1.04)
