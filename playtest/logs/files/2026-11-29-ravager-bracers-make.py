# logs/files/2026-11-29-ravager-bracers-make.py ITEM CELL: test edit (never saved): item ITEM made the shop's Bracers of Defense AC 8 in pack cell CELL
import sys, os, struct, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
g = connect(argparse.Namespace(pid=int(open(os.path.join(os.environ.get('PLAYTEST_WORK', '/tmp/playtest'), 'rav.pid')).read()), host_base=None))
ds = game.find_data_segment(g)
items = (lambda a: a[1] * 16 + a[0])(struct.unpack('<HH', g.read(ds * 16 + 0x19C1, 4)))
n, cell = int(sys.argv[1]), int(sys.argv[2])
at = items + n * 0x17
print('was', g.read(at, 0x17).hex())
g.write(at + 0, struct.pack('<h', -22736))
g.write(at + 6, struct.pack('<H', 6000))
g.write(at + 0x0A, struct.pack('<H', 110))
g.write(at + 0x0E, b'\0')
g.write(at + 0x10, struct.pack('<H', 0))
g.write(at + 0x13, bytes((cell,)))
g.write(at + 0x14, struct.pack('<H', 0x107))
g.write(at + 0x16, bytes((2,)))
print('now', g.read(at, 0x17).hex())
