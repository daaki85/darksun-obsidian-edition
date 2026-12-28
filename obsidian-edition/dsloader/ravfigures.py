"""Wake of the Ravager's figures redrawn in Shattered Lands' style (Codex's approved catalogue, the owner's
choice to ship it, 2026-11-27): the people, the party's figures, the creatures, the still figures in the
scenes, the Tarrasque and the three drakes, put into the Loader's copies of the sequel's files.

DATA (ravager-figures.zip, beside this module) holds every chunk the catalogue's import changes, by file:
OBJEX.GFF's pictures (BMP), combat pictures (CBMP) and scripts (SCMD); RESOURCE.GFF's Tarrasque, its
cinematic, the drakes and the Elderbrain tank; RGN03A.GFF's dining-room table (ETAB 58: the Mines3 dining room's furniture,
placed again for its smaller pictures). manifest.json names them, and the objects (OJFF) moved to another
picture (the greater elementals' own, and the people given a figure of their own) as "object, the game's
picture, the new one". The empty temple throne, Kovar’s shackles and Utella’s loom have drawing offsets for their scripted replacements.
Wall-side beds in Tyr and the Alliance, and the wall-side storage piles, retain their contact with the wall.
The rest of each file is the player's own, as the game ships it.

  * object_chunks(CHUNKS): the chunks for the Loader's OBJEX2.GFF (ravager.objects_fixed, unless SKIP is
    in its SKIP), an object moved only from the picture the game gives it;
  * resource_chunks(CHUNKS): RESOURC2.GFF's (ravager.resources_fixed);
  * region_chunks(NAME, CHUNKS): a region file's (REGIONS: ravager.write_regions writes their copies, which
    DSCLOG2 opens in their place: RGN03A.GFF is D:\\RGN03A2.GFF).

`python -m dsloader.ravfigures pack IMPORTED STOCK [SOURCE]` makes DATA from the catalogue's import
(darksun-recompiled's tools/proto/import_catalogue.py, run on the stock files: IMPORTED its OUT_DIR, STOCK
the game's folder). It also lowers reviewed furnishings from the stock file.
One correction to the catalogue's chunks: Notaku's combat drawings (CBMP 2409, Shattered
Lands' picture 385, whose background is colour 0 there) have their background, the colour round each drawing's
edge, made clear (CLEAR_EDGE): in the sequel it was drawn, a box round him as he fought."""
import collections
import hashlib
import io
import json
import os
import struct
import zipfile
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

from . import gff

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ravager-figures.zip")
SKIP = "figures"  # (ravager's SKIP name: the copies without them, RAV_SKIP's control)
MANIFEST = "manifest.json"
FILES = ("OBJEX.GFF", "RESOURCE.GFF", "RGN03A.GFF")  # Files with imported catalogue chunks.
REGIONS = {"RGN001.GFF": "RGN0012.GFF", "RGN033.GFF": "RGN0332.GFF", "RGN03A.GFF": "RGN03A2.GFF",
           "RGN038.GFF": "RGN0382.GFF", "RGN03D.GFF": "RGN03D2.GFF", "RGN03E.GFF": "RGN03E2.GFF"}
PICTURE = 12  # (OJFF: the object's picture's number, a word)
KINDS = ("BMP ", "CBMP", "SCMD", "ETAB")  # (the chunks DATA may hold)
CLEAR_EDGE = (("CBMP", 2409),)  # (pack: a drawing's background made clear, see above)
# The catalogue drew two green things in Tyr's olive (72-78), which other areas make magenta, white or grey:
# Magnolia's trousers (2460, given her daggers and these colours by npcgear) and the moss of the Greater
# Earth Elemental, which a cleric summons in any area. The nearest greens no area changes.
OLIVE = {72: 239, 73: 113, 74: 113, 75: 114, 76: 114, 77: 115, 78: 230}
MOSSY = (("BMP ", 3954), ("CBMP", 3954))
KEEPER_OBJECT, KEEPER_PICTURE, KEEPER_ANCHOR = 150, 2778, (9, 32)  # (Tyr's tavernkeeper and his drawing offset)
KEEPER_DROP = 12  # (rows the redrawn tavernkeeper is drawn lower: his legs behind his table)

# Stock shelves reviewed at every placement (reports/ravager-furniture/README.md).
SHELVES = (1137, 1140, 1170, 1171, 1172, 1334, 2628, 2629, 2631, 2674,
           2675, 2676, 2979, 2980, 2981, 2982, 3356, 3414, 3416)

# Keep the Cloud pottery visible behind the cloud bank, and the small rims and lids above the Tyr wall.
SHALLOW_STORAGE = (1014, 1015, 1016, 3172, 3173, 3174, 3558)
DAMAGED_CRATES = (3795, 3796, 3797, 3798)
# The foreground wall also hides the front row of broken crates at full Tyr scale.
FURNITURE_SCALES = dict.fromkeys(SHALLOW_STORAGE + DAMAGED_CRATES, 0.82)
FURNITURE_SCALES[2217] = 39 / 54  # Match the occupied patient cot on the same floor line.
STORAGE = (532, 533, 1135, 2220, 2221, 2222, 2223, 2225, 2354, 2356,
           2769, 2770, 3364) + SHALLOW_STORAGE
TABLES = (515, 517, 2050, 2585, 2589, 2625, 2626, 2627,
          2703, 2793, 3247, 3248, 3249, 3503, 3504, 3505, 3525, 3695, 3698, 3824, 3825, 3828, 3830, 3871)
SEATING_AND_BEDS = (522, 523, 541, 543, 544, 545, 546, 626, 627, 632, 633, 634, 635, 789, 2217, 2218,
                    2590, 2591, 2622, 2704, 2789, 2790, 2824, 2840, 3078, 3246, 3276, 3442, 3443, 3627, 3628,
                    3629, 3699, 3793, 3826, 3829, 3835, 3836, 3870)
OPENABLE = (631, 1112, 1113, 1136, 2825, 3250)  # Two stored states, each with its original SCMD.
FURNITURE = SHELVES + STORAGE + TABLES + SEATING_AND_BEDS + OPENABLE

