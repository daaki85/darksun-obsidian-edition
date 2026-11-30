"""Wake of the Ravager's script fixes: the bugs in the sequel's own scripts (GPLDATA.GFF's GPL chunks and a
region's master script), mended in the Loader's copy as Shattered Lands' are by scriptfixes. Three kinds:

- SCRIPT_FIXES: same-length changes in place (a flag read, a jump, a number);
- SCRIPT_DETOURS: longer ones, run from after the script's end (scriptfixes.Repair, scriptfixes.repaired);
- TEXT_FIXES: typos, each command printing one made again (scriptfixes.text_repairs).

script_fixed applies them all to GPLDATA.GFF's bytes, with the talk portraits made Shattered Lands' size
(ravportraits); ravager.write_scripts writes the copy. The reports: reports/ravager-script-bugs-2026-11-28.md
and reports/ravager-walkthrough-bugs-2026-11-28.md.
"""

from typing import Dict, List, Tuple

from . import gff, gpl, pensasks, ravportraits, scriptfixes
from .ravager import SCRIPT_FILE, RavagerError

# The game's script slips: {name: (GPL chunk, offset, original, replacement)}; a chunk of another type
# (a region's master script) is named as a pair, ("MAS ", 52). Each keeps its script's length (the
# sequel's script buffer is the game's 10,000 bytes, its largest script 9,985).
#   inn_rest: Reyhan's inn in Tyr. GPL 140 rents a fire ring (object kind -1317) for so many nights;
#   Tyr's master script gives the ring a look trigger, GPL 142 at 1478, which runs before the
#   program's own look (whose ring branch rests the party 8 hours, rest(0, 8, 7FFEh) at 6951Ch: the
#   program skips it if the look's scripts take the ring away). With nights left, the night is
#   counted down, and on the last one (1499) a proximity trigger is armed (GPL 23 at 47, range 15)
#   that deletes the ring: the party stands beside it, so it fires at once and the ring is gone
#   before the rest. One night paid, no rest. The fix jumps over that arming (the GOTO and fill of
#   gpl.put_jumps): the paid night rests, and a look at the spent ring (the ELSE, which arms the same
#   trigger) takes it away. Found 2026-11-20 (playtest/logs/2026-11-20-ravager-dicelog.md).
#   no_manual_check: the mod's "no manual check" (as dsloader/manualcheck.py for Shattered Lands). The
#   game's copy protection is GPL 331, which GPL 137 (at 3589) runs while (135,29) isn't 7: a presence
#   "creates a mindlink" and asks for a word from the manual, three wrong answers and the party dies.
#   Its right answer runs GPL 142 at 1 ((7,32) 255, (7,29) 7, "Your answer suffices") and returns.
#   In the copy 331 does that from its start (after (14,0) 0, as its own start sets): no presence,
#   no question; its first two commands (to 63) made those and the filler, so the rest still decodes.
SCRIPT_FIXES: Dict[str, Tuple[int, int, bytes, bytes]] = {
    "inn_rest": (142, 1499, bytes.fromhex("1b002f00179105258f0f"), bytes.fromhex("6405e561616161616161")),
    "no_manual_check": (331, 1, bytes.fromhex(
        "2a4f00629205a9a32a0c3a7920c38b7f5e883cefea831f2c38f5eccbcd077d3d3420db873e9c787620c9a79e3d187967cbcd06141c37f7cbcb375d880180"),
        bytes.fromhex("1600008e001600ff8720160007871d15") + b"\x61" * 46),
    # Found by a sweep of every script (reports/ravager-script-bugs-2026-11-28.md), each checked with the
    # walkthrough where it says what was meant:
    #   ptar_key_*: the sleeping giant Ptar (Humbleton, GPL 47) can have his pocket picked for the key to
    #   Magnolia's chains and 2,000 XP; the pick sets flag 131 (the Journal's "key taken"), but what asks
    #   whether the key is gone reads flag 82, which nothing sets: the giant's menu (47 at 374h), his body's
    #   key (29 at 352h) and his "I no find key" when asked for it (46 at 215h). So the pocket could be
    #   picked again and again, a key and 2,000 XP each time, and he still had the key. They read 131 now.
    "ptar_key_menu": (47, 0x374, bytes.fromhex("18e28d52"), bytes.fromhex("18e28d83")),
    "ptar_key_body": (29, 0x352, bytes.fromhex("188d52"), bytes.fromhex("188d83")),
    "ptar_key_talk": (46, 0x215, bytes.fromhex("18e28d52"), bytes.fromhex("18e28d83")),
    #   ptar_warrior: Ptar's "I will not kill you for saying this, warrior" (46 at 1114h) tested the class
    #   bits against 606 (25Eh: ranger, gladiator, druid and three clerics), a slip for 608 (260h: fighter,
    #   gladiator, ranger, the game's warriors as at GPL 11's E97h), so a fighter wasn't called one.
    "ptar_warrior": (46, 0x111D, bytes.fromhex("025e"), bytes.fromhex("0260")),
    #   caster_mask: a talk in the forest (254 at B30h) says "I'm not scared to have a magician along" when the
    #   class bits meet 398 (18Eh: psionicist, preserver and three of the four clerics), so an air cleric or a
    #   druid heard "We could use another sword-arm"; no other test leaves one cleric out. 415 (19Fh, the
    #   casters, as GPL 195 at B80h and 46 at E36h test them).
    "caster_mask": (254, 0xB39, bytes.fromhex("018e"), bytes.fromhex("019f")),
    #   ptar_let_go: Ptar's talk offers "I let Magnolia go!" when global number 41 is 10 or 10 (46 at 4Ch);
    #   GPL 40 sets 10 or 11 as she is freed (at 46Fh, 477h, by whether he saw it), so the second is 11.
    "ptar_let_go": (46, 0x59, bytes.fromhex("8f0a"), bytes.fromhex("8f0b")),
    #   chest_disarm: the Sorrows' chests (GPL 325: Open the chest, Check for traps, Disarm trap) check for a trap
    #   with find/remove traps (skill 2, at 3EAh) but disarm it with pick pockets (skill 0, at 58Bh), Shattered
    #   Lands' disarm (GPL 164 at 5BFh) and the sequel's grate (GPL 9) with find/remove traps. Skill 2 (found by
    #   the Sorrows' walkthrough pages, reports/script-bugs-round-two-2026-11-29.md).
    "chest_disarm": (325, 0x58B, bytes.fromhex("18e28c228f0389258f00"), bytes.fromhex("18e28c228f0389258f02")),
    #   peon_look: a camp's peons each get the look handler of their kind's script (GPL 45 at C3Ch: the
    #   leaders' kinds -137, -131, -135, -133, the peons' -138, -132, -136, -134); the last peon's (CDBh)
    #   went to -133, its leader, so peon -134 said nothing when looked at.
    "peon_look": (45, 0xCE0, bytes.fromhex("910085"), bytes.fromhex("910086")),
    #   debug_*: developers' messages the game prints: "DEBUG : got to here!" and "DEBUG : here we are now!"
    #   as a creature of GPL 81's sees the party (GPL 25 at Dh, 35h), "DEBUG: sur_main" in Surrakina's talk
    #   (254 at 9Fh), "DEBUG: Killer is defiled." in Kalak's pyramid (MAS 52 at A8h). Each print is jumped
    #   over (the jump and fill of inn_rest).
    "debug_sight": (25, 0xD, bytes.fromhex("4f0062920589161558e81d20cfbfa20e9bd068cbcb2a1060"),
                    bytes.fromhex("640025") + b"\x61" * 21),
    "debug_sight_2": (25, 0x35, bytes.fromhex("4f0062920589161558e81d20d19796541df2a0c3cb2a0ddbfba106"),
                      bytes.fromhex("640050") + b"\x61" * 24),
    "debug_surrakina": (254, 0x9F, bytes.fromhex("4f0062920589161558ee9073ebcafedc3a772006"),
                        bytes.fromhex("6400b3") + b"\x61" * 17),
    "debug_pyramid": (("MAS ", 52), 0xA8, bytes.fromhex("4f0062920589161558ee904bd3b3665e4834f341932e6d3b32e45c0c"),
                      bytes.fromhex("6400c4") + b"\x61" * 25),
}


