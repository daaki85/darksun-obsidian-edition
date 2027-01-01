"""The class outfits on Wake of the Ravager's party (the owner's choice, 2026-11-27: the sequel's party drawn as
Shattered Lands' figures, dressed as there).

The party is objects 300-313 in both games (300 + the figure picked at creation; the sequel's creature keeps it
at +10h, SL's +18h). Each sequel party object names a picture (OJFF +0Ch, after ravfigures' moves): its walking
frames BMP n, its fighting frames CBMP n, its animation SCMD n. The shipped figures (ravfigures) already make
them Shattered Lands' own frames; here (`copy_chunks`, into the Loader's OBJEX2.GFF) each is the Loader's own
Shattered Lands picture of the object instead (sprites.Pictures: room round the frames for an outfit, the
elves' pointed ears, the half-elves' own figures), skin in the redrawn figures’ colours and other colours the nearest of the sequel's that no region
changes (ravitems.stable_colours: the map is drawn in the region's palette), its script Shattered Lands' in the
sequel's form (darksun-recompiled's `tools/sl_figures.py build`: empty slots FFFFh, the flag 40h on every step
when the sequel's own script has it on all of them), with room kept after each picture for a dressed one.

In the running game (`RavDresser`) the Loader writes each party figure's two pictures in the class outfit of
the first member who has that figure (classoutfits.for_sheet, on the sequel's sheet) into the copy, beside the
old (gff.CopyIndex, loadgate), and has the game load them anew as Shattered Lands' Dresser does: the
picture cache's slots holding that number made STALE (FFFEh: the sequel's cache, load + 42A2h:0CA8h, 300 slots of
16 bytes, SL's layout; DS:265Dh of them) and each map thing drawn with it (DS:67BBh + 25h n, its picture's number
at +19h, its cache slot at +10h) given no slot (FFFFh), which the game fills by loading the picture again
(28BFEh: a thing with no slot is given one, 2A388h), the hair greyed for the member's age (greyhair.py, as
Shattered Lands' Dresser does). A second member with the same figure is drawn as Shattered Lands' spares are:
the copy has a spare picture for each party place (SPARES: BMP, CBMP and SCMD SPARE_BASE + the member, with room
for any figure's), written in that member's figure, outfit and gear, and their map things (things 0-3 are the
party, the member's own; out of a fight the leader's alone is drawn) made to name it at +19h, their slot emptied,
whenever the game has put the figure's own picture back there (`_point`).

The worn gear over the outfit (the user's ask, 2026-11-29) is Shattered Lands' Dresser's (spritegear.armed: drawn
by code from each item's kind and material, no art of its own): what the member wears
(`worn`, on the sequel's items while the dice log has rebound game.py's item fields to them), each sequel type
read as the Shattered Lands type of its kind and material (`gear_types`: the mod's types and the weapons by kind
and material, the rest by ITEMS.BIN's pairs, a few by hand: GEAR_FIXES), a magic item's glint in the glow nearest
its icon's run in the Loader's copy (`item_glow`). Shattered Lands' cycled colours (the glints) go to the sequel's
of the same colour (`Colours`: ravshine.sequel_colour), so they shimmer as on Shattered Lands' map; skin follows the redrawn figures,
and other colours go to the nearest steady one.

The small figures (the inventory's party column, the creation screen's) are made once, in the copy
(`small_chunks`): frame 0 of each figure's walking picture in each class outfit, at the inventory pictures' keys
(inventoryart.picture_id's, from SMALL_BASE), which DSCLOG2's SMALL_FIG names for the creature's classes."""

import os
import struct
from typing import Collection, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from . import art, classoutfits, colors, game, gff, owncolors, shines, spriteskin
from .files import find_file, opened, without

SKIP = "class_outfits"
PARTY = range(300, 314)
PICTURE = 0x0C  # OJFF: the walking picture's number (both games)
SL_SCRIPT = 0x0E  # OJFF: Shattered Lands' SCMD number (the sequel's script is SCMD <picture>)
SLOTS, STEP = 36, 8  # SCMD: 36 words (the step each animation starts at), then 8-byte steps
FRAME, FLAGS, FOOT = 0, 2, 5  # (a step's bytes: the frame, the flags, and where on it the figure stands, x and y)
WR_FIGHTING, WR_PARTY_FLAG = 0x20, 0x40  # (the frame is the fighting picture's; FOOT is used, not half the width and all the height)
WR_NONE = 0xFFFF
ROOM = 1.25  # (room after a picture: the largest outfit's size, as sprites' capacity, and the colours' runs)

