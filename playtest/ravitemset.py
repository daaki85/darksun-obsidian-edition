# ravitemset.py ITEM TYPE SLOT POWER ...: a test edit (never saved) of Wake of the Ravager's item ITEM: its type
# (+0Ah), worn slot (+13h) and power word (+10h; - keeps it), for each group of four; each item's record printed in
# hex before the edit, to write back after (--put ITEM HEX).
# Run from playtest/ with the sequel running ($WORK/rav.pid). Made for the thief gear's play (2026-11-29): a
# dagger made a cloak (28, slot 12), a sling a belt (0, slot 5), the Boots (44, slot 13, power 327), the Gloves +3
# (42, a hand); the inventory then needs another portrait clicked and back to show the new numbers.
import sys, os, struct, argparse
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'rav.pid')).read()), host_base=None))
ds = game.find_data_segment(g)
items = (lambda a: a[1] * 16 + a[0])(struct.unpack('<HH', g.read(ds * 16 + 0x19C1, 4)))
args = sys.argv[1:]
if args[:1] == ['--put']:
    g.write(items + int(args[1]) * 0x17, bytes.fromhex(args[2]))
    sys.exit(0)
while len(args) >= 4:
    n, typ, slot, power = int(args[0]), int(args[1]), int(args[2]), args[3]
    args = args[4:]
    at = items + n * 0x17
    print('item', n, 'was', g.read(at, 0x17).hex())
    g.write(at + 0x0A, struct.pack('<H', typ))
    g.write(at + 0x13, bytes((slot,)))
    if power != '-':
        g.write(at + 0x10, struct.pack('<H', int(power)))