# Fixes that need more room: scriptfixes.Repair's, run from after the script's end (scriptfixes.repaired),
# each script kept no longer than the Loader's script buffer runs (pensasks.LONGEST: gamepatch.SCRIPT_BUFFER,
# the sequel's made that size too by "script_buffer", less a margin; the game's own was 10,000 bytes, its
# largest script GPL 202's 9,985, and one of 10,000 ends in "BAD GPL EXIT", as in Shattered Lands).
#   vouchers_*: the two ore voucher cashiers (GPL 143 at C54h, 144 at AE7h) work in 16-bit numbers: the
#   total, vouchers times 100, goes negative past 327 vouchers, and the city's share is worked out from
#   it, so 460 vouchers paid -7,818 (seen in play, 2026-11-28): the money went down. Now a sale takes at most 327
#   (those the cashier counts: the take of every voucher, 32767, at D5Ah and C84h, takes that many), so
#   the total, the share and the pay are the game's own sums and right; the rest stay for another sale.
SEQUEL_LONGEST = pensasks.LONGEST
_CAP_VOUCHERS = bytes.fromhex("188200d90147" "3e000e" "1601478200" "67")  # (if v2[0] > 327: v2[0] = 327; the
# IF's address from the detour's start, its ENDIF at 0Eh)
SCRIPT_DETOURS = tuple(
    scriptfixes.Repair(script, at, bytes.fromhex("168200d38f64" + total), _CAP_VOUCHERS + bytes.fromhex("168200d38f64" + total),
                       f"vouchers_{script}", relocate=(7,))
    for script, at, total in ((143, 0xC54, "8201"), (144, 0xAE7, "8202")))
