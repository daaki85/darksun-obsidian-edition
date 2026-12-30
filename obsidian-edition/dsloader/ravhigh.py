"""The mod's 8th- and 9th-level wizard spells, new to Wake of the Ravager (the owner's picks, 2026-12-06, from
AD&D's spell compendiums), and Mislead (6th level, 2026-12-28: for preservers, Shinobi
and thieves past 20th): their records, icons and descriptions in the Loader's copy of RESOURCE.GFF
(RESOURC2.GFF), with the new spells' switch (ravspells.SKIP). Shattered Lands has none: its wizards stop at
7th level, so they are the sequel's alone (the both-games rule has nothing to bring across).

**Their numbers** follow the mod's other new spells: 328-337 (FIRST), past Whirlwind's and Restore Youth's 326
and 327, each its record DATA n, its icon ICON 21000 + n and its description SPIN n + 1, as the game's own.
DSCLOG2's NEW SPELLS takes them as it takes the six (its tables 18 long, 326 and 327 places it skips): learnt at
a level up's CHOOSE A SPELL (8th or 9th level: a preserver from 16th; Mislead from 12th; NS_LEVELS) and cast from the USE screen.
**Who knows them**: the first four by the sheet's +47h top four bits (SPEC_MORE's four weapon specs, five bits
each, leave them free; NEW_SHEET clears them for a new character), the last five by the game's own known list's
bits 115-119 (its loops stop at 114: KNOWN_FREE), cleared for a new character by CR_PICKS; Mislead by the top bit of
the sheet's +36h, a byte the sequel never touches (MISLEAD_KNOWN_AT), cleared there too.

**The records** are each a template's, the sequel's own (TEMPLATES: a spell that works the same way, so the
game's own code casts it), with PATCHES' changes, then the name (32 bytes) and the short name (9). Where a
template has its own code in the spell handler's switch (Minor Globe of Invulnerability's), DSCLOG2's NS_CAST
sends the new spell there (Mystic Shield: the Globe's case with 4 more levels held off).

**The icons**: drawn for the mod (ART: a storm cloud's bolts, a sunbeam, a storm's eye, a ring of lava, a faint
blade, a shield, a burst of light, an iron figure, a skull warded off), in the colours the sequel's own spell
icons use."""

from typing import Dict, List, Tuple

from . import art, gff
from .gamepatch import Patch

FIRST = 328  # (past Whirlwind and Restore Youth: ravspells.RESTORE_YOUTH + 1)
(LIGHTNING_STORM, SUNSTRIKE, TEMPEST, VOLCANIC_CIRCLE, LAERALS_BLADE, MYSTIC_SHIELD, SUNBURST, IRON_BODY,
 UNDEATH_WARD, MISLEAD) = range(FIRST, FIRST + 10)
SPELLS: Dict[int, str] = {
    LIGHTNING_STORM: "Lightning Storm", SUNSTRIKE: "Sunstrike", TEMPEST: "Tempest", VOLCANIC_CIRCLE: "Volcanic Circle",
    LAERALS_BLADE: "Laeral's Invisible Blade", MYSTIC_SHIELD: "Mystic Shield", SUNBURST: "Sunburst",
    IRON_BODY: "Iron Body", UNDEATH_WARD: "Immunity to Undeath", MISLEAD: "Mislead"}
LEVELS: Dict[int, int] = {LIGHTNING_STORM: 8, SUNSTRIKE: 8, TEMPEST: 9, VOLCANIC_CIRCLE: 9, LAERALS_BLADE: 8,
                          MYSTIC_SHIELD: 8, SUNBURST: 8, IRON_BODY: 8, UNDEATH_WARD: 9, MISLEAD: 6}
NAMES: Dict[int, bytes] = {spell: name.upper().encode("ascii") for spell, name in SPELLS.items()}
SHORT_NAMES: Dict[int, bytes] = {
    LIGHTNING_STORM: b"LTNSTORM", SUNSTRIKE: b"SUNSTRIK", TEMPEST: b"TEMPEST", VOLCANIC_CIRCLE: b"VOLCANIC",
    LAERALS_BLADE: b"LAERALBL", MYSTIC_SHIELD: b"MYSTSHLD", SUNBURST: b"SUNBURST", IRON_BODY: b"IRONBODY",
    UNDEATH_WARD: b"UNDEATHW", MISLEAD: b"MISLEAD"}
