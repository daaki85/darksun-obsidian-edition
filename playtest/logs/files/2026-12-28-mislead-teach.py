# 2026-12-28-mislead-teach.py MEMBER (run from playtest/): Mislead (337) known, the sheet's +36h bit 80h: a test edit, never saved
import argparse, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, ravager
g = connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()), host_base=None))
ds = game.find_data_segment(g)
off, seg = struct.unpack('<HH', g.read(ds * 16 + 0x19C5, 4))
at = seg * 16 + off + int(sys.argv[1]) * ravager.SHEET_SIZE + 0x36
g.write(at, bytes((g.read(at, 1)[0] | 0x80,)))
print("+36h", g.read(at, 1).hex())
