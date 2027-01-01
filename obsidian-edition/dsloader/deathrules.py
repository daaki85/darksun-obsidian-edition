"""Falling, dying and Raise Dead by the book (AD&D 2nd edition), in both games: one switch (SETTING), on by default.

Bleeding (Dungeon Master's Guide, "Hovering on Death's Door"; the Dark Sun rules tell the DM to use it): a party
member at 0 hit points or below is unconscious, loses a hit point each round after and is dead at -10. The games stop
at 0 instead: the damage routine (SL 5859Ah, the sequel 5CBE4h) sets a fallen creature's hit points to 0 and leaves
it Out Cold, or kills it when one blow takes it 10 or more below. So its hit points stay 0 in the game, which then
wakes, cures and counts it as ever, and the Loader keeps how far below it is (Bleeding.below): the helpers count
what a blow took past 0 (TSR_OVER), at the round's start each member still bleeding loses one more, and at -10 the
Loader gives it the game's dead status. Healing wakes it with the hit points healed, as it always did, and a fight's
end wakes whoever is still alive. A companion who spends its turn beside it, without an attack or a spell, binds the
wounds: Out Cold still, but losing no more until it is hurt again. Foes are beaten at 0, as before, and so are the
game's own people who walk with the party.

Raise Dead (Player's Handbook, the spell and table 3, Constitution): the dead one rolls its resurrection survival or
is gone for good; the point of CON it loses takes that CON's hit points off its most at once (the games take them at
its next level); and it can do nothing until it has rested. Shattered Lands has no roll and no helplessness: both are
made here, the helplessness of effects of its own. The sequel has both, but its roll is kinder from CON 14 up
((CON - 9) x 5 + 70): a roll the book fails is made a failure here. A raising is known by its signs, a dead member up
again with a point of CON less, so the scripts' own raisings (the sequel's healing font) follow the same rule.
In Shattered Lands, whose scripts take no CON, the spell must have been cast on it as well. While a map is read the
party's records hold an older copy of it, its dead and their CON among them: nothing seen then is a raising (from
3.0.2 to 3.0.7 whoever was raised on a map paid again on the way off it, issue #2053).
A fight's end takes that helplessness off too soon, the sequel all four effects (85DE0h), Shattered Lands the Stuck
among them (789D4h): Weakness puts them back.
"""

import random
import struct
import time
from typing import Callable, Dict, List, NamedTuple, Optional, Set, Tuple

from . import aoo, game, itemgate, kalzith, psiblast, wornpower

SETTING = "death_rules"
# DSCLOG's and DSCLOG2's header: a word for each party member, the damage its blows did past its last hit point,
# added up; never cleared (the Loader looks at what it has gone up by)
TSR_OVER, RAV_OVER = 1914, 2166
DEAD_AT = 10  # points below 0
# Resurrection survival by CON, 1 to 25 (Player's Handbook, table 3)
SURVIVAL = (0, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 92, 94, 96, 98) + (100,) * 8
RAISE_DEAD = "Raise Dead"
CURES = ("Heal", "Free Action")  # (what frees the raised one before a rest, as in the sequel)
# No Attack, No spell use, Stuck and Mind Bar: the sequel's four for its raised ones (41h-44h), in SL's numbers
WEAK = (33, 50, 51, 32)
ROLL_PASSES = 20  # passes the sequel's d100 and the raising it belongs to wait for each other
AFTER_FIGHT = 3.0  # seconds after a fight's end in which the game takes the raised one's effects off (an autosave waits 4) ...
AFTER_PASSES = 5  # ... and passes, for a slow computer
LOST_IN_FIGHT = 2.0  # seconds without them in a fight that goes on: something took them off
CURE_LANDS = 10.0  # seconds after a cure in which they may go
AFTER_READ = 1.0  # seconds after a map is read before the party's records are gone by
GONE = 8  # (a creature's status in both games: no raising brings it back)
INK = (255, 90, 70)  # (the words over a fallen member)


def chosen(settings: dict) -> bool:
    return settings.get(SETTING, True) is not False


def survival(con: int) -> int:
    """The chance, in 100, of living through Raise Dead."""
    return SURVIVAL[max(1, min(25, con))]


def raise_dead(gd) -> Optional[int]:
    """The number of the spell Raise Dead in this game."""
    return next((n for n in range(1, gd.psionic_first) if gd.spell_name(n) == RAISE_DEAD), None)


