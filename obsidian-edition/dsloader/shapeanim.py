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

from . import art, beastforms, gff, icons, ravdress, spritegear, sprites, wotrart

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


# (bank, frame) of the human man's picture: how tall it is, which the drawing's lines are measured by
TALL = {(0, 2): 31, (0, 11): 30, (0, 12): 35, (1, 7): 37}
REACHING, LEANS = (1, 7), {310: 6, 311: 6, 312: 3}  # (whose head is this much further forward than his, reaching out)


class Look(NamedTuple):
    """The walking and the fighting pictures of a figure, a frame at a time: as SHOWN in the game played, and the same in
    the colours whose LIGHT (0 to 255) is known."""
    shown: Sequence[Sequence[Rows]]
    lit: Sequence[Sequence[Rows]]
    light: Callable[[int], float]
    leans: int = 0


def rows(chunk: bytes, mirrored: bool = False) -> List[Rows]:
    """Every frame of a picture CHUNK, of either game's."""
    out = []
    for i, offset in enumerate(struct.unpack_from(f"<{struct.unpack_from('<H', chunk, 4)[0]}I", chunk, 6)):
        if chunk[offset + 4:offset + 4 + len(art.PLNR)] == art.PLNR:
            out.append([[p or None for p in row] for row in wotrart.decode_plnr(chunk, i)])
        else:
            out.append(art.decode_frame(chunk, i)[2])
    return [[row[::-1] for row in frame] for frame in out] if mirrored else out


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


def beast_look(objects: gff.Chunks, beast: str) -> Look:
    """BEAST of Shattered Lands' OBJECTS (the Loader's copy: the jaguar is ours)."""
    n = beastforms.SL_FORMS[beast].picture
    own = [rows(objects["BMP ", n + i]) for i in (0, 1)]
    return Look(own, own, light)


def drawn(drawing: dict, frame: dict, druid: Look, beast: Look, ink: Callable, ramps: Dict[str, Sequence[Optional[int]]]) -> Rows:
    """FRAME of DRAWING on its whole canvas. INK(colour, x, y): the shown colour of one of the drawing's."""
    wide, tall = drawing["size"]
    canvas: Rows = [[None] * wide for _ in range(tall)]
    cloth, hair = ramps["cloth"], ramps["hair"]

    def colour(code, x, y):
        if HAIR <= code < WAKE:
            code = hair[code - HAIR]
        elif CLOTH <= code < HAIR:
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
                    row[i] = ink(by_light(beast.light(p), cloth, drawing["cloth_light"]), i, y)
            else:
                row[x:x + what] = beast.shown[bank][picture_frame][sy][sx:sx + what]

    layer(frame["behind"])
    if "druid" in frame:
        stand(canvas, frame["druid"], druid, ink)
    layer(frame["front"])
    return canvas


def by_light(light: float, ramp: Sequence[int], most: float) -> int:
    """The step of RAMP for LIGHT, its last at MOST."""
    return ramp[int(min(1, light / most) * (len(ramp) - 1) + .5)]


def ragged(x: int, y: int) -> int:
    """How far off its line the edge between two hides runs here (-2 to 2)."""
    return (x * 7 + y * 3) % 5 - 2


def marked(kind: Optional[str], x: int, y: int) -> bool:
    """Whether a hide's spots or stripes cover this pixel."""
    if kind == "spots":  # (two by two, one row's between the last's)
        row = y // 3
        return y % 3 < 2 and (x + 2 * row + row * row) % 5 < 2
    return kind == "stripes" and (x + y // 3) % 5 < 2


def stand(canvas: Rows, how: dict, druid: Look, ink: Callable) -> None:
    """The druid's own frame on CANVAS, HOW rig.Frame.stand has it."""
    shown, lit = (bank[how["bank"]][how["frame"]] for bank in (druid.shown, druid.lit))
    left, top = int(how["middle"] - len(shown[0]) / 2), how["bottom"] - len(shown)
    if (how["bank"], how["frame"]) == REACHING:
        left -= druid.leans
    drop, (ramp, line, most) = how.get("drop", ()), how.get("turned", (None, 0, 0))
    kind, colour = how.get("marks", (None, None))
    line = how["bottom"] - (how["bottom"] - line) * len(shown) / TALL[how["bank"], how["frame"]]  # (as far up a short figure)
    for j, row in enumerate(shown):
        y = top + j
        for i, p in enumerate(row):
            x = left + i
            if p is None or not (0 <= x < len(canvas[0]) and 0 <= y < len(canvas)) \
                    or any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in drop):
                continue
            if ramp and y > line + ragged(x, y):
                p = ink(colour if marked(kind, x, y) else by_light(druid.light(lit[j][i]), ramp, most), x, y)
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


def light(p: int) -> float:
    return spritegear._LIGHT[p] * 255


def party(objects: gff.Chunks) -> sprites.Pictures:
    """The party's figures from OBJECTS, the game's or the Loader's copy (whose objects already have their own pictures)."""
    out = dict(objects)
    for figure, model in FIGURES.items():
        record = bytearray(objects["OJFF", figure])
        struct.pack_into("<H", record, sprites.OJFF_PICTURE, model)
        out["OJFF", figure] = bytes(record)
    return sprites.Pictures(out)


def outfit(pictures: sprites.Pictures, figure: int, **how) -> List[List[Rows]]:
    """FIGURE's walking and fighting frames in the druid's outfit."""
    return [rows(pictures.build(figure, combat, {}, (), role=ROLE, **how)) for combat in (False, True)]


def change(drawing: dict, figure: int, druid: Look, beast: Look, ink: Callable, wake: bool) -> Tuple[List[Rows], List[int]]:
    """Every frame of FIGURE's change, and how far down each its foot is."""
    ramps = {"cloth": CHITIN if figure == THRI_KREEN else GREEN, "hair": HAIRS.get(figure, (None,) * 4)}
    frames, feet = zip(*(trimmed(drawn(drawing, frame, druid, beast, ink, ramps), foot_of(drawing, i, wake), wake)
                         for i, frame in enumerate(drawing["frames"])))
    return list(frames), list(feet)


def foot_of(drawing: dict, frame: int, wake: bool) -> Tuple[int, int]:
    """Where on the canvas the figure stands. Wake's jaguar stands on another point of its picture than Shattered Lands',
    so there the point goes over to it as the beast grows."""
    x, y = drawing["foot"]
    if not wake or "wake_foot" not in drawing:
        return x, y
    part = min(1, max(0, (frame - 3) / 4))
    return tuple(round(a + (b - a) * part) for a, b in zip((x, y), drawing["wake_foot"]))


def chunks(objects: gff.Chunks, wake: bool = False) -> gff.Chunks:
    """For the Loader's copy of the pictures: the change of every figure into every beast OBJECTS has."""
    made: gff.Chunks = {}
    pictures = party(objects)
    beasts = {name: beast_look(objects, name) for name in beastforms.SL_FORMS if name in drawings()}
    for figure in FIGURES:
        own = outfit(pictures, figure)
        for name, beast in beasts.items():
            frames, feet = change(drawings()[name], figure, Look(own, own, light, LEANS.get(figure, 0)), beast, lambda p, x, y: p, wake)
            n = picture(figure, name)
            made["BMP ", n], made["BMP ", n + 1] = sprites.encode_frames(frames), icons.encode(frames[-1])
            made["SCMD", n] = script(frames, feet)
    return made