SCRIPT_FIXES.update({f"vouchers_{script}_take": (script, at, bytes.fromhex("5c7fff910b90"), bytes.fromhex("5c8200910b90"))
                     for script, at in ((143, 0xD5A), (144, 0xC84))})

#   ambush_warning_*: a ranger leading the party never had warning of the Draxans' ambush at the volcano's
#   pass (GPL 234 at 2BAh) or in the side tunnel (GPL 187 at 12A0h): each runs the tracking roll (GPL 24 at
#   949h), which tells its success in flag 70 (as GPL 39, 236, 238 and 245 read it), and then tests flag 424,
#   which nothing sets. Flag 70 read instead (the flag in its word form, the same length). A thief's warning
#   (its own roll) was right.
SCRIPT_FIXES.update({f"ambush_warning_{script}": (script, at, bytes.fromhex("18cd01a8"), bytes.fromhex("18cd0046"))
                     for script, at in ((234, 0x2BA), (187, 0x12A0))})
#   potion_clock_*: Xarax's potions (GPL 229, the hours left in global number 113, counted down by GPL 197 and
#   a rest's GPL 218 while number 112, the potion, is set) shared their clock with the earth temple's own count
#   (GPL 200, which sets 113 to 100 as its area starts and counts it down, back to 100 at 0) and GPL 325 to 328's
#   states (1 to 3): a potion ordered could come at once, a hundred hours late or, while the temple's count ran,
#   never. The potions' clock is number 160 (the scripts use 0-150; the Loader 198 and 199).
POTION_CLOCK = ((229, (0xF9E, "188771d78f01"), (0xFC8, "5000738771"), (0x1454, "168201d38f188771"),
                 (0x1526, "18e28771d78f00e1"), (0x15E7, "168f008771"), (0x1687, "188771d78f01"),
                 (0x16A6, "5000738771")),
                (197, (0xB8, "18e28771d98f00e1"), (0xC3, "038771")),
                (218, (0x31A, "18e28771db8f08e1"), (0x325, "7b87718f08"), (0x32D, "168f008771")))
POTION_CLOCK_NUMBER = 160
SCRIPT_FIXES.update({f"potion_clock_{script}_{at:x}": (script, at, bytes.fromhex(was),
                                                       bytes.fromhex(was.replace("8771", f"87{POTION_CLOCK_NUMBER:02x}")))
                     for script, *sites in POTION_CLOCK for at, was in sites})

