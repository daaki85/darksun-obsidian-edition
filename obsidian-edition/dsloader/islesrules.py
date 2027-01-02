"""Grey Isles defaults, AD&D 2e. See reports/grey-isles-stats for sources,
conversion notes and abilities that need more than a creature record.
"""
from dataclasses import dataclass

from . import bookpowers, tables


@dataclass(frozen=True)
class Profile:
    level: int
    hp: int
    ac: int
    thac0: int
    move: int
    size: str
    xp: int
    # Per set: full attacks, dice, sides, bonus. SSI stores attacks in halves.
    strikes: tuple
    alignment: int = 5  # neutral
    race: int = 12     # monster, not a PC race or elemental
    # The games use a fighter sheet for monsters. The earth druid is class 6.
    profession: int = 9
    abilities: tuple = (12,) * 6  # unmodified attacks, as on SL's ssurran sheet
    # Fights with a weapon from its pack for the first set: the sheet's weapon rate is that set's alone.
    armed: bool = False
    psp: int = 0
    psionics: int = 0  # Shattered Lands' list of powers, 1 to 9 (areapowers.py)
    resistance: int = 0
    sl_kind: int = 0
    wake_resist: int = 0
    save_as: int = 0

    def defaults(self):
        _, dice, sides, bonus = self.strikes[0]
        return dict(level=self.level, hp=self.hp, ac=self.ac, thac0=self.thac0, xp=self.xp,
                    attacks=min(12, 2 * sum(hit[0] for hit in self.strikes)), dice=dice, sides=sides, bonus=bonus)

    def saves(self, level):
        return tables.class_saves([(self.profession, self.save_as or level)])


# No individual HP printed: average d8s, rounding down once.
def average(hd):
    return hd * 9 // 2


# Terrors Beyond Tyr pp.75, 103, 84. The two shapes use the Monstrous
# Manual p.60 doppleganger's explicit fighter-10 saving throw exception.
MASK = Profile(6, average(6), 6, 15, 12, "L", 975, ((2, 2, 4, 2), (1, 1, 4, 0)),
               alignment=9, sl_kind=24, save_as=10)
SSURRAN = Profile(3, average(3), 4, 17, 12, "M", 270, ((1, 1, 8, 4),), alignment=2, sl_kind=19)
# The pens (Terrors Beyond Tyr p. 103 gives only adult stats). One HD less, smaller claws.
PENS_YOUNG = Profile(2, average(2), 4, 19, 12, "M", 65, ((1, 1, 4, 0),), alignment=2, sl_kind=19)
CHIEF = Profile(8, average(8), 4, 13, 12, "M", 975, SSURRAN.strikes, alignment=2, sl_kind=19)
RAAIG = Profile(8, average(8), 0, 13, 9, "M", 3000, ((1, 1, 8, 0),), alignment=2, race=9,
                resistance=50, sl_kind=8, wake_resist=9)

# Terrors Beyond Tyr pp.70-71 (PDF 71-72): the meorty, with the hit points, THAC0 and HD of the printed Law-Keeper of
# Bodach, a judge of 15 HD. The book's 18/00 STR (+3 to hit, +6 damage) is 19 in the game: +3 and +7. Its one power score,
# 15, is CON 18 and WIS 19 here: the game takes 2 to 6 off them, by the power. DEX 18 (the user's pick; its two printed
# judges have 15 and 17) takes the AC from 0 to -4. The staff in its pack deals the blows.
MEORTY = Profile(15, 94, 0, 6, 12, "M", 30000, ((2, 1, 6, 0),), alignment=3, race=9,
                 abilities=(19, 18, 18, 17, 19, 12), psp=80, psionics=5, resistance=25, sl_kind=8, wake_resist=9)
# Terrors Beyond Tyr p.127 (PDF 128): the thinking zombie, still at its task, two HD over the least the book gives one (the
# user's pick, 2026-12-25): 7+6 HD, so THAC0 13 and 65 XP more for each HD, AC 6 before DEX and the shield in its pack, two
# blows. The book's STR is 18/76 (+2 to hit, +4 damage); the user picked 19 (+3 and +7). Kind 19 is its half damage from
# fire. The judge's dead guards.
COURT_GUARD = Profile(7, average(7) + 6, 6, 13, 12, "M", 550, ((2, 1, 6, 0),), alignment=6, race=9,
                      abilities=(19, 16, 12, 9, 12, 12), sl_kind=19)

