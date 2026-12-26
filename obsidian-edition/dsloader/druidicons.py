"""The druid's Shapeshift button (shapeshift.py): its two icons, a gold person in a paw to change and a person
standing with raised arms to change back, each on the game's earth Turn Undead tile. Drawn by Codex, picked by the
owner (2026-12-26)."""

from typing import Tuple

from . import icons

SHAPE_ICON = 3053  # (both games': DSCLOG's SHAPE_BUTTON; the next to change back)

# Old glyph, stone fills, dark line, lower-right light, gold. Only the brightest
# of the purse's three golds stays the same in every region of both games.
SHATTERED_LANDS = (icons.TURN_GLYPH, icons.TURN_FILL, 129, 141, 45)
WAKE_OF_THE_RAVAGER = (icons.RAV_TURN_GLYPH, icons.RAV_TURN_FILL,
                       icons.RAV_TURN_DARK, icons.RAV_TURN_LIGHT, 100)

PAW = (
    "....DD..DD......",
    "...DDD..DDD.....",
    "...DDD..DDD.....",
    ".D..D....D..D...",
    ".DD..DDDD..DD...",
    ".DD.DDGGDD.DD...",
    "....DDDDDD......",
    "...DGGGGGGD.....",
    "..DDDDGGDDDD....",
    "..DDDGDDGDDD....",
    "..DDGDDDDGDD....",
    "...DD....DD.....",
)
UPRIGHT = (
    "..D...DD...D....",
    "..D..DGGD..D....",
    "...D..DD..D.....",
    "....D....D......",
    ".....DDDD.......",
    "......DD........",
    "..G...DD...G....",
    ".GGG..DD..GGG...",
    "..G..D..D..G....",
    ".....D..D.......",
    "....D....D......",
    "...DD....DD.....",
)


def draw(earth: icons.Rows, glyph: Tuple[str, ...], colours) -> icons.Rows:
    """Draw D as Pick Pockets does, then inlay G in gold. Dots leave the tile alone."""
    old, fills, dark, light, gold = colours
    tile = icons.untiled(earth, old, fills)
    out = icons.glyph_icon(tile, set(), 0, glyph, 2, dark, light)
    for y, row in enumerate(glyph, 2):
        for x, mark in enumerate(row):
            if mark == "G":
                out[y][x] = gold
    return out


def buttons(earth: icons.Rows, colours) -> dict:
    """The two icons' chunks from the earth tile EARTH (decoded)."""
    return {("ICON", SHAPE_ICON + n): icons.encode(draw(earth, glyph, colours)) for n, glyph in enumerate((PAW, UPRIGHT))}
