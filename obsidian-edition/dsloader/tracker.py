"""Watches the party and the monsters for kills, experience and level-ups.

The log notes each kill and, when the party's XP goes up (right after a kill the party makes),
lists what each character gained, a row each under a line that names the kills and what they are
worth (the XP value on the creature's character sheet). A kill alone shows no XP: not every one gives the party any (the opening
fight in the arena gives none, whoever dies).

The game gives no bonus for high prime requisites, which the manual promises: 10% more XP for a
class whose prime requisites are all 16 or more. The tracker adds it to each gain it sees
(prime_bonus), whatever it came from.

The Loader's XP cap (game.XP_CAP, DSCLOG's LEVEL_ROOM) caps levels; the tracker caps XP too: a party
member's XP above its share of the cap (game.xp_share) is held there, in memory, at each look
(hold_at_cap), with a line saying how much wasn't counted. So nothing is banked past the
character's top level (the user's, 2026-11-25), and View Character shows what counts. Wake of the
Ravager's cap is its own (ravager.RAV_XP_CAP, DSCLOG2's LEVEL_ROOM): ravlog.apply_layout sets CAP and SHARE
for it.
"""

import struct
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

from . import aging, game, quicksave
from .game import CLASS_NAMES, GameData, an_ordinal

XP_SETTLE = 0.5  # seconds to wait for every party member's XP to change
KILL_WAIT = 1.0  # seconds a kill waits for its fall's HP line (PartyTracker.said_hp)
KILL_WINDOW = 5.0  # seconds before an XP award in which kills count towards it
# Going from one area to another, the game takes the party's XP away and gives it back a moment
# later (the log showed "XP: Azil Wildthorn -557, ..." then "+557"): a loss is held this long, and
# only logged if it isn't undone; a loss and its return log nothing
LOSS_WAIT = 60.0
# ... and gives back the XP it took when it left, so a prime requisite bonus written between the two
# (the XP line comes as the award settles, the area changes after a click or two) was lost: "XP:
# Cromwell -400, ..." after the slave pens' grate, on Dark Sun Recompiled, 2026-11-29. A bonus
# undone like that within REGRANT_WAIT is given again (regrant).
REGRANT_WAIT = 60.0
# Going from one area to another, the game also drops the old area's people from the fight table
# and clears or reuses their records: none of that is a death (the log once listed every guard in
# the arena, "is killed", on leaving the pens). A creature gone from the table counts as
# killed only in the same area, its record still its own, and not when all of many go at once.
MASS_VANISH = 3
# The manual's prime requisites (0 STR to 5 CHA) of each class on a character sheet (CLASS_NAMES):
# a class whose prime requisites are all PRIME_BONUS_SCORE or more gains PRIME_BONUS_PERCENT more XP.
PRIME_REQUISITES = {**{c: (4,) for c in (1, 2, 3, 4)}, **{c: (4, 5) for c in (5, 6, 7, 8)},
                    9: (0,), 10: (0,), 11: (3,), 12: (2, 4), **{c: (0, 1, 4) for c in (13, 14, 15, 16)},
                    17: (1,)}
PRIME_BONUS_SCORE, PRIME_BONUS_PERCENT = 16, 10
ABILITY_NAMES = ("STR", "DEX", "CON", "INT", "WIS", "CHA")
XP_MOST = 2_000_000_000  # (the game's own cap, in its XP routine 6B817h)
# The XP cap in force and a sheet's share of it: Shattered Lands' (game.XP_CAP, game.xp_share), rebound to
# Wake of the Ravager's while the sequel runs (ravlog.apply_layout, as quests.QUESTS is)
CAP: int = game.XP_CAP
# A party member's status (CREATURE_STATUS) that is news in the log, and its words (the sequel's dead are 7)
FALLEN: Dict[int, str] = {4: "is dying", 5: "has died"}
SHARE: Callable[[bytes], int] = game.xp_share


