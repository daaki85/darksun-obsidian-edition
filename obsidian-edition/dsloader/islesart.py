"""Shipped Grey Isles scenery and tile banks. No installed pictures in layouts."""
import json
import struct
from functools import lru_cache

from . import arenabox, art, dataitems, icons, isles, ravshine

# Positive editor donor keys above the stock area range. Save only names.
SETS = ("shore", "tunnel", "market", "house", "tribe", "druid", "ruins", "maze", "giants")
DONORS = {name: i for i, name in enumerate(SETS, 256)}
SCENERY = ("tent", "lodge", "totem", "drying-rack", "fruit-stall", "pottery-stall",
           "crate", "jars", "skimmer", "collapse", "standing-stones", "obelisk",
           "bed", "table", "chest", "strongbox", "cleared", "brazier", "fire-pit",
           "lit-brazier", "lit-fire-pit", "orb", "lit-orb", "skimmer-intact")
LAMP_SWITCHES = ("lamp-switch-1", "lamp-switch-2", "lamp-switch-3")
SWITCH = {"sl": 2243, "wotr": 1337}  # A switch of the game's own, for their record.
# Allocate from the high end to keep existing object numbers stable.
RETROFITS = LAMP_SWITCHES + ("crawl-seal", "crawl-open")
ACT_TWO = RETROFITS + (
    "salt-stack", "salt-sledge", "tsalaxa", "warehouse", "house-gate",
    "spice-stall", "spice-stall-shut", "silk-stall", "silk-stall-shut",
    "relic-stall", "relic-stall-shut", "moored-skimmer", "halfling-stair",
    "keepers-stone", "keepers-bell", "pallet", "pen-bars", "glyph-door",
    "glyph-open", "olom", "driftweed", "reed-hut", "shaman-hut", "horn-totem",
    "chief-seat", "kivssan-stone",
    "hall-arch", "freight-arch", "hold-bars", "hold-open", "water-trough",
)
# Paired frames in our own banks. The fixed versions stay available.
DOORS = ("glyph-door", "hold-bars", "crawl-seal")
STALLS = ("spice-stall", "silk-stall", "relic-stall")
TIMED = {name + "-timed": name for name in STALLS}
PAIRED = DOORS + ("glyph-open", "hold-open", "crawl-open") + STALLS + tuple(n + "-shut" for n in STALLS)
OUTER_PAIRS = {
    "bramble-gate": "bramble-gate-open", "signal-pyre": "lit-signal-pyre",
    "halfling-bloom": "halfling-bloom-cut", "curse-door": "curse-door-open",
    "device-stand": "device-stand-empty", "mirror-door": "mirror-door-clear",
}
OUTER = (*OUTER_PAIRS, *OUTER_PAIRS.values(), "spring-fountain")
LANDSCAPE = ("druid-hut", "conifer", "olive", "grove-stone", "giant-hut", "giant-seat",
             "chief-hut", "squat-hut", "fallen-hut", "boulder-pile", "smoke-vent", "broken-column", "tomb", "tomb-open", "ember-vent", "bone-heap")
# The thorns the Druid's maze is grown from. They stand close, each over its neighbour.
THICKETS = tuple(f"{kind}-{n}" for kind, count in (("thicket", 6), ("wide-thicket", 4), ("low-thicket", 3))
                 for n in range(1, count + 1))
# The hemp of Draj, 8 to 10 feet tall, in the greens and earth of area 38's palette. Each stands over the row behind it.
# The ash ones are the same clumps after a defiler's spell, of the same size, so one can take the other's place.
HEMP = tuple(f"hemp{ash}-{n}" for ash in ("", "-ash") for n in range(1, 6))
# Columns lying where they fell, in the greys of the game's own standing ones, and the fear maze's marks on its walls
# and floor. New names go on the end of LATER.
LATER = THICKETS + ("fallen-column", "fallen-shaft", "fallen-drum", "carved-eye", "claw-marks", "wall-crack",
                    "floor-mask", "fallen-column-earth", "fallen-shaft-earth", "fallen-drum-earth") + HEMP
