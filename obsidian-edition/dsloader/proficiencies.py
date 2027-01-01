"""The proficiencies gladiators, rangers, thieves, fighters and psionicists learn by their level, in both games (Daaki's plan,
2026-12-31). What the psionicists' do is in mindskills.py.

Nothing is picked and nothing is kept in a save: what a character knows is worked out from its class, its level and its
kits. A check is a d20 at or under an ability score with a change, and a natural 20 always fails; it is rolled once a fight.

The Loader rolls the checks of the next fight ahead, while the last one's still count, and leaves what the made ones do in
the helper's PROF_NEXT, a row for each member. As a fight's first round begins, the helper makes them its PROF_ROWS (so
the first round's initiative has them) and counts a fight in PROF_FIGHTS; the Loader then says the rolls and rolls the
next ones. Taunting and the save against it are rolled as the first foe is attacked, Tend Wounds (a Seeker's, a Rescuer's) after a fight.
The rows are described in dos/shared_routines.inc (PROFICIENCIES THAT CLASSES LEARN), and what each one does to an attack
is its PROF_*_T routines'; the dice log's parts of it are Fight's, here.

Books (AD&D 2nd edition; ours where a rule had to fit a fight of a few rounds): Taunting, Identify Weakness and
Tactics from The Complete Gladiator's Handbook p. 30, Arena Acting its p. 29; Armor Skill from the Dark Sun rules p. 44
(Armor Optimization there); Alertness and Camouflage from The Complete Ranger's Handbook p. 82, Seasoned Hunter its p. 14
(Tracking); from the Player's Handbook Blind-fighting and Tumbling p. 79, Strong Draw p. 80 (Bowyer/Fletcher), Tend Wounds
p. 81 (Healing), Hunting and Juggling p. 82 (its check's change from Skills & Powers p. 145); Close-quarter Fighting from
The Complete Book of Humanoids p. 93. Exploit Weakness is Identify Weakness for two rounds. Relentless Attack, Off-hand
Expertise, the levels and what the kits change are ours.
"""

import random
import struct
from dataclasses import dataclass, field
from typing import Callable, Dict, FrozenSet, List, NamedTuple, Optional, Sequence, Set, Tuple

from . import daynight, game, kits, speciesenemy, specialize

SETTING = "proficiencies"  # (the Options tab's switch)
ON = True  # (the switch as it is now, for what asks with no dice log at hand: any_bow)

FIGHTER, GLADIATOR = 9, 10
STR, DEX, CON, INT, WIS, CHA = range(6)
ABILITIES = ("STR", "DEX", "CON", "INT", "WIS", "CHA")
DIE = 20

TAUNTING, ARMOR, ACTING, WEAKNESS, BLIND, TACTICS, EXPLOIT, RELENTLESS = (
    "Taunting", "Armor Skill", "Arena Acting", "Identify Weakness", "Blind-fighting", "Tactics", "Exploit Weakness",
    "Relentless Attack")
ALERTNESS, CAMOUFLAGE, HUNTING, DRAW, SEASONED, OFF_HAND, WOUNDS = (
    "Alertness", "Camouflage", "Hunting", "Strong Draw", "Seasoned Hunter", "Off-hand Expertise", "Tend Wounds")
TUMBLING, JUGGLING, CLOSE, BACKSTAB = "Tumbling", "Juggling", "Close-quarter Fighting", "Backstab"
FOCUS, REJUVENATION, HARNESS, MANIPULATION = (
    "Meditative Focus", "Rejuvenation", "Harness Subconscious", "Power Manipulation")

GLADIATOR_LEARNS = ((3, TAUNTING), (5, ARMOR), (7, ACTING), (9, WEAKNESS), (12, BLIND), (15, TACTICS), (18, EXPLOIT),
                    (21, RELENTLESS))
RANGER_LEARNS = ((3, ALERTNESS), (5, CAMOUFLAGE), (7, HUNTING), (9, DRAW), (12, BLIND), (15, SEASONED), (18, OFF_HAND))
STALKER_LEARNS = ((7, BACKSTAB),)
TENDER_LEARNS = ((6, WOUNDS),)  # (a Seeker and a Rescuer)
THIEF_LEARNS = ((1, TUMBLING), (3, JUGGLING), (6, CLOSE), (12, BLIND))
FIGHTER_LEARNS = ((12, BLIND),)
PSIONICIST_LEARNS = ((3, FOCUS), (5, REJUVENATION), (7, HARNESS), (9, MANIPULATION))  # (a Mind Warrior not the last)

CHECKS: Dict[str, Tuple[int, int]] = {  # what each check is against: an ability and the change to it
    TAUNTING: (WIS, 0), ARMOR: (DEX, -2), ACTING: (CHA, -1), WEAKNESS: (WIS, -2), TACTICS: (INT, -1), EXPLOIT: (WIS, -2),
    RELENTLESS: (CON, -8), ALERTNESS: (WIS, 1), CAMOUFLAGE: (WIS, 0), HUNTING: (WIS, -1), DRAW: (STR, -8),
    OFF_HAND: (DEX, -2), WOUNDS: (WIS, -2), TUMBLING: (DEX, 0), JUGGLING: (DEX, -2), CLOSE: (DEX, 0),
    FOCUS: (WIS, 1), REJUVENATION: (WIS, -1), HARNESS: (WIS, -1), MANIPULATION: (INT, -4)}
