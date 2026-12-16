"""The Calendar of Tyr: the game's clock as an Athasian date, and each character's birthday.

Athas's year is 375 days (the Dark Sun boxed set, 1991): three seasons of 125 days, the first day
highest sun. Years are named, not numbered: a king's age of 77 years, each year a pair of names from
two cycles, the endlean (11 names) and the seofean (7), so year n of a king's age is
ENDLEAN[(n-1) % 11]'s SEOFEAN[(n-1) % 7] ("the Year of Priest's Defiance"). The months and festivals
are the merchants' calendar of Nibenay (The Ivory Triangle, TSR 1993, the Nibenay book's "The Calendar
of Nibenay"): twelve months of 30 days, and three festivals of 5 days between the seasons.

Shattered Lands opens on 15 Macro of the Year of Priest's Defiance (the 190th king's age, its 26th
year: the year Kalak died, the Free Year 1), Wake of the Ravager on 15 Octavus a year later (Wind's
Reverence): midway through a season each, a festival 16 days ahead (Daaki's pick, 2026-12-16; neither
game names a date). The clock's 0 is 08:00 of that first day (game.CLOCK_START); a day begins at
midnight.

The days kept (festival): the three festivals' five days each, and the boxed set's highest sun (the
year's first day) and lowest sun (its middle, day 188).

A character's birthday is a day of the year worked out from its name and race (birthday: a 16-bit
hash the helpers can work out alike for the creation screen's BORN line, DSCLOG's and DSCLOG2's
CR_BORN), so it is the same each time and needs no room in the save. It ages a year each time the
clock passes that day (aging.birthdays_passed).
"""

from typing import Optional, Tuple

from . import game

DAY = 24 * 60 * 60
YEAR_DAYS = 375
YEAR = YEAR_DAYS * DAY
KING_AGE = 77
ENDLEAN = ("Ral", "Friend", "Desert", "Priest", "Wind", "Dragon", "Mountain", "King", "Silt", "Enemy", "Guthay")
SEOFEAN = ("Fury", "Contemplation", "Vengeance", "Slumber", "Defiance", "Reverence", "Agitation")
# (name, first day of the year, days): the months, and the festivals between the seasons
MONTHS = (("Dominary", 1, 30), ("Sedulous", 31, 30), ("Fortuary", 61, 30), ("Macro", 91, 30),
          ("Dessalia", 121, 5),
          ("Fifthover", 126, 30), ("Hexameron", 156, 30), ("Morrow", 186, 30), ("Octavus", 216, 30),
          ("Assalia", 246, 5),
          ("Thaumast", 251, 30), ("Anabasis", 281, 30), ("Hoard", 311, 30), ("Flagstaad", 341, 30),
          ("Zenalia", 371, 5))
FESTIVALS = ("Dessalia", "Assalia", "Zenalia")
KING = 190  # (the king's age both games open in)
START_YEAR = {False: 26, True: 27}  # (its year at the clock's 0: Shattered Lands, Wake of the Ravager)
START_DAY = {False: 105, True: 230}  # (the year's day at the clock's 0: 15 Macro, 15 Octavus)
HIGHEST_SUN, LOWEST_SUN = 1, 188  # (the boxed set's: the year's first day, and its middle)
# the birthday's hash (the helpers' CR_BORN: 16-bit arithmetic)
BIRTH_SEED, BIRTH_MUL, BIRTH_ADD, NAME_MOST = 0x5459, 25173, 13849, 15


def year_name(n: int) -> str:
    """ "Priest's Defiance": year N of a king's age (any whole number: a year before 1 is the
    king's age before's, a year past 77 the next's)."""
    i = (n - 1) % KING_AGE
    return f"{ENDLEAN[i % len(ENDLEAN)]}'s {SEOFEAN[i % len(SEOFEAN)]}"


def day_name(day: int) -> str:
    """ "9 Hoard": the year's day DAY (1 to 375)."""
    for name, first, days in MONTHS:
        if first <= day < first + days:
            return f"{day - first + 1} {name}"
    raise ValueError(f"no day {day} in a year of {YEAR_DAYS}")


ORDINALS = ("first", "second", "third", "fourth", "fifth")


def festival(day: int) -> Optional[str]:
    """The festival the year's day DAY (1 to 375) keeps: "Highest Sun", "Lowest Sun", one of FESTIVALS
    (its five days each), or None on an everyday day."""
    if day == HIGHEST_SUN:
        return "Highest Sun"
    if day == LOWEST_SUN:
        return "Lowest Sun"
    for name, first, days in MONTHS:
        if name in FESTIVALS and first <= day < first + days:
            return name
    return None