#   craft_clock_*: the earth temple's two crafts kept their hours in the mines' numbers (found by a sweep of the
#   global numbers written by scripts of two places, reports/script-bugs-round-two-2026-11-29.md). Kell's crystal
#   sword (GPL 225: flag 443 and 24 hours in global number 60, ready when it is 0) and Elovan's drake-claw gloves
#   (GPL 221: flag 444 and 24 hours in number 70), counted down hourly by GPL 197 and by a rest's GPL 218; but 60 is
#   the mine cart's station (GPL 81 sets it, 1 to 24, GPL 78 to 82 read it) and 70 the mines' lift's (GPL 96 sets
#   it, 1 to 12, GPL 90 to 93 read it). A ride in the mines while a craft was under way set its hours to a station
#   (ready early or late), and each hour of the craft moved the cart or the lift to another station than the one
#   it stood at; a craft finished left them at 0, no station. Each craft's hours are a number no script uses (161,
#   162: the scripts use 0-150, the Loader 160 and 198-199).
CRAFT_CLOCKS = {60: (161, ((225, (0xB1, "18cd01bbd5e2873cd78f00e1"), (0x53F, "18873cda8f03"), (0x586, "18873cda8f08"),
                               (0x5C0, "18873cda8f0e"), (0x5FA, "18873cda8f17"), (0x7D3, "168f18873c")),
                              (197, (0x88, "18e2873cd98f00e1"), (0x93, "03873c")),
                              (218, (0x2D6, "18e2873cdb8f08e1"), (0x2E1, "7b873c8f08"), (0x2E9, "168f00873c")))),
                70: (162, ((221, (0x1205, "168f188746"), (0x1210, "188746d98f00")),
                           (197, (0x9F, "18e28746d98f00e1"), (0xAA, "038746")),
                           (218, (0x2F7, "18e28746db8f08e1"), (0x302, "7b87468f08"), (0x30A, "168f008746"))))}
SCRIPT_FIXES.update({f"craft_clock_{script}_{at:x}": (script, at, bytes.fromhex(was),
                                                      bytes.fromhex(was.replace(f"87{old:02x}", f"87{new:02x}")))
                     for old, (new, scripts) in CRAFT_CLOCKS.items() for script, *sites in scripts for at, was in sites})

#   race_sex_*: a character's race and sex are its own record's (field 15: `.15.41`, `.15.42`, as the sequel's
#   scripts read them over 140 times), but 17 places read field 41 or 42 straight off the active member (or the
#   actor, GPL 46), whose combat record has neither, so they read 0: a thri-kreen never called a "bug" or told of
#   its mandibles, a woman never "lass", "girl" or "woman", the halfling's "you're a halfling, too" and the races'
#   insults never fitting (Shattered Lands' same slip, mended through its field 71: scriptfixes' race and sex
#   repairs). Each read through field 15, a byte longer: a test with its IF, or a switch's head, from after
#   the script's end.
RACE_SEX = (
    (31, 0x975, "18b180250129d78f063e09d4"),
    (35, 0x1E3, "18b180250129d78f083e01fb"),
    (46, 0x2AE, "17b180260129"),
    (64, 0x8E7, "17b180250129"),
    (103, 0x340, "17b180250129"),
    (104, 0xF4D, "18b180250129d78f083e0f68"),
    (111, 0x60D, "18b180250129d78f083e0623"),
    (115, 0x2086, "18b18025012ad78f023e209c"),
    (125, 0x9A5, "18b18025012ad78f023e09b8"),
    (126, 0x339, "18b18025012ad78f023e034e"),
    (149, 0x78F, "18b18025012ad78f023e07a5"),
    (219, 0xFBA, "18b180250129d78f083e1008"),
    (219, 0x1569, "17b180250129"),
    (248, 0x25D3, "18b180250129d78f013e25f2"),
    (254, 0xFC7, "18b180250129d78f083e0fdd"),
    (295, 0xA79, "18b18025012ad78f023e0a8d"),
    (307, 0xBA5, "18b18025012ad78f023e0bb9"),
)


def _through_15(was: bytes) -> bytes:
    """WAS (a command reading field 41 or 42 of an object, b1h, the object's word, 1 field, the field) with
    that field read through field 15, the character's own record."""
    return was[:4] + bytes((2, 0x0F)) + was[5:]


