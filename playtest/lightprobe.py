# lightprobe.py [A B C D]: the party's lights as the night pass has them (DSCLOG's or DSCLOG2's
# LIGHT_EQUIPMENT, one byte a map thing 0-3: 0 none, 1 torch, 2 lantern, 3 Eternal Light coin), the
# map's own (WORLD_ON and how many things have a profile) and the light sizes the helper was built with
# (light_sizes.inc's, after WORLD_PROFILES); with A B C D, those four bytes written and the view drawn
# again: a lit carrier without an item edit. The Loader writes the bytes only when the party's worn
# lights change, so they stay while nobody's inventory does (2026-12-08). Light tables are there only
# once the Loader has written them (night with a light in the area: a map torch, a brazier). Memory
# only: no save after.
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from paths import REPO, WORK
sys.path.insert(0, os.path.join(REPO, 'obsidian-edition'))
from hostbase import connect
from dsloader.process import find_dosbox_processes
_pids = [os.path.join(WORK, n) for n in ('dsun.pid', 'rav.pid')]
_live = [int(open(f).read().split()[0]) for f in _pids if os.path.exists(f) and os.path.exists('/proc/%s' % open(f).read().split()[0])]
g = connect(_live[0] if _live else max(p for p, _ in find_dosbox_processes()))
from dsloader import nighttint
mem = g.read(0, 0x110000)
hdr = next(i for i in range(0, len(mem), 16) if mem[i:i + 8] in (b'DSCLOGvf', b'DSCLOGR1'))
rav = mem[hdr:hdr + 8] == b'DSCLOGR1'
tail = struct.unpack('<H', g.read(hdr + 1834, 2))[0] * 16
at = tail + struct.unpack('<H', g.read(hdr + (2138 if rav else 1901), 2))[0]
if g.read(at - 10, 10) != b'LIGHTNIGHT':
    sys.exit('no LIGHT and NIGHT marks before the night pass: a helper without the carried lights')
equip = at + nighttint.LIGHT_BYTES - 4
world = at + nighttint.LIGHT_BYTES
if len(sys.argv) == 5:
    g.write(equip, bytes(int(v) for v in sys.argv[1:]))
    g.write(hdr + (1922 if rav else 242), struct.pack('<H', 1))  # (VIEW_REDRAW)
print('night_on', g.read(at, 1)[0], 'equipment', list(g.read(equip, 4)))
if g.read(world, 4) == b'WLD1':
    profiles = g.read(world + 5, 640)
    print('world_on', g.read(world + 4, 1)[0], 'things with a light', [t for t in range(320) if profiles[2 * t] & 0x7F],
          'standing in one', [t for t in range(320) if profiles[2 * t] & 0x80])
    sizes = g.read(world + 5 + 640, 30)
    print('radii', [tuple(sizes[k:k + 3]) for k in range(0, 15, 3)])
    print('tables', [tuple(sizes[k:k + 3]) for k in range(15, 30, 3)])