# The sheet's byte or the known list's bit that says a member knows each (DSCLOG2's ns_known_at, ns_known_bit)
SHEET_KNOWN_AT, KNOWN_FREE, MISLEAD_KNOWN_AT = 0x47, (115, 116, 117, 118, 119), 0x36
KNOWN: Dict[int, Tuple[str, int]] = {
    LIGHTNING_STORM: ("sheet", 0x10), SUNSTRIKE: ("sheet", 0x20), TEMPEST: ("sheet", 0x40),
    VOLCANIC_CIRCLE: ("sheet", 0x80), LAERALS_BLADE: ("list", 115), MYSTIC_SHIELD: ("list", 116),
    SUNBURST: ("list", 117), IRON_BODY: ("list", 118), UNDEATH_WARD: ("list", 119),
    MISLEAD: ("mislead", 0x80)}

# Their templates, the sequel's spell numbers (the same records whatever the rules)
CHAIN_LIGHTNING, FINGER_OF_DEATH, METEOR_SWARM, FLAME_STRIKE = 69, 84, 105, 198
MORDENKAINENS_SWORD, MINOR_GLOBE, POWER_WORD_BLIND = 88, 45, 99
NEGATIVE_PLANE = 153  # (its icon: Immunity to Undeath's, tinted)
PROTECTION_FROM_EVIL, PRAYER = 122, 155
IMPROVED_INVISIBILITY = 44
FIREBALL, LIGHTNING_BOLT = 27, 32
IRON_EFFECT, WARD_EFFECT = 117, 118  # (the sequel's empty effect records: ravspells.EFFECTS names them)
CASTER = 7  # (a target kind: the caster alone)
ROUND_A_LEVEL = (0x10, (1).to_bytes(2, "little"), (60).to_bytes(2, "little"))  # (Prayer's time: 1 round a level)
TEMPLATES: Dict[int, int] = {
    LIGHTNING_STORM: CHAIN_LIGHTNING, SUNSTRIKE: FINGER_OF_DEATH, TEMPEST: METEOR_SWARM,
    VOLCANIC_CIRCLE: FLAME_STRIKE, LAERALS_BLADE: MORDENKAINENS_SWORD, MYSTIC_SHIELD: MINOR_GLOBE,
    SUNBURST: POWER_WORD_BLIND, IRON_BODY: PROTECTION_FROM_EVIL, UNDEATH_WARD: PRAYER,
    MISLEAD: IMPROVED_INVISIBILITY}
# The record's fields (ravspells' and game's): the time's dice, per level and unit; the target kind; the
# category word (4000h a save halves the damage, 8000h one negates it); the sound as it lands; the area; the
# damage's kinds (2 fire, 4 cold, 40h acid, 80h electricity, 200h magic); the damage (game.SpellDamage's three
# bytes: step dice and bonus, base dice and levels a step, sides); the save byte (bit 0 a save allowed)
USE, RANGE, TIME_DICE, PER_LEVEL, TIME_UNIT, REACH, TARGET, CATEGORY, LANDING, AREA, EFFECT, KINDS, DAMAGE, SAVE = (
    0, 1, 4, 5, 7, 9, 0x0C, 0x11, 0x16, 0x17, 0x19, 0x1A, 0x1C, 0x1F)
