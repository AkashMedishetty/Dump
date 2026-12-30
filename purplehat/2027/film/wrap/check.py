"""Is a finished film whole? python wrap/check.py <film.mp4> <folder with its pictures> <how many> [fps 60] [step 240]        /opt/phe/b3d
Format and colour flags; the number of pictures and an even beat of their times; and at every seam between two pieces (the four pictures around every multiple of step) and at the very end: is it the right picture, and how close to the original?"""
import sys, os, json, subprocess as sp, numpy as np, cv2; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from concurrent.futures import ThreadPoolExecutor
from wrap import hdr
cv2.setNumThreads(1); run = lambda *a: sp.run(a, capture_output=True, stdin=sp.DEVNULL).stdout
def main(F, K, N, fps='60', step='240'):
    N, R, S = int(N), float(fps), int(step); J = json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', F)); V, A = [[s for s in J['streams'] if s['codec_type'] == t] for t in ('video', 'audio')]; v = V[0]; H = v.get('color_transfer') == 'arib-std-b67'; W, h = v['width'], v['height']
    print(os.path.basename(F), '%.1f MB' % (int(J['format']['size'])/1e6), v['codec_name'], v.get('profile'), v['codec_tag_string'], '%dx%d' % (W, h), v['r_frame_rate'], v['pix_fmt'], v.get('color_primaries'), v.get('color_transfer'), v.get('color_space'), v.get('color_range'), '| video %s s, sound %s s %s %s Hz' % (v['duration'], A[0]['duration'], A[0]['codec_name'], A[0]['sample_rate']))
    p = np.sort(np.array([float(x.strip(',')) for x in run('ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', F).decode().split()])); d = np.diff(p); print('pictures %d of %d, first at %.4f s, steps %.5f to %.5f s: %s' % (len(p), N, p[0], d.min(), d.max(), 'even' if len(p) == N and abs(d-1/R).max() < 2e-4 else 'UNEVEN'))
    w, z = 270, 480
    def true(n): x = cv2.resize(hdr.read('%s/%04d.avif' % (K, n)), (w, z), interpolation=cv2.INTER_AREA); return np.clip(hdr.sdr(x), 0, 1)
    def got(a, n):
        f = 'zscale=t=linear:npl=203,' if 0 else ''; b = run('ffmpeg', '-v', 'error', '-ss', '%.5f' % max(0, a/R-.25/R), '-i', F, '-frames:v', str(n), '-vf', f+('scale=in_color_matrix=bt2020:in_range=tv:out_range=full:flags=accurate_rnd+full_chroma_int,format=rgb48le' if H else 'scale=in_color_matrix=bt709:in_range=tv:out_range=full:flags=accurate_rnd+full_chroma_int,format=rgb24'), '-f', 'rawvideo', '-')
        I = np.frombuffer(b, '<u2' if H else np.uint8).reshape(-1, h, W, 3); o = []
        for i in I: x = cv2.resize(hdr.T64[i] if H else np.float32(i)/255, (w, z), interpolation=cv2.INTER_AREA); o.append(np.clip(hdr.sdr(x), 0, 1) if H else x)
        return o
    def seam(k):
        a = min(k, N-2)-2 if k else 0; a = min(a, N-4); G = got(a, 4); r = []
        if len(G) != 4: return k, None
        T = {n: true(n) for n in range(max(0, a-1), min(N, a+5))}
        for i, g in enumerate(G): L = {n: 10*np.log10(1/max(1e-9, float(((g-t)**2).mean()))) for n, t in T.items()}; b = max(L, key=L.get); r.append((a+i, b, L[a+i], L[b]))
        return k, r
    bad = 0; P = []
    with ThreadPoolExecutor(3) as ex:
        for k, r in ex.map(seam, sorted({*range(0, N, S), N})):
            if r is None: print('seam at', k, 'could not be read'); bad += 1; continue
            for n, b, x, y in r: P.append(x); q = b != n and y-x > .15; bad += q; q and print('picture %d looks like %d (%.1f / %.1f dB)' % (n, b, x, y))
    print('%d pictures at the seams: likeness middle %.1f dB, lowest %.1f dB, wrong ones: %d' % (len(P), np.median(P), min(P), bad))
if __name__ == '__main__': main(*sys.argv[1:])
