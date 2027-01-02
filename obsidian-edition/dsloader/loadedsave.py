"""Whether the party in memory came from a save file, where the game's clock can't tell (dicelog._load_missed).

A save loaded while the Loader was held up, with a clock on the hour or whole hours ahead, looks like a wait or a road
by the clock alone (issue 2122). Its file settles that: it is older than the Loader's last look, yet has the clock and
the experience of now. The game being played can't have written it: the clock had not come so far by then.
"""
import os
import struct
from typing import Dict, List, NamedTuple, Optional, Tuple

from . import game, gff, namedsaves, quicksave, savefile

CLOCK_CHUNK = {False: ("SAVE", 39), True: ("SAVE", 40)}  # the clock's dword, as it is in memory: Shattered Lands', the sequel's
DATE_SLACK = 3.0  # seconds a file's date may be early (FAT keeps every second one)

Party = List[Tuple[bytes, int]]  # each member's name and experience


class Kept(NamedTuple):
    stamp: Tuple[int, int]  # the file's date and size
    clock: Optional[int]  # None: no save that can be read
    party: Party


_kept: Dict[str, Kept] = {}


def _member(creature: bytes, sheet: bytes) -> Tuple[bytes, int]:
    name = creature[game.CREATURE_NAME:game.CREATURE_NAME + 16].split(b"\0")[0]
    return name, struct.unpack_from("<I", sheet, game.SHEET_XP)[0]


def party_now(gd) -> Party:
    return [_member(gd.creature(m), gd.sheet(m)) for m in range(game.PARTY_SIZE)
            if gd.creature(m)[game.CREATURE_NAME] and len(gd.sheet(m)) >= game.SHEET_SIZE]


def _read(path: str, wotr: bool) -> Tuple[int, Party]:
    with open(path, "rb") as f:
        chunks = gff.read_gff(f.read())
    creatures, sheets = savefile.party_chunks(chunks)
    party = []
    for at in range(0, game.PARTY_SIZE * game.CREATURE_SIZE, game.CREATURE_SIZE):
        creature = creatures[at:at + game.CREATURE_SIZE]
        if creature[game.CREATURE_NAME]:
            sheet, = struct.unpack_from("<H", creature, game.CREATURE_SHEET_INDEX)
            party.append(_member(creature, sheets[sheet * game.SHEET_SIZE:][:game.SHEET_SIZE]))
    return struct.unpack("<i", chunks[CLOCK_CHUNK[wotr]])[0], party


def _save(path: str, wotr: bool, before: float) -> Optional[Kept]:
    """The save at PATH, read again only when its file has changed. None: not there, or not older than BEFORE."""
    try:
        said = os.stat(path)
        if said.st_mtime > before - DATE_SLACK:
            return None
        stamp = said.st_mtime_ns, said.st_size
        kept = _kept.get(path)
        if kept is None or kept.stamp != stamp:
            try:
                kept = Kept(stamp, *_read(path, wotr))
            except (gff.GffError, KeyError, struct.error):
                kept = Kept(stamp, None, [])
            _kept[path] = kept
        return kept
    except OSError:
        return None


def loaded(gd, saves: "quicksave.QuickSave", folder: Optional[str], clock: int, ran: float, before: float) -> bool:
    """Whether one of the saves in the game's FOLDER (on any page of SAVES' window), older than the time BEFORE, has the
    party of now and a clock at most RAN game seconds behind CLOCK."""
    if not folder:
        return False
    party, scale = party_now(gd), gd.guest.read(gd.ds * 16 + game.GAME_TIME_SCALE, 1)[0] or 1
    for letter in quicksave.PAGE_LETTERS if party else "":
        for row in range(1, quicksave.PAGE_ROWS + 1):
            path = namedsaves.visible_save(folder, f"SAV{letter}{row:02d}.SAV", saves.wotr, saves.overlay)
            kept = _save(path, saves.wotr, before) if path else None
            if kept and kept.clock is not None and 0 <= clock - kept.clock // scale <= ran and kept.party == party:
                return True
    return False
