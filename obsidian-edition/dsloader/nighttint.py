"""Day and night on the map (DSCLOG's NIGHT_PASS), kept up by the Loader.

The game has a clock (seconds from day 1, 00:00; a rest at a fire moves it on 8 hours) but no time of
day. Under the open sky the map's colours now follow the hour: blue at night, warm at dawn and dusk,
as they are by day. The palette isn't touched (the interface, the portraits and the screens share its
colours): DSCLOG puts each pixel of the map the game has just drawn (its floor, walls and things, before
its boxes and the pointer go on) through a table of 256 colours, each colour's nearest among the
palette's to itself in the hour's light. The Loader makes the table from the palette as DSCLOG last read
it off the screen (the shadows' DAC), or, as the party goes to another area, from that area's own in the game's
files (areapalette.py), so that its table is ready before it is drawn; for the hour in steps of a quarter of an
hour. It writes it into DSCLOG's tail (NIGHT_TAB, the header's +1901 giving NIGHT_ON's offset there, the table
after it) and has the view drawn again. The colours the game cycles (0-15: its water and glints; 240-248: its
fire) are left as they are, so fires and magic still glow.

Indoors, the normal palette lasts through the day and a fixed warm table runs at night.
Mixed maps use the leader's floor tile or a configured building rectangle. Equipped
lights select brighter tables around their carriers in either setting.
"""

import functools
import struct
from typing import Callable, Dict, FrozenSet, List, Optional, Tuple

from . import (arealights, areapalette, combatlog, gearlight, game, lightart, lightslot, moonlight, npclights,
               ravshine, rings, shadows, squares, stealth, torchfuel, worldlights, sunshade)

TSR_NIGHT_OFF = 1901  # DSCLOG's header: NIGHT_ON's offset in the tail (NIGHT_TAB right after it)
TSR_TAIL_SEG = 1834  # (the tail's segment)
MARK = b"NIGHT"  # right before NIGHT_ON in the tail: a helper without it (one of before this pass, its +1901
# some other field's bytes) is never written to
CYCLED = frozenset(range(16)) | frozenset(range(240, 249))  # Shattered Lands' cycled colours (icons.FIRE): kept
# as they are, and never given to another colour
RIPPLES = {CYCLED: ravshine.SL_RIPPLES}  # by the colours kept: two more runs the game cycles, each area's own silt,
# grass, water or lava. A still colour is never given one of theirs, which would have its ground pulse; each run
# stays as it is, whole, until the light is too far from it (AS_DRAWN): cut in two, it flickers
LAVA = {CYCLED: ravshine.SL_RIPPLES, frozenset(range(32)): (tuple(range(40, 48)),)}  # by the colours kept: the runs
# that are lava in some areas (lava), the sequel's Volcano and Shattered Lands' Lava Rift among them. Lava shines by
# itself: at night it keeps its colours and its bubbles, but not in magic darkness (LAVA_LIT)
LAVA_LIT = 0.5  # (the light, red, green and blue on average: midnight's has a little more)
AS_LIT = 0.8  # (a light dimmer than this always changes a run: dusk, a darkness lantern, a lantern's edge at night)
AS_DRAWN = 4  # (how many times worse than the nearest still colours, in squared distance: 07:00 to 16:15 for silt)
DAY = game.DAY
STEP = 15 * 60  # the light changes every quarter of an hour of the game's clock
# The light through the day: (hour, red, green, blue), each a part of the colour kept; between two, a
# straight line. Night blue and dim, dawn and dusk warm, noon a little warmer than the colours as drawn.
LIGHT = ((0, 0.36, 0.44, 0.74), (4, 0.36, 0.44, 0.74), (5, 0.55, 0.55, 0.78), (6, 1.0, 0.78, 0.72),
         (7, 1.0, 0.9, 0.85), (9, 1.0, 1.0, 1.0), (12, 1.04, 1.02, 0.95), (15, 1.0, 1.0, 1.0),
         (17, 1.0, 0.9, 0.75), (18, 1.0, 0.70, 0.48), (19, 0.72, 0.55, 0.55), (20, 0.48, 0.48, 0.70),
         (21, 0.36, 0.44, 0.74), (24, 0.36, 0.44, 0.74))
