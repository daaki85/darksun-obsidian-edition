"""Light profiles for live map things, indexed by the picture the game is drawing, and which things stand
in a light (LIT: the profile byte's top bit, the helpers' NIGHT_HIT reads it)."""
import struct
from typing import Set, Tuple
from . import game, npclights, rings, ssiart

# A profile and the distance below the top of the sprite to its flame, wick or coals.
# Profiles 1 and 2 share the carried torch and lantern. 4 is a wick, 5 is banked coal.
# Fixed pictures from islesart.LIGHTS. The psionic orb uses the coin's cool light.
ISLES = {8100: (1, 8), 8101: (1, 9), 8102: (3, 5)}
EVENING = {7010: (1, 11)}  # (elvenevenings.FIRE_PICTURE)
SL = {**ISLES, **EVENING, **{ssiart.CAMPFIRE + n: (1, 20) for n in range(1, 46)},
      8180: (1, 11), 8181: (1, 11), 8182: (1, 7),
      140: (1, 3), 255: (1, 9), 870: (1, 6), 532: (5, 4), 260: (2, 14),
      206: (4, 3), 208: (4, 2), 790: (4, 7), 882: (4, 3), 1033: (4, 7),
      1705: (4, 1), 1810: (4, 1), 1077: (2, 23)}
RAV = {**ISLES, **EVENING, **{ssiart.CAMPFIRE + n: (1, 20) for n in (1, *range(50, 70))},
       2569: (5, 6), 3818: (5, 5), 3819: (5, 5), 3820: (5, 5),
       3121: (4, 5), 3821: (4, 5), 3822: (4, 4), 3343: (1, 30),
       1162: (1, 7), 2540: (2, 12), 2557: (2, 25)}
ELEMENTALS = {1077, 2540, 2557}
COUNT = game.MAP_THING_COUNT
EMPTY = bytes(2 * COUNT)
# The game's draw list (DSCLOG's OBJ_LIST and OBJ_COUNT, DSCLOG2's): a far pointer to 8-byte entries, the
# thing's number at +6, and how many. It holds every thing placed in the region, on the screen or not
# (playtest/logs/2026-12-20-unlit-wick.md), so it does not change as the view pans.
DRAW_LIST = {False: (0x6690, 0x1F72), True: (0x67B7, 0x264E)}
DRAW_SIZE = 8


def listed(gd, ravager) -> Set[int]:
    """The map things on the game's draw list: the only ones the helpers' WORLD_COLLECT lets shine."""
    pointer, count_at = DRAW_LIST[bool(ravager)]
    count, = struct.unpack("<H", gd.guest.read(gd.ds * 16 + count_at, 2))
    if not count:
        return set()
    raw = gd.guest.read(game.far_pointer(gd.guest, gd.ds, pointer), count * DRAW_SIZE)
    things = (struct.unpack_from("<H", raw, i + 6)[0] for i in range(0, len(raw) - DRAW_SIZE + 1, DRAW_SIZE))
    return {t for t in things if t < COUNT}


def profiles(gd, ravager, *, daytime_sky=None):
    """One bulk read of the current area's map records. Inactive entries stay dark."""
    rules = {} if daytime_sky is not None else (RAV if ravager else SL)
    layout = npclights.RAV_THING if ravager else npclights.SL_THING
    size = layout.size
    data = gd.guest.read(gd.ds * 16 + layout.things, COUNT * size)
    npc_rules = npclights.live_rules(gd, ravager, gd.region(), data)
    lights = bytearray(EMPTY)
    # A thing taken off the draw list (its map record still loaded) is not drawn, so it gives no light
    # here either: else its pool would waive the dark's penalty round an unlit lamp (issue #1162).
    drawn = listed(gd, ravager)
    for thing in range(COUNT):
        if thing not in drawn:
            continue
        at = thing * size
        # Static fixtures can have flags zero even while the draw list contains them.
        # The native pass checks membership each frame. Reject an unloaded sprite here.
        if struct.unpack_from("<H", data, at + layout.slot)[0] == 0xffff:
            continue
        picture, = struct.unpack_from("<H", data, at + layout.picture)
        kind = npclights.source(data, at, npc_rules, ravager) if npc_rules else None
        if kind:
            if daytime_sky is not None:
                x, y = struct.unpack_from("<HH", data, at + layout.feet)
                if daytime_sky((x >> 4, y >> 4)):
                    continue
            index = gd.combatant_creature(thing)
            if index is None or index < game.PARTY_SIZE:
                continue
            rec = gd.creature(index)
            if (len(rec) <= game.CREATURE_STATUS or struct.unpack_from("<h", rec)[0] <= 0
                    or rec[game.CREATURE_STATUS] in (rings.STATUS_DEAD, 8)):
                continue
            height = data[at + layout.height]
            lights[2*thing:2*thing+2] = bytes((kind, height // 3 if kind == 1 else height * 2 // 3))
            continue
        if picture not in rules:
            continue
        if not ravager:
            frame = data[at + 0x11]
            if picture == 8180 and frame != 1:
                continue  # Signal pyre before ignition.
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


LIT = 0x80  # (a profile's kind byte: the thing stands in a light; the kinds are 1-5)
RADII = (30, 44, 60, 18, 24)  # (each kind's outer radius: dos/light_sizes.inc's, read from the helper when it has them)


def centre(data: bytes, thing: int, kind_height: Tuple[int, int], ravager: bool) -> Tuple[int, int]:
    """A map light's centre on the map, as the helpers' WORLD_COLLECT puts it: the picture's middle across,
    the profile's depth below its top."""
    layout = npclights.RAV_THING if ravager else npclights.SL_THING
    at = thing * layout.size
    left, top = struct.unpack_from("<hh", data, at + 3)
    width = data[at + layout.width]
    rise = struct.unpack_from("<b", data, at + layout.rise)[0]
    return left + width // 2, top + kind_height[1] - rise


def lit_things(gd, ravager: bool, world: bytes, equipped: bytes, radii=RADII) -> Set[int]:
    """The map things (combatants) standing in a light: inside the outer band of a party member's light
    (its feet 8 above, as the helpers centre it), a map light's or a bearer's own, the same octagon the
    helpers draw. An attack at a lit target has no moonlight or starlight penalty, and by starlight
    may be a shot (NIGHT_HIT, UNSEEN: Combat & Tactics' Limited Visibility, 2026-12-09)."""
    layout = npclights.RAV_THING if ravager else npclights.SL_THING
    size = layout.size
    data = gd.guest.read(gd.ds * 16 + layout.things, COUNT * size)
    feet = layout.feet

    def place(thing):
        x, y = struct.unpack_from("<hh", data, thing * size + feet)
        return x, y - 8
    centres = [place(t) + (radii[equipped[t] - 1],) for t in range(4) if 1 <= equipped[t] <= 3]
    centres += [centre(data, t, (world[2 * t] & ~LIT, world[2 * t + 1]), ravager) + (radii[(world[2 * t] & ~LIT) - 1],)
                for t in range(COUNT) if 1 <= world[2 * t] & ~LIT <= 5]
    if not centres:
        return set()
    lit = set()
    for thing in gd.combatants():
        if thing >= COUNT:
            continue
        x, y = place(thing)
        for cx, cy, r in centres:
            dy = abs(y - cy)
            if dy < r and abs(x - cx) <= min(r - dy // 2, 2 * (r - dy)):
                lit.add(thing)
                break
    return lit


def with_lit(world: bytes, lit) -> bytes:
    """WORLD with LIT set in each lit thing's kind byte."""
    out = bytearray(world)
    for thing in lit:
        out[2 * thing] |= LIT
    return bytes(out)
