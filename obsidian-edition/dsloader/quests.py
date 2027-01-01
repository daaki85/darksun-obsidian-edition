"""The game's quests, for the Journal tab: which are open and which are finished in the game
being played.

The game keeps no quest log. Its scripts keep a story's progress in global flags (a bit each where
game.flags_pointer says, SAVE chunk 29) and global numbers (words where game.numbers_pointer says,
SAVE chunk 30), and reward a deed through script 74's routines ("... receives N experience
points!") or with an award of their own. QUESTS is a table of those deeds, made by reading the scripts around each
reward (questdraft.py drafts it; DEVELOPMENT-SCREENS.md's The Journal tab tells how) and written
in the project's own words: nothing here is the game's text.

A quest is FINISHED when one of its `done` conditions holds, or when its `reward` (the area, the
amount and whose it was) is among the journal's own reward entries; OPEN when it isn't finished
and one of its `given` conditions holds; otherwise it isn't known to the player and isn't listed.
A quest with no `given` is seen only once finished. `told` is shown while it is open and says
only what the party was told when it was given; `ended` is shown once finished.

Each quest says how sure its conditions are:
  HIGH    its done flag (or number) is set within questdraft.NEAR commands of a reward in the
          script named, and no script clears it;
  MEDIUM  its done condition was read by hand to lie on the reward's way but further off, or it
          is finished by its reward's message alone (no flag kept: the area, amount and receiver
          are one no other reward of the game shares).
tests/test_quests.py holds the table to that with the game's GPLDATA.GFF (DSUN_GPLDATA).
"""

import json
import os
import re
import struct
from typing import Dict, Iterable, List, NamedTuple, Optional, Sequence, Tuple

from . import game, gff

HIGH, MEDIUM = "high", "medium"
OPEN, FINISHED = "open", "finished"
FLAG_BYTES = (game.FLAG_COUNT + 7) // 8  # (SAVE chunk 29: 101 bytes)
NUMBER_COUNT = 200  # (SAVE chunk 30: 400 bytes)
# The scripts' long numbers (0Ah/8Ah variables, 32 bits: game.longs_pointer, SAVE chunk 31) are read as two numbers each after those
LONG_COUNT = 20
READ_COUNT = NUMBER_COUNT + 2 * LONG_COUNT
SAVE_FLAGS, SAVE_NUMBERS, SAVE_LONGS = ("SAVE", 29), ("SAVE", 30), ("SAVE", 31)

Cond = Tuple  # ("flag", n), ("number", n, at least), ("bit", n, bit): a bit of a global number, or ("all", conditions...)


def F(n: int) -> Cond:
    """Flag N is set."""
    return ("flag", n)


def B(n: int, bit: int) -> Cond:
    """Bit BIT of global number N is set (an area layout's packed quest flag: DEVELOPMENT-AREAS.md)."""
    return ("bit", n, bit)


def N(n: int, least: int) -> Cond:
    """Global number N is LEAST or more."""
    return ("number", n, least)


def All(*conds: Cond) -> Cond:
    """Every one of CONDS holds (for a quest's ends and turns)."""
    return ("all", *conds)


class Reward(NamedTuple):
    """A reward message of script 74's routines, as the journal keeps it."""
    regions: Tuple[int, ...]  # where it is given (the journal entry's region)
    xp: int
    party: bool  # "Each party member receives ..." (else one person by name)


class Quest(NamedTuple):
    key: str
    name: str
    area: str
    ended: str  # shown once finished
    told: str = ""  # shown while open: what the party was told
    given: Tuple[Cond, ...] = ()  # any of them: the quest is known
    done: Tuple[Cond, ...] = ()  # any of them: it is finished
    steps: Tuple[Cond, ...] = ()  # an open quest's progress: how many of these hold
    reward: Optional[Reward] = None  # finished too when the journal holds this reward
    confidence: str = HIGH
    sites: Tuple[Tuple[int, int], ...] = ()  # the rewards it was read from: (GPL script, offset)
    ours: bool = False  # the Loader's own content (its flags: DEVELOPMENT.md's The Loader's game flags)
    # Other ways it can end, each (condition, what is shown then): the first that holds, when no done condition
    # does. A quest whose giver or whose subject was killed ends so, and says what became of it.
    ends: Tuple[Tuple[Cond, str], ...] = ()
    # The ways a done quest can turn out, each (condition, what is shown then): the first that holds is shown
    # for `ended` (one of its done conditions, or a fact that changes it after).
    turns: Tuple[Tuple[Cond, str], ...] = ()
    # What an open quest says as it goes on, each (condition, what is shown then): the first that holds, for `told`.
    stages: Tuple[Tuple[Cond, str], ...] = ()


ARENA, PENS, SEWERS = "The arena", "The slave pens", "The sewers of Draj"
WAGONS, TEMPLE, NOTAKU, TEAQUETZL = "The wagon train", "The buried temple", "Notaku the trader", "Teaquetzl"
SPRINGS, CASTLE, DARKHOLD = "The hot springs", "Tara's castle", "Darkhold"
ISLES_ROAD, ISLES, DRAJ = "The Grey Isles road", "The Grey Isles", "The city of Draj"