KIT_CHECKS: Dict[Tuple[int, str], int] = {  # and what a kit changes it by
    (kits.CHAMPION, WEAKNESS): -2, (kits.CHAMPION, EXPLOIT): -2, (kits.TWIN_BLADE, ARMOR): -2,
    (kits.BRUTE, WEAKNESS): 2, (kits.BRUTE, EXPLOIT): 2, (kits.BRUTE, TAUNTING): -2,
    (kits.STALKER, HUNTING): -2, (kits.MIND_WARRIOR, HARNESS): 2,
    (kits.SHINOBI, JUGGLING): 2, (kits.SHINOBI, CLOSE): -2, (kits.GHETTO, CLOSE): 2}
NEVER = {kits.JUSTIFIER: CAMOUFLAGE, kits.MIND_WARRIOR: MANIPULATION, kits.ASSASSIN: JUGGLING, kits.SCOUT: CLOSE}  # (Daaki's, 2027-01-01)
ELSEWHERE = frozenset((TAUNTING, TUMBLING, JUGGLING, DRAW, WOUNDS, FOCUS, REJUVENATION, HARNESS, MANIPULATION))  # (rolled as they are used, not as
#                                                                                                 a fight starts)

# The helpers' numbers (dos/shared_routines.inc)
MARK, ROW, ROWS = b"PROFS", 16, 4
PR_DOUBLE, PR_ACT, PR_ALERT, PR_BONUS, PR_HUNT, PR_OTHERS, PR_DRAW_HIT, PR_DRAW_DAM, PR_AC, PR_TUMBLE, PR_STAB, PR_FLAGS = range(12)
PR_FOCUS, PR_MANIP = 12, 15  # (in PROF_NEXT alone: the psionicists', mindskills.Mind.row)
PF_MORE, PF_OFF_HAND, PF_BLIND, PF_TUMBLER = 1, 2, 4, 8
PF_CLOSE, PF_JUGGLER, PF_DAGGERS = 32, 64, 128
PF_CAMOUFLAGE = 16  # (the Loader's alone, for one that attaches in the middle of a fight: Proficiencies._adopt)
TABLE = ROW * ROWS
NOW, FIGHTS, TAUNT = TABLE, 2 * TABLE, 2 * TABLE + 1  # (after PROF_NEXT: PROF_ROWS, PROF_FIGHTS, PROF_TAUNT)
TRIED, BY, AT = TAUNT + 8, TAUNT + 12, TAUNT + 20
ROUND, SEEN, BOWS = TAUNT + 24, TAUNT + 25, TAUNT + 29
DRAWS, ARROWS = BOWS + 1, BOWS + 5
CATCHES, TOSSES = ARROWS + 4, ARROWS + 8
SIZE = TOSSES + 8
WHOLE = SIZE + 16  # (with the helper's own after them, CLOSE_KINDS to PROF_POWER: twoheads.py's table is next)
NOBODY = 0xFFFF
RAGES = ("enraged", "target enraged")  # (what the log calls a taunted foe, attacking and attacked)
WEAK_TO_HIT, ACT_BONUS, ALERT_BONUS, TUMBLE_AC, TAUNT_HIT, CLOSE_HIT = 4, 3, 2, 4, 2, 2
CLOSE_WEAPONS = frozenset(specialize.KINDS.index(kind) for kind in (  # (what stabs or clubs and never cuts; fists count too)
    "club", "dagger", "short sword", "mace", "pick", "quarterstaff", "gythka", "cahulaks", "double spear", "javelin"))
CAUGHT_WEAPONS = frozenset(specialize.KINDS.index(kind) for kind in ("dagger", "chatkcha", "sling", "staff sling", "darts"))  # (Juggling's)
AHEAD_PASSES = 4  # (the passes of the log a roll made ahead waits for its line: Ahead)
RELENTLESS_HALVES = 2  # (one more attack a round)
SEEKER_BOW = 9  # (the level a Seeker may use any bow from, whatever its sphere)
STAB_LEVELS = ((13, 3), (7, 2))  # (a Stalker's backstab: its dice times this from that level on)
HIDE_BONUS = 10  # (Camouflage, on the chance to hide)
IMMUNE_WIS, IMMUNE_LEVELS = 14, 5  # (a foe with this WIS, or this many levels above, is not enraged)
PARALYZATION = 0  # (the first of a creature's five saves)

FIGHT_OVER = 2.0  # (seconds with no fight on before it is over, as nightvision's)
LOOK_EVERY = 0.25
LIVING = (*game.STATUS_ABLE, 2, game.OUT_COLD)  # (stunned and out cold too)


def on(settings: dict) -> bool:
    return settings.get(SETTING, True) is not False


def any_bow(level: int) -> bool:
    """Whether a Seeker of LEVEL may use a bow its sphere forbids."""
    return ON and level >= SEEKER_BOW


def learned(classes: Dict[int, int], kids: Sequence[int]) -> Dict[str, int]:
    """{proficiency: the level it was learned at} for a character with CLASSES ({class number: level}) and kits KIDS."""
    ranger = max((n for c, n in classes.items() if c in game.RANGER_CLASSES), default=0)
    out: Dict[str, int] = {}
    for level, learns in ((classes.get(GLADIATOR, 0), GLADIATOR_LEARNS), (ranger, RANGER_LEARNS),
                          (classes.get(game.THIEF, 0), THIEF_LEARNS), (classes.get(FIGHTER, 0), FIGHTER_LEARNS),
                          (classes.get(game.PSIONICIST, 0), PSIONICIST_LEARNS),
                          (ranger if kits.STALKER in kids else 0, STALKER_LEARNS),
                          (ranger if {kits.SEEKER, kits.RESCUER} & set(kids) else 0, TENDER_LEARNS)):
        for at, what in learns:
            if level >= at:
                out.setdefault(what, at)
    if EXPLOIT in out:  # (it takes the other's place)
        out.pop(WEAKNESS, None)
    for kid in kids:
        out.pop(NEVER.get(kid, ""), None)
    return out