def con_hp(gd, sheet: bytes, con: int) -> int:
    """The hit points CON gives the character of SHEET, as the games count them: on each level that rolls a die,
    a warrior's in full and another's up to 2; those of more than one class, game.con_share's."""
    classes = [(c, level) for c, level in zip(sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3],
                                              sheet[game.SHEET_LEVELS:game.SHEET_LEVELS + 3]) if c]
    groups = {c: gd.level_hp_group(c) for c, _ in classes}
    rules = {c: gd.level_hp_rule(c) for c, _ in classes}
    bonus = gd.level_hp_con_bonus(con)
    last = {groups[c]: rules[c].dice_levels for c, _ in classes if rules[c] is not None}
    shared = game.con_share(sheet, bonus, groups, last)
    if shared is not None:
        return shared
    dice = [(groups[c], min(level, rules[c].dice_levels)) for c, level in classes if rules[c] is not None]
    warrior = max((n for group, n in dice if group == game.WARRIOR_GROUP), default=0)
    highest = max((n for _, n in dice), default=0)
    return bonus * warrior + min(bonus, 2) * (highest - warrior)


class Member(NamedTuple):
    """A party member as a pass sees it."""
    name: str
    status: int
    hp: int
    con: int
    race: int


def look(gd, member: int) -> Optional[Member]:
    rec, sheet = gd.creature(member), gd.sheet(member)
    if len(rec) < game.CREATURE_SIZE or len(sheet) < game.SHEET_SIZE or not rec[game.CREATURE_NAME]:
        return None
    return Member(gd.creature_name(member), rec[game.CREATURE_STATUS], struct.unpack_from("<h", rec, 0)[0],
                  sheet[game.SHEET_ABILITIES + 2], sheet[game.SHEET_RACE])


def _record(gd, member: int) -> int:
    return game.table_pointer(gd.guest, gd.ds, game.CREATURES_PTR) + member * game.CREATURE_SIZE


def _sheet(gd, member: int) -> int:
    index = struct.unpack_from("<H", gd.creature(member), game.CREATURE_SHEET_INDEX)[0]
    return game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR) + index * game.SHEET_SIZE


def ranges(gd) -> List[Tuple[int, int]]:
    """(address, bytes) of what the rules write, for the sequel's guest: each member's hit points, status and most."""
    out = []
    for member in range(game.PARTY_SIZE):
        if len(gd.creature(member)) >= game.CREATURE_SIZE:
            at = _record(gd, member)
            out += [(at, 2), (at + game.CREATURE_STATUS, 1), (_sheet(gd, member) + game.SHEET_MAX_HP, 2)]
    return out


def _set_down(gd, member: int, status: int) -> None:
    at = _record(gd, member)
    gd.guest.write(at, struct.pack("<h", 0))
    gd.guest.write(at + game.CREATURE_STATUS, bytes((status,)))


def _points(n: int) -> str:
    return f"{n} hit point" + ("" if n == 1 else "s")


