"""Area budgets measured on the compiled region, including private object IDs."""
import copy
import struct
from collections import ChainMap, Counter
from dataclasses import dataclass

from . import areaart, areas, areastory, areatiles, dataitems, gpl

PARTY = 4
# Non-layout cache entries on a fresh visit with the playtest parties.
# Includes a replaced SL outfit. Layers are composited into banks.
BASE_CACHE = {"sl": (5, 42729), "wotr": (4, 33744)}
DRAW = {"sl": 1250, "wotr": 1500}
# (the games' own size: the mod's megabyte more, gamepatch "picture_store", is for what fights and spells add)
STORE = {"sl": 0xb5000, "wotr": 0x123360}
HOOKS = {0x1b, 0x65, 0x66, 0x68, 0x69, *range(0x6a, 0x71)}


@dataclass(frozen=True)
class Usage:
    name: str
    used: int
    limit: int
    hard: bool = True

    @property
    def level(self):
        if self.used > self.limit:
            return "Error"
        return "Warning" if self.used * 10 >= self.limit * 9 else ""

    def __str__(self):
        prefix = self.level + "  " if self.level else ""
        return f"{prefix}{self.name}  {self.used:,} / {self.limit:,}"


def require_room(usage):
    errors = [str(row) for row in usage if row.hard and row.used > row.limit]
    if errors:
        raise ValueError("\n".join(errors))


def preview(stock, layout):
    # Story compilation can allocate counters and rewrite actor references.
    layout = copy.deepcopy(layout)
    borrowed = areaart.Imports(stock)
    region, art = stock.build(layout, borrowed=borrowed)
    chunks = dict(stock.scripts)
    areas.apply_art(chunks, layout, art)
    areas.doorway(chunks, layout)
    edits = areastory.compile_story(borrowed, region, chunks)
    return measure(borrowed, region, chunks, edits)


def peak(rows, game):
    """Largest simultaneous demand in a 320 by 200 DOS view.

    The leftmost and topmost points of a fullest rectangle can touch its
    edges. Sweep the latter in y order for each distinct left edge.
    """
    shared = {obj for _, _, _, flags, obj in rows if game == "wotr" and flags & 32}
    points = sorted((y, x, obj if obj in shared else -32768-i)
                    for i, (x, y, _, _, obj) in enumerate(rows))
    most = 0
    for left in {x for y, x, key in points}:
        strip = [(y, key) for y, x, key in points if left <= x < left+320]
        if len(strip) <= most:
            continue
        seen = Counter()
        first = 0
        for bottom, key in strip:
            while strip[first][0] <= bottom-200:
                old = strip[first][1]
                seen[old] -= 1
                if not seen[old]:
                    del seen[old]
                first += 1
            seen[key] += 1
            most = max(most, len(seen))
    return most


def measure(borrowed, region, chunks, edits):
    stock, layout = borrowed.stock, borrowed.layout
    game, area = stock.game, layout["area"]
    rows = list(areas.OBJECT.iter_unpack(region["ETAB", area]))
    # A scripted ambush creates these rows only on the first encounter.
    rows.extend(borrowed.ambush_rows)
    ops = gpl.decode(chunks["MAS ", area], b"")
    # Conditional stock creates are potential additions, not guaranteed.
    creates = [abs(op.args[0][1]) for op in ops if op.code == 0x25 and op.args[0][0] == "n"]
    sheets = set()
    pictures = {}
    if game == "sl":
        for i in range(area*100, area*100+31):
            if ("WALL", i) in chunks:
                pictures["WALL", i] = len(chunks["WALL", i])
    required = dict(pictures)
    if rows or creates:
        objects = ChainMap(edits, borrowed.chunks, borrowed.objects or stock.objects)
        sources = ChainMap(stock.resources, objects)
        placed = {abs(row[-1]) for row in rows}
        for obj in placed.union(creates):
            rd = objects.get(("RDFF", obj))
            kind = dataitems.HEADER.unpack_from(rd)[2] if rd else None
            if kind == 2 and obj in placed and len(rd) > dataitems.HEADER.size:
                records, _ = dataitems.records(rd)
                if len(records) > 1 and records[1].kind == (3 if game == "wotr" else 4):
                    sheets.add(struct.unpack_from("<h", records[1].data, 14 if game == "wotr" else 16)[0])
            oj = objects.get(("OJFF", obj))
            if not oj:
                continue
            pic, = struct.unpack_from("<H", oj, 12)
            banks = [("BMP ", pic)]
            if kind in (2, 5):
                banks.append(("CBMP", pic) if game == "wotr" else ("BMP ", pic+1))
            for key in banks:
                if key in sources:
                    pictures[key] = len(sources[key])
                    if obj in placed and key == banks[0]:
                        required[key] = pictures[key]
        # A reveal can build change and replacement banks outside ETAB.
        for key, bank in borrowed.chunks.items():
            if key[0] in ("BMP ", "CBMP"):
                pictures[key] = len(bank)
    slots, size = BASE_CACHE[game]
    tiles = set(region[stock.ground, area]) - {0}
    usage = [
        Usage("Draw list (ETAB + party)", len(rows) + PARTY, DRAW[game]),
        Usage("Map things (busiest view + party)", peak(rows, game) + PARTY,
              (272 if game == "sl" else 271) + PARTY),
        # (areatiles.fold has put the likest together already: the map's own count is told)
        Usage(f"Tile numbers (above {areatiles.ROOM}, tiles that look alike share one)", len(tiles) + len(borrowed.folded), 255),
        Usage("Pictures (estimated)", slots + len(pictures), 300, len(required) + PARTY > 300),
        Usage("Store bytes (estimated)", size + sum(pictures.values()), STORE[game],
              sum(required.values()) > STORE[game]),
    ]
    # The store keeps both kinds by number alone, walls first, so the second of two alike is never drawn
    # (the cursed ruins' wyverns, picture 1204, against area 12's fifth wall: played, 2026-12-25).
    clash = {n for kind, n in pictures if kind == "WALL"} & {n for kind, n in pictures if kind == "BMP "}
    if clash:
        usage.append(Usage("Creatures and things with a wall's picture number", len(clash), 0, False))
    if creates:
        usage.append(Usage("Draw list with possible script additions",
                           len(rows) + PARTY + len(creates), DRAW[game], False))
    # The game runs the common master before either end of a doorway.
    common = gpl.decode(chunks.get(("MAS ", 99), b""), b"")
    for n in dict.fromkeys([area, *(door["from"] for door in areas.doors(layout))]):
        master = chunks["MAS ", n]
        if n != area:
            ops = gpl.decode(master, b"")
        hooks = sum(op.code in HOOKS for op in common + ops)
        rectangles = sum(op.code == 0x6a for op in ops)
        usage.append(Usage(f"Area {n} triggers ({rectangles} walk-in)", hooks, 200))
        usage.append(Usage(f"Area {n} MAS (bytes)", len(master), 11774))
    if areas.doors(layout):
        travel = 80 if game == "sl" else 39
        usage.append(Usage(f"Doorway GPL {travel} (bytes)", len(chunks["GPL ", travel]), 11774))
    usage.append(Usage("Largest new GPL (bytes)", borrowed.largest_routine, 8192))
    # DOSBox in both games loaded sheets 16 down to 5 for a party
    # of four. Count identities, not ETAB rows. Distant actors may
    # never meet, so this is advisory.
    usage.append(Usage("Distinct NPC sheets (whole map)", len(sheets), 12, False))
    return usage
