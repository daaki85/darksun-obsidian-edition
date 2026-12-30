"""A creature's magic resistance as a spell meets it, in both games: the number the d100 is rolled against.

The games work it out for each spell (Shattered Lands' routine at 7A4A1h, the sequel's at 84AB5h): the
creature's sheet, Mind Bar's 75 against a mind-affecting spell, the mod's Amulet of Magic Resistance
(DSCLOG's AMULET_MR, DSCLOG2's site 45), then Lower Resistance's share off (LOWRES_SITE). The dice log's
line for the roll and the Look box both take it from here, so they can't tell two numbers (issue 1961).
"""

from typing import List, Optional, Tuple

from . import game, worldgear

NECK_SLOT = 8  # (an item's slot byte, worn at the neck)
MIND_BAR = 75
LOWER_RESISTANCE_SPELL = 64


def mind_barred(gd, target: int, spell: Optional[int]) -> bool:
    """Whether SPELL is a power that Mind Bar on combatant TARGET stops by itself (Domination's)."""
    return spell in game.DOMINATIONS and any(e.owner == target and e.id == game.MIND_BAR_EFFECT for e in gd.effects())


def against(gd, target: int, spell: Optional[int] = None, level: int = 0) -> Tuple[int, List[str]]:
    """Combatant TARGET's magic resistance (percent) against SPELL cast at LEVEL, and what changed it from
    its sheet's. SPELL None: any spell with no rule of its own here, what the Look box shows."""
    sheet = resistance = gd.magic_resistance(target) or 0
    how = []
    if gd.wears_type(gd.combatant_creature(target), game.MR_AMULET_TYPE, NECK_SLOT):
        resistance += worldgear.AMULET_PERCENT
        how.append(f"+{worldgear.AMULET_PERCENT} Amulet of Magic Resistance")
    on = {x.id for x in gd.effects() if x.owner == target}
    if mind_barred(gd, target, spell):  # (a power: the creature's own resistance doesn't meet it, an amulet's does)
        resistance += MIND_BAR - sheet
    elif spell is not None and game.MIND_BAR_EFFECT in on and gd.mind_affecting(spell):
        resistance += MIND_BAR
        how.append(f"+{MIND_BAR} Mind Bar")
    cast = level & 0xFF
    if gd.spells_manual():  # (LOWRES_SITE: 30 + the level off, the effect's or this cast's)
        taken = []
        if game.LOW_RESISTANCE_EFFECT in on and resistance:
            amount = gd.effect_amount(target, game.LOW_RESISTANCE_EFFECT) or 0
            taken.append((game.LOWER_RESISTANCE_BASE + amount, f"Lower Resistance on it, level {amount}"))
        if spell == LOWER_RESISTANCE_SPELL and resistance:
            taken.append((game.LOWER_RESISTANCE_BASE + cast, f"this Lower Resistance, level {cast}"))
        if taken:
            most, why = max(taken)
            resistance = max(resistance - most, 0)
            how.append(f"-{most} {why}")
    else:
        if game.LOW_RESISTANCE_EFFECT in on and resistance:
            resistance //= 2
            how.append("halved by Lower Resistance")
        if spell == LOWER_RESISTANCE_SPELL and resistance:  # (the game's own, 7A518h)
            resistance = max(resistance - game.LOWER_RESISTANCE_BASE - cast, 0)
            how.append(f"-{game.LOWER_RESISTANCE_BASE + cast} this Lower Resistance, level {cast}")
    return resistance, how
