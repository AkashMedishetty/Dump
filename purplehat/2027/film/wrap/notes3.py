"""The score of the 90-second wrap-up, 120 beats a minute (a beat is 12 units, a bar 48): the piece of notes.py, arranged anew, bar by bar, and played by the same orchestra. MAP: (first unit here, length, first unit there, what is silent). The model's recordings are cut the same way: python wrap/notes3.py <folder of the parts> <new folder>
0 the drum hangs in the air | 144 round things, one on every beat, only light instruments | 240 strings and low brass | 432 horns and choir | 960 one bar that breaks off | 1008 a club for three bars | 1152 faster, bars of three beats | 1536 the top | 1632 one bar of fire | 1680 a piano, time hardly moves
1776 the lens pulls back: the great theme | 1872 a breath and a rise | 1920 "2027", everybody | 1968 the mark."""
import os, sys
from wrap import notes as N_
from wrap.notes import V, STYLE, line, run, p, hit
OLD, OLDHIT = list(N_.NOTES), list(N_.HIT); END = 2136; LIGHT = ('tut', 'brs', 'cho', 'str')
MAP = ((0, 48, 12, ()), (48, 48, 60, ()), (96, 48, 108, ()), (144, 48, 60, LIGHT), (192, 24, 108, LIGHT), (216, 24, 228, ('tut', 'brs')), (240, 192, 60, ()), (432, 144, 252, ()), (576, 48, 204, ()), (624, 144, 252, ()), (768, 48, 204, ()), (816, 144, 252, ()), (960, 48, 636, ()), (1008, 96, 300, ('tut',)), (1104, 48, 204, ('tut',)),
       (1152, 144, 444, ()), (1296, 144, 252, ()), (1440, 48, 204, ()), (1488, 48, 252, ()), (1536, 96, 588, ()), (1632, 48, 12, ()), (1680, 96, 684, ()), (1776, 96, 780, ()), (1872, 48, 876, ()), (1920, 48, 924, ()), (1968, 168, 924, ()))
BARS = {0: 'Gm', 48: 'Gm', 96: 'Eb', 144: 'Gm', 192: 'Eb', 1008: 'Eb', 1056: 'Bb', 1104: 'F'}
NOTES = N_.NOTES; HIT = N_.HIT; NOTES[:] = []; HIT[:] = []
for a, l, s, off in MAP:
    for q, m, f, d in OLD:
        if s <= f < s+l and q not in off: NOTES.append((q, m, a+f-s, min(d, max(1, l-(f-s)+(6 if a+l < 1968 else 0)))))
    for f, g, b in OLDHIT:
        if s <= f < s+l: HIT.append((a+f-s, g-(4 if off and a < 1000 else 0), b if not off else 0))
# round things: a plucked line that runs from beat to beat
for s, M in ((144, 'G5@0+6 D5@6+6 Bb5@12+6 G5@18+6 A5@24+6 F5@30+6 C6@36+6 A5@42+6'), (192, 'Bb5@0+6 G5@6+6 D6@12+6 Bb5@18+6 C6@24+3 A5@27+3 F5@30+3 A5@33+3 C6@36+3 Eb6@39+3 F6@42+6')): line('mag', M, s); line('ost', M, s, -12); line('ost', M, s)
[p('str', 'G3 Bb3 D4' if q < 4 else 'G3 Bb3 Eb4', 144+12*q, 3) for q in range(6)]
def cut(src, dst):
    """The recordings of the parts, cut and put together the same way. Every piece begins a little before its bar and rings on under the next one."""
    import numpy as np, soundfile as sf, glob; os.makedirs(dst, exist_ok=True)
    for f in sorted(glob.glob(src+'/*-[0-9].wav')):
        n = os.path.basename(f); part = n[:3]; y, sr = sf.read(f, dtype='float32', always_2d=True); F = sr/24.; o = np.zeros((int(END*F)+sr, y.shape[1]), np.float32); used = {}
        for j, (a, l, s, off) in enumerate(MAP):
            if part in off: continue
            k = used.get(s, 0); used[s] = k+1; before = j and MAP[j-1][2]+MAP[j-1][1] == s and part not in MAP[j-1][3]; after = j+1 < len(MAP) and s+l == MAP[j+1][2] and part not in MAP[j+1][3]; pre = 0 if before else int(.012*sr); ring = 0 if after else int(.5*sr); i0 = int(round(s*F))-pre; i1 = min(len(y), int(round((s+l)*F))+ring); x = y[max(0, i0):i1].copy(); x = x[:, ::-1] if k % 2 else x; e = np.ones(len(x), np.float32)
            if pre: e[:pre] = np.sin(np.linspace(0, np.pi/2, pre))**2
            if ring: r = min(ring+int(.02*sr), len(x)); e[-r:] = np.cos(np.linspace(0, np.pi/2, r))**2.4
            d = int(round(a*F))-pre+max(0, -i0); c = max(0, -d); x = (x*e[:, None])[c:]; d = max(0, d); o[d:d+len(x)] += x[:len(o)-d]
        sf.write(dst+'/'+n, o[:int((END+36)*F)], sr, subtype='PCM_24')
    print(len(glob.glob(dst+'/*.wav')), 'parts,', '%.1f s' % ((END+36)/24))
if __name__ == '__main__':
    from collections import Counter; print(Counter(n[0] for n in NOTES), len(HIT), 'hits, last note ends at', max(f+d for _, _, f, d in NOTES), 'of', END)
    if len(sys.argv) > 2: cut(*sys.argv[1:3])
