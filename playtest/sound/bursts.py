# bursts.py RAW RATE: the bursts in a recording of sbsteps.com (RAW: 16-bit stereo, as SDL's disk driver writes it;
# RATE its frames a second, 44100 for DOSBox): each burst's start, length, and highest and lowest sample on the left
# and on the right. Needs numpy (python3.13).
import numpy as np, sys
x = np.fromfile(sys.argv[1], '<i2').astype(int); x = x[:len(x)//2*2].reshape(-1, 2)
rate = int(sys.argv[2])
loud = np.abs(x).max(1) > 20
# a burst: loud samples no more than 50 ms apart
idx = np.nonzero(loud)[0]
if not len(idx): sys.exit('silence')
cuts = np.nonzero(np.diff(idx) > rate // 20)[0]
starts = np.concatenate(([idx[0]], idx[cuts + 1])); ends = np.concatenate((idx[cuts], [idx[-1]]))
print('%d bursts in %.1f s' % (len(starts), len(x) / rate))
for k, (s, e) in enumerate(zip(starts, ends)):
    seg = x[s:e + 1]
    print('%2d at %6.2f s, %.3f s: left %6d..%6d  right %6d..%6d' % (k, s / rate, (e - s + 1) / rate, seg[:, 0].max(), seg[:, 0].min(), seg[:, 1].max(), seg[:, 1].min()))
