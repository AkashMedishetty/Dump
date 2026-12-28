"""The version to post: 1080 x 1920 and under a given size, out of the finished pictures (%04d.jpg from 0000 on), in two passes. It goes along with the previews, so that a film can be posted from a phone."""
import os, glob, subprocess as sp
VF = 'scale=-2:1920:in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p'
def post(ffmpeg, d, n, sound, out, mb=38.):
    s = n/24; kb = int((mb*8000-256*s)/s); log = out+'.pass'; part = out[:-4]+'.part.mp4'; pics = [ffmpeg, '-v', 'error', '-y', '-framerate', '24', '-start_number', '0', '-i', d+'/%04d.jpg']
    v = ['-frames:v', str(n), '-vf', VF, '-c:v', 'libx264', '-preset', 'slow', '-b:v', '%dk' % kb, '-maxrate', '%dk' % (kb*2.2), '-bufsize', '%dk' % (kb*3), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-passlogfile', log]
    for c in ([*pics, *v, '-pass', '1', '-an', '-f', 'null', '-'], [*pics, '-i', sound, *v, '-pass', '2', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', part]):
        r = sp.run(c, capture_output=True, text=True, stdin=sp.DEVNULL)
        if r.returncode: raise SystemExit('the version to post stopped: '+r.stderr[-600:])
    [os.remove(q) for q in glob.glob(glob.escape(log)+'*')]; os.replace(part, out); print('to post:', out, '%.1f MB' % (os.path.getsize(out)/1e6), flush=True)