AIMED_ONCE, AIMED_AGAIN = 0x06, 0x10  # (+0: Fireball's; the bit that asks for aim after aim, Meteor Swarm's 12h)
AIMED = 1        # (a target kind: a spot, whoever stands in REACH of it with it: Fireball's)
FIREBALLS = b"\x50"  # (REACH: 2 squares every way, as Fireball's; Meteor Swarm's 78h is 3)
TOUCH = 3        # (a target kind: one creature touched, as Spell Immunity's)
SAVE_SPELL, NO_SAVE = 0xA1, 0xA0  # (a save byte: the spells' save allowed, as Fireball's; none)
SAVE_HALVES, SAVE_NEGATES = 0x4000, 0xC000  # (the category word: Fireball's, Disintegrate's)
SUMMONS, UNSEEN = 1, 8  # (the category word's: 7E6B0h, the summoning routine called too; Improved Invisibility's own)
SUMMONS_USE, OWN_RANGE = 0x07, b"\xff\xff"  # (+0: Summon Shadow's; +1: the range of a spell on the caster, Spirit Armor's)
# Their areas: the game's area table (selector 3D0h) gives each area the spell it acts for, so an area spell needs
# its own. DSCLOG2's HS_AREAS (in WW_SETUP's copy of the table) puts one for each in a place no record of the game's
# names (Return to Earth's, Soothe's, Thorns of Binding's, Summon Insects' and Creeping Doom's: their spells name
# none): (the template's area, the place). Tempest's reaches 3 squares every way from where it lands, as
# Meteor Swarm's; Volcanic Circle's 2 (its width and height, +7 and +8, made 2).
AREAS: Dict[int, Tuple[int, int]] = {
    LIGHTNING_STORM: (0x2D, 0x4C), TEMPEST: (0x3A, 0x4D), VOLCANIC_CIRCLE: (0x3A, 0x4E), SUNBURST: (0x36, 0x4F),
    UNDEATH_WARD: (0x20, 0x57)}


def damage(dice: int, sides: int) -> bytes:
    """+1Ch..+1Eh for DICE dice of SIDES, the same at every level (no step: game.SpellDamage's base dice)."""
    return bytes((0, dice << 3 | 1, sides))


