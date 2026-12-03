"""Light profiles for live map things, indexed by the picture the game is drawing."""
import struct
from . import game, hover, npclights, rings, targeting

# A profile and the distance below the top of the sprite to its flame, wick or coals.
# Profiles 1 and 2 share the carried torch and lantern. 4 is a wick, 5 is banked coal.
SL = {140: (1, 3), 255: (1, 9), 870: (1, 6), 532: (5, 4), 260: (2, 14),
      206: (4, 3), 208: (4, 2), 790: (4, 7), 882: (4, 3), 1033: (4, 7),
      1705: (4, 1), 1810: (4, 1), 1077: (2, 23)}
RAV = {2569: (5, 6), 3818: (5, 5), 3819: (5, 5), 3820: (5, 5),
       3121: (4, 5), 3821: (4, 5), 3822: (4, 4), 3343: (1, 30),
       1162: (1, 7), 2540: (2, 12), 2557: (2, 25)}
ELEMENTALS = {1077, 2540, 2557}
COUNT = game.MAP_THING_COUNT
EMPTY = bytes(2 * COUNT)


def profiles(gd, ravager, *, daytime_sky=None):
    """One bulk read of the current area's map records. Inactive entries stay dark."""
    rules = {} if daytime_sky is not None else (RAV if ravager else SL)
    size = targeting.MAP_THING_SIZE
    data = gd.guest.read(gd.ds * 16 + targeting.MAP_THINGS, COUNT * size)
    npc_rules = npclights.live_rules(gd, ravager, gd.region(), data)
    lights = bytearray(EMPTY)
    for thing in range(COUNT):
        at = thing * size
        # Static fixtures can have flags zero even while the draw list contains them.
        # The native pass checks membership each frame. Reject an unloaded sprite here.
        if struct.unpack_from("<H", data, at + hover.MAP_PICTURE)[0] == 0xffff:
            continue
        picture, = struct.unpack_from("<H", data, at + (0x19 if ravager else 0x18))
        kind = npclights.source(data, at, npc_rules, ravager) if npc_rules else None
        if kind:
            if daytime_sky is not None:
                x, y = struct.unpack_from("<HH", data, at + (10 if ravager else 9))
                if daytime_sky((x >> 4, y >> 4)):
                    continue
            index = gd.combatant_creature(thing)
            if index is None or index < game.PARTY_SIZE:
                continue
            rec = gd.creature(index)
            if (len(rec) <= game.CREATURE_STATUS or struct.unpack_from("<h", rec)[0] <= 0
                    or rec[game.CREATURE_STATUS] in (rings.STATUS_DEAD, 8)):
                continue
            height = data[at + (0x14 if ravager else 0x13)]
            lights[2*thing:2*thing+2] = bytes((kind, height // 3 if kind == 1 else height * 2 // 3))
            continue
        if picture not in rules:
            continue
        if not ravager:
            frame = data[at + 0x11]
            if (picture == 140 and frame == 2) or (picture == 532 and frame == 1):
                continue  # Empty wall bracket or cold tripod.
        if picture in ELEMENTALS:
            index = gd.combatant_creature(thing)
            if index is None:
                continue
            rec = gd.creature(index)
            if len(rec) <= game.CREATURE_STATUS or rec[game.CREATURE_STATUS] in (rings.STATUS_DEAD, 8):
                continue
        lights[2*thing:2*thing+2] = bytes(rules[picture])
    return bytes(lights)
