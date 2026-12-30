"""The films grow while their pictures are still being drawn: python wrap/grow.py <folder with pictures> <how many> <sound.wav> <folder for pieces> <name> [height 3840] [fps 60]        /opt/phe/b3d
Pieces of 240 pictures (4 s), each as 4K HDR, 1080 HDR and 1080 for every screen, in one pass over the pictures; a piece starts as soon as all its pictures are there. At the end the pieces are joined without encoding again and get their sound:
<name>-4k-hdr.mp4, <name>-1080-hdr.mp4, <name>-1080-sdr.mp4. Can be started again at any time. After a correction: remove the pieces concerned (<kind>-<number>.mp4) and start it again. Quality: Q4K, QHDR, QSDR (crf)."""
import sys, os, time, subprocess as sp, numpy as np, cv2; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from concurrent.futures import ThreadPoolExecutor
from wrap import hdr
cv2.setNumThreads(1); S = 240; E = os.environ.get; say = lambda *a: print(time.strftime('%H:%M', time.gmtime()), *a, flush=True)
X = 'log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:keyint=60:min-keyint=15:open-gop=0'
HLG, SDR = ['-colorspace', 'bt2020nc', '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-color_range', 'tv'], ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
q = (np.arange(-5, 7)-.5)/2; LZ = np.sinc(q)*np.sinc(q/3); LZ = np.float32(LZ/LZ.sum())                    # half size, Lanczos 3
def half(I): return cv2.sepFilter2D(I, cv2.CV_32F, LZ, LZ, anchor=(5, 5), borderType=cv2.BORDER_REPLICATE)[::2, ::2]
def one(f, dots):
    I = np.minimum(cv2.imread(f, -1)[..., 2::-1], 1023); J = np.uint16(np.clip(half(np.ascontiguousarray(I))*64+.5, 0, 65472)); z = np.clip(hdr.sdr(hdr.T64[J]), 0, 1)
    return (np.uint16(I)*64+32).astype('<u2').tobytes(), np.uint8(z*255+dots).tobytes()
def piece(K, N, SEG, k, H, fps):
    a, b = k*S, min(N, (k+1)*S); W = H*9//16; h, w = H//2, W//2; t = time.time(); T = ['%s/.%s-%03d.mp4' % (SEG, c, k) for c in ('4k', 'hdr', 'sdr')]; sc = 'in_range=full:out_range=tv:out_color_matrix=bt2020:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p10le'
    A = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', '%dx%d' % (W, H), '-r', fps, '-i', '-', '-filter_complex', '[0:v]split=2[a][b];[a]scale=iw:ih:%s[x];[b]scale=%d:%d:%s[y]' % (sc, w, h, sc),
        '-map', '[x]', '-c:v', 'libx265', '-preset', 'fast', '-crf', E('Q4K', '18'), '-tag:v', 'hvc1', '-x265-params', X, *HLG, T[0], '-map', '[y]', '-c:v', 'libx265', '-preset', 'medium', '-crf', E('QHDR', '20'), '-tag:v', 'hvc1', '-x265-params', X, *HLG, T[1]], stdin=sp.PIPE)
    B = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (w, h), '-r', fps, '-i', '-', '-vf', 'scale=iw:ih:in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int', '-c:v', 'libx264', '-preset', 'medium', '-crf', E('QSDR', '20'), '-g', '120', '-pix_fmt', 'yuv420p', '-profile:v', 'high', *SDR, T[2]], stdin=sp.PIPE)
    dots = np.random.default_rng(1).random((h, w, 1))
    with ThreadPoolExecutor(2) as ex:
        for i in range(a, b, 4):
            for x, y in ex.map(lambda n: one('%s/%04d.avif' % (K, n), dots), range(i, min(b, i+4))): A.stdin.write(x); B.stdin.write(y)
    A.stdin.close(); B.stdin.close(); assert A.wait() == 0 and B.wait() == 0
    for p in T: n = int(sp.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p], capture_output=True, text=True, stdin=sp.DEVNULL).stdout.strip().strip(',')); assert n == b-a, (p, n)
    for p in T: os.rename(p, p.replace('/.', '/'))
    say('piece %d (%d to %d): %.0f s, %s MB' % (k, a, b, time.time()-t, ' '.join('%.1f' % (os.path.getsize(p.replace('/.', '/'))/1e6) for p in T)))
def main(K, N, WAV, SEG, NAME, H='3840', fps='60'):
    N, H = int(N), int(H); os.makedirs(SEG, exist_ok=True); n = -(-N//S); have = lambda k: all(os.path.exists('%s/%s-%03d.mp4' % (SEG, c, k)) for c in ('4k', 'hdr', 'sdr')); full = lambda k: all(os.path.exists('%s/%04d.avif' % (K, i)) for i in range(k*S, min(N, (k+1)*S)))
    while True:
        L = [k for k in range(n) if not have(k)]
        if not L: break
        R = [k for k in L if full(k)]
        if R: piece(K, N, SEG, R[0], H, fps)
        elif E('ONCE'): say('%d of %d pieces' % (n-len(L), n)); return
        else: time.sleep(10)
    for c, o in (('hdr', '1080-hdr'), ('sdr', '1080-sdr'), ('4k', '4k-hdr')):
        t = '%s/%s.txt' % (SEG, c); open(t, 'w').write(''.join("file '%s/%s-%03d.mp4'\n" % (os.path.abspath(SEG), c, k) for k in range(n))); o = '%s-%s.mp4' % (NAME, o)
        sp.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-f', 'concat', '-safe', '0', '-i', t, '-i', WAV, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', *(['-tag:v', 'hvc1'] if c != 'sdr' else []), '-c:a', 'aac', '-b:a', '256k', '-t', '%.6f' % (N/float(fps)), '-movflags', '+faststart', o], check=True)
        m = sp.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets,duration', '-of', 'csv=p=0', o], capture_output=True, text=True, stdin=sp.DEVNULL).stdout.strip(); say(o, 'pictures and seconds:', m, '%.1f MB' % (os.path.getsize(o)/1e6))
    say('FILMS DONE')
if __name__ == '__main__': main(*sys.argv[1:])
