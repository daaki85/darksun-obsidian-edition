"""The druid's Shapeshift button (shapeshift.py): its two icons, a gold person in a paw to change and a person
standing with raised arms to change back, each on the game's earth Turn Undead tile made green. Drawn by Codex, picked
by the owner, who asked for the green (2026-12-26)."""

from typing import Dict, NamedTuple, Set, Tuple

from . import icons

SHAPE_ICON = 3053  # (both games': DSCLOG's SHAPE_BUTTON; the next to change back)



class Colours(NamedTuple):
    old: Set[int]  # the earth tile's glyph ...
    fills: Tuple[int, int]  # ... and the stone it is filled in with
    green: Dict[int, int]  # each colour of the stone: its green
    dark: int
    light: int  # below and right of the dark line
    gold: int


# Every colour here is one no region of the game changes (the sequel has fewer steady greens). The gold is the brightest
# of the purse's three golds, the only steady one.
SHATTERED_LANDS = Colours(icons.TURN_GLYPH, icons.TURN_FILL,
                          {77: 56, 138: 55, 139: 55, 140: 55, 137: 54, 136: 54, 135: 54, 134: 54, 133: 53, 128: 188,
                           129: 188, 203: 53}, 254, 56, 45)
WAKE_OF_THE_RAVAGER = Colours(icons.RAV_TURN_GLYPH, icons.RAV_TURN_FILL,
                              {177: 11, 178: 11, 197: 11, 198: 115, 199: 115, 180: 116, 218: 116, 220: 116, 222: 117,
                               223: 117, 181: 118}, 254, 11, 100)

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


def draw(earth: icons.Rows, glyph: Tuple[str, ...], colours: Colours) -> icons.Rows:
    """GLYPH on the EARTH tile in green: D the dark line, as Pick Pockets', G the gold. Dots leave the tile alone."""
    tile = [[colours.green.get(p, p) for p in row] for row in icons.untiled(earth, colours.old, colours.fills)]
    out = icons.glyph_icon(tile, set(), 0, glyph, 2, colours.dark, colours.light)
    for y, row in enumerate(glyph, 2):
        for x, mark in enumerate(row):
            if mark == "G":
                out[y][x] = colours.gold
    return out


def drawn(earth: icons.Rows, colours: Colours) -> Dict[Tuple[str, int], icons.Rows]:
    """The two icons, as rows, from the earth tile EARTH (decoded)."""
    return {("ICON", SHAPE_ICON + n): draw(earth, glyph, colours) for n, glyph in enumerate((PAW, UPRIGHT))}


def buttons(earth: icons.Rows, colours: Colours) -> Dict[Tuple[str, int], bytes]:
    """Their chunks, Shattered Lands'."""
    return {key: icons.encode(rows) for key, rows in drawn(earth, colours).items()}
