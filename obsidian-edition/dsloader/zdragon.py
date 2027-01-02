"""The dragon ElWardoLoco found. Import only the figure from a local Crimson Sands client.

Its later OBJEX has the 15 poses and nine blows in exactly the order isles.motion uses.
The disc has a different, smaller figure at the same number, all in one picture with no
combat bank.
"""
import hashlib
import io
import zlib
from functools import lru_cache
from pathlib import Path
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED

from . import art, gff, icons, picturelimit

NAME = "ssi/dragon"
REDRAW = "obsidian/dragon"
FIGURES = {NAME: "dragon", REDRAW: "green-dragon"}
NUMBER = 4856
FILE = Path(__file__).resolve().parents[1] / "art" / "grey-isles" / "zdragon.zip"
# The pair of pictures, independent of the rest of OBJEX (which varies by client).
SOURCE = ("ebe8c4f5041e0d356e9472b02f07a918ef59197f3d2ecb5a68be32b429b01a2b",
          "63e728c8af2038e492706f84126f5f95c5e9093663ca345043e35be86d3da09f")
ZIP_ERRORS = (BadZipFile, RuntimeError, EOFError, zlib.error)

# Stand the dragon between its feet. From behind the tail hangs well below them.
# The side blow reaches forward, but the near foot stays down throughout.
POINTS = {
    "base": [(20, 56), (19, 45), (19, 56),
             (15, 55), (16, 56), (14, 55), (17, 56),
             (18, 46), (17, 45), (17, 46), (18, 45),
             (19, 57), (19, 55), (19, 57), (19, 56)],
    "combat": [(17, 56), (16, 56), (17, 56),
               (19, 46), (18, 46), (17, 46),
               (14, 54), (14, 58), (14, 54), (20, 51), (31, 19)],
}

# Only the two violets vary between Wake maps. SL has different greens, reds and bone.
WAKE = {166: 237, 175: 151}
SL = {112: 43, 113: 55, 114: 190, 115: 189, 116: 188, 117: 69, 118: 17,
      143: 69, 166: 48, 175: 17, 186: 77, 187: 76, 188: 163, 189: 202,
      228: 205, 229: 207, 230: 204, 231: 208, 232: 46, 233: 31, 234: 28,
      235: 26, 236: 23, 237: 20, 238: 17, 239: 208, 250: 210, 251: 209}

# No fallen pose in the client. On its side, neck and jaw on the ground,
# the long tail doubling back under the hind leg.
INK = dict(zip("XoO-=+*^v.wt", (239, 175, 166, 117, 116, 115, 114, 113, 112, 230, 232, 233)))
FALLEN = (
    "                       .     .",
    "                 .     -.   .-      .",
    "                  -.   ==. .+=.  ..-",
    "              ..  .+=.=***=***=..++.",
    "                =+=+**^^^**++*+*+*=.  .-",
    "            --.  .+*^^v^^^*^***++*=++=.",
    "         .   .=++*^***^***++^^^**+=++=.   .",
    "          -=--+*^^**++==+=--=+*^***++===-=-",
    "        ..=++*^^*+==--oOooo.-=+*^^***+=-...",
    "      .-+**^***+---oOOooXXo.o-=++*^***+*+=-",
    "     .+^***+==.*++**++=ooXo.Oo-=+*^^**++=-.      .  -",
    "   ..*^^*+=-.+*^^^***+==.XXooOo-=+*^^^**+=--.  ..=..=.",
    "  .+*^*+=-..*^^^*****++=--oooOoo-=+**^^^**++=.=++***=.    w",
    " .+*^*+=.  .+**+++===++*+-.oXXoo..-=++**^^^**+*^^^***=.  wt",
    " .***==.    .-==-..ooO-=*^+--..--==--=+*+***++*+.-=+^^**^+.",
    ".+^*+=.    ... ..-=+++*++*++=-..+++*++===+====---o=.++**^*+.",
    ".+**+=-...-=++**^^^***+==---. .+**+===--oo.oOoo..oO...-.-=-.",
    " .+**+===+*****++===-.oXo..  .=*+=-..=====--..oXXo-++=+*+--",
    "  -=+*^^^^**+=--. .oo-.      .+*+-.  .--=++*+=-.   ..----.",
    "    .-====--.   ..=**+-.     -=+=-.      .-=+***=-.",
    "             .-=+*+=-.-.     .=+*++=--.     .-=+*+=ttw",
    "           t*^^*++-. tt      .-=++**++*=-.     t.w  w",
    "          w wt.t..               .-==+*^*+tww   w",
    "              w                       t.t. t",
    "                                      w  w",
)


