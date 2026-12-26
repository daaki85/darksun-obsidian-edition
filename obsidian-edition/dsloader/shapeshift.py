"""The druid's Shapeshift: one button on the USE screen in a fight, on the druid's own turn, for the beast of its level.

A druid changes into the best beast it has (`BEASTS`) and back, some times a day. Changing takes its whole turn and
heals part of what it has lost (The Complete Druid's Handbook, pp. 7 and 37; the Player's Handbook's shapechange), and
so does changing back, which it may do whenever it likes. The shape lasts until the fight ends or the druid falls.

As a beast the druid keeps its own hit points, THAC0 and saving throws. Its Armor Class, its movement, its attacks and
its poison are the beast's. It casts nothing, uses nothing, and its gear does nothing.

How it is done. The Loader writes the beast's numbers over the druid's in the game's own records (`Shape._change`), so
the game and the dice log work with them as with any creature's. What stood there goes into the druid's row in the
helper's memory first (SHAPE_ROWS: shared_routines.inc), and the helper puts it back as the fight ends and as the druid
falls, with or without the Loader: no save ever holds a beast. The row also has the button's kind and its words.

The changes used up today are in one of the game's saved long numbers (`LONG`): the day in the high half, four bits a
party member in the low.
"""

import random
import struct
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

from . import beastforms, game, itemgate, journal, pickpocket, specialize

SHAPE_BY = 0xFD00  # USE_ITEM for the button's click (DSCLOG's SHAPE_BY): the member its low byte; USE_WHO 1 to change back
TURN_OVER = 2  # USE_TAKEN: the change is made and the druid's turn is over (SHAPE_TURN)
LONG = 17  # (areastory.LOADER_LONGS)
MARK = b"SHAPE"
BUTTON, BACK_BUTTON = 6, 7  # (SHAPE_BUTTON)
ROW, NAME_SIZE = 192, 27
NAME, FORM, COUNT, CHECK, PIECES = 1, 28, 29, 30, 36
NO_ITEMS = struct.pack("<H", 0x270F)


class Beast(NamedTuple):
    name: str
    ac: int
    move: int
    attacks: Tuple[Tuple[int, int, int, int], ...]  # (halves a round, dice, sides, bonus), the poisoned one last
    kind: int = 0  # the game's monster kind, for its poison (the last attack's); 0 leaves the druid's
    rav_kind: int = 0


# The numbers are the games' own (their monsters' sheets) but the wyvern's movement: 24, its flying speed (Daaki)
BEASTS = {
    "jaguar": Beast("jaguar", 6, 15, ((2, 1, 3, 0), (2, 1, 3, 0), (2, 1, 8, 0))),
    "wyvern": Beast("wyvern", 3, 24, ((2, 2, 8, 0), (2, 1, 6, 0)), 0x1A, 0x1A),
    "mastyrial": Beast("mastyrial", 0, 15, ((4, 1, 10, 0), (2, 2, 6, 0), (2, 1, 6, 0)), 0x0B, 0x0B),
    "fire drake": Beast("fire drake", -3, 12, ((4, 1, 10, 10), (2, 3, 8, 0), (2, 4, 8, 0))),
}
ORDER = tuple(BEASTS)  # (a row's form: its place here)


class Layout(NamedTuple):
    """Where one game keeps what a change writes."""
    creatures: int  # DS: the far pointer
    creature_size: int
    sheets: int
    sheet_size: int
    kind: int  # the creature's monster kind ...
    kind_size: int
    ac: int  # (Move the next byte)
    sheet_ac: int
    natural: int  # the sheet's natural attacks: halves, dice, sides and bonus, three of each
    things: int  # DS: the map's things
    thing_size: int
    slot: int
    picture: int
    tail: int  # the helper's header: its tail's segment ...
    live: int  # ... SHAPE_LIVE, and after it SHAPE_ROWS' offset


SL = Layout(game.CREATURES_PTR, game.CREATURE_SIZE, game.SHEETS_PTR, game.SHEET_SIZE, 0x16, 2, 0x1A,
            game.SHEET_BASE_AC, game.SHEET_NATURAL_HALVES, 0x6694, 32, 0x0F, 0x18, 1834, 1906)


def form(level: int, wake: bool) -> Optional[str]:
    """The beast of a druid of LEVEL."""
    if level >= 17 and wake:
        return "fire drake"
    return "mastyrial" if level >= 12 else "wyvern" if level >= 7 else None


def far(at: int) -> bytes:
    return struct.pack("<HH", at & 0xF, at >> 4)