# The same columns for red earth. Their pictures hold the shade they throw, in the paving's colours, so on
# earth it takes the earth's: {the file's colour: this one's}, on a map from area 6.
EARTH = {f"fallen-{piece}-earth": f"fallen-{piece}" for piece in ("column", "shaft", "drum")}
EARTH_SHADE = {84: 102, 85: 103, 86: 104, 87: 105}
# The skimmer under way: a map of its own where the craft stands still and the silt runs past it. SL only.
SILT_SPEED = 2  # map pixels a step of the pictures; the wheels turn 4 a frame, and a frame is two steps
# The silt is long pictures that repeat and slide west by that much, over and over. The game takes a picture's anchor
# as a signed byte and moves only what is anchored within 64 pixels of its view, so the west edge of Dark Sun
# Recompiled's wide view needs a picture that slides less: one that repeats every 32, or the same crests three times.
# Each stretch: its file, how far it repeats, how far it slides in one frame, how far along it starts, how far its
# picture reaches west of its anchor, and whether it stands north of the anchor ("-far", north of the craft).
SILT = {f"silt-{edge}{phase}{far}": ("silt-edge" if edge else "silt", 96, 32 if edge else 96,
                                     start + (32 if edge else 0), 96 if edge else 32, bool(far))
        for far in ("", "-far") for edge in ("", "edge-") for phase, start in (("a", 0), ("b", 48))}
SILT.update({f"silt-plain{side}": ("silt-plain", 32, 32, 0, west, False)
             for side, west in (("", 0), ("-west", 96), ("-east", -32))})
SILT_ROUND = 96 // SILT_SPEED  # steps, the same for all, so they go together
# The craft's pieces round the boards, which are ground: each one's anchor in its picture. People on deck stand in
# front of the far rail and behind the near side.
CRAFT = {"skimmer-stern": (46, 68), "skimmer-bow": (40, 48), "skimmer-rail": (80, 21), "skimmer-aft": (74, 16),
         "skimmer-fore": (70, 83), "skimmer-sail": (114, 117), "skimmer-wheel": (45, 45), "skimmer-dust": (48, 36)}
CROSSING = (*SILT, *CRAFT)
# The same craft at rest at the isles' shores, its sail rolled up, in colours every map has. A board leads aboard.
PARKED = {"skimmer-parked-deck-1": (40, 21), "skimmer-parked-deck-2": (40, 16), "skimmer-parked-stern": (29, 63),
          "skimmer-parked-bow": (44, 48), "skimmer-parked-aft-1": (33, 16), "skimmer-parked-aft-2": (33, 12),
          "skimmer-parked-fore-1": (4, 63), "skimmer-parked-fore-2": (42, 12), "skimmer-parked-fore-3": (42, 63),
          "skimmer-parked-mast-1": (29, 63), "skimmer-parked-mast-2": (54, 63), "skimmer-parked-wheel": (43, 44),
          "skimmer-plank": (11, 45)}
# Papan in the arena's box. The game's own picture there (object 1203 of area 42) is the balcony with the old Announcer in
# it, so hers lies over him, covers him to the pixel and comes out in front. What he covered and she doesn't is the box's
# black (254) and its dark red (80, which only area 42's palette has). Nothing can be set down in the box itself (25h
# takes the nearest open square), so she is anchored in the middle of the way in under it, square (30, 10).
BOX = {"papan-box": (10, 95)}
# The people of Draj in the arena's gallery, on both sides of the box. A script brings them in and sends them home (`show`
# and `hide`), and the game sets a thing down in the middle of a square, so every anchor is one's.
CROWD = {"crowd-rail-1": (56, 32), "crowd-rail-2": (50, 32)}
# Each strip's round (crowd_script): its frames, with how long each stands (96 a second). Frames 0 and 1 are the group at
# rest, 2 to 4 one of them with an arm up and 5 to 7 another. The two rounds differ in length, so the groups drift apart.
FIRST_CHEERS = ((2, 7), (3, 9), (4, 9), (3, 9), (4, 9), (3, 9), (4, 9), (2, 7))
SECOND_CHEERS = ((5, 7), (6, 9), (7, 9), (6, 9), (7, 9), (5, 7))
CROWD_ROUND = {
    "crowd-rail-1": ((0, 45), (1, 40), *FIRST_CHEERS, (0, 40), (1, 35), *SECOND_CHEERS),
    "crowd-rail-2": ((1, 30), *SECOND_CHEERS, (0, 60), (1, 50), *FIRST_CHEERS, (0, 40)),
}
# The sinkhole in the silt by the tribe's village. It lies out of sight until the party finds it (`show`), so it is hung
# from the middle of a square at its north edge: whoever stands on the lane is in front of it.
SINKHOLE = {"blackwash": (56, 8)}
ANCHORS = {**PARKED, **BOX, **CROWD, **SINKHOLE}  # pieces with an anchor of their own, that block no square
# The game draws what is anchored up to this far beside its view, and an anchor's rows go in a signed byte (cut).
REACH, ANCHOR = 64, 127
PIECES = frozenset(SCENERY + ACT_TWO + OUTER + LANDSCAPE + LATER + CROSSING + tuple(ANCHORS))
LIGHTS = {"lit-brazier": 8100, "lit-fire-pit": 8101, "lit-orb": 8102,
          "signal-pyre": 8180, "lit-signal-pyre": 8181, "ember-vent": 8182}
