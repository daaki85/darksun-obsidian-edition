# givenet.py ITEM SLOT: a test edit, never saved: the running sequel's item ITEM (the item table, far DS:19C1h) made a Net +1 (object 735, type 71, power 89h Hold Person, plus 1) worn in SLOT (2: the bow's place).
import sys, os, struct, argparse
PT=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path.insert(0, os.path.join(PT,'..','obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
g = connect(argparse.Namespace(pid=int(open(os.path.join(os.environ.get('PLAYTEST_WORK', '/tmp/playtest'), 'rav.pid')).read()), host_base=None))
ds = game.find_data_segment(g)
far = lambda o: (lambda a: a[1]*16 + a[0])(struct.unpack('<HH', g.read(ds*16 + o, 4)))
it = far(0x19C1)
i = int(sys.argv[1]); a = it + i*0x17
r = bytearray(g.read(a, 0x17)); print('before', r.hex(' '))
struct.pack_into('<h', r, 0, -735); struct.pack_into('<H', r, 0x0A, 71); struct.pack_into('<H', r, 0x10, 0x89)
r[0x13] = int(sys.argv[2]); struct.pack_into('<H', r, 0x14, 0x3f); r[0x16] = 1
g.write(a, bytes(r)); print('after ', g.read(a, 0x17).hex(' '))
