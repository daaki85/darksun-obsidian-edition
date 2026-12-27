"""The weapon window (weapon specialization; DSCLOG's PROBE_PK_* and CR_WEAPONS), and the creation
panel's lettering.

The window a warrior picks its weapon specs on, after the creation screen's DONE and at a level
gained (PICKER: the game's psionicists' window, 17501, made bigger), a slot for each kind with a
weapon's picture; it goes in the Loader's copy of RESOURCE.GFF (icons.write_resources).

The panel's rows and buttons (the kit pages': kitpages.py) are pictures in the game's small carved
letters, taken from its own rows (CLERIC, P-KINESIS and the rest); the game has no X or Q in them,
so those two are drawn here in the same hand.
"""

import struct
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from . import gff, specialize
from .art import decode_frame

DISCIPLINES, SPHERES = 3012, 3013  # the game's windows
PICKER = 3021  # the level-up window (like the psionicists', 17501)
PSIONIC_PICKER = 17501
PICK_FIRST = 0x8C0  # its slots, 0x8C0 + kind (past the kit pages' rows and STORE and RECALL)
PICK_COUNT_BUTTON, PICK_EXIT = 0x2C37, 0x4396  # (the psionicists' window's: picks left, EXIT)
# The level-up window: each kind a slot with a weapon's picture (the game's inventory picture of
# one of that kind: PICTURES, objects in SEGOBJEX.GFF), six to a row, the window bigger than
# the psionicists' (with a crossed-swords background) and its two lines under the slots
# (DSCLOG's PROBE_PK_TITLE: PICK_TITLE_Y). A slot has four frames: as it is, lit (its edge
# near-white, the pointer on it), hidden (the bare background), and the tinted tile under a visible icon.
PICK_SLOT, PICK_PITCH, PICK_COLUMNS, PICK_TOP = 32, 34, 6, 7
PICK_ROWS = 4  # (22 kinds: four rows of six, the last with two to spare)
PICK_WIDTH, PICK_HEIGHT = 214, 182
PICK_COUNT_GAP = 39  # (the picks left, this far before EXIT, as in the psionicists' window: nearer, it lay over
                     # EXIT's E once drawn again after a pick)
# (Wake of the Ravager's: the game looks for a map picture in RESOURCE.GFF first, and OBJEX.GFF's 3022 is a piece of
# the Cosmos temple's floor, which showed the crossed swords instead. A number none of its files has.)
RAV_PICK_BACKGROUND = 10990
PICK_TITLE_Y = PICK_TOP + PICK_ROWS * PICK_PITCH + 3
PICK_BACKGROUND = 3022  # (BMP chunks)
WIND_WIDTH, WIND_HEIGHT, WIND_BACKGROUND = 0xBE, 0xC0, 0xC2
BUTN_SIZE = 0x28  # a button's width and height
PICTURES = (1014, 1185, 2504, 2427, 2506, 1183, 2508, 2510, 1019, 2512, 1011, 1188, 1010, 1017, 1015, 1016,
            2680, 2682, 2684, 2686, 2688, 2690)  # (the last six Wake of the Ravager's: icons.ICONS')
POLEARM, POLEARM_SIZE = 9, 26  # (its picture, 36 pixels square, made smaller)
POLEARM_FIT = 22  # (drawn so: the picture the Loader gave it till 2026-11-09, when the game's own
                  # came back for the inventory and the ground, the item box having its own copy)
SL_SLOT = {"dark": 17, "light": 24, "lit": 31}
ROW_TEMPLATE, TOGGLE_TEMPLATE = 0x7FA, 0x7FF  # (AIR's row and VIEW PSIONICS's button)
SPHERE_TOGGLE, DISCIPLINE_TOGGLE = 0x7FF, 0x7FE
WIND_COUNT, ITEM_AT, ITEM_SIZE = 243, 0x105, 30
ROW_PAD = 10  # a row's letters start this far in (the mark goes before them)
HEIGHT = 7

