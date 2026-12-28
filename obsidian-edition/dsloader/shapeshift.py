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

Who changes when, how often and with what luck is shapekits.py's. The changes used up today are in one of the game's
saved long numbers (`LONG`): five bits a party member, three for its changes and two for the ones it was stuck after,
then the day (`Used`).
"""

import random
import struct
import time
from typing import Callable, Collection, Dict, List, NamedTuple, Optional, Tuple

from . import (beastforms, game, idle, itemgate, journal, kits, pickpocket, ravager, ravdress, robes, shapeanim, shapekits, sprites,
               stuckwalk)

SHAPE_BY = 0xFD00  # USE_ITEM for the button's click (DSCLOG's SHAPE_BY): the member its low byte; USE_WHO 1 to change back
# The answer to the button (USE_TAKEN, the sequel's SHAPE_TURN): refused; the change made; the druid's turn over with it;
# or nothing yet, its spell weapons to be ended first and the button asked again (SHAPE_AGAIN)
CHANGE_SOUND = 83  # Shattered Lands' own, one of those its spells are cast with (Wake's: DSCLOG2's ARROWS_SOUND)
REFUSED, MADE, TURN_OVER, AGAIN = 0, 1, 2, 3
# The effects that put a weapon in the hand, which only the game's own routine takes out of it (SHAPE_DISARM's lists).
BLADES, WAKE_BLADES = {70, 71, 72}, {17, 39, 43, 63, 81, 90, 95}
LONG = 17  # (areastory.LOADER_LONGS)
TSR_SHAPE_LIVE, TSR_SHAPE_OFF, TSR_SHAPE_SAVES = 1906, 1908, 1910  # (DSCLOG's header; DSCLOG2's are two words together too: Layout.live)
MARK = b"SHAPE"
BUTTON, BACK_BUTTON = 6, 7  # (SHAPE_BUTTON)
ROW, NAME_SIZE = 192, 27
NAME, FORM, COUNT, CHECK, PIECES, TIME = 1, 28, 29, 30, 36, 188  # (TIME: the Loader's own, the game's time of the last change and 1, 0 none)
STUCK = 0x80  # (in FORM: the member can't change back in this fight)
NO_ITEMS = struct.pack("<H", 0x270F)
SCORE = 12  # a beast's STR and DEX before spells: neither helps nor hurts (as the games' monsters)
SCORES_AT = 4  # (the piece of a row that has the druid's own two of its sheet, the creature's next: Shape._written, SHAPE_OWN)
NO_POWER = 0xFFFF
WYVERN_KIND, MASTYRIAL_KIND = 2, 10  # Shattered Lands' kinds with these beasts' stings (gamepatch "wyvern_shape", "mastyrial_shape")
CRUSHING_CLASS = 8  # the sequel's resistance class that crushing weapons do nothing to (ravager "mastyrial_class")
WAKE_POISONER = 0x0E  # the sequel's monster kind whose hits ask SHAPE_POISON for a power
ANIMATION_MOST = 6.0  # seconds: an animation not over by then (the game paused) is cut short
# What an animation leaves free in the game's store of pictures, which nothing is taken out of until the next area
# (sprites.STORE_SIZE): its own and the beast's, the game's own new ones. Of the table's 300 places a change takes
# two, the beast's either way, so 18 stay for the game (Tyr's market has 272 taken)
ANIMATION_ROOM, ANIMATION_SLOTS = 0x10000 + sprites.STORE_SPARE, 20
STANCES = (0, 17, 34, 51)  # the steps a figure's script stands at: its back to us, then a quarter turn each
FACES = (13, 34, 47)  # ... and the first step that faces each of the last three ways (a walk aslant is before the stance it ends in)


class Beast(NamedTuple):
    name: str
    ac: int
    move: int
    attacks: Tuple[Tuple[int, int, int, int], ...]  # (halves a round, dice, sides, bonus), the poisoned one last
    names: Tuple[str, ...]  # (each one's, for the dice log)
    kind: int = 0  # Shattered Lands' monster kind, for its poison (the last attack's); 0 leaves the druid's
    power: int = NO_POWER  # the power the sequel's last attack casts, for the same (SHAPE_POWERS)
    mends: int = 0  # the HP it gets back each round (the Loader's: _mend)
    resists: int = 0  # the sequel's resistance class (Shattered Lands' is its kind's) ...
    proof: str = ""  # ... and why a blow does nothing to it, for the dice log


# The numbers are the games' own (their monsters' sheets) but the wyvern's movement: 24, its flying speed (Daaki)
BEASTS = {
    "jaguar": Beast("jaguar", 6, 15, ((4, 1, 3, 0), (2, 1, 8, 0)), ("a claw", "its bite")),
    "wyvern": Beast("wyvern", 3, 24, ((2, 2, 8, 0), (2, 1, 6, 0)), ("its bite", "its sting"), WYVERN_KIND, 179),
    "mastyrial": Beast("mastyrial", 0, 15, ((4, 1, 10, 0), (2, 2, 6, 0), (2, 1, 6, 0)),
                       ("a pincer", "its bite", "its sting"), MASTYRIAL_KIND, 274, 3, CRUSHING_CLASS,
                       "crushing weapons can't hurt a mastyrial"),
    "fire drake": Beast("fire drake", -3, 12, ((4, 1, 10, 10), (2, 3, 8, 0), (2, 4, 8, 0)),
                        ("a claw", "its bite", "its tail")),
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
    thac0: int
    creature_scores: int  # STR and DEX as they stand ...
    scores: int  # ... and on the sheet
    sheet_ac: int
    natural: int  # the sheet's natural attacks: halves, dice, sides and bonus, three of each
    things: int  # DS: the map's things
    thing_size: int
    slot: int
    script: int  # the thing's animation script: the slot it is loaded in, or less its number until it is; then its step
    scripts: int  # DS: how many things use each slot's (9 bytes apart)
    picture: int
    tail: int  # the helper's header: its tail's segment ...
    live: int  # ... SHAPE_LIVE, and after it SHAPE_ROWS' offset
    saves: int  # ... and SHAPE_SAVES
    pointers: Tuple[int, int]  # DS: the pointer's mode, and what the screens put back as it (words)
    figure: int  # creature: the figure picked for it (a word)
    loaded: int  # DS: how many pictures the game has loaded (a word)
    table: int  # the load segment's: their table (sprites.PICTURE_ENTRY)
    store: int  # the bytes of its store of them (arealimits.STORE)


SL = Layout(game.CREATURES_PTR, game.CREATURE_SIZE, game.SHEETS_PTR, game.SHEET_SIZE, 0x16, 2, 0x1A,
            game.CREATURE_THAC0, game.CREATURE_ABILITIES, 0x1B, game.SHEET_BASE_AC, game.SHEET_NATURAL_HALVES, 0x6694, 32, 0x0F, 0x15, 0x6450, 0x18,
            1834, TSR_SHAPE_LIVE, TSR_SHAPE_SAVES, (0x11B8, 0x4C25),
            sprites.CREATURE_FIGURE, sprites.PICTURE_COUNT, sprites.PICTURE_TABLE_SEG * 16, sprites.STORE_SIZE)
WAKE = Layout(ravager.CREATURES_PTR, ravager.CREATURE_SIZE, ravager.SHEETS_PTR, ravager.SHEET_SIZE,
              *(ravager.creature_field(0x16), 1, *map(ravager.creature_field, (0x1A, game.CREATURE_THAC0, 0x22))),
              *map(ravager.sheet_field, (0x1B, SL.sheet_ac, SL.natural)),
              ravager.MAP_OBJECTS, 0x25, 0x10, 0x16, 0x6577, 0x19, 1834, 2148, 2162, (0x1440, 0x4596),
              ravdress.CREATURE_FIGURE, ravdress.CACHE_COUNT, ravdress.CACHE_SEG * 16 + ravdress.CACHE_OFF, 0x123360)
WALKING, AIMING = 1, 5  # (the pointer's modes)
FOOT = 7  # (a map thing's: the point of its frame it stands on; its frame and size: slot + 2)
WAKE_ORDERS = 0x3F49 * 16 + 0x8A7  # (from the load segment: what each thing is walking to, stuckwalk's table)
WAKE_RESIST = 0x0F  # (the creature's resistance class: ravlog.CREATURE_RESIST)
WAKE_TURN, WAKE_POWERS, WAKE_END = 2152, 2154, 2166  # (DSCLOG2's SHAPE_TURN, SHAPE_POWERS, and where its header ends)


class Used(NamedTuple):
    """What one member has used up today."""
    changes: int = 0
    stuck: int = 0


def unpack(number: int, today: int) -> List[Used]:
    """Each member's from the saved NUMBER, all new on another day than TODAY."""
    if number >> 20 != today & 0xFFF:
        return [Used()] * game.PARTY_SIZE
    return [Used(number >> 5 * m & 7, number >> 5 * m + 3 & 3) for m in range(game.PARTY_SIZE)]


