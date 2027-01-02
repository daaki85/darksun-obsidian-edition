"""The patched copy of the game the dice log runs: DSUNLOG.EXE.

The copy differs from DSUN.EXE in a few places, each replaced by an INT
instruction that DSCLOG.EXE answers (see dos/dsclog.asm):

  * the start of rand(), so every random number goes through DSCLOG, which
    gives the same numbers and records who asked;
  * the end of the saving throw, where DSCLOG records the final total and the
    number it had to reach;
  * the end of the AC calculation, where DSCLOG records the AC the game uses;
  * the start of the routine that feeds the dialogue window, where DSCLOG
    copies the text, the replies to choose from and the portrait shown;
  * the start of the message box routine ("... is broken !", level ups);
  * two places where the game adds up AC and saving throw modifiers, so that a worn
    ring with a plus (the Ring +1 the Loader can put in the arena) counts;
  * the routine that lists a character's weapons, where DSCLOG adds each one's THAC0;
  * the start of a turn in a fight, where DSCLOG can add a move for boots (a rule change
    the Loader turns on, like AC 1 for helms, which the AC place above gives).

A last change lets the copy live outside the game folder: the game looks for
its data files in the folder its EXE is in, and the copy looks in the current
folder instead (the Loader runs it from the game folder).

Patching the file rather than the running game means the patches are in place
before the game runs, including in overlays each time they are loaded. The
original DSUN.EXE is only read.
"""

import struct
from typing import NamedTuple, Tuple

from . import acidbreath, gff

GOG_SIZE = 611408  # DSUN.EXE of the GOG release (1.1)

VEC_RAND, VEC_SAVE, VEC_AC, VEC_TEXT, VEC_MSG, VEC_CHAR = range(0x60, 0x66)  # as in dsclog.asm
VEC_USE, VEC_VIEW, VEC_WIN, VEC_LOOK, VEC_UNLOOK = 0xF2, 0xF3, 0xF4, 0xF5, 0xF6  # (none free) not 66h-6Fh: the game calls those itself, looking for drivers
VEC_RING_AC, VEC_RING_SAVE, VEC_WEAPON, VEC_MOVE, VEC_MISSILE_LINE, VEC_USE_ITEM = 0xF8, 0xF9, 0xFA, 0xFB, 0xFC, 0xFD
VEC_TWO, VEC_DOUBLE = 0xFE, 0xF0
VEC_GRACE_CAST, VEC_GRACE_EFFECT, VEC_GRACE_ABILITY = 0xED, 0xEE, 0xEF
VEC_NAMES_SIZE, VEC_NAMES_FILL = 0xEC, 0xEB
VEC_STEALTH = 0xEA
VEC_TYPES_SIZE, VEC_TYPES_FILL = 0xE9, 0xE8
VEC_LEVEL, VEC_HD_ROLL, VEC_HD_CON, VEC_THIEF_SKILL, VEC_TWO_HANDED = 0xE7, 0xE6, 0xE5, 0xE4, 0xE3
VEC_SPELL_TEXT, VEC_CHUNK_ID = 0xE2, 0xE1
VEC_FLOOR_ALL, VEC_FLOOR_RECT, VEC_REDRAW, VEC_REDRAW_ALL = 0xE0, 0xDF, 0xDE, 0xDD
VEC_SCROLL, VEC_HIT, VEC_ITEM_BOX = 0xDC, 0xDB, 0xDA
VEC_GHOST = 0x80  # (a see-through figure: DSCLOG's PROBE_GHOST; 62h was VEC_AC's)
VEC_BELT = 0xD9
VEC_SAVE_PAGE, VEC_SAVE_CLICK = 0xD8, 0xD7
VEC_ITEM_WEAPON, VEC_ITEM_SKIP, VEC_ITEM_ARMOUR = 0xD6, 0xD5, 0xD4  # (item saves)
VEC_SCRIPT_RAND = 0xD3
VEC_XP_NEXT = 0xD2
VEC_ATTACKS = 0xD1
VEC_SPEC_DAMAGE = 0xD0
VEC_DAM_LINE = 0xCF
VEC_VIEW_DAM = 0xCE
VEC_CAN_USE = 0xCD
VEC_NO_CAST = 0xCC
VEC_MC_CON, VEC_MC_UNCON = 0xCA, 0xC9
VEC_WP_DISC_WIN, VEC_WP_SPHERE_WIN, VEC_WP_DISC_CLICK, VEC_WP_SPHERE_CLICK, VEC_WP_SHOWN = 0xC8, 0xC7, 0xC6, 0xC5, 0xC4
VEC_WP_CLASS = 0xC3
VEC_LV_PICK = 0xC2
VEC_PK_COUNT, VEC_PK_WIN, VEC_PK_LEFT, VEC_PK_TITLE, VEC_PK_FILL, VEC_PK_CLICK = 0xC1, 0xC0, 0xBF, 0xBE, 0xBD, 0xBC
VEC_EF_ROWS = 0xBB
VEC_HP_BEST = 0xBA
VEC_TOME = 0xB9
VEC_INIT = 0xB8
VEC_THAC0 = 0xB7
VEC_SLOTS, VEC_SLOT_LEVEL = 0xB6, 0xB5
VEC_PSP_USE, VEC_PSP_TABLE, VEC_PSP_DEFENCE = 0xB4, 0xB3, 0xB2
VEC_CURE, VEC_PSP_KEEP = 0xB1, 0xB0
VEC_RANGER_CAST, VEC_PSP_KEEP_DX, VEC_HIT_ROUND = 0xAF, 0xAE, 0xAD
VEC_CAST_LEVEL, VEC_PICK_LEVEL, VEC_PICK_LIST, VEC_SCROLL_LEARN, VEC_SPELL_LEVEL = 0xAC, 0xAB, 0xAA, 0xA9, 0xA8
VEC_PICK_ANY, VEC_RANGER_LEVEL = 0xA7, 0xA6
VEC_HIT_DIE, VEC_MAX_PSP, VEC_CR_DIE = 0xA5, 0xA4, 0xA3
VEC_EL_GRANT, VEC_EL_CAST, VEC_EL_LEVEL, VEC_EL_KNOW = 0xA1, 0xA0, 0x9F, 0x9E
VEC_DUAL_BAN, VEC_DUAL_SPELLS, VEC_SOUND_42, VEC_SOUND_44, VEC_DUAL_KIT = 0x9D, 0x9C, 0x9B, 0x9A, 0x99
VEC_CR_SPELLS, VEC_EF_CLICK = 0x98, 0x97
VEC_LEARN_SAID, VEC_LEARN_REFUSED = 0x92, 0x91
VEC_XP, VEC_PRIEST_THAC0, VEC_ADND_SLOTS = 0x90, 0x8F, 0x8E
VEC_POINTER = 0xF1
VEC_PRICE, VEC_PRICE_EAX = 0x8D, 0x8C
VEC_RS_CLICK = 0x8A
VEC_RACE_PANEL = 0x89
VEC_BOX_AC = 0x88
VEC_TICK = 0x87
VEC_POISON = 0x86
VEC_ARROW = 0x85
VEC_OVR_BUF = 0x84
VEC_HEAP = 0xCB
VEC_FLIP = 0x8B
VEC_PACE_PASS, VEC_PACE_DRAW = 0x83, 0x82
VEC_WORN = 0x81
VEC_SPHERE = 0xFF
# the game's data segment (4356h) in DSUN.EXE: after the 5400h-byte header
DS_FILE = 0x5400 + 0x4356 * 16
RL_SCORE, RL_HP, RL_ROLL, RL_SUM, RL_CON, RL_TRY = 1, 2, 3, 4, 5, 6  # (sites sharing VEC_CR_SPELLS, as in dsclog.asm)
PK_HOVER = 7
RG_TWO = 8  # (the ranger's two weapons, light armour only: DSCLOG's RG_TWO)
# The new spells (196-201: DSCLOG's NEW SPELLS) share it too: NS_KNOWN, NS_LEARN, NS_NAME, NS_CLAW,
# NS_HIT, then NS_CMP's sites in the order of DSCLOG's NS_CMP_SITES
NS_KNOWN, NS_LEARN, NS_NAME, NS_CLAW, NS_HIT, NS_CMP = 9, 10, 11, 12, 13, 14
# Each "cmp" of a spell's number with 8Ah (a psionic power from there), 45h (a priest spell), 0ACh
# (a monster's power) or 0C4h (the end) that a new spell meets, which NS_CMP makes as a wizard's
NS_CMP_SITES = (
    (0x5585C, "81fe8a00"), (0x55865, "83fe45"),  # the USE screen's spells, drawn
    (0x55AEC, "807eff8a"), (0x55AF2, "807eff45"),  # ... a click on one (its icon, which slots)
    (0x55FEC, "81fe8a00"), (0x55FF5, "83fe45"),  # ... those that can be cast
    (0x6CC93, "813ef54a8a00"), (0x6CCBE, "813ef54ac400"),  # the spell cast in a fight, shown
    (0x72051, "813ef9548a00"),  # the readied spell's icon
    (0x76883, "2681bf0a018a00"), (0x76C00, "2681bf0a018a00"),  # an effect's spell: not a power's upkeep
    (0x772BB, "81fac400"), (0x772C7, "81faac00"), (0x772EC, "81fa8a00"),  # the cast
    (0x7A258, "81fe8a00"),  # its effect on the target
    (0x7BDA7, "81fe8a00"), (0x7BDB1, "81fe8a00"), (0x7BDCB, "81fe8a00"),  # 1st to 3rd level (Minor Globe)
    (0x81B23, "817e088a00"),  # the caster level
    (0x84C76, "81fe8a00"), (0x851BB, "81fe8a00"),  # the level the spell is cast at
    (0x88DE0, "813ef54a8a00"), (0x88DFF, "813ef54ac400"),  # the spell cast, shown
    (0x8B491, "807efdc4"), (0x8B6B5, "807efd8a"), (0x8B875, "817efe8a00"),  # a scroll used: its
    (0x8B8AA, "807efdc4"), (0x8BA37, "807efdc4"), (0x8BA70, "807efdc4"),  # spell, learnt, its icon
    (0x6F827, "807effc4"), (0x6F8D8, "81fac400"),  # an item's spell used, and cast
    (0x720D3, "81fa8a00"), (0x8C457, "81fa8a00"),  # an item's spell's icon (a scroll's in its box)
    (0x8C64E, "81fe8a00"),  # the spell info box's icon
    (0x8B0FA, "80f9c4"), (0x58B7E, "80f9c4"),  # a scroll's spell, read; a weapon's, on a hit
)
# the lists of spells a member knows, may learn, may cast (500:25h, 2Ah, 2Fh): "cmp si,8Ah", the
# end of their loops, made the new spells' end (their rows are empty while the rule is off)
NS_FIST = NS_CMP + len(NS_CMP_SITES)  # (a melee hit's magic: after NS_CMP's)
NS_IMAGE = NS_FIST + 1  # (an image taking a spell: Reflected Image's chance, only a foe's)
# an effect's entry in the effects' table (its number times 6): Reflected Image's own name and icon
# where Mirror Images is its (DSCLOG's NS_ENTRY): the Effects screen's, the Look box's, a portrait's
NS_ENTRY_EF, NS_ENTRY_LOOK, NS_ENTRY_STATUS = NS_IMAGE + 1, NS_IMAGE + 2, NS_IMAGE + 3
SELL_KEEP = NS_IMAGE + 4  # (a shop freeing an item sold: DSCLOG keeps a magical one, buyback.py)
SELL_PRICE = NS_IMAGE + 5  # (what a shop pays: half with the CHA prices rule, prices.sell_price)
NS_BLOW = NS_IMAGE + 6  # (an attack's hit, which an image may take instead)
NS_HOLD = NS_IMAGE + 7  # (Hold Undead on a target that isn't undead: immune)
# A thief's Pick Pockets button where a priest's Turn Undead is (DSCLOG's PICK POCKETS): the
# button shown, let go of, its spell readied (none: the pick), and the talk it makes a pick
PP_SHOW, PP_CLICK, PP_ARM, PP_HAND, PP_LIT = NS_IMAGE + 8, NS_IMAGE + 9, NS_IMAGE + 10, NS_IMAGE + 11, NS_IMAGE + 12
PP_TEXT, PP_INFO = NS_IMAGE + 13, NS_IMAGE + 14  # (its name under the screen; its spell's description)
PP_CLOSE = NS_IMAGE + 15  # (the USE screen closing: a cleric/thief's second button's icon let go of)
CR_LABELS = NS_IMAGE + 16  # (the ability labels: the creation screen's in its white)
CR_WEAPONS = NS_IMAGE + 17  # (the creation screen's DONE: a warrior picks its weapon specs)
NS_NPP = NS_IMAGE + 18  # (Negative Plane Protection's save: one allowed)
NS_SIDE = NS_IMAGE + 19  # (an effect ended: Berserk and Confused give the side back)
NS_WALL = NS_IMAGE + 20  # (the computer's cast: a wall across the line of fire)
SHOP_SHINE = NS_IMAGE + 21  # (the wait for an event: a shop's magic items' shine turned, as on the map)
SHOP_LOOP = NS_IMAGE + 22  # (... and a shop's own event loop)
DET_ITEM = NS_IMAGE + 23  # (Detonate's blast on an item: the check recorded for the dice log)
REQ_SITE = NS_IMAGE + 25  # (a script's REQUEST: recorded for the dice log)
AIM_SITE = NS_IMAGE + 26  # (a spell cast with a click, refused: why, recorded for the dice log)
AMULET_SITE = NS_IMAGE + 27  # (a creature's magic resistance: the Amulet of Magic Resistance's 15% added)
ARROW_HIT_SITE, ARROW_SPELL_SITE = NS_IMAGE + 28, NS_IMAGE + 29  # (a hit's spell: a spell arrow's, spellarrows.py)
CAST_SITE = NS_IMAGE + 30  # (a spell cast: recorded, its name floated over the caster, labels.py)
REST_SITE = NS_IMAGE + 31  # (the game's rest: recorded, the spell arrows fade, spellarrows.py)
WALL_DMG = NS_IMAGE + 32  # (a lasting area's damage: Wall of Thorns')
AREA_SITE = NS_IMAGE + 33  # (the game's own code reading the ground pictures' table: DSCLOG's copy)
ACID_SITE = NS_IMAGE + 34  # (an effect added: Acid's time made rounds as charges, DSCLOG's ACID_ROUNDS)
BURN_SITE, ONCE_SITE = NS_IMAGE + 35, NS_IMAGE + 36
STAB_SITE, TIMES_SITE = NS_IMAGE + 39, NS_IMAGE + 40  # (a backstab: the weapon's dice only, RULE_BACKSTAB)
DRAW_SITE = NS_IMAGE + 42  # (a thing on the map about to be drawn: Whirlwind's funnel once, DSCLOG's DRAW_SITE)
CINE_STEP, CINE_END = NS_IMAGE + 43, NS_IMAGE + 44  # (scenes: the pointer shown, a click ends one)
CINE_WAIT = NS_IMAGE + 142  # (a scene's wait, each tick: a click or a key ends the scene there)
MOUSE_SET, MOUSE_INIT = NS_IMAGE + 45, NS_IMAGE + 46  # (the pointer starting in the middle, as fast up as across)
SPREAD_SITE = NS_IMAGE + 48  # (a game loaded with the party in one figure: spread out on the map)
GATHER_SITE = NS_IMAGE + 55  # (the party put in one figure: after a fight, spread out again)
FLIP_SITE = NS_IMAGE + 56  # (the game's flip of its screens: the combat log's panel put on the new one first)
WW_SITE = NS_IMAGE + 57  # (a one-target spell's damage starting: Whirlwind's once a round, DSCLOG's WW_GATE)
ENL_SITE = NS_IMAGE + 58  # (a melee hit's damage made bigger by Enlarge: the weapon's dice only, RULE_ENLARGE)
REGEN_SITE, CON_SITE = NS_IMAGE + 59, NS_IMAGE + 60  # (CON as in AD&D: regeneration's rates, dwarves' poison saves)
CR_AGE_SITE = NS_IMAGE + 61  # (the creation panel's PSP drawn: the age above RECALL, a new roll, DSCLOG's CR_AGE)
CR_AGE_CON_SITE = NS_IMAGE + 66  # (the same after a click on CON: the roll kept, DSCLOG's CR_AGE_CON)
CR_OPEN_SITE = NS_IMAGE + 67  # (the creation screen opening, a new member or EDIT: DSCLOG's CR_OPEN)
CR_HP_SITE = NS_IMAGE + 68  # (the hit points drawn again: the THAC0 after them, DSCLOG's CR_HP)
STINK_SITE, CHAOS_SITE = NS_IMAGE + 69, NS_IMAGE + 70  # (Stinking Cloud's round more; Chaos's INT exception: DSCLOG's STINK_SITE, CHAOS_SITE)
# (a classless creature's level for its saves its hit dice; Color Spray unsaved by the caster's
# level or lower; Hold Undead only on undead of no more levels than its caster's: DSCLOG's
# HD_SAVE, SPRAY_SITE, HOLD_HD)
HD_SAVE_SITE, SPRAY_SITE, HOLD_HD_SITE = NS_IMAGE + 71, NS_IMAGE + 72, NS_IMAGE + 73
# (a missile spell or a hostile touch spell on its target: its attack roll, and the always-hit
# stub of the missile spells answering it: DSCLOG's SPELL_HIT, SPELL_STUB)
SPELL_HIT_SITE, SPELL_STUB_SITE = NS_IMAGE + 74, NS_IMAGE + 75
# (Turn Undead by AD&D's table, its outcomes turned, destroyed and D*, once a priest a creature a
# fight; a cast's repeats, Flame Arrow's one for every five levels: DSCLOG's TURN_SITE, FLAME_SITE)
TURN_SITE, FLAME_SITE = NS_IMAGE + 76, NS_IMAGE + 77
# (the spells and psionics as the manual describes them, group 3: Barkskin's and Blur's +1 on saves;
# Protection from Cold's +3 and Fire Shield's +2; Cloudkill's save by level and its kill; Lower
# Resistance's 30 + its level off; Strength's and Cat's Grace's dice by class; damage ending Rainbow
# Pattern's hold; no psionics while feebleminded; Biofeedback's 2 off a blow leaving at least 1; Cell
# Adjustment's 1d4:
# DSCLOG's BLUR_SITE ... CELL_SITE)
BLUR_SITE, FSHIELD_SITE, CLOUD_SAVE_SITE, CLOUD_KILL_SITE, LOWRES_SITE = range(NS_IMAGE + 78, NS_IMAGE + 83)
STRENGTH_SITE, RAINBOW_SITE, PSI_SITE, BIO_SITE, CELL_SITE = range(NS_IMAGE + 83, NS_IMAGE + 88)
# (dual-classing as the manual has it, RULE_DUAL_CLASS: the level DUAL needs, the old and the new class's
# prime requisites: DSCLOG's DUAL_LEVEL, DUAL_PRIMES)
DUAL_LEVEL_SITE, DUAL_OLD_SITE, DUAL_NEW_SITE = range(NS_IMAGE + 88, NS_IMAGE + 91)
# (the monsters as the manual describes them: a shadow's STR drain; a Tari's 1 in 20: DSCLOG's
# SHADOW_DRAIN, TARI_BITE)
DRAIN_SITE, TARI_SITE = NS_IMAGE + 91, NS_IMAGE + 92
# (resting, RULE_REST: the priests' and psionicists' cures before it, natural healing in it: DSCLOG's
# REST_PRE, REST_HP)
# (NS_IMAGE + 93 is 90h, a NOP: DSCLOG takes the byte after its INT for no site then, so no site has it)
REST_PRE_SITE, REST_HP_SITE = NS_IMAGE + 94, NS_IMAGE + 95
# (a saving throw's natural 20, saving unless the save can't be made: DSCLOG's SAVE_SUM)
SAVE_SUM_SITE, SAVE_NAT_SITE = NS_IMAGE + 96, NS_IMAGE + 97
# (the item box's picture: a tall weapon's small copy, icons.BOX_TALL: DSCLOG's BOX_PICS)
BOX_PIC_ITEM_SITE, BOX_PIC_OBJECT_SITE = NS_IMAGE + 98, NS_IMAGE + 99
# (the picture cache's 300 slots: one reused once all are taken, DSCLOG's PIC_REUSE)
PIC_FULL_SITE, PIC_PLACE_SITE, PIC_COUNT_SITE = NS_IMAGE + 100, NS_IMAGE + 101, NS_IMAGE + 102
# (the cahulaks' rule, RULE_CAHULAKS: two weapons ready, the off head's swing, the tangle: DSCLOG's CAHULAKS)
CAH_TWO_SITE, CAH_SWING_SITE, CAH_HIT_SITE = NS_IMAGE + 103, NS_IMAGE + 104, NS_IMAGE + 105
# (a weapon's damage line about to be drawn: Shillelagh's, and the item box's large dice made to fit before
# its INFO button, DSCLOG's SIZE_PRE; SIZE_LINE's number kept free: the box's line was once drawn again after)
SIZE_LINE_SITE, SIZE_PRE_SITE = NS_IMAGE + 106, NS_IMAGE + 107
# (AD&D's held target, RULE_HELD: hit automatically, normal damage: DSCLOG's HELD)
HELD_HIT_SITE, HELD_DAMAGE_SITE = NS_IMAGE + 108, NS_IMAGE + 109
# (the picture loader's failure: a reused slot let go again, DSCLOG's PIC_FAIL)
PIC_FAIL_SITE = NS_IMAGE + 110
# (the combatant distance routine's result: a polearm's reach, two squares as one, DSCLOG's REACH)
REACH_SITE = NS_IMAGE + 111
# (the thief skill check's chance: a lock its thief failed at this level out of reach, DSCLOG's LOCK_SITE)
LOCK_SITE = NS_IMAGE + 112
# (a new member's psionic powers picked, not the game's table's: DSCLOG's PSI_GRANT, PSI_LIST, PSI_CYCLE)
PSI_GRANT_SITE, PSI_LIST_SITE, PSI_CYCLE_SITE = NS_IMAGE + 113, NS_IMAGE + 114, NS_IMAGE + 115
# (a party member's shot cut to the arrows left keeps its turn while attacks are left: DSCLOG's
# AMMO_CAP and AMMO_TURN, the game's bug)
AMMO_CAP_SITE, AMMO_TURN_SITE = NS_IMAGE + 116, NS_IMAGE + 117
# (the attack command's tests of its target still Okay: as fallen for that member, the turn its own)
# (with NEW_AS_OKAY's jbe/ja after them, in the same patch: those three are left out of its own)
AMMO_OK_SITES = ((0x5843F, NS_IMAGE + 118), (0x584A4, NS_IMAGE + 119), (0x5850E, NS_IMAGE + 120))
# (the item box's INFO, its USEABLE BY: heading: a Spellarcher's spell arrows SPELLARCHERS:,
# DSCLOG's INFO_HEAD)
INFO_HEAD_SITE = NS_IMAGE + 121
# (F10's standing-still test: a member Paralyzed or Stuck isn't moved back, DSCLOG's F10_PIN)
F10_PIN_SITE = NS_IMAGE + 122
# (a class group's 1st-level save at a level up: the Player's Handbook's, RULE_ADND_TABLES; DSCLOG's
# SAVE_BASE, tables.rav_saves)
SAVE_BASE_SITE = NS_IMAGE + 123
# (the creation screen's figure first drawn once the Loader has written it in the class's outfit:
# DSCLOG's FIG_OPEN, creationfigure.py)
FIG_OPEN_SITE = NS_IMAGE + 124
# (the view moved by the game's following a figure, drawn by its scroll: drawn again round the
# combat log's panel at once, DSCLOG's PANEL_FOLLOW)
FOLLOW_SITE = NS_IMAGE + 125
FOLLOW_SITES = (0x1B296, 0x1CA52, 0x1E457)  # ("add sp,8" after each 2191:0648 call)
# (the view centred, on a thing and on (x, y), the same: DSCLOG's CENTRE_THING, CENTRE_XY)
CENTRE_THING_SITE, CENTRE_XY_SITE = NS_IMAGE + 126, NS_IMAGE + 127
# the monster kinds' table (DSUN.EXE, the load segment's 3E45h: monsters.MONSTER_KINDS_SEG): a kind's
# properties (a dword), its resistance class (a byte), a class's damage kinds (four words) and percents
KINDS_FILE = 0x5400 + 0x3E45 * 16
def _kind(kind: int) -> int:
    return KINDS_FILE + 4 * kind
CR_NAME_SITE, CR_NAME2_SITE, CR_NAME3_SITE, CR_NAME4_SITE = range(NS_IMAGE + 62, NS_IMAGE + 66)  # (a name the game gave copied to the creature: PSP and the age drawn again)
ARROW_LEVEL = NS_IMAGE + 47  # (a spell arrow's spell at the archer's preserver level, not a weapon's 6)
SCROLL_USE = NS_IMAGE + 49  # (an item's box: a Shinobi's scroll picture a button, so it can learn the spell)
AREA_DMG = NS_IMAGE + 54  # (a spell's damage to the creatures it reaches: a Wilderness Avenger's Cause Wounds, kits.harm_bonus)
AV_GRANT = NS_IMAGE + 53  # (a priest given its spheres' spells: a Wilderness Avenger's healing ones not: kits.AVENGER_NO_HEAL)
BOX_SAID, LINE_SAID, LINE_CLEARED = range(NS_IMAGE + 50, NS_IMAGE + 53)  # (an item's box: its message, never seen on the
#   inventory, put on the inventory's line for 5 s each time the pointer's handler writes or clears it)
HEAT_SITE = NS_IMAGE + 41  # (a spell's damage on a creature: Sunstroke's heat named and made fire, DSCLOG's HEAT_SITE)
USE_SITE, ROUND_SITE = NS_IMAGE + 37, NS_IMAGE + 38  # (Acid spent once a round, at its start, and only then)  # (an Acid's burn: its damage puts no Acid on again)
NS_LIST_ENDS = (0x5DDEF, 0x5DE72, 0x5DF06)
NS_END = 0xD4  # (past the new spells: 196-211, DSCLOG's NS_FIRST + NS_COUNT; game.NEW_SPELLS_END)


INVENTORY_FIGURE_SITE, INVENTORY_LOAD_SITE = NS_IMAGE + 128, NS_IMAGE + 129
SMALL_FIGURE_SITE = NS_IMAGE + 130
CREATION_PORTRAIT_SITE = NS_IMAGE + 131  # (the creation screen's full-length picture: the inventory's)
MS_SPEND_SITE = NS_IMAGE + 132  # (a multi-shot cast cancelled after a shot spent: DSCLOG's MS_SPEND)
# attacks of opportunity (DSCLOG's ATTACKS OF OPPORTUNITY): the walk's free attack, its tests, the blow's start and
# end, a round's blows
AOO_TEST_SITE, AOO_POST_SITE, AOO_ROUND_SITE, AOO_SWING_SITE, AOO_SHOT_SITE = range(NS_IMAGE + 133, NS_IMAGE + 138)
# (the party walking in formation: the squares under a creature standing between squares taken, so no
# member is drawn into it: DSCLOG's FORMATION_SITE, FORMATION_IN, FORMATION_OUT)
FORMATION_SITE, FORMATION_IN_SITE, FORMATION_OUT_SITE = NS_IMAGE + 138, NS_IMAGE + 139, NS_IMAGE + 140
PSP_HOVER_SITE = NS_IMAGE + 141  # (the USE screen's line under the pointer, a power's PSP: DSCLOG's PSP_HOVER)
KREEN_RACE_SITE = NS_IMAGE + 143  # (the equip test's thri-kreen rule: the Chitinward a kreen's alone, DSCLOG's KREEN_RACE)
PP_POINTER_SITE = NS_IMAGE + 144  # (the map's pointer over someone, the purse while a pick is armed: DSCLOG's PP_POINTER)
SELL_COUNT = NS_IMAGE + 145  # (a shop reading the count of an item sold: the offer shows a stack's total, DSCLOG's SELL_COUNT)
PRICE_LINE = NS_IMAGE + 146  # (a shop's price under an item: a stack's total in 32 bits, DSCLOG's PRICE_LINE)


# AC_LIMIT_SL: the effects' AC limit as the game sets it (7C593h, 52 bytes: "test byte [bp-7],10h / je" past
# it, the effect's levels from a far call, the limit 5 - (levels - 5) / 3 at [BP-4] and the bonus so far,
# DI, at [BP-2]); AC_LIMIT_FIXED's the same with "mov ax,7000h" for no effect (see ac_limit_unset)
AC_LIMIT_SL = ("f646f910742e6a3cff76069a5200980583c4048bd03d05007e0d05fbffbb030099f7fb8bd0eb0233d2b805002b"
               "c28946fc897efe")


def ac_limit_fixed(original: bytes) -> bytes:
    """The effects' AC limit (AC_LIMIT_SL, or the sequel's, its effect bit, number, far call and register
    its own) set in both cases: the effect's limit as the game works it out, else 7000h, no limit. The
    test, the push, the far call and the "add sp,4" stay where they were (the call's segment is fixed up)."""
    assert len(original) == 52 and original[49] == 0x89 and original[50] in (0x7E, 0x76)
    head = original[:4] + bytes((0x74, 39 - 6)) + original[6:19]  # (test / je to the "no effect" / push, push, call, add sp)
    work = bytes.fromhex("2d0500" "7f02" "33c0" "99" "bb0300" "f7fb" "f7d8" "050500" "eb03")  # 5 - max(levels - 5, 0) / 3
    out = head + work + bytes.fromhex("b80070") + bytes.fromhex("8946fc") + original[49:]
    return out + b"\x90" * (52 - len(out))
PSI_DEF_SITE = NS_IMAGE + 148  # (a psionic defence: a party member's defence modes, DSCLOG's PSI_DEFEND)
LINE_SITE = NS_IMAGE + 149  # (the line test's clear line: no shot at an unseen target in starlight, DSCLOG's UNSEEN)
RACE_SAVE_SITE = NS_IMAGE + 151  # (the save modifiers' racial bonus: Dark Sun's dwarves and halflings, DSCLOG's RACE_SAVE)
FL_WAIT_SITE = NS_IMAGE + 152  # (a foe's turn's wait for an event: the map dragged or scrolled then, DSCLOG's FREE_LOOK)
FL_THING_SITE = NS_IMAGE + 153  # (the view centred on a thing: held while the player looks round, DSCLOG's FL_HOLD)
FL_STEP_SITE = NS_IMAGE + 154  # (the view stepped toward a spot: the same)
FL_VIEW_SITE = NS_IMAGE + 155  # (the game's test of a thing in the view: "in it" while held)
TRIP_SITE = NS_IMAGE + 160  # (the party's way to another area: its hours, DSCLOG's TRIP_FAR)
LIST_CARD_SITE = NS_IMAGE + 161  # (the ADD list's card of the chosen character, addlist.py: DSCLOG's LIST_CARD)
DEAD_LEAVE_SITE, ATTACK_OVER_SITE, DEAD_LISTED_SITE = NS_IMAGE + 157, NS_IMAGE + 158, NS_IMAGE + 159  # (a weapon's spell takes no body off the map before its script has run: DSCLOG's DEAD_HELD)
ATTACK_OVER_SITES = (0x57CD6, 0x1E069, 0x20175, 0x2099E)  # (after each call of the attack routine, 58019h)
SHAPE_HIT_SITE, SHAPE_ITEM_SITE, SHAPE_PUT_SITE, SHAPE_KREEN_SITE, SHAPE_BLAST_SITE = NS_IMAGE + 162, NS_IMAGE + 163, NS_IMAGE + 164, NS_IMAGE + 165, NS_IMAGE + 166  # (a druid changed into a beast casts, uses and takes nothing, DSCLOG's SHAPESHIFT ...
SHAPE_OVER_SITE = NS_IMAGE + 24  # ... and is itself again as the fight ends)
PICK_NEXT_SITE = NS_IMAGE + 169  # (CHOOSE A SPELL's LEVEL button: the next page with a spell left, DSCLOG's PICK_NEXT)
FLESH_ROLL_SITE, FLESH_KEEP_SITE, FLESH_LEVEL_SITE = NS_IMAGE + 170, NS_IMAGE + 171, NS_IMAGE + 172  # (Flesh Armor by the power check, DSCLOG's FLESH ARMOR)
FOE_WAY_SITE = NS_IMAGE + 173  # (the square beside a foe to walk to, DSCLOG's FOE_WAY: foeways.py)
MANIP_DICE_SITE = NS_IMAGE + 174  # (a spell's damage dice counted, DSCLOG's MANIP_DICE: mindskills.py)
DUAL_GEAR_SITE = NS_IMAGE + 168  # (DUAL gave a character not yet played its new gear: the Loader's waited for, DSCLOG's DUAL_GEAR)
LOAD_SITE = NS_IMAGE + 167  # (the save and load window's row shown as chosen: LOAD in use or not for it, DSCLOG's LOAD_PICK)
CAST_LIST_SITE = NS_IMAGE + 156  # (the computer's casting: the area editor's creatures with spells of their own, DSCLOG's OWN SPELLS)
# The lantern square's twelve sites (DSCLOG's INVENTORY_LIGHT, its SLOT_FIRST): numbers no site of the
# table has, which RL_SITES sends there. Kept at the top of the byte so that new sites (NS_IMAGE + 149
# and on) never take one: they were 199-210 until PSI_DEF_SITE took 199, and the inventory's opening
# then ran the psionic defence in place of clearing the squares (a word written at DS:0004, the
# stack lost on Recompiled; 2026-12-05). DSCLOG's build fails if its sites reach LIGHT_SITE.
LIGHT_SITE = 244
LIGHT_SITES = 12
NIGHT_SITE = NS_IMAGE + 147  # (the map's walls and things drawn: DSCLOG's NIGHT_PASS, the hour's colours)
NIGHT_SITES = (0x1E707, 0x24814, 0x24B66, 0x27465, 0x274F1, 0x275A2)  # ("add sp,8" after each 1DBD:0002 call)


def _site(number: int, length: int) -> bytes:
    """INT VEC_CR_SPELLS and a site's number, NOPs to LENGTH."""
    return bytes((0xCD, VEC_CR_SPELLS, number)) + b"\x90" * (length - 3)


KILL_MARK = bytes.fromhex("4558")  # (in the frame of the routine paying for a kill, for the award: kill_living, both games)
SCRIPT_BUFFER = 0x2E00  # the scripts' buffer, made bigger (the game's: 10000 bytes)
CHARACTERS = 29  # the saved characters (CHARSAVE.GFF's numbers 1 to this; the game's: 19)


class Patch(NamedTuple):
    name: str
    offset: int  # in DSUN.EXE
    original: bytes
    replacement: bytes


# The status under a member's portrait has room for ten letters. "Can't Attack" ran over the next member's, and since
# Raise Dead goes by the book it is what a raised member shows until a rest (2026-12-28). The sequel's is "No Attacks".
# "the monster dissipates" has a sentence's capital and full stop, as the messages beside it.
DISSIPATES = (b"the monster dissipates \n", b"The monster dissipates.\n")
STATUS_WORDS: Tuple[Patch, ...] = (Patch("no_attack_word", 0x4AA83, b"Can't Attack\0", b"No Attack\0\0\0\0"),
                                   Patch("dissipates_word", 0x4A7BB, *DISSIPATES))

# The first look at a member's psionic page after a start showed the powers of the leader's discipline under the member's
# own label (one icon, or none): the page's discipline is chosen once for every member, and the game asked for the
# leader's each time (72513h, the discipline button's routine, reads the member up). It chooses as the page does when a
# member's discipline has gone (72412h), by the member's own; and that takes the first of them, as the button does, not
# the last. The sequel has both.
DISCIPLINE_PAGE: Tuple[Patch, ...] = (
    Patch("discipline_own", 0x72473, bytes.fromhex("6aff90"), bytes.fromhex("eb9d90")),
    Patch("discipline_first", 0x7242F, bytes.fromhex("74048894e29c4283fa037cdeeb58"),
          bytes.fromhex("74068894e29ceb5e427bdfeb5990")))

# A letter that no longer fits on the screen's line went to its other side, nine rows down: a weapon's long name on the
# inventory's panel ("+3 Promere hammer") left "er" beside a portrait, till the window was shut (2026-12-28). The
# printer of letters (both games' the same) leaves such a letter out, and those after it on the line: the pen is put
# past the last column.
TEXT_AT_EDGE = (bytes.fromhex("1e53560ee806029cfc1e2ec53652100e"), bytes.fromhex("2ec51e52102ea10c0e40894702e93101"))

# Armour keeps a multiclass preserver from its preserver spells alone (Daaki, 2026-12-28; the Player's Handbook's
# multi-class priest "retains all his normal priest abilities"). The game's "can't cast" test (89B4Dh) knows the
# character, not the spell, so DSCLOG's PROBE_NO_CAST answers 0 (casts), 1 (armour: priest spells alone) or 2
# (nothing), and each place that asks weighs that with the spell's list. The wizard spells' icon (56028h) needs no
# change: any answer but 0 is a no.
ARMOUR_CASTS: Tuple[Patch, ...] = (
    # "mov ax,1" for someone who isn't Okay: 2
    Patch("no_cast_okay", 0x89B65, bytes.fromhex("b80100"), bytes.fromhex("b80200")),
    # the quick spells clicked: "or ax,ax / je" to [BP-3], 0 a wizard spell and 1 a priest spell: "cmp al,[bp-3] /
    # jbe", the byte more from the message's "add sp,4" ("pop cx / pop cx")
    Patch("no_cast_quick", 0x55BF5, bytes.fromhex("590bc0740e1e684f040ee86cf783c404e97202"),
          bytes.fromhex("593a46fd760d1e684f040ee86bf75959e97202")),
    # ... and a priest spell's icon there: "or ax,ax / jne" to "cmp al,1 / ja"
    Patch("no_cast_quick_icon", 0x5607E, bytes.fromhex("0bc07520"), bytes.fromhex("3c017720")),
    # the USE screen's CAST: "mov es,ax / push bx / nop / push cs / call / pop cx / or ax,ax / je" to the list on show
    # (DS:4AE8h + the member, 1 MAGE, 2 CLERIC): "push bx / push cs / call / pop bx / cmp al,[bx+4AE8h] / jb"
    Patch("no_cast_use", 0x89313, bytes.fromhex("8ec053900ee83208590bc074071e684b32e970fe"),
          bytes.fromhex("530ee835085b3a87e84a72081e684b32e971fe90")),
    # ... and its spell's picture lit: the same, "jne" to "jae"
    Patch("no_cast_use_lit", 0x898F2, bytes.fromhex("8ec053900ee85302590bc07524"),
          bytes.fromhex("530ee856025b3a87e84a732590")),
)


def light_hover_jumps(name_site: int) -> Tuple[Patch, ...]:
    # Four stock labels already pushed both words of their text pointer and jumped to
    # the NOP before the status writer. The lantern patch turns that NOP into PUSH AX.
    # Enter one byte later or the extra stack word corrupts the inventory event handler.
    jumps = ((0x18, 0xEA), (0x23, 0xDF), (0x2E, 0xD4), (0x40, 0xC2))
    return tuple(Patch(f"light_hover_jump_{offset:x}", name_site + offset,
                       bytes((0xEB, disp)), bytes((0xEB, disp + 1))) for offset, disp in jumps)


def _interrupt(vector: int, length: int) -> bytes:
    return bytes((0xCD, vector)) + b"\x90" * (length - 2)


# "New" counted as "Okay": a character not yet played has the status New (0, the creature's
# +1Ch; the game makes it Okay, 1, when the game starts, and gives starting gear to a New one).
# The game's tests for Okay ("cmp byte es:[bx+1Ch],1" then "jz" or "jnz", on the creature table's
# record) left a New one out: the inventory screen's thief skills all 0, for one. Each test's
# jump becomes "jbe" or "ja" (0 or 1, as Okay); the tests for New itself, and the code that
# makes one Okay (DSUN.EXE 59DA4h, healing), are left as they are, and so is the one that
# picks the status shown under the portrait (71DB6h): a New character still reads "New".
NEW_AS_OKAY = ((0x1C97F, 0x75), (0x1DE08, 0x75), (0x1E0C5, 0x75), (0x1EBB3, 0x75), (0x200F7, 0x74),
               (0x2075C, 0x74), (0x20B0F, 0x74), (0x556A9, 0x74), (0x5747B, 0x74), (0x583EA, 0x75),
               (0x5843F, 0x74), (0x584A4, 0x75), (0x5850E, 0x74), (0x586C7, 0x74), (0x58809, 0x75),
               (0x59E35, 0x75), (0x5A73F, 0x75), (0x5CA45, 0x75), (0x6B6D4, 0x75),
               (0x802AC, 0x74), (0x806FA, 0x75), (0x80864, 0x74), (0x89B75, 0x75))
OKAY_TEST = bytes.fromhex("26807f1c01")  # cmp byte es:[bx+1Ch],1 (the sequel's at +14h: ravager's)
OKAY_JUMPS = {0x74: 0x76, 0x75: 0x77}  # jz -> jbe, jnz -> ja


# The object records routine's "lea dx/ax,[bp-1F8h]" (96h dx, 86h ax), its table's start, and
# the most records an object can have with the table made larger (gamepatch "records_most")
RECORDS_TABLE = ((0x680FA, 0x96), (0x6813B, 0x96), (0x6814D, 0x86), (0x68198, 0x96), (0x681AA, 0x86),
                 (0x6820C, 0x96), (0x6821E, 0x86))
RECORDS_MOST = 120


def menu_command(at: int, was: str, *, skip: int, text: int, value: int, peek: int, step: int, enter: int, show: int,
                 stop: int, scripts: int, screens: int, end: int, close: int) -> "Patch":
    """The talk menu command's lines and answer, from its first line (AT, 99h bytes: the patch's comment in PATCHES).
    WAS: the game's bytes. The routines called: SKIP a comma of the script, TEXT its next words, VALUE its next
    number, PEEK its next byte, STEP past it, ENTER a place of the script (a call), SHOW the end of the print
    command (the window, then the text's far address pushed: it prints and returns), STOP the command that ends every running script (31h).
    SCRIPTS and SCREENS are the scripts' data segment and the talk window's stub, relocated by DOS: each of
    their words stays where it stood. END and CLOSE: the strings that wait for a click and close the talk."""
    out = bytearray()
    word = lambda n: (n & 0xFFFF).to_bytes(2, "little")

    def code(text_: str):
        out.extend(bytes.fromhex(text_))

    def near(op: int, target: int):
        out.append(op)
        out.extend(word(target - (at + len(out) + 2)))

    def short(op: int, to: int):  # (TO: from AT)
        out.append(op)
        out.append((to - (len(out) + 1)) & 0xFF)

    stored, stuck, add, next_, ask, say, answer = 0x2F, 0x3D, 0x53, 0x59, 0x71, 0x83, 0x8B
    near(0xE8, skip)
    near(0xE8, text)
    code("5250")                 # push dx / push ax: the line's words
    near(0xE8, value)            # its place in the script
    code("50")                   # push ax
    near(0xE8, value)            # is it on? (al)
    code("59 0fb65eff 9090")     # pop cx: the place / movzx bx,byte [bp-1]: the line's number
    code("68")
    out.extend(word(scripts))    # push the scripts' segment
    code("07 268887f902")        # pop es / mov es:[bx+2F9h],al
    code("80fb0c")               # cmp bl,12: the table's words
    short(0x73, stored)          # jnb: no place kept
    code("01db 90 ba")           # add bx,bx / (mov dx, only to hold the relocated word)
    out.extend(word(scripts))
    code("26898f7d02")           # mov es:[bx+27Dh],cx
    code("3c01")                 # stored: cmp al,1
    short(0x75, next_)
    code("fe46ff ff76ff")        # inc byte [bp-1] / push word [bp-1]: the line's number in the window (its low byte)
    short(0xEB, add)
    out.extend(word(scripts))    # (a relocated word, never run)
    code("3846ff")               # stuck: cmp [bp-1],al: any line on? (al 0)
    short(0x75, 0x6E)            # jne: ask as ever
    code("b8")
    out.extend(word(end))
    near(0xE8, at + say)
    code("b8")
    out.extend(word(close))
    near(0xE8, at + say)
    code("c94d")                 # leave / dec bp
    near(0xE9, stop)
    code("9a4800")               # add: call the window's "add a line"
    out.extend(word(screens))
    code("58")                   # pop ax
    code("83c404 9090")          # next: add sp,4
    near(0xE8, skip)
    near(0xE8, peek)
    code("2c4a")                 # sub al,4Ah: the menu's end?
    short(0x74, stuck)
    code("807eff18")             # cmp byte [bp-1],24
    short(0x7E, 0)
    near(0xE8, step)
    code("9a2500")               # ask: call the window's "wait for an answer"
    out.extend(word(screens))
    code("0fb6d8 4b 3a5eff")     # movzx bx,al / dec bx / cmp bl,[bp-1]
    short(0x73, ask)             # jnb: no line, ask again
    code("01db")
    short(0xEB, answer)
    code("6a73 1e50")            # say: push 115, the speaker's window / push ds / push ax
    near(0xE9, show)
    code("90")
    code("68")                   # answer: push the scripts' segment
    out.extend(word(scripts))
    code("07 26ffb77d02")        # pop es / push word es:[bx+27Dh]
    near(0xE8, enter)
    code("9090")
    return Patch("menu_command", at, bytes.fromhex(was), bytes(out))


def title_leader(at: int, window: int, leader: int) -> "Patch":
    """The title menu's routine putting the leader's number back to the first member, as a fresh start has it. RESTART
    left the last party's: with nobody in that slot of the new party, and the party gathered, the first region's end
    of a fight moved that missing member off the map. An empty record's place in the list of figures is -1, so the
    game wrote before and past the list, over its table of memory blocks, and stood still (2026-12-27).

    Only as the program or RESTART opens the menu (its argument, held in SI, is 1). It opens again after the party is
    made or a save's window is left (0), and there the leader is the player's own choice: put back then, the chosen
    member stood at the gate and the rest off the map.

    The room is the routine's test of its window's far pointer, read back from WINDOW:0 though DX:AX still hold it.
    SI is not read again. WINDOW and LEADER are the segments' numbers, which the game turns into addresses as it
    loads the overlay: the word stays where it was, with another number. The sequel's is ravager.title_leader."""
    return Patch("title_leader", at,
                 b"\xb8" + struct.pack("<H", window) + bytes.fromhex("8ec06626833e000000"),
                 # push LEADER / pop es / dec si / and es:[369h],si / or ax,dx (and the "jne" after it, as it was)
                 b"\x68" + struct.pack("<H", leader) + bytes.fromhex("07" "4e" "2621366903" "0bc2"))


def lone_leader(made: int, added: int, step: bytes, figures: int, places: int,
                leader: int) -> "Tuple[Patch, ...]":
    """The first member of a new party leads it, whichever place they were made in.

    A character made (MADE) or taken from the list (ADDED) is set down where the party starts if they are the leader,
    else off the map at (840h, 660h), as the party walks gathered. The leader is the first place until the player picks
    another member: with nobody there, everyone was off the map, and START GAME showed the arena's corner with nobody
    in it, answering nothing (the original game's own fault, seen in review 2026-12-27). Here a leader who has no figure
    gives way to the member who comes in.

    The room is the leader's place read over again for each of its two halves. STEP turns BX, a member's number, into
    their figure's place in the list, FIGURES is DS's address of the first one's number in the draw list (-1: none),
    PLACES of where the first one stands, LEADER the leader's segment's number: its words stay where they were."""
    seg = struct.pack("<H", leader)
    es_leader = b"\xb8" + seg + b"\x8e\xc0"  # mov ax,LEADER / mov es,ax
    lead = bytes.fromhex("268b1e6903") + step  # mov bx,es:[369h] / STEP
    figure = b"\x83\xbf" + struct.pack("<H", figures) + b"\xff"  # cmp word [bx+FIGURES],-1
    x, y = struct.pack("<H", places), struct.pack("<H", places + 2)
    was = (bytes.fromhex("263b066903") + b"\x75\x5f" + es_leader + lead + figure + b"\x7e\x3d" + b"\x8e\xc0" + lead
           + b"\x8b\x87" + x + bytes.fromhex("8946fe") + es_leader + lead + b"\x8b\x87" + y + bytes.fromhex("8946fc"))
    now = (bytes.fromhex("263b066903") + b"\x75\x25" + es_leader + lead + figure + b"\x7e\x3d"  # (jne lone)
           + b"\x8b\x87" + x + bytes.fromhex("8946fe") + b"\x8b\x87" + y + bytes.fromhex("8946fc") + b"\xeb\x15\x90"
           # lone: mov dx,LEADER (it has that) / ... / jg off the map / jmp takes
           + b"\xba" + seg + lead + figure + b"\x7f\x28" + b"\xeb\x12")
    takes = Patch("lone_leader_takes", made + 0x50, bytes.fromhex("b400" "0bc0" "751a" "eb18"),
                  # jmp on / takes: mov es:[369h],ax, then the start's place, as for a leader
                  bytes.fromhex("eb1e" "26a36903" "9090"))
    add_was = (b"\x75\x3c" + es_leader + lead + figure + b"\x7e\x1e" + b"\x8e\xc0" + lead + b"\x8b\x97" + x
               + b"\x8e\xc0" + lead + b"\x8b\x9f" + y + b"\xeb\x10")
    add_now = (b"\x75\x1e" + es_leader + lead + figure + b"\x7e\x1e" + b"\x8b\x97" + x + b"\x8b\x9f" + y + b"\xeb\x24"
               + lead + figure + b"\x7f\x0f" + bytes.fromhex("2689366903"))  # jg off the map / mov es:[369h],si
    assert len(was) == len(now) and len(add_was) == len(add_now)
    return Patch("lone_leader", made, was, now), takes, Patch("lone_leader_add", added, add_was, add_now)


def near_call(at: int, to: int) -> bytes:
    """A near call at the file's place AT to TO, in the same segment."""
    return b"\xe8" + struct.pack("<h", to - at - 3)


HELD_NOTES = (0x1B8FA, 0x1B910)  # (in the room that dead_lead leaves)


def held_notes(held: int, kept: int) -> Tuple[bytes, bytes]:
    """Two routines for held_pointer and pointer_kept, each called near. As a window opens: AX, the pointer's mode, goes to KEPT with
    its high byte 1 when a thing was HELD already. As it shuts, KEPT in AX: a thing taken in the window gives the thing's pointer,
    3; whoever held one before gets back the pointer they had chosen. A mode of 5 (an aim) is compared elsewhere: it stays bare."""
    held_word, kept_word = held.to_bytes(2, "little"), kept.to_bytes(2, "little")
    test = b"\x83\x3e" + held_word + b"\xff"  # cmp word [HELD],-1: carry when a thing is held
    return (bytes.fromhex("3c05" "7408") + test + bytes.fromhex("80d400") + b"\xa3" + kept_word + b"\xc3",
            test + bytes.fromhex("80dc00" "7902" "b003" "98" "c3"))  # sbb ah,0 / jns / mov al,3 / cbw / ret


def dead_lead() -> "Patch":
    """The keys 1 to 4 on the map give the lead to nobody who can't walk (out cold, dying, dead: +1Ch over 1), as to
    nobody in an empty place. The game gave it to a dead member too: the view slid off the party, clicks scrolled it
    and nobody walked (the original game's own fault, the playtest's, 2026-12-27; its own leader after a fight is asked
    the same, 1C97Fh). Each key's handler kept its number in the word of who is walking (DS:4979h) before it asked
    whether a fight is on; now it is kept after.

    The four handlers (1B8C9h, 22 bytes each) share their tests, in the room of the first two."""
    at, end, out = 0x1B8C9, 0x1B93A, 0x1BC55
    was = bytes.fromhex(
        "c41e651626837f06007503e97e03c70679490000eb41" "c41e651626837f40007503e96803c70679490100eb2b"
        "c41e651626837f7a007503e95203c70679490200eb15" "c41e65162683bfb400007503e93b03c70679490300"
        "b87e378ec026833e1900007403e925036a01ff36794990")
    tests = at + 3
    second, third, fourth, walk = at + 22, at + 44, at + 66, 0x1B920
    leave = second + 5 + 11
    def short(op: int, here: int, to: int) -> bytes:
        return bytes((op, to - here - 2 & 0xFF))
    first = (bytes.fromhex("b80000" "6bd83a" "8e066716" "031e6516" "26807f1c01")  # mov ax,0 / tests: imul bx,ax,3Ah /
             + short(0xEB, at + 19, second + 5) + b"\x90")      # les bx,[1665h] + bx / cmp byte es:[bx+1Ch],1 / jmp
    rest = (bytes.fromhex("b80100") + short(0xEB, second + 3, tests)
            + short(0x77, second + 5, leave) + bytes.fromhex("26837f0600")  # ja leave / cmp word es:[bx+6],0
            + short(0x74, second + 12, leave) + short(0xEB, second + 14, walk)
            + b"\xe9" + struct.pack("<h", out - leave - 3) + b"\x90" * 3)
    now = first + rest
    for number, key in ((2, third), (3, fourth)):
        now += bytes((0xB8, number, 0)) + short(0xEB, key + 3, tests)
        note = held_notes(0x17A0, 0x4C25)[number - 2]  # (held_pointer's and pointer_kept's, HELD_NOTES, where nothing else runs)
        assert at + len(now) == HELD_NOTES[number - 2]
        now = (now + note).ljust((fourth if number == 2 else walk) - at, b"\x90")
    # mov bx,377Eh / mov es,bx / a fight on? / push 1 / mov [4979h],ax / push ax
    now += bytes.fromhex("bb7e37" "8ec3" "26833e190000" "7403" "e92503" "6a01" "a37949" "50" "90")
    assert len(was) == len(now) + 0 and at + len(now) == 0x1B937
    return Patch("dead_lead", at, was, now)


def regen_dead(wake: bool = False) -> Patch:
    """The hit points of CON 20 and up (regen_rate's) go to the living: the routine looked at CON alone, so a rest gave a dead
    companion 8 and left them Dead (both games' fault, issue 2049). Any that one already has, in an older save, go back to 0.
    In: ES:BX the member's record, AX the points. The game's own sum, which worked the record's place out three times, makes
    the room; out: AX the new HP, which the code after it compares with the most."""
    at, after, size, creatures, status, dead = (0x265A4, 0x265F3, 0x31, 0x19C9, 0x14, 7) if wake else (0x228CA, 0x22919, 0x3A, 0x1665, 0x1C, 5)
    place = b"\x8b\xc1\x6b\xc0" + bytes((size,)) + b"\x8b\x1e" + struct.pack("<H", creatures) + b"\x03\xd8"
    was = b"\x26\x8b\x17\x03\xd0" + place + b"\x26\x89\x17" + place + b"\x26\x8b\x07"
    now = bytes((0x26, 0x80, 0x7F, status, dead, 0x75, 12))  # cmp byte es:[bx+status],dead / jne .living
    now += b"\x26\x83\x3f\x00\x7e\x04"  # cmp word es:[bx],0 / jle .next
    now += b"\x26\x83\x27\x00"  # and word es:[bx],0
    now += bytes((0xEB, after - (at + len(now) + 2)))  # .next: jmp the next member
    now += b"\x26\x03\x07\x26\x89\x07"  # .living: add ax,es:[bx] / mov es:[bx],ax
    left = len(was) - len(now) - 2
    return Patch("regen_dead", at, was, now + bytes((0xEB, left)) + b"\x90" * left)


def fallen_no_click() -> Patch:
    """The search for the thing under the pointer (25B52h) passes by what the game keeps in its draw list without drawing it
    (an entry's +5, bit 10h): a companion who died in a fight, marked at its end (59DF4h) till raised (797E5h). The game never
    asked, so clicks meant for whoever stood behind went to the unseen dead (the original game's own fault, the playtest's,
    2026-12-28). With the spell pointer (3) the dead are still found, for Raise Dead. The room comes from the figure's top,
    worked out once instead of twice."""
    at, back = 0x25C12, 0x25C57
    was = bytes.fromhex(
        "268a470d98268b57052bd72bd03b560c7e03e9d700"  # cbw es:[bx+0Dh] / top = es:[bx+5] - di - ax: below the pointer? on
        "268a470d98268b57052bd72bd00356f43b560c7d03e9bf00"  # ... + the height: above it? on
        "833e821f007407833eb81103750a")  # no picture test, or the spell pointer: found (25C4Dh)
    def far(op: int, here: int, to: int) -> bytes:  # (a conditional near jump)
        return bytes((0x0F, op)) + struct.pack("<h", to - here - 4)
    def short(op: int, here: int, to: int) -> bytes:
        return bytes((op, to - here - 2 & 0xFF))
    on, found = 0x25CFE, 0x25C4D
    now = bytes.fromhex("268a470d98268b57052bd72bd03b560c")
    now += far(0x8F, at + len(now), on) + bytes.fromhex("0356f43b560c")  # jg on / add dx,[bp-0Ch] / cmp dx,[bp+0Ch]
    now += far(0x8C, at + len(now), on) + bytes.fromhex("833e821f00")  # jl on
    now += short(0x74, at + len(now), found) + bytes.fromhex("833eb81103")
    now += short(0x74, at + len(now), found) + bytes.fromhex("c45efc26f6470510")  # les bx,[bp-4] / test byte es:[bx+5],10h
    now += far(0x85, at + len(now), on)  # jnz on
    now += short(0xEB, at + len(now), back)
    return Patch("fallen_no_click", at, was, now.ljust(len(was), b"\x90"))


def walk_goes_on(at: int, mode: int) -> Patch:
    """The game's bug: the map's main loop moves the figures' steps on (its tick's argument, 1) only with the walk
    arrow up (the pointer's MODE 1), while in a fight it starts a walk's next step whatever the pointer is. So a
    right-click as a member walked in a fight stopped them in the middle of a step, and a member in a step takes no
    order (a click, Enter, GUARD and END TURN did nothing) until the walk arrow was back (found in the sequel,
    2026-12-27). "cmp word [MODE],1 / jne / mov ax,1 / jmp / xor ax,ax", 14 bytes, made "mov ax,[MODE]": a step under
    way is finished with any pointer but the hourglass (0). Out of a fight no new step starts with the eye or the
    sword up, as before."""
    word = mode.to_bytes(2, "little")
    return Patch("walk_goes_on", at, b"\x83\x3e" + word + bytes.fromhex("017505b80100eb0233c0"),
                 (b"\xa1" + word).ljust(14, b"\x90"))


def guard_not_aiming(guard: int, wait: int, leaves: Tuple[int, int], fight: int, turn: int, mode: int,
                     out: int) -> "Tuple[Patch, Patch]":
    """G (GUARD) and WAIT do nothing while a spell or a power is aimed. The game wrote "Jenna GUARDS" at each press, but the
    aim kept the turn, so it was still hers (the original game's own fault, the playtest's, 2026-12-27).

    GUARD and WAIT, the END MOVE window's two, start alike: a fight on? (FIGHT's segment :19h), a member's TURN (DS)?, each
    with a jump to OUT of its own. Now each jumps to one of the LEAVES before it ("jmp OUT"), and the room asks the
    pointer's MODE (DS; 5 the aim). The turn's word is in AX after it, as the code goes on to take it."""
    es = b"\xb8" + struct.pack("<H", fight) + bytes.fromhex("8ec0" "26833e190000")
    load = b"\xa1" + struct.pack("<H", turn)
    out_word = lambda at: struct.pack("<h", out - at - 2)
    def one(name: str, at: int, leave: int) -> "Patch":
        assert -128 <= leave - (at + 28) < 0
        was = (es + b"\x75\x03\xe9" + out_word(at + 14) + b"\x83\x3e" + struct.pack("<H", turn) + b"\x04\x7c\x03\xe9"
               + out_word(at + 24) + load)
        back = lambda op, end: bytes((op, leave - (at + end) & 0xFF))
        now = (es + back(0x74, 13) + load + b"\x3d\x04\x00" + back(0x7D, 21) + b"\x80\x3e" + struct.pack("<H", mode) + b"\x05"
               + back(0x74, 28)).ljust(len(was), b"\x90")
        return Patch(name, at, was, now)
    return one("guard_not_aiming", guard, leaves[0]), one("wait_not_aiming", wait, leaves[1])


def save_exit_mark(events: int, saved: int, left: int, call: bytes, back: int,
                   store: bytes) -> Tuple["Patch", ...]:
    """The save and load window's EXIT (and Esc, which goes the same way) clearing the mark that EXIT: SAVE GAME?'s
    SAVE leaves for it: quit after the save. The games never cleared it, so a window left without saving kept it,
    and the next save or load, however much later, ended the program.

    EVENTS: the jump of the window's event routine to its answer -1, sent to the one at SAVED ("mov ax,-1 / jmp the
    end", after such a save), which frees the answer's own bytes at the routine's end. LEFT: the end of the EXIT
    button's path, CALL its call (with 0, taken off the stack as AX's 0) and BACK where it jumped after that;
    STORE: the mark = AX or AL."""
    def jump(at: int, to: int) -> bytes:
        return b"\xe9" + struct.pack("<h", to - at - 3)
    return (
        Patch("save_exit_answer", events, jump(events, left + 0x13), jump(events, saved)),
        Patch("save_exit_left", left, bytes.fromhex("3d0100740a6a00") + call + jump(left + 0xC, back),
              bytes.fromhex("48740e"         # dec ax / jz the store below (AX 0)
                            "90906a00") + call
              + bytes.fromhex("58eb02")),    # pop ax (the 0 pushed) / jmp the store
        Patch("save_exit_clear", left + 0xF, bytes.fromhex("33f6eb03beffff"),
              bytes.fromhex("eb03") + store  # (every other answer 0: past the store)
              + bytes.fromhex("33f6")),      # xor si,si, then the routine's "mov ax,si"
    )


# The start of a text the programs show only as the game quits, a picture of the fight's info bar unread ("FATAL:
# Error loading BMP_CmbtInfoBar"): the bigger menu's click is kept over its first word.
MENU_FATAL = b"FA"
MENU_BUTTONS = (10300, 10301, 10302, 10303, 10305, 10306, 10308, 10310, 10311, 10312, 10313, 11304, 11305, 11306)
MENU_WORD = 0x1CF3  # (DS: MENU_FATAL's place; the sequel's ravager.MENU_WORD)


def big_menu(corner: int, frame: int, drawer: int, draws: int, search: int, table: int, ignored: int, leave: int, numbers: int,
             word: int) -> Tuple["Patch", ...]:
    """The bigger game menu (menuwindow.py).

    CORNER: "push dword 2A0037h", where the window opens (55, 42), now menuwindow.CORNER. FRAME: where the window
    is given the routine that draws the game's own frame (DRAWER:DRAWS), now none: the window names its own
    (menuwindow.OUR_FRAME). SEARCH: the click's
    search of the menu's 14 button numbers (TABLE, in the routine's own segment; NUMBERS in the file, where
    menuwindow.COPIES take some of the game's places), whose last instruction jumps to
    IGNORED for any other. The same search takes fewer bytes now, and a number above the table's last
    (menuwindow.CLICKED: the new buttons', 8001h and on) goes in the word DS:WORD and on to LEAVE, where Return
    closes the menu; the last is menuwindow.COPIES' for 11306, above every other number the menu tells. The Loader
    sees the word and opens the screen (DiceLog._menu_click). The word is MENU_FATAL's. The search keeps the shape
    the game's compiler gives one ("mov cx,14 / mov bx,TABLE" together), by which Recompiled finds its 14 answers."""
    from .menuwindow import COPIES, CORNER as opens
    find = b"\xbb" + struct.pack("<H", table)  # mov bx,TABLE
    return (
        Patch("menu_corner", corner, bytes.fromhex("666837002a00"), b"\x66\x68" + struct.pack("<HH", *opens)),
        Patch("menu_frame", frame, b"\x68" + struct.pack("<H", drawer) + b"\x68" + struct.pack("<H", draws),
              b"\xb9" + struct.pack("<H", drawer) + bytes.fromhex("666a00")),  # mov cx,DRAWER / push dword 0
        Patch("menu_click", search,
              bytes.fromhex("8b46088946feb90e00") + find + bytes.fromhex("2e8b073b46fe740883c302e2f3")
              + b"\xe9" + struct.pack("<h", ignored - search - 28),
              bytes.fromhex("8b4608b90e00") + find     # mov ax,[bp+8] / mov cx,14 / mov bx,TABLE
              + bytes.fromhex("2e3b07740e4343e2f7")  # next: cmp ax,cs:[bx] / je past this / inc bx (twice) / loop next
              + bytes.fromhex("72be")                # jb the routine's own jump to IGNORED, 46 bytes back
              + b"\xa3" + struct.pack("<H", word)    # mov [WORD],ax
              + b"\xe9" + struct.pack("<h", leave - search - 26) + bytes.fromhex("9090")),
        *(Patch(f"menu_button_{button}", numbers + 2 * MENU_BUTTONS.index(button), struct.pack("<H", button),
                struct.pack("<H", copy)) for button, copy in COPIES.items()),
    )


def menu_key(at: int, ask: int, menu: int, table: int, tab: int, end: int) -> Tuple["Patch", ...]:
    """Escape opens the game menu, and Tab no longer does (Daaki's ask, 2026-12-25): with nothing open Escape asked
    EXIT: SAVE GAME?, so one press too many was a step from leaving the game.

    AT: the routine Escape, F3, Alt+X and Ctrl+C share on the map and its screens. With a screen up ([bp+1Eh], what
    closes it) Escape closed it and still does; with none it now goes to MENU, the call that opens the menu (Tab's own).
    The other three go to the question (ASK) as before. TABLE: where the keys' table holds Tab's routine, TAB; it is
    END now, the routine's end."""
    near = lambda to, after: struct.pack("<h", to - after)
    return (
        Patch("menu_key_esc", at,
              bytes.fromhex("66837e1e0074") + bytes((ask - at - 7,))    # cmp dword [bp+1Eh],0 / jz ASK
              + bytes.fromhex("817e121b0175") + bytes((ask - at - 14,)) + bytes.fromhex("ff5e1e"),  # Escape? jnz ASK / close
              bytes.fromhex("807e121b75") + bytes((ask - at - 6,))      # cmp byte [bp+12h],1Bh / jnz ASK
              + bytes.fromhex("837e20000f84") + near(menu, at + 14)     # cmp word [bp+20h],0 / jz MENU
              + bytes.fromhex("ff5e1e")),
        Patch("menu_key_tab", table, struct.pack("<H", tab), struct.pack("<H", end)),
    )


def spell_key(at: int, screen: int, end: int) -> "Patch":
    """C opens the spells no more: it is the calendar's key on the map (DSCLOG's MAP_KEYS), and U alone the spells'
    (Daaki, 2026-12-31). AT: C's place, the first, in the table of what the letters do on the map and its screens. It held
    SCREEN, which opens the four screens, and is END now, the routine's end."""
    return Patch("spell_key_c", at, struct.pack("<H", screen), struct.pack("<H", end))


def animation_key(at: int, toggle: int, end: int) -> "Patch":
    """A switches the animations no more (Daaki, 2027-01-01): it walks on the map, and F6 switches them in both games.
    AT: the places of A and a in the table of what the map's keys do. Both held TOGGLE, which F6 leads to too, and are END
    now, the routine's end."""
    return Patch("animation_key_a", at, struct.pack("<2H", toggle, toggle), struct.pack("<2H", end, end))


def menu_map_button(at: int, call: bytes, off: bytes) -> "Patch":
    """The map's own menu button (28 by 16 at 10, 10) taken off the picture as the bigger menu opens: a part of it showed
    between the points of the menu's corner. The menu's opening drew it lit by the CALL at AT, its words the picture (1),
    lit (1) and 0; OFF makes that the same segment's routine that puts the map back where the button was, its words the
    picture (1) and how far the map has moved (0, 0). The map's next drawing brings the button back."""
    return Patch("menu_map_button", at, call, off)


def menu_map(at: int, close: bytes, target: int, answer: int) -> Tuple["Patch", ...]:
    """The bigger menu gone from the picture before the area map opens: the map's frame is smaller, and the menu's
    title and lower edge showed under it.

    The map's click closed the menu and called the map with nothing drawn between. It now goes where Walk's, Look's
    and Attack's end, which closes the menu and draws the view again; that part's jump out comes to a test for the
    map's button (10305), which goes on to the call. AT: the options' jump out, just before the map's part, whose near call
    CLOSE closes the menu. TARGET: the map's word in the click's table of answers, ANSWER what it holds."""
    word = lambda v: struct.pack("<H", v)
    return (
        Patch("menu_map_test", at, bytes.fromhex("e9ab01900e") + close,
              bytes.fromhex("eb0b"           # (the options') jmp the map's part's own jump out
                            "807e08417505")),  # cmp byte [bp+8],41h (10305's) / jne that jump out; else the call
        Patch("menu_map_answer", target, word(answer), word(answer + 0x1D)),
        Patch("menu_map_drawn", at + 0x37, bytes.fromhex("e97401"), bytes.fromhex("e9c8ff")),  # jmp the test
    )


def view_dam_sign(at: int, plus: int, call: bytes) -> Tuple["Patch", ...]:
    """View Character's "DAM: 1.5x1D8+4" put a "+" before any damage bonus, so a penalty read "1D8+-1" (2026-12-27). AT
    its routine's "push 14h" where it adds a "+" (DS:PLUS, by the far routine at offset CALL) to the dice's sides in its
    buffer ([BP-5Eh], 50h bytes) before it adds that to the line. Now the "+" is put at [BP-50h] and the bonus written
    after it ([BP-4Fh]), and the line is given that from the "+" on, or from the bonus's own "-". The far call jumped
    over keeps its segment word: the overlay manager fills it in."""
    return (
        Patch("view_dam_plus", at, bytes.fromhex("6a141e68") + struct.pack("<H", plus) + bytes.fromhex("168d46a2509a") + call,
              bytes.fromhex("c646b02beb0d"  # mov byte [bp-50h],'+' / jmp (the line given the sides)
                            # (called, AX the bonus's text) cmp byte [bp-4Fh],'-' / je / dec ax / ret
                            "807eb12d740148c3")),
        Patch("view_dam_bonus", at + 0x2A, bytes.fromhex("8d46a2"), bytes.fromhex("8d46b1")),
        Patch("view_dam_text", at + 0x4D, bytes.fromhex("8d46a2"), b"\xe8" + struct.pack("<h", 0x06 - 0x50)),
    )


def new_as_okay(offset: int, jump: int, test: bytes = OKAY_TEST) -> "Patch":
    """A test for Okay (TEST then the jump JUMP at OFFSET) that takes New as Okay too: its jump made jbe or ja."""
    return Patch(f"new_okay_{offset:x}", offset, test + bytes((jump,)), test + bytes((OKAY_JUMPS[jump],)))


def ammo_okay(n: int, offset: int, jump: int, site: bytes, test: bytes = OKAY_TEST) -> "Patch":
    """The attack command's Nth test of its target still Okay (TEST, JUMP at OFFSET) made the helper's SITE,
    then New as Okay's jump (AMMO_OKAY, in both helpers)."""
    return Patch(f"ammo_okay_{n}", offset, test + bytes((jump,)), site + bytes((OKAY_JUMPS[jump],)))


# The main hand swings first (both games; Daaki's ask, 2026-12-06). The attack set-up (58019h) asks the
# weapon picker (5900Ah) for one weapon a call: [BP+6] the last weapon taken (-2 at first, -1 none left),
# [BP+8] the creature's item list (10-byte entries: +1 the count in the first, +2 1 for an item, +4 its
# index), [BP+0Ch] the distance, [BP+0Eh] where the count of usable weapons goes. The game took them in
# the list's order, which is the order the items were got, not the hands': Ar'Anda's Obsidian Dagger, in
# her left hand, swung before Shadowseeker in her right, so her backstab (a hidden thief's first swing)
# was the dagger's. MAIN_HAND_FIRST is the picker written again in its own bytes: the same usable weapons
# (an item, in hand by 58FBFh's answer 4Eh, of range 1 at a distance of 1 or less, above 1 farther off)
# and the same count, taken in two passes, the right hand's (slot 3, the weapon hand) first and then the
# rest in the list's order; the weapon after [BP+6] in that order is the answer. The sequel's picker
# (5D73Bh) is the same routine with its own records (main_hand_first's arguments).
MAIN_HAND_FIRST_SL = 0x5900A
ITEM_RECORD = 0x15  # (an item's record: game.ITEM_SIZE)
PICKER_SL = bytes.fromhex(  # (the game's picker, 168 bytes)
    "558bec83ec0256578b7e0ec746feffffc7050000837e06ff7503e9840033f6eb748bc66bc00ac45e0803d826837f0201"
    "75625666ff76080ee87aff83c4063d4e0075518bc66bc00ac45e0803d8268b47046bc015c41e5d1603d8268b470a6bc0"
    "14c41e691603d8268a470a988bd083fa017e06837e0c017f0b83fa017516837e0c017f10ff053b76067e09837efeff75"
    "038976fe46c45e08268a4701983bc67f808b46fe5f5ec9cb")


def main_hand_first(at: int, item_size: int, items: int, slot: int, type_size: int, types: int,
                    range_at: int, in_hand: int, hand_test: int, length: int, unsigned_range: bool = False) -> bytes:
    """The weapon picker at AT (MAIN_HAND_FIRST_SL's notes) written again: the items' records ITEM_SIZE
    bytes from the far pointer at DS:ITEMS, their hand at SLOT; the types' TYPE_SIZE bytes from DS:TYPES,
    their range at RANGE_AT (unsigned in the sequel); IN_HAND the routine answering HAND_TEST for an item
    in hand. NOPs to LENGTH, the routine's own."""
    w = lambda v: struct.pack("<H", v)
    call = struct.pack("<h", in_hand - (at + 0x7F + 3))
    code = (bytes.fromhex("5589e55657")         # push bp / mov bp,sp / push si / push di
            + bytes.fromhex("8b5e0e832700")    # mov bx,[bp+0Eh] / and word [bx],0: the count
            + bytes.fromhex("bfffff")          # mov di,-1: the answer, none yet
            + bytes.fromhex("8a6e07")          # mov ch,[bp+7]: taking at once from -2 (FFh), not after an index
            + bytes.fromhex("b100")            # mov cl,0: the pass (0 the right hand's, 1 the rest)
            + bytes.fromhex("837e06ff7415")    # cmp word [bp+6],-1 / je .done: none left
            + bytes.fromhex("31f6")            # .pass: xor si,si
            + bytes.fromhex("c45e08268a4701")  # .test: les bx,[bp+8] / mov al,es:[bx+1]: the count of entries
            + bytes.fromhex("9839f07f0d")      # cbw / cmp ax,si / jg .next
            + bytes.fromhex("fec180f90272eb")  # inc cl / cmp cl,2 / jb .pass
            + bytes.fromhex("89f85f5e5dcb")    # .done: mov ax,di / pop di / pop si / pop bp / retf
            + bytes.fromhex("6bc60a01c3")      # .next: imul ax,si,0Ah / add bx,ax: the entry
            + bytes.fromhex("26837f02017561")  # cmp word es:[bx+2],1 / jne .skip: an item
            + bytes.fromhex("266b4704") + bytes((item_size,))   # imul ax,es:[bx+4],ITEM_SIZE
            + bytes.fromhex("c41e") + w(items) + bytes.fromhex("01c3")  # les bx,[ITEMS] / add bx,ax
            + bytes.fromhex("26807f") + bytes((slot,)) + bytes.fromhex("03")  # cmp byte es:[bx+SLOT],3
            + bytes.fromhex("b000740140")      # mov al,0 / je .r / inc ax: 0 the right hand, 1 another
            + bytes.fromhex("38c87548")        # .r: cmp al,cl / jne .skip: not this pass's
            + bytes.fromhex("266b470a") + bytes((type_size,))   # imul ax,es:[bx+0Ah],TYPE_SIZE
            + bytes.fromhex("c41e") + w(types) + bytes.fromhex("01c3")  # les bx,[TYPES] / add bx,ax
            + bytes.fromhex("268a47") + bytes((range_at,))      # mov al,es:[bx+RANGE_AT]: the range
            + bytes.fromhex("837e0c017f06")    # cmp word [bp+0Ch],1 / jg .far
            + bytes.fromhex("3c01752feb04")    # cmp al,1 / jne .skip / jmp .ok: range 1 hand to hand
            + bytes.fromhex("3c01") + bytes((0x76 if unsigned_range else 0x7E, 0x29))  # .far: cmp al,1 / jbe|jle .skip
            + bytes.fromhex("515666ff76080ee8") + call  # .ok: push cx / push si / push dword [bp+8] / push cs / call IN_HAND
            + bytes.fromhex("83c40659")        # add sp,6 / pop cx
            + bytes.fromhex("83f8") + bytes((hand_test,)) + bytes.fromhex("7516")  # cmp ax,HAND_TEST / jne .skip
            + bytes.fromhex("8b5e0eff07")      # mov bx,[bp+0Eh] / inc word [bx]: counted
            + bytes.fromhex("08ed7406")        # or ch,ch / jz .notyet
            + bytes.fromhex("89f730edeb07")    # mov di,si / xor ch,ch / jmp .skip: the answer
            + bytes.fromhex("3b76067502fecd")  # .notyet: cmp si,[bp+6] / jne .skip / dec ch: take the next
            + bytes.fromhex("46e976ff"))       # .skip: inc si / jmp .test
    assert len(code) == 0xA5 <= length
    return code + b"\x90" * (length - len(code))


# A new character's XP: the least its 3rd level needs (two or three classes: 2nd, or 3rd where the XP reach it), from
# the game's own table (340h:27Ch; class rows 1-8 of 20 words, 2nd level first, in hundreds). That is not AD&D's for the
# gladiator, the ranger and the thief (4,000 for 4,500; 2,200 for 2,250), and hundreds can't hold 2,250. The level up
# and View Character take AD&D's from DSCLOG (XP_NEED), so only creation reads these two words of a row.
XP_TABLE, XP_ROW, STARTING_XP_UNIT = 0x3E5A6, 40, 50
STARTING_XP_READS = (0x64608, 0x64634, 0x64658, 0x646A6, 0x646C7, 0x646F2, 0x64716, 0x64744,
                     0x64768, 0x6478C, 0x647E5, 0x64806, 0x64831, 0x64852, 0x6487D, 0x6489E)
STARTING_XP = ((15, 30), (20, 40), (20, 40), (20, 40), (25, 50), (22, 44), (22, 45), (12, 25))


def starting_xp() -> Tuple[Patch, ...]:
    """AD&D's XP for 2nd and 3rd level (tables.XP) in the table, in fifties, and creation's reads of them."""
    from . import tables
    words = tuple(Patch(f"xp_start_{row}", XP_TABLE + n * XP_ROW, struct.pack("<2H", *old),
                        struct.pack("<2H", *(xp // STARTING_XP_UNIT for xp in tables.XP[row][1:3])))
                  for n, (row, old) in enumerate(zip(tables.ROWS, STARTING_XP)))
    reads = tuple(Patch(f"xp_start_read_{n}", at, bytes.fromhex("666bc064"), bytes((0x66, 0x6B, 0xC0, STARTING_XP_UNIT)))
                  for n, at in enumerate(STARTING_XP_READS))
    return words + reads


# A bar's length in pixels (cx: the number x 164 / the most / 2, the same bytes in both games' programs: the number
# [bp+10h], the most [bp+0Eh]) as the game has it, and with none for a number below 0, which it read as past 65,000
BAR_LENGTH = bytes.fromhex("8b4e10" "69c9a400" "837e0e00" "7409" "8bc1" "33d2" "f7760e" "8bc8"
                           "bb0200" "8bc1" "33d2" "f7f3" "8bc8")
BAR_LENGTH_SIGNED = bytes.fromhex("8b4e10"      # mov cx,[bp+10h]
                                  "0bc9" "7d02" "33c9"  # or cx,cx / jge / xor cx,cx: none below 0
                                  "6bc952"      # imul cx,cx,82
                                  "8bc1"        # mov ax,cx
                                  "837e0e00" "7405"     # cmp word [bp+0Eh],0 / je
                                  "33d2" "f7760e"       # xor dx,dx / div word [bp+0Eh]
                                  "8bc8") + b"\x90" * 6  # mov cx,ax

# The games' copy of a file onto another (the sequel's 3A640h, SL's 35E2Ah: a save made of DARKRUN.GFF, and DARKRUN.GFF
# of a save) opened, and so emptied, the target even when the source hadn't opened. The source's handle in SI, a -1 goes
# past the target's opening, DI still -1; the way out takes SP from BP, over what the skipped call leaves on the stack
COPY_OPENS = bytes.fromhex("83c406" "8bf0" "b8023050" "16" "8d86d6fe" "50")
COPY_OPENS_SOURCE_FIRST = bytes.fromhex("8bf0" "40" "7414" "90" "680230" "16" "8d86d6fe" "50")
COPY_OUT = bytes.fromhex("5f5e8be55dcb" "5f5e8be5")  # (the second never reached; its last byte is the next segment's)
COPY_OUT_FROM_BP = bytes.fromhex("8da6d2fe" "5f5e8be55dcb")


def disk_checks(low: int, very_low: int, show: bytes, out: int) -> Tuple[bytes, bytes]:
    """The start of the games' save (SL's 6917Dh, the sequel's 70C4Dh), and what the mod makes of it. The game asked DOS for the
    room on the disk, showed "Disk Space Low !!!" (DS:LOW) or "Very Low" (DS:VERY_LOW) under 2.7 or 1.3 MB, and saved all the
    same. The working file, DARKRUN.GFF, was cut short by a disk that was full, and the next save ended the game. DOSBox tells
    DOS of 262 MB, whatever there is, so the game never knew either.
    Now it shows the one text and doesn't save (its answer: failed, as at OUT), before a file is opened: with DOS's room low, or
    with the Loader's words in that text's place (quicksave.QuickSave._room_told), whose first letter isn't its "D". SHOW is the box's
    far call, whose segment DSUN.EXE writes as it loads the overlay: both calls' stay where they were, the first one's
    jumped over."""
    word = lambda at: at.to_bytes(2, "little")
    room, need = b"\x66\x3b\x46\xf2", b"\x66\x3b\x46\xee"  # cmp eax,[bp-0Eh] (the room), cmp eax,[bp-12h] (one save's)
    before = (b"\x66\xd1\xe0" + room + b"\x76\x0c\x1e\x68" + word(low) + show + b"\x83\xc4\x04\x66\x8b\x46\xf2" + need
              + b"\x73\x0c\x1e\x68" + word(very_low) + show + b"\x83\xc4\x04")
    after = (b"\x80\x3e" + word(low) + b"D"         # cmp byte [LOW],"D"
             + b"\x75\x18"                           # jne box
             + b"\x66\xd1\xe0" + b"\xeb\x06"        # shl eax,1 (twice a save's room) / jmp past the first call
             + b"\x90\x90\x90" + show[2:]           # (the first call's segment word, as it was)
             + room + b"\x76\x13" + b"\xeb\x05"      # cmp eax,[bp-0Eh] / jbe save / jmp box
             + b"\x59\x59" + b"\xeb" + bytes([out - 30]) + b"\x90"  # done: pop cx / pop cx / jmp out
             + b"\x1e\x68" + word(low) + show        # box: push ds / push LOW / call show
             + b"\xeb\xf0" + b"\x90")               # jmp done
    assert len(before) == len(after) == 43
    return before, after


PATCHES = (
    # rand(): mov cx,[seed+2] / mov bx,... (the second instruction's first byte)
    Patch("rand", 0x5C22, bytes.fromhex("8b0e24418b"), _interrupt(VEC_RAND, 5)),
    # saving throw: mov al,[bp-2] / cmp al,[bp-1]
    Patch("save", 0x79BB7, bytes.fromhex("8a46fe3a46ff"), _interrupt(VEC_SAVE, 6)),
    # Native inventory working squares and worn positions.
    Patch("light_empty_frame", 0x6DC54, bytes.fromhex("83fe11"), _site(LIGHT_SITE + 11, 3)),
    Patch("light_hover_name", 0x6CF6E, bytes.fromhex("1e68451890"), _site(LIGHT_SITE + 10, 3) + b"\x06\x50"),
    *light_hover_jumps(0x6CF6E),
    Patch("light_bind", 0x6C36D, bytes.fromhex("81fee92b"), _site(LIGHT_SITE + 3, 4)),
    Patch("light_hover_next", 0x6DDA4, bytes.fromhex("83fe1e"), _site(LIGHT_SITE + 2, 3)),
    Patch("light_hover_clear_next", 0x6DE38, bytes.fromhex("83fe1e"), _site(LIGHT_SITE + 2, 3)),
    Patch("light_drag_own", 0x6E4D7, bytes.fromhex("83ff1e"), _site(LIGHT_SITE + 1, 3)),
    Patch("light_accept", 0x6F14A, bytes.fromhex("837e0812"), _site(LIGHT_SITE + 4, 4)),
    Patch("light_class", 0x6F15B, bytes.fromhex("268a87fcff"), _site(LIGHT_SITE + 5, 5)),
    Patch("light_owner_list", 0x6EBBA, bytes.fromhex("83fe12"), _site(LIGHT_SITE + 6, 3)),
    Patch("light_owner_check", 0x6EC13, bytes.fromhex("83fe24"), _site(LIGHT_SITE + 7, 3)),
    Patch("light_wear_effect", 0x6EB70, bytes.fromhex("83fe12"), _site(LIGHT_SITE + 8, 3)),
    Patch("light_remove_effect", 0x6ECA3, bytes.fromhex("83fe12"), _site(LIGHT_SITE + 8, 3)),
    Patch("light_swap_effect", 0x6ED27, bytes.fromhex("83ff12"), _site(LIGHT_SITE + 9, 3)),
    Patch("light_map_size", 0x6C30A, bytes.fromhex("666a60"), bytes.fromhex("666a78")),
    Patch("light_clear", 0x6D824, bytes.fromhex("f3abb90600"), _site(LIGHT_SITE, 5)),
    Patch("light_load", 0x6D8C9, bytes.fromhex("83ff1e"), _site(LIGHT_SITE + 1, 3)),
    Patch("light_draw", 0x6DE9C, bytes.fromhex("83ff1e"), _site(LIGHT_SITE + 1, 3)),
    Patch("light_draw_next", 0x6D5E6, bytes.fromhex("83fe1e"), _site(LIGHT_SITE + 2, 3)),
    # AC: mov ax,[bp-6] / add ax,si
    Patch("ac", 0x58FB6, bytes.fromhex("8b46fa03c6"), _interrupt(VEC_AC, 5)),
    # the dialogue window's input routine (kind, far pointer, word): push bp / mov bp,sp
    Patch("text", 0x7CE83, bytes.fromhex("558bec"), _interrupt(VEC_TEXT, 3)),
    # the message box routine (far pointer to the message): push bp / mov bp,sp
    Patch("message", 0x5536E, bytes.fromhex("558bec"), _interrupt(VEC_MSG, 3)),
    # the inventory screen's right-hand panel, just after its weapon lines: add sp,0Eh
    # (DSCLOG then adds THAC0, the saves and thief skills, in the game's own lettering)
    Patch("inventory", 0x6F6BF, bytes.fromhex("83c40e"), _interrupt(VEC_CHAR, 3)),
    # the USE (cast spells) screen, after it labels its LEVEL button: add sp,0Ch
    # (DSCLOG then draws the character's spell slots under the spells)
    Patch("use", 0x70FBB, bytes.fromhex("83c40c"), _interrupt(VEC_USE, 3)),
    # the View Character screen's upper panel, once drawn: push dword 000B0140h
    # (DSCLOG then adds THAC0 and the saves under the item icons, and does the push)
    Patch("view", 0x8A471, bytes.fromhex("666840010b00"), _interrupt(VEC_VIEW, 6)),
    # the end of the routine that brings a window to the front and redraws it: xor ax,ax /
    # pop si (for the USE screen's window, DSCLOG draws the spell slots again)
    Patch("window", 0x2BBA9, bytes.fromhex("33c05e"), _interrupt(VEC_WIN, 3)),
    # ... and the same routine's failure exit (2B8FCh, "mov ax,-1 / jmp 2BBABh", a null window) jumped
    # to that "pop si", the patch's third byte: its NOP ran, then "leave / retf" without the pop (SI
    # not yet changed there, so no harm seen, but a jump into a patch). Sent instead to the same
    # "pop si / leave / retf" at 2B8B7h, the routine before's end (window_fail; Wake of the Ravager's
    # port mends the same jump the same way). The other near jumps into a patch's middle: "path"'s
    # "jnz 60D6Eh" (60D82h), in the code that patch's own jump now steps over
    Patch("window_fail", 0x2B8FC, bytes.fromhex("e9ac02"), bytes.fromhex("e9b8ff")),
    # the Look box (a creature in a fight), once its first status rows are drawn: mov si,ax /
    # xor di,di (DSCLOG then adds the monster's defences in the rows left, and does the moves)
    Patch("look", 0x5FCDA, bytes.fromhex("8bf033ff"), _interrupt(VEC_LOOK, 4)),
    # the end of the routine that closes the Look box: mov word [0844h],270Fh (DSCLOG does it,
    # then shows the monster's whole description in the dialogue window)
    Patch("unlook", 0x5F2AA, bytes.fromhex("c70644080f27"), _interrupt(VEC_UNLOOK, 6)),
    # the AC function, as it reads a worn item's type flags: mov al,es:[bx+0Fh] / cbw (DSCLOG
    # does it, marking rings as counting for AC, so a ring's plus betters AC)
    Patch("ring_ac", 0x58EBD, bytes.fromhex("268a470f98"), _interrupt(VEC_RING_AC, 5)),
    # the start of the saving throw's modifiers: xor si,si (DSCLOG starts SI, their sum, at
    # the plus of the rings the one saving wears)
    Patch("ring_save", 0x79D47, bytes.fromhex("33f6"), _interrupt(VEC_RING_SAVE, 2)),
    # the AC function's gladiator test: test word es:[bx+12h],40h (DSCLOG answers it for a
    # gladiator who wears armour only: armour optimisation needs armour)
    Patch("gladiator_armour", 0x58F86, bytes.fromhex("26f747124000"), _interrupt(VEC_WORN, 6)),
    # the ability routine, as it reads a listed item's ability byte: mov al,es:[bx+0Fh] (DSCLOG
    # gives it only for an item worn, so one in the pack raises no score)
    Patch("ability_worn", 0x7B8AB, bytes.fromhex("268a470f"), _interrupt(VEC_WORN, 4)),
    # Psionic Blast (the effect routine's case 169), once a target that failed its save is down to
    # a fifth of its most hit points: or byte [si],1 (DSCLOG does it, and keeps a party member's
    # loss for the Loader to give back as the fight ends: psiblast.py)
    Patch("psionic_blast", 0x79707, bytes.fromhex("800c01"), _interrupt(VEC_WORN, 3)),
    # ... and the damage routine's death test (612E:194Bh: hit points + 10 against the damage):
    # cmp ax,dx (DSCLOG does it, and a party member with Psionic Blast's hit points still to come
    # back is knocked out, not killed: the jg after it kept)
    Patch("blast_knockout", 0x5860B, bytes.fromhex("3bc2"), _interrupt(VEC_WORN, 2)),
    # ... and where the game makes a Dead Body for a creature that dies carrying something:
    # push 0FFFF044Dh, object 1101 (DSCLOG answers with the body's object in AX, the champions'
    # Tohr-kreen's own for that champion: champions.py), then push 0FFFFh, push ax
    Patch("champion_body", 0x59412, bytes.fromhex("66684d04ffff"), _interrupt(VEC_WORN, 2) + bytes.fromhex("6aff5090")),
    # ... and the routine that clears the Dead Bodies (object 1101) off the map as the party leaves an
    # area, before the area is kept (DSUN.EXE 69DA2h, from the area change at 694B2h: each thing of
    # object -1101 among the first 320 whose +0 & 7 is below 6 deleted, so bodies never outlive a
    # visit): rewritten in its own bytes to go round four times, for -1101, for a dead
    # thri-kreen's (-2666, champions.BODY: kept for good before, the arena's from every bout of a
    # visit lying there at the next one, the user's find, 2026-12-04). The object is a local
    # ([BP-4]: 464 at the start, 1565 taken off before each round: -1101, -2666, a broken golem's
    # -4231, champions.RUBBLE, and a braxat's -5796, champions.BRAXAT_BODY; the high byte E9h ends it), the finder's index ([BP-2]) set to 0 for each round; the far calls' bytes (the
    # delete at 69DD0h, the finder at 69DDFh) stay where they are, between the three patches.
    Patch("bodies_cleared", 0x69DA2,
          bytes.fromhex("558bec83ec02c746fe0000eb298bdac1e3058a879466b4002507003d06007d16666a006a018bdac1e305ffb79566"),
          bytes.fromhex("5589e55068d001807efde9743f8146fce3f98366fe00eb1e6bd8208a87946624473c067d11666a006a01ffb79566")),
    Patch("bodies_search", 0x69DD5, bytes.fromhex("83c40868b3fb8d46fe50"), bytes.fromhex("83c408ff76fc8d46fe50")),
    Patch("bodies_round", 0x69DE4, bytes.fromhex("83c4048bd03d0f2775c1c9cb"), bytes.fromhex("83c4043d0f2775ceebbbc9cb")),
    # ... but not a body the party has put something in (Daaki's pick, 2026-12-27: what was left in one was gone when the
    # party came back). The routine that puts what is held into the open container (5BEC9h; the container's map thing
    # DS:05E6h) marks it: 40h in the first byte of its map record, which neither game reads or sets, and which a save and
    # an area keep with the rest of that byte. The clearing above skips a thing so marked ("and al,47h"). The routine is
    # shorter by one search written with LOOP and the item's number kept in SI; the far calls and the words the overlay
    # manager fills in stay where they are.
    Patch("body_used", 0x5BF17,
          bytes.fromhex("8bc833d23bd17d178bda6bdb0ab880038ec02683bf4200017405423bd17ce98bda6bdb0ab880038ec0268b87"
                      "44008946fcff76fe5666ff364e496aff526880036840009aec20a00083c4100bc0741b8b46fc6bc015c41e5d"
                      "1603d88a4606fec026884711c706a017ffff5ec9cb"),
          bytes.fromhex("999131dbeb07808f946640eb5db880038ec0e30d26837f4201740683c30a42e2f3eb0490b880036a4f56268b"
                      "774466ff364e496aff52909090909090906880036840009aec20a00083c41009c0741b6bf615c41e5d168a46"
                      "064026884011830ea017ff6b1ee60520eb9c5ec9cb")),
    # the routine that lists a creature's weapons (the inventory screen, the Look box), straight
    # after drawing one: add sp,10h (DSCLOG does it, then adds that weapon's THAC0)
    Patch("weapon", 0x7276E, bytes.fromhex("83c410"), _interrupt(VEC_WEAPON, 3)),
    # where a creature's turn in a fight starts: mov es:[bx+22Bh],ax, its movement for the turn
    # (DSCLOG does it, adding 1 move for boots when the Loader's rule is on)
    Patch("move", 0x57566, bytes.fromhex("2689872b02"), _interrupt(VEC_MOVE, 5)),
    # the routine that uses the item on the pointer on what's under it on the map, once it has
    # found that: cmp si,-1 / jne +3 (DSCLOG has the Loader see to its thieving tools there)
    Patch("use_item", 0x73615, bytes.fromhex("83feff7503"), _interrupt(VEC_USE_ITEM, 5)),
    # the to-hit adjustment for two weapons ready, once it has the DEX's initiative adjustment:
    # neg ax / mov dx,ax / or dx,dx / jge +2 / xor dx,dx (DSCLOG does it, or AD&D's penalties
    # by hand when the Loader's rule is on)
    Patch("two_weapons", 0x59634, bytes.fromhex("f7d88bd00bd27d0233d2"), _interrupt(VEC_TWO, 10)),
    Patch("ranger_two", 0x5961F, bytes.fromhex("26f747120002"), bytes((0xCD, VEC_CR_SPELLS, RG_TWO, 0x90, 0x90, 0x90))),
    # the saving throw, doubling its d20 against fire, cold and electricity: shl al,1 (DSCLOG
    # does it, unless the Loader's rule is on)
    Patch("double", 0x79B74, bytes.fromhex("d0e0"), _interrupt(VEC_DOUBLE, 2)),
    # Cat's Grace (the Loader's rule, in Flaming Sphere's place): the spells with handlers of
    # their own, picking one by the spell's number: mov ax,[bp+0Eh] / mov [bp-1Ah],ax (DSCLOG
    # sends Cat's Grace to Strength's) ...
    Patch("grace_cast", 0x791F3, bytes.fromhex("8b460e8946e6"), _interrupt(VEC_GRACE_CAST, 6)),
    # ... Strength's handler choosing its effect, 43h (Adrenalin Control's 42h): cmp/jne/mov/
    # jmp/mov (DSCLOG gives Cat's Grace its own) ...
    Patch("grace_effect", 0x79470, bytes.fromhex("817e0e94007507c746ec4200eb05c746ec4300"),
          _interrupt(VEC_GRACE_EFFECT, 19)),
    # ... and the routine working out a creature's abilities, at each of its effects:
    # mov [bp-0Ah],ax / mov cx,7 (DSCLOG adds Cat's Grace's amount to DEX)
    Patch("grace_ability", 0x7B7D7, bytes.fromhex("8946f6b90700"), _interrupt(VEC_GRACE_ABILITY, 6)),
    # The new spells (DSCLOG's NEW SPELLS): the routine giving a spell's known byte (500:48h): its
    # "cmp si,4" (a new spell's is DSCLOG's, from the sheet) ...
    Patch("ns_known", 0x5DD04, bytes.fromhex("83fe04"), _site(NS_KNOWN, 3)),
    # ... the routine teaching one (500:43h), marking it: and byte es:[bx],0F0h / or byte es:[bx],1
    # (DSCLOG puts a new spell's in the sheet) ...
    Patch("ns_learn", 0x5E3F7, bytes.fromhex("268027f026800f01"), _site(NS_LEARN, 8)),
    # ... the routine giving a spell's name (500:61h): cmp ax,8Ah (DSCLOG's for a new one) ...
    Patch("ns_name", 0x5E560, bytes.fromhex("3d8a00"), _site(NS_NAME, 3)),
    # ... a natural attack's dice, before the game's effects for the first: or dx,dx / jne (Erdlu
    # Claw's 1d6+1 for each where it is better) ...
    Patch("ns_claw", 0x7B70A, bytes.fromhex("0bd27547"), _site(NS_CLAW, 4)),
    # ... an attack's to-hit adjustments from effects, the target's Blur: test byte [bp-8],80h
    # (Fogbolt's) ...
    Patch("ns_hit", 0x7C430, bytes.fromhex("f646f880"), _site(NS_HIT, 4)),
    # ... a melee hit's magic, as the hit's damage kinds get it: cmp word [bp-0Ch],0 (Erdlu Claw's
    # +1 to hit and +1 weapon for a natural attack) ...
    Patch("ns_fist", 0x58226, bytes.fromhex("837ef400"), _site(NS_FIST, 4)),
    # ... the d100 an image takes a spell on: cmp ax,4Bh (75; Reflected Image's one 50; only a
    # foe's, caster and target on opposite sides) ...
    Patch("ns_image", 0x7A5CD, bytes.fromhex("3d4b00"), _site(NS_IMAGE, 3)),
    # ... an attack's hit, before its damage: cmp word [bp+1Ah],0 (an image may take it instead,
    # the game's Mirror Images having stopped none) ...
    Patch("ns_blow", 0x58A00, bytes.fromhex("837e1a00"), _site(NS_BLOW, 4)),
    # ... an effect's entry, by its number times 6: Reflected Image's for its Mirror Images ...
    Patch("ns_entry_name", 0x7ED37, bytes.fromhex("6bc006"), _site(NS_ENTRY_EF, 3)),
    Patch("ns_entry_icon", 0x7EEC9, bytes.fromhex("6bc006"), _site(NS_ENTRY_EF, 3)),
    Patch("ns_entry_draw", 0x7EF34, bytes.fromhex("6bc006"), _site(NS_ENTRY_EF, 3)),
    Patch("ns_entry_look", 0x5FD1C, bytes.fromhex("6bdb06"), _site(NS_ENTRY_LOOK, 3)),
    Patch("ns_entry_status", 0x71DF5, bytes.fromhex("6bdb06"), _site(NS_ENTRY_STATUS, 3)),
    # ... the shop's "push word [179Eh]" before freeing an item sold (a magical one kept: buyback.py) ...
    Patch("sell_keep", 0x83D9E, bytes.fromhex("ff369e17"), _site(SELL_KEEP, 4)),
    # ... and the price the shop pays (mov si,es:[bx+6]: half, with the CHA prices rule) ...
    Patch("sell_price", 0x83CCA, bytes.fromhex("268b7706"), _site(SELL_PRICE, 4)),
    # ... and the count it reads for the offer and the payment (mov ax,es:[bx+2]: a stack's offer its total) ...
    Patch("sell_count", 0x83CE8, bytes.fromhex("268b4702"), _site(SELL_COUNT, 4)),
    # ... the compares that tell a wizard's or priest's spell from the rest ...
    *(Patch(f"ns_cmp_{offset:x}", offset, bytes.fromhex(code), _site(NS_CMP + k, len(code) // 2))
      for k, (offset, code) in enumerate(NS_CMP_SITES)),
    # ... and the lists' ends
    *(Patch(f"ns_list_{offset:x}", offset, bytes.fromhex("81fe8a00"), bytes((0x81, 0xFE, NS_END, 0x00)))
      for offset in NS_LIST_ENDS),
    # Bugs of the game's spells, fixed whatever the rules (DEVELOPMENT-CONTENT.md's "The game's spells"):
    # Armor used a charge where any spell or blow landed on its wearer (7A557h, "je" past it
    # unless the target has Armor, 2), as well as where damage is taken (79A3Eh): the jump
    # always taken, so a damaging hit uses one charge and a friend's spell none ...
    Patch("armor_charge", 0x7A557, bytes.fromhex("740b"), bytes.fromhex("eb0b")),
    # ... a psionicist ending a maintained power removed each of its effects by the psionicist
    # and the effect's handle (5CEBDh), not by the creature it is on (Share Strength's on the
    # one it was shared with: another effect of the psionicist's went): pushed as the record's
    # owner and handle (ES:BX still the record), the slot looked at again after a removal (the
    # records move down), and only slots below the live count (DS:1E24h) looked at, not 192
    # (the body skipped past it, where the loop's top had already set ES:BX); the "mov ax,390h"
    # and the far call left where they were (their segments are fixed up) ...
    Patch("power_end_live", 0x5CF00, bytes.fromhex("8bde6bdb0a"), bytes.fromhex("3b36241e90")),
    Patch("power_end_skip", 0x5CF08, bytes.fromhex("8ec0"), bytes.fromhex("7d20")),
    Patch("power_end_handle", 0x5CF11, bytes.fromhex("8bde6bdb0a"), bytes.fromhex("26ffb70d01")),
    Patch("power_end_owner", 0x5CF19, bytes.fromhex("8ec0268a870d015057"),
          bytes.fromhex("26ffb70601") + b"\x90" * 4),
    Patch("power_end_again", 0x5CF27, bytes.fromhex("83c404"), bytes.fromhex("59594e")),
    Patch("power_end_count", 0x5CF2B, bytes.fromhex("81fec0007cbb"), bytes.fromhex("3b36241e7cbb")),
    # ... the preserver's Dispel Magic (spell 26) put "No spell use" (effect 50, which Dispel
    # Magic itself never ends) on all it caught, the cleric's none: its record's effect 0 ...
    Patch("dispel_effect", 0x422C9, bytes((50,)), bytes((0,))),
    # ... Cause Serious and Critical Wounds' damage was 2d9 and 3d9 (the Cure spells' 2d8+1 and
    # 3d8+3 as AD&D has them): their records' dice (+1Ch: steps' dice << 5 | the flat bonus a
    # step; +1Dh: base dice << 3 | caster levels a step; +1Eh: level adjustment << 4 | sides)
    # made 2d8 and 3d8, one step of +1 and +3 (a step for each 7 caster levels, the level
    # counted up to 10: always one) ...
    Patch("cause_serious", 0x42DAC, bytes.fromhex("001109"), bytes.fromhex("011708")),
    Patch("cause_critical", 0x42F8C, bytes.fromhex("001909"), bytes.fromhex("031f08")),
    # ... and Hold Undead held anything: where the game has just asked whether the target is
    # undead (7BE20h, AL), "or al,al / je +22h" (DSCLOG's NS_HOLD: Hold Undead on a living
    # target goes to the immunity's return, 7A1F0h)
    Patch("hold_undead", 0x7A333, bytes.fromhex("0ac07422"), _site(NS_HOLD, 4)),
    # ... and more of the game's own slips (DEVELOPMENT-CONTENT.md's "The game's spells"): Absorb Disease
    # (power 147) went on into Strength's handler (79470h), so the psionicist took the disease and
    # 1d6 STR too, and with no disease to take, the STR alone: both ways now jump to the end of
    # Strength's handler, its "or byte [si],2 / or byte [bp-15h],1 / jmp" (794ACh), past the effect
    Patch("absorb_no_strength", 0x79446, bytes.fromhex("7428"), bytes.fromhex("7464")),
    Patch("absorb_end", 0x7946D, bytes.fromhex("800c02"), bytes.fromhex("eb3d90")),
    # ... Bless and Aid leave out those of the caster's side with an enemy within 28 sixteenths, but
    # the routine (7B03Dh) measured from (x, x) of where each stands: its first push the y (+669Fh)
    Patch("bless_from_cell", 0x7B086, bytes((0x9D,)), bytes((0x9F,))),
    # Part of a pile laid down by a script (2Fh, 6A894h): the item's field (52h, how many) and the number the wrong way
    # round in both calls that set them (6A981h the ones on the ground, 6A9B3h the ones left), as the sequel's
    # pile_laid. Of Pehtucl's guavas (their number is a spell's) four asked for made field 4, the type, 52h
    Patch("pile_laid", 0x6A981, bytes.fromhex("666a52" "ff760c" "56"), bytes.fromhex("66ff760c" "6a52" "56")),
    Patch("pile_left", 0x6A9B3, bytes.fromhex("666a52" "8b460e" "2b460c" "50" "ff367853"), bytes.fromhex("8b460e" "2b460c" "6650" "6a52" "ff367853")),
    # ... the fire elementals' resistance classes (the monster kinds' table, 3E45h:00A8h + the
    # kind) were the wrong way round: the fire elemental (kind 32) hurt by +1 weapons (class 14) and
    # the lesser one (33) only by +2 and by fire (13). The fire elemental now class 15, which the
    # game has and no kind used (+2 weapons, nothing from fire), and the lesser one 14 (+1, nothing
    # from fire), as the clue book has them ...
    Patch("fire_elemental", 0x43918, bytes((14, 13)), bytes((15, 14))),
    # ... and Cloak of Bravery's +4 against fear (the save routine's 80F5:25A0h, Brave on the
    # target) asks for a flag no spell had (100h of a record's +11h word): set on the spells that
    # make one Afraid (effect 17): Scare, Fear, Cause Fear, Insect Plague
    *(Patch(f"brave_fear_{spell}", 0x42222 + (spell - 21) * 0x20, bytes((0x40,)), bytes((0x41,)))
      for spell in (21, 43, 78, 132)),
    # ... Negative Plane Protection saved as against Vampiric Touch, which allows none, so it never
    # stopped anything: "add sp,4 / push 6 / push 27h" (DSCLOG's NS_NPP: a save allowed) ...
    Patch("npp_save", 0x7A7E9, bytes.fromhex("83c4046a066a27"), _site(NS_NPP, 7)),
    # ... a thief skill for the whole party (801BDh: a trap's find/remove traps, GPL 28's hear
    # noise) was to go to the member with the best chance, but kept the lower, unsigned, of a best
    # that starts at 0: none was ever lower, so the first member rolled. "jna" made "jge": the
    # highest chance above 0 (one who can't, or isn't standing, has 0: the first then, as before)
    Patch("party_best", 0x80201, bytes.fromhex("7605"), bytes.fromhex("7d05")),
    # ... a free attack (the walk's loop over the combatants, 200B5h: an enemy beside a mover that
    # walks away strikes it) then asks whether the striker has actions left, to take its free
    # attack away, and whether the mover may walk on, by the routine that takes a handle (41BE:8Eh,
    # 590B2h: the catalog's kind and index, then the round's actions), but passed the combat
    # records' indices ([bp-0Ch], [bp-0Eh]): another creature's actions wherever the two differ.
    # "push word [bp-0Ch]" and "[bp-0Eh]" made "push di" and "push si", the handles (the leads:
    # Shattered Lands Enhanced's kept bugs, 2026-11-29; read here in DSUN.EXE)
    Patch("free_attack_striker", 0x20178, bytes.fromhex("ff76f4"), bytes.fromhex("579090")),
    Patch("free_attack_mover", 0x20193, bytes.fromhex("ff76f2"), bytes.fromhex("569090")),
    walk_goes_on(0x1CBC4, 0x11B8),  # a walk's step stopped half way while another pointer was up
    # attacks of opportunity (DSCLOG's ATTACKS OF OPPORTUNITY): that free attack made the rule's. The walk
    # loop's tests of a slot (the may-react byte and on; 1AD04h, past "mov ax,3931h", whose word DOS
    # relocates), the blow's end (1AD81h: the striker's turn put back) and the byte no longer cleared
    # after it (1AD88h), a creature's turn's start filling its byte with its blows (5778Bh), and the
    # turn end on Guard (591FEh: the END MOVE menu's GUARD, 1DC15h, and the computer's turn with its attack
    # kept, 57F28h) marking the byte's top bit (AOO_GUARD) where it set the byte 1: a member on Guard strikes
    # the first enemy that steps beside it, as in the game, beside the rule's blows
    Patch("aoo_test", 0x20104, bytes.fromhex("8b5ef48ec02680bf3102007503e9cc00"), _site(AOO_TEST_SITE, 16)),
    Patch("aoo_post", 0x20181, bytes.fromhex("0bc0750e"), _site(AOO_POST_SITE, 4)),
    Patch("aoo_kept", 0x20188, bytes.fromhex("8b5ef48ec026c687310200"), b"\x90" * 11),
    Patch("aoo_round", 0x5778B, bytes.fromhex("26c687310200"), _site(AOO_ROUND_SITE, 6)),
    Patch("aoo_swing", 0x58C14, bytes.fromhex("3b46f8"), _site(AOO_SWING_SITE, 3)),
    Patch("aoo_shot", 0x1E03A, bytes.fromhex("26f787d5010200"), _site(AOO_SHOT_SITE, 7)),
    Patch("aoo_guard_mark", 0x591FE, bytes.fromhex("26c684310201"), bytes.fromhex("26808c310280")),
    # ... a creature ordered to go to another (its order not a square, 2081Dh) measured how far it
    # had to go to the square (Y, Y) of where the other stood: both words read from +669Fh (the Y),
    # so a creature away from the party skipped its turn's walk (over 18h squares, 20860h) or went on
    # by the wrong distance. The second read made +669Dh, the X
    Patch("order_target_x", 0x20846, bytes((0x9F,)), bytes((0x9D,))),
    # ... the six recent spells' panel (55F4Fh) dimmed a psionic power by asking whether it may be
    # used (4F8h:2Ah) of the power plus its icon's offset (BB8h - 8Ah), not the power: "sub ax,8Ah"
    # made "sub ax,0BB8h", the icon's offset taken back off (the sequel asks before adding it)
    Patch("recent_psionic", 0x560BE, bytes.fromhex("8a00"), bytes.fromhex("b80b")),
    # ... a halfling's +1 with a sling (the to-hit modifiers, 7C3E9h: race 6, AD&D's rule) was never given.
    # Its test asked for a distance over 1Ch, past any attack (over 18h squares ends the turn, 57A6Dh); it
    # looked for the weapon from index -1, which the finder (5900Ah) takes as "none" (every other caller
    # passes -2, "from the first"); and its thrown test was "test 0FFFFh", any weapon at all. A distance
    # over 1 (a shot, as the ranged test below it), and the weapon of this attack, not the first the finder
    # meets: the attack set-up's (58019h, the routine's one caller with a weapons list; the helpers' own
    # calls for a spell pass none and leave before this) frame is the caller's ([bp+0]), its weapon's
    # index at -18h (below 0: none) and item type at -4. The type is read only with a weapon found: with
    # none it is a leftover (DEVELOPMENT-INTERNALS.md, the game's bugs left alone), and the staff sling is
    # type 0. The +1 for a sling (type 40h) or a staff sling and nothing else: no thrown weapon, no bow, no
    # Storm Ring. The finder's call and the flag tests after it (7C4F7h-7C4FBh, 7C507h-7C538h) are left as
    # they were and never run: the call's segment word (7C4F7h) is one the program's loader relocates
    Patch("halfling_range", 0x7C4DD, bytes((0x1C,)), bytes((0x01,))),
    Patch("halfling_sling", 0x7C4E7, bytes.fromhex("8d46fc50ff760e66ff760a6aff9a8900"),
          bytes.fromhex("8b5e00"        # mov bx,[bp+0]: the set-up's frame
                        "36837fe800"    # cmp word [ss:bx-18h],0: this attack's weapon, its index
                        "7c49"          # jl 7C53Ah: none
                        "368b47fc"      # mov ax,[ss:bx-4]: its item type
                        "eb05")),       # jmp 7C4FCh
    Patch("halfling_sling_types", 0x7C4FC, bytes.fromhex("6bc00ac45e0a03d8268b47"),
          bytes.fromhex("3d4000"        # cmp ax,40h: the sling
                        "7438"          # je 7C539h (inc si: the +1)
                        "0bc0"          # or ax,ax: the staff sling
                        "7434"          # je 7C539h
                        "eb33")),       # jmp 7C53Ah
    # ... the weapons swung in the order of the hands, the main hand's first (MAIN_HAND_FIRST_SL's notes)
    Patch("main_hand_first", MAIN_HAND_FIRST_SL, PICKER_SL,
          main_hand_first(MAIN_HAND_FIRST_SL, ITEM_RECORD, 0x165D, 0x11, 0x14, 0x1669, 0x0A, 0x58FBF, 0x4E,
                          len(PICKER_SL))),
    # ... Extra Hit Points (effect 45h: Aid's, Vampiric Touch's) ending (7872Fh, the routine an effect's removal calls first)
    # put itself on again for another 600 ticks when its record's byte +9 was above 0. That byte is the hit points given,
    # not a count, and the new record goes in front of all the creature's others: the removal then takes the record at the
    # old one's place, its neighbour (Blur, Bless, a worn item's own), once for each hit point. The game was saved from it by
    # reading record 45h, far down the list and nearly always empty; the mod made it read the right one up to 3.0.0, and
    # Aid's end took other spells along (the playtests of 2026-12-27). It ends when its time is up: its case goes to where an
    # effect without one does (side_back), and DSCLOG's AID_ENDS takes Aid's hit points off there (the user's choice, 2026-12-29)
    Patch("extra_hp_ends", 0x7878C, bytes.fromhex("8b5e"), bytes.fromhex("ebf7")),
    # ... and Aid's hit points went after 10 rounds whatever its caster's level, while its Bless kept to the spell's time (the
    # playtests of 2026-12-27, the dice log's "Aid lasts 11 rounds"). The routine giving them (7BCE2h, Aid's alone: Vampiric
    # Touch has 7BD0Eh) pushed 600: the time its caller, the routine a spell takes effect in, works by ([bp+18h] there)
    Patch("aid_hp_time", 0x7BCE5, bytes.fromhex("568b76068a460a506668580200006a45ff760cff760856"),
          bytes.fromhex("ff760a"        # push word [bp+0Ah]: the hit points
                        "6a00"          # push 0
                        "8b5e00"        # mov bx,[bp]: the caller's frame
                        "36ff7718"      # push word ss:[bx+18h]: its time
                        "6a45"          # push 45h
                        "ff760cff7608"  # (as it was)
                        "ff7606")),     # push word [bp+6]
    Patch("aid_hp_time_end", 0x7BD01, bytes.fromhex("83c40e56900ee8c304595e5d"),
          bytes.fromhex("8be5"          # mov sp,bp
                        "ff7606"        # push word [bp+6]
                        "0ee8c304"      # push cs / call 7C1CDh
                        "59905d")),     # pop cx / nop / pop bp
    # ... a thri-kreen's paralysing bite from 5th level (the power BDh) on a hit with its bite (the hit's
    # retaliations, 7A6BAh): the attacker's race was read ([bp-4]) only when it isn't a monster (its
    # creature's word +16h 0), and the test of it (7A7A5h) then read a stale word for every monster, so a
    # monster got the bite by chance and a monster thri-kreen not at all. The race is read for both now (the
    # skip of a non-monster that isn't a thri-kreen as before), as a byte, and tested as one (the sequel
    # tests the race itself, 8657Bh)
    # (the skip's jump after it, 7A6DDh, is the poison patch's)
    Patch("kreen_bite_race", 0x7A6BA, bytes.fromhex("c45ef226837f1600751c8b46f86bc047c41e611603d8268a47189889"
                                                     "46fc3d08007403"),
          bytes.fromhex("c45ef226837f16009c8b46f86bc047c41e611601c3268a47188846fc9d75073c087403")),
    # (SHAPE_KREEN's test of the byte: a druid in a beast's shape bites as the beast, shapeshift.py)
    Patch("kreen_bite_test", 0x7A7A5, bytes.fromhex("837efc08"), _site(SHAPE_KREEN_SITE, 4)),
    # (SHAPE_BLAST: Detonate finds nothing to break on a druid in a beast's shape, its pack included)
    Patch("shape_blast", 0x7AB0B, bytes.fromhex("8bc833d2"), _site(SHAPE_BLAST_SITE, 4)),
    # ... a spell's area laid out piece by piece (7586Ah: Grease, Web, the clouds and fogs, Entangle, the walls,
    # Insect Plague, Quicksand and the like) skips a square that bars the way, but meant to let one through
    # when what bars it is a figure: its test asked whether the walk map's figure bit (20h, 1983Bh's answer)
    # was 1, which it never is, so every creature's square was left out. "cmp ax,1" made "cmp ax,20h"
    # (the user's choice, 2026-11-29)
    Patch("area_over_figures", 0x7596D, bytes.fromhex("0100"), bytes.fromhex("2000")),
    # ... a number with its label (651E7h: the inventory's "EXP: " and the experience): the label is copied to
    # 348h:4Bh, but its end written at 4Ah + its length, over its last letter (the space, so "EXP:1234").
    # The end at 4Bh + the length (the user's ask, 2026-11-29)
    Patch("label_end", 0x65223, bytes((0x4A,)), bytes((0x4B,))),
    # ... and a talk's menu of more than one page paged on from where the last menu's paging left
    # off (DS:1F0Bh, moved by five by the arrows, 7DC50h, and never set back): a new menu (7D4FFh)
    # sets 1F0Ah to FFh and its first line to 0; "mov ax,0FFh / mov [1F0Ah],ax / mov [5502h],ah"
    # does both and sets the paging to 0 with them (ax is loaded again at once)
    Patch("menu_page", 0x7D4FF, bytes.fromhex("c6060a1fffc606025500"),
          bytes.fromhex("b8ff00a30a1f88260255")),
    # ... and a talk's menu of 14 lines or more wrote over the scripts' own return places: the menu command
    # (CB5Bh) keeps each line's place in the script in a table of 12 words (selector 2C0h:27Dh), and the
    # places the running scripts go back to are the words after it (295h, one a depth). The 14th line was
    # written over the outermost script's, the next over the one below's, so the talk went astray when it
    # came back there, or at once when its own was hit (Alagorn's list of magic weapons, with enough of them in
    # the packs). The window shows and answers ten lines at most, so a line past the 12th needs no place:
    # it isn't written now (ElWardoLoco found it, 2026-12-24).
    # A menu with none of its lines on stood there for ever: WHAT DO YOU SAY? with nothing to click, and the game had
    # to be closed. Now what was said waits for its click, the talk closes and its scripts end, as at any talk's end
    # (END, CLOSE and command 31h). Two talks reached it, both mended in the scripts too: Kalinin (scriptfixes)
    # and Asim Drac (ravscripts). A kept bug of the original that Shattered Lands Enhanced lists; the user's pick, 2026-12-30
    menu_command(0xCB8B, (
        "e856cde8cc098956fc8946fae8c505508a46ff98d1e0ba81378bd88ec2582689877d028a46ff98ba81375052e8a505075b26"
        "8887f9028a46ff98ba81378bd88ec22680bff90201751566ff76fa8a46fffec0509a4800514283c406fe46ffe8f8cce82afa"
        "3c4a7406807eff187e92e8fcf99a25005142b400488bd00bd27cf28a46ff983bc27eea8bdad1e3b881378ec026ffb77d02e8"
        "b2cd59"),
        skip=0x98E4, text=0xD55D, value=0xD15F, peek=0xC619, step=0xC5F8, enter=0x99D5, show=0xB29A,
        stop=0xAB89, scripts=0x3781, screens=0x4251, end=0x1F1D, close=0x1F11),
    # ... and an archer's pointer showed "can't shoot" (ICON 6006) after a shot that killed, with
    # shots left: the weapon attack routine (5883Ah) counts a combatant's attacks this round in a
    # byte (+181h of the round's tables, 37BDh) and makes it 63h (99) once all are made, and lets
    # another go while it is under 63h (58454h), but the pointer's missile test (1D5AEh) refused
    # any count but 0. "cmp byte es:[si+181h],0 / jnz" made "cmp ...,63h / jnl": as the attack
    Patch("shots_left", 0x1D657, bytes.fromhex("2680bc8101007505"), bytes.fromhex("2680bc8101637d05")),
    # ... and how many of a random monster come (REQUEST 8, 80BE4h; GPL 99 and 106): 2 x the
    # party's strength / the monster's, but its search left SI one past the slot found, so the
    # next slot's strength (the last slot's: the next record's first OJFF; after the last in regions
    # 6, 13, 14, 27, 39, 40, 44 and 255 an empty slot's, (0, 1) in the shipped data: a wrong count,
    # not a divide by 0). "idiv word es:[bx+4]" made [bx+0]: the slot found's own
    Patch("monster_count", 0x80CD8, bytes.fromhex("26f77f04"), bytes.fromhex("26f77f00")),
    # ... and the rest (8066Dh) killed the Poisoned even after the free Neutralize Poison of a druid of
    # 7th level or more: its pass 2 took each member's effects as a bitset (598:25h, 76944h, at
    # 8075Dh) before the free cures (809A2h: Cure Disease, Remove Curse, Remove Paralysis, Neutralize
    # Poison) and killed (1000 damage, 80963h) from that copy (seen in DOSBox 2026-11-09). The 7 casts
    # (near calls, no fixups) moved ahead of the read, their nops dropped: the loop's jump (80984h)
    # goes to the casts (80768h), which end with a jump to the read (80758h), which goes on past
    # them (80765h: "jmp 807EDh"). A disease cured at a rest gives STR back that rest too
    # (playtest/logs/files/2026-11-09-rest-order.asm)
    Patch("rest_cures_first", 0x80765, bytes.fromhex(
        "837ef0057c368a46f050ff76ea566a60900ee8280283c4088a46f050ff76ea566a67900ee8160283c4088a46f050ff76ea"
        "566a69900ee8040283c408837eee057c308a46ee5057566a60900ee8ee0183c4088a46ee5057566a67900ee8de0183c408"
        "8a46ee5057566a69900ee8ce0183c408837eee077c108a46ee5057566a76900ee8b80183c408"), bytes.fromhex(
        "e98500837ef0057c338a46f050ff76ea566a600ee8260283c4088a46f050ff76ea566a670ee8150283c4088a46f050ff76"
        "ea566a690ee8040283c408837eee057c2d8a46ee5057566a600ee8ef0183c4088a46ee5057566a670ee8e00183c4088a46"
        "ee5057566a690ee8d10183c408837eee077c0f8a46ee5057566a760ee8bc0183c408e96cff90")),
    Patch("rest_cures_loop", 0x80984, bytes.fromhex("e9d1fd"), bytes.fromhex("e9e1fd")),
    # ... and resting by the Loader's rule "rest_heal" (RULE_REST; each site the game's with it off): the
    # rest's first move, "mov word [bp-10h],0" (80675h), before any slot is refilled: the party's priests
    # and psionicists spend what they have left on the party (DSCLOG's REST_PRE); pass 2's hit points,
    # "mov [es:bx],ax" (808AFh): natural healing, not the most (REST_HP)
    Patch("rest_spells", 0x80675, bytes.fromhex("c746f00000"), _site(REST_PRE_SITE, 5)),
    Patch("rest_hp", 0x808AF, bytes.fromhex("268907"), _site(REST_HP_SITE, 3)),
    # ... and a fight's music: an attack that starts a fight asks for the music level the region
    # record gives its creature (62F75h, REQUEST 16): the creatures are words at +263h, their levels
    # bytes at +277h, but the level was read with the word's index ("mov bx,dx / shl bx,1"), so any
    # creature but the region's first got another's level or a byte past the list. The SHL made two
    # NOPs: the creature's own level (found by CalvinRodo's yuan-ti, checked in DSUN.EXE)
    Patch("fight_music", 0x62FC0, bytes.fromhex("d1e3b848038ec0"), bytes.fromhex("9090b848038ec0")),
    # ... and that music's end: the fight's end (63004h) asks for the walking music only when the latch, the level
    # the scripts last asked for (DS:0D9Ah, REQUEST 16), isn't 1, and this routine asked the music driver for its
    # level without telling the latch, so a fight no script gave music kept it after the last foe fell (seen in
    # DOSBox and Dark Sun Recompiled on the Isles' maps). "mov al,dl / mov ah,0 / push ax" made "mov [0D9Ah],dl /
    # push dx" (DH is 0 here): the latch knows the level too
    Patch("fight_music_ends", 0x62FCC, bytes.fromhex("8ac2b40050"), bytes.fromhex("88169a0d52")),
    # ... and the music's volume after a fight: a fight's start (571B1h) sets the music driver's volume
    # (35D1:0Ah, which keeps it within 0-100) to its own volume + 15 and the fight's end (57298h) to its
    # volume - 15, so with the music at or near the top (100, the game's default) the +15 was cut at 100
    # and every fight left the music 15 quieter than the setting, until a load or the music switched off
    # and on (seen in DOSBox: 100, 85 after each fight). The end's "mov al,es:[2AEh] / mov ah,0 / add
    # ax,-15" made "mov al,[232Eh] / mov ah,0" (the game menu's MUSIC volume, which a load and the menu
    # give the driver): the music is back at its setting. The segment word before it (a fixup) stays put
    # (found by the Preserver Engine)
    Patch("fight_music_volume", 0x5729D, bytes.fromhex("26a0ae02b40005f1ff"), bytes.fromhex("a02e23b400909090" "90")),
    # ... and a fight whose only foe left is one of the party, charmed: the game's test for whether a fight goes on
    # (594DFh, at each turn's end and each round's start) looks round everybody on the party's side for a living
    # creature on the foes' within 24 squares and in sight (56CC0h, which lists them: distance, thing), and a member
    # under Domination or a charm stands on the foes'. So with the judge and his guards dead the party fought its
    # own thief until the power ran out (a charm with no end: until one of them fell), and Computer Control killed
    # her (seen in DOSBox, 2026-12-26). Now one of the things listed must be no member (4 or more), else the fight
    # is over, and its end takes the charm off. The loop's middle written again, shorter, to make room for the search.
    # Nor does anybody who is down (status 3 or more) look any more: three members lying by the guards kept a fight
    # going in which the fourth, far away with nobody near, had every turn alone, with no save, no rest and no end
    Patch("fight_over_charmed", 0x59537, bytes.fromhex(
              "83fe047d148b46fe6bc03a8b1e651603d826807f1c037d0147837efc0075376a018d86fcfe506668020018008bdec1e3058b"
              "879f66c1e804508bdec1e3058b879d66c1e804500ee83fd783c40c0bc07e05c746fc0100"),
          bytes.fromhex(
              "26807f1c037d4f83fe047d0147837efc0075436a028d86fcfe5066680200180089f3c1e3058b879f66c1e804508b879d66c1"
              "e804500ee850d783c40c89c1e3168d9efefe833f047d0783c304e2f6eb06c746fc010090")),
    # The computer aimed whatever psionic power it drew at a foe: a psurlon's Superior Invisibility came to a member of the
    # party. A power that isn't an attack goes to its user now (dos/power_on_self.asm)
    Patch("power_on_self", 0x5A7F4, bytes.fromhex(
        "268a871c00b4008946fc6a008bdfc1e3058b879f66c1e804508bdfc1e3058b879d66c1e804506a008bdec1e3058b879f66c1"
        "e804508bdec1e3058b879d66c1e80450"), bytes.fromhex(
        "260fb64f1c894efc66b81f017086660fa3c8720289f76a006bdf208b879f66c1e804508b879d66c1e804506a006bde208b87"
        "9f66c1e804508b879d66c1e804509090")),
    # The party had lost with one member left who fought for its foes (a charm, Domination): the fight ended as if nothing
    # had happened, the charm broke, and that member stood alone before the foes, or everybody got up with 1 hit point. It
    # is a defeat now (Daaki's choice, 2026-12-27). A fight's end takes Charmed (10) off, then asks whether any member
    # stood (59D20h). So Charmed goes there, where Paralyzed (34) went, and Paralyzed to the first place (78A04h); whoever
    # was charmed doesn't count as standing while a foe lives (dos/charmed_defeat.asm)
    Patch("charm_kept", 0x78A04, bytes.fromhex("6a0a"), bytes.fromhex("6a22")),
    Patch("charm_asked", 0x59D44, bytes.fromhex("6a22"), bytes.fromhex("6a0a")),
    Patch("charm_noted", 0x59D4F, bytes.fromhex("0bc0740b6a22"), bytes.fromhex("8946fe906a0a")),
    Patch("charmed_defeat", 0x59D89, bytes.fromhex(
        "268b87370c6bc03a8b1667168b1e651603d88956fe895efc8e46fe268a471c983d0100740a3d020074053d0300752ac4"
        "5efc26833f017d0726c7070100eb10c45efc26807f1c037406c7066a110000c45efc26c6471c01eb17"), bytes.fromhex(
        "268b87370c6bc03ac41e651601c3268a471c483c02774226c6471c0126833f017d0726c7070100eb473c027443807efe"
        "00741d8b1e651681c3e800b92c0026807f1d02750626833f007f2583c33ae2eec7066a110000eb1890")),
    # A script's harm to the whole party or to all of a kind (command 2Dh, so many points, and its twin, so much of a
    # hundred; the routine at A45Ah): how much was read again for each of them from where the scripts' commands put their
    # numbers (3781h:B8h, whom at B4h), and a death runs scripts of its own, which write there. So once one member died
    # of it, all after them took another number: in Wake's Upper Mines a gas of 50 points took 223 from each and killed
    # the party. Both are kept in the routine's own two words now (its test of the party's two numbers, two entries of
    # a table, is two compares, which makes the room)
    Patch("script_harm_kept", 0xA484, bytes.fromhex(
        "668946fcb90200bb5a0d662e8b07663b46fc740783c304e2f1eb2e03c903d92eff6704eb7c6a00b881378ec026ff36b800"), bytes.fromhex(
        "8946fc268b16b8008956fe663dfe7f00007426663dff7f00000f848400eb2a9090909090906a00b881379090ff76fe9090")),
    Patch("script_harm_kept_each", 0xA4FB, bytes.fromhex("26ff36b800"), bytes.fromhex("ff76fe9090")),
    Patch("script_harm_kept_whom", 0xA510, bytes.fromhex("26ff36b400"), bytes.fromhex("ff76fc9090")),
    # ... and a foe hidden only by a cloud: the same test asked for a foe in sight (the trace of tiles 0DE24h; bit 80h of a
    # tile blocks), and flames or fog laid over the foe block sight as a wall does. So a Produce Fire on a great feyr
    # ended the fight at once, the feyr alive inside, standing there idle after the flames went out. The two tell apart:
    # a wall's tile has 40h (taken) as well, C0h, a cloud's has not, or has 20h too (somebody stands there). This one
    # test now asks for sight with 2, the list's routine (56CC0h) hands that on as a height of 1 (every caller's
    # is 0, and with both ends alike it does nothing else), and with it only a wall's tile stops the trace
    Patch("fight_in_cloud_trace", 0x1a4ff, bytes.fromhex("b880008b161900f7e203f8033e1700268a0524807405b8ffffeb03b80000"),
          bytes.fromhex("b88000f726190003f8033e1700268a059824e03cc0740402261b008ac490")),
    Patch("fight_in_cloud_from", 0x56d4c, bytes.fromhex("837e100074306a00"), bytes.fromhex("8b56104a78305290")),
    Patch("fight_in_cloud_to", 0x56d6e, bytes.fromhex("6a00ff7608"), bytes.fromhex("5290ff7608")),
    # A foe killed by a weapon that casts a harmful spell on its hit (El's Drinker's Vampiric Touch) ran the script of its
    # death twice, once for the spell and once for the blow: Wyrmias turned into the statue and let the village fall at the
    # same time. The weapon's cast hands on a mark, 2 for the 1 that only had to be something (its "push dword 10001h"),
    # and with it the spell leaves the script to the attack's own end, which always runs it. The room comes from the lines
    # before, which put a peaceful creature on the foes' side and start the fight: they do the same
    Patch("weapon_cast_mark", 0x58BAF, bytes.fromhex("666801000100"), bytes.fromhex("666801000200")),
    Patch("weapon_cast_script", 0x75548, bytes.fromhex(
              "8ec026833e190000740a8ec026833e1900017542837ee8047e3c83fe047d378b5ee86bdb03b860038ec0268b8737"
              "0c6bc03a8b1667168b1e651603d88956e0895ede8e46e026c6471d02b8b8028ec026c70619000100"),
          bytes.fromhex(
              "8ec026833e1900017743837ee8047e3d83fe047d3826c706190001008b5ee86bdb03909090b860038ec0268b8737"
              "0c6bc03ac41e651601c326c6471d0290909090909090909090909090b8b802837e1a02740f909090")),
    # ... and the spell sign on an item's box (button 3BC9h, set as the box opens, 8B008h-8B1BAh): for a power
    # whose record has 0 in its low two bits, a cursed item (a plus below 0) gets no sign, but the plus was read
    # from the item whose number is this one's TYPE ("mov ax,di": DI the type, SI the item), so a cursed item
    # there took the sign from a good one. "mov ax,si", the item's own, as the game's second copy of the test has
    # it (8B4CDh, for the box put back after INFO). The bytes are the same in the sequel (found by ElWardoLoco's
    # Preserver decompile, checked in both DSUN.EXEs)
    Patch("use_sign_own_plus", 0x8B13A, bytes.fromhex("8bc76bc015"), bytes.fromhex("8bc66bc015")),
    # ... and the spells waiting for a blow's or a spell's end (a poisoned hit's, a Cloak of Fear's Cause Fear:
    # 790D2h, up to six, cast by 78FFAh when it is over): with six waiting, a seventh made the routine add a
    # stand-in spell through itself (7AD8Ah), which found the list full too, and so on until the stack ran over
    # the game's data (a Fireball on seven wearers of Cloak of Fear froze the game). The "push dx" before that
    # call made a jump to the routine's end: the seventh is left out. The twin for items (7911Eh) comes through
    # here for its own seventh (found by ElWardoLoco's Preserver decompile, seen in DOSBox)
    Patch("spell_queue_full", 0x790E2, bytes.fromhex("52900e"), bytes.fromhex("eb380e")),
    # ... and the list of timed events (3267:020Dh, 27C7Dh: each effect's end is one, sorted by time, 100 at
    # most): with it full, a new event was dropped without a word, so that spell's effect never ended. Now the
    # effect due to end first (the first event of kind 7, but not one ending with the new one: the same spell on the
    # member before) ends at once, by the game's own routine for ending one early (27A7Ch), and the new event
    # takes its place. The routine's middle (27C81h-27D2Dh, up to the
    # far call that moves the later events along, whose segment is fixed up as the game loads) is written
    # again, shorter: the range checks, the full list, the place by time, the move's arguments; the NOPs are
    # never reached (found by ElWardoLoco's Preserver decompile, seen in DOSBox)
    Patch("timed_events_full", 0x27C81, bytes.fromhex(
              "807e06027c03e92b01807e0c097e03e922018a460698d1e08bd88b87c62f508a460698d1e08bd8583b87ca2f7c03e903"
              "0133f6e982008a460698c1e0028bd8c49fbe2f8bc66bc01103d866268b07663b46087e638a460698d1e08bd839b7c62f"
              "7e678a460698d1e08bd88b87c62f2bc6660fbfc0666bc01166508a460698c1e0028bd88b87be2f8bd66bd21103c2ffb7"
              "c02f508a460698c1e0028bd88b87be2f8bd6426bd21103c2ffb7c02f50"),
          bytes.fromhex(
              "807e06020f8d2c01807e0c090f8f24010fbe7606d1e68b84c62f3b84ca2f7c34d1e6c49cbe2f9126807f0407750a2666"
              "8b07663b4608750883c311e2eae9f4006a00068d4705506a0726ff77050ee8aafd83c40a0fbe5e06d1e38b8fc62f3b8f"
              "ca2f0f8dce00d1e3c49fbe2f31f6e31026668b07663b46087f2283c31146e2f0e9460090909090909090909090909090"
              "909090909090909090909090660fb7c9666bc911665106538d47110650")),
    # (the old search loop's last jump, back into the bytes above: nothing reaches it now, and nothing may)
    Patch("timed_events_loop", 0x27D47, bytes.fromhex("e96dff"), bytes.fromhex("909090")),
    # Scare's save (the save modifiers' routine, 80F5:119Ch: spell 15h): a target of 6th level or
    # more always saves, and one below may save as usual only if a priest whose race is elf (3)
    # and half-elf (4) at once ("cmp race,3 / jne fail", then "cmp race,4 / je save"), so no one
    # could. The first test's jne to the fail made "je" to the save: an elf or half-elf priest
    # saves as usual (found by CalvinRodo's yuan-ti, checked in DSUN.EXE)
    Patch("scare_elves", 0x79FEA, bytes.fromhex("752c"), bytes.fromhex("7431")),
    # ... which never ran, nor the level rule before it: Scare's record (spell 21, its +1Fh, the
    # save's byte) had bit 0, "a save allowed", clear (A0h; Charm and Hold Person's A1h), and the
    # saving throw's routine (79A71h) answers "not saved" at its first test without it, so every
    # creature but the undead was Scared, a 7th-level fighter too (seen in DOSBox, 2026-11-08: no
    # save rolled). The bit set: the game's own rules above come into play
    Patch("scare_save", 0x4222F, bytes.fromhex("a0"), bytes.fromhex("a1")),
    # Spells as the manual has them (the Options tab's "Spells and psionics as the manual describes them",
    # SPELLS_MANUAL: skipped with it off). The spell records (spell s at 41F70h + 20h x s: +4 the
    # duration's dice, count low and sides high, +5 that a caster level, +7 the unit, 60 a round or
    # -1 charges or -9999 until removed; +12h's 80h a save negating the damage; +1Ch..+1Eh the
    # damage's dice; +1Fh the save, bit 0 one allowed). reports/spells-against-the-manual.md
    # Bestow Curse (104) and Blood Flow (108): "save negates", but no save was allowed
    Patch("bestow_curse_save", 0x42C8F, bytes.fromhex("a0"), bytes.fromhex("a1")),
    Patch("blood_flow_save", 0x42D0F, bytes.fromhex("a0"), bytes.fromhex("a1")),
    # Bestow Curse (104) until it is removed (Daaki's choice, 2026-12-06): the unit -9999, not a round, so
    # no timer (the record's 0d1 + 0 a level made it 0 rounds: gone by the target's next turn, seen in DOSBox)
    Patch("bestow_curse_until_removed", 0x42C77, bytes.fromhex("3c00"), bytes.fromhex("f1d8")),
    # ... and Remove Curse (103) ends it: the handler (79545h, the spells' switch at 791F9h) only put a
    # lowered STR back. The same test, shorter, then Cursed (12) taken off by the end of Dispel Magic's loop
    # over the effects (793C0h: "push ax / push di / call far" the routine that ends an effect, then the
    # loop's count 49h made 4Ah, so it leaves for the handler's end, 79830h)
    Patch("remove_curse_ends_curse", 0x79545, bytes.fromhex(
        "c45ef4268a4722c45ef8263a471b7c03e9d802268a471bc45ef426884722e9c702"), bytes.fromhex(
        "c45ef8268a471bc45ef4263847227d0426884722c746fe4900b00ce95dfe909090")),
    # ... and Dispel Magic no longer ends it (Daaki, 2026-12-06: only Remove Curse lifts a curse, as AD&D's
    # Bestow Curse can't be dispelled). Its loop over the effects (792E6h) skips the ten its table lists
    # (CS:0D6Eh, file 7990Eh: Biofeedback, Diseased, Feeblemind... each sent to the same skip, 79369h, by
    # the words after it). The dispatch made a plain jump to that skip, so the words after the ten keys are
    # free: an eleventh key, Cursed (12), and the count 11
    Patch("dispel_skips_curse_count", 0x7930B, bytes.fromhex("b90a00"), bytes.fromhex("b90b00")),
    Patch("dispel_skips_curse_jump", 0x79320, bytes.fromhex("2eff6714"), bytes.fromhex("eb479090")),
    Patch("dispel_skips_curse_key", 0x79922, bytes.fromhex("c907"), bytes.fromhex("0c00")),
    # ... nor Bless: a new effect's clashes with those on the creature (78480h, a switch on the new effect at
    # CS:0647h, file 78707h) sent Blessed (7) to "Cursed on it: Cursed ended, Blessed not added" (784BBh). Its
    # word made the switch's "no clash" (7864Ch): Blessed is added beside Cursed, their +1 and -1 to hit
    # cancelling while both last (a Curse still takes a Blessed off)
    Patch("bless_keeps_curse", 0x7871B, bytes.fromhex("fb03"), bytes.fromhex("8c05")),
    # Flaming Sphere (14): a save negates its 2d4, not halves it
    Patch("flaming_sphere_negates", 0x42142, bytes.fromhex("40"), bytes.fromhex("c0")),
    # A charm's end (0Ah; the Confused and the Berserk come here too) puts a creature's side back from its sheet (+3Ch). The guards of the
    # pens' fountain, and others whom a script sets on the party, are bystanders there (4), so one who had been charmed or dominated took no
    # more part in the fight. While a fight is on (the word at 377Eh:19h) such a one is a foe again (2). Wake keeps the side in the effect.
    # The two segment words the game fills in (787EFh, 78818h) stay in their places; the second, less 1F4h, is the fight word's segment.
    Patch("charm_end_foe", 0x787E9, bytes.fromhex(
        "8bde6bdb03b860038ec0268b87370c6bc03ac41e651603d8268b47046bc047c41e611603d8268a473c8bde6bdb03ba60038e"
        "c2268b97370c6bd23ac41e651603da2688471d"),
          bytes.fromhex(
        "6bde039090b860038ec0266b87370c3ac41e651603d80653266b470447c41e611603d8268a473c3c047514b9f401ba600329"
        "ca8ec226833e1900007402b0025b072688471d")),
    # Grease (7): whoever slips is Stuck for the round (0d0 of 0 seconds, as the record had it, ended at the clock's next
    # step for everybody it held, so it stopped nobody); its text: "slips and cannot move for the round"
    Patch("grease_time", 0x42054, bytes.fromhex("00"), bytes.fromhex("11")),
    Patch("grease_rounds", 0x42057, bytes.fromhex("0000"), bytes.fromhex("3c00")),
    # Solid Fog (51): 1d3 rounds + 1 a caster level, not stuck until removed
    Patch("solid_fog_time", 0x425D4, bytes.fromhex("1000"), bytes.fromhex("3101")),
    Patch("solid_fog_rounds", 0x425D7, bytes.fromhex("f1d8"), bytes.fromhex("3c00")),
    # Minor Spell Turning (48): 3 rounds a caster level, not one spell turned and then none
    Patch("spell_turning_time", 0x42574, bytes.fromhex("1100"), bytes.fromhex("1003")),
    Patch("spell_turning_rounds", 0x42577, bytes.fromhex("ffff"), bytes.fromhex("3c00")),
    # Cause Fear (78): 1d4 rounds, not 1 a caster level
    Patch("cause_fear_time", 0x42934, bytes.fromhex("0001"), bytes.fromhex("4100")),

    # Quicksand (134): no save (its Stuck lasts a round and is put on again each round while the
    # quicksand lasts, a 5d3 of its own: the record's time changes nothing, seen in DOSBox)
    Patch("quicksand_no_save", 0x4304F, bytes.fromhex("a1"), bytes.fromhex("a0")),
    # Ironskin (133): a blow stopped a caster level, not 1d6 (its level divisor, +1Dh's low bits,
    # shared with the damage formula, made 1: it was 2; its damage stays none)
    Patch("ironskin_charges", 0x43014, bytes.fromhex("6100"), bytes.fromhex("1001")),
    Patch("ironskin_per_level", 0x4302D, bytes.fromhex("02"), bytes.fromhex("01")),
    # Psychic Crush (160): a save stops all its 1d8, as the Complete Psionics Handbook (p.76) has it, not half
    Patch("psychic_crush_negates", 0x43382, bytes.fromhex("40"), bytes.fromhex("c0")),
    # Magic resistance (79BC5h: 1d100, then the target's number from 7A4A1h): a roll equal to the number resists too, as the
    # Player's Handbook has it (premium, p. 136), so 75% is 75 in 100, not 74, and 100% all. "jge" (no) made "jg"
    Patch("resist_equal", 0x79BEE, bytes.fromhex("7d"), bytes.fromhex("7f")),
    # Project Force (140): a save against breath weapon halves its harm (p. 41), where a save against spell
    # stopped it all: its kind of save made 2, which no spell has, and that kind's place in the game's table (DS:1E75h)
    # the breath save, 4, for 1 (the breath's own kind, 6, gets no save at all: 79AE2h). Energy Containment (145): 10 rounds (its time's dice, 10 of 1 already, x a round), not for ever
    Patch("project_force_save", 0x41F70 + 140 * 32 + 0x1F, bytes.fromhex("c0"), bytes.fromhex("41")),
    Patch("breath_save_kind", 0x4A7D9, bytes.fromhex("0100"), bytes.fromhex("0400")),
    Patch("energy_containment_time", 0x41F70 + 145 * 32 + 7, bytes.fromhex("f1d8"), bytes.fromhex("3c00")),
    # ... and it asks for the target's AC (4E0:7Fh, 58DD3h) as from the front, where it was from behind (its last argument),
    # without DEX and shield: the book adds the armor class whole (Daaki's choice, 2026-12-30). "push 1" made "push 0"
    Patch("project_force_front", 0x79D0D, bytes.fromhex("01"), bytes.fromhex("00")),
    # Entangle (73): the plants hold a creature that fails its save for 1 turn (10 rounds), the Player's
    # Handbook's (p.200), not 1 round: its time's dice 1d1 made 10d1
    Patch("entangle_turn", 0x42894, bytes.fromhex("11"), bytes.fromhex("1a")),
    # Turn Pebble to Boulder (53): 3d6+8 (11-26), not 6d6
    Patch("pebble_damage", 0x4262C, bytes.fromhex("003106"), bytes.fromhex("081f06")),
    # Melf's Minute Meteors (33): five globes of 1d4, each its own cast and landing (each rolling
    # to hit, +2, with spells that roll to hit: DSCLOG's TH_METEORS), not one of 1d4 a caster
    # level: +0's count (bits 2-7, Magical Stone's 3) made 5, the damage 1d4 whatever the level
    Patch("meteors_count", 0x42390, bytes.fromhex("06"), bytes.fromhex("16")),
    Patch("meteors_damage", 0x423AC, bytes.fromhex("200104"), bytes.fromhex("000904")),
    # Hold Undead (31): up to three undead, as its text and the sequel's manual have it, not two (+0's count; Daaki's choice)
    Patch("hold_undead_three", 0x42350, bytes.fromhex("08"), bytes.fromhex("0c")),
    # Flame Arrow (28): a bolt of 1d6 + 4d6 fire (5d6) for every five caster levels, each its own
    # cast and landing (AD&D's), not one of 5d6 for every five levels: the damage 5d6 whatever the
    # level, the count the cast's tail reads (7567Fh, "mov dl,[es:bx]", the record's +0) one for
    # every five levels, at least one (DSCLOG's FLAME_SITE)
    Patch("flame_arrow_damage", 0x4230C, bytes.fromhex("a00506"), bytes.fromhex("002906")),
    Patch("flame_arrow_count", 0x7567F, bytes.fromhex("268a17"), _site(FLAME_SITE, 3)),
    # Turn Undead (190, the priests' button) by AD&D's turning table (DSCLOG's TURN_SITE): in the
    # game's routine (7ADB7h), where it works out its own number, "mov al,[es:bx+24h]" (7AE01h):
    # turned (Afraid, 3d4 rounds), destroyed, D* (2d4 more of the kind) or nothing, and a priest
    # who fails can't try that undead again that fight
    Patch("turn_undead_manual", 0x7AE01, bytes.fromhex("268a4724"), _site(TURN_SITE, 4)),
    # The saving throw (79A71h) compared its total with the number needed unsigned ("cmp al,[bp-1] /
    # jae", 79BBAh), so the save modifiers' -100 for "can't save" (Chaos's, Cloudkill's, Scare's below
    # 6th level, Color Spray's) made a negative total, read as 156 and up: always saved (seen in
    # DOSBox 2026-11-09: Arena Guards "unable to save" against Cloudkill took half its damage, a Guard
    # against Scare was never Afraid). The compare made signed ("jge"): -100 fails, +100 saves (Scare
    # from 6th level). Always applied (a fix of the game's, in no switch; the user's decision, 2026-11-09)
    Patch("save_signed", 0x79BBD, bytes.fromhex("73a6"), bytes.fromhex("7da6")),
    # ... and a natural 20, which the game took as saved before adding the modifiers (79B5Fh), saves
    # unless the save can't be made ("never save should be never save": the user, 2026-11-09): the
    # natural 20's test jumped over, so it goes on with the modifiers (DSCLOG's SAVE_SUM: the sum kept
    # in its byte, and the natural 20 made a save there, under the -100's). Always applied, as above.
    Patch("save_natural", 0x79B5F, bytes.fromhex("807e"), bytes.fromhex("eb09")),
    Patch("save_sum", 0x79B97, bytes.fromhex("8a56fe02d08856fe"), _site(SAVE_SUM_SITE, 8)),
    Patch("save_natural_saves", 0x79BB4, bytes.fromhex("0046fe"), _site(SAVE_NAT_SITE, 3)),
    # The item box's picture (DSUN.EXE 8C2F1h, called by the box alone): the number an item keeps
    # ("movsx eax,word [es:bx+0Ch]", 8C344h) or its object's icon ("movzx eax,word [bp-0Eh]", 8C384h,
    # then kept in the item) pushed for the load; DSCLOG's BOX_PICS pushes a tall weapon picture's
    # small copy instead (icons.BOX_TALL, BOX_SMALL), the item keeping its own number, so the box's
    # text starts as a 16-pixel picture's and its last row is inside it; the inventory and the ground
    # keep the picture. Always applied (the copies are in the Loader's SEGOBJEX.GFF whatever the Options)
    Patch("box_picture_item", 0x8C344, bytes.fromhex("66260fbf470c"), _site(BOX_PIC_ITEM_SITE, 6)),
    Patch("box_picture_object", 0x8C384, bytes.fromhex("660fb746f2"), _site(BOX_PIC_OBJECT_SITE, 5)),
    # The picture cache (DSUN.EXE 25FA6h: each WALL or BMP picture drawn has a slot of 300, given
    # back only when a region loads): with all taken a new picture had none and wasn't drawn (Wake of
    # the Ravager's "graphics disappear during play", the same engine's). DSCLOG's PIC_REUSE reuses a
    # slot out of memory that no wall or map thing names, the picture's store place the first gap it
    # fits. Always applied (a fix): below 300 slots the game's own way.
    Patch("pic_full", 0x26009, bytes.fromhex("813e841f2c0173bfa1841f"), _site(PIC_FULL_SITE, 11)),
    Patch("pic_place", 0x260CC, bytes.fromhex("c45efc"), _site(PIC_PLACE_SITE, 3)),
    Patch("pic_count", 0x2612B, bytes.fromhex("8b36841fff06841f"), _site(PIC_COUNT_SITE, 8)),
    Patch("pic_fail", 0x25FD0, bytes.fromhex("b8ffff"), _site(PIC_FAIL_SITE, 3)),
    # The map opened anew (1CD61h: a new game, or a save loaded at the title) gives the slots and their room back too,
    # as an area load does (2368Eh). After RESTART the last game's pictures kept both, so the arena's found no room in
    # the store: they couldn't be read back, and figures, walls and ground went from the map. The sequel's own code
    # gives them back as the map closes. The call goes to 8 bytes of 2368Eh that did nothing (a test nobody reads):
    # push cs / call 2368Eh / jmp 24643h, the routine called there before.
    Patch("pic_restart", 0x1CD61, bytes.fromhex("9a1313"), bytes.fromhex("9ab503")),
    Patch("pic_restart_skip", 0x236CD, bytes.fromhex("7e16"), bytes.fromhex("7e1e")),
    Patch("pic_restart_flush", 0x236E5, bytes.fromhex("c45efc26837f1500"), bytes.fromhex("0ee8a5ffe9570f90")),
    # The store those pictures are kept in while out of memory has 1 MB more (sprites.STORE_SIZE), and so has the paged
    # memory it is part of. A picture past its end could not be read back, and each try kept the memory it took: over a
    # long fight with many spells every figure went from the map, and only the shadows stayed (2026-12-27). The sequel needs
    # none of it: it empties its store when a picture can't be read, and loads what is on the map again.
    Patch("picture_store_all", 0x60D8C, bytes.fromhex("00001000"), bytes.fromhex("00002000")),
    Patch("picture_store", 0x60D9D, bytes.fromhex("00500b00"), bytes.fromhex("00501b00")),
    # A thing carried out of the inventory (held on the pointer, DS:17A0h) as the screen shut: the map's pointer came back as
    # it was before (the eye, the sword, the arrow) and the first click was that pointer's, not the thing's. The routine
    # that puts the pointer back (4C25h to 11B8h) now gives the held thing's, 3, as a chest's window does when it shuts.
    # A window that opens and shuts by itself, as the line NO PATH FROM HERE, did the same to somebody who held a thing and had chosen the
    # arrow to walk with: the thing was back on the pointer, and the next quick click laid it down. So the note (4C25h) says too whether
    # a thing was held already (held_notes).
    Patch("held_pointer", 0x1D56C, bytes.fromhex("558beca1254c3b06b811740aa3b81150"),
          bytes.fromhex("a1254c") + near_call(0x1D56F, HELD_NOTES[1]) + bytes.fromhex("909090909090" "a3b81150")),
    Patch("held_pointer_end", 0x1D581, bytes.fromhex("595dcb"), bytes.fromhex("5990cb")),
    # A window opened with a thing held on the pointer (a chest, the box of a thing looked at) puts the map's pointer away
    # twice, and the second time the mode to come back to was read again, 0 by then. With the thing left in the chest, or
    # the box shut, the mode stayed 0, "a window is up": the left button did nothing on the map until a right-click. The
    # routine that puts it away now notes the mode only while there is one.
    Patch("pointer_kept", 0x1D552, bytes.fromhex("a1b811a3254c833eb8110074048916b811"),
          bytes.fromhex("a1b8110bc07407") + near_call(0x1D559, HELD_NOTES[0]) + bytes.fromhex("8916b811909090")),
    # A right-click on the page of a spell closed it and then opened another, a spell called UNKNOWN: that click turns
    # an item's page to the item's power, and a spell's page has no item (33BCh is -1), so it read the record before
    # the first one. With no item the click now closes the page, as a left-click does. Rewritten in the same bytes:
    # the item's number is read once, not four times.
    Patch("spell_page_again", 0x8B2F7,
          bytes.fromhex("8b36bc33a1bc336bc015c41e5d1603d826833f007d13a1bc336bc0158b1e5d1603d8268b07f7d8eb0fa1bc336bc015c4"
                        "1e5d1603d8268b07"),
          bytes.fromhex("8b36bc334674f24e6bc615c41e5d1603d8268b070bc07d02f7d8eb1c9090909090909090909090909090909090909090"
                        "9090909090909090")),
    # Nor has a thing that only a script uses (objects 30029 to 30999: the Staff of Parting, the Elder's Bowl) a spell with a page. A
    # click on its page went to the spell whose number stands in its record (+2, one past it), 0: UNKNOWN again. So did one on the page of
    # a thing whose power has no text (a ring's or a weapon's, 0 there too, and the Tome of Understanding's and the Manual of Quickness
    # in Action's, 0B1h and 0B2h; issue 1986). The page only closes now where +2 is 0 or 0ADh to 0C4h, as with no power (+0Fh) at all.
    # ES:BX is the item already, and AL its +2.
    Patch("script_item_page", 0x8B394, bytes.fromhex(
        "8bc66bc015c41e5d1603d826807f0f0074098a46fdb40050e9490781ff4d757d03e9460781ff17797e03e93d07eb"
        "e3"),
        bytes.fromhex(
        "26807f0f007416fec83cac72083cc4720c3cff7408fec0b40050e94707e94a079090909090909090909090909090"
        "90")),
    # ... and closing the page over CHOOSE A SPELL (creation, a new level) wrote LEVEL and EXIT in the other windows' blue (colour set 4, where this window
    # has 6). The set now goes by CHOOSE A SPELL's window (selector 418h:0, nothing while it is shut); the page's
    # own pointer (438h:0) is reached from there, 2F0h on. The redraw it calls passes over an empty pointer itself.
    Patch("spell_page_colours", 0x8B24F, bytes.fromhex("38048ec06626c706000000000000c706bc33ffff66833ea4110074156a04"),
          bytes.fromhex("18048ec06633c06626a3f00248a3bc3326833e0200011bc0d1e083c00650")),
    # CHOOSE A SPELL writes its words ("CHOOSE A SPELL," and who chooses) as it opens. LEVEL, and CANCEL in its question about spells
    # not chosen, draw the window anew without them. Both now end in the opening's own last part, called as a
    # routine (its frame made where a closed page's drawing was, drawn again at the end anyway).
    Patch("spell_words_frame", 0x85BC2, bytes.fromhex("8ec06626ff360000"), bytes.fromhex("eb0e558bece9eafc")),
    Patch("spell_words_stay", 0x85C2A, bytes.fromhex("66ff36a4119a"), bytes.fromhex("0ee896ffeb07")),
    # A member's END MOVE menu goes right of the figure, or its 146 pixels left of it where the right has no room. Left of a wide
    # figure a little left of the middle (130 to 145 pixels from the edge) it began past the screen's left edge, cut off there; and
    # with the view far from the member (Tab, then Q) past an edge altogether, where the game opens no window but waits for its
    # answer all the same (Escape gave one). The same routine and the one after it, for the menu's top (62767h: beside the figure's
    # middle, kept on the screen), in fewer bytes with one end for both: never below 0, never past the right or the bottom.
    Patch("menu_left", 0x62746, bytes.fromhex(
        "558bec8b56068b5e088b4e0a8bc203c303c13d40017e042bd1eb0203d38bc25dcb558bec568b5e068b76088b4e0a8bc1992bc2d1f88b"
        "d32bd08bc652992bc2d1f85a03d07d04"), bytes.fromhex(
        "558bec8b4e0aba40012bd18b46060346083bc27e058b46062bc1eb1c9090909090558bec8b4608d1e88b4e0abac7002bd1d1e92bc103"
        "46063bc27e028bc20bc07d0233c05dcb")),
    # A look click that picks a thing up with another on the pointer lays the held one where the new one was (73F90h). For a
    # plain item the click's code gave its top edge (6699h) for both numbers, so the held one went to the square (y, y), often
    # past a wall or off the map: lost. Now its feet's x and y (669Dh, 669Fh), as the Look box's own Take gives them (5F6E0h).
    Patch("swap_place", 0x5EEC6, bytes.fromhex("ffb799668bdec1e305ffb79966"), bytes.fromhex("ffb79f668bdec1e305ffb79d66")),
    # The map's picture drawer (0980:672Ah, 1532Ah) given a clip window with nothing in it, its right edge
    # left of its left one (the piece of view to draw again outside the view, as the view jumps with the
    # eye pointer up). A row wholly left or right of the window is skipped, but one wide enough to
    # reach past both edges was cut at both: a length below 0 (15BA0h), so tens of KB of the picture copied
    # over the row's buffer and the drawer's own code ("Null pointer assignment" or a hang, 2026-12-25: the
    # arena crowd's 108-pixel rail, a window of 188 to 135). Now such a window draws nothing: "cmp ax,[0E08h]
    # / jl" to the drawer's own way out (15829h), in place of a sum of the window's width nothing reads
    # (0E12h; the drawer's CS is its DS here, AX the right edge). Rows above or below are skipped already.
    Patch("pic_window", 0x1535F, bytes.fromhex("d1e8d1e82bc140a3120e"), bytes.fromhex("3b06080e0f8cc2049090")),
    # Cahulaks as Dark Sun's rules have them (the Loader's rule "cahulaks", RULE_CAHULAKS; each site the
    # game's with it off): the two-weapon adjustment's "two weapons ready?" (595ECh: "cmp word [bp+6],1 /
    # jle") on for them too; the attack's swing (589B6h, "mov word [bp-4],0": the off head's, the round's
    # last, its penalty); a weapon's hit that did damage (58B54h, "mov byte [bp-15h],0": the tangle).
    Patch("cahulaks_two", 0x59627, bytes.fromhex("837e06017e11"), _site(CAH_TWO_SITE, 6)),
    Patch("cahulaks_swing", 0x589B6, bytes.fromhex("c746fc0000"), _site(CAH_SWING_SITE, 5)),
    Patch("cahulaks_hit", 0x58B54, bytes.fromhex("c646eb00"), _site(CAH_HIT_SITE, 4)),
    # ... and a polearm's reach (in the same switch): the end of the combatant distance routine
    # (1A0A:2BA5h, 22045h), "mov ax,[bp-16h]" at 2211Fh: a distance of 2 made 1 for the game's melee
    # tests when the attacker's hands hold a polearm and no other weapon.
    Patch("polearm_reach", 0x2211F, bytes.fromhex("8b46ea"), _site(REACH_SITE, 3)),
    # The line test's clear line (898:00A4h, 0DE24h; its "mov ax,0" at 0DEBAh), for the attack pointer's
    # click and the computer's choice of a target: blocked for a shot at a target in no light, in
    # starlight under the open sky, by an attacker without infravision (DSCLOG's UNSEEN; Combat &
    # Tactics', Daaki's 2026-12-09; daynight.STARLIGHT)
    Patch("unseen_target", 0xDEBA, bytes.fromhex("b80000"), _site(LINE_SITE, 3)),
    # The creature size rule (RULE_SIZE): a weapon's damage line about to be drawn (7286Fh's "push word
    # [bp+12h]" at 72A8Ah, the item box's, the inventory's and the Look box's): Shillelagh's 1D6+1, AD&D's
    # against a smaller target, its 2D4 the large one; and the item box's with its dice against a large
    # target after it, made to fit before the box's INFO button (else the game's line).
    Patch("size_pre", 0x72A8A, bytes.fromhex("ff7612"), _site(SIZE_PRE_SITE, 3)),
    # AD&D's held target (RULE_HELD; each site the game's with it off): the attack's natural 20 test
    # (589E9h, "cmp word [bp-6],14h", before its JE to the hit), the hit on a helpless target too; and
    # what a helpless target takes (58B0Dh, "mov ax,[bp-4] / shl ax,1"), the damage, not x2.
    Patch("held_hit", 0x589E9, bytes.fromhex("837efa14"), _site(HELD_HIT_SITE, 4)),
    Patch("held_damage", 0x58B0D, bytes.fromhex("8b46fcd1e0"), _site(HELD_DAMAGE_SITE, 5)),
    # The monsters as the manual describes them (in the same switch; reports/group 4's research,
    # playtest/logs/2026-11-09-group-4-research.md). The kinds' properties: bit 15 a hit (the last
    # natural attack's) casting the priests' Poison (119), bit 24 the corroding touch, bit 25 disease
    # (184, 1 in 10), bit 31 a fire breath one turn in four (185, 3d6, a save halves). The Babau and the
    # Blue Slaad keep the game's corroding touch and disease, which AD&D's Blue Slaad has too: the manual's "deadly
    # poison" was theirs up to 3.0.1, and one failed save killed (Daaki's choice, 2026-12-27).
    # Kinds no creature of the game's has, for the Loader's copy of SEGOBJEX
    # (monsters.MANUAL_MONSTERS): the Styr's (38: its 3d6 fire breath; class 11 already, +1 weapons),
    # the Djinn's (39: nothing of its own; DSCLOG's DJINN_TURN its invisibility and images) and the
    # Tari's (40: disease, DSCLOG's TARI_BITE making it 1 in 20) ...
    Patch("styr_kind", _kind(38), struct.pack("<I", 0x00000601), struct.pack("<I", 0x80000400)),
    Patch("djinn_kind", _kind(39), struct.pack("<I", 0x00800020), struct.pack("<I", 0)),
    Patch("tari_kind", _kind(40), struct.pack("<I", 0x00000020), struct.pack("<I", 0x02000000)),
    Patch("tari_bite", 0x7A747, bytes.fromhex("3d0100"), _site(TARI_SITE, 3)),
    # ... the shadows "unaffected by cold-based attacks" (the greater shadow's, the manual's; the
    # shadow too, as AD&D's): class 4's first rule (0%) gets cold (4), and the greater shadow (kind 13)
    # class 4 for 11, whose 100% rule had any spell's damage hurt it in full (both: +1 weapons only)
    Patch("shadow_cold", KINDS_FILE + 0xD2 + 12 * 4, struct.pack("<H", 0x0139), struct.pack("<H", 0x013D)),
    Patch("greater_shadow_class", KINDS_FILE + 0xA8 + 13, bytes((11,)), bytes((4,))),
    # ... and their STR drain for the shadow's 2d6 cold and the greater shadow's paralysis (DSCLOG's
    # SHADOW_DRAIN), in the routine giving a hit's power (7A9A7h): "mov si,[bp+8] / mov al,[bp+0Ah]"
    Patch("shadow_drain", 0x7A9AB, bytes.fromhex("8b76088a460a"), _site(DRAIN_SITE, 6)),
    # The braxat's acid breath (acidbreath.py; none of the game's creatures has kind 18, bit 26 is its alone, and
    # nothing names power 193 or picture 2Bh): the kind keeps its class (11, +1 weapons) and the breath's bit; the
    # special actions' table (bookpowers.ACTIONS) gives that bit power 193, not Fireball; the record is
    # the Styr's breath (185: the same cone, target choice and save for half) with a green flash (8010), acid's splash
    # (8200) and sound (50h), picture 2Bh, acid (40h) and 2d10; the picture's entry is the fire breath's (28h), keyed
    # to 193, its object the green one.
    # A druid in a wyvern's shape (shapeshift.WYVERN_KIND): kind 2, which no creature has, with the wyverns' deadly sting (bit 15)
    # and not what their flying gives them, spells on the ground passing them by (bit 1); its class, all of whose damage counts
    Patch("wyvern_shape", _kind(2), struct.pack("<I", 0), struct.pack("<I", 1 << 15)),
    Patch("wyvern_shape_class", KINDS_FILE + 0xA8 + 2, bytes((2,)), bytes((0,))),
    # ... and in a mastyrial's (MASTYRIAL_KIND): kind 10, which no creature has either, with the mastyrials' sting (bit 14) and their class
    # (3: nothing from crushing weapons), but not their healing (bit 17: 3 HP twice a round), which the Loader gives once a round
    Patch("mastyrial_shape", _kind(10), struct.pack("<I", 0x10080020), struct.pack("<I", 1 << 14)),
    Patch("mastyrial_shape_class", KINDS_FILE + 0xA8 + 10, bytes((2,)), bytes((3,))),
    Patch("braxat_kind", _kind(acidbreath.KIND), struct.pack("<I", 0x3C000400), struct.pack("<I", 0x04000400)),
    Patch("acid_breath", 0x41F70 + acidbreath.POWER * 32,
          bytes.fromhex("061c000010000001000c000001ffff4dff00404cffff622bff000200001104a1"),
          bytes.fromhex("061400001000000100280000064a1f50ff0040490820622bff00400000110a81")),
    Patch("acid_breath_picture", 0x5400 + 0x3C81 * 16 + acidbreath.PICTURE_ENTRY * 18,
          bytes.fromhex("c10001d620c50001015504010200a000b0ff"),
          struct.pack("<HBH", acidbreath.POWER, 1, acidbreath.OBJECT) + bytes.fromhex("4900050355040102002800d8ff")),
    # Chill Touch (3): the game takes 1 STR off a creature that fails its save (Weakened, its handler's
    # tail, 79855h), but its record gave the effect no time (0 rounds), so it ended at once: an hour
    # (60 rounds; AD&D's lost Strength comes back a point an hour): +4..+8 "10 00 00 3C 00" made 1 x 3600
    Patch("chill_touch_time", 0x41F70 + 3 * 32 + 4, bytes.fromhex("1000003c00"), bytes.fromhex("110000100e")),
    # Blur (12): +1 on saves against magic, as Barkskin's, in the save modifiers (79D46h) at Barkskin's
    # test (79DC0h, "les bx,[bp+0Ah] / test byte [es:bx+7],2 / jz / inc si": DSCLOG's BLUR_SITE)
    Patch("blur_save", 0x79DC0, bytes.fromhex("c45e0a26f6470702740146"), _site(BLUR_SITE, 11)),
    # Fire Shield (44): +2 on saves against fire and cold (the caster already takes half from them,
    # 7B565h), at Protection from Cold's test (79E03h; DSCLOG's FSHIELD_SITE)
    Patch("fire_shield_save", 0x79E03, bytes.fromhex("f746fc0400740dc45e0a26f64704107403 83c603".replace(" ", "")),
          _site(FSHIELD_SITE, 20)),
    # Cloudkill (57): the Player's Handbook's bands (premium edition, p. 212; Daaki's card, 2027-01-02) by the level
    # its saves count (HD_SAVE's: a classless creature's hit dice): under 5 (4+1) no save (the game's "6 or less",
    # 79F95h: DSCLOG's CLOUD_SAVE_SITE), 5 a save at -4 and 6 a plain one, a failed one kills: the damage a thousand
    # times over, at least 1000 as Slay Living's, where the spell's damage keeps the save's answer (78DB6h:
    # CLOUD_KILL_SITE); 7 and up the damage, no save. Its record's -2 on the save and half the damage for one go
    Patch("cloudkill_negates", 0x41F70 + 57 * 32 + 0x12, bytes.fromhex("40"), bytes.fromhex("c0")),
    Patch("cloudkill_save_plain", 0x41F70 + 57 * 32 + 0x1F, bytes.fromhex("3d"), bytes.fromhex("21")),
    Patch("cloudkill_save", 0x79F95, bytes.fromhex("837e143975 09837efa067f0383ee64".replace(" ", "")),
          _site(CLOUD_SAVE_SITE, 15)),
    Patch("cloudkill_kills", 0x78DB6, bytes.fromhex("8846ff"), _site(CLOUD_KILL_SITE, 3)),
    # Lower Resistance (64): magic resistance 30% + 1% a caster level less (at least 0), the cast's
    # level kept in the effect (DSCLOG's ACID_ROUNDS), not halved; the cast's own check the same, the
    # two not added up (7A507h-7A527h: LOWRES_SITE)
    Patch("lower_resistance_manual", 0x7A507, bytes.fromhex(
        "f646f980740b8b46f4992bc2d1f88946f483fe40750b8a460ab400051e002946f4"), _site(LOWRES_SITE, 33)),
    # Strength (23) by the target's classes, AD&D's: warriors 1d8, priests, rogues and psionicists 1d6,
    # wizards 1d4; Cat's Grace (196) by the Tome of Magic's; a multiclass character's best die;
    # Adrenalin Control (the same code) 1d6: its "push dword 60001h" (79483h: DSCLOG's STRENGTH_SITE)
    Patch("strength_dice", 0x79483, bytes.fromhex("666801000600"), _site(STRENGTH_SITE, 6)),
    # Rainbow Pattern (50): 1 round a caster level (its record's +4 and +5: 1d3 rounds was), and
    # any damage to a creature it holds (its Paralyzed, told from Hold Person's by the effect's spell)
    # ends the hold: the start of the routine taking hit points off (585A2h: DSCLOG's RAINBOW_SITE)
    Patch("rainbow_pattern_time", 0x41F70 + 50 * 32 + 4, bytes.fromhex("3100"), bytes.fromhex("1001")),
    Patch("rainbow_pattern_damage", 0x585A2, bytes.fromhex("8b7e068b5608"), _site(RAINBOW_SITE, 6)),
    # Feeblemind (62): no psionic power works (it stopped spells only): the power check (5D59Dh), after
    # its test that the user has the power (5D5B4h: DSCLOG's PSI_SITE); Heal cures it (PROBE_CURE)
    Patch("feeblemind_psionics", 0x5D5B4, bytes.fromhex("0bc07505b000"), _site(PSI_SITE, 6)),
    # Flesh Armor (psionic 154, effect 59): its AC was 10 less the user's psionicist level, so one with none paid for AC 10,
    # no armour at all. It is the Complete Psionics Handbook's (p. 60), by the power check's d20 (Daaki's choices, 2026-12-30
    # and, for psionicists too, 2027-01-01): the check that worked (5D6F1h) gives the strength, the effect record keeps it (acid_rounds' site),
    # its upkeep's new record too (5CE2Dh), and the AC routine takes it for the level (7C650h)
    Patch("flesh_armor_roll", 0x5D6F1, bytes.fromhex("8a46ff"), _site(FLESH_ROLL_SITE, 3)),
    Patch("flesh_armor_keep", 0x5CE2D, bytes.fromhex("8bc7058a00"), _site(FLESH_KEEP_SITE, 5)),
    Patch("flesh_armor_level", 0x7C650, bytes.fromhex("8bd0b80a00"), _site(FLESH_LEVEL_SITE, 5)),
    # the walk to strike a foe: how far each free square beside it is, the shut-in ones out of reach (issue 1946)
    Patch("foe_way", 0x22409, bytes.fromhex("8946f8"), _site(FOE_WAY_SITE, 3)),
    # Biofeedback (psionic, effect 4): the game takes 2 off each blow (and any crushing, edged or
    # pointed damage) already, in its damage adjustments (79BF9h), but left none of a blow of 2 or
    # less: at least 1, as the manual's, at its "sub si,2" (79C83h: DSCLOG's BIO_SITE)
    Patch("biofeedback_least", 0x79C83, bytes.fromhex("83ee02"), _site(BIO_SITE, 3)),
    # Lend Health, Altruism and Water of Life (the giver's hit points for the target's wounds, 795A6h) on someone
    # above the maximum, as Aid and Vampiric Touch leave them: under 0 was missing, read without its sign, so
    # nothing was healed and the GIVER gained the difference. "ja" made "jg": nothing missing, nothing done
    Patch("lend_over_most", 0x795DF, bytes.fromhex("77"), bytes.fromhex("7f")),
    # Cell Adjustment (psionic 151): 1d4 HP, not 2 ("push 2 / jmp", 795A2h: DSCLOG's CELL_SITE); its
    # record already cures disease (effect -13)
    Patch("cell_adjustment_heal", 0x795A2, bytes.fromhex("6a02eb72"), _site(CELL_SITE, 4)),


    # Stinking Cloud (22): 1d4+1 rounds, not 1d6: the record's dice made 1d4, the round more by
    # DSCLOG's STINK_SITE in the time's routine (its dice are rolled with a bonus of 0)
    Patch("stinking_cloud_dice", 0x42234, bytes.fromhex("61"), bytes.fromhex("41")),
    Patch("stinking_cloud_round", 0x76D73, bytes.fromhex("c45efc"), _site(STINK_SITE, 3)),
    # Chaos (56): the save's -100 for anyone not a warrior (79F80h, "sub si,100") skipped for a
    # creature of INT 21 or more, or 4 or less, as the manual has it (DSCLOG's CHAOS_SITE)
    Patch("chaos_int", 0x79F80, bytes.fromhex("83ee64"), _site(CHAOS_SITE, 3)),
    # A classless creature (its sheet's classes, +21h..23h, all 0: an elemental, a slaad, Mastyrial,
    # the Rampager) has level 0 from the game's level routine (508h:2Ah, 5E85Fh), so Cloudkill,
    # Dismissal, Scare and Color Spray took it for a 0-level one: the save modifiers' target level,
    # "mov [bp-6],ax" (79D8Ch), made its hit dice (+24h) for it (DSCLOG's HD_SAVE)
    Patch("classless_save_level", 0x79D8C, bytes.fromhex("8946fa"), _site(HD_SAVE_SITE, 3)),
    # Color Spray (4): only creatures of more levels than the caster save, as in AD&D (-100 on
    # the save, as Chaos's and Cloudkill's): at Dismissal's test, "cmp word [bp+14h],3Ch / jnz"
    # (79F83h), which DSCLOG's SPRAY_SITE then makes itself
    Patch("color_spray_level", 0x79F83, bytes.fromhex("837e143c750c"), _site(SPRAY_SITE, 6)),
    # Hold Undead (31): only undead of no more levels (hit dice) than the caster's level, the
    # rest immune, at the undead's "test word [bp+0Eh],100h" (7A345h; DSCLOG's HOLD_HD, which
    # makes the test and its jump itself: the "hold_undead" patch above keeps it off the living)
    Patch("hold_undead_level", 0x7A345, bytes.fromhex("f7460e0001"), _site(HOLD_HD_SITE, 5)),
    # Spells that roll to hit (the Options tab's "Spells roll to hit", SPELL_TO_HIT: skipped with it
    # off). In the routine of what a spell (SI) does to thing DI (7A085h), after every immunity
    # check, "mov [bp-6],si" (7A15Ah), the spell kept for the dispatch on the table at 7A1A7h:
    # DSCLOG's SPELL_HIT rolls the caster's attack on the target for Acid Arrow, Turn Pebble to
    # Boulder, Magical Stone, Condense and the spines (180), and the touch spells on a creature of
    # another side, and on a miss puts Acid Arrow (12h) there: the table's "always hits" stub
    # (78BA0h, the overlay's first routine), its "mov ax,1" (78BA3h) DSCLOG's SPELL_STUB, then
    # answers 0, and the spell does nothing (7A0BEh)
    Patch("spell_hit", 0x7A15A, bytes.fromhex("8976fa"), _site(SPELL_HIT_SITE, 3)),
    Patch("spell_hit_stub", 0x78BA3, bytes.fromhex("b80100"), _site(SPELL_STUB_SITE, 3)),
    # Free Action (117), Remove Paralysis (105) and Protection from Paralysis (20) share one
    # handler (79406h, the spells' table at 79936h, their words at +4Ch): Slowed (47) removed, then
    # Paralyzed (34) unless the creature is Poisoned. Free Action frees the Stuck (51: Web, Solid
    # Fog, Quicksand, Entangle, Grease) too: the handler made a loop over the effects pushed on the
    # stack, through its two far calls (their segment words, which the overlay manager fixes up,
    # kept where they were), and Free Action's word pointed at a start that takes Stuck off first
    Patch("free_action_stuck", 0x79406, bytes.fromhex(
        "6a2f57" "9a4d009805" "83c404c45e0a268a4704b400a90800740 3e90b046a2257".replace(" ", "")),
        bytes.fromhex("579090" "9a4d009805" "5a583c22741cc45e0a26f6470408751 26a22ebe46a3357".replace(" ", ""))),
    Patch("free_action_loop", 0x7942A, bytes.fromhex("83c404e9fd03"), bytes.fromhex("5a586a2febd6")),
    Patch("free_action_word", 0x799A8, bytes.fromhex("6608"), bytes.fromhex("8208")),
    Patch("remove_paralysis_word", 0x799A0, bytes.fromhex("6608"), bytes.fromhex("8c08")),
    Patch("protection_paralysis_word", 0x79984, bytes.fromhex("6608"), bytes.fromhex("8c08")),
    # Webs, grease, vines and solid fog left on the map once a fight is over: its end frees the party (Stuck, 51), but
    # whoever took a step in one was Stuck again, for hours in a Web, with nobody to fight and no rest. A spell's area
    # (7607Dh: [BP+0Eh] 0 a creature walks in, 1 its turn comes, 2 it leaves) does nothing now out of a fight (the word at
    # 2B8h:19h, 0) when it is one of the four that hold (Grease, Web, Solid Fog and Entangle: 1, 9, 21 and 31 of the
    # areas' table). Made in the routine's own room: it asked for the area's kind
    # three times over. The words the overlay manager fills in (76111h, 76129h, 76151h) stay as they were
    Patch("area_holds_ask", 0x760C4, bytes.fromhex("8a460e98"), bytes.fromhex("e84c0090")),
    Patch("area_holds_kind_2", 0x7610B, bytes.fromhex("8bde6bdb12b8"), bytes.fromhex("3c027462eb28")),
    Patch("area_holds_which", 0x76113, bytes.fromhex("8ec0268a870200250f003c027518eb4e"),
          bytes.fromhex("8a460e983c02734866bb02022080eb30")),
    Patch("area_holds_kind_3", 0x76123, bytes.fromhex("8bde6bdb12b8"), bytes.fromhex("3c03744aeb10")),
    Patch("area_holds_fight", 0x7612B, bytes.fromhex("8ec0268a870200250f003c037438"),
          bytes.fromhex("26833e1900007502b003c3909090")),
    Patch("area_holds_done", 0x7614B, bytes.fromhex("8bde"), bytes.fromhex("eb24")),
    Patch("area_holds_state", 0x76153, bytes.fromhex("8ec0268a870200250f003c0275100bff750ceb0a"),
          bytes.fromhex("660fa3f3730a8cdb81ebd80b8ec3ebc8c3909090")),
    # Strength breaks through a Web (24), as the Player's Handbook has it: 3 rounds for 18 and more, 5 for 13 to 17, held
    # as before below that (Daaki's choice, 2026-12-27). Where a creature is given an effect (76442h) its entry was found
    # anew for each field; dos/web_time.asm finds it once and has the room to set the web's time by the creature's STR
    Patch("web_time", 0x764BC, bytes.fromhex(
        "8bde6bdb0ab890038a560c8ec02688970c018bde6bdb0ab890038ec02689bf06018bde6bdb0ab890038b56088ec02689"
        "9708018bde6bdb0ab890038b560a8ec02689970a018bde6bdb0ab890038a56ff8ec02688970d018bde6bdb0ab890038a"
        "56128ec02688970f01"), bytes.fromhex(
        "837e0a1890b8900375402d84028ec06bdf03268b9f370cb890036bdb3a031e65168e06671690b89003268a572280ea0d"
        "721880fa05909090b89003b8b4007303b82c0189460e83661000b890038ec06bde0a8a56122688970f019090b8900366"
        "8b4608266689870801")),
    Patch("web_time_entry", 0x7652D, bytes.fromhex(
        "745a66837e0e007c538bde6bdb0ab890038ec026c6870e0100897ef28bde6bdb0ab890038ec0268a870d018846f4"), bytes.fromhex(
        "2689bf06018a560c8a76ff8876f4b890032689970c0166837e0e007c3f897ef290b8900326c6870e010090909090")),
    # The least each score may be at creation (67399h, overlay code: for an ability, the highest
    # of the character's classes' least): the game raised each class's one prime requisite to 17
    # and every other score to one number a class (9 to 14), not the manual's requirements (a
    # gladiator's STR 13, DEX 12 and CON 15, nothing else; a druid's WIS 12 and CHA 15...). The
    # routine rewritten with the manual's table, 3 for none: dos/least_scores.asm (built with nasm
    # into these bytes, test_least_scores). Its two "mov dx,338h" stay at +1Eh and +42h, where the
    # overlay manager fixes up the segment as it loads the code.
    Patch("least_scores", 0x67399, bytes.fromhex(
        "558bec56578b7e0633f633c93bcf7d52c41e9c1103d9268a4721986bc003ba38038bd88ec2268b8780013b4608"
        "7505ba1100eb23c41e9c1103d9268a4721986bc003ba3803bb800183c30203c38bd88ec2268a07988bd03bd67e"
        "028bf2413bcf7cae8bc65f5e5dcb"), bytes.fromhex(
        "5589e5568a4e08c0e102b5038b6e06e800005e4d7825c41e9c1101eb9090ba3803268a4721986bd8032e668b40"
        "3066d3e8240f38e876dc88c5ebd888e8985e5dcb90ba38030000090000fc090000cd0f0000900000cb0fdd0e0e"
        "9000009090909090909090909090")),
    # ... and a berserk or confused party member kept the side its last turn rolled: "jmp 788BBh",
    # where an effect's end has no case of its own (DSCLOG's NS_SIDE: a charm's, the side put back)
    Patch("side_back", 0x78785, bytes.fromhex("e93301"), _site(NS_SIDE, 3)),
    # ... and a foe's XP (592B2h) was divided by the members there, dead ones too, while the award (6B817h) passed over
    # whoever wasn't up and on the party's side: that part was lost. Every living member has one now, the confused, the
    # charmed and the fallen too, and the dead's go to the others (the user's choice, 2026-12-29, as the book). DSCLOG's
    # KILL_SHARE, by NS_SIDE's site, counts the living and gives a part and how often to pay it round (a part is a signed
    # word: the 42,500 of two foes was a loss for one member alone). KILL_MARK in the frame tells the award, whose other
    # callers are the scripts', that a kill pays: then a member has a part while alive (its status under 5), unless on no
    # side (4): the arena's script (81094h) puts the party there for the opening's show, and whoever only watches a
    # fight gets nothing from it, as in the original game (issue 1970).
    # (the relocated segments of both far calls stay in their places: the first call is jumped over)
    Patch("kill_share", 0x592CE, bytes.fromhex("8bc26bc03a8b1e651603d8268b47048946fe"),
          bytes.fromhex("268b4704" "6bc047" "c4366116" "03f0")  # ES:SI the foe's sheet
          + _site(NS_SIDE, 3) + bytes.fromhex("eb05")),         # / jmp 592E5h
    Patch("kill_paid", 0x592E5, bytes.fromhex("660fbfd88b46fe6bc047c436611603f066268b4404669966f7fb8946fc33f6ff76fc56"),
          bytes.fromhex("8946fc" "c746fe") + KILL_MARK          # mov [bp-4],ax / mov word [bp-2],KILL_MARK
          + bytes.fromhex("eb11" + "90" * 17 +                  # jmp 59300h
                          "ff76fc" "8bc6" "2403" "50")),        # push the part / mov ax,si / and al,3 / push ax
    Patch("kill_rounds", 0x5930D, bytes.fromhex("83c4044683fe047cee"),
          bytes.fromhex("5959" "4e" "79ee" "90909090")),        # (the award) pop cx, pop cx / dec si / jns 59300h
    Patch("kill_living", 0x6B843, bytes.fromhex("8b46fc6bc03ac41e651603d826807f1c027e03e992008b46fc6bc03a8b1e651603d8"
                                                "268a471d98a90100767c"),
          bytes.fromhex("6b46fc3a" "c41e6516" "03d8" "268b471c" # AX the creature's status, and its side
                        "8b5e00" "36817ffe") + KILL_MARK        # mov bx,[bp] / cmp word ss:[bx-2],KILL_MARK
          + bytes.fromhex("7407" "80e401" "3c03" "eb05"         # / je / and ah,1 / cmp al,3 (the scripts': as it was)
                          "80e403" "3c05"                       # / and ah,3 / cmp al,5 (a kill's)
                          "1ac0" "90" "22c4" "767c")),          # / sbb al,al / and al,ah / jbe 6B8EBh: none
    # ... and the computer's casting gave a spell's two points both the chosen cell's middle, so its
    # walls were a single point: the four pushes (DSCLOG's NS_WALL: a wall across the line of fire)
    Patch("ai_wall", 0x5A38C, bytes.fromhex("8b46fcc1e004050800508b46fec1e004050800508b46fcc1e00405080050"
                                            "8b46fec1e00405080050"), _site(NS_WALL, 0x28)),
    # ... and a creature casts only from ten lists of the program's, by a weight a spell: one of the area editor's maps
    # can have a list of its own, the mod's spells among them (areacasts.py, DSCLOG's OWN SPELLS): the list read as its
    # spells are counted out, a spell's place in it, its weight (the choice and the aim), the aim of one for itself, and
    # the caster's step back from a foe close by, which one with a touch spell doesn't take
    *(Patch(name, at, bytes.fromhex(code), bytes((0xCD, VEC_CR_SPELLS, CAST_LIST_SITE, place)) + b"\x90" * (len(code) // 2 - 4))
      for name, at, code, place in (("own_spells_list", 0x5DB0B, "268b971001", 0), ("own_spells_find", 0x5DCBE, "807e060a7c05", 1),
                                    ("own_spells_weight", 0x5A45E, "268a840000", 2), ("own_spells_harm", 0x5A48B, "268a840000", 2),
                                    ("own_spells_aim", 0x5A4A2, "c746ea0000", 3), ("own_spells_near", 0x57AD5, "837ef6057d74", 4))),
    # ... and that look-up made the spell's number a signed byte ("cbw", its high byte 0 already), so the games' own
    # enemies never cast the two on their lists past 127, Flame Strike and Slay Living (the Options tab's box takes the two
    # off the lists in the running game: enemyspells.py)
    Patch("strong_spell_find", 0x5DCDF, bytes.fromhex("98"), bytes.fromhex("90")),
    # ... and a shop's magic items didn't shine: the map's main loop turns the palette's colour
    # cycles; a shop (opened from a conversation) runs a loop of its own and waits in the game's
    # wait for an event. The wait's test, "or di,di / jz 084Fh", and the shop's loop's, "cmp word
    # [11B2h],1" (DSCLOG's SHOP_SHINE, SHOP_LOOP: the cycles turned when due, a shop open)
    Patch("shop_shine", 0x2AFA6, bytes.fromhex("0bff74b5"), _site(SHOP_SHINE, 4)),
    Patch("shop_loop", 0x7DE11, bytes.fromhex("833eb21101"), _site(SHOP_LOOP, 5)),
    # Detonate's blast on an item (7AAEBh) left nothing in the dice log: "mov dx,0Fh / sub dx,ax",
    # the number its d20 must be under (DSCLOG's DET_ITEM: the check recorded, the game's rule kept)
    Patch("detonate_item", 0x7AB95, bytes.fromhex("ba0f002bd0"), _site(DET_ITEM, 5)),
    # Dual-classing (the Loader's rule "dual_class", RULE_DUAL_CLASS; each site does the game's compare
    # with it off: DSCLOG's DUAL_LEVEL, DUAL_PRIMES): the level DUAL needs, "cmp byte [es:bx+24h],2" in
    # the two portrait menus (70CE4h, 70F03h) and the DUAL window's class test (86F58h), 3 with the
    # rule (the manual's third level) ...
    Patch("dual_level_menu", 0x70CE4, bytes.fromhex("26807f2402"), _site(DUAL_LEVEL_SITE, 5)),
    Patch("dual_level_view", 0x70F03, bytes.fromhex("26807f2402"), _site(DUAL_LEVEL_SITE, 5)),
    Patch("dual_level_window", 0x86F58, bytes.fromhex("26807f2402"), _site(DUAL_LEVEL_SITE, 5)),
    # ... and the class test's prime requisites (86E94h), "cmp byte [es:bx+22h],0Fh" for the old class's
    # one (86EFCh) and "...,11h" for the new class's (86F31h): with the rule every prime requisite the
    # manual gives the class, 15 or more for the old, 17 or more for the new
    Patch("dual_old_prime", 0x86EFC, bytes.fromhex("26807f220f"), _site(DUAL_OLD_SITE, 5)),
    Patch("dual_new_prime", 0x86F31, bytes.fromhex("26807f2211"), _site(DUAL_NEW_SITE, 5)),
    # The party's way to another area, the region set ("mov ax,[bp+6] / mov [117Ch],ax", as the new map loads): the
    # hours between the two on the game's clock (DSCLOG's TRIP_FAR, RULE_TRAVEL)
    Patch("trip", 0x69588, bytes.fromhex("8b4606a37c11"), _site(TRIP_SITE, 6)),
    # A fire ring looked at: "push dword 80000h / call the rest / add sp,4" (its mode 0 and 8 hours) made "run script 262
    # from its start / add sp,6", the Loader's menu (camp.py: the rest, or only a wait). The call stays where it was: its
    # segment word is one the overlay manager fills in. AX is 0 there, the answer of the test for a door just before
    Patch("fire_ring", 0x62C2C, bytes.fromhex("6668000008009a2000e80583c404"),
          bytes.fromhex("6a01506806019a0100100083c406")),
    # a script's REQUEST (command 22h), its number read: recorded for the dice log (DSCLOG's REQ_SITE)
    Patch("script_request", 0x7FF42, bytes.fromhex("8b5e064b"), _site(REQ_SITE, 4)),
    # a click taking a readied spell's target, the aim check's answer: a refusal recorded (DSCLOG's AIM_SITE)
    Patch("spell_aim", 0x8455B, bytes.fromhex("83faff"), _site(AIM_SITE, 3)),
    # a creature's magic resistance against a spell, before the test for none: an Amulet of Magic
    # Resistance worn at the neck adds its 15% (DSCLOG's AMULET_MR; worldgear.py)
    Patch("amulet_resistance", 0x7A4FD, bytes.fromhex("837ef400"), _site(AMULET_SITE, 4)),
    Patch("arrow_hit", 0x58B63, bytes.fromhex("26807f0f00"), _site(ARROW_HIT_SITE, 5)),
    Patch("arrow_spell", 0x58B78, bytes.fromhex("268a4f0f"), _site(ARROW_SPELL_SITE, 4)),
    Patch("arrow_level", 0x58BE6, bytes.fromhex("6a068ac1b40050"), _site(ARROW_LEVEL, 7)),
    # The dead leave the map ("push bp / mov bp,sp" of the routine that empties their list) only once the attack is over,
    # not from inside the spell a weapon casts on its hit: that took a last foe away before its script ran, and the
    # death counted for no quest (DSCLOG's DEAD_HELD; the attack's callers, "add sp,0Ah", end the wait at the latest)
    Patch("dead_leave", 0x587A1, bytes.fromhex("558bec"), _site(DEAD_LEAVE_SITE, 3)),
    *(Patch(f"attack_over_{at:x}", at, bytes.fromhex("83c40a"), _site(ATTACK_OVER_SITE, 3))
      for at in ATTACK_OVER_SITES),
    # (the fire hurts the body as well, and the game gave the kill's experience again each time: DSCLOG's DEAD_LISTED)
    # A short jump to the next instruction distinguishes the post-damage compare from dead_listed.
    Patch("area_struck", 0x761F0, bytes.fromhex("26807f1c0174"), _site(DEAD_LISTED_SITE, 3) + b"\xeb\x00\x76"),
    Patch("dead_listed", 0x586E4, bytes.fromhex("26807f1c02"), _site(DEAD_LISTED_SITE, 5)),
    # the druid's Shapeshift (shapeshift.py)
    Patch("shape_hit_use", 0x892F3, bytes.fromhex("2680bfaf0000"), _site(SHAPE_HIT_SITE, 6)),
    Patch("shape_hit_bar", 0x55BD0, bytes.fromhex("2680bfaf0000"), _site(SHAPE_HIT_SITE, 6)),
    Patch("shape_item", 0x8B689, bytes.fromhex("980bc0"), _site(SHAPE_ITEM_SITE, 3)),
    Patch("shape_put", 0x6EF7E, bytes.fromhex("26837f1000"), _site(SHAPE_PUT_SITE, 5)),
    Patch("shape_over", 0x572AD, bytes.fromhex("be0f27"), _site(SHAPE_OVER_SITE, 3)),
    # ... and as the party leaves an area with the fight on (69487h), before the game numbers its items anew: the two words
    # it clears first (bp-4, bp-6) cleared as one
    Patch("shape_leave", 0x6948F, bytes.fromhex("c746fc0000c746fa0000"),
          _site(SHAPE_OVER_SITE, 3) + bytes.fromhex("6633c0668946fa")),
    Patch("scroll_use", 0x6D3B9, bytes.fromhex("26854710"), _site(SCROLL_USE, 4)),
    Patch("box_said", 0x8B815, bytes.fromhex("83c404"), _site(BOX_SAID, 3)),
    Patch("line_said_6E125", 0x6E125, bytes.fromhex("83c40a"), _site(LINE_SAID, 3)),
    Patch("line_said_891A4", 0x891A4, bytes.fromhex("83c40a"), _site(LINE_SAID, 3)),
    Patch("line_said_89222", 0x89222, bytes.fromhex("83c40a"), _site(LINE_SAID, 3)),
    Patch("line_said_89552", 0x89552, bytes.fromhex("83c40a"), _site(LINE_SAID, 3)),
    Patch("line_said_8968B", 0x8968B, bytes.fromhex("83c40a"), _site(LINE_SAID, 3)),
    Patch("line_said_8A940", 0x8A940, bytes.fromhex("83c40a"), _site(LINE_SAID, 3)),
    Patch("line_cleared_6C9BF", 0x6C9BF, bytes.fromhex("83c406"), _site(LINE_CLEARED, 3)),
    Patch("line_cleared_701C2", 0x701C2, bytes.fromhex("83c406"), _site(LINE_CLEARED, 3)),
    Patch("line_cleared_89595", 0x89595, bytes.fromhex("83c406"), _site(LINE_CLEARED, 3)),
    # the routine casting a spell or a power, its caster read: recorded (DSCLOG's CAST_SITE)
    Patch("spell_cast", 0x772AA, bytes.fromhex("8b4e06"), _site(CAST_SITE, 3)),
    # the game's rest (its REST and a script's request 1, past "NO RESTING DURING COMBAT"), each
    # member's turn as their slots refill: recorded as request 0 (DSCLOG's REST_SITE)
    Patch("game_rest", 0x806C3, bytes.fromhex("8bc66bc03a"), _site(REST_SITE, 5)),
    # a lasting area's rolled damage stored (76175h: SI the one in it, DI the spell): Wall of Thorns'
    # 8 + AC (DSCLOG's WALL_DMG)
    Patch("wall_damage", 0x761A9, bytes.fromhex("8946fa"), _site(WALL_DMG, 3)),
    # the start of the one-target spell damage, which lasting areas deal at each creature's turn:
    # mov si,[bp+6] (DSCLOG's WW_GATE: Whirlwind's only once a round, at its start, and as cast)
    Patch("ww_gate", 0x7617D, bytes.fromhex("8b7606"), _site(WW_SITE, 3)),
    # ... and where the routine dealing a spell's damage to the creatures it reaches (7511Bh: DI the
    # spell; a touch spell's too) has rolled it: a Wilderness Avenger's Cause Wounds 1 more a die
    # (DSCLOG's AREA_DMG and WALL_DMG's AV_CAUSE)
    Patch("area_damage", 0x754EC, bytes.fromhex("8946ee"), _site(AREA_DMG, 3)),
    # the game's own code reading a ground picture's entry from its table, "mov ax,3C81h / mov es,ax
    # / mov al,es:[bx+2]": "cmp ax,3C81h" (the segment's word kept, as DOS fixes it up) and the
    # site, AX and ES the table's segment where DSCLOG has moved it (with an entry each for Blade
    # Barrier, Wall of Thorns, Fire Seeds and Whirlwind: DSCLOG's SEG_MOVE, AREA_SITE)
    # Acid (Acid Arrow's) burning each round: in the routine adding an effect, "cmp dword
    # [bp+0Eh],-9999" (its time), an Acid's seconds made full rounds as charges, spent one a
    # round; at the burn's start, "mov si,[bp+6]"; where a spell's damage puts its effect
    # on, "cmp word [bp-1Eh],0": none during a burn; where a round starts, "cmp word [55Ah],0",
    # each creature's Acid spent; at the start of the routine spending charges, "mov di,[bp+6]":
    # Acid's spent only then (DSCLOG's ACID_ROUNDS, ACID_BURN, ACID_ONCE, ACID_ROUND, ACID_USE)
    Patch("acid_rounds", 0x76525, bytes.fromhex("66817e0ef1d8ffff"), _site(ACID_SITE, 8)),
    Patch("acid_burn", 0x78982, bytes.fromhex("8b7606"), _site(BURN_SITE, 3)),
    Patch("acid_once", 0x78DEF, bytes.fromhex("837ee200"), _site(ONCE_SITE, 4)),
    # the game's burn as a creature's turn starts ("test [bp-0Ah],2 / je +36h", 781D1h), 2d4 again in each
    # round and none for a creature that gets no turn: jumped over, ACID_ROUND's the one burn a round
    Patch("acid_turn", 0x781D1, bytes.fromhex("7436"), bytes.fromhex("eb36")),
    Patch("acid_use", 0x76808, bytes.fromhex("8b7e06"), _site(USE_SITE, 3)),
    Patch("acid_round", 0x5741D, bytes.fromhex("833e5a0500"), _site(ROUND_SITE, 5)),
    # Sunstroke's heat, burnt each round through Acid's burn: at the start of a spell's damage on a
    # creature, "mov si,[bp+0Ah]" (the spell), its spell, kind and a helpless creature's damage
    # made Sunstroke's (DSCLOG's HEAT_SITE)
    Patch("sun_heat", 0x78C24, bytes.fromhex("8b760a"), _site(HEAT_SITE, 3)),
    # a thing on the map about to be drawn: of a lasting area's copies of Whirlwind's funnel, only
    # one, at their middle (DSCLOG's DRAW_SITE)
    Patch("whirl_draw", 0x232D4, bytes.fromhex("be00008b470f"), _site(DRAW_SITE, 6)),
    # scenes and logos (the intro's too): the mouse driver's pointer shown, a click ending the scene
    # as a key does, and hidden at the scenes' end (DSCLOG's CINE_STEP, CINE_END)
    Patch("cine_step", 0x92A28, bytes.fromhex("0bd2740d"), _site(CINE_STEP, 4)),
    Patch("cine_end", 0x56BBE, bytes.fromhex("0bf67406"), _site(CINE_END, 4)),
    # each tick of a scene's wait (a still picture's hold) asks the step's check too, so a click or a
    # key ends the scene there, not after the hold (DSCLOG's CINE_WAIT)
    Patch("cine_wait", 0x927DF, bytes.fromhex("0bdb77d8"), _site(CINE_WAIT, 4)),
    # a script's song change fades the old song out over 1 second, not 5 ("push 1388h" to the music
    # routine 35D1:265h, which waits the fade out with the game held: the grey screen after the intro
    # before the main menu). Wake of the Ravager's script command for it does nothing, no wait at all.
    Patch("music_fade", 0x1FB2A, bytes.fromhex("688813"), bytes.fromhex("68e803")),
    # ... and it plays unless that very song is on. The game compared the script's song with the last one a
    # script had asked for (DS:1671h), not with the one playing (DS:3D75h, kept by the music routine; an area's
    # song doesn't touch the other): RESTART, or a party's death, runs the opening's script again, which asks
    # for the main menu's song, 17, as it did at the start, so the area's song went on over the menu and the
    # character creation. "cmp [1671h],dx" made "cmp [3D75h],dl".
    Patch("music_playing", 0x1FB1F, bytes.fromhex("39167116"), bytes.fromhex("3816753d")),
    # the pointer starts in the middle of the screen, not at its right edge, and moves as far up and
    # down as across, from the game's start (DSCLOG's MOUSE_SET, MOUSE_INIT)
    Patch("mouse_set", 0x2A912, bytes.fromhex("c7062da10000"), _site(MOUSE_SET, 6)),
    Patch("mouse_init", 0x356F5, bytes.fromhex("0bc0750b"), _site(MOUSE_INIT, 4)),
    # a game loaded with the party in one figure: "mov word [1168h],0" in the loading routine, and
    # the whole party put in view on the map as 5 does (DSCLOG's SPREAD_LOAD)
    Patch("party_spread", 0x692CE, bytes.fromhex("c70668110000"), _site(SPREAD_SITE, 6)),
    # ... and the end of the routine putting it in one figure, after a fight too (not after 6:
    # DSCLOG's SPREAD_GATHER)
    Patch("party_gather", 0x1DFE8, bytes.fromhex("c70668110000"), _site(GATHER_SITE, 6)),
    # the party walking in formation (each member's square from the leader's, by its facing): the game marks
    # only one square under a creature standing between squares (Reyhan in the sequel's Roost), so a member
    # could stop on the others, drawn into the creature (the game's bug). Around the routine moving the
    # creatures and the party ("mov di,[bp+6]" at its start, "cmp si,4 / jge" at its loop's end), all the
    # squares under such a creature's feet marked taken and cleared again (DSCLOG's FORMATION_IN,
    # FORMATION_OUT); at "mov word [1F8h],1" once a member's goal is chosen, a member the game sends to the
    # leader's square (its own taken) given the nearest free square round the leader (FORMATION_SITE)
    Patch("formation_room", 0x20C8C, bytes.fromhex("c706f8010100"), _site(FORMATION_SITE, 6)),
    Patch("formation_in", 0x206C5, bytes.fromhex("8b7e06"), _site(FORMATION_IN_SITE, 3)),
    Patch("formation_out", 0x20CDF, bytes.fromhex("83fe047d03"), _site(FORMATION_OUT_SITE, 5)),
    # the game's flip of its two screens (0980:5814): "mov ax,0A000h / cmp word [118Eh],0", where the
    # screen to show is set and the VGA not yet told; the combat log's panel put on it first, if it
    # is on the screen shown now (DSCLOG's FLIP_SITE: else the panel went from the screen at a flip)
    Patch("panel_flip", 0x14444, bytes.fromhex("b800a0833e8e1100"), _site(FLIP_SITE, 8)),
    # the view moved by the game's following a figure (2191:0BE3) and drawn by scrolling (2191:0648),
    # the panel copied along: drawn again round it at once (DSCLOG's PANEL_FOLLOW)
    *(Patch(f"panel_follow_{n}", at, bytes.fromhex("83c408"), _site(FOLLOW_SITE, 3))
      for n, at in enumerate(FOLLOW_SITES, 1)),
    # the map's walls and things drawn over its floor (1DBD:0002, after 2191:02FE or 2191:0452): the view,
    # a rectangle of it, what moved, a scroll's strips; the part drawn put through the hour's colours
    # before the game's boxes and pointer go on (DSCLOG's NIGHT_PASS, nighttint.py)
    *(Patch(f"night_pass_{n}", at, bytes.fromhex("83c408"), _site(NIGHT_SITE, 3))
      for n, at in enumerate(NIGHT_SITES, 1)),
    # ... and centred, on a thing (191F:01FF) or on (x, y) (191F:0281), at each routine's end: "mov
    # word [11B6h],0" (DSCLOG's CENTRE_THING, CENTRE_XY)
    Patch("panel_centre_thing", 0x1E869, bytes.fromhex("c706b6110000"), _site(CENTRE_THING_SITE, 6)),
    # Only the inventory supplies an outfit ID to the shared picture reader.
    Patch("inventory_figure", 0x6D5A3, bytes.fromhex("268b4718051200"), _site(INVENTORY_FIGURE_SITE, 7)),
    Patch("inventory_figure_load", 0x7303E, bytes.fromhex("66c746fc00000000"), _site(INVENTORY_LOAD_SITE, 8)),
    # a creature's small figure (the inventory's party column): each member's own walking picture
    # in their outfit, from the Loader's SEGOBJEX (DSCLOG's SMALL_FIGURE, sprites.small_pictures)
    Patch("small_figure", 0x6797A, bytes.fromhex("268b4718052000"), _site(SMALL_FIGURE_SITE, 7)),
    Patch("creation_portrait", 0x632BF, bytes.fromhex("268b4718051200"), _site(CREATION_PORTRAIT_SITE, 7)),
    Patch("creation_portrait_open", 0x65F9C, bytes.fromhex("268b4718051200"), _site(CREATION_PORTRAIT_SITE, 7)),
    Patch("panel_centre_xy", 0x1E8DC, bytes.fromhex("c706b6110000"), _site(CENTRE_XY_SITE, 6)),
    # a backstab: in the attack, "cmp word [bp+16h],1" just after the damage's roll (its dice kept),
    # and the multiplying (only the dice with RULE_BACKSTAB: DSCLOG's STAB_ROLL, STAB_TIMES)
    Patch("stab_roll", 0x58A29, bytes.fromhex("837e1601"), _site(STAB_SITE, 4)),
    Patch("stab_times", 0x58A80, bytes.fromhex("508b46fc5af7ea8946fc"), _site(TIMES_SITE, 10)),
    # Enlarge on a melee hit (7C211h, after STR's bonus): the damage x (100 + 10 a level)%, only the
    # weapon's dice with RULE_ENLARGE (DSCLOG's ENL_SITE)
    Patch("enlarge_dice", 0x7C246, bytes.fromhex("6bc00a660fbfc06683c064660fbfd6660fafc266bb640000006699"
                                                 "66f7fb8bf0"), _site(ENL_SITE, 32)),
    # a party member with CON 20 or more regenerating (227E5h), after its "div ebx" by 300 seconds:
    # AD&D's rate by CON with RULE_CON (DSCLOG's REGEN_SITE); and CON's adjustment to the
    # paralysis/poison/death save (5EA91h), none where RACE_SAVE has just given a dwarf or a halfling
    # its racial bonus (CON_SAVE)
    Patch("regen_rate", 0x228BF, bytes.fromhex("8bd16bd23a"), _site(REGEN_SITE, 5)),
    regen_dead(),
    Patch("con_save", 0x5EAA1, bytes.fromhex("8bd88a871008"), _site(CON_SITE, 6)),
    # A dwarf's or halfling's racial bonus on a save as Dark Sun's rules have it (Tables 9 and 11: by CON,
    # against rods, staves and wands, wizard spells and poison), where the game's save modifiers gave CON
    # x 2 / 7 on the paralysis/poison/death save alone: its "cmp word [bp+12h],1 / jnz" and the race's sum
    # (79F3Dh, up to the CON adjustment's "push di"; DSCLOG's RACE_SAVE, which goes on to it or past it).
    # Found by the Preserver Engine (its DwarfSaveBonusByGroup)
    # FREE_LOOK: in a fight, while a foe acts, the map dragged with the wheel held or scrolled at the screen's
    # edge, from a pass after the foe turn's own call of the game's event dispatch (2531:0707, called at 1A92Dh:
    # its "cmp word [1194h],0" at 1A935h); once moved so, the game's own moves of the view held till Space or a
    # party member's turn (its centring on whose turn it is, 191F:01FF, and its step toward a spot, 2191:0BE3:
    # DSCLOG's FL_HOLD); its centring on a spot, 191F:0281, left alone so a shot finishes its flight, and the
    # view goes back after
    Patch("free_look_wait", 0x1A935, bytes.fromhex("833e941100"), _site(FL_WAIT_SITE, 5)),
    Patch("free_look_thing", 0x1E7F2, bytes.fromhex("8b56068bda"), _site(FL_THING_SITE, 5)),
    Patch("free_look_step", 0x278FB, bytes.fromhex("8b7606"), _site(FL_STEP_SITE, 3)),
    Patch("free_look_view", 0x1AC7D, bytes.fromhex("8b56068bda"), _site(FL_VIEW_SITE, 5)),
    Patch("race_save", 0x79F3D, bytes.fromhex("837e1201752cc45ef226807f1802740726807f18067512c45ef6268a4724"
                                             "98d1e0bb070099f7fb03f0"), _site(RACE_SAVE_SITE, 41)),
    *(Patch(f"area_table_{n}", offset, bytes.fromhex("b8813c8ec0268a870200"),
            bytes.fromhex("3d813c") + _site(AREA_SITE, 7))
      for n, offset in enumerate((0x23D32, 0x23D65, 0x23EBD, 0x23EF0, 0x28092, 0x280C6))),
    # A thief's Pick Pockets button (DSCLOG's PICK POCKETS; pickpocket.py): in the USE screen's
    # routine showing the Turn Undead button, "cmp word [9B82h],0" (the element: 0, none); in
    # the button's handler, "cmp word [9CDCh],0" (pressed) as it is let go of, "mov ax,[9CDEh]"
    # once the screen is closed (the menu button lit with its icon) and "push dword 0BEFFFFh"
    # (Turn Undead readied); at the start of the routine of a click on the map with
    # the pointer for talking, "mov si,[bp+6]" (the thing clicked on)
    Patch("pp_show", 0x89979, bytes.fromhex("833e829b00"), _site(PP_SHOW, 5)),
    Patch("pp_click", 0x8959B, bytes.fromhex("833edc9c00"), _site(PP_CLICK, 5)),
    # (... and a few instructions on, "cmp word es:[19h],0": in a fight the button ends the turn, Shapeshift's its own way)
    Patch("pp_turn", 0x895D8, bytes.fromhex("26833e190000"), _site(PP_CLICK, 6)),
    Patch("pp_lit", 0x895F2, bytes.fromhex("a1de9c"), _site(PP_LIT, 3)),
    # ... and its name under the screen ("push ds / push 3262h", "TURN UNDEAD"), as the pointer is
    # on it and on a right click, and the description of its spell on the right click
    Patch("pp_text_hover", 0x89541, bytes.fromhex("1e686232"), _site(PP_TEXT, 4)),
    Patch("pp_text_info", 0x8967A, bytes.fromhex("1e686232"), _site(PP_TEXT, 4)),
    Patch("pp_info", 0x8968E, bytes.fromhex("a1de9c"), _site(PP_INFO, 3)),
    # ... and its frame lit as the pointer comes onto it and put back as it leaves, at the button's
    # own place ("push word [30F8h]", Turn Undead's, to "push word [bp-2]", the button's, as its
    # press already has it): the buttons beside it, which share its handler, light themselves
    Patch("pp_light_on", 0x89528, bytes.fromhex("ff36f830"), bytes.fromhex("ff76fe90")),
    Patch("pp_light_off", 0x8956F, bytes.fromhex("ff36f830"), bytes.fromhex("ff76fe90")),
    # ... a cleric/thief's purse beside Turn Undead, its icon let go of where the screen, closing,
    # lets go of Turn Undead's ("cmp dword [30F4h],0")
    Patch("pp_close", 0x88504, bytes.fromhex("66833ef43000"), _site(PP_CLOSE, 6)),
    Patch("pp_arm", 0x89610, bytes.fromhex("6668ffffbe00"), _site(PP_ARM, 6)),
    Patch("pp_hand", 0x5ECD8, bytes.fromhex("8b7606"), _site(PP_HAND, 3)),
    # The name table (GPLDATA's NAME chunk), loaded as the game starts and as a game is loaded:
    # the "add sp,0Ch" after reading it in (DSCLOG notes where it is; the Loader's names are in
    # the chunk, itemtables.py)
    Patch("names_fill_start", 0x566AD, bytes.fromhex("83c40c"), _interrupt(VEC_NAMES_FILL, 3)),
    Patch("names_fill_load", 0x6A5D6, bytes.fromhex("83c40c"), _interrupt(VEC_NAMES_FILL, 3)),
    # where an attack is worked out from behind / a backstab: a hidden thief's is (RULE_STEALTH)
    Patch("stealth", 0x58353, bytes.fromhex("ff76e6"), _interrupt(VEC_STEALTH, 3)),
    # the item types (IT1R), read in just before the names: the same
    Patch("types_fill_start", 0x56647, bytes.fromhex("83c40c"), _interrupt(VEC_TYPES_FILL, 3)),
    Patch("types_fill_load", 0x6A579, bytes.fromhex("83c40c"), _interrupt(VEC_TYPES_FILL, 3)),
    # the class level cap (9, or 10 with the rule): "cmp byte es:[bx+24h],9" where a character
    # goes up a level, and where View Character shows the XP for the next one
    Patch("level_up", 0x87BE6, bytes.fromhex("26807f2409"), _interrupt(VEC_LEVEL, 5)),
    Patch("level_next", 0x67D08, bytes.fromhex("26807f2409"), _interrupt(VEC_LEVEL, 5)),
    # a thief's hit dice up to 10th with that rule: "mov al,es:[bx+1]" where a new level's hit
    # points are a roll or the fixed gain, "cmp al,es:[bx+1]" where CON's bonus is counted
    Patch("hd_roll", 0x872DE, bytes.fromhex("268a870100"), _interrupt(VEC_HD_ROLL, 5)),
    # the thief skills' equipment penalty: the list of slots where anything brings it (words,
    # ended by 13: the legs, the quiver and both hands) made empty, so nothing does
    Patch("thief_slots", 0x44F70, bytes.fromhex("060001000a0003000d00"), bytes.fromhex("0d000d000d000d000d00")),
    Patch("hd_con", 0x87779, bytes.fromhex("263a870100"), _interrupt(VEC_HD_CON, 5)),
    # a thief skill: base + race + 4 a level, "mov ax,si / shl ax,2 / add dx,ax / mov si,dx"
    # (DSCLOG does it, or with the rule AD&D's table and Dark Sun's DEX adjustment, then "jc"
    # past the game's DEX formula to its armour and effects at 80386h)
    # putting a weapon in a hand on the inventory screen: "test byte es:[bx+0Fh],40h", the
    # two-handed bit, of the other hand's weapon and of the one going in (DSCLOG answers "not
    # two-handed" for a half-giant with the rule on)
    Patch("two_handed_other", 0x6F33F, bytes.fromhex("26f6470f40"), _interrupt(VEC_TWO_HANDED, 5)),
    Patch("two_handed_new", 0x6F3CC, bytes.fromhex("26f6470f40"), _interrupt(VEC_TWO_HANDED, 5)),
    # ... and of the same routine's "Cannot use two heavy weapons", "cmp word es:[bx+4],1Eh", the other hand's
    # weight (DSCLOG answers "not heavy" for the two greatweapons a half-giant Brute may hold: kits.brute_pair)
    Patch("heavy_other", 0x6F3A1, bytes.fromhex("26837f041e"), _interrupt(VEC_TWO_HANDED, 5)),
    # a spell's description read in (RESOURCE.GFF's SPIN chunk) for its box: "add sp,0Ch" after the
    # read (DSCLOG makes Flaming Sphere's Cat's Grace's with that rule)
    # the two routines that load a GFF chunk (type, number): their stack check "cmp [9Ch],sp"
    # (DSCLOG does it, and asks for Cat's Grace's icon in Flaming Sphere's place with that rule)
    Patch("chunk_load", 0x29EA7, bytes.fromhex("39269c00"), _interrupt(VEC_CHUNK_ID, 4)),
    Patch("chunk_find", 0x29E37, bytes.fromhex("39269c00"), _interrupt(VEC_CHUNK_ID, 4)),
    Patch("spell_text", 0x8C74F, bytes.fromhex("83c40c"), _interrupt(VEC_SPELL_TEXT, 3)),
    # shadows (DSCLOG's SHADOWS): the start, "push bp / mov bp,sp / sub sp,N", of the routines
    # drawing the floor of the map's view and of a rectangle of it (the shadows go on it after),
    # and of the one drawing a rectangle of the view again (made to reach as far as shadows do)
    Patch("floor_all", 0x2700E, bytes.fromhex("558bec83ec1c"), _interrupt(VEC_FLOOR_ALL, 6)),
    Patch("floor_rect", 0x27162, bytes.fromhex("558bec83ec1e"), _interrupt(VEC_FLOOR_RECT, 6)),
    # the game's bug: the rectangle routine draws its last row (its bottom, inclusive: each tile's
    # height reaches it) only when that row is not a tile's first (a multiple of 16), as its two
    # row tests, "cmp y,bottom / jl" and "jge", stop one row early; that row kept its old picture
    # under figures and walls drawn again, and the night colours (NIGHT_PASS) and shadows went
    # on it a second time: thin dark lines along the tiles' edges as the party walked. "jle", "jg".
    Patch("floor_rect_last_row", 0x271DD, bytes.fromhex("7c03e9"), bytes.fromhex("7e03e9")),
    Patch("floor_rect_last_row_loop", 0x272B0, bytes.fromhex("7d03e9"), bytes.fromhex("7f03e9")),
    Patch("redraw", 0x2475F, bytes.fromhex("558bec83ec08"), _interrupt(VEC_REDRAW, 6)),
    # ... and where the routine drawing again what moved starts to, its rectangle made:
    # "push word [bp+8] / push word [bp+6]"
    Patch("redraw_all", 0x24B18, bytes.fromhex("ff7608ff7606"), _interrupt(VEC_REDRAW_ALL, 6)),
    # the combat log's panel under the pointer (DSCLOG's PROBE_POINTER): the stack check, "cmp
    # [9Ch],sp", of the routine that draws the game's pointer (28D1:093D)
    Patch("pointer", 0x2EA55, bytes.fromhex("39269c00"), _interrupt(VEC_POINTER, 4)),
    # scrolling (DSCLOG's SCROLLING): the main loop asking where the pointer is, "call far
    # 3118:002E", its first 3 bytes (the segment after them is relocated as the game loads: A9h
    # makes the 5 a "test ax,<segment>", which DSCLOG returns past)
    Patch("scroll", 0x1CAAC, bytes.fromhex("9a2e00"), bytes((0xCD, VEC_SCROLL, 0xA9))),
    # a thing on the map drawn ("call far 1A0A:3180" in its routine, 25E0Ch; DI the thing): a hidden
    # or invisible one drawn see-through by DSCLOG (PROBE_GHOST), back past the call's segment
    Patch("ghost", 0x25EBE, bytes.fromhex("9a8031"), bytes((0xCD, VEC_GHOST, 0x90))),
    # targeting (DSCLOG's TARGETING): the start, "push bp / mov bp,sp / sub sp,10h", of the routine
    # that finds the thing under the pointer
    Patch("hit", 0x25B52, bytes.fromhex("558bec83ec10"), _interrupt(VEC_HIT, 6)),
    # the game's bug: a figure taken off the map in mid-stride has its walk played to its end first, by its
    # animation's slot (its record's +15h). As the party leaves an area that word already holds the animation's
    # number for the save, below 0, and the loop reads its steps from some other place in memory: the game's own
    # numbers all find an end there, but one of idle.SCRIPTS' may find none, and the game stood still at PLEASE
    # WAIT. "cmp word es:[bx+15h],0FFh / je" (no animation) is now "jae": a number below 0 passes the walk by
    # too. (Wake of the Ravager has a test of its own for it, "cmp ...,0 / jle" at 279FAh.)
    Patch("leave_in_stride", 0x23FCF, bytes.fromhex("26817f15ff007471"), bytes.fromhex("26817f15ff007371")),
    # the end of the routine filling an item's box: a cloak's or boots' bonus to hiding, moving silently
    Patch("item_box", 0x8C1A1, bytes.fromhex("6a00"), _interrupt(VEC_ITEM_BOX, 2)),
    # the routine drawing the item box's INFO (USEABLE BY: and the members allowed), its heading's
    # far pointer pushed: push ds / push 3493h (DSCLOG's SPELLARCHERS: for spell arrows: INFO_HEAD)
    Patch("info_head", 0x8C1E0, bytes.fromhex("1e689334"), _site(INFO_HEAD_SITE, 4)),
    # ... and that INFO named only the preservers for the Tome of Understanding and the Manual of Quickness in Action
    # (tome.py), scrolls to the game, though anyone may read them (DSCLOG's PROBE_CAN_USE lets anyone click their icon).
    # The routine's loop over the members written shorter, with room for a test of the item's spell byte (+0Fh, one past
    # TOME_SPELL or MANUAL_SPELL: B1h, B2h): for those two every member there is named.
    Patch("info_books", 0x8C1F3, bytes.fromhex(
              "33ff8bc78946feeb628bc76bc047c41e611603d826837f1000744f8bc76bc0478b16611603d0ff366316526a00ff7606"),
          bytes.fromhex(
              "31ff897efec41e61166bc74701c3268b4f10e35606536a00ff7606c41e5d166b46061501c3268a470f2cb33cfe730690")),
    Patch("info_books_next", 0x8C261, bytes.fromhex("7c99"), bytes.fromhex("7c95")),
    # an item box's value line, left out of a thing worth 1 (the game's price for what has none: a door, a key), a
    # torch's too though shops sell it for 1: the second read of the item's place in the table, still in ES:BX, gives way
    # to a test of its name (+12h, 44: the game's torches, type 43h, and the mod's), and a torch's line is drawn.
    Patch("box_torch_value", 0x8C018, bytes.fromhex("26837f060174618b46066bc0158b1e5d1603d8"),
          bytes.fromhex("26837f0601750726837f122c755a9090909090")),
    # the end of the game's thief skill routine: mov ax,si (DSCLOG adds a worn belt's bonus to
    # picking pockets and opening locks)
    Patch("belt", 0x803B2, bytes.fromhex("8bc6"), _interrupt(VEC_BELT, 2)),
    # the save/load window's events, where a key it has no use for goes to its end: jmp (DSCLOG
    # shows the next page of ten saves for PgDn, the one before for PgUp, then goes there)
    Patch("save_page", 0x74901, bytes.fromhex("e9e804"), _interrupt(VEC_SAVE_PAGE, 3)),
    # ... and Enter taken out of the window's key table (the overlay's CS:B28h, its first key Esc
    # at B26h), so it comes there too: DSCLOG goes on to LOAD (as the table did) unless the row
    # chosen in the load window has no save, as on an empty page (where the game would start a
    # new game)
    Patch("save_enter", 0x74E28, bytes.fromhex("0d1c"), bytes.fromhex("ffff")),
    # ... and where a click on a button it doesn't know goes to its end: jmp (DSCLOG: PAGE 1 to
    # PAGE 4 and QUICK, savepages.py)
    Patch("save_click", 0x74B9F, bytes.fromhex("e94302"), _interrupt(VEC_SAVE_CLICK, 3)),
    # The routine that shows a row as chosen ("mov si,[bp+6]"; a click, Up and Down call it): LOAD in use or not
    # for that row, as when the window is drawn (an empty first row left LOAD out of use on every other)
    Patch("load_pick", 0x74ED1, bytes.fromhex("8b7606"), _site(LOAD_SITE, 3)),
    # The game's own bug there: Down goes on from the last row to the first, and stopped on it even with no save there,
    # no row shown as chosen and LOAD left in use (it started a broken game). It goes on now as Up does from the last row,
    # which looks upwards for a save, once ("mov es,dx" was needless; "jz 74A21h" is "jnz 749EAh / jmp 74ACDh")
    Patch("load_down", 0x749E0, bytes.fromhex("8ec22680bf0200007437"), bytes.fromhex("26807f02007503e9e300")),
    # RESTART's title menu: the leader is the first member again (the last party's fourth stopped a smaller new one)
    title_leader(0x77F98, 0x398, 0x2C0),
    # A new party's first member leads it, whichever place they were made in
    # G and WAIT while a spell is aimed (the pointer's mode, DS:11B8h, 5)
    *guard_not_aiming(0x713EF, 0x7148B, (0x713EC, 0x71454), 0x2B8, 0x4979, 0x11B8, 0x71BA0),
    # The END MOVE window opens by itself once a turn, as soon as a member who can still strike can walk no further. A
    # member Stuck in a web had it over the map at the start of every turn, and Tab and Enter did nothing until it was
    # closed: so it looked as if the enemy beside them couldn't be struck (the playtest's, 2026-12-27). The game left it
    # out only for a member who walked up to a target (order 13h) and stands beside it. Now it stays shut while any enemy
    # stands beside them, that case too: the overlay's list of the living creatures near a thing (56DA2h: the thing, the
    # sides, the squares, where to write) is asked for one square. The call is the second of two alike before it (590B2h,
    # what the member can still do), so its segment word stays in its place; the tests between come first, and what is
    # left of the old one is never reached. With nobody beside them it opens as before, and Q opens it at any time
    Patch("end_move_waits", 0x1C84E, bytes.fromhex(
              "0bc07503e98f00ff3679499a8e00be41592501000bc0757e833ec30b017577833e7949047f700bff756c8b1e79496bdb13b8"
              "72398ec02683bfaa081375228b1e79496bdb13"),
          bytes.fromhex(
              "eb189090909090ff3679499a2500be4181c4c8000bc0757eeb460bc07478a8017574833ec30b01756d833e7949047f66eb02"
              "72390bff755e81ecc00089e0506a016a02ebc2")),
    # A dead member's number key gives them the lead no more
    dead_lead(),
    # ... and an unseen dead one takes no click meant for whoever stands behind
    fallen_no_click(),
    *lone_leader(0x54713, 0x66702, bytes.fromhex("c1e305"), 0x6695, 0x669D, 0x2C0),
    # EXIT: SAVE GAME?'s SAVE marks "quit after the save" in the word DS:54FEh (7173Ah, 6177Dh; read after a save or
    # a load at 74D33h); leaving the save window by EXIT or Esc clears it
    *save_exit_mark(0x748E5, 0x74D40, 0x74DD6, bytes.fromhex("9a2000a005"), 0x74C1C, bytes.fromhex("a3fe54")),
    # the game's thief skill check (803B8h): its chance, "mov [bp-2],ax" at 803D3h: a lock the thief
    # failed at the thief level it has now is out of reach (DSCLOG's LOCK_SITE; the Loader's locks.py)
    Patch("lock_retry", 0x803D3, bytes.fromhex("8946fe"), _site(LOCK_SITE, 3)),
    Patch("thief_skill", 0x80307, bytes.fromhex("8bc6c1e00203d08bf2"),
          bytes((0xCD, VEC_THIEF_SKILL, 0x72, 0x80386 - 0x8030B)) + b"\x90" * 5),
    # two bugs of the game's own in its routine drawing a rectangle of the view (DSUN.EXE 1DF3:142F). It draws
    # the rectangle, and the pointer on it, on the hidden page, makes a child page of the rectangle on each page,
    # copies the one to the other and takes the pointer off the hidden page again. (1) DI, the right edge,
    # is rounded up to 4 pixels and is then one past the last column: "dec" for the page drawn on, left as it is
    # for the two that are copied. A rectangle at the screen's right edge so ran to column 320, neither page could
    # be made, nothing was copied, and the pointer stayed on the hidden page, from where the next pass brought it
    # to the screen: an hourglass on the ground after a door (2026-12-24, the Far Sands' east edge). Now DI
    # is the last column: "dec di" in place of the flip wait's "pop cx", its word taken off with the next call's
    Patch("page_edge", 0x2489A, bytes.fromhex("59"), bytes.fromhex("4f")),
    Patch("page_edge_word", 0x248AA, bytes.fromhex("83c40a"), bytes.fromhex("83c40c")),
    # (2) when the first page can't be made, "jz" went to the freeing with the second's number
    # never set, and the page routine was handed whatever was on the stack. Its size, read from past
    # the pages' table, took the top of video memory's pages down into the game's code, the next
    # pages were made there, and the game crashed (the opening fight, "Null pointer assignment").
    # Now either one failing goes to where the pointer is taken off the hidden page, and the first
    # failing then past both frees (the first is -1: nothing to free)
    Patch("page_free", 0x248B3, bytes.fromhex("743b"), bytes.fromhex("7426")),
    Patch("page_free_second", 0x248CD, bytes.fromhex("7421"), bytes.fromhex("740c")),
    Patch("page_free_none", 0x248F4, bytes.fromhex("7409"), bytes.fromhex("7418")),
    *big_menu(0x61B20, 0x61B46, 0x580, 0x98, 0x616C3, 0x46F, 0x61AAB, 0x61A57, 0x61ABF, MENU_WORD),
    *menu_key(0x71669, 0x716DF, 0x712D5, 0x71C69, 0x14FB, 0x1DD0),
    spell_key(0x71BE3, 0x19D5, 0x1DD0),
    animation_key(0x71C77, 0x17FD, 0x1DD0),
    # F6 switches the animations, as the manual and the sequel have it (Daaki, 2027-01-01). Another table of keys was asked
    # first (1BC5Bh) and had F6 as well, only to draw the view again (1B81Eh), so the key never came to the map's. Its
    # place leads where a key that the table hasn't got goes (1BB92h).
    Patch("animation_key_f6", 0x1BCA7, bytes.fromhex("ae0b"), bytes.fromhex("220f")),
    menu_map_button(0x61B05, bytes.fromhex("666a016a019a7e03"), bytes.fromhex("666a006a019add07")),
    # Exit's or Saves' question left for the menu: closing it had drawn the map's button under the menu's corner again.
    # Both end in the same code, written twice (61794h, 61867h): the menu's window drawn, then its buttons. The second is now
    # the call that takes the button off (menu_map_button's; where the window's call stood, so the word the overlay
    # manager fixes up keeps its place) and a jump to the first; Exit goes there too, by a jump one byte (a nop) longer.
    Patch("menu_map_saves", 0x61867, bytes.fromhex("66ff36a4119a1806180183c4046a0566"),
          bytes.fromhex("666a006a019add07900083c406" "e91dff")),
    Patch("menu_map_exit", 0x6176F, bytes.fromhex("74073d02007410eb1c90"), bytes.fromhex("74083d02007410e9ee00")),
    *menu_map(0x618FD, bytes.fromhex("e88203"), 0x61AE3, 0x2B0),
    # a bug of the game's own (DSUN.EXE 7C593h, in the routine adding the effects' part to an AC, 434B:00F2
    # in a fight): its AC limit of an effect (5, a point better for every 3 of its levels past 5) is set
    # in [BP-4] and [BP-2] only while the creature has that effect, but read on every call. Without it,
    # whatever the stack held there decided: in DOSBox a leftover that never limited anything, under Dark
    # Sun Recompiled one that made Merzol's AC -21724 for the fight (2026-12-02). Now the limit is 7000h,
    # none, without the effect (the far call where it was, for its fix-up)
    Patch("ac_limit_unset", 0x7C593, bytes.fromhex(AC_LIMIT_SL),
          ac_limit_fixed(bytes.fromhex(AC_LIMIT_SL))),
    # the scripts' buffer (one: a script called from another is read in over it): "push dword
    # 10000", its size, as it is allocated. A script of 9800 bytes ran, one of 10000 ended with
    # "BAD GPL EXIT" (the game's largest is 9792); the Trustee's, with the questions about
    # Kalzith and Semyon, alive and dead (pensasks.py), is 11000 and some
    Patch("script_buffer", 0x6A692, bytes.fromhex("666810270000"),
          bytes.fromhex("6668") + struct.pack("<I", SCRIPT_BUFFER)),
    # The Effects screen: a click on an effect's icon ends it (DSUN.EXE 7F19Dh, its handler for the
    # selected character's effects, then the game's routine ending an effect). Only a psionic
    # power's effect (spell 8Ah-ABh, which it stops maintaining) still ends so; a spell's is left
    # on: its two "not a psionic power" jumps (to the ending) go to the handler's way out instead.
    Patch("effects_click_low", 0x7F226, bytes.fromhex("7c51"), bytes.fromhex("7c73")),
    Patch("effects_click_high", 0x7F236, bytes.fromhex("7d41"), bytes.fromhex("7d63")),
    # The ADD list with a card of the chosen character (addlist.py): the window's background drawn (its drawing
    # jumped over, DSCLOG's instead), the window made, a character read into the list, a row chosen
    Patch("list_card_draw", 0x53BA3, bytes.fromhex("6a00c45e06"), _site(LIST_CARD_SITE, 3) + bytes.fromhex("eb14")),
    Patch("list_card_open", 0x53D33, bytes.fromhex("2689160600"), _site(LIST_CARD_SITE, 5)),
    Patch("list_card_read", 0x53EBC, bytes.fromhex("268b4706"), _site(LIST_CARD_SITE, 4)),
    Patch("list_card_row", 0x545D7, bytes.fromhex("8b7606"), _site(LIST_CARD_SITE, 3)),
    # The saved characters: CHARSAVE.GFF holds each under a number, 1 to 19, and the game's
    # loops over them stop at 20 (each "cmp ...,14h" or "push 14h" a byte); its roster list is
    # made 20 long and its "too many characters" check is for 19 found. The file's own writing
    # takes any number, the roster window scrolls by the number read and party members are
    # found by their own tags, so these are all that hold it at 19.
    Patch("characters_list", 0x53CD1, bytes.fromhex("666a14"), bytes((0x66, 0x6A, CHARACTERS + 1))),
    Patch("characters_read", 0x53D02, bytes.fromhex("6a14"), bytes((0x6A, CHARACTERS + 1))),
    Patch("characters_reread", 0x543B0, bytes.fromhex("6a14"), bytes((0x6A, CHARACTERS + 1))),
    Patch("characters_roster", 0x53F43, bytes.fromhex("83fe14"), bytes((0x83, 0xFE, CHARACTERS + 1))),
    Patch("characters_delete", 0x54B59, bytes.fromhex("83fe14"), bytes((0x83, 0xFE, CHARACTERS + 1))),
    Patch("characters_save", 0x6692E, bytes.fromhex("83ff14"), bytes((0x83, 0xFF, CHARACTERS + 1))),
    Patch("characters_join", 0x67094, bytes.fromhex("837efc14"), bytes((0x83, 0x7E, 0xFC, CHARACTERS + 1))),
    Patch("characters_joined", 0x6709F, bytes.fromhex("837efc14"), bytes((0x83, 0x7E, 0xFC, CHARACTERS + 1))),
    Patch("characters_count", 0x67CBF, bytes.fromhex("83fe14"), bytes((0x83, 0xFE, CHARACTERS + 1))),
    Patch("characters_full", 0x67CC9, bytes.fromhex("83ff13"), bytes((0x83, 0xFF, CHARACTERS))),
    # Items saving against the acid and corroding touch (the game's special attacks 178, 186
    # and 187): where the weapon's routine works out the number its d20 must reach, "mov dx,8 /
    # sub dx,[bp-2]" (DSCLOG gives the easier of the game's and AD&D's, and records the check);
    # where the armour's skips the roll for armour with no magical power, "cmp word [bp-2],0"
    # (before its "jz"); and where it works out the number, "mov dx,0Ah / sub dx,[bp-2]"
    Patch("item_weapon", 0x7AABC, bytes.fromhex("ba08002b56fe"), _interrupt(VEC_ITEM_WEAPON, 6)),
    Patch("item_skip", 0x7AC45, bytes.fromhex("837efe00"), _interrupt(VEC_ITEM_SKIP, 4)),
    Patch("item_armour", 0x7AC59, bytes.fromhex("ba0a002b56fe"), _interrupt(VEC_ITEM_ARMOUR, 6)),
    # the scripts' random command (0 to N): "inc eax / mov edx,eax", N in EAX (DSCLOG records the
    # result, N and the script's position: the junk, haystack and wardrobe searches, search.py)
    Patch("script_rand", 0xB300, bytes.fromhex("6640668bd0"), _interrupt(VEC_SCRIPT_RAND, 5)),
    # View Character's "EXP:10301 (16000)": "push 10F4h", the ")" after the next level's XP (DSCLOG
    # puts the class whose next level it is before it, for more than one class: "(16000 F)")
    Patch("xp_next", 0x67DBE, bytes.fromhex("68f410"), _interrupt(VEC_XP_NEXT, 3)),
    # weapon specialization, in the routine that makes a weapon attack: "cbw / mov [bp-8],ax",
    # its attacks a round (AD&D's plain rate for a warrior's weapon of a kind not chosen, one
    # more for grand mastery; and the to-hit bonus), and "add [bp-12h],ax", the strength bonus
    # added to its damage bonus (the damage bonus, and grand mastery's larger die)
    Patch("attacks", 0x58892, bytes.fromhex("988946f8"), _interrupt(VEC_ATTACKS, 4)),
    Patch("spec_damage", 0x588F2, bytes.fromhex("0146ee"), _interrupt(VEC_SPEC_DAMAGE, 3)),
    # ... and the same on the "DAM: 1.5x1D8+4" line (View Character, the inventory screen): its
    # "mov al,es:[bx+2Ah]", with the bonus, sides and count already pushed
    Patch("dam_line", 0x72A77, bytes.fromhex("268a472a"), _interrupt(VEC_DAM_LINE, 4)),
    # ... and on a missile weapon's line (the inventory screen's "1D4"): its "mov al,es:[bx+0Bh]",
    # the weapon's own rate of fire
    Patch("missile_line", 0x729FF, bytes.fromhex("268a470b"), _interrupt(VEC_MISSILE_LINE, 4)),
    # ... and on View Character's: "mov [bp-0Eh],dx", the damage bonus it stores
    Patch("view_dam", 0x64EB6, bytes.fromhex("8956f2"), _interrupt(VEC_VIEW_DAM, 3)),
    *view_dam_sign(0x64F60, 0x0E75, b"\x4b\x32"),
    # ... and the inventory's line written with its count for one attack every other round (a
    # slowed character's 1 half: "0.5x1D8"), not as if one a round: its formatter's "cmp dx,2 /
    # jng" (no count for 2 halves or fewer) made "je" (no count for 2 alone; View Character's has one
    # always)
    Patch("dam_half", 0x72AC0, bytes.fromhex("83fa027e55"), bytes.fromhex("83fa027455")),
    Patch("can_use", 0x6EF34, bytes.fromhex("26234712"), _interrupt(VEC_CAN_USE, 4)),
    # "cmp byte [es:bx+18h],8 / jnz 6EF22h": the thri-kreen's slot tests passed by for the Chitinward (DSCLOG's KREEN_RACE)
    Patch("kreen_race", 0x6EEAE, bytes.fromhex("26807f1808756d"), _site(KREEN_RACE_SITE, 7)),
    Patch("no_cast", 0x89B84, bytes.fromhex("83c404"), _interrupt(VEC_NO_CAST, 3)),
    *ARMOUR_CASTS,
    *STATUS_WORDS,
    *DISCIPLINE_PAGE,
    Patch("text_at_edge", 0x146D1, *TEXT_AT_EDGE),
    Patch("mc_con", 0x87523, bytes.fromhex("03f8"), _interrupt(VEC_MC_CON, 2)),
    Patch("mc_uncon", 0x877DA, bytes.fromhex("2bd0"), _interrupt(VEC_MC_UNCON, 2)),
    # the creation panel's KIT pages, shown in the panel's discipline and sphere windows (weaponpages.py)
    Patch("wp_disc_win", 0x67BFB, bytes.fromhex("68c40b"), _interrupt(VEC_WP_DISC_WIN, 3)),
    Patch("wp_sphere_win", 0x6413B, bytes.fromhex("68c50b"), _interrupt(VEC_WP_SPHERE_WIN, 3)),
    Patch("wp_disc_click", 0x64311, bytes.fromhex("8b5e08"), _interrupt(VEC_WP_DISC_CLICK, 3)),
    Patch("wp_sphere_click", 0x642B0, bytes.fromhex("8b5e08"), _interrupt(VEC_WP_SPHERE_CLICK, 3)),
    Patch("wp_shown", 0x6337A, bytes.fromhex("3d0800"), _interrupt(VEC_WP_SHOWN, 3)),
    Patch("wp_class", 0x66406, bytes.fromhex("b90100"), _interrupt(VEC_WP_CLASS, 3)),
    # the level-up's weapon picks, in the psionicists' pop-up (its routine, in weapon mode)
    Patch("lv_pick", 0x87A9B, bytes.fromhex("837e080b"), _interrupt(VEC_LV_PICK, 4)),
    Patch("pk_count", 0x85F01, bytes.fromhex("8bd00bd2"), _interrupt(VEC_PK_COUNT, 4)),
    Patch("pk_win", 0x85FF4, bytes.fromhex("685d44"), _interrupt(VEC_PK_WIN, 3)),
    # (the count itself, the pop-up's button 2C37h beside EXIT, was set out of use, 1, which drew it dark on dark marble: as in use, 0)
    Patch("pk_left_seen", 0x8605B, bytes.fromhex("6a01"), bytes.fromhex("6a00")),
    Patch("pk_left", 0x8602D, bytes.fromhex("a0ec4a"), _interrupt(VEC_PK_LEFT, 3)),
    Patch("pk_title", 0x860C3, bytes.fromhex("1e682630"), _interrupt(VEC_PK_TITLE, 4)),
    Patch("pk_fill", 0x8610F, bytes.fromhex("33ff8bf7"), _interrupt(VEC_PK_FILL, 4)),
    Patch("pk_click", 0x862D4, bytes.fromhex("8b4608"), _interrupt(VEC_PK_CLICK, 3)),
    # the pop-up's event loop, each time round: the weapon window's slot the pointer is on named
    # in its lines
    Patch("pk_icon", 0x2FB74, bytes.fromhex("66268b4768"), _site(NS_IMAGE + 150, 5)),
    Patch("pk_hover", 0x85F44, bytes.fromhex("0bc07515"), bytes((0xCD, VEC_CR_SPELLS, PK_HOVER, 0x90))),
    # the weapon kinds under the selected character's effects on the Effects screen
    Patch("ef_rows", 0x7F13E, bytes.fromhex("5f5e"), _interrupt(VEC_EF_ROWS, 2)),
    Patch("hp_best", 0x87319, bytes.fromhex("8bc8"), _interrupt(VEC_HP_BEST, 2)),
    # the Tome of Understanding (tome.py), clicked as a scroll: a point of WIS
    Patch("tome", 0x8B80C, bytes.fromhex("1e684034"), _interrupt(VEC_TOME, 4)),
    # a combatant's initiative for the round: its 20 added, and a Sentinel's 2 more (kits.py)
    Patch("init", 0x5750E, bytes.fromhex("83c214"), _interrupt(VEC_INIT, 3)),
    # the end of the THAC0 routine: a kit's THAC0 (kits.thac0)
    Patch("thac0", 0x876BB, bytes.fromhex("b814002bc6"), _interrupt(VEC_THAC0, 5)),
    # the spell slot routine: a kit's slots (kits.slots), and the level an Elementalist's count from
    Patch("slots", 0x5E255, bytes.fromhex("8b46fe"), _interrupt(VEC_SLOTS, 3)),
    Patch("slot_level", 0x5E1F6, bytes.fromhex("268a4724"), _interrupt(VEC_SLOT_LEVEL, 4)),
    # a psionic power's PSP: a kit's cost (kits.psp_cost) where it's used, checked, half taken for
    # a failure, and for a defence raised
    Patch("psp_use", 0x5CBE7, bytes.fromhex("0bff7d0233ff"), _interrupt(VEC_PSP_USE, 6)),
    Patch("psp_can_use", 0x5CAA3, bytes.fromhex("268a870100"), _interrupt(VEC_PSP_TABLE, 5)),
    Patch("psp_failed", 0x5CCA2, bytes.fromhex("268a870100"), _interrupt(VEC_PSP_TABLE, 5)),
    # ... and shown under the pointer on the USE screen (its line's PSP: the kit's for the character on show)
    Patch("psp_hover", 0x890A1, bytes.fromhex("268a870100"), _site(PSP_HOVER_SITE, 5)),
    # Domination and Mass Domination cost 3, 8, 13 or 18 by their target's level, worked out as they are used, and
    # the powers' table had 0 for them: the USE screen said so, and they could be tried with no PSP. The least, 3.
    Patch("domination_least", 0x45031, b"\x00", b"\x03"),
    Patch("mass_domination_least", 0x45039, b"\x00", b"\x03"),
    Patch("psp_defence", 0x5D820, bytes.fromhex("26294702"), _interrupt(VEC_PSP_DEFENCE, 4)),
    # a psionic defence: a party member's best defence mode it knows (or Intellect Fortress lent by a
    # member a square away), at the manual's power score, picked by the game and paid for (DSCLOG's
    # PSI_DEFEND; a monster's as the game has it)
    Patch("psionic_defence", 0x5D761, bytes.fromhex("837e06047c03"), _site(PSI_DEF_SITE, 6)),
    # a cure's healing (the spells' own handler, as it goes to be healed): a Healer's and a
    # Lifebinder's (kits.cure_bonus, kits.cure_die)
    Patch("cure", 0x79619, bytes.fromhex("900e"), _interrupt(VEC_CURE, 2)),
    # a power's cost to keep it up: where it's taken, and the check whether it can be (kits.psp_cost)
    Patch("psp_keep", 0x5CE49, bytes.fromhex("268a870200"), _interrupt(VEC_PSP_KEEP, 5)),
    Patch("psp_can_keep", 0x5CB02, bytes.fromhex("268a870200"), _interrupt(VEC_PSP_KEEP_DX, 5)),
    # a creature marked hit this round (no spell till the next): not a Battle Mage
    Patch("hit_round", 0x58733, bytes.fromhex("26c684af0001"), _interrupt(VEC_HIT_ROUND, 6)),
    # the caster level routine's 7 off a ranger's level: a Seeker's 5, a Justifier's 9 (kits.py)
    Patch("ranger_cast", 0x81B6A, bytes.fromhex("83ea07"), _interrupt(VEC_RANGER_CAST, 3)),
    # The Shinobi's wizard spells (kits.py): its level, its thief level less 5, at the end of the
    # caster level routine (the spell levels it may cast; Dispel Magic) and of the routine giving
    # the level a spell is cast at (durations, damage); at a level up, CHOOSE A SPELL opened for it
    # (no preserver level), the highest spell level it may pick there and the list it picks from
    # (its own spells); a scroll of its own spells learnt once read (DSCLOG's SHINOBI_READ)
    Patch("cast_level", 0x81C06, bytes.fromhex("8b46fe"), _interrupt(VEC_CAST_LEVEL, 3)),
    Patch("spell_level", 0x5E3D1, bytes.fromhex("8bc7"), _interrupt(VEC_SPELL_LEVEL, 2)),
    # The level a spell's duration and damage take, where the game takes each class's (5E25Ch): a
    # ranger's whole (its spell levels count it 7 less), 7 less with the rule, a Seeker's 5 and a
    # Justifier's 9 (kits.spell_class_level)
    Patch("ranger_level", 0x5E3B8, bytes.fromhex("268a4724"), _interrupt(VEC_RANGER_LEVEL, 4)),
    # A kit's hit die (the Battle Mage's d6, the Arcanist's d3) where a level's die is taken from
    # the class's group, and everyone's most PSP put right where a level up sets them (PSP_SCORES); at
    # creation, the die for the most hit points a new character can have
    Patch("hit_die", 0x87308, bytes.fromhex("268a870000"), _interrupt(VEC_HIT_DIE, 5)),
    Patch("max_psp", 0x8748F, bytes.fromhex("c45ef8"), _interrupt(VEC_MAX_PSP, 3)),
    Patch("cr_die", 0x65677, bytes.fromhex("268a874a01"), _interrupt(VEC_CR_DIE, 5)),
    # The Elementalist's second sphere (kits.py): its cleric bit added where the game gives a
    # priest its spheres' spells (and where it marks them known, on making a character and when a
    # human changes class), and a spell of that sphere counted as its own sphere's where the
    # caster level and the level a spell's duration and damage take are worked out
    Patch("el_grant", 0x5E489, bytes.fromhex("33f6"), _interrupt(VEC_EL_GRANT, 2)),
    Patch("el_cast", 0x81B42, bytes.fromhex("66268b949d01"), _interrupt(VEC_EL_CAST, 6)),
    Patch("el_level", 0x5E375, bytes.fromhex("66268b9f9d01"), _interrupt(VEC_EL_LEVEL, 6)),
    Patch("el_know_new", 0x66FC9, bytes.fromhex("662685879d01"), _interrupt(VEC_EL_KNOW, 6)),
    Patch("el_know_level", 0x86E56, bytes.fromhex("662685879d01"), _interrupt(VEC_EL_KNOW, 6)),
    # ... and a Wilderness Avenger's healing spells not given where the game gives a priest its
    # spheres' spells (no caller found, as for el_grant), a spell's mask tested (DSCLOG's AV_GRANT;
    # at creation, PROBE_EL_KNOW's AV_KNOW)
    Patch("av_grant", 0x5E499, bytes.fromhex("662685979d01"), _site(AV_GRANT, 6)),
    # The classes a kit bars a human from changing to (kits.dual_banned), greyed on the DUAL window
    Patch("dual_ban", 0x866FF, bytes.fromhex("0bc0"), _interrupt(VEC_DUAL_BAN, 2)),
    # A preserver picks its two spells on CHOOSE A SPELL on changing class, as at a level up (the
    # game gives Grease and Magic Missile). A jump past the two calls, not NOPs over them: the overlay
    # manager puts a segment in each call's last word as it loads the code (OVERLAY_FIXED), and in a NOP's
    # place a word of the game's data, which then ran
    Patch("dual_spells", 0x86DE4, bytes.fromhex("6a08569a4300000583c4046a07569a4300000583c404"),
          bytes((0xCD, VEC_DUAL_SPELLS, 0xEB, 18)) + bytes.fromhex("4300000583c4046a07569a4300000583c404")),
    # A click on the Effects screen's lower panel shows the next page of the kits and weapon kinds
    Patch("ef_click", 0x7EC9E, bytes.fromhex("8b7608"), _interrupt(VEC_EF_CLICK, 3)),
    # A scroll's spell: the message once taught (a failed INT roll takes it back) and once refused
    # (a spell level full for the reader's INT)
    Patch("learn_said", 0x8B712, bytes.fromhex("1e68f133"), _interrupt(VEC_LEARN_SAID, 4)),
    Patch("learn_refused", 0x8B719, bytes.fromhex("1e680534"), _interrupt(VEC_LEARN_REFUSED, 4)),
    # AD&D's class tables (game.RULE_ADND_TABLES): the XP for the next level, at a level up and
    # on View Character; priests' THAC0; clerics', druids' and preservers' spell slots
    Patch("xp_level_up", 0x87BBB, bytes.fromhex("666bc064"), _interrupt(VEC_XP, 4)),
    Patch("xp_view", 0x67D41, bytes.fromhex("666bc064"), _interrupt(VEC_XP, 4)),
    Patch("priest_thac0", 0x876AB, bytes.fromhex("8946fe"), _interrupt(VEC_PRIEST_THAC0, 3)),
    *starting_xp(),
    # A sheet's saving throws, worked out anew (after a DUAL too), counted the old class's while its THAC0 slept: the
    # routine that lists the classes was asked for all of them. Now, as for the THAC0, for those awake.
    # DUAL of a character not yet played gives it the new class's gear: the Loader's part of that waited for, as at
    # DONE (VIEW CHARACTER, drawn next, showed the armor class without it)
    Patch("dual_gear", 0x86E8A, bytes.fromhex("8b46fe"), _site(DUAL_GEAR_SITE, 3)),
    Patch("dual_saves_sleep", 0x877F6, bytes.fromhex("6a01"), bytes.fromhex("6a00")),
    Patch("adnd_slots", 0x5E240, bytes.fromhex("900ee87d02"), _interrupt(VEC_ADND_SLOTS, 5)),
    # the leader's CHA lowers what a shop asks (game.RULE_CHA_PRICES, prices.py): the price charged,
    # the one shown under an item, and the one the list greys an item it can't afford by
    Patch("price_buy", 0x8384B, bytes.fromhex("268b4f06"), _interrupt(VEC_PRICE, 4)),
    Patch("price_shown", 0x83BB1, bytes.fromhex("268b4f06"), _interrupt(VEC_PRICE, 4)),
    Patch("price_afford", 0x8310C, bytes.fromhex("66260fbf4706"), _interrupt(VEC_PRICE_EAX, 6)),
    # The hit point bar of a creature below 0 hit points was drawn full (ElWardoLoco's finding, Preserver Engine)
    Patch("bar_below_nothing", 0x725EC, BAR_LENGTH, BAR_LENGTH_SIGNED),
    # The sequel's "area_pairs": SAVE 25 is the count of the effects, and the count of who stands in which laid area beside
    # it (DS:1E26h; the pairs are SAVE 24) was left out
    Patch("area_pairs", 0x3EA80, bytes.fromhex("02000000"), bytes.fromhex("04000000")),
    Patch("copy_source_first", 0x35EA7, COPY_OPENS, COPY_OPENS_SOURCE_FIRST),
    Patch("copy_way_out", 0x35F8F, COPY_OUT, COPY_OUT_FROM_BP),
    # No save is begun on a disk with no room for it (the sequel's 70C4Dh)
    Patch("save_needs_room", 0x6917D, *disk_checks(0x147C, 0x148F, bytes.fromhex("9a2a00d004"), 0x69211 - 0x6917D)),
    # A save that fails (no memory for its pieces, or a full disk) left the working file, DARKRUN.GFF, open (DS:13DAh 1), and
    # the next save took it for someone else's and didn't close it either. The file's list of pieces is written at the close
    # alone, so with one more thing on the ground that save said GAME SAVED and couldn't be read (played 2026-12-27: four things
    # dropped). It is closed now whatever came before, then the answers looked at (ElWardoLoco's find; the sequel's
    # 70C8Dh): "mov si,ax / push cs / call close / and si,ax / jz out"
    Patch("save_always_closed", 0x691BD, bytes.fromhex("0bc07450837efe007407900ee8bf0d8bf00bf67441"),
          bytes.fromhex("8bf00ee8c80d21c6744c") + b"\x90" * 11),
    # KEYS THAT CLOSE A BOX (playtest 2026-12-27: these closed with the mouse only, or with 1). In all three any key of 0Dh to 20h
    # is taken for Enter, Space or Escape (the others there are letters held with Ctrl); a window's routine gets a key as its
    # kind 6, the key in [bp+12h].
    # - A talk's window (its routine, 7D9BAh) looked a key up in its own table, 1 to 5, Y, N and the arrows, and dropped any
    #   other. With one reply to choose from ("Continue", a last "Goodbye.") these keys choose it, as 1 does. The room comes from
    #   writing the tests of the kind and the search shorter, and from a jump nothing went to (7DA04h).
    #   The number keys: 1 to 5 choose the lines on show, as before. The rest of a longer list, under MORE, had no key, though the
    #   log and the Journal number every reply: 6 to 9 choose those by their number now (DS:5502h, the list's first line on show, is
    #   moved so that the reply is the fifth; DS:5503h is the count), and the number pad's keys do the same as the row's. Y and N
    #   share one comparing of the question with YES and NO, which makes the room; the segment word at 7DA4Fh stays, jumped over.
    # - The Look box (its routine, 5F2B7h) took no key at all: these go to its own way out, a right-click's (5F30Ch).
    #   A key reaches a window through the screen's own routine for keys (DS:A11Bh; the map's is taken off while a window is
    #   open), so the box puts its routine there as it opens: "imul di,si,3" (DI isn't used again), and the far pointer
    #   its caller left on the stack for its button goes to A11Bh. The map puts its own back as the box closes.
    # - The defeat window (7E459h) waited for a click (110h:83Ch). It asks for the next event of any kind instead (110h:965h, as
    #   the character's screen does) and closes at any but "none" (3), so at any key.
    Patch("one_reply_keys", 0x7D9C2,
          bytes.fromhex("c746fe000033ff8b46063d01007503e9a5033d02007503e9c8003d06007403e98c038b46128946f4b90d00bb"
                        "80112e8b073b46f4740883c302e2f3e970032eff671ae96f01"),
          bytes.fromhex("31ff897efe8b4606487503e9a903487503e9ce002c0475268b4612b90d00bb7e1143432e3b07e0f974172c0d"
                        "3c1376052c2498eb5c803e0355010f846700e96d032eff671a")),
    Patch("reply_numbers", 0x7DA3F,
          bytes.fromhex("7423e92c031e68611f1e6804559a0d38000083c4080bc0740fe91503ff46feff46feff46feff46fe"),
          bytes.fromhex("7403e92c038a4612402401eb1898eb0200002c313c05720d3a06035573202c04a20255b0048946fe")),
    Patch("reply_number_keys", 0x7DDCA,
          bytes.fromhex("370e340e310e2e0e2b0e140e140e"),
          bytes.fromhex("1c0e1c0e1c0e1c0e1c0efd0dfd0d")),
    Patch("look_box_keys", 0x5F2BF,
          bytes.fromhex("837e06017503e92605837e06057403e9a1028b46083d603b7403e909058b460a8946f2b90600bb790b2e8b07"
                      "3b46f2740883c302e2f3e9ed042eff670c"),
          bytes.fromhex("8b4606480f8427052c047411480f85a2028a46122c0d3c137633e90905817e08603b75f68b460abb770bb906"
                      "0043432e3b07e0f975e42eff670c909090")),
    Patch("look_box_hears", 0x5F1CA, bytes.fromhex("83c40c66ff36a4119a1806180183c4048bde6bdb03b860038ec02680bf360c01"),
          bytes.fromhex("6bfe0366ff36a4119a1806180183c40c668f061ba1b860038ec02680bd360c01")),
    Patch("defeat_keys", 0x7E4FC,
          bytes.fromhex("168d46e450b8d8038ec06626ff3600009a3c08100183c4080bc0b8d8038ec06626833e0000007405"),
          bytes.fromhex("168d46e450b8d8038ec06626ff3600009a6509100183c4080bc0b8d803807ee403740a9090909090")),
    # - A name being typed (the inventory's, after a click on it) took Escape and did nothing with it. Escape ends the typing now
    #   and goes on to the window as if nothing had been typed: the inventory, or the SAVE window, closes, and the name stays as
    #   it was (it is written at Enter alone). The field's routine (320E3h; Enter's part 321DDh, written shorter to make room;
    #   its table of keys at 3233Dh) answers 2 for it, and the reader of keys that called it (2B13Ah) then goes on at 2B181h.
    #   Not at the creation screen's name (the field at y 7Dh), whose Escape leaves without the character: there it does nothing.
    Patch("field_escape", 0x321DD, bytes.fromhex("c45e0626f78796000800742026837f18007419ff760853900ee8460483c404c45e06268b4718a32ba1e92e01c45e0626f78796000400752ee91f01"),
          bytes.fromhex("c45e06268a879600a8087427268b4f18e321890e2ba1eb0ac45e0626807f207d741506530ee83a0483c40489f883e002e92901a804752fe9200190")),
    Patch("field_escape_key", 0x32385, bytes.fromhex("b00e"), bytes.fromhex("650e")),
    Patch("field_escape_on", 0x2B14A, bytes.fromhex("3dffff7503e93bff833e2ba1007503e954ffc45e0aa12ba126894702"),
          bytes.fromhex("407503e93dff3c03742da12ba109c07503e952ffc45e0a2689470290")),
    # A talk's answer: its row was kept only while it flashed, about 7 ms on Dark Sun Recompiled, and the Loader's Journal
    # missed one now and then (playtest 2026-12-27: 4 of 27). The game wrote its number into a local nobody reads; it is
    # added up in a byte no one uses now (game.REPLY_SUM), which stays: "mov al,[row] / add al,[first] / inc ax /
    # add [sum],al / mov byte [count],0 / mov byte [row],FFh"
    Patch("reply_kept", 0x7D9A2, bytes.fromhex("c606035500a00a1f020602558846ffc6060a1ffffec0"),
          bytes.fromhex("a00a1f020602554000063457c606035500c6060a1fff")),
    # The status under a portrait: "Feeblemind" is as wide as the place between two portraits, so two of them side by side
    # ran together (playtest 2026-12-27, the sequel's "FeeblemindFeebleminded"). Now its first six letters are copied there,
    # "Feeble" (7 with the end, 80 for any other word), the room made by not looking the creature's record up twice; the
    # Effects screen's own lines keep the whole word. DX and BX are the effect's number, as ns_entry_status has them
    Patch("status_feeble", 0x71DBB,
          bytes.fromhex("741e6a508bc76bc03a8b1e651603d8268a471c98c1e0028bd866ffb7dc11eb28"
                        "57900ee87900598bd00bd275096a5066ff36e011eb126a508bda"),
          bytes.fromhex("74136a50268a471c98c1e00289c366ffb7dc11eb33570ee885005989c289c309"
                        "db75096a5066ff36e011eb1c80fb1375046a07eb056a50909090")),
    # A stack bought: its price times its count, worked out in a word ("mov ax,cx / imul bx / movzx eax,ax",
    # 838ACh for the test against the party's money, 838C1h for the charge, and "imul dx" at 83C0Fh for the
    # price under it, sprintf's "%d$"): a total past 65,535 was charged what was left of it, and one past
    # 32,767 shown below 0. Now the 32 bits (mul bx: DX:AX, made EAX) for the charge, and for the price
    # shown "mul cx" (one item: "mov ax,cx / xor dx,dx", the list's jz at 83BE5h sent there) and DSCLOG's
    # PRICE_LINE writing DX:AX as "<number>$", then a jump past the sprintf (its far call left in place)
    Patch("stack_cost_test", 0x838AC, bytes.fromhex("8bc1f7eb660fb7c0"), bytes.fromhex("8bc1f7e352506658")),
    # ... The charge itself comes after the thing is given (839A2h, which leaves with the zero flag set only when the
    # game's table of things was full and nothing was given): a refused purchase kept the money (ElWardoLoco's find;
    # the sequel's purchase_refused). EAX holds the 32-bit cost from the test above
    Patch("purchase_refused", 0x838C1, bytes.fromhex(
        "8bc1f7eb660fb7c0bac0028ec26626290657039a6b0078051e68e12e9a7000780583c40456900ee8b70059eb"), bytes.fromhex(
        "6650560ee8da0059bac0028ec266587428eb119a6b0078051e68e12eeb1300780583c404662629065703ebe7")),
    # Two of ElWardoLoco's. A save file numbered 11 to 99, put in by hand, was read into a place past the list's ten
    # (743E2h), over the window's own words and what lies after them: such a file is passed over now ("jl" on a number
    # below 0 made "jae" on the list's length)
    Patch("save_list_ten", 0x744B9, bytes.fromhex("0bf67c3a"), bytes.fromhex("3bf7733a")),
    # ... and whether the outline flashes round the one whose turn begins (57797h, not under Computer Control) was asked
    # of the record with that creature's thing number, not of its own record ([di])
    Patch("turn_outline", 0x57797, bytes.fromhex("8bc6"), bytes.fromhex("8b05")),
    Patch("stack_price_one", 0x83BE5, bytes.fromhex("742c"), bytes.fromhex("7428")),
    Patch("stack_price_line", 0x83C0B, bytes.fromhex("508bc15af7ea8bc8511e68f82e"),
          bytes.fromhex("f7e1eb048bc131d2") + _site(PRICE_LINE, 3) + bytes.fromhex("eb0d")),
    # STORE and RECALL on the creation screen (rollstore.py): the screen's click routine looking up
    # its buttons
    Patch("roll_store", 0x6625D, bytes.fromhex("b91600"), _interrupt(VEC_RS_CLICK, 3)),
    # the view in a fight (a switch, CAMERA): the routine moving a fight's figure a step (0AC0:C7B3)
    # had the view follow it, a step of the view's each time it came near an edge (2191:0BE3h, the
    # map's own walking's too: its margins at DS:2F6Fh); now only when the figure is off the screen
    # (0AC0:AC7Ah, the game's own test), the rest as it was (a monster only while the game shows
    # monsters' moves, ES:19h); out of a fight (IN_COMBAT, DS:1168h, 0: the arena's opening, where
    # the party walks out of the view) as the game has it. The figure's spot pushed straight, in
    # the same 54 bytes; "mov ax,377Eh" stays at 0AC0:CA15h, its segment one DOS relocates as the
    # game loads (RELOCATED).
    Patch("camera_still", 0x1C9F2,
          bytes.fromhex("8b1e7949c1e3058b879d668946fc8b1e7949c1e3058b879f668946fa833e7949047e0db87e378ec0"
                        "26833e1900007439ff76faff76fc"),
          bytes.fromhex("8b1e7949833e681100740a530ee878e25b09c07554c1e30581fb80007e129090909090b8"
                        "7e378ec026833e190000743966ffb79d6690")),
    # a new race or sex on the creation screen: "add sp,6" after the call that gives the default
    # class, where the panel is set right for it (DSCLOG opens the disciplines' window again)
    Patch("race_panel", 0x63403, bytes.fromhex("83c406"), _interrupt(VEC_RACE_PANEL, 3)),
    # the item box's "AC BONUS:": "mov al,es:[bx+12h]", the type's AC (a helm's AC 1 with the rule,
    # set there as the AC routine sets it, for a helm not worn yet)
    Patch("box_ac", 0x8C15A, bytes.fromhex("268a4712"), _interrupt(VEC_BOX_AC, 4)),
    # the game's timer handler (IRQ 0), its first instruction: inc word cs:[0004h] (DSCLOG does
    # it, and notes now and then where the game was, for the Loader's freeze report)
    Patch("tick", 0x3925C, bytes.fromhex("2eff060400"), _interrupt(VEC_TICK, 5)),
    # the routine giving a hit's special effects, where a person who isn't a thri-kreen has none:
    # jmp to its end (DSCLOG queues a Poisoner's poison on each hit, then jumps)
    Patch("poison", 0x7A6DD, bytes.fromhex("e9e500"), _interrupt(VEC_POISON, 3)),
    # the routine finding a missile weapon's ammunition, where it keeps the ammunition's plus:
    # mov es:[0006h],al (DSCLOG makes a Spellarcher's arrows 1 better, at least +1)
    Patch("arrow", 0x58D27, bytes.fromhex("26a20600"), _interrupt(VEC_ARROW, 4)),
    # the weapon attack routine: a shot's attacks cut to the arrows left (mov [bp-8],dx), and the
    # attacks made compared with the round's as it ends (cmp ax,[bp-8]): a party member whose
    # quiver runs dry keeps its turn while attacks are left (DSCLOG's AMMO_CAP, AMMO_TURN)
    Patch("ammo_cap", 0x5899A, bytes.fromhex("8956f8"), _site(AMMO_CAP_SITE, 3)),
    Patch("ammo_turn", 0x58C38, bytes.fromhex("3b46f8"), _site(AMMO_TURN_SITE, 3)),
    # F10 in a fight (1B83Ah): its standing-still test and the jump to the move taken back, "or ax,ax /
    # jz 1B872h": made only for a member neither Paralyzed nor Stuck (DSCLOG's F10_PIN)
    Patch("f10_pin", 0x1B86B, bytes.fromhex("0bc07403"), _site(F10_PIN_SITE, 4)),
    # the save routine (877EBh, at a level up): a class group's 1st-level save, "mov al,es:[bx+6Ch]", the
    # Player's Handbook's plus the game's improvement, so its sum is the Handbook's save; the game's held
    # a save at its table's last row (a warrior 11/11/11/13/11 from 9th level; DSCLOG's SAVE_BASE)
    Patch("save_table", 0x878F7, bytes.fromhex("268a876c00"), _site(SAVE_BASE_SITE, 5)),
    # the attack command's tests of its target still Okay after the attacks (cmp byte es:[bx+1Ch],1):
    # for that member, as fallen, so its turn goes on to ready arrows (DSCLOG's AMMO_OKAY)
    *(ammo_okay(n, offset, jump, _site(site, 5))
      for n, ((offset, site), jump) in enumerate(zip(AMMO_OK_SITES, (0x74, 0x75, 0x74)), 1)),
    # the sphere menu after DUAL to a cleric, druid or ranger, its answer compared: cmp ax,1 (DSCLOG
    # makes it WATER ONLY for a Healer, when the DUAL window opens, and its answer water)
    Patch("sphere", 0x86BC3, bytes.fromhex("3d0100"), _interrupt(VEC_SPHERE, 3)),
    # the overlay manager's buffer (twice the largest overlay, 32,992 bytes, the game's for good):
    # call far farmalloc becomes "int / test ax,imm16", the call's segment, which DOS relocates,
    # the test's word (DSCLOG gives a block it has kept in upper memory, else calls farmalloc): the
    # game's heap, in the 640 KB, that much bigger
    Patch("overlay_umb", 0x3C68C, bytes.fromhex("9a31120000"), bytes.fromhex("cd%02xa90000" % VEC_OVR_BUF)),
    # ... and its music buffer (12,001 bytes, from its start to its end): the C library's farmalloc,
    # farfree and farrealloc (load:1231h, 1127h, 138Eh) start "push bp / mov bp,sp", which DSCLOG's
    # PROBE_HEAP does itself, giving that one block from upper memory and never letting the library
    # free or grow it
    Patch("heap_malloc", 0x6631, bytes.fromhex("558bec"), _interrupt(VEC_HEAP, 3)),
    Patch("heap_free", 0x6527, bytes.fromhex("558bec"), _interrupt(VEC_HEAP, 3)),
    Patch("heap_realloc", 0x678E, bytes.fromhex("558bec"), _interrupt(VEC_HEAP, 3)),
    # the page flip's wait for the vertical retrace, none with a full screen up (DSCLOG's PROBE_FLIP)
    Patch("flip_wait", 0x1445F, bytes.fromhex("0ee811d2"), _interrupt(VEC_FLIP, 4)),
    # a steady pace on the map (a switch, STEADY_PACE: DSCLOG's STEADY PACE): the map's frame's
    # "call far 1DF3:26DC" (everything a step) and "call far 1DF3:15EA" (what moved drawn, the page
    # flipped), their first 3 bytes (the segments after them are relocated: A9h makes each a "test
    # ax,<segment>", which DSCLOG returns past); a frame drawn late leaves the next undrawn
    Patch("pace_pass", 0x1E901, bytes.fromhex("9adc26"), bytes((0xCD, VEC_PACE_PASS, 0xA9))),
    Patch("pace_draw", 0x1E946, bytes.fromhex("9aea15"), bytes((0xCD, VEC_PACE_DRAW, 0xA9))),
    # A new preserver picks its spells on CHOOSE A SPELL at creation (the game gives Grease, Magic
    # Missile and more by its level)
    Patch("cr_spells", 0x66F2D, bytes.fromhex("8b46fe"), _interrupt(VEC_CR_SPELLS, 3)),
    # ... and a new warrior its weapon specs on the weapon window (DSCLOG's CR_WEAPONS), once DONE
    # has closed the screen's windows (their memory free for it): pop cx / push si / nop
    Patch("cr_weapons", 0x666DF, bytes.fromhex("595690"), _site(CR_WEAPONS, 3)),
    # ... and every new member its psionic powers on the psionicists' pop-up (DSCLOG's PSI_GRANT,
    # PSI_ASK from CR_WEAPONS): the game's grants from its table (the routine 66CF1h) give only Mind
    # Blank, each other power a pick ("cmp dx,-1", its "jz" kept); the pop-up's list leaves out the
    # powers known ("or ax,ax / jz"), and its discipline button keeps one not a psionicist to its
    # own ("inc byte [bx-631Eh]")
    Patch("psi_grant", 0x66DDE, bytes.fromhex("83faff"), _site(PSI_GRANT_SITE, 3)),
    Patch("psi_list", 0x86143, bytes.fromhex("0bc07423"), _site(PSI_LIST_SITE, 4)),
    Patch("psi_cycle", 0x8631A, bytes.fromhex("fe87e29c"), _site(PSI_CYCLE_SITE, 4)),
    # Creation's scores and hit points as rolled (game.RULE_ROLLED): a score click kept to the
    # die's total, a hit point click doing nothing, the die's total kept as its three loops set
    # CHR, and the totals drawn under CHR. No vectors are left: these share VEC_CR_SPELLS, the
    # INT followed by the site's number (DSCLOG's RL_*) where cr_spells's has its NOP.
    Patch("rl_score", 0x655C6, bytes.fromhex("8a46fe"), bytes((0xCD, VEC_CR_SPELLS, RL_SCORE))),
    Patch("rl_hp", 0x63A49, bytes.fromhex("0346fe"), bytes((0xCD, VEC_CR_SPELLS, RL_HP))),
    Patch("rl_roll_4", 0x65944, bytes.fromhex("26884722"), bytes((0xCD, VEC_CR_SPELLS, RL_ROLL, 0x90))),
    # The creation screen starts with nothing chosen (Daaki, 2026-12-06): no class, discipline,
    # sphere or kit marked by itself. The game put in a fighter with P-KINESIS as the screen opened
    # and at a new race or sex ("push 3" before its two calls to 63C95h: class 0, none; DS:4980h, the
    # disciplines marked, 80h: none), and the first sphere at a click on a cleric, druid or ranger
    # (DS:4982h). DSCLOG puts no kit (KIT_OPEN).
    Patch("cr_blank_open_disc", 0x65CB1, bytes.fromhex("c70680498000"), bytes.fromhex("c70680490000")),
    Patch("cr_blank_race_disc", 0x633B0, bytes.fromhex("c70680498000"), bytes.fromhex("c70680490000")),
    Patch("cr_blank_open_class", 0x660E0, bytes.fromhex("6a03"), bytes.fromhex("6a00")),
    Patch("cr_blank_race_class", 0x633FC, bytes.fromhex("6a03"), bytes.fromhex("6a00")),
    Patch("cr_blank_cleric_sphere", 0x634E6, bytes.fromhex("c70682498000"), bytes.fromhex("c70682490000")),
    Patch("cr_blank_ranger_sphere", 0x63527, bytes.fromhex("c70682498000"), bytes.fromhex("c70682490000")),
    Patch("cr_blank_druid_sphere", 0x63568, bytes.fromhex("c70682498000"), bytes.fromhex("c70682490000")),
    # A psionicist taken back: none of its three disciplines left marked, all three open to a click. The
    # game marked P-KINESIS again and put the other two out of use (a click on P-KINESIS freed them); with
    # only the mark left out, all three stood out of use with nothing to click (Daaki, 2026-12-27). And a
    # cleric or druid kept all three: the spheres' window opening (640E4h) reads the marks still on the
    # disciplines'. So: DS:4980h 0, the disciplines' window (DS:0EA2h, when up) cleared (63F85h), then the
    # spheres (640E4h) for a cleric or druid, else the disciplines (641B9h), as the game had it. It ends
    # before the old loop's far calls (6362Ah on), whose segments the overlay manager still fills in.
    Patch("cr_blank_psi_disc", 0x635CC, bytes.fromhex(
        "c7068049800068d20766ff36a411900ee8d80a83c4060bc0751468d30766ff36a411900ee8c40a83c4060bc0"
        "7408900ee8e50ae99200900ee8b20bc706ae498000bef60733ffeb7aa1ae498506804975676a0366"), bytes.fromhex(
        "c7068049000066833ea20e0074126668f607f80766ff36a20e0ee89c0983c40868d20766ff36a4110ee8bf0a"
        "83c40608c0751a68d30766ff36a4110ee8ac0a83c40608c075070ee8a30be97b000ee8c70ae97400")),
    # ... and the die rolls the six scores with no class too (the game's die rolled them in one of
    # three loops, by how many classes, and with none only the age): the classes' count worked out
    # (DS:63B32h's mask: its bits counted into [BP-2], free till 659C5h) and the one-class loop run
    # with it (its "push 1" made "push word [bp-2]"; its jump back one byte earlier). LEAST_SCORES
    # gives 3 for no class. The other two loops are no longer reached: their room is CR_READY's.
    Patch("cr_roll_any", 0x65909, bytes.fromhex("3d0400740d3d0600743d3d0700746de99d0033f66a01"),
          bytes.fromhex("33f633d2d1e813d60bc075f88956fe90909090ff76fe")),
    Patch("cr_roll_any_loop", 0x6594C, bytes.fromhex("7ccf"), bytes.fromhex("7cce")),
    # ... and DONE does nothing till a class, a discipline and, for a cleric, druid or ranger, a
    # sphere are chosen (the game's DONE made a fighter with P-KINESIS of none): the click
    # routine's table sends DONE (7D0h) to CR_READY, in the room of the die's two loops left
    # (their far calls' bytes kept, where the overlay manager fixes up the segments), which goes on
    # to DONE's code (662E5h) or to the routine's end (66377h), as for a button not its own.
    Patch("cr_ready", 0x65950, bytes.fromhex(
        "33f66a02c41ea01103de268a4722505756c41e9c11268a472198509ac000380583c40ac41ea01103de268847"
        "224683fe067ccfeb3333f66a03c41ea01103de268a4722505756c41e9c11268a472198509ac000380583c40a"
        "c41ea01103de268847224683fe067ccf"), bytes.fromhex(
        "c41e9c1126807f2100742c833e8049007425833e824900751beb059ac0003805b90300268a4721fec83c0176"
        "0a3c06740643e2efe95e09e9ed09ff368249833e9c0eff7406c70682490000e98f1790909ac0003805833e9c"
        "0eff7505a3824930c9880eae49e9d017")),
    Patch("cr_ready_done", 0x663D7, bytes.fromhex("650e"), bytes.fromhex("d004")),
    # ... and DONE is out of use for a ranger without a sphere, as for a cleric or druid (66423h: the classes 1 and 2, and 7 too): it
    # was lit and did nothing (2026-12-27)
    Patch("cr_done_ranger", 0x66423, bytes.fromhex(
        "c41e9c1103d826807f2101740d8b1e9c1103d826807f2102750cba0100833e824900750233c9"), bytes.fromhex(
        "c41e9c1103d8268a5f2180fb077407fecb80fb027310ba0100833e824900750233c990909090")),
    # ... and once DONE has begun, a click is no button's of the screen under its windows. A click inside a pick window as it
    # closed ("... IS LEARNED!") waited and went to the screen: over the die it rolled the finished character again, its hit points
    # added to those it had and its kit gone (2026-12-27). DONE's start (6649Ch) marks it, FEh in DS:0046h, and the screen's own
    # handler (6620Eh) takes no click and no key then (its Escape drops the character). Its opening (message 1) puts FFh there, but isn't sent for
    # every board, so DONE's end takes the mark back itself (cr_done_over), or the next character's board took no click. The byte is the CR of the C library's "Null
    # pointer assignment", printed only as a broken game quits. The write that makes room, FFh to DS:1A58h (the colour behind
    # the hit points' letters), changed nothing: it is FFh from the start. The handler's choice by message is the game's, shorter.
    Patch("cr_done_begun", 0x664AC, bytes.fromhex("c606581aff"), bytes.fromhex("c6064600fe")),
    Patch("cr_done_clicks", 0x66214, bytes.fromhex("8b46063d0100740d3d020074363d0600740fe94e01c706da110000b8ffffe96201"),
          bytes.fromhex("8b4606487509a3da1148a24600c9cb803e4600fe0f8469014874282c04750a9090")),
    # (DONE's end, as its windows go: the disciplines' window, DS:0EA2h, forgotten a word at a time, with DS:0046h; the room
    # from the "add sp,6" done by the next one)
    Patch("cr_done_over", 0x665DE, bytes.fromhex("83c40666c706a20e00000000"), bytes.fromhex("6633c066a3a20ea246009090")),
    Patch("cr_done_over_stack", 0x665F6, bytes.fromhex("83c406"), bytes.fromhex("83c40c")),
    # (... and the board itself. DONE closes what DS:11A4h points to, the window on show; but a preserver's CHOOSE A SPELL, inside
    # DONE, had put itself there and left 0. The board stayed in the list of windows with the map drawn over it: made in the
    # middle of a game, no click walked the party again, and one on DONE's place began DONE anew (2026-12-27). The list's
    # first window, far DS:A12Fh, is the board there, its two panels just closed)
    Patch("cr_done_board", 0x66604, bytes.fromhex("66ff36a411"), bytes.fromhex("66ff362fa1")),
    # A new character's sheet starts as a copy of the last one's (DS:119Ch; DONE leaves it there), and the opening sets it back
    # field by field (65C85h), but not +45h: a preserver made after another was taken to know the mod's new spells that one had
    # learned, and they weren't in its list (2026-12-27). The byte is cleared too, the others written in pairs for the room.
    Patch("cr_blank_new_spells", 0x65C85, bytes.fromhex(
        "26c647180126c647190126c74708000026c6471a056626c7070000000026c647210026c647220026c6472300"), bytes.fromhex(
        "26c74718010126c74708000026c6471a056626c7070000000026c74721000026c647230026c6474500909090")),
    # The new character's creature starts as a copy of its party slot's, whose status (+1Ch) the opening left: NEW in the place of a
    # member who had died made one marked dead till the first step on the map, and CHOOSE A SPELL (85595h: none from 5 up) closed
    # at once, the spells the game's own choice (2026-12-27). The status is cleared too; the hit points' three words are written
    # by STOSW for the room.
    Patch("cr_new_alive", 0x65CF1, bytes.fromhex("26c747080f2726c7470a0f2726c7470c0f27"),
          bytes.fromhex("578d7f08b80f27ababab5f26c6471c009090")),
    # The rows marked on a page of the creation screen (63EFAh: the window, its first and last row), as a mask: the spheres' page
    # left with an Elementalist's two marks gave both, and DONE took the first of them for the cleric's own, so the
    # character could have one sphere twice and lose the other (2026-12-27). The row of the second sphere (the sheet's +45h, 1 to 4 for
    # 7FAh to 7FDh; the disciplines' 7F6h to 7F8h are never it) isn't counted. The mask is kept on the stack, not in DS:49ACh/49AEh.
    Patch("cr_marked_first", 0x63F0D, bytes.fromhex(
        "c706ae498000c706ac4900008b760aeb30168d46fe50660fb7c6665066ff7606"), bytes.fromhex(
        "6a006800018b760a4e9090909046d17ef8168d46fe50660fb7c6665066ff7606")),
    Patch("cr_marked_second", 0x63F32, bytes.fromhex(
        "83c40c837efe02750aa1ac490b06ae49a3ac49a1ae49d1f8a3ae49468b460c403bc677c8a1ac49"), bytes.fromhex(
        "83c40c837efe027516c41e9c118bc62cf926324745a80774068b46f80946fa3b760c72c4585890")),
    # ... and the die (its hit points copied back from the party's stand-in, 670F8h, which EDIT uses to
    # load a member too) worked the sphere chosen out again from the class there: none chosen came back
    # as the first (AIR). For a new character (DS:0E9Ch FFFFh) the sphere marked is kept: "mov word
    # [4982h],0" (67127h) and "mov word [49AEh],80h" after the classes' loop (67182h) go to two pieces of
    # CR_READY's room (the mask pushed, then put back; EDIT's still worked out as the game does).
    # What follows works the disciplines' marks out of the member's own (a table, slot by slot): for a new character it
    # starts from 0, not 80h (CL), and finds none, since after RESTART the table still holds the last party's (2026-12-27).
    Patch("cr_keep_sphere", 0x67127, bytes.fromhex("c70682490000"), bytes.fromhex("e960e8909090")),
    Patch("cr_keep_sphere_back", 0x67182, bytes.fromhex("c706ae498000"), bytes.fromhex("58b180e91de8")),
    # the creation screen's ability labels (STR: to CHR:, 6511Fh) in its own white (34h): the
    # routine prints them in the colour the last screen left (DS:326Eh: a character screen's
    # yellow, 2Fh), and the creation screen never sets it before they're drawn. The inventory
    # screen draws its labels with the same routine, in the yellow it sets: DSCLOG sets the white
    # only for labels at the creation screen's place (CR_LABELS)
    Patch("cr_labels", 0x65125, bytes.fromhex("8bdec1e302"), _site(CR_LABELS, 5)),
    Patch("rl_sum", 0x65185, bytes.fromhex("83c404"), bytes((0xCD, VEC_CR_SPELLS, RL_SUM))),
    # a click on CON moving the hit points with the most they may be, and each ability's 4d4 kept
    # for the dice log (whatever the rule)
    Patch("rl_con", 0x63946, bytes.fromhex("c41e9c11"), bytes((0xCD, VEC_CR_SPELLS, RL_CON, 0x90))),
    Patch("rl_try", 0x6498B, bytes.fromhex("03069a49"), bytes((0xCD, VEC_CR_SPELLS, RL_TRY, 0x90))),
    # The box the scores' redraw puts back what was under (the screen's first, DS:0F62h: x1, y1,
    # x2, y2), its x2 and y2: a line more under CHR, and wide enough for "100/102" and its shadow
    # (the game's x 48, y 178; nothing else is drawn there, the next thing right a bullet at x 80)
    Patch("rl_sum_box", DS_FILE + 0xF66, struct.pack("<hh", 48, 178), struct.pack("<hh", 77, 185)),
    # the creation panel's age (DSCLOG's CR_AGE, with ages): after PSP's value is drawn, at the
    # die, a choice or the screen opening, and at a click on CON; and the PSP box (the 8th) wider,
    # to RECALL's right, so its saved background clears what was drawn there
    Patch("cr_age", 0x65A89, bytes.fromhex("83c410"), _site(CR_AGE_SITE, 3)),
    Patch("cr_age_con", 0x63A13, bytes.fromhex("83c410"), _site(CR_AGE_CON_SITE, 3)),
    # the creation screen opening: EDIT on a party member keeps its kit, age and weapon specs
    Patch("cr_open", 0x65C68, bytes.fromhex("c606581aff"), _site(CR_OPEN_SITE, 5)),
    Patch("fig_open", 0x65FAC, bytes.fromhex("666891001600"), _site(FIG_OPEN_SITE, 6)),
    Patch("cr_age_name", 0x66045, bytes.fromhex("83c40e"), _site(CR_NAME_SITE, 3)),
    Patch("cr_age_figure", 0x6349F, bytes.fromhex("83c40e"), _site(CR_NAME2_SITE, 3)),
    Patch("cr_age_typed", 0x63AE8, bytes.fromhex("83c40e"), _site(CR_NAME3_SITE, 3)),
    Patch("cr_age_typed_none", 0x63B2D, bytes.fromhex("83c40e"), _site(CR_NAME4_SITE, 3)),
    Patch("cr_age_box", DS_FILE + 0xF9E, struct.pack("<h", 140), struct.pack("<h", 200)),
    # the creation panel's THAC0 ("THAC0: M18 R19", DSCLOG's CR_THAC0_DRAW) right of the hit points:
    # their box (the 7th) wider, to x 243 (DONE's left 244), so its saved background clears it; and
    # drawn again after the two redraws of the hit points that don't draw PSP after them
    Patch("cr_thac0_box", DS_FILE + 0xF96, struct.pack("<h", 140), struct.pack("<h", 243)),
    Patch("cr_thac0_hp", 0x63AC3, bytes.fromhex("83c410"), _site(CR_HP_SITE, 3)),
    Patch("cr_thac0_hp2", 0x63EDA, bytes.fromhex("83c410"), _site(CR_HP_SITE, 3)),
    # After DUAL: the new class's kit on the game's three-choice menu (an Elementalist's second sphere
    # too), and a new warrior's weapon kinds
    Patch("dual_kit", 0x86D90, bytes.fromhex("837e080c"), _interrupt(VEC_DUAL_KIT, 4)),
    # Two sound numbers on the sheet the game reads as words, the kit (43h) and the second sphere
    # (45h) their high bytes: the low byte alone
    Patch("sound_42", 0x78FDA, bytes.fromhex("268b5742"), _interrupt(VEC_SOUND_42, 4)),
    Patch("sound_44", 0x81DE3, bytes.fromhex("268b4744"), _interrupt(VEC_SOUND_44, 4)),
    Patch("pick_any", 0x85580, bytes.fromhex("8946fe0bc0"), _interrupt(VEC_PICK_ANY, 5)),
    Patch("pick_level", 0x85861, bytes.fromhex("fec0"), _interrupt(VEC_PICK_LEVEL, 2)),
    Patch("pick_list", 0x8563F, bytes.fromhex("8bf8"), _interrupt(VEC_PICK_LIST, 2)),
    Patch("pick_next", 0x85BED, bytes.fromhex("d1faa0ec4a"), _site(PICK_NEXT_SITE, 5)),
    Patch("scroll_learn", 0x8B6D3, bytes.fromhex("0bc0"), _interrupt(VEC_SCROLL_LEARN, 2)),
    # A bug of the game's own: the roster's DELETE (DSUN.EXE 54AC1h) picked the character by the
    # row clicked alone, where ADD takes the row plus how far the list is scrolled; with the list
    # scrolled, another character was deleted (the row's from the top). The same code, the scroll
    # added; both "mov ax,<segment>" left where they were (their segment is fixed up on loading).
    Patch("roster_delete", 0x54ADF,
          bytes.fromhex("833e8903007417b8d0028ec026a100006bc033c41e324903d8268b07eb26b8d0028ec026a1"
                        "00006bc033c41e324903d8268b47028946fe6bc03ac41e651603d8268b4706"),
          bytes.fromhex("90909090909090"  # (7 nops)
                        "b8d0028ec0"  # mov ax,<segment>; mov es,ax
                        "26a100002603060200"  # mov ax,es:[0] (the row); add ax,es:[2] (the scroll)
                        "6bc033c41e324901c3"  # imul ax,ax,33h; les bx,[4932h] (the list); add bx,ax
                        "b8d002"  # mov ax,<segment> (not used)
                        "833e8903007405"  # cmp word [389h],0; je .party
                        "268b07eb17"  # mov ax,es:[bx]; jmp .done
                        "268b47028946fe6bc03ac41e651601c3268b4706"  # .party: as the game's
                        "909090")),  # .done (54B23h)
    # The routine that reads an object's records (RDFF, DSUN.EXE 68000h) keeps a 6-byte entry
    # for each in a table on its stack, 80 of them ([bp-1F8h]), and gives up on an object with
    # 80 or more (-2): the person is then not made, their map entry freed. The game's largest has
    # 74; the Weapon Merchant with the Loader's weapons has 89, Jark 95. The table made room for
    # 120 (the frame 0F0h bytes larger; the game's stack has some 20 KB it never reaches).
    Patch("records_frame", 0x68003, bytes.fromhex("81ecf801"), bytes.fromhex("81ece802")),
    *(Patch(f"records_table_{at:x}", at, bytes.fromhex(f"8d{reg:02x}08fe"), bytes.fromhex(f"8d{reg:02x}18fd"))
      for at, reg in RECORDS_TABLE),
    Patch("records_most", 0x68294, bytes.fromhex("837eee50"), bytes.fromhex(f"837eee{RECORDS_MOST:02x}")),
    # A chest left on the ground lost what the player had put in it. An area makes its things as the party comes near
    # and has room for 272 (numbers 48 to 319); when it runs out, this loop (242ACh) drops every one out of sight that
    # matters no more than the one wanted, and each is made again from its object's own records: a chest with what it
    # held at first, a slain foe's body with none of his things. The same loop, written shorter, passes over an item
    # that holds something (its record's +8 a list's number, not 9999: logs/2026-12-26-chests-left-behind.md)
    Patch("chest_kept", 0x242C7, bytes.fromhex(
              "33f6e9b600c45efc268a4f0580e10726837f06047d03e9a100268b073b064a577c2e3b0646577f28268a4704"
              "98268b57022bd03b1648577c17268a470498268b57022bd03b1644577f06837e0800746ac45efc26837f0630"
              "7c603a4e06775b268b5f06c1e3058b87ae668946fa80f9067305b80100eb0233c085460a741b666a006a0156"
              "0ee8eaf883c408b8e2042b06721f3d64007623eb40666a00c45efc26ff77060ee8a9fd83c4060bc0740cc45e"
              "fc8b46faf7d826894706468bc6c1e0038b1692668b1e906603d88956fe895efc3b36721f7303e92cff"),
          bytes.fromhex(
              "31f6e9ca00c41e906689f0"  # xor si,si; jmp next; again: les bx,[6690h]; mov ax,si
              "c1e00301c3895efc8c46fe"  # shl ax,3; add bx,ax; mov [bp-4],bx; mov [bp-2],es
              "26837f06300f8caf00268a4f05"  # cmp word [es:bx+6],byte 30h; jl more; mov cl,[es:bx+5]
              "80e1073a4e060f87a100837e0800"  # and cl,7; cmp cl,[bp+6]; ja more; cmp word [bp+8],byte 0
              "7526268b073b064a577c1d"  # jne away; mov ax,[es:bx]; cmp ax,[574Ah]; jl away
              "3b0646577f17268a470498"  # cmp ax,[5746h]; jg away; mov al,[es:bx+4]; cbw
              "268b570229c23b1648577c06"  # mov dx,[es:bx+2]; sub dx,ax; cmp dx,[5748h]; jl away
              "3b1644577e75268b570689d3"  # cmp dx,[5744h]; jle more; away: mov dx,[es:bx+6]; mov bx,dx
              "c1e3058b87ae668946fa6bda03"  # shl bx,5; mov ax,[bx+66AEh]; mov [bp-6],ax; imul bx,dx,byte 3
              "8cd82de4098ec0"  # mov ax,ds; sub ax,4356h-3972h; mov es,ax
              "2680bf360c017514"  # cmp byte [es:bx+0C36h],1; jne free
              "266b9f370c15c4065d1601c3"  # imul bx,[es:bx+0C37h],byte 15h; les ax,[165Dh]; add bx,ax
              "26817f080f27723f80f906731e"  # cmp word [es:bx+8],270Fh; jb more; free: cmp cl,6; jae drop
              "f6460a0174186a006a00"  # test byte [bp+0Ah],1; jz drop; push byte 0; push byte 0
              "6a01560ee8cdf883c408"  # push byte 1; push si; push cs; call 0x3c39; add sp,byte 8
              "813e721f7e047227eb1c"  # cmp word [1F72h],4E2h-64h; jb done; jmp short more
              "6a006a00520ee895fd"  # drop: push byte 0; push byte 0; push dx; push cs; call 0x4117
              "83c40609c0740cc45efc8b46fa"  # add sp,byte 6; or ax,ax; jz more; les bx,[bp-4]; mov ax,[bp-6]
              "f7d826894706463b36721f"  # neg ax; mov [es:bx+6],ax; more: inc si; next: cmp si,[1F72h]
              "0f822eff"  # jb again
              "9090")),  # 2 nops
    # Someone who follows the party (order 11: "Yes, follow us") couldn't keep up. A figure waits a few ticks between
    # two pictures of its walk; the party's walk waits none, so on a computer faster than the game's own days the party
    # leaves a dark spider far behind. The game means its followers to hurry: 25572h spares them the wait
    # other people have at each square. The step of order 11, which each pass of the map runs, takes the wait off its
    # figure too (the picture record's +14h, DS:66A8h), but only while it walks (bit 0 of the record): one that stands
    # beside the leader moves too since 3.0.0 (idle.py), and ran through that at sixteen times its speed. The room comes
    # from the three steps that ask how far the leader is (orders 11, 10 and 18: follow, walk up and talk, go for the
    # party): they share one routine for it now, and the last two start later, their places in the jump table moved
    # (2026-12-26-followers.md)
    Patch("follower_pace", 0x209AA, bytes.fromhex(
              "ff76fe56900ee8921683c4043d02007f76e9f7feeb71ff76fe56900ee87c1683c4043d01007f60ff76fe569a5700"
              "8142eb5ceb53ff76fe56900ee85e1683c4043d03007f428bde6bdb13b872398ec026c787aa0800008bde6bdb1cb8"
              "72398ec026c6877703ff8bdec1e3058b879f66c1e804508bdec1e3058b879d66c1e804509a6b005142eb07"),
          bytes.fromhex(
              "e82f006bde20f6879466017405c687a8660083f8027f708b46f680cc40eb4de81000487f629090ff76fe569a5700"
              "8142eb5cff76fe560ee861165959c3e8f2ff83f8037f426bde139090b872398ec026c787aa0800006bde1c9090b8"
              "723926c6877703ffff76f6ff76f8eb1450ff76f80ee85dfc595940740ee98ffe909090909a6b005142eb07")),
    Patch("follower_next", 0x20CFD, bytes.fromhex("2015"), bytes.fromhex("2915")),
    Patch("follower_after", 0x20D0D, bytes.fromhex("3e15"), bytes.fromhex("4715")),
    # A figure that stands is a wall to everybody but the party's own walk past its own members. So whoever follows the
    # party (order 11) and stood in a doorway shut the party in for good ("NO PATH FROM HERE"): Churrr's thugs in the
    # passage behind the leader, and Scar's men, who follow Scar, not the party: Scar can't get past his man in the
    # doorway, his man waits for Scar, all for each other. Outside a fight they are passed now: the routine that tests the
    # squares a figure covers (2067Bh) asks "taken" (142Fh:03AFh) in place of the game's test, which opens a square
    # somebody who follows is on, for the search of a way and the next step of a walk. Not for the search of
    # a square to stop on beside somebody, in that routine's own segment. A follower near enough to stand walks on while
    # another creature is on the same square (follower_pace asks with 40h in the row's high byte): nobody stays standing
    # in somebody. Whoever leaves a square clears its mark, so the two places that step a figure ("remark", 142Fh:0242h,
    # in place of a test whose answer they never used) mark it again for whoever else stands there.
    # The code goes where the game keeps a routine nothing calls (142Fh:036Bh, "mark everybody") and into the room left
    # by writing three of its neighbours shorter; the source of both games' is playtest/followers/ (build.py).
    # (2026-12-27-followers-let-pass.md)
    Patch("follower_squares", 0x19A5B, bytes.fromhex(
              "558bec5633f6e9a6008bde6bdb03b872398ec0268a87360cb4003d0100744d3d02007403e987008bdec1e3058a87"
              "9466b400a9800075778bdec1e3058a879466b400a9200075678bdec1e3058b879f66c1e804508bdec1e3058b879d"
              "66c1e80450569ac8290a1a83c406eb428bdec1e305ffb7ae669a89001142590bc0742f8bde6bdb03b872398ec026"
              "8b87370c6bc015c41e5d1603d8268a470f988bd0f7c20100740a52569a8e00114283c4044681fe40017d03e951ff"
              "5e5dcb"),
          bytes.fromhex(
              "90904683fe2f7736909090909090b872398ec06bde032680bf360c0275e46bde20f68794668075da8b879d66c1e8"
              "0439c875cf8b879f66c1e80439d075c4c331c05e5dcb5589e5568b4e068b560880fe40745852510ee818fd595aeb"
              "0a90909090909090900a1a8b5e00368b5f043b5e04740b3c40eb0390114275c5eb0908c075bfeb27907239be0300"
              "e875ff75106bde132683bfaa080b75f0e8a3fe74a0b001eb9e909090909090114230f6beffffe84fffe84cff7587"
              "ebe590")),
    Patch("follower_free", 0x198FF, bytes.fromhex(
              "558bec8b56068b5e0866833e560500741c81fa8000731683fb6273118bc3c1e007c41e560503d803da268027bf5d"
              "cb558bec8b56068b5e0866833e560500741c81fa8000731683fb6273118bc3c1e007c41e560503d803da2680277f"
              "5dcb"),
          bytes.fromhex(
              "b0405589e550ff7608ff76060ee864fec9cb6a6052510ee829feeb0bff76060ee816010ee883008b76fec9cb9090"
              "90b080ebcf5589e5568b4e088b560abeffffe81b0175e23b760674f6f68794662075efe8480075d183fe0472c1eb"
              "b590")),
    Patch("follower_lift", 0x1995D, bytes.fromhex(
              "558bec5633f68bde6bdb03b872398ec02680bf360c02752b8bdec1e3058a879466b400a98000751b6a608bdec1e3"
              "02ffb748058bdec1e302ffb746050ee8d6fd83c4064683fe0472bd5e5dcb"),
          bytes.fromhex(
              "5631f6eb039090906bde03b872398ec02680bf360c02751e6bde20f68794668075146bde046a60ffb74805ffb746"
              "050ee8e3fd5959594683fe0472cc5ecb8cc02df4018ec026833e190000c3")),
    Patch("follower_test", 0x20698, bytes.fromhex("9adc00"),
          bytes.fromhex("9aaf03")),
    Patch("follower_mark", 0x1C216, bytes.fromhex("8a845b2f988b56f403d0528a84522f988b56f603d0529adc00"),
          bytes.fromhex("ff76f4ff76f6ff3679499090909090909090909090909a4202")),
    Patch("follower_mark_others", 0x1C64E, bytes.fromhex("8a855b2f988b56f003d0528a85522f988b56f203d0529adc00"),
          bytes.fromhex("ff76f0ff76f2569090909090909090909090909090909a4202")),
    Patch("follower_mark_end", 0x1C231, bytes.fromhex("83c404"), bytes.fromhex("83c406")),
    Patch("follower_mark_others_end", 0x1C669, bytes.fromhex("83c404"), bytes.fromhex("83c406")),
    # A figure that walks marks the square it walks to and clears the one it leaves. Gathering the party (6, and before a
    # talk or a fight's end) cleared the square a member's picture was still on, so for one on the way the mark ahead
    # stayed, with nobody there, until the area was loaded again: in a doorway it shut the party in, and four gatherings
    # in a small room could wall the leader in on open floor. The game keeps where it last marked each member
    # (DS:0546h): that square is cleared now
    Patch("gather_marks", 0x1DFA2, bytes.fromhex("8b849f66c1e804508b849d66c1e80450"),
          bytes.fromhex("8bdfc1e302ffb74805ffb74605909090")),
    # The game means to look for only one way of over 24 squares in 32 ticks (a third of a second), as each takes 3 or
    # 4 of them: 203C8h skips one sooner than that after the last. But the time is noted only when a way was found,
    # and by a distance nobody measured (it is worked out in the skip's own branch). So whoever can't reach the
    # party (a spider beyond a wall that goes for it) looked again at every turn, and with six of them everybody
    # else on the map, the followers too, took one step in the time of six searches. The distance is measured first
    # now, and every far search notes its time and who made it (DS:164Ch and 164Eh, a dword before): the next one is
    # 16 ticks later for those after them in the list, 24 for the others, so that all get their turn
    # (2026-12-26-followers.md)
    Patch("far_search", 0x203C8, bytes.fromhex(
              "66a1d611662b064c166683f8207348ff76f6ff76f8ff76faff76fc9a0c00980883c4088946f03d18007e2c8b"
              "de6bdb1cb872398ec026c6877703ff8bde6bdb13b87239baffff8ec0268b87aa08f7ea268987aa08e9d201"),
          bytes.fromhex(
              "8b3ed6112b3e4c16c1ef0383ef0390ff76f6ff76f8ff76faff76fc9a0c00980883c4088946f03d18007e2c39"
              "364e1690b872398ec083d700781189364e169090b87239a1d611a34c16eb0c6bde1326f79faa08e9b7fd90")),
    Patch("far_search_time", 0x205E9, bytes.fromhex("66a1d61166a34c16"), bytes.fromhex("9090909090909090")),
    # Two of the party stood on one square, one hiding the other, till their turns when a fight began in mid-step: the
    # game set the party out round the leader first, a thing it does only for a party in one figure, and then ended every
    # step where it led, asking nobody whether the square was free. Now the steps end first ("fight_apart", the two
    # calls of the fight's start changed about), and the routine that sets the party out, written shorter, looks
    # at a party that is out already too: whoever stands on another member's square, or on a follower's (things 0 to 47
    # hold everybody with orders; a step past them can end there), goes to a free one as they do
    # when a party comes out of one figure; everybody else stays, and so does someone down
    # (playtest/spread/: spread.asm and build.py)
    Patch("fight_apart", 0x571C6, bytes.fromhex("6a019a0931880059680f27900ee8ac01599a40398800be0f27"),
          bytes.fromhex("6a019a4039880059680f27900ee8ac01909a093188005e9090")),
    Patch("party_apart", 0x1DD79, bytes.fromhex(
              "558bec83ec105657833e6811017503e9c301c70668110100b881378ec026a16903c1e0050594668c5ef88946f6c7"
              "46fe000033f6bf9566c746f2370cc746f00000c746f40000b881378ec026a169033b46fe7503e93901833dff7503"
              "e931018b05c1e003c41e906603d826f64705087503e91c0180a494667fb872398b5ef28ec0268b07ba3a00f7eac4"
              "1e651603d8"),
          bytes.fromhex(
              "5589e583ec105657b80100870668118946f831f68976fe90b881378ec026a16903c1e0050594660346f88946f6eb"
              "1a807ef800740dbbe00539f3754583eb2079f7c38b7ef6c3b881378d8494663b46f67457978366f4008b84956640"
              "744b48c1e003c41e906601c326f6470508743ae8bdff753580a494667fb87239e82d00eb0e668b879d66663b849d"
              "6674b4ebad")),
    Patch("party_apart_2", 0x1DE0E, bytes.fromhex(
              "70ff76fe9a9919f31d83c402b872398b5ef28ec0268b07ba3a00f7eac41e651603d8268b57380bd27c0583fa077e"
              "0233d28bda8a878c11b400d1e0508b84a966ba4800f7eac41ecc5703d85803d8268b178a84ab66b4003bc2740c52"
              "ff76fe9a6023f31d83c404808c946601c746f40100c45ef6268b47098946fc268b470b8946fa8d46fa508d46fc50"
              "9aac00114283c404b4000bc0ff76faff76fcff76fe9a1337f31d83c406837ef40074108b05c1e003c41e906603d8"
              "26806705bf8b849d66c1e8048b5ef0ba72398ec2268987a6088b849f66c1e804ba72398ec2268987a808b872398e"
              "c026c787aa080f006a01ff76fe9a0f0b0a1a83c40483c62083c7208346f2038346f013ff46fe81fe80007403e997"
              "fe837e06007425833eb811017505b80100eb0233c0509af4021f1983c4029af1001f196a010ee8b2f983c4025f5e"
              "c9cb"),
          bytes.fromhex(
              "70ff76fe9a9919f31d83c402b87239e80500eb16e9f0008ec06b5efe03266b87370c3ac41e651601c3c3268b5f38"
              "83fb07760231db0fb6878c1101c0c41ecc5701c36b84a9664801c3268b170fb684ab6639d0741252ff76fe909090"
              "9090909a6023f31d83c404808c946601c746f40a008b46f43b46f80f828c0066ff7509668f46fa8d46fc50484850"
              "9aac0011426658668b46fa6689849d666650ff76fe9a1337f31d83c406837ef40074128b849566c1e003c41e9066"
              "01c326806705bf668b849d66909090ba72398ec266c1e80480e40f6b5efe1390ba723926668987a60890ba723926"
              "c787aa080f006a01ff76fe90909a0f0b0a1a83c404837ef8007406ff46f8e9adfe83c620ff46fe81fe80000f859f"
              "fe31c03946f87524394606741f833eb811010f94c0509af4021f1983c4029af1001f196a010ee8b2f983c4025f5e"
              "c9cb")),
    # The menu button at the top left kept its flames for good after a click on it: the click lit it once more, and with
    # its screen closed by Escape or Return nobody told the map that the pointer had left it. The click puts it out now, and
    # the pointer lights it when it next comes over it
    Patch("map_button_out", 0x1AD4C, bytes.fromhex("01000100"), bytes.fromhex("00000100")),
    # PICK A PSIONIC POWER wrote its title, the name and LEARN in a gray (D3h, 23 of 63) nobody could read on its black
    # stone: the light gray (D9h, 58) of the shades beside it
    Patch("power_words_1", 0x860D1, bytes.fromhex("d300"), bytes.fromhex("d900")),
    Patch("power_words_2", 0x864C3, bytes.fromhex("d300"), bytes.fromhex("d900")),
    Patch("power_words_3", 0x865CA, bytes.fromhex("d300"), bytes.fromhex("d900")),
    # View Character's DAM line starts six dots further left (at 193, not 199): "1.5x1D10+15" ran over the frame
    Patch("view_dam_place", 0x8A3C3, bytes.fromhex("c700"), bytes.fromhex("c100")),
    # Somebody sent off the map's edge (column -1) with no way there stopped the game: after a search that found none the
    # routine marks the column it looks for with -1, its "none", and goes round again, and the test of that column
    # before its way out (20336h) took the mark for the one wanted. It goes straight to the way out (20348h) now
    # (a miner in Wake's Upper Mines, playtest 2026-12-27; the sequel's 23E5Ch)
    Patch("no_way_ends", 0x205AC, bytes.fromhex("c746ea0100c746e60100"), bytes.fromhex("c746e60100e994fd9090")),
    # (not changed: DSCLOG reads the segment this "mov dx,<segment>" loads, the pointer's items')
    Patch("use_item_seg", 0x73A14, bytes.fromhex("ba8003"), bytes.fromhex("ba8003")),
    # The data path is argv[0] cut after its last \ or :, kept at DS:4B81h. The
    # code that finds the cut becomes: path = ".\", then on to "mov byte [si],0"
    # which ends it. (Not an empty path: the save list needs a \ in it.)
    Patch("path", 0x60D68, bytes.fromhex("8bf00bc0740346eb166a3a"),
          bytes.fromhex("c706814b2e5c"  # mov word [4B81h], ".\"
                        "be834b"  # mov si, 4B83h
                        "eb14")),  # jmp to mov byte [si],0
    *(new_as_okay(offset, jump) for offset, jump in NEW_AS_OKAY
      if offset not in {o for o, _ in AMMO_OK_SITES}),  # (those three: ammo_okay_*)
    # The game menu's SOUND EFFECT VOLUME (DS:232Fh; DS:232Eh before it is the MUSIC volume, which stays the
    # game's 100) starting at 79 of 127 in DOSBox-X alone, not the game's 63, which plays the effects 8 dB
    # quieter there than in GOG's DOSBox (SFX_VOLUME_DBX; sfxvolume: a loaded game's in the roster, and why
    # the first byte is no longer written as 159)
    Patch("sfx_volume_dosbox_x", 0x4AC8E, bytes.fromhex("643f"), bytes.fromhex("644f")),
    # Energy Containment shut out every spell with no kind of damage (a heal, Bless, Haste) as well as fire,
    # cold, electricity and magic: the damage routine's percentage (7B492h) is 0 under the power (+4 20h)
    # whenever the spell's kinds (its record's +1Ah) are none but those four, "test [bp+0Ch],0FD79h / jnz",
    # and a spell of no kind is none but those four; the spell effect routine (7A22Ah) takes 0 to mean
    # "unaffected". The manual's power stops damage of those kinds only: the kinds 0 made to skip it too
    # (the walkthrough's bug in the sequel, which has the same code; ravager.py's "energy_kinds")
    Patch("energy_kinds", 0x7B589, bytes.fromhex("f7460c79fd750cc45e0826f6470420740233f6"),
          bytes.fromhex("8b460ca979fd750b85c0740726f647042075" + "19")),
    # In a fight any click on the map with a spell, power or item on the pointer took the member's move and blows (59256h
    # given 0, 1B7C5h), one the aim check refused too ("no line of sight", "too far away"), and a wall's first end: the pointer stayed,
    # but a right-click to put the spell away then ended the turn. The click's routine (83FA0h) now says whether
    # the cast was tried (carry: "test al,3" clears it, STC after 845C7h), and only that takes them; a power that failed still does.
    # The stack is put right at the end (LEAVE for "pop bp"). The sequel asks its aim check (DS:43FAh, 1EB1Dh)
    Patch("aim_try", 0x84027, bytes.fromhex("750a" "9a0b00c001" "a90300" "7405" "900ee88f05" "5e5dcb"),
          bytes.fromhex("7509" "9a0b00c001" "a803" "7405" "0ee89105" "f9" "5e5dcb" "90")),
    Patch("aim_keeps_turn", 0x1B7AF, bytes.fromhex("83c404"), bytes.fromhex("732190")),
    Patch("aim_keeps_turn_end", 0x1B7D2, bytes.fromhex("5dcb"), bytes.fromhex("c9cb")),
    # A spell of more shots than one (Hold Person, Magical Stone, Hold Undead: its record's +0 bits 2-7)
    # is spent after its last shot (580h:B1h given 1, 720F4h); a right-click cancel gave 0 (1AECAh), so a
    # cast cancelled after a shot kept the slot, the scroll or the charge. DSCLOG's MS_SPEND (the
    # spender's "cmp byte [54FBh],0FFh") makes it 1 when shots were taken (DS:942Ch). The sequel has the
    # same code, and a recast there too (ravager.py's "ms_setup")
    Patch("ms_spend", 0x720F7, bytes.fromhex("803efb54ff"), _site(MS_SPEND_SITE, 5)),
    Patch("pp_pointer", 0x1D757, bytes.fromhex("be7717"), _site(PP_POINTER_SITE, 3)),
    # The game's own keyboard interrupt (355FFh) asks the BIOS whether a key waits (INT 16h, AH 1) and then reads
    # it (AH 0), interrupts on. Its guard against a second keyboard interrupt in between, "test byte [cs:0Ah],0",
    # is never true, so that one took the key, and the first waited for a key for ever: every later key went the
    # same way, and no key or click reached the game again. The 0 made 1: the second leaves the key to the first,
    # which reads until none is left. The same in the sequel (ravager.py's "keys_once")
    Patch("keys_once", 0x35608, bytes.fromhex("2ef6060a0000"), bytes.fromhex("2ef6060a0001")),
    # A typed box (the save window's name, EBOX) takes the keys 20h-7Eh (32270h), and its text is drawn through the
    # game's print routine (318EDh, 31AECh to 344C4h) as the format itself: a "%" took the next letter as an order,
    # "%s" printing whatever a stray pointer met, "%c" nothing and "%C" writing a byte at a stray place in the font's
    # data (seen: "A%sB%cX%CY" shown "AB" and "A ooKo 'BXY"; OpenDS's known-bugs 3.11). The box now refuses "%":
    # "cmp di,25h / je refuse", then 20h-7Eh as "lea ax,[di-20h] / cmp ax,5Eh / jbe", the refusal's jump where it was.
    # The same code in the sequel (ravager.py's "typed_percent")
    Patch("typed_percent", 0x3227A, bytes.fromhex("83ff207303e9a7fe83ff7e7603e99ffe"),
          bytes.fromhex("83ff25" "7408" "8d45e0" "83f85e" "7603" "e99ffe")),
    # The sound of a quest's experience (53), silent in the arena: a sound is skipped while one of a higher priority
    # plays (3172:0742h; the byte at +6 of its descriptor, 3A98:04FAh). 53 has 1, and the crowd's three sounds have 2, one of
    # them (58) a loop of five minutes, so giving Semyon water paid without it. 10 is the most any sound has. Wake
    # of the Ravager's sounds all have 1, so none holds back another there.
    Patch("quest_sound", 0x4027A, bytes.fromhex("1100ffff00350135"), bytes.fromhex("1100ffff00350a35")),
)


LANTERN_PATCHES = frozenset(p.name for p in PATCHES if p.name.startswith("light_"))
# (the bigger game menu's, for a copy of RESOURCE.GFF without its window: the game's own menu then, both games)
MENU_PATCHES = frozenset(p.name for p in PATCHES if p.name.startswith(
    ("menu_corner", "menu_frame", "menu_click", "menu_button_", "menu_map_")))


from . import bookpowers, computercontrol, idle, mindskills, oldclass, psionicbook, speciesenemy  # noqa: E402  (their patches are made with Patch)
PATCHES = psionicbook.laid_over(PATCHES + idle.patches(False) + speciesenemy.patches(False) + mindskills.patches(False) + oldclass.patches(False)
                                + computercontrol.patches(False) + bookpowers.patches(Patch, acidbreath.POWER), psionicbook.SL)


class PatchError(Exception):
    pass


# Patches that are switches on the Options tab: left out when off (their bytes still checked)
EFFECTS_KEPT = ("effects_click_low", "effects_click_high")  # a click on the Effects screen keeps a spell
ROLL_STORE = ("roll_store",)  # STORE and RECALL on the creation screen
CAMERA = ("camera_still",)  # the view in a fight following a figure only off the screen
SCENE_POINTER = ("cine_step", "cine_end", "cine_wait")  # a pointer in the scenes, a click ending one
MOUSE_START = ("mouse_set", "mouse_init")  # the pointer starting in the middle, as fast up and down as across
STEADY_PACE = ("pace_pass", "pace_draw")  # walking at full speed on the map, a late frame's next left undrawn
SPELLS_MANUAL = ("bestow_curse_save", "bestow_curse_until_removed", "remove_curse_ends_curse", "blood_flow_save",
                 "dispel_skips_curse_count", "dispel_skips_curse_jump", "dispel_skips_curse_key",
                 "bless_keeps_curse",
                 "flaming_sphere_negates", "grease_time", "grease_rounds", "solid_fog_time",
                 "solid_fog_rounds", "spell_turning_time", "spell_turning_rounds", "cause_fear_time",
                 "quicksand_no_save", "psychic_crush_negates", "project_force_save", "breath_save_kind",
                 "energy_containment_time", "entangle_turn", "pebble_damage", "ironskin_charges", "ironskin_per_level",
                 "stinking_cloud_dice", "stinking_cloud_round", "chaos_int",
                 "classless_save_level", "color_spray_level", "hold_undead_level", "hold_undead_three",
                 "free_action_stuck", "free_action_loop", "free_action_word", "remove_paralysis_word",
                 "protection_paralysis_word", "meteors_count", "meteors_damage", "flame_arrow_damage",
                 "flame_arrow_count", "turn_undead_manual", "chill_touch_time", "blur_save", "fire_shield_save", "cloudkill_negates", "cloudkill_save_plain", "cloudkill_save",
                 "cloudkill_kills", "lower_resistance_manual", "strength_dice", "rainbow_pattern_time",
                 "rainbow_pattern_damage", "feeblemind_psionics", "biofeedback_least",
                 "cell_adjustment_heal", "styr_kind", "djinn_kind",
                 "tari_kind", "tari_bite", "shadow_cold", "greater_shadow_class",
                 "shadow_drain")  # the spells and psionics as the manual has them (spells_manual)
SPELL_TO_HIT = ("spell_hit", "spell_hit_stub")  # missile and hostile touch spells roll to hit (spell_to_hit)
SFX_VOLUME_DBX = ("sfx_volume_dosbox_x",)  # the sound effects' starting volume, in DOSBox-X alone
PARTY_SPREAD = ("party_spread", "party_gather")  # the whole party in view after a load and a fight


def relocated(data: bytes) -> set:
    """The file offsets of the words DOS relocates as it loads the EXE DATA (its relocation
    table: each such word gets the load segment added, whatever a patch put there)."""
    if len(data) < 0x1C:
        return set()
    count, = struct.unpack_from("<H", data, 6)
    header = struct.unpack_from("<H", data, 8)[0] * 16
    table, = struct.unpack_from("<H", data, 0x18)
    out = set()
    for i in range(count):
        if table + i * 4 + 4 > len(data):
            break
        off, seg = struct.unpack_from("<HH", data, table + i * 4)
        out.add(header + seg * 16 + off)
    return out


def overlay_fixed(data: bytes) -> set:
    """The file offsets of the words the game's overlay manager fixes up as it loads an overlay of the EXE
    DATA: each such word, a selector (a place in the segment table), gets the segment there, whatever a
    patch put there (3BD54h in Shattered Lands': a patch's NOPs read far past the table, and what was found
    there ran as code). "FBOV" heads the overlays: the segment table's place at +8, its entries at +12; an
    overlay's entry (its flags' bit 1) names its stub: CD 3Fh, the code's place at +4, the code's length at
    +8 and at +10 its fixups' (a word each, after the code: the word's place in it)."""
    head = data.find(b"FBOV")
    if len(data) < 0x1C or head < 0 or head + 16 > len(data):
        return set()
    header = struct.unpack_from("<H", data, 8)[0] * 16
    table, count = struct.unpack_from("<II", data, head + 8)
    out = set()
    for i in range(count):
        if table + i * 8 + 8 > len(data):
            break
        seg, _, flags = struct.unpack_from("<HHH", data, table + i * 8)
        stub = header + seg * 16
        if not flags & 2 or data[stub:stub + 2] != b"\xcd\x3f":
            continue
        at, code, length = struct.unpack_from("<IHH", data, stub + 4)
        code += head + 16 + at
        for word, in struct.iter_unpack("<H", data[code:code + (length & ~1)]):
            out.add(head + 16 + at + word)
    return out


def patched(original: bytes, skip=frozenset(), patches=None, size: int = GOG_SIZE) -> bytes:
    """DSUN.EXE's bytes with the dice log patches applied (but those named in SKIP). A patch
    must leave the words DOS relocates as they were (RELOCATED: camera_still's "mov ax,377Eh"), and those
    the overlay manager fixes up (OVERLAY_FIXED) as they were or as another of its selectors (fire_ring's call), and put as many bytes as it takes out (a longer or shorter one would move the program after it).
    PATCHES and SIZE: another game's table and GOG size (Wake of the Ravager's: ravager.py);
    Shattered Lands' by default."""
    patches = PATCHES if patches is None else patches
    if len(original) != size:
        raise PatchError(f"DSUN.EXE is {len(original)} bytes; the dice log knows the GOG release "
                         f"({size} bytes) only")
    data = bytearray(original)
    for p in patches:
        if len(p.replacement) != len(p.original):  # (the table's slip, not the game's file: switched off or not)
            raise PatchError(f"the patch {p.name} puts {len(p.replacement)} bytes in place of {len(p.original)}")
        if data[p.offset:p.offset + len(p.original)] != p.original:
            raise PatchError(f"DSUN.EXE is not the version the dice log knows ({p.name} differs)")
        if p.name not in skip:
            data[p.offset:p.offset + len(p.original)] = p.replacement
    fixed = overlay_fixed(original)
    selectors = {bytes(original[at:at + 2]) for at in fixed}  # (one the program itself has it fix up: another routine's far call)
    moved = {**dict.fromkeys(relocated(original), "DOS relocates"),
             **{at: "the overlay manager fixes up" for at in fixed if bytes(data[at:at + 2]) not in selectors}}
    for p in patches:
        for at in range(p.offset - 1, p.offset + len(p.original)):
            if at in moved and data[at:at + 2] != original[at:at + 2]:
                raise PatchError(f"the patch {p.name} changes a word {moved[at]} (at {at:X}h)")
    return bytes(data)


def write_patched(source: str, dest: str, skip=frozenset(), patches=None, size: int = GOG_SIZE) -> None:
    """Write the patched copy of `source` to `dest` (but the patches in SKIP), unless it is
    already there. PATCHES and SIZE as patched()'s."""
    with open(source, "rb") as f:
        data = patched(f.read(), skip, patches, size)
    try:
        with open(dest, "rb") as f:
            if f.read() == data:
                return
    except OSError:
        pass
    gff.write_atomic(dest, data)  # (no .tmp left by a failed write)
