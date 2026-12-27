"""A creature given a character sheet of its own (Shattered Lands).

The game keeps 17 character sheets: the party's in the first five places, everybody else's on the map in the
other twelve. A sheet's own word (+10h) says whose it is. As a creature is made the game looks for a sheet with
its record's word and, finding one, uses it as it is; only without one does it fill a free place (word 0) from
the record (DSUN.EXE 21A0Fh). As a creature goes, its sheet's place is freed once no other of the 42 creature
records points to it (211DFh). So creatures whose records have one word share one sheet, whatever their names:
whichever was made first gives it its numbers, and a change to one's sheet is a change to them all.

A creature the Loader makes different from the others of its word therefore needs a word of its own: in its
record (the SEGOBJEX copy) for those the game makes from now on, and in memory (give) for those a saved game
already has.
"""

import struct
from typing import Optional

from . import game

OWN_WORD = 0x10  # (in the sheet)
FIRST, COUNT = 5, 17  # the places the game gives out are FIRST to COUNT - 1
CREATURES = 42  # the creature records it looks through for a sheet's users


def word(sheet: bytes) -> int:
    return struct.unpack_from("<h", sheet, OWN_WORD)[0]


def users(gd, number: int):
    """The creatures (indices) whose sheet is NUMBER, as the game counts them: records with an object."""
    table, size = gd.creatures(CREATURES), game.CREATURE_SIZE
    return [i for i in range(len(table) // size)
            if struct.unpack_from("<h", table, i * size + game.CREATURE_OBJECT)[0]
            and struct.unpack_from("<H", table, i * size + game.CREATURE_SHEET_INDEX)[0] == number]


def give(gd, index: int, own: int) -> Optional[int]:
    """Creature INDEX on the sheet whose word is OWN, a copy of the one it has if there is none yet; the number of
    its sheet then. The sheet it leaves is freed if nobody else has it. None, with nothing changed, when every
    place is taken. Each write leaves the tables fit for the game, so a refused one is simply tried again."""
    creatures = game.table_pointer(gd.guest, gd.ds, game.CREATURES_PTR)
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    size = game.SHEET_SIZE
    table = gd.guest.read(sheets, COUNT * size)
    place = creatures + index * game.CREATURE_SIZE + game.CREATURE_SHEET_INDEX
    was, = struct.unpack("<H", gd.guest.read(place, 2))
    if len(table) < COUNT * size or not FIRST <= was < COUNT:
        return None
    words = [word(table[n * size:]) for n in range(COUNT)]
    if words[was] == own:
        return was
    number = next((n for n in range(FIRST, COUNT) if words[n] == own), None)
    if number is None:
        number = next((n for n in reversed(range(FIRST, COUNT)) if not words[n] and not users(gd, n)), None)
        if number is None:
            return None
        sheet = bytearray(table[was * size:(was + 1) * size])
        struct.pack_into("<h", sheet, OWN_WORD, own)
        gd.guest.write(sheets + number * size, bytes(sheet))
    gd.guest.write(place, struct.pack("<H", number))
    if not users(gd, was):
        gd.guest.write(sheets + was * size + OWN_WORD, bytes(2))
    return number
