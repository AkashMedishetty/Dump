"""A shot of a film with more pictures a second, to compare. FILM=nextroom python ten/smooth.py <shot> <i0> <i1> <percent> <samples> <folder> <pictures a second>
Picture i shows the moment i*24/fps frames after the beginning of the shot. All movements are functions of time, so the keys are simply written closer together; the shutter stays as long as it was.
python ten/smooth.py compare <shot> <folder with 24> <folder with more> <fps> <sound> <out.mp4>: first both at once (above and below), then one after the other."""
import sys, os, time, subprocess as sp; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H)]
def span(name): from ten import film; return next((a, b) for s, a, b in film.CUTS if s == name)
def run(name, i0, i1, pct, spp, out, fps):
    from remember.film import start
    from remember import hall
    from phe3d import grade as G
    from phe3d.core import shoot
    from ten import film
    a, b = span(name); k = 24./fps; todo = [i for i in range(i0, i1) if not os.path.exists('%s/%04d.jpg' % (out, i))]; os.makedirs(out, exist_ok=True)
    if not todo: return
    T = [a+k*i for i in range(min(todo)-3, max(todo)+4)]; sc = start(pct, spp); t0 = time.time(); each, gr = film.build(name)(T); hall.thrift(); print('built in %.1f s' % (time.time()-t0), flush=True); t0 = time.time(); look = getattr(film.E, 'LOOK', dict(clean=1.))
    for i in todo:
        t = a+k*i; n = int(t+1e-6); sc.frame_set(n, subframe=max(0., t-n)); each and each(t); p = '%s/.%04d' % (out, i); shoot(p+'.exr'); G.save(p+'.jpg', G.finish3(G.load(p+'.exr'), i, **{**look, **gr(t)})); os.replace(p+'.jpg', '%s/%04d.jpg' % (out, i)); os.remove(p+'.exr')
    print('a picture %.1f s' % ((time.time()-t0)/len(todo)), flush=True)
def compare(name, d24, dn, fps, sound, out, W=1080):
    import numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
    from ten.nextroom.laptop import ffmpeg
    a, b = span(name); n = int((b-a)*fps/24); h = W*16//9; F = ImageFont.truetype('/opt/phe/ttf/AnekLatin-ExpandedSemiBold.ttf', W*46//1080)
    def label(t):
        l, u, r, d = F.getbbox(t); im = Image.new('RGBA', (r-l+W*56//1080, W*84//1080), (255, 255, 255, 255)); ImageDraw.Draw(im).text(((im.width-(r-l))//2-l, (im.height-(d-u))//2-u), t, font=F, fill=(42, 13, 110, 255)); return np.asarray(im.convert('RGB'))[..., ::-1]
    L = {24: label('24 fps'), fps: label('%d fps' % fps)}
    def pic(i, q): im = cv2.imread('%s/%04d.jpg' % ((d24, a+min(b-a-1, int(i*24/fps+1e-6))) if q == 24 else (dn, i))); return im if im.shape[1] == W else cv2.resize(im, (W, h), interpolation=cv2.INTER_AREA)
    def put(im, q, y): l = L[q]; x = W*90//1080; im[y:y+l.shape[0], x:x+l.shape[1]] = l; return im
    c = ['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, h), '-r', str(fps), '-i', '-']; s = (b-a)/24.; c += ['-ss', str(a/24.), '-t', str(s), '-i', sound]*3 if os.path.exists(sound) else []
    c += ['-filter_complex', '[1:a][2:a][3:a]concat=n=3:v=0:a=1[a]', '-map', '0:v', '-map', '[a]', '-c:a', 'aac', '-b:a', '160k'] if os.path.exists(sound) else []
    q = sp.Popen([ffmpeg(), '-v', 'error', '-y', *c, '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], stdin=sp.PIPE); y0 = h*230//1920
    for i in range(n): m = h//4; u, v = pic(i, 24)[m-m//3:m-m//3+h//2-4], pic(i, fps)[m-m//3:m-m//3+h//2-4]; im = np.full((h, W, 3), 255, np.uint8); im[:h//2-4] = u; im[h//2+4:] = v; q.stdin.write(put(put(im, 24, y0), fps, h//2+4+W*60//1080).tobytes())
    for k_ in (24, fps):
        for i in range(n): q.stdin.write(put(pic(i, k_).copy(), k_, y0).tobytes())
    q.stdin.close(); return q.wait()
if __name__ == '__main__':
    if sys.argv[1] == 'compare': s, d, e, f, snd, o = sys.argv[2:8]; sys.exit(compare(s, d, e, int(f), snd, o))
    n, a, b, p, s, o, f = sys.argv[1:8]; run(n, int(a), int(b), int(p), int(s), o, int(f))
