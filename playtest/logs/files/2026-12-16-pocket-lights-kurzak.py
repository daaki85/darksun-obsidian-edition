# Give Kurzak a hooded lantern (memory edit for a test) and list what he carries.
import os, struct, sys
HERE = '/home/user/darksun-obsidian-edition/playtest'; __file__ = os.path.join(HERE, 'live.py'); exec(open(__file__).read())
from dsloader import npcitems, worldgear, ring, game, pickpocket
k = next(c for t, c in gd.combatants().items() if gd.creature_name(c) == 'Kurzak')
if len(sys.argv) > 1:
    ring.held(gd)
    print('added', npcitems.add_to(gd, k, worldgear.LANTERN_ITEM))
it = ring.Items(gd)
rec = gd.creature(k)
for off in game.CREATURE_ITEM_LISTS:
    thing, = struct.unpack_from('<h', rec, off)
    if 0 <= thing < ring.THING_COUNT:
        for i, d in it.chain(thing, inside=False):
            print(hex(off), i, gd.item_label(d, gd.item_type_record(d)), 'picture', -struct.unpack_from('<h', d)[0])
print('liftable now:', [i for _, i, _ in pickpocket._carried(gd, it, k)])
