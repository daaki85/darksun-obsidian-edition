"""A spell cast in a fight that did nothing to anyone, or left somebody out, said in the dice log: the games take the slot
and the turn, and show nothing.

Bless and Aid leave out those of the caster's side with an enemy near (the routine at 7B03Dh, Wake of the Ravager's 865A8h:
within BESIDE of their feet), as the books' "not already engaged in melee". A cone (Burning Hands, Cone of Cold; Color
Spray and Fear, whose work is an effect) may end short of everyone. The Loader sees neither test, so it looks at what the spell did: whether the effect is there, or
damage was rolled for the spell, by the time the next one's turn has begun (LONGEST seconds at most).
"""

import math
from typing import List, NamedTuple, Optional, Set

from . import game, rings, targeting

BLESS, AID = 69, 80  # (the sequel's: ravlog.RAV_TARGETING)
BESIDE = 28  # (sixteenths of a square between the two's feet)
CONE = 6  # (a spell record's +0Ch: its target a cone)
KIND_AT, EFFECT_AT = 0x0C, 0x19
SOONEST, LONGEST = 0.3, 8.0  # seconds after the cast to look at what it did: the next one's turn begun, or not


class Cast(NamedTuple):
    spell: int
    target: int
    at: float
    caster: int
    before: Set[int]  # (who had the spell's effect already)


def beside(gd, who: int, foes: List[int]) -> bool:
    """An enemy so near WHO that Bless and Aid leave WHO out."""
    x, y = targeting.feet(gd, who)
    return any(math.hypot(fx - x, fy - y) <= BESIDE for fx, fy in (targeting.feet(gd, foe) for foe in foes))


def burns(gd, spell: int) -> bool:
    """SPELL is a cone that rolls dice of damage for each one in it."""
    rule = gd.spell_damage(spell)
    return gd.spell_record(spell)[KIND_AT] == CONE and rule is not None and rule.sides > 1 and bool(rule.base_dice or rule.step_dice)


def is_cone(gd, spell: int) -> bool:
    """SPELL is a cone that hurts those in it, or leaves them an effect."""
    rec = gd.spell_record(spell)
    return burns(gd, spell) or (rec[KIND_AT] == CONE and rec[EFFECT_AT] not in (0, 0xFF))


def named(names: List[str]) -> str:
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


class Unreached:
    def __init__(self):
        self._cast: Optional[Cast] = None
        self._held: List[str] = []  # (Aid's "lasts" line, until it is known to have taken)

    def cast(self, gd, caster: Optional[int], spell: int, target: Optional[int], now: float) -> List[str]:
        """A spell cast; returns the lines of the one before it, if it still waited."""
        out = self.update(gd, now, force=True)
        rec = gd.spell_record(spell) if gd.in_combat() else b""
        if caster is not None and len(rec) >= game.SPELL_SIZE and (spell in (BLESS, AID) or is_cone(gd, spell)):
            effect = rec[EFFECT_AT]
            self._cast = Cast(spell, -1 if target is None else target, now, caster,
                              {e.owner for e in gd.effects() if e.id == effect})
        return out

    def rolled(self, spell: Optional[int]) -> None:
        """A die rolled for SPELL: a cone that reached somebody."""
        if self._cast is not None and spell == self._cast.spell and spell not in (BLESS, AID):
            self._cast = None

    def holds(self, spell: int, lines: List[str]) -> bool:
        """LINES, how long SPELL lasts, kept back till it is known to have taken."""
        if self._cast is None or self._cast.spell != AID or spell != AID:
            return False
        self._held += lines
        return True

    def update(self, gd, now: float, force: bool = False) -> List[str]:
        cast = self._cast
        if cast is None:
            return []
        if cast.spell == AID and self._took(gd, cast, cast.target):
            return self._over(self._held)
        cone = cast.spell not in (BLESS, AID)
        if cone and not burns(gd, cast.spell) and self._took_anyone(gd, cast):
            return self._over([])  # (seen now: a fight's end takes the effects off)
        if not gd.in_combat():
            # A spell on empty ground can end the fight, nobody near: a cone still says that it reached no one
            # (Codex, 2026-12-30: Color Spray took its slot with no line at all).
            if not cone:
                return self._over([])
            if now - cast.at < SOONEST:
                return []
        elif not force and now - cast.at < (SOONEST if gd.whose_turn() != cast.caster else LONGEST):
            return []
        name = gd.spell_name(cast.spell)
        if cone:
            return self._over([f"    {name} {'hurts' if burns(gd, cast.spell) else 'affects'} nobody"])
        left = self._left_out(gd, cast)
        if cast.spell == AID:
            return self._over([f"    {name} does nothing for {left[0]}: an enemy is too close"] if left else self._held)
        return self._over([f"    {name} leaves out {named(left)}: an enemy is too close"] if left else [])

    def _over(self, lines: List[str]) -> List[str]:
        self._cast, self._held = None, []
        return lines

    @staticmethod
    def _took(gd, cast: Cast, who: int) -> bool:
        effect = gd.spell_record(cast.spell)[EFFECT_AT]
        return who not in cast.before and any(e.owner == who and e.id == effect for e in gd.effects())

    @staticmethod
    def _took_anyone(gd, cast: Cast) -> bool:
        effect = gd.spell_record(cast.spell)[EFFECT_AT]
        return any(e.id == effect and e.owner not in cast.before for e in gd.effects())

    def _left_out(self, gd, cast: Cast) -> List[str]:
        """The names of those the spell passed over for an enemy near them."""
        enemies, everyone = rings.enemies(gd), gd.combatants()
        party = [who for who in everyone if who < game.PARTY_SIZE and gd.in_party(who)]
        if cast.spell == AID:
            asked = [cast.target] if cast.target in everyone else []
        else:
            asked = party if cast.caster in party else []  # (a foe's Bless: its own side's business)
        return [gd.combatant_name(who) for who in asked if who not in cast.before and not self._took(gd, cast, who)
                and beside(gd, who, party if who in enemies else enemies)]
