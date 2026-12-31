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
    tip: str = ""  # what the number counts, with the name it has in the game's files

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
        Usage("Objects on the map, with the party", len(rows) + PARTY, DRAW[game],
              tip="Everybody and everything placed on the map (its ETAB rows, the game's draw list), and four party members."),
        Usage("Objects on one screen, with the party", peak(rows, game) + PARTY,
              (272 if game == "sl" else 271) + PARTY,
              tip="The most that can be on the screen at once, where the map is most crowded."),
        # (areatiles.fold has put the likest together already: the map's own count is told)
        Usage("Different ground tiles", len(tiles) + len(borrowed.folded), 255,
              tip=f"The tile numbers used. Above {areatiles.ROOM}, tiles that look alike share a number."),
        Usage("Different pictures (estimated)", slots + len(pictures), 300, len(required) + PARTY > 300,
              tip="The pictures of walls, people and things that the game keeps ready while the party is on this map."),
        Usage("Picture memory in bytes (estimated)", size + sum(pictures.values()), STORE[game],
              sum(required.values()) > STORE[game], "The room those pictures take in the game's picture store."),
    ]
    # The store keeps both kinds by number alone, walls first, so the second of two alike is never drawn
    # (the cursed ruins' wyverns, picture 1204, against area 12's fifth wall: played, 2026-12-25).
    clash = {n for kind, n in pictures if kind == "WALL"} & {n for kind, n in pictures if kind == "BMP "}
    if clash:
        usage.append(Usage("Creatures and things with a wall's picture number", len(clash), 0, False))
    if creates:
        usage.append(Usage("Objects, with all that scripts may add",
                           len(rows) + PARTY + len(creates), DRAW[game], False,
                           "The first line, and everybody and everything that the map's script (MAS) can put on it."))
    # The game runs the common master before either end of a doorway.
    common = gpl.decode(chunks.get(("MAS ", 99), b""), b"")
    for n in dict.fromkeys([area, *(door["from"] for door in areas.doors(layout))]):
        master = chunks["MAS ", n]
        if n != area:
            ops = gpl.decode(master, b"")
        hooks = sum(op.code in HOOKS for op in common + ops)
        rectangles = sum(op.code == 0x6a for op in ops)
        if n == area:  # (the four that a question lays out round it: areastory.Story.walked)
            hooks += 4 * sum(map(areastory.asks_again, layout.get("triggers", [])))
        usage.append(Usage(f"Triggers on area {n} ({rectangles} to walk into)", hooks, 200,
                           tip="Places, people and things on the map that start a script."))
        usage.append(Usage(f"Size of area {n}'s main script", len(master), 11774,
                           tip=f"The script that sets the map up when the party arrives (MAS {n}), in bytes."))
    if areas.doors(layout):
        travel = 80 if game == "sl" else 39
        usage.append(Usage("Size of the script behind the doors", len(chunks["GPL ", travel]), 11774,
                           tip=f"The game's script for moving between maps, with your doors in it (GPL {travel}), in bytes."))
    usage.append(Usage("Size of your longest talk or script", borrowed.largest_routine, 8192,
                       tip="The largest script made from this map's talks and triggers (GPL), in bytes."))
    # DOSBox in both games loaded sheets 16 down to 5 for a party
    # of four. Count identities, not ETAB rows. Distant actors may
    # never meet, so this is advisory.
    usage.append(Usage("Different character sheets on the map", len(sheets), 12, False,
                       "People and creatures that share a sheet count once."))
    return usage
