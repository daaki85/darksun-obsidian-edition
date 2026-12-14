# 2026-12-14-new-spells-sheet.py [teach MEMBER BITS3F BITS3D]: the party sheets' new-spell bytes in the running sequel
# (the sheets at the far pointer DS:19C5h, 48h bytes a member: +3Fh's bits 3-7 Reflected Image, Cat's Grace, Erdlu Claw,
# Fogbolt and Spook, +3Dh's top bit Friends, +47h the 8th- and 9th-level ones'), with its classes and levels; teach ORs
# bits in (2026-12-14: teach 0 0xF8 0x80, Ar'anda knowing all six). A test edit: never save after.
import argparse, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
g = connect(argparse.Namespace(pid=int(open(os.path.join(os.environ.get('PLAYTEST_WORK', '/tmp/playtest'), 'rav.pid')).read()), host_base=None))
ds = game.find_data_segment(g); off, seg = struct.unpack('<HH', g.read(ds * 16 + 0x19C5, 4))
base = seg * 16 + off
if len(sys.argv) > 1 and sys.argv[1] == 'teach':
    m = int(sys.argv[2]); s = base + m * 0x48
    b = bytearray(g.read(s, 0x48)); b[0x3F] |= int(sys.argv[3], 0); b[0x3D] |= int(sys.argv[4], 0); g.write(s, bytes(b))
for m in range(4):
    s = g.read(base + m * 0x48, 0x48)
    print('member %d +3Dh %02X +3Fh %02X +47h %02X  classes %s levels %s' % (m, s[0x3D], s[0x3F], s[0x47], list(s[0x1B:0x1E]), list(s[0x1E:0x21])))