# The game's labels and what they say, to take letters from: each run of columns with ink is a
# letter where the counts agree; CUTS takes the rest from where letters touch (icon, first and
# past-the-last column, letter)
LABELS = {0x7D2: "CLERIC", 0x7D3: "DRUID", 0x7D4: "FIGHTER", 0x7D7: "PSIONICIST", 0x7D8: "RANGER",
          0x7D9: "THIEF", 0x7FA: "AIR", 0x7FB: "EARTH", 0x7FC: "FIRE", 0x7FE: "VIEW SPHERES",
          0x7FF: "VIEW PSIONICS"}
CUTS = ((0x7F6, 20, 28, "K"), (0x7F7, 20, 31, "M"), (0x7F7, 56, 64, "B"), (0x7F8, 79, 88, "Y"))
DRAWN = {
    "X": ("###..###",
          ".##...#.",
          "..##.#..",
          "...##...",
          "..#.##..",
          ".#...##.",
          "###..###"),
    "Q": (".#####..",
          "##...##.",
          "##...##.",
          "##...##.",
          "##.#.##.",
          "##..##..",
          ".####.##"),
}
GAP, SPACE = 1, 4  # columns between letters, and for a space

Glyph = List[List[bool]]
Rows = List[List[Optional[int]]]


def _ink(chunk: bytes) -> Glyph:
    _, _, rows = decode_frame(chunk, 0)
    return [[p is not None for p in r] for r in rows]


def _runs(ink: Glyph) -> List[Tuple[int, int]]:
    width = len(ink[0]) if ink else 0
    cols = [any(r[x] for r in ink) for x in range(width)]
    out, x = [], 0
    while x < width:
        if cols[x]:
            start = x
            while x < width and cols[x]:
                x += 1
            out.append((start, x))
        else:
            x += 1
    return out


def glyphs(resource: gff.Chunks) -> Dict[str, Glyph]:
    """Each letter's ink, HEIGHT rows."""
    out: Dict[str, Glyph] = {}
    for cid, text in LABELS.items():
        ink = _ink(resource[("ICON", cid)])
        letters = text.replace(" ", "")
        runs = _runs(ink)
        if len(runs) == len(letters):
            for (a, b), ch in zip(runs, letters):
                out.setdefault(ch, [r[a:b] for r in ink])
    for cid, a, b, ch in CUTS:
        ink = _ink(resource[("ICON", cid)])
        cut = [r[a:b] for r in ink]
        inked = [x for x in range(b - a) if any(r[x] for r in cut)]
        out.setdefault(ch, [r[inked[0]:inked[-1] + 1] for r in cut])
    for ch, art in DRAWN.items():
        out[ch] = [[c == "#" for c in line] for line in art]
    return out


def label(font: Dict[str, Glyph], text: str, pad: int, colour: int) -> Rows:
    """TEXT in the carved letters, PAD columns in, in COLOUR."""
    rows: Rows = [[None] * pad for _ in range(HEIGHT)]
    for i, ch in enumerate(text):
        if ch == " ":
            for r in rows:
                r.extend([None] * SPACE)
            continue
        if i and text[i - 1] != " ":
            for r in rows:
                r.extend([None] * GAP)
        g = font[ch]
        for y in range(HEIGHT):
            rows[y].extend(colour if on else None for on in g[y])
    return rows


def _colours(chunk: bytes) -> List[int]:
    """The ink's colour in each frame of a label."""
    count, = struct.unpack_from("<H", chunk, 4)
    out = []
    for f in range(count):
        _, _, rows = decode_frame(chunk, f)
        out.append(next(p for r in rows for p in r if p is not None))
    return out


def picture(font: Dict[str, Glyph], text: str, pad: int, colours: List[int]) -> bytes:
    from .savepages import encode_frames
    return encode_frames([label(font, text, pad, c) for c in colours])


def _encode(frames: List[Rows]) -> bytes:
    from .savepages import encode_frames
    return encode_frames(frames)


def _button(template: bytes, template_id: int, new_id: int) -> bytes:
    return template.replace(struct.pack("<I", template_id), struct.pack("<I", new_id))


