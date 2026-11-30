# ravsetitem.py ITEM OBJ[:PLUS[:SLOT[:COUNT]]] [ITEM OBJ... ...]: a test edit (never saved) in the running sequel
# ($WORK/rav.pid): item ITEM (ravitems.py's numbers) made object OBJ's own item record from the Loader's copy of
# OBJEX.GFF (obsidian-edition/dos/OBJEX2.GFF), its plus PLUS when given, keeping its links (+4, +8) and its slot
# (+13h), and its picture number (+0Ch) cleared so the item shows its object's. For a look at particular items'
# boxes (logs/2026-11-29-item-box-dice.md). SLOT moves it too (2 the bow's place, 1 the quiver, 3 and 10 the hands)
# and COUNT sets a stack's count (+2): `14 700::2 13 701::1:24` makes a bow of item 14 and 24 arrows of item 13,
# for a shot (before the fight starts: a fight sets each combatant's ready weapon as it begins;
# logs/2026-11-30-halfling-sling.md). Run from playtest/.
import os, sys, struct, argparse
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, gff, dataitems
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'rav.pid')).read()), host_base=None))
ds = game.find_data_segment(g)
far = lambda o: (lambda a: a[1]*16 + a[0])(struct.unpack('<HH', g.read(ds*16 + o, 4)))
it = far(0x19C1)
chunks = gff.read_gff(open(os.path.join(PT, '..', 'obsidian-edition', 'dos', 'OBJEX2.GFF'), 'rb').read())
records = {}
for (kind, num), data in chunks.items():
    if kind != 'RDFF':
        continue
    try:
        recs = dataitems.records(data)[0]
    except ValueError:
        continue
    for r in recs:
        if len(r.data) >= 0x17:
            records.setdefault(-struct.unpack_from('<h', r.data, 0)[0], r.data[:0x17])
args = sys.argv[1:]
for item, spec in zip(args[0::2], args[1::2]):
    obj, plus, slot, count = (spec.split(':') + ['', '', ''])[:4]
    new = bytearray(records[int(obj)])
    old = g.read(it + int(item) * 0x17, 0x17)
    for at, size in ((4, 2), (8, 2), (0x13, 1)):
        new[at:at + size] = old[at:at + size]
    new[0x0C:0x0E] = bytes(2)
    if plus:
        new[0x16] = int(plus) & 0xFF
    if slot:
        new[0x13] = int(slot)
    if count:
        struct.pack_into('<H', new, 2, int(count))
    g.write(it + int(item) * 0x17, bytes(new))
    print('item', item, 'object', obj, 'type', struct.unpack_from('<H', new, 0x0A)[0], 'plus', struct.unpack('b', new[0x16:0x17])[0],
          'name', struct.unpack_from('<H', new, 0x14)[0], 'slot', new[0x13], 'count', struct.unpack_from('<H', new, 2)[0])