# City-State of Tyr pp.26, 67 and Dune Trader p.95. Use printed NPC
# THAC0 and abilities. XP where omitted follows DMG p.47, tables 31-32.
IBL = Profile(3, 15, 10, 18, 12, "M", 65, ((1, 1, 6, 0),), race=1, abilities=(14, 10, 14, 10, 14, 13))
VES = Profile(1, 7, 10, 20, 12, "M", 15, ((1, 1, 2, 0),), race=1, alignment=4,
              abilities=(7, 14, 12, 10, 13, 16))
WAVIR = Profile(5, 30, 6, 16, 12, "M", 175, ((1, 1, 6, 0),), race=1)
CROSSBOW = Profile(5, 30, 6, 16, 12, "M", 270, ((1, 1, 4, 0),), race=1)
# The house's captain: a 7th-level fighter with the Arena Guard's abilities (the user's pick, 2026-12-22); bare
# fists (1d2) until a weapon from his pack, his AC from the armour he wears.
CAPTAIN = Profile(7, 45, 10, 14, 12, "M", 650, ((1, 1, 2, 0),), race=1, abilities=(17, 18, 18, 12, 16, 12))
DRUID = Profile(9, 47, 6, 16, 12, "M", 2000, ((1, 1, 6, 0),), race=1, profession=6,
                abilities=(14, 12, 18, 18, 13, 15))

# Terrors of the Desert, Floater sheet (PDF 45). Revised Wanderer's
# Chronicle pp.127-128 and 123. Dune Trader p.84 (pack kank).
# A floater's first tentacle is a set of its own: the kind's paralysis comes with the first set's hits, so one a round.
FLOATER = Profile(3, average(3), 8, 17, 12, "S", 420, ((1, 1, 4, 0), (5, 1, 4, 0)), psp=90, psionics=9,
                  sl_kind=bookpowers.FLOATER)
GIANT = Profile(14, average(14), 4, 7, 15, "H", 6000, ((1, 2, 8, 8),), alignment=6, sl_kind=bookpowers.GIANT)
# The thri-kreen's race is for its bite: from the 5th level both games make it paralyse for 2d8 rounds, unless saved against,
# in place of the soldier kank's poison (class O: it takes hold after 2d12 rounds, Terrors of the Desert, PDF p. 56, and lasts
# 2d6 hours, DMG p. 73). Only the Far Sands' soldiers have the level (the layout's); the pack kank here and the arena's don't bite so. sizes.py keeps them large.
KANK = Profile(2, 10, 5, 19, 15, "L", 35, ((1, 1, 6, 0),), race=8)
ERDLU = Profile(3, average(3), 7, 17, 12, "M", 65, ((1, 1, 6, 0), (1, 1, 4, 0)))

# City by the Silt Sea, monster book pp. 30–31. Two claws and a bite. The stinger, which the page has it use before
# anything else, goes with the first claw: a set of its own, so it can paralyse once a round (bookpowers.WALL_WALKER).
WALL_WALKER = Profile(6, average(6), 3, 14, 9, "M", 1500, ((1, 2, 6, 0), (1, 2, 6, 0), (1, 2, 4, 0)),
                      alignment=3, abilities=(12, 12, 12, 6, 12, 12), psp=80, sl_kind=bookpowers.WALL_WALKER, wake_resist=15)

# City by the Silt Sea, monster book p. 26: no special defences, no special attacks (the slime the
# figure is built on is immune to crushing and pointed weapons and burns with acid: kind 0 clears both).
SILT_SPAWN = Profile(2, average(2), 8, 19, 15, "M", 65, ((1, 1, 8, 0),))

# Terrors of the Desert, Silt Runner (PDF p. 82): small (3-4 feet), AC 7 from hard scales, HD 2,
# THAC0 19, MV 48, chaotic evil, 35 XP; claws 1d3/1d3 and teeth 1d6, or one blow by weapon. A
# band's leader has 4 HD, thick scales and a shield (AC 5, 120 XP). Their psionics (combat mind,
# see sound) aren't kept.
SILT_RUNNER = Profile(2, average(2), 7, 19, 48, "S", 35, ((2, 1, 3, 0), (1, 1, 6, 0)), alignment=9)
# The armed ones strike with the weapon in hand and keep the bite (the user's ask, 2026-12-22: the book gives
# the weapon in place of all three).
SILT_SPEARMAN = Profile(2, average(2), 7, 19, 48, "S", 35, ((1, 1, 6, 0), (1, 1, 6, 0)), alignment=9, armed=True)
# (AC 6 bare: the wooden shield he carries makes it the book's 5)
SILT_LEADER = Profile(4, average(4), 6, 17, 48, "S", 120, ((1, 1, 8, 0), (1, 1, 6, 0)), alignment=9, armed=True)

