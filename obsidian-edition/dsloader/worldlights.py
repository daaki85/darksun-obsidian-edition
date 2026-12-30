"""Light profiles for live map things, indexed by the picture the game is drawing, and which things stand
in a light (LIT: the profile byte's top bit, the helpers' NIGHT_HIT reads it)."""
import struct
from typing import Dict, Set, Tuple
from . import game, npclights, rings, squares, ssiart

# A profile and the distance below the top of the sprite to its flame, wick or coals.
# Profiles 1 and 2 share the carried torch and lantern. 4 is a wick, 5 is banked coal.
# Fixed pictures from islesart.LIGHTS. The psionic orb uses the coin's cool light.
ISLES = {8100: (1, 8), 8101: (1, 9), 8102: (3, 5)}
PYRES = {8180: (1, 11), 8181: (1, 11), 8182: (1, 7)}  # The signal pyre, lit, and the ember vent.
EVENING = {7010: (1, 11)}  # (elvenevenings.FIRE_PICTURE)
SL = {**ISLES, **EVENING, **PYRES, **{ssiart.CAMPFIRE + n: (1, 20) for n in range(1, 46)},
      140: (1, 3), 255: (1, 9), 870: (1, 6), 532: (5, 4), 260: (2, 14),
      206: (4, 3), 208: (4, 2), 790: (4, 7), 882: (4, 3), 1033: (4, 7),
      1705: (4, 1), 1810: (4, 1), 1077: (2, 23),
      158: (1, 9), 43: (1, 9), 1636: (1, 36), 1637: (1, 36),  # a ring of stones and a spit with a fire, a gate of flames
      **dict.fromkeys((706, 707, 806, 1368, 1982, 2011), (1, 4)), **dict.fromkeys((1983, 1990, 1996), (1, 6)),
      1198: (1, 8), 580: (1, 37), 581: (1, 38),  # braziers on a foot; torches in a wall's corner
      **dict.fromkeys((735, 736), (1, 23)), **dict.fromkeys((1168, 1169, 1761, 1762), (1, 35)),  # ovens and a forge
      134: (5, 33), 1396: (5, 33), 153: (5, 9), 261: (5, 8),  # a clay stove, a pot on coals
      **dict.fromkeys((498, 499, 500, 603), (4, 33)), 515: (4, 2), 740: (4, 2), 530: (4, 1)}  # a wall's niches, candles, a lamp
RAV = {**ISLES, **EVENING, **PYRES, **{ssiart.CAMPFIRE + n: (1, 20) for n in (1, *range(50, 70))},
       2569: (5, 6), 3818: (5, 5), 3819: (5, 5), 3820: (5, 5),
       3121: (4, 5), 3821: (4, 5), 3822: (4, 4), 3343: (1, 30),
       1162: (1, 7), 2540: (2, 12), 2557: (2, 25),
       648: (1, 15), 2634: (1, 24), 2638: (1, 31),  # a ring of stones with a fire, a forge from above and beside
       563: (5, 40), 564: (5, 40), 1516: (5, 9), 3061: (5, 10), 2999: (4, 11)}  # stoves, coals, a stone lamp
ELEMENTALS = {1077, 2540, 2557}
# {picture: the frame with no flame}: an empty bracket, a cold tripod, candles put out, an unlit pyre.
DARK = {140: 2, 532: 1, 206: 1, 208: 1, 882: 0, 1033: 0, 1705: 0, 1810: 1, 8180: 0,
        158: 0, 648: 0, 530: 1, 1636: 1, 1637: 1}

# A light copied to a map of other colours, or into the other game, is a new picture (areaart.Imports).
# Its number says which light it is of and which area it stands in, so it shines like the original.
COPIES, AREAS = 23000, 70
FIXED = {"sl": (140, 206, 208, 255, 260, 532, 790, 870, 882, 1033, 1705, 1810),
         "wotr": (1162, 2569, 3121, 3343, 3818, 3819, 3820, 3821, 3822)}  # Only ever add a light at the end.
COPIED = {(game_id, picture): COPIES + AREAS * i for i, (game_id, picture) in enumerate(
    [("sl", n) for n in FIXED["sl"]] + [("wotr", n) for n in FIXED["wotr"]])}


def copied(game_id, picture, area):
    """The number for AREA's copy of a light's picture, or None for a picture that gives no light."""
    first = COPIED.get((game_id, picture))
    return None if first is None else first + area


for _key, _first in COPIED.items():
    _light = (SL if _key[0] == "sl" else RAV)[_key[1]]
    for _table in (SL, RAV):
        _table.update(dict.fromkeys(range(_first, _first + AREAS), _light))
    if _key[0] == "sl" and _key[1] in DARK:
        DARK.update(dict.fromkeys(range(_first, _first + AREAS), DARK[_key[1]]))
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