def prime_bonus(sheet: bytes, gain: int) -> Tuple[int, List[str]]:
    """The XP a gain of GAIN on a sheet brings besides for high prime requisites: 10% for a class
    whose prime requisites on the sheet (the character's own scores, not an item's or a spell's)
    are all 16 or more. A sheet has one XP for all its classes (the game divides an award between
    them and adds one share, each class's), so a character of several classes gets 10% of the
    gain for each class that has it, divided by the classes: a fighter/thief with both 10%, with
    one 5%. A human counts only the class followed now (slot 0). (The bonus, and each such
    class's reason, "Fighter, STR 17".)"""
    if gain <= 0 or len(sheet) < game.SHEET_SIZE:
        return 0, []
    classes = list(sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3])
    if sheet[game.SHEET_RACE] == game.HUMAN:
        classes = classes[:1]
    classes = [c for c in classes if c]
    scores = sheet[game.SHEET_ABILITIES:game.SHEET_ABILITIES + 6]
    why = []
    for cls in classes:
        primes = PRIME_REQUISITES.get(cls)
        if primes and all(scores[a] >= PRIME_BONUS_SCORE for a in primes):
            name = CLASS_NAMES[cls].split(" (")[0]
            why.append(f"{name}, " + " ".join(f"{ABILITY_NAMES[a]} {scores[a]}" for a in primes))
    if not why:
        return 0, []
    return gain * len(why) * PRIME_BONUS_PERCENT // (100 * len(classes)), why


def cap_why(sheet: bytes) -> str:
    """For the hold line: how a share of the XP cap below the cap came about ("" for all of it)."""
    share, cap = SHARE(sheet), CAP
    if share == cap:
        return ""
    if sheet[game.SHEET_RACE] != game.HUMAN:
        count = sum(1 for c in sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3] if c)
        return f" ({cap:,} shared by {count} classes)"
    old = sum(1 for c, level in zip(sheet[game.SHEET_CLASSES + 1:game.SHEET_CLASSES + 3],
                                    sheet[game.SHEET_LEVELS + 1:game.SHEET_LEVELS + 3]) if c and level)
    return f" ({cap:,} less the {cap - share:,} that the old class{'es' if old > 1 else ''} needed)"


class Member(NamedTuple):
    name: str
    xp: int
    max_hp: int
    levels: Tuple[int, int, int]
    classes: Tuple[int, int, int]
    race: int = 0


class Kill(NamedTuple):
    name: str
    xp: int
    at: float