PLAIN = 0.03  # a light this near the colours as drawn draws them as they are (the pass off)
WEIGHTS = (2, 4, 3)  # how much a difference in red, green and blue counts in finding the nearest colour
HUE = 2  # ... and a difference in green against red and blue together (G - (R+B)/2): without it a grey street
# at night went to the sequel's dark violets, nearest by RGB alone (Ravager's after-ambush street, 2026-12-01)
# The night's own blue on a colour with next to none: this much of its brightness, all of it at midnight and less as the light
# is less blue. Without it orange sand and pure green leaves kept their colour in the night while all round them turned blue
# (the playtest of 2026-12-27); higher than 0.8 the brick walls go violet.
MOONLIT = 0.76
BRIGHTNESS = (2 / 7, 4 / 7, 1 / 7)  # (red, green and blue in it)
# A leaf's red left in the night, at midnight: with all of it Wake of the Ravager's yellow-green grass, red and green alike,
# turned gray beside trees gone blue-green. A LEAF has this much green for its red (yellow has less) and at most this much blue for its green.
LEAF_RED = 0.15
LEAF = (1.06, 0.56)
# Open regions omitted from stealth's skill-specific list: the Gemfields,
# the Serf's trading field and the roofless slave pens.
OPEN_SKY = frozenset((0x06, 0x26, 0x29))
REDRAW_AFTER = 0.3  # seconds after a new table to have the view drawn again


# A roof keeps the sky colour out. Its night light is the same from dusk to dawn.
INDOOR_NIGHT = (0.72, 0.61, 0.52)
STATUS_GONE = 8  # Both games use 8 for Gone. Ravager sets rings.STATUS_DEAD to 7 at run time.
NEUTRAL = 4  # (a creature's side, game.CREATURE_SIDE: neither the party's nor a foe)
LIGHT_TABLES = 5
LIGHT_BYTES = 1 + 256 * (1 + LIGHT_TABLES) + 4
# Magical darkness (dos/light_sizes.inc: kind 6): DARK marks a helper that draws it, DARK_TABLES' three past it,
# DARK_PAGE tables on from NIGHT_TAB; how much of the hour's light each band keeps, edge to core.
DARK_AT = LIGHT_BYTES + 5 + 2 * worldlights.COUNT + 30
COOL_AT = DARK_AT + 7  # (COOL marks a helper with the small blue-white lights, past the dark's three radii)
BY_DAY = (worldlights.DARKNESS, worldlights.CONTINUAL)  # (... the continual light that cancels it)
WARM = {worldlights.COOL_TORCH: 1, worldlights.COOL_LANTERN: 2}  # (what one without them draws instead)
DARK_PAGE = 9
DARK_BANDS = (0.6, 0.46, 0.36)
# Dark Sun Recompiled's wide map lights each dot in full color (its runtime/wide_light.h): told the hour's light itself in the
# unused bytes after the program's name (guestmem.RECOMPILED_ADDR), which begin with EXACT_MARK in a program that reads them.
# The tables below go on as they are: the game's own 320x200 picture is drawn with them.
EXACT_AT, EXACT_MARK = 0xFFFD8, b"LIT1"
EXACT_SIZE = 12
WALLS_AT, WALLS_MARK = EXACT_AT - 4, b"WALL"  # (it stops lights at walls and shut doors: worldlights.sees)
BOOK_AT, BOOK_MARK = EXACT_AT + EXACT_SIZE, b"BOOK"  # (it draws lights as far as the Player's Handbook says: worldlights.BOOK)
# ... and, on an area with houses and open ground, the light on the other of the two than where the leader stands (other_record):
# its wide map shows the street round a house, which was as light as the rooms while the party was in one.
OTHER_AT, OTHER_MARK, SKYS, HOUSES = 0xFFF10, b"LIT2", 1, 2
TAIL_SPAN = 1 + 256 * (DARK_PAGE + len(DARK_BANDS))  # (NIGHT_ON to the last of them)


def continual(gd, creature: int, offset: int, packed: bool = False) -> int:
    """The kind of the continual light or darkness CREATURE wears or wields (Moonlight, moonlight.py), 0 for none or
    both (they cancel). PACKED: a lantern anywhere among what it carries counts as worn."""
    found = set()
    for _, item, _ in gd._worn(creature):
        obj = -struct.unpack_from("<h", item)[0] - offset
        if obj in (*lightart.CONTINUAL, lightart.DARK_LANTERN) and (packed or item[game.ITEM_SLOT] in lightslot.SLOTS[obj]):
            found.add(worldlights.DARKNESS if obj == lightart.DARK_LANTERN else worldlights.CONTINUAL)
        elif moonlight.wielded(item, sequel=bool(offset)):
            found.add(worldlights.CONTINUAL)
    return found.pop() if len(found) == 1 else 0


