"""Where every corner of every pass is, eight times a frame: python ten/passes/track.py <out.json>. Pixels of 1080 x 1920. For each step of time: {pass: [face corners, window corners]}, clockwise from the top left."""
import os, sys, json; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]; os.environ['FILM'] = 'passes'
from ten.passes.row import *
from mathutils import Quaternion
from ten.passes.edit import *
def view(k): return ((Vector(k['at'])-Vector(k['loc'])).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(k['roll']))).to_matrix()          # exactly as remember.rig.Cam turns the lens
def px(p, k, R): q = R.inverted() @ (Vector(p)-Vector(k['loc'])); f = k['lens']/36.*1920; return [round(540+f*q.x/-q.z, 2), round(960-f*q.y/-q.z, 2)]
if __name__ == '__main__':
    F0 = [(-W/2, H/2-TOP), (W/2, H/2-TOP), (W/2, -H/2), (-W/2, -H/2)]; w, h = WIN; F1 = [(-w/2, WIN_Y+h/2), (w/2, WIN_Y+h/2), (w/2, WIN_Y-h/2), (-w/2, WIN_Y-h/2)]; out = []
    for v in range(N):
        S = []
        for j in range(-4, STEP*8+5):
            t = j/8.; k = lens(t, v); R = view(k); S.append({str(i): [[px(pose(i, t, v) @ Vector((x, -.012, z)), k, R) for x, z in Q] for Q in (F0, F1)] for i in (-1, 0, 1, 2, 3)})
        out.append(dict(first=-4, per=8, steps=S))
    json.dump(dict(size=[1080, 1920], frames=STEP, variations=out), open(sys.argv[1], 'w')); print('written', len(out), len(out[0]['steps']))
