"""Wake of the Ravager's quests, for the Journal tab (quests.py's table for the sequel).

The sequel keeps a story's progress as Shattered Lands does: global flags (a bit each at the far
pointer DS:15F2h, SAVE chunk 30, 101 bytes) and global numbers (words at DS:15F6h, SAVE chunk 31),
and rewards a deed through script 27's routines (at 112 for each party member, at 148 for one
person, the amount in global number 3: questdraft.SEQUEL) or with an award of its own. This is the
sequel's table of those deeds, read from its scripts (`python -m dsloader.questdraft` on its
GPLDATA.GFF) and the walkthrough, and written in the project's own words: nothing here is the
game's text. quests.py's rules hold (a quest FINISHED by a `done` condition or its `reward`'s
message, OPEN by a `given` one); the Loader's layout for the sequel (ravlog.apply_layout) puts this
table in quests.QUESTS while the sequel runs.

Most of the sequel's quests are seen only once finished, as most of Shattered Lands' are: they are
finds and fights no one asks for. Every reward of script 27's routines is in a quest or in LEFT_OUT
with its cause. tests/test_ravquests.py holds the table to the game's scripts (DSUN_WOTR).
"""

import os
from typing import Dict, Optional, Tuple

from .quests import B, F, MEDIUM, N, All, Quest, Reward

SAVE_FLAGS, SAVE_NUMBERS, SAVE_LONGS = ("SAVE", 30), ("SAVE", 31), ("SAVE", 32)

# The sequel's regions a reward is told apart by (ravlog.REGIONS: the Veiled Alliance, the yuan-ti
# tunnels, the clouds)
ALLIANCE, TUNNELS, CLOUDS = 0x33, 0x36, 0x42

HUMBLETON, THE_JANN, ISLANDS = "Humbleton forest", "The jann tribe", "The silt sea islands"
UNDERDARK, VOLCANO = "The underdark", "The volcano"