def exact_record(rgb: Optional[Tuple[float, float, float]]) -> bytes:
    """What Dark Sun Recompiled is told of the light RGB (None: the colours as they are): the mark, on or off, red, green and
    blue in thousandths, and the sum of it all, so that one half written is not taken."""
    out = EXACT_MARK + struct.pack("<B3H", rgb is not None, *(round(1000 * v) for v in rgb or (0, 0, 0)))
    return out + bytes([sum(out) & 255])


def other_record(other: Optional[Tuple[int, Tuple[float, float, float]]]) -> bytes:
    """exact_record's twin for the OTHER light: (SKYS or HOUSES, its rgb), None where there is but one."""
    kind, rgb = other or (0, (0, 0, 0))
    out = OTHER_MARK + struct.pack("<B3H", kind, *(round(1000 * v) for v in rgb))
    return out + bytes([sum(out) & 255])


def bearers(gd, ravager: bool, offset: int) -> Dict[int, Tuple[int, int]]:
    """{map thing: (kind, its flame's depth below the picture's top)} for each of the party's living foes on the
    map that wears a continual lantern (the false patriarch's true form, from its first pass) or wields a weapon that
    gives light (gearlight.py: the Hot Springs' Templar's Searing Blade). In the sequel, whose
    people the Loader doesn't dress (people.py), a foe that carries a lantern wears it: Solurnis. Not a neutral, such as a
    merchant with a lantern the party sold."""
    layout = npclights.RAV_THING if ravager else npclights.SL_THING
    out = {}
    fighters = gd.combatants()
    if not fighters:
        return out
    drawn = worldlights.listed(gd, ravager)
    ours = gd.creature(0)[game.CREATURE_SIDE] & 7
    for thing, creature in fighters.items():
        if creature < game.PARTY_SIZE or thing >= worldlights.COUNT or thing not in drawn:
            continue
        rec = gd.creature(creature)
        if (len(rec) <= game.CREATURE_STATUS or struct.unpack_from("<h", rec)[0] <= 0
                or rec[game.CREATURE_STATUS] in (rings.STATUS_DEAD, STATUS_GONE)
                or rec[game.CREATURE_SIDE] & 7 in (ours, NEUTRAL)):
            continue
        fire = gearlight.shed(gd, creature, ravager)
        kind = continual(gd, creature, offset, packed=ravager) or (fire[0] if fire else 0)
        if kind:
            at = gd.ds * 16 + layout.things + thing * layout.size
            out[thing] = kind, gd.guest.read(at + layout.height, 1)[0] * 2 // 3
    return out


def carriers(gd, offset):
    """The widest worn source for each map thing, of two as wide the blue-white one."""
    result, reach = bytearray(4), worldlights.reach()
    for thing in range(4):
        member = gd.combatant_creature(thing)
        if member is None or not 0 <= member < game.PARTY_SIZE:
            continue
        rec = gd.creature(member)
        if len(rec) <= game.CREATURE_STATUS or rec[game.CREATURE_STATUS] in (rings.STATUS_DEAD, STATUS_GONE):
            continue
        fire = gearlight.shed(gd, member, sequel=bool(offset))
        kinds = [fire[0]] if fire else []
        for _, item, _ in gd._worn(member):
            obj = -struct.unpack_from("<h", item)[0] - offset
            slot = item[game.ITEM_SLOT]
            if obj == lightart.TORCH and slot in lightslot.SLOTS[lightart.TORCH] and item[torchfuel.CHARGES]:
                kinds.append(1)
            if obj == lightart.LANTERN and slot in lightslot.SLOTS[lightart.LANTERN]:
                kinds.append(2)
        result[thing] = continual(gd, member, offset) or max(kinds, key=lambda k: (reach[k], k), default=0)
    return bytes(result)


@functools.lru_cache(maxsize=16)
def dark_tables(palette, rgb, keep):
    """Magical darkness' three bands, edge to core: the hour's light, dimmer."""
    return b"".join(night_table(palette, tuple(f * v for v in rgb), keep) for f in DARK_BANDS)


