"""The change into a beast, as the figure's own animation (Shapeshift).

For each of the party's figures that can be a druid and each beast there is one picture more: the druid gathers itself,
dust coils up, the beast grows out of it and stands. A map thing given that picture and script plays the change; run
backwards it is the druid coming back.

shape-change.zip has the drawing, a list for each beast (playtest/shapechange draws and writes it). Every frame is what
is behind the druid, the druid, and what is in front, as runs of pixels. The games' own drawing is only named there, by
frame and place, and comes from the player's files: the druid in its class outfit, and the beast.

A picture's last frame is the beast standing as its own picture has it, sideways (FACES), on the same foot point.
"""

import functools
import json
import os
import struct
import zipfile
from typing import Callable, Dict, List, NamedTuple, Optional, Sequence, Tuple

from . import art, beastforms, gff, icons, ravdress, spritegear, sprites

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shape-change.zip")
Rows = List[List[Optional[int]]]

# The party's objects that can be druids: Shattered Lands' picture each is drawn from
FIGURES = {300: 2095, 301: 2099, 306: 2095, 307: 2099, 310: 2068, 311: 2070, 312: 2093, 313: 2097}
THRI_KREEN = 313
ROLE = "Druid"
BEASTS = ("wyvern", "mastyrial", "jaguar", "fire drake")
FIRST = 8610  # (8610 to 8689: free in both games' files, the mod's copies and the area editor's numbers)
OWN = frozenset(range(FIRST, FIRST + 10 * len(FIGURES)))
WAKE_PICTURES = {25: 300, 448: 301, 780: 306, 779: 307, 594: 310, 595: 311, 596: 312, 3917: 313}  # (its party's own)

# The script: the beast standing, then the change, then the same backwards. A step's wait is about 10.5 ms.
FRAMES, WAIT = 12, 11
OUT_STEP, OUT_LAST, BACK_STEP, BACK_LAST = 1, FRAMES, FRAMES + 1, 2 * FRAMES
FACES = 1  # (which of a form's stances the last frame is: sideways)
END = 2

# How the drawing names a colour (playtest/shapechange/rig.py): below CLOTH Shattered Lands' own number, then a step of
# the druid's cloth, of its hair, and a number of Wake of the Ravager's
CLOTH, HAIR, WAKE = 1000, 1100, 2000
GREEN = (69, 188, 188, 53, 53, 54, 54, 55, 57)  # (every druid's cape: classoutfits)
CHITIN = (129, 203, 179, 180, 181, 182, 183, 168, 170)  # (a thri-kreen wears none)
HAIRS = {300: (254, 69, 71, 213), 301: (129, 204, 132, 134), 306: (129, 180, 181, 183), 307: (129, 180, 181, 183),
         310: (254, 129, 132, 134), 311: (129, 180, 181, 182)}  # (a mul and a thri-kreen have none)


class Look(NamedTuple):
    """Pictures to draw from: as shown in the game played, and in Shattered Lands' colours, for their light."""
    shown: Sequence[Sequence[Rows]]
    lit: Sequence[Sequence[Rows]]


def rows(chunk: bytes) -> List[Rows]:
    """Every frame of a picture CHUNK."""
    count, = struct.unpack_from("<H", chunk, 4)
    return [art.decode_frame(chunk, i)[2] for i in range(count)]


@functools.lru_cache(maxsize=1)
def drawings() -> Dict[str, dict]:
    """{beast: its drawing}."""
    with zipfile.ZipFile(ART) as z:
        return {name: json.loads(z.read(name + ".json")) for name in BEASTS if name + ".json" in z.namelist()}


def picture(figure: int, beast: str) -> int:
    return FIRST + 10 * list(FIGURES).index(figure) + 2 * BEASTS.index(beast)


def number(figure_picture: int, beast: str, wake: bool) -> Optional[int]:
    """The picture of the change into BEAST for the figure whose own picture is FIGURE_PICTURE, None if there is none."""
    if wake:
        figure = WAKE_PICTURES.get(figure_picture)
    else:
        figure = next((f for f in FIGURES if figure_picture == sprites.picture_ids(f)[0]), None)
    if figure is None or beast not in drawings() or beast not in (beastforms.WAKE_FORMS if wake else beastforms.SL_FORMS):
        return None
    return picture(figure, beast)


def beast_pictures(objects: gff.Chunks, beast: str, wake: bool) -> Tuple[bytes, bytes]:
    """BEAST's walking and fighting pictures among OBJECTS."""
    form = (beastforms.WAKE_FORMS if wake else beastforms.SL_FORMS)[beast]
    return objects["BMP ", form.picture], objects[("CBMP", form.picture) if wake else ("BMP ", form.picture + 1)]


def drawn(drawing: dict, frame: dict, druid: Look, beast: Look, ink: Callable, ramps: Dict[str, Sequence[Optional[int]]]) -> Rows:
    """FRAME of DRAWING on its whole canvas. INK(colour, x, y): the shown colour of one of Shattered Lands'."""
    wide, tall = drawing["size"]
    canvas: Rows = [[None] * wide for _ in range(tall)]
    cloth, hair = ramps["cloth"], ramps["hair"]

    def colour(code, x, y):
        if code >= WAKE:
            return code - WAKE
        if code >= HAIR:
            code = hair[code - HAIR]
        elif code >= CLOTH:
            code = cloth[code - CLOTH]
        return None if code is None else ink(code, x, y)

    def layer(runs):
        for y, x, what, *source in runs:
            row = canvas[y]
            if not source:
                for i, code in enumerate(what, x):
                    p = colour(code, i, y)
                    if p is not None:
                        row[i] = p
                continue
            bank, picture_frame, sy, sx, in_cloth = source
            if in_cloth:
                for i, p in enumerate(beast.lit[bank][picture_frame][sy][sx:sx + what], x):
                    row[i] = ink(by_light(p, cloth, IN_CLOTH), i, y)
            else:
                row[x:x + what] = beast.shown[bank][picture_frame][sy][sx:sx + what]

    layer(frame["behind"])
    if "druid" in frame:
        stand(canvas, frame["druid"], druid, ink)
    layer(frame["front"])
    return canvas


