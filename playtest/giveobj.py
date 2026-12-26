# giveobj.py MEMBER RDFF[:PLUS] ...: gives party member MEMBER the item record of each RDFF chunk named (the
# Loader's copy of SEGOBJEX.GFF, obsidian-edition/dos/, so the Loader's own items too), its plus set to PLUS when
# given, into free backpack cells, in memory, as giveitems.py gives (never save after). For a look at
# particular items' boxes (logs/2026-11-29-item-box-dice.md).
import os, sys, struct
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, PT)
exec(open(os.path.join(PT, 'live.py')).read())
from dsloader import game, gff, ring, pickpocket, dataitems
member = int(sys.argv[1])
chunks = gff.read_gff(open(os.path.join(REPO, 'obsidian-edition', 'dos', 'SEGOBJEX.GFF'), 'rb').read())
for arg in sys.argv[2:]:
    num, _, plus = arg.partition(':')
    chunk = chunks[('RDFF', int(num))]  # (a container's first item, or the loose item itself: the lights)
    rec = bytearray((dataitems.items_of(chunk) or [dataitems.records(chunk)[0][0].data])[0][:game.ITEM_SIZE])
    if plus:
        rec[game.ITEM_PLUS] = int(plus) & 0xFF
    it = ring.Items(gd)
    cell = pickpocket.free_cell(gd, it, member)
    if cell is None or not it.spare_items():
        print('no room: cell', cell); break
    if pickpocket.party_list(gd, it, member, cell) is None:
        print('no list'); break
    it = ring.Items(gd)
    item = it.word(ring.FREE_ITEMS)
    if item >= game.NO_ITEM:
        print('no item record'); break
    gd.guest.write(gd.ds * 16 + ring.FREE_ITEMS, it.item(item)[game.ITEM_NEXT:game.ITEM_NEXT + 2])
    rec[8:10] = struct.pack('<H', game.NO_ITEM)
    rec[0x0C:0x0E] = bytes(2)
    gd.guest.write(it.items + item * game.ITEM_SIZE, bytes(rec))
    if pickpocket.give(gd, ring.Items(gd), member, item, cell):
        print('gave item', item, 'RDFF', num, 'cell', cell)
