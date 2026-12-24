"""312-408: Dr. Kulkarni, from behind. Turns to the lens. Very slowly. And the Jain delegates?"""
from ten.committee.things import *
BOUNCES = (4, 2)
def build(F):
    FR = list(F); cam = begin(40); room(FR, fill=.9); stand_(FR); h = (37, 47, 38)
    K = lambda t, q, roll, fs, fo, e: (t, q[0], q[1], roll, q[2], fs, fo, e)
    pc = shots([K(309, por(3, 160, 78, 34, 104, 14), -3., 5., h, None), K(366, por(3, 168, 72, 29, 98, 14), 1., 4.5, h, smooth), K(394, por(3, 172, 68, 28, 94, 14), 1.5, 4.5, (40, 48, 38), None), K(400, por(3, 174, 60, 30, 58, 30), -4., 5., (42, 49, 38), crash), K(411, por(3, 174, 59, 30, 57, 30), -4., 5., (42, 49, 38), None)])
    Cam(cam, pc, FR); return None, lambda f: dict(bloom=.11, vig=.19, contrast=1.10, sat=1.03)