def change(what: str, kids: Sequence[int]) -> int:
    """What WHAT's check changes the ability score by, with kits KIDS."""
    return CHECKS[what][1] + sum(KIT_CHECKS.get((kid, what), 0) for kid in set(kids))


class Check(NamedTuple):
    """One roll: WHAT against an ability's SCORE and its CHANGE."""
    what: str
    ability: int
    score: int
    change: int
    d20: int

    @property
    def need(self) -> int:
        return min(self.score + self.change, DIE - 1)

    @property
    def made(self) -> bool:
        return self.d20 <= self.need

    def text(self) -> str:
        by = f" {'+' if self.change > 0 else '-'} {abs(self.change)}" if self.change else ""
        return f"d20 = {self.d20}, needs {self.need} or less ({ABILITIES[self.ability]} {self.score}{by})"


@dataclass
class Effects:
    """What a member's proficiencies do in a fight, as the helper's row has it."""
    double: int = 0  # (rounds, a bit each)
    act: int = 0
    alert: int = 0
    bonus: int = 0
    hunt: int = 0
    others: int = 0
    draw_hit: int = 0
    draw_damage: int = 0
    ac: int = 0
    tumble: int = 0
    stab: int = 0
    flags: int = 0

    @classmethod
    def of_row(cls, row: bytes) -> "Effects":
        return cls(*row[:PR_FLAGS + 1])

    def makers(self) -> FrozenSet[str]:
        """The checks made that a row like this comes from."""
        flags = ((PF_MORE, RELENTLESS), (PF_OFF_HAND, OFF_HAND), (PF_CAMOUFLAGE, CAMOUFLAGE),
                 (PF_CLOSE, CLOSE))
        return frozenset(what for has, what in (
            (self.double & 2, EXPLOIT), (self.double == 1, WEAKNESS), (self.act, ACTING), (self.alert, ALERTNESS), (self.bonus, TACTICS),
            (self.hunt, HUNTING), (self.ac, ARMOR),
            *((self.flags & bit, what) for bit, what in flags)) if has)

    def row(self) -> bytes:
        return bytes((self.double, self.act, self.alert, self.bonus, self.hunt, self.others, self.draw_hit,
                      self.draw_damage, self.ac, self.tumble, self.stab, self.flags)).ljust(ROW, b"\0")

    @staticmethod
    def in_round(bits: int, number: Optional[int]) -> bool:
        return bool(number) and number <= 8 and bool(bits >> number - 1 & 1)


@dataclass
class Dice:
    """A fight's d20s, rolled before it: one for each member and check, and one a round for eight rounds of Tumbling."""
    checks: List[Dict[str, int]]
    tumbles: List[List[int]]

    @classmethod
    def rolled(cls, roll: Callable[[], int]) -> "Dice":
        return cls([{what: roll() for what in CHECKS} for _ in range(ROWS)], [[roll() for _ in range(8)] for _ in range(ROWS)])


@dataclass
class Fight:
    """A fight's rolls and what they do, by member."""
    dice: Dice
    checks: Dict[int, List[Check]] = field(default_factory=dict)
    owners: Dict[int, str] = field(default_factory=dict)  # (whose rolls they are: another in that place later has none of them)
    adopted: Dict[int, FrozenSet[str]] = field(default_factory=dict)  # (the checks made before the Loader came: _adopt)
    effects: Dict[int, Effects] = field(default_factory=dict)

    def made(self, member: int) -> FrozenSet[str]:
        return self.adopted.get(member) or frozenset(c.what for c in self.checks.get(member, ()) if c.made)


def classes_of(gd, member: int) -> Dict[int, int]:
    """The member's classes awake with their levels."""
    sheet = gd.sheet(member)
    if len(sheet) < game.SHEET_SIZE:
        return {}
    return {c: gd.class_level(member, c) for c in sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3]
            if c and gd.class_level(member, c)}


def _able(gd, member: int) -> bool:
    rec = gd.creature(member)
    return gd.in_party(member) and len(rec) >= game.CREATURE_SIZE and rec[game.CREATURE_STATUS] in game.STATUS_ABLE


def _score(gd, member: int, ability: int) -> int:
    return gd.creature(member)[game.CREATURE_ABILITIES + ability]


def strength(gd, member: int) -> Tuple[int, int]:
    """What STR adds to hit and to damage in melee, never a penalty."""
    score = _score(gd, member, STR)
    hit = struct.unpack("b", gd.guest.read(gd.ds * 16 + game.STR_TO_HIT + score, 1))[0] if 1 <= score <= 25 else 0
    return max(0, hit), max(0, gd.str_damage(score))


def checks(gd, member: int, dice: Dice) -> List[Check]:
    """The rolls MEMBER makes as a fight starts, those with a use in it: Armor Skill in armor or with a shield,
    Camouflage under the open sky, Close-quarter Fighting away from it, Hunting with a species enemy."""
    if not _able(gd, member):
        return []
    kids = gd.kit_ids(member)
    known = learned(classes_of(gd, member), kids)
    out = []
    for what in known:
        if what not in CHECKS or what in ELSEWHERE:
            continue
        if what == ARMOR and not (gd.armour_worn(member) or gd.holds_shield(member)) \
                or what == CAMOUFLAGE and not gd.outdoors(member) \
                or what == CLOSE and gd.outdoors(member) \
                or what == HUNTING and not speciesenemy.enemy(gd, member):
            continue
        ability = CHECKS[what][0]
        out.append(Check(what, ability, _score(gd, member, ability), change(what, kids), dice.checks[member][what]))
    return out


