"""What each spell and psionic power really does, from the game's records
(the same ones the dice log reads), which in places differ from the manual and AD&D."""

import struct
from typing import List, NamedTuple, Optional

from . import game
from .game import (CATEGORY_DODGE, KIND_TO_SAVE, EFFECT_NAMES, PARTY_SIZE,
                   PRIEST6_LEVEL, PRIEST6_SPELLS, HEAL_SPELL, HARM_SPELL, THORNS_SPELL, SUNSTROKE_SPELL,
                   HEARTSEEKER_SPELL, WATER_LIFE_SPELL, WHIRLWIND_SPELL,
                   PERMANENT, PSIONIC_COUNT, RULE_NEW_SPELLS, SAVE_NAMES,
                   SPELL_COUNT, SPELL_FIRST, SPELL_INFO_OFF, SPELL_INFO_SIZE, SPELL_LEVEL_CAP, SPELL_SIZE, GameData, kind_to_save,
                   ordinal)

WIZARD_LAST = 68  # spells 0-68 are wizard spells (0: Armor), 69-137 priest spells
# a spell record's save byte (+1Fh): bit 0 a save is allowed, bits 5-7 its kind; the game's
# table at DS:1E75h turns the kind into one of the sheet's five saves (kind 6: none;
# game.kind_to_save, with the Loader's spell save rule)
NO_SAVE_KIND = 6
DAMAGE_KINDS = ((0x02, "fire"), (0x04, "cold"), (0x80, "electricity"), (0x40, "acid"), (0x01, "poison"),
                (0x08, "crushing"), (0x10, "edged"), (0x20, "pointed"), (0x100, "draining"),
                (0x400, "psionic"), (0x800, "death"))
ROUND = 60  # game seconds
# The 6th-level priest spells whose records (the game's spells they are built on: Cure and Cause
# Critical Wounds, Slay Living, Lend Health...) don't tell what DSCLOG makes them do: those lines
# by hand, as MAGIC.md has them (the others' lines from the record)
OWN_LINES = {
    HEAL_SPELL: {"damage": "", "save": "none", "effect": "all hit points restored; disease, blindness and Feeblemind cured"},
    HARM_SPELL: {"damage": "the creature is left with 1d4 hit points and a disease", "save": "none"},
    THORNS_SPELL: {"damage": "8 + the creature's AC, at least 1 [pointed], in the wall or pushing through",
                   "save": "none"},
    SUNSTROKE_SPELL: {"damage": "1d4 [fire] at the start of each round it holds"},
    HEARTSEEKER_SPELL: {"damage": "half of 4d8 (2 to 16) to one that saves",
                        "save": "paralysis/poison/death; one that fails it dies"},
    WATER_LIFE_SPELL: {"effect": "the creature's wounds healed by taking them onto the caster, who keeps "
                                 "at least 5 hit points"},
    WHIRLWIND_SPELL: {"damage": "2d8 [crushing] each round to each creature in it",
                      "effect": "one that fails its save is swept off its feet and loses its next turn (no "
                                "move, no action); nothing can be shot or cast through it"},
    game.RESTORE_YOUTH_SPELL: {"damage": "", "save": "none",  # (game.'s: the sequel rebinds the name)
                               "effect": "takes back a year of magical aging (from Haste) for each caster level, never "
                                         "below the creature's true age; with ages on, the creature must first "
                                         "survive a system shock roll"},
}


class SpellInfo(NamedTuple):
    spell: int
    name: str
    magic: str  # "Wizard", "Priest" or "Psionic"
    level: Optional[int]  # the spell level (None for psionic powers)
    damage: str
    save: str
    effect: str
    lasts: str
    casters: List[str]  # party members' caster levels for it

    def lines(self) -> List[str]:
        head = f"{self.name} ({self.magic.lower()}" + (f" {self.level}" if self.level else "") + ")"
        out = [head]
        for label, text in (("Damage", self.damage), ("Save", self.save), ("Effect", self.effect),
                            ("Lasts", self.lasts)):
            if text:
                out.append(f"    {label}: {text}")
        if self.casters:
            out.append(f"    Caster level in the party: {', '.join(self.casters)}")
        return out


