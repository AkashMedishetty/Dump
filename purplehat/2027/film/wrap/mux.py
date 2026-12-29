"""Pictures and sound become films: python wrap/mux.py <folder with pictures> <sound.wav> <out.mp4> [hdr | sdr] [quality, crf] [fps, 60] [height]        /opt/phe/b3d
hdr: HEVC, 10 bit, HLG, BT.2020, as an iPhone writes it (without Dolby data). sdr: H.264 for every screen; from HDR pictures it is worked out from the same light."""
import sys, os, glob, subprocess as sp, numpy as np, cv2; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from concurrent.futures import ThreadPoolExecutor
from wrap import hdr
def main(folder, wav, out, kind='sdr', crf='17', fps='60', h=None):
    F = sorted(glob.glob(folder+'/[0-9]*.avif')) or sorted(glob.glob(folder+'/[0-9]*.jpg')); n = len(F); num = [int(os.path.basename(f).split('.')[0]) for f in F]; miss = sorted(set(range(num[0], num[-1]+1))-set(num)); assert not miss, 'missing: %s' % miss[:20]; a = F[0].endswith('.avif'); H, W = cv2.imread(F[0], -1).shape[:2]
    if kind == 'hdr': assert a, 'only HDR pictures make an HDR film'; fmt, v = 'rgb48le', ['-c:v', 'libx265', '-preset', os.environ.get('PRESET', 'medium'), '-crf', crf, '-pix_fmt', 'yuv420p10le', '-tag:v', 'hvc1', '-x265-params', 'log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:keyint=60:min-keyint=15'+(':'+os.environ['X265'] if os.environ.get('X265') else '')]; col = ['-colorspace', 'bt2020nc', '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-color_range', 'tv']; m = 'bt2020'
    else: fmt, v = 'rgb24', ['-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'slow'), '-crf', crf, '-pix_fmt', 'yuv420p', '-profile:v', 'high']; col = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']; m = 'bt709'
    vf = 'scale=%s:in_range=full:out_range=tv:out_color_matrix=%s:flags=lanczos+accurate_rnd+full_chroma_int' % ('-2:%s' % h if h else 'iw:ih', m); p = sp.Popen(['ffmpeg', '-v', 'error', '-nostdin' if False else '-y', '-f', 'rawvideo', '-pix_fmt', fmt, '-s', '%dx%d' % (W, H), '-r', fps, '-i', '-', '-i', wav, '-vf', vf, '-map', '0:v', '-map', '1:a', *v, *col, '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], stdin=sp.PIPE)
    def one(f):
        I = cv2.imread(f, -1)[..., 2::-1]
        if kind == 'hdr': return (np.uint16(np.minimum(I, 1023))*64+32).astype('<u2').tobytes()
        return (I if not a else np.uint8(np.clip(hdr.sdr(hdr.T10[np.minimum(I, 1023)]), 0, 1)*255+np.random.default_rng(1).random((H, W, 1)))).tobytes()
    with ThreadPoolExecutor(3) as ex:
        for i in range(0, n, 12): [p.stdin.write(b) for b in ex.map(one, F[i:i+12])]
    p.stdin.close(); assert p.wait() == 0; print(out, n, 'pictures', '%.2f s' % (n/float(fps)), '%.1f MB' % (os.path.getsize(out)/1e6))
if __name__ == '__main__': main(*sys.argv[1:])