# Parts of buildings and of Kalak's statue that the import took for furniture and made lower: the game's own again. Each
# meets another picture or the wall's own drawing (doorsteps, a chimney's foot, a window's flower box, the two stairs at
# Tyr's west wall, the middle of the statue), so the ground showed through the statue and the stairs.
BUILDING_PARTS = (243, 252, 255, 327, 341, 2899, 2923, 2924, 2925, 2926)

# Only these bottom rows take the Tyr scale. Keep cushion faces, brazier smoke and the tips of the polearms intact.
BASE_ROWS = {628: 14, 629: 11, 630: 11, 1342: 9, 2166: 16, 2167: 16, 2630: 22, 2697: 9, 2698: 9, 2699: 9, 2732: 22, 2733: 22,
             2763: 14, 2767: 14, 2796: 43,
             3485: 18, 3486: 18}

# Each assembly uses the same floor line for the pictures and their attached pieces.
# The four placement fields are stock object, x, y and the new y. Other placements
# of the same object (especially vase 9606) keep their own coordinates.
ASSEMBLIES = (
    ("RGN001.GFF", tuple(range(567, 582)), (
        # Leave the backs of the three rear chairs visible above the full-size place settings.
        (9026, 1897, 121, 127), (9022, 1234, 177, 183), (9026, 1166, 133, 138),
        (9046, 1706, 132, 142), (9027, 1723, 148, 153), (9026, 1245, 90, 100),
        (9038, 1225, 118, 119), (9038, 1265, 118, 119), (9044, 537, 180, 187),
        (9044, 536, 195, 197), (9038, 587, 196, 197), (9026, 646, 168, 179),
        (9038, 623, 194, 196), (9038, 674, 195, 196),
    )),
    ("RGN033.GFF", (532, 533, 455), (
        (9508, 677, 1269, 1276), (9646, 566, 1289, 1296),
        (9646, 551, 1303, 1305), (9642, 552, 1278, 1289),
    )),
    ("RGN033.GFF", (2224, 2226), (
        (9645, 606, 1281, 1291), (9606, 599, 1261, 1278),
    )),
    ("RGN033.GFF", (3072,), ((9586, 1761, 1124, 1135),)),
    ("RGN033.GFF", (3792,), ((9586, 1727, 783, 794),)),
    ("RGN033.GFF", DAMAGED_CRATES, (
        (9491, 1683, 244, 248), (9494, 1686, 261, 263),
        (9495, 1629, 1284, 1294), (9491, 1639, 1313, 1317), (9637, 1625, 1254, 1269),
    )),
    ("RGN038.GFF", (2220, 533), ((9966, 698, 159, 166),)),
    ("RGN03A.GFF", (2785, 2786), ((10347, 223, 737, 747),)),
    ("RGN03D.GFF", (532, 533), ((10650, 1200, 1392, 1400),)),
    # The silver seat sits at a different depth behind each table (33 and 43 rows).
    ("RGN03D.GFF", (2621, 2623), ((10594, 832, 100, 111),)),
    ("RGN03E.GFF", (2621, 2623), ((10796, 1703, 1059, 1074),)),
    (None, (2794, 2795), ()),  # Weapons cross the join in both the Yuan-ti tunnels and Mines 3.
)


class FigureError(Exception):
    pass


def _name(kind: str, number: int) -> str:
    return f"{kind.replace(' ', '_')}-{number}"


def _key(name: str) -> Tuple[str, int]:
    kind, number = name.rsplit("-", 1)
    return kind.replace("_", " ").ljust(4), int(number)


_loaded: Optional[dict] = None


def load(path: str = DATA) -> dict:
    """{"files": {FILE: {key: chunk}}, "added": {FILE: keys the game's file lacks}, "objects": [(object, old
    picture, new picture)], "source": str, "placements": {region: [[object, x, y, new_y], ...]}}."""
    global _loaded
    if _loaded is not None and path == DATA:
        return _loaded
    try:
        with zipfile.ZipFile(path) as z:
            man = json.loads(z.read(MANIFEST))
            files = {f: {_key(n): z.read(f"{f}/{n}") for n in names} for f, names in man["files"].items()}
    except (OSError, KeyError, ValueError, zipfile.BadZipFile) as e:
        raise FigureError(f"{os.path.basename(path)}: {e}")
    added = {f: {_key(n) for n in names} for f, names in man.get("added", {}).items()}
    out = {"files": files, "added": added, "objects": [tuple(o) for o in man["objects"]], "source": man.get("source", ""),
           "placements": man.get("placements", {})}
    if path == DATA:
        _loaded = out
    return out


def _for(name: str, chunks: gff.Chunks, data: dict) -> gff.Chunks:
    """DATA's chunks for the file NAME, none unless CHUNKS (the game's file) has every one DATA replaces:
    another release's, or a file not the game's, is left as it is."""
    got = data["files"].get(name, {})
    added = data["added"].get(name, set())
    if any(k not in chunks for k in got if k not in added):
        return {}
    return dict(got)


class OffsetMend(NamedTuple):
    """An object whose drawing offset (OJFF +2, +4) goes from ANCHOR to TO once its picture is the mod's: the
    game's record (its picture PICTURE, its offset ANCHOR) and ART(chunks, out), what the import made of the
    picture, say so (else, or if the object is moved by DATA, it is left)."""
    obj: int
    picture: int
    anchor: Tuple[int, int]
    to: Tuple[int, int]
    art: Callable[[gff.Chunks, gff.Chunks], bool]


def _still(picture: int) -> Callable[[gff.Chunks, gff.Chunks], bool]:
    """No script for PICTURE in the game's file or the import's (a script places its own frames)."""
    return lambda chunks, out: ("SCMD", picture) not in chunks and ("SCMD", picture) not in out


def _made_as(picture: int, make: Callable[[gff.Chunks, gff.Chunks], Optional[bytes]]):
    """PICTURE in the import, and the drawing MAKE(chunks, out) gives (the art the offset was measured on)."""
    return lambda chunks, out: ("BMP ", picture) in out and out[("BMP ", picture)] == make(chunks, out)


