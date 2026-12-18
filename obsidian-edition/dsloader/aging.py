"""Ages (the Options' rule, game.RULE_AGING): each party member's age, from Dark Sun's tables.

A character's starting age is its race's (Table 7: a base and dice), the dice rolled on the creation
screen (DSCLOG's CR_AGE, each roll of the die; DONE puts it in the sheet), or the first time the
Loader sees one without an age (the game's own party, one from before ages: give_ages). It grows a year on each birthday the game's clock passes (tyrcalendar.birthday: a day of Athas's 375-day year, the Merchants' Calendar's, from its name and race), and magic changes it
(Haste: a year; Restore Youth: back). On reaching
middle, old and venerable age (Table 8) its scores change, once and for good, the changes adding
up; on reaching its race's maximum age (a base and dice, its own roll kept secret: the same each
time for the same character) it dies of old age. Thri-kreen have only a venerable age.

Kept in the sheet's +17h (game.SHEET_AGE): the age less the race's base starting age, plus 1, so 0
is "none yet" (a thri-kreen starts at its base, 6); and the starting roll beside the weapon specs
(game.sheet_roll), so Restore Youth knows the true age however many years magic has added. Shown on the inventory panel (DSCLOG, from the
Loader's STATS: dicelog.stats_entry), on the Characters tab and in the dice log.
"""

import random
import struct
from typing import Dict, List, NamedTuple, Optional, Tuple

from . import game, tyrcalendar


class RaceAges(NamedTuple):
    start: int  # the base starting age
    start_dice: Tuple[int, int]  # (count, sides) added to it
    most: int  # the base maximum age
    most_dice: Tuple[int, int]
    middle: Optional[int]  # the age categories (Table 8); None: the race hasn't that one
    old: Optional[int]
    venerable: int


# Dark Sun's Table 7 (starting and maximum age) and Table 8 (aging effects), by game.RACE_NAMES
RACES: Dict[int, RaceAges] = {
    1: RaceAges(15, (1, 8), 80, (2, 20), 40, 53, 80),  # human
    2: RaceAges(25, (4, 6), 200, (3, 20), 100, 133, 200),  # dwarf
    3: RaceAges(15, (3, 4), 100, (2, 20), 50, 67, 100),  # elf
    4: RaceAges(15, (2, 4), 90, (2, 20), 45, 60, 90),  # half-elf
    5: RaceAges(20, (5, 4), 120, (1, 100), 60, 80, 120),  # half-giant
    6: RaceAges(25, (3, 6), 90, (4, 12), 45, 60, 90),  # halfling
    7: RaceAges(15, (1, 6), 80, (1, 10), 40, 53, 80),  # mul
    8: RaceAges(6, (0, 0), 25, (1, 10), None, None, 25),  # thri-kreen
}
YOUNG, MIDDLE, OLD, VENERABLE = range(4)
CATEGORY_NAMES = ("", "middle-aged", "old", "venerable")
STR, DEX, CON, INT, WIS, CHA = range(6)  # (the sheet's abilities in order: game.SHEET_ABILITIES)
ABILITY_NAMES = ("STR", "DEX", "CON", "INT", "WIS", "CHA")
CHANGES = {MIDDLE: {STR: -1, CON: -1, INT: 1, WIS: 1},
           OLD: {STR: -2, DEX: -2, CON: -1, WIS: 1},
           VENERABLE: {STR: -1, DEX: -1, CON: -1, INT: 1, WIS: 1}}
ONLY_VENERABLE = {STR: -1, DEX: -1}  # (Table 8's ++: the races with no middle or old age)
LOWEST, HIGHEST = 3, 25  # (the scores' bounds)


def age_of(sheet: bytes) -> Optional[int]:
    """The character's age, None if it has none yet (or its race has no ages)."""
    stored = game.sheet_age(sheet)
    race = RACES.get(sheet[game.SHEET_RACE]) if len(sheet) > game.SHEET_RACE else None
    return race.start + stored - 1 if stored and race else None