IN_CLOTH = 170  # (the light that takes the beast's own pixels to the cape's last step)


def light(p: int) -> float:
    return spritegear._LIGHT[p] * 255


def by_light(p: int, ramp: Sequence[int], most: float) -> int:
    return ramp[int(min(1, light(p) / most) * (len(ramp) - 1) + .5)]


def stand(canvas: Rows, how: dict, druid: Look, ink: Callable) -> None:
    """The druid's own frame on CANVAS, HOW rig.Frame.stand has it."""
    shown, lit = (bank[how["bank"]][how["frame"]] for bank in druid)
    left, top = int(how["middle"] - len(shown[0]) / 2), how["bottom"] - len(shown)
    drop, turned = how.get("drop", ()), how.get("turned")
    for j, row in enumerate(shown):
        y = top + j
        for i, p in enumerate(row):
            x = left + i
            if p is None or not (0 <= x < len(canvas[0]) and 0 <= y < len(canvas)) \
                    or any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in drop):
                continue
            if turned and y > turned[1] + (x * 7 + y * 3) % 5 - 2:  # (a ragged edge: rig.ragged)
                p = ink(by_light(lit[j][i], turned[0], turned[2]), x, y)
            canvas[y][x] = p


def trimmed(canvas: Rows, foot: Sequence[int], under: bool) -> Tuple[Rows, int]:
    """CANVAS cut to what is drawn, with the FOOT's column in the middle, and its rows above the foot. Shattered Lands
    stands a picture on its last row, so there nothing goes below the foot (UNDER: Wake can)."""
    middle, ground = foot
    canvas = canvas if under else canvas[:ground]
    used = [y for y, row in enumerate(canvas) if any(p is not None for p in row)]
    columns = [x for y in used for x, p in enumerate(canvas[y]) if p is not None]
    half = max(middle - min(columns), max(columns) + 1 - middle)
    span = range(middle - half, middle + half)
    return [[row[x] if 0 <= x < len(row) else None for x in span]
            for row in canvas[used[0]:max(used[-1] + 1, ground)]], ground - used[0]


def script(frames: Sequence[Rows], feet: Sequence[int]) -> bytes:
    """The SCMD: every slot the beast standing, then OUT_STEP and BACK_STEP's runs. A change drawn in fewer than FRAMES
    pictures holds its middle one."""
    middle = len(frames) // 2 + 1
    order = [*range(middle), *(middle - 1,) * (FRAMES - len(frames)), *range(middle, len(frames))]

    def step(frame, wait, flags=0):
        return struct.pack("<BBBbbBBB", frame, wait, flags, 0, 0, len(frames[frame][0]) // 2, feet[frame], 0)

    def run(frames):
        return b"".join(step(frame, WAIT if 0 < i < FRAMES - 1 else 0, 0 if i < FRAMES - 1 else END)
                        for i, frame in enumerate(frames))
    return struct.pack(f"<{ravdress.SLOTS}H", *(0,) * ravdress.SLOTS) + step(order[-1], 0, END) + \
        run(order) + run(order[::-1])


def outfits(figure: int, pictures: sprites.Pictures, **how) -> List[List[Rows]]:
    """FIGURE's walking and fighting frames as a druid."""
    return [rows(pictures.build(figure, combat, {}, (), role=ROLE, **how)) for combat in (False, True)]


def party(objects: gff.Chunks) -> sprites.Pictures:
    """The party's figures from OBJECTS, the game's or the Loader's copy (whose objects already have their own pictures)."""
    out = dict(objects)
    for figure, model in FIGURES.items():
        record = bytearray(objects["OJFF", figure])
        struct.pack_into("<H", record, sprites.OJFF_PICTURE, model)
        out["OJFF", figure] = bytes(record)
    return sprites.Pictures(out)


def chunks(objects: gff.Chunks, wake: bool = False) -> gff.Chunks:
    """For the Loader's copy of the pictures: the change of every figure into every beast OBJECTS has."""
    made: gff.Chunks = {}
    pictures = party(objects)
    for figure in FIGURES:
        druid = outfits(figure, pictures)
        ramps = {"cloth": CHITIN if figure == THRI_KREEN else GREEN, "hair": HAIRS.get(figure, (None,) * 4)}
        for beast, drawing in drawings().items():
            if beast not in beastforms.SL_FORMS:
                continue
            own = [rows(p) for p in beast_pictures(objects, beast, wake)]
            frames, feet = zip(*(trimmed(drawn(drawing, frame, Look(druid, druid), Look(own, own), lambda p, x, y: p, ramps),
                                         drawing["foot"], wake) for frame in drawing["frames"]))
            n = picture(figure, beast)
            made["BMP ", n] = sprites.encode_frames(list(frames))
            made["BMP ", n + 1] = icons.encode(frames[-1])
            made["SCMD", n] = script(frames, feet)
    return made