def _digest(picture: int, digest: str):
    """PICTURE in the import the approved drawing (its packed bytes' SHA-256)."""
    return lambda chunks, out: hashlib.sha256(out.get(("BMP ", picture), b"")).hexdigest() == digest


def _all(*tests):
    return lambda chunks, out: all(t(chunks, out) for t in tests)


def _risen(obj: int, picture: int, anchor: Tuple[int, int], rise: int, digest: str) -> OffsetMend:
    """Wall-side art kept in its drawing order: its offset's y RISE more, the approved DIGEST's drawing."""
    return OffsetMend(obj, picture, anchor, (anchor[0], anchor[1] + rise),
                      _all(_still(picture), _digest(picture, digest)))


# Each group's objects are moved together or not at all (both pieces of the Tyr bed).
# - GPL 256 replaces seated Tantris with the empty throne from Limbo at the tile centre. His floor point is
#   eight pixels northwest of that centre. His frame anchor is (29, 50).
# - Tyr's tavernkeeper (object 150, picture 2778, his one placement, at (1768, 1047)) stands behind his table
#   (1778, 1068). The stock figure was tall and the table hid his legs; the redrawn one is Shattered Lands'
#   size and stood clear of it. His offset's y less KEEPER_DROP draws him that much lower, his place (and so
#   his depth: the table is still drawn over him) as it was (the owner's ask, 2026-11-29). A region the game
#   has loaded keeps the offset it took: a save made in Tyr shows him as before. (His picture has a script.)
# - Releasing Kovar replaces object 191 at (224, 1119) with the shackles at the centre of his tile,
#   (232, 1112): the wall plates kept at their old position.
# - The artisan stands at (82, 164). GPL 58 places her empty loom at the tile centre (88, 168).
# - Wall-side beds in Tyr and the Alliance, and the wall-side storage piles: their original drawing order.
JAR_PILE_DIGEST = "072f408f7c03d584ea2d0ca8f374da4cc0f3c2e3bb4b9abdd644137febe7a956"
OFFSET_MENDS: Tuple[Tuple[OffsetMend, ...], ...] = (
    (OffsetMend(3530, 789, (0, 0), (37, 58),
                _all(_still(789), _made_as(789, lambda c, o: lowered_furniture(c[("BMP ", 789)])
                                           if ("BMP ", 789) in c else None))),),
    (OffsetMend(KEEPER_OBJECT, KEEPER_PICTURE, KEEPER_ANCHOR, (KEEPER_ANCHOR[0], KEEPER_ANCHOR[1] - KEEPER_DROP),
                lambda c, o: ("BMP ", KEEPER_PICTURE) in o),),
    (OffsetMend(1017, 3542, (31, 52), (39, 45),
                _all(_still(3542), lambda c, o: ("BMP ", 1617) in o and ("BMP ", 3542) in c
                     and ("BMP ", 3542) not in o)),),
    (OffsetMend(3249, 2465, (14, 54), (26, 59), _all(_still(2465), _made_as(2465, lambda c, o: _empty_loom(c, o)))),),
    (_risen(9247, 524, (19, 45), 23, "5f728689b3362473350542256b83a8f0bce18ea245c245696deb22b1fbda140a"),
     _risen(9259, 525, (19, 28), 23, "3aad649e28807abe9c74ba779050ce82be758d9c2ac5b2ea99b9254a3f878e29")),
    (_risen(9589, 3793, (20, 6), 19, "a18e11ac9dd2878518643f67ff469e79469a21f0480f269dcafed91d8cf6f4f7"),),
    (_risen(11864, 3554, (29, 35), 13, JAR_PILE_DIGEST),),
    (_risen(9640, 3554, (29, 35), 13, JAR_PILE_DIGEST),),
)


def _offsets_mended(group: Tuple[OffsetMend, ...], chunks: gff.Chunks, out: gff.Chunks) -> gff.Chunks:
    """GROUP's records (from CHUNKS, the copy's so far) with their new offsets: all of them, or none if one
    isn't the game's (moved by DATA, another picture or offset) or its art isn't the mod's (OUT so far)."""
    mended = {}
    for m in group:
        key = ("OJFF", m.obj)
        record = chunks.get(key, b"")
        if (key in out or len(record) < PICTURE + 2 or struct.unpack_from("<H", record, PICTURE)[0] != m.picture
                or struct.unpack_from("<hh", record, 2) != m.anchor or not m.art(chunks, out)):
            return {}
        rec = bytearray(record)
        struct.pack_into("<hh", rec, 2, *m.to)
        mended[key] = bytes(rec)
    return mended


# OBJEX 648, shared by both rest objects. Keep the stock foot line and script offsets.
CAMPFIRE_SHA256 = "c8c32e59f38ddf4b5327fd006d1d343fc614cad582df48b549c6763366caba01"


def _rest_fire(chunk: bytes) -> bytes:
    """Rebuild the stone courses at Shattered Lands 158's pitch. The flame stands upright."""
    from . import art, sequelicons

    stone = sequelicons.decode(chunk, 0)
    # Pick the crown, lit face and shadow rows of the individual stones.
    courses = (0, 2, 3, 5, 6, 8, 10, 11, 13, 15, 17, 19, 20, 22, 24, 25, 27, 28, 29, 30, 31, 33, 34)
    cold = [[None] * 40 for _ in range(12)] + [stone[y][:] for y in courses]
    colours = dict(zip("#sdbrhROay", (254, 231, 223, 220, 217, 214, 178, 16, 19, 20)))

    def paint(rows, x, y, pattern):
        for dy, line in enumerate(pattern):
            for dx, pixel in enumerate(line):
                if pixel != ".":
                    rows[y + dy][x + dx] = colours[pixel]

    paint(cold, 12, 18, (
        "..###sd#####...",
        ".#hrd#bd###rb##",
        "#sdhrd#bd#rhdss#",
        "#bd#dhrdbrbd#db#",
        "#hrbd#rhrd#brhd#",
        "#ddbrhrddrhrdds#",
        ".#brhd#bd#drbd#",
        "..#dd##sd#####",
        ".....####",
    ))
    hot = [row[:] for row in cold]
    paint(hot, 12, 9, (
        ".........a",
        "........O",
        ".....R..O",
        ".....O..aO...R",
        ".....aO.Oa...O",
        "...R.OaOOaO.O",
        "...O.OaaOya.O..a",
        ".O..OOyaayaOO.R",
        ".aO.OayaayaaO.O",
        "..OaOayaayyaOO",
        "..OaaayyyyyaaO",
        "...OayyyyyyaaR",
        "..ROaayyyyaaO.R",
        ".a..ROaaaOOR.a",
        "...R..ORR..O",
        "......a..R",
    ))
    return art.plnr_frames([cold, hot])