QUESTS: Tuple[Quest, ...] = (
    # ---- the arena and the slave pens (regions 42 and 41) ----
    Quest("bound-prisoner", "Water for the bound prisoner", ARENA,
          "The prisoner tied up in the arena was given water.",
          done=(F(26),), sites=((5, 408), (5, 649))),
    # (30 as he asks; 29 as he is let in, read by hand on the way to the reward: the talk sets a local the
    # reward waits for as it ends)
    Quest("semyon-alliance", "Semyon and the Veiled Alliance", ARENA,
          "Semyon was welcomed into the Veiled Alliance and stayed behind to guard the way out.",
          "Semyon guessed the party belongs to the Veiled Alliance and asked to join it.",
          given=(F(30),), done=(F(29),), confidence=MEDIUM, sites=((5, 3697),)),
    Quest("arena-ring", "The dead prisoner's ring", ARENA,
          "A ring was found on the body of the arena's prisoner.",
          done=(F(783),), ours=True),
    Quest("gilal", "Gilal's pain", PENS,
          "Dinos laid his hands on Gilal and the pain left her.",
          "Gilal is seized by a searing pain in her head whenever she tries to remember.",
          given=(F(527),), done=(F(528),), sites=((139, 331),)),
    Quest("pens-door-east", "A secret door in the pens (east)", PENS,
          "A hidden button opened a secret door in the east of the pens.",
          done=(F(517),), sites=((137, 6704),)),
    Quest("pens-door-west", "A secret door in the pens (west)", PENS,
          "A hidden button opened a secret door in the west of the pens.",
          done=(F(518),), sites=((137, 7051),)),
    Quest("water-pot", "Water to carry", PENS,
          "The party's water pot was filled.",
          done=(F(522),), sites=((137, 7885), (137, 8229))),
    Quest("shipment", "The guards' crate", PENS,
          "Semyon was told about the weapon that came in the guards' crate.",
          "Semyon saw the guards fuss over a crate of weapons. He thinks it isn't far away.",
          given=(F(756),), done=(B(239, 12),), ours=True,
          stages=((F(758), "The party found the weapon from the guards' crate. Semyon doesn't know yet."),),
          # (Semyon dead, or the party out of the pens: there is nobody left to tell)
          ends=((All(F(756), F(771)), "Semyon died before anyone told him what was in the guards' crate."),
                (All(F(756), F(503)), "The party left the pens before Semyon heard what was in the guards' crate."))),
    # (mirlon.py's bits. 548: escape talked of; 512: he has the gem; 551: Pehtucl's offer, so his name, heard)
    Quest("mirlon", "Mirlon's escape", PENS,
          "Mirlon's patron was Pehtucl, the head templar.",
          "Mirlon wants to escape with the party. He needs money for it first.",
          given=(F(548), F(512)), done=(B(239, 13), B(238, 13)), ours=True,
          stages=((B(239, 6), "Mirlon's directions lead to Pehtucl's room, and Pehtucl is dead. Mirlon doesn't know it yet."),
                  (F(512), "Mirlon has the gem. His patron in the city bribed the guard captain.")),
          turns=((All(B(239, 13), F(551)),
                  "Mirlon learned that Pehtucl is dead. The templar had promised him 500 ceramic for the party."),
                 (B(239, 13), "Mirlon learned that the templar is gone, and his 500 ceramic with him.")),
          ends=tuple((All(F(n), F(503)), "The party left the slave pens without Mirlon.") for n in (548, 512))),
    Quest("proper-meal", "A proper meal", PENS,
          "Dinos cooked the arena's vulture as it should be cooked and shared it with the party.",
          done=(F(781),), ours=True),
    Quest("champions", "King of the pens", ARENA,
          "The party fought the champions sent to test the new king of the pens.",
          "A party member killed Scar and is king of the pens. The arena will not let that rest.",
          given=(F(759),), done=(F(807),), ours=True),
    # (503 is set 18 commands after the reward, in the same "into the sewers" branch)
    Quest("escape", "Out of the slave pens", PENS,
          "The party escaped from the slave pens of Draj.",
          done=(F(503),), confidence=MEDIUM, sites=((137, 1021), (137, 1034))),
    # ---- the sewers (region 40) ----
    # (449: she is untied, script 117; 464: her father's thanks, script 125's own award)
    Quest("chiefs-daughter", "The chief's daughter", SEWERS,
          "The chief of the Tari has his daughter back.",
          "The Tari chief's daughter is free of her bonds. Her father will want to hear of it.",
          given=(F(449),), done=(F(464),), sites=((117, 289), (125, 2796))),
    Quest("parted-water", "The staff and the water", SEWERS,
          "A staff parted the water and opened a way down.",
          done=(F(466),), sites=((124, 289),)),
    Quest("drain-lever", "A lever in a drain", SEWERS,
          "A lever hidden in a sewer drain was found and pulled.",
          reward=Reward((40,), 500, False), confidence=MEDIUM, sites=((124, 2202),)),
    # ---- the wagon train (region 8) ----
    Quest("rope", "A rope from a plant", WAGONS,
          "A rope-like plant gave the party a length of rope.",
          done=(F(724),), sites=((210, 54),)),
    Quest("captives", "The caravan's captives", WAGONS,
          "The captives were brought back to their wagons.",
          reward=Reward((8,), 3000, True), confidence=MEDIUM, sites=((210, 915),)),
    # (268 is set when he agrees and cleared by the last battle's script 62: the reward is kept too)
    Quest("kalinin", "Kalinin's warriors", WAGONS,
          "Kalinin agreed to stand with the alliance.",
          done=(F(268),), reward=Reward((8,), 1000, True), confidence=MEDIUM, sites=((208, 3066),)),
    # ---- the buried temple (region 45) ----
    # (616, 595, 596: each crystal's part done; 597: both set in the altar, 16 commands before the reward)
    Quest("temple", "The shades of the temple", TEMPLE,
          "Tynan and Tristram were freed and their temple made whole.",
          "The shades of Tynan and Tristram are bound to crystal hearts. Their temple may hold the way to free them.",
          given=(F(616), F(595), F(596)), done=(F(597),), steps=(F(616), F(595), F(596)),
          reward=Reward((45,), 6000, True), confidence=MEDIUM,
          sites=((170, 219), (163, 1943), (163, 2274), (163, 2383), (163, 2879))),
    # ---- Notaku's errands (region 7; number 96 is how far they have come) ----
    Quest("notaku-delivery", "A delivery for Notaku", NOTAKU,
          "The bag of pith reached Father Garyn and Notaku paid for the errand.",
          "Notaku asked the party to carry a bag of ranike tree pith to Father Garyn in Teaquetzl, and to come back for payment.",
          given=(F(581),), done=(N(96, 2),), sites=((156, 278),)),
    # (4 is set when the next errand is given, in the talk the reward opens)
    Quest("notaku-bloom", "Notaku's second errand", NOTAKU,
          "A terror bloom was found and brought to Notaku.",
          "Notaku has a second, more dangerous errand for the party.",
          given=(N(96, 2),), done=(N(96, 4),), confidence=MEDIUM, sites=((156, 636),),
          # (199 and 579: the errand told and taken on, script 155)
          stages=((F(199), "Notaku needs a terror bloom for a client. Look for one due west of him, among the rampagers."),)),
    # (5 or 6 is set at the end of the talk the reward opens)
    Quest("notaku-stinger", "Notaku's urgent errand", NOTAKU,
          "A mastyrial's stinger was brought to Notaku.",
          "Notaku urgently needs a rare spell component for a client of his.",
          given=(N(96, 4),), done=(N(96, 5),), confidence=MEDIUM, sites=((156, 1613),),
          stages=((F(579), "Notaku needs a mastyrial's stinger for a client. It's worthless unless the mastyrial has "
                           "eaten quirri birds."),)),
    # ---- the sand oasis (region 18) ----
    Quest("oasis-seed", "A seed for the oasis", "The sand oasis",
          "A seed was planted where it can grow, to the joy of the oasis's keeper.",
          done=(F(413),), sites=((109, 2605), (109, 3144))),
    # ---- the elven caravan and the messenger route (regions 26 and 9) ----
    Quest("hesutu", "A purpose for Hesutu", "The elven caravan",
          "Hesutu found a purpose again and thanked the party for it.",
          reward=Reward((26,), 1000, True), confidence=MEDIUM, sites=((35, 77),)),
    Quest("dispatch", "A templar's dispatch", "The messenger route",
          "A dispatch meant for Draj's templars was read.",
          done=(F(247), *(B(238, bit) for bit in (3, 7, 11))),  # (any of the four letters: messengers.READ)
          sites=((58, 2390),)),
    Quest("freed-slave", "The drugged slave", "The messenger route",
          "A noble-born slave bound for Draj was set free and left for home.",
          reward=Reward((9,), 3000, True), confidence=MEDIUM, sites=((134, 1651),)),
    # ---- the hot springs (region 35) ----
    Quest("hot-springs", "The hot springs", SPRINGS,
          "The templar's men no longer hold the hot springs.",
          done=(F(485),), sites=((148, 2264), (153, 2395))),
    Quest("freed-workers", "The freed workers", SPRINGS,
          "The workers freed at the hot springs left to join the alliance.",
          done=(F(484),), sites=((128, 2740),)),
    # ---- Gedron and Cedrilte (regions 3 and 31) ----
    Quest("safe", "The hidden safe", "Gedron",
          "A hidden safe was opened.",
          done=(F(310),), sites=((71, 6540),)),
    Quest("mountain-way", "The way into the mountain", "Cedrilte",
          "The hidden passage into the mountain was found.",
          done=(F(185),), sites=((38, 625),)),
    # (196 is set where the amount is, 47 commands before the routine is called)
    Quest("grain", "Grain for the hungry", "Cedrilte",
          "Grain was given to a village that had little to eat.",
          done=(F(196),), confidence=MEDIUM, sites=((39, 7273),)),
    # ---- the lines in the desert (region 34) and the gem fields (region 6) ----
    Quest("vision", "The ssurran's vision", "The lines in the desert",
          "A ssurran waiting for a vision told the party what he saw.",
          done=(F(753),), sites=((160, 5985),)),
    Quest("clarity", "A moment of clarity", "The lines in the desert",
          "One of the party came to a moment of enlightenment.",
          reward=Reward((34,), 500, False), confidence=MEDIUM, sites=((166, 3825),)),
    Quest("geysers", "The geysers", "The gem fields",
          "Every small geyser was stopped up, and the great one erupted.",
          done=(F(605),), sites=((165, 1731),)),
    Quest("false-dome", "The false dome", "The gem fields",
          "A snare hidden among the lava domes was disarmed.",
          reward=Reward((6,), 500, False), confidence=MEDIUM, sites=((164, 1547),)),
    # ---- Tara's castle (regions 28 and 29) ----
    Quest("shimmering-wall", "The shimmering wall", CASTLE,
          "A wall that shimmered gave way to the right touch.",
          done=(F(110),), sites=((17, 347),)),
    # (MAS 28 gives the Wyvern Master, object -5, script 10's 491 as his death's handler)
    Quest("wyvern-master", "The Wyvern Master", CASTLE,
          "The Wyvern Master, the bandit lord of Tara's castle, was slain.",
          done=(F(64),), sites=((10, 528),)),
    Quest("tara", "Tara's end", CASTLE,
          "Tara was destroyed for good, to the thanks of the Druid of the Howling Wind.",
          done=(F(77),), sites=((17, 1493), (12, 428))),
    Quest("cleansing-wind", "The cleansing wind", CASTLE,
          "A wind swept the last of Tara's taint from her halls.",
          done=(F(88),), sites=((17, 1176),)),
    # ---- Teaquetzl (region 11) ----
    # (138: script 62, beside its own award after the last battle)
    Quest("alliance", "The alliance against Draj", TEAQUETZL,
          "The free villages stood together and the army of Draj was broken.",
          "Teaquetzl's council asked the party to bring the free villages together against the army of Draj.",
          given=(F(135),), done=(F(138),), sites=((183, 3233), (62, 5852))),
    Quest("chahl", "Chahl's story", TEAQUETZL,
          "Chahl was persuaded to tell of his past.",
          done=(F(645),), sites=((181, 5390),)),
    Quest("katti", "Counsel for Katti", TEAQUETZL,
          "Katti took the party's advice about her gift for magic.",
          done=(N(37, 3),), sites=((180, 4459),)),
    Quest("leader", "Leader of Teaquetzl", TEAQUETZL,
          "The party accepted the leadership of Teaquetzl.",
          done=(F(648),), sites=((188, 5865),)),
    Quest("fine-shot", "A fine shot", TEAQUETZL,
          "A shot at the archery target won a prize.",
          reward=Reward((11,), 50, False), confidence=MEDIUM, sites=((178, 1978),)),
    # ---- Darkhold (region 30) ----
    Quest("grove", "The evil in the grove", DARKHOLD,
          "A pendant cast into the pit ended the evil in the fungus grove.",
          reward=Reward((30,), 3000, True), confidence=MEDIUM, sites=((198, 726),)),
    Quest("folk-peace", "The folk and the prince", DARKHOLD,
          "The folk of the Mindhome agreed to peace with Darkhold's prince.",
          done=(F(695),), sites=((204, 1486),)),
    # ---- awards the scripts give themselves ----
    Quest("balkazar", "Balkazar", "Balkazar's hall",
          "Balkazar was destroyed.",
          done=(F(34),), sites=((6, 3033),)),
    Quest("oasis-cleared", "The oasis cleared", "The oasis",
          "The oasis was cleared of those who held it.",
          done=(F(370),), sites=((91, 170), (92, 4358))),
    # ---- the Grey Isles road (the Loader's area layouts, areas/sl: their flags' numbers and bits) ----
    Quest("isles-road", "The road to the Grey Isles", ISLES_ROAD,
          "A rockslide blocks the old tunnel under the silt.",
          "An old tunnel runs under the silt, east of the elven pens.",
          given=(B(178, 2), B(177, 0)), done=(B(177, 9),), steps=(B(177, 0),), ours=True),
    Quest("isles-toma", "Hadra's brother", ISLES_ROAD,
          "Toma is alive. Hadra has his tally cord, and she has gone to him at the cliff.",
          "Hadra's brother Toma took a skimmer across the silt and hasn't come back.",
          given=(B(178, 2), B(175, 1)), done=(B(178, 3), B(178, 9), B(178, 10)), steps=(B(175, 1),), ours=True,
          turns=((B(178, 9), "Toma is dead. You brought Hadra his tally cord."),
                 (B(178, 10), "Toma is dead at the cliff. Hadra won't believe it."),
                 (B(175, 4), "Hadra reached Toma at the cliff, but he was killed there."),
                 (B(178, 13), "Hadra reached Toma at the cliff, but she was killed there.")),
          ends=((B(178, 13), "Hadra was killed at her camp. She never learned what happened to Toma."),)),
    # ---- the City of Draj, after the war is won (its layouts name the bits: tests/test_quests.py) ----
    Quest("draj-ylakez", "Ylakez's messenger", DRAJ,
          "You found Ylakez with the weavers in Draj's market.",
          "Something kills the crops around Draj, and people fall asleep and don't wake. Ylakez, in the city, sent for you.",
          given=(B(214, 0),), done=(B(214, 6),), ours=True,
          ends=((B(215, 12), "Ylakez was killed in Draj before she could tell you what she knew."),)),
    Quest("draj-basin", "The sleepers of Draj", DRAJ,
          "The basin in the sorcerer-king's garden was stopped, and the people of Draj woke up.",
          "People in Draj fall asleep and don't wake. Most of them live or work close to the pyramid.",
          given=(B(214, 7), B(179, 1), B(179, 3)), done=(B(179, 10),), steps=(B(179, 1), B(179, 3)), ours=True),
    Quest("draj-golem", "The golem's heart", DRAJ,
          "The Obsidian Smith in Draj's market made a mace out of the golem's heart.",
          "One piece of Tectuktitlay's golem is still warm. The Obsidian Smith in Draj's market might want to see it.",
          given=(B(222, 11),), done=(B(215, 5),), ours=True,
          ends=((B(216, 4), "The Obsidian Smith in Draj's market is dead. Nobody else there can work the golem's heart."),)),
    Quest("draj-home", "Home to Teaquetzl", DRAJ,
          "The serf in Teaquetzl has gone home to feed his brother.",
          "The people of Draj are awake. Teaquetzl will want to hear it from you.",
          given=(B(179, 10),), done=(B(214, 14),), ours=True,
          ends=((B(216, 2), "The serf in Teaquetzl is dead. He never got home to his brother."),)),
    Quest("draj-grain", "Balint's grain", DRAJ,
          "The people of Draj got grain out of Balint's stores.",
          "Balint the templar hides grain while Draj goes hungry. His stores stand beside House Tsalaxa's villa.",
          given=(B(214, 8), B(221, 1)), done=(B(221, 4), B(221, 3)), steps=(B(221, 1),), ours=True),
    Quest("draj-pen", "The pen by the south gate", DRAJ,
          "The people in the pen by the south gate were set free.",
          "There's a pen by the south gate, full of people for the temple. One of them is Xicotencatl's friend.",
          given=(B(214, 12),), done=(B(214, 11),), ours=True,
          ends=((B(216, 8), "One of the captives by the south gate was killed. None of them got out."),)),
    Quest("draj-old-pens", "The last four in the pens", DRAJ,
          "The last slaves in the arena's pens got out through the sewers.",
          "Four slaves are chained up in the pens under Draj's arena.",
          given=(B(215, 9), B(215, 6)), done=(B(215, 7),), steps=(B(215, 6),), ours=True,
          ends=((B(216, 10), "The last slaves in the pens never got out. One of them was killed in his chains."),)),
    Quest("draj-captives", "The captives in the pyramid", DRAJ,
          "The captives in the pyramid were set free.",
          done=(B(179, 2),), ours=True),
    Quest("draj-tsalaxa", "A bargain with House Tsalaxa", DRAJ,
          "Your business with House Tsalaxa in Draj is over.",
          "Ydris of House Tsalaxa kept his guards from selling you. He wants to talk.",
          given=(B(221, 5),), done=(B(221, 6), B(221, 7), B(221, 8), B(222, 9)), ours=True),
    Quest("draj-count", "The count's letter", DRAJ,
          "Count Kalkin won't be writing any more letters.",
          "Count Kalkin, a guest in House Tsalaxa's villa, is writing something. He looks frightened.",
          given=(B(222, 13),), done=(B(223, 3), B(223, 4), B(223, 0)), ours=True),
    Quest("draj-braxat", "The braxat under the arena", DRAJ,
          "The two braxat in Draj's arena are dead.",
          "Two braxat are shut up under the stands of Draj's arena. The new announcer there feeds them.",
          given=(B(176, 1),), done=(B(176, 6), B(176, 5)), ours=True,
          stages=((B(176, 3), "The two braxat are out on the sand in Draj's arena, and they're still alive."),),
          turns=((B(176, 5), "The west door was opened for the two braxat, and they walked out of Draj's arena."),)),
    Quest("draj-well", "The braxat by the well", DRAJ,
          "The two braxat by the stone well are dead.",
          "The two braxat ate the drivers of a caravan by the stone well in the fields of Draj.",
          given=(B(218, 5), B(174, 0)), done=(B(174, 1),), ours=True),
    Quest("draj-jaguar", "The white jaguar", DRAJ,
          "Ular Lael's hunt for the white jaguar is over.",
          "Ular Lael sleeps in the pens under Draj's arena. She wants the white jaguar that was seen in the hemp fields.",
          given=(B(226, 9),), done=(B(227, 7),), ours=True,
          turns=((All(B(228, 1), B(228, 3)), "You let the white jaguar out of its cage, and Ular Lael turned into a cat and ran from you."),
                 (B(228, 1), "Ular Lael turned into a cat and ran from you."),
                 (B(228, 3), "You let the white jaguar out of its cage in the pens."),
                 (B(227, 3), "You beat Ular Lael, first as a woman and then as a cat, and let her go home."),
                 (B(227, 4), "You fought Ular Lael in the hemp, and she hasn't forgotten it."),
                 (B(227, 1), "You talked Ular Lael into putting down her net. The white jaguar is still free."),
                 (B(227, 6), "The white jaguar clawed Tochtli's back, but it's in a cage now."),
                 (B(227, 0), "You held the net, and the white jaguar is in a cage. Ular Lael sleeps beside it."),
                 (B(227, 2), "The white jaguar got away from you and Ular Lael.")),
          ends=((B(228, 1), "Ular Lael turned into a cat and ran from you."),)),
    Quest("draj-green-test", "The Green Test", DRAJ,
          "Ohtli's spell killed the hemp, and Cocoton killed him for it.",
          "Chimali of the Veiled Alliance is testing a young man in the hemp fields outside Draj. She wants you there after dark.",
          given=(B(225, 0),), done=(B(225, 5),), ours=True,
          stages=((B(225, 2), "Ohtli's spell killed the hemp, and the templars were waiting. Chimali is still in the field with him."),
                  (B(225, 1), "Ohtli's spell killed the hemp, and the templars were waiting. Some of them are still in the field.")),
          turns=((B(225, 4), "Ohtli's spell killed the hemp, and the templars were waiting. Chimali let him live."),),
          ends=((All(B(225, 1), B(216, 1)), "Ohtli's spell killed the hemp, and the templars were waiting. "
                                            "The Veiled Alliance is gone, and nobody ever judged him."),
                (B(216, 1), "The Veiled Alliance in Draj is gone. Nobody's left to hold the test."))),
    Quest("draj-chimali", "Chimali's spell", DRAJ,
          "Chimali can't burn anybody. You promised not to tell.",
          "Chimali raised her hands against the Moon Priests, but no fire came. Talk to her and Cocoton about it.",
          given=(B(225, 5),), done=(B(225, 7),), ours=True,
          turns=((B(225, 8), "Chimali learned a real spell, and everybody around her saw it."),),
          # (only for a party that came to the verdict: the first quest says it for the rest)
          ends=((All(B(225, 5), B(216, 1)), "The Veiled Alliance in Draj is gone, and Chimali is gone with it."),)),
    Quest("draj-silk", "Stolen silk", DRAJ,
          "Citlali's store is still open, and House Tsalaxa is still in Draj.",
          "Citlali sells silk in Draj's market. She thinks House Tsalaxa robbed her caravan. Every bolt of hers has a red knot in the hem.",
          given=(B(218, 7), B(218, 8), B(218, 9)), done=(B(218, 14), B(219, 9), B(219, 1), B(219, 2), B(219, 3)), ours=True,
          turns=((B(219, 4), "Citlali was killed in her store in Draj's market."),
                 (B(218, 14), "House Tsalaxa's killers are dead, and you laid their bodies at its door. People buy silk from Citlali again."),
                 (B(219, 9), "House Tsalaxa's killers are dead, and people buy silk from Citlali again."),
                 (B(219, 1), "Citlali's store was emptied in one night. House Tsalaxa sells the only silk in Draj."),
                 (B(219, 2), "You warned Citlali about House Tsalaxa. She also knows who paid you."),
                 (B(219, 3), "The templars took all the silk in Draj.")),
          ends=((B(219, 4), "Citlali was killed in her store in Draj's market."),),
          stages=((B(218, 13), "House Tsalaxa's killers are dead. Citlali wants their bodies left at its door, past the slaves' quarters."),
                  (B(218, 11), "House Tsalaxa's killers are dead. Talk to Citlali about it."),
                  (B(218, 10), "House Tsalaxa's killers are after Citlali. They come to her store at night."),
                  (B(218, 9), "The whole market has seen the hem. Citlali doesn't want to be alone in her store after dark."),
                  # (the house an enemy, or Ydris dead: nobody comes for the crates)
                  (All(B(219, 0), B(221, 7)), "House Tsalaxa won't pay you any more. Citlali still doesn't know about her back door."),
                  (All(B(219, 0), B(221, 8)), "House Tsalaxa won't pay you any more. Citlali still doesn't know about her back door."),
                  (B(219, 0), "House Tsalaxa wants the crates moved from Citlali's back door after dark. It will pay 4,000 ceramic."),
                  (B(218, 15), "House Tsalaxa paid you to keep quiet about the silk. Citlali doesn't know it."),
                  (B(219, 7), "You cut a hem out of House Tsalaxa's silk, and there's a red knot in it."))),
    # ---- the Grey Isles (areas/sl: tests/test_quests.py names the bits) ----
    Quest("isles-raiders", "Raiders at the docks", ISLES,
          "The raiders were driven off House Tsalaxa's docks.",
          "Raiders come to the docks after dark. House Tsalaxa will pay you to stop them.",
          given=(B(189, 1),), done=(B(229, 1),), ours=True,
          ends=((B(189, 7), "Once their young were free, the ssurran raiders stopped coming to the docks."),)),
    Quest("isles-pens", "The cages under the warehouse", ISLES,
          "The young ssurrans were let out of their cages.",
          "House Tsalaxa keeps young ssurrans in cages under its warehouse.",
          given=(B(229, 2), B(189, 4), B(189, 9)), done=(B(189, 7),), ours=True,
          ends=((B(188, 9), "The young ssurrans died in their cages."),)),
    Quest("isles-heir", "The matriarch's son", ISLES,
          "The boy drank the Druid's cure, and the gray on his arm stopped spreading.",
          "The boy is sick, and nobody in the house can cure him. Bring him the Druid's cure.",
          given=(B(189, 14), B(232, 3), B(187, 7), B(232, 4)), done=(B(232, 5),),
          steps=(B(232, 3), B(187, 7), B(232, 4)), ours=True,
          ends=((B(188, 8), "The boy was killed before he could drink the cure."),
                (B(233, 10), "The Druid died, and the boy never got the cure."))),
    Quest("isles-chief", "The chief of the tribe", ISLES,
          "Something wore Dirssa's face. The tribe has seen what was under it.",
          "Dirssa killed the old chief, Kivssan. Kivssan's spirit asks you to show the tribe what Dirssa is.",
          given=(B(229, 6), B(229, 13)), done=(B(229, 8),), ours=True),
    Quest("isles-patriarch", "The head of House Tsalaxa", ISLES,
          "The thing in the patriarch's chair wasn't the matriarch's husband.",
          "The matriarch will ask her husband one thing in the hall. She wants you there.",
          given=(B(229, 12),), done=(B(229, 7),), ours=True),
    Quest("isles-faces", "Stolen faces", ISLES,
          "The black door in the ruins opened for the ring and the relic.",
          "Something on the isles steals people's faces. Find where it came from.",
          given=(B(229, 14), B(229, 15)), done=(B(185, 3),), steps=(B(229, 14), B(229, 15)), ours=True),
    Quest("isles-flower", "The healers' flower", ISLES,
          "The old gardener cut the flower and wrapped it in wet moss.",
          "The Druid needs a flower for the cure. Light the pyre on the shoal, and wait for the giants to call.",
          given=(B(232, 3),), done=(B(187, 7),), ours=True,
          ends=((B(186, 4), "The old gardener died, so you cut the healers' flower yourselves."),
                (B(233, 10), "The Druid died before the flower was cut. Nobody else on the isles knew how to make the cure."))),
    Quest("isles-cove", "The giants' cove", ISLES,
          "The silt horror in the giants' cove is dead.",
          "Something in the giants' cove is eating their erdlus. The chief wants it gone.",
          given=(B(187, 4),), done=(B(187, 5), B(186, 5)), ours=True,
          ends=((B(187, 3), "You turned on the giants before their cove was cleared."),)),
    Quest("isles-helm", "The Druid's helm", ISLES,
          "The stone hummed under the helm until the sun came up. The Druid's magic is in it now.",
          "The Druid wants the helm he made for his son. He also needs earth, water, wind and fire.",
          given=(B(232, 10), B(233, 4), B(233, 5), B(187, 12), B(185, 4)), done=(B(232, 11),),
          steps=(B(233, 4), B(233, 5), B(187, 12), B(185, 4)), ours=True,
          ends=((B(233, 10), "The helm never got its magic. The Druid died first."),
                (B(233, 9), "The boy is dead, and the Druid will do nothing more for you."))),
    Quest("isles-judge", "The judge in the tomb", ISLES,
          "The judge of the dead city won't get up again.",
          "The judge in the ruins' tomb was buried with a staff. The lid shows a thief with no hands.",
          given=(B(185, 15),), done=(B(184, 1),), ours=True,
          ends=((B(184, 0), "You gave the judge's staff back and took ten blows each."),)),
    Quest("isles-toma-cure", "Toma's arm", ISLES,
          "Toma drank the cure. The gray on his arm cracked, and there's pink skin under it.",
          done=(B(232, 7),), ours=True),
    Quest("isles-hunter", "The bitten hunter", ISLES,
          "The tribe's bitten hunter drank the cure. By dawn he asked for water and for his mate.",
          done=(B(232, 8),), ours=True),
    Quest("isles-peace", "The house and the tribe", ISLES,
          "House Tsalaxa pays the tribe's hunters to guide its skimmers. No one takes their young now.",
          done=(B(232, 12),), ours=True),
    Quest("isles-ruler", "Under the black door", ISLES,
          "The ruler of the shapechangers is dead.",
          "The shapechangers' maze is behind the black door, and someone is screaming down there.",
          given=(B(185, 3), B(183, 5), B(183, 7)), done=(B(183, 6),),
          steps=(B(183, 5), B(183, 7)), ours=True),
)

