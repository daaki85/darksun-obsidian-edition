"""Descriptions the game reads from RESOURCE.GFF (SPIN chunks) for what the mod adds: the new
spells' (SPIN the spell's number + 1, as the game's own: 197-202 the wizard spells', 203-212 the
6th-level priest spells') and, in Turn Undead's box (SPIN 1000),
the purse's and the spell arrows' (1001-1005: DSCLOG's PROBE_CHUNK_ID asks for 999 + TU_INFO in
1000's place), and Slay Living's (137) put right; with the spells as the manual has them
(MANUAL_TEXTS), those whose game text no longer says what they do (Fire Shield's, Strength's, Ironskin's...) and Cat's Grace's as they then work; with the creature size rule (SIZE_TEXTS), Hold and Charm Person's. They were DSCLOG's own text once; in the Loader's copy of RESOURCE.GFF they take
no room in DSCLOG. Each is under 195 bytes (the box reads it into 200, from its 5th byte)."""

from typing import Dict, Tuple

TU_SPIN = 1000  # Turn Undead's description (DSCLOG's TU_SPIN)
PICK_SPIN = TU_SPIN + 1  # the purse's (TU_INFO_PICK 2), then the four spell arrows' (3-6)

TEXTS: Dict[int, str] = {
    9: "MAGIC MISSILE:  Fires 1 missile at 1st level and 1 more every 2 levels, up to 5. "
       "Each does 2 to 5 pts of damage unless blocked by Shield.",
    18: "INVISIBILITY:  Foes who can't see the target suffer -4 to hit it. The spell ends "
        "when the target attacks or casts a spell at an enemy.",
    20: "MIRROR IMAGE:  Creates 1 to 4 images of the caster, plus 1 for every 3 caster levels. "
        "An attack may strike an image instead.",
    75: "INVISIBILITY TO UNDEAD:  Hides one creature from undead until it attacks or casts "
        "a spell at an enemy.",
    155: "FLESH ARMOR:  The skin hardens to AC 10 minus the user's psionicist level. Without such levels "
         "the power check picks AC 9 to 2. The higher a roll that works, the better.",
    164: "EGO WHIP:  The victim can't attack or cast harmful spells for 1 to 4 rounds.",
    166: "INTELLECT FORTRESS:  Helps the psionicist and party members within 1 square resist "
         "psionic attacks. The psionicist pays the PSP cost.",
    197: "CAT'S GRACE:  Raises the target's dexterity by 1 to 6 pts. Maximum dexterity is 24.",
    # (seven lines fill the box: an eighth spills over its bottom edge)
    # (Body Weaponry's or Animal Affinity's dice: "a psionic power's")
    198: "ERDLU CLAW:  Erdlu talons: unarmed attacks (not a thri-kreen's bite) do 1d6+1 (or +1 to a psionic "
         "power's dice), +1 to hit, as a +1 weapon. Lasts 5 rounds per level.",
    199: "FOGBOLT:  A bolt of fog clings to one creature: -3 to hit and Armor Class 2 worse for "
         "2 to 8 rounds. A saving throw negates it.",
    200: "REFLECTED IMAGE:  An image of the caster moves with it: an attack may strike the "
         "image instead, which then vanishes. Mirror Image takes its place.",
    201: "SPOOK:  One creature flees in fear for 3 rounds. Its saving throw is 1 worse for each "
         "2 caster levels (up to 6). Undead are not affected.",
    202: "FRIENDS:  The caster's charisma rises by 2d4 (to 25 at most) for 1d4 rounds and 1 "
         "per level.",
    # Slay Living's own text says 3 to 17 (the book's 2d8+1): the game does half of 4d8
    137: "SLAY LIVING:  Kills one target. If the target makes its save it suffers 2 to 16 pts of "
         "damage.",
    203: "HEAL:  Cures all damage, disease and blindness of one target.",
    204: "HARM:  Leaves one target with only 1 to 4 hit points. No saving throw.",
    205: "BLADE BARRIER:  Creates a wall of whirling blades. Inflicts 8 to 64 pts of damage on "
         "creatures in or passing through it, unless they save.",
    206: "WALL OF THORNS:  Creates a wall of thorns. Inflicts 8 pts plus the target's AC in damage "
         "on creatures in or passing through it.",
    207: "SUNSTROKE:  Paralyzes one target for 2 rounds per level of caster unless it saves, "
         "burning it for 1 to 4 pts of fire damage each round.",
    208: "FIRE SEEDS:  Inflicts 8 to 64 pts of fire damage on creatures within its area of effect. "
         "A successful save halves the damage.",
    209: "HEARTSEEKER:  Slays one target unless it saves versus death. If it saves, it suffers "
         "2 to 16 pts of damage.",
    210: "WATER OF LIFE:  Heals a target's wounds by passing them to the caster, who keeps at "
         "least 5 hit points.",
    211: "WHIRLWIND:  Inflicts 2 to 16 pts of damage a round on creatures in it, half on a save; "
         "those failing lose a turn. Lasts 1 round per level. Blocks missiles.",
    212: "RESTORE YOUTH:  Takes back 1 year of magical aging per level of caster, never below "
         "the target's true age. The target must survive a system shock.",
    PICK_SPIN: "PICK POCKETS:  The next person clicked on has their pockets tried by this thief. "
               "If it fails, the thief tries to slip away unseen. Not in a fight.",
    # (the arrows' too: seven lines fill the box)
    PICK_SPIN + 2: "CHILL ARROWS:  Weaves Chill Touch into an arrow for a 1st-level slot; it casts it on a hit, "
                   "a save stops it. 24 a stack; they last until shot. Not in a fight.",
    PICK_SPIN + 3: "SHOCKING ARROWS:  Weaves Shocking Grasp into an arrow for a 1st-level slot; it casts it on a "
                   "hit, no save. 24 a stack; they last until shot. Not in a fight.",
    PICK_SPIN + 4: "VAMPIRIC ARROWS:  Weaves Vampiric Touch into an arrow for a 3rd-level slot; it casts it on a "
                   "hit, no save. 24 a stack; they last until shot. Not in a fight.",
    PICK_SPIN + 5: "SHAPESHIFT:  The druid takes a beast's shape for the fight, healing some wounds. It uses up the "
                   "turn, but not a Shapeshifter's. A spell's weapon is lost.",
    PICK_SPIN + 6: "OWN SHAPE:  The druid takes its own shape again, healing some wounds. It uses up the turn, but "
                   "not a Shapeshifter's.",
}


