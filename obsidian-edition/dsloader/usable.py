"""Showing what can be used: while Alt is held on the map, out of a fight, a ring under every door,
container, body, item on the ground and person in view, and the names of those nearest the pointer.
A click on a name is a click on its thing, so what lies behind somebody can be reached (DSCLOG's
NAME_HIT); the names are kept off each other (spread).

All the Loader's: DSCLOG rings whatever its RING_TAB marks (rings.py, which owns the table and its
colours: a gold tint for these, the red one back for a fight's Tab ring) and floats a name over any
thing in the game's draw list (labels.py's slots, the lowest priority there). The key is the BIOS's
shift flags (0:0417h, bit 3: either Alt), read every pass.

What is marked, among the things in the game's draw list (DS:6690h; the things table 3972:0C36h
gives each one's kind and record):

- a creature outside the party, alive: a person, if a talk trigger names it; else a foe, if it
  stands on another side than the party's (not a neutral one's); else nothing;
- an item: a body (objects 1101, 2666, 4231 and 5796); a person, if a talk trigger names it (eleven in Shattered
  Lands and fourteen in Wake of the Ravager are items: a prisoner in chains, a miner at the rock face); a door (the two door types, unless named a wall: a
  secret door stays secret); a container (its contents a list of the game's); anything a use, look
  or use-with trigger names (a haystack, a button, the fountain); and anything that can be picked
  up (its type not scenery). Plain scenery gets nothing.

The triggers are the game's own table, as its scripts register them (the region's MAS script at
area load, others as the story goes): 13 bytes each at the far pointer DS:42CCh (the script's
place and number, the object's id at +4, a use-with's other id at +6, the next one's index at
+0Bh), in lists whose heads are words in segment 377Eh (talk 0Fh, attack 11h, look 13h, use 15h,
use with 17h), walked as the game's own routine does (DSUN.EXE 967Ah: "what can be done with this
thing", a thing's id being its record's: an item's first word, a creature's +6).
"""

import math
import struct
from typing import Callable, Dict, List, NamedTuple, Optional, Sequence, Set, Tuple

from . import combatlog, game, hover, labels, targeting

KEY_FLAGS, ALT = 0x417, 0x08  # the BIOS's shift flags (0:0417h), and either Alt held
STUCK_AFTER = 30.0  # seconds Alt may read as held before it is taken for stuck (Alt+Tab away)
DRAW_LIST, DRAW_COUNT, DRAW_SIZE, DRAW_MOST = 0x6690, 0x1F72, 8, 600  # DS: the game's draw list
MAP_HEIGHT = 8  # a map thing's record: how far its picture reaches above its feet
MAP_OBJECT = 0x1A  # ... and its object's number
TRIGGERS_PTR, TRIGGER_SIZE, TRIGGERS_MOST = 0x42CC, 13, 512  # DS: far pointer to the triggers
TRIGGER_ID, TRIGGER_OTHER, TRIGGER_NEXT = 4, 6, 11
HEADS_SEG = 0x377E  # (less the load segment) the lists' heads
TALK, LOOK, USE, USE_WITH = 0x0F, 0x13, 0x15, 0x17
NO_TRIGGER = 0xFFFF
CREATURE_ID = 6  # a creature record's id (an item's is its first word)
ITEM_CONTENTS = 8
SCENERY = 0x20  # an item type's +08h: not to be picked up (a door, a haystack, a wall)
TYPE_FLAGS = 8
DOOR_TYPES = (0x17, 0x72)
BODIES = (1101, 2666, 4231, 5796)  # the Dead Body's objects (a thri-kreen's the second, a golem's rubble, a braxat's)
NAMELESS = {1387: "Ceramic pieces"}  # {object: its name here}: items to take that the game gives none (Merzol's stash, haystash.SACK)
# Those to talk to that the games keep as items (item_kind) and their names here, by object: Shattered Lands' have none, or
# another thing's ("Helm"), and Wake of the Ravager's are all "Voicetube". A name of one's own only for whoever tells it.
TALKERS = {1202: "Prisoner", 1203: "Templar", 1288: "Statue", 1289: "Statue", 1290: "Statue", 1364: "Bridge",
           2237: "Chief's daughter", 2246: "Villager", 2247: "Villager", 2256: "Trustee", 2601: "Slave",
           3126: "Galinix", 5520: "Shandel", 5873: "Rune", 5900: "Kimindi", 5901: "Miner", 5902: "Slobogan",
           5903: "Miner", 5904: "Miner", 5905: "Miner", 5906: "Head Digger", 5907: "Miner", 5908: "Miner", 5909: "Miner"}