def row_button(template: bytes, new_id: int, font: Dict[str, Glyph], text: str, pad: int = ROW_PAD) -> bytes:
    """A row's button: AIR's (TEMPLATE), as wide as the row's label (AIR's own is 33 pixels: a
    longer label's right part would take no click)."""
    button = bytearray(_button(template, ROW_TEMPLATE, new_id))
    if len(button) < BUTN_SIZE + 4:
        return bytes(button)
    _, height = struct.unpack_from("<HH", button, BUTN_SIZE)
    struct.pack_into("<HH", button, BUTN_SIZE, len(label(font, text, pad, 0)[0]), height)
    return bytes(button)


def _window(template: bytes, wid: int, items: List[Tuple[int, int, int]]) -> bytes:
    """A window like TEMPLATE (its frame and place), its own id WID, with these buttons (id, x, y)."""
    head = bytearray(template[:ITEM_AT])
    struct.pack_into("<I", head, 8, wid)
    body = b"".join(bytes(4) + b"BUTN" + struct.pack("<IHH", cid, x, y) + bytes(ITEM_SIZE - 16)
                    for cid, x, y in items)
    out = bytearray(bytes(head) + body + template[ITEM_AT + ITEM_SIZE * struct.unpack_from("<H", template, WIND_COUNT)[0]:])
    struct.pack_into("<I", out, 4, len(out))
    struct.pack_into("<H", out, WIND_COUNT, len(items))
    return bytes(out)


def _items(window: bytes) -> List[Tuple[int, int, int]]:
    count, = struct.unpack_from("<H", window, WIND_COUNT)
    return [struct.unpack_from("<IHH", window, ITEM_AT + i * ITEM_SIZE + 8) for i in range(count)]


def chunks(resource: gff.Chunks, objects: Optional[gff.Chunks] = None) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of RESOURCE.GFF: the weapon window (its weapons' pictures from OBJECTS,
    SEGOBJEX.GFF's chunks with the Loader's own items)."""
    return picker(resource, objects or {}, resource[("BUTN", ROW_TEMPLATE)])


def _trim(rows: Rows) -> Rows:
    """ROWS without the clear rows and columns round them."""
    ys = [y for y, r in enumerate(rows) if any(p is not None for p in r)]
    xs = [x for x in range(len(rows[0])) if any(r[x] is not None for r in rows)] if rows else []
    if not ys or not xs:
        return [[None]]
    return [r[min(xs):max(xs) + 1] for r in rows[min(ys):max(ys) + 1]]


def _smaller(rows: Rows, size: int) -> Rows:
    """ROWS made SIZE pixels square, a pixel taken for each (the same step both ways, so that a
    diagonal stays unbroken)."""
    h, w = len(rows), len(rows[0])
    return [[rows[y * h // size][x * w // size] for x in range(size)] for y in range(size)]


def weapon_picture(objects: gff.Chunks, kind: int) -> Rows:
    """Kind KIND's weapon, as the game draws it in the inventory, trimmed (none if missing)."""
    from .icons import OJFF_ICON, decode, fit_box
    ojff = objects.get(("OJFF", PICTURES[kind]))
    if not ojff:
        return [[None]]
    bmp = objects.get(("BMP ", struct.unpack_from("<H", ojff, OJFF_ICON)[0]))
    if not bmp:
        return [[None]]
    rows = decode(bmp)
    if kind == POLEARM:  # (the 22-pixel picture the Loader once drew it at everywhere, icons.fit_box's)
        rows = fit_box(rows, POLEARM_FIT)
    rows = _trim(rows)
    if kind == POLEARM and max(len(rows), len(rows[0])) > PICK_SLOT - 4:
        rows = _smaller(rows, POLEARM_SIZE)
    return rows


