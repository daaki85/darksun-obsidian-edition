"""Descriptions for Wake of the Ravager's own spells (SPIN the spell + 1 in the Loader's copy of RESOURCE.GFF), the
spell review's (reports/spells-all-levels-review.md, 2026-12-17):

- SHARED: Shattered Lands' texts the mod mended when it put those spells right (spelltexts' MANUAL_TEXTS,
  SIZE_TEXTS and TEXTS) are the sequel's too, for the spells whose rules were ported to it (the spell fixes
  by name, the creature size rule, Cat's Grace's and Strength's dice by class, Water of Life's lending, Bestow
  Curse until Remove Curse): the sequel's own texts still described the rules before.
- OWN: the sequel's 8th- and 9th-level spells whose description was the bare name (the game's placeholder)
  or another spell's (Mass Charm had Charm Person's, Mind Blank the psionic mode's), as each works in the game
  (played 2026-12-17, playtest/logs/2026-12-17-ravager-stock-high-spells.md), and Prismatic Spray's with its rays
  (prismatic.py). In the game's form: the name in
  capitals, two spaces, at most about 186 letters (the USE box's 7 lines of about 26).

- FIXED: the sequel's own texts' slips (a misspelt name, "invisable", the priest's Conjure Greater Elementals
  calling the caster "the wizard").

Every one of the sequel's 8th- to 10th-level wizard spells has its text here, as it works since the review's fixes,
and the priests' 8th- to 10th-level ones the players can learn (Reverse Winds, Disruption, Insect Host: phase 2's
slots; Rift is the monsters' alone)."""

from typing import Dict, Tuple

from . import spelltexts

SKIP = "spell_texts"  # (ravager.resources_fixed's name for them, a SKIP's to leave them out)

# the sequel's spell: Shattered Lands' SPIN number (its spell + 1)
SHARED: Dict[int, int] = {
    2: 3,      # Charm Person (the size rule)
    8: 9,      # Magic Missile
    17: 18,    # Invisibility
    19: 20,    # Mirror Image
    23: 24,    # Strength (dice by class)
    28: 29,    # Flame Arrow (an arrow every 5 levels)
    30: 31,    # Hold Person, the wizard's (the size rule)
    42: 45,    # Fire Shield (half from fire and cold, +2 saves)
    46: 49,    # Minor Spell Turning (3 rounds a level)
    50: 52,    # Solid Fog (held fast)
    56: 57,    # Chaos (who may save)
    120: 75,   # Invisibility to Undead
    131: 83,   # Charm Person or Mammal (the size rule)
    136: 87,   # Hold Person, the priest's (the size rule)
    157: 104,  # Remove Curse (ends Curse's and Bestow Curse's)
    158: 105,  # Bestow Curse (-1, until Remove Curse)
    166: 109,  # Blood Flow (a save)
    175: 118,  # Free Action (held fast too)
    199: 133,  # Insect Plague (its record Shattered Lands' since ravager's insect_plague_damage: 1 a round, a save)
    200: 134,  # Ironskin (a blow a caster level)
    208: 205,  # Blade Barrier
    211: 204,  # Harm (no save)
    214: 206,  # Wall of Thorns
    215: 210,  # Water of Life (the caster keeps 5)
    247: 151,  # Body Weaponry (the arm a broadsword: DSCLOG2's KREEN_CLAWS and SIZE_DICE)
    241: 145,  # Animal Affinity (the claws cut: DSCLOG2's KREEN_CLAWS)
    251: 155,  # Flesh Armor (the power check's armour: DSCLOG2's FLESH_ROLL)
    260: 164,  # Ego Whip
    262: 166,  # Intellect Fortress
    267: 171,  # Synaptic Static (the contest)
    237: 141, 238: 142, 240: 144, 242: 146, 243: 147, 252: 156, 264: 168,  # Project Force to Mind Bar (psionicbook)
    134: 86,  # Flame Blade (5 to 8, 7 to 10 on undead: DSCLOG2's SPELL_BLADES)
    141: 90,  # Spiritual Hammer (its plus by level: DSCLOG2's SPELL_BLADES)
    119: 74,  # Entangle (10 rounds: the record's fix)
    257: 161,  # Psychic Crush (nothing on a save)
}

