"""dec.py <tokens.npy> [parts]: tokens to sound, two parts at a time."""
import sys; sys.path.insert(0, '/opt/phe/mrt'); from fast import *; import soundfile as sf
f = sys.argv[1]; T = np.load(f); d = os.path.dirname(f); P_ = os.path.basename(f)[:-4].split('_') if not os.path.basename(f).startswith('tokens-') else [q+'-1' for q in os.path.basename(f)[7:-6].split('-')]; only = sys.argv[2].split(',') if len(sys.argv) > 2 else P_; k = [i for i, p in enumerate(P_) if p in only or p.split('-')[0] in only]; t = time.time()
for a in range(0, len(k), 2):
    W = decode(T[k[a:a+2]])*.5                                                              # the model plays loud: half the level keeps the peaks whole
    for j, i in enumerate(k[a:a+2]): sf.write('%s/%s.wav' % (d, P_[i]), W[j], 48000, subtype='PCM_24'); print(P_[i], 'peak %.2f' % np.abs(W[j]).max(), 'after %.0f s' % (time.time()-t), flush=True)
print('all decoded', flush=True)