SCRIPT_DETOURS += tuple(
    scriptfixes.Repair(script, at, bytes.fromhex(was), _through_15(bytes.fromhex(was)), f"race_sex_{script}_{at:x}")
    for script, at, was in RACE_SEX)

#   potion_batch: Xarax's "batch of 5" (flag 506, set by his batch question, GPL 229 at 1516h) was never cleared,
#   so once a batch was made every later potion came five at a time for one's price (and a batch said yes to
#   after "Shall I start on it?" was answered no stayed set with nothing ordered). Cleared as each order is
#   priced (at 1326h, "A potion of ", before the batch question): a new order is asked only with none pending.
SCRIPT_DETOURS += (scriptfixes.Repair(229, 0x1326, bytes.fromhex("4f00739205828386fe9a77ee41bf320060"),
                                      bytes.fromhex("168f00cd01fa" "4f00739205828386fe9a77ee41bf320060"),
                                      "potion_batch"),)

#   helmine_net: freed in the air drakes' nest, Helmine gives the Stalker Cloak (GPL 3 at 4CCh: the cloaks taken
#   from her, TAKE 5Ch, then a new one made, 1Eh, and handed over by GPL 27 at 491, which gives it to the
#   active member or drops it at their feet) and keeps her two Nets +1, which no one else has: the player never
#   saw one (the owner's choice, 2026-11-29: she gives one of them too). After the cloak's hand-over (the CALL
#   at 4EAh) the same three for one Net +1 (object 735), so she keeps the other.
HELMINE_NET = 735
SCRIPT_DETOURS += (scriptfixes.Repair(3, 0x4EA, bytes.fromhex("1401eb001b"),
                                      bytes.fromhex("1401eb001b" "5c0001" f"91{HELMINE_NET:04x}" "910001270f"
                                                    f"16e28c1e91{HELMINE_NET:04x}e18702" "1401eb001b"),
                                      "helmine_net"),)

#   nest_helm: the clue book has the Helm +3 (object 805) in the Clouds, but nothing in the sequel gives it: its
#   one object is in Limbo. The air drakes' nest's treasure (GPL 1 at 561h: the Lyre of the Winds dropped at
#   85,57, then the Axe +1 at 85,58) drops it beside them, at 86,58 (the user's, 2026-11-29: the sequel's items
#   only SSI's transfer or no one gave, findable; ravgear.OWN has the rest).
NEST_DROPS = (805,)  # (a tuple: an object, not one of the flags test_audit_flags counts)
_NEST_AXE_DROP = bytes.fromhex("2591027b8f018f558f3a8f068f00")
SCRIPT_DETOURS += (scriptfixes.Repair(1, 0x56F, _NEST_AXE_DROP,
                                      _NEST_AXE_DROP + bytes.fromhex(f"2591{NEST_DROPS[0]:04x}8f018f568f3a8f068f00"),
                                      "nest_helm"),)

