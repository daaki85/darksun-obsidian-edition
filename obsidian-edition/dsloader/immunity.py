"""Why a spell does nothing to the creature it is cast at, by the game's own rules: for the dice log,
which otherwise shows the cast and then nothing (no saving throw, no effect, no message).

Both games test a spell's target before any saving throw and drop the spell, silently, when the target
is immune. The Loader can't see that answer (a helper site there would cost the helpers' memory, which
has no room left), so the dice log asks the same questions of the same memory when the spell is cast
(the cast's event, KIND_CAST) and says what it finds. Only the tests that are sure are asked: not the
random ones (a thri-kreen dodging a missile, magic resistance, which has its own line), not the ones
whose answer depends on what the code doesn't show here (the sequel's tables of spells each monster
kind ignores), not the ones that keep an ally's spell off a foe (Bless, Haste: a choice, not an
immunity).

Shattered Lands (DSUN.EXE; its spell routines' segment at file 78BA0h): what a spell does to a
creature (78C19h) asks 7A085h, which asks the spell's own switch 7A897h (Hold Person and the like:
sizes.not_person; Hold Undead: 7BE20h, the undead, with the mod's hold_undead patch), then
Englobed (Minor Globe of Invulnerability) against spells of the 1st to 3rd level (7BD9Ch, the
wizards' and priests' spells below 8Ah) and Disintegrate (139); then 7A1BFh: Free Action or
Protection from Paralysis against a spell that paralyses or slows (the record's effect, +19h, 34 or
47), a mind-affecting spell (the record's +11h word, bits 26h) against WIS 19 and more (immune to its
level when it is at most WIS - 18: AD&D's high WIS; a power of level 0 in the game's table, as Graft
Weapon or Disintegrate, at 18 already, and named so in the line), an illusion (bit 8) against INT the same way,
the undead against mind-affecting spells, draining (the record's kinds, +1Ah, 100h) and poison (1),
a fire cleric of the 5th
level against fire (kinds 2), and Graft Weapon on one who has a grafted weapon already. Played in
DOSBox 2026-12-08 (logs/2026-12-08-spell-immunity-lines.md): each gives no saving throw. (7A1BFh's tests
through 5C0:20h, effect 5 Blink with the spells marked 4 among them, are not what they look like: a
blinking Templar was held, after a failed save, so they are left out.)

Wake of the Ravager: its own routine (8451Ah, DSCLOG2's HOLD_HD site 14 at its end) asks the same
in its numbers (the undead against damage as Shattered Lands does since the mod's undead_hurt): Absorbing Spells (92), Spell Invulnerability (55) against spells of a lower level than
the effect's amount (+9), Free Action (41) or Immune to Paralysis (48) against Paralyzed (69) or
Slowed (91), WIS and INT as Shattered Lands, the undead against mind-affecting spells, poison and
draining, and the spells marked 4 against the undead.
"""

from typing import NamedTuple, Optional, Tuple

from . import game


class Rules(NamedTuple):
    free_action: Tuple[int, ...]  # effects that keep holds and slows off
    held: Tuple[int, ...]  # the effects (a spell record's +19h) they keep off: Paralyzed, Slowed
    hold_undead: int  # Hold Undead's spell number (on the living: no effect)
    globe: Optional[int]  # Shattered Lands' Englobed (spells of the 1st to 3rd level), None none
    globe_most: int  # ... the most level it stops
    globe_below: int  # spells numbered below this are the wizards' and priests' (the globe's)
    disintegrate: Optional[int]  # stopped by the globe whatever its level
    invulnerable: Optional[int]  # the sequel's Spell Invulnerability (spells below its amount), None none
    absorbing: Optional[int]  # the sequel's Absorbing Spells (every spell below absorb_below), None none
    absorb_below: int
    blink_undead: bool  # the sequel: the spells marked 4 don't take on the undead
    fire_cleric: Optional[int]  # the class whose 5th level makes a creature immune to fire, None none
    graft: Optional[Tuple[int, int]]  # (Graft Weapon, Graft Weapon's effect): no second graft, None none
    level_table_from: Optional[int]  # spells from this one count as 3rd level for WIS and INT (7C82Eh), None none


SL = Rules(free_action=(21, 29), held=(34, 47), hold_undead=31, globe=26, globe_most=3, globe_below=0x8A,
           disintegrate=139, invulnerable=None, absorbing=None, absorb_below=0, blink_undead=False,
           fire_cleric=3, graft=(155, 49), level_table_from=0xAC)
RAV = Rules(free_action=(41, 48), held=(69, 91), hold_undead=31, globe=None, globe_most=0, globe_below=0,
            disintegrate=None, invulnerable=55, absorbing=92, absorb_below=0xEB, blink_undead=True,
            fire_cleric=None, graft=None, level_table_from=None)