SCENERY_PEOPLE: Dict[int, str] = {}  # Wake alone has people of kind 5, outside the creature and item tables.
STATUS_DYING, STATUS_DEAD = 4, 5
SIDE_NEUTRAL = 4
# Wake of the Ravager's foes: those whose side's bit (1 << side) is in this mask (rings.HOSTILE_SIDES's, the game's
# own 0F80h); None: Shattered Lands' rule (another side than the leader's, not the neutral one). ravlog sets it.
HOSTILE_SIDES: Optional[int] = None
PERSON, FOE, DOOR, CONTAINER, BODY, ITEM, USED = "person", "foe", "door", "container", "body", "item", "use"
RING = 1  # (DSCLOG's ring kind: two pixels thick, tinted twice)
UNDER_PICTURE = 4  # ... and this with it: the ring's middle at the foot of the thing's picture, not at its point
OFF_POINT = 6  # (a picture whose foot is farther than this from the thing's point, across or down, gets that)
NAMED = labels.SLOTS
NAME_INK = (255, 236, 170)
FOE_INK = (255, 120, 100)
VIEW_W, VIEW_H = 320, 200
NEAR = 16  # rings go under what is in the view or this near it (a ring reaches 14 pixels from the
# feet): DSCLOG goes round every marked thing's ring at each of the game's floor passes, on the
# screen or not (10 marked cost a walking party 13% of its pace, measured), so none are marked
# that can't show; the view moved is seen at the next pass (Usable.changed)
# Recompiled's wide picture (its runtime/wide_view.h, free words of the BIOS's; 0 in DOSBox): how far left of the game's
# view a figure's corner can be and be seen, how wide that is altogether, how far above, how high; and, with HAND in the
# word at combatlog.POINTER_PLACE, the hand's own place in that picture, two bytes of fours of dots from its corner.
SEEN_VIEW = 0x4F4
SEEN_SIDES = (72, 80, 80, 88)  # (what the largest figure adds to the four)
HAND, HAND_AT, HAND_DOTS = 4, combatlog.POINTER_PLACE + 2, 4
UP_LEAST, UP_MOST, UP_OVER = 12, labels.UP, 3  # a name's bottom row above the thing's feet
UPS_MOST = 90  # ... and the farthest one goes to be clear of the others


class Mark(NamedTuple):
    thing: int
    kind: str
    name: str  # ("" for a thing the game has no name for)
    x: int     # its feet on the map
    y: int
    up: int    # how far above them its name goes
    aside: bool = False  # its picture isn't over its feet (aside)


def alt_held(guest) -> bool:
    return bool(guest.read(KEY_FLAGS, 1)[0] & ALT)


def _trigger_pairs(gd, heads: Sequence[int]) -> Dict[int, List[Tuple[int, int]]]:
    """{list's head offset: (the id, a use-with's other id) of each of its triggers} for HEADS."""
    guest = gd.guest
    table = guest.read(game.far_pointer(guest, gd.ds, TRIGGERS_PTR), TRIGGER_SIZE * TRIGGERS_MOST)
    firsts = guest.read((gd.load_seg + HEADS_SEG) * 16, USE_WITH + 2)
    out = {}
    for head in heads:
        pairs, at = [], struct.unpack_from("<H", firsts, head)[0]
        while at != NO_TRIGGER and at < TRIGGERS_MOST and len(pairs) < TRIGGERS_MOST:
            pairs.append(struct.unpack_from("<hh", table, at * TRIGGER_SIZE + TRIGGER_ID))
            at = struct.unpack_from("<H", table, at * TRIGGER_SIZE + TRIGGER_NEXT)[0]
        out[head] = pairs
    return out


def triggers(gd) -> Dict[int, Set[int]]:
    """{list's head offset: the ids its triggers name} for the talk, look, use and use-with lists."""
    return {head: {ident for pair in pairs for ident in (pair if head == USE_WITH else pair[:1])}
            for head, pairs in _trigger_pairs(gd, (TALK, LOOK, USE, USE_WITH)).items()}