# Two-frame scenery a script switches with `toggle` (22h 5): closed or full first, then open or shut.
TOGGLES = ("crawl-seal", "glyph-door", "hold-bars", "spice-stall", "silk-stall", "relic-stall",
           *OUTER_PAIRS, "tomb")
# Names the game lacks, for LOOKS: entries in SL's NAME chunk past the Loader's own (names.OWN +
# names.EXTRA) and below the area items' (areaitems.finish: 400 on). The area builder writes them
# into the Loader's copy of GPLDATA; the game reserves as much memory as the chunk is long.
GATE, BOWL, STAND, LAMP, BELL = 396, 397, 398, 399, 394  # (395: messengers.UNSENT_NAME)
CRATE, WATER_JARS, CRACK = 392, 393, 391
NAMES = {CRATE: b"Crate", WATER_JARS: b"Water Jars", BELL: b"Bell", GATE: b"Gate",
         BOWL: b"Bowl", STAND: b"Stand", LAMP: b"Lamp", CRACK: b"Burning Crack"}
# What the Look box calls scenery a script searches or works: the game's own names (SL's NAME chunk,
# by number), or one of NAMES. Without one it shows the donor's, "Junk" or "Lever".
LOOKS = {
    **dict.fromkeys(("lit-orb", *LAMP_SWITCHES), LAMP),  # the tunnel's five lamps
    "crate": 52, "chest": 52, "jars": 242, "obelisk": 217, "keepers-bell": BELL,  # Chest (two), Jar, Obelisk
    **dict.fromkeys(("standing-stones", "keepers-stone", "kivssan-stone", "collapse"), 165),  # Rock
    **dict.fromkeys(("glyph-door", "curse-door"), 234),  # Door
    "crawl-seal": 283, "hold-bars": 45,  # A Wall, Grate
    "device-stand": STAND, "mirror-door": 132, "tomb": 105,  # Mirrors, Coffin
    "bramble-gate": 320, "halfling-bloom": 311,  # Rope-like Plant, New Plant
    "signal-pyre": 161, "lit-fire-pit": 161, "ember-vent": CRACK, "spring-fountain": 200,  # Fire equipment, Fountain
    "bone-heap": 188,  # Skeleton
    9565: 297, 1343: 217, 1309: BOWL,  # (the game's own scenery, by object: Shelf, Obelisk; its bowl is the "Elder's Bowl")
    10485: GATE,  # (a length of the bone fence)
    # (the game's own pictures of things to search, which it never lets anyone search)
    **dict.fromkeys((9559, 9560, 9561, 9902, 9232), 188), 9948: 282,  # Skeleton, Animal Bones
    **dict.fromkeys((9428, 9552), 52), **dict.fromkeys((9539, 9541, 10432), 148),  # Chest and crate, Cabinet
    9579: 297, 10385: 297, 9943: 179,  # Shelf (two), Junk
    "strongbox": 52, **dict.fromkeys(("spice-stall", "silk-stall", "relic-stall"), STAND),
}
# Of those, what can hold things: an actor's `loot` gives it a chest's record (areastory.container).
HOLDS = frozenset(("crate", "chest", "strongbox", "jars", "bone-heap", "tomb", 9565, 9579, 10385, 9943, 9948, 9559, 9560,
                   9561, 9902, 9232, 9428, 9552, 9539, 9541, 10432))