# The item box shows 7 lines of about 26 letters (a text of 186 at most, fewer with long words) and prints no "%"
# (played 2026-12-17: Mind Blank's "75%" showed as "75" and its last line fell off the box).
OWN: Dict[int, str] = {
    90: "PRISMATIC SPRAY:  A random ray strikes each creature in a cone. Rays do 20, 40 or 80 pts, slay, petrify, "
        "madden or banish. Blinds those under 8 Hit Dice.",
    93: "INCENDIARY CLOUD:  Burning smoke fills a wide area for 5 to 10 rounds. It burns for 1d2 a round "
        "per 2 caster levels (5d2 at most). A save halves it.",
    94: "MASS CHARM:  All in the area but the caster's side save at -2. Those who fail change sides and "
        "fight for the caster.",
    95: "MIND BLANK:  The creature touched is Mind Barred: spells on the mind (charm, hold, fear) fail "
        "three times in four. Lasts until dispelled.",  # (no "%": the game's box drops it; 7 lines at most)
    97: "OTILUKE'S TELEKINETIC SPHERE:  For 2 rounds per level one creature is trapped in a globe of force "
        "and can't move or attack. A save negates it.",
    98: "OTTO'S IRRESISTIBLE DANCE:  For 1d4 rounds +1 per level the creature touched dances and cannot attack, "
        "move, cast spells or use psionics. There is no save.",
    99: "POWER WORD, BLIND:  Blinds one creature until it is cured. A blind creature is easier to hit. "
        "There is no saving throw.",
    100: "PRISMATIC WALL:  A wall of seven colors stands where aimed. One crossing it saves against each "
         "color or is hurt, turned to stone or slain.",
    101: "SERTEN'S SPELL IMMUNITY:  The creature touched gains Spell Immunity, protection against hostile "
         "spells. Lasts 1 round per level.",
    103: "CRYSTAL BRITTLE:  Turns the armor or weapon of the creature touched to brittle crystal: an item that "
         "fails its saving throw is destroyed.",
    104: "LEVEL DRAIN:  The creature touched loses two levels. It has -4 to saves and is easier to hit. "
         "Kills a creature with only 1 level left.",
    109: "PRISMATIC SPHERE:  A barrier of seven colors rises where aimed. Foes caught in it may be "
         "turned to stone or slain. All in it take 10 to 80 pts a round.",
    105: "METEOR SWARM:  Four fiery meteors, each aimed separately. Each creature where one bursts takes 10 to 40 "
         "pts of fire damage, half on a saving throw.",
    107: "MORDENKAINEN'S DISJUNCTION:  Works as Dispel Magic over a wide area, on friend and foe. "
         "Higher levels end more spells.",
    108: "POWER WORD, KILL:  Does one creature 28 pts of damage per caster level, up to 280. There is no saving "
         "throw.",
    110: "TIME STOP:  Time stands still for all but the caster, who acts again at once for 1 to 3 rounds.",
    112: "MAGICAL PLAGUE:  A magical sickness spreads through the area: each creature in it that fails a "
         "saving throw cannot cast spells for 1 round per level.",
    113: "RIFT:  A rift to the Negative Plane: each undead creature in the area at once gains nine times its "
         "hit points.",
    114: "WALL OF ASH:  A long wall of gray ash rises where aimed. Creatures in it or crossing it must save against "
         "death at +6 or die. Those who save are unharmed.",
    # The priests' 8th to 10th (Dragon Kings' slots, the plan's phase 2; played 2026-12-17)
    231: "REVERSE WINDS:  Wild, shifting winds swirl over the area for 10 turns per level: every missile shot into, "
         "out of or within them is at -5 to hit.",
    232: "DISRUPTION:  A wave of magic sweeps the area: every foe it reaches can't cast spells for the rest of the "
         "fight, with no save. The caster's side is spared.",
    233: "INSECT HOST:  A swarm of stinging insects fills the area: each creature in it takes 5 pts of damage a "
         "round and cannot cast spells that round.",
}