QUESTS: Tuple[Quest, ...] = (
    # ---- Tyr (region 32h) ----
    Quest("arslan", "Arslan's errand", "Tyr",
          "Arslan read the proof the party brought him and took their side.",
          "Arslan wants proof of what Tyr's templars are planning. Look for it in their offices.",
          given=(F(337),), done=(F(341),), sites=((131, 4900), (131, 3702))),
    Quest("fayina", "Fayina's debt", "Tyr",
          "Boric agreed to Acar's terms, so Acar let Fayina off her debt. The party brought her the news.",
          "Fayina owes Acar money and asked the party to go and speak to him on her behalf.",
          given=(F(325),), done=(F(324),), sites=((128, 7890), (138, 1508))),
    Quest("kalak-statue", "The way into Kalak's pyramid", "Tyr",
          "The stone medallion opened Kalak's statue and the stairs beneath it.",
          "A stone medallion turned up in a bookcase. It must fit something in the city.",
          given=(F(381),), done=(F(361),), sites=((146, 1935), (137, 1695))),
    Quest("elemental-wards", "The elemental wards", "Tyr",
          "The wards keyed to the elements were passed.",
          done=(F(360),), sites=((137, 319),)),
    # (SSI's quest, its second half finished by the Loader: housegazit.py. Number 78 is SSI's step, 1 once the party has
    # said yes and 2 with the psurlons dead; 792 to 796 are Garzak's place in it, none cleared; 330: Oredon shut their way; 790: Acar paid)
    Quest("house-gazit", "House Gazit's psurlons", "Tyr",
          "The psurlons' way into Athas is shut for good, and Acar paid for it.",
          "Psurlons broke into House Gazit, and Acar's servant Bohumir came running for help.",
          given=(N(78, 1),), done=(F(790),), ours=True,
          stages=((F(330), "The jann in the cage shut the psurlons' way into Athas. Acar should hear of it."),
                  (F(796), "Garzak is dead. His people can still cross into Athas through the tapestries."),
                  (F(795), "Garzak led psurlons into House Gazit. He carries the magic tapestry."),
                  (F(794), "Garzak left with the magic tapestry. He says his ritual will save Athas."),
                  (F(793), "The tapestry in the north wall behind Acar's leads to Garzak's people, in the dark among the "
                              "stars."),
                  (F(792), "The psurlon Garzak wants a magic tapestry. He waits behind the tapestry in Acar's house."),
                  (N(78, 2), "The psurlons in House Gazit are dead. More could come through Acar's tapestry."))),
    Quest("tavern-chest", "The chest in Zhur's tavern", "Tyr",
          "A trap door was found inside the locked chest in Zhur's tavern.",
          done=(F(362),), sites=((137, 2535),)),
    # ---- the Veiled Alliance (region 33h) ----
    # The story's own task, from the Lord Warrior's theft in the archives (389) to the fourth statue (number 77
    # counts them). 126, 333 and 5: the hammer, the ruby and the lyre are won (MAS 51 reads the same three to
    # say which are still to be found); 318: he is dead.
    Quest("lord-warrior", "The Lord Warrior", "The Veiled Alliance",
          "The Lord Warrior was slain and the tarrasque sealed in the Urn of Utatci.",
          "The Lord Warrior has taken the Urn of Utatci. Three relics must be found to stop him: Fire Ruby, "
          "Promere's Hammer and Lyre of the Winds.",
          given=(F(389),), done=(N(77, 4),), steps=(F(126), F(5), F(333)), sites=((124, 1079), (124, 1099)),
          stages=((F(318), "The Lord Warrior is dead. The tarrasque can still come back, until each of the four statues "
                           "holds its relic."),
                  (All(F(126), F(5), F(333)), "The three relics are found. The Veiled Alliance is looking for the "
                                              "Lord Warrior's hiding place."))),
    # (number 85's bit 8 as it is taken from its frame, bit 6 as it hangs there again; 160 to 162: it, the thread
    # and the dye are at the loom, Utella's or the party's own work there, all three cleared as it is mended: nothing
    # tells a mended one in the pack from the torn one, so the first note fits both)
    Quest("torn-tapestry", "The torn tapestry", "The Veiled Alliance",
          "The mended tapestry hangs in the Veiled Alliance's archives again.",
          "A torn tapestry was taken from its frame in the Veiled Alliance's archives. "
          "Mended on a loom, it could hang there again.",
          given=(B(85, 8),), done=(B(85, 6),), confidence=MEDIUM, sites=((72, 3844), (72, 4864)),
          stages=((All(F(160), F(161), F(162)), "The torn tapestry is at the loom in the jann camp, with all it needs."),
                  (All(F(160), F(161)), "The torn tapestry is at the loom in the jann camp. It still needs a worm dye."),
                  (All(F(160), F(162)), "The torn tapestry is at the loom in the jann camp. It still needs thread."),
                  (F(160), "The torn tapestry is at the loom in the jann camp. It still needs thread and a worm dye."))),
    Quest("romila", "Romila's pursuers", "The Veiled Alliance",
          "The templars and Draxans hunting Romila through the headquarters were slain.",
          reward=Reward((ALLIANCE,), 10000, True), confidence=MEDIUM, sites=((162, 907),)),
    Quest("hidden-door", "A hidden door in the headquarters", "The Veiled Alliance",
          "A secret door was found in the Veiled Alliance's headquarters.",
          done=(F(393),), sites=((185, 1933),)),
    # ---- Kalak's pyramid (region 34h) ----
    Quest("garden-mistress", "The Mistress of the Garden", "Kalak's pyramid",
          "The Mistress of the Garden was slain, and the Garden's magic broke loose.",
          done=(F(188),), sites=((322, 298), (322, 311))),
    # ---- under Tyr (region 45h) ----
    Quest("trapped-villager", "The villager in the rubble", "Under Tyr",
          "The villager trapped under the rubble was led back to safety.",
          "A villager was dug out of the rubble and asked to be led to safety.",
          given=(F(730),), done=(F(734),), sites=((324, 2605), (324, 3824))),
    # ---- the mosaic (region 3Ch) ----
    Quest("chandelier", "The Chandelier of Ancestry", "The mosaic",
          "The Chandelier of Ancestry was made whole again.",
          done=(F(279),), sites=((99, 2206),)),
    Quest("mosaic-puzzle", "A puzzle of the mosaic", "The mosaic",
          "A puzzle in the mosaic was solved.",
          done=(F(278),), sites=((98, 1632),)),
    Quest("quarrelling-wizards", "The quarrelling wizards", "The mosaic",
          "Quelles thanked the party for its help. She will settle her quarrel with Hiuwar later.",
          done=(F(285),), sites=((109, 379), (109, 384), (109, 389))),
    # ---- the jann (region 3Bh) ----
    Quest("sultans-cart", "The Sultan's cart", THE_JANN,
          "A tapestry was found among the goods in the Sultan's cart.",
          done=(F(180),), sites=((74, 2944), (74, 3006))),
    Quest("jann-saved", "The jann in peril", THE_JANN,
          "The party saved the jann from eternal peril.",
          done=(F(178),), sites=((110, 1184), (110, 1189), (110, 1194), (110, 1199), (110, 1204),
                                 (110, 1209), (110, 1214))),
    # ---- Humbleton forest (region 1) ----
    # (94 is set, and the reward given, when she sends the party for the root: what the root itself
    # earns, at 33's 206, is in LEFT_OUT)
    Quest("dariya-judgment", "Dariya's judgment", HUMBLETON,
          "Dariya judged the party's cause fair, and sent the party to her garden for hudgerun root.",
          done=(F(94),), sites=((32, 1014),)),
    Quest("obelisk-tracks", "Tracks by the obelisk", HUMBLETON,
          "A ranger found tracks in the dirt by the ruined obelisk.",
          done=(F(92),), sites=((39, 100),)),
    Quest("ptar-key", "The sleeping giant's key", HUMBLETON,
          "The key to Magnolia's chains was taken from the giant Ptar.",
          done=(F(131),), sites=((47, 1155),)),
    Quest("yuanti-hunt", "The yuan-ti hunt", HUMBLETON,
          "A yuan-ti war party was hunted down in the forest with a halfling's help.",
          done=(F(109),), sites=((35, 4983),)),
    Quest("humbleton-hostages", "Humbleton's hostages", HUMBLETON,
          "The yuan-ti holding Humbleton's halflings were destroyed and the hostages set free.",
          done=(F(113),), sites=((37, 501), (37, 506), (37, 511))),
    Quest("dmitri", "Word for the Veiled Alliance", HUMBLETON,
          "Dariya's son Dmitri agreed to carry word to the Veiled Alliance in Tyr.",
          done=(F(104),), sites=((34, 1556),)),
    # ---- the yuan-ti tunnels (region 36h) ----
    Quest("wall-tracks", "Tracks under the wall", "The yuan-ti tunnels",
          "Halfling-sized tracks were found leading under the tunnels' north wall.",
          done=(F(530),), sites=((236, 2913),)),
    # (537 lets all but a half-giant squeeze through the gap, GPL 238 at 3100; the walkthrough's
    # "attack the tree branch", the clue book's location 6)
    Quest("tunnel-branch", "The branch across the way", "The yuan-ti tunnels",
          "A branch blocking a narrow way out of the middle of the tunnels was broken off.",
          done=(F(537),), sites=((237, 1116),)),
    Quest("tunnel-halflings", "The halflings in the tunnels", "The yuan-ti tunnels",
          "The halflings held in the yuan-ti tunnels were led out to freedom.",
          reward=Reward((TUNNELS,), 30000, True), confidence=MEDIUM, sites=((238, 4126),)),
    # ---- El's temple (region 37h) ----
    # (126 is 2 once she agrees, set in the talk the reward ends)
    Quest("surrakina", "Surrakina's bargain", "El's temple",
          "Surrakina's warriors agreed to fight the yuan-ti alongside the party, for a share of the plunder.",
          done=(N(126, 2),), confidence=MEDIUM, sites=((254, 3752),)),
    Quest("temple-prisoners", "The prisoners of El's temple", "El's temple",
          "The halfling prisoners slipped away from El's temple and went home to Humbleton.",
          done=(F(138),), sites=((245, 1579), (245, 2223))),
    # ---- the mines and the underdark (regions 38h-3Ah) ----
    Quest("flayer-prisoner", "The mind flayers' prisoner", UNDERDARK,
          "A prisoner was freed from the mind flayers' device.",
          done=(F(224),), sites=((86, 4270),)),
    Quest("flayer-lab", "The mind flayers' laboratory", UNDERDARK,
          "A chest in the mind flayers' laboratory gave up a key and a vial of gas.",
          done=(F(226),), sites=((87, 3768),)),
    Quest("flayer-chemicals", "A vial changed", UNDERDARK,
          "A vial on the mind flayers' racks was swapped for another.",
          done=(F(231),), sites=((87, 4498),)),
    Quest("gas-vial", "The gas vial", UNDERDARK,
          "The vial of gas was thrown into the mind flayers' doorway and they staggered out dazed.",
          done=(F(248),), sites=((91, 2995), (91, 3000))),
    Quest("yiss", "Gamemaster Yiss", UNDERDARK,
          "Gamemaster Yiss was killed in his arena.",
          done=(F(274),), sites=((95, 1200),)),
    Quest("elder-brain", "The Elder Brain", UNDERDARK,
          "The Elder Brain was destroyed and the last mind flayers fled into the deep, away from Tyr.",
          done=(F(253),), sites=((91, 5102), (91, 5115))),
    # ---- the silt sea islands (region 41h) ----
    Quest("giants-field", "The giants' field", ISLANDS,
          "The giants' field was sprayed and the crop saved.",
          done=(F(306),), sites=((119, 2352),)),
    # (311 is set as he offers, again as he takes the hide, and cleared as the armour is made)
    Quest("drake-armour", "Armour of drake hide", ISLANDS,
          "Velden the smith made a suit of armour from an air drake's hide.",
          "Velden the smith offered to make the party armour from a drake's hide, if it brings him one.",
          given=(F(311),), done=(F(312),), sites=((120, 673),)),
    Quest("generoe-treasure", "Generoe's treasure", ISLANDS,
          "Generoe's buried treasure was dug up.",
          done=(F(598),), sites=((264, 293),)),
    # (585 is cleared beside 584 as she goes free)
    Quest("acolyte", "The captive acolyte", ISLANDS,
          "An acolyte held captive on the islands was set free.",
          "The old hermit on the islands will help only once the party brings his missing student home.",
          given=(F(585),), done=(F(584),), sites=((264, 1545),)),
    Quest("beastheads", "The beasthead giants' thanks", ISLANDS,
          "The beasthead giants rewarded the party for its service to all of Athas.",
          done=(F(588),), sites=((260, 1999),)),
    # ---- the clouds (region 42h) ----
    Quest("cloud-plank", "A bridge of planks", "The clouds",
          "The party pried a plank loose by Melanthea's hut and bridged the gap with it.",
          reward=Reward((CLOUDS,), 3000, True), confidence=MEDIUM, sites=((1, 1189),)),
    Quest("cloud-rod", "The rod and the switch", "The clouds",
          "A rod was set in its slot and the switch beside it thrown.",
          done=(F(6),), sites=((1, 1767),)),
    Quest("wind-flute", "The two halves of the flute", "The clouds",
          "The two halves of the flute were joined.",
          done=(F(2),), sites=((1, 4547),)),
    Quest("drake-flute", "The flute and the drakes", "The clouds",
          "The flute's shriek drove the air drakes from their nest, and the flute shattered.",
          reward=Reward((CLOUDS,), 30000, True), confidence=MEDIUM, sites=((1, 486),)),
    Quest("sunken-rocks", "The sinking rocks", "The clouds",
          "The party stepped on something in the clouds, and great rocks sank into the ground.",
          reward=Reward((CLOUDS,), 15000, True), confidence=MEDIUM, sites=((1, 4145),)),
    Quest("helmine", "The drakes' nest", "The clouds",
          "Helmine was freed from the air drakes' nest.",
          done=(F(5),), sites=tuple((1, at) for at in range(1487, 1548, 5))),
    # ---- the volcano (regions 3Dh-3Fh) ----
    Quest("prosser", "Prosser and the elementals", VOLCANO,
          "Prosser was rescued from the elementals that had him cornered.",
          done=(F(483),), sites=((233, 334),)),
)