# The rewards of script 74's routines the table leaves out, and why: (GPL script, offset).
LEFT_OUT: Dict[Tuple[int, int], str] = {
    (8, 2494): "a find in a haystack (10 XP), one of its random finds and not a deed",
    (33, 936): "alms to the refugees: the amount is what was given, and no flag is kept",
    (138, 1531): "a door of the pens: no flag, and the script's local decides it",
    (146, 226): "250 XP to one person in the pens, as the two secret doors give: its message can't be told from theirs, and no flag is kept",
    (152, 1550): "500 XP to each in the hot springs' region, as the freed workers give: its message can't be told from theirs, and no flag is kept",
    (202, 3217): "the reward for agreeing to the prince's plan (flag 685): the flag that ends that plan was not established, and a quest that never ends is worse than none",
}

# Where each script with a reward routine's call runs: the regions whose master script (MAS n is
# region n's) starts it, itself or through one other script. For telling rewards apart by region.
SCRIPT_REGIONS: Dict[int, Tuple[int, ...]] = {
    5: (42,), 8: (41, 45), 10: (28, 29), 12: (28,), 17: (28, 29), 33: (26,), 35: (26,), 38: (31,), 39: (31,),
    58: (9,), 71: (3,), 109: (18,), 117: (40,), 124: (40,), 128: (35,), 134: (9,), 137: (41,), 138: (41,),
    139: (41,), 146: (41,), 148: (35,), 152: (35,), 153: (35,), 156: (7,), 160: (34,), 163: (45,), 164: (6,),
    165: (6,), 166: (34,), 170: (45,), 178: (11,), 180: (11,), 181: (11,), 183: (11,), 188: (11,), 198: (30,),
    202: (30,), 204: (30,), 208: (8,), 210: (8,),
}

