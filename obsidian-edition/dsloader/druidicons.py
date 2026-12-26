"""Druid button artwork. Pass the game's decoded earth Turn Undead tile and one glyph to draw()."""

from typing import Tuple

from . import icons

# Old glyph, stone fills, dark line, lower-right light, gold. Only the brightest
# of the purse's three golds stays the same in every region of both games.
SHATTERED_LANDS = (icons.TURN_GLYPH, icons.TURN_FILL, 129, 141, 45)
WAKE_OF_THE_RAVAGER = (icons.RAV_TURN_GLYPH, icons.RAV_TURN_FILL,
                       icons.RAV_TURN_DARK, icons.RAV_TURN_LIGHT, 100)

# Shapeshift. A person in the pad of a paw, a face halfway through the
# change, or an arm growing three long talons.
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
SPLIT_FACE = (
    "............D...",
    "....DDD....DD...",
    "...D...D.DD.D...",
    "..D....DD...D...",
    "..D.DD.D.D..D...",
    "..D....D..GG.D..",
    "..D....D....D...",
    "..D...DD...D....",
    "...D...DDDD.....",
    "...D.DDD..G.....",
    "....D..D..D.....",
    ".....DDDDD......",
)
TALONS = (
    ".........DDD....",
    "...DD...D...G...",
    "..DGGD..D.......",
    "...DD..D..DDD...",
    ".......D.D...G..",
    "...DDDDDD.......",
    "..D.D...DDDD....",
    ".D..D.......G...",
    "....DD..........",
    "...D..D.........",
    "..D...D.........",
    ".DD...DD........",
)

# Change back. The druid standing upright, the hood and clasp of the
# druid's robe, or a returning arc over the head and shoulders.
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
HOOD = (
    "......DD........",
    ".....D..D.......",
    "....D....D......",
    "...D..DD..D.....",
    "...D.D..D.D.....",
    "...D.D..D.D.....",
    "...D..DD..D.....",
    "....D....D......",
    "...DDD..DDD.....",
    "..D...GG...D....",
    ".D...D..D...D...",
    ".D..D....D..D...",
)
RETURN = (
    ".....DDDDDD.....",
    "..D.D......D....",
    "..DD........D...",
    "..DDDD......D...",
    "............D...",
    "......DDD..D....",
    ".....DGGGD......",
    ".....DGGGD......",
    "......D.D.......",
    "....DD...DD.....",
    "...D.......D....",
    "..D.........D...",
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