# The rewards of script 27's routines the table leaves out, and why: (GPL script, offset).
_SMALL_FIND = "a small find or skill check for one person, no deed of a quest, and no flag is kept"
_TALK_CHECK = "a Charisma check in talk, which can be tried again and again"
_NO_AMOUNT = "no amount is set before the call, so the journal can't know its message, and no flag is kept"
LEFT_OUT: Dict[Tuple[int, int], str] = {
    (1, 639): "the flute played badly: it shatters for 5,000, the same deed as the drakes driven off (GPL 1 at 486)",
    (9, 4290): _SMALL_FIND, (9, 4586): _SMALL_FIND,
    (16, 1147): "a staff found in a sarcophagus (flag 53): a find, no deed of a quest",
    (18, 2712): "a trip wire disabled (Jumah's warning): a trap, not a quest's deed",
    (18, 2824): "a trip wire found in a niche: a trap, not a quest's deed",
    (18, 3046): _SMALL_FIND,
    (20, 618): "a rune lit by one of the four elements: a step of a puzzle whose end has no flag",
    (20, 1370): "a rune lit by one of the four elements: a step of a puzzle whose end has no flag",
    (30, 4020): "an ambush sprung from a tree in Humbleton by a thief or ranger on the yuan-ti passing below (the clue book's location 17): 5,000 for the party in the forest, as reviving Cleave gives, and only a scratch flag (65) is kept", (31, 3821): "Cleave revived with the flask: 5,000 for the party in Humbleton, as freeing Magnolia gives, and no flag is kept",
    (33, 206): "Dariya's last word: 10,000 for the party in the forest, as the hostages' thanks gives, and no flag is kept",
    (35, 569): "Firegazer urged to go off adventuring once Humbleton is at peace: 500 for the party in the forest, as Ptar's price can give; number 43 is 200 after it, but GPL 48 at 843 sets that too, as Glade comes home",
    (38, 1373): _SMALL_FIND, (38, 2385): _SMALL_FIND, (38, 3258): _SMALL_FIND, (38, 3920): _SMALL_FIND,
    (40, 97): "what was paid for Magnolia's release, the amount the money given (number 3 set beforehand)",
    (40, 981): "Magnolia freed: 5,000 for the party in the forest, as reviving Cleave gives, and no flag is kept",
    (40, 6823): "Magnolia freed, the leader's share: 2,000 for one person in the forest, as the giant's key gives",
    (45, 2451): "never given: flag 127, which it waits for, is set by no script", (46, 492): "a branch the script says it never reaches (no amount)",
    (49, 232): "Snaggle's request taken on (the walkthrough's 3,000 before the yuan-ti attack): 3,000 for the party in the forest, as Ptar's price can give; only bits of number 42 keep it, and other talks rewrite them",
    (51, 6744): "Humbleton's thanks: told by its message alone it could be the payment for Magnolia (GPL 40 at 97, any amount)",
    (51, 6439): "the hostages' thanks: 10,000 for the party in the forest, as Dariya's last word gives, and no flag is kept",
    (54, 8127): _NO_AMOUNT, (56, 89): _NO_AMOUNT,
    (56, 2620): "the bell rung: 3,000 for the party with the jann, as the Sultan's cart gives, and no flag is kept",
    (63, 1371): _SMALL_FIND, (63, 1560): _SMALL_FIND,
    (63, 2271): "a merchant's pay for hides: the amount goes by how many were brought, and no flag is kept",
    (63, 2281): "a merchant's pay for hides: the amount goes by how many were brought, and no flag is kept",
    (63, 2291): "a merchant's pay for hides: the amount goes by how many were brought, and no flag is kept",
    (65, 4154): _TALK_CHECK, (65, 7010): _TALK_CHECK, (65, 7191): _TALK_CHECK, (68, 2917): _TALK_CHECK,
    (69, 134): _TALK_CHECK, (69, 1846): _TALK_CHECK, (69, 2470): _TALK_CHECK,
    (101, 914): "one of the museum's eight tasks: 3,000 each, no flag kept, so one can't be told from another",
    **{(101, at): "one of the museum's eight tasks: 3,000 each, no flag kept, so one can't be told from another"
       for at in (1238, 1374, 1472, 1562, 1652, 1728, 1881, 1984)},
    (104, 7328): _TALK_CHECK, (108, 4201): _TALK_CHECK,
    (118, 239): "the herb brought to Gilad the giant farmer: 10,000 for the party on the islands, as freeing the acolyte gives, and no flag is kept",
    (119, 3534): "a part added to the giants' skimmer: " + _NO_AMOUNT,
    (119, 3692): "a part added to the giants' skimmer: " + _NO_AMOUNT,
    (119, 3920): "a part added to the giants' skimmer: " + _NO_AMOUNT,
    (125, 1341): _SMALL_FIND,
    (128, 4273): "a report to Acar: 10,000 for the party in Tyr, as others there give, and no flag is kept",
    (128, 6606): "news sold to Acar: one of several, each 1,000",
    (133, 175): "a fight in the street: its flag (347) is cleared by another script",
    (133, 191): "a fight in the street: its flag (347) is cleared by another script",
    (133, 206): "a fight in the street: its flag (347) is cleared by another script",
    (133, 237): "a fight in the street: its flag (347) is cleared by another script",
    (146, 1259): "a tapestry pulled back from a door: a find, no deed of a quest",
    (150, 7470): _NO_AMOUNT, (159, 4876): "alms to the beggar: the amount goes by the money given, and no flag is kept",
    (162, 1577): "the headquarters cleared: its flag (392) is cleared by another script, and 25,000 is given there more than once",
    (172, 160): "a fight to clear the headquarters of Draxans: 25,000 each, and no flag is kept",
    (172, 197): "a fight to clear the headquarters of Draxans: 25,000 each, and no flag is kept",
    (172, 219): "a fight to clear the headquarters of Draxans: 25,000 each, and no flag is kept",
    (184, 5516): _NO_AMOUNT,
    (185, 360): _SMALL_FIND, (185, 575): _SMALL_FIND,
    (236, 3061): "one halfling more out of the tunnels: one of several, each 1,000",
    (236, 3231): _SMALL_FIND,
    (238, 769): _SMALL_FIND, (238, 968): "a patrol let pass from the alcove: a fight avoided, no deed of a quest",
    (238, 2297): _SMALL_FIND, (238, 4314): _SMALL_FIND,
    (241, 5589): "Donno revived with the flask: 5,000 for the party, as the giants' field gives (both scripts run from MAS 99 too)",
    (246, 2525): "the conch blown too early: a mistake, not a deed",
    (246, 2956): "a rock thrown at Tantris: a step of the temple's plan, no flag kept",
    (246, 3561): "the warning to Tantris tied to the rock: a step of the temple's plan, as the rock thrown is, and no flag is kept",
    (254, 304): _NO_AMOUNT, (255, 59): _NO_AMOUNT,
    (264, 681): "a bridge mended with vines: 5,000 for the party on the islands, as others there give, and no flag is kept",
    (264, 1241): "a lock picked on the way to the acolyte (flag 601): a step of that rescue",
    (297, 6807): "the way to Kalaobuta's meeting shown: 10,000 for the party in Tyr, as others there give, and no flag is kept",
    (299, 2789): _SMALL_FIND,
}

