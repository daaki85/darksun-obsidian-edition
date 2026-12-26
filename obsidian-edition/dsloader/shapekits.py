"""The druid's Shapeshift: who changes from which level, how often in a day, and what each druid kit
makes of it. Rules alone: nothing here reads or writes a game.

A druid takes a beast's shape in a fight: wyvern at 7th level, mastyrial at 12th, fire drake at
17th (Wake of the Ravager's alone, where a druid gets that far), a Shapeshifter a jaguar from 2nd.
It keeps its hit points, THAC0 and saves and takes the beast's AC, movement and attacks. The
Player's Handbook (PDF p. 38) and The Complete Druid's Handbook (book p. 7) have three changes a day
and the healing. The Shapeshifter is that handbook's (book pp. 37-38), without its permanent beast.
What the other five kits make of it is the owner's (2026-12-26). A Grove Warden's AC and a Wild Fury's are the
helpers' own, as on the druid itself; what a kit gives to hit, damage and attacks they give a weapon only, so a beast's
is here (blows).

KIDS below are a sheet's kits that count, by number (kitpages.kit_ids): none for no kit, the rule
off, or a druid's kit asleep after a change of class. OUTDOORS is the Military Scout's and Wasteland
Seer's sky (game.GameData.outdoors: an outdoor map, or open ground in a city).
"""

from typing import Collection, Dict, NamedTuple, Optional, Tuple

from . import game, kitpages, kits

JAGUAR, WYVERN, MASTYRIAL, FIRE_DRAKE = "jaguar", "wyvern", "mastyrial", "fire drake"  # (beastforms' names)
FORMS = ((17, FIRE_DRAKE), (12, MASTYRIAL), (7, WYVERN))  # (the druid level each starts at, the highest first)
EVERY_FORM = (JAGUAR, *(name for _, name in FORMS))
SHAPESHIFTER_FIRST = 2  # (a Shapeshifter's jaguar)

# What a foe adds to its saving throw against a sting, by the beast: (the druid level it starts at, the bonus), the highest
# level first. None: the game's own save, as against a wild one's.
STING_SAVES: Dict[str, Tuple[Tuple[int, int], ...]] = {}
CHANGES = 3  # a day; changing back is not one
SHAPESHIFTER_CHANGES, WARDEN_CHANGES = 6, 2
SEER_CHANGES_OUT, SEER_CHANGES_IN = 4, 2  # (by the sky over the change being made)
RISKY_CHANGE = 4  # a Shapeshifter's changes from this one in a day on ask a save against spells

HEAL_DIE = 6  # (1d6 x 10% of the hit points lost)
HEAL_STEP, AVENGER_HEAL_STEP = 10, 5
LIFEBINDER_HEAL_MORE = 1  # (on the die: 20 to 70%)
LIFEBINDER_DAMAGE = -1  # (each of the beast's hits, which does 1 at least)


class Blows(NamedTuple):
    """What a kit makes of a beast's attacks."""
    name: str = ""
    to_hit: int = 0
    damage: int = 0  # each hit's
    halves: int = 0  # more attacks of the first kind, in halves a round


def blows(kids: Collection[int], wild: Optional[bool] = None) -> Blows:
    """A Wilderness Avenger's 1 to hit and damage, a Wild Fury's Wild Fighting (WILD whether its check passed, None when it
    doesn't fight wild), a Lifebinder's 1 less damage."""
    if kits.AVENGER in kids:
        return Blows(kits.name(kits.AVENGER), kits.extra(kits.AVENGER), kits.extra(kits.AVENGER))
    if wild is not None:
        return Blows("Wild Fighting", kits.WILD_TO_HIT_MOD, *((kits.WILD_DAMAGE, kits.WILD_HALVES) if wild else ()))
    if kits.LIFEBINDER in kids:
        return Blows(kits.name(kits.LIFEBINDER), 0, LIFEBINDER_DAMAGE)
    return Blows()


def druid_level(sheet: bytes) -> int:
    """The druid level a sheet changes shape by, 0 for none: that of its druid class, if the class counts
    (kitpages.kit_awake: a human's earlier class does once the class it has now is of a higher level)."""
    for place in range(3):
        if kitpages.CREATION_CLASS.get(sheet[game.SHEET_CLASSES + place]) == 2:
            human = sheet[game.SHEET_RACE] == game.HUMAN
            return sheet[game.SHEET_LEVELS + place] if not human or kitpages.kit_awake(sheet, place) else 0
    return 0


def form(level: int, kids: Collection[int], wake: bool, shown: Collection[str] = EVERY_FORM) -> Optional[str]:
    """The beast a druid of LEVEL becomes, or None: the highest its level has, the fire drake in WAKE alone. Of those not
    SHOWN (beastforms.shown) the jaguar has the place."""
    first = SHAPESHIFTER_FIRST if kits.SHAPESHIFTER in kids else min(first for first, _ in FORMS)
    for at, name in FORMS:
        if level >= at and name in shown and (wake or name != FIRE_DRAKE):
            return name
    return JAGUAR if level >= first and JAGUAR in shown else None


def sting_save(name: str, level: int) -> int:
    """What a foe adds to its save against the sting of a druid of LEVEL as the beast NAME (STING_SAVES)."""
    return next((bonus for least, bonus in STING_SAVES.get(name, ()) if level >= least), 0)


def changes_a_day(kids: Collection[int], outdoors: bool) -> int:
    """How many changes the day has room for, asked as one is about to be made: a Shapeshifter's 6, a
    Grove Warden's 2, a Wasteland Seer's 4 under the open sky and 2 under a roof, any other druid's 3."""
    if kits.SHAPESHIFTER in kids:
        return SHAPESHIFTER_CHANGES
    if kits.GROVE_WARDEN in kids:
        return WARDEN_CHANGES
    if kits.WASTE_SEER in kids:
        return SEER_CHANGES_OUT if outdoors else SEER_CHANGES_IN
    return CHANGES


def may_change(kids: Collection[int], outdoors: bool) -> bool:
    """Whether a druid may change shape here at all: a Grove Warden not under a roof."""
    return outdoors or kits.GROVE_WARDEN not in kids


def free_change(kids: Collection[int]) -> bool:
    """Whether changing, or changing back, leaves the druid its turn (a Shapeshifter's, one of the two a
    round at most); any other druid's takes the whole turn."""
    return kits.SHAPESHIFTER in kids


def sticks(kids: Collection[int], change: int, roll: int, save: int, failures: int) -> bool:
    """Whether the day's CHANGE (1 the first) leaves a Shapeshifter in the beast's shape until the fight
    ends: from the 4th on, a d20 ROLL under its SAVE against spells, at -1 for each of the day's earlier
    FAILURES (the handbook's, book p. 38)."""
    return kits.SHAPESHIFTER in kids and change >= RISKY_CHANGE and roll - failures < save


def heal_percent(kids: Collection[int], roll: int) -> int:
    """The share of the hit points lost that a change, or a change back, heals for a ROLL of HEAL_DIE:
    10% a pip; a Lifebinder's a pip more, a Wilderness Avenger's 5% a pip."""
    if kits.LIFEBINDER in kids:
        roll += LIFEBINDER_HEAL_MORE
    return roll * (AVENGER_HEAL_STEP if kits.AVENGER in kids else HEAL_STEP)


def healed(kids: Collection[int], roll: int, hp: int, most: int) -> int:
    """The hit points a change heals a druid at HP of MOST (heal_percent, rounded down)."""
    return max(0, most - hp) * heal_percent(kids, roll) // 100
