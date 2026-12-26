"""Make one of the games' stone or parchment pictures bigger out of its own pieces, with no line where they meet.

A picture is rows of colours, (red, green, blue) and whatever else the caller keeps with them; None: nothing there.
Two pieces share a few columns, and each row changes over from one to the other where they differ least, a pixel to
the side at most from the row above.
"""
OVERLAP = 12  # (the columns two pieces share)


def _unlike(a, b):
    """How far apart two colours are."""
    if a is None or b is None:
        return 0 if a is b else 200000
    return (a[0] - b[0])**2 + (a[1] - b[1])**2 + (a[2] - b[2])**2


def _join(picture, end, start):
    """The way down the OVERLAP columns before END, and those from START, where the two differ least: (its cost, the
    column each row changes over at)."""
    best, ways = [0] * OVERLAP, []
    for row in picture:
        step = [min((best[k], k) for k in range(max(0, i - 1), min(OVERLAP, i + 2))) for i in range(OVERLAP)]
        ways.append([k for _, k in step])
        best = [step[i][0] + _unlike(row[end - OVERLAP + i], row[start + i]) for i in range(OVERLAP)]
    cost, i = min((c, i) for i, c in enumerate(best))
    path = []
    for way in reversed(ways):
        path.append(i)
        i = way[i]
    return cost, path[::-1]


def widen(picture, width, left=15, right=15):
    """PICTURE made WIDTH wide. Its first LEFT and last RIGHT columns are kept, and never repeated."""
    while len(picture[0]) < width:
        have = len(picture[0])
        more = min(width - have, have - left - right - OVERLAP)
        ends = range(left + OVERLAP + more, have - right + 1, 1 + have // 100)
        (_, path), end = min(((_join(picture, end, end - OVERLAP - more), end) for end in ends), key=lambda j: j[0][0])
        start = end - OVERLAP - more
        picture = [row[:end - OVERLAP + i] + row[start + i:] for row, i in zip(picture, path)]
    return [row[:width] for row in picture]


def turned(picture):
    """Its columns as rows."""
    return [list(column) for column in zip(*picture)]


def deepen(picture, height, top=15, bottom=15):
    """widen, downwards."""
    return turned(widen(turned(picture), height, top, bottom))
