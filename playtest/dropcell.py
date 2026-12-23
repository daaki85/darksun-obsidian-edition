# dropcell.py MEMBER [CELL ...]: takes party member MEMBER's items in these backpack cells (14 to 25) out of
# the pack, in memory, as the Loader takes one out (ring.unlink); without a cell it lists the pack (never save
# after). For a pack with one or two cells free (logs/2026-12-23-draj-story-order.md); giveobj.py fills one.
import os, struct, sys
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, PT)
exec(open(os.path.join(PT, 'live.py')).read())
from dsloader import game, ring
member, cells = int(sys.argv[1]), set(map(int, sys.argv[2:]))
for item, rec, _ in gd._worn(member, (0x0C,)):
    cell, number = rec[game.ITEM_SLOT], -struct.unpack_from('<h', rec, 0)[0]
    done = ('taken out' if ring.unlink(gd, ring.Items(gd), item, 'dropcell.py') else 'left') if cell in cells else ''
    print('item', item, 'RDFF', number, 'cell', cell, done)