BY_KEY: Dict[str, Quest] = {quest.key: quest for quest in QUESTS}

GAZIT = "house-gazit"
_whole: Dict[str, Tuple[Tuple[int, int], bool]] = {}  # {the scripts' copy: (its time and size, it has the quest's second half)}


def _gazit_ends(path: str) -> bool:
    """House Gazit's quest can end: the Loader's copy of the scripts, PATH, has its second half (housegazit.py). With
    another mod in its script's place the copy is made without it, and nothing in the game ends the quest then. True for
    a copy not made yet."""
    from . import housegazit
    try:
        info = os.stat(path)
        stamp = info.st_mtime_ns, info.st_size
        if _whole.get(path, (None,))[0] != stamp:
            with open(path, "rb") as f:
                _whole[path] = stamp, housegazit.CODE in f.read()
    except OSError:
        return True
    return _whole[path][1]


def table(path: Optional[str] = None) -> Tuple[Quest, ...]:
    """QUESTS for the scripts the game runs (PATH, default the Loader's copy): House Gazit's is never open where nothing
    can end it. One finished before still shows."""
    if path is None:
        from . import launch, ravager
        path = os.path.join(launch.DOS_DIR, ravager.SCRIPT_COPY)
    if _gazit_ends(path):
        return QUESTS
    return tuple(q._replace(given=()) if q.key == GAZIT else q for q in QUESTS)
