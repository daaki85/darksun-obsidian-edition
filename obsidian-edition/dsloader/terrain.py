"""Ground tools. Store the result as ordinary tile edits, never brush state."""
from .areas import COLS, ROWS

SINGLE = "Single tile"
STAMP = "2 x 2 detail"
# Transition offsets, then the two full tiles appended to each original bank.
# The SL tunnel already had 48 additional masonry tiles.
PAIRS = {
    "shore": (("Rose sand", "Silt"), ("Far Sands", "Silt"), ("Sea ochre", "Silt")),
    "tunnel": (("Broken paving", "Dirt"), ("Entrance sand", "Dirt"),
               ("Cave rock", "Darkness"), ("Rock foot", "Dirt")),
}
CORNERS = ((0, 0, 1), (1, 0, 2), (0, 1, 4), (1, 1, 8))


def brushes(bank):
    choices = {SINGLE: None, STAMP: None}
    for index, (a, b) in enumerate(PAIRS.get(bank, ())):
        choices[f"{a} on {b}"] = (index, True)
        choices[f"{b} on {a}"] = (index, False)
    return choices


def line(start, end):
    """An inclusive stroke, even when the pointer skips squares."""
    x, y = start
    dx, dy = end[0] - x, end[1] - y
    n = max(abs(dx), abs(dy))
    yield start
    for step in range(1, n + 1):
        yield x + round(dx*step/n), y + round(dy*step/n)


def box(start, end):
    x, u = sorted((start[0], end[0]))
    y, v = sorted((start[1], end[1]))
    return x, y, u + 1, v + 1


def edges(game, bank, brush, cells, edits):
    """Set the four corners of each painted square and share them with neighbours.

    Bare template tiles can acquire a border. Preserve unrelated hand edits
    outside the stroke. Work against the pre-stroke map so order doesn't matter.
    """
    cells = set(cells)
    index, foreground = brushes(bank)[brush]
    base = 20 + 14 * index
    if bank == "shore":
        last = 66 if game == "sl" else 62
    else:
        last = 124 if game == "sl" else 76
    solid = last + 1 + 2 * index
    numbers = [solid + 1, *range(base + 1, base + 15), solid]
    masks = {n: mask for mask, n in enumerate(numbers)}
    if game == "sl" and bank == "tunnel" and index == 0:
        masks.update({n: 1 + (n - 77)//3 for n in range(77, 119)})
    key = "grey-isles/" + bank
    corners = {(x+dx, y+dy) for x, y in cells for dx, dy, _ in CORNERS}
    changes = {}
    for u, v in corners:
        for dx, dy, bit in CORNERS:
            x, y = u - dx, v - dy
            if 0 <= x < COLS and 0 <= y < ROWS:
                changes[x, y] = changes.get((x, y), 0) | bit
    for pos, bits in changes.items():
        row = edits.get(pos)
        previous = None
        if row and isinstance(row[2], dict) and row[2].get("art") == key:
            previous = masks.get(row[2]["tile"])
        if previous is None:
            if row and pos not in cells:
                continue
            previous = 0 if foreground else 15
        mask = previous | bits if foreground else previous & ~bits
        if previous != mask:
            edits[pos] = [*pos, {"art": key, "tile": numbers[mask]}]


def paint(layout, layer, cells, tile, bank=None, brush=SINGLE, wall=None):
    """Batch a drag or rectangle without repeatedly scanning the whole map."""
    edits = {(row[0], row[1]): row for row in layout.get(layer, [])}
    if brush == STAMP:
        x, y = next(iter(cells))
        if x + 1 >= COLS or y + 1 >= ROWS:
            raise ValueError("Leave two squares across and two down for a detail.")
        for i, (dx, dy, _) in enumerate(CORNERS):
            edits[x+dx, y+dy] = [x+dx, y+dy, {"art": "grey-isles/" + bank, "tile": 13+i}]
    elif brush != SINGLE:
        edges(layout["game"], bank, brush, cells, edits)
    else:
        for pos in cells:
            edits[pos] = [*pos, *tile]
        if wall:
            n, donor = wall
            layout["walls"] = [r for r in layout.get("walls", []) if r[0] != n] + [[n, donor, n]]
    layout[layer] = list(edits.values())