CREATURE_FIGURE = 0x10  # (the sequel's creature: 300 + this is its object; SL's +18h)
CACHE_SEG, CACHE_OFF, CACHE_COUNT, CACHE_MOST, CACHE_ENTRY = 0x42A2, 0x0CA8, 0x265D, 300, 16
STALE = 0xFFFE
THINGS, THING_SIZE, THING_SLOT, THING_PICTURE = 0x67BB, 0x25, 0x10, 0x19
PARTY_SIZE = 4
# The small figures (6F7EAh, "mov ax,[es:bx+10h] / add ax,23h", the figure's preloaded picture, SL's 6797Ah: the
# inventory's party column and the creation screen's): DSCLOG2's SMALL_FIG (site 254) asks for BMP SMALL_BASE +
# figure * 256 + a bit per class group (as INV_FIGURE's keys: inventoryart.picture_id) instead, which INV_LOAD reads
# from the Loader's OBJEX2.GFF (frame 0 of the walking picture in that outfit), the preloaded one where there is none.
SMALL_BASE = 0x7000
SMALL_FIGURES = 13  # (0-12: the thri-kreen, 13, has no outfits)
# Each party place's spare pictures (BMP, CBMP, SCMD SPARE_BASE + the member): a member whose figure an earlier
# member has is drawn from them (past the small figures' keys, which end at SMALL_BASE + 12 * 256 + 255)
SPARE_BASE = 0x7E00
SPARES = tuple(SPARE_BASE + m for m in range(4))
SCRIPT_ROOM = 1024  # (a spare's SCMD: any figure's script, 632 bytes in the shipped copy)
BUILT_KEPT = 32  # (looks built and kept, for a member changing gear back and forth)

RGB = Tuple[int, int, int]