# Only replace the original Volcano floor art. The disc needs all four stock pieces.
_VOLCANO_HASHES = {
    1298: "7cca8ae9969deea5c5bddf20ebfc323dd3824fe0e98b8920ef7890edeb293957",
    1299: "a5dde3ccb7ab7c26b9fd6331d1778eaff04f71398d419b5dff4e209d61a80a8a",
    1300: "0dd6cfa3a5ef9d998f862f3170a062469f50e8d9d3760a0da81176be962f00f7",
    1301: "577b6b8b323119ab6050898b184dd7f68690293e3bf1482ca9195b1e89cc78c3",
    1341: "e37e2bb8957b72ad3d51ba1af3277a7cc58e30b2b38f6db0a9695443fe6ca179",
    2619: "e9467ab44c57de96b1870e584e5fb3957ac575a8a9630aff59512e67e79f7319",
    2620: "fcfdb9049f01a39fbe80e4b332b9e681ea2d9cb06e1ee667f0980b62a627f5d2",
    2634: "04413614eb1be37f63183077a165090e600b26a0cda899379ede1b07e592ab2a",
}


def _volcano_floor(chunks: gff.Chunks, out: gff.Chunks) -> None:
    """Project circular floor art at 18:32 while retaining canvas sizes and map centres."""
    from . import art, sequelicons

    stock = {pic for pic, digest in _VOLCANO_HASHES.items()
             if ("BMP ", pic) not in out and
             hashlib.sha256(chunks.get(("BMP ", pic), b"")).hexdigest() == digest}

    def project(rows, depth, start, engraved=False):
        height, width = len(rows), len(rows[0])
        result = [[None] * width for _ in rows]
        for y in range(depth):
            source = round(y * (height - 1) / (depth - 1))
            result[start + y] = rows[source][:]
        if engraved:
            # Carry thin blue inlays and incised lines across omitted scanlines.
            for y, row in enumerate(rows):
                dest = result[start + round(y * (depth - 1) / (height - 1))]
                for x, colour in enumerate(row):
                    if (colour in (1, 2, 3, 4, 5, 128, 133, 145, 146, 147, 148, 149, 150, 151)
                            or (colour in (218, 219) and dest[x] in (59, 60, 212, 213))):
                        dest[x] = colour
        return result

    for pic in stock.intersection((1341, 2619, 2620, 2634)):
        key = ("BMP ", pic)
        rows = sequelicons.decode(chunks[key], 0)
        depth = 32 if pic == 2634 else 28
        out[key] = art.plnr_frames([project(rows, depth, (len(rows) - depth) // 2)])

    disc = (1298, 1299, 1300, 1301)
    if stock.issuperset(disc):
        # The join is at (59, 48) in a 119 x 99 mosaic. Keep both seam rows.
        parts = [sequelicons.decode(chunks["BMP ", pic], 0) for pic in disc]
        for left in (0, 2):
            band = [a + b for a, b in zip(parts[left], parts[left + 1])]
            depth, start = (33, 15) if left == 0 else (34, 0)
            band = project(band, depth, start, engraved=True)
            out["BMP ", disc[left]] = art.plnr_frames([[row[:59] for row in band]])
            out["BMP ", disc[left + 1]] = art.plnr_frames([[row[59:] for row in band]])


def _recoloured(chunk: bytes, colours: Dict[int, int]) -> bytes:
    """CHUNK's pictures with each palette number in COLOURS changed for its new one."""
    from . import art, sprites
    return sprites.encode_frames([[[colours.get(c, c) for c in row] for row in art.decode_frame(chunk, i)[2]]
                                  for i in range(struct.unpack_from("<H", chunk, 4)[0])])


def object_chunks(chunks: gff.Chunks, data: Optional[dict] = None) -> gff.Chunks:
    """The chunks DATA gives OBJEX.GFF's copy: its pictures, and each moved object's record (from CHUNKS,
    the copy's so far) pointing at its new picture, if the game gives it the old one (else left); none
    for a file without the pictures DATA replaces (_for)."""
    data = data or load()
    out = _for("OBJEX.GFF", chunks, data)
    if not out:
        return {}
    for picture in BUILDING_PARTS:
        out.pop(("BMP ", picture), None)
    out.update({key: _recoloured(out[key], OLIVE) for key in MOSSY if key in out})
    _volcano_floor(chunks, out)
    fire = ("BMP ", 648)
    if fire not in out and hashlib.sha256(chunks.get(fire, b"")).hexdigest() == CAMPFIRE_SHA256:
        out[fire] = _rest_fire(chunks[fire])
    for obj, old, new in data["objects"]:
        rec = chunks.get(("OJFF", obj))
        if rec is None or len(rec) < PICTURE + 2:
            continue
        cur, = struct.unpack_from("<H", rec, PICTURE)
        if cur == old:
            rec = bytearray(rec)
            struct.pack_into("<H", rec, PICTURE, new)
            out[("OJFF", obj)] = bytes(rec)
    for group in OFFSET_MENDS:
        out.update(_offsets_mended(group, chunks, out))
    return out


def resource_chunks(chunks: gff.Chunks, data: Optional[dict] = None) -> gff.Chunks:
    """The chunks DATA gives RESOURCE.GFF's copy (the Tarrasque, its cinematic, the drakes and the Elderbrain encounter): _for's."""
    return _for("RESOURCE.GFF", chunks, data or load())


def region_chunks(name: str, chunks: gff.Chunks, data: Optional[dict] = None) -> gff.Chunks:
    """Merge placement edits with the catalogue scene, or the player's ETAB where it supplies none."""
    name = name.upper()
    data = data or load()
    out = _for(name, chunks, data)
    moves = data.get("placements", {}).get(name)
    if not moves:
        return out
    key = ("ETAB", int(name[3:6], 16))
    original = out.get(key, chunks.get(key))
    if original is None or len(original) % 8:
        return out
    targets = {(obj, x, y): new_y for obj, x, y, new_y in moves}
    table = bytearray(original)
    for index, (x, y, height, flags, obj) in enumerate(struct.iter_unpack("<HHBBh", original)):
        new_y = targets.get((obj, x, y))
        if new_y is not None and height == 0:
            struct.pack_into("<H", table, index * 8 + 2, new_y)
    if table != original:
        out[key] = bytes(table)
    return out


# --- making DATA (not at play: from the catalogue's import) ---

def _frames(chunk: bytes) -> List[bytes]:
    n, = struct.unpack_from("<H", chunk, 4)
    offs = list(struct.unpack_from(f"<{n}I", chunk, 6)) + [len(chunk)]
    return [chunk[offs[i]:offs[i + 1]] for i in range(n)]


def cleared_edges(chunk: bytes) -> bytes:
    """CHUNK (a picture, run-length frames) with each frame's background clear: the colour of most of its
    edge's pixels, wherever it reaches from the edge."""
    from . import art, sprites
    frames = []
    for i in range(struct.unpack_from("<H", chunk, 4)[0]):
        w, h, rows = art.decode_frame(chunk, i)
        edge = [rows[y][x] for x in range(w) for y in (0, h - 1)] + [rows[y][x] for y in range(h) for x in (0, w - 1)]
        bg, n = collections.Counter(edge).most_common(1)[0]
        if bg is not None and n * 2 > len(edge):
            todo = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
            while todo:
                x, y = todo.pop()
                if 0 <= x < w and 0 <= y < h and rows[y][x] == bg:
                    rows[y][x] = None
                    todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        frames.append(rows)
    return sprites.encode_frames(frames)


def lowered_furniture(chunk: bytes, base_rows: Optional[int] = None, scale: float = 0.66) -> bytes:
    """Scale the base toward its floor line. Any artwork above BASE_ROWS moves down intact."""
    from . import sequelicons, sprites
    frames = []
    for index in range(struct.unpack_from("<H", chunk, 4)[0]):
        rows = sequelicons.decode(chunk, index)
        height = len(rows)
        clear = [None] * len(rows[0])
        depth = height if base_rows is None else min(base_rows, height)
        base = []
        for distance in range(depth):
            offset = int(distance / scale + 0.5)
            if offset >= depth:
                break
            base.append(rows[height - 1 - offset])
        frames.append([clear] * (depth - len(base)) + rows[:height - depth] + base[::-1])
    return sprites.encode_frames(frames)


# Each entry gives the stock frame height and the rows of bare wood or space to remove.
# Keep the vessels, the edge of each board, and the original floor-contact row.
SHELF_SPACING = {
    1140: (50, (14, 15, 16, 17, 31, 32, 33, 48)),
    2979: (58, (10, 12, 13, 14, 31, 32, 53, 55, 56)),
    2980: (57, (19, 21, 22, 23, 24, 25, 34, 35, 37, 38, 54, 55)),
    2981: (51, (11, 12, 13, 15, 16, 28, 29, 31, 32, 33, 34, 45, 46, 48, 49)),
    2982: (62, (17, 18, 19, 20, 31, 33, 34, 35, 36, 57, 59, 60)),
}


def _lower_stocked_shelf(chunk: bytes, picture: int) -> bytes:
    """Shorten the spaces between boards while retaining the goods painted onto each tier."""
    from . import sequelicons, sprites
    height, omit = SHELF_SPACING[picture]
    if struct.unpack_from("<H", chunk, 4)[0] != 1:
        return chunk
    rows = sequelicons.decode(chunk)
    if (len(rows), len(rows[0])) != (height, 64):
        return chunk
    tiers = [row for y, row in enumerate(rows) if y not in omit]
    return sprites.encode_frames([[[None] * 64] * len(omit) + tiers])


def _lower_set_tables(old: gff.Chunks, new: gff.Chunks) -> None:
    """Set the bowls, goblets and platter on the lowered round tabletop at their original size."""
    from . import sequelicons, sprites
    empty = ("BMP ", 2625)
    if empty not in old or ("SCMD", 2625) in new:
        return
    bare = sequelicons.decode(old[empty])
    if (len(bare), len(bare[0])) != (51, 50):
        return
    # The loaded drawing has one extra row above the empty table and the same floor row.
    original = [[None] * 50] + bare
    lowered = [[None] * 50] + sequelicons.decode(lowered_furniture(old[empty]))
    for picture in (1321, 2624):
        key = ("BMP ", picture)
        if key not in old or new.get(key) != old[key] or ("SCMD", picture) in new:
            continue
        if struct.unpack_from("<H", old[key], 4)[0] != 1:
            continue
        stocked = sequelicons.decode(old[key])
        if (len(stocked), len(stocked[0])) != (52, 50):
            continue
        rows = [r.copy() for r in lowered]
        # Compare against the bare wood to recover each setting's outline. Back to front
        # keeps the platter and its foreground goblet together where their edges touch.
        for left, top, right, bottom in ((19, 0, 41, 11), (24, 13, 45, 34), (9, 25, 22, 36)):
            drop = round((52 - bottom) * 0.34)
            for y in range(top, bottom):
                for x in range(left, right):
                    if stocked[y][x] != original[y][x]:
                        rows[y + drop][x] = stocked[y][x]
        new[key] = sprites.encode_frames([rows])


# Empty tabletop, its horizontal inset, stock size, and settings to lift off the wood.
# Coordinates are half-open. Touching pieces on each laden table move together.
FOREST_SETTINGS = {
    567: (571, 11, (56, 36), ((18, 0, 27, 8, 6), (29, 3, 41, 13, 6),
                              (20, 15, 29, 23, 6), (30, 14, 41, 25, 6))),
    568: (571, 11, (56, 39), ((26, 0, 39, 13, 6), (18, 8, 27, 15, 6),
                              (13, 15, 24, 25, 6), (27, 13, 42, 26, 6))),
    569: (571, 0, (34, 36), ((21, 0, 32, 9, 9), (4, 10, 14, 17, 6))),
    570: (571, 0, (34, 35), ((12, 5, 23, 14, 7),)),
    572: (574, 0, (15, 14), ((3, 0, 13, 7, 2),)),
    573: (574, 0, (15, 16), ((1, 0, 10, 10, 2),)),
}


def _lower_forest_table(old: gff.Chunks, picture: int) -> bytes:
    """Lower the wood with its fitted benches, then put each setting back at its original size."""
    from . import sequelicons, sprites
    chunk = old["BMP ", picture]
    empty, inset, size, settings = FOREST_SETTINGS[picture]
    stocked = sequelicons.decode(chunk)
    bare = sequelicons.decode(old["BMP ", empty])
    if (len(stocked[0]), len(stocked)) != size:
        return chunk
    top = len(stocked) - len(bare)
    if top < 0 or len(bare[0]) + 2 * inset != size[0]:
        return chunk
    wood = [row.copy() for row in stocked]
    pieces = []
    for left, first, right, end, drop in settings:
        for y in range(first, end):
            for x in range(left, right):
                grain = bare[y - top][x - inset] if y >= top else None
                if stocked[y][x] != grain:
                    wood[y][x] = grain
                    pieces.append((y + drop, x, stocked[y][x]))
    rows = sequelicons.decode(lowered_furniture(sprites.encode_frames([wood])))
    for y, x, colour in pieces:
        rows[y][x] = colour
    return sprites.encode_frames([rows])


def _lower_mine_worktables(old: gff.Chunks, new: gff.Chunks) -> None:
    """Shorten the bases under the laboratory tops. A catalogue redraw owns the entire pair."""
    from . import sequelicons, sprites
    for left, right in ((3766, 3767), (3770, 3771), (3772, 3773), (3774, 3775)):
        keys = (("BMP ", left), ("BMP ", right))
        if any(k not in old or new.get(k) != old[k] or ("SCMD", k[1]) in new
               or struct.unpack_from("<H", old[k], 4)[0] != 1 for k in keys):
            continue
        if left == 3766:
            # The rear piece ends one row before the front piece begins in the room.
            rear, front = (sequelicons.decode(old[k]) for k in keys)
            if (len(rear), len(front), len(rear[0]), len(front[0])) != (48, 38, 31, 31):
                continue
            joined = sprites.encode_frames([rear + front])
            rows = sequelicons.decode(lowered_furniture(joined, base_rows=16))
            new[keys[0]] = sprites.encode_frames([rows[:len(rear)]])
            new[keys[1]] = sprites.encode_frames([rows[len(rear):]])
        else:
            # Side-by-side pieces share a floor row. The lowest bottle ends above the base.
            for key in keys:
                new[key] = lowered_furniture(old[key], base_rows=16)


def _empty_loom(stock: gff.Chunks, artwork: gff.Chunks) -> Optional[bytes]:
    """Fit the bare loom to the approved Utella drawing, keeping the cloth behind her hands."""
    from . import sequelicons, sprites
    bare = stock.get(("BMP ", 2465), b"")
    occupied = artwork.get(("BMP ", 2572), b"")
    script = ("SCMD", 2572)
    if (hashlib.sha256(artwork.get(script, stock.get(script, b""))).hexdigest() != "88b6eef78a90dc3f267b6ec68f9eb6fa984f596e4e27b4d46092aaa756a70dfc"
            or hashlib.sha256(bare).hexdigest() != "f82792d83c5ff5add0c67c35482ab983cb9f32cd8a465747767dcb1e811d174e"
            or hashlib.sha256(occupied).hexdigest() != "f20cc7825106e637d689538383066df90fa8d6c8ada94a7795d748cd198f7daf"):
        return None
    # In the 38-by-55 occupied frame the stock empty loom faces the other way, inset three pixels.
    aligned = [[None] * 3 + row[::-1] for row in sequelicons.decode(bare)]
    drawn = sequelicons.decode(occupied)
    result = [[None] * 38 for _ in range(55)]
    for y in range(45):
        source = aligned[(2 * y + 1) * 55 // 90]
        for x in range(31):
            result[10 + y][3 + x] = source[(2 * x + 1) * 38 // 62]
        # Beyond Utella's hand the approved cloth, post and foot are visible in both poses.
        result[10 + y][21:] = drawn[10 + y][21:]
    return sprites.encode_frames([result])


def _lower_forest_sickbeds(old: gff.Chunks, new: gff.Chunks) -> None:
    """Match the empty bed to Cleave's lowered bed and carry Snaggle's redrawn blanket with it."""
    import hashlib
    from . import sequelicons, sprites
    empty, occupied = ("BMP ", 2574), ("BMP ", 2573)
    cleave = ("BMP ", 649)
    if empty not in old or new.get(empty) != old[empty] or occupied not in new or cleave not in new:
        return
    if any(("SCMD", picture) in new for picture in (649, 2573, 2574)):
        return
    # The catalogue's Snaggle is painted on the stock empty frame. A different redraw owns its bed.
    if hashlib.sha256(new[occupied]).hexdigest() != "ed981b7a1945a9e9a9b19fcd7f6fcfb04f55ad5fc405acda13fbf06ef446a75e":
        return
    bare = sequelicons.decode(old[empty])
    drawn = sequelicons.decode(new[occupied])
    if len(bare) != 36 or len(bare[0]) != 32 or drawn[-6:] != bare[-6:]:
        return
    lowered = lowered_furniture(old[empty])
    rows = sequelicons.decode(lowered)
    cleave_rows = sequelicons.decode(new[cleave])
    if len(cleave_rows) != len(rows) or any(a[:5] != b[:5] or a[-5:] != b[-5:] for a, b in zip(cleave_rows, rows)):
        return
    for y, row in enumerate(drawn):
        for x, pixel in enumerate(row):
            if pixel != bare[y][x]:
                rows[y + 6][x] = pixel
    new[empty] = lowered
    new[occupied] = sprites.encode_frames([rows])


def _lower_split_bed(old: gff.Chunks, new: gff.Chunks, head_id: int, foot_id: int, foot_height: int) -> None:
    """Resample the assembled bed, then split it back across the two stock drawing areas."""
    from . import sequelicons, sprites
    head, foot = ("BMP ", head_id), ("BMP ", foot_id)
    for key in (head, foot):
        if key not in old or key not in new or ("SCMD", key[1]) in new:
            return
        if struct.unpack_from("<H", old[key], 4)[0] != 1:
            return
        if new[key] not in (old[key], lowered_furniture(old[key])):
            return  # Preserve a different catalogue redraw.
    top = sequelicons.decode(old[head])
    bottom = sequelicons.decode(old[foot])
    # Both bed variants have the same 68-row outline. Their feet overlap seven or five rows.
    if (len(top), len(bottom), len(top[0]), len(bottom[0])) != (46, foot_height, 40, 40):
        return
    overlap = len(top) + len(bottom) - 68
    shared = [[front if front is not None else back for back, front in zip(upper, lower)]
              for upper, lower in zip(top[-overlap:], bottom[:overlap])]
    joined = top[:-overlap] + shared + bottom[overlap:]
    scaled = sequelicons.decode(lowered_furniture(sprites.encode_frames([joined])))
    new[head] = sprites.encode_frames([scaled[:len(top)]])
    clear = [None] * len(bottom[0])
    new[foot] = sprites.encode_frames([[clear] * overlap + scaled[len(top):]])


def _repair_market_joins(old: gff.Chunks, new: gff.Chunks) -> None:
    """Refit the stock market assemblies when the import contains the earlier standalone squash."""
    from . import sequelicons, sprites

    # Each front starts immediately under the last row of its fixed canopy. The
    # yellow stall's separate pole shares the same first row as the pottery.
    groups = (
        ((2579, 2580, 2581, 2582, 2583, 2584), (2581,), ()),
        ((1, 2, 3, 5), (1, 2), ()),
        ((2349, 2350, 2352), (2352,), (2352,)),
        ((2357, 2358, 2359, 2360), (2359, 2360), (2359, 2360)),
        ((2363, 2364, 2365, 2366), (2365,), (2365, 2366)),
        ((2361, 2362), (2361,), ()),
    )
    for pictures, imported_squash, fronts in groups:
        keys = [("BMP ", pic) for pic in pictures]
        if any(k not in old or k not in new or ("SCMD", k[1]) in new
               or struct.unpack_from("<H", old[k], 4)[0] != 1 for k in keys):
            continue
        finished = {k: old[k] for k in keys}
        previous = {k: lowered_furniture(old[k]) if k[1] in imported_squash else old[k] for k in keys}
        for pic in fronts:
            key = ("BMP ", pic)
            rows = sequelicons.decode(old[key])
            if pic in (2359, 2360):
                # The blue counter starts on row 21. Extend its posts through four
                # more rows of open space and take those rows out of the boards.
                # Both the cloth fringe and the three post feet stay planted.
                if len(rows) == 46:
                    front = rows[:21] + rows[17:21] + [row for y, row in enumerate(rows[21:], 21)
                                                        if y not in (23, 25, 27, 30)]
                    finished[key] = sprites.encode_frames([front])
                continue
            height = len(rows)
            # Sample from the canopy seam towards the floor, keeping both end rows.
            depth = max(1, round(height * 0.82))
            front = [rows[round(y * (height - 1) / max(1, depth - 1))] for y in range(depth)]
            finished[key] = sprites.encode_frames([front + [[None] * len(rows[0])] * (height - depth)])
        if pictures == (2361, 2362):
            key = ("BMP ", 2362)
            rows = sequelicons.decode(old[key])
            # The narrow rim ends eight rows above its neighbour's floor in all four rooms.
            padded = rows + [[None] * len(rows[0])] * 8
            finished[key] = lowered_furniture(sprites.encode_frames([padded]))
            finished["BMP ", 2361] = previous["BMP ", 2361]
        if all(new[k] in (old[k], previous[k], finished[k]) for k in keys):
            new.update(finished)


def pack(imported: str, stock: str, dest: str = DATA, source: str = "") -> dict:
    """DATA from the catalogue's import (IMPORTED: its OUT_DIR) against the game's own files (STOCK): every
    chunk of KINDS that differs, and the objects moved. Returns the counts."""
    files: Dict[str, Dict[str, bytes]] = {}
    added: Dict[str, List[str]] = {}
    objects = []
    placements = {}
    if not os.path.isdir(imported):  # (a mistyped folder: the archive kept as it is, Codex's #889)
        raise FigureError(f"{imported}: no such folder (the archive left as it was)")
    read = 0
    for f in FILES:
        try:
            with open(os.path.join(imported, f), "rb") as h:
                new = gff.read_gff(h.read())
        except FileNotFoundError:
            continue  # (a file the import didn't touch)
        except OSError as e:  # (one there but unreadable: no archive with its part missing)
            raise FigureError(f"{f}: can't be read ({e}); the archive left as it was") from e
        read += 1
        with open(os.path.join(stock, f), "rb") as h:
            old = gff.read_gff(h.read())
        gone = [k for k in old if k not in new and k[0] in KINDS]
        if gone:
            raise FigureError(f"{f}: the import took out {gone[:5]}")
        if f == "OBJEX.GFF":
            _lower_split_bed(old, new, 524, 525, 29)
            _lower_split_bed(old, new, 530, 531, 27)
            loom = ("BMP ", 2465)
            if loom in old and new.get(loom) == old[loom] and ("SCMD", 2465) not in new:
                aligned = _empty_loom(old, new)
                if aligned is not None:
                    new[loom] = aligned
            _repair_market_joins(old, new)
            _lower_forest_sickbeds(old, new)
            empty_bed = ("BMP ", 588)
            if (empty_bed in old and new.get(empty_bed) == old[empty_bed]
                    and old[empty_bed] == old.get(("BMP ", 2574)) and ("SCMD", 588) not in new
                    and new.get(("BMP ", 2574)) == lowered_furniture(old[empty_bed])):
                new[empty_bed] = new["BMP ", 2574]
            _lower_set_tables(old, new)
            _lower_mine_worktables(old, new)
            for number in (*FURNITURE, *BASE_ROWS):
                key = ("BMP ", number)
                # A later catalogue replacement owns its art and all its poses.
                script = ("SCMD", number)
                if key not in old or new.get(key) != old[key] or new.get(script) != old.get(script):
                    continue
                if number in SHELF_SPACING and script not in old:
                    new[key] = _lower_stocked_shelf(old[key], number)
                elif script not in old or number in OPENABLE:
                    scale = FURNITURE_SCALES.get(number, 0.66)
                    new[key] = lowered_furniture(old[key], BASE_ROWS.get(number), scale)
            # All six chests of drawers back onto walls. Both poses keep their common bottom
            # edge as the drawer opens, seven pixels deeper into the room's background.
            drawers = ("BMP ", 2825)
            script = ("SCMD", 2825)
            if (drawers in old and drawers in new and script in old and new.get(script) == old[script]
                    and struct.unpack_from("<H", old[drawers], 4)[0] == 2
                    and new[drawers] == lowered_furniture(old[drawers])):
                from . import sequelicons, sprites
                poses = [sequelicons.decode(new[drawers], n) for n in range(2)]
                if all(len(pose) >= 7 and all(p is None for row in pose[:7] for p in row) for pose in poses):
                    new[drawers] = sprites.encode_frames([pose[7:] + pose[:7] for pose in poses])
            # A Tyr save remembers its six placements of object 9268. Give that kind
            # its own 82% pile so the back jar clears the low wall without lifting the feet.
            pile = ("BMP ", 3554)
            tyr_pile = ("BMP ", 3975)
            tyr_object = ("OJFF", 9268)
            record = new.get(tyr_object, b"")
            if (len(record) >= PICTURE + 2 and struct.unpack_from("<H", record, PICTURE)[0] == pile[1]
                    and tyr_pile not in new and ("SCMD", 3975) not in new and ("SCMD", 3554) not in new
                    and pile in old and hashlib.sha256(new.get(pile, b"")).hexdigest() == JAR_PILE_DIGEST):
                new[tyr_pile] = lowered_furniture(old[pile], scale=0.82)
                remapped = bytearray(record)
                struct.pack_into("<H", remapped, PICTURE, tyr_pile[1])
                new[tyr_object] = bytes(remapped)
            # Package positions only when every piece still uses this group's artwork.
            for region, pictures, moves in ASSEMBLIES:
                keys = [("BMP ", pic) for pic in pictures]
                if any(k not in old or k not in new or ("SCMD", k[1]) in new for k in keys):
                    continue
                lowered = {k: lowered_furniture(old[k], scale=FURNITURE_SCALES.get(k[1], 0.66)) for k in keys}
                finished = lowered.copy()
                if region == "RGN001.GFF":
                    for key in keys:
                        if key[1] in FOREST_SETTINGS:
                            finished[key] = _lower_forest_table(old, key[1])
                if all(new[k] in (old[k], lowered[k], finished[k]) for k in keys):
                    new.update(finished)
                    if moves:
                        placements.setdefault(region, []).extend(moves)
        for k, v in sorted(new.items()):
            if old.get(k) == v:
                continue
            if k[0] == "OJFF":
                was = old.get(k)
                if was is None or was[:PICTURE] + was[PICTURE + 2:] != v[:PICTURE] + v[PICTURE + 2:]:
                    raise FigureError(f"{f}: object {k[1]} changed past its picture")
                objects.append((k[1], struct.unpack_from("<H", was, PICTURE)[0], struct.unpack_from("<H", v, PICTURE)[0]))
            elif k[0] in KINDS:
                files.setdefault(f, {})[_name(*k)] = cleared_edges(v) if k in CLEAR_EDGE else v
                if k not in old:
                    added.setdefault(f, []).append(_name(*k))
    if not read or not (files or objects):
        raise FigureError(f"{imported}: nothing imported (none of {', '.join(FILES)} with a change); "
                          "the archive left as it was")
    if objects and not files.get("OBJEX.GFF"):  # (object_chunks moves objects only with OBJEX.GFF's own
        # pictures in the archive, its sign of a stock file: moves alone would be packed and never applied,
        # Codex's review of #890)
        raise FigureError(f"{imported}: objects moved to other pictures, but no OBJEX.GFF picture changed: "
                          "an archive of moves alone does nothing; the archive left as it was")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        man = {"source": source, "files": {f: sorted(c) for f, c in files.items()}, "added": added, "objects": objects,
               "placements": placements}
        z.writestr(MANIFEST, json.dumps(man, indent=1))
        for f, c in files.items():
            for n in sorted(c):
                z.writestr(f"{f}/{n}", c[n])
    with open(dest, "wb") as h:
        h.write(buf.getvalue())
    return {f: len(c) for f, c in files.items()} | {"objects": len(objects)}


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 4 or sys.argv[1] != "pack":
        sys.exit("usage: python -m dsloader.ravfigures pack IMPORTED_DIR STOCK_DIR [SOURCE]")
    try:
        print(pack(sys.argv[2], sys.argv[3], DATA, sys.argv[4] if len(sys.argv) > 4 else ""))
    except FigureError as e:
        sys.exit(f"ravfigures pack: {e}")