FLAME_ARROW_SPELL = 28  # (with the spells as the manual has them: a bolt of 5d6 for every five levels)
# The spells and powers whose lines DSCLOG's group 3 changes, with the spells as the manual has them
# (gamepatch.SPELLS_MANUAL; their effects' rules game.MANUAL_EFFECT_RULES'), as HOW-THE-GAME-WORKS.md has them
CHILL_TOUCH_SPELL, RAINBOW_SPELL, CLOUDKILL_SPELL, CELL_ADJUSTMENT_SPELL = 3, 50, 57, 151
MANUAL_LINES = {
    CHILL_TOUCH_SPELL: {"effect": "Weakened: STR 1 lower unless it saves; an undead takes no damage "
                                  "and is Afraid 1d4 rounds instead"},
    RAINBOW_SPELL: {"effect": "Paralyzed until it takes damage (any blow or spell)"},
    CLOUDKILL_SPELL: {"effect": "a creature of under 5 levels (hit dice) dies with no save, one of 5 (its save 4 worse) "
                                "or 6 dies if it fails its save, one of 7 or more takes the damage with no save"},
    CELL_ADJUSTMENT_SPELL: {"effect": "heals 1d4 hit points and cures disease"},
}


def casts_text(spell: int, rec: bytes, rule) -> str:
    """How many times a cast lands, from the record's +0 (bits 2-7: Magical Stone's three throws,
    Minute Meteors' five globes as the manual has them), each its own aim and damage; Flame Arrow's
    one for every five caster levels with its manual's fixed 5d6 (DSCLOG's FLAME_SITE)."""
    if spell == FLAME_ARROW_SPELL and not rule.step_dice and rule.base_dice:
        return ", a bolt for every 5 caster levels (at least one), each aimed and rolled"
    count = (rec[0] >> 2) & 0x3F if rec else 1
    return f", {count} times a cast, each aimed and rolled" if count > 1 else ""


def damage_text(gd: GameData, spell: int, rec: bytes) -> str:
    rule = gd.spell_damage(spell)
    if rule is None or (rule.sides <= 1 and not rule.step_bonus):
        return ""
    parts = []
    if rule.base_dice and rule.sides > 1:
        parts.append(f"{rule.base_dice}d{rule.sides}")
    step = (f"{rule.step_dice}d{rule.sides}" if rule.step_dice and rule.sides > 1 else "") \
        + (f"{'+' if rule.step_dice else ''}{rule.step_bonus}" if rule.step_bonus else "")
    if step and rule.flat():  # (a flat bonus: 2d8+1)
        parts[-1:] = [(parts[-1] if parts else "") + f"+{rule.step_bonus}"]
        step = ""
    if step:
        unit = "caster level" if rule.per_levels == 1 else f"{rule.per_levels} caster levels"
        adjust = f" (level {rule.adjust:+d})" if rule.adjust else ""
        parts.append(f"{step} for each {unit}{adjust}")
    text = " + ".join(parts)
    if step:
        text += f", counting at most level {SPELL_LEVEL_CAP}"
    text += casts_text(spell, rec, rule)
    kinds = struct.unpack_from("<H", rec, 0x1A)[0]
    names = [name for bit, name in DAMAGE_KINDS if kinds & bit]
    if names:
        text += f" [{', '.join(names)}]"
    return text


def save_text(gd: GameData, spell: int, rec: bytes, damages: bool) -> str:
    byte = rec[0x1F]
    kind = byte >> 5
    if not byte & 1 or kind == NO_SAVE_KIND or kind >= len(KIND_TO_SAVE):
        return "none"
    text = SAVE_NAMES.get(kind_to_save(kind), f"kind {kind}")
    rules = gd.spell_rules(spell)
    if rules and rules.save_modifier:
        text += f" {rules.save_modifier:+d}"
    if len(rec) > 0x11 and rec[0x11] & CATEGORY_DODGE:
        text += ", DEX defensive adjustment counts (dodging)"
    if damages:
        text += "; saving stops the damage" if gd.save_negates_damage(spell) else \
            "; saving leaves the damage whole" if gd.save_keeps_damage(spell) else "; saving halves the damage"
    return text


# spells whose effect comes from code of their own (the record names none)
OWN_EFFECTS = {"Strength": 67, "Cat's Grace": 54}


def effect_text(rec: bytes, name: str = "", manual: bool = False) -> str:
    eff = struct.unpack_from("b", rec, 0x19)[0] or OWN_EFFECTS.get(name, 0)
    if eff > 0:
        name = EFFECT_NAMES.get(eff, f"effect {eff}")
        rule = game.effect_rule(eff, manual)
        return name + (f": {rule}" if rule else "")
    if eff < 0:
        return "removes " + EFFECT_NAMES.get(-eff, f"effect {-eff}")
    return ""