def standing(script: bytes, walk: bytes, fight: bytes) -> bytes:
    """The sequel's SCMD SCRIPT with each step's FOOT under the middle of the frame it shows (of the WALK or FIGHT
    picture), as the sequel's own party has it. Shattered Lands always puts a figure so and doesn't read those bytes,
    so its scripts have other numbers there: a figure drawn by them stood right of its square and below it."""
    out = bytearray(script)
    for at in range(SLOTS * 2, len(out) - STEP + 1, STEP):
        picture = fight if out[at + FLAGS] & WR_FIGHTING else walk
        if out[at + FRAME] < struct.unpack_from("<H", picture, 4)[0]:
            offset, = struct.unpack_from("<I", picture, 6 + 4 * out[at + FRAME])
            width, height = struct.unpack_from("<HH", picture, offset)
            out[at + FOOT:at + FOOT + 2] = bytes((width // 2, height))
    return bytes(out)


def wr_script(script: bytes, wr_like: bytes) -> bytes:
    """Shattered Lands' SCMD SCRIPT in the sequel's form: its empty slots FFFFh (slot 0's own 0 kept), and
    the flag 40h on every step when the sequel's own script for the figure (WR_LIKE) has it on all of its."""
    slots = list(struct.unpack_from(f"<{SLOTS}H", script, 0))
    slots = [s if (k == 0 or s) else WR_NONE for k, s in enumerate(slots)]
    out = bytearray(struct.pack(f"<{SLOTS}H", *slots))
    theirs = [wr_like[SLOTS * 2 + STEP * k:SLOTS * 2 + STEP * (k + 1)] for k in range((len(wr_like) - SLOTS * 2) // STEP)]
    flag = WR_PARTY_FLAG if theirs and all(s[2] & WR_PARTY_FLAG for s in theirs) else 0
    for k in range((len(script) - SLOTS * 2) // STEP):
        step = bytearray(script[SLOTS * 2 + STEP * k:SLOTS * 2 + STEP * (k + 1)])
        step[FLAGS] |= flag
        out += step
    return bytes(out)


def _lab(rgb: RGB) -> Tuple[float, float, float]:
    """RGB (0-255) in CIE Lab (D65): distances there are as the eye sees them."""
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(v) for v in rgb)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


class Colours:
    """Shattered Lands' palette numbers to the nearest of the sequel's STABLE ones ((number, RGB)) in Lab, 0
    kept (nearer than weighted RGB: 10-20% less colour error over the outfits, hair and skin closer to SL's,
    2026-11-27's comparison in project files class-figures/outfit-colour-comparison/)."""

    # Green cloth, dark to light: the sequel's four nearest greens in the same order. By distance alone 55 and 56
    # became one colour with 54 close to it, and a cape's folds went flat.
    CLOTH = {53: 156, 54: 155, 225: 155, 55: 154, 226: 154, 227: 154, 56: 153}

    def __init__(self, sl_palette: Sequence[RGB], stable: Sequence[Tuple[int, RGB]], *, reverse=False, cloth=False):
        from . import ravshine
        self.cycle = ravshine.original_colour if reverse else ravshine.sequel_colour
        self.sl, self.stable = sl_palette, stable
        self._labs = [(n, _lab(c)) for n, c in stable]
        steady = {n for n, _ in stable}
        # (CLOTH: the party's figures, whose colors Recompiled shows as Shattered Lands has them: owncolors)
        self.own = cloth
        self.cache: Dict[int, int] = ({p: owncolors.Own(n, p) for p, n in self.CLOTH.items()}
                                      if cloth and steady.issuperset(self.CLOTH.values()) else {})

    # Skin on the redrawn party figures, ordered by SL index 128 through 153.
    # The brown shadows and rose midtones share indices with gear in SL.
    SKIN = (222, 223, 211, 216, 218, 219, 220, 180, 199, 198, 198, 197, 196,
            205, 205, 204, 211, 211, 210, 210, 204, 194, 194, 193, 193, 192)

    def __call__(self, p):
        if not p:
            return p
        if isinstance(p, spriteskin.Skin):
            return 254 if p.ravager == 254 else self.SKIN[p.ravager - 128]
        if isinstance(p, (shines.Lit, colors.Paint)):
            return p.through(self)
        if isinstance(p, owncolors.Own):  # (a color of its own in Shattered Lands already)
            return owncolors.Own(self(int(p)), p.own)
        if p not in self.cache:
            cycled = self.cycle(p)
            if cycled is not None:
                self.cache[p] = cycled
                return cycled
            want = _lab(self.sl[p])
            near = min(self._labs, key=lambda e: sum((a - b) ** 2 for a, b in zip(e[1], want)))[0]
            self.cache[p] = owncolors.Own(near, p) if self.own else near
        return self.cache[p]


def recoloured(picture: bytes, colours: Colours) -> bytes:
    """PICTURE (every frame) with each pixel through COLOURS, in Shattered Lands' run-length frames."""
    from .sprites import encode_frames
    n, = struct.unpack_from("<H", picture, 4)
    frames = [art.decode_frame(picture, f)[2] for f in range(n)]
    return encode_frames([[[colours(p) for p in row] for row in rows] for rows in frames])


def first_frame(picture: bytes) -> bytes:
    """PICTURE's frame 0 alone, a one-frame picture (the small figure)."""
    from .sprites import encode_frames
    return encode_frames([art.decode_frame(picture, 0)[2]])


def party_pictures(objects: gff.Chunks) -> Dict[int, int]:
    """{party object: its picture in the sequel's OBJECTS (the copy's, after ravfigures' moves)}."""
    out = {}
    for obj in PARTY:
        rec = objects.get(("OJFF", obj))
        if rec and len(rec) >= PICTURE + 2:
            out[obj] = struct.unpack_from("<H", rec, PICTURE)[0]
    return out


class Sources:
    """What the sequel's party pictures are made from: Shattered Lands' objects (its SEGOBJEX: sprites.Pictures)
    and palette, and the sequel's steady colours."""

    def __init__(self, sl_objects: gff.Chunks, sl_palette: Sequence[RGB], stable: Sequence[Tuple[int, RGB]],
                 sl_table: bytes = b"", pairs: Optional[Dict[int, int]] = None):
        from . import spritegear, sprites
        spritegear.set_palette(list(sl_palette))  # (the half-elves' own figures and the outfits' colours read it)
        self.sl = sl_objects
        self.pics = sprites.Pictures(sl_objects)
        self.colours = Colours(sl_palette, stable, cloth=True)
        self.sl_table, self.pairs = sl_table, pairs or {}  # (for gear_types: GPLDATA's types, ITEMS.BIN's pairs)

    @classmethod
    def from_files(cls, sl_dir: Optional[str], sequel_dir: Optional[str]) -> Optional["Sources"]:
        """From Shattered Lands' folder SL_DIR and the sequel's SEQUEL_DIR (its RESOURCE.GFF and region palettes);
        None without either, or with a file it can't read."""
        from . import icons, ravager, ravitems
        if not sl_dir or not sequel_dir:
            return None

        def read(folder, name):
            path = find_file(folder, name)
            if not path:
                raise OSError(name)
            with opened(path) as f:
                return gff.read_gff(f.read())
        try:
            sl_objects = read(sl_dir, icons.OBJECTS_FILE)
            gpl = read(sl_dir, "GPLDATA.GFF")
            palette = art.palette_colours(gpl[("PAL ", art.PORTRAIT_PALETTE)])
            stable = ravitems.stable_colours(read(sequel_dir, ravager.RESOURCE_FILE), ravitems.region_palettes(sequel_dir))
        except (OSError, KeyError, ValueError, IndexError, struct.error, gff.GffError) as e:
            without(e)
            return None
        if not stable:
            return None
        sl_table, pairs = b"", {}
        try:  # (the gear's types: without them the outfits alone)
            from . import itemtables, ravtransfer
            sl_table = itemtables.types_chunk(gpl[itemtables.TYPES_CHUNK])
            path = find_file(sequel_dir, "ITEMS.BIN")
            if path:
                with opened(path) as f:
                    pairs = ravtransfer.counterparts(f.read())
        except (OSError, KeyError, ValueError, IndexError, struct.error) as e:
            without(e)
        return cls(sl_objects, palette, stable, sl_table, pairs)

    def model(self, obj: int) -> Optional[int]:
        return self.pics.model(obj)

    def role(self, obj: int, sheet: bytes) -> Optional[str]:
        """The class outfit of a character of the sequel's SHEET drawn as OBJ (classoutfits' roles)."""
        model = self.model(obj)
        if model is None or not self.pics.supports_outfits(obj, model):
            return None
        return classoutfits.for_sheet(sheet, obj if obj in classoutfits.HALF_ELF_SOURCES else model)

    def pictures(self, obj: int, role: Optional[str] = None, gear: Optional[Dict[str, Tuple[int, ...]]] = None,
                 armour: Tuple[int, ...] = (), stage: int = 0) -> Tuple[bytes, bytes]:
        """OBJ's walking and fighting pictures in ROLE's outfit (None: plain) and GEAR and ARMOUR (sprites.worn's,
        in Shattered Lands' types: worn), the hair greyed for age category STAGE (greyhair.py), in the sequel's
        colours."""
        model = self.model(obj)
        worn = gear or {}
        # The ordinary obsidian javelin uses the melee sequence in Tyr.
        # Leave real hand weapons alone, and never carry the missile during travel.
        from . import game
        close = (worn.get("missile", (None,))[0] == game.JAVELIN_TYPE
                 and not any(slot in worn for slot in ("right", "left", "area-3", "area-10")))
        out = []
        for combat in (False, True):
            held = dict(worn, right=worn["missile"]) if combat and close else worn
            out.append(self.pics.build(obj, combat, held, armour, model, obj, stage, role, colours=self.colours, areas="wr"))
        return tuple(out)

    def room(self, obj: int, combat: bool) -> int:
        return int(self.pics.room(obj, combat) * ROOM)


def copy_chunks(objects: gff.Chunks, sources: Sources) -> Tuple[gff.Chunks, Dict[Tuple[str, int], int]]:
    """For the Loader's OBJEX2.GFF: each party picture of OBJECTS (BMP, CBMP, SCMD) made from Shattered Lands'
    object, plain, and the room to keep after each (the bytes free for a dressed one); the spares (SPARES: the
    first figure's plain pictures and script, with room for any figure's dressed); and the small figures
    (small_chunks)."""
    from . import sprites
    out: gff.Chunks = {}
    room: Dict[Tuple[str, int], int] = {}
    made = []
    for obj, picture in party_pictures(objects).items():
        theirs = sources.sl.get(("OJFF", obj))
        if not theirs or sources.model(obj) is None or ("BMP ", picture) in out:
            continue
        script = sources.sl.get(("SCMD", theirs[SL_SCRIPT]))
        if not script:
            continue
        walk, fight = sources.pictures(obj)
        out[("BMP ", picture)], out[("CBMP", picture)] = walk, fight
        out[("SCMD", picture)] = standing(
            wr_script(sprites.standing_script(script), objects.get(("SCMD", picture), b"")), walk, fight)
        room[("BMP ", picture)] = max(0, sources.room(obj, False) - len(walk))
        room[("CBMP", picture)] = max(0, sources.room(obj, True) - len(fight))
        made.append((obj, picture))
    if made:
        first = made[0][1]
        most = {kind: max(sources.room(obj, kind == "CBMP") for obj, _ in made) for kind in ("BMP ", "CBMP")}
        for spare in SPARES:
            for kind in ("BMP ", "CBMP"):
                out[(kind, spare)] = out[(kind, first)]
                room[(kind, spare)] = max(0, most[kind] - len(out[(kind, first)]))
            out[("SCMD", spare)] = out[("SCMD", first)]
            room[("SCMD", spare)] = max(0, SCRIPT_ROOM - len(out[("SCMD", first)]))
        out.update(small_chunks(sources))
    return out, room


def small_chunks(sources: Sources) -> gff.Chunks:
    """{BMP key: frame 0 of the figure's walking picture in the outfit} for every figure and every class group
    combination with an outfit (a human's one class), keyed as INV_FIGURE's (SMALL_BASE + figure * 256 + a bit per
    group, 1-8: inventoryart.CLASSES)."""
    import itertools
    from . import creationfigure, game
    out: gff.Chunks = {}
    for figure in range(SMALL_FIGURES):
        obj = PARTY[0] + figure
        if sources.model(obj) is None:
            continue
        race = 1 + figure // 2 if figure < 12 else 7  # (the sheet's race: human 1 ... mul 7)
        for n in ((1,) if race == 1 else (1, 2, 3)):
            for groups in itertools.combinations(range(1, 9), n):
                sheet = bytearray(game.SHEET_SIZE)
                sheet[game.SHEET_RACE] = race
                for i, group in enumerate(groups):
                    sheet[game.SHEET_CLASSES + i] = creationfigure.GAME_CLASS[group]
                role = sources.role(obj, bytes(sheet))
                if role is None:
                    continue
                walk = sources.pics.build(obj, False, {}, (), role=role, only=0, colours=sources.colours)
                key = SMALL_BASE + (figure << 8) + sum(1 << (g - 1) for g in groups)
                out[("BMP ", key)] = walk
    return out


# Sequel types no pair gives a Shattered Lands type, by hand: its bracers (the Loader's Bracers of Defense picture,
# ravicons), its belt, its helms, the spells' weapons (spritegear.SPELL_WEAPONS': Shillelagh 28, Spiritual Hammer 30;
# Flame Blade 29), and the weapons with a type of their own (ravager._RAV_SPEC_KINDS): Bloodletter a metal long sword (47), Promere's
# Hammer and Jasmine metal maces (125)
GEAR_FIXES = {20: game.BRACERS_TYPE, 15: 42, 56: 109, 62: 14, 83: 88, 90: 28, 95: 30, 47: 29, 13: 47, 81: 125, 68: 125}  # (83: Tanelyv's chest; 62: the brigandine legs, as
# the sequel's 1-5 are SL's arm pieces, 30-34 its chest pieces and 63-66 its leg pieces by the pairs)
GLOW_OF = {"fire": 0, "green": 1, "violet": 2, "blue": 3}  # (ravshine.COLOUR's names: spritegear's *_GLOW)


def gear_types(sl_objects: gff.Chunks, objects: gff.Chunks, sl_table: bytes, pairs: Dict[int, int]) -> Dict[int, Tuple[int, int]]:
    """{the sequel's item type: (the Shattered Lands type spritegear draws it as, its material)}: the mod's types
    their own SL ones; a weapon the SL type of its kind and material (the game's first, ravitems.same_weapon);
    the rest the SL type most of ITEMS.BIN's PAIRS give it (SL_OBJECTS' and OBJECTS' records), else GEAR_FIXES'.
    OBJECTS: the Loader's copy (its type table the mod's: ravager.mod_types_table)."""
    import collections
    from . import game, greyscale, ravager, ravitems, spritegear as sg
    table = objects.get(ravager.TYPES_CHUNK, b"")
    wotr_table = ravager.mod_types_table(ravager.materialled_table(table)) if table else b""
    sl_count = len(sl_table) // ravitems.SL_TYPE_SIZE
    seen: Dict[int, collections.Counter] = collections.defaultdict(collections.Counter)
    for sl, w in pairs.items():
        a, b = ravitems._first_record(sl_objects, sl), ravitems._first_record(objects, w)
        if a is not None and b is not None and len(b) > 0x0B:
            seen[struct.unpack_from("<H", b, 0x0A)[0]][struct.unpack_from("<H", a, 0x0A)[0]] += 1
    kinds = ravager.rav_kinds()

    def material(sl_type):
        m = ravitems.sl_material(sl_table, sl_type)
        return 4 if m is None or m < 0 else m  # (spritegear's metal, as sprites.worn's for a type it can't read)
    out: Dict[int, Tuple[int, int]] = {}
    for w in range(len(wotr_table) // ravager.TYPE_SIZE):
        sl = None
        if ravager.GAME_TYPES <= w < ravager.EXTRA_FIRST:
            sl = game.GAME_TYPES + w - ravager.GAME_TYPES
        elif w >= ravager.EXTRA_FIRST and w - ravager.EXTRA_FIRST < len(ravager.SL_EXTRA_TYPES):
            sl = ravager.SL_EXTRA_TYPES[w - ravager.EXTRA_FIRST]
        elif w == ravager.GLOVES_OWN:
            sl = ravager.SL_GLOVES_TYPE
        elif w == ravager.GREY_ARMS_OWN:
            sl = greyscale.ARMS_TYPE
        elif w == ravager.DRAKE_SHIELD_OWN:
            sl = ravager.DRAKE_SHIELD_TYPE
        elif ravager.KREEN_OWN <= w < ravager.KREEN_OWN + len(game.KREEN_TYPES):
            sl = game.KREEN_TYPES[w - ravager.KREEN_OWN]
        elif w in kinds:
            sl = next((t for t in range(sl_count) if t in ravitems.sl_kinds()
                       and ravitems.same_weapon(t, sl_table, w, wotr_table)), None)
            if sl is None:  # (a kind SL has in no type of this material: its kind's first, the sequel's material)
                sl = next((t for t in range(sl_count) if ravitems.sl_kinds().get(t) == kinds[w]), None)
        if sl is None and seen.get(w):
            armour = [t for t, _ in seen[w].most_common() if t in sg.ARMOUR]  # (an armour piece's pairs: the
            sl = armour[0] if armour else seen[w].most_common(1)[0][0]  # pieces, not a shield sold with them)
        if sl is None and w in GEAR_FIXES:
            sl = GEAR_FIXES[w]
        if sl is not None:
            if w in kinds and sl not in ravitems.sl_kinds():
                continue
            m = ravitems.wotr_material(wotr_table, w) if w in kinds else None
            out[w] = (sl, m if m is not None and m >= 0 else material(sl))
    return out


def item_glow(objects: gff.Chunks, item: bytes) -> int:
    """Which of spritegear.GLOWS a magic ITEM (the sequel's record) glints in: its icon's run in OBJECTS (the
    Loader's copy: the colours it shimmers in in the inventory), else the blue (as sprites.item_glow)."""
    from . import ravshine, sequelicons, spritegear as sg
    icon = ravshine.icon_of(objects, -struct.unpack_from("<h", item, 0)[0])
    picture = objects[("BMP ", icon)] if icon is not None else None
    try:
        run = ravshine.run_of(sequelicons.decode(picture)) if picture else None
    except (ValueError, IndexError, struct.error):
        run = None
    return GLOW_OF[ravshine.COLOUR[run]] if run is not None else sg.BLUE_GLOW


def worn(gd, member: int, types: Dict[int, Tuple[int, int]], objects: gff.Chunks, inventory=None):
    """What a party member of the sequel wears, by Shattered Lands' rule (sprites.worn_gear; its item fields
    game.py's, as the dice log has rebound them to the sequel's): each item's type the SL type of TYPES
    (gear_types; a type TYPES hasn't is left out), its glint item_glow's."""
    from . import areaitems, game, sprites, spritegear as sg
    inventory = inventory or {}
    items, layers = areaitems.dressed(gd._worn(member), inventory, game.ITEM_SLOT)

    def read(item, _):
        kind = types.get(struct.unpack_from("<H", item, game.ITEM_TYPE)[0])
        shell = inventory.get(str(-struct.unpack_from("<h", item)[0]), {}).get("shell")
        return (kind[0], sg.SHELL) if kind and shell else kind
    gear, armour = sprites.worn_gear(items, read, lambda item: item_glow(objects, item), sequel=True, made=inventory)
    return {**gear, **layers}, armour


class RavDresser:
    """Keeps the sequel's party figures in their class outfits in the running game: their pictures written into
    the Loader's OBJEX2.GFF (COPY_FILE), and the game made to load them from there."""

    def __init__(self, gd, sources: Sources, copy_file: str):
        from . import areaitems, idle, loadgate
        self.waker = idle.Waker(gd, True)
        self.inventory = areaitems.active(copy_file, "wotr")
        self.gd, self.sources, self.copy_file = gd, sources, copy_file
        self.own_colors = owncolors.Added(os.path.dirname(copy_file))
        self.shines = shines.Added(os.path.dirname(copy_file), True)
        self.painted = colors.Added(os.path.dirname(copy_file), True)
        self.copy = gff.CopyIndex(copy_file, ("BMP ", "CBMP", "SCMD"),  # (the party pictures' places and room)
                                  loadgate.LoadGate(gd, CACHE_SEG, CACHE_OFF, CACHE_COUNT, loadgate.WR_CLOCK))
        self.objects: Dict[int, int] = {}  # party object: its picture
        self.shown: Dict[int, object] = {}  # picture: the look (object, role, gear, armour, age) it shows in the copy
        self._built: Dict[Tuple[int, object], Tuple[bytes, bytes]] = {}
        self.copy_objects: gff.Chunks = {}  # (the copy's chunks: the gear's types and icons)
        self.types: Dict[int, Tuple[int, int]] = {}  # (gear_types)
        self.drawn: Dict[int, int] = {}  # party member: the picture they are drawn from (their figure's, or a spare)
        self._reloads: Set[int] = set()  # pictures written to the copy whose _reload hasn't finished yet (a short
        # read stopped it): tried again each pass until it does, so the game never keeps drawing the old picture
        self._changing: Dict[int, bytes] = {}  # druid's object: its walking picture, for its changes (shapeanim.dress)

    def _check_copy(self) -> bool:
        """The copy's index read (again, if the Loader has written it anew since: then it shows the plain
        pictures, and its party objects are read again). Whether there is a copy to dress."""
        ok, data = self.copy.refresh()
        if data is not None:
            try:
                self.copy_objects = gff.read_gff(data)
                self.objects = party_pictures(self.copy_objects)
            except (gff.GffError, struct.error):
                self.copy.forget()
                return False
            try:
                self.types = gear_types(self.sources.sl, self.copy_objects, self.sources.sl_table, self.sources.pairs) \
                    if self.sources.sl_table else {}
            except (ValueError, IndexError, KeyError, struct.error):
                self.types = {}
            self.shown, self._built, self._reloads, self._changing = {}, {}, set(), {}
            self.sources.pics.breathe(self.copy_objects)
            self.waker.learn(self.copy_objects)
        return ok

    def wanted(self) -> Dict[int, Tuple[int, Tuple[int, Optional[str], Tuple, Tuple[int, ...], int]]]:
        """{picture: (the party member drawn from it, their look: their figure's object, the class outfit it is
        drawn in, its gear, its armour (worn's, gear as sorted pairs), their age category)}: the first member with
        each figure drawn from the figure's own picture, any other from the spare of their place (SPARES, when
        the copy has them)."""
        from . import greyhair
        out: Dict[int, Tuple[int, Tuple[int, Optional[str], Tuple, Tuple[int, ...], int]]] = {}
        taken = set()
        for member in range(PARTY_SIZE):
            rec = self.gd.creature(member)
            if len(rec) <= CREATURE_FIGURE + 1 or not any(rec):
                continue
            obj = PARTY[0] + struct.unpack_from("<H", rec, CREATURE_FIGURE)[0]
            if obj not in PARTY or obj not in self.objects:
                continue
            picture = self.objects[obj]
            if obj in taken:
                picture = SPARES[member]
                if ("BMP ", picture) not in self.copy.places:  # (a copy from before the spares)
                    continue
            taken.add(obj)
            options = {"inventory": self.inventory} if getattr(self, "inventory", None) else {}
            gear, armour = worn(self.gd, member, self.types, self.copy_objects, **options) if self.types else ({}, ())
            out[picture] = (member, (obj, self.sources.role(obj, self.gd.sheet(member)), tuple(sorted(gear.items())),
                                     armour, greyhair.stage_of(self.gd, member)))
        return out

    def _reload(self, picture: int) -> None:
        """PICTURE taken out of the game's cache and every map thing drawn with it given no slot: the game
        loads it anew from the copy and draws it."""
        g, gd = self.gd.guest, self.gd
        count, = struct.unpack("<H", g.read(gd.ds * 16 + CACHE_COUNT, 2))
        base = (gd.load_seg + CACHE_SEG) * 16 + CACHE_OFF
        for k in range(min(count, CACHE_MOST)):
            number, = struct.unpack("<H", g.read(base + k * CACHE_ENTRY, 2))
            if number == picture:
                g.write(base + k * CACHE_ENTRY, struct.pack("<H", STALE))
        for n in range(PARTY_SIZE):
            at = gd.ds * 16 + THINGS + n * THING_SIZE
            if struct.unpack("<H", g.read(at + THING_PICTURE, 2))[0] == picture:
                g.write(at + THING_SLOT, struct.pack("<H", WR_NONE))

    def _load_again(self, pictures: Iterable[int]) -> None:
        """PICTURES, written into the copy, loaded anew: _RELOADS holds each till its _reload is through."""
        self._reloads.update(pictures)
        for picture in pictures:
            self._reload(picture)
            self._reloads.discard(picture)

    def _point(self) -> List[int]:
        """Each party member's map thing (things 0-3, the member's own) drawn from the picture wanted gives them
        where it names another of the party's (the figure's own, which the game puts back as it makes the thing,
        or a spare): that picture named at +19h and the slot emptied, so that the game loads it and draws from it
        at once. The members re-pointed."""
        from . import sprites
        g, gd = self.gd.guest, self.gd
        party = set(self.objects.values()) | set(SPARES)
        moved = []
        things = gd.combatants()
        for n in range(PARTY_SIZE):
            member = things.get(n)
            want = self.drawn.get(member) if member is not None else None
            if want is None:
                continue
            at = gd.ds * 16 + THINGS + n * THING_SIZE
            picture, = struct.unpack("<H", g.read(at + THING_PICTURE, 2))
            if picture != want and picture in party:
                g.write(at + THING_PICTURE, struct.pack("<H", want))
                g.write(at + THING_SLOT, struct.pack("<H", WR_NONE))
                moved.append(member)
            built = self._built.get(self.shown.get(want))
            if picture in party and built is not None and not gd.in_combat():
                sprites.stood_right(g, at, THING_SLOT, built)
        return moved

    def writable(self) -> List[Tuple[int, int]]:
        """What update writes in the game's memory (ravlog's _writable)."""
        gd = self.gd
        return [((gd.load_seg + CACHE_SEG) * 16 + CACHE_OFF, CACHE_MOST * CACHE_ENTRY), *self.waker.writable()]

    def update(self, beasts: Collection[int] = ()) -> List[int]:
        """Each party member's figure in their outfit, where it has changed, and their things drawn from the picture
        that shows it. The pictures written. BEASTS: members in a beast's shape, whose gear is put by: left as they were."""
        from . import shapeanim
        if not self._check_copy():
            return []
        self.waker.update()
        changed = []
        for picture in sorted(self._reloads):  # (a reload a short read stopped: the copy already has the picture)
            self._reload(picture)
            self._reloads.discard(picture)
            changed.append(picture)
        wanted = self.wanted()
        self.drawn = {member: picture for picture, (member, _) in wanted.items()}
        for picture, (member, look) in wanted.items():
            if self.shown.get(picture) == look or member in beasts:
                continue
            built = self._built.get(look)
            if built is None:
                if len(self._built) > BUILT_KEPT:
                    self._built.clear()
                obj, role, gear, armour, stage = look
                built = self._built[look] = self.sources.pictures(obj, role, dict(gear), armour, stage)
            chunks = {("BMP ", picture): built[0], ("CBMP", picture): built[1]}
            if picture in SPARES:  # (the figure's script: the sequel's is SCMD <picture>)
                script = self.copy_objects.get(("SCMD", self.objects[look[0]]))
                if script:
                    chunks[("SCMD", picture)] = script
            self.own_colors.add()
            self.shines.add()
            self.painted.add()
            if picture not in self.shown and self.copy.holds(chunks):
                self.shown[picture] = look  # (dressed so before a reconnect: the game has them, nothing to load
                continue  #  anew, so a reconnect takes no new cache slots: Shattered Lands' _same_in_copy)
            if not self.copy.write(chunks):
                continue
            self.shown[picture] = look  # (before the reload: were it left out, the next pass's reconnect
            # shortcut above would find the copy holding it and take it for loaded)
            if look[1] == shapeanim.ROLE and look[0] in shapeanim.FIGURES:  # (its change into a beast begins so)
                self._changing[look[0]] = built[0]
            self._load_again([picture])
            changed.append(picture)
        for figure, walk in list(self._changing.items()):
            again = shapeanim.dress(self.copy, figure, walk, wake=True)
            if again is not None:  # (else tried again in the next pass)
                del self._changing[figure]
                self._load_again(again)
                self.own_colors.add()
                self.shines.add()
                self.painted.add()
        self._point()
        return changed
