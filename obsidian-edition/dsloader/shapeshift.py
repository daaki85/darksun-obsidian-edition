"""The druid's Shapeshift: who changes from which level, how often in a day, and what each druid kit
makes of it. Rules alone, as both helpers and the dice log are to follow them; nothing here reads
or writes a game.

A druid takes a beast's shape in a fight: wyvern at 7th level, mastyrial at 12th, fire drake at
17th (Wake of the Ravager's alone, where a druid gets that far), a Shapeshifter a jaguar from 2nd.
It keeps its hit points, THAC0 and saves and takes the beast's AC, movement and attacks. The
Player's Handbook (PDF p. 38) and The Complete Druid's Handbook (book p. 7) have three changes a day
and the healing. The Shapeshifter is that handbook's (book pp. 37-38), without its permanent beast.
What the other five kits make of it is the owner's (2026-12-26).

KIDS below are a sheet's kits that count, by number (kitpages.kit_ids): none for no kit, the rule
off, or a druid's kit asleep after a change of class. OUTDOORS is the Military Scout's and Wasteland
Seer's sky (game.GameData.outdoors: an outdoor map, or open ground in a city).
"""

from typing import Collection, Optional

from . import game, kitpages, kits

JAGUAR, WYVERN, MASTYRIAL, FIRE_DRAKE = "jaguar", "wyvern", "mastyrial", "fire drake"  # (beastforms' names)
FORMS = ((17, FIRE_DRAKE), (12, MASTYRIAL), (7, WYVERN))  # (the druid level each starts at, the highest first)
SHAPESHIFTER_FIRST = 2  # (a Shapeshifter's jaguar)

CHANGES = 3  # a day; changing back is not one
SHAPESHIFTER_CHANGES, WARDEN_CHANGES = 6, 2
SEER_CHANGES_OUT, SEER_CHANGES_IN = 4, 2  # (by the sky over the change being made)
RISKY_CHANGE = 4  # a Shapeshifter's changes from this one in a day on ask a save against spells

HEAL_DIE = 6  # (1d6 x 10% of the hit points lost)
HEAL_STEP, AVENGER_HEAL_STEP = 10, 5
LIFEBINDER_HEAL_MORE = 1  # (on the die: 20 to 70%)
LIFEBINDER_DAMAGE = -1


def druid_level(sheet: bytes) -> int:
    """The druid level a sheet changes shape by, 0 for none: that of its druid class, if the class counts
    (kitpages.kit_awake: a human's earlier class does once the class it has now is of a higher level)."""
    for place in range(3):
        if kitpages.CREATION_CLASS.get(sheet[game.SHEET_CLASSES + place]) == 2:
            human = sheet[game.SHEET_RACE] == game.HUMAN
            return sheet[game.SHEET_LEVELS + place] if not human or kitpages.kit_awake(sheet, place) else 0
    return 0


def form(level: int, kids: Collection[int] = ()) -> Optional[str]:
    """The beast a druid of LEVEL becomes, or None: the highest its level has."""
    for first, name in FORMS:
        if level >= first:
            return name
    return JAGUAR if kits.SHAPESHIFTER in kids and level >= SHAPESHIFTER_FIRST else None


def changes_a_day(kids: Collection[int], outdoors: bool) -> int:
    """How many changes the day has room for, asked as one is about to be made: a Shapeshifter's 6; a
    Grove Warden's 2, none under a roof; a Wasteland Seer's 4 under the open sky, 2 under a roof;
    any other druid's 3."""
    if kits.SHAPESHIFTER in kids:
        return SHAPESHIFTER_CHANGES
    if kits.GROVE_WARDEN in kids:
        return WARDEN_CHANGES if outdoors else 0
    if kits.WASTE_SEER in kids:
        return SEER_CHANGES_OUT if outdoors else SEER_CHANGES_IN
    return CHANGES


def may_change(kids: Collection[int], made: int, outdoors: bool) -> bool:
    """Whether a druid that has MADE that many changes today may make another here."""
    return made < changes_a_day(kids, outdoors)


def free_change(kids: Collection[int]) -> bool:
    """Whether changing, or changing back, leaves the druid its turn (a Shapeshifter's, one of the two a
    round at most); any other druid's takes the whole turn."""
    return kits.SHAPESHIFTER in kids


def needs_save(kids: Collection[int], change: int) -> bool:
    """Whether the day's CHANGE (1 the first) asks a save against spells, failed the beast's shape
    kept until the fight ends: a Shapeshifter's from the 4th on."""
    return kits.SHAPESHIFTER in kids and change >= RISKY_CHANGE


def heal_percent(kids: Collection[int], roll: int) -> int:
    """The share of the hit points lost that a change, or a change back, heals for a ROLL of HEAL_DIE:
    10% a pip; a Lifebinder's a pip more, a Wilderness Avenger's 5% a pip."""
    if kits.LIFEBINDER in kids:
        roll += LIFEBINDER_HEAL_MORE
    return roll * (AVENGER_HEAL_STEP if kits.AVENGER in kids else HEAL_STEP)


def healed(kids: Collection[int], roll: int, hp: int, most: int) -> int:
    """The hit points a change heals a druid at HP of MOST (heal_percent, rounded down)."""
    return max(0, most - hp) * heal_percent(kids, roll) // 100


def to_hit(kids: Collection[int], wild: bool = False) -> int:
    """Added to hit with the beast's attacks: a Wilderness Avenger's 1, a Wild Fury's -3 fighting WILD
    (its check passed or not)."""
    return sum(kits.extra(kid) for kid in kids if kid == kits.AVENGER) + (
        kits.WILD_TO_HIT_MOD if wild and kits.WILD_FURY in kids else 0)


def damage(kids: Collection[int], wild_passed: bool = False) -> int:
    """Added to each of the beast's hits: a Wilderness Avenger's 1, a Lifebinder's -1, a Wild Fury's 3
    with its check passed. (hit_damage keeps a hit at 1 or more.)"""
    return sum(kits.extra(kid) for kid in kids if kid == kits.AVENGER) + (
        LIFEBINDER_DAMAGE if kits.LIFEBINDER in kids else 0) + (
        kits.WILD_DAMAGE if wild_passed and kits.WILD_FURY in kids else 0)


def hit_damage(kids: Collection[int], rolled: int, wild_passed: bool = False) -> int:
    """What a hit that ROLLED that much does, at least 1."""
    return max(1, rolled + damage(kids, wild_passed))


def ac(form_ac: int, kids: Collection[int], level: int, wild: bool = False) -> int:
    """The AC of a druid of LEVEL in the shape of a beast of FORM_AC: a Grove Warden's bonus (kits.ac: 1
    better for every 3 druid levels), a Wild Fury fighting WILD 3 worse (kits.wild_ac: no worse than 10)."""
    if kits.GROVE_WARDEN in kids:
        form_ac += kits.ac(kits.GROVE_WARDEN, False, level)
    return kits.wild_ac(form_ac) if wild and kits.WILD_FURY in kids else form_ac
