"""The short versions, made from the film's own frames and its own score. Every join falls on the beat grid, so nothing is slipped or stretched.
python cuts.py <folder with the graded frames> <15|6> <out.mp4>"""
import os, sys, subprocess, tempfile; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/sound')
import numpy as np, soundfile as sf
# (first frame, frame after the last); a single number is a frame that is held
CUT = {
    15: [(0, 90), (234, 284)]+[283]*4+[(408, 624)],                 # the chair, names, tea, the switch; the h and the E are built, the last dot is missing
    6: [(0, 50), (542, 610)]+[608]*14+[(612, 624)]}                 # the chair, then the name, whose last dot is the chair
# the same cut for the ear: (first frame, last frame) in the score; the sound of a held picture runs on by itself
EAR = {15: [(0, 90), (234, 288), (408, 624)], 6: [(0, 50), (542, 636)]}
def ear(k, out):
    import score, kit; from orch import SR, master
    score.SEC = 29.5; t = tempfile.mktemp('.wav'); x = score.main(t); os.remove(t); f = lambda n: int(round(n/24*SR)); lead, X = f(.35), int(.007*SR); y = np.zeros((f(k*24), 2), np.float32); p = 0
    for i, (a, b) in enumerate(EAR[k]):
        s, e = f(a)-(lead if i else 0), f(b)-(lead if i < len(EAR[k])-1 else 0); g = x[s:e+(X if i < len(EAR[k])-1 else 0)].copy(); q = p-(lead if i else 0)
        if i: g[:X] *= np.linspace(0, 1, X)[:, None]**.5
        if i < len(EAR[k])-1: g[-X:] *= np.linspace(1, 0, X)[:, None]**.5
        n = min(len(g), len(y)-q); y[q:q+n] += g[:n]; p += f(b)-f(a)
    sf.write(out, master(y, k, -14., -1.8, 32), SR, subtype='PCM_24')
def eye(k): return [f for c in CUT[k] for f in ([c] if isinstance(c, int) else range(*c))]
if __name__ == '__main__':
    src, k, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; F = eye(k); assert len(F) == k*24, len(F); T = tempfile.mkdtemp(); ear(k, T+'/a.wav')
    if src == '-': os.replace(T+'/a.wav', out); sys.exit()
    for i, f in enumerate(F): os.symlink('%s/%04d.jpg' % (os.path.abspath(src), f), '%s/%04d.jpg' % (T, i))
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', T+'/%04d.jpg', '-i', T+'/a.wav', '-c:v', 'libx264', '-vf', 'scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p', '-crf', '14', '-preset', 'slow', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '320k', '-shortest', '-movflags', '+faststart', out])