# With "Spells and psionics as the manual describes them" (gamepatch.SPELLS_MANUAL): Fire Shield's +2 on
# saves (DSCLOG's FSHIELD_SITE; the half damage and the returned blow are the game's), Cat's Grace's
# dice by class (STRENGTH_SITE)
MANUAL_TEXTS: Dict[int, str] = {
    # (seven lines fill the box: seen in the game, 2026-11-09)
    45: "FIRE SHIELD:  Attackers who hit the caster in melee take the same damage. The caster takes "
        "half damage from fire and cold spells and saves against them at +2.",
    197: "CAT'S GRACE:  Raises the target's dexterity: rogues 1 to 8 pts, warriors, wizards and "
         "psionicists 1 to 6, priests 1 to 4. Maximum dexterity is 24.",
    # the game's texts that no longer say what the spells do (2026-11-10: the rest already said what
    # the manual has, which the game's code didn't do: Stinking Cloud, Hold Undead, Minute Meteors...)
    24: "STRENGTH:  Raises the target's strength: warriors 1 to 8 pts, priests, rogues and "
        "psionicists 1 to 6, wizards 1 to 4. Maximum strength is 24.",
    134: "IRONSKIN:  The recipient's skin stops one blow of a weapon, fang, claw or hurled "
         "projectile for each level of the caster. Magic attacks have normal effects.",
    118: "FREE ACTION:  Frees the recipient from slow, hold person and paralysis, and from being "
         "held fast by web, solid fog, quicksand, entangle or grease.",
    52: "SOLID FOG:  A thick fog holds creatures caught in it fast for 1 to 3 rounds plus 1 per "
        "level of caster.",
    49: "MINOR SPELL TURNING:  For 3 rounds per level of caster, 1st, 2nd and 3rd level spells "
        "directed at the caster reflect back and affect the casting opponent.",
    # (the game's curse: -1 to hit; it lasts until Remove Curse ends it, with the manual's spells:
    # bestow_curse_until_removed, remove_curse_ends_curse, dispel_skips_curse, bless_keeps_curse)
    105: "BESTOW CURSE:  A -1 penalty to attacks on one creature unless it saves. It lasts until "
         "remove curse ends it: dispel magic does not.",
    104: "REMOVE CURSE:  Ends a curse on one creature, a curse or bestow curse spell's: the only "
         "spell that does.",
    109: "BLOOD FLOW:  Heals 2 to 12 pts of damage. If used to injure, the target is stunned for "
         "up to 4 rounds unless it saves.",
    57: "CHAOS:  Affects 1 to 4 creatures plus 1 per caster level: only warriors and the very "
        "clever or dull may save. They stand confused, go berserk or flee.",
    29: "FLAME ARROW:  One arrow for every 5 levels of caster, each aimed on its own: 1 to 6 pts "
        "of damage plus 4 to 24 pts of fire damage.",
    152: "CELL ADJUSTMENT:  Heals 1 to 4 pts of damage and cures diseases.",
    # (the game's "equivalent to a broadsword": DSCLOG's NS_FIST and SIZE_DICE make it one, the Arms and
    # Equipment Guide's 2d4 slashing, 1d6+1 against a large target)
    151: "BODY WEAPONRY:  One arm becomes a blade like a broadsword: unarmed attacks cut for 2d4, or 1d6+1 "
         "against large creatures. No use while holding a weapon.",
    # (the claws cut: DSCLOG's NS_FIST makes them slashing, the Complete Psionics Handbook's animal attack)
    145: "ANIMAL AFFINITY:  The psionicist briefly grows claws: unarmed attacks cut for 1 to 10 pts of "
         "damage. No use while holding a weapon.",
    # (the Player's Handbook's spells' weapons, p.205 and p.207: DSCLOG's SPELL_BLADES)
    86: "FLAME BLADE:  A blade of fire in an empty hand, used like a sword: 5 to 8 pts of fire damage, "
        "7 to 10 against undead.",
    90: "SPIRITUAL HAMMER:  A magic hammer in an empty hand: 2 to 5 pts of damage (1 to 4 against large "
        "ones), +1 to hit and damage per 6 levels, +3 at most.",
    # (the Player's Handbook's turn, p.200: the record's 10 rounds)
    74: "ENTANGLE:  Plants sprout and hold fast those in the area who fail their save: they cannot move "
        "for 10 rounds.",
    # (what the game does: an Insect Swarm creature fights on the caster's side)
    107: "SUMMON INSECTS:  Summons a swarm of insects that fights on the caster's side for 1 round per "
         "level.",
    # (a save stops it all: the Complete Psionics Handbook, p.76)
    161: "PSYCHIC CRUSH:  An attack on another's mind: 1 to 8 pts of damage unless the target saves.",
    # (what the game does: Afraid on a failed save, no spells for a round)
    133: "INSECT PLAGUE:  A swarm of insects: each round no one in it can cast spells, and those who "
         "fail their save take 1 point and flee in fear for 2 rounds per level.",
    # (what the game does, and the Complete Psionics Handbook's: the maker uses no other power, anyone
    # else in it must beat the static)
    171: "SYNAPTIC STATIC:  Anyone within 90 yards, friends too, must beat the psionicist in a contest to use "
         "psionics. The psionicist can use no other power.",
    # (psionicbook: these powers by the Complete Psionics Handbook)
    141: "PROJECT FORCE:  This ranged psychokinetic \"punch\" does 1 to 6 pts of damage, plus the AC of the "
         "targeted creature. A save halves it.",
    142: "BALLISTIC ATTACK:  Hurls a small object at one creature. It must roll to hit, and does 1 to 6 pts of "
         "damage.",
    144: "INERTIAL BARRIER:  Springy air guards all within 3 yards. Missiles, fire, acid, gas and some breath "
         "weapons lose a roll of their own damage dice.",
    146: "ENERGY CONTAINMENT:  For 10 rounds a save stops all damage from fire, cold and electricity, with the "
         "roll doubled. A failed save halves it.",
    147: "LIFE DRAINING:  Drains up to 6 hit points from another creature and heals the psionicist. Points left "
         "over stay for an hour, up to 10 above full health.",
    156: "GRAFT WEAPON:  Makes the weapon in the psionicist's hand part of the body: +1 to hit and +1 damage.",
    168: "MIND BAR:  Stops 3 in 4 spells and powers on the psionicist's mind, such as charm, feeblemind and "
         "domination.",
}