def effects(gd, member: int, made: FrozenSet[str], dice: Dice) -> Effects:
    """What the checks MADE do for MEMBER as things stand, and what needs none."""
    out = Effects()
    kids = gd.kit_ids(member)
    classes = classes_of(gd, member)
    known = learned(classes, kids)
    made = made & known.keys()  # (a class lost since the check takes what it taught with it)
    ranger = max((n for c, n in classes.items() if c in game.RANGER_CLASSES), default=0)
    if EXPLOIT in made:
        out.double = 0b11
    elif WEAKNESS in made:
        out.double = 0b1
    if ACTING in made:
        out.act = 0b110 if kits.TWIN_BLADE in kids else 0b10
    if ALERTNESS in made:
        out.alert = 0b11 if kits.JUSTIFIER in kids else 0b1
    if TACTICS in made:
        out.bonus = 1
    if HUNTING in made:
        less = 2 if kits.SEEKER in kids else 1
        out.hunt = 4 // less
        out.others = 2 // less if SEASONED in known else 0
    if DRAW in known and _able(gd, member):  # (a check for each arrow: draw_check)
        out.draw_hit, out.draw_damage = strength(gd, member)
    if ARMOR in made and (gd.armour_worn(member) or gd.holds_shield(member)):
        out.ac = 2 if kits.CHAMPION in kids else 1
    out.flags = PF_MORE * (RELENTLESS in made) | PF_OFF_HAND * (OFF_HAND in made) | PF_BLIND * (BLIND in known) \
        | PF_CAMOUFLAGE * (CAMOUFLAGE in made) | PF_CLOSE * (CLOSE in made and member not in gd.beasts) \
        | PF_DAGGERS * (CLOSE in known and kits.GHETTO in kids)
    light = not gd.heavy_armour_worn(member)
    nimble = light and _able(gd, member) and not gd.helpless(member)
    if JUGGLING in known and nimble:
        out.flags |= PF_JUGGLER
    if TUMBLING in known:
        out.tumble = sum(1 << n for n, d20 in enumerate(dice.tumbles[member]) if tumble_check(gd, member, d20).made)
        if nimble:
            out.flags |= PF_TUMBLER
    if BACKSTAB in known and light:
        out.stab = next(times for level, times in STAB_LEVELS if ranger >= level)
    return out


def tumble_check(gd, member: int, d20: int) -> Check:
    return Check(TUMBLING, DEX, _score(gd, member, DEX), change(TUMBLING, gd.kit_ids(member)), d20)


def draw_check(gd, member: int, d20: int) -> Check:
    return Check(DRAW, STR, _score(gd, member, STR), change(DRAW, gd.kit_ids(member)), d20)


def catch_check(gd, member: int, d20: int) -> Check:
    return Check(JUGGLING, DEX, _score(gd, member, DEX), change(JUGGLING, gd.kit_ids(member)), d20)


class Ahead:
    """A check for each time something comes to a member that the helper counts (an arrow they shoot, a throw they try to
    catch), rolled before it comes: the next eight, by the count, and those that came and the log hasn't told."""

    def __init__(self, count: int, check: Callable[[object, int, int], Check], roll: Callable[[], int]):
        self._count, self._check, self._roll = count, check, roll  # (COUNT: where the helper's counts are, in its table)
        self.next = [[roll() for _ in range(8)] for _ in range(ROWS)]
        self._seen: Optional[bytes] = None
        self._passes = 0
        self._waiting: List[List[Tuple[int, Check]]] = [[] for _ in range(ROWS)]  # (the pass it was seen in, the roll)

    def attach(self, gd, at: int) -> None:
        self._seen = gd.guest.read(at + self._count, ROWS)

    def bits(self, gd) -> bytes:
        """The checks made of each member's next eight, as the helper reads them."""
        return bytes(sum(1 << n for n, d20 in enumerate(self.next[m]) if self._check(gd, m, d20).made)
                     if gd.in_party(m) and len(gd.creature(m)) >= game.CREATURE_SIZE else 0 for m in range(ROWS))

    def look(self, gd, at: int, new_pass: bool = False) -> bool:
        """Those that came since the last look, kept for the log's lines, and a new roll in each one's place; whether any
        came."""
        self._passes += new_pass
        counts = gd.guest.read(at + self._count, ROWS)
        before, self._seen = self._seen or counts, counts
        for m in range(ROWS):
            # (one whose line never came, the log's ring too full for it, isn't another's)
            waiting = self._waiting[m] = [w for w in self._waiting[m] if self._passes - w[0] < AHEAD_PASSES]
            for n in range(counts[m] - before[m] & 0xFF):
                place = before[m] + n & 7
                waiting.append((self._passes, self._check(gd, m, self.next[m][place])))
                self.next[m][place] = self._roll()
        return counts != before

    def take(self, member: int) -> Optional[Check]:
        """The first of MEMBER's not told yet, None without."""
        return self._waiting[member].pop(0)[1] if self._waiting[member] else None


def place(guest, tsr_hdr: int) -> Optional[int]:
    """Where the helper's PROF_NEXT is (after ENEMY_BITS' part: PROF_AFTER), None in one without it."""
    enemies = speciesenemy.place(guest, tsr_hdr)
    if enemies is None:
        return None
    at = enemies + speciesenemy.PART
    return at + len(MARK) if guest.read(at, len(MARK)) == MARK else None