RULES = SL  # (the sequel's while it is attached: ravlog.apply_layout)

MIND, ILLUSION, MARKED = 0x26, 0x08, 0x04  # the spell record's +11h word
UNDEAD_ONLY = 0x400  # ... and the mod's bit in it (the sequel's Control Undead and Return to the Earth: ravager's undead_only)
POISON, FIRE, DRAINING = 0x01, 0x02, 0x100  # its kinds, +1Ah
HIGH_SCORE = 18  # WIS (INT) above this: immune to mind spells (illusions) up to the excess's level
FIRE_LEVEL = 5
ORDINALS = {1: "1st", 2: "2nd", 3: "3rd"}


def _ordinal(n: int) -> str:
    return ORDINALS.get(n, f"{n}th")


def reason(gd, spell: int, target: int) -> Optional[str]:
    """Why SPELL, cast at combatant TARGET, can't take on it by the game's immunity tests ("has Free
    Action", "is undead: ..."), None when nothing says it can't (it may still save, or resist)."""
    r = RULES
    creature = gd.combatant_creature(target)
    if creature is None or spell < 0:  # (the sequel's go past 255, Id Insinuation 261: spell_record ends each table)
        return None
    rec, sheet = gd.spell_record(spell), gd.sheet(creature)
    if len(rec) < game.SPELL_SIZE or len(sheet) <= game.SHEET_RACE:
        return None
    flags, effect = rec[0x11] | rec[0x12] << 8, rec[0x19]
    kinds = rec[0x1A] | rec[0x1B] << 8
    undead = sheet[game.SHEET_RACE] == game.UNDEAD
    name = gd.spell_name(spell)
    if (spell == r.hold_undead or r.blink_undead and flags & UNDEAD_ONLY) and not undead:
        return "is not undead"
    mine = {x.id for x in gd.effects() if x.owner == target}
    level = gd.spell_level(spell)
    if r.globe is not None and r.globe in mine and (spell == r.disintegrate or 0 <= spell < r.globe_below and 1 <= level <= r.globe_most):
        return (f"is inside a Minor Globe of Invulnerability (it stops spells of the {_ordinal(r.globe_most)} "
                f"level or lower{', and Disintegrate' if spell != r.disintegrate else ''})")
    if r.absorbing is not None and r.absorbing in mine and spell < r.absorb_below:
        return f"is {game.EFFECT_NAMES.get(r.absorbing, 'absorbing spells')}"
    if r.invulnerable is not None and r.invulnerable in mine:
        most = gd.effect_amount(target, r.invulnerable)
        if most is not None and level < most:
            return (f"has {game.EFFECT_NAMES.get(r.invulnerable, 'Spell Invulnerability')} (spells under the "
                    f"{_ordinal(most)} level)")
    if effect in r.held:
        guard = next((e for e in r.free_action if e in mine), None)
        if guard is not None:
            return f"has {game.EFFECT_NAMES.get(guard, 'Free Action')}: can't be {game.EFFECT_NAMES.get(effect, 'held')}"
    counted = 3 if r.level_table_from is not None and spell >= r.level_table_from else level
    for bit, index, what in ((MIND, 4, "mind-affecting spells"), (ILLUSION, 3, "illusions")):
        score = _score(gd, creature, index)
        if flags & bit and counted <= score - HIGH_SCORE:
            if score - HIGH_SCORE < 1:  # (a power of level 0 in the game's table, at 18: named, #1146)
                return f"has {game.ABILITY_NAMES[index]} {score}: immune to {name}"
            return (f"has {game.ABILITY_NAMES[index]} {score}: immune to {what} of the "
                    f"{_ordinal(score - HIGH_SCORE)} level or lower")
    if undead:
        if flags & MIND:
            return f"is undead: immune to {name}"
        if kinds & DRAINING:
            return "is undead: immune to draining"
        if kinds & POISON:
            return "is undead: immune to poison"
        if r.blink_undead and flags & MARKED:
            return f"is undead: immune to {name}"
    if r.fire_cleric is not None and kinds & FIRE and gd.class_level(creature, r.fire_cleric) >= FIRE_LEVEL:
        return f"is a fire cleric of the {_ordinal(FIRE_LEVEL)} level or higher: immune to fire"
    if r.graft is not None and spell == r.graft[0] and r.graft[1] in mine:
        return "has a grafted weapon already"
    return None


def _score(gd, creature: int, index: int) -> int:
    rec = gd.creature(creature)
    return rec[game.CREATURE_ABILITIES + index] if len(rec) > game.CREATURE_ABILITIES + index else 0