# PATCHES: (spell, place, bytes); a byte taken from another spell's record is FROM's (spell, place, from)
PATCHES: Tuple[Tuple[int, int, bytes], ...] = tuple(
    (spell, AREA, bytes((place,))) for spell, (_, place) in AREAS.items()) + (  # (Volcanic Circle: Meteor Swarm's burst)
    (LIGHTNING_STORM, DAMAGE, damage(6, 12)),                      # 6d12 (Chain Lightning's 1d6 a level)
    (SUNSTRIKE, KINDS, (0x0200).to_bytes(2, "little")),            # pure magic: fire protection doesn't halve it
    (SUNSTRIKE, DAMAGE, damage(8, 8)),                              # 8d8, a save halves it (Finger of Death's 4000h)
    # (Meteor Swarm is aimed four times: one Tempest was four, 20d10 each, played 2026-12-28)
    (TEMPEST, USE, bytes((AIMED_ONCE,))),
    (TEMPEST, CATEGORY, SAVE_NEGATES.to_bytes(2, "little")),        # a save escapes it whole
    (TEMPEST, KINDS, (0x02C4).to_bytes(2, "little")),               # lightning, hail and acid
    (TEMPEST, DAMAGE, damage(20, 10)),                              # 20d10 (the book: obliterated)
    (VOLCANIC_CIRCLE, DAMAGE, damage(8, 10)),                       # 8d10 fire
    (VOLCANIC_CIRCLE, SAVE, bytes((NO_SAVE,))),                     # no save
    # (Flame Strike's reach is its spot alone, 14h: one creature was burned, played 2026-12-28)
    (VOLCANIC_CIRCLE, REACH, FIREBALLS),
    (MYSTIC_SHIELD, TARGET, bytes((TOUCH,))),                       # one creature, not the caster alone
    (MYSTIC_SHIELD, TIME_DICE, bytes((ROUND_A_LEVEL[0],))),         # 1 round a level: Minor Globe's 1d1 dropped
    (MYSTIC_SHIELD, PER_LEVEL, ROUND_A_LEVEL[1]),                   #  (it gave a round more, Codex's #928)
    (MYSTIC_SHIELD, TIME_UNIT, ROUND_A_LEVEL[2]),
    # (Power Word, Blind's target is one creature, 4: Sunburst blinded no one else, played 2026-12-28)
    (SUNBURST, TARGET, bytes((AIMED,))),
    (SUNBURST, REACH, FIREBALLS),
    (SUNBURST, TIME_DICE, bytes((0x42,))),                          # 2d4 rounds (the book's for infravision)
    (SUNBURST, PER_LEVEL, bytes(2)),
    (SUNBURST, TIME_UNIT, (60).to_bytes(2, "little")),
    (SUNBURST, SAVE, bytes((SAVE_SPELL,))),                         # a save negates it
    (IRON_BODY, TARGET, bytes((CASTER,))),                          # the caster's own body
    (IRON_BODY, EFFECT, bytes((IRON_EFFECT,))),                     # DSCLOG2's HS_IRON_*: its rules
    (IRON_BODY, TIME_DICE, bytes((ROUND_A_LEVEL[0],))),
    (IRON_BODY, PER_LEVEL, ROUND_A_LEVEL[1]),
    (IRON_BODY, TIME_UNIT, ROUND_A_LEVEL[2]),
    (UNDEATH_WARD, EFFECT, bytes((WARD_EFFECT,))),                  # DSCLOG2's HS_WARD_SAVE (Prayer's time)
    (MISLEAD, USE, bytes((SUMMONS_USE,))),
    (MISLEAD, RANGE, OWN_RANGE),
    (MISLEAD, TARGET, bytes((CASTER,))),                            # Improved Invisibility on the caster ...
    (MISLEAD, CATEGORY, (UNSEEN | SUMMONS).to_bytes(2, "little")),  # ... and a double beside it (DSCLOG2's HS_SUMMON)
    (MISLEAD, TIME_DICE, bytes((ROUND_A_LEVEL[0],))),
)
FROM: Tuple[Tuple[int, int, int], ...] = (
    (SUNSTRIKE, LANDING, FIREBALL),       # (Finger of Death's own sound is a death knell)
    (TEMPEST, LANDING, LIGHTNING_BOLT),
)
# The program takes a spell of 328 (148h) or more for none: the cast routine (80580h) casts nothing, the caster
# level routine isn't asked (96E93h: no levels for the time or the dice), the cast's name isn't shown (754D6h).
# The last two compares made 342 (SPELLS_END); the cast routine's is DSCLOG2's site HS_LIMIT, which makes it 342
# too and has a wizard's spell cast with Iron Body on do nothing. An item's power of 148h or more is another kind of power (its own
# text, 9A9D4h; a weapon's 5D24Eh, a used item's 77D01h), so none of these spells is put on an item: no scroll
# or book teaches them (the defiler scrolls take the six, ravspells.SPELLS), only a level up's CHOOSE A SPELL.
PRIESTS = range(FIRST + len(SPELLS), FIRST + len(SPELLS) + 4)  # (the 9th- and 10th-level priest spells: ravpriest)
SPELLS_END = PRIESTS.stop  # (past the last new spell of all)
GAME_SPELLS_END = 0x148
LIMIT_SITES = ((0x96E93, "813ef543"), (0x754D6, "813ef543"))
CAST_LIMIT = (0x80593, "81fa4801")  # (HS_LIMIT's: "cmp dx,148h")


# Laeral's Invisible Blade is Mordenkainen's Sword's summons with the sword at the caster's whole wizard level, not
# half, and named Laeral's Blade (DSCLOG2's sites HS_SUMMON, at the summoning routine's spell, and HS_BLADE, at the
# sword's level).
HS_SUMMON, HS_BLADE, HS_LIMIT = 168, 169, 175
SUMMON_SPELL, SWORD_LEVEL = (0x8671D, "8b7e06"), (0x866F5, "2bc2d1f8")
# Mislead's double: a spell on the caster alone is cast past the summoning call ("jmp 7E70Bh"), so HS_SUMMON's site is
# there too and goes to that call's test for it (DSCLOG2's MISLEAD_CAST; the site numbers are all taken).
SELF_CAST = (0x7E48E, "e97a02")
# ... and where a creature the computer plays has picked whom to strike ("mov ax,[bx] / mov bx,[bp+0Ah]"): one that
# picks the caster takes the double, if it could have picked it (DSCLOG2's MISLEAD_LURE).
FOES_PICK = (0x5C5B5, "8b078b5e0a")


