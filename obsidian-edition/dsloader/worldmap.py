"""The places on the world map, and which of them a party has been to, in both games.

The game itself remembers it: its running file DARKRUN.GFF, and each save, has a chunk of a type of its own, "RG"
and the area's number in hex, for every area the party has come to by a road or a door (seen in play in both
games, 2026-12-25). The area a new party starts in has none, and neither may the one it is in now.
"""
import re
import struct
from pathlib import Path
from typing import NamedTuple, Optional

from . import areaquests, gff, namedsaves, quests, travel

RUNNING = "DARKRUN.GFF"
_AREA = re.compile(r"RG([0-9A-F]{2})\Z", re.I)

# Each place's areas
SL = {
    "Draj": (39, 40, 41, 42, 46, 47, 48), "Fields": (38,), "Wagon Train": (8,), "White Sands": (10,), "Red Sands": (7,),
    "Salt Flats": (34,), "Cedrilte": (31,), "Lava Fields": (27, 6), "Undermountain": (30,), "Castle": (28, 29),
    "Salt Oasis": (33,), "Hot Springs": (35,), "Teaquetzl": (11, 43), "Messenger Route": (9,), "Sand Oasis": (18,),
    "Elven Pens": (20,), "Elven Caravan": (26,), "Gedron": (3,), "Prison Camp": (4,), "Silt Sea": (2,), "Ssurran Camp": (5,),
    "Ssurran Ruins": (15,), "Wyrm Temple": (13, 14, 44), "Far Sands": (19,), "Cliff": (1, 22),
    "Merchants' Isle": (36, 24), "Ssurran Isle": (16,), "Druid's Isle": (25,), "Giants' Isle": (37,), "Black Ruins": (12, 21),
}
RAVAGER = {
    "Tyr": (50, 51, 52, 67, 68, 69), "Humbleton": (1,), "El's Temple": (54, 55), "Mines": (56, 57, 58), "Jann Oasis": (59,),
    "Volcano": (61, 62, 63), "Giants' Isles": (65, 66),
}
ISLES = ("Merchants' Isle", "Ssurran Isle", "Druid's Isle", "Giants' Isle", "Black Ruins")
START = {False: "Draj", True: "Tyr"}
START_AREA = {False: 40, True: 50}  # (the games keep no chunk for the one a party starts in)
# Areas with no place of their own on the map: what the bar says there
ELSEWHERE = {False: {45: "Underground", 49: "Sea of Silt"}, True: {60: "Hall of the Mosaic"}}


class Travels(NamedTuple):
    """The places a party has been to and the one it is at; WORDS is what the bar says of that."""
    visited: frozenset
    here: Optional[str]
    words: str
    areas: frozenset = frozenset()  # the areas entered, and the one the party is in
    area: Optional[int] = None
    shut: frozenset = frozenset()  # the roads closed to it (travel.shut_roads)


def place_of(area, sequel):
    return next((name for name, areas in (RAVAGER if sequel else SL).items() if area in areas), None)


def visited_areas(chunks):
    """The numbers of the areas entered, from the chunks of a running file or a save."""
    return {int(found[1], 16) for kind, _ in chunks if (found := _AREA.match(kind))}


def travels(areas, area, sequel, shut=frozenset()):
    """AREAS the numbers entered, AREA the one the party is in now (None: not known)."""
    visited = {place_of(n, sequel) for n in (*areas, area)} - {None} | {START[sequel]}
    here = place_of(area, sequel)
    words = here or ELSEWHERE[sequel].get(area) or areaquests.place(area, quests.WOTR if sequel else quests.SL)
    return Travels(frozenset(visited), here, words, frozenset({*areas, area, START_AREA[sequel]} - {None}), area, shut)


def of_game(game_dir, area, sequel, overlay, gd):
    """The running game's, from its running file where the engine writes it (OVERLAY as namedsaves.saves_dir has it); GD its memory.
    A file that can't be read (the game may be writing it) leaves the starting place and the one the party is at."""
    path = namedsaves.visible_save(game_dir, RUNNING, sequel, overlay)
    try:
        chunks = gff.read_gff(Path(path).read_bytes()) if path else {}
    except (OSError, gff.GffError, struct.error):
        chunks = {}
    shut = frozenset() if sequel else travel.shut_roads(chunks, gd, area)
    return travels(visited_areas(chunks), area, sequel, shut)
