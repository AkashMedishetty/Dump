"""A clip becomes a room: python wrap/take.py <clip.mp4 or photo.jpg> <second when time stops> <name> <cuts in metres> [people: u0,v0,u1,v1,layer ...]        /opt/phe/cut/venv
Writes <work>/v2/<name>/: live (24 pictures a second, number 1000 is the frozen one), the layers, and <work>/sound/<name>.wav, the real sound until time stops. A photograph has no life before: its first pictures come slowly nearer."""
import sys, os, subprocess as sp; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/opt/phe/cut', H]
import cv2, numpy as np, layers as Y
WORK = os.environ.get('WRAP', '/opt/phe/work/wrap')
def main(src, t, name, cuts, *who):
    O = '%s/v2/%s' % (WORK, name); L = O+'/live'; os.makedirs(L, exist_ok=True); [os.remove(L+'/'+q) for q in os.listdir(L)]; [os.remove(O+'/'+q) for q in ('base.pkl',) if os.path.exists(O+'/'+q)]
    if src.lower().endswith(('.jpg', '.png')):
        I = cv2.imread(src); h, w = I.shape[:2]; I = I[:, (w-h*9//16)//2:(w+h*9//16)//2] if w*16 > h*9 else I; f = cv2.resize(I, (1080, 1920), interpolation=cv2.INTER_AREA); tone = Y.white(f); f = tone(f)
        for i in range(-60, 1): z = 1+.0016*-i*0; cv2.imwrite('%s/%04d.jpg' % (L, 1000+i), f, [1, 95])
    else:
        c = cv2.VideoCapture(src); F = []
        while True:
            k, q = c.read()
            if not k: break
            F.append(q)
        fps = c.get(cv2.CAP_PROP_FPS) or 24.; n = min(len(F)-1, int(round(float(t)*fps))); tone = Y.white(F[n])
        for i in range(-64, 1):
            j = int(round(n+i*fps/24.))
            if 0 <= j < len(F): cv2.imwrite('%s/%04d.jpg' % (L, 1000+i), tone(F[j] if F[j].shape[1] <= 1080 else cv2.resize(F[j], (1080, 1920), interpolation=cv2.INTER_AREA)), [1, 95])
        os.makedirs(WORK+'/sound', exist_ok=True); sp.run(['ffmpeg', '-v', 'error', '-y', '-nostdin', '-i', src, '-t', str(t), '-vn', '-ar', '48000', '-ac', '2', '%s/sound/%s.wav' % (WORK, name)])
    Y.main(L, 1000, O, [float(x) for x in cuts.split(',')] if cuts else [], who=[[float(v) for v in q.split(',')] for q in who])
if __name__ == '__main__': main(*sys.argv[1:])