def used_with(gd, ident: int) -> Set[int]:
    """The ids of what the thing with id IDENT, held, is used on: the scripts name the held one first."""
    return {other for held, other in _trigger_pairs(gd, (USE_WITH,))[USE_WITH] if held == ident}


def draw_list(gd) -> List[Tuple[int, int, int]]:
    """(thing, x, y) for each entry of the game's draw list that is one of its things."""
    guest, ds = gd.guest, gd.ds * 16
    count = min(struct.unpack("<H", guest.read(ds + DRAW_COUNT, 2))[0], DRAW_MOST)
    if not count:
        return []
    raw = guest.read(game.far_pointer(guest, gd.ds, DRAW_LIST), count * DRAW_SIZE)
    out = []
    for i in range(len(raw) // DRAW_SIZE):
        x, y, _, _, thing = struct.unpack_from("<hhBBH", raw, i * DRAW_SIZE)
        if thing < game.THINGS:
            out.append((thing, x, y))
    return out


def creature_kind(rec: bytes, index: int, leader: bytes, talk: Set[int]) -> Optional[str]:
    """PERSON, FOE or None for creature INDEX's record."""
    if index < game.PARTY_SIZE or len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME]:
        return None
    if struct.unpack_from("<h", rec, 0)[0] <= 0 or rec[game.CREATURE_STATUS] in (STATUS_DYING, STATUS_DEAD):
        return None
    if struct.unpack_from("<h", rec, CREATURE_ID)[0] in talk:
        return PERSON
    side = rec[game.CREATURE_SIDE]
    if HOSTILE_SIDES is not None:
        return FOE if side < 16 and HOSTILE_SIDES >> side & 1 else None
    if len(leader) >= game.CREATURE_SIZE and side not in (leader[game.CREATURE_SIDE], SIDE_NEUTRAL):
        return FOE
    return None


def item_kind(item: bytes, typ: bytes, obj: int, name: str, found: Dict[int, Set[int]]) -> Optional[str]:
    """What an item on the map is to a click (PERSON, BODY, DOOR, CONTAINER, USED, ITEM), or None: scenery."""
    if len(item) < game.ITEM_SIZE or len(typ) < game.ITEM_TYPE_SIZE:
        return None
    ident, = struct.unpack_from("<h", item, 0)
    if abs(obj) in BODIES:
        return BODY
    if ident in found.get(TALK, ()):  # (somebody drawn with their surroundings, or a voice: the games keep them as items)
        return PERSON
    if struct.unpack_from("<H", item, game.ITEM_TYPE)[0] in DOOR_TYPES:
        return None if "wall" in name.lower() else DOOR
    if struct.unpack_from("<H", item, ITEM_CONTENTS)[0] < game.THINGS:
        return CONTAINER
    if any(ident in found.get(head, ()) for head in (USE, LOOK, USE_WITH)):
        return USED
    if not typ[TYPE_FLAGS] & SCENERY:
        return ITEM
    return None


