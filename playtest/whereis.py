# whereis.py [NAME]: every creature on the map now with its thing number, creature number, map
# position (x, y in map units, as route.py and viewto.py take them) and object number, NAME keeping only
# the names that hold it (any case). For finding someone the walkthrough names: `whereis.py mikq`.
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
want = sys.argv[1].lower() if len(sys.argv) > 1 else ''
sys.argv = sys.argv[:1]
exec(open(os.path.join(HERE, 'live.py')).read())
from dsloader import game
for thing, creature in sorted(gd.combatants().items(), key=lambda kv: kv[1]):
    name = gd.creature_name(creature)
    if want in name.lower():
        x, y = struct.unpack('<HH', g.read(ds * 16 + game.POSITIONS + thing * 32, 4))
        obj, = struct.unpack('<h', g.read(ds * 16 + game.THING_OBJECT + thing * 32, 2))
        print(f'thing {thing:3d} creature {creature:3d} {name:18s} {x:5d} {y:5d} object {obj}')
