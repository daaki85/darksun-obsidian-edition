# ravtypes.py TYPE...: the running sequel's ($WORK/rav.pid) item type records, raw and read: the flags (+0, kits.py's
# bits: 01h melee, 02h missile, 04h a shield, 10h thrown; a bow has 0Ah) and the range in squares (+6: 1 a hand
# weapon). The table is the far pointer at DS:19CDh, 15 bytes a type (ravlog.TYPE_SIZE; Shattered Lands' are 20
# bytes, the range at +0Ah). `ravtypes.py 59 25 38` shows the sequel's javelin a hand weapon (range 1) beside the
# chatkcha and the darts (9): logs/2026-11-30-halfling-sling.md. Run from playtest/.
import os, sys, struct, argparse
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, ravlog
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'rav.pid')).read()), host_base=None))
ds = game.find_data_segment(g)
off, seg = struct.unpack('<HH', g.read(ds * 16 + ravlog.ADDRESSES['ITEM_TYPES_PTR'], 4))
for t in [int(a, 0) for a in sys.argv[1:]]:
    rec = g.read(seg * 16 + off + t * ravlog.TYPE_SIZE, ravlog.TYPE_SIZE)
    print('type %3d flags %02X range %3d  %s' % (t, rec[0], rec[6], rec.hex(' ')))