def lasts_text(gd: GameData, spell: int, rec: bytes) -> str:
    per_level, unit = struct.unpack_from("<Hh", rec, 5)
    if unit <= PERMANENT:  # (-9999 and -10000 both appear)
        return "until removed"
    if unit == 0:
        return ""
    rule = gd.spell_damage(spell)
    per_levels, adjust = (rule.per_levels, rule.adjust) if rule else (1, 0)
    count, sides = rec[4] & 0x0F, rec[4] >> 4
    if not per_level and not count:
        return ""  # instant
    each = "caster level" if per_levels == 1 else f"{per_levels} caster levels"
    each += f" (level {adjust:+d})" if adjust else ""
    dice = (f"{count}d{sides}" if sides > 1 else str(count)) if count else ""
    more = game.duration_bonus(spell, rec)  # (Stinking Cloud's 1d4+1: DSCLOG's STINK_SITE)
    dice += f"+{more}" if more and dice else ""
    if unit < 0:  # a number of uses: blows stopped, images, one attack...
        what, times = "charge", -unit
    elif unit % ROUND == 0:
        what, times = "round", unit // ROUND
    else:
        what, times = "game second", unit
    if times == 1:
        parts = ([f"{per_level} {what}{'s' if per_level != 1 else ''} for each {each}"] if per_level else []) \
            + ([f"{dice} {what}{'s' if dice != '1' else ''}"] if dice else [])
        return " + ".join(parts)
    parts = ([f"{per_level} for each {each}"] if per_level else []) + ([dice] if dice else [])
    return f"({' + '.join(parts)}) x {times} {what}s"


def spell_level(gd: GameData, spell: int) -> Optional[int]:
    if spell in game.NEW_SPELLS:
        return game.NEW_SPELL_LEVELS[spell]
    if spell in PRIEST6_SPELLS:
        return PRIEST6_LEVEL
    if not SPELL_FIRST <= spell <= SPELL_COUNT:
        return None
    return gd.guest.read(gd.load_seg * 16 + SPELL_INFO_OFF + (spell - 1) * SPELL_INFO_SIZE, 1)[0] or None


def spell_info(gd: GameData, spell: int, party: List[int]) -> Optional[SpellInfo]:
    rec = gd.spell_record(spell)
    if len(rec) < SPELL_SIZE:
        return None
    if spell in game.NEW_SPELLS:
        magic = "Wizard"
    elif spell in PRIEST6_SPELLS:
        magic = "Priest"
    elif spell >= game.PSIONIC_FIRST:
        magic = "Psionic"
    else:
        magic = "Wizard" if spell <= WIZARD_LAST else "Priest"
    damage = damage_text(gd, spell, rec)
    casters = []
    if magic != "Psionic":
        for creature in party:
            level = gd.effect_caster_level(creature, spell)
            if level:
                casters.append(f"{gd.creature_name(creature)} {ordinal(level)}")
    name = gd.spell_name(spell)
    manual = gd.spells_manual()
    lines = {"damage": damage, "save": save_text(gd, spell, rec, bool(damage)),
             "effect": effect_text(rec, name, manual), "lasts": lasts_text(gd, spell, rec)}
    lines.update(OWN_LINES.get(spell, {}))
    if manual:
        lines.update(MANUAL_LINES.get(spell, {}))
    return SpellInfo(spell, name, magic, spell_level(gd, spell), lines["damage"], lines["save"], lines["effect"],
                     lines["lasts"], casters)


def all_spells(gd: GameData, party: Optional[List[int]] = None) -> List[SpellInfo]:
    """Every wizard and priest spell (by level) and psionic power, from the running game, and the new
    spells while their rule is on."""
    party = list(range(PARTY_SIZE)) if party is None else party
    out = []
    new = list(game.NEW_SPELLS) + list(PRIEST6_SPELLS) if gd.rules & RULE_NEW_SPELLS else []
    for spell in list(range(SPELL_FIRST, SPELL_COUNT + 1)) + new + list(range(game.PSIONIC_FIRST, game.PSIONIC_FIRST + PSIONIC_COUNT)):
        info = spell_info(gd, spell, party)
        if info:
            out.append(info)
    order = {"Wizard": 0, "Priest": 1, "Psionic": 2}
    return sorted(out, key=lambda s: (order[s.magic], s.level or 0, s.name))