# Kind 23 is what the books give every golem: only +1 weapons, no poison, charm or hold (Terrors Beyond Tyr).
# The Druid's wood golem: Terrors of the Desert, PDF p. 51, two fists of 2d8 and 3 more. It casts from the Sphere of the
# Cosmos; its layout gives the spells and the INT of 10 without which the game's creatures never think of one (the page's is 2-4).
# 14 dice for the page's 8 and a CON of 20, THAC0 7 and 9,000 XP for 3,000: with 47 hit points it fell to one round before it moved.
WOOD_GOLEM = Profile(14, average(14) + 14 * 5, 6, 7, 6, "L", 9000, ((2, 2, 8, 3),), race=14, sl_kind=23,
                     abilities=(12, 12, 20, 3, 12, 12))
# Draj's golem of obsidian: as strong as Wake of the Ravager's own golem (object 540), one blow of 4d10.
# Its kind is the golems' with the smash of its two fists (bookpowers.OBSIDIAN).
OBSIDIAN_GOLEM = Profile(12, 96, 4, 9, 6, "L", 9000, ((1, 4, 10, 0),), race=14, sl_kind=bookpowers.OBSIDIAN)

# Draj's jaguar: Monstrous Manual p. 36, two claws, the hind claws' rake and a bite. The book rakes when both front claws
# hit; the games can't tie one blow to another, so each hind claw rolls to hit. 8 hit dice for the page's 4+1, as Daaki picked
# (2026-12-25), to be a match for a party that has come as far as Draj; THAC0, saves and experience points are those of 8 dice
# (DMG p. 47, the page's own two dice more for its attacks). DEX 18, for with 12 it never moved before anybody of the party and
# was dead before its first blow in every fight played; CON 20 (+5 a die): one round of such a party deals 50 to 60.
JAGUAR = Profile(8, average(8) + 8 * 5, 6, 13, 15, "L", 1400, ((2, 1, 3, 0), (2, 1, 4, 1), (1, 1, 8, 0)),
                 abilities=(12, 18, 20, 3, 12, 12))
# The white one that hides in the hemp outside Draj: the same beast, old and wary, with one die more and what goes with it.
WHITE_JAGUAR = Profile(9, average(9) + 9 * 5, 6, 11, 15, "L", 2000, JAGUAR.strikes, abilities=JAGUAR.abilities)

# The braxat: Dark Sun Campaign Setting p. 88, as an arena's champions: 14 hit dice for the page's 10, and a CON of 22, whose
# +6 a die makes 147 hit points of the dice's average 63 (the user's rule, 2026-12-25: hit points past the book's come from
# more hit dice and a higher CON, never from a number of our own). What the dice bring with them comes too: THAC0 7 for the
# page's 11, a 14th level's saves, and 9,000 experience points for 5,000 (DMG p. 47, 1,000 for each die past 13).
# Its spiked club deals 2d4 and 10 more. The 10 comes from a STR of 22, which the games add to a blow by hand and by club
# alike (+4 to hit), so the sheet's THAC0 is 11. Its powers work on a 15 (the page's score), which the games take from WIS: 19
# less 4 for Psychic Crush, 5 for Psionic Blast. The page gives no DEX: 16 is ours, as the judge's guards have (it moves at 15, a
# human at 12), and takes the AC from 0 to -2. Two blows a round for the page's one are the game's own set piece's, the
# Animated Statue (object 35, which has four).
BRAXAT = Profile(14, average(14) + 14 * 6, 0, 11, 15, "H", 9000, ((2, 2, 4, 0),), alignment=6,
                 abilities=(22, 16, 22, 14, 19, 12), armed=True, psp=80, sl_kind=18)

# The Dragon, for a map of the player's own (crimsonsands.py): the original Wanderer's Journal p. 89. The games stop at level 30 for
# the page's 32 dice, which gives the same THAC0 and saves. Not kept: that only a weapon of +2 or better harms it, its breath,
# its spells and its psionics, which the map's maker can give it.
DRAGON = Profile(30, 250, -10, -3, 15, "G", 42000, ((2, 2, 10, 15), (1, 4, 12, 0), (1, 5, 10, 0)), alignment=3,
                 abilities=(12, 12, 12, 20, 12, 12), resistance=80)

