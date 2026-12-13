# 2026-12-13-sound-levels-fmmatch.py A.raw A_RATE B.raw B_RATE: two recordings of the same FM music lined up by their
# loudness curves (two emulations of the chip do not match sample for sample), and their RMS levels compared, whole
# and by ten seconds. Needs numpy.
import numpy as np, sys
def load(f, rate):
    x = np.fromfile(f, '<i2').astype(float); x = x[:len(x)//2*2].reshape(-1, 2).mean(1)
    n = rate // 50                                   # 20 ms steps
    p = (x[:len(x)//n*n].reshape(-1, n) ** 2).mean(1)
    return x, p
a, pa = load(sys.argv[1], int(sys.argv[2])); b, pb = load(sys.argv[3], int(sys.argv[4]))
ea = np.sqrt(pa); eb = np.sqrt(pb)
c = np.correlate(ea - ea.mean(), eb - eb.mean(), 'full'); lag = c.argmax() - (len(eb) - 1)
print('lag %.2f s (the second recording later by that)' % (-lag / 50))
s = max(0, lag); A = pa[s + 150:]; B = pb[s - lag + 150:]; n = min(len(A), len(B)) - 50; A = A[:n]; B = B[:n]
r = np.corrcoef(np.sqrt(A), np.sqrt(B))[0, 1]
db = lambda p: 10 * np.log10(p.mean()) - 20 * np.log10(32768)
print('%.1f s shared: RMS %.2f dBFS against %.2f dBFS: the second %+.2f dB; loudness curves r = %.3f' % (n / 50, db(A), db(B), db(B) - db(A), r))
for k in range(0, n - 499, 500):
    print('  %3d s: %.2f against %.2f (%+.2f dB)' % (k / 50, db(A[k:k+500]), db(B[k:k+500]), db(B[k:k+500]) - db(A[k:k+500])))