WHAT_IT_DOES = {
    ARMOR: "AC {ac} better this fight", ACTING: "+3 to hit and damage in {act}", WEAKNESS: "double damage and -4 to hit in round 1",
    EXPLOIT: "double damage and -4 to hit in rounds 1 and 2", TACTICS: "+1 to hit and damage this fight",
    RELENTLESS: "1 more attack a round this fight with weapons they have a weapon spec for", ALERTNESS: "+2 initiative in {alert}",
    CAMOUFLAGE: "+10 to the chance to hide this fight",
    CLOSE: f"+{CLOSE_HIT} to hit this fight with fists and piercing or bludgeoning melee weapons",
    OFF_HAND: "the off hand attacks 3 times in 2 rounds this fight with a chosen weapon"}


def outcome(what: str, now: Effects) -> str:
    """What a check made does, for the log."""
    if what == HUNTING:
        return f"+{now.hunt} damage to species enemies" + (f" and +{now.others} to all other foes" if now.others else "") + " this fight"
    if what == CLOSE and now.flags & PF_DAGGERS:
        return f"+{CLOSE_HIT} to hit this fight with daggers in melee"
    return WHAT_IT_DOES[what].format(
        ac=now.ac, act="rounds 2 and 3" if now.act & 4 else "round 2", alert="rounds 1 and 2" if now.alert & 2 else "round 1")