def profiles(gd, ravager, *, daytime_sky=None, wide=False):
    """One bulk read of the current area's map records. Inactive entries stay dark.
    WIDE: Dark Sun Recompiled's wide map, which draws things the game's own view has not come near yet."""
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
        # The native pass checks membership each frame. Reject an unloaded sprite here: the game draws nothing for it yet.
        if not wide and struct.unpack_from("<H", data, at + layout.slot)[0] == 0xffff:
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
        if data[at + layout.height - 2] == DARK.get(picture):
            continue
        if picture in ELEMENTALS:
            index = gd.combatant_creature(thing)
            if index is None:
                continue
            rec = gd.creature(index)
            if len(rec) <= game.CREATURE_STATUS or rec[game.CREATURE_STATUS] in (rings.STATUS_DEAD, 8):
                continue
        lights[2*thing:2*thing+2] = bytes(rules[picture])
    return bytes(lights)


LIT = 0x80  # (a profile's kind byte: the thing stands in a light; the kinds are 1-8)
DARKNESS = 6  # (a continual darkness lantern's kind)
IN_DARK = 0x40  # (... the thing stands in magical darkness: the helpers' IN_THE_DARK)
NIGHT_EYES = 0x20  # (... the thing sees in the dark: nightvision.py, the helpers' SEES_BY_NIGHT)
MARKS = LIT | IN_DARK | NIGHT_EYES  # (light_sizes.inc's LIT_BITS)
CONTINUAL = 3  # (continual light: the coin's, the lantern's, the psionic orb's)
COOL_TORCH, COOL_LANTERN = 7, 8  # (kinds 1 and 2 in the coin's blue-white: gearlight.py's)
DARK_RADIUS = 60  # (the coin's: Daaki's, 2026-12-22)
RADII = (30, 44, 60, 18, 24)  # (each kind's outer radius: dos/light_sizes.inc's, read from the helper when it has them)

# How far a light goes by the Player's Handbook (Table 63, p. 118: torch 15 feet, hooded lantern 30, continual light 60, candle
# 5, campfire 35, bonfire 50), a square being 16 dots and 5 feet: Dark Sun Recompiled's wide map draws them so, and says so
# (nighttint.BOOK_AT). The same numbers are in its runtime/wide_glow.h (glow_book, fire_kind). The book names no banked coals,
# and the darkness lantern's dark stays Daaki's.
BOOK = {1: 48, 2: 96, CONTINUAL: 192, 4: 16, 5: RADII[4], DARKNESS: DARK_RADIUS, COOL_TORCH: 48, COOL_LANTERN: 96}
CAMPFIRES = {7010, *range(ssiart.CAMPFIRE + 1, ssiart.CAMPFIRE + 70), *range(COPIED["sl", 260], COPIED["sl", 260] + AREAS)}
BONFIRES = {8181}  # (the signal pyre; and Shattered Lands' gate of flames)
BOOK_FIRES = {sequel: {**dict.fromkeys(CAMPFIRES | camps, 112), **dict.fromkeys(BONFIRES | bonfires, 160)}
              for sequel, camps, bonfires in ((False, {43, 158, 260}, {1636, 1637}), (True, {648}, set()))}


def centre(data: bytes, thing: int, kind_height: Tuple[int, int], ravager: bool) -> Tuple[int, int]:
    """A map light's centre on the map, as the helpers' WORLD_COLLECT puts it: the picture's middle across,
    the profile's depth below its top."""
    layout = npclights.RAV_THING if ravager else npclights.SL_THING
    at = thing * layout.size
    left, top = struct.unpack_from("<hh", data, at + 3)
    width = data[at + layout.width]
    rise = struct.unpack_from("<b", data, at + layout.rise)[0]
    return left + width // 2, top + kind_height[1] - rise