BY_KEY: Dict[str, Quest] = {quest.key: quest for quest in QUESTS}
SL_QUESTS = QUESTS  # (Shattered Lands' table, under a name the sequel's layout leaves alone)

# The game whose table QUESTS is: SL, or WOTR while the Loader has the sequel's layout (ravlog.apply_layout).
# A reading kept for later says which (save_snapshot), so it is read with its own game's table (table).
# The Journal's new entries say which too (journal.Journal.add), for their areas' names (journal.region_name).
SL, WOTR = "sl", "wotr"
GAME = SL


def table(game: Optional[str] = None) -> Tuple[Quest, ...]:
    """GAME's quests (SL or WOTR); None: the table of the game the Loader has the layout of (QUESTS)."""
    from . import areaquests  # (here: it imports this module)
    added = areaquests.table(game or GAME)  # (the area editor's maps')
    if (game or GAME) == WOTR:
        from . import ravquests
        return ravquests.table() + added
    return (SL_QUESTS if game == SL else QUESTS) + added


class State:
    """A reading of the game's flags and numbers (from memory, or from a save)."""

    def __init__(self, flags: bytes, numbers: Optional[bytes] = None):
        self.flags = bytes(flags[:FLAG_BYTES]).ljust(FLAG_BYTES, b"\0")
        self.numbers = None if numbers is None else bytes(numbers[:READ_COUNT * 2]).ljust(READ_COUNT * 2, b"\0")

    def flag(self, n: int) -> bool:
        return 0 <= n < game.FLAG_COUNT and bool(self.flags[n // 8] >> (n % 8) & 1)

    def number(self, n: int) -> Optional[int]:
        if self.numbers is None or not 0 <= n < READ_COUNT:
            return None
        return struct.unpack_from("<h", self.numbers, n * 2)[0]

    def holds(self, cond: Cond) -> bool:
        if cond[0] == "all":
            return all(map(self.holds, cond[1:]))
        if cond[0] == "flag":
            return self.flag(cond[1])
        value = self.number(cond[1])
        if cond[0] == "bit":
            return value is not None and bool(value >> cond[2] & 1)
        return value is not None and value >= cond[2]

    def __eq__(self, other) -> bool:
        return isinstance(other, State) and (self.flags, self.numbers) == (other.flags, other.numbers)

    def __hash__(self) -> int:
        return hash((self.flags, self.numbers))


def _joined(numbers: Optional[bytes], longs: bytes) -> Optional[bytes]:
    return None if numbers is None else numbers[:NUMBER_COUNT * 2].ljust(NUMBER_COUNT * 2, b"\0") + longs


def read_state(gd) -> Optional[State]:
    """The flags and numbers in the game's memory now; None while the flags have no place there
    (their pointer is null at times: whoever asks keeps its last reading)."""
    flags = game.flags_pointer(gd)
    if not flags:
        return None
    numbers, longs = game.numbers_pointer(gd), game.longs_pointer(gd)
    return State(gd.guest.read(flags, FLAG_BYTES), _joined(gd.guest.read(numbers, NUMBER_COUNT * 2) if numbers else None,
                                                           gd.guest.read(longs, LONG_COUNT * 4) if longs else b""))


def save_state(chunks: Dict[Tuple[str, int], bytes]) -> Optional[State]:
    """The flags and numbers a saved game holds (CHUNKS: gff.read_gff of its SAVEnn.SAV)."""
    if SAVE_FLAGS not in chunks:
        return None
    return State(chunks[SAVE_FLAGS], _joined(chunks.get(SAVE_NUMBERS), chunks.get(SAVE_LONGS, b"")))


_REWARD = re.compile(r"^(.*?) receives? ([\d,]+) experience points?\b", re.I)
EACH = "each party member"


def reward_of(text: str, region: Optional[int]) -> Optional[Tuple[Optional[int], int, bool]]:
    """(region, amount, each party member?) of a reward message of script 74's routines, or None."""
    found = _REWARD.match(" ".join(text.split()))
    if not found:
        return None
    try:
        amount = int(found.group(2).replace(",", ""))
    except ValueError:
        return None
    return region, amount, found.group(1).strip().casefold() == EACH


def rewards_of(entries: Iterable) -> List[Tuple[Optional[int], int, bool]]:
    """The rewards among a journal's entries (journal.Entry: its reward kind)."""
    out = []
    for entry in entries:
        if entry.kind == "reward":
            reward = reward_of(entry.text, entry.region)
            if reward is not None:
                out.append(reward)
    return out


def _rewarded(quest: Quest, rewards: Sequence[Tuple[Optional[int], int, bool]]) -> bool:
    wanted = quest.reward
    return wanted is not None and any(region in wanted.regions and (xp, party) == (wanted.xp, wanted.party)
                                      for region, xp, party in rewards)


def _ending(quest: Quest, state: Optional[State]) -> Optional[str]:
    """The text of the other ending (Quest.ends) that holds, when no done condition does; None otherwise."""
    if state is None or any(state.holds(c) for c in quest.done):
        return None
    return next((text for cond, text in quest.ends if state.holds(cond)), None)


def ended(quest: Quest, state: Optional[State]) -> str:
    """What a finished quest shows: its ending, or the other ending that finished it."""
    return _as_ended(quest, state).ended


def status(quest: Quest, state: Optional[State], rewards: Sequence[Tuple[Optional[int], int, bool]] = ()) -> Optional[str]:
    """FINISHED, OPEN, or None for a quest the player doesn't know of. STATE None (no reading
    of the game): only what the journal's rewards say."""
    if (_rewarded(quest, rewards) or (state is not None and any(state.holds(c) for c in quest.done))
            or _ending(quest, state) is not None):
        return FINISHED
    if state is not None and any(state.holds(c) for c in quest.given):
        return OPEN
    return None


def progress(quest: Quest, state: Optional[State]) -> str:
    """An open quest's steps done, "2 of 3"; "" for a quest without steps, or with one ("0 of 1" says no
    more than that it is open)."""
    if len(quest.steps) < 2 or state is None:
        return ""
    return f"{sum(state.holds(c) for c in quest.steps)} of {len(quest.steps)}"


def _as_ended(quest: Quest, state: Optional[State]) -> Quest:
    """QUEST with the end it came to in STATE, and what it says there while it is open."""
    other = _ending(quest, state)
    if state is not None:
        quest = quest._replace(told=next((text for cond, text in quest.stages if state.holds(cond)), quest.told))
    if other is None and state is not None:
        other = next((text for cond, text in quest.turns if state.holds(cond)), None)
    return quest._replace(ended=other) if other else quest


def listing(state: Optional[State], rewards: Sequence[Tuple[Optional[int], int, bool]] = (),
            game: Optional[str] = None) -> Tuple[List[Quest], List[Quest]]:
    """(the open quests, the finished ones) of GAME's table (table), each in the table's order."""
    found = [(_as_ended(quest, state), status(quest, state, rewards)) for quest in table(game)]
    return [q for q, s in found if s == OPEN], [q for q, s in found if s == FINISHED]


def progress_line(quest: Quest, state: Optional[State]) -> str:
    """An open quest's progress as rows shows it ("Done so far: 2 of 3"), "" with none."""
    steps = progress(quest, state)
    return f"Done so far: {steps}" if steps else ""


def matches(quest: Quest, wanted: str, finished: bool, shown: str = "", state: Optional[State] = None) -> bool:
    """WANTED (any case) is in what is shown of the quest: SHOWN, an open quest's progress line
    (progress_line), with the rest (#916). STATE: the reading, for the ending a finished one shows."""
    wanted = wanted.casefold()
    return any(wanted in part.casefold()
               for part in (quest.name, quest.area, ended(quest, state) if finished else quest.told, shown))


def rows(state: Optional[State], rewards: Sequence[Tuple[Optional[int], int, bool]] = (), wanted: str = "",
         note: str = "", game: Optional[str] = None) -> Tuple[List[Tuple[str, str]], int, int]:
    """The quests as rows to show, each (what it is, its text): "note", "day" (a heading), "speaker"
    (a quest's name and area), "text" (an open quest's words), "reply" (its progress), "reward" (a
    finished one's words), "gap"; and how many are open and finished (of those holding WANTED). GAME:
    whose table (table)."""
    open_, finished = listing(state, rewards, game)
    open_ = [q for q in open_ if not wanted or matches(q, wanted, False, progress_line(q, state))]
    finished = [q for q in finished if not wanted or matches(q, wanted, True, state=state)]
    out: List[Tuple[str, str]] = []
    if note:
        out += [("note", note), ("gap", "")]
    if open_:
        out += [("day", f"Open ({len(open_)})"), ("gap", "")]
        for quest in open_:
            out.append(("speaker", f"{quest.name} - {quest.area}"))
            out.append(("text", quest.told))
            line = progress_line(quest, state)
            if line:
                out.append(("reply", f"  {line}"))
            out.append(("gap", ""))
    if finished:
        out += [("day", f"Finished ({len(finished)})"), ("gap", "")]
        for quest in finished:
            out.append(("speaker", f"{quest.name} - {quest.area}"))
            out.append(("reward", ended(quest, state)))
            out.append(("gap", ""))
    return out, len(open_), len(finished)


def count_text(open_: int, finished: int) -> str:
    return f"{open_} open, {finished} finished" if open_ or finished else "No quests yet"


# ---- the last reading, kept for when the game isn't running ----------------------------

def snapshot_path(journal_path: str) -> str:
    return os.path.join(os.path.dirname(journal_path), "quests.json")


def save_snapshot(path: str, head: int, state: State, game: Optional[str] = None) -> bool:
    """The reading STATE of GAME (None: GAME, the game the Loader has the layout of), made while the
    journal's chain ended at entry HEAD (0: an empty journal), written to PATH; False if it couldn't be."""
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        record = {"head": head, "game": game or GAME, "flags": state.flags.hex(),
                  "numbers": None if state.numbers is None else state.numbers.hex()}
        gff.write_atomic(path, json.dumps(record).encode("utf-8"))
        return True
    except OSError:
        return False


def load_snapshot(path: str) -> Optional[Tuple[int, State, Optional[str]]]:
    """(the head it was made at, the reading, its game: SL, WOTR, or None for one an older Loader
    wrote, which didn't say) from PATH, or None."""
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        head, numbers, game = d["head"], d.get("numbers"), d.get("game")
        if not isinstance(head, int) or isinstance(head, bool) or head < 0:
            return None
        return (head, State(bytes.fromhex(d["flags"]), None if numbers is None else bytes.fromhex(numbers)),
                game if game in (SL, WOTR) else None)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