def slot(weapon: Rows, highlighted: bool, colours: Dict[str, int]) -> Rows:
    """Only the border and weapon are opaque. The tinted tile belongs to the position."""
    dark, light, lit = colours["dark"], colours["light"], colours["lit"]
    n = PICK_SLOT
    rows: Rows = [[None] * n for _ in range(n)]
    for i in range(n):
        for (x, y) in ((i, 0), (0, i)):
            rows[y][x] = dark
        for (x, y) in ((i, n - 1), (n - 1, i)):
            rows[y][x] = light
    if highlighted:
        for i in range(n):
            rows[0][i] = rows[n - 1][i] = rows[i][0] = rows[i][n - 1] = lit
    h, w = len(weapon), len(weapon[0])
    top, left = (n - h) // 2, (n - w) // 2
    for y, r in enumerate(weapon):
        for x, p in enumerate(r):
            if p is not None and 0 <= top + y < n and 0 <= left + x < n:
                rows[top + y][left + x] = p
    return rows


def panel_art(game: str, layer: str = "panel") -> Rows:
    """Crossed swords on obsidian, in each game's stable palette."""
    with zipfile.ZipFile(Path(__file__).with_name("weapon-panel.zip")) as archive:
        data = archive.read(game + "-" + layer)
    if len(data) != PICK_WIDTH * PICK_HEIGHT:
        raise ValueError("Wrong weapon panel dimensions")
    return [list(data[i:i + PICK_WIDTH]) for i in range(0, len(data), PICK_WIDTH)]


def slot_frames(weapon: Rows, x: int, y: int, panel: Rows, face: Rows, colours: Dict[str, int]) -> List[Rows]:
    def crop(layer: Rows) -> Rows:
        return [row[x:x + PICK_SLOT] for row in layer[y:y + PICK_SLOT]]
    return [slot(weapon, False, colours), slot(weapon, True, colours), crop(panel), crop(face)]