def stored(race: int, age: int) -> int:
    """The +17h byte for AGE (1 to 255)."""
    return max(1, min(255, age - RACES[race].start + 1))


def category(race: int, age: int) -> int:
    ages = RACES[race]
    if age >= ages.venerable:
        return VENERABLE
    if ages.old is not None and age >= ages.old:
        return OLD
    if ages.middle is not None and age >= ages.middle:
        return MIDDLE
    return YOUNG


def next_category(race: int, age: int) -> Optional[Tuple[int, int]]:
    """(the next category, the age it comes at), None once venerable."""
    ages = RACES[race]
    for cat, at in ((MIDDLE, ages.middle), (OLD, ages.old), (VENERABLE, ages.venerable)):
        if at is not None and age < at:
            return cat, at
    return None


def changes(race: int, before: int, after: int) -> Dict[int, int]:
    """The scores' changes from age BEFORE to AFTER: each category reached (or, younger, left)."""
    out: Dict[int, int] = {}
    lo, hi = sorted((category(race, before), category(race, after)))
    sign = 1 if after >= before else -1
    for cat in range(lo + 1, hi + 1):
        if RACES[race].middle is None and cat != VENERABLE:
            continue  # (no middle or old age: venerable's alone)
        table = ONLY_VENERABLE if RACES[race].middle is None else CHANGES[cat]
        for ability, n in table.items():
            out[ability] = out.get(ability, 0) + sign * n
    return {a: n for a, n in out.items() if n}


def natural_start(name: str, race: int) -> Tuple[int, List[int]]:
    """The starting age 2.13.0 and 2.13.1 gave a character from its name and race (the creation
    screen showed it, DSCLOG's AGE_ROLL then): its race's base and dice, the name's bytes hashed
    (h = h * 31 + byte, from race * 257), then each die from h = h * 25173 + 13849, its high byte mod
    the sides, plus 1. Now only for one of those, whose roll isn't on its sheet (give_ages puts it
    in from this: start_age)."""
    ages = RACES[race]
    count, sides = ages.start_dice
    h = race * 257 & 0xFFFF
    for byte in name.encode("cp437", "replace")[:15]:
        h = (h * 31 + byte) & 0xFFFF
    faces = []
    for _ in range(count):
        h = (h * 25173 + 13849) & 0xFFFF
        faces.append((h >> 8) % sides + 1)
    return ages.start + sum(faces), faces


def roll_start(race: int, rng: random.Random) -> Tuple[int, List[int]]:
    """A starting age for RACE and the dice rolled."""
    ages = RACES[race]
    count, sides = ages.start_dice
    faces = [rng.randint(1, sides) for _ in range(count)]
    return ages.start + sum(faces), faces


def most_age(name: str, race: int) -> int:
    """The character's maximum age: its race's base and dice, rolled with the character's name and
    race for the seed, so the same each time (Table 7's secret roll)."""
    ages = RACES[race]
    rng = random.Random(f"{name}|{race}")
    count, sides = ages.most_dice
    return ages.most + sum(rng.randint(1, sides) for _ in range(count))


def dice_text(count: int, sides: int, faces: List[int]) -> str:
    return f"{count}d{sides} = [{' + '.join(map(str, faces))}]" if count else ""


def sheet_address(gd: "game.GameData", member: int) -> int:
    index = struct.unpack_from("<H", gd.creature(member), game.CREATURE_SHEET_INDEX)[0]
    return game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR) + index * game.SHEET_SIZE


def start_age(sheet: bytes, name: str) -> Optional[int]:
    """The character's starting age, its true age: its race's base and the roll kept on its sheet
    (game.sheet_roll: Table 7's dice, rolled on the creation screen or by give_ages); for one from
    before the roll was kept, natural_start's (its name and race)."""
    race = sheet[game.SHEET_RACE] if len(sheet) > game.SHEET_RACE else 0
    if race not in RACES:
        return None
    roll = game.sheet_roll(sheet)
    if roll is None:
        return natural_start(name, race)[0]
    return RACES[race].start + RACES[race].start_dice[0] + roll