# The sequel's own texts' slips (the spell review's): the spell's name as its record has it, the priest's
# Conjure Greater Elementals (each its element) not "the wizard", Anti-Magic Shell's spelling, Sand Spray's "or be are blinded".
FIXED: Dict[int, str] = {
    48: 'PSIONIC DAMPENER:  Allows the caster to disrupt the psionic activities of one individual. The target is unable to use psionics if they fail a saving throw.',
    130: 'CHANNEL STENCH:  A cone of noxious stench gags those in it who fail a saving throw: they cannot cast spells for 1 to 6 rounds.',
    151: 'HEAT EXHAUSTION:  The target is overcome by the heat, with no saving throw: -2 to its attacks and saving throws for 1 turn per caster level.',
    82: "CONTROL UNDEAD:  Up to 3 undead that fail a saving throw change sides and fight for the caster for "
        "3 to 12 rounds +1 per level.",
    83: "DELAYED BLAST FIREBALL:  Goes off at once, stronger than Fireball: 2 to 7 pts of fire damage per level of "
        "caster, 70 at most. A saving throw halves it.",
    160: "SAND SPRAY:  Anything sprayed by the slivers must make a saving throw or be blinded for 1 to 6 rounds, and lose "
         "1 to 10 hit points.",
    193: "CRUMBLE:  Dries out one undead creature: 1 to 6 pts of damage for every 3 levels of caster, 18 at most, with no saving throw.",
    186: "RETURN TO THE EARTH:  Turns one undead creature to dust after 3 rounds. A saving throw negates it.",
    84: "FINGER OF DEATH:  Kills one creature unless it saves against death. A save still costs it half of (2d8 + 1 per caster level) hit points.",
    68: 'ANTI-MAGIC SHELL:  Places an invisible barrier that is totally impervious to all magic, magic spell effects, and magic items within the shell.',
    74: "IMPROVED HASTE:  Doubles one creature's movement and attacks and adds 4 to its DEX for 1 round per level. It acts first each round. Slow ends.",
    217: 'CONJURE GREATER AIR ELEMENTAL:  The priest opens a gate to the elemental plane and summons a greater air elemental to fight for the caster in battle.',
    218: 'CONJURE GREATER FIRE ELEMENTAL:  The priest opens a gate to the elemental plane and summons a greater fire elemental to fight for the caster in battle.',
    219: 'CONJURE GREATER EARTH ELEMENTAL:  The priest opens a gate to the elemental plane and summons a greater earth elemental to fight for the caster in battle.',
    220: 'CONJURE GREATER WATER ELEMENTAL:  The priest opens a gate to the elemental plane and summons a greater water elemental to fight for the caster in battle.',
}

# The Turn Undead button's description (SPIN 1000, which the sequel lacks; ravager's turn_info patches): Shattered
# Lands' text without "May be used once per creature", which neither game keeps to.
TURN_UNDEAD_SPIN = 1000
TURN_UNDEAD = ("TURN UNDEAD:  Allows a priest to turn or destroy undead creatures. The higher the priest's level, "
               "the greater the effect.")


def chunks() -> Dict[Tuple[str, int], bytes]:
    """The SPIN chunks, in the game's form (the text and CR LF)."""
    sl = {**spelltexts.TEXTS, **spelltexts.MANUAL_TEXTS, **spelltexts.SIZE_TEXTS}
    texts = {spell: sl[number] for spell, number in SHARED.items()}
    texts.update(FIXED)
    texts.update(OWN)
    texts[TURN_UNDEAD_SPIN - 1] = TURN_UNDEAD
    return {("SPIN", spell + 1): text.encode("ascii") + b"\r\n" for spell, text in texts.items()}