def picker(resource: gff.Chunks, objects: gff.Chunks, row_button: bytes) -> Dict[Tuple[str, int], bytes]:
    """The level-up window (PICKER): its artwork, a slot for each kind, picks left and EXIT."""
    added: Dict[Tuple[str, int], bytes] = {}
    psionic = resource[("WIND", PSIONIC_PICKER)]
    keep = {c: (x, y) for c, x, y in _items(psionic) if c in (PICK_COUNT_BUTTON, PICK_EXIT)}
    left = (PICK_WIDTH - PICK_COLUMNS * PICK_PITCH + (PICK_PITCH - PICK_SLOT)) // 2
    panel, face = panel_art("sl"), panel_art("sl", "face")
    items = []
    for kind in range(len(specialize.KINDS)):
        cid = PICK_FIRST + kind
        weapon = weapon_picture(objects, kind)
        x = left + PICK_PITCH * (kind % PICK_COLUMNS)
        y = PICK_TOP + PICK_PITCH * (kind // PICK_COLUMNS)
        added[("ICON", cid)] = _encode(slot_frames(weapon, x, y, panel, face, SL_SLOT))
        button = bytearray(_button(row_button, ROW_TEMPLATE, cid))
        struct.pack_into("<HH", button, BUTN_SIZE, PICK_SLOT, PICK_SLOT)
        added[("BUTN", cid)] = bytes(button)
        items.append((cid, x, y))
    exit_x, exit_y = keep[PICK_EXIT]
    dx, dy = PICK_WIDTH - 159, PICK_HEIGHT - 113  # (the psionicists' window's size)
    exit_x, exit_y = exit_x + dx, exit_y + dy  # (its corner, as theirs; the picks left just before)
    items += [(PICK_COUNT_BUTTON, exit_x - PICK_COUNT_GAP, exit_y), (PICK_EXIT, exit_x, exit_y)]
    window = bytearray(_window(psionic, PICKER, items))
    struct.pack_into("<HHH", window, WIND_WIDTH, PICK_WIDTH, PICK_HEIGHT, PICK_BACKGROUND)
    added[("WIND", PICKER)] = bytes(window)
    added[("BMP ", PICK_BACKGROUND)] = _encode([panel])
    return added


# Wake of the Ravager's weapon window (DSCLOG2's WEAPON PICKS, the sequel's psionicists' pop-up in weapon
# mode): the same ids, slots and layout as PICKER, made from the sequel's own psionicists' window (17501,
# the same buttons as Shattered Lands'), its own weapons' inventory
# pictures (RAV_PICTURES: objects in its OBJEX.GFF, the plain weapon of each kind; it has no short sword, so
# that slot has its long sword's made smaller: RAV_SHORT_SCALE), in its palette (RESOURCE.GFF's PAL 1000: interface blue-greys 233-238). The
# pictures in the PLNR form (art.plnr_frames), the sequel's own.
RAV_PICTURES = (603, 609, 612, None, 610, 607, 608, 628, 605, 606, 615, 611, 704, 700, 705, 706,
                604, 600, 602, 601, 702, 790)
RAV_SHORT_SCALE = 3  # (no short sword of its own: its long sword's picture, three quarters the size)
RAV_SLOT = {"dark": 238, "light": 235, "lit": 233}


def rav_weapon_picture(objects: gff.Chunks, kind: int) -> Rows:
    """Kind KIND's weapon in the sequel's inventory picture, trimmed (none if missing)."""
    from .icons import OJFF_ICON
    from .sequelicons import decode
    number = RAV_PICTURES[kind]
    if number is None:
        rows = rav_weapon_picture(objects, 0)
        size = max(len(rows), len(rows[0])) * RAV_SHORT_SCALE // 4
        return _smaller(rows, size) if rows != [[None]] and size > 1 else rows
    ojff = objects.get(("OJFF", number))
    if not ojff:
        return [[None]]
    bmp = objects.get(("BMP ", struct.unpack_from("<H", ojff, OJFF_ICON)[0]))
    if not bmp:
        return [[None]]
    rows = _trim(decode(bmp))
    if max(len(rows), len(rows[0])) > PICK_SLOT - 4:
        rows = _smaller(rows, PICK_SLOT - 4)
    return rows


def rav_chunks(resource: gff.Chunks, objects: gff.Chunks) -> Dict[Tuple[str, int], bytes]:
    """For Wake of the Ravager's RESOURCE.GFF (the Loader's copy, ravager.resources_fixed): the weapon
    window (PICKER, the same ids and places as picker's), its weapons' pictures from OBJECTS (the sequel's
    OBJEX.GFF chunks)."""
    from .art import plnr_frames
    added: Dict[Tuple[str, int], bytes] = {}
    psionic = resource[("WIND", PSIONIC_PICKER)]
    keep = {c: (x, y) for c, x, y in _items(psionic) if c in (PICK_COUNT_BUTTON, PICK_EXIT)}
    left = (PICK_WIDTH - PICK_COLUMNS * PICK_PITCH + (PICK_PITCH - PICK_SLOT)) // 2
    row_template = resource[("BUTN", ROW_TEMPLATE)]
    panel, face = panel_art("rav"), panel_art("rav", "face")
    items = []
    for kind in range(len(specialize.KINDS)):
        cid = PICK_FIRST + kind
        weapon = rav_weapon_picture(objects, kind)
        x = left + PICK_PITCH * (kind % PICK_COLUMNS)
        y = PICK_TOP + PICK_PITCH * (kind // PICK_COLUMNS)
        added[("ICON", cid)] = plnr_frames(slot_frames(weapon, x, y, panel, face, RAV_SLOT))
        button = bytearray(_button(row_template, ROW_TEMPLATE, cid))
        struct.pack_into("<HH", button, BUTN_SIZE, PICK_SLOT, PICK_SLOT)
        added[("BUTN", cid)] = bytes(button)
        items.append((cid, x, y))
    exit_x, exit_y = keep[PICK_EXIT]
    exit_x, exit_y = exit_x + PICK_WIDTH - 159, exit_y + PICK_HEIGHT - 113
    items += [(PICK_COUNT_BUTTON, exit_x - PICK_COUNT_GAP, exit_y), (PICK_EXIT, exit_x, exit_y)]
    window = bytearray(_window(psionic, PICKER, items))
    struct.pack_into("<HHH", window, WIND_WIDTH, PICK_WIDTH, PICK_HEIGHT, RAV_PICK_BACKGROUND)
    added[("WIND", PICKER)] = bytes(window)
    added[("BMP ", RAV_PICK_BACKGROUND)] = plnr_frames([panel])
    return added