def screen_roll(race: int, kept: int) -> Optional[int]:
    """The roll (Table 7's dice less their count) a new character's age byte KEPT (the sheet's SHEET_AGE)
    came from: the sequel's creation screen puts only the age in the sheet (DSCLOG2's CR_AGE: the
    creature follows its last byte, so the roll has no room), the age byte being the dice's count, their
    roll less it, and 1. None if KEPT is outside what the dice give (an age given some other way)."""
    count, sides = RACES[race].start_dice
    roll = kept - 1 - count
    return roll if 0 <= roll <= count * (sides - 1) else None


def starting_rng(name: str, sheet: bytes) -> random.Random:
    """The dice for give_ages's roll of a character with no age: seeded with its name, race and
    ability scores, so the same character gets the same age each time the Loader sees it without
    one (a save from before ages loaded again without a save between, Wake of the Ravager's own
    party in a new game: the age was another at each load), and two parties' like-named members
    seldom the same."""
    race = sheet[game.SHEET_RACE] if len(sheet) > game.SHEET_RACE else 0
    scores = bytes(sheet[game.SHEET_ABILITIES:game.SHEET_ABILITIES + 6]).hex()
    return random.Random(f"{name}|{race}|{scores}")


def give_ages(gd: "game.GameData", rng: Optional[random.Random] = None) -> List[str]:
    """A starting age for each party member who has none, Table 7's dice rolled (the game's own
    party; one from before ages; RNG, else each member's starting_rng: the same age at every load
    until a save keeps it): lines for the dice log. One with an age but no roll kept (made
    before 2.13.2) has its roll put in from natural_start, the start its age was given from.
    Nothing while the creation screen is up (gd.creating): the party's first slot is the screen's
    stand-in for the character being made, whose age is DSCLOG's (CR_AGE's roll, shown as AGE and
    put in the sheet at DONE: AGE_PUT); a roll here was a second age, in the dice log alone, that
    disagreed with the screen's after each new roll of the die). The character DONE just made
    (gd.making): its age, the screen's, in the dice log once (made_age)."""
    out = made_age(gd)
    if _creating(gd):
        return out
    for member in range(game.PARTY_SIZE):
        rec, sheet = gd.creature(member), gd.sheet(member)
        if len(rec) < game.CREATURE_SIZE or len(sheet) < game.SHEET_SIZE or not rec[game.CREATURE_NAME]:
            continue
        race = sheet[game.SHEET_RACE]
        if race not in RACES:
            continue
        count = RACES[race].start_dice[0]
        if age_of(sheet) is not None:
            if game.sheet_roll(sheet) is None:  # (kept: its age's start, the name's roll)
                roll = screen_roll(race, game.sheet_age(sheet)) if game.AGE_PLAIN else None
                if roll is None:
                    roll = sum(natural_start(gd.creature_name(member), race)[1]) - count
                else:
                    out.append(f"{gd.creature_name(member)} is {age_of(sheet)} ({_a(race)}).")
                specs = game.packed_specs(game.spec_kinds(sheet), game.sheet_age(sheet), roll)
                gd.guest.write(sheet_address(gd, member) + game.SPEC_SLOTS, specs[:3] if game.AGE_PLAIN else specs)
            continue
        age, faces = roll_start(race, rng or starting_rng(gd.creature_name(member), sheet))
        specs = game.packed_specs(game.spec_kinds(sheet), stored(race, age), sum(faces) - count)
        if game.AGE_PLAIN:  # (the sequel: the age in a byte of its own, the specs and roll before it)
            gd.guest.write(sheet_address(gd, member) + game.SPEC_SLOTS, specs[:3])
            gd.guest.write(sheet_address(gd, member) + game.SHEET_AGE, specs[3:])
        else:
            gd.guest.write(sheet_address(gd, member) + game.SPEC_SLOTS, specs)
        ages = RACES[race]
        roll = f": {ages.start} + {dice_text(*ages.start_dice, faces)}" if faces else ""
        nxt = next_category(race, age)
        later = f"; {CATEGORY_NAMES[nxt[0]]} at {nxt[1]}" if nxt else ""
        out.append(f"{gd.creature_name(member)} is {age} ({_a(race)}{roll}){later}.")
    return out