# The silt horrors, with more hit dice and CON than their pages give, by the user's rule (2026-12-25, the braxat above): with
# the pages' a party of 8th level killed each in a round and took 0 to 15% of its hit points (played 2026-12-31).
# One of the white horror's ten tentacles (Terrors of the Desert, PDF page 80), each its own foe as in the game's own silt
# horror (object 119, ten of them). It hits and saves as the 14 HD beast. The second blow is the grip's, which squeezes a
# held victim for 1d8 more each round. The page severs one with 10 hit points; here each has 4 dice and a CON of 16 (+2 a
# die), so it takes two good blows. The page moves the beast at 3 and gives its tentacles a reach of 50
# feet: as each is a foe by itself, it moves at 12 to reach as far. A tenth of the page's 7,000 XP.
WHITE_HORROR = Profile(4, average(4) + 4 * 2, 8, 7, 12, "G", 700, ((2, 1, 8, 0),), abilities=(12, 12, 16, 3, 12, 12), save_as=14)
# The red one (Terrors Beyond Tyr, PDF page 96), old and grown: 12 dice for the page's 8, a CON of 18 (+4 a die), a DEX of 16
# (2 better than the page's AC), and what goes with the dice (THAC0 9, 6,000 XP for 2,000: DMG p. 47). Its eight tentacles are
# two sets of the game's, six attacks being the most one holds; the land's move. The bite comes first, since the paralysis
# goes with the first set's hits.
RED_HORROR = Profile(12, average(12) + 12 * 4, 6, 9, 6, "L", 6000, ((1, 1, 6, 0), (4, 1, 8, 0), (4, 1, 8, 0)),
                     abilities=(12, 16, 18, 6, 12, 12), sl_kind=bookpowers.HORROR)
# The black one (PDF page 94), one attack for all its tentacles: 7 dice for the page's 5, a CON of 16, a DEX of 16, THAC0 13
# and 1,400 XP for 650.
BLACK_HORROR = Profile(7, average(7) + 7 * 2, 7, 13, 9, "M", 1400, ((1, 1, 4, 0), (1, 1, 8, 0)),
                       abilities=(12, 16, 16, 6, 12, 12), sl_kind=bookpowers.HORROR)
# Terrors of the Desert, PDF page 71: the razorwing, two wings and a bite; it flies at the pace of the game's wyverns (24),
# not the page's 30. 6 dice for the page's 4 and a CON of 16, THAC0 15 and 975 XP for 420: four of the page's fell in two rounds.
RAZORWING = Profile(6, average(6) + 6 * 2, 3, 15, 24, "M", 975, ((2, 2, 4, 0), (1, 1, 4, 0)), abilities=(12, 12, 16, 7, 12, 12))

# People drawn on a body of the game's own that kept that body's sheet: its numbers stay, but not its class,
# race or spells (the Sage's and Linara's preserver lists, the halfling's cleric list). Fighters, as the
# game's own merchants and guards are; the pilots and Garr are the mul the figure shows (art README).
SALT_TRADER = Profile(6, 12, 10, 19, 12, "M", 1000, ((1, 1, 2, 0),), alignment=0, race=1)
SURVIVOR = Profile(9, 18, 10, 18, 12, "M", 2000, ((1, 1, 2, 0),), alignment=0, race=1)
HAULER = Profile(5, 20, 10, 18, 12, "M", 650, ((1, 1, 2, 0),), alignment=0, race=1)
SALT_GUARD = Profile(5, 25, 10, 16, 12, "M", 270, ((1, 1, 2, 0),), alignment=0, race=7)

PROFILES = {
    "doppelganger": MASK, "ruler": MASK, "dirssa": SSURRAN, "female": SSURRAN,
    "warrior": SSURRAN, "chief": CHIEF, "kivssan": RAAIG, "watcher": RAAIG, "patriarch": IBL,
    "matriarch": VES, "daughter": VES, "guard": WAVIR, "cell-guard": WAVIR, "agent": CROSSBOW, "druid": DRUID,
    "floater": FLOATER, "giant": GIANT, "kank": KANK, "erdlu": ERDLU, "wall-walker": WALL_WALKER,
    "silt-spawn": SILT_SPAWN, "silt-runner": SILT_RUNNER, "silt-spearman": SILT_SPEARMAN,
    "silt-leader": SILT_LEADER, "captain": CAPTAIN, "wood-golem": WOOD_GOLEM, "chief-giant": GIANT,
    "obsidian-golem": OBSIDIAN_GOLEM, "jaguar": JAGUAR, "white-jaguar": WHITE_JAGUAR, "braxat": BRAXAT, "salt-trader": SALT_TRADER,
    "survivor": SURVIVOR, "heir": SURVIVOR, "heir-well": SURVIVOR, "survivor-well": HAULER, "salt-guard": SALT_GUARD,
    "meorty": MEORTY, "court-guard": COURT_GUARD,
    "white-horror": WHITE_HORROR, "red-horror": RED_HORROR, "black-horror": BLACK_HORROR, "razorwing": RAZORWING,
    "dragon": DRAGON,
}
