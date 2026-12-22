# ravframerate.py SECONDS [X1 Y1 X2 Y2]: Wake of the Ravager's framerate.py: walks the party back and forth between
# game points (X1,Y1) and (X2,Y2) (ravclick.py; default 130,20 and 130,170: up and down the street of
# ravager-after-ambush) for SECONDS, out of a fight, and
# reports the page flips a second (DSCLOG2's flip_waits), the frames steady pace left undrawn (pace_skipped),
# the steps run and lost (pace_ran, pace_lost: steady pace on only), the game's clock (DS:145Eh, 96 a second),
# the leader's map units walked a second while walking (the waits at a target left out; its place the map
# record's +3, +5 from DS:67BBh, as ravgo.py reads) and DOSBox's CPU. The running sequel ($WORK/rav.pid).
import sys, os, time, struct, argparse, subprocess
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
sys.path.insert(0, PT)
from dsloader.__main__ import connect
from dsloader import game
import ravtail
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest'); os.environ.setdefault('DISPLAY', ':55')
secs = float(sys.argv[1]); x1, y1, x2, y2 = (int(v) for v in (sys.argv[2:6] if len(sys.argv) > 5 else (130, 20, 130, 170)))
pid = int(open(os.path.join(WORK, 'rav.pid')).read())
g = connect(argparse.Namespace(pid=pid, host_base=None)); ds = game.find_data_segment(g)
sym = ravtail.symbols()[0]
labels = {k: v for sec in sym.values() for k, v in sec.items()}
seg = struct.unpack('<H', g.read(0xF5 * 4 + 2, 2))[0]
def word(name):
    return struct.unpack('<H', g.read(seg * 16 + labels[name], 2))[0]
def leader():
    cx, cy = struct.unpack('<HH', g.read(ds * 16 + 0x1408, 4))
    for i in range(4):
        x, yy = struct.unpack_from('<HH', g.read(ds * 16 + 0x67BB + 0x25 * i, 0x25), 3)
        if 0 <= x - cx < 330 and 0 <= yy - cy < 210:
            return x, yy
    return 0, 0
def snap():
    x, yy = leader()
    clock, = struct.unpack('<I', g.read(ds * 16 + 0x145E, 4))
    return (time.monotonic(), word('flip_waits'), word('pace_skipped'), word('pace_ran'), word('pace_lost'),
            clock, x, yy, word('main_ticks'))
cpu0 = sum(int(v) for v in open(f"/proc/{pid}/stat").read().split()[13:15])
first = last = snap(); walked = 0; moving = 0.0; target = 0; next_click = 0.0
while time.monotonic() - first[0] < secs:
    if time.monotonic() >= next_click:
        subprocess.run(['python3', os.path.join(PT, 'ravclick.py'), str((x1, x2)[target]), str((y1, y2)[target])], capture_output=True)
        target ^= 1; next_click = time.monotonic() + 3.0
    time.sleep(0.25)
    s = snap()
    step = abs(s[6] - last[6]) + abs(s[7] - last[7])
    if 0 < step < 200:  # (the leader's speed while walking: the waits at a target, and a change of leader, left out)
        walked += step; moving += s[0] - last[0]
    last = s
end = snap()
cpu1 = sum(int(v) for v in open(f"/proc/{pid}/stat").read().split()[13:15])
dt = end[0] - first[0]
d = lambda i: (end[i] - first[i]) % 65536
print(f"{dt:.1f} s: page flips {d(1) / dt:.1f}/s, undrawn (steady pace) {d(2) / dt:.1f}/s, main loop {d(8) / dt:.0f}/s; "
      f"game clock {((end[5] - first[5]) & 0xFFFFFFFF) / dt:.0f}/s, steps run {d(3) / dt:.0f}/s, lost while drawing "
      f"{d(4) / dt:.0f}/s (steady pace on only); walking {walked / max(moving, 0.01):.0f} map units/s; "
      f"DOSBox CPU {100 * (cpu1 - cpu0) / os.sysconf('SC_CLK_TCK') / dt:.0f}%")