class Proficiencies:
    """The party's proficiencies, pass by pass."""

    def __init__(self, roll: Callable[[int, int], int] = random.randint):
        self.on = True
        self.species = True  # (the species enemies' switch: Hunting needs them)
        self._roll = roll
        from .mindskills import Mind
        self.mind = Mind(self._d20)
        self.start()

    def _d20(self) -> int:
        return self._roll(1, DIE)

    def start(self) -> None:
        """A game attached: its helper's table is as built."""
        self.mind.start()
        self.next = Fight(Dice.rolled(self._d20))
        self.now: Optional[Fight] = None
        self.number: Optional[int] = None  # (the fight's round, the helper's)
        self.enraged: Dict[int, int] = {}  # {gladiator: the foe it enraged, a combatant}
        self._taunted: Set[int] = set()  # (those whose Taunting was rolled this fight)
        self._fights: Optional[int] = None
        self._tried: Optional[bytes] = None
        self._matched: Optional[bytearray] = None  # (each one's tries already matched with their attack's line)
        self._arrows = Ahead(ARROWS, draw_check, self._d20)
        self._catches = Ahead(TOSSES, catch_check, self._d20)
        self._drawn: Set[int] = set()  # (those whose last arrow told had its check made)
        self._reroll = 1  # (the round whose tumble roll is the next to be made anew)
        self._wrote: Dict[int, bytes] = {}
        self._over_since: Optional[float] = None
        self._look_at = 0.0
        self._load = None
        self._loading = False
        self._had: Dict[Tuple[int, str], Dict[str, int]] = {}
        self._at: Optional[int] = None

    def _write(self, gd, at: int, data: bytes, allow) -> None:
        if self._wrote.get(at) != data:
            allow([(at, len(data))])
            gd.guest.write(at, data)
            self._wrote[at] = data

    def update(self, gd, tsr_hdr: int, load, now: float, loading: bool = False,
               allow=lambda ranges: None) -> List[str]:
        """Every pass: the next fight's rolls in place, this one's kept to what still holds. The log's lines. LOAD a mark
        of the game loaded."""
        global ON
        ON = self.on
        gd.camouflaged = frozenset()
        gd.proficient = self
        at = self._at = place(gd.guest, tsr_hdr)
        if at is None:
            return []
        loading = loading or self._loading
        if load != self._load:
            self._load, self._had, self.now, self._over_since = load, {}, None, None
            self.enraged, self._taunted, self._look_at = {}, set(), 0.0
            self.mind.loaded()
        fight = gd.in_combat()
        if self._fights is None:
            self._adopt(gd, at, fight)
        said = self.sync(gd, allow)
        if fight:
            self._over_since = None
            said += self._tumbles(gd, at)
            self._fresh_tumbles()
        elif self.now is not None:
            if self._over_since is None:
                self._over_since = now
            if now - self._over_since >= FIGHT_OVER and not loading:
                said += self._ends(gd, allow)
        if not loading:
            said += self.mind.after_rest(gd, now, self.on, allow)
            for member in range(ROWS):
                if lines := self.mind.taken(gd, member, gd.guest.read(at + member * ROW + PR_MANIP, 1)[0]):
                    said += lines
                    self._wrote.pop(at, None)
        if self.now is not None and self.on:  # (under the open sky as they stand now)
            gd.camouflaged = frozenset(m for m in range(ROWS) if self.of(m).flags & PF_CAMOUFLAGE and gd.outdoors(m))
        if now < self._look_at and not said or loading:
            return said
        self._look_at = now + LOOK_EVERY
        if not self.on:
            self.mind.off(gd, allow)
        self._write(gd, at + BOWS, bytes([self.on]), allow)
        said += self._learned(gd)
        for fight_, where in ((self.next, 0), (self.now, NOW)):
            table = b""
            for member in range(ROWS):
                if fight_ is None or not self.on or not gd.in_party(member) or len(gd.sheet(member)) < game.SHEET_SIZE:
                    table += bytes(ROW)
                    if fight_ is not None:
                        fight_.effects.pop(member, None)
                        if where == 0 and not gd.in_party(member):  # (one dropped from the party rolls nothing in the next)
                            fight_.checks.pop(member, None)
                            fight_.owners.pop(member, None)
                    if where == 0:
                        self.mind.none(member)
                    continue
                if where == 0:  # (this one's checks stay as they were rolled)
                    fight_.checks[member] = [c for c in checks(gd, member, fight_.dice) if self.species or c.what != HUNTING]
                    fight_.owners[member] = gd.creature_name(member)
                made = fight_.made(member) if fight_.owners.get(member) == gd.creature_name(member) else frozenset()
                fight_.effects[member] = effects(gd, member, made, fight_.dice)
                row = fight_.effects[member].row()
                table += row if where else row[:PR_FOCUS] + self.mind.row(gd, member)
            if where == NOW and self.now is None and gd.in_combat():
                continue  # (a fight the Loader came into the middle of: as it is)
            self._write(gd, at + where, table, allow)
        self._write(gd, at + DRAWS, self._arrows.bits(gd), allow)
        self._write(gd, at + CATCHES, self._catches.bits(gd), allow)
        foes = self.enraged if self.on else {}
        self._write(gd, at + TAUNT, struct.pack("<4H", *(foes.get(m, NOBODY) for m in range(ROWS))), allow)
        return said

    @property
    def fights(self) -> Optional[int]:
        """The helper's count of fights begun, as last read."""
        return self._fights

    def loading(self, loading: bool) -> None:
        """Whether a game is being read in, as the pass's check has it: its records are half filled."""
        self._loading = loading

    def sync(self, gd, allow=lambda ranges: None) -> List[str]:
        """The fight and the round as the helper has them, before the attacks made in them are told: a fight begun since the
        last look is this one from here on."""
        if self._at is None or self._fights is None:
            return []
        fights = gd.guest.read(self._at + FIGHTS, 1)[0]
        self.number = gd.guest.read(self._at + ROUND, 1)[0] or None
        self._count(gd, True)
        if fights == self._fights:
            return []
        self._fights = fights
        return self._begins(gd, self._at, allow)

    def _adopt(self, gd, at: int, fight: bool) -> None:
        """A game attached: the fight it is in, if any, goes on with what the helper has of it."""
        self._fights = gd.guest.read(at + FIGHTS, 1)[0]
        self._tried = gd.guest.read(at + TRIED, 4)
        self._arrows.attach(gd, at)
        self._catches.attach(gd, at)
        self._matched = bytearray(self._tried)
        rows, number = gd.guest.read(at + NOW, TABLE), gd.guest.read(at + ROUND, 1)[0]
        if not fight or not number or not self.on:
            return
        self._reroll = max(1, number - 1)
        members = [m for m in range(ROWS) if gd.in_party(m)]
        self.now = Fight(Dice.rolled(self._d20), owners={m: gd.creature_name(m) for m in members},
                         adopted={m: Effects.of_row(rows[m * ROW:][:ROW]).makers() for m in members})
        foes = struct.unpack("<4H", gd.guest.read(at + TAUNT, 8))
        self.enraged = {m: foe for m, foe in enumerate(foes) if foe != NOBODY}
        self._taunted = set(range(ROWS))  # (whether another had tried is not known: nobody tries twice)

    def _fresh_tumbles(self) -> None:
        """A tumble roll for each round, never one again: the row holds eight, and one two rounds old makes way for the
        round eight after it."""
        while self.now is not None and self.number is not None and self._reroll <= self.number - 2:
            for rolls in self.now.dice.tumbles:
                rolls[self._reroll - 1 & 7] = self._d20()
            self._reroll += 1
            self._look_at = 0.0

    def _count(self, gd, new_pass: bool = False) -> None:
        """The arrows shot and the catches tried since the last look."""
        assert self._at is not None
        if sum(ahead.look(gd, self._at, new_pass) for ahead in (self._arrows, self._catches)):
            self._look_at = 0.0

    def drawn(self, member: Optional[int]) -> Tuple[int, int]:
        """What a Strong Draw check made adds to MEMBER's arrow, to hit and to damage: in a fight and for the shot that
        begins one."""
        e = self.next.effects.get(member, Effects()) if self.on and member is not None else Effects()
        return e.draw_hit, e.draw_damage

    def arrow(self, gd, member: Optional[int], bow: bool) -> Optional[Check]:
        """The Strong Draw check of the arrow whose line the log is about to write, a shot with a bow if BOW; None for any
        other attack."""
        if not bow or member is None or self._at is None or not any(self.drawn(member)):
            return None
        self._drawn.discard(member)
        shot = self._told(gd, self._arrows, member)
        if shot is not None and shot.made:
            self._drawn.add(member)
        return shot

    def _told(self, gd, ahead: Ahead, member: int) -> Optional[Check]:
        check = ahead.take(member)
        if check is None:  # (come since the pass began)
            self._count(gd)
            check = ahead.take(member)
        return check

    def caught(self, gd, target: Optional[int], item_type: Optional[int]) -> Optional[Check]:
        """The Juggling check against the throw or the shot whose line the log is about to write, one that would hit
        combatant TARGET; None when they didn't try. ITEM_TYPE the weapon's."""
        if self._at is None or target is None or not 0 <= target < ROWS or item_type is None \
                or specialize.kind_of(item_type) not in CAUGHT_WEAPONS or not self.of(target).flags & PF_JUGGLER:
            return None
        return self._told(gd, self._catches, target)

    @staticmethod
    def caught_text(check: Check) -> str:
        return f"{JUGGLING}: {check.text()} -> {'caught, no damage' if check.made else 'fails'}"

    def arrow_text(self, member: Optional[int], shot: Check) -> str:
        """SHOT, an arrow's check, for its line in the log."""
        what = " and ".join(f"+{n} {to}" for n, to in zip(self.drawn(member), ("to hit", "damage")) if n)
        return f"{DRAW}: {shot.text()} -> {what if shot.made else 'fails'}"

    def _begins(self, gd, at: int, allow) -> List[str]:
        """The helper has begun a fight: its rolls are the ones that were ready."""
        # (the last one over, its wounds not tended yet: the next came within FIGHT_OVER, an arena's next wave too)
        out = self._ends(gd, allow) if self.now is not None else []
        self.now, self.next = self.next, Fight(Dice.rolled(self._d20))
        self.enraged, self._taunted, self._reroll, self._over_since = {}, set(), 1, None
        self._wrote.pop(at + TAUNT, None)
        self._wrote.pop(at + NOW, None)
        self._look_at = 0.0
        if not self.on:
            return out
        for member, rolls in self.now.checks.items():
            here = gd.in_party(member) and self.now.owners.get(member) == gd.creature_name(member)
            for c in rolls if here else ():  # (dropped or changed since the last look: the rolls were another's)
                now = effects(gd, member, frozenset((c.what,)), self.now.dice)
                out.append(f"{gd.creature_name(member)} uses {c.what}: {c.text()} -> " + (outcome(c.what, now) if c.made else "fails"))
        return out

    def _ends(self, gd, allow) -> List[str]:
        """The fight is over: a Seeker or a Rescuer tends the party's wounds, a psionicist gets PSP back."""
        self.now, self.enraged = None, {}
        self._look_at = 0.0
        out: List[str] = []
        for member in range(ROWS) if self.on else ():
            kids = gd.kit_ids(member)
            classes = classes_of(gd, member)
            if WOUNDS not in learned(classes, kids) or not _able(gd, member):
                continue
            hurt = [m for m in range(ROWS) if self._wounds(gd, m) > 0]
            if not hurt:
                continue
            c = Check(WOUNDS, WIS, _score(gd, member, WIS), change(WOUNDS, kids), self._d20())
            who = f"{gd.creature_name(member)} uses {WOUNDS}: {c.text()} -> "
            if not c.made:
                out.append(who + "fails")
                continue
            dice = max(n for k, n in classes.items() if k in game.RANGER_CLASSES) // 3
            healed = []
            for m in hurt:
                got = min(self._wounds(gd, m), sum(self._roll(1, 3) for _ in range(dice)))
                record = game.table_pointer(gd.guest, gd.ds, game.CREATURES_PTR) + m * game.CREATURE_SIZE
                allow([(record, 2)])
                hp = struct.unpack_from("<h", gd.creature(m))[0]
                gd.guest.write(record, struct.pack("<h", hp + got))
                healed.append(f"{gd.creature_name(m)} +{got}")
            out.append(who + f"heals {dice}d3 each: {', '.join(healed)}")
        return out + (self.mind.after_fight(gd, allow) if self.on else [])

    @staticmethod
    def _wounds(gd, member: int) -> int:
        """The hit points MEMBER is short of, 0 for one fallen or gone."""
        rec, sheet = gd.creature(member), gd.sheet(member)
        if not gd.in_party(member) or len(rec) < game.CREATURE_SIZE or len(sheet) < game.SHEET_SIZE \
                or rec[game.CREATURE_STATUS] not in LIVING:
            return 0
        hp, most = struct.unpack_from("<h", rec)[0], struct.unpack_from("<h", sheet, game.SHEET_MAX_HP)[0]
        return max(0, most - hp) if hp > 0 else 0

    def _learned(self, gd) -> List[str]:
        """A line for each proficiency a member has learned since the last look."""
        out, had = [], self._had
        self._had = {}
        for m in range(ROWS):
            if not gd.in_party(m) or len(gd.sheet(m)) < game.SHEET_SIZE:
                continue
            key, known = (m, gd.creature_name(m)), learned(classes_of(gd, m), gd.kit_ids(m))
            self._had[key] = known
            if self.on and key in had:
                out += [f"{key[1]} has learned {what}." for what in known if what not in had[key]]
        return out

    def _tumbles(self, gd, at: int) -> List[str]:
        """The lines of the tumbles tried since the last look."""
        tried = gd.guest.read(at + TRIED, 4)
        if self._tried is None or tried == self._tried or self.now is None:
            self._tried = tried
            return []
        out = []
        for m in range(ROWS):
            if tried[m] != self._tried[m]:
                by, = struct.unpack("<H", gd.guest.read(at + BY + 2 * m, 2))
                number = gd.guest.read(at + AT + m, 1)[0]
                c = tumble_check(gd, m, self.now.dice.tumbles[m][number - 1 & 7])
                out.append(f"{gd.creature_name(m)} uses {TUMBLING}: {c.text()} -> "
                           + (f"AC {TUMBLE_AC} better against {gd.combatant_name(by)}'s attack" if c.made else "fails"))
        self._tried = tried
        return out

    # what the dice log asks

    def of(self, member: Optional[int]) -> Effects:
        """What MEMBER's proficiencies do now, nothing for anyone else or out of a fight."""
        return self.now.effects.get(member, Effects()) if self.on and self.now is not None and member is not None else Effects()

    def attacked(self, gd, member: Optional[int], target: Optional[int], allow=lambda ranges: None) -> List[str]:
        """Party MEMBER attacked combatant TARGET: a gladiator taunts the first foe it attacks in a fight."""
        if not self.on or self.now is None or self._at is None or member is None or not 0 <= member < ROWS \
                or member in self._taunted or target is None:
            return []
        classes, kids = classes_of(gd, member), gd.kit_ids(member)
        foe = gd.combatant_creature(target)
        if TAUNTING not in learned(classes, kids) or foe is None:
            return []
        rec, sheet = gd.creature(foe), gd.sheet(foe)
        if len(rec) < game.CREATURE_SIZE or not gd.is_foe(rec) or not gd.in_party(member):  # (a friend's summons is none)
            return []
        self._taunted.add(member)
        who, whom = gd.creature_name(member), gd.combatant_name(target)
        c = Check(TAUNTING, WIS, _score(gd, member, WIS), change(TAUNTING, kids), self.now.dice.checks[member][TAUNTING])
        line = f"{who} uses {TAUNTING} on {whom}: {c.text()} -> "
        if not c.made:
            return [line + "fails"]
        level = max(sheet[game.SHEET_LEVELS:game.SHEET_LEVELS + 3], default=0)
        if rec[game.CREATURE_ABILITIES + WIS] >= IMMUNE_WIS:
            return [line + f"no effect, {whom} has WIS {rec[game.CREATURE_ABILITIES + WIS]}"]
        if level >= classes[GLADIATOR] + IMMUNE_LEVELS:
            return [line + f"no effect, {whom} is level {level}"]
        saves = gd.saves_now(foe)
        need, d20 = saves[PARALYZATION].needs if saves else DIE, self._d20()
        save = f"{whom}'s save against paralysis: d20 = {d20}, needs {need}+ -> "
        if d20 >= need:
            return [line + "works", save + "saved, no effect"]
        self.enraged[member] = target
        at = self._at + TAUNT + 2 * member
        allow([(at, 2)])
        gd.guest.write(at, struct.pack("<H", target))
        self._wrote.pop(self._at + TAUNT, None)
        return [line + "works", save + f"failed, enraged this fight: {TAUNT_HIT} worse to hit, AC 1 worse, +1 damage"]

    def blind(self, member: Optional[int], parts: List[Tuple[str, int]]) -> List[Tuple[str, int]]:
        """The dark's PARTS of MEMBER's to hit (daynight's), its penalties halved with Blind-fighting."""
        if not self.on or not self.of(member).flags & PF_BLIND:
            return parts
        return [(f"{why} ({BLIND})", -(-n // 2)) if n < 0 else (why, n) for why, n in parts]

    def to_hit(self, member: Optional[int], attacker: Optional[int], target: Optional[int],
               number: Optional[int]) -> List[Tuple[str, int]]:
        """What the proficiencies add to hit in round NUMBER, as PROF_HIT_T: MEMBER the attacker's creature, ATTACKER and
        TARGET the combatants. An arrow's Strong Draw is besides: arrow()."""
        e, out = self.of(member), []
        if e.in_round(e.double, number):
            out.append((self._weakness(member), -WEAK_TO_HIT))
        if e.in_round(e.act, number):
            out.append((ACTING, ACT_BONUS))
        out += [(TACTICS, e.bonus)] + self._rage(attacker, target, -TAUNT_HIT, 1)
        return [(why, n) for why, n in out if n]

    def close(self, member: Optional[int], item_type: Optional[int], missile: bool) -> List[Tuple[str, int]]:
        """... and Close-quarter Fighting with a weapon of ITEM_TYPE, None for no weapon."""
        flags, kind = self.of(member).flags, None if item_type is None else specialize.kind_of(item_type)
        weapons = (kits.DAGGER,) if flags & PF_DAGGERS else (None, *CLOSE_WEAPONS)
        counts = flags & PF_CLOSE and not missile and kind in weapons and (kind is not None or item_type is None)
        return [(CLOSE, CLOSE_HIT)] if counts else []

    def damage(self, member: Optional[int], attacker: Optional[int], hated: bool, bow: bool,
               number: Optional[int]) -> List[Tuple[str, int]]:
        """... and to damage, as PROF_DAMAGE_T; HATED: the target is of the member's species enemy's kind."""
        e = self.of(member)
        out = [(ACTING, ACT_BONUS if e.in_round(e.act, number) else 0), (TACTICS, e.bonus),
               (HUNTING, e.hunt) if hated else (SEASONED, e.others), (DRAW, self.drawn(member)[1] if bow and member in self._drawn else 0)]
        return [(why, n) for why, n in out + self._rage(attacker, None, 1, 0) if n]

    def _rage(self, attacker: Optional[int], target: Optional[int], mine: int, theirs: int) -> List[Tuple[str, int]]:
        foes = self.enraged.values() if self.on else ()
        return ([(RAGES[0], mine)] if attacker is not None and attacker in foes else []) \
            + ([(RAGES[1], theirs)] if target is not None and target in foes else [])

    def _weakness(self, member: Optional[int]) -> str:
        return EXPLOIT if self.of(member).double & 2 else WEAKNESS

    def doubles(self, member: Optional[int], number: Optional[int]) -> Optional[str]:
        """The proficiency that doubles MEMBER's damage in round NUMBER, None without."""
        e = self.of(member)
        return self._weakness(member) if e.in_round(e.double, number) else None

    def initiative(self, member: int, number: Optional[int]) -> int:
        e = self.of(member)
        return ALERT_BONUS if e.in_round(e.alert, number) else 0

    def tumbled(self, gd, target: Optional[int], attacker: Optional[int], number: Optional[int]) -> List[Tuple[str, int]]:
        """The to hit a melee attack by combatant ATTACKER at party member TARGET lost to a tumble: the round's first."""
        if not self.on or self.now is None or self._at is None or target is None or not 0 <= target < ROWS or not number:
            return []
        tried = gd.guest.read(self._at + TRIED + target, 1)[0]
        if self._matched is None or tried == self._matched[target]:  # (no try but those told already)
            return []
        if gd.guest.read(self._at + AT + target, 1)[0] != number & 0xFF \
                or struct.unpack("<H", gd.guest.read(self._at + BY + 2 * target, 2))[0] != attacker:
            return []
        self._matched[target] = tried
        made = tumble_check(gd, target, self.now.dice.tumbles[target][number - 1 & 7]).made
        return [("target tumbles", -TUMBLE_AC)] if made else []
