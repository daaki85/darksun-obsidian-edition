"""The change into a beast, as the figure's own animation (Shapeshift).

For each of the party's figures that can be a druid and each beast there is one picture more: the druid gathers itself,
dust coils up, the beast grows out of it and stands. A map thing given that picture and script plays the change; run
backwards it is the druid coming back.

shape-change.zip has the drawing, a list for each beast (playtest/shapechange draws and writes it). Every frame is what
is behind the druid, the druid, and what is in front, as runs of pixels. The games' own drawing is only named there, by
frame and place, and comes from the player's files: the druid in its class outfit, and the beast.

A picture's last frame is the beast standing as its own picture has it, sideways (FACES), on the same foot point; where
the figures move while they stand, the wyvern's is a beat of its wings (onward).
"""

import functools
import json
import math
import os
import struct
import zipfile
from typing import Callable, Dict, List, NamedTuple, Optional, Sequence, Tuple

from . import art, beastforms, gff, icons, owncolors, ravdress, spritegear, sprites, wotrart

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
WAKE_PALETTE = 1000  # (in its RESOURCE.GFF)
FACES = 1  # (which of a form's stances the last frame is: sideways)
END = 2
ARMED = 3  # (the pictures the druid still has its weapon in; then it is part of the beast)
ROOM = 2048  # (bytes kept after each picture in the copy, for the weapon)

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


def last_frame(beast: str, back: bool) -> int:
    """The frame a change into BEAST ends on, or the one BACK."""
    return 0 if back else len(drawings()[beast]["frames"]) - 1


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


def corner(how: dict, shown: Rows, leans: int = 0) -> Tuple[int, int]:
    """Where on the canvas the druid's frame SHOWN starts, left and top, HOW the drawing has it (rig.Frame.stand)."""
    left = int(how["middle"] - len(shown[0]) / 2)
    return left - (leans if (how["bank"], how["frame"]) == REACHING else 0), how["bottom"] - len(shown)


def turned_line(how: dict, shown: Rows) -> float:
    """The row below which the druid is in the beast's hide: as far up a short figure as a tall one."""
    if "turned" not in how:
        return math.inf
    return how["bottom"] - (how["bottom"] - how["turned"][1]) * len(shown) / TALL[how["bank"], how["frame"]]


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
    left, top = corner(how, shown, druid.leans)
    drop, (ramp, _, most) = how.get("drop", ()), how.get("turned", (None, 0, 0))
    kind, colour = how.get("marks", (None, None))
    line = turned_line(how, shown)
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


def trimmed(canvas: Rows, foot: Sequence[int], under: bool, box: Sequence[int] = ()) -> Tuple[Rows, int]:
    """CANVAS cut to what is drawn (and BOX: left, top, right), with the FOOT's column in the middle, and its rows above
    the foot. Shattered Lands stands a picture on its last row, so there nothing goes below the foot (UNDER: Wake can)."""
    middle, ground = foot
    canvas = canvas if under else canvas[:ground]
    used = [y for y, row in enumerate(canvas) if any(p is not None for p in row)]
    columns = [x for y in used for x, p in enumerate(canvas[y]) if p is not None]
    if box:
        columns += [box[0], box[2] - 1]
        used = [min(used[0], box[1]), *used]
    half = max(middle - min(columns), max(columns) + 1 - middle)
    span = range(middle - half, middle + half)
    return [[row[x] if 0 <= x < len(row) else None for x in span]
            for row in canvas[used[0]:max(used[-1] + 1, ground)]], ground - used[0]


