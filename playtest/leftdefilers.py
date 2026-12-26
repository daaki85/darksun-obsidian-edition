# leftdefilers.py [--rav]: the defilers' creature records and where each one's scroll would go: for every record of a
# defiler's object, whether it is on the map or left behind by an earlier area, its hit points, its three item lists
# and who on the map carries a list of the same number, then the scrolls (or spellbooks) everybody's packs hold now.
# With `--dice PID` instead: the dice log with every defiler's chance of a scroll 100% (Shattered Lands; the sequel's
# ravdice.py has RAV_DEFILER_CHANCE). See logs/2026-12-24-left-defilers.md.
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'obsidian-edition'))
if '--dice' in sys.argv:
    from dsloader import defilerscrolls
    defilerscrolls.DefilerScrolls.__init__.__defaults__ = (100,)
    from dsloader.__main__ import main
    sys.argv = ['dsloader', 'dicelog', '--pid', sys.argv[-1]]
    sys.exit(main())
from paths import WORK
from hostbase import connect
from dsloader import defilerscrolls, game, ring
rav = '--rav' in sys.argv
pid = int(open(os.path.join(WORK, 'rav.pid' if rav else 'dsun.pid')).read().split()[0])
g = connect(pid)
ds = game.find_data_segment(g)
if rav:
    from dsloader import ravlog
    ravlog.apply_layout(); ravlog.rav_items()
    gd = ravlog.RavGameData(g, ds)
else:
    gd = game.GameData(g, ds)
here = {}
for thing, index in gd.combatants().items():
    here[index] = thing
items = ring.Items(gd)
lists = lambda index: struct.unpack_from('<hhh', gd.creature(index), game.CREATURE_ITEM_LISTS[0])
print(f'area {gd.region():#x}, {len(here)} creatures on the map, in a fight: {bool(gd.in_combat())}')
owner = {}
for index in sorted(here):
    for n in lists(index):
        if n != game.NO_ITEM:
            owner[n] = index
for index in range(defilerscrolls.SEEN):
    rec = gd.creature(index)
    obj = -struct.unpack_from('<h', rec, defilerscrolls.CREATURE_OBJECT)[0]
    if obj in defilerscrolls.DEFILER_OBJECTS:
        shared = [f'{n} is {gd.creature_name(owner[n])} ({owner[n]})' for n in lists(index) if owner.get(n, index) != index]
        print(f'  {index:3} {gd.creature_name(index):16} object {obj:3} {"on the map" if index in here else "LEFT BEHIND"} '
              f'hp {struct.unpack_from("<h", rec, 0)[0]:4} status {rec[game.CREATURE_STATUS]} lists {lists(index)} {"; ".join(shared)}')
for index in range(defilerscrolls.SEEN):
    for n in lists(index):
        if n == game.NO_ITEM or not 0 <= n < game.THINGS or gd.creature(index)[game.CREATURE_NAME] == 0:
            continue
        try:
            held = [at for at, rec in items.chain(n) if defilerscrolls.is_ours(rec)]
        except ValueError:
            continue
        if held:
            print(f'  scroll: item {held} in list {n} of {gd.creature_name(index)} ({index}), '
                  f'{"on the map" if index in here else "left behind"}')