def made_age(gd: "game.GameData") -> List[str]:
    """The age of the character the creation screen's DONE just made (gd.making, its sheet index:
    DSCLOG's GEAR_WHO), as AGE showed it and AGE_PUT put it in its sheet: the race's base and the
    screen's roll (its total: DSCLOG keeps no faces). Once for each character made (gd's
    _ages_told); none for one without an age."""
    making = getattr(gd, "making", None)
    if making is None:
        return []
    for member in range(game.PARTY_SIZE):
        rec, sheet = gd.creature(member), gd.sheet(member)
        if len(rec) < game.CREATURE_SIZE or len(sheet) < game.SHEET_SIZE or not rec[game.CREATURE_NAME] \
                or struct.unpack_from("<H", rec, game.CREATURE_SHEET_INDEX)[0] != making:
            continue
        age, roll, race = age_of(sheet), game.sheet_roll(sheet), sheet[game.SHEET_RACE]
        if age is None or race not in RACES:
            return []
        name = gd.creature_name(member)
        told = gd.__dict__.setdefault("_ages_told", set())
        if (making, name, age) in told:
            return []
        told.add((making, name, age))
        ages = RACES[race]
        count, sides = ages.start_dice
        dice = f": {ages.start} + {count}d{sides} = {roll + count}" if count and roll is not None else ""
        nxt = next_category(race, age)
        later = f"; {CATEGORY_NAMES[nxt[0]]} at {nxt[1]}" if nxt else ""
        return [f"{name} is {age} ({_a(race)}{dice}, as the creation screen rolled){later}."]
    return []


def _creating(gd: "game.GameData") -> bool:
    """Whether the creation screen is up (memory half made: as if it were, nothing given)."""
    creating = getattr(gd, "creating", None)
    try:
        return callable(creating) and creating() is True
    except (struct.error, IndexError, ValueError):
        return True


def _a(race: int) -> str:
    """"a human", "an elf"."""
    name = game.RACE_NAMES[race]
    return f"{'an' if name[0] in 'aeiou' else 'a'} {name}"


# Natural aging (flavour): a year of age on each of a character's birthdays (tyrcalendar.birthday)
# the game's clock (game time, in seconds since the game began) passes while the Loader watches
# (birthdays: from one steady look to the next), put in the stored age with its score changes as it
# happens, so a save keeps both. Up to 2.21.5 the whole party aged together each time the clock passed
# another year (365 days to 2.21.5, OLD_YEAR; then 375, Athas's year: the Merchants' Calendar, the Dark Sun
# boxed set's). Shattered Lands still counts the clock's years in its flags (natural_years_due), and both
# count those years as lived (natural_years, Restore Youth's floor), never as magic's; a save counted on
# the old year may hold more of them than its clock now gives (kept: no year counted twice).
YEAR = 375 * 24 * 60 * 60
OLD_YEAR = 365 * 24 * 60 * 60


