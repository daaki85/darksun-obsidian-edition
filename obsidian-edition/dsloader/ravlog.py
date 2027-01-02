"""The dice log for Wake of the Ravager (the port's step 3).

The sequel's helper (DSCLOG2, dos/dsclog2.asm) records the rolls in DSCLOG's ring layout, and every roll
site the sequel's fights use has the same code after its rand() call as Shattered Lands' (the dice log
names a roll by that code: playtest/ravring.py's corpus, 2026-11-19). So the dice log is Shattered
Lands' (dicelog.DiceLog), run with:

  * the sequel's layout (LAYOUT): game.py's addresses and record offsets, and the copies other modules
    imported, rebound to the sequel's values while it is attached (apply_layout; restore_layout puts
    Shattered Lands' back). Record offsets come from ravager.creature_field, sheet_field and
    item_field (each checked in a running game); a Shattered Lands field the sequel hasn't is left out
    of the profile, so whatever reads it isn't ported yet (the mod's age, weapon specs and starting
    roll have places of their own: SHEET_AGE, SPEC_SLOTS, the Loader's 48h sheet).
  * a read-only view of the game's memory (ReadOnlyGuest): Shattered Lands' features write to DSCLOG's
    header past +146 (in DSCLOG2 that is code) and to the game's records by its layouts, so every write
    is dropped (and counted) until a feature is ported with writes of its own: so far only the spell
    slots' lines for the USE screen (DSCLOG2's SLOTS_TEXT, by its header's +148: `writable`).
  * RavDiceLog: the sequel's helper's signature, and none of Shattered Lands' side features after the
    rolls (its people, items and screens), only the rolls' lines and the fight's tally.
"""

import os
import re
import struct
import time
from contextlib import contextmanager
from typing import Dict, Iterator, List, Optional, Tuple

from . import bookmoves, clicknear, foeways, formation, resistance, aging, travel, areacasts, areapalette, carried, covered, speakers, nighttint, sunshade, npclights, aoo, ownsaves, cahulaks, combatlog, deathrules, savemend, defilerscrolls, dicelog, dust, ghost, shopstock, startgear, game, heapcheck, hitchance, hover, itemgate, journal, kitpages, kits, \
    keywatch, labels, locks, loot, monsters, moveback, psiblast, quicksave, prismatic, ravager, ravfirstweapon, ravobjects, ravkitstart, ravhigh, ravspells, ravpriest, ravview, ring, rings, \
    gff, ravtransfer, sell, shadows, shapeshift, sizes, sounds, spellarrows, squares, stealth, stuckwalk, pickpocket, targeting, textlog, unreached, usable, wallshade, weaponchoice

HDR_SIG = b"DSCLOGR1"

# game.py's names -> the sequel's values (the rest of game.py's addresses are Shattered Lands' until
# found: what reads them isn't ported yet)
# The sequel's effects are numbered otherwise (its list alphabetical: effect_names): Shattered Lands'
# numbers the log's rules use, by name in the sequel's list. Where the sequel's list has a name twice
# (Hasted 42 and 51, Slowed 52 and 91) the one in alphabetical place is taken (unverified). The mod's
# own effects (Cat's Grace, Erdlu Claw, Fogbolt, Friends, the stinkpot's Nauseated) and SL's save
# penalty aren't in the sequel: numbers it never uses (NO_EFFECT and on), so they never match.
NO_EFFECT = 240
EFFECTS: Dict[str, object] = {
    "PARALYZED_EFFECT": 69, "PETRIFIED_EFFECT": 70, "MIRROR_EFFECT": 46, "AFRAID_EFFECT": 35, "ENLARGE_EFFECT": 32,
    "HASTED_EFFECT": 42, "SLOWED_EFFECT": 91, "FIRE_SHIELD_EFFECT": 38, "BLUR_EFFECT": 13,
    "CONTROLLED_EFFECT": 20, "GRAFT_EFFECT": 106, "GRAFT_SPELL": 252, "CONTROL_BODY_SPELL": 239, "DOMINATIONS": (255, 256),
    "BARRIER_SPELL": 240, "ENERGY_EFFECT": 74, "MISSILES_EFFECT": 47,
    "BIOFEEDBACK_EFFECT": 8, "LOW_RESISTANCE_EFFECT": 61, "MIND_BAR_EFFECT": 64, "AFFINITY_EFFECT": 3, "BODY_WEAPONRY_EFFECT": 14,
    "EFFECT_BLESSED": 9, "EFFECT_BLIND": 10, "EFFECT_DETECT_INVIS": 25, "EFFECT_INVISIBLE": 53,
    "EFFECT_INVIS_UNDEAD": 54, "EFFECT_PROT_EVIL": 75, "EFFECT_PROT_COLD": 73, "EFFECT_PROT_FIRE": 77,
    "EFFECT_PROT_LIGHTNING": 78, "EFFECT_FIRE_SHIELD": 38, "EFFECT_SPIRIT_ARMOR": 94, "EFFECT_BARKSKIN": 6,
    "EFFECT_PRAYER": 72, "EFFECT_FLESH_ARMOR": 40, "EFFECT_VESTMENTS": 104, "EFFECT_BRAVE": 18, "EFFECT_STONESKIN": 96,
    # the AC's effects (game.attack_ac, the chance to hit): Armor, Bio-Feedback, Shielded, Dispel Evil, Displaced
    "EFFECT_IMPROVED_AC": 5, "EFFECT_BIOFEEDBACK": 8, "EFFECT_SHIELDED": 89, "EFFECT_DISPEL_EVIL": 28,
    "EFFECT_DISPLACEMENT": 29,
    "EFFECT_SAVE_PENALTY": NO_EFFECT,
    # the new spells' (ravspells: 320-325, their effects the records 113-116 the Loader fills in)
    "GRACE_EFFECT": ravspells.GRACE_EFFECT, "CLAW_EFFECT": ravspells.CLAW_EFFECT,
    "FOG_EFFECT": ravspells.FOG_EFFECT, "FRIENDS_EFFECT": ravspells.FRIENDS_EFFECT,
    "GRACE_SPELL": ravspells.GRACE, "CLAW_SPELL": ravspells.CLAW, "FOG_SPELL": ravspells.FOG,
    "REFLECT_SPELL": ravspells.REFLECT, "SPOOK_SPELL": ravspells.SPOOK, "FRIENDS_SPELL": ravspells.FRIENDS,
    "RESTORE_YOUTH_SPELL": ravspells.RESTORE_YOUTH, "MAGICAL_STONE_SPELL": 121,
    # the priests' Turn Undead button's (readied at 97699h; its caster level, 97E2Ah, the best of the priest
    # classes): SL's 190 is the sequel's Conjure Fire Elemental
    "TURN_UNDEAD": 306,
    "PSIONIC_FIRST": 0xEB,  # (RAV_PSIONIC_FIRST; game.cast_spell: a spell or a power cast, not a monster's own)
    "NEW_SPELLS": dict(ravspells.SPELLS), "NEW_SPELL_LEVELS": dict(ravspells.LEVELS),
    # its initiative routine (628h:61h, 8594Bh): Hesitating, Blind, Haste's Hasted, Improved Haste's (first in
    # every round), Slowed, Time Stopped
    "INITIATIVE_EFFECTS": {112: -4, 10: -2, 42: 2, 51: 40, 91: -2, 103: 50},
    # the attack's speed (628h:5Ch, 85899h: its halves doubled for 4, halved for 1): Paralyzed 69, and 66 and
    # 56, a speed of their own (0, 5, 6) that changes nothing; then Slowed 91 or Impeded 50 half, before
    # Hasted 42 or 51 twice; Slowed 52 half (game.SPEED_EFFECTS; DSCLOG2's SPEED_HALVES the same)
    "SPEED_EFFECTS": (((69, 66, 56), None), ((91, 50), "/2"), ((42, 51), "x2"), ((52,), "/2")),
    "HALVING_EFFECTS": ((77, 0x02), (73, 0x04), (78, 0x80), (38, 0x06)),  # Prot Fire, Cold, Lightning; Fire Shield
    # Blessed, Cursed, Slowed, Impeded, Weapon Grafted, Heat Exhaustion (its to-hit routine: HIT_EFFECTS_RAV),
    # then the mod's Fogbolt and the stinkpot's Nauseated (DSCLOG2's NS_SWING, STINK_SWING)
    "HIT_EFFECTS": ((9, 1), (22, -1), (91, -4), (50, -2), (106, 1), (44, -2), (ravspells.FOG_EFFECT, -3),
                    (ravager.NAUSEATED, -2)),
    # the effects that rule thief skills out or make one certain (game.THIEF_BLOCKED, THIEF_CERTAIN): SL's
    # by name in the sequel's numbers (SL's 25, Mirror Images, is the sequel's Detect Invisible, which had a
    # thief in Tyr hiding at 0): Berserk 7 and 102, Blind 10, Confused 21, Afraid 35, Feebleminded 37,
    # Fire Shielded 38, Mirror Images 46, Paralyzed 69, Slowed 52 and 91, Weapon Grafted 106; Detect Traps
    # 26, Invisible 53
    "THIEF_BLOCKED": {7: tuple(range(8)), 102: tuple(range(8)), 10: (0, 1, 2, 3, 4, 6, 7), 21: tuple(range(8)),
                      35: tuple(range(8)), 69: tuple(range(8)), 52: (0,), 91: (0,), 38: (0, 4), 46: (4,),
                      106: (0, 1, 6), 37: (7,)},
    "THIEF_CERTAIN": {26: (2,), 53: (4,)},
    "POWER_EFFECT_NAMES": {69: "Paralyzing attack", 27: "Disease attack", 66: "Entangling attack", 71: "Poison attack",
                           35: "Fear attack", 10: "Blinding attack", 30: "Engulfing attack", 100: "Suffocating attack",
                           19: "Burning attack", 70: "Petrifying attack"},
}
# Its effects' names: 31-byte records in the program's data at load + 3C870h (its file's 41A70h), the
# name in the first 29 bytes, OWN_EFFECTS of them the game's (some numbers unused: an empty name)
EFFECT_RECORDS, EFFECT_RECORD, OWN_EFFECTS = 0x3C870, 31, ravspells.GRACE_EFFECT  # (the new spells' are past them)


def effect_names(guest, load: int) -> Dict[int, str]:
    """The sequel's effect names by number, as its program holds them ({} if they don't read as names), and the new
    spells' (ravspells.EFFECTS), which aren't in its table: DSCLOG2's FX_SETUP has them in a copy of its own, since
    the monsters' special powers left to use start right after the game's 113."""
    data = guest.read(load * 16 + EFFECT_RECORDS, EFFECT_RECORD * OWN_EFFECTS)
    out = {n: name.decode("ascii") for n, (name, _) in ravspells.EFFECTS.items()}
    for n in range(OWN_EFFECTS):
        raw = data[n * EFFECT_RECORD:n * EFFECT_RECORD + 29].split(b"\0", 1)[0]
        if not all(32 <= c < 127 for c in raw):
            return {}
        if raw:
            out[n] = raw.decode("ascii")
    return out if out.get(5) == "Armor" else {}


# What an effect does (game.effect_rule, the dice log's "Blur on Sadira: ..." lines: effect_changes), in the
# sequel's numbers: Shattered Lands' rules by their effect's name (game.EFFECT_NAMES), the sequel's effect
# of the same name taking it (SAME_EFFECTS where the names differ). A name only one game has (the sequel's own effects) gets none.
SL_EFFECT_NAMES = dict(game.EFFECT_NAMES)
SL_EFFECT_RULES, SL_MANUAL_RULES = dict(game.EFFECT_RULES), dict(game.MANUAL_EFFECT_RULES)


# ... but the second of its two named Berserk (102, Tenser's Transformation's) isn't Shattered Lands' Berserk: only 7
# has its side picked at random (the computer's side routine, 618h:0Eh; played 2026-12-28: the player goes on giving
# the orders). Its fighter's THAC0 is BERSERK's below.
OWN_EFFECT_RULES = {102: "fights as a warrior of its level, with up to twice its hit points; can't cast spells"}


# The sequel's effects of the powers built by the book (psionicbook) under other names than Shattered Lands' (its number: SL's)
SAME_EFFECTS = {20: 10, 47: 28, 58: 30, 64: 32, 74: 37, 106: 49}


def effect_rules(names: Dict[int, str], sl_rules: Dict[int, str]) -> Dict[int, str]:
    """SL_RULES (by Shattered Lands' effect numbers) keyed by the sequel's NAMES' numbers instead."""
    sl_by_name = {name.lower(): n for n, name in SL_EFFECT_NAMES.items()}
    out = {}
    for n, name in names.items():
        sl = sl_by_name.get(name.lower(), SAME_EFFECTS.get(n))
        if sl is not None and sl in sl_rules and n not in OWN_EFFECT_RULES:
            out[n] = sl_rules[sl]
    out.update((n, rule) for n, rule in OWN_EFFECT_RULES.items() if n in names)
    return out


RAV_ITEM_TYPE, RAV_ITEM_SLOT, RAV_ITEM_PLUS = 0x0A, 0x13, 0x16  # (the sequel's item fields, as DSCLOG2's)
ADDRESSES: Dict[str, object] = {
    "DGROUP": ravager.DGROUP,
    "CREATURES_PTR": ravager.CREATURES_PTR, "SHEETS_PTR": ravager.SHEETS_PTR, "ITEMS_PTR": ravager.ITEMS_PTR,
    "ITEM_TYPES_PTR": 0x19CD,  # (ravds --fuzzy: 40 uses agree)
    "CREATURE_SIZE": ravager.CREATURE_SIZE, "SHEET_SIZE": ravager.SHEET_SIZE, "ITEM_SIZE": ravager.ITEM_SIZE,
    "WHOSE_TURN": ravager.WHOSE_TURN, "REGION": 0x140C, "EFFECT_COUNT": 0x2100,
    "FINE_BOW_NAME": ravager.FINE_BOW_NAME,  # (the Spellarcher's Fine Bow: DSCLOG2's FINE_HIT)
    "ELF_OWN_TYPES": ravager.ELF_OWN_TYPES,  # (Bloodletter, a long sword for an elf's +1: DSCLOG2's ELF_HIT)
    # the save table's copies of the far pointers to the game's flags and numbers (SAVE chunks 30, 101 bytes,
    # and 31, 200 words; SL's 1352h and 1356h), 0 in a new game till its first save or load: the Loader reads
    # the live ones (game.flags_pointer, numbers_pointer; RAV_NUMBERS_PTR below)
    "FLAGS_PTR": 0x15F2, "NUMBERS_PTR": 0x15F6,
    # the monsters' poison, a Poisoner's first hits (DSCLOG2's POISON_HIT): the sequel's 273 and 274 are
    # Shattered Lands' 176 and 177 by their records
    "POISON_POWERS": {273: "Poison (10 damage)", 274: "Poison (30 damage)"}, "POISON_DAMAGE": {273: 10, 274: 30},
    # the fight's combatants, 3 bytes each (kind, the creature's number): the sequel's code reads them
    # as selector 388h at C34h (SL's 360h at C37h), selector 388h being the load segment + 3F49h
    "COMBATANTS_SEG": 0x3F49, "COMBATANTS_OFF": 0xC33,
    # each creature's initiative (score, tie-break: words), selector 308h at DCh in the sequel's code
    # (its 5B7F6h: SL's 37BDh:D9h), selector 308h being the load segment + 3C4Fh
    "INITIATIVE_SEG": 0x3C4F, "INITIATIVE_OFF": 0xDC, "SURPRISE_OFF": 0x06,
    # ... and each creature's facing, a byte at +5Eh there (the attack set-up's "cmp byte es:[bx+5Eh],0"
    # with selector 308h, 5CA36h; SL's +5Bh): an attack from behind (hitchance.predict)
    "FACING_OFF": 0x5E,
    # a fight on: the game's flag, a byte at DS:13FAh in the sequel (16 uses of SL's word at 1168h matched by
    # their code: "cmp byte [13FAh],0"; RavGameData reads the byte), and the fight's state at 3C10h:19h
    # (the main loop's "mov ax,3C10h / mov es,ax / cmp word es:[19h],0", SL's 377Eh)
    "IN_COMBAT": 0x13FA, "PARTY_LOST": 0x13FB, "FIGHT_STATE_FROM_DS": ravager.DGROUP - 0x3C10,
    # a creature's status (+14h) by name: the sequel's names, in its own order (the far pointers at
    # DS:1463h to "New" ... "Gone", 2026-11-25): Animated and Petrified before Dead (SL's Dead 5, Animated 6,
    # Petrified 7); the dice log's and psiblast's words for one
    "STATUS_NAMES": {0: "New", 1: "Okay", 2: "Stunned", 3: "Out Cold", 4: "Dying", 5: "Animated",
                     6: "Petrified", 7: "Dead", 8: "Gone"},
    # the party's money, a dword at selector 2E8h:357h (the shop's pay, 91021h; SL's 3781h:357h), selector
    # 2E8h the load segment + 3C13h (the sequel's segment table, the load + 45E8h:selector)
    "MONEY_SEG": 0x3C13,
    # an item's power a word (item_field: SL's byte at 0Fh, the sequel's word at 10h; game.item_power)
    "POWER_BYTES": 2,
    # the game's clock: its scale (a byte) and a far pointer to the dword (ravds: SL's 9B70h, 9B72h + 9Ah;
    # read in play: scale 1, 406 s into a new game's first fight)
    "GAME_TIME_SCALE": 0x9C0A, "GAME_TIME_PTR": 0x9C0C,
    # the dialogue window's replies (its input, 87BA0h: SL's 7CE83h, the same code): each copied to DS:6356h +
    # n x 33h (SL's 5537h), the row clicked DS:25BAh (FFh till then; SL's 1F0Ah), the list's scroll DS:6321h
    # (5502h); the thing a script was started on (who is talked to), the load + 3C13h at 365h (SL's 3781h,
    # the same offset: "mov ax,3C13h / mov es,ax / mov es:[365h],di" at BEA4h)
    "REPLY_CHOSEN": 0x25BA, "REPLY_SCROLL": 0x6321, "REPLY_TEXTS": 0x6356, "TALK_SEG": 0x3C13,
    "REPLY_SUM": 0x6553,  # (what stays of an answer: ravager's reply_kept; SL's 5734h)
    # the event queues (far pointers, then their counts: SL's 2FBEh and 2FC6h; ravds), 11h bytes an event,
    # an effect's end kind 7 there with its owner and handle (the queue routines at 2C4FCh on: "imul eax,11h")
    "EVENT_QUEUE": 0x2A63, "EVENT_COUNT": 0x2A6B,
    # the rules' small tables in the data segment, each found once by its bytes, each SL's + 70h
    "DEX_AC": 0x0866, "DEX_INITIATIVE": 0x084C, "DEX_MISSILE": 0x084C, "SAVE_CON": 0x0880,
    "SAVE_WIS": 0x089A, "STR_DAMAGE_TABLE": 0x0818, "STR_TO_HIT": 0x0832,
    # the AC function keeps the AC after armour in [BP-4] (its adjustments in [BP-6]: SL's SI)
    "AC_ARMOUR_LOCAL": -4,
    # the attack's count of the attacker's attacks made this round: [BP-16h] (5D04Ch, SL's [BP-14h]), its
    # [BP-14h] what the damage roll adds to the dice (DSCLOG2's STAB_TIMES)
    "ATTACKS_MADE_LOCAL": -0x16,
    # the attack set-up's locals (5C5E1h, SL's 58019h): the THAC0 [BP-1Eh] (SL's [BP-20h]), the weapon's bonus
    # [BP-8], from behind and backstab bytes [BP-19h] and [BP-21h] (SL's words [BP-1Ah], [BP-24h]), the natural
    # attacks' set [BP-20h] (SL's [BP-22h]), the weapons ready [BP-16h] (the dice log's THAC0 line)
    "SETUP_THAC0_LOCAL": -0x1E, "SETUP_BONUS_LOCAL": -8, "SETUP_REAR_LOCAL": -0x19, "SETUP_BACKSTAB_LOCAL": -0x21,
    "SETUP_NATURAL_LOCAL": -0x20, "SETUP_READY_LOCAL": -0x16, "SETUP_FLAG_MASK": 0xFF,
    # the difficulty, a DS word (monsters' to hit: the set-up's "mov ax,[143Ah] / dec ax", 5C9C9h; SL's 11AEh)
    "DIFFICULTY": 0x143A,
    # spell slots left: a member's 22h bytes from DS:446Ah, a wizard level L at +L-1, a priest's from
    # +0Bh (each level's byte at SLOTS_LEFT + level, as SL's); the slot rules each SL's + 0Ch (ravds); spell
    # levels 1-10 (Dragon Kings' past 20th: a wizard's 10th, a cleric's 8th-10th; the rest's loop, the Loader's
    # slots_tenth, fills the tenth byte), so USE's SPELLS LEFT has a line for each
    "SLOTS_LEFT": {"Wizard": 0x4469, "Priest": 0x4474}, "SLOTS_STRIDE": 0x22, "SPELL_LEVELS": 10,
    "SLOT_CLASS_RULES": 0x0670, "SLOT_RULES": 0x0684,
    # the thief skills' table (base, race, DEX limits, the armour penalty): its bytes at the sequel's
    # file offset 49BB0h, the load + 449Bh:0 (SL's 3FAAh)
    "THIEF_TABLE_SEG": 0x449B,
    # ... its race rows two longer (16 bytes), so what follows them each SL's + 10h
    "THIEF_DEX_LOW": 0xA0, "THIEF_DEX_HIGH": 0xA8, "THIEF_DEX_TOP": 0xB0, "THIEF_ARMOUR": 0xB8,
    "THIEF_PENALTY_LIST": 0xE0,  # (its slots list: the thief_slots patch at 49C90h)
    # the active effects, 10 bytes each (SL's record): selector 370h at 24Dh in the sequel's code (its
    # Share Strength loop, 61A87h), selector 370h being the load segment + 3E71h (SL's 3BF6h:106h)
    "EFFECTS_SEG": 0x3E71, "EFFECTS_OFF": 0x24D,
    # SL's helm types aren't the sequel's (its 5 is Scale Armor): RavGameData.counted_ac has its own
    "HELM_TYPES": (),
    # the Cloak and Boots of Elvenkind: the party transfer's (the mod's types in the sequel, ravager.mod_type)
    "ELVEN_CLOAK_TYPE": ravager.mod_type(game.ELVEN_CLOAK_TYPE),
    "ELVEN_BOOTS_TYPE": ravager.mod_type(game.ELVEN_BOOTS_TYPE),
    "BACK_GIRDLE_TYPE": ravager.mod_type(game.BACK_GIRDLE_TYPE),  # (the dice log's magic resistance
    "URNST_GIRDLE_TYPE": ravager.mod_type(game.URNST_GIRDLE_TYPE),  # line and its girdles: SL's numbers
    "MR_AMULET_TYPE": ravager.mod_type(game.MR_AMULET_TYPE),  # read 0% on a sequel wearer)
    "CAHULAKS_TYPE": 24, "CAHULAKS_TYPES": frozenset((24,)),  # (the sequel's Cahulaks, OBJEX.GFF; no metal or obsidian ones)
    # the stinkpots (DSCLOG2's STINKPOTS): the Staff Sling's type, its Nauseated (ravager.NAUSEATED), the
    # save against Stinking Cloud (the sequel has no monster poison power as SL's 176)
    "STAFF_SLING_TYPE": 98, "STINK_EFFECT": ravager.NAUSEATED, "STINK_SAVE_POWER": 22,
    # the powers that can destroy an item (its power handler's switch, 656ECh: 103 the weapon then the
    # armour, 275 and 283 the armour, 284 the weapon; SL's 178, 186, 187), as the dice log names them
    # the hit point table (dice by class group, CON's bonus at +52h): SL's own bytes, at the load + 45BEh
    # (the most hit points' 4D0h:52h; SL's 40B1h)
    "LEVEL_HP_SEG": 0x45BE,
    # the creation screen (the dice log's 4d4 of each try, DSCLOG2's RL_TRY): the sheet being made, DS:1429h
    # (SL's 119Ch), its creature DS:142Dh (SL's 11A0h: in the sequel not straight after the sheet,
    # RavGameData.creation_abilities), the races' adjustments at the load + 3E4Fh:120h (the sequel's
    # selector 360h; SL's 38D4h:14Dh, the same 96 bytes found in the file)
    "CREATION_SHEET_PTR": 0x1429, "CREATION_CREATURE_PTR": 0x142D, "CREATION_SEG": 0x3E4F, "CREATION_RACE_OFF": 0x120,
    # ages (aging.py): the age alone at the sheet's +41h, a byte the sequel's program never reads or
    # writes (no instruction with its offset on a sheet; 0 in every sheet of a new game and the saves,
    # 2026-11-22); +3Dh and +3Fh hold the kit and the second sphere (MOD_BYTES); the weapon specs and
    # the starting age's roll (SL's +14h..+16h) in the three bytes the Loader's copy adds, +42h..+44h
    # (ravager.SHEET_SIZE 48h, sheet_field)
    "SHEET_AGE": 0x41, "AGE_PLAIN": True, "SPEC_SLOTS": ravager.sheet_field(game.SPEC_SLOTS),
    # four more weapon specs past SL's levels (a gladiator's 5th to 8th, the owner's 2026-11-26): +45h..+47h,
    # the rest of the Loader's widening (game.spec_more; DSCLOG2's SPEC_MORE)
    "SPEC_MORE": ravager.SPEC_MORE,
    "ITEM_ATTACKS": {103: "Crystal Brittle", 275: "corroding touch", 283: "corroding touch",
                     284: "corroding touch"},
}
# The mod's sheet bytes, by the names that hold them in Shattered Lands' layout (+43h the kit byte, +45h
# the second sphere and the new spells known), at the sequel's +3Dh and +3Fh, where the party transfer
# copies them (as CHARTRAN does; the Loader's copy of the game reads the sound words below them as
# bytes: ravager's sound_3c, sound_3e). The kits' rules are DSCLOG2's KITS; the second sphere and new spells are only kept.
MOD_BYTES = {"KIT_SHEET": (game, "KIT_SHEET"), "NEW_KNOWN_SHEET": (game, "NEW_KNOWN_SHEET"),
             "KIT_BYTE": (kitpages, "KIT_BYTE"), "SPHERE2": (kits, "SPHERE2")}


def _new_known() -> Dict[int, Tuple[int, int]]:
    """game.NEW_KNOWN with its sheet offsets the sequel's."""
    return {ravspells.FIRST + (spell - game.GRACE_SPELL): (ravager.sheet_field(at), bit)
            for spell, (at, bit) in game.NEW_KNOWN.items()}


OFFSET_KINDS = (("CREATURE_", ravager.creature_field), ("SHEET_", ravager.sheet_field),
                ("ITEM_", ravager.item_field))
NOT_OFFSETS = {"CREATURE_SIZE", "SHEET_SIZE", "ITEM_SIZE", "ITEM_TYPE_SIZE", "ITEM_NAME_SIZE",
               "SHEET_FLAG_GLADIATOR", "SHEET_FLAG_RANGER", "ITEM_TYPES_PTR", "ITEM_NAMES_PTR"}


def layout() -> Dict[str, int]:
    """game.py's name -> the sequel's value, for every name the profile changes."""
    out = dict(ADDRESSES, **EFFECTS)
    for name, (module, sl_name) in MOD_BYTES.items():
        out[name] = ravager.sheet_field(getattr(module, sl_name))
    out["NEW_KNOWN"] = _new_known()
    for name, value in vars(game).items():
        if name in NOT_OFFSETS or name in out or not isinstance(value, int) or isinstance(value, bool):
            continue
        for prefix, field in OFFSET_KINDS:
            if name.startswith(prefix):
                mapped = field(value)
                if mapped is not None:
                    out[name] = mapped
    return out


# The colours the panel and the labels may take (combatlog.nearest: SL's 16-223, its 224-255 cycling for
# fire and water). The sequel cycles only 1-15: its 224-253 are the interface's (232-239 its blue-greys,
# the panel's stone and well; 240-253 greys), the same in Tyr's street and in the Roost (2026-11-21).
PALETTE_LAST = 253

# The kits' saves in the sequel's spell numbers (DSCLOG2's KIT_CHARMS and PROT_SPELL_LAST): a Myrmidon's
# charms (Charm Person, Charm Monster, Dominate, Mass Charm, Charm Mammal, the psionic Domination and Mass
# Domination; RESOURCE.GFF's names) and a Sentinel's spells (the wizards' and priests', its psionic powers
# EBh on)
RAV_CHARMS = (2, 39, 61, 94, 131, 255, 256)
RAV_SPELL_LAST = 0xEA
# ... and the kits' spells in the sequel's numbers (ravager.RAV_*: DSCLOG2's CURE_DICE, AV_CAUSES, AV_HEALS,
# AV_HARMS), for the dice log's kit parts of a cure's and a Cause Wounds' lines (kits.cure_bonus, cure_die,
# harm_bonus) and kits.arc_level's and sky_level's wizard and priest spells (the new spells 320-325)
RAV_KIT_SPELLS = (
    ("WIZARD_LAST", ravager.RAV_WIZARD_LAST), ("NEW_WIZARD_SPELLS", ravager.RAV_NEW_WIZARD_SPELLS),
    ("NEW_PRIEST_SPELLS", ravager.RAV_NEW_PRIEST_SPELLS),
    ("CURE_LIGHT", ravager.RAV_CURE_LIGHT), ("CURE_SERIOUS", ravager.RAV_CURE_SERIOUS),
    ("CURE_CRITICAL", ravager.RAV_CURE_CRITICAL), ("BLOOD_FLOW", ravager.RAV_BLOOD_FLOW),
    ("CURE_DICE", ravager.RAV_CURE_DICE), ("AVENGER_NO_HEAL", ravager.RAV_AVENGER_NO_HEAL),
    ("CAUSE_LIGHT", ravager.RAV_CAUSE_LIGHT), ("CAUSE_SERIOUS", ravager.RAV_CAUSE_SERIOUS),
    ("CAUSE_CRITICAL", ravager.RAV_CAUSE_CRITICAL), ("NO_HARM", ravager.RAV_NO_HARM),
    ("CAUSE_DICE", ravager.RAV_CAUSE_DICE))