def reaches(centre_, point) -> bool:
    """POINT inside the octagon of CENTRE_ (x, y, radius), as the helpers' light_span draws it."""
    (cx, cy, r), (x, y) = centre_, point
    dy = abs(y - cy)
    return dy < r and abs(x - cx) <= min(r - dy // 2, 2 * (r - dy))


CARRIED = (1, 2, CONTINUAL, DARKNESS, COOL_TORCH, COOL_LANTERN)  # (the kinds a party member can carry)


def reach(radii=RADII) -> Dict[int, int]:
    """{each kind: its outer radius}, RADII those of kinds 1 to 5."""
    return {**dict(enumerate(radii, 1)), DARKNESS: DARK_RADIUS, COOL_TORCH: radii[0], COOL_LANTERN: radii[1]}


SHUT = 0xC0  # (a square of the walk map nobody walks or sees through: a wall, a shut door. Tyr's windows are open to sight)
FLAME = ((0, 0), (4, 0), (-4, 0), (0, 4), (0, -4))  # (a flame has a size)


def shut(walls: bytes, col: int, row: int) -> bool:
    return 0 <= col < squares.MAP_W and 0 <= row < squares.MAP_H and walls[row * squares.MAP_W + col] & SHUT == SHUT


def clear(walls: bytes, start, end) -> bool:
    """No wall on the squares between two points of the ground, as Dark Sun Recompiled's runtime/wide_walls.c goes over them."""
    (x, y), (ex, ey) = ((v + .5) / 16 for v in start), ((v + .5) / 16 for v in end)
    dx, dy, col, row, last = ex - x, ey - y, int(x // 1), int(y // 1), (int(ex // 1), int(ey // 1))
    across, down = abs(1 / dx) if dx else 1e9, abs(1 / dy) if dy else 1e9
    tx = (col + 1 - x if dx > 0 else x - col) * across if dx else 1e9
    ty = (row + 1 - y if dy > 0 else y - row) * down if dy else 1e9
    while (col, row) != last and min(tx, ty) <= 1:
        if tx < ty:
            tx, col = tx + across, col + (1 if dx > 0 else -1)
        else:
            ty, row = ty + down, row + (1 if dy > 0 else -1)
        if shut(walls, col, row):
            return False
    return True


def sees(walls: bytes, foot, point) -> bool:
    """Whether a light standing at FOOT shines on POINT, past the WALLS of the walk map: from two of FLAME's five places or more."""
    x, y = foot
    if shut(walls, x >> 4, y >> 4):  # (a torch on a wall burns before it, a square and a half out: Dark Sun Recompiled's wide_walls.c has the same)
        for _ in range(6):
            if not shut(walls, x >> 4, y >> 4):
                break
            y = ((y >> 4) + 1) * 16 + 8
        if not shut(walls, x >> 4, (y >> 4) + 1):
            y += 16
    places = [(x + dx, y + dy) if not shut(walls, (x + dx) >> 4, (y + dy) >> 4) else (x, y) for dx, dy in FLAME]
    return sum(clear(walls, place, point) for place in places) >= 2


def _scene(gd, ravager: bool, world: bytes, equipped: bytes, radii, book=False):
    """(the lights' [(kind, (x, y, radius), where it stands on the ground)], a map thing's point): a party member's light at its
    feet 8 above, as the helpers centre it, a map light's or a bearer's own. BOOK: the reaches BOOK's, not RADII's."""
    layout = npclights.RAV_THING if ravager else npclights.SL_THING
    size = layout.size
    data = gd.guest.read(gd.ds * 16 + layout.things, COUNT * size)

    def place(thing):
        x, y = struct.unpack_from("<hh", data, thing * size + layout.feet)
        return x, y - 8
    sizes = BOOK if book else reach(radii)
    out = [(equipped[t], (x, y, sizes[equipped[t]]), (x, y + 8)) for t in range(4) if equipped[t] in CARRIED for x, y in (place(t),)]
    for t in range(COUNT):
        kind = world[2 * t] & ~MARKS
        if kind in sizes:
            size_ = sizes[kind]
            if book and kind in (1, 2):
                size_ = BOOK_FIRES[bool(ravager)].get(struct.unpack_from("<H", data, t * size + layout.picture)[0], size_)
            x, y = centre(data, t, (kind, world[2 * t + 1]), ravager)
            top, = struct.unpack_from("<h", data, t * size + 5)
            out.append((kind, (x, y, size_), (x, max(y, top + data[t * size + layout.height] - 1))))
    return out, place


def lit_things(gd, ravager: bool, world: bytes, equipped: bytes, radii=RADII, book=False, walls=b"") -> Set[int]:
    """The map things (combatants) standing in a light: inside the outer band of a party member's light, a map
    light's or a bearer's own, the same octagon the helpers draw (BOOK: as wide as Dark Sun Recompiled draws it),
    and not of a continual darkness lantern's (no light shines there). An attack at a lit target has no moonlight or starlight penalty, and by
    starlight may be a shot (NIGHT_HIT, UNSEEN: Combat & Tactics' Limited Visibility, 2026-12-09).
    WALLS, the live walk map: a light shines on nobody behind a wall or a shut door (Daaki's, 2026-12-30)."""
    lights, place = _scene(gd, ravager, world, equipped, radii, book)
    if not any(kind != DARKNESS for kind, *_ in lights):
        return set()
    out = set()
    for thing in gd.combatants():
        if thing < COUNT:
            x, y = place(thing)
            kinds = {kind for kind, at, foot in lights if reaches(at, (x, y)) and (
                kind == DARKNESS or not walls or sees(walls, foot, (x, y + 8)))}
            if kinds and DARKNESS not in kinds:
                out.add(thing)
    return out


def dark_things(gd, ravager: bool, world: bytes, equipped: bytes, radii=RADII, book=False) -> Set[int]:
    """The map things standing in a continual darkness lantern's dark, but where continual light meets it
    (each cancels the other: the Player's Handbook's Continual Light)."""
    lights, place = _scene(gd, ravager, world, equipped, radii, book)
    out = set()
    for thing in gd.combatants():
        if thing < COUNT:
            kinds = {kind for kind, at, _ in lights if reaches(at, place(thing))}
            if DARKNESS in kinds and CONTINUAL not in kinds:
                out.add(thing)
    return out


def with_lit(world: bytes, lit, dark=(), eyes=()) -> bytes:
    """WORLD with LIT set in each lit thing's kind byte, IN_DARK in each darkened one's and NIGHT_EYES in EYES'."""
    out = bytearray(world)
    for things, bit in ((lit, LIT), (dark, IN_DARK), (eyes, NIGHT_EYES)):
        for thing in things:
            out[2 * thing] |= bit
    return bytes(out)
