# breakitem.py ITEM ... [money=N]: breaks each item (its number in the item table, itemlists.py's) as the game
# does when a weapon breaks in a fight (DSUN.EXE 59E96h: type 107, "Broken Weapon", picture 1210, no value), and
# sets the party's money. Memory only: never save after (logs/2026-12-22-kurzak-weapons.md).
import os, sys, struct
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live.py')).read())
for arg in sys.argv[1:]:
    if arg.startswith('money='):
        g.write((gd.load_seg + game.MONEY_SEG) * 16 + game.MONEY, struct.pack('<I', int(arg[6:])))
        continue
    at = game.far_pointer(g, ds, game.ITEMS_PTR) + int(arg) * game.ITEM_SIZE
    rec = bytearray(g.read(at, game.ITEM_SIZE))
    for offset, size, value in ((0, 2, 0xFB46), (2, 2, 0), (6, 2, 0), (0x0A, 2, game.BROKEN_ITEM_TYPE),
                                (0x0C, 2, 0), (0x0E, 1, 0), (0x0F, 1, 0), (0x10, 1, 1), (0x12, 2, 0xCB), (0x14, 1, 0)):
        rec[offset:offset + size] = value.to_bytes(size, 'little')
    g.write(at, bytes(rec))
    print('item', arg, 'broken:', rec.hex(' '))
print('money', gd.money())