# Pieces whose Shattered Lands picture also holds the shade they throw. It falls south-east, past the
# piece, so each keeps the width and height of the piece alone to stand and block by.
SHADED = {"tent": (53, 41), "lodge": (64, 55), "reed-hut": (93, 74), "shaman-hut": (93, 74),
          **{stall + shut: (73, 54) for stall in STALLS for shut in ("", "-shut")}}
# The file's four shade colours, dark to light, and the first of the four that shade this ground on each
# source map's palette. No other palette has been matched, so there the shade is left out.
SHADE = range(88, 92)
SHADE_FROM = {7: 117, 9: 89}


def toggle_script(dx, dy):
    """SCMD for a two-frame toggle, as the Sewers' secret wall and grate have (SL SCMD 153 and 147):
    every slot shows frame 0 and holds; slot 34, which 22h 5 plays, shows frame 1 and holds. A second
    22h 5 plays the object's slot 0 again. The game draws an object with a script from the step's own
    offset, not the OJFF's, so each step carries the anchor (dx, dy)."""
    slots = [0] * 36
    slots[34] = 1
    hold = 2  # (byte 2: stay on this step)
    return struct.pack("<36H", *slots) + bytes([0, 0, hold, 0, 0, dx, dy, 0]) + bytes([1, 0, hold, 0, 0, dx, dy, 0])


def crowd_script(name):
    """SCMD for a strip of the crowd, its round (CROWD_ROUND) played again and again from slot 0."""
    return arenabox.script(CROWD_ROUND[name], CROWD[name])


def silt_step(name, height, step=0):
    """A stretch of silt at a step of its round: the frame, and where it hangs in the picture."""
    _, period, slide, start, west, far = SILT[name]
    frame, along = divmod((start + step * SILT_SPEED) % period, slide)
    return frame, west + along, height + 1 if far else 0


def crossing_script(name, height, frames):
    """SCMD for a piece of the moving skimmer, played round and round from slot 0. The game reads a picture's height
    as a signed byte: at 128 and up it draws only parts of what moved."""
    if name in SILT:
        steps = [(frame, 0, 0, 0, 0, x, y, 0)
                 for frame, x, y in (silt_step(name, height, n) for n in range(SILT_ROUND))]
    else:
        wait = {"skimmer-sail": 6, "skimmer-dust": 1, "skimmer-wheel": 1}.get(name, 0)
        steps = [(frame, wait, 0, 0, 0, *CRAFT[name], 0) for frame in range(frames)]
    # (byte 2 as 1: never shown itself, it goes on at the step byte 0 names)
    steps.append((0, 0, 1, 0, 0, *steps[0][5:]))
    return struct.pack("<36H", *[0] * 36) + b"".join(struct.pack("<BBBbbbbB", *step) for step in steps)


def variant(game):
    return "wr" if game == "wotr" else "sl"


@lru_cache(maxsize=18)
def tiles(game, donor):
    if donor not in DONORS.values():
        raise ValueError("Unknown Isles tile set")
    path = isles.ROOT / "tiles" / variant(game) / (SETS[donor-256] + ".json")
    bank = json.loads(path.read_text(encoding="ascii"))
    # A bank may reserve numbers for artwork shipping separately.
    for key, pixels in bank.get("fills", {}).items():
        n = int(key)
        bank["tiles"].extend([None] * (n - len(bank["tiles"])))
        if bank["tiles"][n-1] is not None:
            raise ValueError(f"Isles fill {n} overlaps another tile")
        bank["tiles"][n-1] = pixels
    return bank


def bank(game, donor, number):
    """The bank a design comes from: Wake's own for its first ones, Shattered Lands' for the rest."""
    own = tiles(game, donor)
    return own if number <= len(own["tiles"]) and own["tiles"][number-1] else tiles("sl", donor)


def tile_numbers(game, donor):
    return sorted({n for g in ("sl", game) for n, pixels in enumerate(tiles(g, donor)["tiles"], 1) if pixels})