# The sequel's cures' dice calls, by the code after them (dicelog.SPELL_HANDLER_RETURNS: the handler's own
# bonus), in the patched game: Cure Light Wounds' 1d8 and Blood Flow's 2d6 healing (66542h, then DSCLOG2's
# KIT_CURE, site 206, where the game had "push ax / jmp 65811h"), Cure Serious Wounds' 2d8 + 1 (6649Eh), Cure
# Critical Wounds' 3d8 + 3 (664BCh); and the three whose code is Shattered Lands' own ("push ax / push [bp+8] /
# push di"): Aid's 1d8 (66574h), Vampiric Touch's (level / 2)d6 (665A3h) and Life Drain's 1d6 (665DFh)
RAV_SPELL_HANDLER_RETURNS = (
    (bytes.fromhex("83c404cdf5ce90"), 0),
    (bytes.fromhex("83c40440e9a000"), 1),
    (bytes.fromhex("83c404050300e9"), 3),
    (bytes.fromhex("83c40450ff7608"), 0),
)
RAV_POISON_POWER = 273  # (a Poisoner's hit's poison: DSCLOG2's RAV_POISON_POWER, kits.POISON_POWER's)
# An ability check's modifiers by difficulty (dicelog.CHECK_MODS: a segment from the load segment, an offset):
# the sequel's routine, SL's after its d20 (dicelog.CHECK_SITE), reads them in its data segment
# ("mov al,[si+1943h]"), the same four bytes as SL's table in a segment of its own
RAV_CHECK_MODS = (ravager.DGROUP, 0x1943)
# Dispel Magic's d100 for each effect (dicelog.DISPEL_ROLL_RETURN, the code after its dice call): the sequel's
# routine is SL's, the level at [BP+14h] and the effect in [BP-2], with one more instruction under its "jl"
RAV_DISPEL_ROLL_RETURN = bytes.fromhex("83c4045a3bd07c138a46")
# ... and Abjure's d20 (dicelog.ABJURE_ROLL_RETURN): SL's routine too (11 less the level at [BP+14h] plus the
# target's on its sheet, kind 14 sent away), its jump past the sending away another length
RAV_ABJURE_ROLL_RETURN = bytes.fromhex("83c4045a3bd07e03e941")
# ... and the game's own Turn Undead's d20 (dicelog.TURN_ROLL_RETURN): SL's routine (the target [BP+6], the priest's
# level [BP+0Ch], the number needed [BP-6], from the same columns and rows), a far call under its "jl"
RAV_TURN_ROLL_RETURN = bytes.fromhex("83c4043b46fa7c166668ffffe803")
# ... and the summoning spells' picks of which creature comes (dicelog.SUMMON_ROLL_RETURN): the sequel's routine
# (86715h, the spell its [BP+6]) jumps by a table after each roll, as SL's Conjure Elemental does, where SL's
# Monster Summonings test theirs: Monster Summoning V's 1d12 (86762h; its twelve faces seven creatures: 1-3,
# 4-6, 7, 8, 9, 10, 11-12: dicelog.SUMMON_CREATURES), Monster Summoning IV's 1d12 (867AFh, twelve creatures),
# Conjure Elemental's 1d4 (86820h) and Conjure Greater Elemental's (8683Fh)
RAV_SUMMON_ROLL_RETURN = (bytes.fromhex("83c404488bd883fb0b7603e9e100"), bytes.fromhex("83c404488bd883fb0b7603e99400"),
                          bytes.fromhex("83c404488bd883fb037726"), bytes.fromhex("83c404488bd883fb037707"))
RAV_SUMMON_CREATURES = {RAV_SUMMON_ROLL_RETURN[0]: 7}
# ... and Mirror Images taking a spell for one creature (dicelog.IMAGE_SPELL_RETURN): the sequel's routine (84B60h;
# the target [BP+6], the caster [BP+8], the spell [BP+12h], as SL's) with DSCLOG2's IMAGE_SPELL where it compared
# the d100 with 75 (ravager's ns_image: the INT and a NOP); and the game's own sight of an image vanishing, the
# "spell" the creature casts on itself, which the routine rolls for again (dicelog.IMAGE_VANISH): the sequel's 133h
RAV_IMAGE_SPELL_RETURN = bytes.fromhex("83c404") + bytes((0xCD, ravager.VEC_IMAGE, 0x90))
RAV_IMAGE_VANISH = 0x133
# ... and an ability's 4d4 on the creation screen (dicelog.CREATION_ABILITY_RETURN): the sequel's routine (6C504h,
# its dice call 6C57Dh) with DSCLOG2's RL_TRY where it added the race's adjustment + 4 (ravager's rl_try: site
# 81 and a NOP). The ring keeps a few of a tumbling die's, RL_TRIES every try: RavDiceLog._creation_ability
RAV_CREATION_ABILITY_RETURN = bytes.fromhex("83c404cdf55190")

# Choosing an enemy with Tab, the ring and the chance to hit under the pointer (targeting.py, rings.py,
# hover.py): the sequel's map things (DS:67BBh, 25h bytes; the feet +0Ah, +0Ch; its finder, 29DBDh, reads
# the flags +0, left +3, top +5, rise +0Eh, picture +10h, width +13h and height +14h, unsigned), the view
# DS:1408h, the pointer DS:A109h, its mode DS:1440h (the routine setting it, 2037Bh; SL's 11B8h), the
# thing under it DS:0DADh and the map up DS:0DABh (the routine lighting it, 21060h; SL's 0BCBh, 0BC9h),
# the eight directions' byte DS:0442h (the direction routine, 1109Dh: "cmp byte [0442h],1"); the party's
# foes those on sides 7-11 (rings.HOSTILE_SIDES: the creature's +15h, the game's own mask 0F80h at 21112h,
# the figure under the pointer coloured as a foe)
RAV_TARGETING = {
    targeting: {"MAP_THINGS": 0x67BB, "MAP_THING_SIZE": 0x25, "MAP_FEET": 0x0A, "CAMERA": 0x1408, "POINTER": 0xA109},
    hover: {"UNDER": 0x0DAD, "ON_MAP": 0x0DAB, "MODE": 0x1440, "MAP_RISE": 0x0E, "MAP_PICTURE": 0x10,
            "MAP_WIDTH": 0x13, "MAP_HEIGHT": 0x14, "MAP_SIZES": "<BB"},
    hitchance: {"EIGHT_WAYS": 0x0442},
    rings: {"STATUS_DEAD": 7, "HOSTILE_SIDES": 0xF80},
    # the map up (SL's DS:0BC9h word; hover's ON_MAP here): the combat log's panel is drawn only while it is
    # 1 (DiceLog._map_up), and SL's address read 0A2Eh in the sequel, so L never showed the panel
    quicksave: {"SCREEN_IS": 0x0DAB},
    formation: {"FACING": 0x19BF, "KINDS_SEG": 0x3F49, "KINDS_OFF": 0x0C33, "THING_FLAGS": -10},
    unreached: {"BLESS": 115, "AID": 127},  # (its own numbers for the two)
}
# The ring's colours: the sequel cycles 1-31 (water, flame, a turn's marker) and its street's floor has
# greys up to 255 (WALL SHADOWS' WS_FIRST, WS_LAST)
RED_FIRST, RED_LAST = 32, 255

# Looting with T and selling with S (loot.py, sell.py; DSCLOG2's LOOT_KEY, SELL_KEY), their item moves made
# by the Loader as in Shattered Lands (pickpocket's, ring's; the item gate held, itemgate.py), on the
# sequel's words: the free list of things DS:56EFh and the count of them out DS:55C6h (SL's 4D72h, 4C48h:
# the allocator's "push 56EFh / inc word [55C6h]", 23234h, 23252h, as SL's 1FC73h, 1FC91h), the free item
# records DS:5AF3h (SL's 4D76h: 23483h, 2349Ch), the container whose window is open DS:05D6h (SL's 05E6h:
# 607E8h "mov word [5D6h],270Fh", SL's 5BBC0h), dying and dead 4 and 7. Its item table, as SL's, 400 records
# (the allocation of 23F0h bytes, 72FF7h); its things 0-519, the backpack's cells 14-25 (DSCLOG2's
# THING_COUNT, PACK_FIRST). No icons of the Loader's own (icons.fit: Shattered Lands' pictures).
RAV_FREE_THINGS, RAV_THINGS_USED, RAV_FREE_ITEMS, RAV_LOOT_OPEN = 0x56EF, 0x55C6, 0x5AF3, 0x05D6
RAV_COINS = range(0x384, 0x38F)  # (the objects its click counts as money, 76F31h and 76F97h)
ELDER_BRAIN_TANK = 1339  # (its object: an attack on it runs the script that breaks it, hit or miss: "misses ?", issue 2120)
RAV_THING_OBJECT = 0x67D6  # (each map thing's object number: the 25h-byte records' +1Bh, SL's +1Ah)
# A lock failed (locks.py; DSCLOG2's LOCK_SITE, site 241): LOCK_BARRED's offset in the tail, the header's +2114,
# and the checks it put out of reach, +2116
LOCK_OFF, LOCK_BARS = 2114, 2116
# The Effects screen's mod lines (DSCLOG2's EF_CHARGES, EC_MOD: SL's from its STATS): EF_STATS' offset in the tail,
# the header's +2134, EF_STATS_SIZE bytes a party member (Enlarge's level, the armour spells' AC, EF_NO_AC none),
# and the lines named by them or by Reflected Image, +2136
EF_STATS_OFF, EF_MOD_LINES, EF_STATS_SIZE, EF_NO_AC = 2134, 2136, 4, -128


def ef_stats(g) -> bytes:
    """EF_STATS' bytes for party members 0-3 of game G: each its Enlarge's level (the game's 608h:52h sum, 0 none;
    g.enlarge_level) and the AC Barkskin, Flesh Armor and Magical Vestments give it (g.armour_spells_ac: the
    sequel's AC routine 85BA7h works them out as SL's 7C557h), EF_NO_AC without one."""
    out = b""
    for member in range(4):
        rec = g.creature(member)
        if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME]:
            out += struct.pack("<B3b", 0, EF_NO_AC, EF_NO_AC, EF_NO_AC)
            continue
        armour = g.armour_spells_ac(member)
        out += bytes([max(0, min(255, g.enlarge_level(member)))])
        out += struct.pack("<3b", *(max(-127, min(127, armour[e])) if e in armour else EF_NO_AC
                                    for e in (game.EFFECT_BARKSKIN, game.EFFECT_FLESH_ARMOR, game.EFFECT_VESTMENTS)))
    return out
# The transferred party's ceramic pieces (_ceramics_pass): the roster places whose share was paid, a bit each
# (ravtransfer.place_bit: place 32 bit 0), in the game's number 164 (the scripts use 0-150; the Loader 160-163, 198, 199), paid only in
# a game's first CERAMICS_DAYS days (the game's clock, from 0 at a new game's start)
CERAMICS_PAID = 164
CERAMICS_DAYS = 1
RAV_START_MONEY = 5000  # (a new game's money: a transferred party's own takes its place)
STOCK_INTERVAL = 1.0  # (seconds between looks for a saved game's sellers without the new items: shopstock)


# Fuller starting gear (startgear.py, on DSCLOG2's GEAR_DONE: site 85) from the sequel's own plain items:
# OBJEX.GFF's item records (17h bytes: the picture, the value at +6, the type at +0Ah, the name at +14h; in no
# list, no slot), by weapon kind (specialize.KINDS) in the order tried, each a material the classes may use
# (restrict.usable): club (type 29, wood), mace (67, bone), dagger (72, obsidian), quarterstaff (85),
# chatkcha (25, obsidian), sling (93), and for a weapon spec long sword (73, obsidian), axe (48, obsidian),
# great axe (51), pick (79, stone), polearm (80), gythka (52), cahulaks (24), bow (18: a Battle Dancer's, with the
# sequel's Arrows: rav_arrows); no short sword (the sequel has none of its own). Its leather ("Armor", of leather:
# type 32 for the chest, 3 the arms, 64 the legs; its armour types come in fives, 1-5 worn on the arms, 30-34
# on the chest, 62-66 on the legs, as a new fighter wears them), and a cloak (type 28, object 1615) for the kits
# that hide. An item's name number is its line in RESOURCE.GFF's TEXT 1000 counted from 1.
def _rav_item(hexed: str) -> bytes:
    return bytes.fromhex(hexed)


RAV_PLAIN: Dict[int, Tuple[Tuple[int, bytes], ...]] = {
    1: ((29, _rav_item("9ffd00000f2701000f271d0000000000000004ff210000")),),   # club (object 609)
    4: ((67, _rav_item("9efd00000f2718000f27430000000000000004ff1c0000")),),   # mace (610)
    2: ((72, _rav_item("9cfd00000f270a000f27480000000000000004ff1d0000")),),   # dagger (612)
    8: ((85, _rav_item("a3fd00000f2701000f27550000000000000004ff320000")),),   # quarterstaff (605)
    12: ((25, _rav_item("40fd00000f2701000f27190000000000000004ff170000")),),  # chatkcha (704)
    14: ((93, _rav_item("3ffd00000f2701000f275d0000000000000004ff350000")),),  # sling (705)
    0: ((73, _rav_item("9afd00000f274b000f27490000000000000004ff1a0000")),),   # long sword (614)
    5: ((48, _rav_item("8bfd00000f2719000f27300000000000000005ff1f0000")),),   # axe (629)
    6: ((51, _rav_item("a0fd00000f2732000f27330000000000000005ff200000")),),   # great axe (608)
    7: ((79, _rav_item("8cfd00000f2732000f274f0000000000000006ff220000")),),   # pick (628)
    9: ((80, _rav_item("a2fd00000f271e000f27500000000000000004ff190000")),),   # polearm (606)
    10: ((52, _rav_item("99fd00000f2706000f27340000000000000004ff160000")),),  # gythka (615)
    11: ((24, _rav_item("9dfd00000f270c000f27180000000000000004ff310000")),),  # cahulaks (611)
    13: ((18, _rav_item("44fd00000f271e000f27120000000000000004ff340000")),),  # bow (700): a Battle Dancer's
}


def rav_arrows(template: bytes) -> bytes:
    """weaponchoice.arrows' for the sequel: its own Arrows (object 701, 24 of them: ravarrows.PLAIN_ARROWS), the
    bow's mate in a Battle Dancer's starting gear (startgear), as Shattered Lands gives it."""
    from . import ravarrows
    return ravarrows.PLAIN_ARROWS


RAV_LEATHER = ((game.EQUIP_SLOTS.index("chest"), _rav_item("d6fc00000f2718000f27200000000000000004ff450000")),
               (game.EQUIP_SLOTS.index("arm"), _rav_item("d1fc00000f2714000f27030000000000000004ff450000")),
               (game.EQUIP_SLOTS.index("legs"), _rav_item("ccfc00000f2714000f27400000000000000004ff450000")))
RAV_CLOAK = _rav_item("b1f900000f2701000f271c0000000000000004ff260000")


# and with the mod's new items (ravgear's, made with its picture: GD.new_items, the "new_items" setting), its
# obsidian mace (the sequel's type 74, ravgear.PLAIN's): a fire cleric's, as in Shattered Lands
RAV_PLAIN_NEW: Dict[int, Tuple[Tuple[int, bytes], ...]] = {
    4: ((74, _rav_item("2aa800000f2728000f274a0000000000000004ff1c0000")),),  # obsidian mace (ravgear's)
}


def rav_weapon(gd, sheet: bytes, kind: int, read):
    """startgear._weapon's for the sequel: a plain weapon of KIND the character can use (RAV_PLAIN, then
    RAV_PLAIN_NEW's with the new items), as (record, (type, ...)); None if there is none."""
    from . import startgear
    new = RAV_PLAIN_NEW.get(kind, ()) if getattr(gd, "new_items", True) else ()
    for type_, rec in RAV_PLAIN.get(kind, ()) + new:
        if startgear.can_use(gd, sheet, type_, read(type_)):
            return rec, (type_, 0, 0, 0)
    return None


# Picking pockets (pickpocket.pocket_sized): the sequel's item types keep Shattered Lands' weight byte (SL's
# word +4, the sequel's +2). The Loader's copy of OBJEX.GFF gives every carried type its weight (ravager.RAV_WEIGHTS:
# SSI left 71 of 102 at 0, its dagger, long sword, shield and armour alike: 2026-11-26, the Caravan Master's
# Obsidian Longsword lifted), so a type goes by its weight (MAX_WEIGHT or less), as in SL. One still at 0 (furniture,
# doors, a monster's weapon; or the copy made with RAV_SKIP=weights) goes by its kind: no shield nor armour, a
# weapon whose damage is RAV_POCKET_DAMAGE or less at most (a dagger's 1d4, darts, a sling: not a long sword's
# 1d8), anything else (rings, amulets, potions, scrolls) small.
RAV_POCKET_DAMAGE = 4


def rav_pocket_sized(typ: bytes) -> bool:
    from . import pickpocket, restrict
    weight, = struct.unpack_from("<H", typ, pickpocket.TYPE_WEIGHT)
    if weight:
        return weight <= pickpocket.MAX_WEIGHT
    if restrict.is_shield(typ) or typ[restrict.TYPE_KIND_FLAGS] & restrict.ARMOUR:
        return False
    if typ[0] & pickpocket.WEAPON_KINDS:
        return typ[0x0C] * max(1, typ[0x0D]) <= RAV_POCKET_DAMAGE
    return True


# The sequel's item types whose going is ordinary, for the missing-item watch (itemwatch.py: Shattered Lands'
# USED_UP, SPELL_MADE, BROKEN), by reports/wake-of-the-ravager-item-weights.md's table: arrows (6, 7), coins,
# keys, fruit and orbs (9), gems, berries and vouchers (14), scrolls, spellbooks and rods (77), psionic
# powerstones (78); the spells' Flameblade (47), Rainbow (87), Shillelagh (90) and Spirit hammer (95); a
# Broken Weapon (21)
RAV_USED_UP = frozenset((6, 7, 9, 14, 77, 78))
RAV_SPELL_MADE = frozenset((47, 87, 90, 95))
RAV_BROKEN = frozenset((21,))

# Defilers' scrolls in the sequel (defilerscrolls.py, rebound by rav_items): the sequel's objects whose records
# (OBJEX.GFF's RDFF, its character sheet's classes) have the defiler's class: the Lord Warrior (3), El (6),
# Fermin (160), the Defiler (369), the Yuan-ti (434), Solurnis (436) and Raenika (496); and 363, the number the
# running game gives the Pyramid's five Defilers (placed as 369; seen so in the stock game too, 2026-11-27, though
# 363 has no record of its own). The scroll is the
# sequel's kind that teaches (a 310xx object: the game teaches the spell its power names, DSCLOG2's NS_SCROLL
# for the new ones): a spellbook of its 1st-level book object, which no defiler carries, so one object serves
# every spell as Shattered Lands' scroll object does; 3000 a level, as its books
RAV_DEFILER_OBJECTS = frozenset((3, 6, 160, 363, 369, 434, 436, 496))
RAV_BOOK_OBJECT = 31002
RAV_BOOK_TYPE, RAV_BOOK_NAME, RAV_BOOK_SIZE_BYTE = 77, 4, 5  # (its record's type, name and +12h: the game's book's)
RAV_ITEM_SPELL, RAV_ITEM_POWER, RAV_ITEM_SIZE_BYTE = 0x02, 0x10, 0x12


def rav_book(spell: int, price: int) -> bytes:
    """A spellbook item teaching SPELL, priced PRICE, as the game's own book object's record (in no list and no
    slot): its object, the spell + 1 at +2 and in its power (+10h), the link and contents 9999 (none)."""
    rec = bytearray(ravager.ITEM_SIZE)
    struct.pack_into("<h", rec, 0, -RAV_BOOK_OBJECT)
    struct.pack_into("<H", rec, RAV_ITEM_SPELL, spell + 1)
    struct.pack_into("<H", rec, game.ITEM_NEXT, game.NO_ITEM)
    struct.pack_into("<H", rec, 0x06, price)  # (the price: itemwatch.ITEM_VALUE)
    struct.pack_into("<H", rec, 0x08, game.NO_ITEM)  # (a container's contents: none)
    struct.pack_into("<H", rec, RAV_ITEM_TYPE, RAV_BOOK_TYPE)
    struct.pack_into("<H", rec, RAV_ITEM_POWER, spell + 1)
    rec[RAV_ITEM_SIZE_BYTE], rec[RAV_ITEM_SLOT] = RAV_BOOK_SIZE_BYTE, 0xFF
    struct.pack_into("<H", rec, ravager.ITEM_NAME, RAV_BOOK_NAME)
    return bytes(rec)


def rav_items() -> Dict[object, Dict[str, object]]:
    """The modules' names rebound for looting and selling in the sequel (apply_layout), and for fuller
    starting gear (startgear's items: the sequel's)."""
    from . import defilerscrolls, icons, itemgate, itemwatch, locks, loot, pickpocket, ring, startgear, stuckwalk, \
        weaponchoice
    words = {"FREE_THINGS": RAV_FREE_THINGS, "THINGS_USED": RAV_THINGS_USED, "FREE_ITEMS": RAV_FREE_ITEMS}
    return {ring: dict(words), itemgate: dict(words),
            # (a lock failed: the map things' object numbers and places, SL's 6694h + 1Ah and 669Dh, 32 bytes
            # apart: ravds' 66AEh -> 67D6h, and RAV_POSITIONS)
            locks: {"THING_OBJECT": RAV_THING_OBJECT, "POSITIONS": RAV_POSITIONS, "THING_SIZE": RAV_POSITION_SIZE},
            # (a scripted walk a save left standing: the sequel's table of creatures' own scripts, 3F49:08A7h)
            stuckwalk: {"TABLE_SEG": RAV_WALK_SEG, "TABLE_OFF": RAV_WALK_OFF, "POSITIONS": RAV_POSITIONS,
                        "POSITION_SIZE": RAV_POSITION_SIZE},
            # (picking pockets: none of Shattered Lands' people or weapons, its type and name numbers the
            # sequel's others)
            pickpocket: {"LIFTABLE_TYPES": (), "LIFTABLE_NAMES": {}, "OWN_POCKETS": (),
                         "pocket_sized": rav_pocket_sized},
            sell: {"QUEST_OBJECTS": frozenset({608, 628, 841, 30050}), "SEQUEL": True,
                   "SHOP_FLAG": 0x143D, "FLAG_SIZE": 1, "SELL_RATE": (0x3E71, 0x34), "ON_SHOW": (0x3E71, 0xB44),
                   "WINDOWS": 0xA105, "MERCHANT": 0x1A30},
            loot: {"OPEN": RAV_LOOT_OPEN, "STATUS_GONE": RAV_DEAD_STATUS + (8,), "COINS": RAV_COINS},
            icons: {"fit": lambda gd, item: None},
            startgear: {"LEATHER": RAV_LEATHER, "CLOAK": RAV_CLOAK, "_weapon": rav_weapon,
                        "HANDS": game.WEAPON_HANDS},
            weaponchoice: {"arrows": rav_arrows},
            itemwatch: {"USED_UP": RAV_USED_UP, "SPELL_MADE": RAV_SPELL_MADE, "BROKEN": RAV_BROKEN, "HAY_GEM": None},
            defilerscrolls: {"DEFILER_OBJECTS": RAV_DEFILER_OBJECTS, "SCROLL_OBJECT": RAV_BOOK_OBJECT,
                             "WIZARD_SPELLS": range(0, ravager.RAV_WIZARD_LAST + 1), "MOST_LEVEL": 9,
                             "NEW": tuple(ravspells.SPELLS), "MAKE": rav_book, "DEAD_STATUS": RAV_DEAD_STATUS}}


def _layout_holders() -> Tuple[object, ...]:
    """The modules whose names apply_layout rebinds by the profile (layout()): game.py, the dice log's
    header signature and the mod's sheet bytes' holders (MOD_BYTES). Every other module reads those
    names through game (game.NAME at the time of use), never a copy of its own: a copy would keep
    Shattered Lands' value in the sequel, or, the same name and value by chance, be rebound unasked
    (the code audit's S1; test_ravlog.LayoutHolderTests)."""
    return (game, dicelog) + tuple(dict.fromkeys(module for module, _ in MOD_BYTES.values() if module is not game))


_SAVED: List[Tuple[object, str, object]] = []  # (module, name, Shattered Lands' value) as apply_layout found them


def rav_xp_share(sheet: bytes) -> int:
    """A sequel sheet's share of RAV_XP_CAP (ravager.xp_share: its classes, levels and race, at the sequel's
    offsets), for tracker.SHARE."""
    classes = sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3]
    levels = sheet[game.SHEET_LEVELS:game.SHEET_LEVELS + 3]
    return ravager.xp_share(classes, levels, sheet[game.SHEET_RACE] == game.HUMAN)


def apply_layout() -> int:
    """game.py's values, and the copies dsloader's modules imported (by the same name, the same value),
    rebound to the sequel's; dicelog's header signature too. Returns how many names were rebound."""
    if _SAVED:
        return 0
    profile = dict(layout(), HDR_SIG=HDR_SIG)
    originals = {name: getattr(game, name) for name in profile if hasattr(game, name)}
    originals["HDR_SIG"] = dicelog.HDR_SIG
    for name, (module, sl_name) in MOD_BYTES.items():
        originals.setdefault(name, getattr(module, sl_name))
    for module in _layout_holders():
        for name, value in profile.items():
            if name in vars(module) and vars(module)[name] == originals.get(name):
                _SAVED.append((module, name, vars(module)[name]))
                setattr(module, name, value)
    from . import combatlog  # (the panel's and the labels' colours: the sequel's palette, PALETTE_LAST)
    _SAVED.append((combatlog, "LAST", combatlog.LAST))
    combatlog.LAST = PALETTE_LAST
    from . import sizes  # (the creature size rule: the sequel's monsters and spell numbers)
    _SAVED.append((sizes, "TABLE", sizes.TABLE))
    _SAVED.append((sizes, "SPELLS", sizes.SPELLS))
    _SAVED.append((sizes, "PERSON_ONLY", sizes.PERSON_ONLY))
    _SAVED.append((sizes, "SHILLELAGH_TYPE", sizes.SHILLELAGH_TYPE))
    _SAVED.append((sizes, "HAMMER_TYPE", sizes.HAMMER_TYPE))
    _SAVED.append((sizes, "FLAME_TYPE", sizes.FLAME_TYPE))
    sizes.TABLE, sizes.SPELLS, sizes.PERSON_ONLY = sizes.RAV_NAMES, sizes.RAV_SPELLS, frozenset()
    from . import immunity  # (the spell immunity tests: the sequel's effect numbers and rules)
    _SAVED.append((immunity, "RULES", immunity.RULES))
    immunity.RULES = immunity.RAV
    sizes.SHILLELAGH_TYPE, sizes.HAMMER_TYPE = sizes.RAV_SHILLELAGH_TYPE, sizes.RAV_HAMMER_TYPE
    sizes.FLAME_TYPE = sizes.RAV_FLAME_TYPE
    from . import specialize  # (weapon specialization: the sequel's item types' kinds, DSCLOG2's
    for name, value in (("KIND_OF_TYPE", ravager.rav_kinds()),  # KIND_OF_TYPE and SPEC_KINDS_OWN)
                        ("CONJURED_KINDS", ravager.rav_spec_kinds())):
        _SAVED.append((specialize, name, getattr(specialize, name)))
        setattr(specialize, name, value)
    from . import kits  # (the kits' saves: the sequel's charms and its wizards' and priests' spells, 0-EAh;
    for name, value in (("CHARMS", RAV_CHARMS), ("SPELL_LAST", RAV_SPELL_LAST), ("POISON_POWER", RAV_POISON_POWER)) + RAV_KIT_SPELLS:  # the cures')
        _SAVED.append((kits, name, getattr(kits, name)))
        setattr(kits, name, value)
    _SAVED.append((dicelog, "SPELL_HANDLER_RETURNS", dicelog.SPELL_HANDLER_RETURNS))  # (the cures' lines)
    dicelog.SPELL_HANDLER_RETURNS = RAV_SPELL_HANDLER_RETURNS
    _SAVED.append((dicelog, "CHECK_MODS", dicelog.CHECK_MODS))  # (an ability check's modifiers: in its data segment)
    dicelog.CHECK_MODS = RAV_CHECK_MODS
    _SAVED.append((dicelog, "DISPEL_ROLL_RETURN", dicelog.DISPEL_ROLL_RETURN))  # (Dispel Magic's chance line)
    dicelog.DISPEL_ROLL_RETURN = RAV_DISPEL_ROLL_RETURN
    _SAVED.append((dicelog, "ABJURE_ROLL_RETURN", dicelog.ABJURE_ROLL_RETURN))  # (Abjure's line)
    dicelog.ABJURE_ROLL_RETURN = RAV_ABJURE_ROLL_RETURN
    _SAVED.append((dicelog, "TURN_ROLL_RETURN", dicelog.TURN_ROLL_RETURN))  # (the game's own Turn Undead's line)
    dicelog.TURN_ROLL_RETURN = RAV_TURN_ROLL_RETURN
    _SAVED.append((dicelog, "SUMMON_ROLL_RETURN", dicelog.SUMMON_ROLL_RETURN))  # (a summoning spell's pick)
    _SAVED.append((dicelog, "SUMMON_CREATURES", dicelog.SUMMON_CREATURES))
    dicelog.SUMMON_ROLL_RETURN, dicelog.SUMMON_CREATURES = RAV_SUMMON_ROLL_RETURN, RAV_SUMMON_CREATURES
    _SAVED.append((dicelog, "IMAGE_SPELL_RETURN", dicelog.IMAGE_SPELL_RETURN))  # (Mirror Images against a spell)
    _SAVED.append((dicelog, "IMAGE_VANISH", dicelog.IMAGE_VANISH))
    dicelog.IMAGE_SPELL_RETURN, dicelog.IMAGE_VANISH = RAV_IMAGE_SPELL_RETURN, RAV_IMAGE_VANISH
    _SAVED.append((dicelog, "CREATION_ABILITY_RETURN", dicelog.CREATION_ABILITY_RETURN))  # (the creation die's 4d4)
    dicelog.CREATION_ABILITY_RETURN = RAV_CREATION_ABILITY_RETURN
    for module, names in RAV_TARGETING.items():  # (Tab, the ring, the chance under the pointer)
        for name, value in names.items():
            _SAVED.append((module, name, getattr(module, name)))
            setattr(module, name, value)
    for module, names in RAV_FIGHT_KEYS.items():  # (R's squares in reach, F10 after the last step)
        for name, value in names.items():
            _SAVED.append((module, name, getattr(module, name)))
            setattr(module, name, value)
    _SAVED.append((journal, "REGIONS", journal.REGIONS))  # (the Journal tab's headings: the sequel's regions)
    journal.REGIONS = REGIONS
    from . import quests, ravquests  # (the Journal tab's quests: the sequel's table and its saves' chunks)
    for name in ("QUESTS", "BY_KEY", "SAVE_FLAGS", "SAVE_NUMBERS", "SAVE_LONGS"):
        _SAVED.append((quests, name, getattr(quests, name)))
        setattr(quests, name, getattr(ravquests, name))
    _SAVED.append((quests, "GAME", quests.GAME))  # (the readings kept for later and the Journal's new entries say they are the sequel's: #742)
    quests.GAME = quests.WOTR
    for name, value in (("TSR_LEARN_READ", SH_LEARN_READ), ("TSR_LEARN_SPELL_HI", SH_LEARN_SPELL_HI),
                        ("TSR_EF_WIDE", SH_EF_WIDE)):
        _SAVED.append((dicelog, name, getattr(dicelog, name)))  # (a Shinobi's scroll, the wide view: DSCLOG2's own header)
        setattr(dicelog, name, value)
    for module, names in rav_items().items():  # (looting with T, selling with S: the item lists' words)
        for name, value in names.items():
            _SAVED.append((module, name, getattr(module, name)))
            setattr(module, name, value)
    from . import tracker  # (the XP cap the party's XP is held at: the sequel's, DSCLOG2's LEVEL_ROOM)
    _SAVED.append((tracker, "CAP", tracker.CAP))
    _SAVED.append((tracker, "SHARE", tracker.SHARE))
    _SAVED.append((tracker, "FALLEN", tracker.FALLEN))
    tracker.CAP, tracker.SHARE = ravager.RAV_XP_CAP, rav_xp_share
    tracker.FALLEN = {RAV_DEAD_STATUS[0]: "is dying", RAV_DEAD_STATUS[1]: "has died"}
    from . import kalzith  # (dying and dead: the sequel's 4 and 7, SL's 4 and 5; aging.kill's dead)
    _SAVED.append((kalzith, "DEAD_STATUS", kalzith.DEAD_STATUS))
    kalzith.DEAD_STATUS = RAV_DEAD_STATUS
    from . import stealth  # (hiding in shadows: the sequel's positions, regions, footprint, dying and dead)
    for name, value in (("POSITIONS", RAV_POSITIONS), ("POSITION_SIZE", RAV_POSITION_SIZE),
                        ("OUTDOORS", RAV_OUTDOORS), ("BUILDINGS", TYR_BUILDINGS), ("INDOOR_TILES", {}), ("SUN_ONLY", frozenset()), ("LIGHT_OFFSET", 20000),
                        ("STATUS_GONE", RAV_DEAD_STATUS),
                        ("SHEET_FOOTPRINT", ravager.sheet_field(stealth.SHEET_FOOTPRINT))):
        _SAVED.append((stealth, name, getattr(stealth, name)))
        setattr(stealth, name, value)
    return len(_SAVED)


