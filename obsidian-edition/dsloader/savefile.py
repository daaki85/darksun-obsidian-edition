"""Reading the party from a save file (SAVEnn.SAV).

The save holds the same structures as memory, so the viewer's layout decodes
it directly. That makes saves a quick way to check a layout without running
the game:
  SAVE chunk 5: the current region's creature table (party first)
  SAVE chunk 6: the party's character sheets
In Shattered Lands these are 58-byte creature records and 71-byte sheets (SL_PARTY). A Wake of the
Ravager save is read in the sequel's layout instead (__main__'s _sequel_party: ravlog.apply_layout, its
sheets made the Loader's 48h first), so its sizes are game.py's as the sequel sets them.
"""

import struct
from typing import Optional, Tuple

from . import game
from .gff import Chunks, GffError, read_gff
from .layout import Layout

CREATURE_CHUNK = ("SAVE", 5)
SHEET_CHUNK = ("SAVE", 6)
THINGS_CHUNK = ("SAVE", 3)  # (the region's things, 3 bytes each in both games: a kind, 2 a creature, and its number)


# Shattered Lands' own sizes and offsets (game.py's PARTY_SIZE, CREATURE_SIZE, SHEET_SIZE, CREATURE_NAME,
# CREATURE_SHEET_INDEX): game.py's names follow the attached game's layout (ravlog.apply_layout), so a
# Shattered Lands file checked with the sequel attached (its named saves, #757) asks for these by name.
SL_PARTY = (4, 0x3A, 0x47, 0x28, 0x04)


def party_chunks(chunks: Chunks, sizes: Optional[Tuple[int, int, int, int, int]] = None) -> Tuple[bytes, bytes]:
    """The party tables from a parsed save, with complete records and valid sheet links: in the attached
    game's layout, or in SIZES whatever is attached (SL_PARTY; the sequel's: namedsaves._wotr_save)."""
    try:
        creatures, sheets = chunks[CREATURE_CHUNK], chunks[SHEET_CHUNK]
    except KeyError as err:
        kind, number = err.args[0]
        raise GffError(f"missing {kind} {number} chunk") from None
    party, creature_size, sheet_size, name_at, sheet_at = sizes or (
        game.PARTY_SIZE, game.CREATURE_SIZE, game.SHEET_SIZE, game.CREATURE_NAME, game.CREATURE_SHEET_INDEX)
    if len(creatures) < party * creature_size or len(creatures) % creature_size:
        raise GffError("the save's creature records are incomplete")
    if not sheets or len(sheets) % sheet_size:
        raise GffError("the save's character sheets are incomplete")
    for at in range(0, party * creature_size, creature_size):
        if creatures[at + name_at]:
            index, = struct.unpack_from("<H", creatures, at + sheet_at)
            if (index + 1) * sheet_size > len(sheets):
                raise GffError("a party member's character sheet is missing")
    return creatures, sheets


def in_party(chunks: Chunks, member: int, size: int = 4) -> bool:
    """Whether slot MEMBER of the party (SIZE slots) in a parsed save holds someone who is in it, if it has a name:
    game.GameData.in_party for a save. One dropped (VIEW CHARACTER's DROP) is still in the creature table, with item
    lists that after an area change are somebody else's, and has no figure among the things. With no figure of the
    party's there at all, a name is enough."""
    things = chunks.get(THINGS_CHUNK, b"")
    figures = [things[m * 3:m * 3 + 3] == struct.pack("<BH", 2, m) for m in range(size)]
    return figures[member] or not any(figures)


class SaveMemory:
    """The save's creature table and sheet table laid end to end, read like guest memory."""

    def __init__(self, data: bytes):
        self.data = data

    def read(self, addr: int, size: int) -> bytes:
        start = max(addr, 0)
        return self.data[start:max(addr + size, start)]

    def snapshot(self) -> bytes:
        return self.data


def load_party(path: str, layout: Layout) -> SaveMemory:
    """Read a save and point `layout`'s slots at the party records inside it."""
    with open(path, "rb") as f:
        chunks = read_gff(f.read())
    return party_from_chunks(chunks, layout, path)


def party_from_chunks(chunks: Chunks, layout: Layout, path: str = "the save") -> SaveMemory:
    """load_party's work on a save's parsed CHUNKS (PATH for its errors)."""
    try:
        creatures, sheets = party_chunks(chunks)
    except GffError as err:
        raise GffError(f"{path}: {err}") from err
    mem = SaveMemory(creatures + sheets)
    sheet = layout.records.get("sheet")

    creature = layout.name_record
    if not creature.stride:
        raise ValueError(f"The layout's {creature.name!r} record needs a stride to read saves")
    for slot in range(layout.count):
        layout.clear_slot(slot)
        base = slot * creature.stride
        # (the stored name itself, not its display: a leader named "?" or "-" is still there, #1200)
        if layout.name.value(mem.read(base, creature.stride), 0) and in_party(chunks, slot, layout.count):
            creature.slots[slot] = base
            if sheet is not None:  # the game's own link: the creature's sheet number
                if len(creatures) < base + creature.stride:
                    raise GffError("the save's creatures are cut short")
                index = struct.unpack_from("<H", creatures, base + game.CREATURE_SHEET_INDEX)[0]
                sheet.slots[slot] = len(creatures) + index * game.SHEET_SIZE
            layout.link_slot(slot, mem.data)
    return mem