def clear_colours(game, donor, number):
    """Which of the layout's grounds show through this tile, in the bank's order."""
    drawn = bank(game, donor, number)
    pixels = drawn["tiles"][number-1] if 1 <= number <= len(drawn["tiles"]) else None
    used = set(bytes.fromhex(pixels or ""))
    return [n for n, i in enumerate(drawn.get("clear", [])) if i in used]


def phase(game, donor, number, x, y, grounds):
    """Which square of the repeating block lies under this tile, whose clear colours show `grounds`
    (four tile numbers each). A bank's "still" designs, which show little ground, always take the first:
    a full map has no numbers for four pictures of each. So does a design over grounds of one tile."""
    still = number in bank(game, donor, number).get("still", [])
    return 0 if still or all(len(set(g)) == 1 for g in grounds) else x % 2 + y % 2 * 2


def over(game, donor, number, chunk, grounds):
    """Lay a tile's drawn pixels over the grounds {order: chunk} that its clear colours stand for."""
    drawn = bank(game, donor, number)
    pixels = bytes.fromhex(drawn["tiles"][number-1])
    under = {drawn["clear"][n]: art.decode_frame(c)[2] for n, c in grounds.items()}
    rows = art.decode_frame(chunk)[2]
    return icons.encode([[under[pixels[y*16+x]][y][x] if pixels[y*16+x] in under else rows[y][x]
                          for x in range(16)] for y in range(16)])


@lru_cache(maxsize=4)
def _choices(game, palette):
    """The colours of a map's PALETTE that a tile can have, and those of them that stay still."""
    skip = ravshine.CYCLED if game == "wotr" else ravshine.SL_CYCLED
    ripples = () if game == "wotr" else sum(ravshine.SL_RIPPLES, ())
    choices = [(i, rgb) for i, rgb in enumerate(art.palette_colours(palette)) if i and (i not in skip or i in ripples)]
    return choices, [c for c in choices if c[0] not in ripples]


@lru_cache(maxsize=4096)  # (a tileset's drawings share their colours, and each search looks at every one of the map's)
def _on_the_map(colour, game, palette):
    """The number a drawing's COLOUR has on the map."""
    def nearest(rgb, among):
        return min(among, key=lambda c: sum((a-b)**2 for a, b in zip(rgb, c[1])))

    choices, still = _choices(game, palette)
    # A ripple's colour gives way to the still one nearest to it, which keeps the map's own hue: the one nearest to
    # the drawing puts grey-green specks in Merchants' Isle's mauve market.
    return nearest(nearest(colour, choices)[1], still)[0]


@lru_cache(maxsize=512)
def tile(game, donor, number, palette, alternate=False):
    drawn = bank(game, donor, number)
    if not 1 <= number <= len(drawn["tiles"]) or not drawn["tiles"][number-1]:
        raise ValueError("Unknown Isles tile")
    indices = bytes.fromhex(drawn["alternates"][str(number)] if alternate else drawn["tiles"][number-1])
    mapping = {i: _on_the_map(tuple(drawn["colours"][i]), game, palette) for i in set(indices)}
    return icons.encode([[mapping[p] for p in indices[j:j+16]] for j in range(0, 256, 16)])


def scenery(ref):
    if isinstance(ref, dict) and ref.get("art", "").startswith("grey-isles/"):
        name = ref["art"].split("/", 1)[1]
        if (name in PIECES or name in TIMED) and len(ref) == 1:
            return name


def holds(ref, game):
    """Whether the piece at a placement's REF, a picture alone, can be given things to find."""
    if isinstance(ref, dict) and "object" in ref:
        game, ref = ref.get("game", game), ref["object"]
    return (ref if isinstance(ref, int) and game == "sl" else scenery(ref)) in HOLDS