class Bleeding:
    """How far below 0 each fallen party member is, from one pass to the next."""

    def __init__(self, float_: Callable[[int, str], None] = lambda member, text: None):
        self.float = float_  # (words over a member's figure)
        self.below: Dict[int, int] = {}  # member -> points below 0 (less than none: Psionic Blast's wounds)
        self.bound: Set[int] = set()  # ... whose wounds are bound
        self._beside: Dict[int, Set[int]] = {}  # a fallen one -> members who have had a turn since it fell, this round
        self._busy: Set[int] = set()  # members who attacked or cast this round
        self._over: Optional[Tuple[int, ...]] = None  # (the helper's counts as last read)

    def clear(self) -> None:
        self.below.clear()
        self.bound.clear()
        self._beside.clear()
        self._busy.clear()
        self._over = None

    def acted(self, member: Optional[int]) -> None:
        """MEMBER attacked, or cast a spell or used a power: no hands free for a companion this round."""
        if member is not None:
            self._busy.add(member)

    def _past_zero(self, gd, tsr_hdr: int) -> List[int]:
        """What the blows since the last pass took from each member past its last hit point."""
        at = tsr_hdr + (RAV_OVER if gd.sequel else TSR_OVER)
        now = struct.unpack(f"<{game.PARTY_SIZE}H", gd.guest.read(at, 2 * game.PARTY_SIZE))
        was, self._over = self._over, now
        return [(n - w) & 0xFFFF for n, w in zip(now, was)] if was is not None else [0] * game.PARTY_SIZE

    @staticmethod
    def _imagined(gd, tsr_hdr: int, member: int) -> int:
        """The hit points Psionic Blast has taken from MEMBER, which are none of its wounds (psiblast)."""
        return max(0, struct.unpack("<h", gd.guest.read(tsr_hdr + psiblast.TSR_BLAST + 2 * member, 2))[0])

    def tick(self, gd, tsr_hdr: int, party: Dict[int, Member]) -> List[str]:
        """Who fell, was hurt again, or is up: every pass in a fight."""
        out: List[str] = []
        past = self._past_zero(gd, tsr_hdr)
        for member in list(self.below):
            if member not in party or party[member].status != game.OUT_COLD:  # (cured, woken, killed outright)
                if (member in party and past[member] and self.below[member] >= 0
                        and party[member].status == kalzith.DEAD_STATUS[1]):
                    out.append(f"{party[member].name} takes {past[member]} more damage, "
                               f"now at {-self.below[member] - past[member]} HP")  # (a blow's poison: what killed it)
                self._forget(member)
        for member, who in party.items():
            if who.status != game.OUT_COLD:
                continue
            if member not in self.below:
                self.below[member] = past[member] - self._imagined(gd, tsr_hdr, member)
                self._beside[member] = set()
                if 0 <= self.below[member] < DEAD_AT:  # (one that only Psionic Blast put down doesn't bleed)
                    out.append(f"{who.name} falls Out Cold, bleeding at {-self.below[member]} HP (dies at -{DEAD_AT})")
                    self.float(member, f"Bleeding {-self.below[member]}")
            elif past[member]:
                was = self.below[member]
                self.below[member] += past[member]
                self.bound.discard(member)
                self._beside[member] = set()
                if 0 <= self.below[member] < DEAD_AT:
                    out.append(f"{who.name} falls Out Cold, bleeding at {-self.below[member]} HP (dies at -{DEAD_AT})" if was < 0 else
                               f"{who.name} takes {past[member]} more damage, bleeding at {-self.below[member]} HP")
                    self.float(member, f"Bleeding {-self.below[member]}")
            out += self._dies(gd, member, who.name)
        turn = gd.whose_turn()
        if turn is not None and turn in party and party[turn].status in game.STATUS_ABLE:
            for fallen in self._beside.values():
                fallen.add(turn)
        return out

    def _forget(self, member: int) -> None:
        del self.below[member]
        self.bound.discard(member)
        self._beside.pop(member, None)

    def _dies(self, gd, member: int, name: str) -> List[str]:
        now = look(gd, member)
        if self.below[member] < DEAD_AT or now is None or now.status != game.OUT_COLD:  # (or cured this moment)
            return []
        _set_down(gd, member, kalzith.DEAD_STATUS[1])
        self._forget(member)
        self.float(member, "Dead")
        return [f"{name} is at -{DEAD_AT}: {name} dies"]

    def _helper(self, gd, fallen: int, party: Dict[int, Member]) -> Optional[int]:
        """The companion who has spent the round beside FALLEN with its hands free, or None."""
        def square(member):
            x, y = struct.unpack("<HH", gd.guest.read(gd.ds * 16 + aoo.POSITIONS + member * aoo.POSITION_SIZE, 4))
            return x >> 4, y >> 4
        for member in sorted(self._beside.get(fallen, ())):
            if member in self._busy or member not in party or party[member].status not in game.STATUS_ABLE:
                continue
            held = {e.id for e in gd.effects() if e.owner == member}
            if held & {game.PARALYZED_EFFECT, game.AFRAID_EFFECT, game.PETRIFIED_EFFECT} or weak(gd, member):
                continue
            if aoo.apart(square(member), square(fallen)) <= 1:  # (a walk can end on the fallen one's own square)
                return member
        return None

    def round(self, gd, rounds: int = 1) -> List[str]:
        """A new round's start, ROUNDS of them gone by: wounds bound in the last one, and a hit point lost for each
        round to whoever still bleeds."""
        out: List[str] = []
        party = members(gd)
        for member in sorted(self.below):
            if member not in party or party[member].status != game.OUT_COLD or self.below[member] < 0:
                continue
            name = party[member].name
            helper = None if member in self.bound else self._helper(gd, member, party)
            if helper is not None:
                self.bound.add(member)
                out.append(f"{party[helper].name} binds {name}'s wounds: {name} stays at {-self.below[member]}")
                self.float(member, "Wounds bound")
            elif member not in self.bound:
                self.below[member] = min(DEAD_AT, self.below[member] + rounds)
                if self.below[member] < DEAD_AT:
                    out.append(f"{name} bleeds, now at {-self.below[member]}")
                    self.float(member, f"Bleeding {-self.below[member]}")
                out += self._dies(gd, member, name)
        self._busy.clear()
        for fallen in self._beside.values():
            fallen.clear()
        return out