class Shape:
    """The party's Shapeshift, for one game (LAYOUT)."""

    def __init__(self, layout: Layout = SL, wake: bool = False, roll: Callable[[int, int], int] = random.randint):
        self.layout, self.wake, self.roll = layout, wake, roll
        self.live: Dict[int, str] = {}  # each changed member's beast, as the helper has it
        self._heads: Dict[int, bytes] = {}  # what the rows' buttons and words were last written as
        self._rows: Optional[Tuple[int, int]] = None  # (the helper's header, its rows)

    # the helper's rows
    def rows(self, gd, hdr: Optional[int]) -> Optional[int]:
        """Where SHAPE_ROWS is, None with a helper that hasn't them."""
        if hdr is None:
            return None
        if self._rows is None or self._rows[0] != hdr:
            seg, = struct.unpack("<H", gd.guest.read(hdr + self.layout.tail, 2))
            off, = struct.unpack("<H", gd.guest.read(hdr + self.layout.live + 2, 2))
            at = seg * 16 + off
            if gd.guest.read(at - len(MARK), len(MARK)) != MARK:
                return None
            self._rows, self._heads = (hdr, at), {}
        return self._rows[1]

    def _live(self, gd, hdr: int) -> int:
        return struct.unpack("<H", gd.guest.read(hdr + self.layout.live, 2))[0]

    # what a druid may do
    def beast(self, gd, member: int) -> Optional[str]:
        """The beast member MEMBER can turn into now, by its druid level."""
        if not gd.in_party(member):
            return None
        level = max((lv for c, lv in specialize.active_classes(gd.sheet(member)) if c in game.DRUID_CLASSES), default=0)
        return form(level, self.wake)

    def most(self, gd, member: int) -> int:
        return 3

    def _used(self, gd) -> Tuple[int, int]:
        """(today, the changes used up today, four bits a member)."""
        today = (journal.day_of(gd.game_time()) or 0) & 0xFFFF
        used, day = struct.unpack("<HH", gd.guest.read(game.longs_pointer(gd) + 4 * LONG, 4))
        return today, used if day == today else 0

    def left(self, gd, member: int) -> int:
        return max(0, self.most(gd, member) - (self._used(gd)[1] >> 4 * member & 15))

    def _use_up(self, gd, member: int) -> None:
        today, used = self._used(gd)
        count = min(15, (used >> 4 * member & 15) + 1)
        used = used & ~(15 << 4 * member) | count << 4 * member
        gd.guest.write(game.longs_pointer(gd) + 4 * LONG, struct.pack("<HH", used, today))

    # each pass
    def update(self, gd, hdr: Optional[int]) -> List[str]:
        """The buttons and their words as they stand, and lines for the druids the helper has turned back."""
        rows = self.rows(gd, hdr)
        if rows is None:
            return []
        live, out = self._live(gd, hdr), []
        for member in range(game.PARTY_SIZE):
            if live >> member & 1:
                if member not in self.live:  # (a Loader started in the middle of the fight)
                    self.live[member] = ORDER[gd.guest.read(rows + member * ROW + FORM, 1)[0] % len(ORDER)]
            elif member in self.live:
                name = self.live.pop(member)
                self._heads.pop(member, None)
                why = "falls" if gd.fight_on() else "the fight is over"
                out.append(f"{gd.creature_name(member)} is no longer a {name}: {why}")
            self._head(gd, rows, member)
        return out

    def _head(self, gd, rows: int, member: int) -> None:
        if member in self.live:
            kind, name = BACK_BUTTON, "OWN SHAPE"
        elif self.beast(gd, member) is not None:
            kind, name = BUTTON, f"SHAPESHIFT ({self.left(gd, member)} LEFT)"
        else:
            kind, name = 0, ""
        head = bytes((kind,)) + name.encode("ascii").ljust(NAME_SIZE, b"\0")
        if self._heads.get(member) != head:
            gd.guest.write(rows + member * ROW, head)
            self._heads[member] = head

    # the button
    def ask(self, gd, hdr: int, member: int, back: bool) -> Tuple[Optional["pickpocket.Attempt"], bool]:
        """Member MEMBER's button let go of: (what to say, whether its turn is over)."""
        rows = self.rows(gd, hdr)
        if rows is None or not 0 <= member < game.PARTY_SIZE or not gd.fight_on():
            return None, False
        if back != bool(self._live(gd, hdr) >> member & 1):
            return None, False
        who = gd.creature_name(member)
        if back:
            name = self.live.pop(member, "beast")
            self._undo(gd, hdr, rows, member)
            log = f"{who} is no longer a {name}{self._heal(gd, member)}"
        else:
            name = self.beast(gd, member)
            if name is None:
                return None, False
            if self.left(gd, member) <= 0:
                return pickpocket.Attempt(f"{who} can't change shape again today.", []), False
            self._change(gd, hdr, rows, member, name)
            self._use_up(gd, member)
            log = f"{who} becomes a {name}{self._heal(gd, member)} ({self.left(gd, member)} left today)"
        self._heads.pop(member, None)
        self._head(gd, rows, member)
        return pickpocket.Attempt("", [log]), True

    def _heal(self, gd, member: int) -> str:
        """The change heals 10% to 60% of what the druid has lost."""
        rec, sheet = gd.creature(member), gd.sheet(member)
        now, = struct.unpack_from("<h", rec, 0)
        most, = struct.unpack_from("<H", sheet, game.SHEET_MAX_HP)
        lost = most - now
        if lost <= 0:
            return ""
        d6 = self.roll(1, 6)
        healed = lost * d6 * 10 // 100
        gd.guest.write(self._creature(gd, member), struct.pack("<h", now + healed))
        return f", healed {healed} HP: 1d6 = [{d6}] x 10% of the {lost} lost"

    # the records
    def _creature(self, gd, member: int) -> int:
        lay = self.layout
        return game.far_pointer(gd.guest, gd.ds, lay.creatures) + member * lay.creature_size

    def _written(self, gd, member: int, name: str) -> List[Tuple[int, bytes]]:
        """(address, bytes) of all the beast puts over the druid's numbers, its picture first."""
        lay, beast = self.layout, BEASTS[name]
        creature = self._creature(gd, member)
        number, = struct.unpack("<H", gd.guest.read(creature + game.CREATURE_SHEET_INDEX, 2))
        sheet = game.far_pointer(gd.guest, gd.ds, lay.sheets) + number * lay.sheet_size
        thing = gd.ds * 16 + lay.things + member * lay.thing_size
        picture = (beastforms.WAKE_FORMS if self.wake else beastforms.SL_FORMS)[name].picture
        attacks = (*beast.attacks, *((0, 0, 0, 0),) * 3)[:3]
        out = [(thing + lay.picture, struct.pack("<H", picture)),
               (thing + lay.slot, b"\xff\xff"),  # (its picture loaded again)
               (creature + game.CREATURE_ITEM_LISTS[0], NO_ITEMS * 2),  # (what it wears and shoots, not its pack)
               (creature + lay.ac, struct.pack("<bB", beast.ac, beast.move)),
               (sheet + lay.sheet_ac, struct.pack("<bB", beast.ac, beast.move)),
               (sheet + lay.natural, struct.pack("9B3b", *(a[i] for i in range(4) for a in attacks)))]
        kind = beast.rav_kind if self.wake else beast.kind
        if kind:
            out.append((creature + lay.kind, kind.to_bytes(lay.kind_size, "little")))
        return out

    def _change(self, gd, hdr: int, rows: int, member: int, name: str) -> None:
        """The druid's own numbers into its row, the row marked live, and the beast's written."""
        written = self._written(gd, member, name)
        itemgate.hold(gd)  # (its item lists are taken off it)
        row = rows + member * ROW
        lay = self.layout
        slot = gd.ds * 16 + lay.things + member * lay.thing_size + lay.slot
        body = b""
        for at, data in written:
            old = b"\xff\xff" if at == slot else gd.guest.read(at, len(data))
            body += far(at) + struct.pack("<H", len(data)) + old
        body = bytes((ORDER.index(name), len(written))) + far(written[0][0]) + written[0][1] + body
        if FORM + len(body) > ROW:
            raise ValueError("a beast's row is too long")
        gd.guest.write(row + FORM, body)
        gd.guest.write(written[0][0], written[0][1])
        gd.guest.write(hdr + lay.live, struct.pack("<H", self._live(gd, hdr) | 1 << member))
        for at, data in written[1:]:
            gd.guest.write(at, data)
        self.live[member] = name

    def _undo(self, gd, hdr: int, rows: int, member: int) -> None:
        """The druid's own numbers put back from its row (the helper's SHAPE_UNDO)."""
        itemgate.hold(gd)
        row = gd.guest.read(rows + member * ROW, ROW)
        gd.guest.write(hdr + self.layout.live, struct.pack("<H", self._live(gd, hdr) & ~(1 << member)))
        at = PIECES
        for _ in range(row[COUNT]):
            off, seg, size = struct.unpack_from("<HHH", row, at)
            gd.guest.write(seg * 16 + off, row[at + 6:at + 6 + size])
            at += 6 + size