def today_name(day: int) -> str:
    """The year's day DAY as the date shows it: "Highest Sun" and "Lowest Sun" by name, any other day
    as day_name ("3 Dessalia", "9 Hoard")."""
    kept = festival(day)
    return kept if kept in ("Highest Sun", "Lowest Sun") else day_name(day)


def festival_line(clock: Optional[int], sequel: bool = False) -> Optional[str]:
    """ "Today is 1 Dessalia, the first day of the festival." for the day of game clock CLOCK, if it
    keeps a festival (festival), else None."""
    if clock is None:
        return None
    year, day = date_of(clock, sequel)
    kept = festival(day)
    if kept is None:
        return None
    if kept == "Highest Sun":
        return f"Today is Highest Sun, the first day of the Year of {year_name(year)}."
    if kept == "Lowest Sun":
        return f"Today is Lowest Sun, the middle of the Year of {year_name(year)}."
    first = next(start for name, start, _ in MONTHS if name == kept)
    return f"Today is {day_name(day)}, the {ORDINALS[day - first]} day of the festival."


def day_count(clock: int) -> int:
    """The game's days begun by game clock CLOCK (0 on the opening day): a day's number, whatever the
    game, to tell one day from the next."""
    return (max(0, clock) + game.CLOCK_START) // DAY


def date_of(clock: int, sequel: bool = False) -> Tuple[int, int]:
    """(year of the king's age, day of the year 1-375) at game clock CLOCK."""
    days = (max(0, clock) + game.CLOCK_START) // DAY + START_DAY[sequel] - 1
    return START_YEAR[sequel] + days // YEAR_DAYS, days % YEAR_DAYS + 1


def date_text(clock: Optional[int], sequel: bool = False) -> str:
    """ "9 Hoard, Priest's Defiance", or "" with no clock."""
    if clock is None:
        return ""
    year, day = date_of(clock, sequel)
    return f"{today_name(day)}, {year_name(year)}"


def birthday(name: str, race: int) -> int:
    """The day of the year (1-375) a character named NAME of race RACE was born on: its name's bytes
    (cp437, the first NAME_MOST) hashed from the race (h = h * 31 + byte, from BIRTH_SEED + race * 257),
    then h = h * BIRTH_MUL + BIRTH_ADD; all 16-bit. The helpers' CR_BORN works it out alike."""
    h = (BIRTH_SEED + race * 257) & 0xFFFF
    for byte in name.encode("cp437", "replace")[:NAME_MOST]:
        if not byte:
            break
        h = (h * 31 + byte) & 0xFFFF
    h = (h * BIRTH_MUL + BIRTH_ADD) & 0xFFFF
    return h % YEAR_DAYS + 1


def birthday_clock(day: int, sequel: bool = False) -> int:
    """The first clock (more than 0) at which a character born on DAY turns a year older: the
    midnight beginning that day, in the year the game opens if that day is still to come, else in
    the next (for one born on the opening day itself too: the clock's 0 is that day's morning).
    Each year after, YEAR later."""
    at = (day - START_DAY[sequel]) * DAY - game.CLOCK_START
    return at if at > 0 else at + YEAR


def birthdays_passed(day: int, clock: Optional[int], sequel: bool = False) -> int:
    """How many birthdays a character born on DAY has had by game clock CLOCK (from the clock's 0)."""
    if clock is None or clock <= 0:
        return 0
    first = birthday_clock(day, sequel)
    return 0 if clock < first else (clock - first) // YEAR + 1


def born_year(day: int, age: int, clock: Optional[int], sequel: bool = False) -> int:
    """The year of the king's age a character born on DAY, AGE now (at CLOCK), was born in: the year
    now less its age, a year more if its birthday hasn't come yet this year."""
    year, today = date_of(clock or 0, sequel)
    return year - age - (0 if day <= today else 1)


def born_text(name: str, race: int, age: Optional[int], clock: Optional[int], sequel: bool = False
              ) -> Optional[Tuple[str, str]]:
    """("9 Hoard", "Friend's Defiance") for the character's birthday and the year it was born, or
    None without an age."""
    if age is None or not name:
        return None
    day = birthday(name, race)
    return day_name(day), year_name(born_year(day, age, clock, sequel))
