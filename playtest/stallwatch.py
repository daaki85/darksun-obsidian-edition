# stallwatch.py SECONDS: on the recompiled program, its status record (F000:FF40: the window's clock, the game's
# functions entered) read every millisecond for SECONDS, saying when either stood still over 0.1 s: a stall seen.
import os, sys, struct, time
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'live.py'); exec(open(__file__).read())
secs = float(sys.argv[1]); out = []
end = time.monotonic() + secs
while time.monotonic() < end:
    r = g.read(0xFFF40, 40)
    out.append((time.monotonic(), struct.unpack_from('<III', r, 8), struct.unpack_from('<I', r, 28)[0]))
    time.sleep(0.001)
lastwin = lastfn = None; t0 = out[0][0]
win_since = fn_since = t0
for t, (win, fn, ticks), pm in out:
    if win != lastwin:
        if t - win_since > 0.1: print('window clock still %.3f s, until t=%.3f' % (t - win_since, t - t0))
        lastwin, win_since = win, t
    if fn != lastfn:
        if t - fn_since > 0.1: print('game functions still %.3f s, until t=%.3f' % (t - fn_since, t - t0))
        lastfn, fn_since = fn, t
print('samples', len(out))
