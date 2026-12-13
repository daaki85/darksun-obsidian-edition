# soundlevels.py [--sequel] [--pid PID] [--rate HZ] [--gap S] N...: play each sound N and print how loud it came out in
# the recording PT_AUDIO names (start.sh's, ravstart.sh's, start_recomp.sh's or ravload_recomp.sh's): the loudest
# sample, the loudest 400 ms RMS in dBFS and the stretch's bytes, for comparing one engine's level with another's
# (DOSBox 0.74 against Dark Sun Recompiled: logs/2026-12-13-recompiled-sound-levels.md). Shattered Lands' sounds go
# through DSCLOG's SOUND_REQ as playsound.py's, the sequel's (--sequel) through DSCLOG2's as ravsound.py's. PID is
# the game's process (default: the kit's own, `dsun.pid`, or `rav.pid` with --sequel). HZ is the recording's rate:
# 44100 for DOSBox (the default), 49716 for the recompiled program. S seconds (default 3) are left after each
# sound. Needs numpy (python3.13). Run from playtest/ with the game on the map.
import argparse, os, struct, sys, time
import numpy as np
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PT); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
a = argparse.ArgumentParser()
a.add_argument('numbers', nargs='+', type=int); a.add_argument('--sequel', action='store_true')
a.add_argument('--pid', type=int); a.add_argument('--rate', type=int, default=44100)
a.add_argument('--gap', type=float, default=3.0)
a = a.parse_args()
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
audio = os.environ.get('PT_AUDIO') or sys.exit('PT_AUDIO does not name the recording')
pid = a.pid or int(open(os.path.join(WORK, 'rav.pid' if a.sequel else 'dsun.pid')).read().split()[0])
if a.sequel:
    from dsloader.__main__ import connect
    g = connect(argparse.Namespace(pid=pid, host_base=None))
    hdr = struct.unpack('<H', g.read(0xF5 * 4 + 2, 2))[0] * 16      # (DSCLOG2's segment, its header at 0)
else:
    from hostbase import connect
    g = connect(pid)
    mem = g.read(0, 0x110000)
    hdr = next(i for i in range(0, len(mem), 16) if mem[i:i + 8] == b'DSCLOGvf')
word = lambda at: struct.unpack('<H', g.read(hdr + at, 2))[0]
db = lambda v: 20 * np.log10(max(v, 1e-9) / 32768)
frame = 4                                                           # (16-bit stereo)
for n in a.numbers:
    before = os.path.getsize(audio) // frame * frame
    g.write(hdr + 1822, struct.pack('<H', n))                       # (SOUND_REQ, in both helpers)
    for _ in range(40):
        time.sleep(0.1)
        if word(1822) == 0xFFFF:
            break
    took = word(1822) == 0xFFFF
    time.sleep(a.gap)
    after = os.path.getsize(audio) // frame * frame
    x = np.fromfile(audio, '<i2', (after - before) // 2, offset=before).astype(float).reshape(-1, 2)
    peak = int(np.abs(x).max()) if len(x) else 0
    mono = x.mean(1); w = int(a.rate * 0.4)
    if len(mono) > w:
        c = np.concatenate(([0.0], np.cumsum(mono ** 2)))
        rms = np.sqrt((c[w:] - c[:-w]).max() / w)
    else:
        rms = np.sqrt((mono ** 2).mean()) if len(mono) else 0.0
    lasted = np.nonzero(np.abs(x).max(1) > max(peak, 1) * 0.02)[0]
    print('%3d %s peak %5d (%6.2f dBFS), loudest 400 ms RMS %6.2f dBFS, heard for %.2f s, bytes %d-%d' % (
        n, 'played   ' if took else 'NOT TAKEN', peak, db(peak), db(rms),
        (lasted[-1] - lasted[0] + 1) / a.rate if len(lasted) else 0.0, before, after))