def aside(record: bytes) -> bool:
    """The picture of the map thing with this RECORD stands off its point: a body, a bag, a button or a drain hangs down
    and right from it, where a chest or a person stands on it. (False too while its picture isn't loaded: no size.)"""
    box = hover.box(record, (0, 0))
    if box is None:
        return False
    x, y = struct.unpack_from("<hh", record, targeting.MAP_FEET)
    left, top, right, bottom = box
    return abs((left + right) // 2 - x) > OFF_POINT or abs(bottom - y) > OFF_POINT


def marks(gd, looked_at: Optional[Callable[[bytes], bool]] = None) -> List[Mark]:
    """Everything on the map a click does something with, wherever the view is. LOOKED_AT: only the things whose map
    record it takes (clicknear.py's small ones)."""
    guest, ds = gd.guest, gd.ds * 16
    listed = draw_list(gd)
    if not listed:
        return []
    things = guest.read((gd.load_seg + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF, game.THINGS * 3)
    items = game.far_pointer(guest, gd.ds, game.ITEMS_PTR)
    found = triggers(gd)
    leader = gd.creature(0)
    out, seen = [], set()
    for thing, x, y in listed:
        if thing in seen:
            continue
        seen.add(thing)
        kind, index = struct.unpack_from("<Bh", things, thing * 3)
        record = guest.read(ds + targeting.MAP_THINGS + thing * targeting.MAP_THING_SIZE, targeting.MAP_THING_SIZE)
        if looked_at is not None and not looked_at(record):
            continue
        up = max(UP_LEAST, min(UP_MOST, record[MAP_HEIGHT] + UP_OVER))
        if kind == 2 and 0 <= index < 512:
            rec = gd.creature(index)
            what = creature_kind(rec, index, leader, found[TALK])
            if what:
                out.append(Mark(thing, what, gd.creature_name(index).strip(), x, y, labels.UP))
        elif kind == 5 and SCENERY_PEOPLE:
            obj = abs(struct.unpack_from("<h", record, MAP_OBJECT)[0])
            if obj in SCENERY_PEOPLE and -obj in found[TALK]:
                out.append(Mark(thing, PERSON, SCENERY_PEOPLE[obj], x, y, labels.UP))
        elif kind == game.THING_ITEM and 0 <= index < game.NO_ITEM:
            item = guest.read(items + index * game.ITEM_SIZE, game.ITEM_SIZE)
            typ = gd.item_type_record(item)
            name = gd.item_name(struct.unpack_from("<H", item, game.ITEM_NAME)[0]).strip()
            if name.startswith("item "):  # (game.item_name's word for no name)
                name = ""
            obj, = struct.unpack_from("<h", record, MAP_OBJECT)
            name = name or NAMELESS.get(abs(obj), "")
            what = item_kind(item, typ, obj, name, found)
            if what == PERSON:
                name = TALKERS.get(abs(obj), name)
            if what:
                off = aside(record)
                if off:  # (its picture hangs from its point: the name just over that, not a figure's height)
                    up = max(UP_OVER, y - hover.box(record, (0, 0))[1] + UP_OVER)
                out.append(Mark(thing, what, name[:1].upper() + name[1:], x, y, up, off))
    return out


class View(NamedTuple):
    """What the player sees of the map, from the camera's corner: the game's screen, or Recompiled's wide picture."""
    left: int = 0
    top: int = 0
    width: int = VIEW_W
    height: int = VIEW_H

    @property
    def wide(self) -> bool:
        return self.width > VIEW_W or self.height > VIEW_H


def seen_view(guest) -> View:
    left, width, above, height = (v - s for v, s in zip(struct.unpack("<4H", guest.read(SEEN_VIEW, 8)), SEEN_SIDES))
    return View(-left, -above, width, height) if width > VIEW_W or height > VIEW_H else View()


def hand(gd, view: View) -> Tuple[int, int]:
    """Where the player's hand is, from the camera's corner: the game's pointer, or its own place in the wide picture."""
    if view.wide and combatlog.pointer_place(gd.guest) & HAND:
        x, y = gd.guest.read(HAND_AT, 2)
        return view.left + x * HAND_DOTS, view.top + y * HAND_DOTS
    return struct.unpack("<hh", gd.guest.read(gd.ds * 16 + targeting.POINTER, 4))


def ring_table(found: List[Mark], camera: Tuple[int, int], view: View = View()) -> bytes:
    """DSCLOG's table of rings: one under each mark in the view or NEAR it. In the wide picture under every mark, so
    that the table, and with it all that is drawn, stays the same while the map scrolls."""
    out = bytearray(game.THINGS)
    for m in found:
        if view.wide or -NEAR <= m.x - camera[0] < VIEW_W + NEAR and -NEAR <= m.y - camera[1] < VIEW_H + NEAR:
            out[m.thing] = RING | (UNDER_PICTURE if m.aside else 0)
    return bytes(out)


Box = Tuple[int, int, int, int]  # x, y, width, height on the screen


def nearest(found: List[Mark], camera: Tuple[int, int], pointer: Tuple[int, int], most: int = NAMED,
            boxes: Optional[Dict[int, Box]] = None, view: View = View()) -> List[Mark]:
    """The named marks in the view, the nearest to the pointer first, MOST of them. BOXES: where the names now up
    are, {thing: box}. The pointer near a name is as near its thing: the name stays as the pointer goes to it."""
    def on_screen(m: Mark) -> Tuple[int, int]:
        return m.x - camera[0], m.y - camera[1]
    seen = [m for m in found if m.name and 0 <= on_screen(m)[0] - view.left < view.width
            and 0 <= on_screen(m)[1] - view.top < view.height]
    # (a thing's middle, not its feet: the pointer rests on the thing)
    def far(m: Mark) -> float:
        thing = math.hypot(on_screen(m)[0] - pointer[0], on_screen(m)[1] - m.up // 2 - pointer[1])
        if not boxes or m.thing not in boxes:
            return thing
        x, y, w, h = boxes[m.thing]
        return min(thing, math.hypot(max(x - pointer[0], 0, pointer[0] - (x + w - 1)),
                                     max(y - pointer[1], 0, pointer[1] - (y + h - 1))))
    return sorted(seen, key=lambda m: (far(m), m.thing))[:most]


def name_box(m: Mark, camera: Tuple[int, int], font, up: int) -> Optional[Box]:
    """Where M's name is on the screen, UP rows over its feet (None: nowhere)."""
    size = labels.box(font, m.name)
    at = labels.place((m.x - camera[0], m.y - camera[1]), size, up)
    return at + size if at else None


def spread(wanted: List[Mark], camera: Tuple[int, int], font, ups: Dict[int, int]) -> List[Tuple[Mark, int]]:
    """WANTED's marks, each with how far above its feet its name goes so that no two names lie over each other:
    where it is now (UPS) while that is free, else the free place nearest its own. One with no place is left out. One
    beyond the game's own screen, in Recompiled's wide picture, keeps its own height: the program finds it its place."""
    out, taken = [], []
    for m in wanted:
        if not (0 <= m.x - camera[0] < VIEW_W and 0 <= m.y - camera[1] < VIEW_H):
            out.append((m, m.up))
            continue
        own = sorted(range(UPS_MOST + 1), key=lambda up: (abs(up - m.up), -up))
        for up in ([ups[m.thing]] if m.thing in ups else []) + own:
            b = name_box(m, camera, font, up)
            if b and not any(b[0] < t[0] + t[2] and t[0] < b[0] + b[2] and b[1] < t[1] + t[3] and t[1] < b[1] + b[3]
                             for t in taken):
                taken.append(b)
                out.append((m, up))
                break
    return out


def _camera(gd) -> Tuple[int, int]:
    return struct.unpack("<hh", gd.guest.read(gd.ds * 16 + targeting.CAMERA, 4))


class Usable:
    def __init__(self):
        self.active = False
        self._held_since: Optional[float] = None
        self._stuck = False
        self._table: Optional[bytes] = None
        self._camera: Optional[Tuple[int, int]] = None

    def held(self, guest, now: float) -> bool:
        """Alt is held, and not for so long that it must be a flag left set (Alt+Tab away from
        DOSBox: then nothing until it reads clear again)."""
        if not alt_held(guest):
            self._held_since, self._stuck = None, False
            return False
        if self._held_since is None:
            self._held_since = now
        if now - self._held_since >= STUCK_AFTER:
            self._stuck = True
        return not self._stuck

    def changed(self, gd, on: bool, now: float) -> bool:
        """Whether the marks are due to go up, come down (the key just pressed or let go, a fight
        begun) or move (the view scrolled): asked every pass, so they don't wait for the next look."""
        if (on and self.held(gd.guest, now) and not gd.in_combat()) != self.active:
            return True
        return self.active and self._camera != _camera(gd)

    def update(self, gd, tsr_hdr: Optional[int], on: bool, now: float, names: Optional[labels.Labels] = None) -> Optional[bytes]:
        """The table of rings for rings.py while the marks are up (else None), the names put in
        NAMES's slots or taken out."""
        self.active = bool(on and tsr_hdr is not None and self.held(gd.guest, now) and not gd.in_combat())
        if not self.active:
            if names is not None:
                names.names(gd.guest, tsr_hdr, [], now)
            self._table = self._camera = None
            return None
        found = marks(gd)
        camera = self._camera = _camera(gd)
        view = seen_view(gd.guest)
        if names is not None:
            pointer = hand(gd, view)
            wanted = []
            if names.font is not None:
                ups = names.named()
                boxes = {m.thing: name_box(m, camera, names.font, ups[m.thing]) for m in found if m.thing in ups}
                wanted = spread(nearest(found, camera, pointer, boxes={t: b for t, b in boxes.items() if b}, view=view),
                                camera, names.font, ups)
            names.names(gd.guest, tsr_hdr, [(m.thing, m.name, FOE_INK if m.kind == FOE else NAME_INK, up)
                                            for m, up in wanted], now)
        self._table = ring_table(found, camera, view)
        return self._table
