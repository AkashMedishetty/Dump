"""What a computer with a graphics card needs for "The next room." Started in purplehat/2027/film with the Python of /opt/phe/b3d; works on Windows, Linux and Mac.
    python ten/nextroom/laptop.py prepare                                               once: the painted pictures into the cache, then roti, tiles, blankets and telephones (a minute)
    python ten/nextroom/laptop.py shot <name> <from> <to> <percent> <samples> <folder>   frames that exist are kept
    python ten/nextroom/laptop.py list                                                  writes laptop.json
Everything with Indian, Arabic or East Asian letters is painted already (folder painted): Python on Windows cannot always join such letters correctly."""
import os, sys, json, glob, shutil; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]; os.environ['FILM'] = 'nextroom'; os.environ.setdefault('NUMBA_CACHE_DIR', '/opt/phe/cache/numba')
SAMPLES = dict(n01_send=40, n02_pixels=32, n03_line=32, n04_midnights=40, n05_deep=40, n06_burst=1, n07_around=1, n08_roti=32, n09_ping=28, n10_reply=24, n11_rise=40, n12_walk=40, n13_door=40, n14_two=32)
TAKE = {}                                                                                  # shot: number; a number that has gone up means: make it anew
def prepare():
    from ten.nextroom import prepare as P
    os.makedirs(P.CACHE, exist_ok=True); [shutil.copyfile(f, P.CACHE+os.path.basename(f)) for f in glob.glob(H+'/painted/*.png')]; P.main(); print('ready:', len(os.listdir(P.CACHE)), 'files in', P.CACHE)
def shot(name, a, b, pct, spp, out):
    a, b, pct, spp = int(a), int(b), int(pct), int(spp); os.makedirs(out, exist_ok=True)
    if name in ('n06_burst', 'n07_around'):                                                  # drawn later, by fx.py under the words: here only black pictures of the right size
        import numpy as np, cv2; Z = np.zeros((1920*pct//100, 1080*pct//100, 3), np.uint8); [cv2.imwrite('%s/%04d.jpg' % (out, f), Z) for f in range(a, b) if not os.path.exists('%s/%04d.jpg' % (out, f))]; return
    from ten.nextroom.prepare import CACHE
    if not os.path.exists(CACHE+'theirs-0.png'): prepare()
    from ten import run; run.run(name, list(range(a, b)), pct, spp, out)
def write():
    from ten.nextroom.edit import CUTS, END
    L = [dict(shot=s, take=TAKE.get(s, 1), frames=[a, b], run=['ten/nextroom/laptop.py', 'shot', s, '{a}', '{b}', '100', str(SAMPLES[s]), '/opt/phe/work/nextroom/%s-%d' % (s, TAKE.get(s, 1))], out='/opt/phe/work/nextroom/%s-%d' % (s, TAKE.get(s, 1)), mask=None) for s, a, b in CUTS]
    json.dump(dict(film='nextroom', title='New Year - The next room.', end=END, env=dict(FILM='nextroom'), sound='ten/nextroom/look/sound.m4a', prepare=[['ten/nextroom/laptop.py', 'prepare']], shots=L), open(H+'/laptop.json', 'w'), indent=1); print(len(L), 'shots')
if __name__ == '__main__': {'prepare': prepare, 'shot': shot, 'list': write}[sys.argv[1]](*sys.argv[2:])