def rebind(name: str, value: int) -> None:
    """One more of game.py's names (and its imported copies) set to VALUE while the sequel is attached,
    put back by restore_layout (SPELLS_SEG: its value depends on the game's load segment)."""
    old = getattr(game, name)
    for module in _layout_holders():
        if name in vars(module) and vars(module)[name] in (old, value):
            if not any(m is module and n == name for m, n, _ in _SAVED):
                _SAVED.append((module, name, vars(module)[name]))
            setattr(module, name, value)


def restore_layout() -> None:
    """Shattered Lands' values back where apply_layout changed them."""
    while _SAVED:
        module, name, value = _SAVED.pop()
        setattr(module, name, value)


# The sequel's item types are 15-byte records (SL's 20): SL's with its words at +2, +4 and +6 narrowed to
# bytes and its last byte gone; from SL's +8 on (material, rate of fire, damage dice, flags, the icon,
# AC) the same, one for one (SL's type 1 and the sequel's 18, the same item, side by side, 2026-11-20).
TYPE_SIZE = 15
RAV_DEAD_STATUS = (4, 7)  # a creature's status (+14h): dying, dead (SL's 4, 5)
# Each map object's x, y (16ths of a square), 25h bytes apart (the attack's set-up reads them for the
# attacker SI and the target DI: 5C8B7h; SL's 669Dh, 32 apart)
RAV_POSITIONS, RAV_POSITION_SIZE = 0x67C5, 0x25
# The creatures' own scripts (stuckwalk's table: SL's 3972:08AAh), 13h bytes an object as SL's; the walk's
# order (15) stored at 1E194h ("mov word es:[bx+8A7h],0Fh", SL's 1B047h)
RAV_WALK_SEG, RAV_WALK_OFF = 0x3F49, 0x08A7
# The game's global numbers (SL's game.NUMBERS_PTR 1356h): a far pointer at DS:15F6h to the 200 words a save
# keeps as SAVE chunk 31 (SL's 30). The journal's head goes in the last two (journal.NUMBERS), as in SL: the
# sequel's scripts (all 350) use 0-150 (tests/test_journal.py: RavScriptNumbersTests).
# They are the save table's copies (written only at 70B95h, 0 in a new game till its first save or load): the
# live ones are game.flags_pointer and numbers_pointer's, 2E8h:34Bh and 347h
RAV_FLAGS_PTR, RAV_NUMBERS_PTR = ADDRESSES["FLAGS_PTR"], ADDRESSES["NUMBERS_PTR"]
RAV_NUMBERS_CHUNK = ("SAVE", 31)
# The regions under the open sky (stealth.daylight), by each RGNxx.GFF's own name (its RNME): forest
# (Humbleton Forest), Tyr (its streets; its buildings' floors aren't told apart yet), Jann (the Jann
# tribe's desert), Silt Giants (the Silt Sea islands), Cloud and Limbo. The rest are under a roof or
# underground: VA Headquarters, Pyramid, Yuan-ti Tunnels, El's Temple, Mines1-3, Mosaic, Volcano
# Levels 1-3, Crypt, Cosmos, UnderTyr.
RAV_OUTDOORS = frozenset((0x01, 0x32, 0x3B, 0x41, 0x42, 0xFF))
# The squares in reach shown and hidden with R, and F10 taking a move back after its last step (squares.py,
# moveback.py; DSCLOG2's SQUARES, VIEW_REDRAW and F10_PIN): the sequel's live walk map, DS:0538h (SL's 0556h:
# ravds, five uses agree; the walls' cells C0h, a cell no one walks into 40h), a creature's movement points
# and its turn's flags, words at the load + 3C4Fh (selector 308h) +22Eh and +1D8h (the step routine 5D8C9h-
# 5D8F1h: SL's 37BDh +22Bh and +1D5h, the step 10 or 14 from DS:0551h), its swings this round and attack
# commands this turn, bytes there at +184h and +1AEh (SL's +181h, +1ABh: their only such reads); F10's
# turn's own points and first square, DS:4258h, 425Ah (y), 425Ch (x) (F10 at 1EC05h: SL's 4964h, 4966h,
# 4968h), the map things' standing still (bit 20h of +0, 1F3FCh) and feet; a walk's next step and steps
# left, the load + 3F49h (selector 388h) +374h a thing x 1Ch and +8A7h x 13h (SL's 3972h +377h, +8AAh: each
# their commonest use); the effects that pin, Paralyzed 69 and Cannot Move 66 (826F6h, SL's 34 and 51). DSCLOG2's
# header past the quick saves' (+1922 VIEW_REDRAW, +1924 SQUARES_ON, +1926 LIGHT's offset: DSCLOG's +242,
# +1890, +236), LIGHT made in the sequel's colours (RED_FIRST to RED_LAST: its 1-31 cycle).
FK_VIEW_REDRAW, FK_SQUARES_ON, FK_LIGHT = 1922, 1924, 1926
RAV_NIGHT_OFF, NIGHT_HDR_END = 2138, 2140  # DSCLOG2's NIGHT_OFF (NIGHT_ON's offset in the tail), its header's end then
RAV_FESTIVAL_DAY, FESTIVAL_HDR_END = 2140, 2142  # DSCLOG2's FESTIVAL_DAY (the shops' festival discount), its header's end then
RAV_RW_OFF, RW_HDR_END = 2142, 2144  # DSCLOG2's RW_OFF (RW_NOW's offset in the tail, RW_LAST after it), its header's end then
RAV_STORM_OFF, STORM_HDR_END = 2174, 2176  # DSCLOG2's STORM_OFF (ST_IN's offset in the tail), its header's end then
RW_BITS, RW_TO_HIT = 512 // 8, 5  # (Reverse Winds' marks, a bit a combatant; DSCLOG2's RW_TO_HIT)
# The night tint's open maps and roofed floors (nighttint.NightTint's OUTDOORS and INDOOR_TILES): Humbleton's map
# (region 1) holds the forest and, in its west corner (x 0-23, y 0-56), Ptar's cave, whose floors (tiles 132-177)
# are the cave's alone (RGN001's MAP, 2026-12-01; Codex's review of #497). Tyr's shops' floors are its yards' dirt
# tiles, so their bounds determine whether the party is under a roof.
# Inclusive tile rectangles, each building from its back wall's foot to its front wall's, traced from RGN032's map drawn
# with its blocked squares (GMAP's 80h and 40h): every room is in one, the alleys, the yard at 89-97 x 80-83 and the
# market's stalls and tent are not. Nor are the two rows behind a house, which its back wall's picture covers: the
# street goes on there (the whole street turned amber at night as the party passed behind a house, 2026-12-30).
TYR_BUILDINGS = {0x32: (
    (1, 0, 21, 23), (23, 0, 45, 29), (46, 0, 55, 19), (56, 0, 67, 19), (68, 5, 78, 19),
    (82, 0, 97, 32), (98, 0, 107, 24), (108, 0, 117, 19), (118, 0, 125, 11),  # (the templars' offices)
    (1, 33, 13, 45), (50, 29, 70, 74), (62, 26, 78, 36),
    (85, 39, 96, 45), (96, 42, 107, 45), (85, 46, 107, 47), (80, 48, 116, 76), (117, 57, 120, 72),
    (60, 82, 69, 96), (81, 82, 88, 96), (89, 86, 97, 96), (98, 82, 126, 96),
    (1, 72, 14, 96), (15, 77, 21, 92),  # (the bath house)
)}
RAV_NIGHT_OUTDOORS = RAV_OUTDOORS - {0x01}
RAV_NIGHT_INDOOR = {0x01: frozenset(range(132, 178))}
RAV_CYCLED = frozenset(range(32))  # the colours the sequel cycles (1-5 blue, 6-10 violet, 11-15 green, 16-23 fire,
# 24-31 water: ravshine) and black: the night pass keeps them
FK_SQUARE_DRAWS, FK_F10_MOVES, FK_F10_KEPT, FK_MARK_DRAWS = 1928, 1930, 1932, 1934
# The walkers' dust (DSCLOG2's DUST, dust.py's): its header's DUST_ON (+1972, the Loader's: 1 once LIGHT is made), the
# puffs raised (+1974) and its signature (+1976, DUST_SIG_WORD: a helper before DUST has its code there)
DUST_ON, DUST_PUFFS, DUST_SIG, DUST_SIG_WORD = 1972, 1974, 1976, 0x7544
DUST_LEAST = 0.2  # (dust.is_ground's least value here: Tyr's dirt, 56,44,28 to 85,73,52, is darker than SL's sand)
# The see-through figures (DSCLOG2's SEE-THROUGH FIGURES, ghost.py's): its header's GHOST_SEG (+1984, the block of
# pixels in upper memory: 0 none), GHOST_ON (+1986, the Loader's), the offsets of BLEND, REP and GHOST_TAB in the far
# block (+1988, +1990, +1992) and the figures drawn so (+1994)
GHOST_SEG, GHOST_ON, GHOST_BLEND, GHOST_REP, GHOST_TAB, GHOST_DRAWS = 1984, 1986, 1988, 1990, 1992, 1994


class RavGhosts(ghost.Ghosts):
    """ghost.Ghosts on the sequel: its stable colours (32-255; it cycles 1-31), its effects (Invisible 53, Detect
    Invisible 25) and the tables in DSCLOG2's far block."""
    TSR_ON = GHOST_ON
    FIRST, LAST, CYCLED = 32, 255, (range(1, 32),)
    INVISIBLE, DETECT = 53, 25

    def places(self, guest, tsr_hdr):
        seg, = struct.unpack("<H", guest.read(tsr_hdr + GHOST_SEG, 2))
        far, = struct.unpack("<H", guest.read(tsr_hdr + rings.TSR_FAR_SEG, 2))
        if not seg or not far:
            return None
        blend, rep, tab = struct.unpack("<HHH", guest.read(tsr_hdr + GHOST_BLEND, 6))
        return far * 16 + blend, far * 16 + rep, far * 16 + tab


DUST_LIGHTER = 0.2  # (and less toward white than SL's 0.45, which made it near white there: a step up its ramp)
RAV_FIGHT_KEYS = {
    aoo: {"TSR_AOO_PAIRS_OFF": 2030, "TSR_SQ_AOO_OFF": 2032, "PAIRS_IN_TAIL": True, "REACT_SEG": 0x3E71,
          "REACT_OFF": 0xB1A, "POSITIONS": RAV_POSITIONS, "POSITION_SIZE": RAV_POSITION_SIZE},
    squares: {"TSR_SQUARES_ON": FK_SQUARES_ON, "TSR_LIGHT": FK_LIGHT, "WALK_MAP": 0x0538, "POINTS_SEG": 0x3C4F,
              "POINTS_OFF": 0x22E, "FLAGS_OFF": 0x1D8, "POSITIONS": RAV_POSITIONS, "POSITION_SIZE": RAV_POSITION_SIZE,
              "LIGHT_FIRST": 32, "LIGHT_LAST": 255, "LIGHT_LEAST": DUST_LEAST,
              "LIGHT_LIGHTER": DUST_LIGHTER},
    moveback: {"POINTS_SEG": 0x3C4F, "POINTS_OFF": 0x22E, "FLAGS_OFF": 0x1D8, "ATTACKS_OFF": 0x184,
               "COMMANDS_OFF": 0x1AE, "START_POINTS": 0x4258, "START_Y": 0x425A, "START_X": 0x425C,
               "MAP_RECORD": 0x67BB, "MAP_SIZE": RAV_POSITION_SIZE, "POSITIONS": RAV_POSITIONS,
               "WALK_SEG": 0x3F49, "WALK_STEP": 0x374, "WALK_LEFT": 0x8A7, "PINNING": (69, 66)},
    shadows: {"TSR_VIEW_REDRAW": FK_VIEW_REDRAW},
    covered: {"HELD": 0x1A34, "HELD_THING": 0x1A32},
    usable: {"DRAW_LIST": 0x67B7, "DRAW_COUNT": 0x264E, "DRAW_MOST": 2000, "MAP_OBJECT": 0x1B,
             "SCENERY_PEOPLE": {13: "Sirah", 114: "Reyhan", 175: "Aleka", 264: "Kimindi",
                                **{n: usable.TALKERS[n] for n in range(5900, 5910)}},
             "TRIGGERS_PTR": 0x40C0, "HEADS_SEG": 0x3C10, "STATUS_DEAD": 7, "HOSTILE_SIDES": 0xF80,
             "DOOR_TYPES": (41,), "BODIES": (2200,), "NAMELESS": {}},
}
TYPE_FIELDS = {0: 0, 2: 1, 4: 2, 6: 3, **{sl: sl - 4 for sl in range(8, 19)}}  # SL's offset -> the sequel's
RING_THINGS = 0x141  # (the things DSCLOG2 rings, its MAP_COUNT; RING_TAB's bytes past them are clicknear.py's list)
TYPES_SHOWN = 256  # (the types a read of the table may name: SL's layout served for this many)


def sl_type(record: bytes) -> bytes:
    """One of the sequel's item type records (TYPE_SIZE bytes) in Shattered Lands' layout (20 bytes)."""
    out = bytearray(game.ITEM_TYPE_SIZE)
    for sl, wotr in TYPE_FIELDS.items():
        if wotr < len(record):
            out[sl] = record[wotr]
    return bytes(out)


class ReadOnlyGuest:
    """The game's memory as GUEST has it, every write dropped (and counted in `dropped`), and the item
    type table read in Shattered Lands' layout (sl_type): the code shared with Shattered Lands reads
    its fields by their offsets there."""

    def __init__(self, guest):
        self.guest = guest
        self.dropped = 0
        self.ds: Optional[int] = None  # (set by RavDiceLog once the game's found: the type table's pointer)
        self.spells: bytes = b""  # the sequel's spell records in SL's table layout (spell_table), served
        self.spells_at = SPELLS_AT  #   from SPELLS_AT, where the game has nothing the dice log reads
        self.writable: List[Tuple[int, int]] = []  # (address, size): the helper's buffers a ported feature writes
        self.item_gate = None  # (the item gate, as GuestMemory's: a write to the item lists waits for it, itemgate.py)

    def _types(self) -> Optional[int]:
        if self.ds is None:
            return None
        off, seg = struct.unpack("<HH", self.guest.read(self.ds * 16 + ADDRESSES["ITEM_TYPES_PTR"], 4))
        return seg * 16 + off

    def read(self, addr: int, size: int) -> bytes:
        if CLASS_MAGIC_AT <= addr < CLASS_MAGIC_AT + len(CLASS_MAGIC):
            return CLASS_MAGIC[addr - CLASS_MAGIC_AT:addr - CLASS_MAGIC_AT + size]
        if self.spells and self.spells_at <= addr < self.spells_at + len(self.spells):
            end = min(addr + size, self.spells_at + len(self.spells))
            return self.spells[addr - self.spells_at:end - self.spells_at]
        base = self._types()
        sl_size = game.ITEM_TYPE_SIZE
        if base is not None and base <= addr < base + TYPES_SHOWN * sl_size and size > 0:
            first, last = (addr - base) // sl_size, (addr + size - 1 - base) // sl_size
            table = self.guest.read(base + first * TYPE_SIZE, (last - first + 1) * TYPE_SIZE)
            view = b"".join(sl_type(table[i * TYPE_SIZE:(i + 1) * TYPE_SIZE]) for i in range(last - first + 1))
            start = addr - base - first * sl_size
            return view[start:start + size]
        return self.guest.read(addr, size)

    def allow(self, ranges) -> None:
        """RANGES ((address, size), ...) writable from now on (those not already)."""
        for r in ranges:
            if r not in self.writable:
                self.writable = self.writable + [r]

    def write(self, addr: int, data: bytes) -> None:
        if any(start <= addr and addr + len(data) <= start + size for start, size in self.writable):
            if self.item_gate is not None and self.item_gate.covers(addr, len(data)):
                self.item_gate.open()  # (ItemsBusy: the game is changing its lists; nothing written)
            self.guest.write(addr, data)
        else:
            self.dropped += 1

    def __getattr__(self, name):  # (snapshot, the base address... the guest's own, but writes)
        return getattr(self.guest, name)


# The sequel's spells: RESOURCE.GFF's DATA 0-319, 73 bytes each, the first 32 Shattered Lands' record,
# then its name (32 bytes) and a short name. Shattered Lands' code reads the table at
# (load + SPELLS_SEG) x 16 + SPELLS_OFF + 32 x spell (SPELLS_OFF 16 bytes into the first record), so the
# view serves the records back to back from SPELLS_AT (the BIOS's ROM, which nothing here reads) and
# SPELLS_SEG is pointed there once the load segment is known (RavDiceLog.attach).
SPELLS_AT = 0xF0000
# Which classes cast which magic (a byte every 4 by class number: bit 1 wizard, bit 2 priest, as SL's
# table at load + 3800h:118h has them). The sequel has no such table: its slot routine (626B7h) asks
# whether the class can cast a wizard spell (8) and a priest spell (73h) of a routine (62B45h): wizard
# spells classes 11 and 18 (SL's preserver and the sequel's new one), priest spells those whose spheres
# (its jump table: 1-8, 13-16 and 19, the sequel's new one, all spheres) meet spell 73h's (30h: every
# priest class). The view serves those bits from CLASS_MAGIC_AT (past the spells), CLASS_MAGIC_SEG
# pointed there at attach. (Not the spheres: the dice log's caster levels for Dispel Magic aren't ported.)
CLASS_MAGIC_AT = 0xF4000 + game.CLASS_MAGIC_OFF
WIZARD_CLASSES, PRIEST_CLASSES = (11, 18), (1, 2, 3, 4, 5, 6, 7, 8, 13, 14, 15, 16, 19)
CLASS_MAGIC = bytes(b for c in range(32) for b in ((2 if c in PRIEST_CLASSES else 1 if c in WIZARD_CLASSES
                                                       else 0), 0, 0, 0))
# The sequel's spells by kind (its DATA names): wizard 0-114, priest 115-234, psionic powers 235 (0EBh,
# the caster level routine's bound) to 268 (10Ch), then the monsters' powers
RAV_PRIEST_FIRST, RAV_PSIONIC_FIRST, RAV_MONSTER_FIRST = 115, 0xEB, 0x10D
SPELL_STARTS, SPELL_STARTS_ROW, SPELL_LEVELS_MOST = 0x0656, 11, 10  # (DS bytes, a row of 11 for wizard spells then
# priest: each level's first spell, 1 to 10, then the end: 0, 12, 25 ... 111, 115; 115, 127 ... 233, 235)
SLOTS_ALL_19 = 0x13F8  # a DS byte the slot routine checks: 1 gives the party 19 of everything (SL's word 1164h)
SPELL_COUNT, SPELL_RECORD = ravager.SPELL_COUNT, ravager.SPELL_SIZE
SPELLS_END = ravhigh.SPELLS_END  # (past the mod's last, 341)


def spell_table(resources: bytes) -> Tuple[bytes, List[str]]:
    """The sequel's RESOURCE.GFF's spell records as Shattered Lands' table (32 bytes a spell), and the
    spells' names (title case, as game.title makes Shattered Lands')."""
    from . import gff
    chunks = gff.read_gff(resources)
    table, names = bytearray(), []
    for spell in range(SPELLS_END):  # (the game's, then the new spells' in the copy)
        rec = chunks.get(("DATA", spell), b"")
        table += (rec[:32] + bytes(32))[:32]
        names.append(game.title(rec[32:64].split(b"\0", 1)[0].decode("latin1").strip()) if len(rec) >= 64 else "")
    return bytes(table), names


def resources_file() -> Optional[str]:
    """The sequel's RESOURCE.GFF as the game reads it: the Loader's copy (with the spell fixes) in its
    dos folder, else the game's own (its folder found as the Loader finds it)."""
    import os
    from . import launch
    copy = os.path.join(launch.DOS_DIR, ravager.RESOURCE_COPY)
    if os.path.isfile(copy):
        return copy
    folder = ravager.find_dir(launch.load_settings().get("game_dir"))
    return os.path.join(folder, ravager.RESOURCE_FILE) if folder else None


def _sl_objects() -> Dict[Tuple[str, int], bytes]:
    """Shattered Lands' objects with the Loader's own, as its last start made them (the Loader's copy), or as the
    game's files have them. Empty if neither can be read."""
    from . import gff, icons, launch
    for folder in (launch.DOS_DIR, launch.find_game_dir()):
        try:
            with open(os.path.join(folder or "", icons.OBJECTS_FILE), "rb") as f:
                return gff.read_gff(f.read())
        except (OSError, gff.GffError):
            continue
    return {}


def new_spells_in_copy() -> Optional[bool]:
    """Whether the RESOURCE.GFF the game reads (resources_file) holds the new spells' records
    (ravspells.in_copy): asked of the file itself each time, so it is true whatever the copy was made with
    and whenever it was made. None when that cannot be told: no file found, or one that cannot be read."""
    from . import gff
    path = resources_file()
    if path is None:
        return None
    try:
        with open(path, "rb") as f:
            return ravspells.in_copy(f.read())
    except (OSError, gff.GffError):
        return None


def rules_over_copy(rules: int) -> int:
    """RULES as the sequel can take them over the copy of its files it runs on: the new spells' rule
    (game.RULE_NEW_SPELLS) held back while that copy has no record for them (new_spells_in_copy says no: one
    made at a start with the New spells box unticked, or from a file their maker could not read). DSCLOG2
    lists a new spell whenever the rule is on, and over such a copy the USE screen showed slots with no icon,
    a name read from the interrupt table and UNKNOWN for a description
    (playtest/logs/2026-12-14-new-spells-mid-game.md). The copy is made as the game starts, so the rule waits
    for the next start. With no file to ask (None), as asked."""
    if rules & game.RULE_NEW_SPELLS and new_spells_in_copy() is False:
        return rules & ~game.RULE_NEW_SPELLS
    return rules


# The sequel's item names: RESOURCE.GFF's TEXT 1000, a name a line, an item's name number the line's
# (from 1: Ar'anda's +1 long sword is 26, "Longsword"; the Draxans' 24, "Lotulis", as the game's Look box
# names it). In memory the lines end in CR NUL; the list is found by its first two names.
NAMES_START = b"Tombstone\r\x00Olive Branch\r\x00"


# The sequel's damage resistance (its routine at 85052h, not SL's kinds table): a creature's resistance
# class is the byte at +0Fh of its record (0 for people; a Giant Skeleton's 2). DS:2588h holds a word a
# class (18): the damage kinds it takes none of, its weapon kinds (crushing, edged, pointed) only from
# weapons below the magic its bits B000h say (1000h: +1 or better hurts). DS:25ACh a word for each of
# the first 7 classes: kinds it takes half of. (The routine also halves or stops some kinds for a
# creature's active resistances, its record's flags, which the Look box doesn't count.)
CREATURE_RESIST = 0x0F
RESIST_IMMUNE, RESIST_IMMUNE_COUNT = 0x2588, 18
RESIST_HALF, RESIST_HALF_COUNT = 0x25AC, 7
WEAPON_BITS, HIT_MAGIC, ANY_MAGIC = 0x38, 0xB000, 0x4000  # (the last as patched: ravager's "resist_class_magic")


def resist_percent(immune: int, half: int, kinds: int) -> int:
    """The percent of a hit with KINDS a creature of a class with these masks takes, as 85052h works it out."""
    taken = -1
    if immune & kinds & WEAPON_BITS:
        if immune & ~kinds & ANY_MAGIC or (immune & HIT_MAGIC) > (kinds & HIT_MAGIC):
            taken = 0
    elif immune & kinds:
        taken = 0
    if taken < 0:
        taken = 100
    if half & kinds:
        taken //= 2
    return taken


def resist_masks(gd, resist: int) -> Tuple[int, int]:
    """(immune, half) for resistance class RESIST, read from the running game's data segment."""
    immune = half = 0
    if 0 <= resist < RESIST_IMMUNE_COUNT:
        immune, = struct.unpack("<H", gd.guest.read(gd.ds * 16 + RESIST_IMMUNE + 2 * resist, 2))
    if 0 <= resist < RESIST_HALF_COUNT:
        half, = struct.unpack("<H", gd.guest.read(gd.ds * 16 + RESIST_HALF + 2 * resist, 2))
    return immune, half


def monster_lines(gd, creature: int, ac: Optional[int], mr: int) -> Tuple[List[str], List[str]]:
    """monsters.monster_lines for the sequel: (the Look box's short lines, the whole description), its
    records' fields through the layout (game's constants rebound) and its resistance classes."""
    rec, sheet = gd.creature(creature), gd.sheet(creature)
    if len(rec) < ravager.CREATURE_SIZE or len(sheet) < ravager.SHEET_SIZE:
        return [], []
    hp = struct.unpack_from("<h", rec, 0)[0]
    max_hp = struct.unpack_from("<h", sheet, 0x08)[0]
    thac0 = struct.unpack_from("b", rec, ravager.creature_field(0x1F))[0]
    attacks = sheet[ravager.sheet_field(0x2A)]
    immune, half = resist_masks(gd, rec[CREATURE_RESIST])
    d = monsters.defences([], 0, False, percent=lambda kinds: resist_percent(immune, half, kinds))
    if ac is None:
        ac = gd.counted_ac(creature)
    max_hp = max(max_hp, hp)
    ac_text = str(ac) if ac is not None else str(struct.unpack_from("b", sheet, ravager.sheet_field(0x27))[0])
    alignment = monsters.ALIGNMENTS.get(sheet[ravager.sheet_field(monsters.SHEET_ALIGNMENT)])
    second = f"THAC0 {thac0}"
    if alignment and monsters.look_pixels(f"{second} AL {alignment[0]}") <= monsters.LOOK_PIXELS:
        second += f" AL {alignment[0]}"
    short = [monsters.look_fit(f"HP {hp}/{max_hp} AC {ac_text}", f"HP{hp}/{max_hp} AC{ac_text}"), second]
    if mr:
        side = f"MR {mr}" if monsters.look_pixels(f"MR {mr}") <= monsters.SIDE_PIXELS else f"MR{mr}"
        short.insert(0, monsters.LOOK_SIDE + side)
    line = monsters.short_line(d)
    devourer = rec[CREATURE_RESIST] == ravobjects.DEVOURER_CLASS or ravobjects.is_devourer(rec)  # (DSCLOG2's DV_IS)
    if devourer:
        line = "+3 WPN 1/HIT"
    spells = bool(immune & monsters.MAGIC)  # (every spell carries MAGIC: none hurts it)
    if spells and not d.weapon_plus:
        line = "IMM SPELLS PSI" if immune & monsters.PSIONIC else "IMM SPELLS"
    if line:
        short.append(line)
    said = monsters.describe(d)
    if spells:  # (the list of kinds said as what it is)
        said = [("Immune to spells" + (" and psionic attacks." if immune & monsters.PSIONIC else "."))
                if t.startswith("Immune to ") else t for t in said]
    if devourer:
        said = ["Only +3 or better weapons hurt it, for 1 point a hit. A spell does 1 point for each die. Death Spell "
                "kills it one time in four, and Power Word Kill always does. Protection from Evil keeps it at bay."]
    per_round = f"{attacks // 2}" if attacks % 2 == 0 else f"{attacks}/2"
    head = f"{gd.creature_name(creature)}: HP {hp}/{max_hp}, AC {ac_text}, THAC0 {thac0}"
    if attacks:
        head += f", {per_round} attack{'s' if attacks != 2 else ''} a round"
    full = [head + (f", magic resistance {mr}%" if mr else "") + (f", {alignment[1]}" if alignment else "") + "."]
    return short, full + said


STONE_TO_FLESH = 78  # (its record: Petrified for no time, RavGameData.effect_records)
# The sequel's saving throw modifiers (628h:A7h, 83606h; SL's 79D3Ch, otherwise built): the target's and
# the caster's effects as bit sets (608h:25h, 7FE93h: effect N's bit N % 8 of byte N / 8), the spell's
# record (its +11h category word, +1Ah kinds word) and the target's sheet; what the routine adds, in its
# order (RavGameData.save_modifiers). Effects by the sequel's numbers (effect_names).
LIFE_DRAINED, WEATHER_GUARD, WEATHER_BANE = 59, 80, 107  # (-2 a level drained; +6, -20 against WEATHER_SPELLS)
WEATHER_SPELLS = (32, 58, 69, 93)  # Lightning Bolt, Cone of Cold, Chain Lightning, Incendiary Cloud
ENTRANCED, ENTRANCED_SPELLS = 33, (2, 39, 94, 131, 255)  # (-3 against the charms but Dominate)
THORNS, THORNS_SPELL = 16, 188  # Bound By Thorns, -4 against Thorns of Binding
SAVE_EFFECTS = ((44, -2, "Heat Exhaustion"), (88, -1, "effect 88"))  # (88: an unnamed effect of the game's)
SPIRIT_ARMOR, BARKSKIN, BLESSED, BLURRY, BRAVE, PRAYER = 94, 6, 9, 13, 18, 72
PROT_EVIL = 75
SPOOK_CLASSES = (11, 18)  # (Spook's save by the caster's preserver or wizard level: DSCLOG2's NS_SPOOK_SAVE)
PROT_KINDS = ((0x80, 78, 4, "Protected vs Lightning"), (0x04, 73, 3, "Protected vs Cold"),
              (0x02, 77, 4, "Protected vs Fire"))  # (the record's kinds bit, the effect, its bonus)
FIRE_SHIELD = 38  # (+2 against fire and cold with the spells as the manual has them: DSCLOG2's FSHIELD_SAVE)
BLIND, DETECT_INVISIBLE, INVISIBLE, INVISIBLE_UNDEAD = 10, 25, 53, 54
UNSEEN_RANGE = 8  # (the can't-see +4 only for 8 or less from 680h:20h: what it gives a spell at one creature, at any distance)
CLOSE_TARGETS = (3, 4, 5, 7, 8)  # (a record's +0Ch target kinds 680h:20h gives range 8)
AREAS_SEG, AREA_SIZE = 0x41F1, 0x12  # (the areas' table, selector 3D0h: +5 bits 2-3 1 doubles the range)
UNDEAD_RACE, DRUIDS, PSIONICIST_CLASS = 9, (5, 6, 7, 8), 12
DWARF_RACE, HALFLING_RACE = 2, 6
# DSCLOG2's PROT_SAVE (site 44): the protection items, the sequel's types (PROT_RING the sequel's Ring, the
# others the mod's: ravager.mod_type), their slots SL's
PROT_RING, PROT_CLOAK, PROT_ROBE = 45, 103, 127
RING_SLOTS, CLOAK_SLOT, CHEST_SLOT = (4, 11), 12, 9
ARMOUR_SLOTS, HAND_SLOTS = (0, 6, 7, 9), (3, 10)
METAL = 2  # (a type's material, its SL +8h & 4Fh)


# The sequel's to-hit routine (628h:66h): the attacker's effects (Blessed, Cursed, Slowed, Impeded, Weapon
# Grafted, Heat Exhaustion), Berserk's by the preserver level, Soothe's Extra Hit Points, the halfling's range
HIT_EFFECTS_RAV = ((9, 1, "Blessed"), (22, -1, "Cursed"), (91, -4, "Slowed"), (50, -2, "Impeded"),
                   (106, 1, "Weapon Grafted"), (44, -2, "Heat Exhaustion"))
BERSERK, BERSERK_CLASS, EXTRA_HP, SOOTHE, ANTI_MAGIC = 102, 11, 34, 187, 4
STINK_TO_HIT = 2  # (DSCLOG2's, on a nauseated attacker's swing)


RAV_POWERS_SEG, RAV_POWERS = ravager.DGROUP - 0x41F1, 0x7E0  # (DS less these: selector 3D0h, the powers' table)
RAV_POWER_OWN_SEG, RAV_POWER_OWN = ravager.DGROUP - 0x3E71, 0x9CD  # (selector 370h: each member's byte a power)
RAV_CREATION_WINDOWS = (0x1134, 0x1138)  # (DS: the creation panel's windows, far pointers: RavGameData.creation_up)