@functools.lru_cache(maxsize=16)
def light_tables(palette, rgb, keep):
    # The outer edge shares the ambient hue. Two stronger bands for firelight
    # and two for the blue-white coin are all mapped from the original pixels.
    # Each a part of the way from the hour's light to its target: brighter since
    # Daaki's 2026-12-08 ask (they were 0.20, 0.56, 0.94, 0.54, 0.90), the core
    # now the target itself.
    warm, cool = (1.16, 0.98, 0.72), (1.0, 1.09, 1.24)
    bands = ((0.32, (1, 1, 1)), (0.70, warm), (1.0, warm), (0.66, cool), (1.0, cool))
    return b"".join(night_table(palette, tuple(a + f * (b - a) for a, b in zip(rgb, target)), keep)
                    for f, target in bands)


def light(seconds: int) -> Tuple[float, float, float]:
    """The light at that time of the game's clock, in steps of STEP."""
    hour = (seconds % DAY) // STEP * STEP / 3600
    for (h0, *a), (h1, *b) in zip(LIGHT, LIGHT[1:]):
        if h0 <= hour < h1:
            f = (hour - h0) / (h1 - h0)
            return tuple(round(x + (y - x) * f, 3) for x, y in zip(a, b))
    return tuple(LIGHT[0][1:])


def plain(rgb) -> bool:
    return all(abs(v - 1.0) <= PLAIN for v in rgb)


def lava(palette: bytes, keep: FrozenSet[int]) -> List[Tuple[int, ...]]:
    """The runs of LAVA that are lava in the area of this PALETTE: every colour in one far more red than green, and next
    to no blue in it."""
    def hot(i):
        r, g, b = palette[3 * i:3 * i + 3]
        return r >= 2 * g and b <= 4 and r >= 10
    return [run for run in LAVA.get(keep, ()) if all(hot(i) for i in run)]


@functools.lru_cache(maxsize=32)
def night_table(dac: bytes, rgb: Tuple[float, float, float], keep: FrozenSet[int] = CYCLED) -> bytes:
    """Each colour's nearest among those not in KEEP to itself in the light RGB, a blue one's on all (MOONLIT), a leaf's red
    mostly gone (LEAF_RED) (DAC: 0-63 values, as
    DSCLOG read the palette; nearest by WEIGHTS and HUE), a still colour's among the still ones and a
    ripple whole (RIPPLES); KEEP's and lava's (LAVA) as they are."""
    pal = [tuple(min(63, dac[i * 3 + k]) * 4 for k in range(3)) for i in range(256)]
    hot = lava(dac, keep)
    runs = {*RIPPLES.get(keep, ()), *hot}
    moving = frozenset(i for run in runs for i in run)
    if sum(rgb) / 3 >= LAVA_LIT:
        runs = runs.difference(hot)
    free = [i for i in range(256) if i not in keep]
    still = [i for i in free if i not in moving]
    tilt = [p[1] - (p[0] + p[2]) / 2 for p in pal]
    night = min(1.0, max(0.0, (1 - rgb[0] / rgb[2]) / (1 - LIGHT[0][1] / LIGHT[0][3])))

    def in_light(c):
        blue = max(c[2], night * MOONLIT * sum(w * v for w, v in zip(BRIGHTNESS, c)))
        leaf = c[1] >= c[0] * LEAF[0] and c[2] <= c[1] * LEAF[1]
        red = c[0] * (1 - night * (1 - LEAF_RED)) if leaf else c[0]
        return tuple(min(255.0, v * k) for v, k in zip((red, c[1], blue), rgb))

    want = {i: in_light(pal[i]) for i in free}

    def apart(j, wanted):
        return (sum(w * (a - b) ** 2 for w, a, b in zip(WEIGHTS, pal[j], wanted)) +
                HUE * (tilt[j] - (wanted[1] - (wanted[0] + wanted[2]) / 2)) ** 2)

    @functools.lru_cache(maxsize=None)
    def nearest(wanted):
        return min(still, key=lambda j: apart(j, wanted))

    out = bytearray(range(256))
    for i in still:
        out[i] = nearest(want[i])
    for run in runs:
        if (sum(rgb) / 3 < AS_LIT or sum(apart(i, want[i]) for i in run) >
                AS_DRAWN * sum(apart(nearest(want[i]), want[i]) for i in run)):
            for i in run:
                out[i] = nearest(want[i])
    return bytes(out)


