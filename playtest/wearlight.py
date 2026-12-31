# wearlight.py MEMBER [OBJECT [SLOT]]: MEMBER wears a light, in memory (never save after): 2752 a lantern (the default), 2758 a lantern of
# continual light, both in the lantern square (55); 2754 the coin, at the neck (8); 2750 a torch, in a hand (3). The Loader sees it as worn, so the night
# rules do too, unlike lightprobe.py's bytes (logs/2026-12-30-lifelike-light.md). Shattered Lands. MEMBER must wear something already:
# the light goes behind the first thing worn.
import os, struct, sys
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, PT)
exec(open(os.path.join(PT, 'live.py')).read())
from dsloader import dataitems, game, gff, ring
member = int(sys.argv[1])
obj = int(sys.argv[2]) if len(sys.argv) > 2 else 2752
slot = int(sys.argv[3]) if len(sys.argv) > 3 else {2754: 8, 2750: 3}.get(obj, 55)
WORN = 8  # (the creature record's first list)
chunks = gff.read_gff(open(os.path.join(REPO, 'obsidian-edition', 'dos', 'SEGOBJEX.GFF'), 'rb').read())
rec = bytearray(dataitems.records(chunks[('RDFF', obj)])[0][0].data[:game.ITEM_SIZE])
it = ring.Items(gd)
worn = [number for number, _, _ in gd._worn(member, (WORN,))]
if not worn or not it.spare_items():
    sys.exit('nothing worn, or no spare item')
free_at = gd.ds * 16 + ring.FREE_ITEMS
item, = struct.unpack('<H', g.read(free_at, 2))
g.write(free_at, it.item(item)[game.ITEM_NEXT:game.ITEM_NEXT + 2])
before = it.items + worn[0] * game.ITEM_SIZE + game.ITEM_NEXT
rec[game.ITEM_NEXT:game.ITEM_NEXT + 2] = g.read(before, 2)
rec[game.ITEM_SLOT] = slot
g.write(it.items + item * game.ITEM_SIZE, bytes(rec))
g.write(before, struct.pack('<H', item))
print('member', member, 'wears', obj, 'item', item, 'slot', slot)
