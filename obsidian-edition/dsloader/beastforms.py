"""The beasts a druid turns into, as pictures both games can show (Shapeshift).

Each form is a picture number: a map thing given it is drawn as the beast. Shattered Lands has its walking frames in
BMP n, its fighting frames in BMP n + 1 and its script (SCMD) under a number of its own. Wake of the Ravager has BMP n,
CBMP n and SCMD n.

- The wyvern and the mastyrial are Shattered Lands' own. Wake gets them made from the player's files, in colours no
  region of Wake changes (WYVERN, MASTYRIAL). Without Shattered Lands Wake has neither (forms says so).
- The jaguar is ours (art/grey-isles), under one number in both games.
- The fire drake is Wake's own, and only there: 11006 of RESOURCE.GFF. (3313, its object's number, is a single
  still drawing.)
"""

import os
import struct
from typing import Dict, List, NamedTuple, Optional, Set, Tuple

from . import art, gff, isles, owncolors, ravdress, sprites


class Form(NamedTuple):
    picture: int
    script: int
    stood: Tuple[int, int, int, int, int]  # how a map thing has it standing sideways: its frame, foot point and size
    stances: Tuple[int, int, int, int] = (0, 17, 34, 52)  # the script's steps standing still: its slots 0, 8, 16 and 24


JAGUAR, WYVERN_FORM, MASTYRIAL_FORM = 8600, 8602, 8604  # (free in both games' files and in the mod's copies)
JAGUAR_STANCES = (0, 17, 34, 51)
SL_FORMS = {"jaguar": Form(JAGUAR, JAGUAR, (2, 29, 21, 58, 21), JAGUAR_STANCES),
            "wyvern": Form(1204, 2, (2, 28, 44, 57, 44)), "mastyrial": Form(2159, 2, (2, 29, 54, 58, 54))}
WAKE_FORMS = {"jaguar": Form(JAGUAR, JAGUAR, (2, 29, 21, 58, 21), JAGUAR_STANCES),
              "wyvern": Form(WYVERN_FORM, WYVERN_FORM, (2, 28, 44, 57, 44)),
              "mastyrial": Form(MASTYRIAL_FORM, MASTYRIAL_FORM, (2, 29, 54, 58, 54)),
              "fire drake": Form(11006, 11006, (20, 46, 47, 116, 48), (0, 18, 33, 50))}
SKIP = "beast_forms"  # (left out whole)

# Shattered Lands' colour: Wake's, by hand, so that every step of a ramp stays a step (the nearest colours by number
# make one of the wyvern's two brightest browns, and peach of its gold). A pair is a checkerboard: Wake has no steady
# gold like the wyvern's, but its orange and yellow by turns come to the same colour.
WYVERN = {129: 223, 133: 219, 134: 220, 135: 181, 137: 199, 138: 197, 139: 196, 163: 187, 168: 195, 169: 194, 170: 193,
          171: 192, 179: 207, 180: 198, 181: 206, 182: (205, 177), 183: (100, 176), 184: 100, 188: 127, 190: 115,
          191: 114, 202: 188, 203: 182, 204: 222, 207: 230, 254: 254}
MASTYRIAL = {52: 233, 168: 195, 169: 194, 170: 193, 171: 192, 172: 96, 173: 240, 179: 207, 180: 198, 181: 206, 182: 205,
             183: 176, 186: 202, 208: 252, 209: 251, 210: 250, 211: 249, 213: 246, 214: 245, 215: 244, 216: 242,
             254: 254}
COLOURS = {"wyvern": WYVERN, "mastyrial": MASTYRIAL}
FALLEN = 32  # the script's slot for a creature killed


def recoloured(picture: bytes, colours: Dict[int, object]) -> bytes:
    """PICTURE (every frame) in COLOURS, a pair by turns, each dot keeping its own color (owncolors)."""
    def pixel(p, x, y):
        if p is None:
            return None
        new = colours[p]
        return owncolors.Own(new[(x + y) % 2] if isinstance(new, tuple) else new, p)
    count, = struct.unpack_from("<H", picture, 4)
    return sprites.encode_frames([[[pixel(p, x, y) for x, p in enumerate(row)] for y, row in
                                   enumerate(art.decode_frame(picture, i)[2])] for i in range(count)])