#   TEXT_FIXES: typos in the sequel's text (the sweep's word list: every string through a dictionary; the
#   dialects, the yuan-ti's hisses and the run-together words of the mind flayer's victim are meant and left),
#   each (script, the command printing it, the words, the words mended), as Shattered Lands' (scriptfixes.
#   TEXT_FIXES). A mended string a different length is the whole command again from after the script's end
#   (scriptfixes.text_repairs), a shorter one padded with spaces.
TEXT_FIXES = (
    (134, 0xC02, "acquaintence", "acquaintance"),
    (261, 0x3E8, "acquaintence", "acquaintance"),
    (69, 0x1142, "adressed", "addressed"),
    (34, 0x504, "Aliance", "Alliance"),
    (34, 0x57D, "Aliance", "Alliance"),
    (60, 0x1894, "aproached", "approached"),
    (242, 0x12EE, "aquaintance", "acquaintance"),
    (161, 0xBD4, "artristry", "artistry"),
    (65, 0x1D26, "awfull", "awful"),
    (18, 0x284, "bracelt and a fruit hidden the niche", "bracelet and a fruit hidden in the niche"),
    (110, 0xC0, "Youa re truly adventurous souls. Were my bretheren", "You are truly adventurous souls. Were my brethren"),
    (136, 0x69B, "none your businees", "none of your business"),
    (128, 0xCF9, "ceremaic", "ceramic"),
    (105, 0x5B6, "chadelier", "chandelier"),
    (60, 0xAB4, "headress clorored tourquoise", "headdress colored turquoise"),
    (221, 0x1007, "comissioned", "commissioned"),
    (155, 0x11CF, "competion's", "competition's"),
    (88, 0x77, "cretures", "creatures"),
    (83, 0x5AC, "embarassing", "embarrassing"),
    (60, 0x1DE1, "encorcelled", "ensorcelled"),
    (330, 0x1973, "endebted", "indebted"),
    (129, 0x9B7, "formidible", "formidable"),
    (128, 0x12EA, "infomation", "information"),
    (113, 0xE25, "ingrediant", "ingredient"),
    (72, 0xCFD, "ingrediants", "ingredients"),
    (107, 0xAAD, "memmories", "memories"),
    (243, 0x1407, "neclace", "necklace"),
    (218, 0x6AD, "Noretmus", "Nortemus"),
    (113, 0x4F3, "occaisionally", "occasionally"),
    (328, 0xEBC, "occurances", "occurrences"),
    (161, 0x20F9, "parargraph", "paragraph"),
    (246, 0x611, "persistant", "persistent"),
    (329, 0x52D, "poisonus", "poisonous"),
    (74, 0xD27, "recieve", "receive"),
    (108, 0xE82, "recieve", "receive"),
    (109, 0x13D, "recieves", "receives"),
    (233, 0x11B, "recieves", "receives"),
    (64, 0xE96, "reknowned for for", "renowned for"),
    (127, 0x1CFE, "resetd healed", "rested and healed"),
    (225, 0x160C, "responsibilites", "responsibilities"),
    (256, 0x15C, "ressurect", "resurrect"),
    (328, 0x1728, "Saftey", "Safety"),
    (250, 0xDEC, "Solurnus", "Solurnis"),
    (91, 0x87D, "somone", "someone"),
    (211, 0x75F, "somthing", "something"),
    (248, 0x1879, "sorrounded", "surrounded"),
    (132, 0x15F3, "soutwest", "southwest"),
    (212, 0x219C, "stangers", "strangers"),
    (184, 0x44A, "Suddlenly", "Suddenly"),
    (77, 0x165E, "synposis", "synopsis"),
    (140, 0xB8D, "thier", "their"),
    (55, 0x533, "vengance", "vengeance"),
    (107, 0x75, "Villian", "Villain"),
    (131, 0x2BF, "waitng", "waiting"),
    (184, 0xCE8, "weilded", "wielded"),
    (199, 0x98, "Wthout", "Without"),
    # The second sweep's (reports/script-bugs-round-two-2026-11-29.md), with a larger word list:
    (174, 0xA61, "bullette", "bulette"),
    (328, 0x18FE, "cazy one", "crazy one"),
    (64, 0x43A, "definately", "definitely"),
    (64, 0x4D7, "definately", "definitely"),
    (118, 0x6A6, "Definately", "Definitely"),
    (246, 0x120E, "donw", "down"),
    (90, 0xCA, "mind flayes", "mind flayers"),
    (131, 0x76C, "handywork", "handiwork"),
    (330, 0x1AEE, "hurredly", "hurriedly"),
    (330, 0x1D39, "monve", "move"),
    (236, 0xCE1, "pidgeons", "pigeons"),
    (163, 0xB97, "shpere", "sphere"),
    (187, 0x163, "stais", "stairs"),
    (200, 0xE90, "staris", "stairs"),
    (104, 0x1992, "tring", "trying"),
    (161, 0x306, "without uyou help", "without your help"),
    (34, 0x89E, "Veilled", "Veiled"),
    (119, 0x15C, "Veilled", "Veiled"),
    (249, 0xDD, "Veilled", "Veiled"),
    # (not a typo: the Sorrows' chests open only for a character of strength 15 or more, GPL 325 at 6B7h, and the
    # lid "remains firmly shut" with no word of why, so a thief who has just disarmed one finds it won't open;
    # the sequel's other tests of strength say so: "isn't quite strong enough", GPL 313)
    (325, 0x6C3, "The lid remains firmly shut.", "The lid remains firmly shut; it would take someone stronger to lift it."),
)


