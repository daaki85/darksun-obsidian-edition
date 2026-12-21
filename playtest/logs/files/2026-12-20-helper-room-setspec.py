# Test edit (memory only, never saved): members' weapon specs written in the packed form, for the Effects screen.
import argparse, os, struct, sys
PT = '/home/user/darksun-obsidian-edition/playtest'
sys.path.insert(0, PT); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, ravager
g = connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()), host_base=None))
ds = game.find_data_segment(g)
off, seg = struct.unpack('<HH', g.read(ds * 16 + 0x19C5, 4))
for arg in sys.argv[1:]:
    m, kinds = arg.split('=')
    at = seg * 16 + off + int(m) * ravager.SHEET_SIZE + 0x42
    old = g.read(at, 4)
    new = game.packed_specs([int(k) for k in kinds.split(',')], 0, game.specs_of(old)[1])[:3]
    g.write(at, new)
    print(m, old.hex(), '->', new.hex())
