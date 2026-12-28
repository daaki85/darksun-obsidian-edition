"""The window a ranger picks a species enemy on (speciesenemy.py; the helpers' ENEMY_ASK), in the Loader's copy of
RESOURCE.GFF: the weapon window's sister (weaponpages.py), smaller, made as that one from the game's psionicists' pop-up.

It has PLACES places, four to a row, for the kinds and some to come. A Seeker's four stand in the first ones. The panel
shows an empty place wherever no kind stands, so a new kind needs a picture and no other art.

The art (Codex's, 2026-12-28) is species-window.zip's: for each game (sl, rav) the "-panel" with its empty places, the
"-face" (the same, a kind's tile in each place) and the pictures "-1" to "-9", SLOT pixels square, a palette index a
pixel, 255 clear."""

import struct
import zipfile
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from . import gff, speciesenemy as species, weaponpages as weapons
from .weaponpages import Rows

WINDOW, BACKGROUND = 3090, 10989  # (the background's a number neither game has a picture of)
FIRST = 0x8E0  # (the slots' buttons: the helpers' ENEMY_FIRST)
WIDTH, HEIGHT = 176, 148
SLOT, COLUMNS, PLACES = weapons.PICK_SLOT, 4, 12
LEFT, TOP, PITCH_X, PITCH_Y = 12, weapons.PICK_TOP, 40, 34
CLEAR = 255
ART = Path(__file__).with_name("species-window.zip")


def place(index: int) -> Tuple[int, int]:
    """Where place INDEX's corner is in the window."""
    return LEFT + PITCH_X * (index % COLUMNS), TOP + PITCH_Y * (index // COLUMNS)


def drawn(game: str) -> Tuple[Rows, Rows, Dict[int, Rows]]:
    """GAME's panel, face and pictures from ART."""
    def layer(name: str, width: int, height: int) -> Rows:
        data = archive.read(f"{game}-{name}")
        if len(data) != width * height:
            raise ValueError(f"{game}-{name} isn't {width} by {height}")
        return [[None if p == CLEAR else p for p in data[at:at + width]] for at in range(0, len(data), width)]
    with zipfile.ZipFile(ART) as archive:
        return (layer("panel", WIDTH, HEIGHT), layer("face", WIDTH, HEIGHT),
                {kind: layer(str(kind), SLOT, SLOT) for kind in species.KINDS})


def window(resource: gff.Chunks, art: Tuple[Rows, Rows, Dict[int, Rows]], colours: Dict[str, int],
           encode: Callable[[List[Rows]], bytes]) -> Dict[Tuple[str, int], bytes]:
    """The window, a button for each kind, the pick left and EXIT, their pictures put by ENCODE in the game's form."""
    panel, face, pictures = art
    psionic, row_button = resource[("WIND", weapons.PSIONIC_PICKER)], resource[("BUTN", weapons.ROW_TEMPLATE)]
    added: Dict[Tuple[str, int], bytes] = {}
    items = []
    for index, kind in enumerate(species.KINDS):
        number, (x, y) = FIRST + index, place(index)
        added[("ICON", number)] = encode(weapons.slot_frames(pictures[kind], x, y, panel, face, colours))
        button = bytearray(weapons._button(row_button, weapons.ROW_TEMPLATE, number))
        struct.pack_into("<HH", button, weapons.BUTN_SIZE, SLOT, SLOT)
        added[("BUTN", number)] = bytes(button)
        items.append((number, x, y))
    exit_x, exit_y = next((x, y) for number, x, y in weapons._items(psionic) if number == weapons.PICK_EXIT)
    exit_x, exit_y = exit_x + WIDTH - 159, exit_y + HEIGHT - 113  # (its corner, as the psionicists' window has it)
    items += [(weapons.PICK_COUNT_BUTTON, exit_x - weapons.PICK_COUNT_GAP, exit_y), (weapons.PICK_EXIT, exit_x, exit_y)]
    out = bytearray(weapons._window(psionic, WINDOW, items))
    struct.pack_into("<HHH", out, weapons.WIND_WIDTH, WIDTH, HEIGHT, BACKGROUND)
    added[("WIND", WINDOW)], added[("BMP ", BACKGROUND)] = bytes(out), encode([panel])
    return added


def chunks(resource: gff.Chunks) -> Dict[Tuple[str, int], bytes]:
    """For Shattered Lands' RESOURCE.GFF."""
    return window(resource, drawn("sl"), weapons.SL_SLOT, weapons._encode)


def rav_chunks(resource: gff.Chunks) -> Dict[Tuple[str, int], bytes]:
    """For Wake of the Ravager's RESOURCE.GFF."""
    from .art import plnr_frames
    return window(resource, drawn("rav"), weapons.RAV_SLOT, plnr_frames)
