"""Fast-talking: a thief caught with a hand in someone's purse tries to talk the way out of a fight.

The Complete Thief's Handbook (PHBR2) p. 17: a proficiency check on Charisma, d20 at or under the score, a natural 20
always a failure, with Table 3's modifiers for the listener's Intelligence and Wisdom, cumulative. The book adds
them to the die; here they come off what the die needs, which is the same. A listener too dull to follow the talk
or too clever to be fooled can't be fast-talked at all (IMPERVIOUS). Talked round, the person starts no fight, but
keeps a hand on the purse, as after any failed pick (pickpocket.caught_key: the user's rule, 2026-12-25).

Beasts and mindless things have a sheet's plain 12s in both games, so theirs is the books' Intelligence of 4 or less, by name
(NO_TALK: the Dark Sun Monstrous Compendiums, the Monstrous Manual).
"""

import random
from typing import Callable, NamedTuple, Optional, Sequence, Tuple

from . import game, kits

# Table 3: the most a score may be, and what is added to the d20 (None: can't be fast-talked)
IMPERVIOUS = None
INTELLIGENCE = ((3, IMPERVIOUS), (5, -3), (8, -1), (12, 0), (15, 1), (17, 2), (18, 3), (19, 5))
WISDOM = ((3, -5), (5, -3), (8, -1), (12, 0), (15, 1), (17, 3), (18, 5))
INT, WIS, CHA = 3, 4, 5  # in a creature's abilities
DIE = 20
MOST = DIE - 1  # (a natural 20 always fails)

NO_TALK = frozenset((
    "animated statue", "aurumvorax", "air drake", "black mastyrial", "bulette", "dagolar slime", "dune reaper", "dust devil",
    "earth drake", "erdlu", "evard's tentacle", "fire drake", "fire eel", "giant skeleton", "giant snake", "insect swarm",
    "jaguar", "kank", "magma golem", "mastyrial", "mordenk's sword", "obsidian golem", "rampager", "sand howler",
    "screamer beetle", "silt horror", "red horror", "black horror", "razorwing", "silt spawn", "snappersaw", "soldier kank", "sundew", "tarrasque", "tyrian slime",
    "white jaguar", "wood golem", "zombie"))

# The kits (plus: easier). The Swashbuckler has charm and grace, Charisma 13 at least and Fast-talking among its
# recommended proficiencies (The Complete Thief's Handbook pp. 41-42); the Shadowblade deals in rumors and threats;
# people keep clear of a Poisoner, halflings excepted. Those three numbers are the mod's own. The two dwarves' are the books'
# reaction modifiers (The Complete Book of Dwarves, the Ghetto Fighter's and the Wayfinder's hindrances): -3 with
# whoever keeps the law, -2 with other dwarves. The Assassin, the Shinobi and the Military Scout talk like any other thief.
KITS = {kits.SWASHBUCKLER: 2, kits.SHADOWBLADE: 1}
GHETTO_LAW, WAYFINDER_DWARF, POISONER_OTHERS = -3, -2, -2
LAW = ("guard", "templar", "soldier", "warden")  # (in the name: those who keep the law)

EXCUSES = (  # what the thief says, and what comes of it when it is believed
    ("A beetle was crawling into your purse!", "{npc} looks for more beetles, and keeps a tight hold on the purse."),
    ("Your purse strings are loose. Anyone could rob you!", "{npc} knots them twice, and keeps a tight hold on the purse."),
    ("Sorry! I tripped.", "{npc} lets go, but keeps a tight hold on the purse."),
    ("You dropped this purse. I was giving it back!", "{npc} takes the purse, and keeps a tight hold on it."),
    ("Sorry! I took you for someone who owes me money.", "{npc} laughs, but keeps a tight hold on the purse."),
)
NOT_BELIEVED = "{npc} doesn't believe a word of it!"
SEEN_THROUGH = "{npc} sees through the lie at once!"


class Chance(NamedTuple):
    need: Optional[int]  # the d20 at or under this talks the thief out; None: the listener can't be fast-talked
    why: str
    follows: bool = True  # whether the listener can follow talk at all


class Talk(NamedTuple):
    out: bool  # no fight
    words: str  # after "Guard catches Dag's hand!" ("" when nothing is said)
    log: str


def modifier(table: Sequence[Tuple[int, Optional[int]]], score: int) -> Optional[int]:
    """What TABLE adds to the d20 for a listener's SCORE (IMPERVIOUS past its end)."""
    return next((more for most, more in table if score <= most), IMPERVIOUS)


def kit(kid: int, name: str, race: int) -> int:
    """What kit KID adds to its thief's fast-talking of the person NAME of RACE."""
    if kid == kits.GHETTO:
        return GHETTO_LAW if any(word in name.lower() for word in LAW) else 0
    if kid == kits.WAYFINDER:
        return WAYFINDER_DWARF if race == game.DWARF else 0
    if kid == kits.POISONER:
        return 0 if race == game.HALFLING else POISONER_OTHERS
    return KITS.get(kid, 0)


def chance(gd, member: int, who: int) -> Chance:
    """Party member MEMBER's chance to fast-talk creature WHO."""
    name = gd.creature_name(who)
    if name.lower() in NO_TALK:
        return Chance(None, f"{name} can't follow talk", False)
    abilities = gd.creature(who)[game.CREATURE_ABILITIES:]
    scores = [("INT", abilities[INT], modifier(INTELLIGENCE, abilities[INT])),
              ("WIS", abilities[WIS], modifier(WISDOM, abilities[WIS]))]
    for label, score, more in scores:
        if more is IMPERVIOUS:
            return Chance(None, f"{name}'s {label} is {score}", label != "INT" or score > INTELLIGENCE[0][0])
    charisma = gd.creature(member)[game.CREATURE_ABILITIES + CHA]
    sheet = gd.sheet(who)
    race = sheet[game.SHEET_RACE] if len(sheet) > game.SHEET_RACE else 0
    parts = [(f"{name}'s {label} {score}", -more) for label, score, more in scores]
    parts += [(kits.name(kid), kit(kid, name, race)) for kid in gd.kit_ids(member)]
    need = charisma + sum(more for _, more in parts)
    why = "".join(f", {what} {more:+d}" for what, more in parts if more)
    return Chance(max(0, min(MOST, need)), f"CHA {charisma}{why}")


def told(thief: str, npc: str, found: Chance, d20: int) -> str:
    """The log's line of a roll of D20 against the chance FOUND."""
    return (f"{thief} fast-talks {npc}: d20 = {d20}, needs {found.need} or less ({found.why}) -> "
            + ("talks their way out of it" if d20 <= found.need else "not believed"))


def talk(gd, member: int, who: int, roll: Callable[[], int] = lambda: random.randint(1, DIE),
         excuse: Callable[[Sequence], Tuple[str, str]] = random.choice) -> Talk:
    """MEMBER, caught at WHO's purse, tries to talk the way out."""
    npc, thief = gd.creature_name(who), gd.creature_name(member)
    found = chance(gd, member, who)
    if not found.follows:
        return Talk(False, "", f"{thief} can't fast-talk {npc} ({found.why})")
    said, believed = excuse(EXCUSES)
    if found.need is None:
        return Talk(False, f"'{said}' {SEEN_THROUGH}".format(npc=npc), f"{thief} can't fast-talk {npc} ({found.why}: too clever to be fooled)")
    d20 = roll()
    out = d20 <= found.need
    return Talk(out, f"'{said}' {believed if out else NOT_BELIEVED}".format(npc=npc), told(thief, npc, found, d20))
