"""The party's map sprites with what each character wears (spritegear.py), in the running game.

The party are objects 300-313 (SEGOBJEX's OJFF chunks): object 300 + the figure picked at character
creation (the creature's +18h). An object's word +0Ch names its walking picture (a BMP chunk), its
combat picture the next chunk. In the Loader's copy of SEGOBJEX (icons.write_objects) each of the
14 objects gets a pair of its own, SPRITE_BASE on: the game's own pictures with room round them
(gear sticks out), each with room kept free after it in the file (not in its length).

The game loads a picture from the file when it first needs it (DSUN.EXE 25FA6h), keeping it in a
table of the pictures it has (PICTURE_TABLE: 16 bytes each, +0 the picture's number, +2 its
length), and draws a figure's whole picture each time: so a picture's length is what drawing it
costs, and the Loader's are exactly as long as they need be. When a party member's worn items
change, the Loader writes their object's two pictures, dressed, into its copy of the file beside the
old and has the file's index name them (where the game reads a picture's place and length each time
it loads one: gff.CopyIndex, loadgate), puts each where the game already keeps the old one, or in a
cell of its picture store it no longer uses (Dresser._in_store: no new slot taken), else takes the
old one out of the game's table (its number changed to STALE: the game frees it itself, as any it
no longer draws) for the game to
load the new one into a new slot, and empties the member's slots on the map, so the game draws the
new ones at once (in a few milliseconds, as fast as writing them into its memory).

Two party members of the same race and sex share an object, and the game loads a picture once and
draws everyone with it. So the copy also has a spare pair for each party place (SPARES, after the
14), each with room for any model: a member whose figure an earlier member already has is drawn in
the spare pair of their place. Each thing on the map (the table at MAP_ENTRIES, one entry per
combatant) names the picture it is drawn with (+18h, the walking one; its combat one is the next)
and the slot in the game's table it is drawn from (+0Fh). The Loader names the member's spare
picture there and empties the slot, and the game loads the picture itself and draws them with it
at once. The same puts right a save from before the copy, whose party still names the game's own
pictures.
"""

import collections
import os
import struct
from typing import Callable, Collection, Dict, List, Optional, Sequence, Set, Tuple

from . import (art, classoutfits, colors, figures, game, gff, greyhair, halfelf, idlebreath, idlepeople, loadgate, partyweapons,
               owncolors, shines, spritegear as sg, spriteparts as sp, spriteskin)
from .game import GameData
from .files import find_file

BMP = "BMP "  # (the pictures' chunk type, in the copy's index: gff.CopyIndex)
SPRITE_BASE = 2450  # (pairs: object 300's walking picture 2450, its combat one 2451, ...)
PARTY_OBJECTS = range(300, 314)
PARTY_CREATURES = range(32000, 32000 + game.PARTY_SIZE)  # (the ready-made party's own objects)
SPARES = range(314, 314 + game.PARTY_SIZE)  # (each party place's spare pair: 314 + the member)
SHEET_NUMBER = 0x10  # in a character's sheet: their number (a word), 0 in an empty place
TSR_SMALL_PICS = 1893  # DSCLOG's header: each member's walking picture for their small figure (SMALL_FIGURE)
# Things on the map: 32 bytes each, by combatant; +0Fh the picture-cache slot it is drawn from,
# +18h its walking picture's number
MAP_ENTRIES, MAP_ENTRY_SIZE, MAP_SLOT, MAP_PICTURE = 0x6694, 32, 0x0F, 0x18
# ... and where on its frame it stands (+7h half the width, +8h the height), which frame that is (+11h) and its
# size (+12h, +13h). Each step of a figure's script sets them anew, so a figure's frames may differ in their room
# (partyweapons.room), as long as it is the same on both sides and none is below the feet
MAP_ANCHOR = 0x07
THING_PLACE = 3  # (where its frame is drawn, x and y, words; its anchor after them: both games)
MAP_FLAGS, MAP_CHANGED = 0x00, 0x01  # (+0: bit 0 marks it changed, for the game to draw again)
# A thing whose slot is NO_SLOT the game gives one as it goes through them (DSUN.EXE 23232h): its
# picture loaded into the cache (the walking one, or the combat one in a fight pose), and drawn
NO_SLOT = 0xFFFF
OJFF_PICTURE, OJFF_SCRIPT = 0x0C, 0x0E
SCRIPT_SLOTS, SCRIPT_STEP, SCRIPT_FIGHTING = 36, 8, 0x20
CREATURE_FIGURE = 0x18
PAD, WEAVE = 10, 12  # (padding)
ROOM = 2  # the room in the file for a picture, of its plain size (the bulkiest outfit: 1.69)
# The game's table of the pictures it has loaded (DSUN.EXE: segment 3E60h of its image), how many
# it has (DS:1F84h, at most 300), and the number a picture is given to take it out of the table
PICTURE_TABLE_SEG, PICTURE_COUNT, PICTURE_ENTRY, PICTURES_MOST = 0x3E60, 0x1F84, 16, 300
STALE = 0xFFFE
# A picture's place in the game's store (+6, signed: none if negative) and its length (+2). The
# game keeps every picture it loads in a store of fixed size (STORE_SIZE: DSUN.EXE 60D9Bh, the
# memory handle at DS:4C33h), each new slot's place right after the last one's, and takes neither
# a slot nor its room back but when an area is loaded (1DBD:06BEh): a picture taken out (STALE)
# keeps both, and its outfit loaded anew takes another slot at the end. Past the store's end the
# game's write fails unseen (25FA6h doesn't look at it): the picture is drawn while it stays in
# memory, and once let go can't be read back (25D6Ah), which keeps the memory it took to read it
# into each time the figure is drawn, till the others can't be loaded either: the party's and
# the monsters' figures not drawn, an opened screen (the inventory) bringing them back for a while.
# So the Loader reuses the store's cells (Store, Dresser._in_store), and where it can't, a dressing
# is left till the next area (the figure as it was) unless the store and the table keep room for
# it and for the game's own (_room_for).
SLOT_LENGTH, SLOT_PLACE = 0x02, 0x06
STORE_SIZE = 0x1B5000  # (the game's own is 0xB5000: gamepatch "picture_store")
STORE_SPARE, SLOTS_SPARE = 0x10000, 24  # (left for the game's own new pictures: a monster's, a spell's)
# The store is a handle of the game's paged memory manager (handle table DS:47FAh, 14 bytes: +0 the
# first page link, +2 its id, the handle's high word, +4 its size; the page directory cached in
# DIR_COUNT blocks at DS:42D2h, each +2 key A+1, +4 key B, +8 64 entries of (descriptor, next
# link), a link A<<12 | B<<6 | entry (17342h); a descriptor backend<<12 | page). Its 16 KB pages are
# on backend 0, an XMS block (the backend's write 1187:04B0h moves with the XMS driver's function
# 0Bh), which in DOSBox is guest RAM above 1 MB in one piece (at 110000h). The game finds a picture
# by its number (25FA6h) and appends a slot only for a number it hasn't, so a slot can be given
# another picture by writing the store's bytes at its place (+6, its room +2) and its number. Never
# a slot's length (+2: the memory the game frees, 26701h) nor a picture in memory (the game moves
# its pictures' memory, 262C3h) is written.
STORE_HANDLE, HANDLES, HANDLE_SIZE = 0x4C33, 0x47FA, 14
DIR_BLOCKS, DIR_BLOCK, DIR_COUNT, DIR_ENTRIES = 0x42D2, 0x108, 5, 8
BACKEND_WRITE, XMS_WRITE = 0x4854, (0x1187, 0x04B0)
STORE_PAGE, HIGH_MEMORY = 0x4000, 0x100000
SLOT_FAR, SLOT_FLAGS, IN_MEMORY = 0x0A, 0x0E, 2
CHECKED_MOST = 32  # (in-memory pictures the store's place is checked against when found)