PRISMATIC_WALL, PRISMATIC_SPHERE = 100, 109
WALL_AREA, SPHERE_AREA = 0x37, 0x3D  # (their rows of the area table: DSCLOG2's HS_AREAS)
THING_AREA, THINGS_WITH_AREAS = 0x0F, 0x141  # (a map thing's: its area's row + 1; DSCLOG2's MAP_COUNT)
AREA_MEMBERS, AREA_MEMBERS_SEG, AREA_MEMBERS_OFF, AREA_MEMBERS_MOST = 0x2102, 0x40B0, 0x0F, 84  # (who stands in which: WW_PASS)


class RavGameData(game.GameData):
    """game.GameData for the sequel: its item names from its own list (NAMES_START), and only the mod's
    rule changes ported to it (ravager.RULES_PORTED: the spell slots, for one, are the game's own)."""

    formation_leader_segment = 0x3C13
    keeps_year_count = False  # (aging.natural_years: no flags of SL's year count here, the sequel's own)
    STINGS = (179, 274)  # (shapeshift.BEASTS' powers)
    sequel = True  # (tyrcalendar.START_YEAR: a year after Shattered Lands)
    old_year_clock: Optional[int] = None  # (the clock where the log's watch began: aging.natural_years)
    creation_sphere_mask = 0x42C2  # (SL's 4982h)
    formation_feet = RAV_POSITIONS
    formation_stride = RAV_POSITION_SIZE
    _rules = 0
    psionic_first = RAV_PSIONIC_FIRST

    @property
    def rules(self) -> int:
        return self._rules

    def mislead_caster(self, index: int) -> Optional[str]:
        """The caster whose double (Mislead's, DSCLOG2's MISLEAD_DOUBLE: a summons with a member's own name) creature
        INDEX is, or None."""
        if index != MISLEAD_DOUBLE:
            return None
        rec = self.creature(index)
        if len(rec) < game.CREATURE_SIZE or rec[game.CREATURE_SIDE] != MC_SUMMONS:
            return None
        name = super().creature_name(index)
        return name if any(super(RavGameData, self).creature_name(i) == name for i in range(game.PARTY_SIZE)) else None

    def breaks_at_once(self, combatant: int) -> str:
        if not 0 <= combatant < game.THINGS:
            return ""
        obj = self.guest.read(self.ds * 16 + RAV_THING_OBJECT + combatant * RAV_POSITION_SIZE, 2)
        return "the Elder Brain's tank" if obj == struct.pack("<h", ELDER_BRAIN_TANK) else ""

    def illusion(self, index: int) -> bool:
        return self.mislead_caster(index) is not None

    def creature_name(self, index: int) -> str:
        """SL's; Mislead's double by its caster's name (the game's own boxes show the caster's name alone)."""
        caster = self.mislead_caster(index)
        if caster:
            return f"{caster}'s double"
        name = super().creature_name(index)
        if index < game.PARTY_SIZE:
            return name
        return {"Mindflayer": "Mind Flayer", "Int.Devourer": "Int. Devourer"}.get(name, name)

    def in_combat(self) -> bool:
        """SL's, the game's flag read as the byte it is in the sequel (DS:13FAh, IN_COMBAT)."""
        return self.guest.read(self.ds * 16 + game.IN_COMBAT, 1)[0] != 0 and self.fight_on()

    def party_lost(self) -> bool:
        """SL's, a byte in the sequel (DS:13FBh)."""
        return self.guest.read(self.ds * 16 + game.PARTY_LOST, 1)[0] != 0

    @rules.setter
    def rules(self, value: int) -> None:  # (the Loader's settings name SL's rules: the sequel's ported ones)
        self._rules = value & ravager.RULES_PORTED

    def power_score_parts(self, combatant: int, power: int) -> Optional[Tuple[str, int, int]]:
        """SL's, from the sequel's places (DSCLOG2's PSI_COSTS and PSI_KNOWN): the powers' table at
        selector 3D0h:7E0h, three bytes a power (the ability in bits 0-2 and the adjustment in bits 3-7
        of the first), and the member's own byte at selector 370h:9CDh + member x 22h, its own number
        in bits 1-7 (SL's in bits 3-7)."""
        if not 0 <= power < game.PSIONIC_COUNT:
            return None
        try:
            first = self.guest.read((self.ds - RAV_POWERS_SEG) * 16 + RAV_POWERS + power * 3, 1)[0]
            own = 0
            if 0 <= combatant < game.PARTY_SIZE:
                byte = self.guest.read((self.ds - RAV_POWER_OWN_SEG) * 16 + RAV_POWER_OWN
                                       + combatant * game.POWER_OWN_STRIDE + power, 1)[0]
                own = max((byte >> 1) - 1, 0)
        except (OSError, ValueError):
            return None
        index = first & 7
        adjustment = (first >> 3) - 32 if first >> 3 > 15 else first >> 3
        return (game.ABILITY_NAMES[index] if index < len(game.ABILITY_NAMES) else f"ability {index}"), adjustment, own

    def creation_abilities(self) -> Optional[List[int]]:
        """SL's, from the creature being made's own pointer (DS:142Dh, CREATION_CREATURE_PTR): the
        sequel's isn't straight after the sheet."""
        at = game.far_pointer(self.guest, self.ds, game.CREATION_CREATURE_PTR) + game.CREATURE_ABILITIES
        values = list(self.guest.read(at, 6))
        return values if len(values) == 6 and all(3 <= v <= 25 for v in values) else None

    def counted_ac(self, creature: int) -> Optional[int]:
        """SL's, and with RULE_HELMS a worn helm of the sequel's type 55 counting AC 1 (DSCLOG2's
        PROBE_HELM_AC: ravager.HELM_TYPE, any but the hat's HAT_NAME; its type reads AC 0), and the mod's Bone
        Helm (ravager.BONE_HELM_TYPE, whatever its name)."""
        ac = super().counted_ac(creature)
        if ac is None or not self.rules & game.RULE_HELMS:
            return ac
        for _, item, typ in self._worn(creature, game.CREATURE_ITEM_LISTS[:1]):
            if len(item) < ravager.ITEM_NAME + 2 or not typ[0x0F] & 0x80:
                continue
            kind = struct.unpack_from("<H", item, game.ITEM_TYPE)[0]
            if kind == ravager.BONE_HELM_TYPE or (
                    kind == ravager.HELM_TYPE and struct.unpack_from("<H", item, ravager.ITEM_NAME)[0] != ravager.HAT_NAME):
                ac -= 1
        return ac

    def party_position(self) -> Tuple[int, int]:
        """SL's, from the sequel's map things (RAV_POSITIONS: the leader's feet, the thing 0's)."""
        return struct.unpack("<HH", self.guest.read(self.ds * 16 + RAV_POSITIONS, 4))

    def talk_target_distance(self) -> Optional[int]:
        """SL's, on the sequel's map things (RAV_POSITIONS, RAV_POSITION_SIZE bytes each)."""
        combatant, = struct.unpack("<h", self.guest.read((self.load_seg + game.TALK_SEG) * 16 + game.TALK_TARGET, 2))
        if not game.PARTY_SIZE <= combatant < game.THINGS:
            return None
        x, y = struct.unpack("<HH", self.guest.read(self.ds * 16 + RAV_POSITIONS + combatant * RAV_POSITION_SIZE, 4))
        lx, ly = self.party_position()
        if x >= 0xFFF0 or y >= 0xFFF0:  # (off the map)
            return None
        return max(abs(x - lx), abs(y - ly))

    def creation_up(self) -> bool:
        """Whether the sequel's creation screen is up (NEW or EDIT): its panel's windows, the disciplines' or the
        spheres' (or a kit page), are open, DS:1134h or 1138h (SL's EA2h, EA6h; DSCLOG2's WP_DISC, WP_SPHERE),
        which the screen closes as it goes. Its rolls change a party slot's numbers (0 HP, then the roll), which the
        logs mustn't take for a wound or a level (the user's crash report, 2026-11-29: "now 0 HP (-72)")."""
        return any(game.far_pointer(self.guest, self.ds, at) for at in RAV_CREATION_WINDOWS)

    def creation_sheet_at(self) -> int:
        """The sequel's creation sheet (DS:1429h), a sheet of its own apart from the party's (see creating): no
        screen check needed, its numbers are the character being made's whenever it is set."""
        return game.far_pointer(self.guest, self.ds, game.CREATION_SHEET_PTR)

    def creating(self) -> bool:
        """Never (SL's test reads its creation screen's pointers, not the sequel's): the sequel's screen
        keeps the character being made apart from the party (DS:1429h, not a party slot), so give_ages
        never reaches it; DSCLOG2's CR_AGE puts the age it shows in that sheet, and DONE brings it over."""
        return False

    def spell_level(self, spell: int) -> int:
        """The spell's level: the sequel's table at DS:0656h (SPELL_STARTS), the first spell of each
        level, a row for wizard spells then one for priest (SL's 7-byte table isn't in the sequel); the mod's
        new wizard spells, past the table (320-325, 328-337), their own (ravspells.LEVELS, ravhigh.LEVELS, ravpriest.LEVELS: a
        defiler's scroll of one, issue #566). 0 for a psionic power or a monster's."""
        if spell in ravspells.LEVELS:
            return ravspells.LEVELS[spell]
        if spell in ravhigh.LEVELS:
            return ravhigh.LEVELS[spell]
        if spell in ravpriest.LEVELS:
            return ravpriest.LEVELS[spell]
        if not 0 <= spell < RAV_PSIONIC_FIRST:
            return 0
        at = self.ds * 16 + SPELL_STARTS + (0 if spell < RAV_PRIEST_FIRST else SPELL_STARTS_ROW)
        return sum(1 for first in self.guest.read(at, SPELL_LEVELS_MOST) if first <= spell)

    def no_spells(self, creature: int) -> bool:
        """SL's, with class restrictions on (DSCLOG2's CAST_ARMOUR: a multiclass preserver casts no preserver spell
        in armour)."""
        return bool(self.rules & game.RULE_RESTRICT) and super().no_spells(creature)

    def boots_quiet(self, creature: int) -> int:
        """SL's, but the sequel's own Boots (the power ravager.RANGER_BOOTS_POWER, worn on the feet) add
        ravager.RANGER_QUIET (DSCLOG2's THIEF GEAR, the user's)."""
        if any(item[game.ITEM_SLOT] == game.FOOT and game.item_power(item) == ravager.RANGER_BOOTS_POWER
               for _, item, _ in self._worn(creature)):
            return ravager.RANGER_QUIET
        return super().boots_quiet(creature)

    def climb_gear(self, creature: int) -> int:
        """The sequel's Gloves +3 (ravager.GLOVES_TYPE) held in a hand: ravager.GLOVES_CLIMB (DSCLOG2's THIEF GEAR)."""
        hands = (game.EQUIP_SLOTS.index("right hand"), game.EQUIP_SLOTS.index("left hand"))
        return ravager.GLOVES_CLIMB if any(
            item[game.ITEM_SLOT] in hands and struct.unpack_from("<H", item, game.ITEM_TYPE)[0] == ravager.GLOVES_TYPE
            for _, item, _ in self._worn(creature)) else 0

    def thief_heavy(self, creature: int) -> bool:
        """SL's, with class restrictions on (DSCLOG2's BELT_SITE and THIEF_REAR: no thief skills or
        backstab in armour that isn't light)."""
        return bool(self.rules & game.RULE_RESTRICT) and super().thief_heavy(creature)

    def effect_caster_level(self, creature: int, spell: int) -> Optional[int]:
        """The level a spell effect counts as cast at: the sequel's caster level routine (698h:34h,
        97DC5h; SL's 81B16h, which game.effect_caster_level models with SL's sphere tables, not in the
        sequel). Below psionic powers (RAV_PSIONIC_FIRST) the best level of the classes that cast the
        spell (wizard spells below RAV_PRIEST_FIRST: WIZARD_CLASSES; the rest PRIEST_CLASSES, spheres
        aside), a ranger's 7 less (DSCLOG2's KIT_RANGER_CAST: with the kits a Seeker's 5, a Justifier's 9;
        with the XP cap no more than RANGER_MOST's 9, 11 or 7, #525); a psionic power the psionicist's level;
        Enlarge's levels for the attack (DSCLOG2's ENL_SITE, 608h:52h) come from here. None for monsters' own
        powers."""
        if spell in ravager.RAV_NEW_PRIEST_SPELLS:
            spell = RAV_PRIEST_FIRST
        if not 0 <= spell < RAV_MONSTER_FIRST:
            return None
        if spell >= RAV_PSIONIC_FIRST:
            return self.class_level(creature, game.PSIONICIST)
        casters = WIZARD_CLASSES if spell < RAV_PRIEST_FIRST else PRIEST_CLASSES
        from . import kits
        kit = 0
        if self.rules & game.RULE_KITS:
            kit = next((k for k in self.kit_ids(creature) if k in (kits.SEEKER, kits.JUSTIFIER)), 0)

        def level(c: int) -> int:
            n = self.class_level(creature, c)
            if c not in game.RANGER_CLASSES:
                return n
            n -= kits.ranger_cast_drop(kit)
            return min(kits.ranger_cast_most(kit), n) if self.rules & game.RULE_LEVEL_10 else n
        return max([level(c) for c in casters] + [0])

    def slots_test_switch(self) -> bool:
        """The game's slot routine (626B7h; SL's 5E0ACh, the same but for its test switch and which
        classes cast: CLASS_MAGIC) checks only its own switch, a byte at DS:13F8h, never SL's word
        at 1164h (#583)."""
        return self.guest.read(self.ds * 16 + SLOTS_ALL_19, 1)[0] == 1

    def adnd_slots(self, cls: int, level: int, spell_level: int) -> Optional[int]:
        """The sequel's: AD&D's class tables (tables.rav_slots, DSCLOG2's ADND_SLOTS) to 30th level,
        the Dragon Kings' past 20th (druids keep their 15th-level row), with the AD&D tables switch
        on; else None (the game's own rule for the level)."""
        from . import tables
        return tables.rav_slots(cls, level, spell_level) if self.rules & game.RULE_ADND_TABLES else None

    def robe_worn(self, member: int) -> Tuple[int, int]:
        """SL's: the party transfer's robes are the mod's type in the sequel (ravager.mod_type)."""
        from . import robes
        robe = ravager.mod_type(game.ROBE_TYPE)
        return next(((struct.unpack_from("b", rec, RAV_ITEM_PLUS)[0], struct.unpack_from("<H", rec, RAV_ITEM_POWER)[0])
                     for _, rec, _ in self._worn(member)
                     if struct.unpack_from("<H", rec, RAV_ITEM_TYPE)[0] == robe and rec[RAV_ITEM_SLOT] == robes.CHEST_SLOT),
                    (0, 0))

    def spell_record(self, spell: int) -> bytes:
        """SL's, for all of the sequel's spells (SPELL_COUNT: its psionic powers and monsters' powers go past
        255, Psionic Blast 266)."""
        if not 0 <= spell < SPELLS_END:
            return b""
        rec = self.guest.read((self.load_seg + game.SPELLS_SEG) * 16 + game.SPELLS_OFF - 0x10 + spell * game.SPELL_SIZE,
                              game.SPELL_SIZE)
        if spell == ravpriest.STORM:
            return ravpriest.staged(rec, self.storm_stage)
        return prismatic.record(rec, self.ray) if spell == prismatic.SPELL else rec

    def save_keeps_damage(self, spell: int) -> bool:
        """Spike Growth's save is against the slowing alone (ravager.py's spike_growth_full)."""
        return spell == ravager.SPIKE_GROWTH

    def spell_rules(self, spell: int) -> Optional[game.SpellRules]:
        """SL's (the save modifier in the record's +1Fh bits 1-4: the saving throw's 66E99h), for all the
        sequel's spells."""
        rec = self.spell_record(spell)
        if len(rec) < game.SPELL_SIZE:
            return None
        nibble = (rec[0x1F] >> 1) & 0x0F
        return game.SpellRules(nibble - 16 if nibble & 8 else nibble)

    def effect_records(self) -> List[Tuple[game.Effect, int, int]]:
        """SL's, but for Stone to Flesh's: it frees by giving Petrified for no time, which puts the stone out and is gone at
        the next beat, so the log says the stone's end and no new stone."""
        return [found for found in super().effect_records()
                if (found[0].id, found[1]) != (game.PETRIFIED_EFFECT, STONE_TO_FLESH)]

    AID = (EXTRA_HP, 127)

    def _effect_ids(self, combatant: Optional[int]) -> set:
        """The effects COMBATANT has (608h:25h's bit set: none for a combatant past 2Fh)."""
        if combatant is None or not 0 <= combatant < 0x30:
            return set()
        return {x.id for x in self.effects() if x.owner == combatant}

    def _first_effect(self, combatant: int, eid: int) -> Optional[bytes]:
        """COMBATANT's first EID effect's 10-byte record (D8h:A8h), else None."""
        count = self._word(game.EFFECT_COUNT)
        if not 0 <= count <= 400:
            return None
        data = self.guest.read((self.load_seg + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF, count * 10)
        for i in range(count):
            rec = data[i * 10:i * 10 + 10]
            if struct.unpack_from("<h", rec, 0)[0] == combatant and rec[6] == eid:
                return rec
        return None

    def _side(self, combatant: Optional[int]) -> Optional[int]:
        """COMBATANT's side; the party's summons (MC_SUMMONS) are on the party's (0), as the patched game has it."""
        creature = self.combatant_creature(combatant) if combatant is not None else None
        rec = self.creature(creature) if creature is not None else b""
        return self.side_of(rec)

    def side_of(self, rec: bytes) -> Optional[int]:
        side = super().side_of(rec)
        return 0 if side == MC_SUMMONS else side

    def is_foe(self, rec: bytes) -> bool:
        return len(rec) > game.CREATURE_SIDE and rec[game.CREATURE_SIDE] in SIDES_FOES

    def _ability(self, creature: int, n: int) -> int:
        rec = self.creature(creature)
        return rec[game.CREATURE_ABILITIES + n] if len(rec) > game.CREATURE_ABILITIES + n else 9

    def spell_range(self, spell: int, level: int = 1) -> int:
        """A spell's range at LEVEL (680h:20h, 92115h): 8 for the close target kinds (the record's +0Ch),
        else its +9 word + its +0Bh x LEVEL, doubled for an area (+17h) of the kind 1 (the areas' +5 bits
        2-3); 0 made 1."""
        rec = self.spell_record(spell)
        if len(rec) < 0x18:
            return 0
        if rec[0x0C] in CLOSE_TARGETS:
            return UNSEEN_RANGE
        reach = struct.unpack_from("<H", rec, 9)[0] + rec[0x0B] * level
        if rec[0x17] != 0xFF:
            segment = self.load_seg + AREAS_SEG
            if rec[0x17] == ravspells.WHIRL_AREA:
                para, off = ravspells.WHIRL_AREAS_SELECTOR  # (WW_SETUP's copy of the table: Whirlwind's past the game's)
                segment, = struct.unpack("<H", self.guest.read((self.load_seg + para) * 16 + off, 2))
            kind = self.guest.read(segment * 16 + struct.unpack("b", rec[0x17:0x18])[0] * AREA_SIZE + 5, 1)
            if kind and (kind[0] >> 2) & 3 == 1:
                reach *= 2
        return reach or 1

    ARACHNIDA_POWER = 176
    DISPLACEMENT_POWER, DISPLACEMENT_WORD = 250, RAV_ITEM_POWER  # (SL's displaced, by the sequel's numbers)

    def save_protection(self, creature: int, spell: int) -> List[Tuple[int, str]]:
        """What DSCLOG2's PROT_SAVE (site 44, first in the save modifiers) adds: the better ring of
        protection's plus, a cloak of protection's without magical or metal armour or a shield in a hand,
        the Veiled Robe and the Dusk Robe (+3) +1, the Ashen Robe +1 against a wizard's or priest's spell (PROT_SCAN's reading)."""
        from . import restrict
        rings, cloak, robe, blocked, robe_name = [0], 0, 0, False, ""
        for _, item, typ in self._worn(creature):
            kind, slot = struct.unpack_from("<H", item, game.ITEM_TYPE)[0], item[game.ITEM_SLOT]
            plus = struct.unpack("b", item[game.ITEM_PLUS:game.ITEM_PLUS + 1])[0]
            if kind == PROT_RING:
                if slot in RING_SLOTS and plus > 0:
                    rings.append(plus)
            elif kind == PROT_CLOAK:
                if slot == CLOAK_SLOT:
                    cloak = plus
            elif kind == PROT_ROBE:
                if slot == CHEST_SLOT:
                    robe, robe_name = plus & 0xFF, self.item_name(struct.unpack_from("<H", item, game.ITEM_NAME)[0])
            elif len(typ) == game.ITEM_TYPE_SIZE:
                if typ[0] & 4:
                    blocked |= slot in HAND_SLOTS
                elif slot in ARMOUR_SLOTS and restrict.is_armour(typ):
                    blocked |= plus > 0 or typ[8] & 0x4F == METAL
        out = [(max(rings), "Ring of Protection")]
        if cloak > 0 and not blocked:
            out.append((cloak, "Cloak of Protection"))
        if robe >= 2 or robe == 1 and spell <= RAV_SPELL_LAST:
            out.append((1, robe_name))
        return out + self.displaced(creature)

    def save_gear(self, creature: int) -> List[Tuple[int, str]]:
        """The sequel's own (save_protection, by its item numbers; SL's would find none, #545) for no
        wizard's or priest's spell: the rings, the cloak, the Veiled or Dusk Robe, not the Ashen Robe."""
        return self.save_protection(creature, RAV_SPELL_LAST + 1)

    def saves_now(self, creature: int) -> List[game.SaveNow]:
        """SL's, with the sequel's penalties that count whatever the spell (save_modifiers' Life Drained,
        -2 a level drained, and SAVE_EFFECTS): the party sheet's "Saves now" as the roll has them (#523)."""
        out = super().saves_now(creature)
        if not out:
            return out
        combatants = {c for c, i in self.combatants().items() if i == creature}
        if creature < game.PARTY_SIZE:
            combatants.add(creature)
        extra: List[Tuple[int, str]] = []
        for combatant in sorted(combatants):
            drained = self._first_effect(combatant, LIFE_DRAINED)
            if drained is not None and drained[8]:
                extra.append((-2 * drained[8], f"Life Drained ({drained[8]})"))
                break
        mine = {e.id for e in self._mine(creature, self.effects())}
        extra += [(amount, why) for eid, amount, why in SAVE_EFFECTS if eid in mine]
        if not extra:
            return out
        return [game.SaveNow(s.base, min(20, max(2, s.base - sum(n for n, _ in s.parts + extra))), s.parts + extra)
                for s in out]

    def save_modifiers(self, target: int, caster: int, spell: int, save: int) -> List[Tuple[int, str]]:
        """What the sequel adds to a saving throw's d20 (its routine 628h:A7h, 83606h, with DSCLOG2's sites
        in it: PROT_SAVE and the kits', Blur's and Fire Shield's as the manual has them, CON as in AD&D),
        as [(amount, why), ...], in the routine's order. Its -100 and +100 (Chaos, Cloudkill, Scare, Color
        Spray) and Dismissal's levels are left to the save line ("cannot save", "saves automatically",
        "levels")."""
        ti, ci = self.combatant_creature(target), self.combatant_creature(caster)
        if ti is None:
            return []
        rec, sheet = self.spell_record(spell), self.sheet(ti)
        if len(rec) < 0x20 or len(sheet) < game.SHEET_SIZE or len(self.creature(ti)) < game.CREATURE_SIZE:
            return []
        category, kinds = struct.unpack_from("<H", rec, 0x11)[0], struct.unpack_from("<H", rec, 0x1A)[0]
        mine, theirs = self._effect_ids(target), self._effect_ids(caster)
        caster_sheet = self.sheet(ci) if ci is not None else b""
        out = self.save_protection(ti, spell) + self.arachnida(ti, save) + self.sting_save(caster, spell)  # (DSCLOG2's PROT_SAVE, then its KIT_SAVE)
        from . import kits
        for kid in self.kit_ids(ti):
            if kits.save(kid, spell):
                out.append((kits.save(kid, spell), kits.name(kid)))
        if spell == ravspells.SPOOK and self.rules & game.RULE_NEW_SPELLS:  # (DSCLOG2's NS_SPOOK_SAVE)
            levels = [caster_sheet[game.SHEET_LEVELS + p] for p in range(3) if len(caster_sheet) >= game.SHEET_SIZE
                      and caster_sheet[game.SHEET_CLASSES + p] in SPOOK_CLASSES]
            penalty = -min(game.SPOOK_MOST, max(levels, default=0) // 2)
            if penalty:
                out.append((penalty, "Spook (the caster's levels)"))
        if spell == ravpriest.STARS and self.rules & game.RULE_NEW_SPELLS:  # (the same)
            out.append((ravpriest.STARS_SAVE, "Shooting Stars"))
        drained = self._first_effect(target, LIFE_DRAINED)
        if drained is not None and drained[8]:
            out.append((-2 * drained[8], f"Life Drained ({drained[8]})"))
        if spell in WEATHER_SPELLS:
            if WEATHER_GUARD in mine:
                out.append((6, "Protected vs Weather"))
            if WEATHER_BANE in mine:
                out.append((-20, "Vulnerable to Weather"))
        if ENTRANCED in mine and spell in ENTRANCED_SPELLS:
            out.append((-3, "Entranced"))
        if spell == THORNS_SPELL and THORNS in mine:
            out.append((-4, "Bound By Thorns"))
        out += [(amount, why) for eid, amount, why in SAVE_EFFECTS if eid in mine]
        if SPIRIT_ARMOR in mine and save != game.PPD_SAVE:
            out.append((3, "Spirit Armored"))
        if BARKSKIN in mine:
            out.append((1, "Barkskin"))
        manual = self.spells_manual()
        if manual and BLURRY in mine:  # (DSCLOG2's BLUR_SAVE)
            out.append((1, "Blurry"))
        if BLESSED in mine:
            out.append((1, "Blessed"))
        if PROT_EVIL in mine and len(caster_sheet) > 0x14 and caster_sheet[0x14] in game.EVIL_ALIGNMENTS:
            out.append((2, "Protected vs Evil (an evil caster)"))
        for bit, eid, amount, why in PROT_KINDS:
            if kinds & bit and eid in mine:
                out.append((amount, why))
            if bit == 0x04 and manual and kinds & 0x06 and FIRE_SHIELD in mine:  # (DSCLOG2's FSHIELD_SAVE)
                out.append((2, "Fire Shielded"))
        if PRAYER in mine:
            prayer = self._first_effect(target, PRAYER)
            same = prayer is not None and self._side(struct.unpack_from("<h", prayer, 2)[0]) == self._side(target)
            out.append((1 if same else -1, "Prayer"))
        if caster is not None and 0 <= caster < 0x30 and self.spell_range(spell) <= UNSEEN_RANGE:
            undead = len(caster_sheet) > 0x12 and caster_sheet[0x12] == UNDEAD_RACE
            if BLIND in theirs:
                out.append((4, "the caster is Blind"))
            elif DETECT_INVISIBLE not in theirs and (INVISIBLE in mine or undead and INVISIBLE_UNDEAD in mine):
                out.append((4, "Invisible to the caster"))
        if category & game.FEAR_CATEGORY and BRAVE in mine:
            out.append((4, "Cloak of Bravery"))
        if kinds & 0x82 and any(self.class_level(ti, c) for c in DRUIDS):
            out.append((2, "druid against fire and electricity"))
        if category & 0x06 and self.dual_level(ti, PSIONICIST_CLASS):
            out.append((2, "psionicist against the mind"))
        if category & game.CATEGORY_DODGE:
            dex = self._ability(ti, 1)
            adjust = -struct.unpack("b", self.guest.read(self.ds * 16 + game.DEX_AC + dex, 1))[0] if dex < 26 else 0
            if adjust:
                out.append((adjust, f"DEX {dex} dodging"))
        if category & game.SAVE_WIS_CATEGORY:
            wis = self._ability(ti, 4)
            adjust = struct.unpack("b", self.guest.read(self.ds * 16 + game.SAVE_WIS + wis, 1))[0] if wis < 26 else 0
            if adjust:
                out.append((adjust, f"WIS {wis}"))
        con = self._ability(ti, 2)
        given = self._race_part(out, sheet[game.SHEET_RACE], con, save, spell, kinds)  # (DSCLOG2's RACE_SAVE)
        if save == game.PPD_SAVE:
            adjust = struct.unpack("b", self.guest.read(self.ds * 16 + game.SAVE_CON + con, 1))[0] if con < 26 else 0
            if given:
                adjust = 0  # (DSCLOG2's CON_SAVE)
            if adjust:
                out.append((adjust, f"CON {con}"))
        return [(amount, why) for amount, why in out if amount]

    def race_wizard(self, spell: int) -> bool:
        """The sequel's wizard spells (0-72h and its new ones, not the priests' among them), for RACE_SAVE."""
        return 0 <= spell <= ravager.RAV_WIZARD_LAST or spell in ravager.RAV_NEW_WIZARD_SPELLS

    def dual_level(self, creature: int, cls: int) -> int:
        """The level in CLS that counts (98h:C1h, 1D111h): a human's class past the first only while its
        level is below the first's (the game's test, as it is)."""
        sheet = self.sheet(creature)
        if len(sheet) < game.SHEET_SIZE:
            return 0
        for n in range(3):
            if sheet[game.SHEET_CLASSES + n] == cls:
                level = sheet[game.SHEET_LEVELS + n]
                if level and n and sheet[game.SHEET_RACE] == 1 and sheet[game.SHEET_LEVELS] <= level:
                    return 0
                return level
        return 0

    _names: Optional[List[str]] = None
    _names_at: Optional[int] = None

    def _name_list(self) -> List[str]:
        at = self._names_at
        if at is None or self.guest.read(at, len(NAMES_START)) != NAMES_START:
            low = self.guest.read(0, game.CONVENTIONAL_AND_UPPER)
            at = low.find(NAMES_START)
            if at < 0:
                return []
            end = low.find(b"\x00\x00", at)
            text = low[at:end if end > at else at + 4096].decode("latin1")
            self._names_at, self._names = at, [n.rstrip("\r") for n in text.split("\r\x00")]  # (the last one's CR, before its NULs)
        return self._names or []

    spell_names: List[str] = []  # (set by RavDiceLog.attach: spell_table's)

    def barrier(self, spell: Optional[int], target: Optional[int]) -> Optional[int]:
        """Prismatic Sphere for a layer it cast at TARGET: the sphere's crossing (7F409h) casts the wall's spell, 100. The
        areas on the map tell them apart, or, with both there, the game's list of who stands in which (DSCLOG2's WW_PASS)."""
        if spell != PRISMATIC_WALL:
            return spell
        base = self.ds * 16
        things = self.guest.read(base + targeting.MAP_THINGS, THINGS_WITH_AREAS * targeting.MAP_THING_SIZE)
        found = {things[at] - 1 for at in range(THING_AREA, len(things), targeting.MAP_THING_SIZE)} & {WALL_AREA, SPHERE_AREA}
        if len(found) > 1:
            count = min(self._word(AREA_MEMBERS), AREA_MEMBERS_MOST)
            rows = self.guest.read((self.load_seg + AREA_MEMBERS_SEG) * 16 + AREA_MEMBERS_OFF, count * 3)
            found &= {area for who, area in struct.iter_unpack("<HB", rows) if who == target}
        return PRISMATIC_SPHERE if found == {SPHERE_AREA} else spell

    def spell_name(self, spell: int) -> str:
        if spell in game.POISON_POWERS:  # (the monsters' poison, a Poisoner's: the records' "Mons273" and on)
            return game.POISON_POWERS[spell]
        if spell in game.ITEM_ATTACKS and spell >= game.PSIONIC_FIRST:  # (the acid and the corroding touches)
            return game.ITEM_ATTACKS[spell].capitalize()
        if spell == game.TURN_UNDEAD:  # (the table's "Mons306")
            return "Turn Undead"
        if 0 <= spell < len(self.spell_names) and self.spell_names[spell]:
            name = self.spell_names[spell]
            if re.fullmatch(r"Mons\d+", name):  # (the table's own label for a monster's power: "Mons305", a thri-kreen's
                return self._power_name(spell)    #  paralysing bite, named as SL's are, by what its record does)
            return name
        return super().spell_name(spell)

    def items_readable(self, creature: int) -> bool:
        """Whether a creature's items read as items: each name in the sequel's list, its type in range."""
        try:
            names = self._name_list()
            return bool(names) and all(1 <= struct.unpack_from("<H", item, game.ITEM_NAME)[0] <= len(names)
                                       and len(typ) == game.ITEM_TYPE_SIZE for _, item, typ in self._worn(creature))
        except (struct.error, IndexError, ValueError):
            return False

    mod_names: Optional[bytes] = None  # (DSCLOG2's ITEM_NAMES as the Loader wrote them: RavDiceLog._write_item_names)

    # What the log calls a thing whose name says only its kind: the keys of a game begun before they had their names, the
    # fruit by its picture (the clue book's and the guides' words where they give one), and the rubble of the cave-ins.
    _ITEM_LABELS = {**{(obj, "Key"): name for obj, (_, name) in ravager.KEYS.items()},
                    **{(obj, "Fruit"): name for obj, name in (
                        (31940, "Green Grapes"), (31941, "Pear"), (31942, "Star Fruit"), (31950, "Orange"), (31951, "Corn"),
                        (31952, "Red Berries"), (31960, "Purple Grapes"), (31961, "Banana"), (31962, "Purple Berries"),
                        (31970, "Fig"), (31971, "Yellow Grapes"), (31972, "Red Grapes"), (31973, "Apple"), (31980, "Lime"),
                        (31990, "Lemon"))}}
    CAVE_IN_ROCKS = 5096  # (what the fourth mine's cave-ins throw down, one of the game's things named "Trash")

    def thing_name(self, thing: int) -> str:
        """game.GameData's, the cave-ins' rocks told from the real trash."""
        name = super().thing_name(thing)
        if name == "Trash":
            at = (self.load_seg + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF + thing * 3
            index, = struct.unpack("<h", self.guest.read(at + 1, 2))
            obj, = struct.unpack("<h", self.guest.read(
                game.far_pointer(self.guest, self.ds, game.ITEMS_PTR) + index * game.ITEM_SIZE, 2))
            if -obj == self.CAVE_IN_ROCKS:
                return "Falling Rocks"
        return name

    def item_label(self, item: bytes, typ: bytes) -> str:
        label = super().item_label(item, typ)
        obj = -struct.unpack_from("<h", item)[0]
        return self._ITEM_LABELS.get((obj, label), label)

    def item_name(self, name_index: int) -> str:
        """The sequel's list's name (1-255), else the Loader's own from 256 (ravager.NAMES_GAME: the mod's names,
        the Fine Bow and the spell arrows among them, then the transfer's keepsakes; DSCLOG2's ITEM_NAMES, which
        the game shows), else "item N"."""
        names = self._name_list()
        if 1 <= name_index <= len(names) and names[name_index - 1]:
            return names[name_index - 1]
        if ravager.NAMES_GAME <= name_index < ravager.NAMES_GAME + ravager.NAMES_ROOM and name_index != ravager.NO_NAME:
            table = self.mod_names if self.mod_names is not None else ravager.item_names()
            at = (name_index - ravager.NAMES_GAME) * ravager.NAME_KEPT
            raw = table[at:at + 2 * ravager.NAME_KEPT].split(b"\0", 1)[0]
            if raw and game.plain_name(raw):
                return raw.decode("ascii")
        return f"item {name_index}"


# The sequel's areas (each RGNxx.GFF's RNME chunk names it: forest, Tyr, VA Headquarters, ...), for an
# autosave's name ("Auto - Day 1, 08:12 - Tyr")
REGIONS = {0x01: "The forest", 0x32: "Tyr", 0x33: "The Veiled Alliance", 0x34: "The pyramid",
           0x36: "The yuan-ti tunnels", 0x37: "El's temple", 0x38: "The mines, level 1", 0x39: "The mines, level 2",
           0x3A: "The mines, level 3", 0x3B: "The jann", 0x3C: "The mosaic", 0x3D: "The volcano, level 2",
           0x3E: "The volcano, level 1", 0x3F: "The volcano, level 3", 0x41: "The silt giants", 0x42: "The cloud",
           0x43: "The crypt", 0x44: "The cosmos", 0x45: "Under Tyr", 0xFF: "Limbo"}


def region_name(region: Optional[int]) -> str:
    if region is None:
        return ""
    return REGIONS.get(region) or f"Area {region:02X}h"


# ... and shorter, for an autosave's name in the sequel's narrower rows (QUICK_LAYOUT.name_most: "Auto Day 1,
# 09:05 Mines 1"; its LOAD window showed "Auto - Day 1, 00:06 - after a" of the name, 2026-11-25)
REGIONS_SHORT = {0x01: "Forest", 0x32: "Tyr", 0x33: "Alliance", 0x34: "Pyramid", 0x36: "Yuan-ti", 0x37: "Temple",
                 0x38: "Mines 1", 0x39: "Mines 2", 0x3A: "Mines 3", 0x3B: "Jann", 0x3C: "Mosaic",
                 0x3D: "Volcano 2", 0x3E: "Volcano 1", 0x3F: "Volcano 3", 0x41: "Giants", 0x42: "Cloud",
                 0x43: "Crypt", 0x44: "Cosmos", 0x45: "Under Tyr", 0xFF: "Limbo"}


def region_short(region: Optional[int]) -> str:
    if region is None:
        return ""
    from . import areaquests, quests  # (areaquests: an area made with the editor, by the name its map gives it)
    return REGIONS_SHORT.get(region) or areaquests.place(region, quests.WOTR) or f"Area {region:02X}h"


# Quick save, quick load and autosave (quicksave.py) on DSCLOG2's QUICK SAVES: its header's fields past
# DSCLOG's (+1904 on: DSCLOG's +1878 to +1889 are others there), its MAIN_TICKS at DSCLOG's +260, and the
# sequel's addresses: the map's screen word (DS:0DABh, SL's 0BC9h), the save path (44F2h, SL's 4B81h, the
# Loader's "path" patch). The sequel has
# no camp the F9 key breaks (its rests are at fire rings and inns, the party not on the map); its pages are
# DSCLOG2's MORE SAVES.
# An autosave's name at most 28 letters ("Auto Day 1, 00:06 fight"; the sequel's LOAD window cut "Auto - Day 1,
# 00:06 - after a fight" at 29 in its name field, and the row ran past its edge at 32)
RAV_NAME_MOST = 28
RAV_PREFS = ((0x143A, 2), (0x26B4, 3), (0x1435, 3), (0x1439, 1))  # (the sequel's PREF chunk, as 7D705h-7D732h fills it)
QUICK_LAYOUT = quicksave.Layout(keys=1904, seq=1908, req=1912, save_off=1914, tail_seg=1834, main_ticks=260,
                                greq=1916, greq_saves=1918, limits=0x14D7, prefs=RAV_PREFS, screen_is=0x0DAB,
                                save_path=0x44F2, camp=None, region_name=region_short, name_most=RAV_NAME_MOST,
                                name_dots=0, page_letters=(0x2088, 0x20B9), row_chosen=(0x3C4C - 0x47E0, 0),
                                hide_log=False, room_low=0x1702)
QUICK_GREQ_SAVES, QUICK_GREQ_LOADS = QUICK_LAYOUT.greq_saves, 1920  # (DSCLOG2's counts of the GREQ chunks written and read)


def wotr_folder(given: Optional[str]) -> Optional[str]:
    """The sequel's folder, where its saves are: the running game's (launch.running_dir), else GIVEN if it is one, else the one the Loader finds (wotrart's search: the folder chosen on the Options tab, beside Shattered Lands',
    GOG's usual places)."""
    from . import launch, wotrart
    running = launch.running_dir(True)
    if running:
        return running
    if ravager.is_wotr_dir(given):
        return given
    try:
        found = wotrart.find_resources(launch.find_game_dir())
    except OSError:
        return None
    folder = found and __import__("os").path.dirname(found)
    return folder if ravager.is_wotr_dir(folder) else None


KIT_HEADER_BYTES = 6  # DSCLOG2's KIT_OUTDOORS, KIT_DANCE (4) and KIT_WILD, from the header's +350 (DSCLOG's)
# Picking pockets (pickpocket.py; DSCLOG2's PICK POCKETS, sites 180-186): its header's own words past the
# others' (DSCLOG's are at +176 to +189 there): +2000 PICK_ON (PICK_BUTTON), +2002 PICK_SEQ, +2004 PICK_REPLY,
# +2006 PICK_WHO (the map's thing), +2008 PICK_THIEF (the party member), +2010 PICK_TAKEN, +2012 PICK_TEXT's
# offset; +2014 to +2018 its counts (purses shown, picks readied, picks not answered in time)
PP_ON, PP_SEQ, PP_REPLY, PP_WHO, PP_THIEF, PP_TAKEN, PP_TEXT_OFF = 2000, 2002, 2004, 2006, 2008, 2010, 2012
PP_SHOWN, PP_ARMED, PP_LATE = 2014, 2016, 2018
# A Shinobi's try at a scroll (DSCLOG2's THE SHINOBI'S SPELLS): +2076 the d100 to read it and its chance
# (DSCLOG's +366 and +367), +2078 the spell's high byte (the new spells 320-325); +2080 to +2086 its counts
# (casting levels made, CHOOSE A SPELL asked, pages cut, scroll tries)
SH_LEARN_READ, SH_LEARN_SPELL_HI = 2076, 2078
SH_EF_WIDE = 2079  # (DSCLOG's +307, EF_WIDE: shown wide, no READ LANG. on the Effects screen)
SH_LEVELS, SH_ASKS, SH_PAGED, SH_SCROLLS = 2080, 2082, 2084, 2086
# The weapon traits' counts (DSCLOG2's THE TRIKAL AND THE TWO-HEADED WEAPONS, its header's +2020 to +2059): +2020
# a lotulis or double spear specialist's last swings turned on a second foe, +2022 the double spear's of them
# done 1 less, +2024 the first targets put back, +2026 a trikal specialist's hits that asked a save, +2028 trips
SF_SWINGS, SF_LESSES, SF_BACKS, TRIP_SAVES, TRIPS = 2020, 2022, 2024, 2026, 2028
# A Spellarcher's spell arrows (ravarrows.py; DSCLOG2's SPELL ARROWS, site 240 and PICK POCKETS' 180-185): its
# header's words from +2098: ARROWS_ON (the Loader's 1), ARROWS_SEQ, ARROWS_REPLY, ARROWS_WHO (the member),
# ARROWS_ROW (spellarrows.ARROWS' place); +2108 to +2112 its counts (buttons shown, asks late, buttons beside
# Turn Undead's drawn). The refusal's words go in PICK POCKETS' PICK_TEXT.
AR_ON, AR_SEQ, AR_REPLY, AR_WHO, AR_ROW = 2098, 2100, 2102, 2104, 2106
AR_SHAPE = 4  # (AR_ROW past the arrows': Shapeshift, 5 to change back)
AR_SHOWN, AR_LATE, AR_DRAWN = 2108, 2110, 2112
# DSCLOG2's HDR_LEN (+30, glob's fourth word, 0 in every helper before it): its header's length. The header has no
# version and its signature is still DSCLOGR1, so a word past +2012 is written only where HDR_LEN reaches past it
# (header_holds): an older helper may have code there.
HDR_LEN = 30
DSCLOG2_SAVE_OFF = 1914  # DSCLOG2's header (its own): SAVE_TEXT's offset in the tail, SELL_BOX right after it
DSCLOG2_DAC_CHANGES = 240  # DSCLOG2's header: the palette's changes counted (its own: DSCLOG's dust count there)
PANEL_H_MOST = 130  # (DSCLOG2's PANEL_H_MOST: the picture's rows at most)


MISLEAD_DOUBLE = 4  # (its creature, as every wizard's summons: DSCLOG2's HS_SUMMONED)
SIDES_FOES = range(7, 12)  # (as the game's test for a fight's end: dos/rav_charmed_defeat.asm)
MASS_CHARM, MC_SUMMONS = 94, 4  # (Mass Charm's spell; the party's summons' side: DSCLOG2's MC_FRIEND)


class SequelText:
    """DSCLOG2's text buffer (textlog.TextBuffer, its TEXT: the header's +126 to +138, DSCLOG's), each
    portrait's number made speakers.RAV_PORTRAITS + the game's (0, the emblem, kept: narration), so that
    DiceLog.speaker names the sequel's faces and never takes one for SL's."""

    def __init__(self, inner: textlog.TextBuffer):
        self.inner = inner

    def poll(self) -> List[textlog.TextRecord]:
        return [r._replace(value=speakers.RAV_PORTRAITS + r.value) if r.kind == textlog.KIND_PORTRAIT and r.value else r
                for r in self.inner.poll()]

    def __getattr__(self, name):
        return getattr(self.inner, name)


class RavDiceLog(dicelog.DiceLog):
    """dicelog.DiceLog for Wake of the Ravager: on its layout (apply_layout), its memory behind a
    ReadOnlyGuest, which drops every write but to the ranges a ported feature names in its `writable`
    (the helper DSCLOG2's buffers and mailboxes, and the item lists under the item gate), each feature
    adding its own only once the helper in memory has the field (a nonzero header offset, and for a
    field past +2012 one within DSCLOG2's HDR_LEN: header_holds). After the
    rolls, the ported features' pass (_after_rolls: hit points, effects, slots, creation, spell
    arrows, locks and the rest)."""

    # The sequel's own Sunstroke burns the creature it holds for 1d4 of fire at each of its turns (its per-creature
    # routine, 81CE1h: the effect Sunstroke's, 101; the roll's way back 81CFAh): dicelog's HEAT_RETURN, so the
    # dice log tells of it as Shattered Lands' heat
    HEAT_RETURN = bytes.fromhex("83c4048946fc6a006a01")
    # The thri-kreen's dodge (8654Eh): dicelog's DODGE_RETURN, the sequel's code after its d20 (86599h)
    DODGE_RETURN = bytes.fromhex("83c4043d08007e04b001eb02b0005e")
    CASTS = "wotr"
    fire_suns_at = None  # (DSCLOG2's FIRE_SUN reads the sheet itself: no header byte for it)

    # Spells whose effect is only their way to a creature, given for no time and gone at once: both Dispel Magics (26 and
    # 150) and Mordenkainen's Disjunction (107) bring Can't Cast (68), Stone to Flesh (78) Petrified (70)
    CARRIERS = {(26, 68), (150, 68), (107, 68), (78, 70)}

    def _carrier(self, eff: game.Effect, spell: int) -> bool:
        return (spell, eff.id) in self.CARRIERS

    def charm_friend(self, spell: int, caster, target) -> bool:
        """DSCLOG2's MC_FRIEND: Mass Charm (MASS_CHARM) leaves a creature on its caster's side alone (a save of
        101): the party's summons (side MC_SUMMONS) counted as the party's (0)."""
        if spell != MASS_CHARM or caster is None or target is None:
            return False
        try:
            mine, theirs = (self.game._side(c) for c in (caster, target))
        except (struct.error, IndexError, ValueError, OSError):
            return False
        return mine is not None and mine == theirs

    def _weapon_reason(self, index: int) -> Optional[str]:
        """SL's; nothing hurts Mislead's double (DSCLOG2's MISLEAD_HURT)."""
        return "it's an illusion" if self.game.illusion(index) else super()._weapon_reason(index)

    def _take_text(self, now: float) -> List[str]:
        # GPL 87 names the acting character and always fails both attempts, without
        # rolling. Keep the full narration in the dialogue tab, including the name.
        start = len(self._dialogue)
        out = super()._take_text(now)
        for entry in self._dialogue[start:]:
            for ending, verb in (
                    (" strains against the safe, pulling and yanking, but is unable to open it.", "pulls"),
                    (" hacks on the safe, but does not even chip the stone.", "hacks")):
                if entry.text.endswith(ending):
                    out.append(f"{entry.text[:-len(ending)]} {verb} at the safe, but it holds")
        return out

    def __init__(self, guest, *args, **kwargs):
        apply_layout()
        super().__init__(ReadOnlyGuest(guest), *args, **kwargs)
        # (the panel's and the labels' inks never the colours the sequel cycles, 1-31: its fire's
        # run turned the panel's orange letters through yellow and back, Daaki 2026-12-06)
        self._panel.ink_first = self._labels.ink_first = combatlog.SEQUEL_FIRST
        self._next_stock = 0.0
        self.rules_held = 0  # (the rules asked for that set_rules held back: the new spells' over a copy without them)
        self._ceramics_at: Optional[float] = None  # (the party change the transfer's ceramics were last looked at for)
        self._ceramics_up: Optional[float] = None  # (when the game's numbers were first seen there: _ceramics_pass)
        self.first_pick_weapon = True  # (a new warrior's weapon a +1 of its first pick: ravfirstweapon; off for a control)
        self.kit_start_gear = True  # (a new character's gear fitted to its classes and kit: ravkitstart; off for a control)
        self._ef_stats_written: Optional[Tuple[int, bytes]] = None  # (EF_STATS as last written: _ef_stats_pass)
        self._rav_stats_written: Optional[Tuple[int, bytes]] = None  # (STATS as last written: _write_stats_now)
        self._stock: Optional[Dict[int, List[bytes]]] = None  # (shopstock's: the sellers' new items, read once)
        keys, auto = self.quicksave.keys, self.quicksave.auto
        self.quicksave = quicksave.QuickSave(QUICK_LAYOUT, wotr=True)  # (the sequel's: DSCLOG2's QUICK SAVES)
        self.quicksave.keys, self.quicksave.auto = keys, auto
        self._view = ravview.View()  # (the view back on the party after a load: _view_pass)

    def know_game(self, ds: Optional[int]) -> None:
        """What reading the sequel's records needs, with its data segment DS: the item types in Shattered Lands' layout,
        the spells' records and the effects' names. Nothing is written: a window that may not attach (another Loader
        follows the game) reads its records with it too (viewer._game_data, #2100)."""
        self.guest.ds = ds  # (the type table's pointer is in the data segment)
        if ds is not None:
            path = resources_file()
            if path and not self.guest.spells:
                with open(path, "rb") as f:
                    self.guest.spells, RavGameData.spell_names = spell_table(f.read())
            load = ds - ravager.DGROUP
            rebind("SPELLS_SEG", (SPELLS_AT + 0x10 - game.SPELLS_OFF) // 16 - load)
            rebind("CLASS_MAGIC_SEG", (CLASS_MAGIC_AT - game.CLASS_MAGIC_OFF) // 16 - load)
            names = effect_names(self.guest.guest, load)
            if names:
                rebind("EFFECT_NAMES", names)
                for table, sl_rules in (("EFFECT_RULES", SL_EFFECT_RULES), ("MANUAL_EFFECT_RULES", SL_MANUAL_RULES)):
                    rebind(table, effect_rules(names, sl_rules))  # (effect_changes' rules: by name)

    def attach(self) -> str:
        self.know_game(game.find_data_segment(self.guest.guest))
        real, dicelog.GameData = dicelog.GameData, RavGameData  # (the base attach makes its GameData)
        try:
            result = super().attach()
        finally:
            dicelog.GameData = real
        self._write_item_names()
        self._ef_stats_written = None  # (a new helper at the same header: EF_STATS written anew)
        self._rav_stats_written = None  # (and STATS)
        self._untangled = None  # (and UNTANGLED)
        self._walls = wallshade.Table()  # (and WALL_AREAS)
        # (and its rings: RINGS_ON, RED and RING_TAB as last written were the old helper's, and kept, RINGS_ON was
        # never set in the new one: no ring for Tab or Alt after a restart. SL's attach makes its Rings anew)
        self._rings_on = self._red_at = self._gold = self._ring_tab = None
        self._click_near = clicknear.ClickNear()
        self._foe_ways = foeways.FoeWays()
        # (and the dust's LIGHT: made for the old helper's count of palette changes, which the new one's may match,
        # so its DUST_ON was never set. The combat log's panel forgets its own in the base attach)
        self._dust_light = None
        heapcheck.WATCH = heapcheck.Watch(wotr=True)  # (the base attach's is Shattered Lands')
        # A new game (a restart reattaches this log): the tint, the ghosts and the Dresser are made
        # again from it at their next pass, as SL's attach makes its own, never kept from the last
        # game (the tint's tables at the old helper's address, the Dresser's old GameData).
        self._rav_night = self._rav_ghosts = self._rav_dresser = None
        self._ghost_told = False
        if self.text is not None:  # (the sequel's portraits apart from SL's: speakers.RAV_PORTRAITS)
            self.text = SequelText(self.text)
        return result

    def _journal_numbers(self) -> Optional[int]:
        """Where the journal's two numbers are now (the last two of the game's 200), or None while the
        numbers have no place in memory."""
        numbers = game.numbers_pointer(self.game)
        return numbers + journal.NUMBERS[0] * 2 if numbers else None

    def _journal_head(self) -> Optional[int]:
        at = self._journal_numbers()
        return None if at is None else struct.unpack("<I", self.guest.read(at, 4))[0]

    def _journal_write(self, head: int) -> bool:
        """HEAD past the read-only view (the game's own numbers, saved with the game)."""
        at = self._journal_numbers()
        if at is None:
            return False
        self.guest.guest.write(at, struct.pack("<I", head))
        return True

    def _tail_at(self, field: int) -> Optional[int]:
        """The address of a buffer of DSCLOG2's tail (TAIL: the tables and buffers it keeps outside its
        64 KB segment) whose offset is the header's word at FIELD: the tail's segment (+1834, as it sets it
        while loading) x 16 + the offset. None without the helper, or with either 0, or with FIELD past +2012
        and beyond its header (header_holds: an older helper's code may lie there)."""
        if self.tsr_hdr is None or (field > PP_TEXT_OFF and not self.header_holds(field + 2)):
            return None
        seg, = struct.unpack("<H", self.guest.read(self.tsr_hdr + labels.TSR_TAIL_SEG, 2))
        off, = struct.unpack("<H", self.guest.read(self.tsr_hdr + field, 2))
        return seg * 16 + off if seg and off else None

    def _write_item_names(self) -> None:
        """The mod's item names into DSCLOG2's ITEM_NAMES (its header's +196 in the tail, +198), if it has
        them."""
        at = self._tail_at(ravager.RAV_TSR_NAMES_OFF)
        if at is None:
            return
        count, = struct.unpack("<H", self.guest.read(self.tsr_hdr + ravager.RAV_TSR_NAMES_OFF + 2, 2))
        from . import launch, ravitems
        kept = ravager.read_added(launch.DOS_DIR).get(ravitems.NAMES_CHUNK, b"")
        names = bytearray(ravager.item_names([n for n in kept.split(b"\n") if n]))
        from . import areaitems
        for spec in areaitems.read(launch.DOS_DIR, "wotr").get("active", {}).values():
            offset = (ravager.RAV_NAMES_FIRST - 1 - spec["slot"] - ravager.NAMES_GAME) * ravager.NAME_KEPT
            names[offset:offset+ravager.NAME_KEPT] = spec["name"].encode("ascii").ljust(ravager.NAME_KEPT, b"\0")
        names = bytes(names)
        if self.game is not None:
            self.game.mod_names = names  # (the dice log's names for them too: RavGameData.item_name)
        if count >= 160:  # previous helper has the same first 160 rows
            # Older helpers have no continuation row. Never write a partial string.
            size = min(count, ravager.NAME_STORAGE_ROWS) * ravager.NAME_KEPT
            if count == ravager.LONG_NAME + 1 - ravager.NAMES_GAME:
                size -= ravager.NAME_KEPT
            self.guest.guest.write(at, names[:size])

    def set_rules(self, rules: int) -> None:
        """SL's, the rules ported to the sequel alone (ravager.RULES_PORTED), into DSCLOG2's header
        (+170, +270) made writable for them; the rest of SL's writes (the spell save's table, the
        stealth gear's word) dropped. The new spells' rule reaches DSCLOG2, and the Loader's own count of the
        rules in force (game.RULES_IN_FORCE, the game's records'), only over a copy of the game's files that
        holds their records (rules_over_copy): a New spells box ticked in play takes effect from the game's
        next start. self.rules stays what was asked for, which attach asks again of the next start's copy;
        self.rules_held is what was held back, for the window's own records (viewer._game_data)."""
        if self.tsr_hdr is not None:
            self.guest.allow(((self.tsr_hdr + dicelog.TSR_RULES, 2), (self.tsr_hdr + dicelog.TSR_RULES_HI, 2)))
        asked = rules & ravager.RULES_PORTED
        told = rules_over_copy(asked)
        self.rules_held = asked & ~told
        super().set_rules(told)
        self.rules = asked

    def _menu_word(self) -> int:
        """SL's, the sequel's own word, made writable: the click is taken once, the word put back."""
        at = self.game.ds * 16 + ravager.MENU_WORD
        self.guest.allow([(at, 2)])
        return at

    def _set_stealth(self, hidden: bool, member: int = 0, keep: int = 0) -> None:
        """SL's: DSCLOG2's STEALTH (its header's +204) made writable and set, this party member's next
        attack one from behind (MISSILE_REAR), the member drawn see-through while it is set (DSCLOG2's
        GHOST_WANTED); hidden, with the hiding's sound (SOUND_REQ, +1822: DSCLOG2's SOUND_TICK plays it from
        the map's main loop, as DSCLOG). A change has the view drawn again (VIEW_REDRAW), as SL's
        shadows.redraw: else a thief out of hiding stayed see-through until someone took a step."""
        if self.tsr_hdr is None:
            return
        word, sound = (self.tsr_hdr + stealth.TSR_STEALTH, 2), (self.tsr_hdr + dicelog.TSR_SOUND_REQ, 2)
        redraw = (self.tsr_hdr + FK_VIEW_REDRAW, 2)
        self.guest.allow([word, sound, redraw])
        was = self.guest.read(word[0], 2)
        now = struct.pack("<H", struct.unpack("<H", was)[0] & keep | (1 << member if hidden else 0))
        self.guest.write(word[0], now)
        if hidden:
            self.guest.write(sound[0], struct.pack("<H", sounds.HIDE_SOUND))
        if now != was:
            self.guest.write(redraw[0], struct.pack("<H", 1))

    def _slots_table(self) -> Optional[int]:
        """Where DSCLOG2's SLOTS_TEXT is (its header's +148, in the tail), made writable; None without the
        helper."""
        at = self._tail_at(dicelog.TSR_SLOTS_OFF)
        if at is None:  # (a helper before the spell slots: none)
            return None
        table = (at, game.PARTY_SIZE * dicelog.SLOTS_SIZE)
        self.guest.allow([table])
        return table[0]

    def _label_slots(self) -> Optional[int]:
        """Where DSCLOG2's LBL_SLOTS are (its header's +1834:+1838, labels.slots_at), made writable;
        None without them (a helper before the labels)."""
        if self.tsr_hdr is None:
            return None
        seg, _, off = struct.unpack("<HHH", self.guest.read(self.tsr_hdr + labels.TSR_TAIL_SEG, 6))
        if not seg or not off:
            return None
        slots = (seg * 16 + off, labels.CLICK + 1)
        self.guest.allow([slots])
        return slots[0]

    def _large_bits(self) -> Optional[int]:
        """Where DSCLOG2's LARGE_BITS are (its header's +1834:+1842, as DSCLOG's tail), made writable;
        None without them (a helper before the creature size rule)."""
        if self.tsr_hdr is None:
            return None
        seg, = struct.unpack("<H", self.guest.read(self.tsr_hdr + sizes.TSR_TAIL_SEG, 2))
        off, = struct.unpack("<H", self.guest.read(self.tsr_hdr + sizes.TSR_LARGE, 2))
        if not seg or not off:
            return None
        bits = (seg * 16 + off, sizes.LARGE_BYTES)
        self.guest.allow([bits])
        return bits[0]

    def _untangled_pass(self) -> None:
        """DSCLOG2's UNTANGLED (the cahulaks' tangle: who can't be tangled by name, cahulaks.Untangled), made
        writable and kept; nothing in a helper before it."""
        if self.tsr_hdr is None:
            return
        at = cahulaks.Untangled.place(self.guest, self.tsr_hdr)
        if at is None:
            return
        self.guest.allow([(at, cahulaks.BIG_BYTES)])
        if self._untangled is None:
            self._untangled = cahulaks.Untangled()
        self._untangled.update(self.game, self.tsr_hdr)

    _untangled: Optional[cahulaks.Untangled] = None
    _walls = wallshade.Table()

    def _panel_ranges(self) -> bool:
        """DSCLOG2's combat log panel's picture (its far block, header +328:+140) and the header's
        words for it (+164 the Loader's stamp, +326 to +349 the panel's), made writable; False
        without them (a helper before the panel)."""
        if self.tsr_hdr is None:
            return False
        seg, = struct.unpack("<H", self.guest.read(self.tsr_hdr + combatlog.TSR_PANEL_SEG, 2))
        off, = struct.unpack("<H", self.guest.read(self.tsr_hdr + combatlog.TSR_PANEL_OFF, 2))
        if not seg or not off:
            return False
        want = [(seg * 16 + off, combatlog.PANEL_W * PANEL_H_MOST),
                (self.tsr_hdr + dicelog.TSR_STATS_STAMP, 2),
                (self.tsr_hdr + combatlog.TSR_PANEL_ON, combatlog.TSR_KEYS + 2 - combatlog.TSR_PANEL_ON)]
        if combatlog.takes_colors(self.guest):  # (Recompiled's word that the picture has the full colors' numbers)
            want.append((combatlog.COLORS_AT + len(combatlog.COLORS_READ), 1))
        self.guest.allow(want)
        return True

    def _moonlight_pass(self) -> None:
        from . import moonlight
        hours = moonlight.Hours(sequel=True)
        with self._writable(hours.ranges(self.game)):
            hours.update(self.game)

    def _relight_torches(self) -> List[str]:
        from . import lightart, ravitems, torchfuel
        with self._items_writable():
            return torchfuel.relight(self.game, ravitems.own_object(lightart.TORCH))

    def _burn_torches(self, minutes: int) -> List[str]:
        from . import lightart, ravitems, torchfuel
        with self._items_writable():
            return torchfuel.burn(self.game, ravitems.own_object(lightart.TORCH), minutes)

    def _night_pass(self, now: float) -> None:
        """The map's colours for the hour under the open sky (nighttint.py, DSCLOG2's NIGHT_SITE): the
        sequel's own cycled colours kept (RAV_CYCLED), NIGHT_ON's offset at the header's +2138."""
        if self.game is None or self.tsr_hdr is None or not self.header_holds(NIGHT_HDR_END):
            return
        if self._rav_night is None:
            self._rav_night = nighttint.NightTint(RAV_CYCLED, RAV_NIGHT_OFF, frozenset(), FK_VIEW_REDRAW,
                                                  self._rav_region_map, RAV_NIGHT_OUTDOORS, RAV_NIGHT_INDOOR,
                                                  buildings=TYR_BUILDINGS, picture_offset=20000,
                                                  area_palette=self._area_palette)
        at = self._rav_night.address(self.guest, self.tsr_hdr)
        if at < 0:
            return
        span = nighttint.LIGHT_BYTES
        if self._rav_night.world_capable:
            span += 5 + len(nighttint.worldlights.EMPTY)
        if self._rav_night.dark_capable:
            span = nighttint.TAIL_SPAN
        with self._writable([(at, span), (self.tsr_hdr + FK_VIEW_REDRAW, 2), (nighttint.EXACT_AT, nighttint.EXACT_SIZE),
                             (nighttint.OTHER_AT, nighttint.EXACT_SIZE), (sunshade.RECORD_AT, sunshade.RECORD_SIZE)]):
            self._rav_night.update(self.game, self.tsr_hdr, self.night_tint, self._dac_changes(), now)
    _rav_night: Optional[nighttint.NightTint] = None

    @property
    def night_pass(self) -> nighttint.NightTint:
        """The sequel's night pass once made (_night_tick), SL's before."""
        return self._rav_night or self._night

    def _rav_region_map(self, region: int) -> Optional[bytes]:
        """A region's map from the sequel's RGNxxx.GFF (its 'MAP ' chunk), for the night tint's roofed floors."""
        folder = self.game_dir if ravager.is_wotr_dir(self.game_dir) else ravager.find_dir(self.game_dir)
        from .files import find_file
        path = find_file(folder, "RGN%03X.GFF" % region) if folder else None  # (either case, as the game's files)
        return nighttint.region_map(path, "MAP ", region) if path else None

    def _region_palette(self, region: int) -> Optional[bytes]:
        """A region's palette from its RGNxxx.GFF: the Loader's copy, which the game reads where there is one (an area
        layout's), else the game folder's."""
        from . import launch
        folder = self.game_dir if ravager.is_wotr_dir(self.game_dir) else ravager.find_dir(self.game_dir)
        from .files import find_file
        return areapalette.read([find_file(f, "RGN%03X.GFF" % region) for f in (launch.DOS_DIR, folder) if f], region)

    def _panel_pass(self, now: float) -> None:
        """The Loader's stamp (DSCLOG2 takes the panel off when it is old), the palette's changes
        (DSCLOG2's count, for the panel's colours: SL's shadows' count) and the panel drawn
        (dicelog.DiceLog._update_panel, as Shattered Lands' four times a second)."""
        if not self._panel_ranges():
            return
        self.guest.write(self.tsr_hdr + dicelog.TSR_STATS_STAMP, self.guest.read(dicelog.BIOS_TIMER, 2))
        self._shadows.palettes, = struct.unpack("<H", self.guest.read(self.tsr_hdr + DSCLOG2_DAC_CHANGES, 2))
        self._update_panel(now)

    def _look_ranges(self) -> Optional[int]:
        """DSCLOG2's Look box words (header +150 to +161) and its LOOK_TEXT, made writable; LOOK_TEXT's
        address, None without them (a helper before the Look box)."""
        if self.tsr_hdr is None:
            return None
        off, = struct.unpack("<H", self.guest.read(self.tsr_hdr + dicelog.TSR_LOOK_OFF, 2))
        if not off:
            return None
        base = self.tsr_hdr - struct.unpack("<H", self.guest.read(self.tsr_hdr + dicelog.TSR_HDR_OFF, 2))[0]
        full_at = self._tail_at(dicelog.TSR_LOOK_FULL_OFF)  # (LOOK_FULL: the tail's)
        self.guest.allow(((self.tsr_hdr + dicelog.TSR_LOOK_SEQ, dicelog.TSR_LOOK_ON + 2 - dicelog.TSR_LOOK_SEQ),
                          (base + off, dicelog.LOOK_SIZE)) + (((full_at, dicelog.LOOK_FULL_SIZE),) if full_at else ()))
        return base + off

    def set_monster_info(self, on: bool) -> None:
        """Shattered Lands' switch, into DSCLOG2's header once it has the Look box."""
        self.monster_info = on
        if self._look_ranges() is not None:
            self.guest.write(self.tsr_hdr + dicelog.TSR_LOOK_ON, struct.pack("<H", int(on)))

    def _answer_look(self) -> List[str]:
        """Shattered Lands' (DSCLOG asks about a creature looked at in a fight), with the sequel's
        monster_lines: the Look box's short lines, and the whole description for the dialogue window as the
        box closes (DSCLOG2's LOOK_FULL, UNLOOK) when the helper has room for it (its header's +158)."""
        text_at = self._look_ranges()
        if text_at is None:
            return []
        seq, = struct.unpack("<H", self.guest.read(self.tsr_hdr + dicelog.TSR_LOOK_SEQ, 2))
        if seq == self._look_seq:
            return []
        self._look_seq = seq
        who, = struct.unpack("<H", self.guest.read(self.tsr_hdr + dicelog.TSR_LOOK_WHO, 2))
        short: List[str] = []
        full: List[str] = []
        index = self.game.combatant_creature(who)
        if index is not None and index >= game.PARTY_SIZE:
            try:
                short, full = monster_lines(self.game, index, self.monster_ac(index),
                                            resistance.against(self.game, who)[0])
            except (struct.error, IndexError, ValueError):
                short, full = [], []
        text = "|".join(short).encode("cp437", "replace")[:dicelog.LOOK_SIZE - 1]
        full_at = self._tail_at(dicelog.TSR_LOOK_FULL_OFF)
        if full_at:  # (the window only when there's more to say than the box's HP, AC and THAC0, as SL's)
            whole = " ".join(full).replace("%", " pct").encode("cp437", "replace")[:dicelog.LOOK_FULL_SIZE - 1] \
                if len(full) > 1 else b""
            if whole and whole.decode("cp437") not in self._own_text:  # (not dialogue: the Dialogue tab leaves it out)
                self._own_text.append(whole.decode("cp437"))
            self.guest.write(full_at, whole + b"\0")
        self.guest.write(text_at, text + b"\0")
        self.guest.write(self.tsr_hdr + dicelog.TSR_LOOK_REPLY, struct.pack("<H", seq))
        return [f"Look: {full[0]}"] + [f"    {line}" for line in full[1:]] if full else []

    def _float(self, thing, text, colour, now, priority=0, number=False) -> None:
        """Shattered Lands' names over figures (labels.py), into DSCLOG2's slots once it has them."""
        if self._label_slots() is not None:
            super()._float(thing, text, colour, now, priority, number)

    def _kit_tick(self, now: float) -> None:
        """SL's (KIT_OUTDOORS with the day and the night's bits, the dances and Wild Fighting ended with a
        fight), DSCLOG2's header bytes for them (+350 to +355, as DSCLOG's: its KITS) made writable."""
        if self.tsr_hdr is not None and self.game is not None:
            kit_bytes = (self.tsr_hdr + dicelog.TSR_KIT_OUTDOORS, KIT_HEADER_BYTES)
            self.guest.allow([kit_bytes])
        super()._kit_tick(now)

    def _target_ranges(self) -> Optional[int]:
        """DSCLOG2's words for choosing an enemy and its ring (header +244 to +259: RINGS_ON, RED's
        offset, TARGET_ON, the Tab and Enter counts, HIT_TARGET; +230 and +232, PAN_X and PAN_Y, the
        view scrolled to the chosen enemy off the screen, as DSCLOG's: targeting.TSR_PAN) and RED, made
        writable; RED's address, None without them (a helper before Tab: its RED offset 0). (A helper
        before PAN had zeros there that nothing read: the Loader's adding to them did nothing.)"""
        if self.tsr_hdr is None:
            return None
        red_off, = struct.unpack("<H", self.guest.read(self.tsr_hdr + rings.TSR_RED, 2))
        far, = struct.unpack("<H", self.guest.read(self.tsr_hdr + rings.TSR_FAR_SEG, 2))
        if not red_off or not far:
            return None
        self.guest.allow(((self.tsr_hdr + rings.TSR_RINGS_ON, targeting.TSR_ATTACK + 2 - rings.TSR_RINGS_ON),
                          (self.tsr_hdr + targeting.TSR_PAN, 4), (far * 16 + red_off, 256)))
        return far * 16 + red_off

    def _target_pass(self, now: float) -> List[str]:
        """Shattered Lands' choosing an enemy (targeting.py: Tab and Shift+Tab counted by DSCLOG2, the
        enemies the nearest first, HIT_TARGET; the line "Chosen with Tab: ..., needs 14+ (35%)" with the
        chance to hit, hit_chance) and its ring (ring_mode; RED made from DSCLOG2's palette, DAC_TICK's,
        whenever it changes: rings.red_table in the sequel's colours)."""
        red_at = self._target_ranges()
        if red_at is None or self.game is None:
            return []
        foes = self._foes = rings.enemies(self.game)
        out = self._targeting.update(self.game, self.tsr_hdr, True, foes,
                                     lambda turn, chosen: hitchance.line(self._swings(turn, chosen)),
                                     lambda turn, chosen: any(s.missile for s in self._swings(turn, chosen)))
        on = self.ring_mode != rings.OFF
        changes, = struct.unpack("<H", self.guest.read(self.tsr_hdr + DSCLOG2_DAC_CHANGES, 2))
        if on and changes and changes != self._red_at and not self._gold:  # (RED gold while Alt marks: _marks)
            dac_off, = struct.unpack("<H", self.guest.read(self.tsr_hdr + rings.TSR_DAC, 2))
            far, = struct.unpack("<H", self.guest.read(self.tsr_hdr + rings.TSR_FAR_SEG, 2))
            self.guest.write(red_at, rings.red_table(self.guest.read(far * 16 + dac_off, 768), RED_FIRST, RED_LAST))
            self._red_at = changes
        want = int(bool((on and self._red_at is not None) or self._gold))
        if want != self._rings_on:
            self.guest.write(self.tsr_hdr + rings.TSR_RINGS_ON, struct.pack("<H", want))
            self._rings_on = want
        return out

    _red_at: Optional[int] = None  # (DSCLOG2's count of palette changes RED was made at)
    _gold: Optional[int] = None  # (while Alt's rings are up: DSCLOG2's count of palette changes RED was made gold at)
    _ring_tab: Optional[bytes] = None  # (RING_TAB as last written)

    def _marks(self, now: float) -> None:
        """SL's (Alt held on the map out of a fight: a gold ring under everything that can be used, usable.py, the
        names of those nearest the pointer), on DSCLOG2's RING_TAB (its header's +246) and RED, which is the Tab
        ring's red again once Alt is let go (rings.py's Rings has the table's one owner in SL; here _target_pass
        makes RED red, and leaves it while the marks are up). Each change of the table has the view drawn again
        (DSCLOG2's VIEW_REDRAW)."""
        if self.game is None or not self._fight_keys_helper() or self._label_slots() is None:
            return
        if self.show_usable and self._labels.font is None and not self._labels_font_tried:
            self._labels_font_tried = True
            self._labels.font = dicelog._game_font(self.game_dir)
        table = self._usable.update(self.game, self.tsr_hdr, self.show_usable, now, self._labels)
        hdr = self.tsr_hdr
        far = struct.unpack("<H", self.guest.read(hdr + rings.TSR_FAR_SEG, 2))[0] * 16
        tab_at = far + struct.unpack("<H", self.guest.read(hdr + rings.TSR_RING_TAB, 2))[0]
        red_at = far + struct.unpack("<H", self.guest.read(hdr + rings.TSR_RED, 2))[0]
        changes = self._dac_changes()
        with self._writable([(tab_at, RING_THINGS), (red_at, 256), (hdr + FK_VIEW_REDRAW, 2),
                             (hdr + rings.TSR_RINGS_ON, 2)]):
            want = (table or bytes(RING_THINGS))[:RING_THINGS]
            dac = lambda: self.guest.read(far + struct.unpack("<H", self.guest.read(hdr + rings.TSR_DAC, 2))[0], 768)
            if table is not None and self._gold != changes:  # (gold, made again when the palette changes)
                self.guest.write(red_at, rings.gold_table(dac(), RED_FIRST, RED_LAST))
                self._gold = changes
                if not self._rings_on:
                    self.guest.write(hdr + rings.TSR_RINGS_ON, struct.pack("<H", 1))
                    self._rings_on = 1
            elif table is None and self._gold is not None:  # (Alt let go: the Tab ring's red again)
                self.guest.write(red_at, rings.red_table(dac(), RED_FIRST, RED_LAST))
                self._gold = None  # (only once RED is red again: a refused write is tried on the next pass, #1115)
                self._red_at = changes
            if want != self._ring_tab:
                self.guest.write(tab_at, want)
                self._ring_tab = want
                shadows.redraw(self.game, hdr)
    _rings_on: Optional[int] = None  # (RINGS_ON as last written)

    @contextmanager
    def _writable(self, ranges: List[Tuple[int, int]]) -> Iterator[None]:
        """RANGES (address, size) writable while a pass runs, then read only again."""
        before = self.guest.writable
        self.guest.writable = before + [r for r in ranges if r not in before]
        try:
            yield
        finally:
            self.guest.writable = before

    def _fight_keys_helper(self) -> bool:
        """Whether DSCLOG2 has the squares, VIEW_REDRAW and RING_TAB (its header's +246, RING_TAB's offset, 0 in a
        helper before them)."""
        return self.tsr_hdr is not None and self.guest.read(self.tsr_hdr + rings.TSR_RING_TAB, 2) != b"\0\0"

    def _squares_ranges(self) -> List[Tuple[int, int]]:
        """What squares.Squares writes: SQUARES_ON, VIEW_REDRAW, SQ_MAP in DSCLOG2's PSP, LIGHT in its far block and
        SQ_AOO in its tail."""
        hdr = self.tsr_hdr
        far, = struct.unpack("<H", self.guest.read(hdr + rings.TSR_FAR_SEG, 2))
        light, = struct.unpack("<H", self.guest.read(hdr + FK_LIGHT, 2))
        out = [(hdr + FK_VIEW_REDRAW, 2), (hdr + FK_SQUARES_ON, 2),
               (hdr - squares.PSP_BYTES + squares.SQ_MAP_PSP, squares.MAP_BYTES), (far * 16 + light, 256)]
        red = aoo.sq_aoo_at(self.guest, hdr)  # (the threatened squares: SQ_AOO, in its tail)
        return out + [(red, squares.MAP_BYTES - 2)] if red else out

    def _dac_changes(self) -> int:
        """DSCLOG2's count of the palette's changes (DAC_TICK's): LIGHT made again when it counts (SL's
        shadows.Shadows.palettes)."""
        return struct.unpack("<H", self.guest.read(self.tsr_hdr + DSCLOG2_DAC_CHANGES, 2))[0]

    def _squares_pass(self, now: float) -> None:
        """SL's squares in reach (squares.py, in SL's _drawn four times a second), on DSCLOG2's SQUARES, and
        Alt's rings (_marks) as often."""
        if now < self._next_squares or self.game is None or not self._fight_keys_helper():
            return
        self._next_squares = now + dicelog.EFFECT_INTERVAL
        with self._writable(self._squares_ranges()):
            self._squares.update(self.game, self.tsr_hdr, self.show_squares and self.squares_shown, self._dac_changes())
        self._marks(now)  # (Alt's rings: the view scrolled, the names nearest the pointer)
        at = self._click_near_at()
        with self._writable([(at, clicknear.SIZE)]):
            self._click_near.update(self.game, at, now)
            self._foe_ways.update(self.game, at, self._near_foes(self._foes))

    def _click_near_at(self) -> int:
        """Where DSCLOG2's CLICK_NEAR is (clicknear.py): in its far block, in RING_TAB's bytes past the things it reads."""
        far, tab = (struct.unpack("<H", self.guest.read(self.tsr_hdr + n, 2))[0] for n in (rings.TSR_FAR_SEG, rings.TSR_RING_TAB))
        return far * 16 + tab + RING_THINGS

    _next_squares = 0.0

    def _dust_pass(self, now: float) -> None:
        """SL's dust (dust.py) on DSCLOG2's DUST: LIGHT made from the palette each time DSCLOG2 counts it changed
        (dust.light_table in the sequel's colours, RED_FIRST to RED_LAST: only sand and dirt have a lighter one), then
        DUST_ON set; DUST_ON cleared with SHOW_DUST off (RAV_NO_DUST, a control). Nothing for a helper without DUST
        (its DUST_SIG not there)."""
        if now < self._next_dust or self.game is None or not self._fight_keys_helper():
            return
        self._next_dust = now + dicelog.EFFECT_INTERVAL
        hdr = self.tsr_hdr
        if self.guest.read(hdr + DUST_SIG, 2) != struct.pack("<H", DUST_SIG_WORD):
            return
        far = struct.unpack("<H", self.guest.read(hdr + rings.TSR_FAR_SEG, 2))[0] * 16
        light = far + struct.unpack("<H", self.guest.read(hdr + FK_LIGHT, 2))[0]
        changes = self._dac_changes()
        with self._writable([(hdr + DUST_ON, 2), (light, 256)]):
            if not self.show_dust:
                if self._dust_light is not None or self.guest.read(hdr + DUST_ON, 2) != b"\0\0":
                    self.guest.write(hdr + DUST_ON, struct.pack("<H", 0))
                self._dust_light = None
                return
            if changes and changes != self._dust_light:
                dac_at = far + struct.unpack("<H", self.guest.read(hdr + rings.TSR_DAC, 2))[0]
                dac = self.guest.read(dac_at, 768)
                self.guest.write(light, dust.light_table(dac, RED_FIRST, RED_LAST, DUST_LEAST, DUST_LIGHTER))
                self._dust_light = changes
                self.guest.write(hdr + DUST_ON, struct.pack("<H", 1))

    _next_dust = 0.0

    def _ghost_pass(self, now: float) -> None:
        """SL's see-through figures (ghost.py) on DSCLOG2's: BLEND and REP made from the palette each time DSCLOG2
        counts it changed, GHOST_TAB from the effects; nothing for a helper without them (its GHOST_BLEND 0)."""
        if now < self._next_ghost or self.game is None or not self._fight_keys_helper():
            return
        self._next_ghost = now + dicelog.EFFECT_INTERVAL
        hdr = self.tsr_hdr
        if self.guest.read(hdr + GHOST_BLEND, 2) == b"\0\0":
            return
        if self._rav_ghosts is None:
            self._rav_ghosts = RavGhosts()
        at = self._rav_ghosts.places(self.guest, hdr)
        if at is None:
            return
        blend, rep, tab = at
        with self._writable([(blend, ghost.REP_COUNT * 256), (rep, 256), (tab, 80), (hdr + GHOST_ON, 2),
                             (hdr + FK_VIEW_REDRAW, 2)]):
            self._rav_ghosts.update(self.game, hdr, self.show_ghosts, self._dac_changes(),
                                lambda: shadows.redraw(self.game, hdr))

    def _dress_pass(self, now: float) -> None:
        """The party's figures in their class outfits (ravdress.RavDresser), four times a second, once the game
        reads the Loader's OBJEX2.GFF; nothing without Shattered Lands' folder (the pictures are made from it)."""
        if now < self._next_dress or self.game is None:
            return
        self._next_dress = now + DRESS_INTERVAL
        if self._rav_dresser is None:
            if now < self._dresser_retry:
                return
            self._dresser_retry = now + 30.0
            from . import launch, ravdress
            copy = os.path.join(launch.DOS_DIR, ravager.OBJECTS_COPY)
            sources = ravdress.Sources.from_files(launch.sl_files_dir(),
                                                  ravager.find_dir(launch.load_settings().get("game_dir")))
            if sources is None or not os.path.exists(copy):
                return
            self._rav_dresser = ravdress.RavDresser(self.game, sources, copy)
        try:
            with self._writable(self._rav_dresser.writable()):
                self._rav_dresser.update(self._shape.live)
        except (struct.error, IndexError, ValueError, OSError):
            pass

    _next_dress = 0.0
    _dresser_retry = 0.0
    _rav_dresser = None
    _next_ghost = 0.0
    _rav_ghosts: Optional[RavGhosts] = None
    _ghost_told = False  # (_ghost_room looked)
    show_ghosts = True  # (the see-through figures: RAV_NO_GHOST, a control, turns them off)
    _dust_light: Optional[int] = None  # (DSCLOG2's palette count LIGHT was last made at)
    show_dust = True  # (the walkers' dust: RAV_NO_DUST, a control, turns it off)

    def _squares_key(self, now: float) -> List[str]:
        """SL's (R on the map in a fight shows or hides the squares in reach, read from the BIOS keyboard
        buffer: keywatch.py; the sequel's map keys, its table at 1F091h, have no R), on DSCLOG2's SQUARES."""
        if self.game is None:
            return []
        pressed = self._keys.pressed(self.game.guest, (keywatch.KEY_R, keywatch.KEY_SHIFT_R), now)  # (held: once)
        if not pressed or not self.show_squares or not self._fight_keys_helper():
            return []
        if self.game._word(quicksave.SCREEN_IS) != quicksave.ON_MAP or not self.game.in_combat():
            return []
        self.squares_shown = not self.squares_shown
        dicelog._remember({"squares_shown": self.squares_shown})
        with self._writable(self._squares_ranges()):
            self._squares.update(self.game, self.tsr_hdr, self.squares_shown, self._dac_changes())
        turn = self.game.whose_turn()
        self._float(turn if turn is not None and turn < game.PARTY_SIZE else 0,
                    "Squares shown" if self.squares_shown else "Squares hidden", labels.SPELL_INK, now)
        return ["Squares in reach: shown (R hides them)" if self.squares_shown
                else "Squares in reach: hidden (R shows them)"]

    def _move_back_pass(self) -> List[str]:
        """SL's (moveback.py: F10 after the last step gives the walk back), the member's turn flags and its
        walk's words made writable while it runs."""
        if self.game is None or not self.game.in_combat():
            return super()._move_back_pass()
        turn = self.game.whose_turn()
        creature = self.game.combatant_creature(turn) if turn is not None and turn < game.PARTY_SIZE else None
        if creature is None:
            return super()._move_back_pass()
        load = self.game.load_seg
        flags = (load + moveback.POINTS_SEG) * 16 + moveback.FLAGS_OFF + creature * 2
        walk = (load + moveback.WALK_SEG) * 16
        with self._writable([(flags, 2), (walk + moveback.WALK_STEP + turn * moveback.WALK_STEP_SIZE, 1),
                             (walk + moveback.WALK_LEFT + turn * moveback.WALK_LEFT_SIZE, 2)]):
            return super()._move_back_pass()

    def _quick_ranges(self) -> bool:
        """DSCLOG2's quick save words (its header's +1904 to +1917), SAVE_TEXT, and the game's page letters
        and the save window's chosen row, made writable (quicksave.QuickSave.ranges); False without them (a
        helper before QUICK SAVES: SAVE_TEXT's offset 0)."""
        if self.tsr_hdr is None or self.game is None:
            return False
        off, = struct.unpack("<H", self.guest.read(self.tsr_hdr + QUICK_LAYOUT.save_off, 2))
        if not off:
            return False
        self.guest.allow(self.quicksave.ranges(self.game, self.tsr_hdr))
        return True

    def _view_pass(self, loading: bool) -> None:
        """The view back on the party after a load that left it elsewhere (ravview.py)."""
        if self.tsr_hdr is None or self.game is None or self._target_ranges() is None \
                or self.game._word(QUICK_LAYOUT.screen_is) != quicksave.ON_MAP:
            return
        with self._writable([(self.game.ds * 16 + ravview.LIMITS, 8)]):
            self._view.update(self.game, self.tsr_hdr, loading)

    def _quick_pass(self, loading: bool, now: float) -> List[str]:
        """Shattered Lands' (quicksave.py: F5, F9, the autosaves; "Quick save" over the leader), on DSCLOG2's
        QUICK SAVES."""
        if not self._quick_ranges():
            if loading:
                self.quicksave.loaded()
            return []
        return super()._quick_pass(loading, now)

    def _write_slots(self) -> None:
        """Shattered Lands' (the lines for the USE screen), into DSCLOG2's SLOTS_TEXT."""
        if self._slots_table() is not None:
            super()._write_slots()

    def _slots_at(self) -> int:
        """(SL's _write_slots' table: DSCLOG2's is in its tail.)"""
        return self._slots_table()

    def _routine_parts(self, attacker_combatant: int, target_combatant: int, melee: bool) -> List[Tuple[str, int]]:
        """What the sequel's to-hit routine works out from an effect rather than adds for having it: the
        target's Life Drained (2 worse a level), the attacker's Berserk by its preserver level, a Soothe's
        Extra Hit Points in melee."""
        g = self.game
        mine = g._effect_ids(attacker_combatant)
        parts: List[Tuple[str, int]] = []
        drained = g._first_effect(target_combatant, LIFE_DRAINED)
        if drained is not None and drained[8]:
            parts.append((f"target's Life Drained ({drained[8]})", -2 * drained[8]))
        attacker = g.combatant_creature(attacker_combatant) if BERSERK in mine else None
        if attacker is not None:
            level = g.dual_level(attacker, BERSERK_CLASS) - 1
            parts.append(("Berserk", level - int(level / 3)))
        extra = g._first_effect(attacker_combatant, EXTRA_HP) if EXTRA_HP in mine and melee else None
        if extra is not None and struct.unpack_from("<H", extra, 4)[0] == SOOTHE:
            parts.append(("Soothe", -2))
        return parts

    def _hit_effects(self, attacker: int, attacker_combatant: int, target_combatant: int, mode: Optional[int],
                     item_type: Optional[int], e) -> List[Tuple[str, int]]:
        """The sequel's to-hit routine (628h:66h, 8599Eh; SL's 5B8h:EDh), besides STR or DEX: the target's
        Life Drained, the attacker's effects (HIT_EFFECTS_RAV; Berserk by its preserver level), a Soothe's
        Extra Hit Points in melee, the target's Blurry, Prayer, a halfling's +1 with a sling or a staff sling
        (SL's _halfling_shot); the girdle of Urnst (DSCLOG2's ITEM_REAR)."""
        g = self.game
        mine, theirs = g._effect_ids(attacker_combatant), g._effect_ids(target_combatant)
        parts = self._routine_parts(attacker_combatant, target_combatant, mode is not None and mode <= 1)
        parts += [(name, value) for eid, value, name in HIT_EFFECTS_RAV if eid in mine]
        if g.effect_from(attacker_combatant, game.CONTROLLED_EFFECT, game.CONTROL_BODY_SPELL):
            parts.append(("Control Body", game.CONTROL_BODY_TO_HIT))
        if BLURRY in theirs:
            parts.append(("target's Blurry", -2))
        if PRAYER in mine:
            prayer = g._first_effect(attacker_combatant, PRAYER)
            same = prayer is not None and g._side(struct.unpack_from("<h", prayer, 2)[0]) == g._side(attacker_combatant)
            parts.append(("Prayer", 1 if same else -1))
        if self._halfling_shot(attacker, mode, item_type, e):
            parts.append(("halfling", 1))
        on = lambda combatant, eid: eid in g._effect_ids(combatant)
        return parts + self._mod_hit_effects(attacker_combatant, target_combatant, mode, item_type, on)

    def _mod_hit_effects(self, attacker_combatant: int, target_combatant: int, mode: Optional[int],
                         item_type: Optional[int], on) -> List[Tuple[str, int]]:
        """SL's, the girdle of Urnst alone (DSCLOG2's ITEM_REAR): the sequel has no Fogbolt, and a stinkpot's
        Nauseated is taken off after the set-up (_after_setup)."""
        return [part for part in super()._mod_hit_effects(attacker_combatant, target_combatant, mode, item_type, on)
                if part[0] == "target's Girdle of Urnst"]

    CLAW_IN_SETUP = False  # (DSCLOG2's NS_SWING, after the set-up: _after_setup)

    def _after_setup(self, attacker_combatant: Optional[int], target_combatant: Optional[int] = None,
                     e=None, item: Optional[int] = None) -> List[Tuple[str, int]]:
        """A nauseated attacker's -2 (DSCLOG2's STINK_SWING, at the hit routine's swing: after the set-up);
        with the new spells (DSCLOG2's NS_SWING) a fogged attacker's -3, +2 on a fogged target, and Erdlu
        Claw's +1 for an unarmed attack of the first set (the set-up's SETUP_NATURAL_LOCAL 0)."""
        out: List[Tuple[str, int]] = []
        if attacker_combatant is None:
            return out
        mine = self.game._effect_ids(attacker_combatant)
        if ravager.NAUSEATED in mine:
            out.append(("Nauseated", -STINK_TO_HIT))
        if ravspells.PAIN_EFFECT in mine:  # (Symbol of Pain's In Pain: DSCLOG2's STINK_SWING, whatever the rules)
            out.append(("In Pain", -4))
        mode = e.arg(0x16) if e is not None else None
        if mode is not None and mode > 1 and (self.in_winds(attacker_combatant) or self.in_winds(target_combatant)):
            out.append(("Reverse Winds", -RW_TO_HIT))  # (DSCLOG2's RW_SWING: a missile from or at one in the winds)
        if not self.game.rules & game.RULE_NEW_SPELLS:
            return out
        if ravspells.FOG_EFFECT in mine:
            out.append(("Fogbolt", -3))
        if target_combatant is not None and ravspells.FOG_EFFECT in self.game._effect_ids(target_combatant):
            out.append(("target's Fogbolt", 2))
        natural = e.parent_local(game.SETUP_NATURAL_LOCAL) if e is not None else None
        if ravspells.CLAW_EFFECT in mine and (item is None or item < 0 or item >= game.NO_ITEM) \
                and natural is not None and natural & game.SETUP_FLAG_MASK == 0:
            out.append(("Erdlu Claw", 1))
        return out

    def _plus_counts(self, target_combatant: int, on) -> bool:
        """The weapon's plus counts unless the target has an Anti Magic Shell (the set-up's 608h:20h, 5C745h)."""
        return not on(target_combatant, ANTI_MAGIC)

    def _is_save_roll(self, e) -> bool:
        """SL's, with the sequel's saving throw's frame (66D26h): the target's creature record's far
        pointer at [BP-0Ah] (SL's [BP-1Eh]), set before the d20 (66E33h). Abjure's d20 has the same pointer there
        (its line was lost, and the creature sent away took its damage "from spell -980": played 2026-12-29)."""
        if e.parent_code.startswith(dicelog.ABJURE_ROLL_RETURN):
            return False
        target = e.parent_arg(6)
        index = self.game.combatant_creature(target) if target is not None else None
        off, seg = e.parent_local(-0x0A), e.parent_local(-0x08)
        if index is None or off is None or seg is None:
            return False
        table = game.far_pointer(self.guest, self.game.ds, game.CREATURES_PTR)
        return (seg & 0xFFFF) * 16 + (off & 0xFFFF) == table + index * game.CREATURE_SIZE

    def _deaths_tick(self, loading: bool) -> List[str]:
        """SL's, the hit points, status and most hit points it writes made writable."""
        if not loading:
            self.guest.allow(deathrules.ranges(self.game))
        return super()._deaths_tick(loading)

    def _blast_pass(self, now: float) -> List[str]:
        """Psionic Blast's imagined wounds given back as a fight ends (SL's psiblast.BlastWatch): DSCLOG2's
        BLAST_HP (its header's +1814, BLAST_LOSS) and the party's hit points and status made writable."""
        if self.tsr_hdr is None or self.game is None:
            return []
        table = game.table_pointer(self.guest, self.game.ds, game.CREATURES_PTR)
        want = [(self.tsr_hdr + psiblast.TSR_BLAST, 2 * game.PARTY_SIZE)]
        for c in range(game.PARTY_SIZE):
            at = table + c * game.CREATURE_SIZE
            want += [(at, 2), (at + game.CREATURE_STATUS, 1)]
        self.guest.allow(want)
        return self._blast.tick(self.game, self.tsr_hdr, now)

    def _creation_pass(self, now: float) -> List[str]:
        """SL's creation lines from DSCLOG2's RL_TRY (its header's +280, +282: each try's 4d4): once the
        die has been still CREATION_HP_WAIT, each ability's best of four 4d4, +4, the race's adjustment."""
        self._creation_tries_moved(now)
        return self._creation_due(now)  # (and a RECALL's lines, as SL's)

    def _creation_ability(self, e, roll: int, now: float = 0.0) -> List[str]:
        """An ability's 4d4 as the ring has it: nothing of its own (the lines are RL_TRIES', _creation_pass),
        but known for what it is, where it waited as dice no spell claimed ("Dice: 4d4 = ..." for each)."""
        return []

    def _pass_loading(self, now: float) -> Tuple[bool, List[str]]:
        """The sequel's loading check: unknown is loading, with nothing said (no save asked for)."""
        try:
            return self._party_check(now), []
        except Exception:
            return True, []

    def _look_answered(self) -> List[str]:
        """The Look box: answered at once (the game waits for it)."""
        if not self.monster_info:
            return []
        self.set_monster_info(True)
        return self._answer_look()

    def _labels_tick(self, now: float) -> None:
        """Names over figures: those whose time is up taken off."""
        if self._label_slots() is not None:
            self._labels.on = self.floating_names
            self._labels.tick(self.guest, self.tsr_hdr, now)

    @contextmanager
    def _items_writable(self, header: Tuple[int, ...] = ()) -> Iterator[None]:
        """The bytes looting and selling write (loot.py, sell.py: pickpocket's and ring's item moves) made
        writable while they run, then read only again: the item table, the things, the free lists' words,
        the party's three item lists' heads, the party's money, and the helper's header words HEADER (their
        offsets). The item gate (itemgate.py) holds the game still for the writes, as in Shattered Lands."""
        gd, before = self.game, self.guest.writable
        ds = gd.ds * 16
        creatures = game.table_pointer(self.guest, gd.ds, game.CREATURES_PTR)
        want = [(game.far_pointer(self.guest, gd.ds, game.ITEMS_PTR), itemgate.ITEM_RECORDS * game.ITEM_SIZE),
                ((gd.load_seg + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF,
                 (itemgate.THING_COUNT + itemgate.THINGS_PAST) * 3),
                (ds + ring.FREE_THINGS, 2), (ds + ring.THINGS_USED, 2), (ds + ring.FREE_ITEMS, 2),
                ((gd.load_seg + game.MONEY_SEG) * 16 + game.MONEY, 4)]
        want += [(creatures + c * game.CREATURE_SIZE + game.CREATURE_ITEM_LISTS[0], 6) for c in range(game.PARTY_SIZE)]
        want += [(self.tsr_hdr + at, 2) for at in header]
        self.guest.writable = before + [r for r in want if r not in before]
        try:
            yield
        finally:
            self.guest.writable = before

    def _gear_pass(self) -> List[str]:
        """Fuller starting gear (startgear.fill, the sequel's items: rav_items), on DSCLOG2's GEAR_DONE: the
        Loader's heartbeat (LOADER_BEAT, its header's +1865) written every pass, and with GEAR_DUE (+1830) set
        the new character DONE has just made (GEAR_WHO, +1867: game.being_new's GD.making) given its gear
        while DONE waits; then the members whose items changed (GEAR_GIVEN, +1831) and GEAR_DUE cleared. The
        item moves writable while it runs (_items_writable); the game's item lists moving: the next pass."""
        if self.tsr_hdr is None or self.game is None:
            return []
        hdr = self.tsr_hdr
        want = [(hdr + dicelog.TSR_GEAR_DUE, 2), (hdr + dicelog.TSR_LOADER_BEAT, 2), (hdr + dicelog.TSR_GEAR_WHO, 1)]
        self.guest.allow(want)
        self.guest.write(hdr + dicelog.TSR_LOADER_BEAT, self.guest.read(dicelog.BIOS_TIMER, 2))
        if not self.guest.read(hdr + dicelog.TSR_GEAR_DUE, 1)[0]:
            return []
        out: List[str] = []
        if self.starting_gear or self.first_pick_weapon or self.kit_start_gear:
            if not self._items_still():
                return []
            def items() -> Dict[int, frozenset]:
                mine: Dict[int, set] = {}
                for i in self.game.party_items():
                    mine.setdefault(i.member, set()).add((i.index, i.record))
                return {m: frozenset(v) for m, v in mine.items()}
            before = items()
            who = self.guest.read(hdr + dicelog.TSR_GEAR_WHO, 1)[0]
            self.game.making = None if who == 0xFF else who
            new_items = (getattr(self, "_settings", None) or {}).get("new_items", True) is not False
            self.game.new_items = new_items  # (ravgear's items there: rav_weapon, ravfirstweapon)
            try:
                with self._items_writable():
                    if self.first_pick_weapon:  # (a warrior's weapon a +1 of its first pick: ravfirstweapon)
                        out += ravfirstweapon.fill(self.game, new_items)
                    if self.kit_start_gear:  # (the kit's: ravkitstart, its armour made leather before the
                        if self.game.rules & game.RULE_KITS:  # classes' step leaves it behind; then what the
                            out += ravkitstart.kit_gear(self.game, new_items)  # classes can't use left behind)
                        out += weaponchoice.class_gear(self.game)
                    if self.first_pick_weapon:  # (last of the hands': a second weapon the game would refuse again)
                        out += ravfirstweapon.lighter_second(self.game, new_items)
                    if self.starting_gear:
                        out += startgear.fill(self.game)
                    out += pickpocket.mend_lists(self.game)  # (the game had a thief's spare dagger in the list of held things)
                    if self.first_pick_weapon or self.kit_start_gear:  # (the weapon in hand first in its list: the weapon lines)
                        ravfirstweapon.weapon_first(self.game)
            finally:
                self.game.making = None
                itemgate.release(self.game)
            after = items()
            given = sum(1 << m for m in range(game.PARTY_SIZE) if before.get(m) != after.get(m))
            self.guest.write(hdr + dicelog.TSR_GEAR_GIVEN, bytes((given,)))
        self.guest.write(hdr + dicelog.TSR_GEAR_DUE, b"\0")
        return out

    def _answer_pick(self) -> List[str]:
        """Shattered Lands' Pick Pockets button (DiceLog._answer_use's PICKED_BY: pickpocket.attempt), on
        DSCLOG2's PICK POCKETS: PICK_ON (its header's +2000) set while the helper has it; someone clicked on
        with the thief's pointer (PICK_SEQ, +2002, ahead of PICK_REPLY), their pocket tried by that thief
        (PICK_THIEF), the item gate held and the request looked at again before anything is moved (one
        DSCLOG2 gave up waiting for is dropped); what came of it into PICK_TEXT (+2012's), PICK_TAKEN set
        and PICK_REPLY given PICK_SEQ; a thing or the coins lifted, the purse's sound with the words (PICK_SOUND,
        +1824, as DSCLOG's: PP_HAND plays it). No XP (SL's three weapons worth a quest's are not the sequel's)."""
        if self.tsr_hdr is None or self.game is None:
            return []
        hdr = self.tsr_hdr
        text_off, = struct.unpack("<H", self.guest.read(hdr + PP_TEXT_OFF, 2))
        if not text_off:
            return []  # (a helper before PICK POCKETS)
        base = hdr - struct.unpack("<H", self.guest.read(hdr + dicelog.TSR_HDR_OFF, 2))[0]
        want = [(hdr + PP_ON, PP_TEXT_OFF - PP_ON), (base + text_off, dicelog.PICK_SIZE),
                (hdr + dicelog.TSR_PICK_SOUND, 2)]
        self.guest.allow(want)
        if self.guest.read(hdr + PP_ON, 2) != struct.pack("<H", dicelog.PICK_BUTTON):
            self.guest.write(hdr + PP_ON, struct.pack("<H", dicelog.PICK_BUTTON))
        seq = self.guest.read(hdr + PP_SEQ, 2)
        if seq == self.guest.read(hdr + PP_REPLY, 2):
            return []
        result = None
        try:
            thing, thief = struct.unpack("<HH", self.guest.read(hdr + PP_WHO, 4))
            with self._items_writable():
                itemgate.hold(self.game)  # (held, DOSBox paused, before anything is moved)
                try:
                    if self.guest.read(hdr + PP_REPLY, 2) == seq:
                        return []  # (DSCLOG2 gave up waiting: the talk went on, nothing moved)
                    it = ring.Items(self.game)
                    kind, index = it.thing(thing) if 0 <= thing < ring.THING_COUNT else (None, None)
                    if self._fighting():
                        result = pickpocket.Attempt(pickpocket.NOT_IN_A_FIGHT, [])
                    elif kind == 2:
                        creatures = game.table_pointer(self.guest, self.game.ds, game.CREATURES_PTR)
                        lists = (creatures + index * game.CREATURE_SIZE + game.CREATURE_ITEM_LISTS[0], 6)
                        self.guest.allow([lists])  # (the person's lists, emptied)
                        result = pickpocket.attempt(self.game, self.picked, who=index, thief=thief & 0xFF,
                                                    bright=self._bright())
                    if result is None:
                        result = pickpocket.Attempt("There are no pockets to pick there.", [])
                finally:
                    itemgate.release(self.game)
        except itemgate.ItemsBusy:
            return []  # (the game changing its item lists: answered in a later pass)
        except (struct.error, IndexError, ValueError):
            result = None
        text = (result.text if result else "").encode("cp437", "replace")[:dicelog.PICK_SIZE - 1]
        self.guest.write(base + text_off, text + b"\0")
        caught = result is not None and result.caught
        self._mark_caught(caught)
        self.guest.write(hdr + PP_TAKEN, struct.pack("<H", dicelog.PICK_CAUGHT if caught else int(result is not None)))
        lifted = result is not None and result.lifted
        self.guest.write(hdr + dicelog.TSR_PICK_SOUND, struct.pack("<H", sounds.PICK_SOUND if lifted else 0xFFFF))
        self.guest.write(hdr + PP_REPLY, seq)
        if not result:
            return []
        if result.key:
            self._remember_pick(result.key)
        if result.text and result.text not in self._own_text:  # (not dialogue: the Dialogue tab leaves it out)
            self._own_text.append(result.text)
        return result.log or [result.text]

    spell_arrows = True  # (a Spellarcher's arrows buttons: ARROWS_ON; off for a control)
    ARROWS_RECHECK = 5.0  # (seconds between asks while the arrows' objects aren't there: _arrows_ready)

    def _arrows_ready(self) -> bool:
        """Whether the Loader's copy of OBJEX.GFF has all three spell arrows' objects (ravarrows.objects_ready):
        without them an arrow made would be an item of no object, so no buttons are offered. Yes is kept; no is
        asked again every ARROWS_RECHECK seconds (a copy unreadable for a moment, or made later, #1004: else the
        buttons stayed off for the whole log)."""
        import time
        if getattr(self, "_arrows_objects", None):
            return True
        now = time.monotonic()
        if now < getattr(self, "_arrows_next", 0.0):
            return False
        from . import ravarrows
        self._arrows_objects = ravarrows.objects_ready()
        self._arrows_next = now + self.ARROWS_RECHECK
        return self._arrows_objects

    def _mark_caught(self, caught: bool) -> None:
        """SL's, with that number writable."""
        numbers = game.numbers_pointer(self.game)
        if numbers:
            with self._writable([(numbers + pickpocket.CAUGHT_NUMBER * 2, 2)]):
                super()._mark_caught(caught)

    def _festival_mark(self, clock: int) -> None:
        """SL's (the festival's number, the added maps' night flags) with those numbers writable (the guest drops
        other writes: in the play the number stayed 0, and the greetings, which test it, never came)."""
        from . import festivals
        numbers = game.numbers_pointer(self.game)
        if not numbers:
            return
        words = {festivals.NUMBER[True], *getattr(self.game, "night_words", ()), *getattr(self.game, "star_words", ())}
        with self._writable([(numbers + word * 2, 2) for word in sorted(words)]):
            super()._festival_mark(clock)

    def _festival_shops(self) -> None:
        """DSCLOG2's FESTIVAL_DAY (+2140): 1 on a festival day, the shops' discount; written only to a helper whose
        header holds it (header_holds), only when it changes."""
        if not self.header_holds(FESTIVAL_HDR_END):
            return
        want = struct.pack("<H", 1 if self.festival_on else 0)
        if self.guest.read(self.tsr_hdr + RAV_FESTIVAL_DAY, 2) != want:
            with self._writable([(self.tsr_hdr + RAV_FESTIVAL_DAY, 2)]):  # (the guest drops other writes)
                self.guest.write(self.tsr_hdr + RAV_FESTIVAL_DAY, want)

    def _predict(self, attacker: int, target: int) -> List["hitchance.Swing"]:
        """dicelog's chance to hit, with what the sequel's own to-hit routine adds (_routine_parts), and the
        parts DSCLOG2 adds at the swing (_after_setup): In Pain's -4 on every swing, Reverse Winds' -5 on a
        missile from or at one in the winds, and no missile at all in a Storm of Vengeance's."""
        swings = super()._predict(attacker, target)
        if not swings:
            return swings
        try:
            pain = 4 if ravspells.PAIN_EFFECT in self.game._effect_ids(attacker) else 0
            winds = RW_TO_HIT if self.in_winds(attacker) or self.in_winds(target) else 0
            if self._spoiled(attacker, target, 2):  # (no missile: no chance to give)
                swings = [s for s in swings if not s.missile]
            routine = {missile: -sum(n for _, n in self._routine_parts(attacker, target, not missile))
                       for missile in {s.missile for s in swings}}
        except (struct.error, IndexError, ValueError):
            return swings
        out = []
        for s in swings:
            worse = pain + (winds if s.missile else 0) + routine[s.missile]
            out.append(s._replace(need=s.need + worse, thac0=s.thac0 + worse,
                                  behind=None if s.behind is None else s.behind + worse) if worse else s)
        return out

    def in_winds(self, combatant: Optional[int]) -> bool:
        """Whether COMBATANT is in Reverse Winds' swirl (DSCLOG2's RW_NOW or RW_LAST: WW_GATE's marks, this round's and
        the last's), never out of a fight: the shot that starts one comes with the last fight's marks still up."""
        return self._marked(combatant, RAV_RW_OFF, RW_HDR_END, 2)

    def _spoiled(self, attacker: Optional[int], target: Optional[int], mode: Optional[int]) -> Optional[str]:
        """A missile from or at a creature in a Storm of Vengeance's winds (DSCLOG2's HELD_HIT_STORM)."""
        if mode is not None and mode > 1 and (self.in_storm(attacker) or self.in_storm(target)):
            return ravpriest.SPELLS[ravpriest.STORM]
        return None

    def in_storm(self, combatant: Optional[int]) -> bool:
        """Whether COMBATANT is in a Storm of Vengeance's winds (DSCLOG2's ST_IN, this round's marks)."""
        return self._marked(combatant, RAV_STORM_OFF, STORM_HDR_END, 1)

    def _marked(self, combatant: Optional[int], offset: int, header_end: int, sets: int) -> bool:
        """Whether COMBATANT's bit is set in one of the SETS of marks in the helper's tail, one after the other, whose
        offset is the header's word at OFFSET (a header at least HEADER_END long)."""
        if not self.game.fight_on() or combatant is None or not 0 <= combatant < RW_BITS * 8 or not self.header_holds(header_end):
            return False
        seg, = struct.unpack("<H", self.guest.read(self.tsr_hdr + dicelog.TSR_TAIL_SEG, 2))
        off, = struct.unpack("<H", self.guest.read(self.tsr_hdr + offset, 2))
        marks = self.guest.read(seg * 16 + off, sets * RW_BITS)
        return any(marks[n * RW_BITS + (combatant >> 3)] & 1 << (combatant & 7) for n in range(sets))

    def header_holds(self, end: int) -> bool:
        """Whether DSCLOG2's header reaches END (its HDR_LEN, +30, at END or more): the words below END are the
        helper's header's, safe to write. An older helper's HDR_LEN is 0: nothing past +2012 is written to it."""
        if self.tsr_hdr is None:
            return False
        return struct.unpack("<H", self.guest.read(self.tsr_hdr + HDR_LEN, 2))[0] >= end

    def _answer_arrows(self) -> List[str]:
        """Shattered Lands' spell arrows made (DiceLog._answer_use's ARROWS_BY: spellarrows.SpellArrows.make), on
        DSCLOG2's SPELL ARROWS: ARROWS_ON (its header's +2098) set while the arrows' objects are there
        (_arrows_ready); an arrows button let go of (ARROWS_SEQ, +2100, ahead of ARROWS_REPLY), ravarrows.make for
        that member (ARROWS_WHO) and spell (ARROWS_ROW) under the item gate, the request looked at again first
        (one DSCLOG2 gave up waiting for is dropped); a refusal's words into PICK_TEXT (PICK POCKETS' +2012's),
        empty when made, and ARROWS_REPLY given ARROWS_SEQ. AR_SHAPE and the next are the druid's Shapeshift and its
        change back (shapeshift.py), whose answer goes in SHAPE_TURN."""
        if self.tsr_hdr is None or self.game is None:
            return []
        hdr = self.tsr_hdr
        text_off, = struct.unpack("<H", self.guest.read(hdr + PP_TEXT_OFF, 2))
        if not text_off or not self.header_holds(AR_ROW + 2):
            return []  # (a helper before PICK POCKETS, or before SPELL ARROWS: its HDR_LEN short of them)
        base = hdr - struct.unpack("<H", self.guest.read(hdr + dicelog.TSR_HDR_OFF, 2))[0]
        want = [(hdr + AR_ON, 2), (hdr + AR_REPLY, 2), (base + text_off, dicelog.PICK_SIZE)]
        self.guest.allow(want)
        on = struct.pack("<H", int(self.spell_arrows and self._arrows_ready()))
        if self.guest.read(hdr + AR_ON, 2) != on:
            self.guest.write(hdr + AR_ON, on)
        seq = self.guest.read(hdr + AR_SEQ, 2)
        if seq == self.guest.read(hdr + AR_REPLY, 2):
            return []
        from . import ravarrows
        result, turn = None, shapeshift.REFUSED
        try:
            member, row = struct.unpack("<HH", self.guest.read(hdr + AR_WHO, 4))
            with self._items_writable():
                if 0 <= member < game.PARTY_SIZE:
                    self.guest.allow([ravarrows.slots_range(self.game, member)])
                itemgate.hold(self.game)  # (held, DOSBox paused, before anything is moved)
                try:  # (and until the answer is written: DSCLOG2 mustn't give up between the two, #1668)
                    if self.guest.read(hdr + AR_REPLY, 2) == seq:
                        return []  # (DSCLOG2 gave up waiting: nothing made)
                    if row in (AR_SHAPE, AR_SHAPE + 1):
                        result, turn = self._shape.ask(self.game, hdr, member, row > AR_SHAPE)
                    elif self._fighting():
                        result = pickpocket.Attempt(spellarrows.NOT_IN_A_FIGHT, [])
                    else:
                        result = ravarrows.make(self.game, member, row)
                    self._answered(seq, base + text_off, result, turn)
                finally:
                    itemgate.release(self.game)
        except itemgate.ItemsBusy:
            return []  # (the game changing its item lists: answered in a later pass)
        except (struct.error, IndexError, ValueError):
            result = None
            self._answered(seq, base + text_off, None, shapeshift.REFUSED)
        if result and result.text and result.text not in self._own_text:
            self._own_text.append(result.text)
        return ravarrows.lines_for(result)

    def _answered(self, seq: bytes, text_at: int, result, turn: int) -> None:
        """An arrows or Shapeshift button's answer: RESULT's words, whose TURN it is then (SHAPE_TURN), and AR_REPLY last."""
        text = (result.text if result else "").encode("cp437", "replace")[:dicelog.PICK_SIZE - 1]
        self.guest.write(text_at, text + b"\0")
        if self.header_holds(shapeshift.WAKE_END):
            self.guest.allow([(self.tsr_hdr + shapeshift.WAKE_TURN, 2)])
            self.guest.write(self.tsr_hdr + shapeshift.WAKE_TURN, struct.pack("<H", turn))
        self.guest.write(self.tsr_hdr + AR_REPLY, seq)

    def _shape_pass(self) -> List[str]:
        """The druids' Shapeshift buttons, and the druids the helper has turned back (shapeshift.Shape.update)."""
        if self.game is None or not self.header_holds(shapeshift.WAKE_END):
            return []
        return self._shape.update(self.game, self.tsr_hdr)

    def _dead_again_pass(self) -> List[str]:
        """A member who crossed from Shattered Lands Animated made Dead (ravtransfer.dead_again), out of a fight."""
        if self.game is None or self.game.in_combat():
            return []
        from . import ravtransfer
        return ravtransfer.dead_again(self.game)

    def _strays_pass(self) -> List[str]:
        """Spell arrows another party member carries given back to the Spellarcher, or taken out of its quiver
        (ravarrows.return_strays: Shattered Lands' return_strays, with the kits; out of a fight, the map up), the
        item moves writable while it runs, a bow put ahead of its arrows (weaponchoice.bows_ahead) and what is in the
        wrong list or lies over the armour put right (pickpocket.mend_lists: a new thief's spare dagger struck from
        the backpack, 2026-12-27); the game's item lists moving: a later pass."""
        if self.tsr_hdr is None or self.game is None:
            return []
        from . import pickpocket, ravarrows, weaponchoice
        try:
            with self._items_writable():
                weaponchoice.bows_ahead(self.game, ravarrows.map_screen_off)
                out = [] if self.game.in_combat() or ravarrows.map_screen_off(self.game) else pickpocket.mend_lists(self.game)
                if not self.game.rules & game.RULE_KITS:
                    return out
                return out + ravarrows.return_strays(self.game)
        except itemgate.ItemsBusy:
            return []
        finally:
            itemgate.release(self.game)

    _items_mended_at = None

    def _mend_items(self) -> None:
        """A saved game's items as they are now (ravgear.mended), in every item record, under the item gate: the
        greater Chitinward +1 (it was +2) on its own objects (before #496 the lesser set's), a transferred lesser
        one with no plus (it was +1); the drawn gear (ravgear.ART) and the Fine Bow on their own objects, as the
        letters from Shattered Lands (ravitems.OLD_PAPERS); a neck item with its charges as they were when it was new,
        where its power had been written over them (ravgear.lost_charges: how many were left isn't known); a magic fruit
        with the spell it holds in its box (ravgear.fruit_spell)."""
        from . import icons, ravgear, ravitems
        gd = self.game
        if gd is None or self.tsr_hdr is None:
            return
        area = (self._party_changed_at, gd.region())
        if self._items_mended_at == area:
            return
        base = game.far_pointer(self.guest, gd.ds, game.ITEMS_PTR)
        if not base:
            return
        table = self.guest.read(base, itemgate.ITEM_RECORDS * game.ITEM_SIZE)
        if not any(ravgear.mended(table[i:i + game.ITEM_SIZE]) or ravgear.lost_charges(table[i:i + game.ITEM_SIZE])
                   or ravgear.fruit_spell(table[i:i + game.ITEM_SIZE])
                   for i in range(0, len(table) - game.ITEM_SIZE + 1, game.ITEM_SIZE)):
            self._items_mended_at = area
            return
        # Only install picture numbers present in the running build (the SL files supply them).
        try:
            with open(shopstock.default_path(), "rb") as f:
                objects = gff.read_gff(f.read())
        except (OSError, gff.GffError):
            return
        try:
            items = ring.held(gd)
            # Every record in the table, read again under the gate: worn, packed, in a bag, on the ground or
            # a seller's (ravgear.chunks keeps the old numbers drawable meanwhile, so nothing shows a hole).
            for index in range(itemgate.ITEM_RECORDS):
                record = items.item(index)
                at = items.items + index * game.ITEM_SIZE
                charges = ravgear.first_charges(record, objects, _sl_objects) if ravgear.lost_charges(record) else None
                if charges is not None:
                    with self._writable([(at + ravgear.ITEM_CHARGES, 2), (at + ravgear.ITEM_SPELL, 2)]):
                        self.guest.write(at + ravgear.ITEM_CHARGES, struct.pack("<H", charges))
                        # (its own power there, as the game writes it when one is put on)
                        self.guest.write(at + ravgear.ITEM_SPELL, record[ravgear.ITEM_POWER:ravgear.ITEM_POWER + 2])
                spell = ravgear.fruit_spell(record)
                if spell is not None:
                    with self._writable([(at + ravgear.ITEM_SPELL, 2)]):
                        self.guest.write(at + ravgear.ITEM_SPELL, struct.pack("<H", spell))
                mended = ravgear.mended(record)
                if mended is None:
                    continue
                picture, plus, value = mended
                if picture != -struct.unpack_from("<h", record)[0]:
                    if ("BMP ", picture) not in objects:
                        continue  # (its +2 kept: with the old number it is what tells it from a lesser piece)
                    cache, named = at + icons.PICTURE_CACHE, at + ravitems.ITEM_NAME
                    paper = ravitems._first_record(objects, picture) if picture in ravitems.PAPERS.values() else None
                    with self._writable([(at, 2), (cache, 2), (named, 2)]):
                        self.guest.write(cache, bytes(2))
                        if paper:  # (a letter that can be read now, its name whole)
                            self.guest.write(named, paper[ravitems.ITEM_NAME:ravitems.ITEM_NAME + 2])
                        self.guest.write(at, struct.pack("<h", -picture))
                with self._writable([(at + ravgear.ITEM_VALUE, 2), (at + ravgear.ITEM_PLUS, 1)]):
                    self.guest.write(at + ravgear.ITEM_VALUE, struct.pack("<H", value))
                    self.guest.write(at + ravgear.ITEM_PLUS, bytes([plus]))
            self._items_mended_at = area
        finally:
            itemgate.release(gd)

    def _stock_pass(self, now: float) -> List[str]:
        """A saved game's sellers given the mod's new items once (shopstock.py), every STOCK_INTERVAL while the
        new items are on (the "new_items" setting): the sellers loaded and not yet marked, then, with the game's
        item lists still (_items_still), their items added and their mark set, the item moves and each one's
        lists and mark writable while it runs (_items_writable)."""
        if self.tsr_hdr is None or self.game is None or now < self._next_stock:
            return []
        self._next_stock = now + STOCK_INTERVAL
        if (getattr(self, "_settings", None) or {}).get("new_items", True) is False:
            return []
        if self._stock is None:
            self._stock = shopstock.from_file(shopstock.default_path())
        if not self._stock:
            return []
        due = shopstock.due(self.game, self._stock)
        if not due or not self._items_still():
            return []
        creatures = game.table_pointer(self.guest, self.game.ds, game.CREATURES_PTR)
        out: List[str] = []
        try:
            with self._items_writable():
                before = self.guest.writable
                for c in due:
                    at = creatures + c * game.CREATURE_SIZE
                    want = [(at + game.CREATURE_ITEM_LISTS[0], 6), (at + shopstock.CREATURE_MARK, 1)]
                    self.guest.allow(want)

                    def mark(creature: int, at: int = at) -> None:
                        self.guest.write(at + shopstock.CREATURE_MARK, bytes((shopstock.MARKED,)))
                    out += shopstock.top_up(self.game, c, self._stock, mark)
                self.guest.writable = before
        finally:
            itemgate.release(self.game)
        return out

    def _ceramics_pass(self) -> List[str]:
        """The party's ceramic pieces from Shattered Lands (Daaki's ask, 2026-12-12): each transferred member's
        share (the roster's CERA chunks: ravtransfer.ceramics_of) added to the party's money once it is in a
        new game's party, the new game's own 5,000 left out (RAV_START_MONEY: the money still that, nothing paid
        yet in the game), looked at once a party change has settled (a game loaded, a member added), the
        game started (its money more than 0: a new game's is 5000) and the creation screen down. A new game's first day only (CERAMICS_DAYS: a game saved before the Loader
        carried ceramics doesn't get them now); the roster places paid kept in the game's number CERAMICS_PAID
        (a save keeps it), so a member dropped and added again, or a game loaded again, brings nothing more."""
        gd = self.game
        loaded, now = self._party_changed_at, time.monotonic()
        if gd is None or self._ceramics_at == loaded or now - loaded < dicelog.LOAD_SETTLE:
            return []
        # (the party ADDed on the title menu's CREATE CHARACTERS is there before the game is, with the money 0, and
        # START GAME then makes it the new game's 5000 (2026-12-12's play: the numbers, the clock and Tyr's region
        # already there on the title menu): paid once the money has been more than 0 for LOAD_SETTLE seconds, the
        # numbers there and the creation screen down)
        numbers = game.numbers_pointer(gd)
        money_at = (gd.load_seg + game.MONEY_SEG) * 16 + game.MONEY
        money, = struct.unpack("<I", self.guest.read(money_at, 4))
        clock = gd.game_time()
        if not numbers or not money or clock is None or aging._creating(gd):
            self._ceramics_up = None
            return []
        if self._ceramics_up is None:
            self._ceramics_up = now
        if now - self._ceramics_up < dicelog.LOAD_SETTLE:
            return []
        if not 0 <= clock < CERAMICS_DAYS * game.DAY:
            self._ceramics_at = loaded
            return []
        folder = self._quick_dir  # (this game's own: played)
        if not folder:
            return []
        try:
            with open(ownsaves.roster(folder), "rb") as f:  # (any case: charsave.gff too, #775)
                roster = gff.read_gff(f.read())
                shares = ravtransfer.ceramics_of(roster)
        except (OSError, gff.GffError, struct.error, ValueError):
            return []  # (the roster unreadable for now, the game writing it: tried again the next pass)
        self._ceramics_at = loaded
        if not shares:
            return []
        at = numbers + CERAMICS_PAID * 2
        paid, = struct.unpack("<H", self.guest.read(at, 2))
        money, = struct.unpack("<I", self.guest.read(money_at, 4))
        out: List[str] = []
        was = paid, money
        joining = ravtransfer.shares_joining(shares, self._party_known(gd))
        if joining and not paid and money == RAV_START_MONEY:
            # (a transferred party brings its own money in place of the new game's 5,000: Daaki, 2026-12-12)
            money = 0
            out.append(f"The party keeps the ceramic pieces it brought from Shattered Lands, and doesn't get a new game's {RAV_START_MONEY:,}")
        joined: List[Tuple[bytes, int]] = []  # (the members paid now, and their roster places)
        for name, (place, _, _, share) in joining:
            bit = ravtransfer.place_bit(place)
            if paid & bit:
                continue
            paid |= bit
            joined.append((name, place))
            money = min(money + share, 0xFFFFFFFF)
            out.append(f"{name.decode('cp437', 'replace')} brings {share:,} ceramic pieces from Shattered Lands "
                       f"(the party's money: {money:,})")
        if (paid, money) != was:
            with self._writable([(money_at, 4), (at, 2)]):
                self.guest.write(money_at, struct.pack("<I", money))
                self.guest.write(at, struct.pack("<H", paid))
        return out + self._story_so_far(numbers, roster, joined)

    def _story_so_far(self, numbers: int, roster, joined: List[Tuple[bytes, int]]) -> List[str]:
        """The story a transferred party brings (Daaki, 2026-12-24), once in a new game: the first of the members who
        JOINED it now (their names and places in the ROSTER) with one tells it, for a party of several saves' members
        can only have one (carried.WORDS). One paid before is no news: a game begun with an older transfer would get
        the story of a later one in the same place (#1549)."""
        at, size = numbers + carried.WORDS[0] * 2, len(carried.WORDS) * 2
        if self.guest.read(at, 1)[0] >> carried.CAME & 1:
            return []
        for name, place in joined:
            story = roster.get((ravtransfer.STORY_CHUNK, place), b"")
            if len(story) == carried.STORY_SIZE:
                with self._writable([(at, size)]):
                    self.guest.write(at, carried.words(story))
                return [f"{name.decode('cp437', 'replace')} brings the story so far from Shattered Lands"]
        return []

    @staticmethod
    def _party_known(gd) -> List[Tuple[bytes, int]]:
        """The party's names and numbers as the sequel's creatures hold them (+21h and +6, as the roster's)."""
        known = []
        for member in range(game.PARTY_SIZE):
            rec = gd.creature(member)
            name = rec[ravtransfer.CREATURE_NAME:ravtransfer.CREATURE_NAME + ravtransfer.NAME_LENGTH].split(b"\0", 1)[0]
            if name:
                known.append((name, int.from_bytes(rec[ravtransfer.CREATURE_NUMBER:ravtransfer.CREATURE_NUMBER + 2], "little")))
        return known

    def _loot_pass(self, now: float) -> List[str]:
        """Shattered Lands' (T or Shift+T with a container's window open: what is in it into the party's
        backpacks once the window is shut, loot.py), on DSCLOG2's LOOT_KEY (its header's +1846 to +1851,
        DSCLOG's), the item moves writable while it runs (_items_writable), and SOUND_REQ (+1822) for the
        purse's sound when something was taken, as DSCLOG's."""
        if self.tsr_hdr is None or self.game is None:
            return []
        with self._items_writable((loot.TSR_LOOT_THING, dicelog.TSR_SOUND_REQ)):
            return super()._loot_pass(now)

    def _sell_box(self) -> int:
        """SELL_BOX in DSCLOG2's tail, right after SAVE_TEXT (its offset at the header's +1914, DSCLOG's +1888)."""
        return sell.box_at(self.game, self.tsr_hdr, DSCLOG2_SAVE_OFF)

    def _sell_pass(self) -> List[str]:
        """Shattered Lands' (S on a shop's screen: the shop's offer for the member's plain gear, and the sale on
        TAKE IT, the shop still open: sell.py), on DSCLOG2's SELL_KEY, SHOP_LOOP and SELL_ASK (its header's
        +1852 to +1859, DSCLOG's, and SELL_BOX), SELL_BOX's words and the item moves writable while it runs
        (_items_writable), and the purse's sound (SOUND_REQ), as SL's."""
        if self.tsr_hdr is None or self.game is None:
            return []
        box = self._sell_box()
        with self._items_writable((dicelog.TSR_SOUND_REQ,)):
            before = self.guest.writable
            self.guest.writable = before + [(box, sell.SB_TEXT + sell.SB_TEXT_LEN)]
            try:
                return super()._sell_pass()
            finally:
                self.guest.writable = before

    _aging_at: Optional[Tuple[bytes, Optional[int]]] = None  # (the party and the clock the last look found)
    _hastes: Optional[set] = None  # (the Hasted effects' records the last steady look found)

    def _mend_saves(self) -> List[str]:
        """SL's, the party's sheets' saves made writable first."""
        if self.game is None:
            return []
        self.guest.writable = self.guest.writable + [r for r in savemend.save_ranges(self.game)
                                                     if r not in self.guest.writable]
        return super()._mend_saves()

    def _book_moves(self) -> List[str]:
        """SL's, the party's movement made writable first."""
        if self.game is None:
            return []
        self.guest.writable = self.guest.writable + [r for r in bookmoves.ranges(self.game)
                                                     if r not in self.guest.writable]
        return super()._book_moves()

    def _empty_lists(self) -> List[str]:
        """SL's, with the item lists and the party's list heads writable (_items_writable): an NPC's
        empty list is left, its head not written (ring.release_list)."""
        if self.game is None:
            return []
        with self._items_writable():
            return super()._empty_lists()

    def _aging_writable(self, creatures) -> None:
        """The bytes aging.py writes made writable: for each of CREATURES (numbers) its hit points,
        status and abilities, and for a party member its sheet's abilities, SHEET_AGE and the packed
        specs and roll (SPEC_SLOTS' three bytes)."""
        sheets = game.table_pointer(self.guest, self.game.ds, game.SHEETS_PTR)
        table = game.table_pointer(self.guest, self.game.ds, game.CREATURES_PTR)
        ranges = []
        for c in creatures:
            at = table + c * game.CREATURE_SIZE
            ranges += [(at, 2), (at + game.CREATURE_STATUS, 1), (at + game.CREATURE_ABILITIES, 6)]
            if c < game.PARTY_SIZE:
                index = struct.unpack_from("<H", self.game.creature(c), game.CREATURE_SHEET_INDEX)[0]
                sheet = sheets + index * game.SHEET_SIZE
                ranges += [(sheet + game.SHEET_ABILITIES, 6), (sheet + game.SHEET_AGE, 1), (sheet + game.SPEC_SLOTS, 3)]
        self.guest.allow(ranges)

    _hands_at: Optional[float] = None  # (the load whose own party's hands _party_pass has looked at)

    def _party_pass(self) -> List[str]:
        """The sequel's own party made ready (defaultparty.rav_ready: their weapon specs, Terrannus's
        Crusader, their features of their own), the bytes it writes made writable while it runs."""
        from . import defaultparty
        gd = self.game
        if gd is None:
            return []
        out: List[str] = []
        loaded = self._party_changed_at  # (dicelog's _party_check: when the party last changed, a game loaded)
        settled = time.monotonic() - loaded >= dicelog.LOAD_SETTLE
        if self.tsr_hdr is not None and self._hands_at != loaded and settled and not gd.in_combat():
            # (Terrannus's shield out of his weapon hand, whatever the rules; Ar'Anda's Longsword +1 Shadowseeker,
            # with the new items, whose picture it is: once a load, a saved game too)
            due = defaultparty.rav_hands_due(gd)
            new_items = (getattr(self, "_settings", None) or {}).get("new_items", True) is not False
            blades = defaultparty.rav_blades_due(gd) if new_items else []
            if not due and not blades:
                self._hands_at = loaded
            elif self._items_still():
                try:
                    # (looked again with the item gate held: the records read before the wait may be old,
                    # an item moved between lists that already were leaves the free heads and count as they
                    # were, and a write from them would put back its slot and link, #856)
                    itemgate.hold(gd)
                    due = defaultparty.rav_hands_due(gd)
                    blades = defaultparty.rav_blades_due(gd) if new_items else []
                    with self._items_writable():
                        if blades:  # (and Shadowseeker's power on her, as the game puts it on when it is readied)
                            self.guest.allow(defaultparty.rav_blade_ranges(gd))
                        out += defaultparty.rav_blades(gd, blades) + defaultparty.rav_hands(gd, due)
                finally:
                    itemgate.release(gd)
                self._hands_at = loaded
        if not gd.rules & (game.RULE_SPECIALIZE | game.RULE_KITS):
            return out
        before = self.guest.writable
        # (and a Spellarcher made with another weapon spec than the bow)
        archers = [(at + game.SPEC_SLOTS, 6) for _, at, _ in weaponchoice.archers_due(gd)]
        self.guest.writable = before + defaultparty.rav_ranges(gd) + archers
        try:
            return out + defaultparty.rav_ready(gd, gd.rules) + weaponchoice.archers_bow(gd)
        finally:
            self.guest.writable = before

    def _locks_pass(self) -> None:
        """SL's: LOCK_BARRED (locks.py) written where DSCLOG2 keeps it, in its tail (the header's LOCK_OFF)."""
        if self.tsr_hdr is None or self.game is None:
            return
        at = self._tail_at(LOCK_OFF)
        if at is None:  # (a helper without LOCK_SITE)
            return
        data = (at, locks.table(locks.barred(self.game, self.picked, self.picked_at)))
        if data != self._locks_written:
            before = self.guest.writable
            self.guest.writable = before + [(at, len(data[1]))]
            try:
                self.guest.write(at, data[1])
            finally:
                self.guest.writable = before
            self._locks_written = data

    def read_languages(self, member: int) -> int:
        """The percentage on DSCLOG2's Effects page (SH_READ_LANG); 0 when the memory can't say (it
        runs under the stats lock: never an exception there, as SL's)."""
        try:
            return self._read_languages(member)
        except (struct.error, IndexError, ValueError):
            return 0

    def _read_languages(self, member: int) -> int:
        gd = self.game
        level = gd.class_level(member, game.THIEF)
        if not level:
            return 0
        skill = game.READ_LANGUAGES
        race = gd.sheet(member)[game.SHEET_RACE]
        table = (gd.load_seg + game.THIEF_TABLE_SEG) * 16
        adjust = struct.unpack("b", self.guest.read(table + game.THIEF_RACE + 8 * race + skill, 1))[0]
        if gd.rules & game.RULE_THIEF_TABLE:
            scores = game.AD_D_THIEF[skill]
            intelligence = gd.creature(member)[game.CREATURE_ABILITIES + 3]
            chance = min(game.THIEF_MOST, scores[min(level, len(scores))-1] + adjust +
                         game.int_read_adjustment(intelligence))
        else:
            base = struct.unpack("b", self.guest.read(table + skill, 1))[0]
            chance = base + 4 * level + adjust
        return max(0, min(100, chance))

    def _stats_table(self) -> Optional[int]:
        """DSCLOG2's STATS (its tail, the header's +162: RS_ENTRY), with it and the header's stamp and reply
        (+164, +168) made writable; its address, None without it (a helper before STATS)."""
        at = self._tail_at(dicelog.TSR_STATS_OFF)
        if at is None:
            return None
        self.guest.allow(((at, 4 * dicelog.STATS_HEAD), (self.tsr_hdr + dicelog.TSR_STATS_STAMP, 2),
                          (self.tsr_hdr + dicelog.TSR_STATS_REPLY, 2)))
        return at

    def _write_stats_now(self) -> None:
        """SL's (dicelog's, under its _stats_lock): the party's THAC0, saves and thief skills as they stand
        (stats_head, Shattered Lands' STATS' first bytes: the sequel's records through its layout) into DSCLOG2's
        STATS, for the inventory panel and View Character (PROBE_CHAR, PROBE_VIEW), and the stamp that says they
        are current; not SL's chances to read languages (no Shinobi's scrolls in the sequel's helper)."""
        if self.tsr_hdr is None or self.game is None:
            return
        at = self._stats_table()
        if at is None:
            return
        data = b""
        for member in range(game.PARTY_SIZE):
            try:
                data += self.stats_head(member)
            except (struct.error, IndexError, ValueError):
                data += bytes(dicelog.STATS_HEAD)
        if (at, data) != self._rav_stats_written:
            self.guest.write(at, data)
            self._rav_stats_written = (at, data)
        self.guest.write(self.tsr_hdr + dicelog.TSR_STATS_STAMP, self.guest.read(dicelog.BIOS_TIMER, 2))

    def _ef_stats_pass(self) -> None:
        """SL's STATS' Enlarge and armour bytes (dicelog's _stats, for DSCLOG's EF_CHARGES) as DSCLOG2's EF_STATS, in its
        tail (the header's EF_STATS_OFF), written when they change."""
        if self.tsr_hdr is None or self.game is None:
            return
        at = self._tail_at(EF_STATS_OFF)
        if at is None:  # (a helper without EC_MOD)
            return
        data = (at, ef_stats(self.game))
        if data != self._ef_stats_written:
            self.guest.allow([(at, len(data[1]))])  # (for good: the stats thread's allow isn't undone under it)
            self.guest.write(at, data[1])
            self._ef_stats_written = data

    def _tracker_pass(self, now: float) -> List[str]:
        """Shattered Lands' tracker (tracker.PartyTracker.check): the monsters killed ("Draxan is killed"), which
        the fight's tally counts; the XP each gain gave and for which kills, with the bonus for high prime
        requisites; the level-ups; the XP held at the sequel's cap (tracker.CAP, SHARE). The party's sheets' XP
        (+0, a dword) made writable while it runs, for the bonus and the hold (else the read-only view drops
        them, and the next look takes the bonus back). Nothing while a game loads."""
        if self.tracker is None or self._party_check(now):
            return []
        gd = self.game
        ranges = [] if gd is None else \
            [(aging.sheet_address(gd, i) + game.SHEET_XP, 4) for i in range(game.PARTY_SIZE)
             if len(gd.creature(i)) >= game.CREATURE_SIZE and gd.creature(i)[game.CREATURE_NAME]]
        with self._writable(ranges):
            return self.tracker.check(now)

    def _item_watches_pass(self) -> List[str]:
        """Shattered Lands' watches that move items (DiceLog._item_watches), the sequel's part: a defiler in a
        fight may carry a scroll (defilerscrolls.py, the sequel's names: rav_items). The item moves writable while
        it runs (_items_writable, and every creature's item lists' heads: a defiler's list may be new)."""
        gd = self.game
        if gd is None or not (self.defiler_scrolls or self.night_tint or gd.staged_npc_lights):
            return []
        creatures = game.table_pointer(self.guest, gd.ds, game.CREATURES_PTR)
        heads = [(creatures + c * game.CREATURE_SIZE + game.CREATURE_ITEM_LISTS[0], 6)
                 for c in range(defilerscrolls.SEEN)]
        new_spells = bool(gd.rules & game.RULE_NEW_SPELLS)
        try:
            with self._items_writable(), self._writable(heads):
                out = self._step(lambda: self.defilers.watch(gd, new_spells)) if self.defiler_scrolls else []
                if self.night_tint or gd.staged_npc_lights:
                    def head(index):
                        return self._writable([(creatures + index * game.CREATURE_SIZE + game.CREATURE_ITEM_LISTS[0], 6)])
                    out += self._step(lambda: npclights.give_loot(gd, True, head, enabled=self.night_tint))
                return out
        finally:
            itemgate.release(gd)

    def _memory_pass(self) -> List[str]:
        """The game's memory as Shattered Lands' log has it: a crash report's lines, and one when it runs low."""
        gd = self.game
        if gd is None:
            return []
        return self._ghost_room() + heapcheck.WATCH.take(self.guest.read, gd.load_seg, gd.ds)

    def _ghost_room(self) -> List[str]:
        """Said once a game: DSCLOG2 found no upper memory for the see-through figures (its GHOST_SEG 0)."""
        if self._ghost_told or not self._fight_keys_helper():
            return []
        block, _, blend = struct.unpack("<3H", self.guest.read(self.tsr_hdr + GHOST_SEG, 6))
        self._ghost_told = True
        return [heapcheck.RAV_GHOST_LOW_LINE] if blend and not block else []

    def _walkers_pass(self) -> List[str]:
        """Shattered Lands' stuck walkers (DiceLog._watches' stuckwalk): a person a saved walk left standing for
        good set walking again, the sequel's table (rav_items) writable while it runs."""
        gd = self.game
        if gd is None:
            return []
        base = (gd.load_seg + stuckwalk.TABLE_SEG) * 16 + stuckwalk.TABLE_OFF
        with self._writable([(base, stuckwalk.PEOPLE * stuckwalk.ENTRY)]):
            self._step(lambda: self.walkers.check(gd))
        return []

    def _stand_still(self) -> None:
        if self.game is not None:
            self.guest.allow([(self.game.ds * 16 + formation.FACING, 2)])
        super()._stand_still()

    def _hp_pass(self, now: float) -> List[str]:
        """The hit points' lines, as SL's _changes: none while a map is read or a game loads (another save's hit points
        read as wounds and healing, 2026-12-27)."""
        if self.game is None:
            return self.hp_changes(now)
        changes = self._on_the_map(lambda: self.hp_changes(now))
        return [] if self._party_check(now) else changes

    def _psp_ability_changes(self, now: float) -> List[str]:
        """Shattered Lands' PSP and ability score lines (psp_changes, ability_changes: always read, to keep
        up), said unless a game is loading (its records half-filled), as SL's _changes."""
        if self.game is None:
            return []
        changes = self._on_the_map(lambda: self.psp_changes() + self.ability_changes())
        return [] if self._party_check(now) else changes

    def effect_changes(self, now: float = 0.0) -> List[str]:
        """Shattered Lands' (effects starting, ending and put in again), once the game is attached."""
        return super().effect_changes(now) if self.game is not None else []

    def _haste_aging(self, owner: int) -> List[str]:
        """None here: the sequel's Haste aging is _aging_pass's (RULE_AGING, a steady look only)."""
        return []

    @staticmethod
    def _steady_clock(gone: int) -> bool:
        """Whether the clock may be GONE seconds on from the last look with no game loaded: NATURAL_JUMP, or the caravan's
        days and an hour, for what goes by round the trip itself (to the second, a birthday on the way was lost, #1561)."""
        caravan = travel.CARAVAN * 3600
        return 0 <= gone <= dicelog.NATURAL_JUMP or caravan <= gone <= caravan + 3600

    def _aging_pass(self) -> List[str]:
        """Ages (RULE_AGING, aging.py), on a steady look only (the same party as the last, the clock
        on by what _steady_clock takes: not a game being loaded): a starting age for each member
        without one (give_ages), a year for each member's birthday the clock passes from the last look
        (aging.birthdays: those it passes while the Loader watches; the sequel has no place for
        Shattered Lands' count of the clock's years, natural_years_due's flags), and Haste's aging (hasted: a
        system shock, a year) for each Hasted effect not there at the last look."""
        gd = self.game
        if self._map_loads():  # (as _natural_aging: a year given while a map is read in is lost)
            return []
        party, clock = gd.party_signature(), gd.game_time()
        last, self._aging_at = self._aging_at, (party, clock)
        hastes = {(e.owner, e.caster, spell, handle) for e, spell, handle in gd.effect_records()
                  if e.id == game.HASTED_EFFECT}
        before, self._hastes = self._hastes, hastes
        if clock is None or last is None or last[0] != party or last[1] is None \
                or not self._steady_clock(clock - last[1]):
            self._hastes = None  # (what a loaded game has already is not news)
            # (where this watch begins: years before it may be the old 365-day year's, given by an
            # earlier Loader; those after it are watched, the 375-day year's: aging.natural_years).
            # The same party with the clock moved on (a jump, or a later save of theirs) keeps the credit
            # it had where that is more: at day 370 the old year gave one the new hasn't, at day 378 the
            # two agree, and the age already holds it (Codex's #927). Another party, or the clock back,
            # starts again from this clock.
            kept = getattr(gd, "old_year_clock", None)
            if not (kept is not None and clock is not None and last is not None and last[0] == party
                    and last[1] is not None and kept <= last[1] <= clock
                    and aging.old_year_credit(kept) > aging.old_year_credit(clock)):
                gd.old_year_clock = clock
            return []
        self._aging_writable(range(game.PARTY_SIZE))
        out = self._told_once(aging.give_ages(gd))  # (once: the ADD list reads the same one each time)
        if clock > last[1]:
            # (the birthdays whole: a write refused part way puts back those made before it, and the next
            # look, from this one's clock and Hasted effects again, finds them still to pass, #909)
            from .guestmem import undone_on_error
            try:
                with undone_on_error(gd.guest):
                    out += aging.birthdays(gd, last[1], clock)
            except aging.ShortRead:  # (a record read short: undone, tried again from the last clock)
                self._aging_at, self._hastes = last, before
                return out
            except Exception:
                self._aging_at, self._hastes = last, before
                raise
        if before is None:
            return out
        for owner, caster, _, _ in sorted(hastes - before):
            creature = gd.combatant_creature(owner)
            if creature is not None:
                self._aging_writable([creature])
                out += aging.hasted(gd, creature)  # (effect_changes has said who gives Hasted to whom)
        return out


def window_layout(sl_raw: dict) -> dict:
    """The Loader window's party layout (layouts/*.json, as a dict) for the sequel, made from Shattered
    Lands': every record offset through ravager.creature_field / sheet_field, the strides the sequel's;
    a field the sequel hasn't (no mapped offset) left out."""
    import copy
    raw = copy.deepcopy(sl_raw)
    field = {"creature": ravager.creature_field, "sheet": ravager.sheet_field}
    size = {"creature": ravager.CREATURE_SIZE, "sheet": ravager.SHEET_SIZE}

    def mapped(record: str, offset) -> Optional[int]:  # (no offset, null or left out: not mapped, #835)
        if record not in field or offset is None:
            return None
        return field[record](int(offset, 0) if isinstance(offset, str) else offset)

    raw["game"] = "Dark Sun: Wake of the Ravager"
    for name, spec in raw.get("records", {}).items():
        spec["stride"] = hex(size[name]) if name in size else spec.get("stride")
        spec["slots"] = [None] * len(spec.get("slots", []))
        link = spec.get("link")
        if link:
            pairs = [[mapped(name, a), mapped(link["to"], b), n] for a, b, n in link["match"]]
            link["match"] = [[hex(a), hex(b), n] for a, b, n in pairs if a is not None and b is not None]
    default = next(iter(raw.get("records") or {"record": {}}))  # (Layout's default record)
    name = raw.get("name", {})
    at = mapped(name.get("record", default), name.get("offset", 0))  # (a name at 0 when unset, as Layout)
    name["offset"] = None if at is None else hex(at)
    fields = []
    for f in raw.get("fields", []):
        record = f.get("record", default)
        at = mapped(record, f.get("offset"))
        if at is None:
            continue
        f["offset"] = hex(at)
        base = f.get("base")
        if base is not None:  # (its record the field's when it names none, as Field.from_json)
            b = mapped(base.get("record", record), base.get("offset"))
            if b is None:
                f.pop("base")
            else:
                base["offset"] = hex(b)
        fields.append(f)
    raw["fields"] = fields
    return raw


def running(guest) -> Optional[bool]:
    """Which helper the game in GUEST has loaded: True the sequel's (DSCLOG2's signature), False
    Shattered Lands' (DSCLOG's), None neither yet."""
    try:
        low = guest.read(0, game.CONVENTIONAL_AND_UPPER)
    except Exception:
        return None
    if not isinstance(low, (bytes, bytearray)):  # (a stand-in guest: neither)
        return None
    for sig, sequel in ((HDR_SIG, True), (dicelog.HDR_SIG if not _SAVED else b"DSCLOGva", False)):
        at = low.find(sig)
        while at >= 0:
            if at % 16 == 0:
                return sequel
            at = low.find(sig, at + 1)
    return None


def make(guest, **kwargs) -> dicelog.DiceLog:
    """The dice log for the game GUEST runs: the sequel's (RavDiceLog) when its helper is there, else
    Shattered Lands' (with Shattered Lands' layout back, if a sequel's game ran before in this Loader)."""
    if running(guest):
        return RavDiceLog(guest, **kwargs)
    restore_layout()
    return dicelog.DiceLog(guest, **kwargs)


# The sequel's pass after the rolls (dicelog.DiceLog.PASS's steps it takes, by name, and its own), in its
# order: of Shattered Lands' pass, the hit points' changes (each fall matched with the weapon hits it took
# in, regeneration, spells' damage), the kills, PSP and ability scores, effects, the names over figures,
# the USE screen's slots, a wizard's try at a scroll, Psionic Blast's wounds, the creation screen's tries,
# the combat log's panel, the dialogue and messages (DSCLOG2's TEXT; the journal its own chain).
DRESS_INTERVAL = 0.25  # (seconds between the class outfits' passes: SL's dressing, four times a second)
_take, _own = dicelog.pass_step, dicelog.PassStep
RavDiceLog.PASS = (
    _own("gear", lambda log, now, loading: log._gear_pass()),  # (a new character's fuller starting gear: DONE waits)
    _own("ceramics", lambda log, now, loading: log._ceramics_pass()),  # (the transferred party's money: ravtransfer's CERA)
    _take("forget_undone_picks"),  # (pockets tried since the save loaded: forgotten)
    _take("answer_stats"),  # (a screen about to show STATS: RS_SYNC; the stats thread answers it sooner)
    _own("answer_pick", lambda log, now, loading: log._answer_pick()),  # (Pick Pockets: DSCLOG2's PICK POCKETS)
    _own("answer_arrows", lambda log, now, loading: log._answer_arrows()),  # (a Spellarcher's: SPELL ARROWS)
    _own("strays", lambda log, now, loading: log._strays_pass()),  # (spell arrows only a Spellarcher carries)
    _own("dead_again", lambda log, now, loading: log._dead_again_pass()),  # (crossed Animated: Dead)
    _own("hp_changes", lambda log, now, loading: log._hp_pass(now)),
    _own("shapeshift", lambda log, now, loading: log._shape_pass()),  # (its healing: the next pass's HP)
    _own("tracker", lambda log, now, loading: log._fell_first(log._tracker_pass(now))),  # (kills, XP, level-ups)
    _take("initiative"),  # (the round's order once its rolls are still: INITIATIVE_WAIT)
    _own("psp_abilities", lambda log, now, loading: log._psp_ability_changes(now)),
    _own("blast", lambda log, now, loading: log._blast_pass(now)),
    _own("creation", lambda log, now, loading: log._creation_pass(now)),
    _take("kit_tick"),  # (the kits: who is under the open sky, a fight's end)
    _take("night_vision"),
    _take("proficiencies"),  # (what gladiators, rangers, thieves and fighters learn: DSCLOG2's PROF_ROWS)
    _take("answer_look", run=lambda log, now, loading: log._look_answered()),
    _own("labels", lambda log, now, loading: log._labels_tick(now), says=False),
    _own("targeting", lambda log, now, loading: log._target_pass(now)),  # (Tab, Enter and the ring)
    _take("squares_key"),  # (R: the squares in reach, SQUARES)
    _own("squares", lambda log, now, loading: log._squares_pass(now), says=False, quiet=True),
    _own("dust", lambda log, now, loading: log._dust_pass(now), says=False, quiet=True),  # (DSCLOG2's DUST)
    _own("ghost", lambda log, now, loading: log._ghost_pass(now), says=False, quiet=True),  # (the see-through)
    _own("dress", lambda log, now, loading: log._dress_pass(now), says=False, quiet=True),  # (class outfits: ravdress)
    _take("strong_spells"),  # (the enemies' strongest spells: enemyspells.py)
    _take("move_back"),  # (F10 after the last step: moveback.py)
    _take("usable_key"),  # (Alt held: what can be used ringed, usable.py)
    _take("covered", run=lambda log, now, loading: log._covered_pass(now) if log._label_slots() is not None else None),  # (what a held thing works on, clicked behind a figure: covered.py)
    _take("hover", run=lambda log, now, loading: log._hover_pass(now) if log._label_slots() is not None else None,
          quiet=False),  # (the chance to hit over the enemy under the pointer)
    _own("large", lambda log, now, loading: log._large.update(log.game, log.tsr_hdr)
         if log._large_bits() is not None else None, says=False),  # (the creature size rule: DSCLOG2's IS_LARGE)
    _own("enemies", lambda log, now, loading: log.species.update(log.game, log.tsr_hdr, log.guest.allow)
         if log.tsr_hdr is not None else None, says=False),  # (the rangers' species enemies: DSCLOG2's ENEMY_HIT)
    _own("casts", lambda log, now, loading: log._casts.update(log.game, log.tsr_hdr)
         if log.header_holds(areacasts.HEADER["wotr"] + 2) else None, says=False),  # (the area editor's casters: OWN SPELLS)
    _own("walls", lambda log, now, loading: log._walls.update(log.game, log.tsr_hdr)
         if log.header_holds(wallshade.HEADER + 2) else None, says=False),  # (areas with other walls: WALL SHADOWS)
    _own("untangled", lambda log, now, loading: log._untangled_pass(), says=False),  # (the cahulaks: UNTANGLED)
    _take("learn_lines", phase=dicelog.EACH),  # (a wizard's try at a scroll: DSCLOG2's INT_LEARN)
    _take("take_text", run=lambda log, now, loading: log._take_text(now) if log.text is not None else None),
    _take("journal_sync"),  # (the Journal tab: the sequel's own chain)
    _take("locks"),  # (the locks each member failed at its thief level now: LOCK_SITE)
    _take("loot"),  # (T and Shift+T: LOOT_KEY)
    _take("sell"),  # (S: SELL_KEY)
    _own("shop_stock", lambda log, now, loading: log._stock_pass(now)),  # (a saved game's sellers: shopstock)
    _take("turn_lines", run=lambda log, now, loading: log.turn_lines()
          if log.game is not None and log.game.rules & game.RULE_STEALTH else None),  # (stealth.turn)
    _take("write_slots", phase=dicelog.EFFECTS),
    _take("write_stats"),  # (THAC0, saves and thief skills as they stand: DSCLOG2's STATS, RS_ENTRY)
    _own("ef_stats", lambda log, now, loading: log._ef_stats_pass(), dicelog.EFFECTS, says=False),  # (EC_MOD's EF_STATS)
    _own("panel", lambda log, now, loading: log._panel_pass(now), dicelog.EFFECTS),  # (the combat log's panel)
    _own("night", lambda log, now, loading: log._night_pass(now), says=False),  # (the map by the hour: nighttint)
    _take("effect_changes"),  # (effects starting, ending, put in again)
    _take("unreached"),  # (a spell that did nothing to anyone: unreached.py)
    _own("aging", lambda log, now, loading: log._aging_pass()
         if log.game is not None and log.game.rules & game.RULE_AGING else None, dicelog.EFFECTS),
    _own("own_party", lambda log, now, loading: log._party_pass(), dicelog.EFFECTS),  # (its weapon specs and features)
    _own("memory", lambda log, now, loading: log._memory_pass(), dicelog.EFFECTS, quiet=True),  # (heapcheck)
    _take("loading"),
    _take("torch_fuel"),
    _take("deaths"),  # (falling, bleeding and Raise Dead by the book: deathrules.py)
    _take("unseen"),  # (the party's dead not drawn standing on the next map: deathrules.py)
    _take("rest_time"),
    _take("moonlight"),  # (the sword's plus and dice by the hour)
    _own("item_watches", lambda log, now, loading: log._item_watches_pass(), dicelog.LOADED),  # (defilers' scrolls)
    _own("walkers", lambda log, now, loading: log._walkers_pass(), dicelog.LOADED),  # (stuckwalk: a saved walk)
    _own("saved_items", lambda log, now, loading: log._mend_items(), dicelog.LOADED, says=False),
    _take("book_moves"),  # (the party's movement: bookmoves)
    _take("mend_saves"),  # (a loaded party's saves as the game's routine puts them: savemend)
    _take("festival"),  # (a festival's day: tyrcalendar.festival_line)
    _take("species_enemy"),  # (a ranger's asked for on the map: speciesenemy.Asking)
    _take("empty_lists"),  # (empty item lists an earlier Loader left: ring.mend_empty_lists)
    _take("purchases"),  # (what a shop has sold the party: purchases.py)
    _take("itemwatch"),  # (an item gone from the party with nothing ordinary to show for it: the item report)
    _take("area_test"),  # (the area editor's "Test from here")
    _take("trip"),  # (travel by the world map: travel.py)
    _take("night_vision_load"),
    _take("proficiencies_load"),
    _own("view", lambda log, now, loading: log._view_pass(loading), dicelog.AFTER_CHECK, says=False),  # (ravview.py)
    _take("quick_saves"),  # (F5, F9, the autosaves: DSCLOG2's QUICK SAVES)
    _take("quest_look"),  # (the Journal tab's quests: the sequel's flags and numbers, ravquests' table)
    _take("flush"),  # (dice no spell claimed in PENDING_SECONDS, as Shattered Lands')
)
# Shattered Lands' steps the sequel leaves out, each with why: test_ravlog fails on one in neither list.
PASS_LEFT_OUT = {
    "answer_use": "the USE screen's slots are written ahead (write_slots), not answered",
    "gear_due": "the sequel's starting gear is its own step (gear)",
    "creation_figure": "the creation screen's figure is DSCLOG2's SMALL_FIG, made at the copy",
    "changes": "split into hp_changes, psp_abilities and blast (the kills: tracker)",
    "arena_ring": "Shattered Lands' arena only",
    "drawn": "Shattered Lands' story only",
    "kalzith_sold_out": "Shattered Lands' story only",
    "hay_sneak": "Shattered Lands' story only (Merzol's hay in the slave pens: haysneak.py)",
    "trustee_talk": "Shattered Lands' story only (the Trustee's pocket in the slave pens: pensasks.py)",
    "forge": "Shattered Lands' story only (Elliam's work on Shadowseeker: leftovers.py; a transfer brings the sword as it is)",
    "ride": "Shattered Lands' silt skimmer only (camp.Ride)",
    "scroll": "DSCLOG2 has the map's drag on from the start (its scroll_on): the Loader writes nothing",
    "creation_tries_moved": "the sequel's creation screen is its own step (creation)",
    "creation_lines": "the sequel's creation screen is its own step (creation)",
}