def footprint(x, y, half):
    """The squares the builder shuts under a piece that blocks. HALF: from its middle to its side, in pixels."""
    return [(col, y//16) for col in range((x-half+4)//16, (x+half-4)//16 + 1)]


def label(name):
    return name.replace("-", " ").title() + (" (blocks)" if name != "cleared" else "")


def shaded(chunk, source):
    """A piece with its drawn shade in the colours of the map's own shaded ground."""
    if source in SHADE_FROM:
        return icons.recolour_frames(chunk, {i: SHADE_FROM[source] + i - SHADE[0] for i in SHADE})
    from .sprites import encode_frames
    count, = struct.unpack_from("<H", chunk, 4)
    return encode_frames([[[None if p in SHADE else p for p in row] for row in art.decode_frame(chunk, i)[2]]
                          for i in range(count)])


def place(chunks, game, name, obj, pic, source=None):
    toggle = game == "sl" and name in TOGGLES
    earth, piece = name in EARTH, name
    name = SILT[name][0] if name in SILT else TIMED.get(name, EARTH.get(name, name))
    # Wake takes the Shattered Lands picture where it has none of its own. The thorns are in the greens of area 35's
    # palette, and Wake's helper draws the shade.
    borrowed = game != "sl" and not (isles.ROOT / "scenery" / "wr" / (name + ".chunk")).exists()
    data = (isles.ROOT / "scenery" / ("sl" if borrowed else variant(game)) / (name + ".chunk")).read_bytes()
    width, height = art.decode_frame(data)[:2]
    if name in SHADED and (borrowed or game == "sl"):
        width, height = SHADED[name]
        data = shaded(data, None if borrowed else source)
    if earth:
        data = icons.recolour_frames(data, EARTH_SHADE)
    if borrowed:
        data = icons.recolour_frames(data, isles.wake_colours(35 if name in THICKETS else 6))
    chunks["BMP ", pic] = data
    script = 0
    if toggle:
        script = pic
        chunks["SCMD", script] = toggle_script(width//2, height-3)
    dx, dy = width//2, height-3
    if piece in CROSSING:
        # (the game's first drawing comes before a script's first step, so these hold for it)
        dx, dy = silt_step(piece, height)[1:] if piece in SILT else CRAFT[piece]
        if game == "sl":
            script = obj  # (the stretches of silt share one picture)
            chunks["SCMD", script] = crossing_script(piece, height, struct.unpack_from("<H", data, 4)[0])
    if piece in CROWD:
        script = pic
        chunks["SCMD", script] = crowd_script(piece)
    if piece in BOX:  # (Papan breathes and looks about)
        script = pic
        chunks["BMP ", pic] = arenabox.papan(data)
        chunks["SCMD", script] = arenabox.script(arenabox.PAPAN_ROUND, BOX[piece])
    dx, dy = ANCHORS.get(piece, (dx, dy))
    chunks["OJFF", obj] = struct.pack("<Hhh6xHH", 16, dx, dy, pic, script)


def cut(imports, rows):
    """The map's ROWS with the pieces the game can't keep whole (a hut) laid as several pictures. It draws nothing
    anchored over REACH pixels beside its view, and it keeps an anchor in a byte that it reads signed as a save loads,
    so an anchor over ANCHOR rows down puts the piece 256 pixels too far south. The extra pictures come last."""
    first, extra = [], []
    for row in rows:
        parts = cuts(imports, abs(row[4]), mirrored=row[3] & 0x80)
        for i, (obj, dx, dy) in enumerate(parts):
            (extra if i else first).append((row[0] + dx, row[1] + dy, *row[2:4], obj if row[4] > 0 else -obj))
        if not parts:
            first.append(row)
    return first + extra


def cuts(imports, obj, mirrored=False):
    """[(object, across, down)] for a piece laid as several pictures, each one's place from the piece's; else [].
    The game turns a MIRRORED picture about in its own place, so the parts change sides."""
    name = scenery(imports.refs.get(obj))
    if not name or name in CROSSING or name in ANCHORS:
        return []
    record = imports.chunks["OJFF", obj]
    flags, half, foot, pic, script = struct.unpack("<Hhh6xHH", record)
    width, height, picture = art.decode_frame(imports.chunks["BMP ", pic])
    if max(half, width - half) <= REACH and foot <= ANCHOR:
        return []
    if script:
        raise ValueError(f"{name}: a piece this large can't change its picture")
    # The upper half stands as far south as its anchor may, so that whoever is behind the piece stays behind it.
    halves = [(0, height, foot)] if foot <= ANCHOR else [(height // 2, height, foot), (0, height // 2, ANCHOR)]
    columns, out = -(-width // (2 * REACH)), []
    for top, bottom, stand in halves:
        for i in range(columns):
            left, right = width * i // columns, width * (i + 1) // columns
            part = imports.cut_parts.get((obj, top, left))
            if part is None:
                part = imports.cut_parts[obj, top, left] = imports.allocate(f"scenery {name} from {left} {top}")
                imports.chunks["BMP ", part] = icons.encode([line[left:right] for line in picture[top:bottom]])
                imports.chunks["OJFF", part] = struct.pack("<Hhh6xHH", flags, (right - left) // 2, stand - top, part, 0)
            side = width - right if mirrored else left
            out.append((part, side + (right - left) // 2 - half, stand - foot))
    return out


def build(imports, name):
    obj = imports.allocate(f"scenery {name}", retrofit=name in RETROFITS)
    pic = LIGHTS.get(name, obj)
    if name in SILT and name != (first := next(n for n, silt in SILT.items() if silt[0] == SILT[name][0])):
        # The game's room for pictures is 60,000 bytes, so one copy serves every stretch.
        pic = imports.resolve({"art": "grey-isles/" + first})
    place(imports.chunks, imports.stock.game, name, obj, pic, imports.source)
    if name in LAMP_SWITCHES:
        # Native switch, ready for a separate Use hook at each lamp.
        imports.chunks["RDFF", obj] = dataitems.renumbered(imports.objects["RDFF", SWITCH[imports.stock.game]], obj)
    for key in (("BMP ", pic), ("SCMD", pic)):
        for source in (imports.stock.resources, imports.objects):
            if key in imports.chunks and key in source and source[key] != imports.chunks[key]:
                raise ValueError(f"Picture {pic} already in use")
    return obj


def catalogue(stock):
    result = isles.Catalogue(stock)
    names = SCENERY + (ACT_TWO if stock.game == "sl" else PAIRED) + tuple(TIMED)
    # Append each generation after the preceding figures AND scenery.
    names += (*isles.OUTER_FIGURES, *OUTER, *LANDSCAPE, *isles.MORE_FIGURES, *LATER)
    if stock.game == "sl":
        names += CROSSING
    if stock.game == "wotr":  # what came to Wake last (2026-12-22)
        names += (*(n for n in isles.FIGURES if n not in result.ids and n not in names and n not in isles.SILT_FIGURES),
                  *(n for n in ACT_TWO if n not in PAIRED))
    names += (*isles.SILT_FIGURES,)
    for i, name in enumerate(names, len(result.ids)+1):
        if name in isles.FIGURES:
            result.add_figure(stock, name)
            continue
        result.ids[name] = i
        result.names[i] = label(name)
        result.refs[i] = {"art": "grey-isles/" + name}
        place(result.objects, stock.game, name, i, i)
    return result


def door(imports, made, objects, obj, donor, entry, name):
    """Put a two-frame door on the game's one-square hinge and Use sequence."""
    rav = imports.stock.game == "wotr"
    x, y, z, flags, original = entry
    if flags & 128:
        raise ValueError("Use the unmirrored picture for a working door")
    # The glyph lintel stands above the foot of the steps.
    lift = 16 if name == "glyph-door" else 0
    if x < 16 or y < lift:
        raise ValueError("Leave room for the hinge beside the door")
    oj = objects["OJFF", abs(original)]
    left, top, pic = struct.unpack_from("<hh6xH", oj, 2)
    dx, dy = left - 16, top - lift
    bmp, scmd = struct.unpack_from("<HH", objects["OJFF", donor], 12)
    sequence = bytearray(objects["SCMD", bmp if rav else scmd])
    # Keep the native slots, end flags and timing. Collapse intermediate
    # poses to the shut picture until the door is fully open.
    for i in range(72, len(sequence), 8):
        sequence[i] = int(sequence[i] == (1 if rav else 3))
        sequence[i+5:i+7] = bytes((dx, dy))
    made["SCMD", pic] = bytes(sequence)
    made["OJFF", obj] = struct.pack("<Hhh6xHH", 16, dx, dy, pic, 0 if rav else pic)
    return x - 16, y - lift, z, flags, original