# Creature size as in AD&D (game.RULE_SIZE): the person spells don't take on a large target. And the
# game's own rule (DSUN.EXE 7AFE7h, sizes.not_person): a person is one of the races human to mul, so a
# thri-kreen is never held or charmed by them (no save: the shot is spent, the dice log says why)
SIZE_TEXTS: Dict[int, str] = {
    31: "HOLD PERSON:  May paralyze up to 4 targets of the humanoid races (human, dwarf, mul, etc.) "
        "no bigger than man-sized: not thri-kreen or half-giants.",
    87: "HOLD PERSON:  Holds humans, demi-humans or humanoids up to man-sized (not thri-kreen or "
        "half-giants) unable to move. Lasts longer as the caster rises in level.",
    3: "CHARM PERSON:  Changes the target's allegiance in combat. Only character types (human, "
       "dwarf, etc.) up to man-sized: not thri-kreen or half-giants.",
    83: "CHARM PERSON OR MAMMAL:  Changes target's allegiance in combat. Any mammal, or a person "
        "up to man-sized (not a half-giant). Not a thri-kreen.",
}


def chunks() -> Dict[Tuple[str, int], bytes]:
    """The SPIN chunks, in the game's form: the text and CR LF (with the spells as the manual has
    them, MANUAL_TEXTS' in their places, and the creature size rule's SIZE_TEXTS')."""
    texts = {**TEXTS, **MANUAL_TEXTS, **SIZE_TEXTS}
    return {("SPIN", n): text.encode("ascii") + b"\r\n" for n, text in texts.items()}
