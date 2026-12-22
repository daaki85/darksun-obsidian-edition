# 2026-12-13-sound-levels-cdmatch.py REF.raw REF_RATE OTHER.raw OTHER_RATE: two recordings of the same CD track (16-bit
# stereo, SDL's disk driver) lined up, and the level of the second against the first, left and right. Needs numpy.
import numpy as np, sys
def load(f, rate):
    x = np.fromfile(f, '<i2').astype(float); x = x[:len(x)//2*2].reshape(-1, 2)
    return x, rate
a, ra = load(sys.argv[1], int(sys.argv[2]))     # reference (DOSBox)
b, rb = load(sys.argv[3], int(sys.argv[4]))     # the program
# the program's at the reference's rate (straight lines between its samples)
t = np.arange(0, len(b) - 1, rb / ra)
bi = np.stack([np.interp(t, np.arange(len(b)), b[:, c]) for c in (0, 1)], 1)
# find the lag with a coarse search on the envelopes, then a fine one on the samples
def env(x, n=441): m = np.abs(x.mean(1)); return m[:len(m)//n*n].reshape(-1, n).mean(1)
ea, eb = env(a), env(bi)
ea -= ea.mean(); eb -= eb.mean()
c = np.correlate(ea, eb, 'full'); lag = (c.argmax() - (len(eb) - 1)) * 441
print('coarse lag %.2f s' % (lag / ra))
# fine: a 4 s chunk of the reference from its middle against the program's near the coarse lag
mid = len(a) // 2; n = 4 * ra
ref = a[mid:mid + n].mean(1)
best = (-2, 0)
for d in range(-1500, 1501):
    s = mid - lag + d
    if s < 0 or s + n > len(bi): continue
    seg = bi[s:s + n].mean(1)
    r = (ref * seg).sum() / np.sqrt((ref ** 2).sum() * (seg ** 2).sum())
    if r > best[0]: best = (r, d)
r, d = best; off = -lag + d
print('fine: r = %.4f at %+d samples' % (r, d))
# the level over everything the two share, from 12 s into the reference (past the start-up's noises)
s0 = 12 * ra; s1 = min(len(a), len(bi) - off) - ra
A = a[s0:s1]; B = bi[s0 + off:s1 + off]
for name, ch in (('left', 0), ('right', 1)):
    g = (A[:, ch] * B[:, ch]).sum() / (A[:, ch] ** 2).sum()
    rr = (A[:, ch] * B[:, ch]).sum() / np.sqrt((A[:, ch] ** 2).sum() * (B[:, ch] ** 2).sum())
    print('%s: %.1f s shared, the program at %.4f of the reference (%+.3f dB), r = %.4f; RMS %.2f against %.2f dBFS; loudest %d against %d' % (
        name, (s1 - s0) / ra, g, 20 * np.log10(abs(g)), rr,
        20 * np.log10(np.sqrt((B[:, ch] ** 2).mean()) / 32768), 20 * np.log10(np.sqrt((A[:, ch] ** 2).mean()) / 32768),
        np.abs(B[:, ch]).max(), np.abs(A[:, ch]).max()))