class PartyTracker:
    def __init__(self, game_data: GameData, said_hp: Optional[Callable[[int], Optional[int]]] = None):
        self.game = game_data
        # the HP the log last gave creature N (DiceLog.hp_changes), or None: a kill waits for the fall's
        # own line (KILL_WAIT at most), as its HP is read live here and from a snapshot taken earlier in
        # the pass there (up to 2.20.3 "Defiler is killed" came before "Defiler takes 15 from Acid")
        self.said_hp = said_hp
        # creature -> (its name, its XP value, when its kill was first held). Name and XP are read as it falls: an area
        # change before the kill is logged may give its sheet to the next area's monster (issue #562). By creature, not
        # combatant: another may have taken its slot, and be killed there, before its line is said (issue #1676)
        self.held: Dict[int, Tuple[str, int, float]] = {}
        self.members: Optional[List[Optional[Member]]] = None
        self.fallen: Dict[int, Tuple[str, int, Optional[float]]] = {}  # member -> (name, status, when seen if not said yet)
        self.monsters: Dict[int, Tuple[int, str, int]] = {}  # combatant -> (creature, name, HP)
        self.foes: Dict[int, str] = {}  # creature -> its name, seen on the foes' side in this area (charmed since, or not)
        self.allies: List[str] = []  # (the last look's dead who never were)
        self.region: Optional[int] = None
        self.kills: List[Kill] = []
        self.xp_before: Optional[List[Optional[Member]]] = None
        self.xp_changed_at = 0.0
        self.xp_started_at = 0.0
        self.loss: Optional[Tuple[List[Optional[Member]], float]] = None  # (XP before a loss, when)
        self.granted: Dict[int, Tuple[str, int, int, float]] = {}  # member -> (name, XP with the bonus, bonus, when)

    def reset(self) -> None:
        """Forget everything (a game was loaded)."""
        self.members = None
        self.fallen = {}
        self.monsters = {}
        self.held = {}
        self.foes, self.allies = {}, []
        self.region = None
        self.kills = []
        self.xp_before = None
        self.loss = None
        self.granted = {}

    def another_save(self) -> bool:
        """Whether the party's XP isn't what the last look saw: the map just read is a saved game's (a way
        out gives the party back what it left with, or that less a bonus written meanwhile: REGRANT_WAIT)."""
        for i, old in enumerate(self.members or []):
            new = self._member(i)
            if not (old and new and old.name == new.name) or new.xp == old.xp:
                continue
            name, with_bonus, bonus, _ = self.granted.get(i, ("", 0, 0, 0.0))
            if not (name == new.name and old.xp == with_bonus and new.xp == with_bonus - bonus):
                return True
        return False

    def _member(self, index: int) -> Optional[Member]:
        name = self.game.creature_name(index)
        sheet = self.game.sheet(index)
        if len(sheet) < game.SHEET_SIZE or not self.game.creature(index)[game.CREATURE_NAME]:
            return None
        return Member(name, struct.unpack_from("<I", sheet, game.SHEET_XP)[0],
                      struct.unpack_from("<h", sheet, game.SHEET_MAX_HP)[0],
                      tuple(sheet[game.SHEET_LEVELS:game.SHEET_LEVELS + 3]),
                      tuple(sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3]), sheet[game.SHEET_RACE])

    def check(self, now: float) -> List[str]:
        if self.game.creation_up():  # (its stand-in sheet's XP is no award: start afresh after)
            self.reset()
            return []
        if self.game._word(quicksave.SCREEN_IS) == quicksave.MAP_LOADS:
            # (the party's sheets hold an older copy while a map is read, for some 6 s: its lower levels and
            # XP are no news, nor is the party's own coming back, told as new levels up to 2.21.7)
            return []
        out = self._check_monsters(now) + self._party_falls(now)
        members = [self._member(i) for i in range(game.PARTY_SIZE)]
        out += self.hold_at_cap(members)
        self.regrant(members, now)
        if self.members is None:
            self.members = members
            return out
        for old, new in zip(self.members, members):
            if old and new and old.name == new.name:
                out += self._level_changes(old, new)
        if any(old and new and old.name == new.name and new.xp != old.xp for old, new in zip(self.members, members)):
            if self.xp_before is None:
                self.xp_before = self.members
                self.xp_started_at = now
            self.xp_changed_at = now
        self.members = members
        if self.xp_before is not None and now - self.xp_changed_at >= XP_SETTLE:
            before, self.xp_before = self.xp_before, None
            if self.loss is not None:
                before, self.loss = self.loss[0], None  # (back, or not, from the held loss)
            elif self._only_losses(before, members):
                self.loss = (before, now)  # held: it may be an area change's
                return out
            out += self._xp_line(before, members, bonuses=self._prime_bonuses(before, members, now))
        elif self.loss is not None and self.xp_before is None and now - self.loss[1] >= LOSS_WAIT:
            before, self.loss = self.loss[0], None
            out += self._xp_line(before, members)
        return out

    def _party_falls(self, now: float) -> List[str]:
        """The members who began to die or died since the last look (FALLEN), each after the line of the wound that did it,
        as a monster's kill (KILL_WAIT at most)."""
        out = []
        for i in range(game.PARTY_SIZE):
            rec = self.game.creature(i)
            if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME]:
                self.fallen.pop(i, None)
                continue
            name, status = self.game.creature_name(i), rec[game.CREATURE_STATUS]
            was = self.fallen.get(i)
            since = was[2] if was and was[:2] == (name, status) else \
                now if was and was[0] == name and status in FALLEN else None
            if since is not None:
                said = self.said_hp(i) if self.said_hp is not None else None
                if said is None or said <= 0 or now - since >= KILL_WAIT:
                    out.append(f"{name} {FALLEN[status]}")
                    since = None
            self.fallen[i] = (name, status, since)
        return out

    def hold_at_cap(self, members: List[Optional[Member]]) -> List[str]:
        """Each party member's XP above its share of the XP cap (SHARE) put back to it, on the
        sheet and in MEMBERS: a line for each, with what wasn't counted. (An award is seen held as
        it lands, before the XP line, which then shows the gain that counted.)"""
        out = []
        for i, member in enumerate(members):
            if member is None:
                continue
            sheet = self.game.sheet(i)
            share = SHARE(sheet)
            if member.xp <= share:
                continue
            at = aging.sheet_address(self.game, i)
            xp = struct.unpack("<I", self.game.guest.read(at + game.SHEET_XP, 4))[0]  # (as it is now)
            if xp <= share:
                continue
            self.game.guest.write(at + game.SHEET_XP, struct.pack("<I", share))
            members[i] = member._replace(xp=share)
            out.append(f"{member.name}'s XP held at the cap: {share:,}{cap_why(sheet)}; {xp - share:,} not counted")
        return out

    def regrant(self, members: List[Optional[Member]], now: float) -> None:
        """A prime requisite bonus the game has undone (an area change puts back the XP the party
        left with: REGRANT_WAIT) given again, on the sheet and in MEMBERS, so it is no loss."""
        for i, (name, with_bonus, bonus, at) in list(self.granted.items()):
            member = members[i] if i < len(members) else None
            if now - at > REGRANT_WAIT or (member and member.name == name and member.xp > with_bonus):
                del self.granted[i]
                continue
            if not (member and member.name == name and member.xp == with_bonus - bonus):
                continue
            sheet_at = aging.sheet_address(self.game, i)
            if struct.unpack("<I", self.game.guest.read(sheet_at + game.SHEET_XP, 4))[0] != member.xp:
                continue
            self.game.guest.write(sheet_at + game.SHEET_XP, struct.pack("<I", with_bonus))
            members[i] = member._replace(xp=with_bonus)

    def _prime_bonuses(self, before: List[Optional[Member]], after: List[Optional[Member]],
                       now: float = 0.0) -> Dict[int, str]:
        """Give each member who gained XP the bonus for their prime requisites (prime_bonus), on
        their sheet, and remember their XP with it, so that it isn't taken for a gain of its own.
        A level the bonus alone reaches comes with the game's next award or level check. (Each
        member's note for the XP line.)"""
        notes = {}
        for i, (old, new) in enumerate(zip(before, after)):
            if not (old and new and old.name == new.name and new.xp > old.xp):
                continue
            bonus, why = prime_bonus(self.game.sheet(i), new.xp - old.xp)
            if not bonus:
                continue
            at = aging.sheet_address(self.game, i)
            xp = struct.unpack("<I", self.game.guest.read(at + game.SHEET_XP, 4))[0]  # (as it is now)
            most = min(XP_MOST, SHARE(self.game.sheet(i)))
            given = min(xp + bonus, max(xp, most)) - xp
            if not given:
                notes[i] = f"no bonus: {bonus:,} for {'; '.join(why)} held at the cap"
                continue
            held = f"; {bonus - given:,} more held at the cap" if given < bonus else ""
            self.game.guest.write(at + game.SHEET_XP, struct.pack("<I", xp + given))
            after[i] = new._replace(xp=new.xp + given)
            self.granted[i] = (new.name, xp + given, given, now)
            notes[i] = f"{given:+,d} bonus{_earned_by(new, why)}{held}"
        return notes

    @staticmethod
    def _only_losses(before: List[Optional[Member]], after: List[Optional[Member]]) -> bool:
        changes = [new.xp - old.xp for old, new in zip(before, after) if old and new and old.name == new.name]
        return any(changes) and all(c <= 0 for c in changes)

    def _check_monsters(self, now: float) -> List[str]:
        out, self.allies = [], []
        combatants = {c: i for c, i in self.game.combatants().items()
                      if c >= game.PARTY_SIZE and i >= game.PARTY_SIZE and not self.game.illusion(i)}
        count = max(list(combatants.values()) + [i for i, _, _ in self.monsters.values()] + list(self.held) + [0]) + 1
        table = self.game.creatures(count)

        def hp(index: int) -> Optional[int]:
            at = index * game.CREATURE_SIZE
            return struct.unpack_from("<h", table, at)[0] if at + 2 <= len(table) else None

        # (a slot keeps its name only while it holds the same creature: one that now holds another, in the
        # same area, is said by the new one's name, issue #980)
        def named(combatant: int, index: int) -> str:
            before, name, _ = self.monsters.get(combatant, (None, "", 0))
            # (one lying dead keeps the name it fell with; one up by another name is somebody new in the same
            # record, or the same one renamed: issue #1690)
            return name if before == index and (hp(index) or 0) <= 0 else self.game.creature_name(index)

        seen = {c: (i, named(c, i), hp(i)) for c, i in combatants.items() if hp(i) is not None}
        region, self.region = self.region, self.game.region()
        if region != self.region:  # a new area: its people, not deaths (but a death seen, waiting on its HP line)
            out = [self._killed(index, name, xp, now) for index, (name, xp, _) in self.held.items()]
            self.held.clear()
            self.foes.clear()
            # (its people by their own names: a combatant slot the old area had may now be someone else's,
            # issue #565; the old names were for the held deaths above)
            self.monsters = {c: (i, self.game.creature_name(i), h) for c, (i, _, h) in seen.items()}
            self._note_foes(table)
            return out
        def unsaid(index: int) -> bool:
            """Whether the log's last word on creature INDEX's HP still has it up."""
            said = self.said_hp(index) if self.said_hp is not None else None
            return said is not None and said > 0

        for index, (name, xp, since) in list(self.held.items()):
            if self.game.creature_name(index) == name:  # (its record still its own)
                now_hp = hp(index)
                if now_hp is not None and now_hp > 0:  # (up again: no death)
                    del self.held[index]
                    continue
                if unsaid(index) and now - since < KILL_WAIT:  # (looked at again next pass)
                    continue
            del self.held[index]  # (its line said, the wait over, or its record another's: issue #558)
            out.append(self._killed(index, name, xp, now))
        gone = [c for c, (i, _, _) in self.monsters.items() if seen.get(c, (None,))[0] != i]
        area_change = len(gone) >= MASS_VANISH and len(gone) == len(self.monsters)
        for combatant, (index, name, old_hp) in self.monsters.items():
            if combatant in gone:  # its record may remain, if it is still its own
                if area_change or self.game.creature_name(index) != name:
                    continue
                now_hp = hp(index)
            else:
                now_hp = seen[combatant][2]
            if now_hp is not None and old_hp > 0 >= now_hp:
                if unsaid(index):
                    self.held[index] = (name, self._xp_value(index), now)
                else:
                    out.append(self._killed(index, name, self._xp_value(index), now))
        self.monsters = seen
        self._note_foes(table)
        return out

    def _note_foes(self, table: bytes) -> None:
        """Those up now on the foes' side, by their records in TABLE. One charmed later is a foe's death all the same."""
        for index, name, hp in self.monsters.values():
            if (hp or 0) > 0 and self.game.is_foe(table[index * game.CREATURE_SIZE:][:game.CREATURE_SIZE]):
                self.foes[index] = name

    def _xp_value(self, index: int) -> int:
        """Creature INDEX's XP value, from its sheet as it is now."""
        sheet = self.game.sheet(index)
        return struct.unpack_from("<I", sheet, game.SHEET_XP_VALUE)[0] if len(sheet) >= 8 else 0

    def ally_fell(self, name: str) -> bool:
        """Whether one of the last look's dead called NAME was never a foe (each told once): the fight's tally asks."""
        if name not in self.allies:
            return False
        self.allies.remove(name)
        return True

    def _killed(self, index: int, name: str, xp: int, now: float) -> str:
        if self.foes.get(index) == name:
            self.kills.append(Kill(name, xp, now))
        else:  # (one who fought beside the party: no kill of the party's, and no XP come for it)
            self.allies.append(name)
        return f"{name} is killed"  # (its XP only with the party's gain: not every kill gives any)

    def _level_changes(self, old: Member, new: Member) -> List[str]:
        out = []
        if new.race == game.HUMAN and new.classes[1] and tuple(new.classes[1:]) == tuple(old.classes[:2]):
            # (a DUAL: the new class first and the old one behind it, no level gained: "Terrannus is now a 7th level
            # Cleric" was said of one just made a preserver, 2026-12-27)
            cls = CLASS_NAMES.get(new.classes[0], f"class {new.classes[0]}")
            former = CLASS_NAMES.get(old.classes[0], f"class {old.classes[0]}")
            return [f"{new.name} changes class from {former} to {cls} ({game.ordinal(new.levels[0])} level)"]
        for slot in range(3):
            if new.levels[slot] > old.levels[slot] and new.classes[slot]:
                cls = CLASS_NAMES.get(new.classes[slot], f"class {new.classes[slot]}")
                out.append(f"{new.name} is now {an_ordinal(new.levels[slot])} level {cls}")
        if new.max_hp != old.max_hp and out:
            out.append(f"    max HP {old.max_hp} -> {new.max_hp} ({new.max_hp - old.max_hp:+d})")
        elif out and new.race == game.HUMAN and sum(1 for c in new.classes if c) > 1:
            # (the game's level-up routine, 87250h: a human's new class rolls once it passes the old)
            out.append("    no hit points: a human who changed class gains them in the new class only once "
                       "its level passes the old class's")
        elif out and sum(1 for c in new.classes if c) > 1:
            # every new class level rolls, but the game divides the whole total by the classes
            out.append("    max HP unchanged: the game divides the hit point total by the classes, and this "
                       "level's roll left a fraction, which counts at a later level")
        return out

    def _xp_line(self, before: List[Optional[Member]], after: List[Optional[Member]],
                 bonuses: Optional[Dict[int, str]] = None) -> List[str]:
        """The lines of an award or a loss: its head (ledger.XP_HEAD), then a row for each member (XP_ROW)."""
        bonuses = bonuses or {}
        changes = [(i, new.name, new.xp - old.xp) for i, (old, new) in enumerate(zip(before, after))
                   if old and new and old.name == new.name and new.xp != old.xp
                   and not (new.xp < old.xp and new.classes != old.classes)]  # (a change of class starts at no XP)
        if not changes:
            return []
        kills = [k for k in self.kills if self.xp_started_at - KILL_WINDOW <= k.at]
        self.kills = []
        if kills:
            head = f"XP for {', '.join(_worth(kills))}:"
        else:
            head = "XP gained:" if all(n > 0 for _, _, n in changes) else \
                "XP lost:" if all(n < 0 for _, _, n in changes) else "XP gained and lost:"
        return [head] + [f"  {name} {n:+,d} XP" + (f" ({bonuses[i]})" if i in bonuses else "")
                         for i, name, n in changes]


def _earned_by(member: Member, why: List[str]) -> str:
    """What earned a bonus (prime_bonus's WHY), for its row: ": Fighter, STR 20; Preserver, INT 20", or ", Fighter: STR 18"
    where another of the member's classes earned none: the combat log's panel shows what comes before the colon."""
    count = 1 if member.race == game.HUMAN else sum(1 for c in member.classes if c)
    if len(why) >= count:
        return f": {'; '.join(why)}"
    names, scores = zip(*(reason.split(", ", 1) for reason in why))
    return f", {' and '.join(names)}: {'; '.join(scores)}"


def _worth(kills: List[Kill]) -> List[str]:
    """The kills by name, those of one name together: "Slig x2 (worth 540)"."""
    by_name: Dict[str, List[int]] = {}
    for kill in kills:
        by_name.setdefault(kill.name, []).append(kill.xp)
    return [f"{name}{f' x{len(xp)}' if len(xp) > 1 else ''} (worth {sum(xp):,})" for name, xp in by_name.items()]
