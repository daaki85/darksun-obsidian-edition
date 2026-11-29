# onfeet.py [--rav] [SECONDS]: party members (not the leader) resting 0.8 s or more within 16 pixels of a creature's
# feet on the map, watched for SECONDS (default 5): the check for a member drawn into someone (Reyhan in the
# Ravager's Roost, 2026-11-29). Creatures: things 4 and on, drawn, not hidden, their draw entry's flag 4, taken at
# the start. Prints the leader, any (member, thing): (member's feet, creature's feet), and the party's feet.
# --rav: Wake of the Ravager (rav.pid); else the newest process named dosbox.
import sys, os, struct, argparse, time, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
rav = '--rav' in sys.argv; a = [v for v in sys.argv[1:] if v != '--rav']
secs = float(a[0]) if a else 5.0
if rav:
    pid = int(open(os.path.join(WORK, 'rav.pid')).read())
    THINGS, STRIDE, COUNT, X, DRAW, LEAD_GAP = 0x67BB, 0x25, 0x141, 0x0A, 0x67B7, 0x47E0 - 0x3C13
else:
    pid = int(subprocess.run(['pgrep', '-xn', 'dosbox'], capture_output=True, text=True).stdout)
    THINGS, STRIDE, COUNT, X, DRAW, LEAD_GAP = 0x6694, 32, 0x140, 9, 0x6690, 0x4356 - 0x3781
g = connect(argparse.Namespace(pid=pid, host_base=None)); ds = game.find_data_segment(g)
off, seg = struct.unpack('<HH', g.read(ds * 16 + DRAW, 4))
lead = lambda: struct.unpack('<H', g.read((ds - LEAD_GAP) * 16 + 0x369, 2))[0]
feet = lambda recs, i: struct.unpack_from('<HH', recs, i * STRIDE + X)
recs = g.read(ds * 16 + THINGS, STRIDE * COUNT); cre = []
for i in range(4, COUNT):
    r = recs[i * STRIDE:(i + 1) * STRIDE]; e = struct.unpack_from('<H', r, 1)[0]
    if e != 0xFFFF and not r[0] & 0x80 and g.read(seg * 16 + off + e * 8 + 5, 1)[0] & 4:
        cre.append(i)
t0 = time.time(); since = {}; bad = {}
while time.time() - t0 < secs:
    recs = g.read(ds * 16 + THINGS, STRIDE * COUNT); L = lead(); now = time.time()
    for m in range(4):
        p = feet(recs, m)
        if since.get(m, (None, 0))[0] != p:
            since[m] = (p, now)
        if m != L and now - since[m][1] > 0.8:
            for i in cre:
                x, y = feet(recs, i)
                if abs(p[0] - x) < 16 and abs(p[1] - y) < 16:
                    bad[(m, i)] = (p, (x, y))
    time.sleep(0.05)
print('leader', lead(), 'members on a creature\'s feet:', bad or 'none')
print('party', [feet(recs, i) for i in range(4)])
