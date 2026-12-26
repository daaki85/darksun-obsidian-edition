"""How a page's buttons look under the pointer and while pressed.

The games' own buttons light up under the pointer: the stone's face 24 steps lighter, the letters yellow (measured in
both games' USE screens, MAGE and LEVEL). They don't change further while pressed; ours sink by a pixel, for a page's
answer to a click can take a moment. Lines of a list, and other places on parchment, have their parchment lighter
under the pointer and darker while pressed.
"""
from functools import lru_cache
from typing import Tuple

LETTERS, YELLOW = (206, 206, 231), (231, 235, 24)
EDGE = (166, 166, 190)  # a stone button's outer light edge: its corner tells it from anything else
GOLD, WAX, WAX_EDGE = (255, 218, 128), (223, 0, 0), (255, 32, 12)
STONE = {(82, 82, 107): (113, 113, 138), LETTERS: YELLOW, GOLD: YELLOW, EDGE: (195, 195, 219), (117, 117, 146): (138, 138, 162)}
RED = {WAX: WAX_EDGE, WAX_EDGE: (255, 97, 65), GOLD: YELLOW}
BRIGHT = 330  # (red, green and blue together: parchment and a picture's light parts, not the ink on them)


def _lighter(pixel):
    return tuple(c + (255 - c) * 9 // 20 for c in pixel) if sum(pixel) > BRIGHT else pixel


def _darker(pixel):
    return tuple(c * 17 // 20 for c in pixel) if sum(pixel) > BRIGHT else pixel


def _sunk(rows):
    """A stone button pressed in: its two edges' light and dark changed over, what is on it a pixel right and down."""
    width, height = len(rows[0]), len(rows)
    out = [row[:] for row in rows]
    for y in range(2, height - 2):
        for x in range(2, width - 2):
            out[y][x] = rows[max(2, y - 1)][max(2, x - 1)]
    for k in range(2):
        light, dark = rows[k][k], rows[height - 1 - k][width - 1 - k]
        for x in range(k, width - k):
            out[k][x], out[height - 1 - k][x] = dark, light
        for y in range(k, height - k):
            out[y][k], out[y][width - 1 - k] = dark, light
    return out


@lru_cache(maxsize=256)
def looks(pixels: bytes, width: int) -> Tuple[bytes, bytes]:
    """A button of WIDTH as it is (RGB24): under the pointer, and pressed."""
    flat = list(zip(pixels[::3], pixels[1::3], pixels[2::3]))
    stone, red = flat[0] == EDGE, flat[0] == WAX_EDGE
    if not stone and not red:
        return _bytes([map(_lighter, flat)]), _bytes([map(_darker, flat)])
    flat = [(STONE if stone else RED).get(p, p) for p in flat]
    rows = [flat[i:i + width] for i in range(0, len(flat), width)]
    return _bytes(rows), _bytes(_sunk(rows) if stone else rows)


def _bytes(rows):
    return bytes(channel for row in rows for pixel in row for channel in pixel)
