"""Descriptions for Wake of the Ravager's own spells (SPIN the spell + 1 in the Loader's copy of RESOURCE.GFF), the
spell review's (reports/spells-all-levels-review.md, 2026-12-17):

- SHARED: Shattered Lands' texts the mod mended when it put those spells right (spelltexts' MANUAL_TEXTS,
  SIZE_TEXTS and TEXTS) are the sequel's too, for the spells whose rules were ported to it (the spell fixes
  by name, the creature size rule, Cat's Grace's and Strength's dice by class, Water of Life's lending, Bestow
  Curse until Remove Curse): the sequel's own texts still described the rules before.
- OWN: the sequel's 8th- and 9th-level spells whose description was the bare name (the game's placeholder)
  or another spell's (Mass Charm had Charm Person's, Mind Blank the psionic mode's), as each works in the game
  (played 2026-12-17, playtest/logs/2026-12-17-ravager-stock-high-spells.md). In the game's form: the name in
  capitals, two spaces, at most about 186 letters (the USE box's 7 lines of about 26).

The spells still to be put right (Disjunction, Prismatic Wall and Sphere, Level Drain) and the 10th-level and
priest 8th- to 10th-level ones get theirs with their fixes."""

from typing import Dict, Tuple

from . import spelltexts

SKIP = "spell_texts"  # (ravager.resources_fixed's name for them, a SKIP's to leave them out)

# the sequel's spell: Shattered Lands' SPIN number (its spell + 1)
SHARED: Dict[int, int] = {
    2: 3,      # Charm Person (the size rule)
    23: 24,    # Strength (dice by class)
    28: 29,    # Flame Arrow (an arrow every 5 levels)
    30: 31,    # Hold Person, the wizard's (the size rule)
    42: 45,    # Fire Shield (half from fire and cold, +2 saves)
    46: 49,    # Minor Spell Turning (3 rounds a level)
    50: 52,    # Solid Fog (held fast)
    56: 57,    # Chaos (who may save)
    131: 83,   # Charm Person or Mammal (the size rule)
    136: 87,   # Hold Person, the priest's (the size rule)
    158: 105,  # Bestow Curse (-1, until Remove Curse)
    166: 109,  # Blood Flow (a save)
    175: 118,  # Free Action (held fast too)
    200: 134,  # Ironskin (a blow a caster level)
    208: 205,  # Blade Barrier
    214: 206,  # Wall of Thorns
    215: 210,  # Water of Life (the caster keeps 5)
}

OWN: Dict[int, str] = {
    93: "INCENDIARY CLOUD:  A cloud of burning smoke fills a wide area for 5 to 10 rounds. Each creature in it "
        "takes 1 to 4 pts of fire damage a round, half on a saving throw.",
    94: "MASS CHARM:  Every creature in the area that fails a saving throw at -2 changes its allegiance in "
        "combat and fights on the caster's side.",
    95: "MIND BLANK:  The creature touched is Mind Barred: 75% magic resistance against spells that affect "
        "the mind (charm, hold, fear and the like). Lasts until dispelled.",
    97: "OTILUKE'S TELEKINETIC SPHERE:  Traps one creature in a globe of force that it can neither move nor "
        "attack out of. A saving throw negates it. Lasts 2 rounds per level.",
    98: "OTTO'S IRRESISTIBLE DANCE:  The creature touched dances wildly: it cannot attack, move, cast spells "
        "or use psionics. No saving throw. Lasts 1 to 4 rounds plus 1 per level.",
    99: "POWER WORD, BLIND:  Blinds the creatures in a small area, which makes them easier to hit. No saving "
        "throw. Lasts until cured.",
    101: "SERTEN'S SPELL IMMUNITY:  The creature touched gains Spell Immunity, protection against hostile "
         "spells. Lasts 1 round per level.",
    103: "CRYSTAL BRITTLE:  Turns the armor or weapon of the creature touched to brittle crystal: an item that "
         "fails its saving throw is destroyed.",
    105: "METEOR SWARM:  Fiery meteors burst over a wide area: each creature in it takes 10 to 40 pts of fire "
         "damage, half on a saving throw.",
    108: "POWER WORD, KILL:  Strikes one creature for 28 pts of damage per level of the caster (280 at most), "
         "enough to slay all but the mightiest. No saving throw.",
    110: "TIME STOP:  Time stands still for all but the caster, who acts again at once for 1 to 3 rounds.",
}


def chunks() -> Dict[Tuple[str, int], bytes]:
    """The SPIN chunks, in the game's form (the text and CR LF)."""
    sl = {**spelltexts.TEXTS, **spelltexts.MANUAL_TEXTS, **spelltexts.SIZE_TEXTS}
    texts = {spell: sl[number] for spell, number in SHARED.items()}
    texts.update(OWN)
    return {("SPIN", spell + 1): text.encode("ascii") + b"\r\n" for spell, text in texts.items()}