def region_map(path: Optional[str], chunk: str, region: int) -> Optional[bytes]:
    """The region's map (a tile number a square, stealth.MAP_WIDTH to a row) from its RGN file at PATH, the
    chunk CHUNK (Shattered Lands' 'RMAP', the sequel's 'MAP '); None when it can't be read."""
    from . import gff
    try:
        with open(path, "rb") as f:
            data = gff.read_gff(f.read()).get((chunk, region))
    except (OSError, TypeError, ValueError, gff.GffError):
        return None
    return data if data and len(data) >= stealth.MAP_WIDTH * stealth.MAP_HEIGHT else None


class NightTint:
    def __init__(self, keep: FrozenSet[int] = CYCLED, night_off: int = TSR_NIGHT_OFF,
                 open_sky: FrozenSet[int] = OPEN_SKY, view_redraw: int = shadows.TSR_VIEW_REDRAW,
                 floor_map: Optional[Callable[[int], Optional[bytes]]] = None,
                 outdoors: Optional[FrozenSet[int]] = None, indoor_tiles: Optional[Dict[int, FrozenSet[int]]] = None,
                 buildings=None, picture_offset: int = 0,
                 area_palette: Optional[areapalette.AreaPalette] = None):
        """KEEP: the colours the game cycles; NIGHT_OFF: the header's word with NIGHT_ON's offset in the tail
        (DSCLOG's +1901, DSCLOG2's +2138); OPEN_SKY: the maps under the sky the outdoor test leaves out;
        VIEW_REDRAW: the header's word that has the view drawn again (DSCLOG's +242, DSCLOG2's +1922);
        AREA_PALETTE: the regions' own palettes, DSCLOG's copy alone without one."""
        self.keep, self.night_off, self.open_sky = keep, night_off, open_sky
        self.view_redraw = view_redraw
        # FLOOR_MAP: a region's map (region_map) for the maps with roofed floors and open ground; OUTDOORS and
        # INDOOR_TILES: the regions all under the sky and those maps' roofed floors (stealth's by default)
        self.floor_map, self.outdoors, self.indoor_tiles = floor_map, outdoors, indoor_tiles
        self.buildings = buildings or {}
        self.picture_offset = picture_offset
        self.area_palette = area_palette
        self.world_capable = False
        self._world = None
        self._marked = None  # (the profiles as written: the lit things' top bits in)
        self.lit = set()  # the map things standing in a light at night (worldlights.lit_things)
        self.dark = set()  # ... and in magical darkness, at any hour (worldlights.dark_things)
        self.eyes = set()  # the party members who see in the dark (nightvision.py, the dice log's)
        self.dark_capable = False
        self.cool_capable = False
        self._worn_kinds = bytes(4)  # (carriers', as last read)
        self._bearers: Dict[int, Tuple[int, int]] = {}  # (bearers')
        self._dark_table: Optional[bytes] = None
        self._sizes = None  # (the helper's light radii, light_sizes.inc's, once read)
        self._world_region = None
        self._extended = False
        self._carriers = None
        self._poll_equipment_at = 0.0
        self._maps: Dict[int, Optional[bytes]] = {}
        self._map_retry: Dict[int, float] = {}  # (when a region's unread map is read again: _floor_tiles)
        self._map_region: Optional[int] = None  # (the region under_sky was last asked about)
        self._written: Optional[tuple] = None  # (the light, the palettes) of the table DSCLOG has
        self._table: Optional[bytes] = None  # that table (None: the pass off), so that a palette changed only in
        # the cycled colours (KEEP: never matched to) leaves it and the view as they are
        self._exact: Optional[bytes] = None  # (exact_record's, as last written)
        self._other: Optional[bytes] = None  # (other_record's)
        self._hour: Optional[bytes] = None  # (sunshade.record's)
        self._redraw_at: Optional[float] = None
        self._at: Optional[int] = None  # NIGHT_ON's address once MARK is found before it; -1: not this helper's

    def wanted(self, gd, on: bool) -> Optional[Tuple[float, float, float]]:
        """The light the map is to be drawn in, None for its colours as they are."""
        return self._light_at(gd, gd.game_time()) if on else None

    def _light_at(self, gd, seconds):
        return None if seconds is None else self._light_of(self.under_sky(gd), seconds)

    @staticmethod
    def _light_of(sky: bool, seconds: int):
        """The light at that time under the open SKY, or in a house."""
        if not sky:
            return INDOOR_NIGHT if stealth.night_hour(game.hour_of(seconds)) else None
        rgb = light(seconds + game.CLOCK_START)
        return None if plain(rgb) else rgb

    def _other_light(self, gd, seconds, rgb):
        """What the program is told of the light where the leader, in the light RGB, is not (other_record): None on an area
        that is all houses or all open ground, and while both are lit alike."""
        region = gd.region()
        floors = stealth.INDOOR_TILES if self.indoor_tiles is None else self.indoor_tiles
        if seconds is None or region in getattr(gd, "area_sky", {}) or (region not in self.buildings and region not in floors):
            return None
        sky = not self.under_sky(gd)
        other = self._light_of(sky, seconds)
        return None if other == rgb else (SKYS if sky else HOUSES, other or (1., 1., 1.))

    def under_sky(self, gd, square=None) -> bool:
        """The party's leader stands under the open sky: an open map, or open ground on a map with roofed floors
        (the floor under the leader not one of INDOOR_TILES', read from the region's map: FLOOR_MAP)."""
        region = gd.region()
        if region != self._map_region:  # (come into a region: a map it couldn't read before is read again)
            self._map_region = region
            self._map_retry.pop(region, None)
        if region in getattr(gd, "area_sky", {}):
            return gd.area_sky[region]
        if region in self.buildings:
            x, y = gd.leader_square() if square is None else square
            if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in self.buildings[region]):
                return False
        outdoors = stealth.OUTDOORS if self.outdoors is None else self.outdoors
        if region in self.open_sky or region in outdoors:
            return True
        floors = (stealth.INDOOR_TILES if self.indoor_tiles is None else self.indoor_tiles).get(region)
        if floors is None:
            return False
        tiles = self._floor_tiles(region)
        if tiles is None:  # (no map to go by: the region's open ground)
            return True
        x, y = gd.leader_square() if square is None else square
        if not (0 <= x < stealth.MAP_WIDTH and 0 <= y < stealth.MAP_HEIGHT):
            return True
        return tiles[y * stealth.MAP_WIDTH + x] not in floors

    MAP_RETRY = 5.0  # (seconds before a region map that couldn't be read is read again: _floor_tiles)

    def _floor_tiles(self, region: int) -> Optional[bytes]:
        """The region's map (FLOOR_MAP), kept once read. One that couldn't be read (a file refused for a moment,
        #1007) is read again when the party comes back to the region, or MAP_RETRY seconds on: the region is
        open ground meanwhile, not for the rest of the session."""
        import time
        now = time.monotonic()
        if region in self._maps and (self._maps[region] is not None or now < self._map_retry.get(region, 0.0)):
            return self._maps[region]
        tiles = self.floor_map(region) if self.floor_map else None
        self._maps[region] = tiles
        if tiles is None:
            self._map_retry[region] = now + self.MAP_RETRY
        return tiles

    def update(self, gd, tsr_hdr: int, on: bool, palettes: int, now: float, dac=None) -> None:
        """ON: the Options tab's switch. PALETTES: the shadows' count of palettes read (a new one, a new
        table). DAC: a reader of the palette DSCLOG last read (768 bytes), the far block's by default. Both only once
        the screen has the area's own palette, or for one whose own can't be read (AREA_PALETTE)."""
        guest = gd.guest
        dac = dac or (lambda: combatlog.tsr_dac(guest, tsr_hdr))
        own = self.area_palette.ahead(gd.region(), palettes, dac) if on and self.area_palette else None
        seconds = gd.game_time() if on and (own or palettes) else None
        rgb = self._light_at(gd, seconds)
        at = self._night_on(guest, tsr_hdr)
        if at < 0:
            return
        other = self._other_light(gd, seconds, rgb) if guest.read(OTHER_AT, len(OTHER_MARK)) == OTHER_MARK else None
        if other and rgb is None:  # (the pass on for the other light's sake)
            rgb = (1., 1., 1.)
        world = worldlights.EMPTY
        equipped = bytes(4)
        night = False
        if seconds is not None and self._extended:
            night = stealth.night_hour(game.hour_of(seconds))
            rv = bool(self.picture_offset)
            npc_areas = npclights.RAV if rv else npclights.SL
            indoor_npcs = (not night and self.world_capable
                           and (gd.region() in npc_areas or arealights.of(gd).get(gd.region())))
            due = self._carriers is None or now >= self._poll_equipment_at
            if due:
                self._worn_kinds = carriers(gd, self.picture_offset)
                self._bearers = bearers(gd, rv, self.picture_offset) if self.dark_capable else {}
                if not self.cool_capable:
                    self._worn_kinds = bytes(WARM.get(k, k) for k in self._worn_kinds)
                    self._bearers = {t: (WARM.get(k, k), depth) for t, (k, depth) in self._bearers.items()}
            shroud = worldlights.DARKNESS in (*self._worn_kinds, *(kind for kind, _ in self._bearers.values()))
            if shroud and not self.dark_capable:  # (a helper from before the darkness lantern)
                self._worn_kinds, shroud = self._worn_kinds.replace(bytes([worldlights.DARKNESS]), b"\0"), False
            if shroud and rgb is None:
                rgb = (1., 1., 1.)
            if (night and rgb) or indoor_npcs or shroud:
                scene = (gd.region(), night) if self.world_capable else None
                if due or scene != self._world_region:
                    # (by day only the dark, and the continual light that cancels it)
                    equipped = self._worn_kinds if night or not shroud else bytes(
                        k if k in BY_DAY else 0 for k in self._worn_kinds)
                    if not night and not shroud:
                        equipped = bytes(4)
                    if self.world_capable:
                        sky = (lambda square: self.under_sky(gd, square)) if indoor_npcs else None
                        world = worldlights.profiles(gd, rv, daytime_sky=sky, wide=self._wide(guest)) \
                            if night or indoor_npcs else worldlights.EMPTY
                        if self._bearers and (night or shroud):
                            borne = bytearray(world)
                            for thing, light in self._bearers.items():
                                if night or light[0] in BY_DAY:
                                    borne[2 * thing:2 * thing + 2] = bytes(light)
                            world = bytes(borne)
                        self._world_region = scene
                        # (who stands in a light, for NIGHT_HIT's shot in the dark: at night only)
                        book = guest.read(BOOK_AT, len(BOOK_MARK)) == BOOK_MARK
                        if night:
                            stops = book and guest.read(WALLS_AT, len(WALLS_MARK)) == WALLS_MARK
                            self.lit = worldlights.lit_things(gd, rv, world, equipped, self._radii(guest, at), book,
                                                              squares.walk_map(gd) if stops else b"")
                        self.dark = worldlights.dark_things(gd, rv, world, equipped, book=book) if shroud else set()
                    self._poll_equipment_at = now + 0.25
                else:
                    equipped = self._carriers
                    world = self._world or worldlights.EMPTY
                if indoor_npcs and world != worldlights.EMPTY and rgb is None:
                    rgb = (1., 1., 1.)
            else:
                if due:
                    self._poll_equipment_at = now + 0.25
                self.dark = set()
        else:
            self.dark = set()
        shroud = worldlights.DARKNESS in equipped or worldlights.DARKNESS in world[::2]
        lit = any(equipped) or world != worldlights.EMPTY
        want = (rgb, (own or palettes) if rgb is not None else None, lit, shroud, night)
        changed = self._tell_exact(guest, rgb)
        changed |= self._tell_other(guest, other)
        self._tell_hour(guest, seconds)
        if want != self._written:
            table = None
            if rgb is not None:
                palette = bytearray(own or dac())
                for i in self.keep:
                    palette[3*i:3*i+3] = bytes(3)
                for run in lava(bytes(palette), self.keep):  # (whichever step its colours are at: the same table)
                    a, b = 3 * run[0], 3 * run[-1] + 3
                    palette[a:b] = b"".join(sorted(bytes(palette[i:i + 3]) for i in range(a, b, 3)))
                palette = bytes(palette)
                table = bytes(range(256)) if rgb == (1., 1., 1.) else night_table(palette, rgb, self.keep)
                if lit:
                    lights = light_tables(palette, rgb, self.keep)
                    if not night and shroud:  # (a carried continual light only cancels by day: it adds nothing)
                        plain_table = table
                        lights = plain_table + lights[256:768] + 2 * plain_table
                    table += lights
                if shroud:
                    dark = dark_tables(palette, rgb, self.keep)
                    if dark != self._dark_table:
                        guest.write(at + 1 + 256 * DARK_PAGE, dark)
                        self._dark_table = dark
                        changed = True
            if table != self._table or self._written is None:
                # (one night's table over another with the pass left on: what the game drew with it off showed
                # in daylight until the view was drawn again)
                if table:
                    guest.write(at + 1, table)
                else:
                    guest.write(at, bytes(1))
                self._table = table
                changed = True
            self._written = want
        if self._extended and equipped != self._carriers:
            guest.write(at + LIGHT_BYTES - 4, equipped)
            self._carriers = equipped
            changed = True
        if not night:  # (by day, with no clock or no extended pass, nobody is marked lit: last night's set forgotten)
            self.lit = set()
        marked = worldlights.with_lit(world, self.lit, self.dark, self.eyes) if self.world_capable else world
        if self.world_capable and (world != self._world or marked != self._marked):
            # (the lights themselves changed: the view drawn again, WORLD_ON left as it is meanwhile, or the lights
            # would go out for a moment; only who stands in them: the bits written, nothing drawn)
            dest = at + LIGHT_BYTES + 4
            changed |= world != self._world
            guest.write(dest + 1, marked)
            guest.write(dest, bytes([world != worldlights.EMPTY]))
            self._world, self._marked = world, marked
        if changed:
            if rgb is not None:
                guest.write(at, b"\x01")
            self._redraw_at = now + REDRAW_AFTER
        if self._redraw_at is not None and now >= self._redraw_at:
            self._redraw_at = None
            gd.guest.write(tsr_hdr + self.view_redraw, struct.pack("<H", 1))  # (shadows.redraw's, at this helper's word)

    @staticmethod
    def _wide(guest) -> bool:
        """Whether the game runs in Dark Sun Recompiled, whose map shows more than the game's own view."""
        return guest.read(EXACT_AT, len(EXACT_MARK)) == EXACT_MARK

    def _tell_exact(self, guest, rgb) -> bool:
        """Dark Sun Recompiled told the light RGB; True for one it hadn't. Nothing is written in DOSBox's memory."""
        record = exact_record(rgb)
        if record == self._exact:
            return False
        first, self._exact = self._exact is None, record
        if not self._wide(guest):
            return False
        guest.write(EXACT_AT, record)
        return not first or rgb is not None

    def _tell_other(self, guest, other) -> bool:
        """Dark Sun Recompiled told the OTHER light; True for one it hadn't."""
        record = other_record(other)
        if record == self._other or guest.read(OTHER_AT, len(OTHER_MARK)) != OTHER_MARK:
            return False
        first, self._other = self._other is None, record
        guest.write(OTHER_AT, record)
        return not first or other is not None

    def _tell_hour(self, guest, seconds) -> None:
        """Dark Sun Recompiled told the hour, for its shadows (sunshade.record)."""
        record = sunshade.record(seconds)
        if record != self._hour and guest.read(sunshade.RECORD_AT, len(sunshade.RECORD_MARK)) == sunshade.RECORD_MARK:
            guest.write(sunshade.RECORD_AT, record)
        self._hour = record

    def _radii(self, guest, at: int):
        """Each light kind's outer radius as the helper has it (dos/light_sizes.inc's 15 radii after
        WORLD_PROFILES), worldlights.RADII when they don't read as radii."""
        if self._sizes is None:
            raw = guest.read(at + LIGHT_BYTES + 5 + 2 * worldlights.COUNT, 15)
            ok = all(0 < raw[k] <= 80 and (k % 3 == 0 or raw[k] < raw[k - 1]) for k in range(15))
            self._sizes = tuple(raw[k] for k in range(0, 15, 3)) if ok else worldlights.RADII
        return self._sizes

    def address(self, guest, tsr_hdr: int) -> int:
        """NIGHT_ON's address (MARK before it, NIGHT_TAB after), -1 for a helper without the pass."""
        return self._night_on(guest, tsr_hdr)

    def _night_on(self, guest, tsr_hdr: int) -> int:
        """NIGHT_ON's address in the tail, -1 when MARK isn't right before it (a helper without the pass)."""
        if self._at is None:
            base = struct.unpack("<H", guest.read(tsr_hdr + TSR_TAIL_SEG, 2))[0] * 16
            at = base + struct.unpack("<H", guest.read(tsr_hdr + self.night_off, 2))[0]
            try:
                self._extended = guest.read(at - 10, 10) == b"LIGHTNIGHT"
                self.world_capable = self._extended and guest.read(at + LIGHT_BYTES, 4) == b"WLD1"
                self.dark_capable = self.world_capable and guest.read(at + DARK_AT, 4) == b"DARK"
                self.cool_capable = self.dark_capable and guest.read(at + COOL_AT, 4) == b"COOL"
                self._at = at if guest.read(at - len(MARK), len(MARK)) == MARK else -1
            except Exception:  # (an address past the guest's memory: not this helper's)
                self._at = -1
        return self._at
