# unlist.py THING | --restore: take map thing THING's entries out of the game's draw list (Shattered Lands' far
# pointer DS:6690h, count DS:1F72h; Wake of the Ravager's DS:67B7h, DS:264Eh), leaving its map record loaded, as issue 1162's case has it (a fixture the helpers
# no longer draw); the entries are kept in $WORK/unlisted.bin and --restore puts them back in y order. Then
# redraws the view (VIEW_REDRAW). A memory edit for a test: never save after.
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from paths import REPO, WORK
sys.path.insert(0, os.path.join(REPO, 'obsidian-edition'))
from hostbase import connect
from dsloader import game
_pids = [os.path.join(WORK, n) for n in ('dsun.pid', 'rav.pid')]
_live = [int(open(f).read().split()[0]) for f in _pids
         if os.path.exists(f) and os.path.exists('/proc/%s' % open(f).read().split()[0])]
g = connect(_live[0])
mem = g.read(0, 0x110000)
hdr = next(i for i in range(0, len(mem), 16) if mem[i:i + 8] in (b'DSCLOGvf', b'DSCLOGR1'))
rav = mem[hdr:hdr + 8] == b'DSCLOGR1'
ds = game.find_data_segment(g)
LIST, COUNT = (0x67B7, 0x264E) if rav else (0x6690, 0x1F72)
KEEP = os.path.join(WORK, 'unlisted.bin')
off, seg = struct.unpack('<HH', g.read(ds * 16 + LIST, 4))
n = struct.unpack('<H', g.read(ds * 16 + COUNT, 2))[0]
raw = g.read(seg * 16 + off, 8 * n)
rows = [raw[i:i + 8] for i in range(0, len(raw), 8)]
if sys.argv[1] == '--restore':
    back = open(KEEP, 'rb').read()
    rows += [back[i:i + 8] for i in range(0, len(back), 8)]
    rows.sort(key=lambda r: struct.unpack_from('<h', r, 2)[0])
    os.remove(KEEP)
else:
    thing = int(sys.argv[1])
    out = [r for r in rows if struct.unpack_from('<H', r, 6)[0] == thing]
    if not out:
        sys.exit(f'thing {thing} is not on the draw list')
    open(KEEP, 'wb').write(b''.join(out))
    rows = [r for r in rows if struct.unpack_from('<H', r, 6)[0] != thing]
    print('taken out', [struct.unpack('<hhBBH', r) for r in out])
g.write(seg * 16 + off, b''.join(rows))
g.write(ds * 16 + COUNT, struct.pack('<H', len(rows)))
g.write(hdr + (1922 if rav else 242), struct.pack('<H', 1))  # (VIEW_REDRAW, as lightprobe.py writes it)
print('draw list', n, '->', len(rows))