def program_patches() -> List[Patch]:
    """ravager.PATCHES': the spell limit at LIMIT_SITES made SPELLS_END; the cast's (HS_LIMIT), Laeral's
    blade's two sites and Mislead's two."""
    from .ravspells import site_bytes
    return [Patch(f"high_limit_{at:x}", at, bytes.fromhex(code) + GAME_SPELLS_END.to_bytes(2, "little"),
                  bytes.fromhex(code) + SPELLS_END.to_bytes(2, "little")) for at, code in LIMIT_SITES] + [
        Patch(name, at, bytes.fromhex(code), site_bytes(number, len(code) // 2))
        for name, number, (at, code) in (("hs_summon", HS_SUMMON, SUMMON_SPELL), ("hs_blade", HS_BLADE, SWORD_LEVEL),
                                         ("hs_limit", HS_LIMIT, CAST_LIMIT), ("hs_mislead", HS_SUMMON, SELF_CAST),
                                         ("hs_lure", HS_SUMMON, FOES_PICK))]


RECORD, NAME, SHORT = 0x20, 32, 9
SPELL_SIZE = RECORD + NAME + SHORT

# The icons, drawn for the mod (16 by 16): each spell's background (light, middle and dark shades mottled, the
# light one the top and left edges, EDGE the right and bottom), then its picture, a letter a colour of its key
# ('.' the background). As the game's own, a symbol is carved in: a line 'k' with its lit edge 'h' to the right
# or below (Daaki's picks for Iron Body and Immunity to Undeath, 2026-12-07). Every colour is made the nearest of the sequel's spell icons' own (STABLE).
Shades = Tuple[Tuple[int, int, int], Tuple[int, int, int], Tuple[int, int, int], Tuple[int, int, int]]
ART: Dict[int, Tuple[Shades, Dict[str, Tuple[int, int, int]], Tuple[str, ...]]] = {
    LIGHTNING_STORM: (  # (Lightning Storm)
        ((80, 60, 150), (52, 30, 120), (40, 16, 96), (20, 8, 50)),
        {'c': (89, 89, 109), 'C': (56, 56, 76), 'k': (28, 28, 40), 'y': (255, 255, 218), 'Y': (250, 222, 93), 'w': (255, 255, 255)},
        ('................',
         '...cccc..ccc....',
         '..cCCCCccCCCc...',
         '.cCCkkCCCCkCCc..',
         '.CkkkkkkkkkkkC..',
         '..kkYkkkkYkkk...',
         '....Yy....yY....',
         '...yY....Yy..Y..',
         '...Yyy...yYY.y..',
         '....wY....wy.Y..',
         '....Y....yY..yy.',
         '...Y.....Y....Y.',
         '...y....y.....y.',
         '..Y.....Y....Y..',
         '................',
         '................')),
    SUNSTRIKE: (  # (Sunstrike)
        ((250, 222, 93), (255, 182, 20), (230, 161, 0), (137, 101, 0)),
        {'o': (255, 125, 32), 'r': (198, 68, 16), 'W': (255, 255, 255), 'y': (255, 255, 218), 'Y': (250, 230, 117), 'k': (113, 12, 0)},
        ('................',
         '.r.o.r..........',
         '..oyyo..........',
         '.oyWWyo.........',
         'rYWWWWyr........',
         '.oyWWWYo........',
         '..oyWYYW........',
         '.r.o.rWyW.......',
         '.......WyW......',
         '........WyW.....',
         '.........WyW....',
         '..........WyW...',
         '...........WYo..',
         '..........ooWro.',
         '...........kork.',
         '................')),
    TEMPEST: (  # (Tempest)
        ((121, 121, 145), (89, 89, 109), (56, 56, 76), (28, 28, 40)),
        {'b': (109, 170, 238), 'B': (32, 117, 190), 'd': (4, 101, 165), 'w': (234, 234, 234), 'Y': (250, 222, 93), 'k': (28, 28, 40)},
        ('................',
         '...wwbbbbbww....',
         '..wbbBBBBBBbw...',
         '.wbBddddddBBbw..',
         '.bBdkkkkkkddBb..',
         '.bBdkbbbbkkdBb..',
         '.bBdkbYbBkkdBb..',
         '.bBddkbYBkddBb..',
         '..bBddkYkddBb...',
         '...bBBdYYBBb....',
         '.b...bbbYbb...b.',
         '..b.b...Y...b...',
         '.b...b..Y..b..b.',
         '...b...b.Y..b...',
         '..b..b...Y.b..b.',
         '................')),
    VOLCANIC_CIRCLE: (  # (Volcanic Circle)
        ((89, 56, 32), (56, 44, 28), (28, 20, 12), (4, 4, 8)),
        {'Y': (250, 222, 93), 'o': (255, 125, 32), 'r': (222, 0, 0), 'R': (137, 0, 0), 'y': (255, 255, 218)},
        ('................',
         '.....o..o..o....',
         '....oYooYooYo...',
         '...oYrrrrrrrYo..',
         '..oYrR.....RrYo.',
         '..YrR.......RrY.',
         '.oYr.........rYo',
         '..Yr.........rY.',
         '.oYr.........rYo',
         '..YrR.......RrY.',
         '..oYrR.....RrYo.',
         '...oYrrrrrrrYo..',
         '....oYooYooYo...',
         '.....o..o..o....',
         '................',
         '................')),
    LAERALS_BLADE: (  # (Laeral's Invisible Blade)
        ((198, 198, 214), (157, 157, 178), (121, 121, 145), (56, 56, 76)),
        {'w': (255, 255, 255), 'b': (109, 170, 238), 'B': (68, 141, 214), 'd': (56, 56, 76), 'y': (242, 242, 250)},
        ('................',
         '............w.b.',
         '...........w.b..',
         '..........w.b...',
         '.........w.b....',
         '........w.b.....',
         '.......w.b......',
         '......w.b.......',
         '.....w.b........',
         '..BB.wb.........',
         '...BBb..........',
         '....dB..........',
         '...dBdB.........',
         '..dB..dB........',
         '.BB.............',
         '................')),
    MYSTIC_SHIELD: (  # (Mystic Shield)
        ((161, 105, 190), (105, 64, 137), (76, 32, 165), (40, 0, 64)),
        {'w': (255, 255, 255), 'y': (242, 242, 250), 'p': (210, 113, 210), 'P': (145, 60, 145), 'k': (40, 20, 64), 's': (109, 89, 242)},
        ('................',
         '...yyyyyyyyyy...',
         '..yspppppppppy..',
         '..ysppppppPPPy..',
         '..yspppwpPPPPy..',
         '..ysppwwwPPPPy..',
         '..yspwwwwwPPPy..',
         '..yssppwPPPPPy..',
         '..yssppwPPPPPy..',
         '...yssppPPPPy...',
         '...ysspppPPPy...',
         '....yssppPPy....',
         '.....yssPPy.....',
         '......ysPy......',
         '.......yy.......',
         '................')),
    SUNBURST: (  # (Sunburst)
        ((255, 206, 0), (230, 161, 0), (206, 121, 0), (137, 101, 0)),
        {'W': (255, 255, 255), 'y': (255, 255, 218), 'Y': (250, 230, 117), 'o': (255, 125, 32)},
        ('................',
         '.......Y........',
         '..Y....Y....Y...',
         '...Y...y...Y....',
         '....Y..y..Y.....',
         '.....YyyyY......',
         '......yWWy......',
         '.YYyyyWWWWyyyYY.',
         '......yWWy......',
         '.....YyyyY......',
         '....Y..y..Y.....',
         '...Y...y...Y....',
         '..Y....Y....Y...',
         '.......Y........',
         '................',
         '................')),
    IRON_BODY: (  # (Iron Body: a great helm carved in, as the game carves its symbols)
        ((89, 89, 89), (56, 56, 76), (28, 28, 40), (12, 12, 12)),
        {'k': (161, 161, 161), 'h': (12, 12, 12)},
        ('................',
         '.....kkkkkh.....',
         '....kh.....kh...',
         '...kh.......kh..',
         '...kh.......kh..',
         '...kkkkkkkkkkh..',
         '...kh.......kh..',
         '...kkkkkkkkkkh..',
         '...kh..kh...kh..',
         '...kh..kh...kh..',
         '...kh..kh...kh..',
         '....kh.kh..kh...',
         '.....kkkkkkh....',
         '................',
         '................',
         '................')),
    UNDEATH_WARD: (  # (Immunity to Undeath: an ankh, a ward of life, carved in)
        ((255, 255, 218), (250, 222, 93), (230, 161, 0), (137, 101, 0)),
        {'k': (105, 56, 28), 'h': (255, 255, 255)},
        ('................',
         '......kkkh......',
         '.....kh..kh.....',
         '....kh....kh....',
         '....kh....kh....',
         '.....kh..kh.....',
         '..kkkkkkkkkkkh..',
         '..khhhhkhhhhhh..',
         '.......kh.......',
         '.......kh.......',
         '.......kh.......',
         '.......kh.......',
         '.......kh.......',
         '......kkkh......',
         '................',
         '................')),
    MISLEAD: (  # (Mislead: a triangle and its hollow reflection on the game's illusions' teal; Codex's, Daaki's pick, 2026-12-28)
        ((20, 182, 182), (40, 182, 157), (40, 182, 157), (0, 85, 85)),
        {'k': (0, 85, 85), 'h': (198, 198, 214), 'e': (218, 218, 218)},
        ('eeeeeeeeeeeeeeee',
         'e...............',
         'e......kh.......',
         'e.....kkkh......',
         'e....kkkkkh.....',
         'e...kkkkkkkh....',
         'e..kkkkkkkkkh...',
         'e...hhhhhhhhh...',
         'e...............',
         'e..kkkkkkkkkh...',
         'e...kh....kh....',
         'e....kh..kh.....',
         'e.....kkkh......',
         'e......kh.......',
         'e.......h.......',
         'e...............')),
}
ICON_BASE, TEXT_BASE = 21000, 1

# Their descriptions (SPIN the spell + 1), as the game's own: the name in capitals, two spaces, a terse line
# (the USE screen's box holds 7 lines of about 26 letters: Iron Body's, 184 letters, just fits)
TEXTS: Dict[int, str] = {
    LIGHTNING_STORM: "LIGHTNING STORM:  Bolts of lightning leap through a wide area before the caster. Inflicts 6 to "
                     "72 pts of damage, half on a saving throw.",
    SUNSTRIKE: "SUNSTRIKE:  A line of searing sunfire strikes one creature. Protection from fire does not help. "
               "Inflicts 8 to 64 pts of damage, half on a saving throw.",
    TEMPEST: "TEMPEST:  The fury of the Cerulean Storm. Each creature in the area takes 20 to 200 pts of damage; "
             "one that makes its saving throw is unharmed.",
    VOLCANIC_CIRCLE: "VOLCANIC CIRCLE:  Red-hot lava wells up from the ground over a wide area. Inflicts 8 to 80 pts "
                     "of fire damage. No saving throw.",
    LAERALS_BLADE: "LAERAL'S INVISIBLE BLADE:  Creates Laeral's Blade, a sword of force that fights for the caster "
                   "at the caster's full level. Lasts 1 round per level.",
    MYSTIC_SHIELD: "MYSTIC SHIELD:  Spells of 7th level and lower have no effect on the creature touched. Lasts 1 "
                   "round per level.",
    SUNBURST: "SUNBURST:  A globe of blinding light bursts around the target. Creatures in it that fail a saving "
              "throw are blinded for 2 to 8 rounds.",
    IRON_BODY: "IRON BODY:  The caster's body turns to living iron: Strength 20, half damage from fire, "
               "none from lightning or weapons below +3. The caster's wizard spells fail. Lasts 1 round per level.",
    UNDEATH_WARD: "IMMUNITY TO UNDEATH:  Party members near the caster gain +20 to saving throws against level "
                  "drain, paralysis, fear, charm and the powers of monsters. Lasts 1 round per level.",
    MISLEAD: "MISLEAD:  The caster turns invisible, even while attacking, and leaves a double in plain sight. The double "
             "can't be hurt and can't attack. Lasts 1 round per level.",
}


# Two of the game's own 8th- and 9th-level spells whose description is a leftover DOS line ("copy c:foo.bat
# ..\RES\text\BIGBYFST.spn ..."): theirs, read from their records (the Clenched Fist a summoned fist, as
# Mordenkainen's Sword is a summoned sword; the Crushing Hand 1d10 crushing damage and Paralyzed, effect 69, for a
# round a level, no save)
BIGBYS_FIST, BIGBYS_HAND = 92, 102
BIGBY_TEXTS: Dict[int, str] = {
    BIGBYS_FIST: "BIGBY'S CLENCHED FIST:  A huge fist of force appears and fights for the caster. Lasts 1 round per "
                 "level.",
    BIGBYS_HAND: "BIGBY'S CRUSHING HAND:  A huge hand of force crushes one creature for 1 to 10 pts of damage and "
                 "holds it for 1 round per level. No saving throw.",
}


def stock_record(chunks: gff.Chunks, spell: int) -> bytes:
    """The sequel's own record of SPELL, whole."""
    data = chunks[("DATA", spell)]
    if len(data) != SPELL_SIZE:
        raise ValueError(f"spell record {spell} is {len(data)} bytes")
    return data


def record(chunks: gff.Chunks, spell: int) -> bytes:
    """Spell SPELL's 73-byte record, from the sequel's own records (CHUNKS, its RESOURCE.GFF's)."""
    out = bytearray(stock_record(chunks, TEMPLATES[spell])[:RECORD])
    for which, at, other in FROM:
        if which == spell:
            out[at] = stock_record(chunks, other)[at]
    for which, at, value in PATCHES:
        if which == spell:
            out[at:at + len(value)] = value
    return bytes(out) + NAMES[spell].ljust(NAME, b"\0") + SHORT_NAMES[spell].ljust(SHORT, b"\0")


def texts() -> Dict[Tuple[str, int], bytes]:
    """Their descriptions and Bigby's two (SPIN the spell + 1)."""
    return {("SPIN", spell + TEXT_BASE): text.encode("ascii") + b"\r\n"
            for spell, text in (*TEXTS.items(), *BIGBY_TEXTS.items())}


def _mottle(seed: int):
    """A fixed run of numbers for a background's mottling (the same on every machine)."""
    while True:
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        yield seed >> 16


def drawn(spell: int, stable: List[Tuple[int, Tuple[int, int, int]]]) -> List[List[int]]:
    """ART's SPELL as palette numbers, each colour the nearest of STABLE's."""
    (light, middle, dark, edge), key, rows = ART[spell]
    near: Dict[Tuple[int, int, int], int] = {}

    def colour(rgb: Tuple[int, int, int]) -> int:
        if rgb not in near:
            near[rgb] = min(stable, key=lambda e: sum((a - b) ** 2 for a, b in zip(e[1], rgb)))[0]
        return near[rgb]
    rolls = _mottle(sum(NAMES[spell]))
    out = []
    for y, row in enumerate(rows):
        line = []
        for x, ch in enumerate(row):
            if x == 15 or y == 15:
                rgb = edge
            elif x == 0 or y == 0:
                rgb = key["e"] if ch == "e" else light  # (e: Mislead's edge, the illusions' silver)
            elif ch != ".":
                rgb = key[ch]
            else:
                roll = next(rolls) % 10
                rgb = light if roll < 2 else dark if roll > 6 else middle
            line.append(colour(rgb))
        out.append(line)
    return out


def icons(chunks: gff.Chunks, stable: List[Tuple[int, Tuple[int, int, int]]], palette) -> Dict[Tuple[str, int], bytes]:
    """ICON 21000 + each spell: its ART in the sequel's icon colours (STABLE)."""
    return {("ICON", ICON_BASE + spell): art.plnr_frames([drawn(spell, stable)]) for spell in ART}


def chunks(resource: gff.Chunks, stable, palette) -> Dict[Tuple[str, int], bytes]:
    """The chunks the copy gains for them: DATA 328-337, their icons and their descriptions."""
    out: Dict[Tuple[str, int], bytes] = {("DATA", spell): record(resource, spell) for spell in SPELLS}
    out.update(icons(resource, stable, palette))
    out.update(texts())
    return out