def handle_pages(gd: GameData, handle_at: int, expected: int) -> Optional[List[int]]:
    """The pages of the paged memory handle at DS:HANDLE_AT (of EXPECTED size, on the XMS backend:
    Store), or None."""
    g, d = gd.guest, gd.ds * 16
    handle, = struct.unpack("<I", g.read(d + handle_at, 4))
    first, hid, size = struct.unpack("<HHI", g.read(d + HANDLES + (handle & 0xFFFF) * HANDLE_SIZE, 8))
    if hid != handle >> 16 or size != expected:
        return None
    write, = struct.unpack("<I", g.read(d + BACKEND_WRITE, 4))
    if (write >> 16, write & 0xFFFF) != (gd.load_seg + XMS_WRITE[0], XMS_WRITE[1]):
        return None  # (not the XMS backend)
    blocks = {}
    for b in range(DIR_COUNT):
        at = d + DIR_BLOCKS + b * DIR_BLOCK
        blocks[struct.unpack("<HH", g.read(at + 2, 4))] = at + DIR_ENTRIES
    pages, link = [], first
    for _ in range((size + STORE_PAGE - 1) // STORE_PAGE):
        at = blocks.get(((link >> 12) + 1, (link & 0xFFF) >> 6))
        if at is None:
            return None
        desc, link = struct.unpack("<HH", g.read(at + (link & 0x3F) * 4, 4))
        if desc >> 12:
            return None
        pages.append(desc & 0xFFF)
    return pages


class Store:
    """The game's picture store, read and written where it is (DOSBox's XMS block). Anything not
    as DOSBox has it (another backend, a page not in the cached directory, no picture in memory
    whose bytes are found there: the recompiled program's XMS kept elsewhere) and it is not used:
    the Dresser takes the old way (STALE, a new slot)."""

    def __init__(self, gd: GameData):
        self.gd = gd
        self._key = None  # (the handle, the pages) the base was found for
        self.base: Optional[int] = None
        self.pages: List[int] = []

    def _pages(self) -> Optional[List[int]]:
        return handle_pages(self.gd, STORE_HANDLE, STORE_SIZE)

    def locate(self, slots) -> bool:
        """The store's pages and the XMS block's place (found again when the handle or its pages
        change): from SLOTS (Dresser._slots) in memory, whose bytes are the store's."""
        pages = self._pages()
        if pages is None:
            self.base = None
            return False
        key = (self.gd.guest.read(self.gd.ds * 16 + STORE_HANDLE, 4), tuple(pages))
        if key == self._key and self.base is not None:
            self.pages = pages
            return self._still(slots)
        self.pages, self.base, self._key = pages, None, key
        mem = None
        cands = None
        for num, length, place, far, flags in slots:
            if not flags & IN_MEMORY or place < 0 or length < 64 or num in (STALE, NO_SLOT):
                continue
            n = min(64, STORE_PAGE - place % STORE_PAGE)
            if n < 32:
                continue
            if mem is None:
                mem = self.gd.guest.read(HIGH_MEMORY, self.gd.guest.size - HIGH_MEMORY)
            probe = self.gd.guest.read(far, n)
            x = self._offset(place)
            hits, i = set(), mem.find(probe)
            while i >= 0:
                hits.add(HIGH_MEMORY + i - x)
                i = mem.find(probe, i + 1)
            cands = hits if cands is None else cands & hits
            if len(cands) == 1:
                self.base = cands.pop()
                if self._still(slots, CHECKED_MOST):  # (every page where its pages say: one piece)
                    return True
                self.base = None
                return False
            if not cands:
                return False
        return False

    def _still(self, slots, most: int = 1) -> bool:
        """The base found still the store's: the first bytes of MOST in-memory pictures there, each
        at both ends (all if MOST is 0)."""
        checked = 0
        for num, length, place, far, flags in slots:
            if flags & IN_MEMORY and place >= 0 and length >= 16 and num not in (STALE, NO_SLOT):
                g = self.gd.guest
                if self.read(place, 16) != g.read(far, 16) or \
                        self.read(place + length - 16, 16) != g.read(far + length - 16, 16):
                    return False
                checked += 1
                if checked == most:
                    break
        return True  # (none in memory: the inventory open; the handle and pages are as they were)

    def _offset(self, place: int) -> int:
        return self.pages[place // STORE_PAGE] * STORE_PAGE + place % STORE_PAGE

    @staticmethod
    def _pieces(place: int, n: int):
        while n > 0:
            take = min(n, STORE_PAGE - place % STORE_PAGE)
            yield place, take
            place += take
            n -= take

    def read(self, place: int, n: int) -> bytes:
        return b"".join(self.gd.guest.read(self.base + self._offset(p), k) for p, k in self._pieces(place, n))

    def write(self, place: int, data: bytes) -> None:
        done = 0
        for p, k in self._pieces(place, len(data)):
            self.gd.guest.write(self.base + self._offset(p), data[done:done + k])
            done += k


# Seconds after a picture is loaded anew to have the view drawn again: the shadows are drawn on the
# floor before the figures, and while the game loads the new picture its figure casts none
REDRAW_AFTER = 0.3

# The slots (game.EQUIP_SLOTS) and what spritegear makes of them
HANDS = {"right hand": "right", "left hand": "left", "missile": "missile", "ammo": "ammo",
         "head": "helm", "cloak": "cloak", "foot": "boots", "waist": "belt"}
ARMOUR_SLOTS = ("chest", "arm", "legs")


def picture_ids(obj: int) -> Tuple[int, int]:
    walk = SPRITE_BASE + 2 * (obj - PARTY_OBJECTS[0])
    return walk, walk + 1


def pair_free(chunks, obj: int) -> bool:
    """Whether the game's SEGOBJEX (CHUNKS) leaves both of OBJ's picture numbers (picture_ids) free: a
    changed copy of the game may use them for its own people, whose pictures the Loader then leaves as
    they are, and OBJ keeps the game's own look (#867)."""
    return not any(("BMP ", p) in chunks for p in picture_ids(obj))


def encode_frames(frames: List[sg.Rows]) -> bytes:
    """A picture chunk of FRAMES (the game's format: art.decode_frame reads it back)."""
    from .icons import encode
    bodies = [encode(f)[10:] for f in frames]
    head = 4 + 2 + 4 * len(bodies)
    offsets, pos = [], head
    for b in bodies:
        offsets.append(pos)
        pos += len(b)
    return struct.pack("<IH", pos, len(bodies)) + b"".join(struct.pack("<I", o) for o in offsets) + b"".join(bodies)


def padding(room: int) -> int:
    """How far round a frame to draw for ROOM: a whole number of WEAVE more than PAD, so that a pattern counted from
    the drawing's corner (every second, third or fourth pixel of a cloth or a shine) falls the same in every frame."""
    return PAD + WEAVE * -(-max(0, room - PAD) // WEAVE)


def frame_sizes(chunk: bytes) -> List[Tuple[int, int]]:
    """(width, height) of each of a picture CHUNK's frames."""
    count, = struct.unpack_from("<H", chunk, 4)
    return [struct.unpack_from("<HH", chunk, offset) for offset in struct.unpack_from(f"<{count}I", chunk, 6)]


def standing(guest, shown_at: int, pictures: Sequence[bytes]) -> Optional[Tuple[int, int, int]]:
    """The frame, width and height a figure on the map should have (those bytes SHOWN_AT in GUEST's memory) when it comes
    from a save made with pictures of another size (the game's own, an earlier Loader's): the frame it shows now, of
    its walking and fighting PICTURES. None if it has them already."""
    shown = guest.read(shown_at, 3)
    frame, width, height = shown
    walk, fight = (frame_sizes(picture) for picture in pictures)
    if any(frame < len(sizes) and sizes[frame] == (width, height) for sizes in (walk, fight)):
        return None
    if frame == partyweapons.SMALL:
        frame = partyweapons.STANDING
    if frame >= len(walk) or guest.read(shown_at, 3) != shown:  # (read as the game stepped)
        return None
    return (frame, *walk[frame])


def stood_right(guest, thing: int, slot: int, pictures: Sequence[bytes]) -> bool:
    """A figure on the map (THING, its picture's slot at +SLOT) from a save made with PICTURES of another size
    (standing), standing where its next step will put it. Whether it stood elsewhere. Both games."""
    stood = standing(guest, thing + slot + 2, pictures)
    if stood is None:
        return False
    frame, width, height = stood
    for at, data in stood_writes(guest, thing, slot, (frame, width // 2, height, width, height)):
        guest.write(at, data)
    return True


def stood_writes(guest, thing: int, slot: int, stood: Sequence[int]) -> List[Tuple[int, bytes]]:
    """What draws the map THING (its picture's slot at +SLOT) as STOOD (its frame, the point of that it stands on, and its
    size) on the square it is on, before its script's next step: (address, bytes) pairs. Both games."""
    frame, x, y, wide, high = stood
    feet = struct.unpack("<hh", guest.read(thing + slot - 6, 4))
    return [(thing + THING_PLACE, struct.pack("<hhBB", feet[0] - x, feet[1] - y, x, y)),
            (thing + slot + 2, bytes((frame, wide, high)))]


def trimmed(rows: sg.Rows, pad: int, layer: int, combat: bool, frame: int) -> sg.Rows:
    """ROWS, LAYER's FRAME drawn with PAD all round, cut down to the room the picture keeps (partyweapons.room)."""
    side, top = partyweapons.room(layer, combat, frame)
    cut = pad - side
    return [r[cut:len(r) - cut] for r in rows[pad - top:]]


def capacity(frames: List[sg.Rows], layer: int, combat: bool, breath: Sequence[int] = ()) -> int:
    """The room for any outfit and weapons on LAYER's frames: ROOM times the plain picture's size (with the frames
    more that those standing in BREATH go on with: Pictures.breath)."""
    kept = []
    for f, rows in enumerate(frames if combat else list(frames) + frames[:1]):  # (partyweapons.STANDING)
        pad = max(partyweapons.room(layer, combat, f))
        kept.append(trimmed(sg.padded(rows, pad), pad, layer, combat, f))
    if not combat:
        kept += [kept[f] + kept[f][-1:] for f in breath for _ in range(2 + idlepeople.POSES)]
    return int(len(encode_frames(kept)) * ROOM)


def standing_script(script: bytes) -> bytes:
    """The party's SCMD SCRIPT (both games' form: 36 words, then steps of 8 bytes, +0 the frame, +2 flags: 20h the
    fighting picture's) with the figure standing toward the viewer in the frame of its own (partyweapons.STANDING)."""
    out = bytearray(script)
    for at in range(SCRIPT_SLOTS * 2, len(out) - SCRIPT_STEP + 1, SCRIPT_STEP):
        if out[at] == partyweapons.SMALL and not out[at + 2] & SCRIPT_FIGHTING:
            out[at] = partyweapons.STANDING
    return bytes(out)


HELD, HUNG = ("right", "left", "torch"), ("missile", "ammo", "lantern")  # (the gear that doesn't bend as the body breathes)
BREATH = (1, 2, partyweapons.STANDING)  # the party standing: away, from the side and toward (idle.SIDES)


class Pictures:
    """The game's own pictures each party object's are made from, and the template cloak. Elves
    have pointed ears and half-elves their own figures (figures.py; their switch went after 2.18);
    where those can't be made, a half-elf is the game's figure in its own colours (halfelf.py)."""

    def __init__(self, chunks, breath: bool = False):
        self.chunks = chunks
        self.breath: Tuple[int, ...] = BREATH if breath else ()  # (the frames that go on breathing: idle.dressed)
        self.outfit_models = {model for model in classoutfits.MAP_OUTFITS.values() if classoutfits.supports(chunks, model)}
        self.frames: Dict[int, List[sg.Rows]] = {}
        self.made: Dict[Tuple[int, bool], Optional[Tuple[int, List[sg.Rows], List[Optional[sg.Own]]]]] = {}

    def breathe(self, copy: gff.Chunks) -> None:
        """The walking pictures with the frames that breathe, or without, as the COPY they go into has its figures."""
        from . import idle
        self.breath = BREATH if idle.breathes(copy) else ()

    def margins(self, figure: int, combat: bool, frame: int) -> Tuple[int, int]:
        """How much wider (on each side) and taller than the game's own a FRAME of FIGURE's walking (or COMBAT)
        picture is."""
        layer = figure if figure in classoutfits.HALF_ELF_SOURCES else self.model(figure)
        return partyweapons.room(layer, combat, frame)

    def supports_outfits(self, figure, model):
        if figure in classoutfits.HALF_ELF_SOURCES:
            return (model is not None and model == self.model(figure)
                    and classoutfits.HALF_ELF_SOURCES[figure] in self.outfit_models)
        return model in self.outfit_models and classoutfits.MAP_OUTFITS.get(figure) == model

    def model(self, obj: int) -> Optional[int]:
        rec = self.chunks.get(("OJFF", obj))
        return struct.unpack_from("<H", rec, OJFF_PICTURE)[0] if rec else None

    def own(self, picture: int) -> List[sg.Rows]:
        if picture not in self.frames:
            d = self.chunks[("BMP ", picture)]
            n, = struct.unpack_from("<H", d, 4)
            self.frames[picture] = [[list(r) for r in art.decode_frame(d, f)[2]] for f in range(n)]
        return self.frames[picture]

    def spare_capacity(self, combat: bool) -> int:
        """A spare picture's size: room for any model's."""
        sizes = [capacity(self.own(m + combat), m, combat, self.breath) for m in sp.MODELS if ("BMP ", m + combat) in self.chunks]
        for figure in (halfelf.MAN, halfelf.WOMAN):  # (their own figures)
            model = self.model(figure)
            if model is not None and ("BMP ", model + combat) in self.chunks:
                sizes.append(capacity(self.base(model, figure, combat)[1], figure, combat, self.breath))
        return max(sizes)

    def base(self, model: int, figure: int, combat: bool) -> Tuple[int, List[sg.Rows], List[Optional[sg.Own]]]:
        """What FIGURE's walking (or COMBAT) pictures are made from: (the model, its frames, and
        for each what the gear can't read from it, sg.Own): the game's own (MODEL's), or a
        half-elf's own figure (figures.py), where the file has the pictures it is made from."""
        key = (figure, combat)
        if key not in self.made:
            self.made[key] = None
            made = figures.HalfElfMan if figure == halfelf.MAN else figures.HalfElfWoman if figure == halfelf.WOMAN else None
            source = figures.ELF_MAN if figure == halfelf.MAN else figures.HUMAN_WOMAN
            if made is not None and all(("BMP ", source + c) in self.chunks for c in (0, 1)) and sg._LIGHT:
                try:
                    maker = made(self.own(source), self.own(source + 1))
                    frames = maker.frames(combat)
                    owns = [figures.own(maker, f, combat, rows, source) for f, rows in enumerate(frames)]
                    self.made[key] = (source, frames, owns)
                except (ValueError, IndexError, KeyError, TypeError, ZeroDivisionError, struct.error):
                    self.made[key] = None  # (the game's own, in the half-elf's colours: halfelf.py)
        if self.made[key] is not None:
            return self.made[key]
        frames = self.own(model + combat)
        return model, frames, [None] * len(frames)

    def build(self, obj: int, combat: bool, gear: Dict[str, Tuple[int, ...]], armour: Tuple[int, ...],
              model: Optional[int] = None, figure: Optional[int] = None, stage: int = 0, role: Optional[str] = None,
              only: Optional[int] = None, colours: Callable = spriteskin.shattered, areas: str = "sl") -> bytes:
        """The object's walking (or COMBAT) picture in this outfit (a spare (SPARES): MODEL's, in
        FIGURE's looks: a half-elf's are their own, figures.py and halfelf.py; an elf has pointed
        ears), the hair greyed for age category STAGE (greyhair.py). With ONLY, that frame of the
        picture alone (partyweapons.SMALL for the creation screen's figure: creationfigure.py).
        COLOURS go on before encoding, so that Ravager can tell skin from equipment painted with the
        same index; there the areas' own things have the drawings of AREAS "wr"."""
        model = self.model(obj) if model is None else model
        figure = obj if figure is None else figure
        fitted = self.supports_outfits(figure, model)
        eligible = role and fitted
        model, frames, owns = self.base(model, figure, combat)
        own = self.made.get((figure, combat)) is not None  # (a half-elf's own figure)
        cloaks = self.own(sg.CLOAK_MODEL + combat)
        out = []
        layers = model
        if figure in classoutfits.HALF_ELF_SOURCES:
            eligible = eligible and own and role in classoutfits.HALF_ELF_ROLES.values()
            layers = figure
        elif model in classoutfits.FITTED_RACES:
            roles = classoutfits.FITTED_ROLES[classoutfits.FITTED_RACES[model]]
            eligible = eligible and role in roles.values()
        costumes = classoutfits.frames(role, combat, layers) if eligible else None
        extra = {k: v for k, v in gear.items() if k.startswith("area-")}
        if extra:
            from . import areaitems
            gear = {k: v for k, v in gear.items() if k not in extra}

        def dress(f: int, worn: Dict[str, Tuple[int, ...]], carried: Dict) -> sg.Rows:
            """Frame F in the outfit with WORN, and what the areas' own is CARRIED."""
            rows, shown = frames[f], f if f or combat else partyweapons.STANDING
            template = sg.cloak_template(cloaks[f], sg.CLOAK_MODEL, f, combat) if f < len(cloaks) else None
            side, top = partyweapons.room(layers, combat, shown)
            pad = padding(max(side, top))
            helm: Set[Tuple[int, int]] = set()  # (the helm's pixels: never greyed as hair, #1018)
            dressed = sg.armed(rows, model, f, combat, worn, pad, armour, template, owns[f],
                               costumes[f] if costumes else None, registered=fitted and (own or layers == model),
                               helm=helm)
            if not own:
                dressed = halfelf.over(dressed, rows, figure, pad)
            if model in figures.ELVES and figure not in (halfelf.MAN, halfelf.WOMAN):
                dressed = figures.ears_over(dressed, rows, model, f, combat, pad)
            if stage:  # (the hair found for greying, not the gear's: greyhair.hair)
                if owns[f] is not None:
                    shoulders = owns[f].parts.shoulders
                    hair = greyhair.own_hair(owns[f].parts.hair, rows, shoulders[0] if shoulders else None)
                else:
                    hair = greyhair.hair(rows, model, f, combat)
                    if figure == halfelf.WOMAN:  # (the game's woman in her colours: halfelf.recolour's hair)
                        hair |= halfelf._hair(rows)
                dressed = greyhair.aged(dressed, hair - helm, greyhair.look(model, figure), stage, pad)
            ready = trimmed(sg.steadied(dressed, rows, pad), pad, layers, combat, shown)
            done = [list(map(colours, row)) for row in ready]
            if carried:
                areaitems.overlay(done, carried, figure, role, combat, f, areas, (side, top))
            return done

        for f in range(len(frames)):
            if only is None or only in (f, f if f or combat else partyweapons.STANDING):
                out.append(dress(f, gear, extra))
        if not combat and only in (None, partyweapons.SMALL):
            standing, small = (partyweapons.room(layers, combat, f)[1] for f in (partyweapons.STANDING, partyweapons.SMALL))
            if only is None:
                from . import idle
                out.append(out[0])
                hung = {slot: item for slot, item in gear.items() if slot not in HELD}
                bare = {slot: item for slot, item in hung.items() if slot not in HUNG}
                hands = len(gear) - len(hung) + len(extra)
                breaths, bodies = [], []
                for shown in self.breath:
                    f, load = 0 if shown == partyweapons.STANDING else shown, None
                    if hands or len(bare) < len(hung):
                        side, top = partyweapons.room(layers, combat, shown)
                        fists = [partyweapons.fist(model, f, combat, owns[f], second) for second in (False, True)]
                        body = dress(f, bare, {})
                        load = idlebreath.Load(body, dress(f, hung, {}) if len(bare) < len(hung) else body, hands,
                                               [(x + side, y + top) for x, y in fists])
                    breaths.append(idlebreath.breath(out[shown], len(out[shown]) - len(frames[f]), len(out[shown]), load))
                    bodies.append(load and load.bare)
                out += idle.standing([out[f] for f in self.breath], breaths,
                                     idlepeople.party_poses(figure, areas == "wr"), bodies)
            out[0] = out[0][standing - small:]
        return encode_frames(out)

    def room(self, obj: int, combat: bool) -> int:
        """The room for the object's walking (or COMBAT) picture in the file (a spare's: any model's)."""
        if obj in SPARES:
            return self.spare_capacity(combat)
        model = self.model(obj)
        if model is None:
            return 0
        own = capacity(self.own(model + combat), model, combat, self.breath)
        if obj in (halfelf.MAN, halfelf.WOMAN):  # (made from another's, maybe bigger)
            own = max(own, capacity(self.base(model, obj, combat)[1], obj, combat, self.breath))
        return own


def _spare_model(chunks) -> Optional[int]:
    return next((m for m in sorted(sp.MODELS) if ("BMP ", m) in chunks and ("BMP ", m + 1) in chunks), None)


def standing_scripts(chunks, new: Dict[Tuple[str, int], bytes]) -> Dict[Tuple[str, int], bytes]:
    """The scripts (SCMD) of the party's objects with pictures of their own in NEW, as those need them
    (standing_script). A script another object uses too (a changed copy of the game: the game's own is the party's
    alone, their creatures' PARTY_CREATURES with them) stays as it is, for pictures without that frame."""
    users: Dict[int, Set[int]] = {}
    for (kind, obj), rec in chunks.items():
        if kind == "OJFF" and len(rec) >= OJFF_SCRIPT + 2:
            users.setdefault(struct.unpack_from("<H", rec, OJFF_SCRIPT)[0], set()).add(obj)
    ours = {obj for kind, obj in new if kind == "OJFF"}
    return {("SCMD", script): standing_script(chunks[("SCMD", script)]) for script, objects in users.items()
            if objects & ours and objects <= ours | set(PARTY_CREATURES) and ("SCMD", script) in chunks}


def new_chunks(chunks, breath: bool = False) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of SEGOBJEX: each party object's own pair of pictures (as the game's,
    with room for gear), the object pointing at them, and their script; the looks as Pictures has them."""
    pics = Pictures(chunks, breath)
    out = {}
    for obj in PARTY_OBJECTS:
        if pics.model(obj) is None or pics.model(obj) not in sp.MODELS or not pair_free(chunks, obj):
            continue
        walk, fight = picture_ids(obj)
        out[("BMP ", walk)] = pics.build(obj, False, {}, ())
        out[("BMP ", fight)] = pics.build(obj, True, {}, ())
        rec = bytearray(chunks[("OJFF", obj)])
        struct.pack_into("<H", rec, OJFF_PICTURE, walk)
        out[("OJFF", obj)] = bytes(rec)
    out.update(standing_scripts(chunks, out))
    spare_model = _spare_model(chunks)
    if spare_model is not None:  # (no object of their own: the Loader names them on the map)
        for obj in SPARES:
            if not pair_free(chunks, obj):
                continue
            walk, fight = picture_ids(obj)
            out[("BMP ", walk)] = pics.build(obj, False, {}, (), spare_model)
            out[("BMP ", fight)] = pics.build(obj, True, {}, (), spare_model)
    return out


def new_room(chunks, new: Dict[Tuple[str, int], bytes], breath: bool = False) -> Dict[Tuple[str, int], int]:
    """The room to keep free in the file after each of the party's pictures in NEW (new_chunks):
    up to Pictures.room in all."""
    pics = Pictures(chunks, breath)
    out = {}
    for obj in tuple(PARTY_OBJECTS) + tuple(SPARES):
        for combat, picture in zip((False, True), picture_ids(obj)):
            chunk = new.get(("BMP ", picture))
            if chunk is not None:
                out[("BMP ", picture)] = max(0, pics.room(obj, combat) - len(chunk))
    return out


# The mod's magic items whose magic is DSCLOG's or the Loader's, not a plus or a spell power: by
# their types (the Boots of Speed, the Cloak and Boots of Elvenkind, the girdles, the amulet)
MAGIC_TYPES = frozenset((game.SPEED_BOOTS_TYPE, game.ELVEN_CLOAK_TYPE, game.ELVEN_BOOTS_TYPE,
                         game.BACK_GIRDLE_TYPE, game.URNST_GIRDLE_TYPE, game.MR_AMULET_TYPE))


def _magic(item, kind: int) -> bool:
    """A plus or a power (game.item_power: the sequel's a word), or KIND (the item's Shattered Lands type) one
    of MAGIC_TYPES."""
    return struct.unpack("b", item[game.ITEM_PLUS:game.ITEM_PLUS + 1])[0] > 0 or game.item_power(item) > 0 \
        or kind in MAGIC_TYPES


def item_glow(chunks, item) -> int:
    """Which of spritegear.GLOWS a magic ITEM glows in: the one nearest its icon's colour (the
    item's picture word, negated, its object; the object's icon), else the blue."""
    from . import icons
    obj = -struct.unpack_from("<h", item, 0)[0]
    record = chunks.get(("OJFF", obj)) if chunks else None
    if not record or len(record) < icons.OJFF_ICON + 2:
        return sg.BLUE_GLOW
    picture = chunks.get(("BMP ", struct.unpack_from("<H", record, icons.OJFF_ICON)[0]))
    if not picture:
        return sg.BLUE_GLOW
    try:
        return sg.glow_for(icons.decode(picture))
    except (ValueError, IndexError, struct.error):
        return sg.BLUE_GLOW


def worn(gd: GameData, member: int, chunks=None, inventory=None) -> Tuple[Dict[str, Tuple[int, ...]], Tuple[int, ...]]:
    """What a party member wears, as spritegear takes it (worn_gear's), each item's type its own and its
    material its type record's. With the objects file's CHUNKS, each magic one glows in the colours nearest
    its icon's (item_glow); without, the fire's. One of the Loader's weapons spritegear colours as its icon
    has its name (icons.which)."""
    from .icons import which

    def read(item, typ):
        return (struct.unpack_from("<H", item, game.ITEM_TYPE)[0],
                typ[0x08] & 0x0F if len(typ) == game.ITEM_TYPE_SIZE else 4)
    glow = (lambda item: item_glow(chunks, item)) if chunks is not None else (lambda item: sg.FIRE_GLOW)
    from . import areaitems
    items, layers = areaitems.dressed(gd._worn(member), inventory or {}, game.ITEM_SLOT)
    gear, armour = worn_gear(items, read, glow, which, made=inventory)
    return {**gear, **layers}, armour


def worn_gear(items, read: Callable, glow: Callable, special: Callable = lambda item: None,
              sequel: bool = False, made: Optional[Dict] = None) \
        -> Tuple[Dict[str, Tuple[int, ...]], Tuple[int, ...]]:
    """ITEMS (GameData._worn's: index, item, type record) as spritegear takes them, the rule both games'
    figures share (ravdress.worn the sequel's): ({place: (Shattered Lands type, material[, name], glow)},
    armour). READ(item, type record): the item's (Shattered Lands type, material), None for one not drawn;
    GLOW(item): the glow of a magic one (spritegear.GLOWS); SPECIAL(item): the name of one of the Loader's
    weapons spritegear colours as its icon (spritegear.BLADE_COLOURS), else None. A magic thing (a plus, a
    power, one of MAGIC_TYPES or a spell's weapon) is MAGIC in a hand (its edge glints) and its armour type
    has MAGIC_ARMOUR and GLOW_SHIFT's bits; the quiver without arrows is left out. MADE: the areas' items
    (areaitems.active), whose maker may have chosen the shine."""
    from . import lightart, lightslot, ravitems
    from .quiver import count
    from .robes import VEILED_PLUS

    torch, lanterns = lightart.TORCH, {obj: obj for obj in lightart.LANTERNS}
    if sequel:
        torch, lanterns = ravitems.own_object(torch), {ravitems.own_object(obj): obj for obj in lanterns}
    gear: Dict[str, Tuple[int, ...]] = {}
    armour: List[int] = []
    for _, item, typ in items:
        slot = item[game.ITEM_SLOT]
        name = game.worn_slot_name(slot)
        if name is None:
            continue
        picture = -struct.unpack_from("<h", item)[0]
        if picture == torch and slot in lightslot.SLOTS[lightart.TORCH]:
            gear["torch"] = (picture, 0)
            continue
        if picture in lanterns and slot in lightslot.SLOTS[lightart.LANTERN]:
            gear["lantern"] = (picture, lightart.LANTERNS.index(lanterns[picture]))
            continue
        mapped = read(item, typ)
        if mapped is None:
            continue
        kind, material = mapped
        if name == "ammo" and kind == 62 and not count(item):
            continue
        chosen = (made or {}).get(str(picture), {})
        magic = _magic(item, kind) or kind in sg.SPELL_WEAPONS  # (Shillelagh's no plus, but a spell's)
        magic = magic and chosen.get("shine") != "none"
        story = chosen["moves"] == "color" if "moves" in chosen else shines.has_story(picture, sequel)
        more = list(shines.MORE).index(chosen["shine"]) if chosen.get("shine") in shines.MORE else None
        shine = sg.FIRE_GLOW if not magic else glow(item) + len(sg.GLOWS) * story if more is None else 2 * (len(sg.GLOWS) + more) + story
        if name in ARMOUR_SLOTS:
            if kind == game.ROBE_TYPE and VEILED_PLUS <= item[game.ITEM_PLUS] < 128:
                kind |= sg.VEILED_DYE
            armour.append(kind | (sg.shining_armour(shine) if magic else 0))
        elif name in HANDS:
            named = special(bytes(item))
            if named in sg.BLADE_COLOURS:
                gear[HANDS[name]] = (kind, material, named, shine)
            elif magic:
                gear[HANDS[name]] = (kind, material, sg.MAGIC, shine)  # (its edge glints: spritegear.GLOWS)
            else:
                gear[HANDS[name]] = (kind, material)
    if "torch" in gear:
        if any(sg.WEAPON_SHAPES.get(gear[hand][0]) == sg.SHIELD for hand in ("left", "right") if hand in gear):
            del gear["torch"]
        elif "left" in gear:
            # Either hand slot accepts the torch. Its drawing always uses the supporting fist.
            gear["right"] = gear.pop("left")
    return gear, tuple(sorted(armour))


def _same_member(before, now) -> bool:
    """Whether two of Dresser._who's are one member: in their place still, or moved (told by the name too: new
    characters share a sheet number); a new name in the same place is still them."""
    if before is None or now is None:
        return before is now
    return before[1:] == now[1:] or (before[:2] == now[:2] and before[3] == now[3])


class Dresser:
    """Keeps the party's sprites in the running game dressed in what they wear: each outfit
    written into the Loader's copy of SEGOBJEX (COPY_FILE) at its own length, and the game made to
    load it from there."""

    shines: Optional["shines.Added"] = None  # (what shines on them, for Recompiled)
    own_colors: Optional["owncolors.Added"] = None  # (and the colors the game hasn't)
    painted: Optional["colors.Added"] = None  # (and those no palette has)
    waker: Optional["idle.Waker"] = None  # (the figures of an older save set going: idle.py)

    def __init__(self, gd: GameData, objects_file: str, palette: List[Tuple[int, int, int]],
                 copy_file: Optional[str] = None):
        from .gff import GffError, read_gff
        with open(objects_file, "rb") as f:
            self.pics = Pictures(read_gff(f.read()))
        sg.set_palette(palette)
        self.gd = gd
        self.copy_file = copy_file
        from . import areaitems
        self.inventory = areaitems.active(copy_file, "sl")
        self.items = self.pics.chunks  # (where item_glow finds an item's object and icon)
        if copy_file:  # the Loader's own items and icons are only in its copy (worldgear, icons)
            try:
                with open(copy_file, "rb") as f:
                    copy = read_gff(f.read())
                # (only what differs from the game's kept: the copy is the game's file with the
                # Loader's added, so a whole second set of its chunks held 6-8 MB more all session)
                own = {k: v for k, v in copy.items() if self.pics.chunks.get(k) != v}
                del copy
                self.items = collections.ChainMap(own, self.pics.chunks)
            except (OSError, GffError, ValueError, struct.error):
                pass
        gate = loadgate.LoadGate(gd, PICTURE_TABLE_SEG, 0, PICTURE_COUNT, loadgate.SL_CLOCK)
        self.copy = gff.CopyIndex(copy_file, gate=gate) if copy_file else None  # (its pictures' places and room)
        self.shown: Dict[int, tuple] = {}  # object: the outfit its pictures in the copy show
        if copy_file:
            self.shines = shines.Added(os.path.dirname(copy_file), False)
            self.painted = colors.Added(os.path.dirname(copy_file), False)
            self.own_colors = owncolors.Added(os.path.dirname(copy_file), owncolors.HOME)
        self.request_redraw: Optional[Callable[[], None]] = None  # has the view drawn again (DSCLOG)
        self._redraw_at: Optional[float] = None  # (once pictures loaded anew are in)
        from . import idle
        self.waker = idle.Waker(gd, False)
        self.store = Store(gd)
        self._built: Dict[int, tuple] = {}  # object: (its outfit, its pictures built for it)
        # object: its pictures written to the copy whose loading anew (_in_store, _unload, _point) hasn't
        # finished (a short read stopped it): done again each pass until it does (Codex's #924)
        self._reloads: Dict[int, Dict[int, bytes]] = {}
        self._changing: Dict[int, bytes] = {}  # druid's object: its walking picture, for its changes (shapeanim.dress)
        self.reused = 0  # (pictures put in a cell of the store: for tests and the freeze report)

    def tell(self) -> None:
        """What shines on the pictures built since, and their own colors, told to Recompiled."""
        for added in (self.shines, self.own_colors, self.painted):
            if added is not None:
                added.add()

    @classmethod
    def for_game(cls, gd: GameData, game_dir: Optional[str], copy_file: Optional[str] = None) -> Optional["Dresser"]:
        """A Dresser from the game's own files (the objects and the palette), or None."""
        from .gff import GffError, read_gff
        objects = find_file(game_dir, "SEGOBJEX.GFF") if game_dir else None
        gpl = find_file(game_dir, "GPLDATA.GFF") if game_dir else None
        if not objects or not gpl:
            return None
        try:
            with open(gpl, "rb") as f:
                palette = art.palette_colours(read_gff(f.read())[("PAL ", art.PORTRAIT_PALETTE)])
            return cls(gd, objects, palette, copy_file)
        except (OSError, GffError, KeyError, struct.error, ValueError):
            return None

    def _check_copy(self) -> bool:
        """The copy's index read (again, if the Loader has written it anew since: then what it
        shows is plain). Whether there is a copy to dress."""
        if self.copy is None:
            return False
        ok, data = self.copy.refresh()
        if data is not None:
            # (the built pictures too: plain ones were chosen to fit the old copy's room, and a copy
            # with more room would hold them as they are: never dressed. Codex's #846)
            self.shown, self._built, self._reloads, self._changing = {}, {}, {}, {}
            self._worn_by = {}
            try:
                objects = gff.read_gff(data)
            except (gff.GffError, struct.error):
                objects = {}
            self.pics.breathe(objects)
            if self.waker is not None:
                self.waker.learn(objects)
        return ok

    def _room(self, picture: int) -> int:
        """The bytes the copy has for PICTURE (gff.rooms)."""
        return self.copy.rooms.get((BMP, picture), 0)

    def _write(self, pictures: Dict[int, bytes]) -> bool:
        """PICTURES ({number: chunk}) into the copy (gff.CopyIndex.write). False (the copy shows what it
        did) if the game may be loading one now, or one isn't in the copy or is longer than its room:
        the room the copy has for it, whatever Pictures reckons (the copy may have been written with the
        other LOOKS, the switch changed and the Loader connected again since)."""
        return self.copy.write({(BMP, p): chunk for p, chunk in pictures.items()})

    def _same_in_copy(self, pictures: Dict[int, bytes]) -> bool:
        """Whether the copy already holds each of PICTURES ({number: chunk}) as it is."""
        return self.copy.holds({(BMP, p): chunk for p, chunk in pictures.items()})

    def _unload(self, pictures) -> None:
        """PICTURES taken out of the game's table of those it has loaded: it loads them anew."""
        count, = struct.unpack("<H", self.gd.guest.read(self.gd.ds * 16 + PICTURE_COUNT, 2))
        if count > PICTURES_MOST:
            return
        base = (self.gd.load_seg + PICTURE_TABLE_SEG) * 16
        table = self.gd.guest.read(base, count * PICTURE_ENTRY)
        for k in range(count):
            number, = struct.unpack_from("<H", table, k * PICTURE_ENTRY)
            if number in pictures:
                self.gd.guest.write(base + k * PICTURE_ENTRY, struct.pack("<H", STALE))

    def _slots(self) -> List[Tuple[int, int, int, int, int]]:
        """The game's picture slots: (number, length, place, its memory's address, flags)."""
        count, = struct.unpack("<H", self.gd.guest.read(self.gd.ds * 16 + PICTURE_COUNT, 2))
        if count > PICTURES_MOST:
            return []
        table = self.gd.guest.read((self.gd.load_seg + PICTURE_TABLE_SEG) * 16, count * PICTURE_ENTRY)
        out = []
        for k in range(count):
            number, length, place, off, seg, flags = struct.unpack_from("<HIiHHB", table, k * PICTURE_ENTRY)
            out.append((number, length, place, seg * 16 + off, flags))
        return out

    def _in_store(self, pictures: Dict[int, bytes], dry: bool = False) -> set:
        """Of PICTURES ({number: chunk}, written in the copy), those the game will draw as they are
        now without a new slot: not loaded (the game loads the copy's), or put in a cell of its
        store (Store): a STALE slot holding just this chunk (an outfit changed back: only its number
        given back), else the picture's own slot if it is out of memory and has room (the inventory
        open: written where it is), else the smallest STALE slot out of memory with room (the chunk
        written there, the number given). The old slot, if another, is made STALE.
        Never a picture in memory written: the game's own copy of it may be moving (262C3h). DRY:
        only which could be. DOSBox is held still while the table and the store are written."""
        slots = self._slots()
        loaded: Dict[int, int] = {}
        for k in reversed(range(len(slots))):
            loaded[slots[k][0]] = k  # (the first slot with that number: the one the game finds)
        done = {p for p in pictures if p not in loaded}
        need = [p for p in pictures if p in loaded]
        store = self.store
        if not need or not store.locate(slots):
            return set() if dry else done
        plan, used = {}, set()
        for p in need:
            chunk, k = pictures[p], loaded[p]
            cell = None
            for j, (num, length, place, far, flags) in enumerate(slots):
                if num == STALE and j not in used and place >= 0 and length >= len(chunk) \
                        and store.read(place, len(chunk)) == chunk:
                    cell = (j, False)
                    break
            if cell is None and not slots[k][4] & IN_MEMORY and slots[k][2] >= 0 and slots[k][1] >= len(chunk):
                cell = (k, True)
            if cell is None:
                fits = [(length, j) for j, (num, length, place, far, flags) in enumerate(slots)
                        if num == STALE and j not in used and not flags & IN_MEMORY and place >= 0
                        and length >= len(chunk)]
                if fits:
                    cell = (min(fits)[1], True)
            if cell is not None:
                plan[p] = (k,) + cell
                used.add(cell[0])
        if dry:  # (one not loaded takes a new slot when the game draws it: not counted here)
            return set(plan)
        from .itemgate import _HELD, _pause, _resume
        proc = getattr(self.gd.guest, "proc", None)
        # (DOSBox already held by the item gate, a block of item writes open: left to the gate to
        # let go, never resumed here under it)
        paused = proc not in _HELD and _pause(proc)
        try:
            now = self._slots()
            base = (self.gd.load_seg + PICTURE_TABLE_SEG) * 16
            for p, (k, j, write) in plan.items():
                if len(now) != len(slots) or now[k][0] != p or (j != k and now[j][0] != STALE) \
                        or (write and now[j][4] & IN_MEMORY):
                    continue  # (the game changed it meanwhile: the old way, a new slot)
                if write:
                    store.write(now[j][2], pictures[p])
                if j != k:
                    self.gd.guest.write(base + j * PICTURE_ENTRY, struct.pack("<H", p))
                    self.gd.guest.write(base + k * PICTURE_ENTRY, struct.pack("<H", STALE))
                done.add(p)
                self.reused += 1
        finally:
            if paused:
                _resume(proc)
        return done

    def _area_items(self):
        return {"inventory": self.inventory} if getattr(self, "inventory", None) else {}

    def _room_for(self, size: int, slots: int = 2) -> bool:
        """Whether the game's store and table of pictures have room for SLOTS more pictures of
        SIZE bytes in all, with STORE_SPARE and SLOTS_SPARE left over (STORE_SIZE)."""
        count, = struct.unpack("<H", self.gd.guest.read(self.gd.ds * 16 + PICTURE_COUNT, 2))
        if count > PICTURES_MOST or count + slots + SLOTS_SPARE > PICTURES_MOST:
            return False
        # (the store's end in use: the furthest slot's, not the last's, which the game may have put
        # back in a hole an earlier picture left)
        end = max((place + length for _, length, place, _, _ in self._slots() if place >= 0), default=0)
        return end + size + STORE_SPARE <= STORE_SIZE

    def objects(self) -> Dict[int, Tuple[int, int]]:
        """{object: (party member, their figure's object)}: the first member with a figure has its
        object, any other with the same figure the spare of their place."""
        out: Dict[int, Tuple[int, int]] = {}
        for member in range(game.PARTY_SIZE):
            rec = self.gd.creature(member)
            if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME]:
                continue
            obj = PARTY_OBJECTS[0] + struct.unpack_from("<H", rec, CREATURE_FIGURE)[0]
            if obj not in PARTY_OBJECTS or self.pics.model(obj) is None:
                continue
            if obj in out and SPARES[0] + member in SPARES:
                out[SPARES[0] + member] = (member, obj)
            else:
                out.setdefault(obj, (member, obj))
        return out

    def _who(self, member: int) -> Optional[Tuple[int, int, bytes, int]]:
        """Who is in a party place, to tell when somebody else is: (the place, their sheet's number, name,
        figure), or None for an empty one (a dropped member's record stays behind, its sheet's number 0)."""
        rec, sheet = self.gd.creature(member), self.gd.sheet(member)
        if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME] or len(sheet) < SHEET_NUMBER + 2:
            return None
        number, = struct.unpack_from("<H", sheet, SHEET_NUMBER)
        figure, = struct.unpack_from("<H", rec, CREATURE_FIGURE)
        return (member, number, bytes(rec[game.CREATURE_NAME:game.CREATURE_NAME + 16]), figure) if number else None

    def small_pictures(self) -> List[int]:
        """Each party member's (0-3) walking picture as the copy shows it dressed for THEM, 0 for one not
        dressed yet: DSCLOG's SMALL_PICS, whose frame 0 the game draws as the member's small figure
        (the inventory's party column; else the plain frame it read once at start-up). A pair still in the
        outfit of who had it before (a member dropped, or moved to another pair by one added ahead of them)
        is its wearer's until it is written anew: the column is drawn as ADD's list closes, before the
        Loader has dressed anybody."""
        out = [0] * game.PARTY_SIZE
        pairs = {member: obj for obj, (member, _) in self.objects().items()}
        worn_by = {obj: who for obj, who in self._wearers().items() if obj in self.shown}
        for member in pairs:
            who = self._who(member)
            if who is None or member >= game.PARTY_SIZE:
                continue
            for obj in [pairs[member]] + sorted(worn_by):
                if obj in worn_by and _same_member(worn_by[obj], who):
                    out[member] = picture_ids(obj)[0]
                    break
        return out

    def _wearers(self) -> Dict[int, Tuple[int, int, bytes, int]]:
        """{object: who its pictures in the copy are dressed as (_who)}."""
        return self.__dict__.setdefault("_worn_by", {})

    def _being_made(self) -> List[int]:
        """The party places (0-3) whose record is the creation screen's (its figure is creationfigure's)."""
        first, made = (game.far_pointer(self.gd.guest, self.gd.ds, at)
                       for at in (game.CREATURES_PTR, game.CREATION_CREATURE_PTR))
        return [member for member in range(game.PARTY_SIZE) if first + member * game.CREATURE_SIZE == made]

    def write_small(self, tsr_hdr: int, creating: bool = False) -> None:
        """SMALL_PICTURES written to DSCLOG's SMALL_PICS where they changed (0 for a character being made:
        the creation screen's figure is creationfigure's. The others keep theirs: leaving the screen draws
        the inventory's column at once)."""
        pictures = self.small_pictures()
        for member in self._being_made() if creating else ():
            pictures[member] = 0
        want = struct.pack("<%dH" % game.PARTY_SIZE, *pictures)
        self._small_at = tsr_hdr, creating
        if self.gd.guest.read(tsr_hdr + TSR_SMALL_PICS, len(want)) != want:
            self.gd.guest.write(tsr_hdr + TSR_SMALL_PICS, want)

    def _small_again(self) -> None:
        """WRITE_SMALL in the middle of a pass, as soon as a pair is somebody else's."""
        at = getattr(self, "_small_at", None)
        if at is not None:
            self.write_small(*at)

    def _point(self, member: int, figure: int, target: int, reload: bool = False) -> bool:
        """MEMBER's things on the map drawn with TARGET's pictures (their FIGURE's object's, or
        their place's spare) where they name another of the party's, or the game's own picture of
        the figure (a save from before the copy): the picture named, and the slot emptied, so that
        the game loads it and draws from it at once. With RELOAD, those drawn with TARGET's too
        (their pictures written anew). Whether any was."""
        wanted = picture_ids(target)
        model = self.pics.model(figure)
        others = {picture_ids(o)[0] for o in (figure,) + tuple(SPARES) if o != target}
        if model is not None:
            others.add(model)
        moved = False
        for combatant, creature in self.gd.combatants().items():
            if creature != member:
                continue
            at = self.gd.ds * 16 + MAP_ENTRIES + combatant * MAP_ENTRY_SIZE
            picture, = struct.unpack("<H", self.gd.guest.read(at + MAP_PICTURE, 2))
            if reload and picture == wanted[0]:  # (written anew: loaded again, and drawn)
                self.gd.guest.write(at + MAP_SLOT, struct.pack("<H", NO_SLOT))
                request = getattr(self, "request_redraw", None)
                if request is not None:
                    request()  # (the view drawn again: not marked, as in a fight that
                else:                      #   can set it walking again)
                    self._changed(at)
                moved = True
            elif picture in others:
                self.gd.guest.write(at + MAP_PICTURE, struct.pack("<H", wanted[0]))
                self.gd.guest.write(at + MAP_SLOT, struct.pack("<H", NO_SLOT))
                self._changed(at)
                moved = True
            elif picture != wanted[0]:
                continue
            built = self._built.get(target)
            if built is not None and not self.gd.in_combat():
                stood_right(self.gd.guest, at, MAP_SLOT, [built[1][number] for number in wanted])
        return moved

    def _changed(self, at: int) -> None:
        """The thing on the map at AT marked changed: the game gives it its picture (where its slot
        is empty) and draws it again, then clears the mark."""
        flags = self.gd.guest.read(at + MAP_FLAGS, 1)[0]
        self.gd.guest.write(at + MAP_FLAGS, bytes([flags | MAP_CHANGED]))

    def update(self, on: bool = True, now: float = 0.0, beasts: Collection[int] = ()) -> List[int]:
        """Each party member's sprites in what they wear (ON; else as the game's own), where it
        has changed. The objects written. BEASTS: members in a beast's shape, whose gear is put by: left as they were."""
        from . import shapeanim
        redraw_at = getattr(self, "_redraw_at", None)
        if redraw_at is not None and now >= redraw_at:
            self._redraw_at = None
            if self.request_redraw is not None:
                self.request_redraw()  # (their shadows too, now their pictures are in)
        if not self._check_copy():
            return []
        if self.waker is not None:
            self.waker.update()
        changed = []
        reloads = self.__dict__.setdefault("_reloads", {})
        changing = self.__dict__.setdefault("_changing", {})
        wearers = self._wearers()
        dressing = [(obj, member, figure, self._who(member)) for obj, (member, figure) in self.objects().items()]
        # (a pair another member still wears last: they have their own by then)
        dressing.sort(key=lambda d: d[0] in wearers and not _same_member(wearers[d[0]], d[3]))
        for obj, member, figure, who in dressing:
            if member in beasts:
                continue
            if not pair_free(self.pics.chunks, obj):
                continue  # (its numbers another's in this copy of the game: no pictures of ours there, #867)
            outfit = ({}, ())
            if on:
                outfit = worn(self.gd, member, self.items, **self._area_items())
            model = self.pics.model(figure)
            stage = greyhair.stage_of(self.gd, member) if on else 0
            role = None
            if on and self.pics.supports_outfits(figure, model):
                layers = figure if figure in classoutfits.HALF_ELF_SOURCES else model
                role = classoutfits.for_sheet(self.gd.sheet(member), layers)
            key = (model, figure, repr(sorted(outfit[0].items())), outfit[1], stage, role)
            fresh = self.shown.get(obj) != key
            if fresh:
                built = self._built.get(obj)
                if built is not None and built[0] == key:
                    pictures = built[1]
                else:
                    pictures = {}
                    for combat, picture in zip((False, True), picture_ids(obj)):
                        # (the room the copy has, which Pictures' reckoning may overstate: _write)
                        room = min(self.pics.room(obj, combat), self._room(picture))
                        chunk = self.pics.build(obj, combat, outfit[0], outfit[1], model, figure, stage, role)
                        if len(chunk) > room:  # (more than there is room for: plain)
                            chunk = self.pics.build(obj, combat, {}, (), model, figure, stage, role)
                        if len(chunk) > room:
                            chunk = self.pics.build(obj, combat, {}, (), model, figure)
                        pictures[picture] = chunk
                    self._built[obj] = (key, pictures)
                self.tell()
                if obj not in self.shown and self._same_in_copy(pictures):
                    # (dressed so before: the copy holds these already, written by the Dresser before
                    # a reconnect, and the game has loaded them or will: nothing to load anew)
                    self.shown[obj] = key
                    wearers[obj] = who
                    if self._point(member, figure, obj, reload=False):
                        changed.append(obj)
                    continue
                # (a new slot for any the store has no cell for: room for it? On the first dressing
                # too: after a reconnect it took up to 8 new slots each time, unchecked)
                left = [p for p in pictures if p not in self._in_store(pictures, dry=True)]
                if left and not self._room_for(sum(self._room(p) for p in left), len(left)):
                    continue  # (no room to load it anew: left as it is, tried again: STORE_SIZE)
                if obj in wearers and not _same_member(wearers[obj], who):
                    del wearers[obj]
                    self._small_again()
                if not self._write(pictures):
                    continue
                # (shown before they are loaded anew: were it left out after a short read, the next
                # pass's reconnect shortcut above would find the copy holding them and load nothing)
                self.shown[obj] = key
                reloads[obj] = pictures
                wearers[obj] = who
                self._small_again()
                if role == shapeanim.ROLE and figure in shapeanim.FIGURES:  # (its change into a beast begins so)
                    changing[figure] = pictures[picture_ids(obj)[0]]
            else:
                wearers[obj] = who  # (the same outfit: whoever has the pair now, a new name too)
            pending = reloads.get(obj)
            if pending is not None:
                placed = self._in_store(pending)
                self._unload({p: c for p, c in pending.items() if p not in placed})
                self._redraw_at = now + REDRAW_AFTER
            if self._point(member, figure, obj, reload=pending is not None) or pending is not None:
                changed.append(obj)
            reloads.pop(obj, None)
        for figure, walk in list(changing.items()):
            again = shapeanim.dress(self.copy, figure, walk)
            self.tell()
            if again is not None:  # (else tried again in the next pass)
                self._unload(again)
                del changing[figure]
        return changed