def script(data: bytes, walk: bytes, fight: bytes) -> bytes:
    """Shattered Lands' SCMD in Wake's form for a figure with WALK and FIGHT. Many figures share the script, and it
    names frames these two don't have: a shot (the figure stands instead) and a body (none, as Wake's own beasts)."""
    counts = [struct.unpack_from("<H", bank, 4)[0] for bank in (walk, fight)]
    out = bytearray(ravdress.wr_script(data, b""))
    first, size = 2 * ravdress.SLOTS, ravdress.STEP
    for at in range(first, len(out), size):
        fighting = bool(out[at + ravdress.FLAGS] & ravdress.WR_FIGHTING)
        if out[at + ravdress.FRAME] < counts[fighting]:
            continue
        step = (at - first) // size
        if step == struct.unpack_from("<H", out, 2 * FALLEN)[0]:
            struct.pack_into("<H", out, 2 * FALLEN, ravdress.WR_NONE)
            stand = first
        else:
            stand = at + size  # (a shot is the one frame, then the stance)
        out[at + ravdress.FRAME] = out[stand + ravdress.FRAME]
        out[at + ravdress.FLAGS] &= ~ravdress.WR_FIGHTING
    return ravdress.standing(bytes(out), walk, fight)


def sl_chunks(objects: gff.Chunks) -> gff.Chunks:
    """For the Loader's copy of SEGOBJEX.GFF: the jaguar. The other two are in the game."""
    made = {("BMP ", JAGUAR): isles.picture("jaguar", "base", False),
            ("BMP ", JAGUAR + 1): isles.picture("jaguar", "combat", False), ("SCMD", JAGUAR): isles.motion("jaguar", False)}
    return {} if any(key in objects for key in made) else made


def wake_chunks(objects: gff.Chunks, sl_objects: Optional[gff.Chunks] = None) -> gff.Chunks:
    """For the Loader's copy of OBJEX.GFF: the jaguar, and from SL_OBJECTS (SEGOBJEX.GFF) the wyvern and the mastyrial."""
    made = {("BMP ", JAGUAR): isles.picture("jaguar", "base", True),
            ("CBMP", JAGUAR): isles.picture("jaguar", "combat", True), ("SCMD", JAGUAR): isles.motion("jaguar", True)}
    for kind, bank in (("BMP ", "base"), ("CBMP", "combat")):
        owncolors.paired(made[kind, JAGUAR], isles.picture("jaguar", bank, False))
    for name, colours in COLOURS.items():
        theirs, number = SL_FORMS[name], WAKE_FORMS[name].picture
        try:
            walk, fight = (recoloured(sl_objects["BMP ", theirs.picture + i], colours) for i in (0, 1))
            steps = script(sl_objects["SCMD", theirs.script], walk, fight)
        except (KeyError, TypeError, ValueError, IndexError, struct.error):
            continue  # (no Shattered Lands, or other pictures there than the game's own)
        made.update({("BMP ", number): walk, ("CBMP", number): fight, ("SCMD", number): steps})
    return {} if any(key in objects for key in made) else made


def from_files(objects: gff.Chunks, sl_dir: Optional[str]) -> gff.Chunks:
    """wake_chunks from the Shattered Lands in SL_DIR (None: the jaguar alone)."""
    from . import icons
    from .files import find_file, opened, without
    try:
        with opened(find_file(sl_dir, icons.OBJECTS_FILE) or "") as f:
            theirs = gff.read_gff(f.read())
    except (OSError, TypeError, gff.GffError, struct.error) as e:
        without(e)
        theirs = None
    return wake_chunks(objects, theirs)