def script(frames: Sequence[Rows], feet: Sequence[int], wake: bool = False) -> bytes:
    """The SCMD: every slot the beast standing, then OUT_STEP and BACK_STEP's runs. A change drawn in fewer than FRAMES
    pictures holds its middle one. (WAKE stands on each step's foot point by WR_PARTY_FLAG.)"""
    middle = len(frames) // 2 + 1
    order = [*range(middle), *(middle - 1,) * (FRAMES - len(frames)), *range(middle, len(frames))]

    def step(frame, wait, flags=0):
        return struct.pack("<BBBbbBBB", frame, wait, flags | (ravdress.WR_PARTY_FLAG if wake else 0), 0, 0, len(frames[frame][0]) // 2, feet[frame], 0)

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
    return [[owncolors.restored(f) for f in rows(pictures.build(figure, combat, {}, (), role=ROLE, **how))]
            for combat in (False, True)]


def change(drawing: dict, figure: int, druid: Look, beast: Look, ink: Callable, wake: Optional[ravdress.Colours] = None) \
        -> Tuple[List[Rows], List[int]]:
    """Every frame of FIGURE's change, and how far down each its foot is. WAKE: its colours, for Wake of the Ravager."""
    ramps = {"cloth": CHITIN if figure == THRI_KREEN else GREEN, "hair": HAIRS.get(figure, (None,) * 4)}
    if wake is not None:  # (a druid's 188 is not a wyvern's)
        ramps = {name: [p and WAKE + wake(p) for p in ramp] for name, ramp in ramps.items()}
    frames, feet = [], []
    for i, frame in enumerate(drawing["frames"]):
        box = ()
        if i < ARMED:  # (its whole frame, which has room for any weapon: dress)
            shown = druid.shown[frame["druid"]["bank"]][frame["druid"]["frame"]]
            left, top = corner(frame["druid"], shown)
            box = left, top, left + len(shown[0])
        rows_, foot = trimmed(drawn(drawing, frame, druid, beast, ink, ramps), foot_of(drawing, i, wake is not None), wake is not None, box)
        frames.append(rows_)
        feet.append(foot)
    return frames, feet


def foot_of(drawing: dict, frame: int, wake: bool) -> Tuple[int, int]:
    """Where on the canvas the figure stands. A beast whose own script names another point of its picture (Wake's
    drake) has the point go over to it as the beast grows."""
    x, y = drawing["foot"]
    if not wake or "wake_foot" not in drawing:
        return x, y
    part = min(1, max(0, (frame - 3) / 4))
    return tuple(round(a + (b - a) * part) for a, b in zip((x, y), drawing["wake_foot"]))


def _written(made: gff.Chunks, n: int, frames: List[Rows], feet: List[int], wake: bool) -> None:
    made["BMP ", n], made[("CBMP", n) if wake else ("BMP ", n + 1)] = sprites.encode_frames(frames), icons.encode(frames[-1])
    made["SCMD", n] = script(frames, feet, wake)


def chunks(objects: gff.Chunks, wake: bool = False, sources: Optional[ravdress.Sources] = None,
           resources: Optional[gff.Chunks] = None) -> gff.Chunks:
    """For the Loader's copy of the object pictures (OBJECTS, with the mod's own): the change of every figure into every
    beast. WAKE of the Ravager needs SOURCES and RESOURCES too (wake_chunks, from_files)."""
    if wake:
        return wake_chunks(objects, sources, resources) if sources and resources else {}
    made: gff.Chunks = {}
    pictures = party(objects)
    beasts = {name: beast_look(objects, name) for name in beastforms.SL_FORMS if name in drawings()}
    for figure in FIGURES:
        own = outfit(pictures, figure)
        druid = Look(own, own, light, LEANS.get(figure, 0))
        for name, beast in beasts.items():
            _written(made, picture(figure, name), *change(drawings()[name], figure, druid, beast, lambda p, x, y: p), False)
    return made


# The jaguar's colours in Wake of the Ravager, as its pictures there have them (the wyvern's and the mastyrial's: beastforms)
JAGUAR = {128: 222, 129: 223, 168: 195, 169: 194, 170: 193, 179: 207, 180: 199, 201: 206, 205: 200, 208: 252}
DRAWN = {"wyvern": {**beastforms.WYVERN, 183: (205, 176)}, "mastyrial": beastforms.MASTYRIAL, "jaguar": JAGUAR}  # (yellow speckles, else)
# And the dust, by hand: the nearest of the colours no region changes are pink, and slate for the darkest
DUST = {58: 216, 59: 213, 60: 195, 61: 203, 199: 202, 62: 202, 63: 201}


def wake_chunks(objects: gff.Chunks, sources: ravdress.Sources, resources: gff.Chunks) -> gff.Chunks:
    """For the Loader's copy of Wake of the Ravager's OBJEX.GFF (OBJECTS, with the mod's own), in colours no region
    changes: SOURCES has Shattered Lands' party, RESOURCES the fire drake as the mod redraws it (ravfigures)."""
    made: gff.Chunks = {}
    theirs = {**sources.sl, **beastforms.sl_chunks(sources.sl)}
    colours, pictures = sources.colours, party(theirs)
    beasts = {}
    for name in beastforms.WAKE_FORMS:
        n = beastforms.WAKE_FORMS[name].picture
        if name not in drawings():
            continue
        if name == "fire drake" and ("BMP ", n) in resources:
            own = [rows(resources[kind, n], mirrored=True) for kind in ("BMP ", "CBMP")]
            palette = art.palette_colours(resources["PAL ", WAKE_PALETTE])
            beasts[name] = Look(own, own, lambda p, palette=palette: .3 * palette[p][0] + .59 * palette[p][1] + .11 * palette[p][2])
        elif ("BMP ", n) in objects:
            beasts[name] = beast_look(theirs, name)._replace(
                shown=[[owncolors.restored(frame) for frame in rows(objects[kind, n])] for kind in ("BMP ", "CBMP")])
    for figure in FIGURES:
        druid = Look(outfit(pictures, figure, colours=colours, areas="wr"), outfit(pictures, figure), light, LEANS.get(figure, 0))
        for name, beast in beasts.items():
            hide = {**DUST, **DRAWN.get(name, {})}

            def ink(p, x, y, hide=hide):
                if p >= WAKE:
                    return p - WAKE
                new = hide[p] if p in hide else colours(p)
                new = new[(x + y) % 2] if isinstance(new, tuple) else new
                return owncolors.Own(new, p) if p in hide else new
            _written(made, picture(figure, name), *change(drawings()[name], figure, druid, beast, ink, colours), True)
    return made


def from_files(objects: gff.Chunks, sl_dir: Optional[str], game_dir: str) -> gff.Chunks:
    """wake_chunks from the Shattered Lands in SL_DIR and the sequel in GAME_DIR; nothing without either."""
    from . import ravager, ravfigures
    from .files import find_file, opened, without
    sources = ravdress.Sources.from_files(sl_dir, game_dir)
    if sources is None:
        return {}
    try:
        with opened(find_file(game_dir, ravager.RESOURCE_FILE) or "") as f:
            resources = gff.read_gff(f.read())
        palette = "PAL ", WAKE_PALETTE
        try:
            drake = ravfigures.resource_chunks(resources)
        except ravfigures.FigureError:  # (the game's own is shown then, which the drawing doesn't fit)
            drake = {}
        return wake_chunks(objects, sources, {palette: resources[palette], **drake})
    except (OSError, KeyError, ValueError, IndexError, struct.error, gff.GffError) as e:
        without(e)
        return {}


def onward(objects: gff.Chunks, wake: bool) -> gff.Chunks:
    """For a copy whose beasts move while they stand (OBJECTS, once idle.chunks has been over it): the changes into one
    that doesn't begin its round as it stands still, the hovering wyvern, end on the round's last picture instead. They
    show its other beats just before, so the wings go on without a break (beastforms.standing)."""
    from . import idle
    made: gff.Chunks = {}
    for name, form in (beastforms.WAKE_FORMS if wake else beastforms.SL_FORMS).items():
        script = objects.get(("SCMD", idle.SCRIPTS + form.picture)) or objects.get(("SCMD", form.script))
        if script is None or ("BMP ", form.picture) not in objects:
            continue  # (the fire drake, which stands still, is in another file)
        beats = idle.beats(script)
        if not beats or beats[0][0] == form.stood[0]:
            continue
        last = art.decode_frame(objects["BMP ", form.picture], beats[-1][0])[2]
        for n in (picture(figure, name) for figure in FIGURES):
            if ("BMP ", n) in objects:
                frames, turning = rows(objects["BMP ", n]), bytearray(objects["SCMD", n])
                for at in range(2 * idle.SLOTS, len(turning), idle.STEP):
                    if turning[at] == len(frames) - 1:
                        turning[at + 5:at + 7] = beats[-1][5:7]  # (its foot point, which counts only with the flag)
                        turning[at + 2] |= beats[-1][2] & idle.FOOT
                made["BMP ", n], made["SCMD", n] = sprites.encode_frames([*frames[:-1], last]), bytes(turning)
    return made


def room(made: gff.Chunks) -> Dict[Tuple[str, int], int]:
    """The room to keep in the copy after each of the pictures MADE."""
    return {("BMP ", n): ROOM for kind, n in made if kind == "SCMD" and n in OWN}


def dress(copy: gff.CopyIndex, figure: int, worn: bytes, wake: bool = False) -> Optional[List[int]]:
    """The changes of FIGURE (a party object) in the Loader's COPY made to begin with the druid as it is drawn now, its
    weapon in hand: WORN is its walking picture. The pictures that are different now; None if they couldn't be written
    yet (the game may be loading one: loadgate)."""
    druid, made = [owncolors.restored(frame) for frame in rows(worn)], {}
    for beast, drawing in drawings().items():
        n = picture(figure, beast)
        if ("BMP ", n) in copy.places:
            made["BMP ", n] = armed(copy.read("BMP ", n), drawing, druid, DUST if wake else {})
    made = {key: chunk for key, chunk in made.items() if len(chunk) <= copy.rooms[key] and not copy.holds({key: chunk})}
    return [n for _, n in made] if not made or copy.write(made) else None


def armed(change_: bytes, drawing: dict, druid: List[Rows], dust: Dict[int, int]) -> bytes:
    """The picture CHANGE_ of DRAWING with the walking DRUID in its first frames (ARMED). What has become the beast's hide
    by then stays as it is."""
    frames = [owncolors.restored(frame) for frame in rows(change_)]
    middle, _ = drawing["foot"]
    wide, tall = drawing["size"]
    for own, frame in zip(frames[:ARMED], drawing["frames"]):
        how, runs = frame["druid"], frame["behind"] + frame["front"]
        shown = druid[how["frame"]]
        plain = {key: how[key] for key in ("bank", "frame", "middle", "bottom")}
        canvas = drawn(drawing, {**frame, "druid": plain}, Look([druid], [druid], light), None,
                       lambda p, x, y: owncolors.Own(dust[p], p) if p in dust else p, {"cloth": (), "hair": ()})
        line, top = turned_line(how, shown), min([corner(how, shown)[1], *(run[0] for run in runs)])
        for y, row in enumerate(own, top):
            for x in range(len(row)):
                at = middle - len(row) // 2 + x
                if y <= line + ragged(at, y):
                    row[x] = canvas[y][at] if 0 <= at < wide and 0 <= y < tall else None
    return sprites.encode_frames(frames)
