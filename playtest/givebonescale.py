# givebonescale.py MEMBER: gives party member MEMBER the bone scale set (the game's chest piece, object 1033,
# and the mod's arm and leg pieces and Bone Helm, bonescale.py's records) into free backpack cells, in memory,
# as giveitems.py gives items (never save after). For the docs' picture of the set (docs/bonescale.png).
import os, sys, struct
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, PT)
exec(open(os.path.join(PT, 'live.py')).read())
from dsloader import game, gff, ring, pickpocket, dataitems, bonescale
member = int(sys.argv[1])
chunks = gff.read_gff(open(os.path.join(os.environ.get('DS_GAME', '/tmp/playtest/inst'), 'SEGOBJEX.GFF'), 'rb').read())
chest = None
for (ck, num), data in sorted(chunks.items()):
    if ck != 'RDFF': continue
    try: recs = dataitems.items_of(data)
    except ValueError: continue
    chest = next((bytes(r) for r in recs if len(r) == game.ITEM_SIZE and struct.unpack_from('<H', r, 0)[0] == bonescale.CHEST_PICTURE), chest)
for rec in (chest, bonescale.ARM, bonescale.LEG, bonescale.HELM):
    it = ring.Items(gd)
    cell = pickpocket.free_cell(gd, it, member)
    if cell is None or not it.spare_items() or pickpocket.party_list(gd, it, member, cell) is None:
        print('no room'); break
    it = ring.Items(gd)
    item = it.word(ring.FREE_ITEMS)
    gd.guest.write(gd.ds * 16 + ring.FREE_ITEMS, it.item(item)[game.ITEM_NEXT:game.ITEM_NEXT + 2])
    rec = bytearray(rec)
    rec[8:10] = struct.pack('<H', game.NO_ITEM); rec[0x0C:0x0E] = bytes(2)
    gd.guest.write(it.items + item * game.ITEM_SIZE, bytes(rec))
    print('gave item', item, 'cell', cell, pickpocket.give(gd, ring.Items(gd), member, item, cell))
