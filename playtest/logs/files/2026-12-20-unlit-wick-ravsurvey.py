# 2026-12-20-unlit-wick-ravsurvey.py: the sequel's draw list against its area's placements, and its light fixtures' picture slots (issue #1162).
import argparse, os, sys, struct
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, worldlights, npclights, areas
g = connect(argparse.Namespace(pid=int(open(os.path.join(os.environ.get('PLAYTEST_WORK', '/tmp/playtest'), 'rav.pid')).read()), host_base=None))
seg = game.find_data_segment(g); ds = seg * 16
region = struct.unpack('<H', g.read(ds + 0x140C, 2))[0]
off, s = struct.unpack('<HH', g.read(ds + 0x67B7, 4)); n = struct.unpack('<H', g.read(ds + 0x264E, 2))[0]
raw = g.read(s * 16 + off, 8 * n)
ents = [struct.unpack_from('<hhBBH', raw, i*8) for i in range(n)]
st = areas.Stock(os.path.join(os.environ.get('PLAYTEST_WORK', '/tmp/playtest'), 'rav'), 'wotr')
et = len(st.region(region)[('ETAB', region)]) // areas.OBJECT.size
print(f'region {region} ETAB {et} draw list {n} (things<320: {sum(e[4] < 320 for e in ents)})')
L = npclights.RAV_THING
data = g.read(ds + L.things, game.MAP_THING_COUNT * L.size)
listed = {e[4] for e in ents}
for t in range(game.MAP_THING_COUNT):
    at = t * L.size
    pic, = struct.unpack_from('<H', data, at + L.picture); slot, = struct.unpack_from('<H', data, at + L.slot)
    if pic in worldlights.RAV:
        print('thing', t, 'pic', pic, f'slot {slot:04X}', 'listed', t in listed)
class GD: pass
gd = GD(); gd.guest = g; gd.ds = seg
print('worldlights.listed:', len(worldlights.listed(gd, True)), 'things')
