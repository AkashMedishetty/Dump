"""python look.py <module:function> <out.jpg> <pct> <spp>: one picture of a thing (for building sets). The function returns kwargs for the camera"""
import sys, importlib; sys.path[:0] = [__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))]
from remember.film import start
from ten.kit import *
from phe3d import grade as G
from phe3d.core import shoot
m, f = sys.argv[1].split(':'); sc = start(int(sys.argv[3]), int(sys.argv[4])); k = getattr(importlib.import_module(m), f)(); cam = bpy.context.scene.camera; Cam(cam, lambda f: k, [0]); sc.frame_set(0); shoot('/tmp/look.exr'); G.save(sys.argv[2], G.finish3(G.load('/tmp/look.exr'), 0, clean=1., contrast=1.08, bloom=.07, vig=.12))