def forms(objects: gff.Chunks, wake: bool) -> Dict[str, Form]:
    """The forms that can be shown with OBJECTS, the Loader's copy (the fire drake is in Wake's RESOURCE.GFF)."""
    kinds: List[Tuple[str, int]] = [("BMP ", 0), ("CBMP", 0)] if wake else [("BMP ", 0), ("BMP ", 1)]
    return {name: form for name, form in (WAKE_FORMS if wake else SL_FORMS).items() if name == "fire drake" or
            ("SCMD", form.script) in objects and all((kind, form.picture + i) in objects for kind, i in kinds)}


def standing(form: Form, data: bytes, places: Dict[str, dict], wake: bool) -> Form:
    """FORM as the copy (DATA, its chunks' PLACES) draws it: the beasts that move while they stand have scripts of their
    own in Shattered Lands, and other steps to stand at in both games (idle.py). One that hovers begins, sideways, with
    the last beat of its round: the change into it has shown the ones before (shapeanim.onward)."""
    from . import idle
    number = form.script
    if not wake:
        scripts = {struct.unpack_from("<H", data, at + sprites.OJFF_SCRIPT)[0] for _, at, size in places["OJFF"].values()
                   if size >= sprites.OJFF_SCRIPT + 2 and
                   struct.unpack_from("<H", data, at + sprites.OJFF_PICTURE)[0] == form.picture}
        number = number if number in scripts or not scripts else min(scripts)
    if number not in places["SCMD"]:
        return form
    _, at, size = places["SCMD"][number]
    script = data[at:at + size]
    away, side, toward, west = struct.unpack_from(f"<{sprites.SCRIPT_SLOTS}H", script)[:32:8]
    beats, stood = idle.beats(script), form.stood
    if beats and beats[0][0] != stood[0] and form.picture in places["BMP "]:
        side = idle.turn(idle.steps(script), side)[-1]
        at, frame = places["BMP "][form.picture][1], beats[-1][0]
        stood = (frame, *beats[-1][5:7], *struct.unpack_from("<HH", data, at + struct.unpack_from("<I", data, at + 6 + 4 * frame)[0]))
    return form._replace(script=number, stood=stood, stances=(away, side, toward, west))


def _copy(folder: str, wake: bool) -> Tuple[bytes, Dict[str, dict]]:
    """The Loader's copy in FOLDER and where its pictures and scripts are, by kind."""
    from . import icons, ravager
    copy, kinds = ((ravager.OBJECTS_COPY, ("BMP ", "CBMP", "SCMD")) if wake else
                   (icons.OBJECTS_FILE, ("BMP ", "SCMD", "OJFF")))
    with open(os.path.join(folder, copy), "rb") as f:
        data = f.read()
    return data, {kind: gff.index_places(data, kind) for kind in kinds}


def scripts(folder: str, wake: bool) -> Set[int]:
    """The animation scripts in the Loader's copy in FOLDER."""
    try:
        return set(_copy(folder, wake)[1]["SCMD"])
    except (OSError, gff.GffError, struct.error):
        return set()


def script_in(folder: str, wake: bool, number: int) -> bytes:
    """The animation script NUMBER of the Loader's copy in FOLDER (b"": none there)."""
    try:
        data, places = _copy(folder, wake)
        _, at, size = places["SCMD"][number]
        return data[at:at + size]
    except (OSError, KeyError, gff.GffError, struct.error):
        return b""


def shown(folder: str, wake: bool) -> Dict[str, Form]:
    """The forms the running game can show, by the Loader's copy in FOLDER: Wake of the Ravager without Shattered Lands
    beside it has no wyvern and no mastyrial."""
    try:
        data, places = _copy(folder, wake)
        there = forms({(kind, number): b"" for kind in places for number in places[kind]}, wake)
        return {name: standing(form, data, places, wake) for name, form in there.items()}
    except (OSError, gff.GffError, struct.error):  # (no copy: the game's own)
        return {name: WAKE_FORMS[name] for name in ("fire drake",)} if wake else {
            name: SL_FORMS[name] for name in ("wyvern", "mastyrial")}
