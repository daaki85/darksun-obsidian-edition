"""The ground pictures a map shows, kept to what the game has room for.

A map can number 255 ground pictures, but the game keeps the ones it has drawn in one page of video memory, 320 by
200: 12 rows of 20, so 240. The 241st picture on goes in a 13th row, whose lower half is off the page: its first 8
lines are drawn and the rest of the square is whatever lies there, a flat bar of blue grey on most maps (seen in play,
2026-12-23). The page fills as the party sees the map and empties when it leaves, so the bars come late in a visit. Only one of
the games' own maps shows more than 240 (area 15 of Shattered Lands, 253), and it has the bars too.

fold() puts the pictures that look most alike together until 240 are left. On the maps it was made for most of them
differ by a few pixels of sand.
"""
from collections import Counter
from operator import getitem

from .areas import SQ

ROOM = 240
WIDE = 20  # (bits: more than a picture's 256 pixels of 255 need)


def _sheet(region, numbers, palette):
    """The pictures under one another, in the map's colours."""
    from PIL import Image
    from .areashadows import pixels
    sheet = Image.new("P", (SQ, SQ * len(numbers)))
    sheet.putpalette(bytes(v * 255 // 63 for v in palette[:768]))
    sheet.putdata([p or 0 for n in numbers for row in pixels(region["TILE", n]) for p in row])
    return sheet.convert("RGB")


def differences(region, numbers, palette):
    """{(a, b): how far two pictures are apart}, the mean over their pixels, 0 for the same look. A pixel counts up
    to a quarter of full brightness, four times over, so that a few stray pixels still show in the mean.

    Pillow is the area editor's, not the Loader's: a player's Python may not have it, and then the same sums are
    made without it (_plain_differences)."""
    try:
        from PIL import Image, ImageChops
    except ImportError:
        return _plain_differences(region, numbers, palette)
    sheet, count, apart = _sheet(region, numbers, palette), len(numbers), {}
    for step in range(1, count // 2 + 1):
        other = ImageChops.offset(sheet, 0, step * SQ)
        means = ImageChops.difference(sheet, other).point(lambda v: min(255, 4 * v)).resize((1, count), Image.Resampling.BOX).tobytes()
        for i in range(count):
            a, b = numbers[i], numbers[i - step]
            apart[a, b] = apart[b, a] = sum(means[3*i:3*i+3])
    return apart


def _plain_differences(region, numbers, palette):
    """differences() without Pillow: each channel's mean of min(255, 4 * |a - b|) over the picture, rounded."""
    from .areashadows import pixels
    rgb = [bytes(v * 255 // 63 for v in palette[i*3:i*3+3]).ljust(3, b"\0") for i in range(256)]
    flat = [bytes(p or 0 for row in pixels(region["TILE", n]) for p in row) for n in numbers]
    # (a pixel's three channels are summed as one number, WIDE bits each: with a sum for each, made pixel by pixel, a
    # map with too many pictures took seconds of a start)
    colours = sorted(set().union(*flat))
    table = {a: {b: sum(min(255, 4 * abs(x - y)) << WIDE * k for k, (x, y) in enumerate(zip(rgb[a], rgb[b]))) for b in colours}
             for a in colours}
    count, area, apart = len(numbers), SQ * SQ, {}
    for i in range(count):
        a, rows = numbers[i], [table[p] for p in flat[i]]
        for j in range(i):
            b, whole = numbers[j], sum(map(getitem, rows, flat[j]))
            apart[a, b] = apart[b, a] = sum(((whole >> WIDE * k & (1 << WIDE) - 1) + area // 2) // area for k in range(3))
    return apart


def fold(region, key, palette, room=ROOM):
    """Put the likest pictures of the ground at KEY together until ROOM are left, those on the fewest squares
    first. Returns {a picture's number: the one shown in its place}."""
    squares = Counter(region[key])
    squares.pop(0, None)
    if len(squares) <= room:
        return {}
    apart = differences(region, sorted(squares), palette)
    stands = {n: [n] for n in squares}  # The pictures each one is shown for.
    # What it costs to show B for all that A is shown for. A join adds the one's costs to the other's, so only what the
    # join changed is looked for again.
    costs = {a: {b: squares[a] * apart[a, b] ** 2 for b in squares if a != b} for a in squares}
    best = {a: min((cost, b) for b, cost in to.items()) for a, to in costs.items()} if len(squares) > 1 else {}
    weight = dict(squares)
    while len(stands) > room:
        _, _, gone, kept = min((cost, weight[a], a, b) for a, (cost, b) in best.items())
        stands[kept] += stands.pop(gone)
        weight[kept] += weight.pop(gone)
        added = costs.pop(gone)
        del best[gone]
        for a, to in costs.items():
            del to[gone]
            if a == kept:
                costs[a] = to = {b: cost + added[b] for b, cost in to.items()}
            if (a == kept or best[a][1] == gone) and to:
                best[a] = min((cost, b) for b, cost in to.items())
    shown = {n: kept for kept, group in stands.items() for n in group if n != kept}
    region[key] = bytes(shown.get(n, n) for n in region[key])
    return shown
