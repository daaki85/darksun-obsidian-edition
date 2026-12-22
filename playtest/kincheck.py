# kincheck.py [OBJ ...]: the map things of each object named (default: Scar 87, his henchmen 229 and the old clone 2611, the arena's gladiators 181 and the trikal one's clone 2610, Merzol 180) with their squares, and the creatures whose own object (+6, negated) is one of them: what the game's scripts find when they name people by object (worldgear.mend_kin).
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'live.py')).read())
objs = [int(a) for a in sys.argv[1:]] or [87, 229, 2611, 181, 2610, 180]
for o in objs:
    t = gd.things_of(o)
    print('thing', o, t, [gd.thing_square(x) for x in t])
for thing, idx in sorted(gd.combatants().items()):
    own = -struct.unpack_from('<h', gd.creature(idx), 6)[0]
    if own in objs:
        print('creature', idx, 'of thing', thing, gd.creature_name(idx), 'object', own)