def text_repairs(script: int, code: bytes) -> List[scriptfixes.Repair]:
    """TEXT_FIXES' for GPL SCRIPT (CODE, the game's) as scriptfixes.Repair's (scriptfixes.text_repairs);
    raises RavagerError for a command not as its fix expects."""
    try:
        return scriptfixes.text_repairs(TEXT_FIXES, script, code, strict=True)
    except gpl.ScriptError as e:
        raise RavagerError(f"{SCRIPT_FILE}'s script {script} is not as its text fixes expect ({e})")


def script_fix_names() -> List[str]:
    """Every script fix's name (SCRIPT_FIXES', SCRIPT_DETOURS' and TEXT_FIXES'), as a copy's SKIP takes them."""
    return list(SCRIPT_FIXES) + [r.what for r in SCRIPT_DETOURS] + [scriptfixes.text_name(t[0], t[1]) for t in TEXT_FIXES]


def script_key(chunk) -> Tuple[str, int]:
    """A SCRIPT_FIXES chunk as its GFF key: a number is a GPL script's."""
    return chunk if isinstance(chunk, tuple) else ("GPL ", chunk)


def script_fixed(data: bytes, skip=frozenset(), palette=None) -> Tuple[bytes, List[str]]:
    """GPLDATA.GFF's bytes with SCRIPT_FIXES applied (but those named in SKIP), and the names of those
    applied; anything not as a fix expects raises (a GPLDATA.GFF this module doesn't know). The talk
    portraits made Shattered Lands' size too (ravportraits, PALETTE the sequel's interface colours to make
    them smaller in) unless ravportraits.SKIP is in SKIP."""
    places = {kind: gff.index_places(data, kind) for kind in {script_key(f[0])[0] for f in SCRIPT_FIXES.values()}}
    out, done = bytearray(data), []
    for name, (chunk, offset, original, replacement) in SCRIPT_FIXES.items():
        kind, number = script_key(chunk)
        if number not in places[kind] or places[kind][number][2] < offset + len(original):
            raise RavagerError(f"{SCRIPT_FILE} has no script {chunk}: not the GOG release's")
        at = places[kind][number][1] + offset
        if bytes(out[at:at + len(original)]) != original:
            raise RavagerError(f"{SCRIPT_FILE}'s script {chunk} is not as the fix {name} expects")
        if name not in skip:
            out[at:at + len(original)] = replacement
            done.append(name)
    from . import icons
    added: Dict[Tuple[str, int], bytes] = {}
    detours = [r for r in SCRIPT_DETOURS if r.what not in skip]
    texts = [t for t in TEXT_FIXES if scriptfixes.text_name(t[0], t[1]) not in skip]
    if detours or texts:
        chunks = gff.read_gff(bytes(out))
        for number in sorted({r.script for r in detours} | {t[0] for t in texts}):
            key = ("GPL ", number)
            code = chunks.get(key)
            if code is None:
                raise RavagerError(f"{SCRIPT_FILE} has no script {number}: not the GOG release's")
            mine = [r for r in detours if r.script == number] + [
                r for r in text_repairs(number, code) if r.what not in skip]
            if any(code[r.at:r.at + len(r.was)] != r.was for r in mine):
                raise RavagerError(f"{SCRIPT_FILE}'s script {number} is not as its fixes expect")
            fixed = scriptfixes.repaired(number, code, mine, SEQUEL_LONGEST)
            if fixed == code:
                raise RavagerError(f"{SCRIPT_FILE}'s script {number} has no room for its fixes")
            added[key] = fixed
            done += [r.what for r in mine]
    if ravportraits.SKIP not in skip:
        try:
            faces = ravportraits.script_chunks(gff.read_gff(bytes(out)), palette)
        except gff.GffError:
            faces = {}
        if faces:
            added.update(faces)
            done.append(ravportraits.SKIP)
    return (icons.with_chunks(bytes(out), added) if added else bytes(out)), done