def members(gd) -> Dict[int, Member]:
    return {m: who for m in range(game.PARTY_SIZE) for who in (look(gd, m),) if who is not None}


# The dead out of sight -----------------------------------------------------------
# A companion who died in a fight is not drawn after it: the game marks its entry in the draw list (+5, bit 10h: SL
# 59DF4h, the sequel 5E6CDh) and takes the mark off as it is raised (797E5h; 66876h, 66969h). A change of area makes the
# party's entries anew without it (698D6h; 713A2h), so the dead stood upright where the party came in and stayed there
# (the original game's own fault, the playtest's, 2026-12-28).

# DS: the draw list (8 bytes an entry: +5 flags, +6 the thing) and a thing's place in it, in its map record; SL's, the sequel's
DRAW_LIST = {False: (0x6690, 0x6695), True: (0x67B7, 0x67BC)}
DRAW_ENTRY, DRAW_FLAGS, DRAW_THING = 8, 5, 6
UNDRAWN = 0x10


class Unseen:
    """Keeps the party's dead undrawn on the next map too, as the game leaves them on the one they died on."""

    def __init__(self):
        self.hidden: Set[int] = set()  # members this put the mark on

    @staticmethod
    def _entry(gd, member: int) -> Optional[int]:
        """Where MEMBER's entry in the draw list is, or None."""
        guest, (pointer, places) = gd.guest, DRAW_LIST[bool(gd.sequel)]
        index = struct.unpack("<h", guest.read(gd.ds * 16 + places + member * aoo.POSITION_SIZE, 2))[0]
        if index < 0:
            return None
        entry = game.far_pointer(guest, gd.ds, pointer) + index * DRAW_ENTRY
        return entry if guest.read(entry + DRAW_THING, 2) == struct.pack("<H", member) else None

    def tick(self, gd) -> None:
        """Every pass out of a fight, while the map is up."""
        for member in range(game.PARTY_SIZE):
            who = look(gd, member)
            dead = who is not None and who.status in (kalzith.DEAD_STATUS[1], GONE)
            if not dead and member not in self.hidden:
                continue
            entry = self._entry(gd, member) if gd.combatant_creature(member) == member else None
            if entry is None:
                continue
            flags = gd.guest.read(entry + DRAW_FLAGS, 1)[0]
            if dead and not flags & UNDRAWN:
                self._mark(gd, member, entry, flags | UNDRAWN)
                self.hidden.add(member)
            elif not dead:  # (raised by the game, which took it off itself, or by a script, which doesn't)
                if flags & UNDRAWN:
                    self._mark(gd, member, entry, flags & ~UNDRAWN)
                self.hidden.discard(member)

    def _mark(self, gd, member: int, entry: int, flags: int) -> None:
        if gd.sequel:
            gd.guest.allow([(entry + DRAW_FLAGS, 1)])
        gd.guest.write(entry + DRAW_FLAGS, bytes((flags,)))


# Raise Dead --------------------------------------------------------------------

def ours(gd, effect: game.Effect, spell: int, handle: int) -> bool:
    """Whether an active effect is one of the raised one's (WEAK), put on by `weaken`."""
    return handle >= wornpower.FIRST_HANDLE and effect.id in WEAK and gd.spell_name(spell) == RAISE_DEAD


def _ours(entry: bytes, gd) -> bool:
    """`ours` for a record of the game's table."""
    owner, caster, spell, effect, handle, _, _ = struct.unpack("<hhhBBBb", entry)
    return ours(gd, game.Effect(owner, caster, effect), spell, handle)


def of_raising(gd, effect: game.Effect, spell: int) -> bool:
    """Whether a party member's active effect came with a raising, the game's own in the sequel among them."""
    return effect.owner < game.PARTY_SIZE and gd.spell_name(spell) == RAISE_DEAD and (gd.sequel or effect.id in WEAK)


