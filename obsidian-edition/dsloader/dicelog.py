"""Dice log: shows the rolls Shattered Lands makes behind the scenes.

How it works:
  * The Loader runs DSUNLOG.EXE, a copy of the game whose rand() and two
    "probe" places (the end of the saving throw and of the AC calculation)
    start with INT instructions (see gamepatch.py).
  * DSCLOG.EXE (see dos/dsclog.asm), loaded before the game, answers those
    interrupts. Its rand() gives the same numbers as the game's but also
    records each call and the caller's stack frames in a ring buffer; the
    probes record the game's final numbers there.
  * attach() finds DSCLOG and the game in DOSBox's memory; lines() reads new
    entries and turns them into text, using what the calling code does with
    each number and the game's own data (names, THAC0, weapons, spell effects).

Everything game-specific here was taken from the GOG release of Shattered
Lands (DSUN.EXE, 611408 bytes).
"""

import itertools
import os
import random
import re
import struct
import sys
import threading
import time
from collections import Counter, OrderedDict, deque
from dataclasses import dataclass
from typing import Callable, Deque, Dict, List, NamedTuple, Optional, Sequence, Set, Tuple, Union

from . import bookmoves, twoheads, loadedsave, clicknear, foeways, formation, nightvision, proficiencies, aging, covered, deathrules, areacasts, areapalette, camp, enemyspells, speakers, aoo, daynight, haysneak, creationfigure, keywatch, moveback, usable, hover, quests, quicksave, hitchance, journal, cahulaks, sizes, immunity, fighttally, bowyer, ghost, people, celgor, pehtuclchest, buyback, champions, gamepatch, itemgate, combatlog, labels, dance, wheel, wild, psiblast, quiver, defaultparty, defilerscrolls, dust, game, kits, rings, targeting, icons, kalzith, kurzak, kurzakdoor, locks, loot, monsters, nighttint, npclights, sell, names, pickpocket, prismatic, ring, savemend, scrolling, scriptchecks, searches, semyon, shadows, sounds, specialize, spellarrows, sprites, squares, startgear, stealth, tools, vulture, stuckwalk, heapcheck, travel, weaponchoice, worldgear, pensasks, shapeshift, unreached, speciesenemy, ravpriest, wards
from .game import (CONVENTIONAL_AND_UPPER, EFFECT_NAMES,
                   MATERIAL_DAMAGE, MATERIAL_TO_HIT, MATERIALS, SAVE_NAMES, GameData)
from . import resistance as resistance_rules
from .guestmem import GuestMemory, WriteRefused, recompiled
from .process import ProcessError
from .itemwatch import ItemWatch
from .textlog import KIND_MESSAGE, KIND_PORTRAIT, KIND_SHOW_REPLIES, KIND_TEXT, Dialogue, DialogueEntry, TextBuffer, writing
from .tracker import PartyTracker

SQUARES_SHOWN = False  # the squares in reach until R first shows them: hidden (the settings' squares_shown)

HDR_SIG = b"DSCLOGvf"
TSR_HDR_OFF = 20  # DSCLOG's header: where it is in DSCLOG's segment
TSR_SEQ, TSR_SEED_OFF, TSR_NFILT = 8, 22, 32  # entries written; the seed's offset (and what follows); filters in use
# ... the party's spell slots, for the game's USE screen (PROBE_USE)
TSR_SLOTS_OFF, SLOTS_SIZE = 148, 128
SLOT_LIST = {"Wizard": 1, "Priest": 2}  # the USE screen's list on show (DS:4AE8h + the member): 1 MAGE, 2 CLERIC, 3 PSIONIC
SLOT_KEY = 0x80  # a line's first byte: SLOT_KEY | the list << 4 | the spell level (0: the heading)
# ... and what the Look box says about a monster (PROBE_LOOK)
TSR_LOOK_SEQ, TSR_LOOK_REPLY, TSR_LOOK_WHO, TSR_LOOK_OFF, TSR_LOOK_FULL_OFF, TSR_LOOK_ON = 150, 152, 154, 156, 158, 160
LOOK_SIZE, LOOK_FULL_SIZE = 80, 700
TSR_TAIL_SEG = 1834  # (the tail's segment, as DSCLOG sets it loading: LOOK_FULL's, and the others the header names there)
# ... and the party's THAC0 and saves as they stand now, for the game's screens (see STATS)
TSR_STATS_OFF, TSR_STATS_STAMP, TSR_STATS_REQ, TSR_STATS_REPLY, STATS_SIZE = 162, 164, 166, 168, 34
STATS_RANGER = 2  # a STATS entry's +17 for a ranger: only move silently and hide in shadows count
STATS_HEAD = 24  # a STATS entry's THAC0, saves, weapons and thief skills (stats_head: DSCLOG2's entry, its STATS_SIZE)
BIOS_TIMER = 0x46C
# ... and the rule changes it makes to the game (the Options tab)
TSR_RULES = 170
TSR_MAIN_TICKS = 260  # the map's main loop run (counted)
TSR_XP_WHO, TSR_XP_AMOUNT = 262, 264  # a party member to be given XP with the pick's text (FFFFh: none)
TSR_SOUND_REQ, TSR_PICK_SOUND = 1822, 1824  # a sound to play from the main loop, and one with the pick's text
TSR_SKILLS_ON = 266  # bits: item boxes name a cloak's and boots' bonus to hiding and moving silently;
SKILLS_STEALTH, SKILLS_BELT = 1, 2  # a worn belt adds to picking pockets and opening locks (and its box says)
SKILLS_ELVEN = 4  # the Cloak and Boots of Elvenkind's boxes name their chances (the hiding rule on)
RING_MOST = 1024  # (DSCLOG's ring has 63 entries: a header giving far more reads wrong)
WRITING = 0xFFFF  # an entry's seq while DSCLOG writes it (a real seq too, once in 65,536: poll)
TSR_RING_SEG = 268  # the ring's segment (past the image, so it takes none of DSCLOG's 64 KB)
TSR_GEAR_DUE, TSR_GEAR_GIVEN = 1830, 1831  # (DSCLOG's GEAR_WAIT: a new member's gear due; whose was given)
TSR_LOADER_BEAT = 1865  # (the BIOS timer at the Loader's last pass: DSCLOG's GEAR_HOLD, _beat)
TSR_GEAR_WHO = 1867  # (the sheet index of the character DONE just made, FFh none: DSCLOG's GEAR_WHO)
TSR_CREATING = 361  # 1 while DSCLOG's weapon window asks a character being made for its weapon specs (CR_WEAPONS)
TSR_READ_LANG = 362  # each party member's chance to read languages, kept with STATS (DSCLOG's SHINOBI_READ)
TSR_LEARN_READ = 366  # a Shinobi's try at a scroll: the d100 to read it and the chance (intlearn.py)
TSR_EF_WIDE = 307  # the Loader sets 1 while the game is shown wide: no READ LANG. on the Effects screen (widesheet.py)
TSR_LEARN_SPELL_HI = None  # (the spell's high byte, where the helper has one: DSCLOG2's +2078, ravlog's layout)
TSR_KIT_OUTDOORS = 350  # bit N: party member N under the open sky (the Loader's: _kit_tick)
TSR_FIRE_SUNS = 1903  # bit N: party member N a fire priest with the sun on it (daynight.fire_bits: DSCLOG's FIRE_SUNS)
FESTIVAL_DAY = 0x80  # (FIRE_SUNS' bit 7: a festival day, the shops' discount: DSCLOG's FESTIVAL_DAY, _festival_shops)
TSR_RULES_HI = 270  # the rules' bits past 16 (game.RULE_KITS), shifted down
TSR_LEARN = 272  # a preserver's try at a scroll's spell: count, who, spell, INT, chance, d100, result (intlearn.py)
# character creation: each ability's 4d4 rolled (counted), and the last four of each, STR to CHA (DSCLOG's
# RL_TRY: the die tumbles faster than the ring is read)
TSR_TRIES_SEQ, TSR_TRIES = 280, 282
TSR_PICK_OFF, TSR_PICK_ON, PICK_SIZE = 176, 178, 240
USE_ASK, PICK_BUTTON = 1, 2  # (TSR_PICK_ON: items used on the map asked about; a thief's Pick Pockets button)
PICKED_BY = 0xFF00  # (TSR_USE_ITEM: the Pick Pockets button's pick, the thief its low byte)
PICK_CAUGHT = 3  # (USE_TAKEN, PICK_TAKEN: the thief was caught, and is attacked once the words are read)
TSR_USE_SEQ, TSR_USE_REPLY, TSR_USE_WHO, TSR_USE_TAKEN, TSR_USE_ITEM = 180, 182, 184, 186, 188
TSR_SWAP_ON, TSR_SWAP_SEQ, TSR_SWAP_OFF, SWAP_SIZE, SWAP_TEXT_SIZE = 190, 192, 194, 32, 112
RULE_HELMS = game.RULE_HELMS
SLOT_KINDS = {"Wizard": "WIZ", "Priest": "PRI"}
RAND_PATCHED = b"\xcd\x60"  # INT 60h at the start of rand() in DSUNLOG.EXE
RAND_IP = 0x822  # rand()'s offset in the game's first code segment
SEED = 0x4122  # DS offset of rand()'s 32-bit seed

TARGET_GLOBAL = 0x494A  # DS word: combatant id of the current attack's target
CHECK_MODS = (0x3971, 4)  # segment (relative to the load segment), offset: ability check modifiers

ABILITIES = ("STR", "DEX", "CON", "INT", "WIS", "CHA")

# Code right after known rand() calls (the calling code, identified by its bytes)
ATTACK_SITE = bytes.fromhex("660fbfc0666bc01466bb00800000669966f7fb408946fa")
DICE_SITE = bytes.fromhex("660fbfc0660fbf5608660fafc266bb00800000669966f7fb")
CHECK_SITE = bytes.fromhex("660fbfc0666bc01466bb00800000669966f7fb8946fc3d13")
PERCENT_SITE = bytes.fromhex("bb640099f7fb3b56fe")
# The weapon break check after an attack: 0-7, then 0-19; both under the chance (1) breaks it
BREAK_ROLL_1 = bytes.fromhex("660fbfc066c1e00366bb00800000669966f7fb3bc77d")
BREAK_ROLL_2 = bytes.fromhex("660fbfc0666bc01466bb00800000669966f7fb3bc77d")
# Code right after the attack function's call to the dice function
WEAPON_DAMAGE_RETURN = bytes.fromhex("83c4068946fc0bc07f05")
# ... and after the 1d10 for a creature's 1-in-10 special effect on a hit (a Blue Slaad's disease: kind bit 25; not the
# thri-kreen's bite, which rolls none); the caller's arguments are (target, attacker). The patched game
# has DSCLOG's TARI_BITE (INT 98h, 8Fh) in place of the "cmp ax,1" (up to 2.20.3 that copy's roll
# went unrecognised, "Dice: 1d10", and was put down to the next spell's save: "Acid: 1d10")
SPECIAL_EFFECT_RETURN = bytes.fromhex("83c4043d01007510")
TARI_KIND, CREATURE_KIND = 40, 0x16  # (a Tari's creature kind, at its record's +16h: DSCLOG's TARI_BITE)
SPECIAL_EFFECT_RETURNS = (SPECIAL_EFFECT_RETURN,
                          bytes.fromhex("83c404") + gamepatch._site(gamepatch.TARI_SITE, 3) + bytes.fromhex("7510"))
# The code after rand() in the game's random(low, high) (1A0A:2FA9h): low + rand() * (high - low + 1) / 8000h
RANGE_SITE = bytes.fromhex("660fbfc08bd72bd642660fbfd2660fafc2")
# ... and after its calls in a psionic power's check (5D59Dh; its arguments: combatant, power 0-33, bonus): the
# d20 against [BP-2], the power's score (POWER_CHECK_RETURN); with someone else's Synaptic Static
# about, first a d20 against [BP-8] (STATIC_FIRST_RETURN) and one against [BP-6], the Static's own
# score, by the one keeping it up ([BP-4]; STATIC_SECOND_RETURN)
POWER_CHECK_RETURN = bytes.fromhex("83c4048846ff807eff147413")
STATIC_FIRST_RETURN = bytes.fromhex("83c4048846ff666801001400")
STATIC_SECOND_RETURN = bytes.fromhex("83c4048ad08a46ff983b46f8")
# A psionic attack mode's target defends (5D718h, the target, the attack's elements 400h): two
# random(1, its defence) rolls, each over the attacker's power check d20 (pushed after them, the
# call's [BP+0Ah]); both over it resist the attack (the second rolled only after a first over it)
# (the sequel's, 62000h: the same code, its jumps shorter)
DEFENCE_FIRST_RETURN = (bytes.fromhex("83c4045a3bd07d20"), bytes.fromhex("83c4045a3bd07d19"))
DEFENCE_SECOND_RETURN = (bytes.fromhex("83c4045a3bd07d05"), bytes.fromhex("83c4045a3bd07d04"))
# ... a party member's defence mode, as the helpers' PSI_DEFEND left it in the routine's [BP-2] (the mode, the
# member paying in the high byte; FFFFh none: WIS - 7) and [BP-4] (its PSP)
DEFENCE_MODE_LOCAL, DEFENCE_COST_LOCAL, DEFENCE_NONE = -2, -4, 0xFFFF
# ... and in the routine that adds up a spell's damage dice
SPELL_DAMAGE_RETURN = bytes.fromhex("83c4045a03d0")
# ... Inertial Barrier's own roll of the attacker's dice (psionicbook): a shot's in the damage routine's frame (the
# target its +0Ah), a spell's in the dice routine's, whose stack then holds the target and barrier_call's return IP
BARRIER_SHOT_RETURN = bytes.fromhex("83c40629c67902")
BARRIER_BACK = (0x79D33 - 0x78BA0, 0x835FD - 0x83400)
# (the dice's overlay often takes that code's place: its return address is then a stub, INT 3Fh and where to go back)
BARRIER_SHOT_STUBS = tuple(b"\xcd\x3f" + (at).to_bytes(2, "little") for at in (0x7BCC5 - 0x78BA0, 0x8631B - 0x83400))
# ... and in the routine that works out a spell's duration (its arguments: spell, caster level);
# the dice are often NdS with S = 1, a fixed number
SPELL_DURATION_RETURN = bytes.fromhex("83c406660fbfc0665a66")
# The routine run whenever an effect uses up a charge (arguments: creature, effect): it rolls
# 2d4 first, and deals it as acid damage only for the acid effect (Acid Arrow: DSCLOG's ACID
# makes its time rounds as charges and spends one at each round's start)
CHARGE_USED_RETURN = bytes.fromhex("83c4048946fe8b4608")
ACID = 1
ROUND_SECONDS = 60  # (DSCLOG's ACID_ROUNDS: an Acid's time in rounds, 1 a started minute, at most 127)
# A confused creature's turn (its routine's first argument is the creature): d10, 1 it runs
# off, 2-6 it does nothing, 7-9 it fights for a side picked with a d2 (as a berserk creature
# always does), 10 it acts normally
CONFUSION_ROLL_RETURN = bytes.fromhex("83c4048ad080fa0174da")
RANDOM_SIDE_RETURN = bytes.fromhex("83c4048bde6bdb03ba")
CONFUSION_RESULTS = ((1, "runs off"), (6, "does nothing"), (9, "fights for a side picked at random"),
                     (10, "acts normally"))
# Strength (and the psionic Adrenalin Control): the special handler rolls 1d6 and stores it in
# the effect; while it lasts the game adds it to STR, keeping STR between 3 and 24
STRENGTH_ROLL_RETURN = bytes.fromhex("83c40450660fbf4618")
STR_MOST = 24
WAIST_SLOT = game.EQUIP_SLOTS.index("waist")
# The magic resistance roll made straight from the spell code (arguments: target, spell, level)
RESISTANCE_ROLL_RETURN = bytes.fromhex("83c404508a460a50ff76")
# Dispel Magic, for each effect on the target (the effect id in [BP-2], the dispeller's level
# the handler's argument at +14h): d100 at or under 50 + 5 x (that level - the effect's level)
DISPEL_ROLL_RETURN = bytes.fromhex("83c4045a3bd07c108a46")
# Mirror Images taking a spell for one creature (7A5BFh): its d100 (1d100), compared with 75 by
# DSCLOG's NS_IMAGE (50 for Reflected Image's; 0 from the target's own side), the spell's routine's
# arguments (target, caster); and taking an attack's hit (DSCLOG's NS_BLOW): the game's rand() from
# DSCLOG, its code after the call marked IMAGE, in a frame of (target, attacker, chance)
IMAGE_SPELL_RETURN = bytes.fromhex("83c404cd98") + bytes((gamepatch.NS_IMAGE,))
IMAGE_BLOW_SITE = b"\xeb\x05IMAGE"
IMAGE_VANISH = 0xBF  # (the game's own sight of an image vanishing: a "spell" a creature casts on itself)
# Abjure: d20, which must reach 11 - the caster's level + the target's level; a creature of
# kind 14 (a summoned one) is then sent away (1000 damage)
ABJURE_ROLL_RETURN = bytes.fromhex("83c4045a3bd07e03e968")
ABJURE_KIND = 14
# Turn Undead (game.TURN_UNDEAD, the priests' button): the turning routine (7ADB7h; target [BP+6], caster
# [BP+8], the priest level [BP+0Ch], the number needed [BP-6]) rolls 1d20 at 7AE4Dh and destroys an
# undead target (1000 damage, 79A01h) on that number or more; the code after the dice call
TURN_ROLL_RETURN = bytes.fromhex("83c4043b46fa7c156668ffffe803")
# A summoning spell picking which of its creatures comes (the routine at 7B227h, the spell its [BP+6]): the
# Monster Summonings' three picks of 1d3, two with long jumps under the tests of the roll and one with short
# ones, and Conjure Elemental's of 1d4 (7B2D4h), through a jump table
SUMMON_ROLL_RETURN = (bytes.fromhex("83c4043d0100740d3d02"), bytes.fromhex("83c4043d0100740c3d02"),
                      bytes.fromhex("83c404488bd883fb037772"))
# (a pick whose die has more faces than it has creatures, by its code: none here; the sequel's, ravlog's)
SUMMON_CREATURES: Dict[bytes, int] = {}
# What a return address shows when the overlay manager has redirected it (INT 3Fh)
OVERLAY_TRAP = b"\xcd\x3f"
# DSCLOG only records calls whose calling code starts like one of these, so
# bursts of other randomness (animations) don't crowd out the rolls that
# matter: the "rand()*N/32768" rolls (attacks, checks, saves, damage dice)
# and the percentile check. The same list is built into DSCLOG.
SCALED_ROLL = b"\x66\x0f\xbf\xc0"  # movsx eax, ax
FILTERS = tuple(SCALED_ROLL + bytes.fromhex(h) for h in (
    "666bc0", "6669c0", "66c1e0", "660fbf56", "8bd72bd6")) + (PERCENT_SITE[:8], b"\xeb\x05IMAGE")  # (DSCLOG's NS_BLOW: IMAGE_BLOW_SITE)
# (the fifth: random(low, high), RANGE_SITE: the psionic power check's d20s, and points of some
# spells' pictures, which the log passes over)

# The rolls at the start of each round (the code after each rand() call): initiative
# 20 + 0-9 + DEX + effects for every combatant, then 0-199 to break ties. The round's routine
# (DSUN.EXE 57414h) puts 60 seconds on the clock, then rolls combatant by combatant in rising
# order (57447h-5764Dh, DI the combatant), each score and tie-break kept in the table at once
# (5751Bh, 57545h). With no one in the fight able to act (the whole party Paralyzed, the foes
# held) the game plays round after round in a blink, nothing rolled but these: the log gets
# several rounds' rolls in one go (initiative_lines splits them)
INITIATIVE_ROLL = bytes.fromhex("660fbfc0666bc00a66bb00800000669966f7fb665057")
INITIATIVE_TIE = bytes.fromhex("660fbfc06669c0c800000066bb00800000669966f7fb8bde")
INITIATIVE_BASE = 20
INITIATIVE_WAIT = 0.3  # seconds after the last initiative roll before the order is shown

# Character creation (the die on the creation screen). Each ability is the best of four
# 4d4 + 4 + the race's adjustment, raised to the class's minimum; the code after the
# ability routine's call to the dice routine, whose arguments are (?, ability, ...,
# classes counted):
CREATION_ABILITY_RETURN = (bytes.fromhex("83c404cd98069089"),  # (RL_TRY's INT in place of "add ax,[499Ah]")
                           bytes.fromhex("83c40403069a498946fe"))
CREATION_ABILITY_TRIES = 4
# Then each class level's hit point die, through the level-up routine (its caller's
# arguments are (sheet, class, level)); called from the creation screen, it returns here:
LEVEL_HP_RETURN = bytes.fromhex("83c4048bc8c45efc268a")
# (the same with DSCLOG's PROBE_HP_BEST in place of "mov cx,ax", as the patched game has it)
LEVEL_HP_RETURNS = (LEVEL_HP_RETURN, bytes.fromhex("83c404cdbac45efc268a"))
CREATION_HP_CALLER = 0x0232
CREATION_HP_WAIT = 0.3  # seconds after the last hit point roll before the total is shown
CREATION_TUMBLE = 1.0  # seconds after the creation die's last 4d4 that missed rolls go unmentioned
CREATION_KEPT = 64  # the creation screen's rolls kept for RECALL (rollstore.py): each roll's lines, by what it showed
# ... and in the handler for spells with rules of their own (its arguments: caster, target, ...,
# spell at +0Eh): code after its dice calls -> what the roll is and what the game adds
SPELL_HANDLER_RETURNS = (
    (bytes.fromhex("83c40440e988"), 1),  # Cure Serious Wounds: 2d8 + 1
    (bytes.fromhex("83c404050300eb"), 3),  # Cure Critical Wounds: 3d8 + 3
    (bytes.fromhex("83c4045057900e"), 0),  # Cure Light Wounds 1d8, Blood Flow 2d6 (healing)
    (bytes.fromhex("83c4045057cdb1"), 0),  # (the same with DSCLOG's PROBE_CURE, as the patched game has it)
    (bytes.fromhex("83c40450ff7608"), 0),  # Aid 1d8, Vampiric Touch (level / 2)d6, drains
)
# ... and a name picked at random from the game's lists (the code after the dice call)
RANDOM_NAME_RETURNS = (bytes.fromhex("83c40448eb11"), bytes.fromhex("83c4040563008b"),
                       bytes.fromhex("83c40405c700eb"))
# Wake of the Ravager's combat sounds (its routine at 8FE00h-90048h: none in Shattered Lands): a fighter's
# sound picked by its kind and sex, 1d12 or 1d8 from the tables at DS:2911h and 2909h, 1d5 + 99h or
# 1d4 + 8Ch (the attacker's cry as an attack begins)
SOUND_PICK_RETURNS = (bytes.fromhex("83c4048bd88a971129"), bytes.fromhex("83c4048bd88a970929"),
                      bytes.fromhex("83c4040499eb"), bytes.fromhex("83c404048c8ad0"))

CURES_ALL = 0x7FFF  # (Heal's, in Shattered Lands)

KIND_ROLL, KIND_SAVE, KIND_AC = 0, 1, 2
KIND_ITEM = 4  # DSCLOG's item save against acid (PROBE_ITEM_*): raw = d20 | needed << 8
ITEM_ARMOUR = 0x8000  # (in the entry's extra, with the item)
ITEM_DETONATE = 0x4000  # (... Detonate's blast on a worn item: DSCLOG's DET_ITEM)
# Detonate's 1d20 against a worn item (7AAEBh): the line comes with DET_ITEM's record
DETONATE_ROLL_RETURN = bytes.fromhex("83c4048bde6bdb0a8d96e4fc")
# ... and the acid's 1d20 against a weapon or armour: the helper's item save stands right after the dice call
# and its record (KIND_ITEM) says the roll, so the roll itself is told no more. Shattered Lands' PROBE_ITEM_WEAPON
# and PROBE_ITEM_ARMOUR (INT D6h, INT D4h at 7AABCh, 7AC59h); the sequel's ITEM_WEAPON and ITEM_ARMOUR (DSCLOG2's
# INT F5h, sites 22 and 24, at 7CF22h, 7D0BEh)
# Wake of the Ravager's second saving-throw routine (8DF0Eh; Shattered Lands has none): a d20 against the save of its
# [BP+8] (SAVE_NAMES' number) on the sheet of combatant [BP+6], its adjustments (the effects', race and abilities':
# 8DFC4h) added only after the roll, a natural 1 failing and a natural 20 saving ("mov [bp-2],al / cmp byte [bp-2],1
# / je / cmp byte [bp-2],14h")
SAVE2_ROLL_RETURN = bytes.fromhex("83c4048846fe807efe017437807efe14")
# Wake of the Ravager's spell switch (65653h): rolls of its own spells' cases, each known by the 16 bytes after its
# dice call. Power Word Stun's 4d4, 2d4 or 1d4 by its target's hit points (under 31, 61, 91: 659D4h), times 60
# seconds; Heal's 1d4 (the target healed to all but that, 66428h); Harm's 1d4 (left with that many, 66462h);
# Reincarnation's 1d8 for the new race (a 1, human, rolled again unless the dead was human: 668B6h) and its 1d2
# for the sex (668D8h; a mul's and a thri-kreen's then set by the race)
STUN_ROLL_RETURN = bytes.fromhex("83c4046bc03c8846f16a008a46f19866")
HEAL_ROLL_RETURN = bytes.fromhex("83c404c45efa268b5708c45ef6262b17")
HARM_ROLL_RETURN = bytes.fromhex("83c404c45ef6268b172bd0526affff76")
REINCARNATE_RACE_RETURN = bytes.fromhex("83c404c45efa26884712837ee8017407")
# ... and Raise Dead's d100 (667C1h), (CON - 9) x 5 + 70 or less to live (ravager's raise_dead_roll)
RAISE_ROLL_RETURN = bytes.fromhex("83c404c45ef6268a571bb60083c2f76b")
REINCARNATE_SEX_RETURN = bytes.fromhex("83c404c45efa2688471326807f120875")
ITEM_ROLL_RETURNS = (bytes.fromhex("83c404cdd6"), bytes.fromhex("83c404cdd4"),
                     bytes.fromhex("83c404cdf516"), bytes.fromhex("83c404cdf518"))
KIND_SCRIPT = 5  # DSCLOG's scripts' random command (PROBE_SCRIPT_RAND): raw = result | N << 8
KIND_REQUEST = 6  # DSCLOG's REQ_SITE: a script's REQUEST (command 22h): raw = the request, the frame
# its arguments: [BP+8] who, [BP+0Ah] and [BP+0Ch] its two values (the game's jump table at 7FF30h)
REQUEST_NAMES = {
    0: "the party rests (the game's own rest, each member)", 1: "the party rests (and the fallen get up)", 2: "a door opened or closed", 3: "a skill check",
    4: "the party rests", 5: "an object's state turned", 6: "a cinematic plays", 7: "a trap goes off",
    8: "random monsters come", 9: "a creature transforms", 10: "a map cell blocked", 11: "a map cell unblocked",
    12: "a map cell blocks sight", 13: "a map cell stops blocking sight", 14: "an arena bout begins",
    15: "the pointer set to walk", 16: "the music's level set", 17: "an object placed on the map",
    18: "a creature changes sides", 19: "game over", 20: "creatures counted",
}
KIND_CAST = 8  # DSCLOG's CAST_SITE: a spell or power cast: raw = the spell, the frame (caster [BP+6])
KIND_HEAT = 10  # DSCLOG's HEAT_SITE: Sunstroke's heat on a creature: raw = the damage | the spell << 8,
# the creature the extra (its 1d4 rolled just before, by a caller the overlay manager may hide)
KIND_SWEPT = 11  # DSCLOG's SWEPT_MARK: Whirlwind's damage on a creature that failed its save: raw = it
# DSCLOG's SPELL_HIT: a missile or hostile touch spell's attack roll (the rule "spells roll to hit"):
# raw = the d20; its frame +6 the caster, +8 the target (combatants), +0Ah the spell, +0Ch the THAC0
# (Acid Arrow's 21 - the cast's level, a Scholar's 1 more), +0Eh the game's to-hit adjustments, +10h the STR or DEX part
# of them, +12h a monster's difficulty, +14h the target's AC, +16h the d20, +18h 1 a touch, 2 a
# missile, +1Ah 1 for a hit
KIND_TOHIT = 12
ACID_ARROW_SPELL = 18
MINUTE_METEORS_SPELL, METEORS_TO_HIT = 33, 2  # (its own +2 to hit, in the frame's adjustments: DSCLOG's TH_METEORS)
# DSCLOG's TURN_SITE: Turn Undead by AD&D's table (the spells as the manual has them): raw = the d20
# (0: none rolled); its frame +6 the priest, +8 the undead (combatants), +0Ah the table's cell (0
# "---", 1-20 the number, TURN_T, TURN_D, TURN_DSTAR), +0Ch the priest level, +0Eh the undead's hit
# dice, +10h the outcome (TURN_*), +12h the rounds a turned one flees, +14h D*'s more of its kind left
KIND_TURN = 13
TURN_T, TURN_D, TURN_DSTAR = 21, 22, 23
TURN_NOT, TURN_TURNED, TURN_DESTROYED, TURN_DSTARRED, TURN_MORE_ONE, TURN_AGAIN, TURN_NONE = range(7)
TURN_CELLS = (20, 19, 16, 13, 10, 7, 4, TURN_T, TURN_T, TURN_D, TURN_D)  # (AD&D's run, a row a column on)
# DSCLOG's group 3 of the spells as the manual has them (BLUR_SITE ... CELL_SITE, MN_REC): raw = what
# (MANUAL_*), its frame +6 the creature, then: Chill Touch on an undead +8 the caster, +0Ah the rounds
# it is Afraid; Cloudkill's kill +8 the level its saves count; Cell Adjustment +8 the user, +0Ah the
# HP, +0Ch 1 if it cured a disease; Rainbow Pattern's hold ended +8 the damage; Heal's cure of
# Feeblemind +8 the caster; a feebleminded creature's psionic power +8 the power
KIND_MANUAL = 14
MANUAL_CHILL, MANUAL_CLOUD, MANUAL_CELL, MANUAL_RAINBOW, MANUAL_FEEBLE, MANUAL_PSIONIC = range(1, 7)
# ... and group 4's, the monsters (SHADOW_DRAIN, TARI_BITE, DJINN_TURN): a shadow's drain +8 the shadow,
# +0Ah the turns, +0Ch the power it replaces; a Tari's bite +8 the Tari, +0Ah the d2 (1: the disease and
# its save follow); a djinn's first turn (+6 the djinn) +8 its images, +0Ah the rounds invisible
MANUAL_DRAIN, MANUAL_TARI, MANUAL_DJINN = range(7, 10)
MANUAL_TANGLE = 10  # (DSCLOG's CAHULAKS: +6 the target, +8 the attacker, +0Ah the d20, +0Ch the save needed)
# ... and the staff sling's stinkpot (DSCLOG's STINKPOTS, game.RULE_STINKPOTS): before its save +6 the
# target, +8 the thrower, +0Ah what (STINK_SAVES a save follows, the game's against power 176, named for
# the stinkpot here; STINK_UNDEAD, STINK_IMMUNE none); after it +6, +8, +0Ah the d3 and +0Ch the rounds
# Nauseated (0 and 0: saved)
MANUAL_STINK, MANUAL_NAUSEA = 11, 12
# ... and the Wake of the Ravager weapons' traits (DSCLOG's TRIKAL AND THE TWO-HEADED WEAPONS): a trikal
# specialist's trip, as the tangle's frame (its save against paralysis); a lotulis specialist's last swing or a
# double spear specialist's extra one at a second foe: +6 that foe, +8 the attacker, +0Ah the first target,
# +0Ch 1 for the double spear's 1 less
MANUAL_TRIP, MANUAL_SECOND = 13, 14
# ... and Wake of the Ravager's intellect devourers (DSCLOG2's THE INTELLECT DEVOURERS): Death Spell on one
# (+6 the devourer, +8 the d100, +0Ah 1 it works: on DEVOURER_CHANCE or less); a devourer's blow on a target
# under Protection from Evil, kept at bay (+6 the target, +8 the devourer)
MANUAL_DEVOURER, MANUAL_BAY = 15, 16
# ... and an attack of opportunity (DSCLOG's ATTACKS OF OPPORTUNITY): +6 the mover, +8 the striker, +0Ah the
# striker's blows left this round, +0Ch 0 (a walk out of its reach); the blow's own lines follow
# ... and the gythka's piercing attack (DSCLOG's THE GYTHKA'S PIERCING ATTACK): +6 the target, +8 the attacker,
# +0Ah its wounds this fight, +0Ch the AC it now has (no worse than AC 10)
MANUAL_PIERCE = 18
PIERCE_TO_HIT = 4  # (DSCLOG's: the round's first gythka swing in melee)
MANUAL_TWIRL = 20  # (MN_TWIRL: +6 the foe a double spear confuses, +8 the wielder and +0Ah the foe, creatures, +0Ch the round)
MANUAL_AOO = 17  # (DSCLOG's MN_AOO: +6 the one struck, +8 the striker, +0Ah its blows left, +0Ch 0 a walk, 1 a shot, 2 bare hands, 3 a Guard)
DEVOURER_CHANCE = 25
STINK_SAVES, STINK_UNDEAD, STINK_IMMUNE = 0, 1, 2
# DSCLOG's rest (game.RULE_REST: REST_PRE, REST_HP, RS_REC): raw = what; a cast at rest (REST_CAST): its
# frame +6 the caster, +8 the target, +0Ah the spell, +0Ch its slot's level (0 a psionic power), +0Eh the
# slots of that level left (a power: the PSP left); a night's natural healing (REST_HEAL): +6 the member,
# +8 its HP before, +0Ah CON's part, +0Ch its HP after, +0Eh the most, +10h its CON
KIND_REST = 15
KIND_CURE = 16  # raw is the Lifebinder die itself, already scaled
REST_CAST, REST_HEAL, REST_TIME = 1, 2, 3
WAITED_REST = 2
# (REST_TIME: hours gone by: +6 0 for a trip, 1 for a wait (camp.py), WAITED_REST for one long enough to be a rest, +8 the seconds, a dword, +0Ch the
# area left, +0Eh the one entered, +10h the wait asked for)
KIND_WALL = 9  # DSCLOG's THORNS_DAMAGE: Wall of Thorns' damage on a creature in it, taken instead of
# its record's dice: raw = the damage | the spell << 8, extra the creature
THORNS_BASE = 8  # Wall of Thorns: 8 + the creature's AC (DSCLOG's THORNS_AC: it + 80h in the entry's extra's high byte)
OWN_TEXT_KEPT = 16  # (the Loader's own texts in the game's window looked for in the dialogue)
REFUSED_SAID = 3  # (refused writes told in one pass, with a count of the rest)
KIND_AIM = 7  # DSCLOG's AIM_SITE: a spell cast with a click, refused: raw = the answer | spell << 8,
# extra the caster. The aim check's (84C54h) answers:
AIM_REASONS = {-1: "no creature there", -2: "not a creature that spell can be cast on",
               -3: "the wall would be too long", -4: "no line of sight", -5: "too far away"}
SHOTS_WITHIN = 20.0  # seconds between the shots of one spell, each clicked (Hold Person's, Magical Stone's)
FIGHT_LINES_AFTER = 5.0  # seconds after a fight its lines still go into the combat log's panel (XP, the last kill)
REGENERATES = 20  # CON from which a creature regains a hit point now and then by itself
HOUR = 3600  # (game seconds)
JUMP_TOLD = 10.0  # s after a rest or a journey in which its regeneration comes


FLOATING_OFF, FLOATING_SHORT, FLOATING_ALL = FLOATING = ("off", "short", "all")  # how much floats over figures (floating_text)
# What a creature may suffer, by both games' names for their effects: floats over it as it starts (effect_changes)
SUFFERED = frozenset((
    "Blind", "Charmed", "Confused", "Cursed", "Diseased", "Afraid", "Feeblemind", "Paralyzed", "Poisoned", "Slowed", "Stuck",
    "Weakened", "Nauseated", "No Attack", "No spell use", "Low Resistance",
    # Wake of the Ravager's
    "Bitten", "Bound By Thorns", "Burning", "Cannot Move", "Cannot Use Psionics", "Can't Cast", "Controlled", "Dancing", "Engulfed",
    "Entranced", "Feebleminded", "Heat Exhaustion", "Hesitating", "Impeded", "In Pain", "Life Drained", "Low Magic Res.",
    "Magic Plague", "No Attacks", "Petrified", "Suffocating", "Sunstroke", "Time Stopped", "Weak", "Wounded"))


def combat_log_level(settings: dict) -> str:
    """The combat log panel's level as saved: in short unless chosen."""
    level = settings.get("combat_log_level")
    return level if level in combatlog.LEVEL_ORDER else combatlog.SHORT


def floating_text(settings: dict) -> str:
    """How much floats over figures, as saved: all of it unless chosen (the older box "Names over figures" unticked: none)."""
    chosen = settings.get("floating_text")
    if chosen in FLOATING:
        return chosen
    return FLOATING_OFF if settings.get("floating_names") in (False, 0) else FLOATING_ALL


def _remember(values: dict) -> None:
    """Settings the game itself changed (the combat log panel's level and size), saved."""
    from . import launch
    _REFUSED.update(values)
    try:
        launch.update_settings(dict(_REFUSED))
        _REFUSED.clear()
    except OSError:  # (the disk full, or another program has the file: tried again by save_learned)
        pass


_REFUSED: Dict[str, object] = {}  # what _remember hasn't saved yet
REMEMBER_AGAIN = 5.0  # seconds till what settings.json refused is tried again


def _game_font(game_dir: Optional[str]):
    """The game's font (art.Font) from Shattered Lands' folder, else from Wake of the Ravager's (the same font: a
    player with the sequel alone had an empty combat log and no names over the map), or None."""
    from . import art, launch
    folder = launch.find_game_dir(game_dir)
    font = art.GameArt.of(folder).font if folder else None
    if font is None:
        from .ravlog import wotr_folder
        folder = wotr_folder(game_dir)
        font = art.GameArt.of(folder).font if folder else None
    return font


THIEF = 17  # class number

EFFECT_INTERVAL = 0.25  # seconds between looks at the active effects

# The dice log's pass after the rolls is a list of named steps (DiceLog.PASS, the code audit's S2): the
# sequel's RavDiceLog takes its own list from it by name (pass_step), so a step added here is taken or
# left out on purpose (ravlog.PASS_LEFT_OUT, test_ravlog checks). A step's phase: EACH every pass, the
# others every EFFECT_INTERVAL: EFFECTS, then the loading check (CHECK), AFTER_CHECK always, LOADED
# only with no game loading.
EACH, EFFECTS, CHECK, AFTER_CHECK, LOADED = "each", "effects", "check", "after check", "loaded"


class PassStep(NamedTuple):
    """One step of the pass: its NAME, RUN(log, now, loading) giving its lines, its PHASE, whether
    its lines are SAID (kept), QUIET (a read of a half-made record not said: DiceLog._step)."""
    name: str
    run: Callable[..., object]
    phase: str = EACH
    says: bool = True
    quiet: bool = False
RING_INTERVAL = 3.0  # seconds between looks for the arena's Ring +1
STATS_ANSWER_STEP = 0.001  # seconds between the stats thread's looks at DSCLOG's requests
STATS_ANSWER_IDLE = 0.5  # ... while the game isn't attached, or a look failed
BEAT_STEP = 0.25  # seconds between the Loader's heartbeats (LOADER_BEAT), from the stats thread
ITEMS_STILL_WAIT = 0.06  # seconds the game's free lists are watched for, before the Loader changes item lists
NEAR_SPEAKER = 4 * 16  # map units: a speaker beside the party (a talk without replies: _follow_talk)
SEEN_SPEAKER = 12 * 16  # ... and one on the screen with it: a talk with replies is with no one farther off
FOLDER_AGAIN = 2.0  # seconds between two looks for the folder the running game plays from (_quick_pass)
FOLDER_WAIT = 10.0  # ... and how long it is looked for before the player is told that quick saves are off
ROAD_HOUR, READ_LEAST = 3600, 30  # (_another_saves_map: a road's hours are whole ones; seconds the clock may move besides: it stands still while a map is read)
# (_load_missed) Game seconds the clock may go on by from one look to the next with no game loaded: READ_LEAST, a fight's round
# and CLOCK_RUNS for each real second between them (it does 1.5); in a fight FIGHT_RUNS and a round a second
CLOCK_RUNS, FIGHT_RUNS, FIGHT_ROUND = 2, 600, 60
LOOK_SLACK = 2.0  # (_save_loaded) seconds more than those between two looks that the clock may have run since a load
LOAD_SETTLE = 3.0  # seconds after the party changes (a game was loaded) when effects are not news
DRESSER_RETRY = 30.0  # seconds before the party's figures are tried again when the game's files couldn't be read
# Game seconds between looks past which the clock may be a load's: aging waits a look. (The sequel's caravan takes
# longer: ravlog._steady_clock.)
NATURAL_JUMP = 49 * 60 * 60
PENDING_SECONDS = 1.0  # how long dice wait to learn which spell they belong to
DICE_GAP = 2.0  # dice of one roll come together: ones this far apart are two rolls, the first never ended
NEEDLE_WINDOW = 5.0  # seconds between a trap's narration and the roll avoiding it (_needle_check)
SPELL_WINDOW = 15.0  # seconds after a spell's roll in which HP changes are put down to the spell
RECENT_DAMAGE = 8  # spell damages kept to tell an HP loss's spell by its amount (two walls at once)
HITS_MATCHED = 8  # weapon hits waiting on one target at most, for matching an HP fall to them
HIT_WAIT = 3.0  # seconds after a weapon hit's damage roll with no HP lost, and another's turn come: the target took none
HIT_WAIT_MOST = 15.0  # (... with the same one's turn still: a slow game may take the HP off later than HIT_WAIT)
HIT_WAIT_UNKNOWN = 60.0  # (... and nothing known that stops the weapon: on a very slow game the HP were off after 20)
POLL_FAILS = 25  # passes in a row whose ring read wrong before still_patched has the log attach again
DESTROYED_WAIT = 3.0  # seconds a creature destroyed outright may take to show its HP fall
GONE_RETRIES = 3  # passes a creature gone from the fight's table is looked at again after a short read of it
POISON_WAIT = 3.0  # seconds a Poisoner's poison on a helpless target may take to land (queued: about 0.5)
FIGHT_GAP = 120  # game seconds without a new round after which the fight is over
CHANCE_EVERY = 0.5  # seconds between the header's chance to hit being worked out afresh (hitchance.py)
# seconds (of ours) the game's fight flag stays down, once seen up in the fight, before the fight
# counts as over: the game clears it as a fight ends and between the arena's waves (and it is
# still clear as round 1's initiative is rolled, before it was ever up: that doesn't count)
FIGHT_OVER = 2.0
LOST_SAID = 1.0  # seconds the game's flag for a lost fight is up before its summary: the last fall's own lines come first



_TIMER: List[bool] = []  # (_fine_timer's: asked for already)


def _fine_timer() -> None:
    """Windows' timer at a millisecond, once a run and given back at its end: it ticks every
    15.6 ms unless asked, and the stats thread's millisecond waits would last that long."""
    if sys.platform != "win32" or _TIMER:
        return
    _TIMER.append(True)
    try:
        import atexit
        import ctypes
        if ctypes.windll.winmm.timeBeginPeriod(1) == 0:  # (TIMERR_NOERROR)
            atexit.register(ctypes.windll.winmm.timeEndPeriod, 1)
    except (AttributeError, OSError):
        pass


def error_key(err: BaseException) -> Tuple[str, str, int]:
    """What tells one unexpected error from another, to say each once: its kind and where it was
    raised, not its text (one carrying an address or a count would be new on every pass)."""
    import traceback
    frames = traceback.extract_tb(err.__traceback__)
    where = frames[-1] if frames else None
    return (type(err).__name__, where.filename if where else "", where.lineno or 0 if where else 0)

POISON_OFF_SLOT = 10  # (an item's slot +11h: the left hand; DSCLOG's)



def _creature_name_bytes(rec: bytes) -> bytes:
    """A creature record's name field (game.CREATURE_NAME), to tell the record is still the same creature's."""
    return bytes(rec[game.CREATURE_NAME:game.CREATURE_NAME + 16])

class DiceLogError(Exception):
    pass


@dataclass
class Entry:
    seq: int
    ip: int
    cs: int
    raw: int
    bp: int
    ss: int
    ds: int
    parent_bp: int
    frame: bytes  # from SS:BP+2 (return address, then arguments)
    parent: bytes  # from SS:parentBP+2
    glob: Tuple[int, int, int, int]
    locals: bytes  # from SS:BP-10h
    code: bytes  # the code right after this call, copied when it ran
    parent_code: bytes  # the code at the caller's own return address
    parent_locals: bytes  # from SS:parentBP-28h
    kind: int  # KIND_ROLL, KIND_SAVE or KIND_AC
    extra: int = 0  # KIND_SAVE: the segment of the game's spell table
    target_state: int = 0  # the attack's target as the entry was made (DSCLOG's HELPLESS_OF): HELD_MARK
    #                        plus 1 Paralyzed or 2 Out Cold; 0 from a DSCLOG that doesn't write it
    initiative_round: int = 0  # for an initiative tie-break, extra is its combatant and target_state is its fight

    SIZE = 192
    HELD_MARK = 0x8000
    HELD_STATES = {1: "Paralyzed", 2: "Out Cold"}
    DISPLACED = HELD_MARK | 3

    @property
    def displaced(self) -> bool:
        """Whether this roll is the first attack of the fight on a Cloak of Displacement's wearer: it misses
        whatever the d20 (DSCLOG's DISPLACED_FIRST)."""
        return self.kind == 0 and self.target_state == self.DISPLACED

    def helpless(self) -> Optional[str]:
        """Why the attack's target was helpless as the dice were rolled (Paralyzed, Out Cold), or
        None; Ellipsis when the entry doesn't say (an older DSCLOG): then ask the game now."""
        if not self.target_state & self.HELD_MARK:
            return ...
        return self.HELD_STATES.get(self.target_state & 0xFF)

    @classmethod
    def parse(cls, data: bytes) -> "Entry":
        head = struct.unpack_from("<8H", data, 0)
        return cls(*head, data[16:48], data[48:80], struct.unpack_from("<4H", data, 80), data[88:104],
                   data[104:128], data[128:144], data[144:184], *struct.unpack_from("<4H", data, 184))

    @staticmethod
    def _word(data: bytes, index: int) -> Optional[int]:
        if 0 <= index <= len(data) - 2:
            return struct.unpack_from("<h", data, index)[0]
        return None

    def arg(self, bp_offset: int) -> Optional[int]:
        """Signed word at [BP+bp_offset] in the caller's frame (2..20h), or None."""
        return self._word(self.frame, bp_offset - 2)

    def parent_arg(self, bp_offset: int) -> Optional[int]:
        """Signed word at [parentBP+bp_offset] (2..20h), or None."""
        return self._word(self.parent, bp_offset - 2)

    def local(self, bp_offset: int) -> Optional[int]:
        """Signed word at [BP+bp_offset] for bp_offset in -10h..-2, or None."""
        return self._word(self.locals, bp_offset + 0x10)

    def parent_local(self, bp_offset: int) -> Optional[int]:
        """Signed word at [parentBP+bp_offset] for bp_offset in -28h..-2, or None."""
        return self._word(self.parent_locals, bp_offset + 0x28)


class InitiativePair(NamedTuple):
    roll: int
    tie: int
    combatant: Optional[int]
    fight: int
    number: int


def scaled(raw: int, sides: int) -> int:
    """The game's rand()*N/32768: a number from 0 to N-1."""
    return raw * sides // 0x8000


def hit_chance(need: int) -> int:
    """The chance (percent) of a d20 attack roll reaching `need`: a 20 always hits, a 1 always misses."""
    return 5 * sum(1 for d in range(1, 21) if d == 20 or (d != 1 and d >= need))


def save_chance(needed: int) -> int:
    """The chance (percent) that a d20 reaches `needed` after the rest is added; a natural 20
    always saves and a natural 1 always fails."""
    wins = sum(1 for d in range(1, 21) if d == 20 or (d != 1 and d >= needed))
    return wins * 5


def signed(n: int) -> str:
    return f"+{n}" if n >= 0 else f"-{abs(n)}"


def generic_roll(code: bytes, entry: Entry) -> Optional[Tuple[str, int]]:
    """(die, value), e.g. ("d20", 14) or ("0-9", 3), for the common 'rand()*N/32768 (+1)' shapes."""
    if not code.startswith(SCALED_ROLL):
        return None
    rest = code[4:]
    if rest[:3] == b"\x66\x6b\xc0":  # imul eax, eax, imm8
        sides, rest = rest[3], rest[4:]
    elif rest[:3] == b"\x66\x69\xc0":  # imul eax, eax, imm32
        sides, rest = struct.unpack_from("<i", rest, 3)[0], rest[7:]
    elif rest[:3] == b"\x66\xc1\xe0":  # shl eax, n
        sides, rest = 1 << rest[3], rest[4:]
    elif rest[:4] == b"\x66\x0f\xbf\x56" and rest[5:9] == b"\x66\x0f\xaf\xc2":  # N = word [bp+x]
        at = rest[4] - 0x100 if rest[4] >= 0x80 else rest[4]  # (a signed byte: below BP, a local of the caller)
        sides, rest = (entry.local(at) if at < 0 else entry.arg(at)), rest[9:]
    else:
        return None
    if sides is None or sides <= 0 or not rest.startswith(b"\x66\xbb\x00\x80\x00\x00\x66\x99\x66\xf7\xfb"):
        return None
    face = scaled(entry.raw, sides)
    if rest[11:12] == b"\x40":  # inc ax: a 1..N die
        return f"d{sides}", face + 1
    return f"0-{sides - 1}", face


@dataclass
class PendingDice:
    """Dice from the general dice routine, waiting to learn which spell they belong to."""
    text: str  # e.g. "9d6 = [4 + 3 + ...] = 29"
    at: float
    damage: bool = False  # rolled by the spell damage routine
    # a 1d100 whose caller's arguments are (target, spell): the magic resistance check
    # (its caller can't be told by its code: the overlay manager replaces that return address)
    resistance: Optional[Tuple[int, int, int]] = None  # target, spell, roll


class PendingCure(NamedTuple):
    roll: Entry  # the spell's last die
    line: str
    sides: int
    at: float


class HeldForce(NamedTuple):
    target: Optional[int]  # the combatant
    line: Callable[[], str]
    at: float


class AcDetail(NamedTuple):
    base: int  # from the character sheet
    armour: int  # armour and shields (and spells that stand in for armour)
    dex: int
    other: int  # spells, rings and the rest
    total: int


def _new_fight(log) -> None:
    """A new fight for dice log LOG, by the clock (_round_number) or the fight flag (_kits_due): the
    rounds counted from 0 again, and the game hands its creature records to new monsters, so an AC
    worked out for one in an earlier fight isn't this one's (the party's stay theirs)."""
    log._round = 0
    log._recent_damage.clear()  # (an earlier fight's rolls named this one's damage: "from Shocking Grasp")
    getattr(log, "pierced", {}).clear()  # (the gythka's wounds last the fight: DSCLOG's PC_WHO, cleared)
    for remembered in (log.last_ac, log.ac_detail, getattr(log, "ac_gap", {})):
        for index in [i for i in remembered if i >= game.PARTY_SIZE]:
            del remembered[index]


class DiceLog:
    # The code after the roll of a game's own per-round burn whose 1d4 is Sunstroke's heat: none in Shattered
    # Lands (DSCLOG's KIND_HEAT tells of it there), the sequel's (ravlog.RavDiceLog)
    HEAT_RETURN: Optional[bytes] = None
    # A thri-kreen's dodge (SL 7A9FDh, the sequel's 8654Eh: the target's race 8 and level 7 or more): a d20,
    # over 8 and the missile does nothing, before any save. The code after the roll; the sequel's in ravlog.
    # (The same bytes follow a roll at 8408Ch too, and in the sequel's 92AC2h: the "33c05e" tells them apart.)
    DODGE_RETURN = bytes.fromhex("83c4043d08007e05b80100eb0233c05e")
    # DSCLOG's FIRE_SUNS, the header's byte for a fire priest in the sun (daynight.fire_bits); DSCLOG2 works it
    # out itself (ravlog.RavDiceLog: None)
    fire_suns_at: Optional[int] = TSR_FIRE_SUNS
    CASTS = "sl"  # (whose table of the area editor's casters: areacasts.Table)

    def __init__(self, guest: GuestMemory, record_everything: bool = False):
        self.guest = guest
        self.record_everything = record_everything  # also rand() calls that aren't rolls (noisy)
        self.script_file = scriptchecks.default_path()  # the scripts the game runs (scriptchecks.py)
        self.tsr_hdr: Optional[int] = None
        self.rand_addr: Optional[int] = None
        self.last_seq: Optional[int] = None
        self.missed = 0
        self._refused_told = 0  # (the guest's refused writes told so far: its refused_total)
        self.game: Optional[GameData] = None
        self.last_ac: Dict[int, int] = {}  # creature index -> the AC the game last computed for it
        self._ac_whose: Dict[int, str] = {}  # ... and the name of the creature it was then
        self.ac_detail: Dict[int, AcDetail] = {}  # creature index -> how that AC was made up
        self._dice: Dict[Tuple[int, ...], List[int]] = {}
        self._dice_at: Dict[Tuple[int, ...], float] = {}  # (when each was last added to: DICE_GAP)
        self._pending: List[PendingDice] = []
        self._held_cure: Optional[PendingCure] = None
        self._cure_due: Optional[Tuple[int, float]] = None  # (what a cure's dice gave, and when: not yet seen in anyone's HP)
        self._held_force: Optional[HeldForce] = None  # (a Project Force's save, waiting for the target's AC)
        self._dead: Dict[int, bool] = {}  # ... and Dead
        self._out_cold: Dict[int, bool] = {}  # creature index -> Out Cold when last looked at
        self._psp: Dict[int, int] = {}  # party member -> PSP when last looked at
        # party member -> (name, scores) last reported, and a change seen once (reported when it holds)
        self._abilities: Dict[int, Tuple[str, Tuple[int, ...]]] = {}
        self._abilities_new: Dict[int, Tuple[str, Tuple[int, ...]]] = {}
        self.itemwatch = ItemWatch()  # the party's items, and a report when one is gone (itemwatch.py)
        self._settings: Optional[dict] = None  # as last given to use_settings, for the reports
        self._switches_at = float("-inf")  # settings.json last looked at (follow_switches), and its stamp
        self._switches_stamp: Optional[int] = None
        self._last_damage: Optional[Tuple[int, int]] = None  # (spell, damage) last rolled
        self._star: Optional[int] = None  # (whom a Shooting Stars' star is about to strike)
        # the last few spell damages rolled, (spell, damage), to tell which spell an HP loss came from
        # when two hurt the same creature before its HP is seen (two walls standing)
        self._recent_damage: Deque[Tuple[int, int]] = deque(maxlen=RECENT_DAMAGE)
        self._turn: Optional[int] = None  # whose turn it was when last looked at
        self.round_order: List[Tuple[Optional[int], str, int]] = []  # this round: (combatant, name, score)
        self._round_rows: List[tuple] = []  # ... and what it is made of, for the round's later rolls (initiative_lines)
        self.round_number = 0
        self._acted: set = set()  # combatants whose turn has come this round
        self._hide_tried: set = set()  # party members who rolled to hide this round (one try each)
        self._hidden_since: Dict[int, Tuple[int, int]] = {}  # ... who hid: their initiative then, and their HP
        self._hiding_found: List[str] = []  # (log lines: a waiting one attacked, so found)
        self._reply: Optional[Tuple[int, str]] = None  # the reply being flashed when last looked at
        self._replies: List[Tuple[int, str]] = []  # replies seen flashed since _reply_choice took them
        self._replies_sum: Optional[int] = None  # the game's sum of the answers' numbers when last looked at
        self._offered: List[str] = []  # the last list of replies shown
        self._asked = False  # ... and it waits for its answer
        self.speaker_names: Dict[int, str] = {}  # portrait -> the name the player gave it
        self.learned_speakers: Dict[int, str] = {}  # portrait -> the name worked out from conversations
        self._new_speakers: Dict[int, str] = {}  # learned since take_speakers()
        self._talk: Optional[dict] = None  # the conversation on screen: its portraits and who it's with
        self.monster_info = True  # monsters' defences in the game's Look box (set_monster_info)
        self.arena_ring = True  # put the Ring +1 on the dying prisoner's body in the arena (ring.py)
        self.starting_gear = True  # new characters' starting gear filled out (startgear.py)
        self._shadows = shadows.Shadows()  # shadows under the figures on the map (shadows.py)
        self.floating_names = True  # spells' names over their casters, "Miss" over the missed (labels.py)
        self.floating_results = True  # ... saving throws, resistance, what a creature suffers, healing too
        self._panel = combatlog.Panel()  # the combat log's panel in the game (combatlog.py)
        self._labels = labels.Labels()  # names floating over figures: a spell's, a miss (labels.py)
        self._poison_doses: Set[Tuple[int, int]] = set()  # (a Poisoner's weapons that poisoned this fight: creature, hand)
        self._quiver_kind: Dict[int, bytes] = {}  # each party archer's last quiver stack (quiver.py: "Out of arrows")
        self._labels_font_tried = False
        self.combat_log_level = combatlog.SHORT  # ... its lines in short, in detail or the results only
        self._fight_at: Optional[float] = None  # ... when a fight was last seen (its last lines go in too)
        self._fight_monsters: set = set()  # ... the monsters' names in it (their colour)
        self._arena_count: Optional[int] = None  # the arena fights, as last read (game.ARENA_FIGHTS)
        self._font_tried = False  # ... the game's font looked for (none: the panel without lines)
        self.game_dir: Optional[str] = None  # the game's folder (its font)
        self._wheel: Optional[wheel.WheelHook] = None  # ... the mouse wheel over it (Windows)
        self._ghosts = ghost.Ghosts()  # the hidden and the invisible drawn see-through (ghost.py)
        self.vulture_on = True  # the cooked vulture quest (vulture.py)
        self.kalzith_on = True  # Kalzith, and Celgor of the arena's opening show in his place (celgor.py)
        self._dust = dust.Dust()  # dust raised by walkers on sand and dirt (dust.py)
        self.ring_mode = rings.ONLY_CHOSEN  # a ring in a fight: off, or the chosen enemy's (rings.py)
        self._rings = rings.Rings()
        self.show_squares = True  # the squares a party member can still walk to, marked in a fight (squares.py; no
        #                           switch since 2026-12-19, R shows and hides them: kept for the tests)
        self.night_tint = True  # the map's colours following the hour under the open sky (nighttint.py)
        self._area_palette = areapalette.AreaPalette(self._region_palette)
        self._night = nighttint.NightTint(floor_map=self._region_map, area_palette=self._area_palette)
        self.squares_shown = SQUARES_SHOWN  # ... shown with R in a fight, or hidden (the settings' squares_shown)
        self._squares = squares.Squares()
        self._keys = keywatch.KeyWatch()  # the keys pressed, for R (keywatch.py)
        self.strong_spells = True  # the games' own enemies cast their strongest spells (enemyspells.py)
        self.move_back = True  # F10 after the last step: the move taken back can be walked again (moveback.py)
        self._move_back = moveback.MoveBack()
        self._strong = enemyspells.Switch(self.CASTS)
        # falling, bleeding and Raise Dead by the book (deathrules.py; its switch is `deaths.on`)
        self._unseen = deathrules.Unseen()
        self.deaths = deathrules.Rules(
            lambda member, text: self._float(member, text, deathrules.INK, time.monotonic(), 1))
        self._raise_dead: Optional[int] = None  # (Raise Dead's number in this game)
        self._deaths_due: List[str] = []  # (the death rules' lines of the last pass: _deaths_pass)
        self._deaths_new: List[str] = []  # (... and those of this one, read early for a death: _fell_first)
        self._big = cahulaks.Big()
        self._large = sizes.Large()
        self.species = speciesenemy.Enemies()
        self.asking = speciesenemy.Asking()  # (... and the window a ranger picks one on)
        self._casts = areacasts.Table(self.CASTS)
        self._shape = shapeshift.Shape(self.CASTS == "wotr")
        self.hit_chance = True  # what the d20 must show to hit the chosen enemy (hitchance.py)
        self.ac_gap: Dict[int, int] = {}  # creature index -> the game's AC for it less attack_ac's, when last attacked
        self.pierced: Dict[int, int] = {}  # combatant -> its wounds from the gythka's piercing hits this fight (MANUAL_PIERCE)
        self._chance_seen: Tuple[Optional[tuple], float, str] = (None, 0.0, "")  # (the header's, kept a moment)
        self.show_usable = True  # Alt held on the map marks what can be used (usable.py; no switch since 2026-12-19)
        self._usable = usable.Usable()
        self._covered = covered.Covered()
        self._click_near = clicknear.ClickNear()
        self._foe_ways = foeways.FoeWays()  # (the squares beside a foe nobody can get to: foeways.py)
        self.hit_hover = True  # the chance to hit over the enemy under the pointer (hover.py)
        self._hover = hover.Hover()
        self._paused = hover.Paused()
        self.aoo_count = True  # ... and the attacks of opportunity a walk draws over the walker (aoo.Count)
        self._aoo_count = aoo.Count()
        self._foes: List[int] = []  # the fight's enemies as _drawn last found them (rings.enemies)
        self._targeting = targeting.Targeting()  # Tab chooses an enemy in a fight, Enter attacks it (targeting.py)
        self._scrolling = scrolling.Scrolling()  # the map scrolled by dragging with the wheel pressed (scrolling.py)
        self._dresser: Optional[sprites.Dresser] = None
        self._dresser_at = 0.0  # (when to try making the Dresser next: the game's files not found yet)
        self._cfigure: Optional[creationfigure.CreationFigure] = None  # (the creation screen's figure)
        self.picked: set = set()  # the pockets tried already (each person gets one try), and locks failed (locks.py)
        self._sell_seen: Optional[Tuple[int, int]] = None  # (DSCLOG's header, SELL_SEQ as last acted on)
        self._sell_offered: Optional[Tuple[int, int]] = None  # (SELL_SEQ offered for, its member: SELL_BOX)
        self._loot_seen: Optional[Tuple[int, int]] = None  # (DSCLOG's header, LOOT_SEQ as last acted on)
        self.quicksave = quicksave.QuickSave()  # the quick save and quick load keys, the autosave (quicksave.py)
        self._ride = camp.Ride()
        self._pages_drawn = False  # (what the game menu's own pages take, being drawn ahead: pagescreen.warm)
        self._trip: Optional[travel.Trip] = None  # (a trip by the world map under way: travel.py)
        self._quick_dir: Optional[str] = None  # the game's folder, for it (played, once it is known)
        self._quick_look: Tuple[Optional[float], float] = (None, 0.0)  # (when it was first asked for in vain, when it is next)
        self._locks_written: Optional[Tuple[int, bytes]] = None  # (DSCLOG's header and LOCK_BARRED as last written)
        # ... and when, by the game's clock: one tried after the game being played was saved is
        # forgotten when that save is loaded (the clock goes back past it)
        self.picked_at: Dict[str, Optional[int]] = {}
        self._picked_changed = False
        # whether the saved list was read (strictly): until it has been, none is saved (one saved
        # from an empty start would put this session's tries in place of every earlier one)
        self._picked_known = True
        self._picked_saved: List[str] = []  # (the list as this log last read or saved it: another Loader may add to it)
        self._picked_retry = 0.0  # (when save_learned may next try reading the saved list)
        self._clock: Optional[int] = None  # (the game's clock at _forget_undone_picks' last look)
        self._mended_in: Optional[int] = None  # the area Kalzith's scrolls were last mended in
        self._party_done: set = set()  # the game's own party's changes made (defaultparty.py)
        self._swap_seq = 0  # DSCLOG's text swaps seen (the arena ring's search, ring.py)
        self.rules = game.RULES_ALWAYS  # RULE_HELMS ...: rule changes DSCLOG makes (set_rules; the always-on ones from the start)
        self.stealth_roll: Callable[[], int] = lambda: random.randint(1, 100)  # hiding, moving silently
        self.hay_sneak = haysneak.HaySneak()  # (sneaking past the pens' guard to Merzol's hay: haysneak.py)
        self.trustee_talk = pensasks.TrusteeTalk()  # (a thief caught at the Trustee's pocket: pensasks.py)
        self._ring_check = 0.0
        self._main_ticks: Optional[int] = None  # DSCLOG's count of the map's main loop, last read
        self._learn_seq: Optional[int] = None  # DSCLOG's count of tries at a scroll's spell, last read
        self._look_seq = 0
        self._slots_written = b""
        self._stats_written = b""
        self._stats_lock = threading.Lock()  # (the stats thread's and the main loop's writes of STATS)
        self._stats_thread: Optional[threading.Thread] = None
        self._stats_stop = threading.Event()  # (close: the stats thread ends)
        # summaries shown in the game's window, not to log as dialogue (the last few: one never
        # seen back, a Look box closed unread, isn't kept all session)
        self._own_text: Deque[str] = deque(maxlen=OWN_TEXT_KEPT)
        self._skip_choice = False
        self._hits: Dict[int, dict] = {}  # creature -> weapon hits not yet seen in its HP: their
        # damage, in order ("hits"), when the last landed ("at"), its HP then ("hp")
        self._poison_due: Dict[int, List[float]] = {}  # creature -> when each poison with no save was queued
        self._tables: Optional[monsters.MonsterTables] = None  # the monster kinds (read once)
        self._round, self._round_time = 0, None  # this fight's round, and the game time it began
        self._dances = dance.Dances()  # (the Battle Dancers' dances, round by round)
        self._wild = wild.WildFights()  # (the Wild Furies' Wild Fighting, fight by fight)
        self._blast = psiblast.BlastWatch()  # (Psionic Blast's imagined wounds, given back as a fight ends)
        self._arrows = spellarrows.SpellArrows()  # (the Spellarchers' spell arrows, made)
        self._kit_check = 0.0  # (when KIT_OUTDOORS was last brought up to date)
        self.night_vision = nightvision.NightVision()  # (the thieves who see in the dark)
        self.two_heads = twoheads.TwoHeads()  # (the double spear's twirl and the lotulis' parry)
        self.proficient = proficiencies.Proficiencies()  # (what gladiators, rangers, thieves and fighters learn)
        self.day_night = 0  # (its bits as last written: daynight.header_bits', for the dice log's lines)
        self._out_of_fight: Optional[float] = None  # (since when the game's fight flag is down)
        self._fight_seen = False  # (the flag seen up since the dances and Wild Fighting were rolled)
        self._kits_due = False  # (a fight is over: the next round rolls the dances and Wild Fighting)
        self._tally = fighttally.FightTally(self._is_party, self._ally_fell)  # (the fight's summary, said at its end)
        self._struck_with: Tuple[Optional[int], str] = (None, "")  # (the last attack's weapon: its item, its name)
        self._tally_seen = False  # (the fight flag seen up since the tally's fight began)
        self._tally_out: Optional[float] = None  # (when the flag was first seen down after that)
        self._tally_lost: Optional[Tuple[float, float]] = None  # (the game's flag for a lost fight: first and last seen up)
        self._stale_turn: Optional[int] = None  # the last round's last turn, until the new one's first
        self._save_rolls: Dict[Tuple[int, int], int] = {}  # (SS, save frame BP) -> natural d20
        self._stink: Optional[Tuple[int, int, bool]] = None  # (a stinkpot's target, thrower, its save line seen)
        # (a double spear's second foe, its wielder, that swing's attack roll seen: DSCLOG's SF_LESS)
        self._second_head: Optional[Tuple[int, int, bool]] = None
        self._static_rolls: Dict[Tuple[int, int], int] = {}  # (SS, power check BP) -> the first d20 of a Static contest
        self._defence_rolls: Dict[Tuple[int, int], int] = {}  # (SS, defence BP) -> a psionic defence's first roll
        self._errors_said: set = set()  # (the kinds of error a pass has written once: _error_once)
        self._effects: Optional[Counter] = None
        self._effects_map = False  # (a map was read in since the last look at the effects)
        self._effect_deadlines: Dict[Tuple[game.Effect, int, int], int] = {}
        self._party: Optional[bytes] = None
        self.journal: Optional[journal.Journal] = None  # (the Loader's journal, if it keeps one: journal.py)
        self.quest_state: Optional[quests.State] = None  # (the game's flags and numbers as last read: _quest_look)
        self._party_changed_at = 0.0
        self._game_read_at = 0.0  # (... by a saved game read in, not by someone who came or left)
        self._at_title = False  # (the title menu was up at _party_check's last look)
        self._saves_mended_at: Optional[float] = None  # (the load whose party's saves _mend_saves has put)
        self._empty_lists_at: Optional[float] = None  # (the load whose empty item lists _empty_lists has given back)
        self._screen_seen: Optional[int] = None  # (quicksave.SCREEN_IS at _party_check's last look with no map being read)
        self._before_map: Optional[Tuple[int, int]] = None  # (... and the game's clock and the region then)
        self._looked_at: Optional[float] = None  # (when that was, and whether in a fight: _load_missed)
        self._look_date: Optional[float] = None  # (... by the computer's clock, as the saves' dates are: _save_loaded)
        self._fight_seen = False
        self._missed_at: Optional[float] = None  # (when _load_missed told a load, until the next pass)
        self._map_read = False  # (a map was being read at _party_check's last look)
        self._map_save = False  # (... and it is known to be a saved game's)
        self._party_clock: Optional[int] = None  # (the game's clock at _party_check's last look: back means a game loaded)
        self._aging_at: Optional[Tuple[bytes, int, tuple]] = None  # (natural aging: the last look's party, clock, count and years)
        self._festival_day: Optional[int] = None  # (the game's day last looked at for a festival: _festival_pass)
        self.festival_on = False  # (the day a festival's: the shops' discount, _festival_shops)
        self._next_effect_check = 0.0
        self._initiative: List[InitiativePair] = []
        self._initiative_fight: Optional[int] = None  # the helper's fight identifier last shown
        self._initiative_roll: Optional[int] = None
        self._initiative_at = 0.0
        self._names: Dict[int, str] = {}  # combatant -> name, for effects that end after a fight
        self._last_attacker = ""
        self._last_natural: Optional[Tuple[int, str, int]] = None  # (attacker, "claw", its set): a thri-kreen's last
        self._break_first: Optional[int] = None  # the 0-7 roll of a break check in progress
        self._ability_tries: List[int] = []  # character creation: this ability's 4d4 totals so far
        self._ability_of: Optional[int] = None  # ... and which ability they are for
        self._creation_hp: List[Tuple[int, int, int, str, int]] = []  # (sheet, class, hit points, text, level)
        self._creation_hp_at = 0.0
        self._creation_sheet_at = 0  # (the sheet the rolls were made on: game.creation_sheet_at, #840)
        self._hp_first: Optional[Tuple[tuple, int]] = None  # RULE_HP_BEST: a hit die's first roll
        self._creation_con: Optional[int] = None  # the CON just rolled
        self._creation_abilities: Dict[int, Tuple[int, str]] = {}  # ability: (value, line), this set's
        self._tries_seq: Optional[int] = None  # DSCLOG's count of creation 4d4s at the last look
        self._tries_new = False  # ... and whether it has moved since the lines were last given
        self._tries_at = -CREATION_TUMBLE  # ... and when it last moved
        # RECALL (rollstore.py) puts a stored roll back without a die: the rolls logged on this visit to the
        # screen, their lines by what the screen showed (_creation_shown), what it showed when last looked at,
        # and a change seen but not yet still for CREATION_HP_WAIT (what, since when)
        self._creation_rolls: "OrderedDict[tuple, List[str]]" = OrderedDict()
        self._creation_seen: Optional[tuple] = None
        self._recall_due: Optional[Tuple[tuple, float]] = None
        self._hp: Dict[int, int] = {}  # creature index -> HP at the last look
        self._hp_who: Dict[int, Tuple[int, bytes]] = {}  # creature index -> (combatant, its record's name) at the last look
        self._spell_until = 0.0  # HP changes before this are a spell's doing
        self._spell_in_snapshot = False  # (the window shut by an attack after this pass's records were read)
        self._source_rolled: Optional[int] = None  # (_damage_source's matched roll)
        self._acid_burn = False  # an Acid burn's line just given (its damage's duration roll follows)
        self._charges_ahead: Dict[Tuple[int, int], float] = {}  # charges this poll still to tell of
        self._charged: set = set()  # (combatant, effect) with charges, at this poll and the last
        self._charge_spells: Dict[Tuple[int, int], int] = {}  # ... and the spell each came from
        self._charged_before: set = set()
        self._sun_burn = False  # a Sunstroke heat line just given (the same)
        self._spell_name = ""
        self._aided: Set[int] = set()  # (combatants with Aid's hit points above their most at the last look)
        self._rest_cures: Dict[int, List[str]] = {}  # (by combatant: the cures cast on it at rest, not yet told)
        self._spell_id: Optional[int] = None
        self._fixed_time: Optional[Tuple[int, int]] = None  # (a cast's duration with no dice, said: its spell and level)
        self._cast: Tuple[Optional[int], Optional[int]] = (None, None)  # (the last spell cast: its caster, the spell)
        self._sun_said: Optional[tuple] = None  # (the last cast in the sun: its caster, spell and turn, and when)
        self._wards = wards.Wards()  # (a blow a script turned away)
        self._unreached = unreached.Unreached()  # (a spell that did nothing to anyone, or left somebody out)
        self._destroyed: Dict[int, str] = {}  # creature index -> what destroyed it outright (its HP fall said so)
        self._destroyed_at: Dict[int, float] = {}  # ... and when a pass first looked for its fall (DESTROYED_WAIT)
        self._poll_fails = 0  # passes in a row whose ring read wrong (POLL_FAILS)
        self.tracker: Optional[PartyTracker] = None
        self.defilers = defilerscrolls.DefilerScrolls()  # (a defiler in a fight may carry a scroll)
        self.champions = champions.Gear()  # (the champions' bout: their gear worn and held)
        self.people = people.People()  # (the game's people in their gear from the start: people.py)
        self.celgor = celgor.Show()  # (the opening show's Celgor, a fairer match: celgor.py)
        self.walkers = stuckwalk.StuckWalkers()  # (people a saved walk left standing)
        self.kurzak_door = kurzakdoor.DoorMend()  # (Kurzak's door open, its doorway shut on the walk map)
        self.defiler_scrolls = True
        self.buyback = buyback.Buyback()  # (magical items sold, kept to buy back: the rule's DSCLOG part)
        self.text: Optional[TextBuffer] = None
        self.dialogue = Dialogue()
        self._dialogue: List[DialogueEntry] = []

    # ---- attaching ------------------------------------------------------------

    def attach(self) -> str:
        """Find DSCLOG and the game. Returns a status line."""
        low = self.guest.read(0, CONVENTIONAL_AND_UPPER)
        hdr = next((m.start() for m in re.finditer(re.escape(HDR_SIG), low) if m.start() % 16 == 0), None)
        if hdr is None:
            if re.search(rb"DSCLOGv[0-9A-Za-z]", low):
                raise DiceLogError("An older DSCLOG is loaded. Close the game and start it again from the Loader (Play Shattered Lands).")
            raise DiceLogError("Waiting for the game to load. If this stays, start it with a Play button.")
        ds = game.find_data_segment(self.guest, low)
        if ds is None:
            raise DiceLogError("Shattered Lands is not running yet.")
        rand_addr = (ds - game.DGROUP) * 16 + RAND_IP
        if low[rand_addr:rand_addr + 2] != RAND_PATCHED:
            raise DiceLogError("The game was started without the dice log. "
                               "Close it and start it again from the Loader (Play Shattered Lands).")
        with self._stats_lock:  # (the stats thread sees the new DSCLOG and game together)
            self.tsr_hdr, self.rand_addr = hdr, rand_addr
            self._stats_written = self._slots_written = b""  # (a new DSCLOG: all written anew)
            # (the seed and three captures: the fourth word, +30, is DSCLOG2's HDR_LEN, never written)
            self.guest.write(hdr + TSR_SEED_OFF, struct.pack("<4H", SEED, TARGET_GLOBAL, 0, 0))
            self.game = GameData(self.guest, ds)
            from . import areaweather, launch
            areaweather.attach(self.game, launch.DOS_DIR)
            self.game.game_dir = self.game_dir
            if hasattr(self.guest, "item_gate"):  # (the gate is this game's: GameData makes one only
                old = self.guest.item_gate          # for a guest that has none, so a game started
                if old is not None:                 # again needs its own, with its own data segment)
                    old.end()
                self.guest.item_gate = itemgate.ItemGate(self.game)
        self._quick_dir, self._quick_look = None, (None, 0.0)  # (this game may be another copy's)
        self._scrolling.forget()  # (a DSCLOG of its own: told again)
        # (the figures' Dresser holds the last game's GameData, its picture store and a redraw
        # through the last DSCLOG header: made afresh for this game, at once)
        self._dresser, self._dresser_at = None, 0.0
        self._cfigure = None  # (creationfigure.CreationFigure, made at the first pass)
        self._forget_destroyed()
        self._poll_fails = 0
        self._dust = dust.Dust()
        self._rings = rings.Rings()
        # (the shadows and the see-through figures too: each writes only what differs from what it last wrote,
        # and that was the last DSCLOG's, so a new one's switches, left 0, were never set: no shadows and an
        # invisible member drawn solid after a restart in the same DOSBox, Codex's #1049. The sequel's ghosts
        # are made again in its own attach)
        self._shadows = shadows.Shadows()
        self._ghosts = ghost.Ghosts()
        self._panel.reattached()  # (the combat log's: what it last wrote was the last DSCLOG's)
        self._squares = squares.Squares()
        self._area_palette = areapalette.AreaPalette(self._region_palette)
        self._night = nighttint.NightTint(floor_map=self._region_map, area_palette=self._area_palette)
        self.night_vision = nightvision.NightVision()
        self._keys.forget()
        self._move_back = moveback.MoveBack()
        self._strong = enemyspells.Switch(self.CASTS)
        self.deaths.clear()
        self._raise_dead = None
        self._deaths_due, self._deaths_new = [], []
        self._usable = usable.Usable()
        self._covered = covered.Covered()
        self._click_near = clicknear.ClickNear()
        self._foe_ways = foeways.FoeWays()  # (the squares beside a foe nobody can get to: foeways.py)
        self._hover = hover.Hover()
        self._paused = hover.Paused()
        self._aoo_count = aoo.Count()
        self._foes = []
        self._labels.attached()
        self._big = cahulaks.Big()
        self._large = sizes.Large()
        self.species.forget()
        self.proficient.start()
        self.two_heads = twoheads.TwoHeads()
        self._casts = areacasts.Table(self.CASTS)
        self._shape = shapeshift.Shape(self.CASTS == "wotr")
        self._targeting.forget()
        # (a game restarted in the same DOSBox has a new DSCLOG at the same header: its lock table
        # written anew, and its T and S counts taken afresh as the start, audit 2026-11-11)
        self._locks_written = self._loot_seen = self._sell_seen = None
        self._arena_count = None
        self.tracker = PartyTracker(self.game, lambda index: self._hp.get(index))
        self.defilers = defilerscrolls.DefilerScrolls()
        self.champions = champions.Gear()
        self.people = people.People()
        self.celgor = celgor.Show()
        self.walkers.forget()
        self.kurzak_door.forget()
        heapcheck.WATCH = heapcheck.Watch()  # (a new game, a new session's lowest)
        self.text = TextBuffer(self.guest.read, hdr)
        self.set_record_everything(self.record_everything)
        self.set_monster_info(self.monster_info)
        self.set_rules(self.rules)
        self.set_pickpockets()
        self._look_seq = struct.unpack("<H", self.guest.read(hdr + TSR_LOOK_SEQ, 2))[0]
        self._swap_seq = struct.unpack("<H", self.guest.read(hdr + TSR_SWAP_SEQ, 2))[0]
        self.last_seq = struct.unpack("<H", self.guest.read(hdr + TSR_SEQ, 2))[0]
        self._effects = None
        self._initiative_fight = None
        self.round_order = []  # (the round the last game was in: not this one's, round_status)
        self._forget_partial_rolls()
        icons.COPY_OPEN = False  # (a game started anew: its copy not open until DSCLOG says so)
        return "Dice log attached."

    def _forget_partial_rolls(self) -> None:
        """Drop partial dice, saves and initiative when attaching or losing entries from the ring."""
        self._held_cure = self._held_force = self._cure_due = None
        self._dice.clear()
        self._dice_at.clear()
        self._save_rolls.clear()
        self._static_rolls.clear()
        self._defence_rolls.clear()
        self._initiative.clear()
        self._initiative_roll = None
        # (the first of a break check's two rolls and of a hit die's two: a second whose own first was
        # lost, or is another game's, is not its pair)
        self._break_first = None
        self._hp_first = None
        self._second_head = None  # (nor is a swing turned to a second foe the next hit's)
        self._replies_sum = None  # (another game's answers, or some never seen)

    def set_record_everything(self, record_everything: bool) -> None:
        """Record every rand() call, or (the default) only the ones shaped like rolls."""
        self.record_everything = record_everything
        if self.tsr_hdr is not None:
            filters = () if record_everything else FILTERS
            packed = b"".join(bytes([len(f)]) + f.ljust(8, b"\0") for f in filters)
            self.guest.write(self.tsr_hdr + TSR_NFILT, struct.pack("<H", len(filters)) + packed)

    def set_pickpockets(self) -> None:
        """A thief's Pick Pockets button on the USE screen (always: its switch went after 2.18), and
        items used on the map asked about (the cooked vulture)."""
        if self.tsr_hdr is not None:
            self.guest.write(self.tsr_hdr + TSR_PICK_ON, struct.pack("<H", USE_ASK | PICK_BUTTON))

    def load_picked(self, entries, known: bool = True) -> None:
        """The pockets tried, as remembered (settings.json): "key@game time" (or a bare key, from
        an earlier version: forgotten the first time a game is loaded). KNOWN false: the saved list
        couldn't be read (settings.json held elsewhere): nothing is saved until save_learned has
        read it and merged this session's tries in."""
        self._picked_known, self._picked_saved = known, list(entries)
        self.picked, self.picked_at = set(), {}
        for entry in entries:
            key, at, when = entry.rpartition("@")
            if not (at and when.isdigit()):
                key, when = entry, ""
            self.picked.add(key)
            self.picked_at[key] = int(when) if when else None

    def _merge_picked(self, entries) -> None:
        """The saved list (read late: settings.json was held at the start) joined with this
        session's tries, which win for a key in both; then marked known. Saved keys tried later
        than the game's clock are forgotten as _forget_undone_picks would have."""
        session, session_at = self.picked, self.picked_at
        self.load_picked(entries)
        now = self._clock
        for key in list(self.picked):
            if now is not None and self.picked_at.get(key) is not None and self.picked_at[key] > now:
                self.picked.discard(key)
                self.picked_at.pop(key, None)
        self.picked |= session
        self.picked_at.update(session_at)
        self._picked_changed = True

    def take_picked(self) -> Optional[List[str]]:
        """All the pockets tried, for the caller to remember in place of what it had (settings.json),
        when they have changed since the last call; else None (and None while the saved list is
        not known: kept for later)."""
        if not self._picked_changed or not self._picked_known:
            return None
        self._picked_changed = False
        return sorted(key if self.picked_at.get(key) is None else f"{key}@{self.picked_at[key]}"
                      for key in self.picked)

    def _remember_pick(self, key: str) -> None:
        self.picked.add(key)
        try:
            self.picked_at[key] = self.game.game_time()
        except (struct.error, IndexError, ValueError):
            self.picked_at[key] = None
        self._picked_changed = True

    def _forget_undone_picks(self) -> None:
        """Pockets tried later than the game's clock are forgotten (the person can be tried
        again): those since a save, when the save is loaded; another game's, in a new game."""
        try:
            now = self.game.game_time()
        except (struct.error, IndexError, ValueError):
            return
        if not now or now <= 0:  # (no game, or the menus)
            return
        went_back = self._clock is not None and now < self._clock
        if went_back:
            self.defilers.reset()  # (a save loaded: its fights rolled for again)
            self.champions.reset()  # (and its champions equipped again)
            self.people.reset()  # (and its people)
            self.celgor.reset()
            self._mended_in = None  # (a save loaded: its scrolls looked at again)
            self._party_done.clear()  # (a new game: the game's own party made ready again; each step checks itself)
        # A try later than the game's clock is not this game's: one undone by loading an earlier
        # save, or another game's (a new game started with the same party, the Loader started
        # after it: seen the first time the clock is read)
        undone = [k for k in self.picked
                  if (self.picked_at.get(k) is None and went_back)
                  or (self.picked_at.get(k) is not None and self.picked_at[k] > now)]
        for key in undone:
            self.picked.discard(key)
            self.picked_at.pop(key, None)
        self._picked_changed = self._picked_changed or bool(undone)
        self._clock = now

    def _write_pick_text(self, text: str) -> None:
        self._write_pick_bytes(text.encode("cp437", "replace")[:PICK_SIZE - 1] + b"\0")

    def _write_pick_bytes(self, data: bytes) -> None:
        offset = struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_PICK_OFF, 2))[0]
        base = self.tsr_hdr - struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_HDR_OFF, 2))[0]
        self.guest.write(base + offset, data)

    def _write_xp(self, result: Optional["pickpocket.Attempt"]) -> None:
        """The XP that came with what was lifted (Kurzak's Short Sword), for DSCLOG to give with
        the game's own routine as it shows the text (and the quest's sound); none otherwise. With
        no XP, a thing or the coins lifted has the purse's sound (sounds.PICK_SOUND)."""
        who, xp = (result.xp_to, result.xp) if result is not None and result.xp_to is not None else (0xFFFF, 0)
        sound = sounds.PICK_SOUND if result is not None and result.lifted and who == 0xFFFF else 0xFFFF
        self.guest.write(self.tsr_hdr + TSR_PICK_SOUND, struct.pack("<H", sound))
        self.guest.write(self.tsr_hdr + TSR_XP_AMOUNT, struct.pack("<H", xp))
        self.guest.write(self.tsr_hdr + TSR_XP_WHO, struct.pack("<H", who))

    def _bright(self) -> Set[int]:
        """The map's things no thief can hide in shadows at: lit, or in magical darkness (pickpocket.attempt)."""
        return self.night_pass.lit | self.night_pass.dark

    def _answer_use(self) -> List[str]:
        """An item was used on something on the map, or a thief's Pick Pockets button chose someone
        (PICKED_BY): try their pockets with that thief's hand; and have DSCLOG show what came of
        it instead of the game's doing."""
        if self.tsr_hdr is None:
            return []
        seq = self.guest.read(self.tsr_hdr + TSR_USE_SEQ, 2)
        if seq == self.guest.read(self.tsr_hdr + TSR_USE_REPLY, 2):
            return []
        result, taken, cast = None, False, 0
        try:
            item, thing = struct.unpack("<HH", self.guest.read(self.tsr_hdr + TSR_USE_ITEM, 2) +
                                        self.guest.read(self.tsr_hdr + TSR_USE_WHO, 2))
            it = ring.Items(self.game)
            kind, index = it.thing(thing) if 0 <= thing < ring.THING_COUNT else (None, None)
            if shapeshift.SHAPE_BY <= item < spellarrows.ARROWS_BY or \
                    spellarrows.ARROWS_BY <= item < 0xFFFF and not self._fighting():
                # (the gate held, DOSBox paused, before anything is moved: then DSCLOG's answer
                # looked at again. One it gave up waiting for (PICK_WAIT, the game gone its own
                # way) is dropped, nothing moved and no pocket marked tried)
                itemgate.hold(self.game)
                if self.guest.read(self.tsr_hdr + TSR_USE_REPLY, 2) == seq:
                    return []
                it = ring.Items(self.game)  # (the lists read again, held: ring.held)
                kind, index = it.thing(thing) if 0 <= thing < ring.THING_COUNT else (None, None)
            if shapeshift.SHAPE_BY <= item < spellarrows.ARROWS_BY:
                result, taken = self._shape.ask(self.game, self.tsr_hdr, item & 0xFF, bool(thing))
                cast = shapeshift.CHANGE_SOUND if taken in (shapeshift.MADE, shapeshift.TURN_OVER) else 0
            elif spellarrows.ARROWS_BY <= item < PICKED_BY:
                taken = True
                if self._fighting():
                    result = pickpocket.Attempt(spellarrows.NOT_IN_A_FIGHT, [])
                else:
                    result = self._arrows.make(self.game, item & 0xFF, thing)
                    if result and not result.text:  # (made: the spell's own cast sound, as it is cast,
                        cast = spellarrows.cast_sound(self.game, thing)  # by DSCLOG with the answer)
            elif PICKED_BY <= item < 0xFFFF:
                taken = True
                if self._fighting():
                    result = pickpocket.Attempt(pickpocket.NOT_IN_A_FIGHT, [])
                elif kind == 2:
                    result = pickpocket.attempt(self.game, self.picked, who=index, thief=item & 0xFF, bright=self._bright())
                if result is None:
                    result = pickpocket.Attempt("There are no pockets to pick there.", [])
        except itemgate.ItemsBusy:
            return []  # (the game changing its item lists: answered in a later pass)
        except (struct.error, IndexError, ValueError):
            result, taken = None, False
        self._write_pick_text(result.text if result else "")
        self._write_xp(result)
        if 0 < cast <= 130:  # (the USE screen's button: the map's main loop, SOUND_REQ's, waits for it to close)
            self.guest.write(self.tsr_hdr + TSR_PICK_SOUND, struct.pack("<H", cast))
        self._mark_caught(result is not None and result.caught)
        self.guest.write(self.tsr_hdr + TSR_USE_TAKEN,
                         struct.pack("<H", PICK_CAUGHT if result is not None and result.caught else int(taken)))
        self.guest.write(self.tsr_hdr + TSR_USE_REPLY, seq)
        if not result:
            return []
        if result.key:
            self._remember_pick(result.key)
        if result.paid:
            self._remember_pick(result.paid)
        return result.log or [result.text]

    def _loot_pass(self, now: float) -> List[str]:
        """T or Shift+T with a container's window open (DSCLOG's LOOT_KEY): once the window is shut,
        what is in it into the party's backpacks (loot.py), with the purse's sound; the money got, or that
        something had no room, floats over the leader."""
        if self.tsr_hdr is None:
            return []
        seq, thing, mode = struct.unpack("<HHH", self.guest.read(self.tsr_hdr + loot.TSR_LOOT_SEQ, 6))
        if self._loot_seen is None or self._loot_seen[0] != self.tsr_hdr:
            self._loot_seen = (self.tsr_hdr, seq)  # (a new DSCLOG, or the first look: nothing asked yet)
            loot.release(self.game, self.tsr_hdr)  # (nothing pending: T counts again)
            return []
        if seq == self._loot_seen[1] or loot.window_open(self.game):
            return []
        try:
            lines, took, word = loot.take(self.game, thing, mode, self.itemwatch.looted)
        except itemgate.ItemsBusy:
            return []  # (the game changing its lists: in a later pass)
        except Exception:
            self._loot_seen = (self.tsr_hdr, seq)  # (once: not tried again on what is left, each pass)
            loot.release(self.game, self.tsr_hdr)
            raise
        self._loot_seen = (self.tsr_hdr, seq)
        loot.release(self.game, self.tsr_hdr)  # (DSCLOG holds a T meanwhile: one body at a time)
        if took:
            self.guest.write(self.tsr_hdr + TSR_SOUND_REQ, struct.pack("<H", sounds.PICK_SOUND))
        if word:
            self._float_over_leader(word, labels.CHARGE_INK, now, priority=1)
        return lines

    def _sell_box(self) -> int:
        """SELL_BOX's address (sell.box_at; the sequel's helper has its own)."""
        return sell.box_at(self.game, self.tsr_hdr)

    def _sell_pass(self) -> List[str]:
        """S on a shop's screen (DSCLOG's SELL_KEY): the shop's offer for the member's plain gear put in
        SELL_BOX for DSCLOG's SELL_ASK to show (sell.offer), and, once TAKE IT is clicked (SB_TAKE), the
        gear sold (sell.py) with the purse's sound and SB_DONE given, the shop still open."""
        if self.tsr_hdr is None:
            return []
        seq, member = struct.unpack("<HH", self.guest.read(self.tsr_hdr + sell.TSR_SELL_SEQ, 4))
        if self._sell_seen is None or self._sell_seen[0] != self.tsr_hdr:
            self._sell_seen = (self.tsr_hdr, seq)  # (an S of before the Loader came: not answered)
            self._sell_offered = None
            return []
        box = self._sell_box()
        if seq != self._sell_seen[1]:
            try:
                kind, text = sell.offer(self.game, member)
            except itemgate.ItemsBusy:
                return []
            except Exception:
                self._sell_seen = (self.tsr_hdr, seq)  # (once: not tried again each pass)
                raise
            if not sell.pending(self.game, self.tsr_hdr, seq, member):
                self._sell_seen = (self.tsr_hdr, seq)
                self._sell_offered = None
                return []
            sell.write_offer(self.game, box, seq, kind, text)
            self._sell_seen = (self.tsr_hdr, seq)
            self._sell_offered = (seq, member) if kind == sell.OFFER else None
            if kind == sell.OFFER or not 0 <= member < game.PARTY_SIZE:
                return []
            return [f"{self.game.creature_name(member)} has no plain gear in the backpack to sell."]
        if self._sell_offered is None or self._sell_offered[0] != seq:
            return []
        take, done = struct.unpack("<HH", self.guest.read(box + sell.SB_TAKE, 4))
        if take != seq or done == seq:
            return []
        if not sell.pending(self.game, self.tsr_hdr, seq, self._sell_offered[1]):
            self._sell_offered = None
            return []
        try:
            lines, paid = sell.sell(self.game, self._sell_offered[1])
        except itemgate.ItemsBusy:
            return []  # (DSCLOG waits a while for SB_DONE)
        except Exception:
            self._sell_offered = None  # (once: not sold again each pass)
            raise
        self._sell_offered = None
        if paid:  # (before SB_DONE: SELL_ASK plays it as it draws the shop again, the shop still open)
            self.guest.write(self.tsr_hdr + TSR_SOUND_REQ, struct.pack("<H", sounds.PICK_SOUND))
            self.itemwatch.sales_told()
        self.guest.write(box + sell.SB_DONE, struct.pack("<H", seq))
        return lines

    def _locks_pass(self) -> None:
        """DSCLOG's LOCK_BARRED: the locks each member failed at its thief level now (locks.py), with
        Thieves as in AD&D (always on)."""
        if self.tsr_hdr is None:
            return
        rows = locks.barred(self.game, self.picked, self.picked_at)
        data = (self.tsr_hdr, locks.table(rows))  # (a new DSCLOG, its table written anew)
        if data != self._locks_written:
            locks.write(self.game, self.tsr_hdr, data[1])
            self._locks_written = data

    def set_monster_info(self, on: bool) -> None:
        """Have the game's Look box (in a fight) say what hurts a monster, and then show all of it."""
        self.monster_info = on
        if self.tsr_hdr is not None:
            self.guest.write(self.tsr_hdr + TSR_LOOK_ON, struct.pack("<H", int(on)))

    def use_settings(self, settings: dict, picked_known: bool = True) -> None:
        """The Options tab's switches for the game, as saved (for the logs without a window): read
        strictly (an unreadable file isn't the defaults). PICKED_KNOWN false: SETTINGS isn't the
        saved file (it couldn't be read), so its pockets list isn't either (load_picked)."""
        self._settings = settings
        self.monster_info = bool(settings.get("monster_info", True))
        # (the switches gone from the Options tab, game.ALWAYS_ON: on whatever the settings say, so
        # nothing here for them)
        self.arena_ring = settings.get("new_items", True) is not False  # (with the new items)
        self.starting_gear = bool(settings.get("starting_gear", True))
        self.set_floating_text(floating_text(settings))
        if settings.get("journal", True) is False:  # (the Journal tab's switch)
            self.journal = None
        elif self.journal is None:
            self.journal = journal.Journal()
        self.combat_log_level = combat_log_level(settings)
        if settings.get("combat_log_size") in combatlog.SIZES:
            self._panel.resize(settings["combat_log_size"])
        self._panel.open = settings.get("combat_log_open") is not False  # (shown till L hides it)
        self.game_dir = settings.get("game_dir") or self.game_dir
        if self.game is not None:
            self.game.game_dir = self.game_dir
        self.vulture_on = settings.get("vulture", True) is not False  # (as launch.content, which puts Dinos's question in)
        self.kalzith_on = settings.get("kalzith", True) is not False  # (as launch.content: Celgor's show with Kalzith's switch)
        self.defiler_scrolls = settings.get("defiler_scrolls", True) is not False
        self.ring_mode = rings.mode(settings)
        self.hit_chance = settings.get("hit_chance", True) is not False
        self.night_tint = settings.get("night_tint", True) is not False  # (stealth.CLOCK with it)
        self.squares_shown = settings.get("squares_shown", SQUARES_SHOWN) is True
        self.move_back = settings.get("move_back", True) is not False
        self.strong_spells = enemyspells.chosen(settings)
        self.deaths.on = deathrules.chosen(settings)
        self.quicksave.keys = settings.get("quick_save", True) is not False
        self.quicksave.auto = settings.get("autosave", True) is not False
        self.hit_hover = settings.get("hit_hover", True) is not False
        self.species.on = speciesenemy.on(settings)
        self.proficient.on = proficiencies.on(settings)
        self.aoo_count = settings.get("aoo_count", True) is not False
        self.load_picked(settings.get("pickpocketed", []), known=picked_known)
        self.rules = game.rules_from_settings(settings)

    area_test = None  # (the area editor's "Test from here", areatest.Test: cmd_play sets it)

    def follow_switches(self, now: Optional[float] = None) -> bool:
        """With no Loader window (the dice log on its own, or the game started without one):
        settings.json looked at once a second, and when it has changed (by hand, say), its quick
        save and autosave switches taken at once, as the Options tab's are, with no restart.
        True if they were read again."""
        from . import launch
        now = time.monotonic() if now is None else now
        if now - self._switches_at < 1.0:
            return False
        self._switches_at = now
        try:
            stamp = os.stat(launch.SETTINGS).st_mtime_ns
        except OSError:
            return False
        if self._switches_stamp is None or stamp == self._switches_stamp:
            self._switches_stamp = stamp  # (the first look: as use_settings read them)
            return False
        settings = launch.load_settings()  # (one that can't be read now: {}, the switches kept)
        try:  # (after the read: an older file is upgraded, saved again, as it is read)
            self._switches_stamp = os.stat(launch.SETTINGS).st_mtime_ns
        except OSError:
            self._switches_stamp = stamp
        if not settings:
            return False
        self.quicksave.keys = settings.get("quick_save", True) is not False
        self.quicksave.auto = settings.get("autosave", True) is not False
        return True

    def set_rules(self, rules: int) -> None:
        """Turn the rule changes on or off (game.RULE_*). DSCLOG makes most of them; the spell
        save is the game's own table, written here."""
        self.rules = rules
        game.RULES_IN_FORCE = rules
        game.BELT_IN_FORCE = True  # (a worn belt's bonus: the Stealth gear switch's, gone after 2.18)
        if self.game is not None:
            self.game.rules = rules
            self.game.belt = True
        if self.tsr_hdr is not None:
            self.guest.write(self.tsr_hdr + TSR_RULES, struct.pack("<H", rules & 0xFFFF))
            self.guest.write(self.tsr_hdr + TSR_RULES_HI, struct.pack("<H", rules >> 16 & 0xFFFF))
            skills = SKILLS_STEALTH | SKILLS_BELT | SKILLS_ELVEN  # (the hiding rule's cloak and boots; the belt's own: always)
            self.guest.write(self.tsr_hdr + TSR_SKILLS_ON, struct.pack("<H", skills))
            table = self.game.ds * 16 + game.SAVE_KINDS if self.game is not None else None
            # (only over the game's own table: kind 5 is petrification/polymorph or, so far, the spell save)
            if table is not None and struct.unpack("<5H", self.guest.read(table, 10)) == game.KIND_TO_SAVE[:5] \
                    and struct.unpack("<H", self.guest.read(table + 2 * game.SPELL_KIND, 2))[0] in (3, 5):
                save = game.kind_to_save(game.SPELL_KIND)
                self.guest.write(table + 2 * game.SPELL_KIND, struct.pack("<H", save))
            if self.game is not None:
                self.game.set_dodge(True)  # (RULE_NO_DOUBLE, always on)

    def _swings(self, attacker: int, target: int) -> List["hitchance.Swing"]:
        """What combatant ATTACKER needs to hit combatant TARGET (hitchance.predict), with the
        switch for it on: the rules as they are, the attacker hidden in shadows or not (DSCLOG's
        STEALTH), and what the game's AC for the target was above the Loader's count of it when
        it was last attacked (ac_gap: DSCLOG's part, a kit's and such)."""
        return self._predict(attacker, target) if self.hit_chance else []

    def _predict(self, attacker: int, target: int) -> List["hitchance.Swing"]:
        """_swings, whatever its switch (the pointer's label has its own: hit_hover)."""
        if self.tsr_hdr is None:
            return []
        try:
            if targeting.is_barred(self.game, attacker):
                return []  # (No Attack: no chance to tell, issue 1966)
            hidden = struct.unpack("<H", self.guest.read(self.tsr_hdr + stealth.TSR_STEALTH, 2))[0] >> attacker & 1 \
                if attacker < game.PARTY_SIZE else 0
            index = self.game.combatant_creature(target)
            gap = self.ac_gap.get(index, 0) if index is not None and self.monster_ac(index) is not None else 0
            return hitchance.predict(self.game, attacker, target, bool(hidden), gap, self.pierced.get(target, 0),
                                     bool(self.game.rules & game.RULE_WEAPON_TRAITS),
                                     (attacker in self.night_pass.dark, target in self.night_pass.dark),
                                     (self._night_hit(self.game.combatant_creature(attacker), attacker, target)
                                      or ("", 0))[1],
                                     (self._enemy_hit(self.game.combatant_creature(attacker), target) or ("", 0))[1])
        except (struct.error, IndexError, ValueError):
            return []

    def _shoots(self, attacker: int, target: int) -> bool:
        """ATTACKER's missile weapon reaches TARGET, for the reason a blow did nothing (targeting.silent): asked of
        _predict, so it is known with the chance to hit switched off too."""
        return any(swing.missile for swing in self._predict(attacker, target))

    def _chance_brief(self, now: float) -> str:
        """For the panel's header: what whoever's turn it is needs to hit the enemy chosen with Tab
        (hitchance.brief), worked out afresh every CHANCE_EVERY seconds while one is chosen."""
        chosen = self._targeting.chosen
        try:
            turn = self.game.whose_turn()
        except (struct.error, IndexError, ValueError):
            return ""
        if chosen is None or turn is None or turn >= game.PARTY_SIZE or not self.hit_chance \
                or not targeting.strikes(self.game, chosen):  # (a spell being aimed, the eye: no weapon's chance)
            return ""
        key, at, text = self._chance_seen
        if key != (turn, chosen) or not 0 <= now - at < CHANCE_EVERY:
            text = hitchance.brief(self._swings(turn, chosen))
            self._chance_seen = ((turn, chosen), now, text)
        return text

    def monster_ac(self, index: int) -> Optional[int]:
        """The AC the game last computed for creature INDEX, if it was this creature's: a fight
        soon after another (no gap in the game's time to tell them apart) hands the earlier
        one's creature records to new monsters."""
        if index not in self.last_ac or self._ac_whose.get(index) != self.game.creature_name(index):
            return None
        return self.last_ac[index]

    def _answer_look(self) -> List[str]:
        """DSCLOG asks about a creature the player looks at in a fight: give the Look box its
        short lines and the whole description, and log it."""
        if self.tsr_hdr is None:
            return []
        seq = struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_LOOK_SEQ, 2))[0]
        if seq == self._look_seq:
            return []
        self._look_seq = seq
        who = struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_LOOK_WHO, 2))[0]
        short: List[str] = []
        full: List[str] = []
        index = self.game.combatant_creature(who)
        if index is not None and index >= game.PARTY_SIZE:
            try:
                tables = monsters.MonsterTables(self.guest.read, self.game.load_seg)
                short, full = monsters.monster_lines(self.game, tables, index, self.monster_ac(index),
                                                     resistance_rules.against(self.game, who)[0])
            except (struct.error, IndexError, ValueError):
                short, full = [], []
        base = self.tsr_hdr - struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_HDR_OFF, 2))[0]
        text = "|".join(short).encode("cp437", "replace")[:LOOK_SIZE - 1]
        # the window only when there's more to say than the box's HP, AC and THAC0
        whole = " ".join(full).replace("%", " pct").encode("cp437", "replace")[:LOOK_FULL_SIZE - 1] \
            if len(full) > 1 else b""
        if whole:
            shown = whole.decode("cp437")  # not dialogue
            if shown not in self._own_text:
                self._own_text.append(shown)
        self.guest.write(base + struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_LOOK_OFF, 2))[0], text + b"\0")
        tail = struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_TAIL_SEG, 2))[0] * 16  # (LOOK_FULL: the tail's)
        self.guest.write(tail + struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_LOOK_FULL_OFF, 2))[0],
                         whole + b"\0")
        self.guest.write(self.tsr_hdr + TSR_LOOK_REPLY, struct.pack("<H", seq))
        return [f"Look: {full[0]}"] + [f"    {line}" for line in full[1:]] if full else []

    def slots_lines(self, member: int) -> str:
        """A party member's spell slots for the game's USE screen, "|" between lines, each line
        keyed by its first character (SLOT_KEY | the list << 4 | the spell level, level 0 the
        heading): for each kind of spells, a heading then a line for each spell level,
        "SPELLS LEFT", "PRI /5". DSCLOG shows the heading and the line of the list and level
        the screen is on, with the casts left before the "/": the game's own count as it draws
        (the screen paints the line once, 10 ms after a cast, before this text could follow). A multiclass preserver in armour has "NO SPELLS IN ARMOUR" for its
        wizard spells."""
        lines = []
        for kind, levels in self.game.spell_slots(member):
            key = SLOT_KEY | SLOT_LIST.get(kind, 0) << 4
            name = SLOT_KINDS.get(kind, kind[:3].upper())
            armour = kind == "Wizard" and self.game.no_spells(member)
            lines.append(chr(key) + ("NO SPELLS IN ARMOR" if armour else "SPELLS LEFT"))
            lines += [chr(key | level) + f"{name} /{most}" for level, _, most in levels]
        return "|".join(lines)

    def _slots_at(self) -> int:
        """Where DSCLOG's copy of the spell slots is (its header's +148, in its segment)."""
        base = self.tsr_hdr - struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_HDR_OFF, 2))[0]
        return base + struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_SLOTS_OFF, 2))[0]

    def _write_slots(self) -> None:
        """Keep DSCLOG's copy of the party's spell slots current."""
        if self.tsr_hdr is None:
            return
        data = b""
        for member in range(game.PARTY_SIZE):
            try:
                text = self.slots_lines(member)
            except (struct.error, IndexError, ValueError):
                text = ""
            data += text.encode("latin-1", "replace")[:SLOTS_SIZE - 1].ljust(SLOTS_SIZE, b"\0")
        if data != self._slots_written:
            self.guest.write(self._slots_at(), data)
            self._slots_written = data

    def stats_head(self, member: int) -> bytes:
        """A STATS entry's first STATS_HEAD bytes (DSCLOG's layout, all DSCLOG2's entry has): +0 1 in use,
        +1 the character's base THAC0 (the creature's: its classes' best, before any weapon; each weapon's
        is on its line), +2 the five saves as the d20 needed now, +8 the items of the
        weapons ready and +14 the THAC0 with each, +17 1 a thief (STATS_RANGER a ranger) and +18 the six
        skills the inventory panel shows, as they stand. All zeros for an empty slot."""
        g = self.game
        rec = g.creature(member)
        if len(rec) < game.CREATURE_SIZE or not rec[game.CREATURE_NAME]:
            return bytes(STATS_HEAD)
        saves, hits = g.saves_now(member), g.weapon_hits(member)
        if len(saves) != 5 or not hits:
            return bytes(STATS_HEAD)
        clamp = lambda n: max(-99, min(99, n))
        weapons = [h for h in hits if h.item >= 0][:3]
        base = struct.unpack("b", rec[game.CREATURE_THAC0:game.CREATURE_THAC0 + 1])[0]  # (the character's own: the
        out = struct.pack("<Bb5Bx", 1, clamp(base), *(s.needs for s in saves))  # weapons' are on their lines, the user's)
        out += struct.pack("<3H", *([h.item for h in weapons] + [game.NO_ITEM] * (3 - len(weapons))))
        out += struct.pack("<3b", *([clamp(h.thac0) for h in weapons] + [0] * (3 - len(weapons))))
        thief = g.thief_skills_now(member, game.PANEL_SKILLS)
        ranger = g.ranger_skills_now(member) if not thief else []
        if len(thief) == 6:
            out += struct.pack("<B6B", 1, *(n for _, n in thief))
        elif len(ranger) == 2:  # move silently and hide in shadows, in a thief's places
            out += struct.pack("<B6B", STATS_RANGER, 0, 0, 0, *(min(n, 255) for _, n in ranger), 0)
        elif g.class_asleep(member, game.THIEF):  # (the helpers show the skills of anyone with the class: 0 while it rests)
            out += struct.pack("<B6B", 1, *bytes(6))
        else:
            out += bytes(7)
        return out

    def stats_entry(self, member: int) -> bytes:
        """A party member's STATS entry for DSCLOG: the base THAC0, the five saves as
        the d20 needed now, THAC0 with each weapon ready, a thief's skills as they stand (stats_head:
        DSCLOG2's whole entry), the level Enlarge counts at on them (the Effects screen's ENLARGED
        (+90% DAMAGE), or DICE), and the AC Barkskin, Flesh Armor and Magical Vestments give (BARKSKIN
        (AC 4); -128 without), and their age with the rule (the inventory panel's AGE: 23), its
        category and the next's age (which DSCLOG doesn't read now: kept for the layout)."""
        g = self.game
        head = self.stats_head(member)
        if not head[0]:
            return bytes(STATS_SIZE)
        out = head
        out += bytes([min(g.enlarge_level(member), 255)])  # (DSCLOG prints the byte and a 0)
        armour = g.armour_spells_ac(member)
        out += struct.pack("<3b", *(max(-127, min(127, armour[e])) if e in armour else -128
                                    for e in (game.EFFECT_BARKSKIN, game.EFFECT_FLESH_ARMOR, game.EFFECT_VESTMENTS)))
        age = aging.age_of(g.sheet(member))
        if age is None:
            out += bytes(6)
        else:
            race = g.sheet(member)[game.SHEET_RACE]
            nxt = aging.next_category(race, age) or (0, 0)
            out += struct.pack("<HBBH", age, aging.category(race, age), *nxt)
        return out.ljust(STATS_SIZE, b"\0")

    def read_languages(self, member: int) -> int:
        """A party member's chance to read languages as it stands (0 without thief levels): a
        Shinobi reads a scroll with it (DSCLOG's SHINOBI_READ)."""
        try:
            skills = self.game.thief_skills_now(member, (game.READ_LANGUAGES,))
        except (struct.error, IndexError, ValueError):
            return 0
        return max(0, min(100, skills[0][1])) if skills else 0

    def _answer_stats(self) -> bool:
        """A game screen is about to show THAC0 and the saves: bring them up to date first (the
        game waits for this, so an item just put on counts). False while no game is attached
        (nothing to look at: the stats thread then takes its idle step)."""
        if not self._stats_lock.acquire(blocking=False):  # (the main loop is writing them: look again at the next step)
            return True
        try:
            if self.tsr_hdr is None or self.rand_addr is None:
                return False
            now = time.monotonic()
            if now - getattr(self, "_beat_at", 0.0) >= BEAT_STEP:  # (the heartbeat: GEAR_HOLD, _beat)
                self._beat_at = now
                if self._same_game():  # (not through the header of a game since restarted)
                    self._beat()
            self._watch_reply()
            self._stand_still()
            req = self.guest.read(self.tsr_hdr + TSR_STATS_REQ, 2)
            if req != self.guest.read(self.tsr_hdr + TSR_STATS_REPLY, 2) and self._same_game():
                self._write_stats_now()
                self.guest.write(self.tsr_hdr + TSR_STATS_REPLY, req)
            return True
        finally:
            self._stats_lock.release()

    def answer_stats_in_background(self) -> None:
        """Answer DSCLOG's requests for fresh STATS from a thread of their own, within a
        millisecond or two: the game stands still while it waits (STATS_SYNC: each time an item is
        picked up or put down on the inventory screen), and a wait for the main loop's next pass
        (20-40 ms, more with the Ledger's window) held the pointer still, then made it jump."""
        if self._stats_thread is not None:
            return
        _fine_timer()
        def run() -> None:
            step = STATS_ANSWER_STEP
            while not self._stats_stop.wait(step):
                gate = getattr(self.guest, "item_gate", None)
                if getattr(gate, "still", False) is True:  # (the game held for the main loop's item writes:
                    step = STATS_ANSWER_STEP                 #   it asks nothing meanwhile, and a look each
                    continue                                 #   ms only slowed those writes, on Windows most)
                try:  # (unattached: the idle step, not a look every millisecond)
                    step = STATS_ANSWER_STEP if self._answer_stats() else STATS_ANSWER_IDLE
                except Exception:  # (DOSBox gone or restarting: the main loop attaches again)
                    step = STATS_ANSWER_IDLE
        self._stats_thread = threading.Thread(target=run, name="stats", daemon=True)
        self._stats_thread.start()

    def _write_stats(self) -> None:
        """Keep DSCLOG's copy of the party's THAC0 and saves current, and say it is."""
        with self._stats_lock:
            self._write_stats_now()
            from . import widesheet
            widesheet.publish(self)

    def _write_stats_now(self) -> None:
        if self.tsr_hdr is None:
            return
        offset = struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_STATS_OFF, 2))[0]
        if not offset:
            return
        table = self.tsr_hdr - struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_HDR_OFF, 2))[0] + offset
        data = b""
        for member in range(game.PARTY_SIZE):
            try:
                data += self.stats_entry(member)
            except (struct.error, IndexError, ValueError):
                data += bytes(STATS_SIZE)
        if data != self._stats_written:
            self.guest.write(table, data)
            self._stats_written = data
        self.guest.write(self.tsr_hdr + TSR_READ_LANG, bytes(self.read_languages(member) for member in range(game.PARTY_SIZE)))
        self.guest.write(self.tsr_hdr + TSR_STATS_STAMP, self.guest.read(BIOS_TIMER, 2))

    def _not_ours(self, entries: List[DialogueEntry]) -> List[DialogueEntry]:
        """Dialogue without the turn summaries the log itself had the game show (and their
        "Continue")."""
        out = []
        for entry in entries:
            said = " ".join(entry.text.split())  # DSCLOG keeps the first 400 characters of a text
            own = next((t for t in self._own_text if said and " ".join(t.split()).startswith(said)), None)
            if own is not None:
                self._own_text.remove(own)
                self._skip_choice = True
            elif entry.chosen and self._skip_choice:
                self._skip_choice = False
            else:
                out.append(entry)
        return out

    @property
    def night_tint(self) -> bool:
        """The Options tab's Day and night: the map's colours following the hour, and the hour's rules."""
        return self._night_tint

    @night_tint.setter
    def night_tint(self, on: bool) -> None:
        # (the hiding rule's clock goes with it at once, not from the next start: stealth.sunlit)
        self._night_tint = on
        stealth.CLOCK = on

    @property
    def attached(self) -> bool:
        return self.rand_addr is not None

    @property
    def load_seg(self) -> int:
        return (self.rand_addr - RAND_IP) // 16

    @property
    def night_pass(self) -> "nighttint.NightTint":
        """The night tint's pass that knows who stands in a light (RavDiceLog's: the sequel's own)."""
        return self._night

    def header_holds(self, end: int) -> bool:
        """Whether the helper's header reaches END, so the bytes below it are the header's to write: DSCLOG's
        fields are all in the header it has always had. (DSCLOG2's grew: RavDiceLog.header_holds.)"""
        return self.tsr_hdr is not None

    def still_patched(self) -> bool:
        """False when the game has quit or been replaced by an unpatched one, when DSCLOG's header
        is gone from its place, or when its ring has read wrong for POLL_FAILS passes in a row
        (the callers then attach again, which finds the header afresh)."""
        return self._same_game() and self._poll_fails < POLL_FAILS

    def _same_game(self) -> bool:
        """The game and DSCLOG attached to still there, where they were (still_patched less the
        ring's reads): looked at before every pass and every write of the stats thread, so that
        after the game restarts inside the same DOSBox nothing is written through the old data
        segment or header before the callers' own check (every couple of seconds) attaches again."""
        if self.rand_addr is None or self.tsr_hdr is None or self.game is None:
            return False
        sig = self.guest.read(self.game.ds * 16 + game.BORLAND_SIG_OFFSET, len(game.BORLAND_SIG))
        return sig == game.BORLAND_SIG and self.guest.read(self.rand_addr, 2) == RAND_PATCHED \
            and self.guest.read(self.tsr_hdr, len(HDR_SIG)) == HDR_SIG

    def detach(self) -> None:
        self.rand_addr = None
        self.quest_state = None  # (the next game's flags are read afresh)
        if self.journal is not None:  # (the game gone or started again: its numbers looked at afresh)
            self.journal.flush()
            self.journal.reset()
            self._journal_at = None

    def close(self, *, stats_timeout: Optional[float] = 0.2) -> None:
        """Stop the stats thread and remove the mouse hook. Pass None to wait for the thread to exit."""
        self._stats_stop.set()
        if self._stats_thread is not None and self._stats_thread.ident is not None:
            self._stats_thread.join(stats_timeout)
        if self._wheel is not None:
            self._wheel.stop()
            self._wheel = None
        if self.journal is not None:
            self.journal.close()

    # ---- reading ----------------------------------------------------------------

    def _ring_header(self) -> Tuple[int, int, int, int, int]:
        """DSCLOG's ring as its header has it: (seq, the slot being written next, entries, entry
        size, the ring's offset). DiceLogError for a header gone or reading wrong (DSCLOG's memory
        reused by a game started again, a short read): the pass reads no rolls, last_seq stays."""
        head = self.guest.read(self.tsr_hdr, 24)
        if len(head) < 24 or head[:len(HDR_SIG)] != HDR_SIG:
            raise DiceLogError("DSCLOG's header is no longer where it was")
        seq, widx, nent, esize, ring_off = struct.unpack_from("<5H", head, 8)
        if not 0 < nent <= RING_MOST or esize < Entry.SIZE or widx >= nent:
            raise DiceLogError(f"DSCLOG's ring header reads wrong ({nent} entries of {esize} bytes, slot {widx})")
        return seq, widx, nent, esize, ring_off

    def poll(self) -> List[Entry]:
        """Entries written since the last poll, oldest first. Raises DiceLogError for a header or
        ring that reads wrong (nothing taken: the next poll tries again)."""
        seq, widx, nent, esize, ring_off = self._ring_header()
        new = (seq - self.last_seq) & 0xFFFF
        if not new:
            return []
        ring_seg = struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_RING_SEG, 2))[0]
        ring_base = ring_seg * 16 + ring_off  # (the ring: a segment of its own, past the image)
        ring = self.guest.read(ring_base, nent * esize)
        if len(ring) != nent * esize:
            raise DiceLogError(f"DSCLOG's ring read short ({len(ring)} of {nent * esize} bytes)")
        # the slots DSCLOG was writing as the ring was read: from the slot it was to write next as
        # the header was read to the one it is to write next now. None of them is taken, whatever
        # seq it shows: one read with its old seq may have had its body written over while the
        # read went on (ReadProcessMemory isn't atomic against DOSBox), and its old entry is lost
        # either way (counted as missed). The one exception is the header's own entry, published
        # in the slot before the slot number moved on (slot WIDX holding the header's seq); where
        # that seq is 0xFFFF, which is also the marker of a slot being written, it is the entry
        # only if the slot before it isn't marked too (it then holds 0xFFFE)
        widx_now = self._ring_header()[1]
        busy = {(widx + k) % nent for k in range((widx_now - widx) % nent + 1)}
        seqs = [struct.unpack_from("<H", ring, i * esize)[0] for i in range(nent)]
        entries = {}
        for i in range(nent):
            if i in busy and not (i == widx and seqs[i] == seq and (
                    seq != WRITING or (nent > 1 and seqs[(i - 1) % nent] != WRITING))):
                continue
            if 0 < (seqs[i] - self.last_seq) & 0xFFFF <= new:
                entries[seqs[i]] = Entry.parse(ring[i * esize:(i + 1) * esize])
        self.missed += new - len(entries)
        self.last_seq = seq
        return [entries[s] for s in sorted(entries, key=lambda s: (s - seq - 1) & 0xFFFF)]

    def _kit_tick(self, now: float) -> None:
        """Once a second: DSCLOG's KIT_OUTDOORS, the party members under the open sky (a Military
        Scout's skills, a Spirit Caller's casting, a fire priest's) and the day and the night's bits
        (daynight.header_bits), whatever the rules; with the kits, the dances ended with the fight."""
        if self.game is None or self.tsr_hdr is None or now < self._kit_check:
            return
        self._kit_check = now + 1.0
        try:
            bits = sum(1 << m for m in range(game.PARTY_SIZE) if self.game.outdoors(m))
            bits |= daynight.header_bits(self.game, bits)
            self.day_night = bits
            self.guest.write(self.tsr_hdr + TSR_KIT_OUTDOORS, bytes((bits,)))
            if self.fire_suns_at is not None:  # (DSCLOG's: DSCLOG2 works it out itself)
                fire = daynight.fire_bits(self.game, bits, game.PARTY_SIZE) | (FESTIVAL_DAY if self.festival_on else 0)
                self.guest.write(self.tsr_hdr + self.fire_suns_at, bytes((fire,)))
            if not self.game.rules & game.RULE_KITS:
                return
            if self.game.in_combat():
                self._out_of_fight, self._fight_seen = None, True
            else:
                # the dances and Wild Fighting end with the fight, whatever came of them, and the
                # next fight's first round rolls them again: once the game's fight flag, seen up
                # in the fight, has been down FIGHT_OVER, or the game's clock has run FIGHT_GAP
                # past the last round, or gone back (a game loaded)
                if self._out_of_fight is None:
                    self._out_of_fight = now
                over = self._fight_seen and now - self._out_of_fight >= FIGHT_OVER
                now_game = self.game.game_time()
                if now_game is not None and self._round_time is not None \
                        and (now_game - self._round_time > FIGHT_GAP or now_game < self._round_time):
                    over = True
                if over and not self._kits_due:
                    self._dances.stop(self.game, self.tsr_hdr)
                    self._wild.stop(self.game, self.tsr_hdr)
                    self._kits_due, self._fight_seen = True, False
        except (struct.error, IndexError, ValueError):
            pass

    def _night_vision_pass(self, now: float) -> List[str]:
        """Who of the party sees in the dark, for the night pass to mark (nightvision.py), and the rolls' lines."""
        if self.game is None or self.tsr_hdr is None:
            return []
        said = self.night_vision.update(self.game, self.day_night, now)
        self.night_pass.eyes = self.night_vision.eyes
        return said

    def _proficiency_pass(self, now: float, loading: bool) -> List[str]:
        """The proficiencies classes learn: the next fight's rolls, this one's lines (proficiencies.py)."""
        if self.game is None or self.tsr_hdr is None:
            return []
        self.proficient.species = self.species.on
        allow = getattr(self.guest, "allow", lambda ranges: None)
        said = self.proficient.update(self.game, self.tsr_hdr, self._game_read_at, now, loading, allow)
        self.two_heads.fight(self.proficient.fights)
        if now >= self._heads_at or now < self._heads_at - 1:
            self._heads_at = now + proficiencies.LOOK_EVERY
            self.two_heads.update(self.game, self.tsr_hdr, allow)
        return said

    def _proficiency_sync(self, entries: Sequence[Entry]) -> List[str]:
        """A fight begun since the last pass is the proficiencies' before its attacks are told."""
        if self.game is None or not entries:
            return []
        said = self.proficient.sync(self.game, getattr(self.guest, "allow", lambda ranges: None))
        self.two_heads.fight(self.proficient.fights)
        return said

    _heads_at = 0.0  # (when twoheads.py's tables are looked over next)

    def _prof_round(self) -> Optional[int]:
        """The fight's round for the proficiencies: the log's, or the helper's with none shown yet."""
        return self.round_number or self.proficient.number

    @staticmethod
    def _bow_shot(item: Optional[int], item_type: Optional[int], mode: Optional[int]) -> bool:
        return mode is not None and mode > 1 and item != -1 and item_type is not None \
            and specialize.kind_of(item_type) == kits.BOW

    def _kit_attack(self, attacker: Optional[int], item_type: Optional[int], mode: Optional[int],
                    target: Optional[int] = None) -> Tuple[str, int, int]:
        """(the kits' names, to hit, damage) the attacker's kits add to a weapon attack, as DSCLOG's
        KIT_TO_HIT, KIT_ATTACK_DAMAGE and KIT_EXTRA: a Ravager's, a Brute's, a Ghetto Fighter's (in
        melee), an Arena Champion's; a Battle Dancer's dance, a Wilderness Avenger's; and Wild Fighting, a Wild Fury's or Gerakis's (WILD_*)."""
        g = self.game
        if attacker in self._shape.live:  # (a druid's beast: the numbers written with it)
            blows = self._shape.blows(g, attacker)
            return blows.name if blows.to_hit or blows.damage else "", blows.to_hit, blows.damage
        names, to_hit, damage = [], 0, 0
        melee = mode is not None and mode <= 1
        kind = specialize.kind_of(item_type) if item_type is not None else None
        for kid in (g.kit_ids(attacker) if attacker is not None else []):
            both = kid == kits.BRUTE and all(g.melee_weapon_in(attacker, hand) for hand in game.WEAPON_HANDS)
            weapon = kits.melee(kid, g.two_handed_type(item_type), kind, both) if melee and not g.missile_type(item_type) else 0
            hit, dam = kits.champion(kid, g.holds_shield(attacker), melee)
            more = kits.extra(kid, g.dance.get(attacker, 0))
            if mode is not None and mode > 1 and attacker is not None and attacker < game.PARTY_SIZE:  # (DSCLOG's KIT_TO_HIT)
                hit += kits.missile_to_hit(kid, kind, g.outdoors(attacker))
            if mode is not None:  # (DSCLOG's KIT_TO_HIT: anything but a dagger, unarmed too)
                hit += kits.ghetto_to_hit(kid, kind)
            if weapon or hit or dam or more:
                names.append(kits.name(kid) + (" under the open sky" if kid == kits.SCOUT else ""))
                to_hit, damage = to_hit + weapon + hit + more, damage + weapon + dam + more
        if attacker is not None and mode is not None and item_type is not None:  # (DSCLOG's WAR_HIT)
            try:
                rec = g.creature(attacker)
                own = struct.unpack("b", rec[game.CREATURE_THAC0:game.CREATURE_THAC0 + 1])[0]
                kid, war = kits.war_hit(g.sheet(attacker), kind, own, True, bool(self.rules & game.RULE_KITS))
            except (struct.error, IndexError, ValueError, AttributeError, TypeError):
                kid, war = 0, 0
            if war:
                names.append(f"{kits.name(kid)} (a warrior's THAC0)")
                to_hit += war
        if attacker in g.wild and mode is not None:  # (DSCLOG's WILD_*: a Wild Fury's, or Gerakis's own)
            names.append("Wild Fighting")
            to_hit += kits.WILD_TO_HIT_MOD  # (whatever the check)
            if g.wild[attacker]:
                damage += kits.WILD_DAMAGE
        return " and ".join(names), to_hit, damage

    def lines(self, show_all: bool = False, now: Optional[float] = None) -> List[str]:
        """Everything new since the last call, as log lines. Call it every few tens of ms. Its
        changes to the game's item lists are made only if the game left them be all the while
        (itemgate.py: the pass begins before anything is read, and ends with DOSBox running on).
        None while the game or DSCLOG it was attached to is gone (_same_game: the callers attach again)."""
        if not self._same_game():
            return []
        gate = getattr(self.guest, "item_gate", None)
        if gate is not None:
            gate.begin()
        try:
            lines = self._lines(show_all, now)
        finally:
            if gate is not None:
                gate.end()
        if not self._pages_drawn:
            self._pages_drawn = True
            try:
                from . import pagescreen
                pagescreen.warm(self)
            except Exception:
                pass  # (each page draws what is missing when it is opened)
        # A modal pause must never overlap the item gate's short process hold.
        if self._panel.calendar_requested:
            self._panel.calendar_requested = False
            if self._map_up() and not self.game.in_combat():
                lines += self._open_calendar()
        try:
            lines += self._menu_click()
        except (OSError, struct.error, IndexError, ValueError) as e:
            lines += self._error_once(e)
        return lines

    def _open_calendar(self) -> List[str]:
        from . import calendarscreen
        return self._open_page(calendarscreen)

    def start_trip(self, areas) -> None:
        """The world map's TRAVEL."""
        self._trip = travel.Trip(areas, self.game.sequel)

    def _trip_pass(self, loading: bool, now: float) -> List[str]:
        trip = self._trip
        if trip is None:
            return []
        load = trip.loads(loading)
        if trip.settling:
            return []
        if load or not trip.over and not trip.tick(self, now):
            if not trip.over:
                trip.take_back(self, load)
            trip.over = trip.over or now
        if not trip.over or now - trip.over < 1.0 and not loading:  # (the last road's hours may still be on their way)
            return []
        self._trip = None
        return [camp.travelled(trip.seconds, trip.start, trip.areas[0], self.game.sequel)] if trip.seconds else []

    def _open_page(self, screen) -> List[str]:
        """SCREEN's pages opened over the game, and what there is to say of it."""
        try:
            notice = screen.show(self)
        except Exception as e:
            return self._error_once(e)
        return self._in_panel([notice]) if notice else []

    def _in_panel(self, lines: List[str]) -> List[str]:
        """LINES put in the combat log's panel at once: outside combat its rolls filter would hide them."""
        if lines:
            self._panel.first = None
            self._panel.log.add(lines)
        return lines

    def _species_pass(self, now: float) -> List[str]:
        """A ranger's species enemy asked for on the map, the line for one chosen, and a psionicist's skipped picks
        (speciesenemy.Asking)."""
        if self.game is None or self.tsr_hdr is None:
            return []
        ready = self._map_up() and not self.game.in_combat() and self._trip is None
        return self._in_panel(self.asking.look(self.game, self._party_changed_at, speciesenemy.place(self.guest, self.tsr_hdr),
                                            ready, now, getattr(self.guest, "allow", lambda ranges: None), self.species.on))

    def _menu_word(self) -> int:
        """Where the word of the menu's clicks is in memory."""
        from . import gamepatch
        return self.game.ds * 16 + gamepatch.MENU_WORD

    def _menu_click(self) -> List[str]:
        """The game menu's new buttons (menuwindow.py): the one clicked is in the word gamepatch.big_menu keeps,
        the menu closing. Its screen opens once the map is up. A page's key on the map (DSCLOG's MAP_KEYS) leaves the same."""
        from . import gamepatch, menuwindow
        word = self._menu_word()
        button = menuwindow.CLICKED.get(struct.unpack("<H", self.guest.read(word, 2))[0])
        if button is None or not self._map_up():
            return []
        time.sleep(.02)  # (Dark Sun Recompiled looks for the word too, about once a millisecond, and missed one in ten)
        self.guest.write(word, gamepatch.MENU_FATAL)
        if button == menuwindow.LOG:
            self._panel.open = not self._panel.open
            return []
        from . import calendarscreen, journalscreen, keysscreen, worldmapscreen
        lines = self._open_page({menuwindow.JOURNAL: journalscreen, menuwindow.CALENDAR: calendarscreen,
                                 menuwindow.WORLD_MAP: worldmapscreen, menuwindow.KEYS: keysscreen}[button])
        if struct.unpack("<H", self.guest.read(word, 2))[0] in menuwindow.CLICKED:  # (its key pressed twice: once is enough)
            self.guest.write(word, gamepatch.MENU_FATAL)
        return lines

    def _lines(self, show_all: bool, now: Optional[float]) -> List[str]:
        self._by_the_clock = now is None
        now = time.monotonic() if now is None else now
        out: List[str] = []
        missed = self.missed
        # every combatant's record (HP, status) read before the ring: a fall seen this pass is then
        # one whose roll, written first, is read now too (read after, a hit landing in between had
        # its fall seen before its roll, and was later called "none of the damage": the audit)
        self._snapshot = self._records_now()
        try:  # (a header or ring that reads wrong: said once, no rolls this pass, last_seq kept;
            entries = self.poll()  # still_patched has the log attach again if it lasts)
            self._poll_fails = 0
        except (DiceLogError, struct.error, ValueError, IndexError) as e:
            self._poll_fails += 1
            out += self._error_once(e)
            entries = []
        if self.missed > missed:  # (rolls lost from the ring: none half seen may be finished by others)
            out += self._finish_cure()
            self._forget_partial_rolls()
        try:  # (the charges: a failure leaves the rolls' lines without them, not lost)
            self.count_charges(entries)
        except Exception as e:
            out += self._error_once(e)
        out += self._step(lambda: self._proficiency_sync(entries))
        for e in entries:
            out += self.describe(e, show_all, now)
        try:  # (what fails after this is said once; the rolls already read are never lost with it)
            out += self._after_rolls(show_all, now)
        except Exception as e:
            out += self._error_once(e)
        try:
            self._tally.feed(out)
        except Exception as e:
            out += self._error_once(e)
        out += self._step(lambda: self._tally_end(now))
        return self._lines_end(out, now)

    def _is_party(self, name: str) -> bool:
        g = self.game
        return g is not None and any(g.creature_name(n) == name for n in range(game.PARTY_SIZE))

    def _ally_fell(self, name: str) -> bool:
        """Whether the "NAME is killed" just read is of one who fought beside the party (each asked once)."""
        return self.tracker is not None and self.tracker.ally_fell(name)

    def _fight_lost(self, now: float) -> bool:
        """The fight lost, by the game's own flag (GameData.party_lost): up LOST_SAID, or down again as the defeat window
        was closed before that. The flag seen in one pass alone is a fight won: the game raises it for a moment then."""
        if self.game.party_lost():
            first = self._tally_lost[0] if self._tally_lost else now
            self._tally_lost = first, now
            return now - first >= LOST_SAID
        first, last = self._tally_lost or (now, now)
        self._tally_lost = None
        return last > first

    def _tally_end(self, now: float) -> List[str]:
        """The fight's summary (fighttally.py) once it is over: the game's fight flag, seen up in
        it, down FIGHT_OVER (as a fight ends and between the arena's waves), or the game's clock
        FIGHT_GAP past the last round; or lost (_fight_lost, asked first: the main menu follows, where the party and
        the clock are gone). A game loaded in the middle of it (the clock gone back, or _party_check): the
        fight is left, and its summary with it. While the game reads a map in, nothing is known yet."""
        if not self._tally.started or self.game is None:
            return []
        if self._fight_lost(now):
            return self._tally_told(True)
        if self._tally_lost is not None or self._map_loads():
            return []
        now_game = self.game.game_time()
        if now_game is not None and self._round_time is not None and now_game < self._round_time:
            self._tally_drop()
            return []
        if self.game.in_combat():
            self._tally_seen, self._tally_out = True, None
            return []
        if self._tally_out is None:
            self._tally_out = now
        over = self._tally_seen and now - self._tally_out >= FIGHT_OVER
        if now_game is not None and self._round_time is not None and now_game - self._round_time > FIGHT_GAP:
            over = True
        return self._tally_told(False) if over else []

    def _tally_told(self, lost: bool) -> List[str]:
        self._tally_seen, self._tally_out, self._tally_lost = False, None, None
        self._forget_destroyed()  # (the fight over: none destroyed in it still to fall)
        return self._tally.end(lost)

    def _tally_drop(self) -> None:
        """A game loaded: the fight that was on is left, with no summary (its last part was told after the
        load, as if the party had won or lost it there)."""
        self._tally.drop()
        self._tally_seen, self._tally_out, self._tally_lost = False, None, None

    def _error_once(self, err: Exception) -> List[str]:
        """A line for an error the dice log's pass didn't expect, once for each kind (with where it
        came from, for a report); the pass's other lines are kept and the next pass goes on."""
        import traceback
        where = traceback.extract_tb(err.__traceback__)[-1]
        key = error_key(err)
        if key in self._errors_said:
            return []
        self._errors_said.add(key)
        return [f"Loader error in the dice log: {type(err).__name__}: {err} "
                f"({os.path.basename(where.filename)}:{where.lineno}); it carries on"]

    def _step(self, fn: Callable[[], object], quiet: bool = False) -> List[str]:
        """One step of a pass, on its own: its lines (none if it gives none). The game busy with
        its item lists (ItemsBusy): none, the step tried again in a later pass. DOSBox gone
        (ProcessError): passed on. Anything else: said once (_error_once), or with QUIET nothing
        for memory read while the game has it half made (struct.error, IndexError, ValueError);
        either way the pass's next steps go on (one failing step once stopped all after it)."""
        try:
            return self._step_run(fn, quiet)
        finally:  # (each step a block of writes: the game let go after it, not held to the pass's end)
            if self.game is not None:
                itemgate.release(self.game)

    def _step_run(self, fn: Callable[[], object], quiet: bool) -> List[str]:
        try:
            got = fn()
        except (itemgate.ItemsBusy, WriteRefused, game.TableGone):  # (a refused write: noted, and told
            return []                                                #   by _tail; a table not there: later)
        except ProcessError:
            raise
        except (struct.error, IndexError, ValueError) as e:
            return [] if quiet else self._error_once(e)
        except Exception as e:
            return self._error_once(e)
        return got if isinstance(got, list) else []

    def _after_rolls(self, show_all: bool, now: float) -> List[str]:
        """The pass's lines after the rolls: its steps (PASS, in order: answers to the game, hit points
        and effects, the party's items, initiative and turns, the creation screen), each on its own
        (_step). EACH steps run every pass; the rest every EFFECT_INTERVAL: EFFECTS ones, then the
        loading check (_pass_loading), then AFTER_CHECK ones always and LOADED ones only with no game
        loading (its records half-filled). A step's lines are kept if it SAYS them."""
        out: List[str] = []
        due = now >= self._next_effect_check
        if due:
            self._next_effect_check = now + EFFECT_INTERVAL
        loading = False
        for s in self.PASS:
            if s.phase != EACH and not due:
                continue
            if s.phase == CHECK:
                loading, said = self._pass_loading(now)
                out += said
                continue
            if s.phase == LOADED and loading:
                continue
            got = self._step(lambda s=s: s.run(self, now, loading), quiet=s.quiet)
            if s.says:
                out += got
        return out

    def _pass_loading(self, now: float) -> Tuple[bool, List[str]]:
        """The pass's loading check (PASS's CHECK): whether a game is loading, and any line about it.
        Unknown: loading (the party's watches wait for a pass that can tell), the error said once."""
        try:
            return self._party_check(now), []
        except ProcessError:
            raise
        except Exception as e:
            return True, self._error_once(e)

    _torch_rest_pending = False
    _rest_from: Optional[int] = None  # (the clock before a rest whose hours aren't told yet)
    _rest_says: Optional[str] = None  # (its line, when it was a long wait's)
    _rest_goes_on = False  # (a member's healing read since the last pass)
    _clock_seen: Optional[int] = None  # (at the last pass)
    _torch_minute: Optional[int] = None

    def _torch_pass(self, loading: bool) -> List[str]:
        clock = self.game.game_time() if self.game is not None else None
        if loading:
            self._torch_rest_pending = False
        if self._torch_rest_pending and clock is not None:
            lines = self._relight_torches()
            self._torch_rest_pending = False
            self._torch_minute = clock // 60 if self.night_tint else None
            return lines
        if loading or clock is None or not self.night_tint:
            self._torch_minute = None
            return []
        minute = clock // 60
        last = self._torch_minute
        if last is None or minute <= last or minute - last > 10:
            # A load or a camp skips clock time. Torches are put out while resting.
            self._torch_minute = minute
            return []
        result = self._burn_torches(minute - last)
        self._torch_minute = minute
        return result

    def _rest_pass(self, loading: bool) -> List[str]:
        """The hours a rest took, told once its clock has moved on (just after its members' healing)."""
        clock = self.game.game_time() if self.game is not None else None
        since, self._clock_seen = self._rest_from, clock
        if loading or clock is None or since is None or clock < since:
            self._rest_from = None
            if loading:
                self._rest_says = None
        elif self._rest_goes_on:  # (a member's line in this pass: another's may come in the next)
            self._rest_goes_on = False
        elif clock - since >= camp.HOUR // 2:
            said, self._rest_from, self._rest_says = self._rest_says or camp.rested(clock - since), None, None
            return [said]
        else:  # (still to jump, or a rest of no hours, as the sequel's volcano has: only a jump counts, not the time that passes)
            self._rest_from = clock
        return []

    def _ride_pass(self) -> None:
        """A skimmer ride loaded during another one: where that one was boarded is forgotten (camp.Ride)."""
        if self.game is not None and self.tsr_hdr is not None:
            self._ride.look(self.guest, self.tsr_hdr, self.game)

    def _moonlight_pass(self) -> None:
        from . import moonlight
        moonlight.Hours().update(self.game)

    def _forge_pass(self) -> None:
        from . import leftovers
        leftovers.forge(self.game)

    def _relight_torches(self) -> List[str]:
        from . import lightart, torchfuel
        return torchfuel.relight(self.game, lightart.TORCH)

    def _burn_torches(self, minutes: int) -> List[str]:
        from . import lightart, torchfuel
        return torchfuel.burn(self.game, lightart.TORCH, minutes)

    def _initiative_due(self, now: float) -> List[str]:
        if self._initiative and now - self._initiative_at >= INITIATIVE_WAIT:
            return self.initiative_lines()
        return []

    def _mark_caught(self, caught: bool) -> None:
        """pickpocket.CAUGHT_NUMBER, for the area layouts' scripts (RavDiceLog: through its read-only guest)."""
        try:
            pickpocket.mark_caught(self.game, caught)
        except (struct.error, IndexError, ValueError):
            pass  # (no place for it now: the person attacks with the words for a blow)

    def _creation_due(self, now: float) -> List[str]:
        """The creation screen's lines: a roll's once the die is still, else a RECALL's (_creation_recall)."""
        if self._creation_hp or self._creation_abilities or self._tries_new:
            self._recall_due = None  # (the die rolled: its own lines come)
            return self.creation_lines() if now - self._creation_hp_at >= CREATION_HP_WAIT else []
        return self._creation_recall(now)

    def _changes(self, now: float) -> List[str]:
        """Hit points, PSP and abilities changed (always read, to keep up, but while a map is read: the
        party's records are an older copy then), said unless a game is loading (its records half-filled);
        Psionic Blast's imagined wounds."""
        changes = self._on_the_map(lambda: self.hp_changes(now) + self.psp_changes() + self.ability_changes())
        if self._party_check(now):
            return []
        return changes + self._blast.tick(self.game, self.tsr_hdr, now)

    LAST_SEEN = ("_hp", "_hp_who", "_hp_most", "_out_cold", "_dead", "_psp")  # (what hp_changes and psp_changes compare with)

    def _on_the_map(self, changes: Callable[[], List[str]]) -> List[str]:
        """CHANGES' lines, but none while a map is read, nor where one began to be read as they were worked out: what
        they had then is the map's, or another save's (F9: "Terrannus now 20/64 HP (+19)", 2026-12-27), so the next
        look compares with what was seen before."""
        if self._map_loads():
            return []
        kept = {name: dict(getattr(self, name, {})) for name in self.LAST_SEEN}
        out = changes()
        if not self._map_loads():
            return out
        self.__dict__.update(kept)
        return []

    def _take_text(self, now: float) -> List[str]:
        """The messages DSCLOG copied (lines), and the dialogue (kept for take_dialogue)."""
        out: List[str] = []
        self._journal_before()
        said = len(self._dialogue)
        messages: List[str] = []
        if self._map_loads() and not self._journal_map:  # (a talk without its END is over)
            self._dialogue += self._not_ours(self.dialogue.flush())
        # (what was copied read first, the answer after: one these words follow is there by then, and goes before them)
        records = self.text.poll()
        answers = self._reply_choice()
        if self._asked or not records:
            self._answer(answers)
            answers = []
        for rec in records:
            if rec.kind == KIND_MESSAGE:
                if rec.text.strip():
                    messages.append(" ".join(rec.text.split()))
                    out.append(f"Message: {messages[-1]}")
            else:
                out += self._wards.said(rec.text, now)
                self._follow_talk(rec)
                self._say(self.dialogue.add(rec, now))
                if answers and self._asked:  # (a list answered in the pass that showed it: keys pressed ahead)
                    self._answer(answers)
                    answers = []
        if answers:
            self._answer(answers)
        self._say(self.dialogue.idle(now))
        if self.journal is not None and (messages or len(self._dialogue) > said):
            self._journal_note(self._dialogue[said:], messages)
        return out

    _journal_at: Optional[int] = None  # (the id in the game's numbers at the journal's last look)
    _journal_map = False  # (... and whether the game was reading a map)

    def _journal_before(self) -> None:
        """Before the pass takes what was said: a talk still waiting for its end (textlog.Dialogue) is over once a game was
        loaded (another id in its numbers, or its clock gone back), and was the game's played till then: no save has it."""
        if self.journal is None:
            return
        head, clock, before = self._journal_head(), self.game.game_time(), self.journal.clock
        back = clock is not None and before is not None and clock < before
        if back or self._journal_at is not None and head not in (None, self._journal_at):
            self._dialogue += self._not_ours(self.dialogue.flush())
        if back:
            self.journal.loading(clock, True)
        self._journal_at = head

    def _journal_note(self, talk: Sequence[DialogueEntry], messages: Sequence[str]) -> None:
        """What was just said and shown, into the journal, with the game's clock and region now, and the id in its numbers.
        (Within a pass the talk goes before the message boxes: the order between them isn't kept.)"""
        try:
            clock, region = self.game.game_time(), self.game.region()
        except (struct.error, IndexError, ValueError, OSError):
            clock, region = None, None
        # (while a map is read the id is a saved game's or not yet; what comes as the reading begins is from before it)
        where = {"under": self._journal_head(), "wait": self._map_loads() and self._journal_map}
        for entry in talk:
            if entry.chosen:
                self.journal.add(journal.CHOSEN, entry.chosen, clock, region, **where)
            else:
                self.journal.add(journal.TALK, entry.text, clock, region, entry.portrait,
                                 self.speaker(entry.portrait, region, entry) if entry.portrait is not None else "",
                                 entry.replies, entry.title, **where)
        for text in messages:
            kind = journal.kind_of_message(text)
            if kind is not None:
                self.journal.add(kind, text, clock, region, **where)

    def played(self) -> Optional[Tuple[str, bool]]:
        """(The folder that the game this log is attached to plays from, whether its engine is a DOSBox), whichever mod
        folder's Loader started it. None where nothing says, or it can't be told now. Never the Options tab's instead: that
        may be another copy of the game, whose saves F5 would choose its slot by, and write over a good one in this game's
        (Daaki, 2026-12-26)."""
        from . import folderlock, ravager
        said = folderlock.played_from(getattr(self.guest, "guest", self.guest).proc.pid)
        if not said or ravager.is_wotr_dir(said[0]) != (self.CASTS == "wotr"):
            return None
        return said[0], "dosbox" in said[1].lower()

    def _quick_pass(self, loading: bool, now: float) -> List[str]:
        """The quick save and quick load keys and the autosave (quicksave.py): its lines, and a word
        floating over the leader when a save is made."""
        if self.proficient.mind.pending and not loading:
            return []  # (a rest's rolls are made in a moment: a game saved before them would lose them)
        if self._trip is not None and self._trip.asked is not None:
            if loading:
                self.quicksave.loaded()
            return []  # (a road in SAVE_REQ, or its script running: a key pressed now is taken in the next area)
        folder = self._quick_dir
        if folder is None and now >= self._quick_look[1]:
            played = self.played()
            if played:  # (DOSBox has cloud_saves over the game folder, Dark Sun Recompiled hasn't, #946)
                folder, self.quicksave.overlay = played
                self._quick_dir = folder
            self._quick_look = (now if self._quick_look[0] is None else self._quick_look[0]), now + FOLDER_AGAIN
        if folder is None and self._quick_look[0] is not None and now - self._quick_look[0] >= FOLDER_WAIT:
            folder = ""  # (the lock file wasn't just held by another program: quick saves are off, and the player is told)
        out = self.quicksave.tick(self.game, self.tsr_hdr, folder, loading, now)
        if self.quicksave.log_going:  # (F9's window waits for the combat log to be off: quicksave.LOG_PASSES)
            self._panel.update(self.game, self.tsr_hdr, False, self._shadows.palettes)
            self._labels.clear(self.game.guest, self.tsr_hdr)  # (and "Quick save" off the leader: its place was drawn over the window)
            self._labels_gone()
            self.quicksave.log_hidden(self.game)
        word, self.quicksave.label = self.quicksave.label, None
        if word:
            refused = word == quicksave.NOT_IN_A_FIGHT
            self._float_over_leader(word, labels.CHARGE_INK if refused else labels.SPELL_INK, now, priority=int(refused))
        return out

    def _journal_sync(self) -> List[str]:
        """The journal's look at the id the game's numbers hold (journal.Journal.sync): a game
        loaded shows its own journal. Every pass, right after what was said is taken, so that a save made at once has it; but not
        while the game reads a map (it can be a saved game's, its id not there yet), except as that begins. A line once
        the file refuses what is new (a full disk): an evening's Journal went without a word."""
        if self.journal is None:
            return []
        reads, self._journal_map = self._journal_map, self._map_loads()
        if reads and self._journal_map:
            return []
        self.journal.sync(self._journal_head, self._journal_write, self.game.game_time())
        self._journal_at = self._journal_head()
        return self.journal.tell()

    def _journal_head(self) -> Optional[int]:
        return journal.read_head(self.game)

    def _journal_write(self, head: int) -> bool:
        return journal.write_head(self.game, head)

    def _quest_look(self) -> None:
        """The game's flags and numbers read for the Journal tab's quests (quests.py), with the
        journal's look and not while a game is loading. Their live pointer is null before the game
        has made them: the last reading is kept then."""
        state = quests.read_state(self.game)
        if state is not None:
            self.quest_state = state

    def _item_watches(self) -> List[str]:
        """The watches that move items: each waits for a later pass while the game changes its
        item lists; the game let go of after them."""
        out: List[str] = []
        new_spells = bool(self.rules & game.RULE_NEW_SPELLS)
        try:
            out += self._step(lambda: self.buyback.watch(self.game, self.tsr_hdr))  # (a magical item sold: into its merchant's pack)
            if self.night_tint or self.game.staged_npc_lights:
                out += self._step(lambda: npclights.give_loot(self.game, False, enabled=self.night_tint))
            if self.defiler_scrolls:  # (a defiler in a fight may carry a scroll: defilerscrolls.py)
                out += self._step(lambda: self.defilers.watch(self.game, new_spells))
            # (the champions' gear to where it is worn and held: champions.py)
            out += self._step(lambda: self.champions.watch(self.game, new_spells))
            # (the game's people wearing and wielding their gear as they come on the map: people.py)
            out += self._step(lambda: self.people.watch(self.game))
            if self.kalzith_on:  # (the stronger Celgor of the arena's opening show, and his outcome: celgor.py)
                self._celgor_figure()
                out += self._step(lambda: self.celgor.watch(self.game, self.tsr_hdr))
            # (Pehtucl's chest a chest again once its lock is picked: pehtuclchest.py)
            out += self._step(lambda: pehtuclchest.watch(self.game))
        finally:
            itemgate.release(self.game)
        return out

    def _lines_end(self, out: List[str], now: float) -> List[str]:
        """The pass's last lines (writes refused, rolls missed), the panel told, and the lines."""
        # (the refused writes not told yet: the record itself kept whole, for a crash report)
        refused = getattr(self.guest, "refused", None) or ()
        total = getattr(self.guest, "refused_total", 0)
        new = total - self._refused_told  # (how many; the record holds only the last 200 of them)
        if new > 0 and refused:
            fresh = list(refused)[-min(new, len(refused)):]
            out += [f"(The Loader blocked a faulty change to the game's memory: {r}. "
                    "Please send this line.)" for r in fresh[:REFUSED_SAID]]
            if new > REFUSED_SAID:
                out.append(f"(... and {new - REFUSED_SAID} more like it: all in a crash report.)")
        self._refused_told = total
        if self.missed:
            # (not while the creation die tumbles: DSCLOG keeps the rolls that count, RL_TRY)
            if now - self._tries_at > CREATION_TUMBLE:
                out.append(f"({self.missed} rolls came too fast to record)")
            self.missed = 0
        try:
            if out:
                self._panel_lines(out, now)
            self._panel_input(now)
        except Exception as e:
            out += self._error_once(e)
        self.itemwatch.remember(out)  # (the context an item report carries)
        return out

    def _weapons_asked(self) -> bool:
        """Whether DSCLOG's weapon window is up after the creation screen's DONE (TSR_CREATING): the
        new character's weapon specs are still being picked, its defaults and weapon wait."""
        if self.tsr_hdr is None:
            return False
        try:
            return bool(self.guest.read(self.tsr_hdr + TSR_CREATING, 1)[0])
        except (OSError, IndexError):
            return False

    def _arena_ring(self, now: float) -> List[str]:
        """The helms' and boots' names for the rules; once the game's name table has DSCLOG's
        names, the ring and tools from earlier versions named in them; then new characters' gear,
        the game's own party, and the watches of the Loader's people and items."""
        if now < self._ring_check:
            return []
        self._ring_check = now + RING_INTERVAL
        out: List[str] = []
        try:
            ring.name_items(self.game, self.rules)
            if not names.update(self.game, self.tsr_hdr):
                return out  # no names for them yet: none given
        except (struct.error, IndexError, ValueError):
            return out
        quiet = lambda fn: self._step(fn, quiet=True)  # (each on its own: memory half made, the next pass)
        try:
            quiet(lambda: self._new_gear(out))
            out += quiet(self._watches)
        finally:
            itemgate.release(self.game)
        return out

    def _beat(self) -> None:
        """The BIOS timer into DSCLOG's LOADER_BEAT, every BEAT_STEP from the stats thread (the main
        pass isn't run often enough on the creation screen): the Loader is there (GEAR_HOLD waits for
        its gear pass at the creation screen's DONE, so the roster's copy of a new character has it)."""
        if self.tsr_hdr is not None:
            self.guest.write(self.tsr_hdr + TSR_LOADER_BEAT, self.guest.read(BIOS_TIMER, 2))

    def _gear_due(self) -> List[str]:
        """A new member just made (DSCLOG's GEAR_DUE, at DONE): new characters' gear given now, not
        at the next RING_INTERVAL, while VIEW CHARACTER waits to be shown (GEAR_WAIT); then the
        members whose items changed (GEAR_GIVEN, for it to draw the screen again) and the flag
        cleared. The game's item lists moving: the next pass. DSCLOG's weapon window up (the new
        character's gear waits for its specs): GEAR_DUE left set, for the pass after it, and for
        GEAR_HOLD, which keeps the game from writing the roster's copy until then (up to 2.17
        cleared at once, and a character ADDed in a later session came back with the game's gear)."""
        if self.tsr_hdr is None or not self.guest.read(self.tsr_hdr + TSR_GEAR_DUE, 1)[0]:
            return []
        out: List[str] = []
        if not names.update(self.game, self.tsr_hdr):
            return out
        def items() -> Dict[int, frozenset]:
            mine: Dict[int, set] = {}
            for i in self.game.party_items():
                mine.setdefault(i.member, set()).add((i.index, i.record))
            return {m: frozenset(v) for m, v in mine.items()}
        before = items()
        who = self.guest.read(self.tsr_hdr + TSR_GEAR_WHO, 1)[0]
        self.game.making = None if who == 0xFF else who  # (still Okay to the game: game.being_new)
        try:
            still = self._new_gear(out)
        finally:
            self.game.making = None
            itemgate.release(self.game)
        if not still:
            return out
        after = items()
        given = sum(1 << m for m in range(game.PARTY_SIZE) if before.get(m) != after.get(m))
        given |= self.guest.read(self.tsr_hdr + TSR_GEAR_GIVEN, 1)[0]  # (a pass before the window's end)
        self.guest.write(self.tsr_hdr + TSR_GEAR_GIVEN, bytes((given,)))
        # (cleared only if GEAR_WHO still names the character worked on: another finished meanwhile
        # keeps it set, its gear given in the next pass, not left the game's)
        if not self._weapons_asked() and self.guest.read(self.tsr_hdr + TSR_GEAR_WHO, 1)[0] == who:
            self.guest.write(self.tsr_hdr + TSR_GEAR_DUE, b"\0")
        return out

    def _new_gear(self, out: List[str]) -> bool:
        """New characters' gear, the game's own party, ages and lists mended, in this order (each
        builds on the last), only while the game leaves its item lists be (_items_still); their
        lines into OUT as they come (a step failing keeps those before it). Whether it ran."""
        still = self._items_still()
        if still:  # (the item lists changed only while the game leaves them be: itemgate.py)
            # A new character's gear waits while DSCLOG's weapon window is up after DONE: its weapon
            # specs decide its weapon, and the steps after build on that weapon, in this order.
            new_ok = not self._weapons_asked()
            if new_ok:  # (new characters' weapon kinds and starting weapon: the long sword made a club
                out += weaponchoice.finish_new(self.game)  #   before a psionicist's classes leave it behind;
                out += weaponchoice.class_gear(self.game)  #   then the gear their classes can't use, left behind)
            if self.rules & game.RULE_KITS:  # (new characters' starting gear fitted to their kits; a
                if new_ok:  #   Healer's cosmos spells, one made by an earlier version)
                    out += weaponchoice.kit_gear(self.game)
                    out += weaponchoice.archers_bow(self.game)  # (one made with another weapon spec)
                for member in range(game.PARTY_SIZE):  # (and a Wilderness Avenger's healing spells)
                    out += kits.cosmos_spells(self.game, member) + kits.avenger_heals(self.game, member)
                out += spellarrows.return_strays(self.game)  # (spell arrows only a Spellarcher carries)
            weaponchoice.bows_ahead(self.game, spellarrows.inventory_up)  # (a saved bow behind its arrows)
            if self.starting_gear and new_ok:  # (new characters' starting gear filled out)
                out += startgear.fill(self.game)
            out += defaultparty.ready(self.game, self.rules, self._party_done, self.starting_gear)  # (the game's own party, once)
            if new_ok:  # (a starting age for each who has none)
                out += self._told_once(aging.give_ages(self.game))
            out += self._natural_aging()  # (a year of the game's clock: each a year older)
            if not self.game.in_combat():  # (items an earlier version put in the wrong list)
                out += pickpocket.mend_lists(self.game)
                pickpocket.mend_npc_lists(self.game, kalzith.named)  # (his gear, worn again: no line, no player knows him)
            itemgate.release(self.game)
        return still

    def _watches(self) -> List[str]:
        """The Loader's people and items watched, each on its own (one failing leaves the rest)."""
        out: List[str] = []
        quiet = lambda fn: self._step(fn, quiet=True)
        new_spells = bool(self.rules & game.RULE_NEW_SPELLS)
        out += quiet(lambda: defaultparty.elf_figure(self.game))  # (Cilla, an elf, drawn as one)
        # (the Styr, the Djinn and the Tari of a saved game as the game's copy has them: monsters.mend)
        quiet(lambda: monsters.mend(self.game, self.game.spells_manual()))
        # (the slave pens' and the world's new items are in the game's data: worldgear.py)
        quiet(lambda: stealth.reprice(self.game))  # (cloaks and boots: they help a thief hide and move silently)
        quiet(lambda: kalzith.stock(self.game, new_spells))  # (once a game, by its flag)
        quiet(lambda: semyon.watch(self.game))  # (killed: never put in the pens)
        quiet(lambda: kurzak.watch(self.game))  # (Legcrusher killed: Kurzak's lines about him missing)
        quiet(lambda: semyon.ship(self.game))  # (Spellthorn onto the pens' rack, once he has told of it)
        quiet(lambda: semyon.found(self.game))  # (and his word on it, once the party has it)
        if self.vulture_on:
            out += quiet(lambda: vulture.meal(self.game))  # (Dinos's script has set its flag: XP and a full rest)
        quiet(lambda: kalzith.watch(self.game))  # (killed: Dinos and the Trustee speak of him so)
        # (one of his scrolls, his Cloak and Quarterstaff: each pass until done, as the game's
        # lists can be busy the first time)
        left = quiet(lambda: kalzith.loot(self.game))
        if left:
            out.append(f"{kalzith.CELGOR} leaves: " + ", ".join(left))  # (the pens' defiler: only ever Celgor now)
        quiet(self._mend_scrolls)
        quiet(lambda: worldgear.mend_items(self.game))  # (a saved game's Flame Blade, Grey's Scale and Chitinward, as now)
        quiet(lambda: worldgear.mend_kin(self.game))  # (a clone's person one of their kind to the scripts again)
        quiet(lambda: tools.repaint(self.game))  # (sets of Thieves' Tools an earlier version gave: their name and picture)
        from . import storyitems
        quiet(lambda: storyitems.fields_obelisk(self.game))
        quiet(lambda: self.walkers.check(self.game))  # (nothing said: a player only sees them walk)
        out += quiet(lambda: [kurzakdoor.opened_line()] if self.kurzak_door.check(self.game) else [])
        # (the game's memory: a crash report's, and a word when it runs low)
        out += quiet(lambda: heapcheck.WATCH.take(self.guest.read, self.game.load_seg, self.game.ds, self.tsr_hdr))
        out += quiet(self._ring_search)
        quiet(self._icons)
        return out

    def _mend_scrolls(self) -> None:
        region = self.game.region()
        if region != self._mended_in:  # (Kalzith's scrolls of before the fix, once in each area)
            kalzith.mend(self.game)
            self._mended_in = region

    def _icons(self) -> None:
        icons.COPY_OPEN = icons.ready(self.game, self.tsr_hdr)
        icons.repaint(self.game, icons.COPY_OPEN)  # the items' own icons

    def _region_map(self, region: int) -> Optional[bytes]:
        """A region's map from its RGNxx.GFF (its RMAP) in the game's folder, for the night tint's roofed
        floors (nighttint.region_map); None without the folder."""
        from . import launch
        folder = launch.find_game_dir(self.game_dir)
        from .files import find_file
        path = find_file(folder, "RGN%02X.GFF" % region) if folder else None  # (either case, as the game's files)
        return nighttint.region_map(path, "RMAP", region) if path else None

    def _region_palette(self, region: int) -> Optional[bytes]:
        """A region's palette, all of them in GPLDATA.GFF: the Loader's copy, which the game reads and which has the
        added areas' too, else the game folder's."""
        from . import launch
        from .files import find_file
        folders = launch.DOS_DIR, launch.find_game_dir(self.game_dir)
        return areapalette.read([find_file(f, "GPLDATA.GFF") for f in folders if f], region)

    def _drawn(self, now: float) -> List[str]:
        """What DSCLOG draws and does for the Loader, kept up four times a second (not with the
        ring's search, every 3 s: a Tab's ring and the Enter's target were that late): shadows,
        the enemy chosen with Tab and the rings, dust."""
        if self.tsr_hdr is None:
            return []
        # the game rules' tables first, each on its own: DSCLOG's cahulaks tangle (who is too big)
        # and size rule (who is large) never left stale by a cosmetic step failing before them
        for table in (self._big, self._large, self.species, self._casts):
            try:
                table.update(self.game, self.tsr_hdr)
            except (struct.error, IndexError, ValueError):
                pass
        if self.quicksave.load_up:  # (nothing on the map under F9's window: DSCLOG would draw it over the window)
            return []
        try:
            self._shadows.update(self.game, self.tsr_hdr, True, now, needed=True)  # (the dust, the
            # combat log and the see-through figures need its palettes: always on)
            self._update_panel(now)
            self._labels.on = self.floating_names
            self._labels.tick(self.game.guest, self.tsr_hdr, now)
            self._labels_gone()
            foes = self._foes = rings.enemies(self.game)
            out = self._targeting.update(self.game, self.tsr_hdr, True, foes,
                                         lambda turn, chosen: hitchance.line(self._swings(turn, chosen)),
                                         self._shoots)
            self._marks(now)
            self._click_near.update(self.game, self._click_near_at(), now)
            self._foe_ways.update(self.game, self._click_near_at(), self._near_foes(foes))
            self._dust.update(self.game, self.tsr_hdr, True, self._shadows.palettes)
            self._squares.update(self.game, self.tsr_hdr, self.show_squares and self.squares_shown,
                                 self._shadows.palettes)
            self._night.update(self.game, self.tsr_hdr, self.night_tint, self._shadows.palettes, now)
            hdr = self.tsr_hdr
            self._ghosts.update(self.game, hdr, True, self._shadows.palettes,
                                lambda: shadows.redraw(self.game, hdr))
        except (struct.error, IndexError, ValueError):
            return []
        return out

    def _near_foes(self, foes: List[int]) -> List[int]:
        """Those of FOES in this fight, the nearest to whoever's turn it is first."""
        turn = self.game.whose_turn() if self.game.in_combat() else None
        return targeting.by_distance(self.game, turn, targeting.in_the_fight(self.game, foes)) if turn is not None else []

    def _marks(self, now: float) -> None:
        """The rings: under what can be used while Alt is held out of a fight (usable.py, with the
        names of those nearest the pointer), else the Tab ring's (rings.py, which owns the table)."""
        if self.show_usable and self._labels.font is None and not self._labels_font_tried:
            self._labels_font_tried = True
            self._labels.font = _game_font(self.game_dir)
        table = self._usable.update(self.game, self.tsr_hdr, self.show_usable, now, self._labels)
        self._rings.update(self.game, self.tsr_hdr, self.ring_mode != rings.OFF, self._shadows.palettes,
                           self._targeting.chosen, table)

    def _click_near_at(self) -> Optional[int]:
        """Where DSCLOG's CLICK_NEAR is (clicknear.py): right after the labels' CLICK byte, before LARGE_BITS; None in a
        helper without it (one still running from an older version), where LARGE_BITS come at once."""
        slots, = struct.unpack("<H", self.guest.read(self.tsr_hdr + labels.TSR_LABELS, 2))
        large, = struct.unpack("<H", self.guest.read(self.tsr_hdr + sizes.TSR_LARGE, 2))
        if large < slots + clicknear.AT + clicknear.SIZE:
            return None
        return labels.slots_at(self.guest, self.tsr_hdr) + clicknear.AT

    def _usable_key(self, now: float) -> None:
        """Every pass: the marks put up or taken down as Alt is pressed or let go (and at a
        fight's start), not at the next of _drawn's looks, a quarter of a second apart."""
        if self.tsr_hdr is not None and self.game is not None and self._shadows.palettes and not self.quicksave.load_up \
                and self._usable.changed(self.game, self.show_usable, now):
            self._marks(now)

    def _covered_pass(self, now: float) -> None:
        """Every pass: what a held thing works on can be clicked behind whoever stands in front of it (covered.py)."""
        if self.tsr_hdr is not None and self.game is not None and not self.quicksave.load_up:
            self._covered.update(self.game, self.tsr_hdr, self._labels, now, self._usable.active)

    def _squares_key(self, now: float) -> List[str]:
        """Every pass: R on the map in a fight shows or hides the squares in reach, as L does
        the combat log's panel: remembered (the settings' squares_shown), said in the dice log
        and over the member whose turn it is. The key is read from the BIOS keyboard buffer
        (keywatch.py): the game has no use for R."""
        if self.game is None:
            return []
        pressed = self._keys.pressed(self.game.guest, (keywatch.KEY_R, keywatch.KEY_SHIFT_R), now)
        if not pressed or not self.show_squares or self.tsr_hdr is None:
            return []
        if self.game._word(quicksave.SCREEN_IS) != quicksave.ON_MAP or not self.game.in_combat():
            return []
        self.squares_shown = not self.squares_shown
        _remember({"squares_shown": self.squares_shown})
        self._squares.update(self.game, self.tsr_hdr, self.squares_shown, self._shadows.palettes)
        turn = self.game.whose_turn()
        self._float(turn if turn is not None and turn < game.PARTY_SIZE else 0,
                    "Squares shown" if self.squares_shown else "Squares hidden", labels.SPELL_INK, now)
        return ["Squares in reach: shown (R hides them)" if self.squares_shown
                else "Squares in reach: hidden (R shows them)"]

    def _deaths_pass(self, loading: bool) -> List[str]:
        """Falling, bleeding and Raise Dead by the book (deathrules.py). Its lines wait one pass, for the hit's own
        "now 0/28 HP" to be said first (the pass's changes were read before the blow landed)."""
        if self.game is None:
            return []
        due, self._deaths_due = self._deaths_due, self._deaths_new + self._deaths_tick(loading)
        self._deaths_new = []
        return due

    def _deaths_tick(self, loading: bool) -> List[str]:
        """The death rules' lines of what changed since they last looked."""
        if self._raise_dead is None:
            self._raise_dead = deathrules.raise_dead(self.game)
        return self.deaths.tick(self.game, self.tsr_hdr, loading, self._raise_dead, self._map_loads())

    def _fell_first(self, lines: List[str]) -> List[str]:
        """The tracker's LINES, each "Dag has died" after how Dag fell: that line waits a pass (_deaths_pass), and one
        who falls Out Cold to a blow and dies at once of its poison was dead before Dag fell (Codex's playtest,
        2026-12-30). The other members' lines keep their wait."""
        died = " has died"  # (tracker.FALLEN's, both games)
        if self.game is None or not any(line.endswith(died) for line in lines):
            return lines
        self._deaths_new += self._deaths_tick(False)
        out: List[str] = []
        for line in lines:
            if line.endswith(died):
                name = line[:-len(died)] + " "
                for held in (self._deaths_due, self._deaths_new):
                    out += [said for said in held if said.startswith(name)]
                    held[:] = [said for said in held if not said.startswith(name)]
            out.append(line)
        return out

    def _unseen_pass(self, loading: bool) -> None:
        """The party's dead not drawn standing on the next map (deathrules.Unseen)."""
        if self.game is not None and not loading and not self.game.in_combat():
            self._unseen.tick(self.game)

    def _strong_pass(self) -> None:
        """The strongest spells on the enemies' lists as the Options tab's box is (enemyspells.py)."""
        if self.game is not None and self.tsr_hdr is not None:
            self._strong.update(self.game, self.strong_spells)

    def _move_back_pass(self) -> List[str]:
        """Every pass: a move taken back with F10 after its last step can be walked again
        (moveback.py); the squares in reach are marked again at their next look."""
        if self.game is None:
            return []
        line = self._move_back.update(self.game, self.move_back)
        return [line] if line else []

    def _hover_pass(self, now: float) -> None:
        """Every pass: the chance to hit over the enemy the game's pointer is on, in a fight on a
        party member's turn (hover.py); the label follows the pointer within a pass or two, not
        at _drawn's next look."""
        if self.tsr_hdr is None or self.game is None or self.quicksave.load_up:
            return
        if self._labels.font is None and not self._labels_font_tried:
            self._labels_font_tried = True
            self._labels.font = _game_font(self.game_dir)
        self._paused.update(self.game, self.tsr_hdr, 0, now, self._labels)  # (0: the leader's figure)
        self._hover.update(self.game, self.tsr_hdr, self.hit_hover, now, self._labels,
                           lambda: self._foes, self._predict)
        # the attacks of opportunity a walk draws
        self._aoo_count.update(self.game, self.tsr_hdr, self.aoo_count, now, self._labels, self._foes,
                               self._hover.thing is not None, self._shape.changing)
        self._labels_gone()

    def _labels_gone(self) -> None:
        """The view drawn again once a label has been taken off or changed (Labels.took_off: what
        DSCLOG has drawn over its old place doesn't stay in a still scene)."""
        if self._labels.took_off() and self.tsr_hdr is not None:
            shadows.redraw(self.game, self.tsr_hdr)

    def _panel_lines(self, lines: List[str], now: float) -> None:
        """A fight's lines into the combat log's panel (and those just after it: XP, the last kill);
        out of fights, those with a roll (a thief's skills, a scroll learned), for the panel opened
        with L."""
        try:
            if self.game is not None and self.game.in_combat():
                if self._fight_at is None or now - self._fight_at > FIGHT_LINES_AFTER:
                    self._fight_monsters = set()  # (a new fight)
                self._fight_at = now
        except (struct.error, IndexError, ValueError):
            pass
        if self._fight_at is not None and now - self._fight_at <= FIGHT_LINES_AFTER:
            self._panel.log.add(lines)
        else:
            self._panel.log.add(lines, rolls_only=True)

    def _panel_input(self, now: float) -> None:
        """The mouse on the combat log's panel: the scrollbar and the chip (DSCLOG's), the wheel
        (wheel.py) with the game's pointer over it; drawn again when it scrolls."""
        if self._wheel is None:
            self._wheel = wheel.WheelHook(getattr(getattr(self.guest, "proc", None), "pid", None))
        notches = self._wheel.take()
        if self.tsr_hdr is None or self.game is None:
            return
        panel = self._panel
        if not panel.shown:  # (L with the panel over the map hidden: show it)
            try:
                if panel.keys(self.game, self.tsr_hdr):
                    panel.open = True
                    _remember({"combat_log_open": True})
                    self._update_panel(now)
            except (struct.error, IndexError, ValueError):
                pass
            return
        options = panel.level != self.combat_log_level  # (the Options tab's level, chosen since)
        if options:
            panel.level = self.combat_log_level
        before = (panel.first, panel.size, panel.level, panel.filter, panel.open)
        try:
            panel.mouse(self.game, self.tsr_hdr)
            if notches and panel.over():
                panel.wheel(notches)
            if panel.level != self.combat_log_level or panel.size != before[1] or panel.open != before[4]:
                self.combat_log_level = panel.level  # (the panel's level chip: the Options tab's too)
                _remember({"combat_log_level": panel.level, "combat_log_size": panel.size,
                           "combat_log_open": panel.open})
            if options or (panel.first, panel.size, panel.level, panel.filter, panel.open) != before:
                self._update_panel(now)
        except (struct.error, IndexError, ValueError):
            pass

    def _map_up(self) -> bool:
        """The map is the screen, with no window, screen, menu or talk over it (the game's
        DS:0BC9h is 1; it stays 1 under the LOAD window F9 opens, which the game never opens from the map)."""
        if self.quicksave.load_up:
            return False
        try:
            return self.game._word(quicksave.SCREEN_IS) == quicksave.ON_MAP
        except (struct.error, IndexError, ValueError):
            return True

    def _window_hides_panel(self) -> bool:
        """A window of the game's is up, over which the program doesn't draw the combat log: Dark Sun Recompiled."""
        try:
            return (not self.quicksave.load_up and self.game._word(quicksave.SCREEN_IS) == quicksave.WINDOW_UP
                    and recompiled(self.guest))
        except (struct.error, IndexError, ValueError):
            return False

    def _update_panel(self, now: float) -> None:
        """The combat log: the panel over the map while shown (L shows and hides it); in a fight with who acts and who is next in the header, the newest
        lines again when a fight starts."""
        fighting = self.game.in_combat()
        if fighting:
            if self._fight_at is None or now - self._fight_at > FIGHT_LINES_AFTER:
                self._fight_monsters = set()  # (a new fight)
                self._panel.first = None
            self._fight_at = now
        # (shown only while the map is the screen: over a window, a screen or a talk DSCLOG would
        # draw it on top, as it did over the save and load windows; back when the map is)
        # (but not taken off for a window in a fight on Dark Sun Recompiled, which hides it by itself: panel.c's
        # panel_live. The helper puts it back only from the map's main loop, which doesn't run in foes' turns, so the
        # moment's "GUARDS" of a turn's end took the log away for all of theirs, 27 December 2026)
        on = self._panel.open and (self._map_up() or fighting and self._window_hides_panel())
        area = self._area_palette.ahead(self.game.region(), self._shadows.palettes,
                                        lambda: combatlog.tsr_dac(self.guest, self.tsr_hdr))
        drawn = on or self._panel.open and self._panel.stale(area)  # (drawn anew for the next area while hidden)
        top, names = "", {}
        if drawn:
            if not self._font_tried:
                self._font_tried = True
                self._panel.font = _game_font(self.game_dir)
            self._panel.level = self.combat_log_level
            for n in range(game.PARTY_SIZE):
                name = self.game.creature_name(n)
                if name and not name.startswith("creature "):
                    names.setdefault(name, f"member{n}")
        if fighting:
            for index in set(self.game.combatants().values()):
                name = self.game.creature_name(index)
                if (index >= game.PARTY_SIZE and name and not name.startswith("creature ")
                        and not self._with_party(index)):
                    self._fight_monsters.add(name)
            top = combatlog.header(self.round_status(), self._chance_brief(now))
        names.update({m: "monster" for m in self._fight_monsters if m not in names})
        clock = None
        in_arena = False  # (between fights in the arena: its count in the header; elsewhere the time)
        if drawn and not fighting:
            try:
                region = self.game.region()
                count = self.game.number(game.ARENA_FIGHTS) if region in combatlog.ARENA_REGIONS else None
                if count is not None:  # (the numbers are in memory only now and then: the last one read)
                    self._arena_count = count
                # (the count only once known: until then the time, as elsewhere)
                in_arena = region == combatlog.ARENA_REGION and self._arena_count is not None
                clock = None if in_arena else self.game.game_time()
                if clock is not None:
                    top = combatlog.clock_line(clock, getattr(self.game, "sequel", False))
            except (struct.error, IndexError, ValueError):
                pass
        self._panel.update(self.game, self.tsr_hdr, on, self._shadows.palettes, top, names,
                           self._arena_count, in_arena, dated=clock is not None,
                           area=area)

    def _with_party(self, index: int) -> bool:
        """Whether creature INDEX is on the party's side, or the sequel's own for its summons: Laeral's Blade was
        told in the foes' red (played 2026-12-28)."""
        ours, theirs = self.game.creature(0), self.game.creature(index)
        if min(len(ours), len(theirs)) <= game.CREATURE_SIDE:
            return False
        return theirs[game.CREATURE_SIDE] in (ours[game.CREATURE_SIDE], rings.SIDE_NEUTRAL)

    def _learn_lines(self) -> List[str]:
        """A preserver's tries at a scroll's spell since the last look (the rule for INT's chance:
        DSCLOG's INT_LEARN tells the last one in its header)."""
        if self.tsr_hdr is None or self.game is None:
            return []
        try:
            seq, who, spell, intelligence, rate, roll, result = struct.unpack(
                "<H6B", self.guest.read(self.tsr_hdr + TSR_LEARN, 8))
            if self._learn_seq is None or seq == self._learn_seq:
                self._learn_seq = seq
                return []
            self._learn_seq = seq
            from . import intlearn
            read, read_rate = self.guest.read(self.tsr_hdr + TSR_LEARN_READ, 2)
            if TSR_LEARN_SPELL_HI is not None:  # (the sequel's new spells, 320-325: a Shinobi's tries)
                spell += self.guest.read(self.tsr_hdr + TSR_LEARN_SPELL_HI, 1)[0] << 8
            return [intlearn.line(self.game.creature_name(who), self.game.spell_name(spell), intelligence, rate,
                                  roll, result, self.game.spell_level(spell), read, read_rate)]
        except (struct.error, IndexError, ValueError):
            return []

    def _items_still(self) -> bool:
        """The game's free lists of item records and of things the same over ITEMS_STILL_WAIT: it
        isn't building its item lists afresh (as START GAME does, or loading an area). The
        Loader's changes to them are made only then: one made across START GAME took the game's
        free list of item records from it (its head written over with the end of a party member's
        list), and the arena's things, the announcer among them, were never put on the map."""
        def heads() -> bytes:
            return b"".join(self.guest.read(self.game.ds * 16 + at, 2)
                            for at in (ring.FREE_ITEMS, ring.FREE_THINGS, ring.THINGS_USED))
        try:
            before = heads()
            time.sleep(ITEMS_STILL_WAIT)
            return heads() == before
        except (struct.error, IndexError, ValueError):
            return False

    def _kalzith_sold_out(self) -> None:
        """All six of Kalzith's scrolls bought: no more shop, and he carries his two, put on him
        only while the map's main loop runs (DSCLOG's count of it went up since the last look: no
        talk, menu or shop open)."""
        if self.tsr_hdr is None:
            return
        try:
            ticks = struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_MAIN_TICKS, 2))[0]
            quiet = self._main_ticks is not None and ticks != self._main_ticks
            self._main_ticks = ticks
            kalzith.sold_out(self.game, quiet)
        except (struct.error, IndexError, ValueError):
            pass

    def _scroll(self) -> None:
        """The map's drag switches written to DSCLOG when they change."""
        if self.tsr_hdr is None:
            return
        try:
            self._scrolling.update(self.game, self.tsr_hdr, True)
        except (struct.error, IndexError, ValueError):
            pass

    def _dress_now(self, now: float) -> None:
        """The party dressed four times a second (not with the ring's search, every 3 s: a party
        walking off as an area loads was drawn plain till then)."""
        try:
            self._dress(now)
        except (struct.error, IndexError, ValueError):
            pass

    def _dress(self, now: float) -> None:
        """The party's sprites in what they wear, once the game has the Loader's SEGOBJEX (whose
        party pictures the Loader keeps dressed); as the game's own when switched off."""
        if self._made_dresser(now) is not None:
            self._dresser.update(True, now, self._shape.live)
            if self.tsr_hdr is not None:
                self._dresser.write_small(self.tsr_hdr, self.game.creating())
                self._dresser.tell()

    def _creation_figure(self, now: float) -> None:
        """The creation screen's figure in the outfit of the class chosen (creationfigure.py): each
        pass, as DSCLOG waits for it after a click (FIG_DUE)."""
        if self.tsr_hdr is None:
            return
        if getattr(self, "_cfigure", None) is None:
            self._cfigure = creationfigure.CreationFigure(self.game)
        dresser = self._made_dresser(now) if self.game.creating() else self._dresser
        if self._cfigure.update(dresser.pics if dresser is not None else None, self.tsr_hdr) and dresser is not None:
            dresser.tell()

    def _celgor_figure(self) -> None:
        """Celgor's own figure shown (celgor.own_figure) once the game has the Loader's SEGOBJEX copy
        and it holds his pictures (a copy of the game with their numbers taken has none). The copy, 14 MB, is
        read once for each game."""
        show = self.celgor
        if show.figure_ready is not None or self.tsr_hdr is None or not icons.ready(self.game, self.tsr_hdr):
            return
        from . import gff, launch
        copy = os.path.join(launch.DOS_DIR, icons.OBJECTS_FILE)
        try:
            with open(copy, "rb") as f:
                show.figure_ready = celgor.figure_in(f.read())  # (his own pair, not a picture at its number, #862)
        except (OSError, gff.GffError, ValueError, struct.error):
            return
        hdr = self.tsr_hdr
        show.request_redraw = lambda: shadows.redraw(self.game, hdr)

    def _made_dresser(self, now: float) -> Optional[sprites.Dresser]:
        """The Dresser, made once the game has the Loader's SEGOBJEX (None till then)."""
        if not icons.ready(self.game, self.tsr_hdr):
            return None
        if self._dresser is None and now >= self._dresser_at:
            from . import launch
            self._dresser_at = now + DRESSER_RETRY  # (tried again later if it can't be made now)
            import os
            copy = os.path.join(launch.DOS_DIR, icons.OBJECTS_FILE)
            self._dresser = sprites.Dresser.for_game(self.game, launch.find_game_dir(),
                                                     copy if os.path.exists(copy) else None)
            if self._dresser is not None and self.tsr_hdr is not None:
                hdr = self.tsr_hdr
                self._dresser.request_redraw = lambda: shadows.redraw(self.game, hdr)
        return self._dresser

    def _ring_search(self) -> List[str]:
        """While the arena's ring is still to be found: have DSCLOG show ring.SEARCH_TEXT instead
        of the arena script's "There is nothing on the body.", and once it has, put the ring
        in the leader's backpack."""
        if self.tsr_hdr is None:
            return []
        needed = self.arena_ring and ring.ring_needed(self.game)
        seq, = struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_SWAP_SEQ, 2))
        fired = seq != self._swap_seq
        out = []
        if needed and fired:
            itemgate.hold(self.game)  # (ItemsBusy: the search is answered in a later pass)
            needed = ring.ring_needed(self.game)
        self._swap_seq = seq
        if needed and fired:
            icons.COPY_OPEN = icons.ready(self.game, self.tsr_hdr)  # (its own icon from the start: icons.fit)
            try:
                given = ring.give_ring(self.game)
            except Exception:
                self._swap_seq = (seq - 1) & 0xFFFF  # (the search still to answer, a later pass: not lost)
                raise
            itemgate.release(self.game)
            out.append(given or "No one in the party has room for the ring: make room and look at the body again.")
            needed = given is None
        on = struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_SWAP_ON, 2))[0]
        if needed and not on:
            offset, = struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_SWAP_OFF, 2))
            base = self.tsr_hdr - struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_HDR_OFF, 2))[0] + offset
            self.guest.write(base, ring.NOTHING.encode("cp437").ljust(SWAP_SIZE, b"\0")[:SWAP_SIZE])
            self.guest.write(base + SWAP_SIZE, ring.SEARCH_TEXT.encode("cp437")[:SWAP_TEXT_SIZE - 1] + b"\0")
            self.guest.write(self.tsr_hdr + TSR_SWAP_ON, struct.pack("<H", 1))
        elif not needed and on:
            self.guest.write(self.tsr_hdr + TSR_SWAP_ON, struct.pack("<H", 0))
        return out

    def _creation_quiet(self, what: str) -> bool:
        """Whether WHAT (hp, psp, abilities) is only recorded at this look, not said: while the creation
        screen is up and at the first look after it, where a member made or edited (the die pressed, a level
        rolled) has its numbers set from nothing ("now 155/84 HP", "0 HP (-72)" read as a death, 2026-11-29)."""
        seen = self.__dict__.setdefault("_creating_seen", {})
        creating = self.game.creation_up()
        quiet, seen[what] = creating or seen.get(what, False), creating
        return quiet

    def psp_changes(self) -> List[str]:
        """The party's PSP going down (a psionic power used, or kept up another round: the game
        takes each maintained power's cost every round) or back up."""
        out = []
        quiet = self._creation_quiet("psp")
        for index in range(game.PARTY_SIZE):
            rec = self.game.creature(index)
            if len(rec) < 4:
                continue
            psp = struct.unpack_from("<h", rec, game.CREATURE_PSP)[0]
            before, self._psp[index] = self._psp.get(index), psp
            if quiet or before is None or before == psp or not rec[game.CREATURE_NAME] or not 0 <= before <= 1000:
                continue  # (the creation screen's,) unchanged, an empty party slot, or a record still being loaded
            who = self.game.creature_name(index)
            if psp < before:
                out.append(f"    {who} spends {before - psp} PSP ({before} -> {psp})")
            else:
                out.append(f"    {who} regains {psp - before} PSP ({before} -> {psp})")
        return out

    def ability_changes(self) -> List[str]:
        """The party's ability scores going up or down, once a change holds at two looks: a
        spell's or an effect's (Strength, Remove Curse giving back a lowered STR, Raise Dead's
        point of CON), and the game's own as time passes. Not a druid's in a beast's shape: those are the beast's."""
        out = []
        quiet = self._creation_quiet("abilities")
        for index in range(game.PARTY_SIZE):
            rec = self.game.creature(index)
            if len(rec) < game.CREATURE_ABILITIES + len(ABILITIES) or not rec[game.CREATURE_NAME] \
                    or index in self._shape.live:
                self._abilities.pop(index, None)
                continue
            seen = (self.game.creature_name(index), tuple(rec[game.CREATURE_ABILITIES:game.CREATURE_ABILITIES + len(ABILITIES)]))
            before = self._abilities.get(index)
            if quiet or before is None or before[0] != seen[0] or not all(1 <= v <= 25 for v in before[1]):
                self._abilities[index] = seen  # (the creation screen's, a new member, or a record being loaded)
                self._abilities_new.pop(index, None)
                continue
            if seen == before:
                self._abilities_new.pop(index, None)
                continue
            if self._abilities_new.get(index) != seen:
                self._abilities_new[index] = seen  # (seen once: it must hold)
                continue
            del self._abilities_new[index]
            self._abilities[index] = seen
            moved = [f"{name} {a} -> {b}" for name, a, b in zip(ABILITIES, before[1], seen[1]) if a != b]
            out.append(f"    {seen[0]}'s {', '.join(moved)}")
        return out

    def _records_now(self) -> Optional[Dict[int, Tuple[int, bytes]]]:
        """{combatant: (creature, its record)} as they are now (hp_changes' snapshot), or None."""
        g = self.game
        try:
            return {combatant: (index, g.creature(index)) for combatant, index in g.combatants().items()}
        except (struct.error, IndexError, ValueError, TypeError, AttributeError):
            return None

    def _paralyzed(self, combatant: int) -> Optional[str]:
        """"Paralyzed" if COMBATANT is (game.helpless's effect: a spell's damage on it the most its
        dice can do), else None; Out Cold is hp_changes' own, as it was before the blow."""
        try:
            why = self.game.helpless(combatant)
        except (struct.error, IndexError, ValueError, TypeError, AttributeError):
            return None
        return why if why and why != "Out Cold" else None

    _jump: Tuple[int, float] = (0, 0.0)  # (the last game seconds that went by at once, and when)
    _jump_clock: Optional[int] = None

    def _regained(self, con: int, now: float) -> int:
        """The most hit points that the game's regeneration gives a member of CON for the hours that have just gone by at
        once (REGEN_SITE: one for each (26 - CON) x 600 seconds): a rest's "Ulf now 40/76 HP (+8)" said no reason."""
        seconds, at = self._jump
        return seconds // ((26 - min(con, 25)) * 600) + 1 if con >= REGENERATES and now - at <= JUMP_TOLD else 0

    def _lies_dead(self, combatant: Optional[int]) -> bool:
        member = self.game.combatant_creature(combatant) if combatant is not None else None
        if member is None or member >= game.PARTY_SIZE:
            return False
        who = deathrules.look(self.game, member)
        return who is not None and who.status == kalzith.DEAD_STATUS[1]

    def _cured(self, gained: int, short: Optional[int], now: float) -> bool:
        """Whether a gain of GAINED HP by someone who was SHORT of the most (None: not known) is the cure just cast: its
        dice's sum, or all that was missing (a Cure Light Wounds that rolled 1 read "regenerates 1 HP (CON 22)", issue
        2015). Each cure is seen once: the next hit point is the CON's."""
        if self._cure_due is None:
            return False
        healed, at = self._cure_due
        if now - at > SPELL_WINDOW or gained != (healed if short is None else min(healed, short)):
            return False
        self._cure_due = None
        return True

    def hp_changes(self, now: float) -> List[str]:
        """Every combatant's HP going down or up, with what's left (the game never shows a
        monster's HP). Put down to a spell while one is being cast (the damage after saves,
        resistances and protections, or the healing). The records are the pass's snapshot, taken
        before its rolls were read (_lines), else read now."""
        g = self.game
        out = []
        current = {}
        snapshot, self._snapshot = getattr(self, "_snapshot", None), None
        spell_on = now <= self._spell_until or self._spell_in_snapshot
        self._spell_in_snapshot = False
        clock, last = g.game_time(), self._jump_clock
        self._jump_clock = clock
        if clock is not None and last is not None and clock - last >= HOUR:
            self._jump = clock - last, now
        if not spell_on:
            self._rest_cures.clear()  # (a cure at rest on someone already whole)
        # (a creature destroyed outright whose fall isn't seen in DESTROYED_WAIT, removed or the
        # game loaded first, is forgotten: its record, reused by a later fight's monster, would
        # have that one's wound read "destroyed by Turn Undead")
        for index in list(self._destroyed):
            if now - self._destroyed_at.setdefault(index, now) > DESTROYED_WAIT:
                self._forget_destroyed(index)
        if snapshot is None:
            snapshot = {combatant: (index, None) for combatant, index in g.combatants().items()}
        looks = sorted(snapshot.items())
        quiet = self._creation_quiet("hp")
        # a creature killed leaves the fight's table, often before a look saw its last fall (the sequel's last
        # blows and kills went unlogged so): one seen at the last look and gone from the table, its record
        # still its own (the same name), is looked at once more, its fall said only if it is a death
        seen = {index for _, (index, _) in looks}
        seen_who = {}
        gone = []
        retries = self.__dict__.setdefault("_gone_retries", {})
        for index, (combatant, name) in self._hp_who.items():
            if index in seen or not name.strip(b"\0"):
                continue
            rec = g.creature(index)
            if len(rec) < game.CREATURE_SIZE:
                # (its last look read short: tried again at the next passes, GONE_RETRIES, its HP and whose
                # it was kept meanwhile; else a last blow read short was lost, Codex's review of #960)
                tries = retries.get(index, 0) + 1
                if tries <= GONE_RETRIES and index in self._hp:
                    retries[index] = tries
                    current[index], seen_who[index] = self._hp[index], (combatant, name)
                else:
                    retries.pop(index, None)
                continue
            retries.pop(index, None)
            if _creature_name_bytes(rec) == name:
                gone.append((combatant, (index, rec)))
        for combatant, (index, rec) in looks + gone:
            if rec is None:
                rec = g.creature(index)
            if len(rec) < game.CREATURE_SIZE:
                # (a short read of the record: this pass tells nothing, the HP and whose it was kept as last
                # seen for the next pass to compare whole; else a wound read half was lost, Codex's #960)
                if index in seen and index in self._hp:
                    current[index] = self._hp[index]
                    if index in self._hp_who:
                        seen_who[index] = self._hp_who[index]
                continue
            hp = struct.unpack_from("<h", rec, 0)[0]
            name = _creature_name_bytes(rec)
            if index not in seen:
                if hp > 0 or self._hp.get(index, 0) <= hp:
                    continue  # (no death: gone for another reason, an area change's)
            else:
                current[index] = hp
                seen_who[index] = (combatant, name)
            sheet = g.sheet(index)
            most = struct.unpack_from("<h", sheet, game.SHEET_MAX_HP)[0] if len(sheet) >= game.SHEET_SIZE else None
            mosts = self.__dict__.setdefault("_hp_most", {})
            if most is None and index in seen:
                # (a short read of the sheet: this pass tells nothing of the HP either, the HP and its
                # most kept together as last seen, for the next pass to compare whole; else a record set
                # anew, read half, was a wound, and the next wound told as a record set anew, #954's review)
                if index in self._hp:
                    current[index] = self._hp[index]
                    if index in self._hp_who:  # (and whose they were: a new creature in the record isn't
                        seen_who[index] = self._hp_who[index]  # charged the last one's HP)
                else:
                    del current[index], seen_who[index]
                continue
            most_was = mosts.get(index, most)
            if most is not None:
                mosts[index] = most
            if most is not None and hp > most > 0 and g.aided(combatant):
                self._aided.add(combatant)
            elif most is not None and self._hp.get(index, 0) <= most:
                self._aided.discard(combatant)  # (nothing left for its end to take)
            aid_over = combatant in self._aided and not g.aided(combatant)
            if aid_over:
                self._aided.discard(combatant)  # (its end is this look's alone: what is lost later isn't Aid's)
            was_out_cold = self._out_cold.get(index, False)
            self._out_cold[index] = rec[game.CREATURE_STATUS] == game.OUT_COLD
            was_dead = self._dead.get(index, False)
            self._dead[index] = game.STATUS_NAMES.get(rec[game.CREATURE_STATUS]) == "Dead"
            before, mended = self._hp.get(index), self._shape.mended.pop(index, 0)
            if quiet or self._hp_who.get(index, (None, name))[1] != name:
                continue  # (first seen: the creation screen's, a record given to someone new)
            if mended and before is not None:
                # (told apart from what else changed the HP: a hit for as many was "none of the 3 damage", 2026-12-26)
                before += mended
                if (self._hits.get(index) or {}).get("hp") is not None:
                    self._hits[index]["hp"] += mended
                out.append(f"  {g.creature_name(index)} regains {mended} HP, as a {self._shape.live.get(index, 'beast')} does "
                           f"each round, now {before}" + (f"/{most} HP" if most and most > 0 else " HP"))
            if before is None or before == hp or not -100 <= before <= 2000:
                continue  # unchanged, or a record still being loaded
            if was_dead and self._dead[index] and hp < before:
                continue  # (regen_dead: what an older save's dead companion had from a rest, taken back)
            up = index < game.PARTY_SIZE and before <= 0 and hp == 1  # (the game's own, as a fight ends: no spell's)
            if up and all(self._hp.get(i, 0) <= 0 for i in range(game.PARTY_SIZE)):
                continue  # (the whole party down, and lost: nobody got up)
            if aid_over and most is not None and hp < before and before > most and not self._hits.get(index):
                # (AID_ENDS, as the spell ends: only what was above the most; what a Vampiric Touch gave may stay)
                taken = before - max(hp, most)
                before -= taken
                out.append(f"  {g.creature_name(index)}'s {taken} extra HP from Aid {'is' if taken == 1 else 'are'} gone, now {before}/{most} HP")
                if hp == before:
                    continue
            changed = hp > before and self._shape.healing.pop(index, 0)  # (a druid's change of shape: no spell's healing)
            who = g.creature_name(index)
            gone = self._destroyed.get(index)
            self._forget_destroyed(index)
            if hp < before and g.illusion(index):  # (nothing hurts one: the spell's end took it off the map)
                out.append(f"  {who} fades away")
                continue
            if gone is not None and hp < before:  # (Turn Undead's 1000 damage, Cloudkill's: not a wound)
                out.append(f"  {who} is {gone}")
                continue
            left = f"now {hp}/{most} HP" if most and most > 0 else f"now {hp} HP"
            if most is not None and most_was is not None and most != most_was:
                # (the most HP changed with the HP: the record set anew, as the game does to Celgor
                # from his pens' record as the opening show ends (25/45 then 18/18), not a wound or a
                # spell's healing; a level gained the same)
                out.append(f"  {who} {left}, was {before}/{most_was}")
                self._hits.pop(index, None)  # (hits waiting on the old record's HP: none of the new one's)
                continue
            changed_by = hp - before
            cured = self._cured(changed_by, most - before if most and most > 0 else None, now)
            if hp <= 0 < before:  # (a last blow is the whole of what it did, as the game's burst has it, not what was left)
                changed_by = -self._last_blow(index, before - hp)
            self._float_hp(combatant, changed_by, not changed and not up and not self._rest_cures.get(combatant)
                           and (spell_on or hp - before > 1 and g.in_combat()), now)
            poison = self._poison_taken(index, max(before - hp, 0), now)
            if poison:  # (a Poisoner's poison on a helpless target, alone or with hits after it)
                hit, resisted, unhurt = self._hits_seen(index, before - hp - poison, hp, spell_on) \
                    if before - hp > poison else (0, "", [])
                also = f" and {hit} from the hit" if hit else ""
                out.append(f"  {who} takes {poison} from {g.spell_name(kits.POISON_POWER)}{also}, {left}")
                continue
            hit, resisted, unhurt = (0, "", []) if spell_on and hp > 0 and self._power_first(index, before - hp) \
                else self._hits_seen(index, max(before - hp, 0), hp, spell_on)
            for rolled in unhurt:
                reason = self._weapon_reason(index) or "a protection or resistance took it"
                out.append(f"  {who} takes none of the {rolled} damage: {reason}")
            if spell_on and before - hp > hit:
                if not hit and self._spell_id == g.AID[1] and most is not None and before > most and hp > most and g.aided(combatant):
                    # (a second Aid takes the first one's place, a lower roll of it too: no damage, issue 1931)
                    out.append(f"  The new {self._spell_name} gives {who} {hp - most} extra HP in place of {before - most}, {left}")
                    continue
                # the game's damage code gives a helpless creature (Out Cold before the blow, or
                # Paralyzed) the most the dice can do (up to 2.17 said only for one Out Cold: a held
                # foe's 15 from Magic Missile read as the 9 rolled)
                why = "Out Cold" if was_out_cold else self._paralyzed(combatant)
                out_cold = f" ({why}: the most the dice can do)" if why else ""
                also = f" and {hit} from the hit" if hit else ""
                spell_id, spell_name = self._damage_source(before - hp - hit, killed=hp <= 0,
                                                             target=combatant)
                ray = g.ray if spell_id == prismatic.SPELL else None
                if ray is not None:
                    out_cold = ""  # (a ray's damage has no dice)
                halved = g.damage_halved_by(combatant, spell_id) if spell_id is not None else None
                halved = f" (halved: {halved})" if halved else ""
                doubled = g.damage_doubled_by(combatant, spell_id) if spell_id is not None else None
                halved += f" (doubled: {doubled})" if doubled else ""
                rolled = self._source_rolled
                whole = (rolled, rolled // 2, 2 * rolled) if doubled and rolled else (rolled, (rolled or 0) // 2)
                rest = f" (all it had: {rolled} rolled)" \
                    if hp <= 0 and rolled and ray is None and before - hp - hit not in whole else ""
                by = self._thing_casts(spell_id)
                out.append(f"  {who} takes {before - hp - hit} from {by}{spell_name}{halved}{rest}{out_cold}{also}, {left}")
            elif before > 0 and hp - before == 1 and rec[game.CREATURE_ABILITIES + 2] >= REGENERATES \
                    and not self._rest_cures.get(combatant) and not cured:  # (from 0: raised or woken; at rest: a cure's 1)
                con = rec[game.CREATURE_ABILITIES + 2]  # (as AD&D's CON 20 and more: the game's own;
                # before a spell's healing: a tick of it just after a fire attack isn't the attack's)
                out.append(f"  {who} regenerates 1 HP (CON {con}), {left}")
            elif before > 0 and not spell_on and 1 < hp - before <= self._regained(rec[game.CREATURE_ABILITIES + 2], now):
                con = rec[game.CREATURE_ABILITIES + 2]  # (a rest's or a journey's hours, given all at once after them)
                out.append(f"  {who} regenerates {hp - before} HP (CON {con}), {left}")
            elif hp > before and not changed and not up and (hp - before in (3, 6) or hp - before < 3 and hp == most) \
                    and not self._rest_cures.get(combatant) and self._mends_itself(combatant):
                # (a mastyrial's 3 HP, twice a round: not the spell's just cast, issue 1949)
                out.append(f"  {who} regenerates {hp - before} HP, {left}")
            elif spell_on and hp > before and not changed and not up and self._spell_id not in game.POISON_POWERS:  # (poison heals nobody)
                cures = " and ".join(self._rest_cures.pop(combatant, None) or [self._spell_name])
                out.append(f"  {who} regains {hp - before} HP from {cures}, {left}")
            elif hp < before:
                out.append(f"  {who} {left} (-{before - hp}{resisted})")
            else:
                out.append(f"  {who} {left} (+{hp - before})")
        self._hp, self._hp_who = current, seen_who
        return out + self.unhurt(now)

    def _last_blow(self, index: int, lost: int) -> int:
        """What the blow that took creature INDEX's last LOST hit points did: its weapon hits still waiting for the fall, in all;
        a spell's only when it was no more than that, else 0 (its save and protections aren't known here)."""
        hits = ((self._hits.get(index) or {}).get("hits") or [])
        passed = self._passed_over(index)
        if hits[passed:]:  # (a blow of an earlier turn that took nothing is no part of this one)
            hits = hits[passed:]
        if hits:
            return max(sum(hits), lost)
        return 0 if self._last_damage is not None and self._last_damage[1] > lost else lost

    def _forget_destroyed(self, index: Optional[int] = None) -> None:
        """A creature destroyed outright no longer waited on (INDEX), or none (a fight over, a game loaded)."""
        if index is None:
            self._destroyed.clear()
            self._destroyed_at.clear()
        else:
            self._destroyed.pop(index, None)
            self._destroyed_at.pop(index, None)

    def _poison_taken(self, index: int, lost: int, now: float) -> int:
        """The poison's damage in a fall of LOST HP when a Poisoner's poison is due on the creature
        (queued in the last POISON_WAIT seconds) and the fall is the poison, or the poison and the
        first weapon hits waiting; else 0. A hit lands at once, its poison about 0.5 s later: a fall
        the first waiting hits make up is theirs when they are no newer than the oldest poison due."""
        due = [at for at in self._poison_due.get(index, []) if now - at <= POISON_WAIT]
        self._poison_due[index] = due
        amount = game.POISON_DAMAGE[kits.POISON_POWER]
        if not due or lost < amount:
            return 0
        entry = self._hits.get(index, {})
        hits = entry.get("hits", [])
        times = entry.get("times", [])[-len(hits):] if hits else []
        if times and times[0] <= due[0] and self._hits_prefix(hits, lost):
            return 0  # (a hit as old as the poison or older lands first: its own poison comes after it)
        if lost != amount and not self._hits_prefix(hits, lost - amount):
            return 0
        due.pop(0)
        return amount

    def _hit(self, target: int, damage: int, now: float) -> None:
        """A weapon hit's damage rolled against TARGET: to be seen in its HP."""
        entry = self._hits.setdefault(target, {"hits": [], "at": now, "hp": self._hp.get(target)})
        entry["hits"].append(damage)
        entry["turn"] = self.game.whose_turn()
        entry.setdefault("times", []).append(now)  # (each hit's: the hits are taken from the front)
        entry["at"] = now

    def _stoneskin_stopped(self, combatant: Optional[int], now: float) -> bool:
        """A Stoneskin charge used on COMBATANT just after a weapon hit's damage roll on it: the game's
        Stoneskin stopped that blow (74DC0h: crushing, edged or pointed damage), so its roll is taken off
        the hits still to be seen in the creature's HP (else a power riding the blow, the Rampager's acid,
        read as so much acid and so much from the hit)."""
        index = self.game.combatant_creature(combatant) if combatant is not None else None
        entry = self._hits.get(index) if index is not None else None
        if not entry or not entry["hits"] or now - entry["at"] >= HIT_WAIT:
            return False
        self._retire_last_hit(index)
        return True

    def _retire_last_hit(self, target: int) -> None:
        """Drop the newest hit on TARGET (a dodged missile's damage roll), keeping the earlier hits still to
        be seen in its HP and their times (Codex #700), and the wait for its HP from the newest of them (#706)."""
        entry = self._hits.get(target)
        if not entry:
            return
        if entry["hits"]:
            entry["hits"].pop()
        if entry.get("times"):
            entry["times"].pop()
        if not entry["hits"]:
            del self._hits[target]
        elif entry.get("times"):
            entry["at"] = entry["times"][-1]  # (the wait runs from the newest hit left, not the dodged one: #706)

    def _power_first(self, index: int, lost: int) -> bool:
        """Whether a fall of LOST HP is the last spell damage rolled and not the weapon hits still waiting: a weapon's
        own power (Shocking Grasp's 8) comes off after its blow, when the other hand's hit may be rolled already. That
        hit of 17 read "(-8: 8 of the 17 rolled)", and its own 17 "from Poison" (2026-12-24)."""
        hits = self._hits.get(index, {}).get("hits", [])
        return bool(hits and self._recent_damage and 0 < lost == self._recent_damage[-1][1]
                    and lost < min(hits) and not self._weapon_reason(index))

    def _passed_over(self, index: int) -> int:
        """How many of the first hits waiting on creature INDEX were struck in a turn that ended with its HP as they
        were (unhurt's look): the game takes a hit's HP off before the next turn, so they took none (issue 2097)."""
        entry = self._hits.get(index) or {}
        hits, passed = entry.get("hits", []), entry.get("passed")
        if passed is None or not hits:
            return 0
        return sum(at <= passed for at in entry.get("times", [])[-len(hits):])

    def _hits_seen(self, index: int, lost: int, hp: int, spell: bool = False) -> Tuple[int, str, List[int]]:
        """_waiting_hits' answer, the hits of earlier turns that took nothing told first: a fall is the later hits', or a
        SPELL's being cast. With neither, or a fall of just what those hits rolled, a slow game may take their HP off only now."""
        entry, passed = self._hits.get(index), self._passed_over(index)
        over: List[int] = []
        if entry and lost and passed and (spell or passed < len(entry["hits"])) \
                and (hp <= 0 or not self._hits_prefix(entry["hits"][:passed], lost)):
            over = entry["hits"][:passed]
            del entry["hits"][:passed]
            if not entry["hits"]:
                del self._hits[index]
        taken, note, unhurt = self._waiting_hits(index, lost, hp)
        return taken, note, over + unhurt

    def _waiting_hits(self, index: int, lost: int, hp: int) -> Tuple[int, str, List[int]]:
        """The weapon hits a fall of LOST HP (to HP) took in, in the order they landed: (their
        damage, a note when one did less than its roll: resisted, and the hits before them that
        took none: immune, when the fall is just the later ones')."""
        entry = self._hits.get(index)
        if not entry:
            return 0, "", []
        hits, taken, note = entry["hits"], 0, ""
        if hp <= 0:  # (down: whatever was rolled, its HP ran out)
            del self._hits[index]
            return min(sum(hits), lost), "", []
        unhurt = []
        # Two halved blows can take more than the smaller roll alone. Match
        # the whole loss before consuming that roll as an unreduced hit.
        if lost and len(hits) > 1 and sum(n // 2 for n in hits) == lost \
                and self._weapon_reason(index) == monsters.HALF_REASON:
            del self._hits[index]
            return lost, f": {lost} of the {sum(hits)} rolled, {monsters.HALF_REASON}", []
        if lost and len(hits) <= HITS_MATCHED and not self._hits_prefix(hits, lost) \
                and self._weapon_reason(index) != monsters.HALF_REASON:  # (halved hits match nothing whole)
            match = self._hits_matching(hits, lost)
            if match is not None:  # (the fall is these hits exactly: the ones passed over took none)
                last = max(match)
                unhurt = [hits[i] for i in range(last) if i not in match]
                taken = lost
                del hits[:last + 1]
                if not hits:
                    del self._hits[index]
                else:
                    entry["hp"] = hp
                return taken, note, unhurt
        while hits and lost - taken >= hits[0]:
            taken += hits.pop(0)
        if hits and not taken and lost:  # (less than the hit)
            reason = self._weapon_reason(index)
            if reason and len(hits) > 1:  # (all of them cut down alike, seen as one fall)
                rolled, hits[:] = sum(hits), []
            else:
                rolled = hits.pop(0)
            taken = lost
            note = f": {lost} of the {rolled} rolled" + (f", {reason}" if reason else "")
        if hits:
            entry["hp"] = hp
        else:
            del self._hits[index]
        return taken, note, unhurt

    @staticmethod
    def _hits_prefix(hits: List[int], lost: int) -> bool:
        """Whether the first hits, in order, add up to LOST exactly."""
        total = 0
        for damage in hits:
            total += damage
            if total == lost:
                return True
        return False

    @staticmethod
    def _hits_matching(hits: List[int], lost: int) -> Optional[Tuple[int, ...]]:
        """The places of hits adding up to LOST exactly, the set ending soonest (fewest hits
        passed over), or None."""
        best = None
        for size in range(1, len(hits) + 1):
            for places in itertools.combinations(range(len(hits)), size):
                if sum(hits[i] for i in places) == lost and (best is None or max(places) < max(best)):
                    best = places
        return best

    def unhurt(self, now: float, force: bool = False) -> List[str]:
        """Weapon hits that took no HP (HIT_WAIT seconds on with the turn passed to another, HIT_WAIT_MOST
        without, HIT_WAIT_UNKNOWN when nothing the target has explains it, or FORCE: a new round): the target immune to the weapon, or protected (Stoneskin...).
        The game takes the HP off before the next turn, but on a busy machine that is later than HIT_WAIT
        (up to 2.21.7 "takes none of the 17 damage", then "(-17)")."""
        out = []
        for index, entry in list(self._hits.items()):
            turn = self.game.whose_turn()  # (read before the HP: the turn had passed already as they were read)
            if turn is not None and turn != entry["turn"] and entry["hp"] is not None:
                rec = self.game.creature(index)
                if len(rec) >= 2 and struct.unpack_from("<h", rec, 0)[0] == entry["hp"]:
                    entry["passed"] = now
            if not force:
                waited = now - entry["at"]
                if waited < HIT_WAIT:
                    continue
                if waited < HIT_WAIT_UNKNOWN and self.game.whose_turn() == entry["turn"] \
                        and (waited < HIT_WAIT_MOST or not self._weapon_reason(index)):
                    continue
            del self._hits[index]
            rec = self.game.creature(index)
            hp = struct.unpack_from("<h", rec, 0)[0] if len(rec) >= 2 else None
            if hp is None or hp <= 0 or (entry["hp"] is not None and entry["hp"] != hp):
                continue  # (its HP did go down, or it's gone: not unhurt)
            reason = self._weapon_reason(index) or "a protection or resistance took it"
            rolled = sum(entry["hits"])
            out.append(f"  {self.game.creature_name(index)} takes none of the {rolled} damage: {reason}")
        return out

    def _kind_tables(self) -> monsters.MonsterTables:
        """The monster kinds' table, read once."""
        if self._tables is None:
            self._tables = monsters.MonsterTables(self.guest.read, self.game.load_seg)
        return self._tables

    def _weapon_reason(self, index: int) -> Optional[str]:
        """What the creature's defences say about weapons, if anything."""
        if index < game.PARTY_SIZE:  # (a druid's beast)
            return shapeshift.BEASTS[self._shape.live[index]].proof or None if index in self._shape.live else None
        try:
            d = monsters.creature_defences(self.game, self._kind_tables(), index)
        except (struct.error, IndexError, ValueError):
            return None
        return monsters.weapon_reason(d) if d is not None else None

    def _damage_source(self, lost: int, killed: bool = False,
                       target: Optional[int] = None) -> Tuple[Optional[int], str]:
        """The spell an HP loss of LOST came from: a recent roll it matches, whole or halved (taken
        off the list), the spell being cast's first, the latest first, else the spell being cast. A
        loss that KILLED is the HP that was left, so any roll as big matches it (a Fireball's 38 on a
        foe with 21 left read "takes 21 from Ice Storm", an earlier round's unmatched roll of 21,
        2026-12-07). A power's fixed damage (a monster's poisoned hit, a Poisoner's, the rampager's
        acid: no dice, only a flat amount, _fixed_damage) is its own, whole, halved by a save or, one
        that killed, as much as was left; its save the latest: no roll to match (an earlier spell's
        unmatched roll of 40 read the acid's 20 as "from Fireball", 2026-12-14). A roll the game doubles
        on TARGET (the combatant hit: Magical Stone against an undead, damage_doubled_by) matches twice
        its size, before any other spell's: a stone's 3 doubled to 6 once read as an older unmatched 6
        (Codex's review of PR 1212)."""
        self._source_rolled = None
        fixed = self._fixed_damage(self._spell_id)
        if fixed and (lost in (fixed, fixed // 2) or (killed and lost <= fixed)):
            return self._spell_id, self._spell_name
        def doubles(spell: int) -> bool:
            return target is not None and bool(self.game.damage_doubled_by(target, spell))
        tests = [lambda spell, rolled: lost in (rolled, rolled // 2),
                 lambda spell, rolled: lost == 2 * rolled and doubles(spell)]
        if killed:
            tests.append(lambda spell, rolled: lost <= (2 * rolled if doubles(spell) else rolled))
        for ours in (True, False):
            for matches in tests:
                for i in range(len(self._recent_damage) - 1, -1, -1):
                    spell, rolled = self._recent_damage[i]
                    if (spell == self._spell_id) == ours and matches(spell, rolled):
                        del self._recent_damage[i]
                        self._source_rolled = rolled
                        return spell, self.game.spell_name(spell)
        return self._spell_id, self._spell_name

    def _fixed_damage(self, spell: Optional[int]) -> Optional[int]:
        """SPELL's damage if it is a flat amount, the same every time (its record's dice none, its
        bonus the same at every level: the monsters' poisons and acid), else None."""
        if spell is None:
            return None
        try:
            rule = self.game.spell_damage(spell)
        except (struct.error, IndexError, ValueError, TypeError, AttributeError, OSError):
            rule = None
        if rule is None or rule.base_dice or rule.step_dice or rule.step_bonus <= 0 or not rule.flat():
            return game.POISON_DAMAGE.get(spell)  # (no record read: the poisons' known amounts, as before)
        return rule.step_bonus

    def _thing_casts(self, spell: Optional[int]) -> str:
        """"a trap's " when the last cast of SPELL was a thing's on the map (a chest's, a door's: the log had only
        "takes 18 from Magic Missile", 2026-12-28), else ""."""
        caster, cast = self._cast
        if spell is None or cast != spell or caster is None or self.game.combatant_creature(caster) is not None:
            return ""
        return "a trap's "

    def _spell_cast(self, spell: Optional[int], now: float) -> None:
        """A spell is taking effect: HP changes for the next few seconds are its doing."""
        if spell is not None:
            self._unreached.rolled(spell)
            self._spell_name = self.game.spell_name(spell)
            self._spell_id = spell
            self._spell_until = now + SPELL_WINDOW
            if not any(self._spell_name in cures for cures in self._rest_cures.values()):
                self._rest_cures.clear()  # (kept for a rest's own cure: its dice come here too, and a Heal cast just before
                # it on someone else read "from Cure Light Wounds", 2026-12-28)

    def area(self) -> Optional[int]:
        """The map the party is on, or None while it can't be read."""
        try:
            return self.game.region()
        except (struct.error, IndexError, ValueError, OSError):
            return None

    def speaker(self, portrait: Optional[int], area: Optional[int] = None, said=None) -> str:
        """Who a dialogue portrait belongs to, as far as is known, in either game (the sequel's portraits
        speakers.RAV_PORTRAITS + its number): the name the player gave, the one who has it on AREA if that is a
        map of ours (speakers.on_new_map), the one of a shared face's people whose words SAID holds (speakers.told: what
        has a text and the replies offered, a DialogueEntry or a journal.Entry; narration under a face left there is
        no one's), the face's one person (speakers.named) or its role (speakers.shared), the name the Loader learned;
        else "Portrait N", the game's N."""
        if said is not None and writing(said.text) is not None:
            return speakers.WRITTEN
        if portrait is None:
            return "(no portrait)"
        if portrait == 0 or said is not None and speakers.narrated(portrait, said.text, said.replies):
            return speakers.NARRATION
        return (self.speaker_names.get(portrait) or speakers.on_new_map(portrait, area)
                or said is not None and speakers.told(portrait, said.text, said.replies, area)
                or speakers.named(portrait) or speakers.shared(portrait) or self.learned_speakers.get(portrait)
                or f"Portrait {speakers.number(portrait)}")

    def _follow_talk(self, rec) -> None:
        """Learn portraits' names: a conversation (the window opening to CLOSE) that shows a single
        face, started on a named creature, is that creature talking. With several faces (a scene
        where others speak too) it can't be told who is who, so nothing is learned. A speech with no
        replies for the party may be a script's that isn't started on its speaker (Kurzak's call
        to the arena, while the Trustee's rounds were the script running: "Portrait 5 is
        Trustee", 2026-11-05): from one, a name is learned only when that creature stands beside
        the party (NEAR_SPEAKER: Legcrusher fetching it); a talk with replies teaches its name from
        anyone on the screen (SEEN_SPEAKER), and puts a wrong one right. Someone who speaks first as
        the party comes near leaves an older script's creature as the one started on: the giant
        chief was learned as a "Silt Spawn" 43 squares away (played, 2026-12-22)."""
        if rec.kind == KIND_PORTRAIT:
            if self._talk is None:
                try:
                    target, far = self.game.talk_target(), self.game.talk_target_distance()
                except (struct.error, IndexError, ValueError):
                    target, far = None, None
                near = far is not None and far <= NEAR_SPEAKER
                self._talk = {"portraits": set(), "with": target, "replies": False, "near": near,
                              "seen": far is None or far <= SEEN_SPEAKER}
            if rec.value:
                self._talk["portraits"].add(rec.value)
        elif rec.kind == KIND_SHOW_REPLIES and self._talk is not None:
            self._talk["replies"] = True  # (a talk the party answers: one started on its speaker)
        elif rec.kind == KIND_TEXT and rec.text == "CLOSE" and self._talk is not None:
            talk, self._talk = self._talk, None
            if len(talk["portraits"]) == 1 and talk["with"] and (talk["near"] or talk["replies"] and talk["seen"]):
                portrait = next(iter(talk["portraits"]))
                if speakers.named(portrait) or speakers.shared(portrait) or speakers.on_new_map(portrait, self.area()):
                    pass  # known already (the Announcer calls out mid-fight, "started on" a fighter), or several people's
                elif self.learned_speakers.get(portrait) != talk["with"]:
                    self.learned_speakers[portrait] = talk["with"]
                    self._new_speakers[portrait] = talk["with"]

    def take_speakers(self) -> Dict[int, str]:
        """Portrait names learned since the last call."""
        out, self._new_speakers = self._new_speakers, {}
        return out

    _remember_retry = 0.0  # (when what settings.json refused is tried again)

    def save_learned(self, add_speakers, set_picked, get_picked=None) -> Tuple[Dict[int, str], bool]:
        """The portrait names learned and the pockets tried since the last call, saved with
        ADD_SPEAKERS and SET_PICKED (launch's: settings.json; the latter also given the list as it was here). A save that fails (OSError: the file
        held by an antivirus or a backup) is kept for the next call, not lost (a pocket forgotten
        could be picked again). While the saved list of pockets isn't known (load_picked), it is
        read with GET_PICKED (strict: OSError if it can't be read; every couple of seconds) and
        merged before anything is saved. The names saved, and whether anything failed."""
        failed = False
        if _REFUSED and time.monotonic() >= self._remember_retry:
            _remember({})
            self._remember_retry = time.monotonic() + REMEMBER_AGAIN
        if not self._picked_known and get_picked is not None and time.monotonic() >= self._picked_retry:
            try:
                self._merge_picked(get_picked())
            except OSError:
                self._picked_retry = time.monotonic() + 2.0
        learned = self.take_speakers()
        if learned:
            try:
                add_speakers(learned)
            except OSError:
                self._new_speakers = {**learned, **self._new_speakers}
                learned, failed = {}, True
        picked = self.take_picked()
        if picked is not None:
            try:
                set_picked(picked, self._picked_saved)
                self._picked_saved = picked
            except OSError:
                self._picked_changed, failed = True, True
        return learned, failed

    def _watch_reply(self) -> None:
        """Note a reply the game has begun to flash (the stats thread's look every millisecond,
        under _stats_lock): Dark Sun Recompiled flashes one for about 7 ms where DOSBox takes 30-40,
        and the main loop's passes, 20 ms and more apart, missed most of them (2026-11-29)."""
        if self.game is None:
            return
        chosen, before = self.game.reply_chosen(), self._reply
        self._reply = chosen
        if chosen is not None and chosen != before and chosen[1]:
            self._replies.append(chosen)

    def _reply_choice(self) -> List[Union[str, int]]:
        """The player's answers since the last look, once each: the text of a reply seen flashed, and of one whose flash was
        missed its number, from the sum that stays (game.REPLY_SUM). One still flashing is told when it is over."""
        with self._stats_lock:
            self._watch_reply()
            if self._reply is not None:
                return []
            total, before = self.game.replies_sum(), self._replies_sum
            self._replies_sum = total
            seen, self._replies = self._replies, []
        picked: List[Union[str, int]] = [text for _, text in seen]
        if before is not None and total != before:
            missed = (total - before - sum(n + 1 for n, _ in seen)) & 0xFF
            if missed:
                picked.append(missed)
        return picked

    def _say(self, entries: List[DialogueEntry]) -> None:
        """What the game said, into the talk; a list of replies is kept for its answer."""
        for entry in entries:
            if entry.replies:
                self._offered, self._asked = entry.replies, True
        self._dialogue += self._not_ours(entries)

    def _answer(self, picked: List[Union[str, int]]) -> None:
        """The answers PICKED (_reply_choice), after what was still waiting to be told; a number is the last list's."""
        if not picked:
            return
        self._say(self.dialogue.flush())
        self._asked = False
        texts = [self._offered[p - 1].strip() if 0 < p <= len(self._offered) else "" for p in picked if isinstance(p, int)]
        texts = [p for p in picked if isinstance(p, str)] + texts
        self._dialogue += self._not_ours([DialogueEntry(None, chosen=text) for text in texts if text])

    def take_dialogue(self) -> List[DialogueEntry]:
        """Dialogue that has come in since the last call (lines() collects it)."""
        out, self._dialogue = self._dialogue, []
        self.itemwatch.remember_talk(out)
        if any(e.text and pehtuclchest.NEEDLE_SPRUNG in e.text for e in out):
            self._needle_at = time.monotonic()
            self._needle_check()
        return out

    def _needle_check(self) -> None:
        """Pehtucl's chest's needle sprung (its narration) and the party's best at find/remove traps
        rolling a success to avoid it (the game's trap roll, the same moment, either first): the
        needle's flag (pehtuclchest.DISARMED) set, which the chest's script then tells after its click. The game shows nothing when a
        trap is avoided, and a needle that sprang and hurt no one read as no trap at all."""
        needle, avoided = getattr(self, "_needle_at", None), getattr(self, "_avoided_at", None)
        if needle is None or avoided is None or abs(needle - avoided) > NEEDLE_WINDOW:
            return
        self._needle_at = self._avoided_at = None
        try:
            if self.game.flags_ready():
                self.game.set_flag(pehtuclchest.DISARMED)  # (clear while the needle springs: the script tells it)
        except (OSError, struct.error, IndexError, ValueError):
            pass

    def _festival_pass(self) -> List[str]:
        """ "Today is 1 Dessalia, the first day of the festival.": once for each day of the Merchants' Calendar
        that keeps a festival (tyrcalendar.festival_line), the first look on it, the clock passing into it or
        a game loaded on it; nothing on the creation screen (no clock). Each look keeps the game's number
        festivals.NUMBER at the day's festival, for the scripts (festivals.mark)."""
        from . import festivals, tyrcalendar
        clock = self.game.game_time() if self.game is not None else None
        if clock is None:
            return []
        if getattr(self.game, "timed_stalls", None):
            from . import areaweather
            areaweather.shutters(self, clock)
        self._festival_mark(clock)  # (the day's festival in the game's number, for the scripts)
        self.festival_on = festivals.value(clock, getattr(self.game, "sequel", False)) != 0
        self._festival_shops()
        today = tyrcalendar.day_count(clock)
        if today == self._festival_day:
            return []
        self._festival_day = today
        line = tyrcalendar.festival_line(clock, getattr(self.game, "sequel", False))
        return [line] if line else []

    def _festival_mark(self, clock: int) -> None:
        """festivals.NUMBER at CLOCK's festival (festivals.mark; RavDiceLog: through its read-only guest)."""
        from . import festivals
        festivals.mark(self.game, clock)
        if getattr(self.game, "night_words", None) or getattr(self.game, "star_words", None):
            from . import areaweather
            areaweather.mark(self.game, clock)

    def _festival_shops(self) -> None:
        """The shops' festival discount (prices.FESTIVAL_STEPS): DSCLOG's FESTIVAL_DAY, FIRE_SUNS' bit 7, which
        _kit_tick writes with the fire priests' bits (RavDiceLog: DSCLOG2's FESTIVAL_DAY)."""

    def _natural_aging(self) -> List[str]:
        """Each party member a year older on each of its birthdays the game's clock passes from one
        look to the next (aging.birthdays), and the clock's years counted in the game's own flags
        (aging.natural_years_due: Restore Youth's floor; a save keeps them). Only on a steady look:
        the same party as the last, the clock on by no more than NATURAL_JUMP, and the count as the last
        look left it (a game being loaded may have its flags before its clock, or its clock before
        its sheets, for a moment); any other waits for the next."""
        clock = self.game.game_time()
        if clock is None or not self.game.flags_ready():
            return []
        if self._map_loads():  # (a trip's hours pass as the map is read in, and the party's sheets are put back after
            return []           # them: a year given now was told, then lost. The last look's clock is kept)
        party, counted = self.game.party_signature(), aging.counted_years(self.game)
        last, self._aging_at = self._aging_at, (party, clock, counted)
        if last is None or last[0] != party or not 0 <= clock - last[1] <= NATURAL_JUMP or last[2] != counted:
            return []
        # (the birthdays and the count a whole: a write refused part way puts back those made before it,
        # and the next look, from the last one's clock again, finds them still due, #909)
        from .guestmem import undone_on_error
        try:
            with undone_on_error(self.game.guest):
                out = aging.birthdays(self.game, last[1], clock)
                aging.natural_years_due(self.game, clock // aging.YEAR)
        except aging.ShortRead:  # (a record read short: the pass undone, tried again from the last clock)
            self._aging_at = last
            return []
        except Exception:
            self._aging_at = last
            raise
        self._aging_at = (party, clock, aging.counted_years(self.game))  # (its own count: still steady)
        return out

    def _mend_saves(self) -> List[str]:
        """Once a game is loaded (RULE_ADND_TABLES): the party's saves as the game's routine would put
        them now (savemend.py), a line for each member whose saves changed. Not on the creation screen
        (its own) or in a fight; a load waits for the next pass that is neither."""
        gd = self.game
        if not gd.rules & game.RULE_ADND_TABLES or self._saves_mended_at == self._party_changed_at:
            return []
        if aging._creating(gd) or gd.in_combat():
            return []
        self._saves_mended_at = self._party_changed_at
        return self._told_once(savemend.mend(gd))

    def _book_moves(self) -> List[str]:
        """The party's movement as the books have it for their races (bookmoves.py): a new character's, an old save's,
        one who joins. In a fight too (the sequel's new game opens with one), but for a druid in a beast's shape."""
        gd = self.game
        if gd is None or aging._creating(gd):
            return []
        return self._told_once(bookmoves.mend(gd, self._shape.live))

    def _told_once(self, lines: List[str]) -> List[str]:
        """LINES without those told before: CREATE CHARACTERS' ADD list reads its characters into the
        party each time it opens, and one never aged (the game's own Borzak) is aged and mended there
        again each time, its record in the roster staying as it was."""
        told = self.__dict__.setdefault("_lines_told", set())
        new = [line for line in lines if line not in told]
        told.update(new)
        return new

    def _empty_lists(self) -> List[str]:
        """Once a game is loaded (and as the log attaches): every creature's empty item list given back
        as the game does (ring.mend_empty_lists), those an earlier Loader left in the save, which could
        stop the game for good where a script looks at the party's items (Daaki's slave pens door,
        2026-12-06). Not on the creation screen; the game busy with its lists (ItemsBusy): the next pass."""
        gd = self.game
        if gd is None or self._empty_lists_at == self._party_changed_at or aging._creating(gd):
            return []
        names = ring.mend_empty_lists(gd)
        self._empty_lists_at = self._party_changed_at
        return [f"{name}'s empty item list given back (an earlier Loader's)" for name in names]

    def _party_check(self, now: float) -> bool:
        """True for a while after the party changes (a game was loaded): what's there is not news."""
        date = time.time()
        party, clock = self.game.party_signature(), self.game.game_time()
        back = clock is not None and self._party_clock is not None and clock < self._party_clock
        title, self._at_title = self._at_title, self.game._word(quicksave.SCREEN_IS) == quicksave.AT_TITLE
        if title and not self._at_title:
            # A game loaded from the title menu, after a lost fight or RESTART: the clock is 0 there, so it never went back, and the
            # party's names are the same (the loss of XP was told as Tezral's own, 550, and the area autosaved again)
            back = True
        if clock is not None:  # (its own: _forget_undone_picks has read the clock this pass already)
            self._party_clock = clock
        joined = party != self._party and not self._map_loads() and not self._map_read  # (someone who came or left on the map)
        if self._save_read(party != self._party or back, clock, now, date):  # (the same party loaded again: its clock goes back)
            if back or not joined:
                self._panel.log.clear()  # (the last game's lines are none of this one's)
                self._panel.first = self._fight_at = None
                self._game_read_at = now
            self._party, self._party_changed_at = party, now
            self.game._light_region = None
            self._forget_destroyed()  # (a game loaded: its creatures aren't the ones destroyed)
            self._tally_drop()
            self.round_order = []  # (nor is the round in view its own: round_status, till one is rolled)
            self._spell_until = 0.0  # (nor a spell rolled before it the doing of hit points changed after)
        if self._missed_at is not None and now != self._missed_at:
            # (the pass that saw it may itself have been held up since its NOW was read, its LOAD_SETTLE gone by the next one:
            # the save's hit points were told as wounds)
            if self._party_changed_at == self._missed_at and now - self._missed_at >= LOAD_SETTLE:
                self._party_changed_at = now
            self._missed_at = None
        if now - self._party_changed_at < LOAD_SETTLE:
            if self.tracker:
                self.tracker.reset()
            self.defilers.reset()
            self.champions.reset()
            self.people.reset()
            self.celgor.reset()
            self.itemwatch.reset()
            return True
        return False

    def _items_pass(self, now: float) -> List[str]:
        """The party's items looked at (itemwatch.py), but while a map is read: whether it is another saved game's, with
        other gear, is known once it is there (_party_check)."""
        if self.game is not None and self._map_loads():
            return []
        # Allow another look if a gift followed the dialogue window closing.
        last = self.dialogue.last_at
        talking = self._talk is not None or (last > 0 and now - last <= 2.0)
        return self.itemwatch.check(self.game, now, self._settings, talking=talking)

    def _stand_still(self) -> None:
        """A loaded game's party left where it was saved (formation.py). In the stats thread: a load in play leaves a
        fifth of a second from the party's places read to the map, less than some of the main loop's passes take."""
        try:
            if self.game is not None and formation.reading(self.game) and self._same_game():
                formation.keep(self.game)
        except (struct.error, IndexError, ValueError, game.TableGone):  # (half read: the next look)
            pass

    def _buy_pass(self, now: float) -> List[str]:
        """A purchase told as it is made (purchases.py): every pass, for the price is what the money falls by."""
        return self.itemwatch.bought(self.game, now) if self.game is not None else []

    def _map_loads(self) -> bool:
        """The game is reading a map in, for a way out or a saved game: the party's records hold an older
        copy of it for a while, which is no news."""
        return self.game._word(quicksave.SCREEN_IS) == quicksave.MAP_LOADS

    def _another_saves_map(self, now: Optional[Tuple[int, int]]) -> bool:
        """Whether NOW, the clock and the region once a map is read, is another saved game's, by what they were at the
        last look before: the clock moved on by other than whole hours, which a road or a rest puts on it (ROADS), or
        the same region read again with no hour gone. Whether or not a window was up: F9's LOAD window can be up with
        SCREEN_IS still 1 (quicksave.Layout.hide_log)."""
        if now is None or self._before_map is None:
            return False
        gone = now[0] - self._before_map[0]
        return gone % ROAD_HOUR > READ_LEAST or gone < ROAD_HOUR and now[1] == self._before_map[1]

    def _load_missed(self, place: Optional[Tuple[int, int]], now: float) -> bool:
        """Whether a saved game was read in since the last look with its map's reading missed (MAP_LOADS lasts 0.04 to 0.6
        seconds, and the Loader may be held up longer), by PLACE, the clock and the region at NOW: the clock moved on by
        more than it runs in the time between the two looks (CLOCK_RUNS). Not a road's or a rest's whole hours, nor a wait
        until an hour of the day, which ends on the hour. Up to 3.0.8 the later save's XP was paid as the party's gain,
        with the prime requisites' bonus (issue 2122)."""
        last, self._looked_at = self._looked_at, now
        before, self._fight_seen = self._fight_seen, self.game.in_combat()
        if last is None or place is None or self._before_map is None:
            return False
        spent, gone = max(now - last, 0.0), place[0] - self._before_map[0]
        if gone <= 0:  # (back: _party_check sees that one by itself)
            return False
        if before or self._fight_seen:
            return gone > FIGHT_RUNS + FIGHT_ROUND * spent
        most = READ_LEAST + FIGHT_ROUND + CLOCK_RUNS * spent  # (a round: a fight's first or last, its flag seen or not)
        return gone % ROAD_HOUR > most and place[0] % ROAD_HOUR > most

    def _save_loaded(self, place: Optional[Tuple[int, int]], now: float, date: float) -> bool:
        """Whether the clock went on by more than it runs since the last look, the party's XP is another, and a save older than
        that look has both (loadedsave.py): a load that _load_missed takes for a wait, a road or a fight's rounds (issue 2122).
        DATE: the computer's clock before this look. Asked before _load_missed, which sets _looked_at."""
        last, self._look_date = self._look_date, date
        if last is None or self._looked_at is None or place is None or self._before_map is None or self.tracker is None:
            return False
        ran = CLOCK_RUNS * (max(now - self._looked_at, time.time() - last, 0.0) + LOOK_SLACK)
        return (place[0] - self._before_map[0] > ran and self.tracker.another_save()
                and loadedsave.loaded(self.game, self.quicksave, self._quick_dir, place[0], ran, last))

    def _save_read(self, known: bool, clock: Optional[int] = None, now: float = 0.0, date: float = 0.0) -> bool:
        """Whether a saved game was read in: KNOWN (_party_check's names and clock), or seen by the CLOCK (_another_saves_map),
        or by the party's XP changed over a map read straight from a window (LOAD): the same party's save with a
        later clock (up to 2.21.7 its XP was told as the party's own gain or loss at its next kill, a gain
        with the prime requisites' bonus on it). One known while its map is read is said again once the
        map is there: the party's records are an older copy till then, for longer than LOAD_SETTLE. One whose map's
        reading no look caught: _load_missed, and _save_loaded by the save's file. DATE: that one's."""
        if self._map_loads():
            self._map_read, self._map_save = True, self._map_save or known
            return known
        window, self._screen_seen = self._screen_seen == quicksave.WINDOW_UP, self.game._word(quicksave.SCREEN_IS)
        place = None if clock is None else (clock, self.game.region())
        filed = self._save_loaded(place, now, date)
        missed = self._load_missed(place, now) or filed
        if missed:
            self._missed_at = now
        other, self._before_map = self._another_saves_map(place), place
        if not self._map_read:
            return known or missed
        known, self._map_read, self._map_save = known or self._map_save, False, False
        return known or other or filed or window and self.tracker is not None and self.tracker.another_save()

    # ---- effects (spells and powers on creatures) ------------------------------

    def count_charges(self, entries: Sequence[Entry]) -> None:
        """The charges these entries use, by (combatant, effect): by the time they are read, the
        effects' records show them all used, so each charge's line adds back those still to come."""
        self._charges_ahead = {}
        if self.game is not None:  # (and the effects with charges now, for _overlay_charge)
            held = {(effect.owner, effect.id) for effect, charges, _ in self.game.effects_left() if charges}
            self._charged, self._charged_before = held, self._charged
            for effect, spell in self.game.effect_spells():  # (kept: the last charge takes the record)
                if (effect.owner, effect.id) in held:
                    self._charge_spells[(effect.owner, effect.id)] = spell
        for e in entries:
            charge = (e.parent_code.startswith(CHARGE_USED_RETURN)
                      or self._overlay_charge(e, e.arg(6) or 0, e.arg(8) or 0))
            if (charge and e.parent_arg(6) is not None
                    and e.parent_arg(8) not in (None, ACID) and (e.arg(6) or 0) > 0):
                key = (e.parent_arg(6), e.parent_arg(8))  # (each charge's 2d4: one entry a die)
                self._charges_ahead[key] = self._charges_ahead.get(key, 0) + 1 / e.arg(6)

    def _overlay_charge(self, e: Entry, count: int, sides: int) -> bool:
        """The charge routine's 2d4 when the overlay manager has swapped its return address for an
        INT 3Fh stub (so CHARGE_USED_RETURN can't be matched): its arguments are still (creature,
        effect), an effect that creature has charges of, or had at the last poll (the last charge
        removes it). A spell's duration roll behind the same stub has (spell, level) there."""
        if not e.parent_code.startswith(OVERLAY_TRAP) or (count, sides) != (2, 4):
            return False
        key = (e.parent_arg(6), e.parent_arg(8))
        return key in self._charged or key in self._charged_before

    def _charges_after(self, owner: int, eid: int) -> int:
        """The charges on OWNER's effect EID once this charge is used. The record shows every
        charge used up to the poll, so the ones still to be told of in this poll's entries are
        added back."""
        key = (owner, eid)
        ahead = max(round(self._charges_ahead.get(key, 1)) - 1, 0)
        self._charges_ahead[key] = ahead
        return (self.game.charges_left(owner, eid) if self.game is not None else 0) + ahead

    def _name(self, combatant: int) -> str:
        """A combatant's name, remembered for when the fight is over."""
        name = self.game.combatant_name(combatant)
        if name != "?":
            self._names[combatant] = name
        return self._names.get(combatant, name)

    def _struck(self, combatant: int) -> str:
        """Whom or what a blow is struck at: one who fell and is gone by now by the name they fought under."""
        name = self.game.combatant_name(combatant)
        if name == "?":
            name = next((n for c, n, _ in self.round_order if c == combatant), None) or self.game.target_name(combatant)
        return name

    def _prayer_rule(self, eff: game.Effect) -> Optional[str]:
        """What a Prayer does for the one it is on: +1 for its caster's side, -1 for the other. None for any other effect."""
        if eff.id != game.EFFECT_PRAYER:
            return None
        sides = []
        for thing in (eff.owner, eff.caster):
            index = self.game.combatant_creature(thing)
            side = self.game.side_of(self.game.creature(index) if index is not None else b"")
            if side is None:
                return None
            sides.append(side)
        return ("+1" if sides[0] == sides[1] else "-1") + " to hit, damage and saves"

    @staticmethod
    def _no_giver(eff: game.Effect, spell: int) -> game.Effect:
        """EFF as its line has it. The scripts' own effects (a trap's, a book's) come with no SPELL (-1) and the script's
        number, 0 or 1, as their caster, which are the first two members': nobody gave them, so they are the owner's own
        (Matthias's tome feebleminded Morg and the log had "JohnBoy gives Feebleminded to Morg", 2026-12-27; his own
        Blinking at the Alliance's headquarters, "Zontorra gives Blinking to Matthias", issue 2004). Only the sequel has
        such scripts (22h request 23, 8DE17h: 12 give 0, 4 give 1)."""
        return eff._replace(caster=eff.owner) if spell == -1 and eff.caster in (0, 1) else eff

    def effect_changes(self, now: float = 0.0) -> List[str]:
        """Report starts, ends and replacements, including same-record refreshes of timed effects."""
        current = Counter(self.game.effect_records())
        due = self.game.effect_deadlines() if current else {}
        deadlines = {}
        for record in current:
            eff, _, handle = record
            self._name(eff.owner)
            self._name(eff.caster)
            deadline = due.get((eff.owner, handle))
            if deadline is not None:
                deadlines[record] = deadline
        loading = self._party_check(now)
        if self._map_loads():  # (the party's old copy, and somebody else under each number past it)
            self._effects_map = True
            return []
        if self._effects is None or loading:
            self._effects, self._effect_deadlines, self._effects_map = current, deadlines, False
            return []
        if self._effects_map:  # another map: what the last one's people had ended with it, no news
            self._effects_map = False
            theirs = lambda record: record[0].owner < game.PARTY_SIZE
            self._effects = Counter({r: n for r, n in self._effects.items() if theirs(r)})
            self._effect_deadlines = {r: d for r, d in self._effect_deadlines.items() if theirs(r)}
        told = lambda records: [r for r in records.elements()
                                if not deathrules.ours(self.game, *r) and not self.deaths.keeps(self.game, *r[:2])
                                and not self._carrier(*r[:2])]  # (they say their own)
        # What a bystander's own gear holds on them, with no end, is no news out of a fight: a trader's ring was told
        # whenever he was spoken to (played, 2026-12-28).
        calm = not self.game.in_combat()
        worn = lambda r: calm and r[0].owner >= game.PARTY_SIZE and r[0].caster == r[0].owner and r not in deadlines
        started = [self._no_giver(*r[:2]) for r in told(current - self._effects) if not worn(r)]
        ended = [eff for eff, _, _ in told(self._effects - current)]
        barriers = {e.owner for e, spell, _ in [*current, *self._effects]
                    if (e.id, spell) == (game.MISSILES_EFFECT, game.BARRIER_SPELL)}
        refreshed = []
        for record, previous in self._effect_deadlines.items():
            # The event can briefly disappear while the effect is still active.
            if record in current and deadlines.setdefault(record, previous) != previous:
                refreshed.append(self._no_giver(*record[:2]))
        if refreshed and Counter(self.game.effect_records()) != current:
            # A different caster or spell may have replaced the record during the queue read.
            return []
        self._effects, self._effect_deadlines = current, deadlines
        replaced = {(e.owner, e.id) for e in started} & {(e.owner, e.id) for e in ended}
        replaced.update((e.owner, e.id) for e in refreshed)
        out = []
        by_cast: Dict[Tuple[int, int, bool, Optional[str], bool], List[int]] = {}
        for eff in started + refreshed:
            by_cast.setdefault((eff.caster, eff.id, (eff.owner, eff.id) in replaced, self._prayer_rule(eff),
                                eff.id == game.MISSILES_EFFECT and eff.owner in barriers), []).append(eff.owner)
        new_hastes = {(e.owner, e.caster) for e in started if e.id == game.HASTED_EFFECT}
        for (caster, eid, instead, own_rule, barrier), owners in by_cast.items():
            name = EFFECT_NAMES.get(eid, f"effect {eid}")
            if name in SUFFERED and self.floating_results and self.game.in_combat():
                for owner in owners:
                    self._float(owner, name, labels.RESULT_INK, now)
            targets = ", ".join(self._name(o) for o in owners)
            rule = own_rule or game.effect_rule(eid, self.game.spells_manual())
            if eid == game.CONTROLLED_EFFECT and self.game.effect_from(owners[0], eid, game.CONTROL_BODY_SPELL):
                rule += f", at {game.CONTROL_BODY_TO_HIT} to hit"
            if barrier:
                name, rule = "Inertial Barrier", game.BARRIER_RULE
            if eid == game.EFFECT_FLESH_ARMOR:  # (on its user alone: the power check has set it)
                creature = self.game.combatant_creature(owners[0])
                strength = self.game.flesh_armor_strength(creature) if creature is not None else None
                rule = rule if strength is None else f"AC {10 - strength}, unless the armor is better"
            rule = f": {rule}" if rule else ""
            if eid == game.AFRAID_EFFECT and all(self._turn_target(o) is not None for o in owners):
                rule = ": it flees (the computer controls it; can't attack or cast spells)"  # (TURN_SITE's turning, CHILL_UNDEAD's Chill Touch)
            if instead:  # (the one it had is gone: this one, with its own time, holds from now)
                rule = f", in place of the {'ones they' if len(owners) > 1 else 'one it'} had{rule}"
            if owners == [caster] * len(owners):  # on itself (or from a spell on the ground)
                out.append(f"{name} on {targets}{rule}")
            elif self._name(caster) == "?":  # (a script's own, from a thing with no name: nobody gave it)
                out.append(f"{name} on {targets}{rule}")
            elif eid == 24 and name == "Devouring Brain":  # Wake keeps the effect on the attacker
                for owner in owners:
                    out.append(f"{self._name(owner)} uses {name} on {self._name(caster)}{rule}")
            else:
                out.append(f"{self._name(caster)} gives {name} to {targets}{rule}")
            if eid == game.HASTED_EFFECT:  # (Haste's magical aging)
                for owner in owners:
                    if (owner, caster) not in new_hastes:
                        continue
                    out += self._haste_aging(owner)
        by_end: Dict[int, List[int]] = {}
        for eff in ended:
            if (eff.owner, eff.id) not in replaced:
                by_end.setdefault(eff.id, []).append(eff.owner)
        for eid, owners in by_end.items():
            name = EFFECT_NAMES.get(eid, f"effect {eid}")
            if eid == game.MISSILES_EFFECT and barriers.issuperset(owners):
                name = "Inertial Barrier"
            out.append(f"{name} ends on {', '.join(self._name(o) for o in owners)}")
        return out

    def _carrier(self, eff: game.Effect, spell: int) -> bool:
        """Whether EFF only brings SPELL to its creature, given for no time: no news (the sequel's: ravlog)."""
        return False

    def _haste_aging(self, owner: int) -> List[str]:
        """Haste's magical aging on combatant OWNER, just Hasted (effect_changes; aging.hasted)."""
        creature = self.game.combatant_creature(owner)
        return aging.hasted(self.game, creature) if creature is not None else []

    # ---- describing -----------------------------------------------------------

    def _finish_cure(self, e: Optional[Entry] = None) -> List[str]:
        """Only the very next record can be the extra die, in the dice caller's spell frame."""
        p, self._held_cure = self._held_cure, None
        if p is None:
            return []
        roll = p.roll
        if (e is not None and e.kind == KIND_CURE and e.seq == (roll.seq + 1) & 0xffff
                and (e.ss, e.bp) == (roll.ss, roll.parent_bp)
                and e.arg(8) == roll.parent_arg(8) and e.arg(0x0E) == roll.parent_arg(0x0E)
                and 1 <= e.raw <= p.sides):
            if self._cure_due is not None:  # (counted as 1 until it was known: issue 2025)
                healed, at = self._cure_due
                self._cure_due = healed + e.raw - 1, at
            return [f"{p.line} = [{e.raw}]"]
        return [p.line + " (the kit's die)"]

    def describe(self, e: Entry, show_all: bool = False, now: float = 0.0) -> List[str]:
        """Log lines for `e` (none if it isn't worth showing, or completes later)."""
        self._told_at = now
        out = self._finish_cure(e)
        if e.kind == KIND_CURE:
            return out
        try:
            return out + self._describe(e, show_all, now)
        except Exception as err:  # an unexpected entry must never stop the log
            if show_all:
                out.append(f"rand() = {e.raw}  (at {e.cs:04x}:{e.ip:04x}; could not decode: {err})")
            return out

    def flush(self, now: float, force: bool = False) -> List[str]:
        """Dice that waited long enough without a spell turning up."""
        self._told_at = now
        out = []
        while self._pending and (force or now - self._pending[0].at >= PENDING_SECONDS):
            p = self._pending.pop(0)
            if p.resistance:
                out += self._magic_resistance(*p.resistance)
            else:
                out.append(f"Dice: {p.text}")
        if self._held_cure and (force or now - self._held_cure.at >= PENDING_SECONDS):
            out += self._finish_cure()
        if self._held_force and (force or now - self._held_force.at >= PENDING_SECONDS):
            out += self._finish_force()
        return out

    def _describe(self, e: Entry, show_all: bool, now: float) -> List[str]:
        if e.kind == KIND_ROLL and e.code.startswith(INITIATIVE_ROLL):
            self._initiative_roll, self._initiative_at = scaled(e.raw, 10), now
            return []
        if e.kind == KIND_ROLL and e.code.startswith(INITIATIVE_TIE):
            if self._initiative_roll is not None:
                combatant = e.extra if e.initiative_round else None
                self._initiative.append(InitiativePair(self._initiative_roll, scaled(e.raw, 200),
                                                       combatant, e.target_state, e.initiative_round))
            self._initiative_roll, self._initiative_at = None, now
            return []
        return self.initiative_lines() + self._describe_entry(e, show_all, now)

    def turn_lines(self) -> List[str]:
        """'Gerakis's turn' whenever the turn passes during a fight."""
        self._end_hiding_after_fight()
        found = self._found_waiting()
        if self._initiative or self._initiative_roll is not None:
            return found  # a round is starting: its order comes first
        turn = self.game.whose_turn()
        if turn is None or turn == self._turn or self._kits_due:  # (the last fight over: whoever the game has
            return found                                          #   there, no turn is taken before round 1)
        first = self._first_able()
        if self._turn is None and turn == self._stale_turn and first is not None and first != turn:
            return found  # (the last round's last turn, still shown before the new round's first)
        self._turn, self._stale_turn = turn, None
        self._acted.add(turn)
        kept = self._keep_waiting()
        self._set_stealth(False, keep=kept)  # the last turn's hiding is over, unless it was put off
        now = self.game.game_time()
        if self._round_time is None or now is None or now - self._round_time > FIGHT_GAP \
                or not self._fighting():
            return found  # not in a fight (game time barely moves out of one: the leader changed
            #             just after a fight looked like a new turn, and a thief rolled its hiding)
        name = self.game.combatant_name(turn)
        out = found + ([f"{name}'s turn"] if name != "?" else [])
        if turn < game.PARTY_SIZE and turn in self._hide_tried:  # (back after WAIT: no second try)
            out += stealth.turn_again(self.game, turn, bool(kept >> turn & 1))
        elif turn < game.PARTY_SIZE:
            def roll() -> int:
                self._hide_tried.add(turn)
                return self.stealth_roll()
            try:
                lines, hidden = stealth.turn(self.game, turn, roll, True)
            except (struct.error, IndexError, ValueError):
                lines, hidden = [], False
            out += lines
            self._set_stealth(hidden, turn, keep=kept)
            if hidden:
                self._hidden_since[turn] = stealth.initiative(self.game, turn), self._member_hp(turn)
        return out

    def _hidden_bits(self) -> int:
        """The helper's STEALTH word: bit N while party member N is hidden and unheard."""
        if self.tsr_hdr is None:
            return 0
        data = self.guest.read(self.tsr_hdr + stealth.TSR_STEALTH, 2)
        return struct.unpack("<H", data)[0] if len(data) == 2 else 0

    def _member_hp(self, member: int) -> int:
        index = self.game.combatant_creature(member)
        return struct.unpack_from("<h", self.game.creature(index), 0)[0] if index is not None else 0

    def _keep_waiting(self) -> int:
        """As the turn passes: the bits of the members still hidden whose turn this round isn't over (put off
        with WAIT, or come round again now); the others who hid are forgotten."""
        try:
            bits = self._hidden_bits()
            kept = {m for m in self._hidden_since if bits >> m & 1 and stealth.initiative(self.game, m) >= 0}
        except (struct.error, IndexError, ValueError):
            kept = set()
        self._hidden_since = {m: since for m, since in self._hidden_since.items() if m in kept}
        return sum(1 << m for m in kept)

    def _put_off(self, member: int) -> bool:
        """MEMBER hid this round and has put their turn off with WAIT since. Told by the game's initiative alone,
        never by the turns the log has seen pass: a foe's turn and its attack can both reach one pass, the
        attack read first (#1856)."""
        since = self._hidden_since.get(member)
        return since is not None and 0 <= stealth.initiative(self.game, member) < since[0]

    def _found_waiting(self) -> List[str]:
        """The log's lines for members hidden and waiting whom a foe attacked (_attack) or anything hurt since
        the last look: hidden no longer."""
        out, self._hiding_found = self._hiding_found, []
        for member, (score, before) in list(self._hidden_since.items()):
            try:
                hp, waiting = self._member_hp(member), self._put_off(member)
            except (struct.error, IndexError, ValueError):
                continue
            self._hidden_since[member] = score, hp
            if waiting and hp < before and self._found_hiding(member):
                out.append(f"{self.game.combatant_name(member)} is hurt, and hidden no longer")
        return out

    def _found_hiding(self, member: int) -> bool:
        """MEMBER, hidden while they wait, comes out of hiding; False if they weren't hidden any more (an attack
        of their own gave them away)."""
        if self._hidden_since.pop(member, None) is None or not self._hidden_bits() >> member & 1:
            return False
        self._set_stealth(False, keep=0xFFFF & ~(1 << member))
        return True

    def _end_hiding_after_fight(self) -> None:
        """A member still hidden when the fight ends comes out of hiding: the turn that would end it
        never comes (the game's word for whose turn keeps the fight's last), so the thief stayed
        see-through on the map, and its next attack, in any later fight, was from behind (Daaki,
        2026-12-06). The STEALTH word is read first: the fight's test only while someone hides."""
        if self.tsr_hdr is None:
            return
        try:
            hiding = self.guest.read(self.tsr_hdr + stealth.TSR_STEALTH, 2)
        except (struct.error, IndexError, ValueError):
            return
        if hiding not in (b"", b"\0\0") and not self._fighting():
            self._set_stealth(False)

    def _first_able(self) -> Optional[int]:
        """The first in the round's order who can act (alive and up: one down is passed over)."""
        for combatant, _, _ in self.round_order or ():
            if combatant is None:  # (a name in the order matched to no one)
                continue
            index = self.game.combatant_creature(combatant)
            rec = self.game.creature(index) if index is not None else b""
            if len(rec) > game.CREATURE_STATUS and struct.unpack_from("<h", rec, 0)[0] > 0 \
                    and rec[game.CREATURE_STATUS] in game.STATUS_ABLE:
                return combatant
        return None

    def _fighting(self) -> bool:
        """In a fight, by the game's own test (game.fight_on: as its rest's and the USE screen's;
        its IN_COMBAT flag stays up while the party walks spread out, uncollapsed, with no one to
        fight; game time barely moves outside fights, so the time since the last round can't tell)."""
        try:
            return self.game.fight_on()
        except (struct.error, IndexError, ValueError):
            return False

    def _play_game_sound(self, number: int) -> None:
        """Have DSCLOG play the game's sound NUMBER from the map's main loop (SOUND_REQ), if any."""
        if self.tsr_hdr is not None and 0 < number <= 130:
            self.guest.write(self.tsr_hdr + TSR_SOUND_REQ, struct.pack("<H", number))

    def _set_stealth(self, hidden: bool, member: int = 0, keep: int = 0) -> None:
        """Have DSCLOG make this party member's next attack one from behind (or no one's); hidden,
        with the hiding's sound (sounds.HIDE_SOUND, played from the map's main loop). KEEP: the bits
        of members hidden already who stay so (waiting: _keep_waiting)."""
        if self.tsr_hdr is not None:
            was = self.guest.read(self.tsr_hdr + stealth.TSR_STEALTH, 2)
            now = struct.pack("<H", struct.unpack("<H", was)[0] & keep | (1 << member if hidden else 0))
            self.guest.write(self.tsr_hdr + stealth.TSR_STEALTH, now)
            if hidden:
                self.guest.write(self.tsr_hdr + TSR_SOUND_REQ, struct.pack("<H", sounds.HIDE_SOUND))
            if now != was:
                shadows.redraw(self.game, self.tsr_hdr)  # (drawn see-through, or no longer)

    def round_status(self, acted_creatures: frozenset = frozenset()) -> Optional[dict]:
        """The round in progress, for keeping its order in view: {"round", "now": (name, score),
        "next": [(name, score)...], "done": [...], "down": [...]}, in initiative order; None
        outside a fight. Creatures (indexes) in `acted_creatures` count as done: their rolls
        are in, though the game hasn't passed the turn on yet."""
        now = self.game.game_time()
        if not self.round_order or self._round_time is None or now is None or now - self._round_time > FIGHT_GAP:
            return None
        acting = self.game.whose_turn()
        out = {"round": self.round_number, "now": None, "next": [], "done": [], "down": []}
        for combatant, name, score in self.round_order:
            index = self.game.combatant_creature(combatant) if combatant is not None else None
            try:
                if index is not None:
                    hp = struct.unpack_from("<h", self.game.creature(index), 0)[0]
                else:  # a killed creature leaves the fight's table
                    hp = 0 if combatant is not None else 1
            except (struct.error, IndexError, ValueError):
                hp = 1
            if hp <= 0:
                out["down"].append((name, score))
            elif index is not None and index in acted_creatures:
                out["done"].append((name, score))
            elif combatant == acting:
                out["now"] = (name, score)
            elif combatant in self._acted:
                out["done"].append((name, score))
            else:
                out["next"].append((name, score))
        return out

    def _round_number(self, passed: int = 0) -> int:
        """The round of this fight: the game's clock moves 60 seconds a round, and a longer gap
        means a new fight. PASSED: rounds the game played through before this one, unseen
        (initiative_lines), whose time isn't a gap."""
        now = self.game.game_time()
        if now is None:
            return 0
        if self._round_time is None or now < self._round_time \
                or now - self._round_time - passed * ROUND_SECONDS > FIGHT_GAP:  # (or a game loaded)
            _new_fight(self)
        self._round_time = now
        self._round += 1 + passed
        return self._round

    def _rounds_passed(self, pairs: List[InitiativePair], combatants: Dict[int, int],
                       table: List[Tuple[int, int]]) -> int:
        """How many whole rounds before the last one PAIRS hold: the game rolls a round's
        initiative combatant by combatant in rising order and keeps each one's tie-break roll in
        TABLE, so the last round is the run at the end whose tie-breaks are those of combatants
        in rising order; the pairs before it are earlier rounds of as many rolls each, played
        through by the game while no one could act (the clock gone on a round for each: at least
        one a round passed, as the last heading's time can be the next round's already, its 60
        seconds put on before its rolls). 0 for one round, or rolls that don't fit that (a log
        started mid-round: shown as before)."""
        last, below, used = 0, None, set()
        for pair in reversed(pairs):
            found = [c for c, i in combatants.items()
                     if (below is None or c < below) and i not in used and 0 <= i < len(table) and table[i][1] == pair.tie]
            if not found:
                break
            below = max(found)
            used.add(combatants[below])
            last += 1
        if not last or len(pairs) % last or len(pairs) == last:
            return 0
        passed = len(pairs) // last - 1
        now = self.game.game_time()
        if now is None or self._round_time is None or now - self._round_time < passed * ROUND_SECONDS:
            return 0
        return passed


    def initiative_lines(self) -> List[str]:
        """The round's order, from the rolls collected since the round began."""
        pairs, self._initiative = self._initiative, []
        if not pairs:
            return []
        self._mark_caught(False)  # (the fight has begun: whoever caught the thief has spoken)
        unhurt = self.unhurt(0.0, force=True)  # a new round: hits not seen in HP by now never will be
        g = self.game
        combatants = g.combatants()
        table = g.initiative(max(combatants.values(), default=0) + 1)
        latest = pairs[-1]
        if latest.number:
            same_fight = [p for p in pairs if p.number and p.fight == latest.fight]
            first = same_fight[0].number
            pairs = [p for p in same_fight if p.number == latest.number]
        else:
            # Entries from the previous helper lack the round and combatant fields.
            passed = self._rounds_passed(pairs, combatants, table)
            if passed:
                pairs = pairs[-(len(pairs) // (passed + 1)):]
        effects = g.effects()
        rows, used, path = [], set(), None
        first_strike = {(None, game.SURPRISE_TIE, thing, 0, 0) for thing in g.surprisers(combatants, table)}  # (no rolls of theirs came: #1992)
        for roll, tie, combatant, _, _ in (*pairs, *sorted(first_strike, key=lambda pair: pair[2])):
            if combatant is None:
                # (the sequel's helper gives the roll alone. Those on their feet first: the fallen keep their last tie-break)
                combatant = min((c for c, i in combatants.items() if i not in used and i < len(table) and table[i][1] == tie),
                                key=lambda c: (struct.unpack_from("<h", g.creature(combatants[c]), 0)[0] <= 0, c), default=None)
            index = combatants.get(combatant)
            if index is None or index in used:
                continue  # (someone gone by now: "? 25" told nothing)
            used.add(index)
            parts = []
            dex = g.dex_initiative(g.creature(index)[game.CREATURE_ABILITIES + 1])
            if dex:
                parts.append((dex, "DEX"))
            ids = {x.id for x in effects if x.owner == combatant and x.id in game.INITIATIVE_EFFECTS}
            parts += [(game.INITIATIVE_EFFECTS[eid], EFFECT_NAMES[eid]) for eid in sorted(ids)]
            surprise = roll is None  # (the kits' part of the routine is the roll's)
            outdoors = index < game.PARTY_SIZE and g.outdoors(index)
            for kid in () if surprise else g.kit_ids(index):
                if kits.initiative(kid, outdoors):
                    parts.append((kits.initiative(kid, outdoors), kits.name(kid) + (
                        " under the open sky" if kid == kits.SCOUT else "")))
            if index < game.PARTY_SIZE and path is None and not surprise:  # (the same for the whole party: once a round)
                path = (kits.PATH_INITIATIVE, "Wayfinder's Path-finder") if g.path_finder() else ()
            if index < game.PARTY_SIZE and path and not surprise:
                parts.append(path)
            alert = 0 if surprise else self.proficient.initiative(index, latest.number or self.proficient.number)
            if alert:
                parts.append((alert, proficiencies.ALERTNESS))
            score = (game.SURPRISE_SCORE if surprise else INITIATIVE_BASE + roll) + sum(v for v, _ in parts)
            stored = table[index][0] if index < len(table) and table[index][1] == tie else -1
            if stored >= 0 and stored != score:  # not acted yet, and something else counted
                parts.append((stored - score, "other"))
                score = stored
            steps = (f"{game.SURPRISE_SCORE} for surprise, no roll" if surprise else f"{INITIATIVE_BASE} + {roll} (0-9 roll)") + "".join(f" {signed(v)} {name}" for v, name in parts)
            rows.append((score, tie, f"{g.creature_name(index)} {score}", steps, combatant, g.creature_name(index)))
        # the rest of the round shown last (the game finds each foe's way to the party before its roll: on a busy
        # computer the rolls come one by one, INITIATIVE_WAIT apart): added to its order, with no heading again
        late = bool(latest.number) and (latest.fight, latest.number) == (self._initiative_fight, self._round)
        shown = {id(r) for r in rows}
        self._round_rows = rows = sorted((self._round_rows if late else []) + rows, key=lambda r: (-r[0], -r[1]))
        scores = Counter(r[0] for r in rows)
        if latest.number:
            if self._initiative_fight != latest.fight:
                _new_fight(self)
                if self._initiative_fight is not None:  # (the last fight's dances and Wild Fighting end with
                    self._dances.stop(g, self.tsr_hdr)  #   it, this one's first rounds lost or not, #1333; none
                    self._wild.stop(g, self.tsr_hdr)  #   known, a log attached mid-fight: as they are)
                self._initiative_fight = latest.fight
            elif self._round:  # (the same fight: the rounds after the last shown, even those whose
                first = self._round + 1  #   entries the ring lost, "rolls came too fast to record")
            first = max(first, self._round + 1)
            number = self._round = latest.number
            self._round_time = g.game_time()
            passed = max(0, number - first)
        else:
            number = self._round_number(passed)
            if self._kits_due and number - passed != 1:
                _new_fight(self)
                self._round = number = 1 + passed
            first = number - passed if number else 0
        self.round_number = number
        start, self._kits_due = first == 1, False  # (a new fight, or one after a fight's end)
        if start:
            self._fight_seen, self._out_of_fight = False, None
            self.quicksave.fight_begins()
        danced = []
        for each in range(first, number + 1):  # (a dance's rounds run out in the rounds passed too)
            danced += self._dances.round(g, self.tsr_hdr, each, start=start and each == first)
            danced += self._wild.round(g, self.tsr_hdr, each, start=start and each == first)
        if start:  # (a Poisoner's doses: each weapon poisons once a fight; DSCLOG clears its own,
            self._poison_doses = set()  #   POISON_USED, at the first round: ACID_ROUND)
        self.round_order = [(combatant, name, score) for score, _, _, _, combatant, name in rows]
        # a new round: its first turn is a new turn even for whoever had the last one (a thief
        # last in one round and first in the next still hides), so that one is forgotten
        if first <= number:
            self._acted = set()
            self._hide_tried, self._hidden_since = set(), {}
            self._stale_turn, self._turn = self._turn, None
        danced += [] if late else self.deaths.new_round(g, max(1, number - first + 1), start)
        order = ", ".join(r[2] for r in rows)
        out = [] if late else [f"Round {number}" + (f": {order}" if order else "") if number else f"Initiative: {order}"]
        if passed:
            gone = f"Round {first} goes" if passed == 1 else f"Rounds {first}-{number - 1} go"
            out.insert(0, f"{gone} by at once: no one in the fight can act")
        for row in rows:
            if id(row) not in shown:
                continue
            score, tie, who, steps, _, _ = row
            tied = f", tie broken by {tie} (0-199 roll)" if scores[score] > 1 and tie != game.SURPRISE_TIE else ""
            out.append(f"    {who} = {steps}{tied}")
        return unhurt + out + danced

    def _describe_entry(self, e: Entry, show_all: bool, now: float) -> List[str]:
        return self._finish_force(e) + self._describe_kind(e, show_all, now)

    def _describe_kind(self, e: Entry, show_all: bool, now: float) -> List[str]:
        if e.kind == KIND_SAVE:
            return self._save(e, now)
        if e.kind == KIND_AC:
            return self._ac(e, show_all)
        if e.kind == KIND_ITEM:
            return self._item_check(e)
        if e.kind == KIND_SCRIPT:
            return self._script_roll(e, show_all)
        if e.kind == KIND_REQUEST:
            return self._request(e, show_all)
        if e.kind == KIND_AIM:
            return self._aim(e)
        if e.kind == KIND_WALL:
            return self._wall(e, now)
        if e.kind == KIND_HEAT:
            return self._heat(e, now)
        if e.kind == KIND_TOHIT:
            return self.flush(now, force=True) + self._spell_to_hit(e, now)
        if e.kind == KIND_TURN:
            return self.flush(now, force=True) + self._turn_manual(e)
        if e.kind == KIND_SWEPT:
            return [f"    {self._name(e.raw)} is swept off its feet: loses its next turn"]
        if e.kind == KIND_MANUAL and e.raw == prismatic.MANUAL_RAY:
            return self.flush(now, force=True) + self._prismatic_ray(e, now)
        if e.kind == KIND_MANUAL:
            return self.flush(now, force=True) + self._manual(e)
        if e.kind == KIND_REST:
            return self.flush(now, force=True) + self._rest(e, now)
        if e.kind == KIND_CAST:
            self._fixed_time = None
            self._cast = (e.arg(6), e.raw)  # (who cast what, for a kit's damage: DSCLOG's CAST_WHO)
            self.game.ray = self.game.storm_stage = self._star = None  # (no Prismatic Spray's ray any more)
            name = self.game.spell_name(e.raw)
            self._float(e.arg(6), name, labels.SPELL_INK, now)
            self._tally.cast(self._name(e.arg(6)), name)  # (its damage the caster's: Magic Missile's)
            sun = self._fire_sun(e.arg(6), e.raw)
            shot = (e.arg(6), e.raw, self.game.whose_turn())  # (a spell of more shots than one is cast again for each: said once)
            again, self._sun_said = self._sun_said, (shot, now) if sun else None
            if sun and again is not None and again[0] == shot and now - again[1] < SHOTS_WITHIN:
                sun = None
            out = self._unreached.cast(self.game, e.arg(6), e.raw, e.arg(8), now)  # (the spell before's, if still to come)
            out += [sun] if sun else []  # (the sun's line first, then whatever the spell itself says)
            out += self.deaths.cast(self.game, name, e.arg(6), e.arg(8))
            what = sizes.not_person(self.game, e.raw, e.arg(8))
            why = None if what else immunity.reason(self.game, e.raw, e.arg(8))
            if why and self._effects is not None and e.raw == game.GRAFT_SPELL \
                    and not any(eff.owner == e.arg(8) and eff.id == game.GRAFT_EFFECT for eff, _, _ in self._effects):
                why = None  # (the graft found there is this one's own, given before this pass came to its cast)
            if what or why:
                self._float_result(e.arg(8), name, "unaffected")
            if what:  # (the game's own rule: no save rolled, nothing else would say so)
                out.append(f"{name}: {self.game.combatant_name(e.arg(8))} is {what}, not a person -> "
                           f"unaffected (no saving throw)")
            elif why:  # (the game's immunity tests, before any save: immunity.py)
                out.append(f"{name}: {self.game.combatant_name(e.arg(8))} {why} -> unaffected (no saving throw)")
            if e.raw == game.RESTORE_YOUTH_SPELL:  # (its years: aging.restore)
                caster, target = self.game.combatant_creature(e.arg(6)), self.game.combatant_creature(e.arg(8))
                if caster is not None and target is not None:
                    level = self.game.effect_caster_level(caster, e.raw) or 1
                    out += aging.restore(self.game, target, level)
            return out
        code = e.code
        if code.startswith(ATTACK_SITE):
            # (the pass's records were read before this attack's entries: a loss in them from the spell
            # or power saved against just before, the rampager's acid, is still its doing, and it is
            # said at the pass's end; once "Defiler now 15/45 HP (-20)", its second claw read first)
            self._spell_in_snapshot |= getattr(self, "_snapshot", None) is not None and now <= self._spell_until
            self._spell_until = 0.0
            out = self.flush(now, force=True)
            attack = self._attack(e)
            out += attack
            self.deaths.bleeding.acted(e.arg(0x18))
            if attack and attack[0].endswith(("-> miss", "-> miss (Cloak of Displacement)", "-> miss (Storm of Vengeance)",
                                              f"-> miss ({proficiencies.JUGGLING})")):
                self._float(e.glob[0], labels.MISS, labels.MISS_INK, now)
            self._arrows_left(e, now)
            return out
        if code.startswith(DICE_SITE):
            return self._dice_roll(e, show_all, now)
        if code.startswith(IMAGE_BLOW_SITE):
            target, chance = e.arg(6), e.arg(0x0A)
            if target is None or chance is None:
                return []
            return [self._image_line(target, scaled(e.raw, 100) + 1, chance, spell=False)]
        if code.startswith(CHECK_SITE):
            return self.flush(now, force=True) + self._check(e, show_all)
        if code.startswith(BREAK_ROLL_1) or code.startswith(BREAK_ROLL_2):
            return self._break_check(e, code.startswith(BREAK_ROLL_1), show_all)
        if code.startswith(PERCENT_SITE):
            return self._thief_skill(e)
        if code.startswith(RANGE_SITE):
            lines = self._range_roll(e)
            if lines is not None:
                return lines
        if show_all:
            generic = generic_roll(code, e)
            where = f"{e.cs:04x}:{e.ip:04x}"
            if generic:
                return [f"{generic[0]} = {generic[1]}  (at {where})"]
            return [f"rand() = {e.raw}  (at {where})"]
        return []

    def _spell_to_hit(self, e: Entry, now: float) -> List[str]:
        """A missile or hostile touch spell's attack roll (DSCLOG's SPELL_HIT, KIND_TOHIT): the d20
        against the caster's THAC0, less the game's to-hit adjustments (its STR or DEX part named) and
        a monster's difficulty, less the target's AC. A 20 hits, a 1 misses. On a miss the spell does
        nothing: the damage rolled for it just before is lost (taken off the recent rolls)."""
        g = self.game
        caster, target, spell, thac0, bonus, part, difficulty, ac, kind, hit = (
            e.arg(at) for at in (6, 8, 0x0A, 0x0C, 0x0E, 0x10, 0x12, 0x14, 0x18, 0x1A))
        if None in (caster, target, spell, thac0, bonus, part, difficulty, ac, kind, hit):
            return []
        d20 = e.raw
        need = thac0 - bonus - difficulty - ac
        name = g.spell_name(spell)
        note = " (natural 20)" if d20 == 20 else " (natural 1)" if d20 == 1 else ""
        needs = ("hits on anything but a 1" if need <= 2 else "only a 20 hits" if need > 20 else f"needs {need}+")
        creature = g.combatant_creature(caster)
        scholar = spell == ACID_ARROW_SPELL and creature is not None and kits.SCHOLAR in g.kit_ids(creature)
        base = f"THAC0 {thac0}" + ((" (a fighter's at the caster's level, 1 worse for a Scholar)" if scholar
                                    else " (a fighter's at the caster's level)") if spell == ACID_ARROW_SPELL else "")
        own = METEORS_TO_HIT if spell == MINUTE_METEORS_SPELL else 0
        parts = [(("STR" if kind == 1 else "DEX"), part), (name, own), ("spells", bonus - part - own),
                 ("difficulty", difficulty)]
        how = base + "".join(f", {signed(v)} {what}" for what, v in parts if v)
        touch = "touch " if kind == 1 else ""
        head = (f"{g.combatant_name(caster)}'s {name} at {g.combatant_name(target)}: {touch}attack d20 = {d20}{note}, "
                f"{needs} ({hit_chance(need)}%) ({how}; target AC {ac})")
        if hit:
            return [f"{head} -> HIT"]
        lost = ""
        for i in range(len(self._recent_damage) - 1, -1, -1):  # (its damage, rolled just before: never taken)
            if self._recent_damage[i][0] == spell:
                lost = f" and the {self._recent_damage[i][1]} damage rolled is lost"
                del self._recent_damage[i]
                break
        if self._last_damage is not None and self._last_damage[0] == spell:
            self._last_damage = None
        self._float(target, labels.MISS, labels.MISS_INK, now)
        return [f"{head} -> MISS: the spell does nothing{lost}"]

    def _prismatic_ray(self, e: Entry, now: float) -> List[str]:
        """A ray of the sequel's Prismatic Spray at a creature (DSCLOG2's MN_RAY); its save, damage and effect
        follow, the spell's record the ray's till the next cast (game.ray)."""
        who, number, which, dice = (e.arg(at) for at in (6, 8, 0x0A, 0x0C))
        if number is not None and number >= ravpriest.STAR_ROW:
            return self._high_priest(who, number, now)
        struck = prismatic.ray(number)
        if who is None or struck is None:
            return []
        self.game.ray = number
        self._spell_cast(prismatic.SPELL, now)
        self._last_damage = (prismatic.SPELL, struck.damage)
        if struck.damage:
            self._recent_damage.append(self._last_damage)
        why = immunity.reason(self.game, prismatic.SPELL, who)
        return prismatic.line(self._name(who), number, which, dice, bool(why)) + (
            [f"    {self._name(who)} {why} -> unaffected (no saving throw)"] if why else [])

    def _high_priest(self, who: Optional[int], number: int, now: float) -> List[str]:
        """A star of the sequel's Shooting Stars that is to strike WHO, told at the damage roll the game makes for it
        (_spell_damage), or the stage a Storm of Vengeance has come to, whose dice and saves follow."""
        if number == ravpriest.STAR_ROW:
            self._star = who
            return []
        stage = number - ravpriest.STAGE_ROW
        if stage >= len(ravpriest.STAGES):
            return []
        self.game.storm_stage = stage
        self._spell_cast(ravpriest.STORM, now)
        struck = ravpriest.STAGES[stage]
        return [f"Storm of Vengeance: {struck.name}, {struck.does}"]

    def _manual(self, e: Entry) -> List[str]:
        """What DSCLOG's group 3 of the spells as the manual has them did (KIND_MANUAL)."""
        who, a, b, c = (e.arg(at) for at in (6, 8, 0x0A, 0x0C))
        if who is None:
            return []
        name = self._name(who)
        if e.raw == MANUAL_CHILL:
            return [f"Chill Touch on {name}, undead: no damage, no STR lost; Afraid 1d4 = {b} rounds instead"]
        if e.raw == MANUAL_CLOUD:
            band = (f"under {game.CLOUD_DIES} HD: no save" if (a or 0) < game.CLOUD_DIES
                    else f"{game.CLOUD_DIES} to {game.CLOUD_SAVES} HD: the save failed")
            creature = self.game.combatant_creature(who)
            if creature is not None:
                self._destroyed[creature] = "slain by Cloudkill"
            return [f"Cloudkill: {name} dies ({band}; it counts as level {a} for saves)"]
        if e.raw == MANUAL_CELL:
            cured = f", and {name} is cured of disease" if (c or 0) & 0xFF else ""
            more = (c or 0) >> 8  # (the user's kit's more: DSCLOG's CELL_SITE, kits.CELL_MORE, CELL_PLUS)
            user = self.game.combatant_creature(a) if a is not None else None
            kids = self.game.kit_ids(user) if user is not None else []
            if more and kits.LIFEBINDER in kids:
                dice = f"1d4 = {b - more}, +1d4 = {more} (Lifebinder)"
            elif more:
                kit = next((kits.name(k) for k in kids if k in (kits.HEALER, kits.RESCUER)), "kit")
                dice = f"1d4 = {b - more}, +{more} ({kit})"
            else:
                dice = f"1d4 = {b}"
            return [f"Cell Adjustment: {dice} -> {name} healed {b} HP{cured}"]
        if e.raw == MANUAL_RAINBOW:
            return [f"    {name} takes {a} damage: Rainbow Pattern's hold on it ends"]
        if e.raw == MANUAL_FEEBLE:
            return [f"Heal cures {name}'s Feeblemind: INT and WIS as they were"]
        if e.raw == MANUAL_PSIONIC:
            power = self.game.spell_name(self.game.psionic_first + a) if a is not None else "a power"
            return [f"{name} is feebleminded: {power} can't be used (no psionics)"]
        if e.raw == MANUAL_DRAIN:
            return [f"{self._name(a)} drains 1 STR from {name}: Weakened for 2d4 = {b} turns (no save)"]
        if e.raw == MANUAL_TARI:
            then = ("a save against poison comes next" if b == 1 else "no disease")
            return [f"{self._name(a)}'s bite on {name}, second roll for the disease: d2 = {b}, works on a 1 -> {then}"]
        if e.raw == MANUAL_DJINN:
            if not b:  # (a Grey Isles greater doppelganger: images only)
                return [f"{name} makes {a} mirror images of itself"]
            return [f"{name} turns invisible ({b} rounds) and makes {a} mirror images of itself"]
        if e.raw == MANUAL_TANGLE:
            saved = b == 20 or b >= (c or 0)
            then = "saved" if saved else "tangled: loses its next turn"
            return [f"    {self._name(a)}'s cahulaks tangle {name}? Save against petrification: "
                    f"d20 = {b}, needs {c}+ -> {then}"]
        if e.raw == MANUAL_TRIP:
            saved = b == 20 or b >= (c or 0)
            then = "saved" if saved else "tripped: loses its next turn"
            return [f"    {self._name(a)}'s trikal trips {name}? Save against paralysis: "
                    f"d20 = {b}, needs {c}+ -> {then}"]
        if e.raw == MANUAL_DEVOURER:
            then = "it works" if b else "no effect"
            return [f"    Death Spell on {name}, an intellect devourer: d100 = {a}, works on {DEVOURER_CHANCE} "
                    f"or less -> {then}"]
        if e.raw == MANUAL_BAY:
            return [f"    {self._name(a)} can't touch {name}: Protection from Evil keeps an intellect devourer "
                    f"at bay"]
        if e.raw == MANUAL_AOO:
            b = (b or 0) & 0x7F  # (the may-react byte's top bit is its Guard: DSCLOG's AOO_GUARD)
            more = "no more" if not b else f"{b} more"
            if c == 3:
                return [f"{self._name(a)}, on Guard, strikes {name} as it steps into reach"]
            did = {1: "shoots in", 2: "fights bare-handed in"}.get(c, "walks out of")
            return [f"{name} {did} {self._name(a)}'s reach: an attack of opportunity ({more} this round)"]
        if e.raw == MANUAL_PIERCE:
            if who is not None and b is not None:
                self.pierced[who] = b  # (for the chance to hit: hitchance.predict's WOUNDS)
            wounds = f"{b} hit{'s' if b != 1 else ''} so far"
            return [f"    {self._name(a)}'s gythka makes {name}'s AC worse: AC {c} until the fight ends ({wounds})"]
        if e.raw == MANUAL_SECOND:
            self._second_head = (who, a, False) if c else None
            # (the swing before it is the same attacker's. The game numbers the things on the map anew as people move,
            # so by now A can be somebody else's number: a Gladiator's second foe was told as Merzol's, 2026-12-31)
            wielder = self._last_attacker or self._name(a)
            if c:
                return [f"    {wielder} makes an extra attack with the double spear on {name}, beside {self._name(b)} "
                        f"(weapon spec: for 1 less damage)"]
            return [f"    {wielder}'s last attack with the lotulis goes to {name}, beside {self._name(b)} "
                    f"(weapon spec: the last attack goes to a second enemy)"]
        if e.raw == MANUAL_TWIRL:
            if b is not None and c:
                self.two_heads.confused_in[b] = c
            return [f"    {self.game.creature_name(a)} twirls the double spear: {name} is at -{twoheads.LESS} to hit "
                    f"and damage this round and the next"]
        if e.raw == MANUAL_STINK:
            if b == STINK_SAVES:  # (the game's save line next, named for it: _save_line)
                self._stink = (who, a, False)
                return []
            self._stink = None
            why = "undead" if b == STINK_UNDEAD else "immune to poison"
            return [f"    {self._name(a)}'s stinkpot bursts on {name}: {why}, unaffected"]
        if e.raw == MANUAL_NAUSEA:
            seen = self._stink is not None and self._stink[:2] == (who, a) and self._stink[2]
            self._stink = None
            if not c:
                return []  # (saved: its save line said so)
            how = "" if seen else ", no saving throw (helpless)"
            return [f"    {self._name(a)}'s stinkpot: {name} is nauseated{how}, -2 to hit for "
                    f"1d3+1 = {b} + 1 = {c} rounds"]
        return []

    def _stink_save(self, target, spell) -> bool:
        """The save at hand is a stinkpot's (MANUAL_STINK just before it, the game's save against
        power 176 on its target): noted as seen."""
        if self._stink is None or spell != game.STINK_SAVE_POWER or self._stink[0] != target:
            return False
        self._stink = self._stink[:2] + (True,)
        return True

    def _rest(self, e: Entry, now: float) -> List[str]:
        """What DSCLOG's rest did (KIND_REST): a priest's or psionicist's cast before it, a member's
        natural healing in it. A cast names the healing that follows it, on whom it was cast (_rest_cures: the
        hit points are read once several are cast, and the last one's name went on everybody's healing,
        2026-12-27); the sequel's Cell Adjustment brings no cast line of the game's own."""
        args = [e.arg(at) for at in (6, 8, 0x0A, 0x0C, 0x0E, 0x10)]
        if None in args[:5]:
            return []
        if e.raw == REST_CAST:
            caster, target, spell, level, left = args[:5]
            cures = dict(self._rest_cures)  # (the others cast at this rest: _spell_cast forgets them)
            self._spell_cast(spell, now)
            name = self.game.spell_name(spell)
            cures.setdefault(target, [])
            if name not in cures[target]:
                cures[target].append(name)
            self._rest_cures = cures
            if level:
                what = f"{game.ordinal(level)}-level slots: {left} left"
            else:
                what = f"{left} PSP left"
            return [f"At rest: {self._name(caster)} casts {name} on {self._name(target)} ({what})"]
        if e.raw == REST_TIME:
            self._rest_from = None
            waited, low, high, left, entered, asked = args
            seconds = low & 0xFFFF | (high or 0) << 16  # (each half read as a signed word)
            if waited == WAITED_REST:  # (told once its members' healing is)
                self._rest_says = camp.waited(seconds, asked or 0, True)
                return []
            if not waited and self._trip is not None:
                self._trip.seconds += seconds
                return []
            return [camp.waited(seconds, asked or 0) if waited else camp.travelled(seconds, left, entered, getattr(self.game, "sequel", False))]
        if e.raw == REST_HEAL:
            self._rest_goes_on = True
            self.deaths.rested(self.game)
            self._rest_from = self._rest_from if self._rest_from is not None else self._clock_seen
            # Both helpers emit this in the normal rest recovery pass, even at full HP.
            self._torch_rest_pending = True
            member, before, con_part, after, most, con = args
            self.proficient.mind.rest(member)
            natural = max(1, game.REST_NATURAL + con_part)
            creature = self.game.combatant_creature(member)
            if creature is not None:  # (said here: not again as a change of HP, nor put down to a cure)
                self._hp[creature] = after
            self._spell_until = 0.0
            got = after - before
            if got == 0 and after == most:
                return [f"{self._name(member)} rests 8 hours: already at full health, now {after}/{most} HP"]
            if got < 0:
                return [f"{self._name(member)} rests 8 hours: the {-got} HP above the maximum {'is' if got == -1 else 'are'} gone, now {after}/{most} HP"]
            note = f" (+{got} was enough for full health)" if got < natural else ""
            return [f"{self._name(member)} rests 8 hours: +{game.REST_NATURAL}, {con_part:+d} (CON {con}) = "
                    f"+{natural}{note}, now {after}/{most} HP"]
        return []

    def _image_line(self, target: int, roll: int, chance: int, spell: bool) -> str:
        """Mirror Images' d100 against a hit or a spell on TARGET: an image takes it on CHANCE or
        less (0: a spell from the target's own side, which no image takes)."""
        what = "spell" if spell else "blow"
        head = f"    {EFFECT_NAMES[game.MIRROR_EFFECT]} on {self._name(target)}: d100 = {roll}"
        if not chance:
            return f"{head}, but the caster is on the same side -> the images don't stop the spell"
        took = (f"an image is struck instead and the {what} is lost" if roll <= chance else f"the {what} gets through")
        return f"{head}, {chance} or less strikes an image -> {took}"

    def _bad_luck(self, creature: int) -> int:
        """The bad luck DSCLOG's PROBE_BELT last took off a Swashbuckler's thief skill roll (the
        header's TSR_BAD_LUCK), if it was CREATURE's; else 0."""
        from . import kits
        if self.tsr_hdr is None or kits.SWASHBUCKLER not in self.game.kit_ids(creature):
            return 0
        try:
            luck, who = struct.unpack("<BH", self.guest.read(self.tsr_hdr + kits.TSR_BAD_LUCK, 3))
        except (struct.error, ValueError, OSError):
            return 0
        return luck if who == creature else 0

    def _thief_skill(self, e: Entry) -> List[str]:
        """A thief skill check (the game's routine at 803B8h): d100 under the skill's chance plus
        the situation's bonus. Its arguments are (character, skill, bonus); [BP-2] the chance.
        Effects change the bonus in place before the roll (Enlarge scales it; an effect that
        rules the skill out takes 1000 off), so the frame holds the bonus as it was used."""
        chance, roll = e.local(-2), e.raw % 100 + 1
        who, skill, bonus = e.arg(6), e.arg(8), e.arg(0x0C) or 0
        if chance is None or who is None or skill is None:
            return []
        name = game.THIEF_SKILLS[skill] if 0 <= skill < len(game.THIEF_SKILLS) else f"skill {skill}"
        head = f"{self._name(who)} tries to {name}: d100 = {roll}"
        if chance == locks.NEVER and skill == locks.OPEN_LOCKS:  # (DSCLOG's LOCK_SITE: locks.py)
            return [f"{head} -> failure ({self._name(who)} already failed this lock, and "
                    "can try again after gaining a thief level)"]
        if chance <= -500:  # the game takes 1000 off when an effect makes it impossible
            return [f"{head} -> failure (an effect stops it)"]
        head += f", needs {chance} or less -> {'success' if roll <= chance else 'failure'}"
        if skill == locks.OPEN_LOCKS and roll > chance and 0 <= who < game.PARTY_SIZE:  # (no other try till a level is gained)
            failed = locks.failed_key(self.game, who)
            if failed is not None:
                self._remember_pick(failed)
        if name == "find/remove traps" and roll <= chance:  # (perhaps avoiding a trap: _needle_check)
            self._avoided_at = time.monotonic()
            self._needle_check()
        creature = self.game.combatant_creature(who)
        parts = self.game.thief_skill_parts(creature, skill) if creature is not None else None
        if parts is None:
            return [head]
        outdoors = self.game.outdoors(creature)
        kid = next((k for k in self.game.kit_ids(creature) if kits.thief_skill(k, skill, outdoors)), 0)
        kit = kits.thief_skill(kid, skill, outdoors)
        luck = self._bad_luck(creature)  # (a Swashbuckler's, rolled by DSCLOG's PROBE_BELT for this roll)
        if (kit or luck) and chance == 0:  # (no less than 0: what the kit took off can't be told apart)
            kit = luck = 0
        rest = chance - bonus - kit + luck - sum(n for _, n in parts)
        steps = [f"{n}" if what == "base" else f"{n} {what}" if not i else f"{signed(n)} {what}"
                 for i, (what, n) in enumerate(parts)]
        if kit:
            steps.append(f"{signed(kit)} {kits.name(kid)}")
        if luck:
            steps.append(f"-{luck} Swashbuckler's bad luck")
        capped = rest < 0 and chance - bonus == game.THIEF_MOST  # (AD&D's most: Thieves as in AD&D, always on)
        if bonus:
            steps.append(f"{signed(bonus)} this attempt")
        if rest and not capped:  # the only other part of the chance: the equipment penalty
            steps.append(f"{signed(rest)} equipment")
        if capped:  # (DSCLOG's PROBE_BELT: AD&D's most, the equipment penalty, if any, within it)
            steps.append(f"(at most {game.THIEF_MOST})")
        return [head, f"    {name} {chance} = " + " ".join(steps).replace(" +", " + ").replace(" -", " - ")]

    def _arrows_left(self, e: Entry, now: float) -> None:
        """After a party member's shot (mode above 1): the arrows it has left floating over it
        (quiver.py), in the charges' blue, as Armor's "7 left"."""
        attacker, mode, combatant = e.arg(0x0E), e.arg(0x16), e.arg(0x18)
        if mode is None or mode <= 1 or attacker is None or not 0 <= attacker < game.PARTY_SIZE:
            return
        try:
            found = quiver.quiver(self.game, attacker)
            if found is not None:
                self._quiver_kind[attacker] = found[1]
            text = quiver.left_label(self.game, attacker, self._quiver_kind.get(attacker))
        except (struct.error, IndexError, ValueError):
            return
        if text:
            self._float(combatant, text, labels.CHARGE_INK, now, priority=1)

    def _float_over_leader(self, text: str, colour, now: float, priority: int = 0) -> None:
        """TEXT floating over the party member whose turn it is, else over the leader."""
        leader = self.game.whose_turn()
        self._float(leader if leader is not None and leader < game.PARTY_SIZE else 0, text, colour, now, priority)

    def set_floating_text(self, level: str) -> None:
        """How much floats over figures: one of FLOATING."""
        self.floating_names, self.floating_results = level != FLOATING_OFF, level == FLOATING_ALL

    _by_the_clock = False  # (_lines' time is the clock's, not a test's)
    _told_at = 0.0  # (the time of the pass whose rolls are being told: describe, flush)
    floating_results = False  # (__init__ and the settings set it)

    def _float_result(self, thing: Optional[int], name: str, what: str) -> None:
        """What came of a spell or a power over whom it was aimed at: "Slow: saved"."""
        if self.floating_results and thing is not None:
            self._float_font()
            if self._labels.font is not None:
                self._float(thing, labels.about(self._labels.font, name, what), labels.RESULT_INK, self._told_at)

    def _float_hp(self, thing: int, gained: int, healed: bool, now: float) -> None:
        """Hit points lost (on Recompiled alone, where the number stays past the game's red burst), or HEALED."""
        if gained < 0 and recompiled(self.game.guest):
            self._float(thing, str(-gained), labels.DAMAGE_INK, now, number=True)
        elif gained > 0 and healed and self.floating_results:
            self._float(thing, f"+{gained}", labels.HEAL_INK, now, number=True)

    def _float_font(self) -> None:
        if not self._labels_font_tried:
            self._labels_font_tried = True
            self._labels.font = _game_font(self.game_dir)

    def _float(self, thing: Optional[int], text: str, colour, now: float, priority: int = 0, number: bool = False) -> None:
        """TEXT floating over combatant THING for a moment (labels.py), with the switch on."""
        if not self.floating_names or self.tsr_hdr is None or self.quicksave.load_up:
            return
        self._float_font()
        if self._by_the_clock:  # (a pass that reads much for the first time can last longer than the text: from now on, not from its start)
            now = time.monotonic()
        try:
            self._labels.recompiled = recompiled(self.game.guest)
            self._labels.show(self.game.guest, self.tsr_hdr, thing, text, colour, now, priority, number)
        except (struct.error, IndexError, ValueError):
            pass

    # attacks ---------------------------------------------------------------------

    def _helpless(self, e: Entry) -> Optional[str]:
        """The attack's target's helplessness as DSCLOG saw it at the roll (the game's own test then:
        a blow that kills an Out Cold target, or a Hold ending, changes it before the entry is read),
        else as the game has it now."""
        said = e.helpless()
        return self.game.helpless(e.glob[0]) if said is ... else said

    def _attack(self, e: Entry) -> List[str]:
        g = self.game
        if self._second_head is not None:
            # (the swing turned to a second foe is the one rolled next after its MN_SECOND line; any
            # later swing's roll means it is over, a miss or an image's blow with no damage roll:
            # DSCLOG's SF_BACK ends its 1 less with the round)
            self._second_head = None if self._second_head[2] else self._second_head[:2] + (True,)
        d20 = scaled(e.raw, 20) + 1
        thac0, ac = e.arg(0x0A), e.arg(0x0C)
        attacker, item, item_type, mode = e.arg(0x0E), e.arg(0x12), e.arg(0x14), e.arg(0x16)
        attacker_combatant, target_combatant = e.arg(0x18), e.glob[0]
        need = thac0 - ac
        hit = d20 == 20 or (d20 != 1 and d20 >= need)
        # AD&D's held target (RULE_HELD, DSCLOG's HELD_HIT): a Paralyzed or Out Cold one is hit whatever the d20
        held = self._helpless(e)
        spoiled = self._spoiled(attacker_combatant, target_combatant, mode)
        why = "Cloak of Displacement" if e.displaced else spoiled
        if held and not hit and not why:  # (what let a d20 too low hit)
            hit, why = True, held
        hit = hit and (not why or why == held)
        if g.breaks_at_once(target_combatant):
            hit, why = True, "it breaks"
        catch = None  # (Juggling: PROF_CATCH_T)
        if hit and not why and mode is not None and mode > 1:
            catch = self.proficient.caught(g, target_combatant, item_type)
            if catch is not None and catch.made:
                hit, why = False, proficiencies.JUGGLING
        note = " (natural 20)" if d20 == 20 else " (natural 1)" if d20 == 1 else ""

        self._last_attacker = g.creature_name(attacker)
        target_index = g.combatant_creature(target_combatant)
        parried = self.two_heads.parry(target_index, mode is None or mode > 1)  # (HEADS_SWING_T: in AC already)
        if target_index is not None:
            self.last_ac[target_index] = ac + parried
            self._ac_whose[target_index] = g.creature_name(target_index)
        weapon = g.weapon(item, item_type)
        # a party thri-kreen with nothing in hand: a claw or its bite, by the set of natural attacks
        # the melee routine is on (its [BP-22h])
        natural = None
        if not weapon and item == -1 and mode is not None and mode <= 1:
            asked = attacker, e.parent_local(game.SETUP_NATURAL_LOCAL), [x.id for x in g.effects() if x.owner == attacker_combatant]
            natural = self._shape.attack(g, *asked) if attacker in self._shape.live else g.natural_attack(*asked)
        self._last_natural = (attacker, natural[0].split()[-1], asked[1]) if natural else None
        if weapon:
            self._struck_with = item, g.weapon_name(weapon)  # (its name still: one that breaks is a Broken Weapon by then)
        with_what = f" with {g.weapon_name(weapon)} ({weapon.dice()})" if weapon else \
            f" with {natural[0]} ({natural[1]})" if natural else ""
        target = self._struck(target_combatant)
        if self._put_off(target_combatant) and self._found_hiding(target_combatant):  # (hit or miss)
            self._hiding_found.append(f"{target} is found, and hidden no longer")
        # the attack's own arguments: [BP+1Eh] a backstab, [BP+20h] from behind (a missile only as a
        # hidden archer's shot, DSCLOG's MISSILE_REAR: unseen)
        rear = "unseen" if mode is not None and mode > 1 else "from behind"
        # (bytes: Wake of the Ravager's routine tests the low byte only, its high byte left as it was)
        backstab, behind = (e.arg(0x1E) or 0) & 0xFF, (e.arg(0x20) or 0) & 0xFF
        how = " BACKSTAB" if backstab and behind else f" {rear}" if behind else ""
        chance = hit_chance(need)
        needs = ("hits on anything but a 1" if need <= 2 else "only a 20 hits" if need > 20 else f"needs {need}+")
        head = (f"{g.creature_name(attacker)} attacks {target}{how}{with_what}: d20 = {d20}{note}, "
                f"{needs} ({chance}%), hits AC {thac0 - d20}, target AC {ac} -> {'HIT' if hit else 'miss'}"
                + (f" ({why})" if why else ""))  # (why, for the panel: it leaves the working out)
        # an attack with no weapon (claws, a bite, fists) has no skill, and the kits' for no weapon (DSCLOG's
        # KITS_NATURAL); its item type is a leftover (a thri-kreen's gythka's, at its bite)
        bare = item == -1
        skill = specialize.NONE if bare else self.weapon_skill(attacker, item_type)
        kit_name, kit_hit, _ = self._kit_attack(attacker, None if bare else item_type, mode, target_combatant)
        kit_parts = [(kit_name, kit_hit)] if kit_hit else []
        kit_parts += self._after_setup(attacker_combatant, target_combatant, e, item)
        if weapon and g.is_fine_bow(item):  # (the Spellarcher's Fine Bow: DSCLOG's FINE_HIT, with the kits')
            kit_parts.append(("fine", game.FINE_TO_HIT))
        if weapon and self._elf_weapon(attacker, item, item_type):  # (an elf's +1: DSCLOG's ELF_HIT, with the kits')
            kit_parts.append(("elf", 1))
        if weapon:  # (the Spiritual Hammer's level: DSCLOG's SPELL_BLADES)
            blade, blade_name = sizes.blade_bonus(item_type, g.sheet(attacker), b"")
            kit_parts += [(blade_name, blade)] if blade else []
        dark = daynight.dark_to_hit(attacker_combatant in self.night_pass.dark, target_combatant in self.night_pass.dark)
        night = self._night_hit(attacker, attacker_combatant, target_combatant)
        if night:  # (DSCLOG's NIGHT_HIT, after the elf's)
            dark.append(night)
        kit_parts += self.proficient.blind(attacker, dark)
        number = self._prof_round()  # (the proficiencies': PROF_HIT_T, and PROF_SWING_T's tumble)
        prof_parts = self.proficient.to_hit(attacker, attacker_combatant, target_combatant,
                                            number)
        prof_parts += self.two_heads.confused(attacker, number)
        prof_parts += self.proficient.close(attacker, None if bare else item_type, mode is None or mode > 1)
        shot = self.proficient.arrow(g, attacker, self._bow_shot(item, item_type, mode))  # (PROF_SWING_T's too)
        if shot is not None and shot.made:
            kit_parts.append((proficiencies.DRAW, self.proficient.drawn(attacker)[0]))
        if mode is not None and mode <= 1:
            kit_parts += self.proficient.tumbled(g, target_combatant, attacker_combatant, number)
        hated = self._enemy_hit(attacker, target_combatant)
        if hated:  # (ENEMY_HIT, with the night's)
            kit_parts.append(hated)
        kit_parts += self._rage_counted(e, thac0, specialize.to_hit(skill), kit_parts, prof_parts)
        breakdown = self._thac0_breakdown(e, thac0, attacker, attacker_combatant, target_combatant, weapon, mode, item_type,
                                          (specialize.SKILL_NAMES.get(skill, ""), specialize.to_hit(skill)),
                                          kit_parts)
        if shot is not None:
            breakdown += ". " + self.proficient.arrow_text(attacker, shot)
        if parried:
            breakdown += ". " + self.two_heads.parry_text(target_index, target, ac)
        out = [head, "    " + breakdown]
        if e.displaced:
            out.append("    Cloak of Displacement: the first attack on its wearer in a fight misses")
        elif spoiled:
            out.append(f"    {spoiled}: no missile hits in its winds")
        elif catch is not None:
            out.append(f"    {self.proficient.caught_text(catch)}")
        elif held:
            out.append(f"    {held}: the attack hits automatically, for normal damage (AD&D's rule for a held target)")
        return out + self.proficient.attacked(g, attacker, target_combatant, getattr(self.guest, "allow", lambda ranges: None))

    def _spoiled(self, attacker: Optional[int], target: Optional[int], mode: Optional[int]) -> Optional[str]:
        """The spell that makes this attack miss whatever the d20, None for none: the sequel's (RavDiceLog)."""
        return None

    def _night_hit(self, attacker: Optional[int], attacker_combatant: Optional[int],
                   target_combatant: Optional[int]) -> Optional[Tuple[str, int]]:
        """What the night itself adds to creature ATTACKER's to hit (daynight.night_to_hit); its penalty not
        besides magical darkness (DARK_HIT)."""
        night = daynight.night_to_hit(self.game.sheet(attacker), self.day_night, target_combatant in self.night_pass.lit,
                                      attacker_combatant in self.night_vision.eyes) if attacker is not None else None
        dark = self.night_pass.dark
        return None if night and night[1] < 0 and (attacker_combatant in dark or target_combatant in dark) else night

    def _enemy_hit(self, attacker: Optional[int], target_combatant: Optional[int]) -> Optional[Tuple[str, int]]:
        """What creature ATTACKER's species enemy adds to its to hit against TARGET_COMBATANT (speciesenemy.to_hit)."""
        if not self.species.on or target_combatant is None:
            return None
        return speciesenemy.to_hit(self.game, attacker, self.game.combatant_creature(target_combatant))

    def weapon_skill(self, attacker: Optional[int], item_type: Optional[int]) -> int:
        """A creature's weapon specialization skill with a weapon (specialize.skill), with the rule in
        force (always in Shattered Lands; Wake of the Ravager's control runs turn it off)."""
        if attacker is None or not game.RULES_IN_FORCE & game.RULE_SPECIALIZE:
            return specialize.NONE
        sheet = self.game.sheet(attacker)
        return specialize.skill(sheet, item_type) if len(sheet) >= game.SHEET_SIZE else specialize.NONE

    @staticmethod
    def _rage_counted(e: Entry, thac0: int, skill: int, others: Sequence[Tuple[str, int]],
                      parts: List[Tuple[str, int]]) -> List[Tuple[str, int]]:
        """The proficiencies' PARTS of a THAC0, without a foe's rage where the game had worked it out before the taunt: the
        gladiator's other swings of the same attack."""
        rage = sum(n for why, n in parts if why in proficiencies.RAGES)
        after, bonus = e.parent_local(game.SETUP_THAC0_LOCAL), e.parent_local(game.SETUP_BONUS_LOCAL)
        if rage and None not in (after, bonus) and thac0 == after - bonus - skill - sum(n for _, n in (*others, *parts)) + rage:
            return [(why, n) for why, n in parts if why not in proficiencies.RAGES]
        return parts

    def _thac0_breakdown(self, e: Entry, thac0: int, attacker: int, attacker_combatant: int,
                         target_combatant: int, weapon, mode: int, item_type: Optional[int] = None,
                         skill: Tuple[str, int] = ("", 0),
                         kit: Sequence[Tuple[str, int]] = ()) -> str:
        """'THAC0 16, +6 STR, +1 Blessed, ... = 9', from the attack setup's locals and the game's rules
        (and SKILL, weapon specialization's (name, to-hit), which DSCLOG takes off after them)."""
        g = self.game
        base = struct.unpack("b", g.creature(attacker)[game.CREATURE_THAC0:game.CREATURE_THAC0 + 1])[0]  # (signed)
        beast = kit[0] if attacker in self._shape.live and kit and kit[0][0] == self._shape.blows(g, attacker).name \
            else None  # (a druid's beast: in its own THAC0 already)
        if beast:
            base, kit = base + beast[1], kit[1:]
        after_f1, hit_bonus = e.parent_local(game.SETUP_THAC0_LOCAL), e.parent_local(game.SETUP_BONUS_LOCAL)
        rear, backstab = (None if v is None else v & game.SETUP_FLAG_MASK
                          for v in (e.parent_local(game.SETUP_REAR_LOCAL), e.parent_local(game.SETUP_BACKSTAB_LOCAL)))
        parts: List[Tuple[str, int]] = []
        # the cahulaks' rule (DSCLOG's CAHULAKS): each swing the main head's penalty, in the setup's
        # bonus; the off head's swing (the round's last) its more added to [BP+0Ah] after it
        heads = None
        if mode is not None and mode <= 1 and item_type in game.CAHULAKS_TYPES:
            heads = (g.two_weapons(attacker, 0, "main"), g.two_weapons(attacker, 0, "off"))
        expected = None if None in (after_f1, hit_bonus) else after_f1 - hit_bonus - skill[1] - sum(v for _, v in kit)
        off_head = bool(heads) and expected is not None and heads[0][1] != heads[1][1] \
            and thac0 == expected + heads[0][1] - heads[1][1]
        # the gythka's piercing attack (DSCLOG's PIERCE_SWING): the round's first melee swing PIERCE_TO_HIT
        # worse, added to [BP+0Ah] after the setup
        piercing = mode is not None and mode <= 1 and specialize.kind_of(item_type) == specialize.KINDS.index("gythka") \
            and g.rules & game.RULE_CAHULAKS and expected is not None and thac0 == expected + PIERCE_TO_HIT
        if piercing:
            expected += PIERCE_TO_HIT
            kit = tuple(kit) + (("Piercing Strike", -PIERCE_TO_HIT),)
        if expected is None or thac0 != expected and not off_head:
            named = f", {signed(skill[1])} {skill[0]}" if skill[1] else ""  # (DSCLOG's, taken off last)
            return f"THAC0 {base} base, {signed(base - thac0 - skill[1])} in bonuses{named} = {thac0}"
        rear_hit = min((kits.rear_to_hit(k) for k in g.kit_ids(attacker)), default=kits.REAR) \
            if attacker < game.PARTY_SIZE else kits.REAR  # (DSCLOG's KIT_REAR)
        if rear:
            what = "unseen" if mode is not None and mode > 1 else "from behind"  # (a missile: a hidden archer's)
            parts.append((what + (" (Rescuer)" if rear_hit != kits.REAR else ""), rear_hit))
        if backstab:
            parts.append(("backstab", 2))
        situational = base - after_f1 - rear_hit * bool(rear) - 2 * bool(backstab)
        effects = g.effects()
        on = lambda combatant, eid: any(x.owner == combatant and x.id == eid for x in effects)
        if beast:
            parts.append(beast)
            situational -= beast[1]
        for name, value in self._hit_effects(attacker, attacker_combatant, target_combatant, mode, item_type, e):
            parts.append((name, value))
            situational -= value
        if situational:
            parts.append(("STR" if mode is not None and mode <= 1 else "DEX", situational))
        rest = hit_bonus
        if weapon:
            if weapon.plus and self._plus_counts(target_combatant, on):
                parts.append(("weapon", weapon.plus))
                rest -= weapon.plus
            if not weapon.plus and not weapon.nonmagical_flag and weapon.material in MATERIAL_TO_HIT:
                penalty = MATERIAL_TO_HIT[weapon.material]
                parts.append((MATERIALS[weapon.material].lower(), penalty))
                rest -= penalty
        elif self.CLAW_IN_SETUP and g.rules & game.RULE_NEW_SPELLS and on(attacker_combatant, game.CLAW_EFFECT) \
                and not e.parent_local(game.SETUP_NATURAL_LOCAL):  # (the first set's alone: not a thri-kreen's bite)
            parts.append(("Erdlu Claw", 1))  # (unarmed: DSCLOG's NS_FIST, in [BP-8])
            rest -= 1
        # With two weapons ready the game adjusts every melee attack by the DEX table it
        # also uses for initiative, sign flipped and never below 0 (rangers excepted): a
        # bonus at DEX 5 or less, nothing otherwise. The manual's off-hand penalty isn't there,
        # unless the Loader's rule puts AD&D's in (GameData.two_weapons).
        weapons_ready = e.parent_local(game.SETUP_READY_LOCAL)
        if heads:
            why, value = heads[1] if off_head else heads[0]
            if value:
                parts.append((why, value))
            rest -= heads[0][1]  # (the main head's in the setup's bonus; the off head's more in THAC0)
        elif mode is not None and mode <= 1 and weapons_ready is not None and weapons_ready >= 2:
            item = e.arg(0x12)
            slot = None
            if item is not None and 0 <= item < game.NO_ITEM:
                at = game.far_pointer(g.guest, g.ds, game.ITEMS_PTR) + item * game.ITEM_SIZE
                slot = g.guest.read(at + game.ITEM_SLOT, 1)[0]
            why, two_weapons = g.two_weapons(attacker, slot)
            if two_weapons:
                parts.append((why, two_weapons))
                rest -= two_weapons
        if attacker_combatant is not None and attacker_combatant >= 4:
            difficulty = g.difficulty() - 1
            if difficulty:
                parts.append(("difficulty", difficulty))
                rest -= difficulty
        if rest:
            parts.append(("off-hand and other", rest))
        if skill[1]:
            parts.append(skill)
        parts += kit
        text = ", ".join(f"{signed(v)} {name}" for name, v in parts if v)
        return f"THAC0 {base}" + (f", {text}" if text else "") + f" = {thac0}"

    def _hit_effects(self, attacker: int, attacker_combatant: int, target_combatant: int, mode: Optional[int],
                     item_type: Optional[int], e: Entry) -> List[Tuple[str, int]]:
        """What the attack set-up's to-hit routine (5B8h:EDh) gives besides STR or DEX, as [(name, to hit)]:
        the spell effects it checks (from its code), Prayer, and the mod's (the Girdle of Urnst, Fogbolt, a
        stinkpot's Nauseated)."""
        g = self.game
        effects = g.effects()
        on = lambda combatant, eid: any(x.owner == combatant and x.id == eid for x in effects)
        parts: List[Tuple[str, int]] = []
        for eid, value in ((7, 1), (12, -1), (47, -4), (49, 1)):  # (Fogbolt's below, with Blur)
            if on(attacker_combatant, eid):
                parts.append((EFFECT_NAMES[eid], value))
        if g.effect_from(attacker_combatant, game.CONTROLLED_EFFECT, game.CONTROL_BODY_SPELL):
            parts.append(("Control Body", game.CONTROL_BODY_TO_HIT))
        if on(target_combatant, 55):
            parts.append(("target's Blur", -2))
        if self._halfling_shot(attacker, mode, item_type, e):
            parts.append(("halfling", 1))
        parts += self._mod_hit_effects(attacker_combatant, target_combatant, mode, item_type, on)
        prayer = next((x for x in effects if x.owner == attacker_combatant and x.id == 73), None)
        if prayer:
            caster = g.combatant_creature(prayer.caster)
            same = caster is not None and g.creature(caster)[game.CREATURE_SIDE] == g.creature(attacker)[game.CREATURE_SIDE]
            parts.append(("Prayer", 1 if same else -1))
        return parts

    CLAW_IN_SETUP = True  # (Erdlu Claw's +1 in the set-up's bonus: DSCLOG's NS_FIST; the sequel's after it)

    def _after_setup(self, attacker_combatant: Optional[int], target_combatant: Optional[int] = None,
                     e: Optional[Entry] = None, item: Optional[int] = None) -> List[Tuple[str, int]]:
        """To-hit changes the helper makes to THAC0 after the set-up, as (name, to hit) (none here: Shattered
        Lands' are in the set-up's locals, the kits' and the Fine Bow's aside)."""
        return []

    def _plus_counts(self, target_combatant: int, on) -> bool:
        """Whether the weapon's plus is in the set-up's bonus (always in Shattered Lands)."""
        return True

    def _elf_weapon(self, attacker: int, item: Optional[int], item_type: Optional[int]) -> bool:
        """Whether the attack gets an elf's +1 (game.elf_weapon: DSCLOG's and DSCLOG2's ELF_HIT, after the
        set-up): a weapon (the attack's item, its [BP+12h]) of a bow, a long sword or a short sword's type, in
        melee or a shot, an elf's."""
        return item is not None and 0 <= item < game.NO_ITEM \
            and game.elf_weapon(self.game.sheet(attacker), item_type)

    def _halfling_shot(self, attacker: int, mode: Optional[int], item_type: Optional[int], e) -> bool:
        """Whether the attack gets a halfling's +1 (game.halfling_shot: the Loader's halfling_range and
        halfling_sling): a shot (a distance past game.HALFLING_RANGE) with a weapon (the attack's item, its
        [BP+12h], -1 for none: Shattered Lands' staff sling is item type 0), a sling or a staff sling."""
        return mode is not None and mode > game.HALFLING_RANGE and item_type is not None \
            and e.arg(0x12) not in (None, -1) and game.halfling_shot(self.game.sheet(attacker), item_type)

    def _mod_hit_effects(self, attacker_combatant: int, target_combatant: int, mode: Optional[int],
                         item_type: Optional[int], on) -> List[Tuple[str, int]]:
        """The mod's to-hit changes in the set-up's: the target's Girdle of Urnst (DSCLOG's ITEM_REAR),
        Fogbolt and a stinkpot's Nauseated (NS_HIT)."""
        g = self.game
        parts: List[Tuple[str, int]] = []
        if mode is not None and mode <= 1 and specialize.kind_of(item_type) in worldgear.SWORD_KINDS \
                and g.wears_type(g.combatant_creature(target_combatant), game.URNST_GIRDLE_TYPE, WAIST_SLOT):
            parts.append(("target's Girdle of Urnst", -worldgear.URNST_AC))
        if on(attacker_combatant, game.FOG_EFFECT):
            parts.append(("Fogbolt", -3))
        if on(target_combatant, game.FOG_EFFECT):
            parts.append(("target's Fogbolt", 2))
        if on(attacker_combatant, game.STINK_EFFECT):
            parts.append((EFFECT_NAMES[game.STINK_EFFECT], game.STINK_TO_HIT_MOD))
        return parts

    def _creature_kind(self, combatant: Optional[int]) -> int:
        """A combatant's creature kind (its record's +16h; 0: people, or unreadable)."""
        creature = self.game.combatant_creature(combatant) if combatant is not None else None
        rec = self.game.creature(creature) if creature is not None else b""
        return struct.unpack_from("<H", rec, CREATURE_KIND)[0] if len(rec) >= CREATURE_KIND + 2 else 0

    def _mends_itself(self, combatant: int) -> bool:
        """Whether the game gives the combatant's kind 3 HP twice a round (782A3h: the mastyrials and three more of
        Shattered Lands' kinds; none in the sequel)."""
        kind = 0 if getattr(self.game, "sequel", False) else self._creature_kind(combatant)
        try:
            return bool(kind and self._kind_tables().properties[kind] >> monsters.MENDS_BIT & 1)
        except (struct.error, IndexError, ValueError):
            return False

    def _brings_disease(self, kind: int) -> bool:
        """KIND's hits bring disease on the special effect's 1 in 10. The game rolls that d10 for creatures
        of every kind and looks at the kind only after a 1 (7A9A7h), so for the others it does nothing."""
        try:
            return bool(self._kind_tables().properties[kind] >> monsters.DISEASE_BIT & 1)
        except (struct.error, IndexError, ValueError):
            return False

    def _dice_roll(self, e: Entry, show_all: bool, now: float) -> List[str]:
        weapon = e.parent_code.startswith(WEAPON_DAMAGE_RETURN)
        # Two routines roll NdS with this code; only the weapon one takes a bonus argument
        count, sides, bonus = e.arg(6), e.arg(8), e.arg(0x0A) if weapon else 0
        key = (e.ss, e.bp, e.cs, e.ip, count, sides)
        if now - self._dice_at.get(key, now) > DICE_GAP:  # (a roll that never ended: its dice aren't this one's)
            del self._dice[key]
        faces = self._dice.setdefault(key, [])
        faces.append(scaled(e.raw, sides) + 1)
        if len(faces) < count:
            self._dice_at[key] = now
            return []
        del self._dice[key]
        self._dice_at.pop(key, None)
        faces_text = "[" + " + ".join(map(str, faces)) + "]"
        if not weapon:
            shot = e.parent_code.startswith((BARRIER_SHOT_RETURN, *BARRIER_SHOT_STUBS))
            if shot or (e.parent_code.startswith((SPELL_DAMAGE_RETURN, OVERLAY_TRAP))
                        and e.parent_arg(0x0E) in BARRIER_BACK):
                target = e.parent_arg(0x0A if shot else 0x0C)
                return self.flush(now, force=True) + [
                    f"    Inertial Barrier around {self._name(target)}: {count}d{sides} = {faces_text} = {sum(faces)} "
                    "off the damage"]
            if count == 1 and sides == 20 and (e.parent_code.startswith(TURN_ROLL_RETURN) or self._overlay_turn(e)):
                return self._turn_undead(e, faces[0], now)
            if count == 1 and sides == 20 and self._is_save_roll(e):
                return self._save_roll(e, now)
            if count == 1 and sides == 10 and e.parent_code.startswith(SPECIAL_EFFECT_RETURNS):
                target, attacker = e.parent_arg(6), e.parent_arg(8)
                kind = self._creature_kind(attacker)
                if not self._brings_disease(kind):
                    return []
                outcome = "it works" if faces[0] == 1 else "no effect"
                # (a Tari's 1: DSCLOG's TARI_BITE rolls a d2 too, the disease only on a 1 of that)
                if faces[0] == 1 and kind == TARI_KIND and e.parent_code.startswith(SPECIAL_EFFECT_RETURNS[1]):
                    outcome = "a d2 decides next (the manual's chance is 1 in 20)"  # (its line follows)
                return [f"    {self._name(attacker)}'s special effect on {self._name(target)}: d10 = {faces[0]}, "
                        f"works on a 1 -> {outcome}"]
            if e.parent_code.startswith(CREATION_ABILITY_RETURN):
                return self._creation_ability(e, sum(faces), now)
            if count == 1 and e.parent_code.startswith(LEVEL_HP_RETURNS) and e.parent_arg(2) == CREATION_HP_CALLER:
                return self._creation_hp_roll(e, sides, faces[0], now)
            if count == 1 and e.parent_code.startswith(LEVEL_HP_RETURNS) and self.game.creation_up():
                return []  # (the sequel's creation screen: worked out on a member's sheet, whose CON isn't the new character's)
            if count == 1 and any(e.parent_code.startswith(c) for c in SOUND_PICK_RETURNS):
                return [f"    A fighter's sound picked at random: 1d{sides} = {faces[0]}"] if show_all else []
            if count == 1 and any(e.parent_code.startswith(c) for c in RANDOM_NAME_RETURNS):
                return [f"Character creation: a name picked at random, 1d{sides} = {faces[0]}"]
            if count == 1 and sides == 4 and self.HEAT_RETURN and e.parent_code.startswith(self.HEAT_RETURN):
                return self.flush(now, force=True) + [  # (the sequel's own Sunstroke: its heat at the creature's turn)
                    f"    Sunstroke's heat on {self._name(e.parent_arg(6))}: 1d4 = {faces[0]} fire damage"]
            if count == 1 and sides == 20 and e.parent_code.startswith(self.DODGE_RETURN):
                outcome = "dodged: no damage" if faces[0] > 8 else "not dodged"
                dodger = self.game.combatant_creature(e.parent_arg(6))
                if faces[0] > 8 and dodger is not None:
                    self._retire_last_hit(dodger)  # (no "takes none of the damage" after it)
                return self.flush(now, force=True) + [
                    f"    {self._name(e.parent_arg(6))} (a thri-kreen of the 7th level or higher) tries to dodge a missile: "
                    f"d20 = {faces[0]}, needs 9+ -> {outcome}"]
            if count == 1:
                level_up = self._level_hp(e, sides, faces[0])
                if level_up is not None:
                    return level_up
            if count == 1 and sides == 10 and e.parent_code.startswith(CONFUSION_ROLL_RETURN):
                what = next(text for top, text in CONFUSION_RESULTS if faces[0] <= top)
                return self.flush(now, force=True) + [
                    f"{self._name(e.parent_arg(6))} is confused: d10 = {faces[0]} -> {what}"]
            if count == 1 and sides == 2 and e.parent_code.startswith(RANDOM_SIDE_RETURN):
                side = "the party's" if faces[0] == 1 else "the monsters'"
                return [f"    {self._name(e.parent_arg(6))} fights on {side} side this turn (d2 = {faces[0]})"]
            if e.parent_code.startswith(STRENGTH_ROLL_RETURN) and e.parent_arg(0x0E) is not None:
                spell, target = e.parent_arg(0x0E), e.parent_arg(6)
                self._spell_cast(spell, now)
                if spell == game.FRIENDS_SPELL:  # (Friends, a new spell, uses Strength's code, rolling 2d4)
                    total = sum(faces)
                    return self.flush(now, force=True) + [
                        f"Friends: {count}d{sides} = {faces_text} = {total} -> {self._name(target)}'s CHA +{total} "
                        f"while it lasts (at most {game.FRIENDS_MOST})"]
                # (Cat's Grace, a new spell, uses Strength's code for DEX)
                ability = "DEX" if spell == game.GRACE_SPELL else "STR"
                why = ""
                if spell in (game.STRENGTH_SPELL, game.GRACE_SPELL) and self.game.spells_manual():
                    creature = self.game.combatant_creature(target) if target is not None else None
                    die, cls = game.manual_die(spell, self.game.sheet(creature) if creature is not None else b"")
                    why = f" ({cls})" if cls and die == sides else ""  # (DSCLOG's STRENGTH_SITE: by class)
                return self.flush(now, force=True) + [
                    f"{self.game.spell_name(spell)}: 1d{sides} = {faces[0]}{why} -> {self._name(target)}'s {ability} "
                    f"+{faces[0]} while it lasts (at most {STR_MOST})"]
            if count == 1 and sides == 100 and e.parent_code.startswith(RESISTANCE_ROLL_RETURN):
                return self._magic_resistance(e.parent_arg(6), e.parent_arg(8), faces[0], e.parent_arg(0x0A))
            if count == 1 and sides == 100 and (e.parent_code.startswith(IMAGE_SPELL_RETURN) or self._overlay_image(e)):
                target, caster = e.parent_arg(6), e.parent_arg(8)
                if target is None or caster is None or e.parent_arg(0x12) == IMAGE_VANISH:
                    return []
                ours = (target < game.PARTY_SIZE) == (caster < game.PARTY_SIZE)
                return self.flush(now, force=True) + [
                    self._image_line(target, faces[0], 0 if ours else self.game.image_chance(target), spell=True)]
            if count == 1 and sides == 100 and e.parent_code.startswith(DISPEL_ROLL_RETURN):
                return self._dispel(e, faces[0])
            if count == 1 and sides == 20 and e.parent_code.startswith(DETONATE_ROLL_RETURN):
                return []  # (DET_ITEM's record shows it, with the item and the number)
            if count == 1 and sides == 100 and e.parent_code.startswith(RAISE_ROLL_RETURN):
                self.deaths.raising.rolled = faces[0]  # (told with what it needed: deathrules)
                return self.flush(now, force=True) + ([] if self.deaths.on else [f"    Raise Dead: d100 = {faces[0]}"])
            told = self._sequel_spell_roll(e.parent_code, count, sides, faces)
            if told is not None:
                if e.parent_code.startswith(HEAL_ROLL_RETURN) and self._lies_dead(e.parent_arg(6)):
                    told = f"Heal: {self._name(e.parent_arg(6))} is dead -> unaffected"
                return self.flush(now, force=True) + [told]
            if count == 1 and sides == 20 and e.parent_code.startswith(SAVE2_ROLL_RETURN):
                return self.flush(now, force=True) + [self._other_save(e.parent_arg(6), e.parent_arg(8), faces[0])]
            if count == 1 and sides == 20 and e.parent_code.startswith(ITEM_ROLL_RETURNS):
                return []  # (the item save's record shows it, with the item and the number: KIND_ITEM)
            if count == 1 and sides == 20 and e.parent_code.startswith(ABJURE_ROLL_RETURN):
                self._spell_cast(e.parent_arg(0x0E) or None, now)
                return self.flush(now, force=True) + self._abjure(e, faces[0])
            if count == 1 and e.parent_code.startswith(SUMMON_ROLL_RETURN):
                creatures = next((n for code, n in SUMMON_CREATURES.items() if e.parent_code.startswith(code)), sides)
                return [f"    Summoning: 1d{sides} = {faces[0]} picks which of its {creatures} creatures comes"]
            if e.parent_code.startswith(CHARGE_USED_RETURN) or self._overlay_charge(e, count, sides):
                who, eid = self._name(e.parent_arg(6)), e.parent_arg(8)
                if eid == ACID and count == 1:  # (DSCLOG's BURN_PASS: Sunstroke's heat; its line KIND_HEAT's)
                    return []
                if eid == ACID:
                    self._acid_burn = True  # (the damage's own duration roll after it means nothing)
                    return self.flush(now, force=True) + [
                        f"    {EFFECT_NAMES[ACID]} on {who}: {count}d{sides} = {faces_text} = {sum(faces)} acid damage"]
                # the 2d4 means nothing here: a Stoneskin, Ironskin, Mirror Image... used a charge
                owner = e.parent_arg(6)
                left = self._charges_after(owner, eid)
                spell = self._charge_spells.get((owner, eid))
                said = self.game.spell_name(spell) if spell is not None else EFFECT_NAMES.get(eid, f"effect {eid}")
                self._float(owner, f"{said}: {left} left" if left else f"{said} ends", labels.CHARGE_INK, now, priority=1)
                tail = f"{left} left" if left else "none left: it ends"
                if eid == game.MIRROR_EFFECT:
                    return [f"    {EFFECT_NAMES[eid]} on {who}: an image vanishes, {tail}"]
                name = EFFECT_NAMES.get(eid, f"effect {eid}")
                if eid == game.EFFECT_STONESKIN and self._stoneskin_stopped(owner, now):
                    return [f"    {name} on {who}: the blow stopped, one charge used, {tail}"]
                return [f"    {name} on {who}: one charge used, {tail}"]
            handler = next((bonus for code, bonus in SPELL_HANDLER_RETURNS if e.parent_code.startswith(code)), None)
            if handler is not None and e.parent_arg(0x0E) is not None:
                spell = e.parent_arg(0x0E)
                self._spell_cast(spell, now)
                target = e.parent_arg(6)
                if (handler or spell in kits.CURE_DICE) and self._lies_dead(target):  # (a cure: neither game gives the dead any)
                    return self.flush(now, force=True) + [f"{self.game.spell_name(spell)}: {self._name(target)} is dead -> unaffected"]
                if spell == game.HEAL_SPELL and not self.game.sequel:  # (it runs Cure Critical Wounds' dice, and heals everything)
                    self._cure_due = CURES_ALL, now
                    return self.flush(now, force=True) + [f"{self.game.spell_name(spell)}: all hit points restored"]
                line = f"{self.game.spell_name(spell)}: {count}d{sides} = {faces_text}"
                if handler:
                    line += f" {signed(handler)}"
                caster = self.game.combatant_creature(e.parent_arg(8)) if e.parent_arg(8) is not None else None
                outdoors = caster is not None and self.game.outdoors(caster)
                kid = next((k for k in self.game.kit_ids(caster) if kits.cure_bonus(k, spell, outdoors)
                            or kits.cure_die(k, spell)), 0) if caster is not None else 0
                out = self.flush(now, force=True)
                extra = kits.cure_die(kid, spell)
                self._cure_due = sum(faces) + handler + (1 if extra else kits.cure_bonus(kid, spell, outdoors)), now
                if extra:
                    self._held_cure = PendingCure(e, f"{line} + 1d{extra} {kits.name(kid)}", extra, now)
                    return out
                bonus = kits.cure_bonus(kid, spell, outdoors)
                if bonus:
                    line += f" {signed(bonus)} {kits.name(kid)}"
                return out + [f"{line} = {sum(faces) + handler + bonus}"]
            if e.parent_code.startswith(SPELL_DURATION_RETURN) or self._overlay_duration(e, count, sides):
                lasts = self._spell_duration(e, count, sides, faces)
                return [] if self._unreached.holds(e.parent_arg(6), lasts) else lasts
            if e.parent_code.startswith(SPELL_DAMAGE_RETURN):
                self._spell_cast(e.parent_arg(6), now)
                return self.flush(now, force=True) + [self._spell_damage(e, count, sides, faces)]
            steps = self._missile_steps(e, count, sides)
            if steps is not None:
                self._spell_cast(e.parent_arg(6), now)
                return self.flush(now, force=True) + [self._spell_damage(e, count, sides, faces, steps)]
            if sides > 1:  # the game sometimes "rolls" 1d1
                pending = PendingDice(f"{count}d{sides} = {faces_text} = {sum(faces)}", now,
                                      damage=e.parent_code.startswith(SPELL_DAMAGE_RETURN))
                target, spell = e.parent_arg(6), e.parent_arg(8)
                if count == 1 and sides == 100 and target is not None and game.cast_spell(spell) \
                        and self.game.combatant_creature(target) is not None:
                    pending.resistance = (target, spell, faces[0], e.parent_arg(0x0A))
                self._pending.append(pending)
            return []
        g = self.game
        attacker, mode = e.parent_arg(0x0E), e.parent_arg(0x16)
        total = max(sum(faces) + bonus, 1)
        bare = e.parent_arg(0x12) == -1  # (no weapon: its type a leftover, as in the THAC0 line)
        skill = specialize.NONE if bare else self.weapon_skill(attacker, e.parent_arg(0x14))
        extra = specialize.damage(skill)
        kit_name, _, kit = self._kit_attack(attacker, None if bare else e.parent_arg(0x14), mode, e.glob[0])
        # (a weak material's: game.MATERIAL_DAMAGE, for a real weapon with no plus)
        weapon = g.weapon(e.parent_arg(0x12), e.parent_arg(0x14)) if e.parent_arg(0x12) is not None else None
        material = MATERIAL_DAMAGE.get(weapon.material, 0) if weapon and weapon.sides and not weapon.plus \
            and not weapon.nonmagical_flag else 0
        number = self._prof_round()  # (the proficiencies': PROF_DAMAGE_T)
        prof = self.proficient.damage(attacker, e.parent_arg(0x18), self._enemy_hit(attacker, e.glob[0]) is not None,
                                      self._bow_shot(e.parent_arg(0x12), e.parent_arg(0x14), mode), number) \
            + self.two_heads.confused(attacker, number)
        own = bonus - extra - kit - material - sum(n for _, n in prof)
        # the spells' weapons as the Player's Handbook has them (DSCLOG's SPELL_BLADES): the Flame Blade's
        # 2 more on an undead, the Spiritual Hammer's 1 more from 7th level and 2 from 13th (its own +1 the first)
        blade, blade_name = sizes.blade_bonus(e.parent_arg(0x14), g.sheet(attacker) if weapon else b"",
                                              g.sheet(g.combatant_creature(e.glob[0])) if weapon
                                              and g.combatant_creature(e.glob[0]) is not None else b"")
        own -= blade
        natural, later = self._last_natural[1:] if not weapon and self._last_natural \
            and self._last_natural[0] == attacker else ("weapon", 0)  # (a thri-kreen's bite's +1)
        # Body Weaponry's arm on a large target: a broadsword's 1d6+1 for its 2d4 (DSCLOG's SIZE_DICE)
        body_large = not weapon and (count, sides) == (1, 6) and not later and any(
            x.owner == e.parent_arg(0x18) and x.id == game.BODY_WEAPONRY_EFFECT for x in g.effects())
        if body_large:
            natural = "Body Weaponry"
        steps = f"{count}d{sides} = {faces_text}" + (f" {signed(own)} {natural}" if own else "") \
            + (f" {signed(material)} {MATERIALS[weapon.material].lower()}" if material else "") \
            + (f" {signed(extra)} {specialize.SKILL_NAMES[skill]}" if extra else "") \
            + (f" {signed(kit)} {kit_name}" if kit else "") \
            + "".join(f" {signed(n)} {why}" for why, n in prof) \
            + (f" {signed(blade)} {blade_name}" if blade else "")
        grand = skill == specialize.GRAND
        own_dice = (weapon.count, weapon.sides) if weapon and weapon.sides else None
        if own_dice and grand and (count, sides) == (own_dice[0], specialize.next_die(own_dice[1])):
            steps += f" (d{sides} instead of d{own_dice[1]}: grand mastery)"
        elif own_dice and (count, sides) != own_dice and e.parent_arg(0x14) == game.STAFF_SLING_TYPE \
                and (count, sides) == game.STINK_DICE and mode is not None and mode > 1:
            steps += f" ({count}d{sides} instead of {own_dice[0]}d{own_dice[1]}: a stinkpot)"  # (DSCLOG2's STINK_SWING)
        elif own_dice and (count, sides) != own_dice:  # (DSCLOG's SIZE_DICE)
            large = e.parent_arg(0x14) != sizes.SHILLELAGH_TYPE
            steps += f" ({count}d{sides} instead of {own_dice[0]}d{own_dice[1]}: " \
                + (("a large target, grand mastery)" if grand else "a large target)") if large
                   else "the target isn't large)")
        elif grand:
            steps += " (grand mastery)"
        elif body_large:
            steps += " (1d6+1 instead of 2d4: Body Weaponry on a large target)"
        if sum(faces) + bonus < 1:
            steps += " (raised to the minimum of 1)"
        dice = sum(faces)  # (the weapon's dice: Enlarge's and a backstab's with their rules)
        if mode is not None and mode <= 1:  # melee: the game adds the attacker's STR bonus
            strength = g.creature(attacker)[game.CREATURE_ABILITIES]
            str_bonus = g.str_damage(strength)
            if str_bonus:
                steps += f" {signed(str_bonus)} STR {strength}"
                total += str_bonus
            # Enlarge: +10% a level of the spell, the levels of every Enlarge on the attacker added
            # up (598:52h), on the weapon's dice only, rounded up, the rest added once (RULE_ENLARGE,
            # DSCLOG's ENL_SITE); with no dice the game's (DSUN 7C211h): the whole, rounded down
            level = self._enlarge_level(e.parent_arg(0x18))
            if level:
                percent = 100 + 10 * level
                if dice > 0:
                    enlarged = -(-dice * percent // 100)
                    total += enlarged - dice
                    steps += f" +{enlarged - dice} Enlarge (the dice {dice} x{percent}% = {enlarged}, level {level})"
                    dice = enlarged
                else:  # (32-bit idiv: toward 0)
                    total = int(total * percent / 100)
                    steps = f"({steps}) x{percent}% Enlarge (level {level})"
            if any(x.owner == e.parent_arg(0x18) and x.id == game.GRAFT_EFFECT for x in g.effects()):
                total += game.GRAFT_DAMAGE
                steps += f" {signed(game.GRAFT_DAMAGE)} Graft Weapon"
        # a backstab (a thief attacking from right behind, see the THAC0 line) multiplies the
        # weapon's dice, the rest added once, on the attacker's first attack of the round: x2, x3
        # from thief level 5, x4 from 9, x5 from 13 (RULE_BACKSTAB, DSCLOG's STAB_TIMES; the game
        # multiplies all of it, on the first two attacks). The attack's frame: [BP+1Eh] backstab,
        # [BP+20h] from behind, [BP-14h] the attacks already made this round (game.ATTACKS_MADE_LOCAL:
        # the sequel's [BP-16h])
        backstab, rear, made = e.parent_arg(0x1E), e.parent_arg(0x20), e.parent_local(game.ATTACKS_MADE_LOCAL)
        backstab, rear = (None if backstab is None else backstab & 0xFF), (None if rear is None else rear & 0xFF)  # (bytes: the sequel's)
        adnd = bool(g.rules & game.RULE_BACKSTAB)
        if backstab and rear and made is not None and made <= (0 if adnd else 1):
            sheet = g.sheet(attacker)
            thief = [sheet[game.SHEET_LEVELS + i] for i in range(3) if sheet[game.SHEET_CLASSES + i] == THIEF]
            times = min(2 + (max(thief[0], 1) - 1) // 4, 5) if thief else 2
            times = max(kits.backstab_times(k, times) for k in g.kit_ids(attacker) or [0])  # (an Assassin's one more, a
            # foe's too: DSCLOG's STAB_TIMES)
            if attacker < game.PARTY_SIZE:
                times = max(times, self.proficient.of(attacker).stab)  # (a Stalker's: PROF_STAB_T)
            if adnd:
                more = (times - 1) * dice
                total += more
                steps += f" +{more} backstab (the dice {dice} x{times} = {dice * times})"
            else:  # (the game's: all of it, a rule off in the sequel, DSCLOG2's STAB_TIMES)
                total *= times
                steps = f"({steps}) x{times} backstab"
        doubles = self.proficient.doubles(attacker, number)
        single = total
        if doubles:  # (all of it: PROF_DOUBLE_T)
            total *= 2
            steps = f"({steps}) x2 {doubles}"
        # a held (Paralyzed) or Out Cold target takes the damage as it is, AD&D's (RULE_HELD, DSCLOG's
        # HELD_DAMAGE; the game doubles it: the attack routine's x2 at 58B0Dh, "shl ax,1")
        helpless = self._helpless(e)
        if total > 0 and any(x.owner == e.glob[0] and x.id == game.BIOFEEDBACK_EFFECT for x in g.effects()):
            # (the game's own 2 off a blow, 79BF9h, leaving none of 2 or less; at least 1 with the
            # spells as the manual has them: DSCLOG's BIO_SITE)
            less = min(game.BIOFEEDBACK_LESS, total - (1 if g.spells_manual() else 0))
            if less:
                total -= less
                steps += f" -{less} Biofeedback"
        prayer = g._prayer(attacker, [x for x in g.effects() if x.owner == e.parent_arg(0x18)]) if total > 0 else None
        if prayer:  # (as the blow lands, after the rest: 79C8Ah, the sequel's 83492h. Without it 18 HP went at a hit "for 17": #1955)
            total += prayer
            steps += f" {signed(prayer)} Prayer"
        if self._second_head is not None \
                and specialize.kind_of(e.parent_arg(0x14)) == specialize.KINDS.index("double spear"):
            # (the double spear's second head, at a specialist's second foe: 1 less, at least 1;
            # DSCLOG's SF_LESS, its frame the MN_SECOND line's. The weapon by its kind, as DSCLOG2
            # knows the sequel's double spear, a type of its own; the wielder DSCLOG's line has by
            # its creature, DSCLOG2's by its combatant, the attack's [BP+18h])
            foe, wielder = self._second_head[:2]
            if foe == e.glob[0] and wielder in (attacker, e.parent_arg(0x18)) and (single if doubles else total) > 1:
                less = 2 if doubles else 1  # (taken off before the doubling)
                total -= less
                steps += f" -{less} second foe"
            self._second_head = None
        target = g.combatant_creature(e.glob[0])
        if target is not None:  # so the HP it takes isn't put down to a spell being cast
            self._hit(target, total, now)
        line = f"{g.creature_name(attacker)} hits {self._struck(e.glob[0])} for {total}: {steps}"
        out = ["  " + line] + self._wards.hit(e.glob[0], self._struck(e.glob[0]), total, now)
        # (a Poisoner's melee hit uses that hand's dose whatever the target: DSCLOG's PROBE_POISON;
        # up to 2.17 only a helpless target's hit was counted, so a held foe's later hit with the
        # same weapon was logged as poisoned). A foe's too in the sequel (npckits.py's Runner: POISON_HIT)
        dosed = mode is not None and mode <= 1 and (attacker < game.PARTY_SIZE or game.SPEC_MORE) \
            and kits.POISONER in g.kit_ids(attacker) and self._poison_dose(attacker, e.parent_arg(0x12))
        if helpless and dosed:
            # a Poisoner's melee hit queues the monsters' poison (DSCLOG's PROBE_POISON: each hand's
            # weapon's first hit in a fight), whose save a helpless target doesn't roll (79B0Ch): no save
            # line, so it is named here, and its HP fall, landing after the round's next swing at
            # times, is put down to it (_poison_taken)
            if target is not None:
                self._poison_due.setdefault(target, []).append(now)
            out.append(f"  {g.combatant_name(e.glob[0])} is poisoned by the hit: {g.spell_name(kits.POISON_POWER)}, "
                       f"no saving throw ({helpless})")
        return out

    def _poison_dose(self, member: int, item: Optional[int]) -> bool:
        """Whether a Poisoner's melee hit with ITEM poisons, as DSCLOG's PROBE_POISON has it: that
        hand's weapon (the left hand's, its slot 10, or the right's) not used yet this fight; marked
        used."""
        hand = 0
        if item is not None and 0 <= item < game.NO_ITEM:
            try:
                rec = self.game.guest.read(spellarrows.item_address(self.game, item), game.ITEM_SIZE)
                hand = 4 if len(rec) > game.ITEM_SLOT and rec[game.ITEM_SLOT] == POISON_OFF_SLOT else 0
            except (struct.error, IndexError, ValueError):
                pass
        if member >= game.PARTY_SIZE:  # (a foe's bit in the helper's POISON_USED: 8 + the number's low two bits)
            member = game.PARTY_SIZE + (member & 3)
        if (member, hand) in self._poison_doses:
            return False
        self._poison_doses.add((member, hand))
        return True

    def _enlarge_level(self, combatant: Optional[int]) -> int:
        """The level Enlarge counts at on COMBATANT: each Enlarge on them at its caster's level
        (as Dispel Magic weighs it), added up; 0 without one."""
        if combatant is None:
            return 0
        g = self.game
        level = 0
        for effect, spell in g.effect_spells():
            if effect.owner == combatant and effect.id == game.ENLARGE_EFFECT:
                caster = g.combatant_creature(effect.caster)
                level += (g.effect_caster_level(caster, spell) if caster is not None else None) or 0
        return level

    def _overlay_image(self, e: Entry) -> bool:
        """Mirror Images' d100 on a spell (IMAGE_SPELL_RETURN) when the overlay manager has
        swapped its return address for an INT 3Fh stub (the dice routine's overlay loaded over
        the spell's): known by the routine's arguments, (target, caster, ..., spell at +12h), a
        spell cast on a target with Mirror Images on it."""
        if not e.parent_code.startswith(OVERLAY_TRAP):
            return False
        target, caster, spell = e.parent_arg(6), e.parent_arg(8), e.parent_arg(0x12)
        if target is None or caster is None or spell is None or not 0 <= spell < 0x100:
            return False
        return any(eff.owner == target and eff.id == game.MIRROR_EFFECT for eff in self.game.effects())

    def _overlay_duration(self, e: Entry, count: int, sides: int) -> bool:
        """The duration routine's roll when the overlay manager has swapped its return address
        for an INT 3Fh stub (so its code can't be matched): its arguments are still (spell,
        caster level), and the dice are the spell record's duration dice."""
        if not e.parent_code.startswith(OVERLAY_TRAP):
            return False
        spell, level = e.parent_arg(6), e.parent_arg(8)
        if spell is None or level is None or not game.cast_spell(spell) or not 1 <= level <= 40:
            return False
        rec = self.game.spell_record(spell)
        return len(rec) > 4 and (rec[4] & 0x0F, rec[4] >> 4) == (count, sides)

    @staticmethod
    def _by_level(level: int, how: str, fixed: Optional[int]) -> str:
        """HOW a duration or a count of charges came out for caster level LEVEL; FIXED the part of it that is
        a number in the spell's record and no dice, or None."""
        if fixed is not None:
            how = how.replace(f"{fixed} from the dice", str(fixed))
            if how.split(", times ")[0] == str(fixed):
                return "at any caster level"
        return f"caster level {level}: {how}"

    def _spell_duration(self, e: Entry, count: int, sides: int, faces: List[int]) -> List[str]:
        g = self.game
        spell, level = e.parent_arg(6), (e.parent_arg(8) or 0) & 0xFF
        if spell is None:
            return []
        if spell == game.SUNSTROKE_SPELL and self._sun_burn:
            self._sun_burn = False  # (Sunstroke's heat: the same)
            return []
        rec = g.spell_record(spell)
        fixed = sides == 1  # (a record's number, no dice: a Bless's 6 rounds)
        dice = "" if fixed else f"; dice {count}d{sides} = [{' + '.join(map(str, faces))}]"
        acid = len(rec) > 0x19 and rec[0x19] == ACID
        if acid and self._acid_burn:
            self._acid_burn = False  # (a round's burn: the damage rolls the time it puts on no more)
            return []
        if fixed and spell == self._cast[1]:
            # (made for each one the cast lands on, the last ones as the next one's turn has begun: said once a cast)
            if self._fixed_time == (spell, level):
                return []
            self._fixed_time = (spell, level)
        found = g.spell_duration(spell, level, sum(faces))
        if found is not None:
            units, how = found
            if not game.cast_spell(spell):  # (a monster's own power: no caster level)
                return [f"    {g.spell_name(spell)} lasts {game.game_time(units)}" + (f" ({dice[2:]})" if dice else "")]
            by = self._by_level(level, how, sum(faces) if fixed else None)
            if acid:
                rounds = min(max(-(-units // ROUND_SECONDS), 1), 0x7F)
                return [f"    {g.spell_name(spell)} burns {rounds} round{'' if rounds == 1 else 's'} more, "
                        f"2d4 at the start of each ({game.game_time(units)}: {by}{dice})"]
            return [f"    {g.spell_name(spell)} lasts {game.game_time(units)} ({by}{dice})"]
        charges = g.spell_charges(spell, level, sum(faces))
        if charges is not None:  # lasts until used up (blows taken, images struck...)
            count, how = charges
            by = self._by_level(level, how, sum(faces) if fixed else None)
            return [f"    {g.spell_name(spell)} has {count} charge{'' if count == 1 else 's'} "
                    f"({by}{dice})"]
        return []  # permanent until removed

    def _missile_steps(self, e: Entry, count: int, sides: int) -> Optional[int]:
        """Magic Missile, Flame Arrow, Minute Meteors: their damage is rolled by another routine,
        whose return address the overlay manager has taken, but the dice routine's own
        arguments name the spell (as does its caller's first). The steps of caster level the
        roll stands for, when the dice fit the spell's formula; else None."""
        if not e.parent_code.startswith(OVERLAY_TRAP):
            return None
        spell = e.arg(0x0C)
        if spell is None or spell != e.parent_arg(6) or not game.cast_spell(spell):
            return None
        rule = self.game.spell_damage(spell)
        if rule is None or rule.sides != sides or sides < 2:
            return None
        if not rule.step_dice:  # fixed dice (Slay Living's 4d8)
            return 0 if count == rule.base_dice else None
        steps, extra = divmod(count - rule.base_dice, rule.step_dice)
        return steps if steps >= 1 and not extra else None

    def _harm_bonus(self, spell: Optional[int]) -> int:
        """A kit's damage added to SPELL, as DSCLOG's AV_CAUSE has it: a Wilderness Avenger's
        Cause Wounds, when its caster (the last spell cast, KIND_CAST) is one."""
        who, cast = self._cast
        if spell is None or spell != cast or who is None or spell not in kits.CAUSE_DICE:
            return 0
        creature = self.game.combatant_creature(who)
        if creature is None or kits.AVENGER not in self.game.kit_ids(creature):
            return 0
        return kits.harm_bonus(kits.AVENGER, spell)

    def _prayer_on_caster(self, spell: Optional[int]) -> int:
        """What a Prayer on SPELL's caster (the last spell cast, KIND_CAST) does to its damage, 0 without one:
        the games add it to a spell's roll as to a weapon's (79C8Ah, the sequel's 83492h), before a save halves it."""
        who, cast = self._cast
        creature = self.game.combatant_creature(who) if spell is not None and spell == cast and who is not None else None
        if creature is None:
            return 0
        return self.game._prayer(creature, [x for x in self.game.effects() if x.owner == who]) or 0

    def _spell_damage(self, e: Entry, count: int, sides: int, faces: List[int],
                      missile_steps: Optional[int] = None) -> str:
        """A spell's damage dice, rolled by the routine whose arguments are (spell, caster level):
        the game adds a flat bonus for each step of caster level."""
        g = self.game
        spell, level = e.parent_arg(6), (e.parent_arg(8) or 0) & 0xFF
        name = g.spell_name(spell) if spell is not None else "Spell"
        if spell == game.HARM_SPELL:  # (DSCLOG's AREA_DMG puts its own in the roll's place)
            self._last_damage = None
            return f"{name}: leaves the target only 1d4 hit points (the {count}d{sides} the game rolls isn't used)"
        if spell == ravpriest.STARS and self._star is not None:  # (DSCLOG2's STAR_NEXT: the roll goes unused)
            who, self._star = self._star, None
            self._last_damage = (spell, ravpriest.STAR_DAMAGE)
            self._recent_damage.append(self._last_damage)
            return f"A star strikes {self._name(who)}: {ravpriest.STAR_DAMAGE} damage, no save"
        text = f"{name} damage: {count}d{sides} = [" + " + ".join(map(str, faces)) + "]"
        rule = g.spell_damage(spell) if spell is not None else None
        kit, kit_text = self._harm_bonus(spell), ""  # (DSCLOG's AV_CAUSE)
        if kit:
            kit_text = f" {signed(kit)} {kits.name(kits.AVENGER)}"
        prayer = self._prayer_on_caster(spell)
        if prayer:
            kit, kit_text = kit + prayer, f"{kit_text} {signed(prayer)} Prayer"
        self._last_damage = (spell, sum(faces) + kit)
        self._recent_damage.append(self._last_damage)
        # (Project Force's: the game adds the AC where the damage lands)
        more = ", plus the target's AC" if spell == game.PSIONIC_FIRST + game.PROJECT_FORCE_POWER else ""
        if rule is None or rule.sides != sides:
            return f"{text}{kit_text} = {sum(faces) + kit}{more}"
        steps = rule.steps(level) if missile_steps is None else missile_steps
        more_dice = count - rule.base_dice if game.PSIONIC_FIRST <= spell and not rule.step_dice else 0
        if more_dice > 0:
            more += f" ({more_dice} of the dice are from {proficiencies.MANIPULATION})"
        bonus = rule.step_bonus * steps
        self._last_damage = (spell, sum(faces) + bonus + kit)
        self._recent_damage[-1] = self._last_damage
        if bonus:
            text += f" {signed(bonus)}"
        text += f"{kit_text} = {sum(faces) + bonus + kit}{more}"
        per = (f"{rule.step_dice}d{sides}" if rule.step_dice else "") + \
            (f"{signed(rule.step_bonus)}" if rule.step_dice and rule.step_bonus else
             f"{rule.step_bonus}" if rule.step_bonus else "")
        if not per or rule.flat():
            return text
        unit = "caster level" if rule.per_levels == 1 else f"{rule.per_levels} caster levels"
        counted = min(level, game.SPELL_LEVEL_CAP) + rule.adjust
        how = f"{per} for each {unit}"
        if rule.adjust:
            how += f" (the level counted {abs(rule.adjust)} {'higher' if rule.adjust > 0 else 'lower'})"
        base = f"{rule.base_dice}d{sides} + " if rule.base_dice else ""
        if missile_steps is not None:  # the caster's level isn't in this routine's arguments
            return f"{text} ({base}{how}, counted up to level {game.SPELL_LEVEL_CAP}: {steps})"
        cap = f", which counts as {game.SPELL_LEVEL_CAP}" if level > game.SPELL_LEVEL_CAP else ""
        return f"{text} ({base}{how}: {steps} at caster level {level}{cap})" if counted >= 0 else text

    # weapons breaking and levels ------------------------------------------------------

    def _script_actor(self) -> Optional[int]:
        """The creature acting in the script, normally the party leader outside a fight."""
        turn = self.game.whose_turn()
        return self.game.combatant_creature(turn) if turn is not None else None

    def _script_roll(self, e: Entry, show_all: bool) -> List[str]:
        """A search or a scripted check. Only show unrecognised rolls on request."""
        result, most = e.raw & 0xFF, e.raw >> 8 & 0xFF
        counts = tuple(e.arg(at) for at in searches.COUNTS_AT)
        # Gedron's safe (GPL 71, random(99) at 6162, plus one). The same STR steps
        # as Pehtucl's chest. The entry holds the position past the random command.
        if e.extra == 6165 and most == 99 and result <= most:
            index = self._script_actor()
            if index is not None:
                strength = self.game.creature(index)[game.CREATURE_ABILITIES]
                base, steps = pehtuclchest.BASH_CHANCE
                chance = base + 5 * sum(strength > step for step in steps)
                roll = result + 1
                outcome = "opens" if roll <= chance else "holds"
                return [f"{self.game.creature_name(index)} bashes the safe: d100 = {roll}, "
                        f"needs {chance} or less -> {outcome}"]
        searcher = None
        if searches.SEARCHES.get(e.extra) is searches.HAY:
            index = self._script_actor()
            if index is not None:
                searcher = self.game.creature_name(index)
        lines = searches.describe(result, most, e.extra, counts, searcher)
        if not lines and e.extra == bowyer.POSITION and most == bowyer.MOST:
            lines = self._archery(result)
        if not lines:
            lines = self._script_check(result, most, e.extra)
        if not lines and show_all:
            lines = [f"Script roll: 0-{most} = {result} (script position {e.extra})"]
        return lines

    def _archery(self, roll: int) -> List[str]:
        """A shot at the Bowyer's archery target (bowyer.py): the archer is the one whose turn it
        is (outside a fight, the party's leader), the distances the game's, from where they stand."""
        turn = self.game.whose_turn()
        index = self.game.combatant_creature(turn) if turn is not None else None
        if index is None:
            return []
        here = self.game.thing_square(turn)

        def nearest(obj: int) -> Optional[int]:
            found = [bowyer.distance(*here, *self.game.thing_square(t)) for t in self.game.things_of(obj)]
            return min(found) if found else None
        target = nearest(bowyer.TARGET)
        if target is None:
            return []
        dex = self.game.creature(index)[game.CREATURE_ABILITIES + 1]
        return bowyer.describe(roll, dex, target, nearest(bowyer.BOWYER), self.game.flag(bowyer.REWARD_FLAG),
                               self.game.creature_name(index))

    def _script_check(self, result: int, most: int, position: int) -> List[str]:
        """A random command a script compares with an ability of the character acting
        (scriptchecks.py): Chahl's CHA, the chains' STR... The character acting is the one whose
        turn it is (outside a fight, the party's leader)."""
        check = scriptchecks.load(self.script_file).get(position)
        if check is None or check.most != most:
            return []
        index = self._script_actor()
        if index is None:
            return []
        score = self.game.creature(index)[game.CREATURE_ABILITIES + check.ability]
        return scriptchecks.describe(check, result, score, self.game.creature_name(index))

    def _request(self, e: Entry, show_all: bool) -> List[str]:
        """A script's REQUEST (DSCLOG's REQ_SITE), named, with "Show unlabeled rolls": what a script asks the
        game for is a maker's to read, and a player sees it happen ("Script: a creature transforms (request 9:
        -1309, 30107, -30107)" came as the Elder's bowls could be used, 2026-12-27)."""
        if not show_all:
            return []
        number = e.raw & 0xFFFF
        name = REQUEST_NAMES.get(number, "an unknown request")
        values = ", ".join(str(v) for v in (e.arg(8), e.arg(0x0A), e.arg(0x0C)) if v is not None)
        return [f"Script: {name} (request {number}: {values})"]

    def _wall(self, e: Entry, now: float) -> List[str]:
        """Wall of Thorns' damage (DSCLOG's THORNS_DAMAGE): the game rolled its record's dice (the
        line before), 8 + the creature's AC taken instead."""
        damage, spell = e.raw & 0xFF, e.raw >> 8 & 0xFF
        name = self.game.spell_name(spell)
        self._spell_cast(spell, now)
        self._last_damage = (spell, damage)
        self._recent_damage.append(self._last_damage)
        whose = f"{name}'" if name.endswith("s") else f"{name}'s"
        ac = (e.extra >> 8 & 0xFF) - 0x80
        low = " (at least 1)" if THORNS_BASE + ac < 1 else ""
        return [f"  {whose} damage goes by AC, not by the dice: {THORNS_BASE} + AC {ac} = {damage}{low}"]

    def _heat(self, e: Entry, now: float) -> List[str]:
        """Sunstroke's heat at a round's start on a creature it holds (DSCLOG's BURN_PASS, HEAT_SITE):
        1d4 of fire. The roll's own line, if its caller was hidden (left pending), is dropped."""
        damage, spell = e.raw & 0xFF, e.raw >> 8 & 0xFF
        rolled = f"1d4 = [{damage}] = {damage}"
        for p in self._pending:
            if p.text == rolled:
                self._pending.remove(p)
                break
        self._spell_cast(spell, now)
        self._last_damage = (spell, damage)
        self._recent_damage.append(self._last_damage)
        self._sun_burn = True  # (the damage's own duration roll after it means nothing)
        return [f"    Sunstroke's heat on {self._name(e.extra)}: 1d4 = {damage} fire damage"]

    def _aim(self, e: Entry) -> List[str]:
        """A spell cast with a click that the game refused (DSCLOG's AIM_SITE), and why: the game
        itself only shows the crossed-out pointer."""
        answer = struct.unpack("b", bytes([e.raw & 0xFF]))[0]
        spell = e.raw >> 8 & 0xFF
        why = AIM_REASONS.get(answer, f"refused ({answer})")
        return [f"{self._name(e.extra)} can't cast {self.game.spell_name(spell)} there: {why}"]

    def _item_check(self, e: Entry) -> List[str]:
        """An item the acid or corroding touch could destroy, after a failed save (DSCLOG's
        PROBE_ITEM_*): the d20, the number it needed and whose number that was."""
        roll, needed = e.raw & 0xFF, struct.unpack("b", bytes([e.raw >> 8 & 0xFF]))[0]
        if e.extra & ITEM_DETONATE and not e.extra & ITEM_ARMOUR:
            return self._detonate_item(e, e.extra & 0x3FFF, roll, needed)
        item, armour = e.extra & 0x7FFF, bool(e.extra & ITEM_ARMOUR)
        g = self.game
        save = g.item_save(item, armour)
        target, attacker, attack = e.arg(6), e.parent_arg(8), e.parent_arg(0x0E)
        who = self._name(target) if target is not None else "someone"
        by = game.ITEM_ATTACKS.get(attack, "acid")
        source = self._name(attacker) if attacker is not None else ""
        by = f"{source}'s {by}" if source else by.capitalize()
        name = save.name if save else ("armor" if armour else "weapon")
        head = f"  {by} on {who}'s {name}"
        if not roll:
            return [f"{head}: no magical power, destroyed without a roll (the game's rule) -> CORRODED"]
        if armour and save and save.own is not None:
            # (the helper records the low byte of the number needed: the sequel's power is a word, and
            # Free Action's 176 needs 10 - 176 = -166, recorded as 90 (#526); the full number is the one
            # of the item's own whose low byte that is)
            full = save.own if not g.rules & game.RULE_ITEM_SAVES else min(save.own, save.adnd)
            if full & 0xFF == needed & 0xFF:
                needed = full
        corroded = roll < needed
        why = ""
        if save:
            own = "destroyed without a roll" if save.own is None else (
                f"{save.own}" if save.own > 1 else "safe whatever the roll")
            base = save.adnd + save.plus + (1 if save.power else 0)
            adnd = f"{base} for {save.material}"
            if save.plus:
                adnd += f", {signed(-save.plus)} for its plus"
            if save.power:
                adnd += ", -1 for its power"
            if save.adnd != base:
                adnd = f"{save.adnd} ({adnd})"
            if save.own is not None and needed == save.own and save.own <= save.adnd:
                why = f" (the game's rule; AD&D's rule: {adnd})"
            else:
                why = f" (AD&D's rule: {adnd}; the game's rule: {own})"
        need = f"needs {needed}" if needed > 1 else "safe whatever the roll"
        return [f"{head}: d20 = {roll}, {need}{why} -> {'CORRODED' if corroded else 'safe'}"]

    def _detonate_item(self, e: Entry, item: int, roll: int, needed: int) -> List[str]:
        """Detonate's blast on the target's worn item that breaks most easily (the lowest item
        +10h, under 6): a d20 under 15 less its plus, or it's gone (one of a stack)."""
        who = self._name(e.arg(6)) if e.arg(6) is not None else "someone"
        rec = self.game.item_record(item)
        name = self.game.item_label(rec, self.game.item_type_record(rec)) if len(rec) == game.ITEM_SIZE else "item"
        plus = 15 - needed
        why = f"15 {signed(-plus)} for its plus" if plus else "15"
        gone = roll < needed
        return [f"  Detonate's blast on {who}'s {name}: d20 = {roll}, breaks it under {needed} ({why}) -> "
                + ("DESTROYED" if gone else "safe")]

    def _break_check(self, e: Entry, first: bool, show_all: bool) -> List[str]:
        """After an attack the game checks the weapon: non-magical wood, bone, stone and
        obsidian break when a 0-7 roll and then a 0-19 roll both come up 0 (1 in 160)."""
        item, item_type = e.arg(6), e.arg(8)
        weapon = self.game.weapon(item, item_type)
        struck, called = self._struck_with
        name = called if struck == item and called else self.game.weapon_name(weapon) if weapon else "weapon"
        who = f"{self._last_attacker}'s " if self._last_attacker else ""
        if not self.game.item_breaks(item, item_type):
            return [f"    {who}{name} can't break"] if show_all and first else []
        if first:
            self._break_first = scaled(e.raw, 8)
            return []  # (the second roll, if this was 0, says it)
        second, first_roll, self._break_first = scaled(e.raw, 20), self._break_first, None
        if second == 0:
            return [f"    {who}{name} BREAKS: rolled 0 on 0-7, then 0 on 0-19 (1 in 160 after each hit)"]
        return [f"    {who}{name} nearly broke: rolled {first_roll if first_roll is not None else 0} on 0-7, "
                f"then {second} on 0-19 (two 0s break it)"]

    def _hp_rolls(self, key: tuple, roll: int) -> Optional[Tuple[int, ...]]:
        """A hit die's rolls: just ROLL, or with RULE_HP_BEST (DSCLOG's PROBE_HP_BEST: the game rolls
        it twice) None for the first of the two (kept by KEY: who, class, level), then both."""
        if not self.game.rules & game.RULE_HP_BEST:
            return (roll,)
        if self._hp_first is not None and self._hp_first[0] == key:
            first, self._hp_first = self._hp_first[1], None
            return first, roll
        self._hp_first = (key, roll)
        return None

    def _kit(self, sheet: bytes) -> int:
        """A sheet's kit for its hit dice (kitpages.kit_at), with kits on; else 0. A human who has
        changed class rolls for its new class, not the kit's (DSCLOG's PROBE_HIT_DIE)."""
        if not self.game.rules & game.RULE_KITS or len(sheet) < game.SHEET_SIZE or sheet[0x22]:
            return 0
        from . import kitpages
        return kitpages.kit_at(sheet, 0)

    def _level_hp(self, e: Entry, sides: int, roll: int) -> Optional[List[str]]:
        """The hit point roll of a new level: the caller's arguments are (party member, class, level).
        None if it isn't one."""
        member, cls, level = e.parent_arg(6), e.parent_arg(8), e.parent_arg(0x0A)
        if member is None or not 0 <= member < game.PARTY_SIZE or cls is None or level is None:
            return None
        sheet = self.game.sheet(member)
        if len(sheet) < game.SHEET_SIZE:
            return None
        slots = [i for i in range(3) if sheet[game.SHEET_CLASSES + i] == cls]
        if not slots or sheet[game.SHEET_LEVELS + slots[0]] != level:
            return None
        rule = self.game.level_hp_rule(cls)
        if rule is None or kits.hit_die(self._kit(sheet), rule.sides) != sides:
            return None
        rolls = self._hp_rolls(("level", member, cls, level), roll)
        if rolls is None:
            return []  # (the first of two: the line comes with the second)
        roll = max(rolls)
        con = sheet[game.SHEET_ABILITIES + 2]
        text = f"d{sides} = {roll}" if len(rolls) == 1 else f"d{sides} = {rolls[0]} and {rolls[1]}, the better {roll}"
        gained = roll
        minimum = self.game.level_hp_minimum(con)
        if minimum > roll:
            gained = minimum
            text += f", raised to {minimum} for CON {con}"
        if sheet[game.SHEET_RACE] == game.RACE_HALF_GIANT:
            gained *= 2
            text += f", doubled for a half-giant = {gained}"
        classes = game.class_share(sheet)
        if classes > 1:  # (DSCLOG's CON_SHARE)
            per = self.game.con_per_die(sheet, con)
            text += f", {signed(per)} CON {con}, into the total shared by {classes} classes"
        cls_name = game.CLASS_NAMES.get(cls, f"class {cls}")
        return [f"{self.game.creature_name(member)}'s {game.ordinal(level)} {cls_name} level: hit points {text}"]

    # character creation ----------------------------------------------------------------

    def _creation_ability(self, e: Entry, roll: int, now: float = 0.0) -> List[str]:
        """One of the four 4d4 rolls for an ability; the line comes with the fourth."""
        ability, class_count = e.parent_arg(8), e.parent_arg(0x0E)
        if self._ability_of != ability:  # a new ability (or rolls went missing)
            self._ability_of, self._ability_tries = ability, []
        self._ability_tries.append(roll)
        if len(self._ability_tries) < CREATION_ABILITY_TRIES:
            return []
        tries, self._ability_tries, self._ability_of = self._ability_tries, [], None
        # (the die rolls a whole character again and again while it tumbles: a set begun anew, or
        # one whose hit points have come, gives way to the next; the last is logged when it stops)
        if self._creation_hp or (ability is not None and any(a >= ability for a in self._creation_abilities)):
            self._creation_hp, self._creation_abilities = [], {}
        self._creation_rolled(now)
        out: List[str] = []
        if ability is None or not 0 <= ability < 6:
            return out + [f"Character creation: 4d4 four times: {', '.join(map(str, tries))}"]
        sheet = self.game.creation_sheet()
        classes = [sheet[game.SHEET_CLASSES + i] for i in range(min(max(class_count or 1, 1), 3))]
        value, line = self._ability_line(ability, tries, sheet, classes)
        if ability == 2:
            self._creation_con = value
        self._creation_abilities[ability] = (value, line)
        return out

    def _ability_line(self, ability: int, tries: List[int], sheet: bytes, classes: List[int]) -> Tuple[int, str]:
        """An ability rolled at creation: the best of its four 4d4 + 4, the race's adjustment, raised to
        the classes' least; (the value, its line)."""
        g = self.game
        race = sheet[game.SHEET_RACE]
        adjustment = g.race_adjustment(race, ability)
        best = max(tries)
        steps = f"best of four 4d4 ({', '.join(map(str, tries))}) = {best}, +4"
        value = best + 4 + adjustment
        if adjustment:
            steps += f", {signed(adjustment)} {game.RACE_NAMES.get(race, f'race {race}')}"
        steps += f" = {value}"
        minimums = [(game.CREATION_MINIMUMS.get(c, {}).get(ability, 0), c) for c in classes if c]
        if minimums:
            least, cls = max(minimums)
            if value < least:
                name = game.CREATION_CLASS_NAMES.get(cls, f"class {cls}")
                steps += f", raised to {least} (the {name}'s minimum)"
                value = least
        return value, f"Character creation, {ABILITIES[ability]} {value}: {steps}"

    def _creation_tries_moved(self, now: float) -> None:
        """DSCLOG's count of creation 4d4s (RL_TRY): moved since the last look, the die has rolled;
        the lines come once it has been still for CREATION_HP_WAIT."""
        if self.tsr_hdr is None:
            return
        try:
            seq, = struct.unpack("<H", self.guest.read(self.tsr_hdr + TSR_TRIES_SEQ, 2))
        except (struct.error, IndexError, ValueError):
            return
        if self._tries_seq is not None and seq != self._tries_seq:
            self._tries_new, self._tries_at = True, now
            self._creation_rolled(now)
        self._tries_seq = seq

    def _creation_tries(self) -> Optional[List[List[int]]]:
        """The last four 4d4 of each ability, STR to CHA, as DSCLOG kept them (None if it can't be read)."""
        if self.tsr_hdr is None:
            return None
        try:
            raw = self.guest.read(self.tsr_hdr + TSR_TRIES, 24)
        except (IndexError, ValueError):
            return None
        if len(raw) < 24 or not all(4 <= b <= 16 for b in raw):
            return None
        return [list(raw[i * 4:i * 4 + 4]) for i in range(6)]

    def _creation_hp_roll(self, e: Entry, sides: int, roll: int, now: float) -> List[str]:
        """A class level's hit point die on the creation screen: (sheet, class, level)."""
        index, cls, level = e.parent_arg(6), e.parent_arg(8), e.parent_arg(0x0A)
        sheet = self.game.sheet_at(index) if index is not None and index >= 0 else b""
        rolls = self._hp_rolls(("creation", index, cls, level), roll)
        if rolls is None:
            return []  # (the first of two)
        roll = max(rolls)
        best = "" if len(rolls) == 1 else f" (the better of {rolls[0]} and {rolls[1]})"
        if len(sheet) < game.SHEET_SIZE or cls is None:
            return [f"Character creation: hit points d{sides} = {roll}{best}"]
        text, gained = f"{roll}{best}", roll
        con = sheet[game.SHEET_ABILITIES + 2]
        minimum = self.game.level_hp_minimum(con)
        if minimum > roll:
            text, gained = f"{roll}{best} (raised to {minimum} for CON {con})", minimum
        if sheet[game.SHEET_RACE] == game.RACE_HALF_GIANT:
            gained *= 2
        if any(r[1] == cls and r[4] == level for r in self._creation_hp):
            self._creation_hp = []  # (rolled again: a new set, the last one given way)
        self._creation_hp.append((index, cls, gained, text, level))
        self._creation_rolled(now)
        return []

    def _creation_rolled(self, now: float) -> None:
        """The die rolled on the creation screen: its lines wait CREATION_HP_WAIT, and the sheet it rolled
        on is kept, to check against the one the screen shows when they come (#840)."""
        self._creation_hp_at = now
        try:
            self._creation_sheet_at = self.game.creation_sheet_at()
        except Exception:  # (a stand-in game, or the guest gone: nothing to check against)
            self._creation_sheet_at = 0

    def _creation_still_shown(self) -> bool:
        """Whether the screen's sheet is still the one the rolls were made on: Shattered Lands' screen left
        (DONE, EXIT) before the lines came points at the party's first sheet, whose numbers aren't the roll's,
        or at nothing in a game loaded first. (The sequel keeps its own sheet, DS:1429h: the same either way.)"""
        try:
            return bool(self._creation_sheet_at) and self.game.creation_sheet_at() == self._creation_sheet_at
        except Exception:
            return False

    def creation_lines(self) -> List[str]:
        """The character the die stopped on: its abilities as rolled, each checked against the one
        the game shows (rolls that came too fast to record leave only the game's), and its hit
        points."""
        got, self._creation_abilities = self._creation_abilities, {}
        still = self._creation_still_shown()
        shown = self.game.creation_abilities() if still else None  # (the screen gone: the rolls' own)
        tries = self._creation_tries() if self._tries_new else None
        self._tries_new = False
        out = []
        if tries is not None:  # (DSCLOG's: every roll, however fast the die tumbled)
            sheet = self.game.creation_sheet()
            classes = list(sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3])
            for ability in range(6):
                value, line = self._ability_line(ability, tries[ability], sheet, classes)
                if shown is None or value == shown[ability]:
                    got[ability] = (value, line)
        if got:
            for ability in range(6):
                line = got.get(ability)
                if shown is not None and (line is None or line[0] != shown[ability]):
                    out.append(f"Character creation, {ABILITIES[ability]} {shown[ability]} "
                               f"(its rolls came too fast to record)")
                    if ability == 2:
                        self._creation_con = shown[ability]
                elif line is not None:
                    out.append(line[1])
            if shown is not None:  # (what game.RULE_ROLLED lets the six add up to)
                out.append(f"Character creation: the six scores add up to {sum(shown)}")
        if shown is not None:
            self._creation_con = shown[2]
        hp_lines, shot = self.creation_hp_lines(still), self._creation_shown()
        if out and not hp_lines and shot is not None and shot[4] > 0:
            # (no hit dice seen as the creation screen's: the sequel's come as level lines, "7th Fighter level")
            hp_lines = [f"Character creation, hit points {shot[4]}"]
        out += hp_lines
        if shot is not None:  # (for a RECALL of this roll)
            self._creation_seen = shot
            if out:
                self._creation_rolls[shot] = out
                self._creation_rolls.move_to_end(shot)
                while len(self._creation_rolls) > CREATION_KEPT:
                    self._creation_rolls.popitem(last=False)
        return out

    def _creation_shown(self) -> Optional[tuple]:
        """What the creation screen shows of a roll, None if it isn't up: the race, sex and classes (a stored
        roll is RECALLed only for those: DSCLOG's RS_SAME), the six scores and the hit points."""
        if self.game is None or not self.game.creation_up():
            return None
        sheet, scores = self.game.creation_sheet(), self.game.creation_abilities()
        if scores is None or len(sheet) < game.SHEET_SIZE:
            return None
        race = game.SHEET_RACE
        return (sheet[race], sheet[race + 1], bytes(sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3]),  # (+1: the sex)
                tuple(scores), struct.unpack_from("<h", sheet, game.SHEET_MAX_HP)[0])

    def _creation_recall(self, now: float) -> List[str]:
        """RECALL (rollstore.py, DSCLOG's PROBE_RS_CLICK) puts the stored roll back with no die rolled, so
        no roll's lines come: the scores and hit points changed at once, with nothing rolled, and still for
        CREATION_HP_WAIT. A roll logged on this visit gives its lines again; one changed by clicks before it
        was stored gives what it shows. A click on a score (its hit points too, for CON) or on the hit
        points, or a new race, sex or class, is no recall."""
        shot = self._creation_shown()
        if shot is None:  # (the screen gone: its rolls with it)
            self._creation_seen = self._recall_due = None
            self._creation_rolls.clear()
            return []
        if shot == self._creation_seen:
            self._recall_due = None
            return []
        if self._recall_due is None or self._recall_due[0] != shot:
            self._recall_due = (shot, now)
            return []
        if now - self._recall_due[1] < CREATION_HP_WAIT:
            return []
        old, self._creation_seen, self._recall_due = self._creation_seen, shot, None
        if old is None or old[:3] != shot[:3]:
            return []
        changed = [i for i in range(6) if old[3][i] != shot[3][i]]
        if (not changed and abs(old[4] - shot[4]) <= 1) \
                or (len(changed) == 1 and (changed == [2] or old[4] == shot[4])):
            return []  # (a click)
        lines = self._creation_rolls.get(shot)
        if lines is not None:
            self._creation_rolls.move_to_end(shot)
            return ["Character creation: RECALL puts back the stored roll, as it was rolled:"] + lines
        scores = ", ".join(f"{ABILITIES[i]} {v}" for i, v in enumerate(shot[3]))
        return [f"Character creation: RECALL puts back the stored roll: {scores}; the six add up to "
                f"{sum(shot[3])}; hit points {shot[4]}"]

    def creation_hp_lines(self, shown_here: bool = True) -> List[str]:
        """The new character's hit points, from the rolls collected. The game adds them up,
        divides by the number of classes (a dual-classed human counts one) and adds CON's
        bonus for each level that rolled: the full bonus for warriors, at most +2 for others."""
        rolls, self._creation_hp = self._creation_hp, []
        if not rolls:
            return []
        g = self.game
        index = rolls[-1][0]
        sheet = g.sheet_at(index)
        by_class: Dict[int, List[str]] = {}
        for _, cls, _, text, _ in rolls:
            by_class.setdefault(cls, []).append(text)
        parts = []
        no_sphere = g.creation_sphere_open()
        for cls, texts in by_class.items():
            rule = g.level_hp_rule(cls)
            die = f" d{kits.hit_die(self._kit(sheet), rule.sides)}" if rule else ""
            name = game.CLASS_NAMES.get(cls, f'class {cls}')
            if no_sphere:  # (a priest's sphere not chosen yet: the game's stand-in class is the first's)
                name = name.split(" (")[0]
            parts.append(f"{name}{die} per level: {' + '.join(texts)}")
        rolled = sum(r[2] for r in rolls)
        steps = "; ".join(parts)
        if len(sheet) < game.SHEET_SIZE:
            return [f"Character creation, hit points: {steps} = {rolled}"]
        if sheet[game.SHEET_RACE] == game.RACE_HALF_GIANT:
            steps = f"({steps}) x2 half-giant"
        steps += f" = {rolled}"
        classes = game.class_share(sheet)
        multi = classes > 1
        con = self._creation_con if self._creation_con is not None \
            else g.creature(index)[game.CREATURE_ABILITIES + 2]
        levels = {}
        for _, cls, _, _, _ in rolls:
            levels[cls] = levels.get(cls, 0) + 1
        if multi:  # (RULE_MULTI_HP, DSCLOG's CON_SHARE: CON's bonus on each die, then the total shared)
            per = g.con_per_die(sheet, con)
            total = rolled + per * len(rolls)
            hp = int(total / classes)
            if per:
                steps += f", {signed(per)} CON {con} on each of {len(rolls)} dice = {total}"
            steps += f", / {classes} classes = {hp}" + (" (rounded down)" if total % classes else "")
        else:
            hp = rolled // classes
            if classes > 1:
                steps += f", / {classes} classes = {hp}" + (" (rounded down)" if rolled % classes else "")
            # CON's bonus counts levels that roll dice: a warrior's (group 1) at the full bonus, and
            # the rest of the highest class's up to +2
            bonus_per_level = g.level_hp_con_bonus(con)
            warrior = max((n for c, n in levels.items() if g.level_hp_group(c) == game.WARRIOR_GROUP), default=0)
            highest = max(levels.values())
            bonus = bonus_per_level * warrior + min(bonus_per_level, 2) * (highest - warrior)
            if bonus:
                hp += bonus
                steps += f", {signed(bonus)} CON {con} = {hp}"
        least = sum(levels.values())
        if hp < least:
            hp = least
            steps += f", raised to {least} (at least 1 per level)"
        sheet = g.creation_sheet() if shown_here else b""  # (SHOWN_HERE: the screen still on the rolls' sheet, #840)
        shown = struct.unpack_from("<h", sheet, game.SHEET_MAX_HP)[0] if len(sheet) >= game.SHEET_SIZE else 0
        if shown > 0 and shown != hp:  # (rolls missed: the game's own)
            return [f"Character creation, hit points {shown} (some of its rolls came too fast to record; "
                    f"those caught: {steps})"]
        return [f"Character creation, hit points {hp}: {steps}"]

    # saving throws -------------------------------------------------------------------

    def _is_save_roll(self, e: Entry) -> bool:
        """The dice routine's caller is the saving throw if its frame holds a far pointer to
        the target's creature record at [BP-1Eh] (set just before it rolls)."""
        target = e.parent_arg(6)
        index = self.game.combatant_creature(target) if target is not None else None
        off, seg = e.parent_local(-0x1E), e.parent_local(-0x1C)
        if index is None or off is None or seg is None:
            return False
        table = game.far_pointer(self.guest, self.game.ds, game.CREATURES_PTR)
        return (seg & 0xFFFF) * 16 + (off & 0xFFFF) == table + index * game.CREATURE_SIZE

    def _range_roll(self, e: Entry) -> Optional[List[str]]:
        """A number from LOW to HIGH (the game's 1A0A:2FA9h, arguments low, high): the psionic
        power check's d20s; None for one the log doesn't know."""
        low, high = e.arg(6), e.arg(8)
        if low is None or high is None or high < low:
            return None
        roll = low + scaled(e.raw, high - low + 1)
        if e.parent_code.startswith(DEFENCE_FIRST_RETURN + DEFENCE_SECOND_RETURN):
            return self._psionic_defence(e, roll, high, e.parent_code.startswith(DEFENCE_SECOND_RETURN))
        if (low, high) != (1, 20):
            return None
        if e.parent_code.startswith(POWER_CHECK_RETURN):
            return self._power_check(e, roll)
        if e.parent_code.startswith(STATIC_FIRST_RETURN):
            self._static_rolls[(e.ss, e.parent_bp)] = roll
            return []
        if e.parent_code.startswith(STATIC_SECOND_RETURN):
            return self._static_check(e, roll)
        return None

    def _power_check(self, e: Entry, roll: int) -> List[str]:
        """A psionic power's check: a d20 at or under the power's score, a 1 always and a 20
        never; the score is the ability the power uses (as the game reads it now) + the power's
        adjustment + the user's own for it (the game keeps one a power, 1 and up, from 1) - 1 +
        the call's bonus (Meditative Focus's: the helpers' PROF_FOCUS)."""
        who, power, bonus = e.parent_arg(6), e.parent_arg(8), e.parent_arg(0x0A) or 0
        if who is None or power is None:
            return []
        score = struct.unpack("<b", e.parent_locals[0x28 - 2:0x28 - 1])[0]
        works = roll != 20 and (roll <= score or roll == 1)
        name = self.game.spell_name(self.game.psionic_first + power)
        head = f"{self._name(who)} uses {name}: power check d20 = {roll}, needs {score} or less"
        if roll in (1, 20):
            head += f" (a {roll} always {'works' if roll == 1 else 'fails'})"
        out = [f"{head} -> {'it works' if works else 'it fails'}"]
        parts = self.game.power_score_parts(who, power)
        if parts is not None:
            ability, adjustment, own = parts
            level = score - adjustment - own - bonus
            steps = [f"{level} {ability}", f"{signed(adjustment)} {name}"]
            if own:
                steps.append(f"{signed(own)} practiced")
            if bonus:  # (Meditative Focus's is the only one there is)
                steps.append(f"{signed(bonus)} {proficiencies.FOCUS}")
            out.append(f"    power score {score} = " + " ".join(steps).replace(" +", " + ").replace(" -", " - "))
        if power == game.FLESH_ARMOR_POWER and works:
            better = ", 1 better for rolling the power score itself" if roll == score else ""
            out.append(f"    {name} gives AC {10 - game.flesh_armor_roll(roll, score)} by the roll{better}")
        return out

    def _psionic_defence(self, e: Entry, roll: int, defence: int, second: bool) -> List[str]:
        """A psionic attack mode's target resists with two rolls of 1 to its defence (the better of
        WIS - 7 and, for a party member, the defence mode the helpers picked (PSI_DEFEND: its own, or
        Intellect Fortress lent by a member beside it, named with its PSP), a monster's level; at least
        1), each over the attacker's power check d20: the first, then the second only if the first is
        over it."""
        attack, who = e.arg(0x0A), e.parent_arg(6)
        if attack is None:
            return []
        name = self._name(who) if who is not None else "the target"
        mode = ""
        if who is not None and who < 4:
            picked, cost = e.parent_local(DEFENCE_MODE_LOCAL), e.parent_local(DEFENCE_COST_LOCAL)
            picked = None if picked is None else picked & 0xFFFF
            if picked == DEFENCE_NONE:
                mode = " (WIS - 7)"
            elif picked is not None and cost is not None:
                power, payer = picked & 0xFF, picked >> 8
                lent = f" from {self._name(payer)}" if payer != who else ""
                mode = f" ({self.game.spell_name(self.game.psionic_first + power)}{lent}, {cost} PSP)"
        head = f"  {name}'s psionic defense{mode}: d{defence} = "
        need = f"over {attack} (the attacker's power check d20)"
        key = (e.ss, e.parent_bp)
        if not second:
            if roll > attack:
                self._defence_rolls[key] = roll
                return []
            return [f"{head}{roll}, needs {need} -> not resisted"]
        first = self._defence_rolls.pop(key, None)
        rolls = f"{first} and {roll}" if first is not None else f"... and {roll}"
        return [f"{head}{rolls}, both need {need} -> {'resisted' if roll > attack else 'not resisted'}"]

    def _static_check(self, e: Entry, second: int) -> List[str]:
        """A Synaptic Static against a power: the user's d20 (the first) over its power's score ([BP-8]) disrupts
        it; else the Static's keeper ([BP-4]) rolls at or under its own Static score ([BP-6], 2 or 5 less
        past 20 or 50 yards: psionicbook's static) and no lower than the first to disrupt it. Otherwise the
        power check follows."""
        first = self._static_rolls.pop((e.ss, e.parent_bp), None)
        who, power = e.parent_arg(6), e.parent_arg(8)
        keeper, against, holds = e.parent_local(-4), e.parent_local(-6), e.parent_local(-8)
        if first is None or who is None or power is None or None in (keeper, against, holds):
            return []
        disrupted = first > holds or (second <= against and second >= first)
        name = self.game.spell_name(self.game.psionic_first + power)
        return [f"{self._name(who)} uses {name} within {self._name(keeper)}'s Synaptic Static: "
                f"d20 = {first}, needs {holds} or less; {self._name(keeper)}'s d20 = {second}, needs {first} or more, but no "
                f"more than {against} -> {'disrupted by the static' if disrupted else 'not disrupted: the power check follows'}"]

    def _save_roll(self, e: Entry, now: float = 0.0) -> List[str]:
        """The d20 of a saving throw. A natural 1 ends the save here; otherwise the save probe
        reports the total (a natural 20's too: it saves unless the save can't be made, gamepatch's
        save_natural)."""
        natural = scaled(e.raw, 20) + 1
        spell, target, caster = e.parent_arg(0x0A), e.parent_arg(6), e.parent_arg(8)
        spell = self._npp_save(spell, e.parent)
        if not self._stink_save(target, spell):  # (a stinkpot's: no spell's damage to follow)
            self._spell_cast(self.game.barrier(spell, target), now)
        needed = e.parent_locals[0x28 - 1]
        index = e.parent_local(-6)
        pending = self._flush_spell(self.game.barrier(spell, target))
        if natural == 1:
            return pending + self._hold_force(
                spell, target, now, lambda: self._save_line(target, caster, spell, index, natural, None, needed))
        self._save_rolls[(e.ss, e.parent_bp)] = natural
        return pending

    def _npp_save(self, spell: Optional[int], frame: bytes) -> Optional[int]:
        """Negative Plane Protection's save (game.NPP_SAVE_RECORD) for one against Vampiric Touch
        that DSCLOG made (NS_NPP: the save routine's way back, at FRAME's start, in DSCLOG's
        segment, whose start is its header's); else SPELL."""
        if spell == game.NPP_TOUCH and len(frame) >= 4 and self.tsr_hdr is not None \
                and struct.unpack_from("<H", frame, 2)[0] == self.tsr_hdr >> 4:
            return game.NPP_SAVE_RECORD
        return spell

    def _save(self, e: Entry, now: float = 0.0) -> List[str]:
        total, needed = e.raw & 0xFF, e.raw >> 8
        natural = self._save_rolls.pop((e.ss, e.bp), None)
        spell, target, caster = e.arg(0x0A), e.arg(6), e.arg(8)
        spell = self._npp_save(spell, e.frame)
        self._unreached.rolled(spell)
        return self._flush_spell(self.game.barrier(spell, target)) + self._hold_force(
            spell, target, now, lambda: self._save_line(target, caster, spell, e.local(-6), natural, total, needed))

    def _dispel(self, e: Entry, roll: int) -> List[str]:
        """One effect's chance against Dispel Magic."""
        target, level, eid = e.parent_arg(6), (e.parent_arg(0x14) or 0) & 0xFF, e.parent_local(-2)
        chance = e.arg(0x0A)  # (the game's own, pushed before the d100's arguments)
        if target is None or eid is None or chance is None:
            return []
        name = EFFECT_NAMES.get(eid, f"effect {eid}")
        weighed = (50 + 5 * level - chance) // 5  # (the level the effect was cast at)
        against = f" - 5 x the effect's caster level {weighed}" if weighed else ""
        return [f"    Dispel Magic on {self._name(target)}'s {name}: d100 = {roll}, needs {chance} or less "
                f"(50 + 5 x caster level {level}{against}) -> {'dispelled' if roll <= chance else 'stays'}"]

    @staticmethod
    def _sequel_spell_roll(code: bytes, count: int, sides: int, faces: List[int]) -> Optional[str]:
        """A roll of the sequel's spell switch known by CODE (STUN_ROLL_RETURN and the rest), else None."""
        dice = f"{count}d{sides} = " + (f"[{' + '.join(map(str, faces))}] = {sum(faces)}" if count > 1 else f"{faces[0]}")
        if sides == 4 and code.startswith(STUN_ROLL_RETURN):
            return (f"    Power Word Stun: {dice} rounds stunned (by its target's hit points: 4d4 under 31, 2d4 under 61, "
                    "1d4 under 91)")
        if count == 1 and sides == 4 and code.startswith(HEAL_ROLL_RETURN):
            return f"    Heal: {dice}: healed to all but {faces[0]} of its hit points"
        if count == 1 and sides == 4 and code.startswith(HARM_ROLL_RETURN):
            return f"    Harm: {dice}: left with {faces[0]} hit points"
        if count == 1 and sides == 8 and code.startswith(REINCARNATE_RACE_RETURN):
            return (f"    Reincarnation: {dice} picks the new race: {game.RACE_NAMES.get(faces[0], faces[0])}"
                    + (" (rolled again unless the dead was human)" if faces[0] == 1 else ""))
        if count == 1 and sides == 2 and code.startswith(REINCARNATE_SEX_RETURN):
            return f"    Reincarnation: {dice} picks the sex (for a mul or a thri-kreen, the race decides it)"
        return None

    def _other_save(self, target: Optional[int], index: Optional[int], roll: int) -> str:
        """The sequel's second saving throw (SAVE2_ROLL_RETURN): the d20, the number on the sheet it is measured
        against, and the result where a natural 1 or 20 decides it (the adjustments come after the roll)."""
        g = self.game
        who = g.combatant_name(target) if target is not None else "someone"
        kind = SAVE_NAMES.get(index, "?")
        creature = g.combatant_creature(target) if target is not None else None
        sheet = g.sheet(creature) if creature is not None else b""
        need = ""
        if index in SAVE_NAMES and len(sheet) > game.SHEET_SAVES + index - 1:
            need = f", needs {sheet[game.SHEET_SAVES + index - 1]} with the game's adjustments"
        after = " -> failed (a natural 1)" if roll == 1 else " -> saved (a natural 20)" if roll == 20 else ""
        return f"    {who}'s saving throw vs {kind}: d20 = {roll}{need}{after}"

    def _abjure(self, e: Entry, roll: int) -> List[str]:
        """Abjure's d20, and Dismissal's after a failed save (the same case of the spell switch)."""
        g = self.game
        spell = e.parent_arg(0x0E)
        name = g.spell_name(spell) if spell else "Abjure"
        target, level = e.parent_arg(6), (e.parent_arg(0x14) or 0) & 0xFF
        creature = g.combatant_creature(target) if target is not None else None
        sheet = g.sheet(creature) if creature is not None else b""
        if len(sheet) < game.SHEET_SIZE:
            return [f"    {name}: d20 = {roll}"]
        their = sheet[game.SHEET_LEVELS]
        need = 11 - level + their
        kind = sheet[game.SHEET_RACE]
        works = roll >= need
        result = ("sent away" if kind == ABJURE_KIND else "no effect: only summoned creatures can be sent away") \
            if works else "fails"
        return [f"    {name} on {self._name(target)}: d20 = {roll}, needs {need} or more (11 - caster level {level} "
                f"+ its level {their}) -> {result}"]

    @staticmethod
    def turn_needed(hd: int, level: int) -> int:
        """The d20 Turn Undead needs (7AE01h-7AE48h): a column from the target's hit dice (1-4 as
        they are, 5 and more one further, at most 13), a row from the priest's level (at most 14;
        11 counts as 10, 12 as 11, 13 and more as 12), 10 + 3 x (column - row), 22 made 20."""
        column = hd if hd <= 4 else min(hd + 1, 13)
        row = min(level, 14)
        if row > 10:
            row -= 1
            if row > 12:
                row -= 1
        need = 10 + 3 * (column - row)
        return 20 if need == 22 else need

    @staticmethod
    def turn_cell(hd: int, level: int) -> int:
        """AD&D's turning table's cell (DSCLOG's TU_CELL, the spells as the manual has them): 0 "---"
        (no chance), 1-20 the d20 needed to turn, TURN_T turned, TURN_D destroyed, TURN_DSTAR
        destroyed and 2d4 more of the kind. The rows run 20 19 16 13 10 7 4 T T D D then D*, each a
        column on: from 1 HD or less (10 at level 1), 2 HD, 3-4, 5, then 6 to 11 or more HD; the
        columns levels 1-9, 10-11, 12-13 and 14 or more (level 0 a column before 1)."""
        start = 4 if hd <= 1 else 2 if hd == 2 else 1 if hd <= 4 else 0 if hd == 5 else 4 - min(hd, 11)
        column = level if level < 10 else 10 + min((level - 10) // 2, 2)
        at = column + start
        if at <= 0:
            return 0
        return TURN_CELLS[at - 1] if at < 12 else TURN_DSTAR

    def _turn_manual(self, e: Entry) -> List[str]:
        """A priest's Turn Undead the AD&D way (DSCLOG's TURN_SITE, KIND_TURN): the table's cell, the
        d20 against a number, and what came of it: turned (Afraid, fleeing 3d4 rounds), destroyed
        (the game's 1000 damage, said by hp_changes), D* (2d4 more of its kind destroyed this cast),
        not turned (and not to be tried again on it this fight), or refused for an earlier failure."""
        caster, target, cell, level, hd, outcome, rounds, more = (
            e.arg(at) for at in (6, 8, 0x0A, 0x0C, 0x0E, 0x10, 0x12, 0x14))
        if None in (caster, target, cell, level, hd, outcome):
            return []
        # (their creatures, as they were when the turning was made: one out of a fight starts a fight,
        # which numbers the combatants afresh before this is read)
        caster_c, creature = e.arg(0x16), e.arg(0x18)
        who = self._turn_name(caster, caster_c)
        what = self._turn_name(target, creature)
        night = f", {daynight.NIGHT_HD} more at night" if hd >> 8 else ""  # (DSCLOG's NIGHT_HD)
        about = f"(priest level {level} vs {hd & 0xFF} HD{night}, AD&D's table)"
        if outcome in (TURN_DESTROYED, TURN_DSTARRED, TURN_MORE_ONE):
            if creature is None or not 0 <= creature < 512:
                creature = self.game.combatant_creature(target)
            if creature is not None:
                self._destroyed[creature] = "destroyed by Turn Undead"
            self._spell_until = 0.0  # (no spell's HP lines: the destruction is said as such)
        if outcome == TURN_AGAIN:
            return [f"{who} can't turn {what} again: failed against it this fight"]
        if outcome == TURN_MORE_ONE:
            return [f"{who} turns {what}: destroyed, along with the first of its kind (up to {more} more can be)"]
        if outcome == TURN_NONE:
            return [f"{who} turns {what}: no chance {about}"]
        if outcome == TURN_DSTARRED:
            return [f"{who} turns {what}: destroyed automatically (D*), and up to 2d4 = {more} more of its "
                    f"kind this turning {about}"]
        if outcome == TURN_DESTROYED:
            return [f"{who} turns {what}: destroyed automatically (D) {about}"]
        flees = f"turned: flees 3d4 = {rounds} rounds (Afraid)"
        if cell == TURN_T:
            return [f"{who} turns {what}: {flees}, automatically (T) {about}"]
        if outcome == TURN_TURNED:
            return [f"{who} turns {what}: d20 = {e.raw}, needs {cell}+ {about} -> {flees}"]
        return [f"{who} turns {what}: d20 = {e.raw}, needs {cell}+ {about} -> not turned: can't try "
                f"again on it this fight"]

    def _fire_sun(self, caster: Optional[int], spell: Optional[int]) -> Optional[str]:
        """A fire priest's spell cast by day under the open sky (DSCLOG's FIRE_SUN): its line."""
        if caster is None or spell is None or not 0 <= caster < game.PARTY_SIZE \
                or not kits.priest_spell(spell):
            return None
        sunlit = not self.day_night & daynight.DN_NIGHT \
            and bool(self.day_night & (daynight.DN_SUN_MAP | 1 << caster))
        if not daynight.fire_sun(self.game.sheet(caster), sunlit):
            return None
        return f"    {self._name(caster)} casts in the sun: a fire priest's spell 1 level higher"

    def _turn_name(self, combatant: int, creature: Optional[int]) -> str:
        """A combatant's name by the creature recorded with it, if any (else by its number)."""
        if creature is not None and 0 <= creature < 512:
            return self.game.creature_name(creature)
        return self._name(combatant)

    def _turn_target(self, target: Optional[int]) -> Optional[int]:
        """The hit dice (sheet +24h) of an undead (race 9) combatant, else None."""
        creature = self.game.combatant_creature(target) if target is not None else None
        sheet = self.game.sheet(creature) if creature is not None else b""
        if len(sheet) < game.SHEET_SIZE or sheet[game.SHEET_RACE] != game.UNDEAD:
            return None
        return sheet[game.SHEET_LEVELS]

    def _overlay_turn(self, e: Entry) -> bool:
        """Turn Undead's d20 when the overlay manager has swapped its return address for an INT 3Fh
        stub (TURN_ROLL_RETURN can't be matched): the routine's frame is still (target, caster,
        &flags, level), the target undead, and [BP-6] the number the game worked out for them."""
        if not e.parent_code.startswith(OVERLAY_TRAP) or self._cast[1] != game.TURN_UNDEAD:
            return False
        level, need = e.parent_arg(0x0C), e.parent_local(-6)
        hd = self._turn_target(e.parent_arg(6))
        if hd is None or level is None or need is None or not 0 <= level & 0xFF <= 40:  # (0: no priest class)
            return False
        return need == self.turn_needed(hd, level & 0xFF)

    def _turn_undead(self, e: Entry, roll: int, now: float) -> List[str]:
        """A priest's Turn Undead on one undead: the d20 against the number needed (the game's
        own, from the frame), and what came of it: destroyed (the game does 1000 damage, said by
        hp_changes as the destruction) or nothing at all."""
        target, caster, level = e.parent_arg(6), e.parent_arg(8), (e.parent_arg(0x0C) or 0) & 0xFF
        hd = self._turn_target(target)
        need = e.parent_local(-6)
        if need is None and hd is not None:
            need = self.turn_needed(hd, level)
        who = self._name(caster) if caster is not None else "?"
        what = self._name(target) if target is not None else "?"
        if need is None:
            return [f"{who} turns {what}: d20 = {roll}"]
        works = roll >= need
        if need > 20:
            needs = f"needs {need}+, more than a d20 can roll"
        elif need <= 1:
            needs = f"needs {need}+, any roll"
        else:
            needs = f"needs {need}+"
        dice = f"{hd} HD" if hd is not None else "its HD"
        if works:
            creature = self.game.combatant_creature(target)
            if creature is not None:
                self._destroyed[creature] = "destroyed by Turn Undead"
        self._spell_until = 0.0  # (no spell's HP lines: the destruction is said as such)
        return self.flush(now, force=True) + [
            f"{who} turns {what}: d20 = {roll}, {needs} (priest level {level} vs {dice}) -> "
            f"{'destroyed' if works else 'not turned'}"]

    def _magic_resistance(self, target: int, spell: int, roll: int, level: Optional[int] = None) -> List[str]:
        """The d100 the game rolls against a target's magic resistance before its saving throw (LEVEL
        the cast's)."""
        g = self.game
        spell = g.barrier(spell, target)
        resistance, how = resistance_rules.against(g, target, spell, level or 0)
        if not resistance:  # the roll can't matter
            return []
        if roll <= resistance:
            self._float_result(target, g.spell_name(spell), "resisted")
        detail = f" ({', '.join(how)})" if how else ""
        if resistance_rules.mind_barred(g, target, spell):
            return [f"{g.combatant_name(target)}'s Mind Bar stops {resistance} in 100{detail} against "
                    f"{g.spell_name(spell)}: d100 = {roll} -> {'stopped' if roll <= resistance else 'not stopped'}"]
        return [f"{g.combatant_name(target)} magic resistance {resistance}%{detail} vs "
                f"{g.spell_name(spell)}: d100 = {roll} -> {'resisted' if roll <= resistance else 'not resisted'}"]

    def _hold_force(self, spell: int, target: Optional[int], now: float, line: Callable[[], str]) -> List[str]:
        """A saving throw's LINE, kept back for a Project Force with its damage rolled: the game works out the
        target's AC, and adds it, straight after the save."""
        if spell != game.PSIONIC_FIRST + game.PROJECT_FORCE_POWER or not self._last_damage or self._last_damage[0] != spell:
            return [line()]
        self._held_force = HeldForce(target, line, now)
        return []

    def _finish_force(self, e: Optional[Entry] = None) -> List[str]:
        """The save held for a Project Force, its damage with the AC in it where E, the record after it, is the
        target's AC (issue 1976: a 4 against AC 10 read "full damage, 4", and 14 HP were lost)."""
        held, self._held_force = self._held_force, None
        if held is None:
            return []
        if e is None or e.kind != KIND_AC or e.arg(6) != held.target or not self._last_damage:
            return [held.line()]
        spell, die = rolled = self._last_damage
        ac = e.raw if e.raw < 0x8000 else e.raw - 0x10000
        self._last_damage = (spell, max(die + ac, 0))  # (a good AC takes from it, down to none)
        for i in range(len(self._recent_damage) - 1, -1, -1):
            if self._recent_damage[i] == rolled:
                self._recent_damage[i] = self._last_damage  # (what its HP loss is looked for by)
                break
        return [f"{held.line()} ({die} rolled, AC {ac})"]

    def _flush_spell(self, spell: int) -> List[str]:
        """Dice rolled just before a spell's saving throws belong to that spell."""
        name = self.game.spell_name(spell)
        out = []
        for p in self._pending:
            if p.resistance:
                out += self._magic_resistance(*p.resistance)
            elif not p.damage and self._times_power(spell):
                if self._power_lasts(spell, p.text):  # (else some other roll of the blow's, no time of the power's: issue 2065)
                    out.append(f"{name}: {self._power_lasts(spell, p.text)} unless saved against ({p.text})")
            else:
                out.append(f"{name}{' damage' if p.damage else ''}: {p.text}")
        self._pending.clear()
        return out

    def _times_power(self, spell: Optional[int]) -> bool:
        """Whether SPELL is a monster's power that puts an effect on and does no damage by dice."""
        return spell is not None and not game.cast_spell(spell) and self.game.power_effect(spell) > 0 \
            and not getattr(self.game.spell_damage(spell), "sides", 0)

    def _power_lasts(self, spell: int, dice: str) -> str:
        """"lasts 7 rounds" when DICE (a pending roll's text) are how long a monster's power's
        effect would last (the game rolls its record's dice for that before the saving throw),
        else ""."""
        if not self._times_power(spell):
            return ""
        rec = self.game.spell_record(spell)
        if len(rec) < 5 or not dice.startswith(f"{rec[4] & 0x0F}d{rec[4] >> 4} "):
            return ""
        try:
            found = self.game.spell_duration(spell, 0, int(dice.rsplit("=", 1)[1]))
        except (ValueError, IndexError, struct.error, OSError):
            return ""
        return f"lasts {game.game_time(found[0])}" if found else ""

    def _save_line(self, target, caster, spell, index, natural, total, needed) -> str:
        g = self.game
        kind = SAVE_NAMES.get(index, "?")
        # a spell left on the ground (Grease, a cloud) makes its victims save with themselves as the caster
        caster_name = self._name(caster)  # (nobody's: a trap's spell, as the Cloud Tops' fire)
        source = f" from {caster_name if caster_name != '?' else 'a trap'}" if caster != target else ""
        stink = self._stink_save(target, spell)
        what = "a stinkpot" if stink else g.spell_name(g.barrier(spell, target))
        said = lambda word: self._float_result(target, "Stinkpot" if stink else what, word)
        who = f"{self._struck(target)}'s saving throw vs {what}{source} ({kind})"
        if target in self.deaths.dead:  # (the games roll for the dead in a Fireball too, and nothing comes of it)
            return f"{who}: {self._struck(target)} is already dead -> unaffected"
        doubled, contained = g.energy_contained(target, spell)
        result = (lambda _, saved: "saved" if saved else "failed: nauseated") if stink else (
            lambda spell, saved: self._save_result(spell, saved, contained))
        if total is None:
            if natural == 20:
                said("saved")
            return f"{who}: d20 = {natural} (natural {natural}) -> {result(spell, natural == 20)}"
        if total >= 0x80:  # the game adds -100 / +100 for "can't save" / "always saves"
            total -= 0x100
        if total < -50:  # (gamepatch's save_signed, always applied: the game's compare made signed)
            note = ", even on a natural 20" if natural == 20 else ""
            return f"{who}: none allowed (cannot save{note}) -> failed"
        if natural == 20:  # (DSCLOG's SAVE_SUM: made at least the number needed)
            said("saved")
            return f"{who}: d20 = 20 (natural 20) -> {result(spell, True)}"
        if total > 100:
            spared, friend = sizes.spared(g, spell, target), self.charm_friend(spell, caster, target)
            said("unaffected" if spared or friend else "saved")
            if spared:
                return f"{who}: {g.combatant_name(target)} is too big for {g.spell_name(spell)} -> unaffected"
            if friend:
                return f"{who}: on {g.combatant_name(caster)}'s side -> unaffected"
            return f"{who}: not needed (saves automatically) -> saved"
        rules = g.spell_rules(spell)
        steps, rolled = "d20", None
        if natural is not None:
            steps, rolled = f"d20 = {natural}", natural
            parts = []
            if rules and rules.save_modifier:
                parts.append(f"{signed(rules.save_modifier)} spell")
            rest = total - rolled - (rules.save_modifier if rules else 0)
            try:
                known = g.save_modifiers(target, caster, spell, index)
            except (struct.error, IndexError, ValueError):
                known = []
            parts += [f"{signed(amount)} {why}" for amount, why in known]
            if doubled:
                parts.append(f"{signed(natural)} Energy Containment (the d20 doubled)")
                rest -= natural
            other = rest - sum(amount for amount, _ in known)
            if other:  # Dismissal weighs the levels; anything else the log doesn't know of
                parts.append(f"{signed(other)} " + ("levels (the target's less the caster's)"
                                                    if g.spell_name(spell) == "Dismissal" else "other"))
            if parts:
                steps += " " + " ".join(parts) + f" = {total}"
        else:
            steps += f" total {total}"
        chance = ""
        if natural is not None:
            to_roll = needed - (total - rolled)
            if doubled:
                to_roll = (needed - (total - 2 * rolled) + 1) // 2
            chance = f" ({save_chance(to_roll)}% to save)"
        if total >= needed:
            said("saved")
        return f"{who}: {steps}, needs {needed}{chance} -> {result(spell, total >= needed)}"

    def charm_friend(self, spell: int, caster, target) -> bool:
        """Whether the helper's MC_FRIEND left TARGET out of CASTER's SPELL: the sequel's (RavDiceLog)."""
        return False

    def _save_result(self, spell: int, saved: bool, contained: bool = False) -> str:
        """'saved' or 'failed', and what that does to the spell's damage: the amount from the
        damage roll just before (the game rolls each target's damage, then its save; resistances
        and protections can still lower it, which the HP line after shows). CONTAINED: by Energy Containment."""
        spray = prismatic.result(self.game.ray, saved) if spell == prismatic.SPELL else None
        if spray is not None:
            return spray
        rule = self.game.spell_damage(spell)
        rolled = self._last_damage[1] if self._last_damage and self._last_damage[0] == spell else None
        if rule is None or rule.sides < 2:  # no damage dice (1d1 is the game's "none")
            return "saved" if saved else "failed"
        if contained and not saved:
            return f"failed: half damage, {rolled // 2} of {rolled}" if rolled is not None else "failed: half damage"
        if not saved:
            return f"failed: full damage, {rolled}" if rolled is not None else "failed: full damage"
        if self.game.save_keeps_damage(spell) and not contained:
            return f"saved: full damage all the same, {rolled}" if rolled is not None else "saved: full damage all the same"
        if contained or self.game.save_negates_damage(spell):
            return f"saved: no damage (not {rolled})" if rolled is not None else "saved: no damage"
        return f"saved: half damage, {rolled // 2} of {rolled}" if rolled is not None else "saved: half damage"

    # AC --------------------------------------------------------------------------------

    def _ac(self, e: Entry, show_all: bool) -> List[str]:
        """The end of the game's AC calculation: [BP-6] is the AC after armour (and spells that
        replace armour, such as Spirit Armor); SI adds DEX, when not attacked from behind,
        and spells."""
        target, rear = e.arg(6), e.arg(0x0A)
        rear = rear & 0xFF if rear is not None else None  # (Wake of the Ravager passes it as a byte)
        index = self.game.combatant_creature(target) if target is not None else None
        ac = e.raw if e.raw < 0x8000 else e.raw - 0x10000
        if index is not None:
            self.last_ac[index] = ac
            self._ac_whose[index] = self.game.creature_name(index)
            attacker = self.game.combatant_creature(e.arg(8)) if e.arg(8) is not None else None
            counted = self.game.attack_ac(index, attacker, bool(rear))
            if counted is not None:  # (what DSCLOG added to the game's: hitchance.py)
                self.ac_gap[index] = ac - counted
            sheet, rec = self.game.sheet(index), self.game.creature(index)
            armour = e.local(game.AC_ARMOUR_LOCAL)
            if len(sheet) >= game.SHEET_SIZE and len(rec) >= game.CREATURE_SIZE and armour is not None:
                base = struct.unpack("b", sheet[game.SHEET_BASE_AC:game.SHEET_BASE_AC + 1])[0]
                dex = self.game.dex_ac(rec[game.CREATURE_ABILITIES + 1]) if not rear else 0
                self.ac_detail[index] = AcDetail(base, armour - base, dex, ac - armour - dex, ac)
        if show_all:
            d = self.ac_detail.get(index) if index is not None else None
            parts = (f" (base {d.base}, armor {d.armour:+d}, DEX {d.dex:+d}, other {d.other:+d})"
                     if d is not None and d.total == ac else "")
            return [f"AC of {self.game.combatant_name(target)} against {self.game.combatant_name(e.arg(8))}: {ac}{parts}"]
        return []

    # ability checks --------------------------------------------------------------------

    def _check(self, e: Entry, show_all: bool) -> List[str]:
        d20 = scaled(e.raw, 20) + 1
        ability = e.arg(0x0A)
        if not 0 <= ability < 6:
            return [f"Check: d20 = {d20}"] if show_all else []
        base = self.game.creature(e.arg(6))[game.CREATURE_ABILITIES + ability]
        seg, off = CHECK_MODS
        mod = struct.unpack("<b", self.guest.read((self.load_seg + seg) * 16 + off + e.arg(8), 1))[0]
        ok = d20 != 20 and d20 <= base + mod
        mod_text = f" {signed(mod)}" if mod else ""
        return [f"{self.game.creature_name(e.arg(6))} {ABILITIES[ability]} check: d20 = {d20}, "
                f"needs {base + mod} or less ({ABILITIES[ability]} {base}{mod_text}) "
                f"-> {'success' if ok else 'failure'}"]


DiceLog.PASS = (
    PassStep("forget_undone_picks", lambda log, now, loading: log._forget_undone_picks(), says=False),
    PassStep("kit_tick", lambda log, now, loading: log._kit_tick(now), says=False),
    PassStep("night_vision", lambda log, now, loading: log._night_vision_pass(now)),  # (nightvision.py)
    PassStep("proficiencies", lambda log, now, loading: log._proficiency_pass(now, loading)),  # (proficiencies.py)
    PassStep("answer_stats", lambda log, now, loading: log._answer_stats(), says=False),
    PassStep("answer_use", lambda log, now, loading: log._answer_use()),
    PassStep("gear_due", lambda log, now, loading: log._gear_due()),
    PassStep("creation_figure", lambda log, now, loading: log._creation_figure(now), says=False),
    PassStep("loot", lambda log, now, loading: log._loot_pass(now)),
    PassStep("sell", lambda log, now, loading: log._sell_pass()),
    PassStep("locks", lambda log, now, loading: log._locks_pass(), says=False),
    PassStep("answer_look", lambda log, now, loading: log._answer_look()),
    PassStep("changes", lambda log, now, loading: log._changes(now)),
    PassStep("shapeshift", lambda log, now, loading: log._shape.update(log.game, log.tsr_hdr) if log.game else []),
    # (after "changes": the HP it heals are in the next pass's records)
    PassStep("take_text", lambda log, now, loading: log._take_text(now)),
    PassStep("journal_sync", lambda log, now, loading: log._journal_sync()),  # (before a save is asked for: quick_saves)
    PassStep("effect_changes", lambda log, now, loading: log.effect_changes(now), EFFECTS),
    PassStep("unreached", lambda log, now, loading: log._unreached.update(log.game, now) if log.game else []),  # (unreached.py)
    PassStep("write_slots", lambda log, now, loading: log._write_slots(), EFFECTS, says=False),
    PassStep("write_stats", lambda log, now, loading: log._write_stats(), EFFECTS, says=False),
    PassStep("loading", lambda log, now, loading: None, CHECK),
    PassStep("night_vision_load", lambda log, now, loading: log.night_vision.loading(loading), AFTER_CHECK, says=False),
    PassStep("proficiencies_load", lambda log, now, loading: log.proficient.loading(loading), AFTER_CHECK, says=False),
    PassStep("torch_fuel", lambda log, now, loading: log._torch_pass(loading), AFTER_CHECK),
    PassStep("rest_time", lambda log, now, loading: log._rest_pass(loading), AFTER_CHECK),
    PassStep("ride", lambda log, now, loading: log._ride_pass(), AFTER_CHECK, says=False),  # (camp.py)
    PassStep("moonlight", lambda log, now, loading: log._moonlight_pass(), LOADED, says=False),  # (moonlight.py)
    PassStep("forge", lambda log, now, loading: log._forge_pass(), LOADED, says=False),  # (Elliam's work: leftovers.py)
    PassStep("trip", lambda log, now, loading: log._trip_pass(loading, now), AFTER_CHECK),  # (travel.py)
    PassStep("quick_saves", lambda log, now, loading: log._quick_pass(loading, now), AFTER_CHECK),
    PassStep("area_test", lambda log, now, loading: log.area_test and log.area_test.watch(log), LOADED, says=False),  # (the editor's "Test from here")
    PassStep("tracker", lambda log, now, loading: log._fell_first(log.tracker.check(now)), LOADED),
    PassStep("item_watches", lambda log, now, loading: log._item_watches(), LOADED),
    PassStep("mend_saves", lambda log, now, loading: log._mend_saves(), LOADED),  # (a loaded party's saves: savemend)
    PassStep("book_moves", lambda log, now, loading: log._book_moves(), LOADED),  # (the party's movement: bookmoves)
    PassStep("festival", lambda log, now, loading: log._festival_pass(), LOADED),  # (a festival's day: tyrcalendar)
    PassStep("species_enemy", lambda log, now, loading: log._species_pass(now), LOADED),  # (a ranger's: speciesenemy.Asking)
    PassStep("empty_lists", lambda log, now, loading: log._empty_lists(), LOADED, says=False),  # (empty item lists: ring)
    PassStep("arena_ring", lambda log, now, loading: log._arena_ring(now), LOADED),
    PassStep("drawn", lambda log, now, loading: log._drawn(now), LOADED),
    PassStep("kalzith_sold_out", lambda log, now, loading: log._kalzith_sold_out(), LOADED, says=False),
    PassStep("quest_look", lambda log, now, loading: log._quest_look(), LOADED, says=False),
    PassStep("hay_sneak", lambda log, now, loading: log.hay_sneak.watch(log.game) if log.game else [], LOADED),  # (haysneak.py)
    PassStep("trustee_talk", lambda log, now, loading: log.trustee_talk.watch(log.game, log.picked, log._remember_pick)
             if log.game else [], LOADED),  # (pensasks.py)
    PassStep("learn_lines", lambda log, now, loading: log._learn_lines(), LOADED),
    # (not LOADED: dressed the pass a game is loaded or begun, not 3 s on (LOAD_SETTLE). The new game's
    #  opening is drawn once and holds still behind its messages and the show fight, which redraw
    #  nothing at the gate: dressed late, Gerakis stood there stock till "Step forward". The sequel's
    #  dressing never waited: ravlog's "dress")
    PassStep("dress", lambda log, now, loading: log._dress_now(now), says=False),
    PassStep("purchases", lambda log, now, loading: log._buy_pass(now), LOADED),
    PassStep("itemwatch", lambda log, now, loading: log._items_pass(now), LOADED),
    PassStep("scroll", lambda log, now, loading: log._scroll(), says=False),
    PassStep("usable_key", lambda log, now, loading: log._usable_key(now), says=False, quiet=True),
    PassStep("covered", lambda log, now, loading: log._covered_pass(now), says=False, quiet=True),
    PassStep("hover", lambda log, now, loading: log._hover_pass(now), says=False, quiet=True),
    PassStep("squares_key", lambda log, now, loading: log._squares_key(now), quiet=True),
    PassStep("move_back", lambda log, now, loading: log._move_back_pass(), quiet=True),
    PassStep("deaths", lambda log, now, loading: log._deaths_pass(loading), AFTER_CHECK),  # (deathrules.py)
    PassStep("unseen", lambda log, now, loading: log._unseen_pass(loading), AFTER_CHECK, says=False),  # (the dead: deathrules.py)
    PassStep("strong_spells", lambda log, now, loading: log._strong_pass(), says=False),  # (the enemies' strongest spells)
    PassStep("initiative", lambda log, now, loading: log._initiative_due(now)),
    PassStep("turn_lines", lambda log, now, loading: log.turn_lines()),  # (after the round's order and the last turn's XP)
    PassStep("creation_tries_moved", lambda log, now, loading: log._creation_tries_moved(now), says=False),
    PassStep("creation_lines", lambda log, now, loading: log._creation_due(now)),
    PassStep("flush", lambda log, now, loading: log.flush(now)),
)


def pass_step(name: str, **changed) -> PassStep:
    """DiceLog.PASS's step NAME, for another game's pass (the sequel's), with CHANGED fields."""
    step = next(s for s in DiceLog.PASS if s.name == name)
    return step._replace(**changed)