def pack(used: List[Used], today: int) -> int:
    return (today & 0xFFF) << 20 | sum((min(u.changes, 7) | min(u.stuck, 3) << 3) << 5 * m for m, u in enumerate(used))


def score(number: int) -> int:
    return max(1, min(25, number))


def far(at: int) -> bytes:
    return struct.pack("<HH", at & 0xF, at >> 4)


class Shape:
    """The party's Shapeshift, for one game (LAYOUT)."""

    def __init__(self, wake: bool = False, roll: Callable[[int, int], int] = random.randint):
        self.layout, self.wake, self.roll = WAKE if wake else SL, wake, roll
        self.live: Dict[int, str] = {}  # each changed member's beast, as the helper has it
        self.shown: Optional[Dict[str, beastforms.Form]] = None  # (the beasts this copy of the game has pictures of: beast)
        self.seen: Optional[Collection[int]] = None  # (the changes this copy has pictures of: _animation)
        self.healing: Dict[int, int] = {}  # (by member, for the dice log: what a change healed, till it is seen)
        self.mended: Dict[int, int] = {}  # (the same of a mastyrial's healing each round)
        self._leaving: Dict[int, float] = {}  # changing back: each one's figure's animation, when it must be over (_settle)
        self._moving: Dict[int, float] = {}  # ... and changing into a beast
        self._stood: Dict[int, Tuple[int, ...]] = {}  # ... and how it stood as it began (_stand)
        self._rounds: Dict[int, Optional[int]] = {}  # (the game's time, one a round, each of them last healed at: _mend)
        self._heads: Dict[int, bytes] = {}  # what the rows' buttons and words were last written as
        self._rows: Optional[Tuple[int, int]] = None  # (the helper's header, its rows)

    def _write(self, gd, at: int, data: bytes) -> None:
        """DATA to AT (the sequel's memory is only written where a feature says it will: ravlog's guest)."""
        guest = gd.guest
        if not self.wake:
            guest.write(at, data)
            return
        before = guest.writable
        guest.allow([(at, len(data))])
        try:
            guest.write(at, data)
        finally:
            guest.writable = before

    @property
    def changing(self) -> bool:
        """Whether a change is on the screen as an animation: the turn is as good as over."""
        return bool(self._moving or self._leaving)

    # the helper's rows
    def rows(self, gd, hdr: Optional[int]) -> Optional[int]:
        """Where SHAPE_ROWS is, None with a helper that hasn't them."""
        if hdr is None:
            return None
        if self._rows is None or self._rows[0] != hdr:
            seg, = struct.unpack("<H", gd.guest.read(hdr + self.layout.tail, 2))
            off, = struct.unpack("<H", gd.guest.read(hdr + self.layout.live + TSR_SHAPE_OFF - TSR_SHAPE_LIVE, 2))
            at = seg * 16 + off
            if gd.guest.read(at - len(MARK), len(MARK)) != MARK:
                return None
            self._rows, self._heads = (hdr, at), {}
        return self._rows[1]

    def _live(self, gd, hdr: int) -> int:
        return struct.unpack("<H", gd.guest.read(hdr + self.layout.live, 2))[0]

    # what a druid may do
    def beast(self, gd, member: int) -> Optional[str]:
        """The beast member MEMBER can turn into, by its druid level and kit."""
        if not gd.in_party(member):
            return None
        level = shapekits.druid_level(gd.sheet(member))
        if not level:
            return None
        if self.shown is None:
            from . import launch
            self.shown = beastforms.shown(launch.DOS_DIR, self.wake)
        return shapekits.form(level, gd.kit_ids(member), self.wake, self.shown)

    def _today(self, gd) -> int:
        return journal.day_of(gd.game_time()) or 0

    def used(self, gd) -> List[Used]:
        number, = struct.unpack("<I", gd.guest.read(game.longs_pointer(gd) + 4 * LONG, 4))
        return unpack(number, self._today(gd))

    def left(self, gd, member: int) -> int:
        """The changes member MEMBER has left today."""
        most = shapekits.changes_a_day(gd.kit_ids(member), gd.outdoors(member)) + robes.changes(*gd.robe_worn(member))
        return max(0, most - self.used(gd)[member].changes)

    def _use_up(self, gd, member: int, stuck: bool) -> None:
        used = self.used(gd)
        used[member] = Used(used[member].changes + 1, used[member].stuck + stuck)
        self._write(gd, game.longs_pointer(gd) + 4 * LONG, struct.pack("<I", pack(used, self._today(gd))))

    # each pass
    def update(self, gd, hdr: Optional[int]) -> List[str]:
        """The buttons and their words as they stand, and lines for the druids the helper has turned back."""
        rows = self.rows(gd, hdr)
        if rows is None:
            return []
        live, fighting, out = self._live(gd, hdr), gd.fight_on(), []
        gd.beasts = self.live
        gd.sting_saves = struct.unpack("4b", gd.guest.read(hdr + self.layout.saves, 4)) if live else (0,) * game.PARTY_SIZE
        for member in range(game.PARTY_SIZE):
            if live >> member & 1:
                if member not in self.live:  # (a Loader started in the middle of the fight)
                    self.live[member] = self._form(gd, rows, member)
                self._settle(gd, hdr, rows, member)
                if fighting and member in self.live and member not in self._leaving:
                    self._mend(gd, hdr, member)
            elif member in self.live:
                name = self.live.pop(member)
                self._heads.pop(member, None)
                self._moving.pop(member, None)
                if self._leaving.pop(member, None):
                    continue  # (told of as it was asked)
                who = gd.creature_name(member)
                fallen = fighting and struct.unpack_from("<h", gd.creature(member), 0)[0] <= 0
                out.append(f"{who} {'falls and is' if fallen else 'is'} no longer a {name}" if fighting else
                           f"The fight is over, and {who} is no longer a {name}")
            if not fighting and any(gd.guest.read(rows + member * ROW + TIME, 4)):
                self._write(gd, rows + member * ROW + TIME, bytes(4))
            self._head(gd, rows, member)
        return out

    def _form(self, gd, rows: int, member: int) -> str:
        """The beast a changed member is, by the helper's row."""
        return ORDER[(gd.guest.read(rows + member * ROW + FORM, 1)[0] & ~STUCK) % len(ORDER)]

    def _mend(self, gd, hdr: int, member: int) -> None:
        """A mastyrial heals each new round."""
        mends, now = BEASTS[self.live[member]].mends, gd.game_time()
        if self._rounds.setdefault(member, now) == now:
            return
        hp = lambda: struct.unpack_from("<h", gd.creature(member), 0)[0]
        most, = struct.unpack_from("<H", gd.sheet(member), game.SHEET_MAX_HP)
        if mends and 0 < hp() < most:
            itemgate.hold(gd)
            # (looked at again: the fight may have ended in that wait, or in _settle's, and the helper has turned the druid
            # back; the druid itself heals nothing, and the round may have cost the beast more)
            now_hp = hp()
            if self._live(gd, hdr) >> member & 1 and gd.fight_on() and 0 < now_hp < most:
                healed = min(mends, most - now_hp)
                self._write(gd, self._creature(gd, member), struct.pack("<h", now_hp + healed))
                self.mended[member] = self.mended.get(member, 0) + healed
        self._rounds[member] = now

    def _drop_aim(self, gd) -> None:
        """An aim left up (a power chosen, then the USE screen again) dropped, as the game drops it for a power that
        needs none (893F2h; the sequel's 9748Eh): the turn can't end with one up, and the beast could still cast it."""
        for at in self.layout.pointers:
            if gd.guest.read(gd.ds * 16 + at, 2) == struct.pack("<H", AIMING):
                self._write(gd, gd.ds * 16 + at, struct.pack("<H", WALKING))

    def _head(self, gd, rows: int, member: int) -> None:
        if member in self.live:
            kind, name = BACK_BUTTON, "OWN SHAPE"
        elif self.beast(gd, member) is not None:
            kind, name = BUTTON, f"SHAPESHIFT ({self.left(gd, member)} LEFT)"
        else:
            kind, name = 0, ""
        head = bytes((kind,)) + name.encode("ascii").ljust(NAME_SIZE, b"\0")
        if self._heads.get(member) != head:
            self._write(gd, rows + member * ROW, head)
            self._heads[member] = head

    # the button
    def ask(self, gd, hdr: int, member: int, back: bool) -> Tuple[Optional["pickpocket.Attempt"], int]:
        """Member MEMBER's button let go of: (what to say, the answer: REFUSED to AGAIN)."""
        rows = self.rows(gd, hdr)
        if rows is None or not 0 <= member < game.PARTY_SIZE or not gd.fight_on():
            return None, REFUSED
        if back != bool(self._live(gd, hdr) >> member & 1) or member in self._leaving:
            return None, REFUSED
        who, kids = gd.creature_name(member), gd.kit_ids(member)
        row = rows + member * ROW
        free, now = shapekits.free_change(kids), struct.pack("<I", (gd.game_time() or 0) + 1)
        if free and gd.guest.read(row + TIME, 4) == now:
            return pickpocket.Attempt(f"{who} can change shape only once a round.", []), REFUSED
        if back:
            if gd.guest.read(row + FORM, 1)[0] & STUCK:
                return pickpocket.Attempt(f"The beast won't let go of {who} until the fight is over.", []), REFUSED
            name = self.live.get(member) or self._form(gd, rows, member)
            if not self._leave(gd, rows, member, name):
                self.live.pop(member, None)
                self._undo(gd, hdr, rows, member)
            log = f"{who} is no longer a {name}{self._heal(gd, member, kids)}"
        else:
            name, refused = self.beast(gd, member), None
            if name is None:
                return None, REFUSED
            if not shapekits.may_change(kids, gd.outdoors(member)):
                refused = f"{who} can only change shape outdoors."
            elif self.left(gd, member) <= 0:
                refused = f"{who} can't change shape again today."
            if refused:
                return pickpocket.Attempt(refused, []), REFUSED
            blades = WAKE_BLADES if self.wake else BLADES
            if any(e.owner == member and e.id in blades for e in gd.effects()):
                return None, AGAIN
            left = self.left(gd, member) - 1  # (counted now: the beast's gear is put aside, and a robe's change with it)
            self._change(gd, hdr, rows, member, name)
            stuck, saved = self._sticks(gd, member, kids)
            if stuck:
                self._write(gd, row + FORM, bytes((ORDER.index(name) | STUCK,)))
            self._use_up(gd, member, stuck)
            log = f"{who} becomes a {name}{self._heal(gd, member, kids)} ({left} left today){saved}"
        self._write(gd, row + TIME, now)
        self._drop_aim(gd)
        self._heads.pop(member, None)
        self._head(gd, rows, member)
        return pickpocket.Attempt("", [log]), MADE if free else TURN_OVER

    def _sticks(self, gd, member: int, kids) -> Tuple[bool, str]:
        """Whether the change now made leaves a Shapeshifter in the beast's shape until the fight ends, and the save."""
        used = self.used(gd)[member]
        if shapekits.free_change(kids) and used.changes + 1 >= shapekits.RISKY_CHANGE:
            save, roll = gd.sheet(member)[game.SHEET_SAVES + 4], self.roll(1, 20)
            stuck = shapekits.sticks(kids, used.changes + 1, roll, save, used.stuck)
            minus = f" -{used.stuck}" if used.stuck else ""
            return stuck, (f"; save against spells: d20 = {roll}{minus}, needs {save} -> "
                           f"{'stuck in this shape for the fight' if stuck else 'can change back'}")
        return False, ""

    def _heal(self, gd, member: int, kids) -> str:
        """The change heals part of what the druid has lost."""
        now, = struct.unpack_from("<h", gd.creature(member), 0)
        most, = struct.unpack_from("<H", gd.sheet(member), game.SHEET_MAX_HP)
        if most <= now:
            return ""
        d6 = self.roll(1, shapekits.HEAL_DIE)
        healed = shapekits.healed(kids, d6, now, most)
        self._write(gd, self._creature(gd, member), struct.pack("<h", now + healed))
        self.healing[member] = healed
        return f", healed {healed} HP: d6 = {d6}, {shapekits.heal_percent(kids, d6)}% of the {most - now} lost"

    def blows(self, gd, member: int) -> shapekits.Blows:
        """What member MEMBER's kit makes of its beast's attacks."""
        return shapekits.blows(gd.kit_ids(member), gd.wild.get(member))

    def attack(self, gd, member: int, place: Optional[int], effects=()) -> Optional[Tuple[str, str]]:
        """The attack in PLACE of a changed member's: its name and dice, with its EFFECTS (GameData.natural_attack)."""
        names = BEASTS[self.live[member]].names if member in self.live else ()
        return gd.natural_attack(member, place, effects, dict(enumerate(names))) if names else None

    # the records
    def _creature(self, gd, member: int) -> int:
        lay = self.layout
        return game.far_pointer(gd.guest, gd.ds, lay.creatures) + member * lay.creature_size

    def _stance(self, gd, thing: int) -> Tuple[int, int]:
        """Which way the figure at THING looks, as its script's step says (the place in STANCES: the beast faces the same
        way), and the step it stands at so."""
        script, step = struct.unpack("<hB", gd.guest.read(thing + self.layout.script, 3))
        if script > 0:  # (loaded: where its steps are, and how many)
            off, seg, count = struct.unpack("<HHH", gd.guest.read(gd.ds * 16 + self.layout.scripts + 9 * script + 3, 6))
            made = gd.guest.read(seg * 16 + off, min(count, 256) * idle.STEP)
            made = [made[at:at + idle.STEP] for at in range(0, len(made), idle.STEP)]
        else:  # (put out of memory: the copy it comes from, #1716)
            from . import launch
            made = idle.steps(beastforms.script_in(launch.DOS_DIR, self.wake, -script))
        looks = idle.facing(made, step)
        if looks is not None:
            return looks, idle.stances(made)[looks]
        looks = sum(step >= first for first in FACES)
        return looks, STANCES[looks]

    def _drawn(self, name: str) -> beastforms.Form:
        """The beast NAME as this copy of the game draws it."""
        return (self.shown or {}).get(name) or (beastforms.WAKE_FORMS if self.wake else beastforms.SL_FORMS)[name]

    def _written(self, gd, member: int, name: str) -> List[Tuple[int, bytes]]:
        """(address, bytes) of all the beast puts over the druid's numbers, its picture first."""
        lay, beast = self.layout, BEASTS[name]
        creature = self._creature(gd, member)
        number, = struct.unpack("<H", gd.guest.read(creature + game.CREATURE_SHEET_INDEX, 2))
        sheet = game.far_pointer(gd.guest, gd.ds, lay.sheets) + number * lay.sheet_size
        thing = gd.ds * 16 + lay.things + member * lay.thing_size
        form = self._drawn(name)
        picture, script, moving = form.picture, form.script, self._animation(gd, member, name)
        step = form.stances[self._stance(gd, thing)[0]]
        if moving:
            picture, script, step = moving, moving, shapeanim.OUT_STEP
        scores = bytes(score(SCORE + now - own) for now, own in  # (what the druid's spells give it, the beast has too)
                       zip(gd.guest.read(creature + lay.creature_scores, 2), gd.guest.read(sheet + lay.scores, 2)))
        blows, thac0 = self.blows(gd, member), creature + lay.thac0
        attacks = [(halves, dice, sides, bonus + blows.damage) for halves, dice, sides, bonus in beast.attacks]  # (the game's least is 1)
        attacks[0] = (attacks[0][0] + blows.halves, *attacks[0][1:])
        attacks = (*attacks, *((0, 0, 0, 0),) * 3)[:3]
        out = [(thing + lay.picture, struct.pack("<H", picture)),
               (thing + lay.slot, b"\xff\xff"),  # (its picture loaded again)
               (thing + lay.script, struct.pack("<hB", -script, step)),
               (creature + game.CREATURE_ITEM_LISTS[0], NO_ITEMS * 2),  # (what it wears and shoots, not its pack)
               (sheet + lay.scores, bytes(2 * [SCORE])),
               (creature + lay.creature_scores, scores),
               (creature + lay.ac, struct.pack("<bB", beast.ac, beast.move)),
               (sheet + lay.sheet_ac, struct.pack("<bB", beast.ac, beast.move)),
               (sheet + lay.natural, struct.pack("9B3b", *(a[i] for i in range(4) for a in attacks)))]
        if blows.to_hit:
            out.append((thac0, struct.pack("b", struct.unpack("b", gd.guest.read(thac0, 1))[0] - blows.to_hit)))
        kind = beast.kind
        if self.wake and beast.power != NO_POWER:
            kind = WAKE_POISONER
        if kind:
            out.append((creature + lay.kind, kind.to_bytes(lay.kind_size, "little")))
        if self.wake and beast.resists:
            out.append((creature + WAKE_RESIST, bytes((beast.resists,))))
        return out

    def _change(self, gd, hdr: int, rows: int, member: int, name: str) -> None:
        """The druid's own numbers into its row, the row marked live, and the beast's written."""
        written = self._written(gd, member, name)
        itemgate.hold(gd)  # (its item lists are taken off it)
        thing = gd.guest.read(self._thing(gd, member), self.layout.thing_size)
        self._stood[member] = (*thing[self.layout.slot + 2:][:1], *thing[FOOT:FOOT + 2], *thing[self.layout.slot + 3:][:2])
        row = rows + member * ROW
        lay = self.layout
        slot = gd.ds * 16 + lay.things + member * lay.thing_size + lay.slot
        body = b""
        for at, data in written:
            old = b"\xff\xff" if at == slot else gd.guest.read(at, len(data))
            if at == slot - lay.slot + lay.script:  # (standing: a walk's last step, run again, would walk once more)
                old = old[:2] + bytes((self._stance(gd, slot - lay.slot)[1],))
            body += far(at) + struct.pack("<H", len(data)) + old
        body = bytes((ORDER.index(name), len(written))) + far(written[0][0]) + written[0][1] + body
        if FORM + len(body) > TIME:
            raise ValueError("a beast's row is too long")
        self._write(gd, row + FORM, body)
        self._write(gd, written[0][0], written[0][1])
        self._write(gd, hdr + lay.live, struct.pack("<H", self._live(gd, hdr) | 1 << member))
        for at, data in written[1:]:
            self._write(gd, at, data)
        self._run_figure(gd, member)
        if self.wake:
            self._write(gd, hdr + WAKE_POWERS + 2 * member, struct.pack("<H", BEASTS[name].power))
        save = shapekits.sting_save(name, shapekits.druid_level(gd.sheet(member)))
        self._write(gd, hdr + lay.saves + member, struct.pack("b", save))
        self.live[member] = name
        self._rounds[member] = gd.game_time()
        if struct.unpack("<H", written[0][1])[0] in shapeanim.OWN:
            self._moving[member] = time.monotonic() + ANIMATION_MOST

    def _thing(self, gd, member: int) -> int:
        return gd.ds * 16 + self.layout.things + member * self.layout.thing_size

    def _animation(self, gd, member: int, name: str) -> Optional[int]:
        """The picture that shows MEMBER become a NAME: None if this copy of the game has none, or the store no room."""
        if self.seen is None:
            from . import launch
            self.seen = beastforms.scripts(launch.DOS_DIR, self.wake) & set(shapeanim.OWN)
        lay = self.layout
        figure = sprites.PARTY_OBJECTS[0] + struct.unpack_from("<H", gd.creature(member), lay.figure)[0]
        picture = shapeanim.picture(figure, name) if figure in shapeanim.FIGURES else None
        if picture not in self.seen:
            return None
        count, = struct.unpack("<H", gd.guest.read(gd.ds * 16 + lay.loaded, 2))
        if count > sprites.PICTURES_MOST:
            return None
        table = gd.guest.read(gd.load_seg * 16 + lay.table, count * sprites.PICTURE_ENTRY)
        loaded = list(struct.iter_unpack("<HIi6x", table))
        if any(number == picture for number, _, _ in loaded):  # (as it is for the way back: nothing new to load)
            return picture
        end = max((length + place for _, length, place in loaded if place >= 0), default=0)
        return picture if count + ANIMATION_SLOTS <= sprites.PICTURES_MOST and end + ANIMATION_ROOM <= lay.store else None

    def _show(self, gd, rows: int, member: int, picture: int, script: int, step: int) -> None:
        """A changed member's figure is PICTURE now, at STEP of SCRIPT: in its row too, or the helper would put nothing back."""
        itemgate.hold(gd)
        lay, thing = self.layout, self._thing(gd, member)
        self._let_go(gd, thing)
        self._write(gd, rows + member * ROW + CHECK + 4, struct.pack("<H", picture))
        self._write(gd, thing + lay.picture, struct.pack("<H", picture))
        self._write(gd, thing + lay.slot, b"\xff\xff")
        self._write(gd, thing + lay.script, struct.pack("<hB", -script, step))
        self._run_figure(gd, member)

    def _leave(self, gd, rows: int, member: int, name: str) -> bool:
        """The change back begun as an animation: the druid is a beast until it is over (_settle). False without one."""
        moving = self._animation(gd, member, name)
        if not moving:
            return False
        self._moving.pop(member, None)
        self._show(gd, rows, member, moving, moving, shapeanim.BACK_STEP)
        self._leaving[member] = time.monotonic() + ANIMATION_MOST
        return True

    def _settle(self, gd, hdr: int, rows: int, member: int) -> None:
        """An animation that has run out: the beast's own figure, or the druid itself again."""
        if self._over(gd, member) is None:
            return
        itemgate.hold(gd)
        # (looked at again: the helper may have turned the druid back itself in the wait, as the fight ended. Turned back
        # twice, it had scores worked out from its own as if they were the beast's)
        leaving = self._over(gd, member) if self._live(gd, hdr) >> member & 1 else None
        if leaving is None:
            return
        if leaving:
            self._leaving.pop(member, None)
            self.live.pop(member, None)
            self._undo(gd, hdr, rows, member)
            if member in self._stood:
                self._stand(gd, member, self._stood[member])
        else:
            self._moving.pop(member, None)
            form = self._drawn(self.live[member])
            self._show(gd, rows, member, form.picture, form.script, form.stances[shapeanim.FACES])
            self._stand(gd, member, form.stood)

    def _over(self, gd, member: int) -> Optional[bool]:
        """Whether an animation that has run out was the change back; None while one runs, or with none."""
        thing, lay = self._thing(gd, member), self.layout
        picture, = struct.unpack("<H", gd.guest.read(thing + lay.picture, 2))
        if picture not in shapeanim.OWN:
            return None
        seen = gd.guest.read(thing + lay.slot, lay.script + 3 - lay.slot)
        script, step = struct.unpack_from("<hB", seen, lay.script - lay.slot)
        leaving = member in self._leaving or step >= shapeanim.BACK_STEP  # (the last for a Loader started meanwhile)
        until = (self._leaving if leaving else self._moving).get(member, 0)
        # Its last step is the one to run next while the one before it still shows: over then, the smaller figure drawn on
        # it left that one's top on the screen (the game clears what the figure covers as its record says)
        last = step in (shapeanim.OUT_LAST, shapeanim.BACK_LAST) and seen[2] == shapeanim.last_frame(self.live[member], leaving)
        if not (script > 0 and (step == 0 or last) or time.monotonic() > until):
            return None
        return leaving

    def _stand(self, gd, member: int, stood: Tuple[int, ...]) -> None:
        """MEMBER's figure drawn as STOOD (its frame, foot point and size) until the game runs its script, which may be a
        second later as the turn passes on: it was drawn with the animation's frame number."""
        for at, data in sprites.stood_writes(gd.guest, self._thing(gd, member), self.layout.slot, stood):
            self._write(gd, at, data)

    def _let_go(self, gd, thing: int) -> None:
        """The script THING has loaded let go of, as the game does."""
        script, = struct.unpack("<h", gd.guest.read(thing + self.layout.script, 2))
        if script > 0:
            users = gd.ds * 16 + self.layout.scripts + 9 * script
            count = gd.guest.read(users, 1)[0]
            if count:
                self._write(gd, users, bytes((count - 1,)))

    def _run_figure(self, gd, member: int) -> None:
        """The figure's script to be run: the game skips one at rest, and the new picture would not be loaded (nothing was drawn
        where the druid stood until it walked). Wake of the Ravager stops the script of one that stands where its last walk led
        with that order still up, as it does for the rest of the turn: the change was not seen after a walk."""
        if self.wake:
            order = gd.load_seg * 16 + WAKE_ORDERS + member * stuckwalk.ENTRY
            if struct.unpack("<H", gd.guest.read(order, 2))[0] == stuckwalk.WALK:
                self._write(gd, order, bytes(2))
        flags = gd.ds * 16 + self.layout.things + member * self.layout.thing_size
        self._write(gd, flags, bytes((gd.guest.read(flags, 1)[0] | 1,)))

    def _undo(self, gd, hdr: int, rows: int, member: int) -> None:
        """The druid's own numbers put back from its row (the helper's SHAPE_UNDO). Its STR and DEX are its sheet's and what
        its spells give the beast now: the game works the beast's out again as each of them starts or ends."""
        itemgate.hold(gd)
        row = gd.guest.read(rows + member * ROW, ROW)
        self._write(gd, hdr + self.layout.live, struct.pack("<H", self._live(gd, hdr) & ~(1 << member)))
        lay, at = self.layout, PIECES
        thing = gd.ds * 16 + lay.things + member * lay.thing_size
        self._let_go(gd, thing)
        own = b""
        for piece in range(row[COUNT]):
            off, seg, size = struct.unpack_from("<HHH", row, at)
            data = row[at + 6:at + 6 + size]
            if piece == SCORES_AT:
                own = data
            elif piece == SCORES_AT + 1:
                data = bytes(score(mine + now - SCORE) for mine, now in zip(own, gd.guest.read(seg * 16 + off, size)))
            self._write(gd, seg * 16 + off, data)
            at += 6 + size
        self._run_figure(gd, member)