def recoil(front):
    """Draw the head back and down between the shoulders, keeping both feet planted."""
    rows = [[None] * len(row) for row in front]
    for y, row in enumerate(front):
        dx = min(4, max(0, (31-y)//4))
        dy = min(5, max(0, (27-y)//3))
        for x, p in enumerate(row):
            if p is not None and x >= dx:
                rows[y+dy][x-dx] = p
    return rows[5:]  # The head dropped five pixels. Subtract five from the foot point too.


def convert(data):
    """Make the two games' local banks. Keep creature records, scripts and game files out."""
    from . import sprites

    objects = gff.read_gff(data)
    base, combat = (objects.get((kind, NUMBER), b"") for kind in ("BMP ", "CBMP"))
    if tuple(hashlib.sha256(bank).hexdigest() for bank in (base, combat)) != SOURCE:
        raise ValueError("Choose the later Crimson Sands OBJEX.GFF with Dragon picture 4856 and its combat frames.")
    strikes = [art.decode_frame(combat, i)[2] for i in range(9)]
    width = max(map(len, FALLEN))
    fallen = [[INK.get(c) for c in row.ljust(width)] for row in FALLEN]
    fight = sprites.encode_frames([*strikes, recoil(art.decode_frame(base)[2]), fallen])
    out = io.BytesIO()
    with ZipFile(out, "w", ZIP_DEFLATED) as archive:
        for game, colours in (("sl", SL), ("wr", WAKE)):
            for part, chunk in (("base", base), ("combat", fight)):
                archive.writestr(f"{game}/{part}.chunk", icons.recolour_frames(chunk, colours))
    return out.getvalue()


def install(path):
    """One import for both games, even with only one installed."""
    path = Path(path)
    if path.resolve() == FILE.resolve():
        raise ValueError("Choose the original Crimson Sands client.")
    limit = 32 * 1024 * 1024  # OBJEX is about 13 MB.
    try:
        if path.suffix.lower() == ".zip":
            with ZipFile(path) as client:
                matches = [p for p in client.infolist() if Path(p.filename).name.lower() == "objex.gff"]
                if len(matches) != 1:
                    raise ValueError("Choose a Crimson Sands zip with one OBJEX.GFF.")
                with client.open(matches[0]) as source:
                    data = source.read(limit+1)
        else:
            with path.open("rb") as source:
                data = source.read(limit+1)
    except ZIP_ERRORS as e:
        raise ValueError("Cannot read the Crimson Sands zip.") from e
    if len(data) > limit:
        raise ValueError("This file is too large for the Crimson Sands OBJEX.GFF.")
    converted = convert(data)
    banks(converted)
    gff.write_atomic(str(FILE), converted)


@lru_cache(maxsize=1)
def banks(data):
    """Read all four together so a damaged import never hides the import button."""
    out = {}
    with ZipFile(io.BytesIO(data)) as archive:
        for game in ("sl", "wr"):
            for part, points in POINTS.items():
                info = archive.getinfo(f"{game}/{part}.chunk")
                if not 6 + 4 * len(points) <= info.file_size <= picturelimit.LIMIT[game == "wr"]:
                    raise ValueError("Wrong picture size")
                chunk = archive.read(info)
                if int.from_bytes(chunk[4:6], "little") != len(points):
                    raise ValueError("Wrong picture count")
                out[game, part] = chunk
    return out


def picture(part, rav):
    try:
        return banks(FILE.read_bytes())["wr" if rav else "sl", part]
    except ZIP_ERRORS + (OSError, ValueError, KeyError) as e:
        raise ValueError("Import the Dragon in Objects > Unused SSI art from the Crimson Sands OBJEX.GFF.") from e


def installed():
    try:
        picture("base", False)
    except ValueError:
        return False
    return True