def _effects_at(gd) -> int:
    return (gd.load_seg + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF


def weak(gd, member: int) -> bool:
    """Whether MEMBER was raised and has not rested since."""
    if gd.sequel:
        return any(e.owner == member and gd.spell_name(spell) == RAISE_DEAD for e, spell in gd.effect_spells())
    return any(struct.unpack_from("<h", e)[0] == member and _ours(e, gd)
               for e in wornpower.records(gd, _effects_at(gd)) or ())


def weaken(gd, member: int, spell: int) -> None:
    """MEMBER, just raised in Shattered Lands, can't act until it rests: the sequel's four effects."""
    for effect in WEAK:
        wornpower.put_on(gd, member, effect, spell)


def recover(gd, member: Optional[int] = None) -> bool:
    """The helplessness after a raising taken off MEMBER (None: everybody). True if there was any."""
    def due(entry):
        return _ours(entry, gd) and member in (None, struct.unpack_from("<h", entry)[0])
    base = _effects_at(gd)
    if not any(map(due, wornpower.records(gd, base) or ())):
        return False
    itemgate.hold(gd)
    entries = wornpower.records(gd, base)
    if entries is None:
        return False
    _write_effects(gd, [entry for entry in entries if not due(entry)])
    return True


def _write_effects(gd, entries: List[bytes]) -> None:
    base, count = _effects_at(gd), gd.ds * 16 + game.EFFECT_COUNT
    if gd.sequel:
        gd.guest.allow([(base, game.EFFECTS_MAX * 10), (count, 2)])
    gd.guest.write(base, b"".join(entries))
    gd.guest.write(count, struct.pack("<H", len(entries)))


class Weakness:
    """Keeps the raised one helpless past the end of a fight, until a rest or a cure: the game's fight end takes effects
    of these kinds off whoever has them, whatever they come from."""

    def __init__(self):
        self.held: Dict[int, List[bytes]] = {}  # member -> its effects' records, as they stood in the fight
        self._missed: Dict[int, float] = {}  # member -> since when some of them are gone, the fight still on
        self._cured: Dict[int, float] = {}  # member -> when a cure was cast on it
        self._over: Optional[Tuple[float, int]] = None  # when the fight ended, and passes since

    def clear(self) -> None:
        self.__init__()

    def cured(self, member: Optional[int] = None) -> None:
        """A rest (None: everybody), or a cure cast on MEMBER: what goes now is gone."""
        now = time.monotonic()
        for each in range(game.PARTY_SIZE) if member is None else (member,):
            self._forget(each)
            self._cured[each] = now

    def _forget(self, member: int) -> None:
        self.held.pop(member, None)
        self._missed.pop(member, None)

    @staticmethod
    def _now(gd, entries: List[bytes]) -> Dict[int, List[bytes]]:
        found: Dict[int, List[bytes]] = {}
        for entry in entries:
            owner, caster, spell, effect = struct.unpack_from("<hhhB", entry)
            if 0 <= owner and of_raising(gd, game.Effect(owner, caster, effect), spell):
                found.setdefault(owner, []).append(entry)
        return found

    def tick(self, gd, party: Dict[int, Member]) -> List[str]:
        now, fighting = time.monotonic(), gd.in_combat()
        if not fighting and not self.held:
            self._over = None
            return []
        entries = wornpower.records(gd, _effects_at(gd))
        if entries is None:
            return []
        on = self._now(gd, entries)
        if fighting:
            self._over = None
            return self._fighting(on, party, now)
        since, passes = self._over or (now, 0)
        self._over = since, passes + 1
        able = {member for member in self.held if member in party and party[member].status in game.STATUS_ABLE}
        if any(set(self.held[member]) - set(on.get(member, ())) for member in able):
            self._put_back(gd, able)
        elif now - since >= AFTER_FIGHT and passes >= AFTER_PASSES:
            self.clear()
        return []

    def _fighting(self, on: Dict[int, List[bytes]], party: Dict[int, Member], now: float) -> List[str]:
        out = []
        for member, records in on.items():
            if now - self._cured.get(member, -CURE_LANDS) >= CURE_LANDS and len(records) >= len(self.held.get(member, ())):
                self.held[member] = records
                self._missed.pop(member, None)
        for member in list(self.held):
            if member not in party or party[member].status not in (*game.STATUS_ABLE, game.OUT_COLD):
                self._forget(member)
            elif len(on.get(member, ())) < len(self.held[member]) and now - self._missed.setdefault(member, now) >= LOST_IN_FIGHT:
                self._forget(member)  # (dispelled, or the like: a fight's end takes them a moment before its flag falls)
                if member not in on:
                    out.append(f"{party[member].name} can act again")
        return out

    def _put_back(self, gd, able: Set[int]) -> None:
        itemgate.hold(gd)
        entries = wornpower.records(gd, _effects_at(gd))
        if entries is None:
            return
        for member in sorted(able):
            for record in self.held[member]:
                if record not in entries and len(entries) < game.EFFECTS_MAX:
                    at = next((i for i, e in enumerate(entries) if struct.unpack_from("<h", e)[0] > member), len(entries))
                    entries.insert(at, record)
        _write_effects(gd, entries)


class Raising:
    """Sees a raising by its signs, and rolls it."""

    def __init__(self, rng: Optional[random.Random] = None):
        self.rng = rng or random.Random()
        self._last: Dict[int, Member] = {}
        self.rolled: Optional[int] = None  # the sequel's own d100, just rolled
        self._kept = 0  # passes it has been kept for the raising it belongs to
        self._waited: Dict[int, int] = {}  # member raised, or gone -> passes waited for the d100 or the cast
        self._cast: Set[int] = set()  # the dead Raise Dead was cast on, till they are up
        self._paid: Dict[int, Tuple[str, int, int]] = {}  # member raised -> name, race and the CON they had dead

    def clear(self) -> None:
        self._last, self.rolled, self._kept = {}, None, 0
        self._waited.clear()
        self._cast.clear()
        self._paid.clear()

    def map_read(self) -> None:
        """A map is being read: an older copy of the party shows, in which the raised can be dead again. What is kept is
        a raising still to be seen: the cast or the d100, and the dead it can be of."""
        self._last = {member: was for member, was in self._last.items()
                      if was.status == kalzith.DEAD_STATUS[1] and (member in self._cast or self.rolled is not None)}
        self._waited.clear()

    def cast(self, member: int) -> None:
        was = self._last.get(member)
        if was is None or was.status == kalzith.DEAD_STATUS[1]:
            self._cast.add(member)

    def tick(self, gd, party: Dict[int, Member], spell: Optional[int]) -> List[str]:
        """Whoever is up since the last pass with a point of CON less was raised. SPELL: Raise Dead's number."""
        out: List[str] = []
        waiting: Dict[int, Member] = {}
        for member, now in party.items():
            was = self._last.get(member)
            if was is None or was.name != now.name or was.race != now.race or was.status != kalzith.DEAD_STATUS[1]:
                continue
            failed = gd.sequel and now.status == GONE  # (the sequel's own failure)
            if not failed and not (now.status in game.STATUS_ABLE and now.con == was.con - 1):
                continue
            if gd.sequel and self.rolled is None and self._paid.get(member) == (was.name, was.race, was.con):
                continue  # (the older copy of someone raised already, gone)
            if self.rolled is None if gd.sequel else member not in self._cast:
                if self._waited.get(member, 0) < ROLL_PASSES:
                    waiting[member] = was  # (seen before the d100 or the cast came through: a scripted raising has no d100)
                    continue
                if not gd.sequel:
                    continue
            if not failed:
                out += self._raised(gd, member, was, spell)
                self._paid[member] = was.name, was.race, was.con
            elif self.rolled is not None:
                out += self._gone(was, self.rolled)
            self.rolled = None
            self._cast.discard(member)
        self._waited = {member: self._waited.get(member, 0) + 1 for member in waiting}
        self._last = {**(members(gd) if out else party), **waiting}
        self._kept = self._kept + 1 if self.rolled is not None else 0
        if self._kept > ROLL_PASSES:
            self.rolled, self._kept = None, 0
        return out

    @staticmethod
    def _roll_line(was: Member, roll: int) -> str:
        return (f"Raising {was.name} from the dead: d100 = {roll}, needs {survival(was.con)} or less "
                f"(CON {was.con})")

    def _gone(self, was: Member, roll: int) -> List[str]:
        return [f"{self._roll_line(was, roll)} -> fails", f"{was.name} is gone for good"]

    def _raised(self, gd, member: int, was: Member, spell: Optional[int]) -> List[str]:
        chance = survival(was.con)
        roll = self.rolled if gd.sequel else self.rng.randint(1, 100)
        said = [] if roll is None else [self._roll_line(was, roll)]
        if roll is not None and roll > chance:
            _set_down(gd, member, GONE)
            if not gd.sequel:
                recover(gd, member)
            return self._gone(was, roll)
        if said:
            said[0] += " -> survives"
        if not gd.sequel and spell is not None:
            weaken(gd, member, spell)
        lost = self._lose_hp(gd, member, was.con)
        return said + [f"{was.name} is raised with 1 less CON" + (f" and {_points(lost)} less at full health" if lost else "")
                       + ", and can't act until a rest, Heal or Free Action"]

    @staticmethod
    def _lose_hp(gd, member: int, con: int) -> int:
        """The hit points of CON's lost point off MEMBER's most, never below one a level. How many."""
        sheet = gd.sheet(member)
        most = struct.unpack_from("<h", sheet, game.SHEET_MAX_HP)[0]
        least = max(1, max(sheet[game.SHEET_LEVELS:game.SHEET_LEVELS + 3]))
        now = min(most, max(least, most - (con_hp(gd, sheet, con) - con_hp(gd, sheet, con - 1))))
        if now < most:
            gd.guest.write(_sheet(gd, member) + game.SHEET_MAX_HP, struct.pack("<h", now))
            hp = struct.unpack_from("<h", gd.creature(member), 0)[0]
            if hp > now:  # (healed already, by the sequel's font)
                gd.guest.write(_record(gd, member), struct.pack("<h", now))
        return most - now


class Rules:
    """Both rules for a dice log: what it calls as a pass goes by."""

    def __init__(self, float_: Callable[[int, str], None], rng: Optional[random.Random] = None):
        self.on = True
        self.bleeding = Bleeding(float_)
        self.raising = Raising(rng)
        self.weakness = Weakness()
        self.dead: Set[int] = set()  # members dead at the last pass
        self._clock: Optional[int] = None
        self._read_at: Optional[float] = None  # when a map was last seen being read

    def clear(self) -> None:
        self.bleeding.clear()
        self.raising.clear()
        self.weakness.clear()
        self.dead.clear()

    def tick(self, gd, tsr_hdr: Optional[int], loading: bool, spell: Optional[int], reading: bool = False) -> List[str]:
        """READING: a map is being read, for a way out or a saved game."""
        if gd is None or tsr_hdr is None:
            return []
        clock, was = gd.game_time(), self._clock
        self._clock = clock
        back = clock is not None and was is not None and clock < was
        if not self.on or loading or back or gd.creation_up():
            self.clear()
            return []
        if reading:  # (an older copy of the party: who was dead in it was not raised since)
            self.raising.map_read()
            self._read_at = time.monotonic()
            return []
        party = members(gd)
        self.dead = {member for member, who in party.items() if who.status == kalzith.DEAD_STATUS[1]}
        settled = self._read_at is None or time.monotonic() - self._read_at >= AFTER_READ
        out = (self.raising.tick(gd, party, spell) if settled else []) + self.weakness.tick(gd, party)
        if gd.in_combat():
            out += self.bleeding.tick(gd, tsr_hdr, party)
        else:
            self.bleeding.clear()
        return out

    def new_round(self, gd, rounds: int, start: bool) -> List[str]:
        """A round's start, the last of ROUNDS gone by; START: a new fight's first, which costs nobody anything (one
        who fell to a blow before it, in an ambush, is bleeding already)."""
        return self.bleeding.round(gd, rounds) if self.on and not start else []

    def cast(self, gd, name: str, caster: Optional[int], target: Optional[int]) -> List[str]:
        """NAME cast by CASTER at TARGET (combatants)."""
        self.bleeding.acted(caster)
        if name == RAISE_DEAD and target is not None:
            self.raising.cast(target)
        if name not in CURES or target is None:
            return []
        self.weakness.cured(target)
        return [f"{gd.combatant_name(target)} can act again"] if not gd.sequel and recover(gd, target) else []

    def keeps(self, gd, effect: game.Effect, spell: int) -> bool:
        """Whether an effect that comes or goes is no news: the raised one's, which the fight's end takes off and Weakness puts back."""
        return effect.owner in self.weakness.held and of_raising(gd, effect, spell)

    def rested(self, gd) -> None:
        self.weakness.cured()
        if not gd.sequel:
            recover(gd)