def old_year_credit(since: Optional[int]) -> int:
    """The years an earlier Loader may have given on the 365-day year by game clock SINCE that the
    375-day year doesn't give yet (natural_years' credit; 0 without a clock)."""
    return max(0, since // OLD_YEAR - since // YEAR) if since and since > 0 else 0


def natural_years(gd: "game.GameData") -> int:
    """The years the party has lived by the game's clock (0 without one): the clock's years, or the
    years Shattered Lands' flags have counted where more (a save counted on the 365-day year). Wake
    of the Ravager keeps no count, so there the years an earlier Loader may have given on the old
    year before the log's watch began (old_year_clock: the clock then; unknown, the clock now) are
    added: such a year stays one lived, and Restore Youth never takes it back as magic's. Years
    the log watched pass are the 375-day year's alone (a new game's: none added)."""
    seconds = gd.game_time()
    years = max(0, seconds // YEAR) if seconds else 0
    if gd.keeps_year_count:
        counted = counted_years(gd) if gd.flags_ready() else None
        return years if counted is None else max(years, counted)
    since = getattr(gd, "old_year_clock", None)
    since = seconds if since is None or seconds is None or since > seconds else since
    return years + old_year_credit(since)


def age_by(gd: "game.GameData", member: int, years: int, why: str) -> List[str]:
    """Party member MEMBER aged YEARS (younger for fewer than 0, never below its starting age's
    base): its scores changed by the categories reached or left, its death at its maximum age.
    Lines for the dice log."""
    sheet = gd.sheet(member)
    before = age_of(sheet) if len(sheet) >= game.SHEET_SIZE else None
    if before is None:
        return []
    race = sheet[game.SHEET_RACE]
    after = max(RACES[race].start, min(before + years, RACES[race].start + 254))  # (the byte's range)
    if after == before:
        return []
    gd.guest.write(sheet_address(gd, member) + game.SHEET_AGE, bytes([stored(race, after)]))
    word = "ages" if after > before else "grows younger"
    years = abs(after - before)
    return _changed(gd, member, race, before, after,
                    f"{gd.creature_name(member)} {word} {years} year{'s' if years != 1 else ''} ({why}): now {after}")


# The years counted so far, in the game's own flags so a save keeps them: COUNTING set once the
# count has begun, then COUNT_BITS flags holding the number (the Loader's flags, as DEVELOPMENT-INTERNALS.md's
# "The Loader's game flags" lists them: the game's run to 755; the people 756-783, Alagorn's menus from 784 (794 at most),
# Pehtucl's chest 795-796, Legcrusher's death 797 (kurzak.py), these 798-806, the champions 807;
# a save keeps 808)
COUNTING = 798
COUNT_FIRST, COUNT_BITS = 799, 8


def counted_years(gd: "game.GameData") -> Optional[int]:
    """The years of the game's clock already counted, None before the count has begun."""
    if not gd.flag(COUNTING):
        return None
    return sum(1 << i for i in range(COUNT_BITS) if gd.flag(COUNT_FIRST + i))


def set_counted(gd: "game.GameData", years: int) -> None:
    years = max(0, min(years, (1 << COUNT_BITS) - 1))
    for i in range(COUNT_BITS):
        gd.set_flag(COUNT_FIRST + i, bool(years >> i & 1))
    gd.set_flag(COUNTING)


def natural_years_due(gd: "game.GameData", years: int) -> List[str]:
    """The game's clock at YEARS years: its count in the flags (counted_years) brought up to them, for
    Restore Youth's floor (natural_years). A game whose count hasn't begun (a new game; one saved
    before the count was kept) begins it at YEARS. A count past the clock (a save counted on the old
    365-day year) is kept, the years in it lived. No one ages here: each on its birthday (birthdays).
    Nothing while the flags have no place in memory. Lines for the dice log: none."""
    if not gd.flags_ready():
        return []
    counted = counted_years(gd)
    if counted is None or years > counted:
        set_counted(gd, years)
    return []


class ShortRead(ValueError):
    """A party member's creature or sheet read short (memory read only in part): birthdays can't tell
    whether the slot is empty, so the pass is dropped whole and tried again from the same clock."""


def birthdays(gd: "game.GameData", before: Optional[int], after: Optional[int]) -> List[str]:
    """The game's clock on from BEFORE to AFTER (two steady looks'): each living party member with an
    age a year older for each of its birthdays between them (tyrcalendar.birthdays_passed), its
    scores at the categories reached, its death at its maximum. Lines for the dice log. A record read
    short raises ShortRead (Codex's review of #945): the callers put back what this pass wrote and keep
    the last look's clock, so no birthday is lost to it."""
    if before is None or after is None or after <= before:
        return []
    from . import kalzith
    out = []
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if len(rec) < game.CREATURE_SIZE:
            raise ShortRead(f"creature {member}")
        if rec[game.CREATURE_STATUS] in kalzith.DEAD_STATUS or not rec[game.CREATURE_NAME]:
            continue  # (dead, or an empty slot: its sheet index may be another's)
        sheet = gd.sheet(member)
        if len(sheet) < game.SHEET_SIZE:
            raise ShortRead(f"sheet {member}")
        age = age_of(sheet)
        if age is None:
            continue
        race = sheet[game.SHEET_RACE]
        name = gd.creature_name(member)
        day = tyrcalendar.birthday(name, race)
        sequel = getattr(gd, "sequel", False)  # (Wake of the Ravager opens on another day: tyrcalendar.START_DAY)
        years = tyrcalendar.birthdays_passed(day, after, sequel) - tyrcalendar.birthdays_passed(day, before, sequel)
        if years <= 0:
            continue
        older = min(age + years, RACES[race].start + 254)
        if older == age:
            continue
        gd.guest.write(sheet_address(gd, member) + game.SHEET_AGE, bytes([stored(race, older)]))
        out += _changed(gd, member, race, age, older,
                        f"{tyrcalendar.day_name(day)} is {name}'s birthday: {name} is {older}")
    return out


def _changed(gd: "game.GameData", member: int, race: int, before: int, after: int, line: str) -> List[str]:
    """LINE, with the score changes of the categories reached or left from BEFORE to AFTER (made
    on the sheet and the creature) and death at the most the race lives."""
    at = sheet_address(gd, member)
    name = gd.creature_name(member)
    out = [line]
    delta = changes(race, before, after)
    if delta:
        creature = game.table_pointer(gd.guest, gd.ds, game.CREATURES_PTR) + member * game.CREATURE_SIZE
        parts = []
        for ability, n in sorted(delta.items()):
            for base, off in ((at, game.SHEET_ABILITIES), (creature, game.CREATURE_ABILITIES)):
                score = gd.guest.read(base + off + ability, 1)[0]
                new = score + n  # (within 3 to 25, but never the wrong way: a 26 from magic not cut)
                new = min(new, max(score, HIGHEST)) if n > 0 else max(new, min(score, LOWEST))
                gd.guest.write(base + off + ability, bytes([new]))
            parts.append(f"{ABILITY_NAMES[ability]} {n:+d}")
        left = CATEGORY_NAMES[category(race, before)]
        reached = CATEGORY_NAMES[category(race, after)] or f"no longer {left}"
        out[0] += f", {reached}: {', '.join(parts)}"
    if after >= most_age(name, race) and after > before:
        out[0] += f"; that is the most {_a(race)} lives: {name} dies of old age"
        kill(gd, member)
    return [out[0] + "."]


def kill(gd: "game.GameData", creature: int) -> None:
    """Creature record CREATURE (its number) dead (old age, a failed system shock): no hit points,
    the game's dead status."""
    from . import kalzith
    at = game.table_pointer(gd.guest, gd.ds, game.CREATURES_PTR) + creature * game.CREATURE_SIZE
    gd.guest.write(at, struct.pack("<h", 0))
    gd.guest.write(at + game.CREATURE_STATUS, bytes([kalzith.DEAD_STATUS[1]]))


# System shock (the Player's Handbook's CON table): the chance, by CON 1 to 25, to survive magic
# that ages or reshapes the body
SYSTEM_SHOCK = (0, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 88, 90, 95, 97, 99, 99, 99, 99, 99,
                99, 99, 100)


def system_shock(con: int) -> int:
    return SYSTEM_SHOCK[max(1, min(25, con))]


def hasted(gd: "game.GameData", creature: int, rng: Optional[random.Random] = None) -> List[str]:
    """Haste's magical aging on CREATURE (the AD&D spell ages its target a year): a system shock
    roll by its CON, death if it fails; a party member then a year older (age_by). Lines for the
    dice log."""
    from . import kalzith
    rng = rng or random.Random()
    rec = gd.creature(creature)
    if len(rec) < game.CREATURE_SIZE or rec[game.CREATURE_STATUS] in kalzith.DEAD_STATUS:
        return []
    con = rec[game.CREATURE_ABILITIES + 2]
    if not con:  # (no scores: nothing to roll against)
        return []
    chance, roll = system_shock(con), rng.randint(1, 100)
    name = gd.creature_name(creature)
    line = (f"{name}'s system shock (Haste's aging): d100 = {roll}, needs {chance} or less (CON {con}) -> "
            + ("survives" if roll <= chance else f"fails: {name} dies"))
    if roll > chance:
        kill(gd, creature)
        return [line]
    out = [line]
    if creature < game.PARTY_SIZE:
        out += ["  " + text for text in age_by(gd, creature, 1, "Haste")]
    return out


def born(gd: "game.GameData", member: int) -> Optional[Tuple[str, str]]:
    """("16 Fortuary", "Friend's Defiance"): party member MEMBER's birthday and the year it was born
    (tyrcalendar.born_text: from its age now and the game's clock), None without an age."""
    sheet = gd.sheet(member)
    if len(sheet) < game.SHEET_SIZE:
        return None
    return tyrcalendar.born_text(gd.creature_name(member), sheet[game.SHEET_RACE], age_of(sheet),
                                 gd.game_time(), getattr(gd, "sequel", False))


def describe(sheet: bytes) -> Optional[str]:
    """ "23, middle-aged; old at 53" for the Characters tab, None without an age."""
    age = age_of(sheet)
    if age is None:
        return None
    race = sheet[game.SHEET_RACE]
    now = CATEGORY_NAMES[category(race, age)]
    nxt = next_category(race, age)
    return f"{age}" + (f", {now}" if now else "") + (f"; {CATEGORY_NAMES[nxt[0]]} at {nxt[1]}" if nxt else "")


def restore(gd: "game.GameData", creature: int, level: int, rng: Optional[random.Random] = None) -> List[str]:
    """Restore Youth on CREATURE, cast at LEVEL: a year of its magical aging (its years past its
    true age: start_age's and the game's years) taken back a level, after a system shock roll by its CON that a
    failure ends in death; nothing to take back, no roll. Lines for the dice log."""
    from . import kalzith
    rng = rng or random.Random()
    rec = gd.creature(creature)
    if creature >= game.PARTY_SIZE or len(rec) < game.CREATURE_SIZE or rec[game.CREATURE_STATUS] in kalzith.DEAD_STATUS:
        return []
    sheet = gd.sheet(creature)
    age = age_of(sheet)
    if age is None:
        return []
    name = gd.creature_name(creature)
    # (its true age: its starting age and the game's years, only magic's taken back; one who joined
    # late counts years it hasn't lived, so gets fewer back, never more)
    clock = gd.game_time()
    lived = max(natural_years(gd), tyrcalendar.birthdays_passed(tyrcalendar.birthday(name, sheet[game.SHEET_RACE]), clock,
                                                                getattr(gd, "sequel", False)))
    true_age = (start_age(sheet, name) or 0) + lived  # (the more of the clock's years and its birthdays)
    if age <= true_age:
        return [f"Restore Youth: {name} has no magical years to take back ({age}, {name}'s true age)."]
    con = rec[game.CREATURE_ABILITIES + 2]
    if not con:  # (no scores: nothing to roll against, as with Haste)
        return []
    chance, roll = system_shock(con), rng.randint(1, 100)
    line = (f"{name}'s system shock (Restore Youth): d100 = {roll}, needs {chance} or less (CON {con}) -> "
            + ("survives" if roll <= chance else f"fails: {name} dies"))
    if roll > chance:
        kill(gd, creature)
        return [line]
    years = min(max(1, level), age - true_age)
    return [line] + ["  " + text for text in age_by(gd, creature, -years, "Restore Youth")]
