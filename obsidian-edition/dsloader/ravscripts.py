"""Wake of the Ravager's script fixes: the bugs in the sequel's own scripts (GPLDATA.GFF's GPL chunks and a
region's master script), mended in the Loader's copy as Shattered Lands' are by scriptfixes. Three kinds:

- SCRIPT_FIXES: same-length changes in place (a flag read, a jump, a number);
- SCRIPT_DETOURS: longer ones, run from after the script's end (scriptfixes.Repair, scriptfixes.repaired);
- TEXT_FIXES: typos, each command printing one made again (scriptfixes.text_repairs).

ElWardoLoco (Preserver Engine) found the missing yuan-ti XP, short rubble award,
mine cars, magma and switch elementals, Alhena's armour, the Sultan's guard,
the psurlon and kartang spawns, the chest and miner's coins, and the masks in
the bird and companions' dialogue and the three-bit state check. Also the
empty weapon rack and the missing bodies after the blind man, the sick
halflings and Ikibod die, the Verini crossing and the fallen miner. The
switch now keeps its encounter roll, and GPL 123's reinforcements use the
same kartang as GPL 244's second band.
- Surrakina's surviving hires can break and run in El's Temple.
- Danya returns from hunting, Gilad can point her out and she describes the climb.
- El's shadow appears in the tunnels and asks about the sword and shield.

script_fixed applies them all to GPLDATA.GFF's bytes, with the talk portraits made Shattered Lands' size
(ravportraits); ravager.write_scripts writes the copy. The reports: reports/ravager-script-bugs-2026-11-28.md
and reports/ravager-walkthrough-bugs-2026-11-28.md.
"""

from typing import Dict, Iterator, List, Tuple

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
#   It goes back to 137 by 19h, the return from another script: after 15h, a return within one, the
#   caller doesn't go on. 137 asks only of somebody outside the party (22h's action 50 gives 0, and
#   gave 1 for the leader at Tyr's west gate), so no party has been seen to reach 331 yet.
SCRIPT_FIXES: Dict[str, Tuple[int, int, bytes, bytes]] = {
    # Kiril's two exits both call 06EF. Local 1 ("your troubles") starts
    # set at 327h and is cleared as 18 is set at 15A0h, after his story.
    "kiril_goodbye": (116, 0x533, bytes.fromhex("06ef0001"), bytes.fromhex("06ef8e01")),
    "inn_rest": (142, 1499, bytes.fromhex("1b002f00179105258f0f"), bytes.fromhex("6405e561616161616161")),
    "no_manual_check": (331, 1, bytes.fromhex(
        "2a4f00629205a9a32a0c3a7920c38b7f5e883cefea831f2c38f5eccbcd077d3d3420db873e9c787620c9a79e3d187967cbcd06141c37f7cbcb375d880180"),
        bytes.fromhex("1600008e001600ff8720160007871d19") + b"\x61" * 46),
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
    #   healer_waits: Silvain, the Alliance's healer, says "Come with me", runs to her font (5, 70) and waits there for the
    #   party while her handler (GPL 182 at 1h) counts global number 30 past 300, then goes back. It counts passes of the
    #   game's loop, 240 a second in DOSBox and several times that on Recompiled: she was back within a second, and nobody
    #   was healed. No count holds on every machine, and number 30 is other scripts' too, so the count and the way
    #   back are jumped over (as debug_sight's prints): she waits until the party comes.
    "healer_waits": (182, 0x75, bytes.fromhex("06871e18871ed9012c3e008413020f67"), bytes.fromhex("640085") + b"\x61" * 13),
    #   melody_scale: Melody, the mines' foreman, takes the party's ore "over to the scale ... Follow me", runs 32 squares in
    #   1.4 seconds and, where nobody is within 6 squares of her as she stops (76 at 1A35h), says "Where'd he go? Oh well.":
    #   nobody can keep up, so the ore could never be sold. The scale is within 99 squares now: she weighs it.
    "melody_scale": (76, 0x1A35, bytes.fromhex("18e28c8089268925e1d98f06"), bytes.fromhex("18e28c8089268925e1d98f63")),
    #   tunnel_*, jump_across: a square's watch says whose step counts (its last number: 0 the leader's, 1 any member's, 2
    #   anybody's). Two of the Upper Mines' 53 ways and one of the two places to jump at said 2, so a miner wandering
    #   by asked the party "Do you wish to enter the tunnel?", wherever it stood. The leader's now, as the others.
    "tunnel_miners": (("MAS ", 56), 0x22D, bytes.fromhex("688f1b8f44000100518f02"), bytes.fromhex("688f1b8f44000100518f00")),
    "tunnel_north": (("MAS ", 56), 0x80, bytes.fromhex("688f708f07000100518f02"), bytes.fromhex("688f708f07000100518f00")),
    # The Alliance's two staircases: the box at the foot covers the lower steps too, floor now (ravobjects.alliance_stairs)
    "alliance_stairs_east": (("MAS ", 51), 0x89, bytes.fromhex("6a8f458f2f8f018f02"), bytes.fromhex("6a8f428f2e8f048f03")),
    "alliance_stairs_west": (("MAS ", 51), 0x38C, bytes.fromhex("6a8f058f2f8f018f02"), bytes.fromhex("6a8f028f2e8f048f03")),
    "jump_across": (("MAS ", 63), 0x1A6, bytes.fromhex("6a8f5d8f248f028f01114600bc8f02"),
                    bytes.fromhex("6a8f5d8f248f028f01114600bc8f00")),
    #   ptar_waits: Ptar's rock contest (Humbleton). His idle handler (GPL 45 at 658h) runs whenever he has no order, and
    #   its switch has no end after it: it ran on into the next routine's first two commands (74Ah: wait for a click,
    #   close the box). While he waits for the party to push its rock he has no order, so every pass of the game's loop
    #   waited for a click with no box up and took it: the party couldn't walk to its rock, no window opened, and only a
    #   load got out (6 of 6 on Recompiled, the game's own program in DOSBox too, 2026-12-27). It ends there now.
    "ptar_waits": (45, 0x74A, bytes.fromhex("4f007386024f00738603"), bytes.fromhex("31") + b"\x61" * 9),
    #   box_far_waits: the same slip in Firegazer's berries (GPL 35). After "Put the box down near the hole." he looks
    #   for the box on every pass, and with it 16 squares or more away, or in a pack, he said nothing and waited for a
    #   click (1944h): 0 of 8 walking clicks and 0 of 6 tries to open the inventory, so the box couldn't be put down
    #   (Recompiled, 2026-12-27). That way goes to the routine's own return (194Eh) now.
    "box_far_waits": (35, 0x17B6, bytes.fromhex("3e1943"), bytes.fromhex("3e194e")),
    #   alhena_waits_*: Alhena (GPL 56), once the party takes her test at the snakes' nest, calls "Get over here!" to a leader
    #   more than 20 squares off, once in 20 seconds. The scripts reckon left to right, so "clock > last + 20" without
    #   brackets is "(clock > last) + 20", true at once: the box came back as it closed, for ever, and the game had to be
    #   shut from outside (playtest 2026-12-27). Bracketed as her two other waits are (6D3h, 875h): the party can walk to her.
    **{f"alhena_waits_{at:x}": (56, at, bytes.fromhex("18e28929d98a05d1e28f14d38f01e1e1"),
                                bytes.fromhex("188929d9e28a05d1e28f14d38f01e1e1")) for at in (0x706, 0x74D, 0x808, 0x84F)},
    #   gaunt_*: the miner in The Gaunt (GPL 277) takes 30 ceramic a talk, and a thief may pick the pocket "which bulges
    #   with your coins". It gave back 0: the coins were to go to 38 and were counted on 39, and neither ever has the coin
    #   object (910) that is asked for. What the party paid in this talk is summed in local 12, and that is what comes back.
    "gaunt_pay": (277, 0x66E, bytes.fromhex("5c8f1e91038e270f8926"), bytes.fromhex("16e2820cd18f1ee1820c")),
    "gaunt_pocket": (277, 0x31E, bytes.fromhex("168c3389271012000491038e5303028200"),
                     bytes.fromhex("16820c820064032f") + b"\x61" * 9),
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
    # Hiuwar and Quelles (the mosaic, GPL 108 and 109), 2026-12-26 (her weapon: SCRIPT_DETOURS):
    #   quelles_remembers: number 74 keeps what each has said of the other (bits 1, 2, 4, 8). Asking her
    #   too often set it to flag 286 & 16, always 0, and Hiuwar never says his part twice, so the peace
    #   (75,000 XP) was out of reach. Now it keeps them (| 16, a bit nothing reads; its number as a word fills the line).
    "quelles_remembers": (109, 0xFD, bytes.fromhex("16e2cd011edd8f10e1874a"), bytes.fromhex("16e2c7004ade8f10e1874a")),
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

# The mines' dig (GPL 267): of the blue gem (956) turned down, a red one (955, the case above it) was laid on the ground, or
# nothing when he had none (found and played 2026-12-31)
SCRIPT_FIXES["blue_gem_laid"] = (267, 0xA76, bytes.fromhex("2f8f019103bb8925"), bytes.fromhex("2f8f019103bc8925"))

# Kovar, freed (GPL 12), is asked "Where are my thanks for freeing you?", and two more replies come up. Their words (strings 0
# and 1) were put in only after this first talk about equipment, so both lines were empty (issue 2078). The commands that put
# them in come first now: the same ones, in another order.
_KOVAR_WORDS = bytes.fromhex("168f018e00" "130a82" "130b4b" "168f008e00")
SCRIPT_FIXES["kovar_replies"] = (
    12, 0xF, bytes.fromhex("18e28710dd8f10e1d78f00" "3e0020" "130067" "67") + _KOVAR_WORDS,
    _KOVAR_WORDS + bytes.fromhex("18e28710dd8f10e1d78f00" "3e0030" "130067" "67"))

# Quelles (GPL 109) thanks the party with "Please take my weapon as a token" and drops object 652, a Lotulis
# (2Fh at 134h: from her own pack), which she never carries, so nothing came (played 2026-12-26). One is
# made and handed over by the game's own way (GPL 27 at 491: the leader's pack, or the ground if it is full).
SCRIPT_DETOURS += (scriptfixes.Repair(
    109, 0x134, bytes.fromhex("2f8f0191028c8926"), bytes.fromhex("16" "8c1e91028c" "8702" "1401eb001b"), "quelles_weapon"),)

# The sound of a quest's experience, which GPL 27's reward routine plays (Shattered Lands' is 53). These awards of the
# scripts' own paid without it: it plays just before the experience, as in the game's other awards of the kind (the user's,
# 2026-12-30). One paid in several commands has it after the line before them, so the commands stay together.
QUEST_SOUND = gpl.encode_op((0x5D, [("n", 221)]))
_NO_SOUND = bytes.fromhex("5d8f4b")  # (asked for in GPL 1 and 268: the game has no sound 75)
_PAUSE, _CLOSE = bytes.fromhex("4f00628602"), bytes.fromhex("4f00628603")


def _award(amount: int, who=("n", 32766)) -> bytes:
    return gpl.encode_op((0x21, [who, ("n", amount) if isinstance(amount, int) else amount]))


SCRIPT_DETOURS += tuple(
    scriptfixes.Repair(script, at, award, QUEST_SOUND + award, f"reward_sound_{script}_{at:x}")
    for script, at, award in (
        (9, 0x893, _award(("var", 135, 3))), (14, 0xCD6, _award(2000)), (187, 0xA72, _award(10000)), (187, 0xE18, _award(10000)),
        (188, 0x37E, _award(10000)), (198, 0x1BF2, _award(10000)), (272, 0x3C6, _award(30000)),
        (300, 0x6F2, _award(1000)), (301, 0x6F3, _award(5000)), (313, 0x15CA, _award(10000, ("var", 137, 37))))
) + tuple(
    scriptfixes.Repair(script, at, line, line + QUEST_SOUND, f"reward_sound_{script}_{at:x}")
    for script, at, line in (
        (37, 0x1F0, _PAUSE), (70, 0x277, _CLOSE), (74, 0xD7A, _CLOSE), (109, 0x176, _CLOSE), (110, 0x49B, _CLOSE),
        (246, 0x711, _CLOSE), (319, 0x623, _CLOSE))  # (319: after its traps' own sounds)
) + (
    scriptfixes.Repair(1, 0x5C7, _CLOSE + _NO_SOUND, _CLOSE + QUEST_SOUND, "reward_sound_1_5c7"),
    scriptfixes.Repair(268, 0x97B, _NO_SOUND + bytes.fromhex("4f0062b180250122"),
                       QUEST_SOUND + bytes.fromhex("4f0062b180250122"), "reward_sound_268_97b"),
)


# As in GPL 322:116h, the total is a long and each individual payment fits
# a signed word. Both the loop head and the remainder move with the detour.
_YUAN_TI, _LOOP = scriptfixes.flow(
    bytes.fromhex("168b0001e8488500"), ("label", "test"), bytes.fromhex("188500d97530"),
    (0x63, "rest"), bytes.fromhex("5d00dd 217ffe7530 7f85007530"), (scriptfixes.JUMP, "test"),
    ("label", "rest"), bytes.fromhex("217ffe8500 4f00628602"))


# Saving the giants' village from the insects (GPL 118) awards its 200,000 in one number, of which an award's signed
# word keeps 3,392 (played 2026-12-28). Paid as the yuan-ti's are, 30,000 at a time.
_VILLAGE, _VILLAGE_LOOP = scriptfixes.flow(
    QUEST_SOUND + bytes.fromhex("168b00030d408500"), ("label", "test"), bytes.fromhex("188500d97530"),
    (0x63, "rest"), bytes.fromhex("217ffe7530 7f85007530"), (scriptfixes.JUMP, "test"),
    ("label", "rest"), bytes.fromhex("217ffe8500"))
SCRIPT_DETOURS += (scriptfixes.Repair(118, 0x1D19, bytes.fromhex("217ffe8b00030d40"), _VILLAGE, "village_xp",
                                      _VILLAGE_LOOP),)

# GPL 1 checks three creatures before rolling 0..7 at 978h. The last
# fallback at 9A5h was unconditional, overwriting that roll with 4..9.
# Check and change the IF and its destination as one repair so a control
# run cannot skip either end alone. Leave the inner two tests in place.
_SWITCH_INNER = ("18e28c80892591020be1d9012c3e0993" "18e28c8089259101ace1d9012c3e0981"
                 "16e28c528f07e18203" "3f0992" "16e2e28c528f05e1d18f04e18203" "67")
# Drop the outer brackets on the last two assignments to fit the missing
# ELSE. The brackets around RANDOM keep the addition outside the roll.
_FALLBACK = "16e2e28c528f05e1d18f04e18203"
_SHORT_FALLBACK = "16e28c528f05e1d18f048203"

_KEY_GIVEN = "18e28c398f01910bb28925892ce1d78f003e0ace"
_KEY_FALLS = "09892525910bb28f01892189228f068f00"
_KEY_WORDS = ("4f0073920591979655883cefea831e1dc83461ed9506df2835e5f2816ad4"
              "1abaf3e88326fdc9fa20d1d797441b72a106")

SLIPS = {
    "switch_roll": (1, 0x948,
                    f"18e28c8089259101a5e1d9012c3e09b3{_SWITCH_INNER}3f09a4{_FALLBACK}67{_FALLBACK}67",
                    f"18e28c8089259101a7e1d9012c3e09a3{_SWITCH_INNER}3f09a2{_SHORT_FALLBACK}673f09b2{_SHORT_FALLBACK}6761"),
    "rubble_xp": (324, 0xA2D, "2189250bb8", "2189250dac"),
    # The Elder Brain's 100,000 is paid in a loop, but each round paid what was left of it, not 30,000: as signed
    # words -31,072 + 4,464 - 25,536 + 10,000, so every member lost 42,144 XP (played 2026-12-28).
    "elder_brain_xp": (91, 0x13EE, "217ffe8500", "217ffe7530"),
    # The templar messenger in the Crypt (GPL 7), threatened, gave his key without a word: "Here, you can have my key" was said
    # only where the pack had no room (played 2026-12-28). He says it first now, and then the key is given.
    "messenger_key": (7, 0xA79, _KEY_GIVEN + _KEY_FALLS + _KEY_WORDS, _KEY_WORDS + _KEY_GIVEN + _KEY_FALLS),
    # The bird's other clues set bits, and GPL 103 reads bit 256. GPL 107's
    # injury line already requires bit 1. Preserve the other companions' bits
    # there, and use the same stop-following pair as at D97h and E2Ch.
    "bird_clue": (99, 0x160, "16e2870edd0100e1870e", "16e2870ede0100e1870e"),
    "injured_leg": (107, 0x165, "16e28713dd8f01e18713", "16e28713de8f01e18713"),
    "stop_following": (107, 0x1140, "16e28712dd8f04e18712", "16e28712de8f04e18712"),
    # Extract bits 5..7 as the same script does at F9Dh.
    "read_state": (40, 0x451, "16e28203d48f24e18203", "16e28203d48f20e18203"),
    # El's Drinker (681) handed over: these three take 1 of it, and a TAKE counts an item's +02h, a weapon's power, so
    # the sword stayed in the pack with the power one before its own. GPL 246 at 128Bh takes the same sword whole.
    "drinker_93": (93, 0x708, "5c8f019102a97ffe270f", "5c7fff9102a97ffe270f"),
    "drinker_236": (236, 0x786, "5c8f019102a97ffe270f", "5c7fff9102a97ffe270f"),
    "drinker_252": (252, 0xC27, "5c8f019102a97ffe270f", "5c7fff9102a97ffe270f"),
    # Asim Drac (GPL 57), begging for mercy in a fight, answers "I've got some questions." with "just ask!" and then ran a
    # menu that has no lines, for ever: the game had to be closed (played 2026-12-30). His questions at 63Eh now, as out of one.
    "asim_questions": (57, 0x62D, "188e00d78f00" "63063d" "4886044a" "64062d" "15", "13063e" "15" + "31" * 13),
}


def _object_sites(script, old, new, sites):
    """Check the command and all operands up to and including the object.
    Include lookups, orders and cleanup for the same encounter."""
    for at, prefix in sites:
        SLIPS[f"object_{script}_{at:x}"] = (script, at, f"{prefix}91{old:04x}", f"{prefix}91{new:04x}")


# Ordinary hostile fire elementals, like the other volcano encounter in GPL 188.
_object_sites(187, 412, 423, [(0x5ED, "25"), (0x5FB, "25"), (0x609, "25")])
_object_sites(1, 421, 423, [(0x9E3, "25"), (0x9F1, "41"), (0x9FA, "25"), (0xA08, "41")])
# Alhena's worn chain chest piece, a fifth psurlon, and the Sultan's guard
# (472 already receives hunt, hostility and removal commands in both scripts).
_object_sites(58, 800, 814, [(0x595, "25")])
_object_sites(74, 440, 441, [(0x11EA, "25")])
_object_sites(58, 281, 472, [(0x129, "25")])
_object_sites(74, 281, 472, [(0x101E, "25")])
# Keep the second kartang band distinct for the cleanup at CC0h.
_object_sites(244, 552, 551, [(0xAAF, "25"), (0xABD, "228f12"), (0xAC7, "1b00280017"),
                              (0xAD1, "3a8925"), (0xCB0, "18e28c808925"), (0xCC0, "5e")])
# GPL 126 and 127 call GPL 123:396h. Cases 0 and 3 put the creature
# number in local 4 for the indirect spawn at 43Ch. Keep its orders in step.
_object_sites(123, 552, 551, [(0x15A, "18e28c808925"), (0x16A, "228f12"), (0x174, "08"),
                              (0x404, "16e28c1e"), (0x431, "16e28c1e")])
# The miner in GPL 283 asks for this denomination or 100 loose ceramic.
_object_sites(325, 911, 906, [(0x89D, "398f01")])
_object_sites(283, 911, 906, [(0x3EE, "18e28c398f01")])
# Plain bodies and the emptied rack, as in the other scenes in these areas.
_object_sites(58, 1016, 2216, [(0x169, "228f098927e28c1e")])
_object_sites(29, 2205, 2216, [(0x18F, "228f098927e28c1e")])
_object_sites(238, 2205, 2216, [(0xBAD, "228f09892ce28c1e")])
_object_sites(86, 5063, 5065, [(0xD1D, "228f098927e28c1e")])
_object_sites(97, 4411, 2216, [(0x283, "25")])
SCRIPT_FIXES.update({name: (n, at, bytes.fromhex(old), bytes.fromhex(new))
                     for name, (n, at, old, new) in SLIPS.items()})

#   ambush_warning_*: a ranger leading the party never had warning of the Draxans' ambush at the volcano's
#   pass (GPL 234 at 2BAh) or in the side tunnel (GPL 187 at 12A0h): each runs the tracking roll (GPL 24 at
#   949h), which tells its success in flag 70 (as GPL 39, 236, 238 and 245 read it), and then tests flag 424,
#   which nothing sets. Flag 70 read instead (the flag in its word form, the same length). A thief's warning
#   (its own roll) was right.
SCRIPT_FIXES.update({f"ambush_warning_{script}": (script, at, bytes.fromhex("18cd01a8"), bytes.fromhex("18cd0046"))
                     for script, at in ((234, 0x2BA), (187, 0x12A0))})
#   portal_rune: the last rune in the portal of the King's House (GPL 20 at 261h): "NAME adds the final element of  to the
#   portal's magical field" had no element, since the experience is given first by another script (GPL 27), and coming back
#   from one clears the script's own words. The line is printed first now, then the experience: the same commands.
_XP, _LINE = (bytes.fromhex(t) for t in (
    "188703d98f003e026f140070001b",
    "674f0062920583cd00304f0062b1802501224f006292054187264e683a68ca83369dd87620cbb32edcbbba20df9900304f006281004f0062920541d37a0e"
    "9a32a0e1bf974c3b13f341b70e7d38f0ec419b4e5d991620d3d1066d9879e8cbcd074de83669cd95077d3d3420c283a68e5bf162d3bb3a00604f00629205"
    "e1d7673ca837e641c37f7cbc9703"))
SCRIPT_FIXES["portal_rune"] = (20, 0x261, _XP + _LINE, _LINE + _XP.replace(bytes.fromhex("3e026f"), bytes.fromhex("3e02f9")))
#   potion_clock_*: Xarax's potions (GPL 229, the hours left in global number 113, counted down by GPL 197 and
#   a rest's GPL 218 while number 112, the potion, is set) shared their clock with the earth temple's own count
#   (GPL 200, which sets 113 to 100 as its area starts and counts it down, back to 100 at 0) and GPL 325 to 328's
#   states (1 to 3): a potion ordered could come at once, a hundred hours late or, while the temple's count ran,
#   never. The potions' clock is number 160 (the scripts use 0-150; the Loader 160-164, 166, 167 and 186-199).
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
#   162: the scripts use 0-150, the Loader 160-164 and 198-199).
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

#   tome_*: Matthias's tome (GPL 184) goes blank after seven reads, but it counted them in number 28, which many
#   areas' scripts share and GPL 27 (at 11Bh) sets to 0 as a new area starts: out and in again, and it was full. Its
#   reads are number 187 now, its own (the scripts use 0-150; the Loader's others: areastory.LOADER_WORDS).
TOME_READS, TOME_HOUR, TOME_WAIT = 187, 186, 7 * 24
SCRIPT_FIXES["tome_266"] = (184, 0x266, bytes.fromhex("18871cd98f01"), bytes.fromhex("1887bbd98f01"))

#   mountains_map, temple_map: the Ringing Mountains and the Verini temple are one region (62) with an area map each,
#   view 0 and view 1. GPL 210 asks for the right one as the party walks between them, but the region's own script, run
#   as the party comes into it, asked for 1 in the mountains (M showed the temple, and no mark, the party being nowhere
#   on it) and for 2, which there is none of, in the temple.
SCRIPT_FIXES.update({
    "mountains_map": (("MAS ", 62), 0x34C, bytes.fromhex("228f2289278f018f00"), bytes.fromhex("228f2289278f008f00")),
    "temple_map": (("MAS ", 62), 0x36C, bytes.fromhex("228f2289278f028f00"), bytes.fromhex("228f2289278f018f00"))})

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
#   at 4EAh) the same three for one Net +1 (object 735), so she keeps the other. One is 137 to a TAKE (abelard_fruit, below).
HELMINE_NET = 735
SCRIPT_DETOURS += (scriptfixes.Repair(3, 0x4EA, bytes.fromhex("1401eb001b"),
                                      bytes.fromhex("1401eb001b" "5c0089" f"91{HELMINE_NET:04x}" "910001270f"
                                                    f"16e28c1e91{HELMINE_NET:04x}e18702" "1401eb001b"),
                                      "helmine_net"),)

#   abelard_fruit: Abelard, in the cage under the Garden (GPL 304), takes 1 of the fruit the party gives him, by his menu
#   (17CFh) or by a fruit used on him (1C18h). A TAKE counts the item's word at +02h, which is a pile's number but a magic
#   fruit's spell: 1 taken from an orange's 128 left it in the pack, its box showing the spell before Aid's (#1998, the
#   original game's fault too; ravgear.fruit_spell mends such a fruit in a saved game). So he takes as many as the fruit's
#   spell, found by its object: local number 1 holds it in the menu.
ABELARD_FRUIT = {31940: 116, 31941: 118, 31942: 124, 31950: 128, 31951: 130, 31952: 134, 31960: 147, 31961: 149, 31962: 160,
                 31970: 171, 31971: 176, 31972: 179, 31973: 184, 31980: 195, 31981: 201, 31990: 326}
_FRUIT_COUNT = 3  # (a local number the script doesn't use)


def _abelard_takes() -> Iterator[scriptfixes.Repair]:
    held = ["(", ("op", gpl.Op(0, 0x1E, [("field", 0x8027, [0])])), ")"]  # (the used item's object, as the script asks it at 1C4Ch)
    menu = bytes.fromhex("16e28c5c8f01e28c1f8201e18925270fe18202")
    used = bytes.fromhex("18e28c5c8f0189277ffe270fe1")
    for at, was, given, name in ((0x17CF, menu, [("var", 130, 1)], "abelard_fruit"), (0x1C18, used, held, "abelard_fruit_used")):
        parts = []
        for fruit, spell in ABELARD_FRUIT.items():
            parts += [gpl.encode_op((scriptfixes.TEST, [("expr", [*given, "==", ("n", fruit)])])), (scriptfixes.IF, f"not {fruit}"),
                      gpl.encode_op((0x16, [("n", spell), ("var", 2, _FRUIT_COUNT)])), ("label", f"not {fruit}"), bytes([scriptfixes.ENDIF])]
        now, relocate = scriptfixes.flow(*parts, was.replace(b"\x5c\x8f\x01", bytes([0x5C, 0x82, _FRUIT_COUNT])))
        yield scriptfixes.Repair(304, at, was, now, name, relocate)


SCRIPT_DETOURS += tuple(_abelard_takes())

#   nest_helm: the clue book has the Helm +3 (object 805) in the Clouds, but nothing in the sequel gives it: its
#   one object is in Limbo. The air drakes' nest's treasure (GPL 1 at 561h: the Lyre of the Winds dropped at
#   85,57, then the Axe +1 at 85,58) drops it beside them, at 86,58 (the user's, 2026-11-29: the sequel's items
#   only SSI's transfer or no one gave, findable; ravgear.OWN has the rest).
NEST_DROPS = (805,)  # (a tuple: an object, not one of the flags test_audit_flags counts)
_NEST_AXE_DROP = bytes.fromhex("2591027b8f018f558f3a8f068f00")
SCRIPT_DETOURS += (scriptfixes.Repair(1, 0x56F, _NEST_AXE_DROP,
                                      _NEST_AXE_DROP + bytes.fromhex(f"2591{NEST_DROPS[0]:04x}8f018f568f3a8f068f00"),
                                      "nest_helm"),)

#   thief_reads_*: the story's writing a thief may read (the user's ask, 2026-11-30; Shattered Lands' slime book
#   the same: scriptfixes), a read languages roll (scriptfixes.read_languages_test: the game's skill check, with the
#   Loader's INT adjustment), as often as the party looks:
#   - thief_reads_pay_schedule: the Templar's Pay Schedule in Kalak's old dialect (GPL 38 at 5A4h) wanted INT 17,
#     read at once. Now (the user's, 2026-11-30: the thief's skill first, the INT a roll) a thief rolls read
#     languages first; failing that, or not a thief, a d20 must come no higher than INT less PAY_INT_LESS (5% at
#     INT 17, 10% at 18, 20% at 20, 30% at 22, never below 17), each look. Read, the schedule as the game shows it
#     with nothing added (a line of the mod's on the parchment broke the page, the user's). Reading it sets nothing
#     the story reads (the pages only).
#   - thief_reads_shelf: Zydeko's shelf by Galinix's quake papers (GPL 220 at 435h): once it has spilled (flag 489)
#     its last scrolls are "in a language he doesn't understand", for everyone. A thief who reads languages reads
#     them, once a game (number SHELF_READ, which no script used): Galinix's predecessors' records of the great
#     quakes, 500 XP, and a scroll of Stone Skin (object 31333, the sequel's own, as GPL 241 gives: the earth
#     study's spell, not one of the floor's four) by GPL 27's hand-over (the pack, else the reader's feet). It
#     sets nothing the story reads; after it, the shelf says what it said before.
SHELF_READ = 163  # (the scripts use the numbers 0-150; the Loader 160-162, 164 (ravlog.CERAMICS_PAID), 198, 199)
STONE_SKIN_SCROLL = 31333
_ACTOR_NAME = ("field", 0x8025, [0x22])  # (the character acting's name, as the scripts print it)
_PAY_WAS = bytes.fromhex("18b18026011dda8f11")
PAY_INT_LESS = 16  # (the INT roll: a d20 no more than INT less this, 5% at INT 17, 30% at 22, none below 17)
_PAY_INT_ROLL = gpl.encode_op((scriptfixes.TEST, [("expr", [
    "(", "(", ("op", gpl.Op(0, 0x52, [("n", 19)])), ")", "+", ("n", 1), ")", "<=",
    "(", ("field", 0x8026, [29]), "-", ("n", PAY_INT_LESS), ")"])]))  # (GPL 69's own way: random(19) + 1, a d20)
_PAY_NOW = scriptfixes.flow(
    scriptfixes.read_languages_test(), (scriptfixes.IF, "no_thief"), scriptfixes.FALSE, ("label", "no_thief"),
    (scriptfixes.ELSE, "end"), _PAY_INT_ROLL, (scriptfixes.IF, "unread"), scriptfixes.FALSE, ("label", "unread"),
    (scriptfixes.ELSE, "int_end"), scriptfixes.TRUE, ("label", "int_end"), bytes((scriptfixes.ENDIF,)),
    ("label", "end"), bytes((scriptfixes.ENDIF,)))
_SHELF_WAS = bytes.fromhex("4f0062b180250122")
_SHELF_NOW = scriptfixes.flow(
    gpl.encode_op((scriptfixes.TEST, [("expr", [("var", 135, SHELF_READ), "==", ("n", 0)])])), (scriptfixes.IF, "end"),
    scriptfixes.read_languages_test(), (scriptfixes.IF, "end2"),
    gpl.encode_op((0x16, [("n", 1), ("var", 7, SHELF_READ)])),
    scriptfixes.say(_ACTOR_NAME, " can read some of the old tongues. The scrolls on the shelf tell of great quakes, "
                    "long before Galinix. Tremors like the ones of late came before every quake. "
                    "A spell scroll of Stone Skin lies among the others. ",
                    ("var", 134, 2), "Congratulations! ", _ACTOR_NAME, " earns 500 Exp!", ("var", 134, 2),
                    ("var", 134, 3)),
    gpl.encode_op((0x21, [scriptfixes.ACTOR, ("n", 500)])),
    gpl.encode_op((0x16, [("op", gpl.Op(0, 0x1E, [("n", -STONE_SKIN_SCROLL)])), ("var", 7, 2)])),
    gpl.encode_op((0x14, [("n", 491), ("n", 27)])),
    bytes((scriptfixes.EXIT,)), ("label", "end2"), bytes((scriptfixes.ENDIF,)), ("label", "end"),
    bytes((scriptfixes.ENDIF,)), _SHELF_WAS)
SCRIPT_DETOURS += (scriptfixes.Repair(38, 0x5A4, _PAY_WAS, _PAY_NOW[0], "thief_reads_pay_schedule", relocate=_PAY_NOW[1]),
                   scriptfixes.Repair(220, 0x435, _SHELF_WAS, _SHELF_NOW[0], "thief_reads_shelf",
                                      relocate=_SHELF_NOW[1]))

#   TEXT_FIXES: typos in the sequel's text (the sweep's word list: every string through a dictionary; the
#   dialects, the yuan-ti's hisses and the run-together words of the mind flayer's victim are meant and left),
#   each (script, the command printing it, the words, the words mended), as Shattered Lands' (scriptfixes.
#   TEXT_FIXES). A mended string a different length is the whole command again from after the script's end
#   (scriptfixes.text_repairs), a shorter one padded with spaces unless another print follows.
TEXT_FIXES = (
    (76, 0x1B1, "I fixed the broken orecar.", "I fixed the ore car."),
    (77, 0x13B7, "Normally, all you'd need to do to get to the lower level is ride the large ",
                  "Normally, you'd ride the large "),
    (77, 0x13FF, "orecar to the elevator and use it.", "ore car to the elevator and take it down."),
    (77, 0x14A5, "The main orecar is not working --", "The main ore car isn't working --"),
    (78, 0xCC7, "use the orecar or follow the small tracks -- it'll take you right there.",
                 "take the ore car or follow the small tracks. They'll lead you there."),
    (78, 0xE07, "use the large orecar.", "use the big ore car."),
    (78, 0xF4F, "use the orecar, or just follow the track", "by ore car, or just follow the track"),
    (78, 0x1BEF, "Is this where the orecar is locked?", "Is the ore car locked at this end?"),
    (78, 0x1BEF, "Do you mind if I release the orecar?", "Mind if I release the ore car here?"),
    (79, 0x81F, "You touch the eerily glowing panel, and are bathed in an emission of sickly ",
                 "You touch the glowing panel. A sickly "),
    (79, 0x868, "green light. No orecar appears from the tunnel.",
                 "green light bathes you. No ore car comes from the tunnel."),
    (79, 0x8B0, "The orecar got off track somewhere, so it's not coming. I ",
                 "The ore car ran off the track. I "),
    (79, 0x8FA, "haven't had time to find where it derailed, but if you find it, do me a favor ",
                 "haven't had time to look for it. If you find it, do me a favor "),
    (79, 0x984, "The panel glows white, and a large orecar rumbles out of the tunnel, coming to ",
                 "The panel glows white. A large ore car rumbles out and comes to "),
    (79, 0xA3C, "mine car", "ore car"),
    (79, 0xB34, "mine car", "ore car"),
    (79, 0xBA4, "You touch the eerily glowing panel, and are bathed in an emission of sickly ",
                 "You touch the glowing panel. A sickly "),
    (79, 0xBED, "red light. Other than that, nothing happens.", "red light bathes you. Nothing else happens."),
    (79, 0xCDC, "A small orecar rolls out of the tunnel, stopping before you.",
                 "A small ore car rolls out of the tunnel and stops by you."),
    (79, 0xE11, "mine car", "ore car"),
    (79, 0xE5D, "mine car", "ore car"),
    (79, 0x11B9, "an orecar as large as this one", "an ore car this large"),
    (79, 0x16A2, "The orecar begins to roll", "The ore car rolls"),
    (81, 0x5FD, "mine car", "ore car"),
    (85, 0x286, "all said how", "said how"),  # (some of the three may have died)
    (85, 0x513, "Melody said you knew about the orecar problem.", "Melody said you knew why the ore car stopped."),
    (85, 0x513, "I'll fix the orecar.", "I'll fix Behemoth."),
    (85, 0x513, "Why do you call the orecar 'Behemoth?'", "Why is the ore car called 'Behemoth'?"),
    (116, 0xC60, "If you are honorable, why do you eagerly ask after our treasure? When our ",
                  "Help us? Our village is dying, "),
    (116, 0xCA7, "village is dying before your greedy eyes?", "and you come here to boast of your honor!"),
    (50, 0x17F1, "Its a long", "It's a long"),
    (51, 0x8BC, "Its too bad", "It's too bad"),
    (75, 0xBF3, "I makin' the stew", "I'm makin' the stew"),
    (75, 0xE20, "any of my desert", "any of my dessert"),
    (77, 0xC00, "need ore, so  ", "need more, so "),
    (79, 0x190, "You turn to the fan, facing it southward.", "You turn the fan so it now faces south."),
    (82, 0x211E, "debris block", "debris blocks"),
    (120, 0x944, "You're armor's", "Your armor's"),
    (127, 0x1949, "no time to for it now", "no time for it now"),
    (134, 0xC02, "acquaintence", "acquaintance"),
    (164, 0x604, "You're prophecies", "Your prophecies"),
    (173, 0x11EA, "suppose to find", "supposed to find"),
    (174, 0xA1F, "in the mines who's digs like", "in the mines who digs just like"),
    (182, 0x1638, "Matthias is certain", "Matthias was certain"),  # (he may be dead by then)
    (182, 0x1844, "It would be disaster", "It would be a disaster"),
    (184, 0x36C, "struck by jolt", "struck by a jolt"),
    (248, 0x3C3, "Its a pleasure", "It's a pleasure"),
    (250, 0x944, "I've change my mind", "I've changed my mind"),
    (252, 0xFF7, "you're turn", "your turn"),
    (261, 0x3E8, "acquaintence", "acquaintance"),
    (69, 0x1142, "adressed", "addressed"),
    (34, 0x504, "Aliance", "Alliance"),
    (34, 0x57D, "Aliance", "Alliance"),
    (60, 0x1894, "aproached", "approached"),
    (242, 0x12EE, "aquaintance", "acquaintance"),
    (161, 0xBD4, "artristry", "artistry"),
    (65, 0x1D26, "awfull", "awful"),
    (18, 0x284, "bracelt and a fruit hidden the niche", "bracelet and a fruit hidden in the niche"),
    (136, 0x69B, "none your businees", "none of your business"),
    (128, 0xCF9, "ceremaic", "ceramic"),
    (105, 0x5B6, "chadelier", "chandelier"),
    (60, 0xAB4, "headress clorored tourquoise", "headdress colored turquoise"),
    (221, 0x1007, "comissioned", "commissioned"),
    (155, 0x11CF, "competion's", "competition's"),
    (88, 0x77, "cretures", "creatures"),
    (83, 0x5AC, "embarassing", "embarrassing"),
    (60, 0x1DE1, "encorcelled", "ensorcelled"),
    (262, 0xD59, "know whats' good", "know what's good"),
    (330, 0x1973, "endebted", "indebted"),
    (129, 0x9B7, "formidible", "formidable"),
    (128, 0x12EA, "infomation", "information"),
    (128, 0x876, "I am for bravery.", "I am for your bravery."),
    (110, 0xC0, "Youa re truly adventurous souls. Were my bretheren ",
                 "You are truly adventurous souls. Were my brethren "),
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
    # The playtests' (2026-12-27), with a third sweep: small letters after a full stop, doubled words, "a" before a
    # vowel, words written for others, and two pieces printed with no space between them. (One command can have two
    # lines. Mended words that would end mid-sentence are never the shorter, so no padding shows.)
    (2, 0xAA2, "anymore!", "anymore! "),
    (2, 0x1D5E, "where you want.", "where you want. "),
    (10, 0x1680, "you'll need the key to enter the ", "you'll first need the key to enter "),
    (16, 0x3B8, "sarcophogus", "sarcophagus"),
    (16, 0x55D, "sarcophogus", "sarcophagus"),
    (16, 0x5EE, "sarcophogus", "sarcophagus"),
    (35, 0xFCE, "Internal turmoil?", "Internal turmoil? "),
    (36, 0x63F, "the yuan-ti.", "the yuan-ti. "),
    (37, 0x13D, "Humbleton.", "Humbleton. "),
    (37, 0x831, "with us again.", "with us again. "),
    (46, 0x6B6, "Oaf! defend", "Oaf! Defend"),
    (50, 0x1D0D, "its been", "it's been"),
    (54, 0x1F0C, "its too", "it's too"),
    (60, 0x113B, "dependant", "dependent"),
    (62, 0x9, "an peoples", "and peoples"),
    (73, 0x5AA, "for me now!", "for me now! "),
    (76, 0x1784, "died trying to", "died trying to "),
    (80, 0xF1B, "think its a", "think it's a"),
    (84, 0xDD0, "Whatever is was", "Whatever it was"),
    (87, 0x192B, "Perhpass", "Perhapss"),  # (a psurlon's hiss)
    (91, 0x106C, "sill more", "still more"),
    (98, 0x300, "elixer", "elixir"),
    (98, 0xBC2, "elixer", "elixir"),
    (98, 0xE89, "elixer", "elixir"),
    (98, 0xC7F, "Gavilina", "Gavinalia"),
    (98, 0xE3C, "Gavilina", "Gavinalia"),
    (98, 0x1209, "Gavilina", "Gavinalia"),
    (103, 0x4B1, "than you", "thank you"),
    (103, 0x815, "I are alone.", "I are alone. "),
    (115, 0xD, "Veldon can help repay you, thought", "Velden can help repay you, though"),
    (115, 0x1DE, "'wee'. musclebrain", "'wee', musclebrain"),
    (115, 0xAA2, "Lately. though", "Lately, though"),
    (115, 0x1FAE, "sorceror", "sorcerer"),
    (116, 0xFFD, "sorceror", "sorcerer"),
    (116, 0x1D98, "sorceror", "sorcerer"),
    (117, 0x6A6, "our crops. beasthead", "our crops. Beasthead"),
    (117, 0x852, "sorceror", "sorcerer"),
    (117, 0x9AB, "sorceror", "sorcerer"),
    (117, 0xAAD, "sorceror", "sorcerer"),
    (118, 0xCD0, "A insect swarm infests my crops and is destroying it", "An insect swarm infests my crops and is destroying them"),
    (120, 0x14B, "airdrake", "air drake"),
    (122, 0x40B, "mislead", "misled"),
    (128, 0x8EE, "chatchka", "chatkcha"),
    (128, 0xC2C, "blackmarket", "black market"),
    (129, 0x1770, "Arlsan", "Arslan"),
    (131, 0x2FD, "a errands", "some errands"),
    (132, 0x2478, "been know ", "been known "),
    (134, 0x884, "and the that's the best price you'll", "and that is the best price you will "),
    (136, 0x8EB, "masters's last words were of", "master's last words were about"),
    (138, 0x6A8, "templars offices", "templars' offices"),
    (138, 0x1AA1, "interested any", "interested in any"),
    (150, 0x14DB, "chatchka", "chatkcha"),
    (152, 0x1ED, "chatchka", "chatkcha"),
    (154, 0x1BF, "as you you can", "as you can"),
    (158, 0x92A, "on a island", "on an island"),
    (159, 0xC38, "beg on streets", "beg on the streets"),
    (174, 0x8EB, "she found tunnels on the one of", "she has found tunnels on one of"),
    (185, 0x2D6, "begins to glows and then coalesces into a ", "begins to glow, and then it coalesces into "),
    (201, 0x7A7, "Lovus", "Lorvus"),
    (211, 0x1DB1, "rather then", "rather than"),
    (212, 0x8BB, "in the idea....", "in the idea.... "),
    (213, 0xF2C, "an edit", "an edict"),
    (225, 0x173D, "rest of us didn't ", "rest of us did not"),
    (242, 0x73A, "spectres", "Spectres"),
    (242, 0x8D1, "WITHOUT ME!", "WITHOUT ME! "),
    (243, 0x983, "on a erdlu", "on an erdlu"),
    (246, 0x8C7, "conche", "conch"),
    (246, 0xA01, "conche", "conch"),
    (250, 0x1B7, "Who is Korriss", "Who is Koriss"),
    (250, 0x1B7, "horde of treasure", "hoard of treasure"),
    (250, 0x3EA, "Korriss", "Koriss"),
    (251, 0x2A0, "goin to have", "goin' to have"),
    (252, 0xF46, "Hey! wait", "Hey! Wait"),
    (254, 0x140D, "we'll attack.", "we'll attack. "),
    (257, 0x40B, "or something.", "or something. "),
    (261, 0xA1F, "more then", "more than"),
    (261, 0xCCA, "Ok, i'm", "Ok, I'm"),
    (261, 0xDDD, "made now such deal! they", "made no such deal! They"),
    (262, 0xF13, "to you ?", "to you?"),
    (297, 0xD20, "at this this moment", "at this moment"),
    (297, 0x19B7, "unnoticed passed the guards and into", "unnoticed past the guards and on into"),
    (308, 0xB18, "To get in. maybe", "To get in, maybe"),
    (309, 0xAB8, "so tired. so tired", "so tired. So tired"),
    (324, 0x5B5, "free me!", "Free me!"),
    (328, 0x196A, "lyin' to", "lyin' to "),
    (330, 0x11E8, "aren't I? they're", "aren't I? They're"),
    (330, 0x17A2, "What what it that we all heard, then? Are you sure you didn't",
     "What was it that we all heard, then? Are you sure you did not"),
    # Another pass through the talks. In 238 and 309 the preceding print ends with a space.
    (71, 0x451, "Usually its better", "Usually it's better"),
    (76, 0x1CE6, "so its either", "so it's either"),
    (78, 0x1A26, "I glad I could", "I'm glad I could"),
    (80, 0x696, "about a hour", "about an hour"),
    (98, 0x754, "Elixer", "Elixir"),
    (98, 0x887, "Elixer off the right", "Elixir off the right"),
    (98, 0x887, "Elixer off the left", "Elixir off the left"),
    (98, 0x1034, "Elixer", "Elixir"),
    (98, 0x1176, "Elixer", "Elixir"),
    (98, 0x13E7, "Elixer", "Elixir"),
    (98, 0x16F9, "Elixer", "Elixir"),
    (122, 0x349, "reparte'.", "repartee."),
    # Aravinda supplies the Y or y in the preceding branch.
    (127, 0x1EFC, "remind of the great", "remind me of the great"),
    (127, 0x1FC2, "compared to destruction", "compared to the destruction"),
    (127, 0x25FB, "Its life's force", "Its life force"),
    (136, 0xC3D, "My  master", "My master"),
    (216, 0x1C47, "and it's lessons", "and its lessons"),
    (224, 0x1075, "fulfill it's wishes", "fulfill its wishes"),
    (238, 0x1FE, " friendly and they're", "friendly and they're"),
    (243, 0x1349, "volunteeer", "volunteer"),
    (247, 0x1443, "Mirric", "Miric"),  # object 50 and GPL 257
    (248, 0x19A7, "Lets get back", "Let's get back"),
    (257, 0xAEB, "never faters", "never falters"),
    (299, 0x34C, "Another  man", "Another man"),
    (309, 0x57F, " Draxans, or whatever", "Draxans, or whatever"),
    # (not a typo: the Sorrows' chests open only for a character of strength 15 or more, GPL 325 at 6B7h, and the
    # lid "remains firmly shut" with no word of why, so a thief who has just disarmed one finds it won't open;
    # the sequel's other tests of strength say so: "isn't quite strong enough", GPL 313)
    (325, 0x6C3, "The lid remains firmly shut.", "The lid remains firmly shut -- it would take someone stronger to lift it."),
)

#   Game-clock timers (the user's, 2026-11-30: the sequel's time kept as Shattered Lands keeps it). The two
#   games' clock is one code (a game second every 64 ticks of the 96-a-second timer while the walk pointer is up
#   with no fight or menu, 60 a fight round, a rest's 8 hours), and every timer of Shattered Lands' scripts reads
#   it (variable 89h 29h, seconds). Three of the sequel's counted runs of a no-orders handler (6Fh) instead, a
#   count DOSBox's speed changed and that idling spent: the volcano's countdown (GPL 200 at F5Fh: long number 12
#   up by one a run, against long number 13), its escape countdown (the same numbers, GPL 188) and the earth
#   temple's hours and days (GPL 197: 60 runs a "minute", 60 of those an hour, 24 hours a day), which move the
#   verini and count the crafts down. Now:
#   - the volcano: number 12 gains the game seconds since its last run (long number 18, a long no script uses:
#     the sequel's scripts use 1-15 of the save's 20), a jump of 2 hours or more, or back, counting nothing (a
#     load, a rest: the temple's fire ring's own "Do you really want to rest?" still ends the countdown);
#   - its limits in game seconds, more than SSI's (the user's choice): 4 h, 3 h, 2 h 30 and 2 h by difficulty
#     (were 55,000 to 20,000 runs), the escape 90, 75, 60 and 45 minutes (were 15,000 to 5,000), the core's
#     other start (GPL 200 at D57h) an hour (14,000), and back in the temple after the core 30 minutes left
#     (the temple's master script, 800 before); the red flash at each quarter is the game's, on the same numbers;
#   - the time bonus at the core's end (GPL 199 at 7BEh) 4 XP a game second left of both countdowns (it was 1 a
#     run, and showed the escape's alone);
#   - an hour of the temple's is an hour of the game clock (long number 19 the hours counted, one a run, so
#     the 8 of a rest or the hours spent away, up to 720, all count; a jump past that, or back, counts none), and
#     the hourly rumble is left out for the hours caught up; a rest at the temple's ring no longer takes 8 off each
#     craft itself (its 8 hours count on the clock);
#   - the crafts a sixth as long (were 24 hours a day of work, now 4): Zydeko's scrolls and Xarax's potions 8 to
#     36 hours, Kell's sword and Elovan's gloves 4, their words of how long matched;
#   - Romila's rescue 15 game minutes after the Lord Warrior's men fall, not 6 (GPL 162 at 633h).
CLOCK = ("var", 137, 41)
VOLCANO_SPENT, VOLCANO_LIMIT, VOLCANO_LAST, TEMPLE_HOUR = 12, 13, 18, 19  # (long numbers)
CLOCK_JUMP, HOURS_CAUGHT_UP = 7200, 720
VOLCANO_LIMITS = (4 * 3600, 3 * 3600, 9000, 2 * 3600)  # (by difficulty, the easiest first)
ESCAPE_LIMITS = (90 * 60, 75 * 60, 60 * 60, 45 * 60)
VOLCANO_OTHER_START, VOLCANO_BACK = 3600, 30 * 60
ROMILA_MINUTES, CRAFT_HOURS_A_DAY, TIME_BONUS = 15, 4, 4


def _long(n: int):
    return ("var", 138, n)


def _set_long(n: int, value) -> bytes:
    return gpl.encode_op((0x16, [value, ("var", 10, n)]))


def _code(*parts) -> Tuple[bytes, Tuple[int, ...]]:
    """Commands (bytes) with IF and ENDIF markers ("if", "endif"): the IF's address its ENDIF's, from the
    code's start, and the addresses' places (a Repair's relocate)."""
    out, ifs, places = bytearray(), [], []
    for part in parts:
        if part == "if":
            out.append(scriptfixes.IF)
            ifs.append(len(out))
            out += b"\0\0"
        elif part == "endif":
            at = ifs.pop()
            out[at:at + 2] = len(out).to_bytes(2, "big")
            places.append(at)
            out.append(scriptfixes.ENDIF)
        else:
            out += part
    return bytes(out), tuple(sorted(places))


def _test(*expr) -> bytes:
    return gpl.encode_op((scriptfixes.TEST, [("expr", list(expr))]))


# Both the end of combat and El's death call 245:6C2. Keep the original distance checks, and go back to the
# caller when it has paid: El's death still has its own words to say after the call (246:754h).
# Flag 138 belongs to the hostages, who can be rescued separately. Use a spare global instead.
TEMPLE_PAID = 167
_FIRST_DISTANCE = bytes.fromhex("18e28c8089279101b1e1d90384")
_TEMPLE_CHECK, _TEMPLE_PLACES = _code(
    _test(("var", 135, TEMPLE_PAID), "==", ("n", 1)), "if", bytes([scriptfixes.RETURN]), "endif", _FIRST_DISTANCE)
_MARK_PAID = gpl.encode_op((22, [("n", 1), ("var", 7, TEMPLE_PAID)]))
SCRIPT_DETOURS += (
    scriptfixes.Repair(245, 0x6C2, _FIRST_DISTANCE, _TEMPLE_CHECK, "temple_paid", _TEMPLE_PLACES),
    scriptfixes.Repair(245, 0x758, bytes.fromhex("4f00628602"), _YUAN_TI + _MARK_PAID, "yuan_ti_xp", _LOOP))

# El's temple has ten yuan-ti guards of one kind (467), and GPL 251 gives each a sight order (245:322h, 8 squares).
# Every one who sees the party shouted "Intruders!" in a window of its own, in the middle of the fight the first
# shout starts (issue 1978; the unmodified game does it too, played 2026-12-30). Now no one shouts it while a fight
# is on. All else an order does stays: the guard turns on the party, and the hostages and El are looked for.
_INTRUDERS = bytes.fromhex("54009f" "4f0073920593bba72eb932f2e68418" "4f00738602" "4f00738603")
_ONE_ALARM, _ONE_ALARM_PLACES = _code(_test(("var", 137, 32), "==", ("n", 0)), "if", _INTRUDERS, "endif")
SCRIPT_DETOURS += (scriptfixes.Repair(245, 0x4C8, _INTRUDERS, _ONE_ALARM, "one_alarm", _ONE_ALARM_PLACES),)


# Stage 4's menu used to promise the treasury on every exit. Only the note
# advances the Sultan to stage 5. Leave the earlier allowance and later visits alone.
_TREASURY = bytes.fromhex("1404460046")
_THANKS, _THANKS_PLACES = _code(_test(("var", 135, 46), "==", ("n", 5)), "if", _TREASURY, "endif")
SCRIPT_DETOURS += (scriptfixes.Repair(70, 286, _TREASURY, _THANKS, "sultan_treasury", _THANKS_PLACES),)


def _hide_sales():
    # Recount on return even after a refusal. L17 belongs to the whole talk,
    # so it can also describe a previous sale of the other kind.
    def count(item):
        return ("op", gpl.Op(0, 51, [("n", 32766), 16, 18, [(0, 4, item), (1, 2, None)]]))

    # (The old test's ENDIF goes with it: one with no IF drops the talk's nesting below 0, and the game
    # ends the script. Played 2026-12-27: the talk closed after every offer.)
    for at, item, slot, was in ((4247, -3019, 3, "188e113e10a2168f00820367"),
                                (4332, -3335, 4, "188e113e10f7168f00820467")):
        now = gpl.encode_op((22, [count(("n", item)), ("var", 2, slot)]))
        yield scriptfixes.Repair(150, at, bytes.fromhex(was), now, f"hide_count_{slot}")

    # TAKE removes a batch. Use the difference in party counts, even for a
    # partial transfer. Keep the first deal's full price for two or more.
    take = bytes.fromhex("5c7fffe28c1f820ae17ffe270f")
    held = count(("op", gpl.Op(0, 31, [("var", 130, 10)])))
    sold = ("var", 130, 9)
    for at in (4693, 5093):
        price = []
        if at == 4693:  # The repeat path already multiplies after TAKE.
            price = [gpl.encode_op((22, [("n", 0), ("var", 5, 0)])),
                     _test(sold, ">", ("n", 1)), "if",
                     gpl.encode_op((22, [("expr", [("n", 1000), "*", sold]), ("var", 5, 0)])), "endif"]
        now, places = _code(
            gpl.encode_op((22, [held, ("var", 2, 9)])), take,
            gpl.encode_op((22, [("expr", [sold, "-", "(", held, ")"]), ("var", 2, 9)])),
            _test(sold, "<=", ("n", 0)), "if", b"\x15", "endif", *price)
        yield scriptfixes.Repair(150, at, take, now, f"hide_payment_{at}", places)

    # The first deal's gift (27 from 491) and its award (27 from 112) are another script's. Coming back from one
    # clears every local (F6ADh), but these calls stand between 34 (29) and 34 (30), which keep them: played
    # without this, he pays and notes the deal. A guard only: it notes the deal and pays first, then gives the gift,
    # and sets again what the rest of the talk reads (number 86's 128 a fire drake's hide, 512 an air drake's).
    number, both = ("var", 135, 86), ("n", 640)
    gift = bytes.fromhex("228f1d89288f008f00 1401eb001b 228f1e89288f008f00")
    paid = b"\x13" + (7429).to_bytes(2, "big")
    yield scriptfixes.Repair(150, 4711, gift + paid, b"".join((
        gpl.encode_op((22, [("expr", [number, "|", ("var", 130, 11)]), ("var", 7, 86)])), paid, gift,
        gpl.encode_op((22, [("expr", ["(", "(", number, "&", both, ")", "==", both, ")", "*", ("n", 128)]),
                            ("var", 2, 12)])),
        gpl.encode_op((22, [count(("n", -3019)), ("var", 2, 3)])),
        gpl.encode_op((22, [count(("n", -3335)), ("var", 2, 4)])),
        scriptfixes._flag(4), scriptfixes._flag(10))), "hide_deal_kept")


SCRIPT_DETOURS += tuple(_hide_sales())

# An ELSE goes by the low byte alone of its IF's test (DA78h; Shattered Lands' the same), so after "number 86 &
# 512", an air drake's hide paid for before, both halves ran: he bought the new hides, or was told no, and made his
# first deal again, gem, 30,000 XP and all. The one such test in either game's scripts (tests/test_quest_repairs.py).
_AIR_PAID = "(", ("var", 135, 86), "&", ("n", 512), ")"
SCRIPT_DETOURS += (scriptfixes.Repair(150, 4275, _test(*_AIR_PAID), _test(*_AIR_PAID, "!=", ("n", 0)), "notaku_second_air_hide"),)

# Generoe's treasure paid its 5,000 XP at every dig: flag 598 is set there and never read. The words for a second
# dig are Shattered Lands' own (GPL 89).
_DIG = bytes.fromhex("2a") + gpl.encode_op((scriptfixes.PRINT, [("n", 98), ("field", 32805, [34])]))
_DUG, _DUG_PLACES = scriptfixes.flow(
    _test(("var", 141, 598)), (scriptfixes.IF, "first"), b"\x2a", scriptfixes.say(
        "You dig and dig, but find nothing. ", ("var", 134, 2), ("var", 134, 3)),
    bytes((scriptfixes.ENDIF,)), (scriptfixes.JUMP, 323), ("label", "first"), bytes((scriptfixes.ENDIF,)), _DIG)
SCRIPT_DETOURS += (scriptfixes.Repair(264, 197, _DIG, _DUG, "generoe_dug_once", _DUG_PLACES),)

# Alhena's challenge at the jann oasis (GPL 54), one against the party in the combat circle, makes her a foe (side 7).
# Her own guards stay on side 4, whose foes are 2, 7 and 8 (the fight's masks, 5B649h), so they killed her for the party,
# and nobody said a word (playtest 2026-12-27, the original's own). They go to side 1, which fights nobody, as the
# duel begins: the kinds that turn on the party with her (GPL 58 at 282h) but her. Struck, they still do.
_JANN_GUARDS = (281, 472, 473, 474, 475, 235, 476, 477, 372, 373, 374, 375, 478, 468)
_DUEL = bytes.fromhex("228f12892c8f078f00")
SCRIPT_DETOURS += (scriptfixes.Repair(54, 0x7A5, _DUEL, b"".join(
    gpl.encode_op((34, [("n", 18), ("n", -kind), ("n", 1), ("n", 1)])) for kind in _JANN_GUARDS) + _DUEL,
    "alhena_guards_watch"),)

# The bands of thugs on the forest's road (GPL 42) come up to a party within 6 squares, and each new band the road's
# script makes (GPL 45 at C49h) sets that watch for all of them again: one that had its twenty, said goodbye and was
# left in peace stopped the party anew seconds later (playtest 2026-12-27). The one who has talked keeps 8 in his
# number 25 (1 to 3 his voice, 4 met), and doesn't come up again by himself. Talked to, he answers as before.
_THUG = ("var", 137, 38)
_COMES_UP, _SAID_BYE = bytes.fromhex("418926"), bytes.fromhex("4f00738602")
_LEFT_ALONE, _LEFT_ALONE_PLACES = _code(
    _test("(", ("op", gpl.Op(0, 0x22, [("n", 48), _THUG, ("n", 25), ("n", 0)])), ")", ">=", ("n", 8)), "if",
    _test(("var", 137, 32), "==", ("n", 0)), "if", bytes((scriptfixes.EXIT,)), "endif", "endif", _COMES_UP)
SCRIPT_DETOURS += (
    scriptfixes.Repair(42, 0x25, _COMES_UP, _LEFT_ALONE, "thugs_leave_alone", _LEFT_ALONE_PLACES),
    scriptfixes.Repair(42, 0x4CD, _SAID_BYE, gpl.encode_op((22, [
        ("expr", ["(", ("var", 130, 0), "|", ("n", 8), ")"]), ("var", 2, 0)])) + _SAID_BYE, "thugs_talked"))

# The miner of the Mothersmilk Mine (GPL 278) asks whoever gives a name to join the Order of the Earthbound Mother, but
# the reply with the name was only in his first talk. He sends away one who has no pick, "Come back when you have a
# good sturdy pick in your hands", and never asked again. Until somebody has joined (flag 627), each later talk has the
# reply too. "Glad to meet you" stays the first talk's (local 20 marks a later one: the script uses 0 to 16).
_WELCOME_AGAIN = bytes.fromhex("4f00629205af97663dfb72a0dfbb1e541873e1d3b9074de83a68ca826efe9a32f2e7b74ecd6826e9dd9418")
_GLAD = bytes.fromhex("4f006292058fb30e441d37a0db972f441e77f55c8018")
_GLAD_ONCE, _GLAD_PLACES = _code(_test(("var", 142, 20), "==", ("n", 0)), "if", _GLAD, "endif")
SCRIPT_DETOURS += (
    scriptfixes.Repair(278, 0x6B, _WELCOME_AGAIN, gpl.encode_op((22, [
        ("expr", [("var", 141, 627), "==", ("n", 0)]), ("var", 14, 0)])) + scriptfixes._flag(20) + _WELCOME_AGAIN,
        "order_asks_again"),
    scriptfixes.Repair(278, 0x3BD, _GLAD, _GLAD_ONCE, "order_glad_once", _GLAD_PLACES))

# Ptar's cave (GPL 39): with a thief leading, "Meggyn's steps fall silently on the gravel." and its like came up every four
# seconds of the clock, a click each, standing still or not, and took the clicks meant for the walk (playtest 2026-12-27).
# The first line, and one after half a minute away, stay (local 1); of the others one in ten is shown. The checks go on.
_STEPS = bytes.fromhex("2a18e28e01d78f01e1")
_STEPS_SELDOM, _STEPS_PLACES = _code(
    _test("(", ("var", 142, 1), "==", ("n", 0), ")", "and", "(", "(", ("op", gpl.Op(0, 0x52, [("n", 9)])), ")", "!=", ("n", 0), ")"),
    "if", b"\x15", "endif", _STEPS)
SCRIPT_DETOURS += (scriptfixes.Repair(39, 0x2A4, _STEPS, _STEPS_SELDOM, "silent_steps_seldom", _STEPS_PLACES),)

# The four murderers of the lower mines (object 264, GPL 271) flee from cave to cave, and after the last they stop at
# 7,4 in Black Furrow, "waiting to kill you": their walk's script ended there with nothing after it, so they stood by
# the party until somebody struck them (playtest 2026-12-27, the original's own). Now the one whose script runs looks
# for the party's leader, and within MURDERERS_SEE squares they attack as they do when struck (GPL 272 at 1).
MURDERERS_SEE = 9
_MURDERERS_STOP = bytes.fromhex("6f00000000910108")
_MURDERERS, _MURDERERS_PLACES = _code(
    _test("(", ("op", gpl.Op(0, 0x80, [scriptfixes.ACTOR, ("var", 137, 38)])), ")", "<", ("n", MURDERERS_SEE)), "if",
    _MURDERERS_STOP, gpl.encode_op((0x14, [("n", 1), ("n", 272)])), "endif")
SCRIPT_DETOURS += (scriptfixes.Repair(271, 0x61D, _MURDERERS_STOP, _MURDERERS, "murderers_attack", _MURDERERS_PLACES),)

# Velden's watch over the armor he makes (GPL 120 at 90Dh) goes by a time that is 0 in a save without an order, so met there
# "Your armor's done." came up at once (one playtest of 2026-12-27, after an older save was loaded; three tries didn't
# bring the watch along). Without an order (flag 311) he says nothing now.
_ARMOR_WATCH = bytes.fromhex("16e28929d28a02e18500")
_ARMOR_ORDERED, _ARMOR_PLACES = _code(_test(("var", 141, 311), "==", ("n", 0)), "if", bytes((scriptfixes.EXIT,)), "endif",
                                      _ARMOR_WATCH)
SCRIPT_DETOURS += (scriptfixes.Repair(120, 0x90D, _ARMOR_WATCH, _ARMOR_ORDERED, "armor_only_ordered", _ARMOR_PLACES),)

# Things handed over that were laid on the floor without a word (playtest 2026-12-27). Acar's note for Boric went to a
# square of his office, and to the leader (GPL 27 at 491, the ground if the pack is full) only if it couldn't lie there:
# the leader gets it now. The Cup of Life taken from its font (GPL 165) lay at the leader's feet. It goes into the pack
# now, and to the floor only if there is no room, or if the font has been drunk from: how many drinks are left (its field
# 7, CUP_FULL in a new one) can be set only on the floor.
CUP_FULL = 2
_NOTE_LAID = bytes.fromhex("18e28c25910b918f018f308f088f068f00e1d78f00")
_CUP = ("n", -30002)
_CUP_LAID = bytes.fromhex("09892518e28c259175328f01892189228f068f00e13e0566168200b280280107")
_CUP_BACK, _CUP_PLACES = scriptfixes.flow(
    _test("(", ("var", 130, 0), "!=", ("n", CUP_FULL), ")"), (scriptfixes.IF, "full"), (scriptfixes.JUMP, "laid"),
    ("label", "full"), bytes((scriptfixes.ENDIF,)),
    _test("(", ("op", gpl.Op(0, 57, [("n", 1), _CUP, scriptfixes.ACTOR, ("n", 9999)])), ")", "==", ("n", 0)),
    (scriptfixes.IF, 0x566), ("label", "laid"), _CUP_LAID)
SCRIPT_DETOURS += (
    scriptfixes.Repair(128, 0x1D87, _NOTE_LAID, _test(("n", 1), "==", ("n", 1)), "acar_hands_the_note"),
    scriptfixes.Repair(165, 0x546, _CUP_LAID, _CUP_BACK, "cup_to_the_pack", _CUP_PLACES))

# The mushroom bought in Rattlenook (GPL 286) was laid at 11,57, where the party stands to talk, among the poisonous
# ones: nobody saw it, and the walkthrough takes it for never given (playtest 2026-12-27). It goes into a pack now; with
# no room it is laid there as before. Either is read first: her face came up over it at once.
_MUSHROOM = ("n", -30029)
_LAYS = (gpl.encode_op((scriptfixes.PRINT, [("n", 98), ("str", "she lays your mushroom on the ground.")])),
         bytes.fromhex("18e28c2591754d8f018f0b8f398f068f00e1d78f00"), (scriptfixes.IF, 0x8F6),
         bytes.fromhex("2591754d8f018f0b8f3f8f068f00"), bytes((scriptfixes.ENDIF,)),
         bytes.fromhex("228f3189288f078f01"))  # (at 11,57, else at 11,63; one use in it)
_HANDED, _HANDED_PLACES = scriptfixes.flow(
    _test("(", ("op", gpl.Op(0, 57, [("n", 1), _MUSHROOM, scriptfixes.ACTOR, ("n", 9999)])), ")", "==", ("n", 0)),
    (scriptfixes.IF, "handed"), scriptfixes.say("she lays your mushroom on the ground. "), _LAYS[1],
    (scriptfixes.IF, "laid"), _LAYS[3], ("label", "laid"), *_LAYS[4:],
    ("label", "handed"), (scriptfixes.ELSE, "end"),
    scriptfixes.say("she hands you your mushroom. "),
    ("label", "end"), bytes((scriptfixes.ENDIF,)), scriptfixes.WAITS)
SCRIPT_DETOURS += (scriptfixes.Repair(286, 0x8A9, scriptfixes.flow(*_LAYS)[0], _HANDED, "mushroom_to_the_pack", _HANDED_PLACES),)

# Ptar (GPL 46), once the contest of the rocks was won, said "She's yours!" and gave the key of Magnolia's chains though
# she was free already (flag 91, GPL 47 at 280h; playtest 2026-12-27): he says "What you want now, little ones?" then,
# his words for later.
_PTAR_GIVES = bytes.fromhex("18e28d72d78f00e1")
SCRIPT_DETOURS += (
    scriptfixes.Repair(46, 0x1D50, _PTAR_GIVES,
                       _test("(", ("var", 141, 114), "+", ("var", 141, 91), ")", "==", ("n", 0)), "ptar_nothing_to_give"),)

# A shop clears the talk's box when it closes, and two talks said nothing after it: their menu stood under an empty box.
# The road's traders (GPL 43) say their own words from elsewhere in the talk; the leader of the jann (GPL 54), given
# nothing in the window for gifts (or nothing he may keep: local 43, he has said why), asks what else there is.
TRADER_ASKS, JANN_ASKS = "What else might you require?", "Is there anything else?"
_TRADE, _GIFTS = bytes.fromhex("24892715"), _test(("var", 135, 18), ">", ("var", 135, 26))
_NO_GIFT, _NO_GIFT_PLACES = _code(
    _test("(", ("var", 135, 18), "<=", ("var", 135, 26), ")", "and", "(", ("var", 142, 43), "!=", ("n", 1), ")"), "if",
    gpl.encode_op((scriptfixes.PRINT, [("n", scriptfixes.TALK), ("str", JANN_ASKS)])), "endif", _GIFTS)
SCRIPT_DETOURS += (
    scriptfixes.Repair(43, 0x647, _TRADE, _TRADE[:-1] + gpl.encode_op(
        (scriptfixes.PRINT, [("n", scriptfixes.TALK), ("str", TRADER_ASKS)])) + _TRADE[-1:], "road_trader_speaks"),
    scriptfixes.Repair(54, 0x1F6F, _GIFTS, _NO_GIFT, "jann_no_gift", _NO_GIFT_PLACES))

# Asquir pays 250 XP for each Charisma check that calms him, fifteen questions in all, and only some of them stop
# being asked: the rest paid at every visit. Each pays once now, by a bit of its own in ASQUIR_CALMED (a number no
# script uses); he is still rolled for and still answers. The check's award routine reads the question's bit.
ASQUIR_CALMED = 166
_CALM, _CALM_XP = bytes.fromhex("131bf4"), bytes.fromhex("1600fa8703")
_QUESTIONS = (1511, 1864, 2594, 2753, 3004, 3427, 3985, 4180, 4343, 4522, 5128, 5211, 5444, 5606, 6838)
_QUESTION, _CALMED = ("var", 130, 1), ("var", 135, ASQUIR_CALMED)
_AWARD, _AWARD_PLACES = _code(
    _test("(", _CALMED, "&", _QUESTION, ")", "==", ("n", 0)), "if", _CALM_XP,
    gpl.encode_op((22, [("expr", [_CALMED, "|", _QUESTION]), ("var", 7, ASQUIR_CALMED)])), "endif")
# A guard only: the award's call to 27 stands between 34 (29) and 34 (30), which keep the local flags, 33 (he is
# calm) among them. Played without it, he answers as calmed.
_CALM_PAID = bytes.fromhex("140094001b")
SCRIPT_DETOURS += tuple(
    scriptfixes.Repair(104, at, _CALM, gpl.encode_op((22, [("n", 1 << n), ("var", 2, 1)])) + _CALM,
                       f"asquir_question_{at}")
    for n, at in enumerate(_QUESTIONS)) + (
    scriptfixes.Repair(104, 7220, _CALM_XP, _AWARD, "asquir_award", _AWARD_PLACES),
    scriptfixes.Repair(104, 7328, _CALM_PAID, _CALM_PAID + scriptfixes._flag(33), "asquir_calmed"))


# The red egg in Traxiss's pit (GPL 241) was made to give one of Notaku's white eggs, and never did: the hand has it off
# the ground before its script measures how far off it lies, so the answer was always "too far away". It is in reach
# now. What put it away moves a thing on the map (5Eh) and left it in the hand, to be laid down and taken again for
# another egg. Action 15 takes it out of the hand and TAKE from the party: played, neither is enough alone.
_EGG_FAR, _EGG_AWAY = bytes.fromhex("18e28c8089268927e1d98f05"), bytes.fromhex("5e892700ff8f148f148f00")
SCRIPT_DETOURS += (
    scriptfixes.Repair(241, 875, _EGG_FAR, _test(("n", 0), "+", ("n", 0), "+", ("n", 0), ">", ("n", 5)),
                       "red_egg_in_reach"),
    scriptfixes.Repair(241, 1034, _EGG_AWAY, b"".join((
        gpl.encode_op((34, [("n", 15), ("var", 137, 39), ("n", 0), ("n", 0)])),
        gpl.encode_op((92, [("expr", ["(", ("n", 1), ")"]), ("n", -1703), ("n", 32766), ("n", 9999)])))),
        "red_egg_taken"))


# The story's words under the face of whoever spoke last (seen 2026-12-28): the narrator's gear (2Ah) comes first now, at the
# dark hole under Tyr, and as Arslan reads the note or hears the party's tale, with his face (132) back for what he says.
_ARSLAN, _PAGE_ENDS = bytes.fromhex("540084"), bytes.fromhex("4f00738602")
SCRIPT_DETOURS += (
    scriptfixes.Repair(326, 0x2B6, bytes.fromhex("4f0062b180250122"), bytes.fromhex("2a" "4f0062b180250122"),
                       "dark_hole_narrated"),
    scriptfixes.Repair(131, 0xE8E, _ARSLAN, b"\x2a", "arslan_reads_narrated"),
    scriptfixes.Repair(131, 0xF12, bytes.fromhex("3e0f39"), bytes.fromhex("3e0f39" "2a"), "arslan_listens_narrated"),
    scriptfixes.Repair(131, 0x1402, _PAGE_ENDS, _PAGE_ENDS + _ARSLAN, "arslan_speaks_again"))  # (both go on there)

_SINCE = ["(", CLOCK, "-", _long(VOLCANO_LAST), ")"]
_VOLCANO_NOW, _VOLCANO_PLACES = _code(
    _test("(", *_SINCE, ">", ("n", 0), ")", "and", "(", *_SINCE, "<", ("n", CLOCK_JUMP), ")"), "if",
    _set_long(VOLCANO_SPENT, ("expr", [_long(VOLCANO_SPENT), "+", *_SINCE])), "endif",
    _set_long(VOLCANO_LAST, CLOCK))
_HOUR = ["(", CLOCK, "/", ("n", 3600), ")"]
_TEMPLE_NOW, _TEMPLE_PLACES = _code(
    _test("(", _long(TEMPLE_HOUR), "==", ("n", 0), ")", "or", "(", *_HOUR, "<", _long(TEMPLE_HOUR), ")", "or",
          "(", "(", *_HOUR, "-", _long(TEMPLE_HOUR), ")", ">", ("n", HOURS_CAUGHT_UP), ")"), "if",
    _set_long(TEMPLE_HOUR, ("expr", _HOUR)), "endif",
    _test(*_HOUR, "<=", _long(TEMPLE_HOUR)), "if", bytes((scriptfixes.EXIT,)), "endif",
    _set_long(TEMPLE_HOUR, ("expr", [_long(TEMPLE_HOUR), "+", ("n", 1)])),
    gpl.encode_op((0x16, [("n", 0), ("var", 7, 109)])))
_RUMBLE_IF = bytes.fromhex("3e007f")  # (its IF too, to the game's ENDIF: the detour's jump back keeps no test)
_RUMBLE_NOW = _test("(", ("var", 141, 333), "==", ("n", 0), ")", "and", "(", *_HOUR, "<=", _long(TEMPLE_HOUR),
                    ")") + _RUMBLE_IF
_BONUS_NOW, _ = _code(
    gpl.encode_op((0x16, [("expr", ["(", "(", _long(VOLCANO_LIMIT), "-", _long(VOLCANO_SPENT), ")", "+",
                                    _long(11), ")", "*", ("n", TIME_BONUS)]), ("var", 5, 1)])),
    gpl.encode_op((0x7E, [("var", 133, 0), ("var", 133, 1)])))
SCRIPT_DETOURS += (
    scriptfixes.Repair(200, 0xF5F, bytes.fromhex("078a0c"), _VOLCANO_NOW, "volcano_game_clock",
                       relocate=_VOLCANO_PLACES),
    scriptfixes.Repair(197, 0x35, bytes.fromhex("18876dda8f3c" "3e003f" "31" "67" "168f00876d"), _TEMPLE_NOW,
                       "temple_hours_game_clock", relocate=_TEMPLE_PLACES),
    scriptfixes.Repair(197, 0x5D, bytes.fromhex("18cd014dd78f00") + _RUMBLE_IF, _RUMBLE_NOW, "temple_rumble_caught_up"),
    scriptfixes.Repair(199, 0x7BE, bytes.fromhex("168a0dd28a0c8501" "7e8a0b8501" "7e85008a0b"), _BONUS_NOW,
                       "volcano_time_bonus"),
)

#   portal_view: the curtained cabinet in Tyr's Templar building (GPL 300 from 3C5h) moves the party through the
#   wall to the meeting room (its 5Eh at 411h) but leaves the view's limits (DS:14D7h: the east wing's, x 1632 on,
#   as the doors' GPL 21 set them, and kept per save slot in CHARSAVE.GFF's GREQ) as they were. In one play they
#   are the region's whole map by chance; after a load of a save made in the east wing (any slot but the one the
#   region was entered in) the view stays east of the room and Kalaobuta's fight never starts (the stock game's
#   bug too). Every other move of the party within a region sets them (GPL 21 at 789h); here the region's own
#   (MAS 50's sector 0 and whole map, as entering the region sets them) are set before the move.
PORTAL_VIEW_NOW = bytes.fromhex("220022892800000000" "220021892800008b0001f462" "5e7ffe892482018f068f00")
SCRIPT_DETOURS += (
    scriptfixes.Repair(300, 0x411, bytes.fromhex("5e7ffe892482018f068f00"), PORTAL_VIEW_NOW, "portal_view"),
)

#   tapestry_*: the volcano's temple left by its tapestry while the volcano erupts (flag 437, before the core is
#   sealed) sets flag 397 (GPL 218 at ABAh), and from then on the tapestry in Tyr's archives (GPL 163 at 4C3h) leads
#   to a slab in the lava, where every member loses 40 hit points each ten seconds and nothing leads out. The story
#   goes on without the volcano, but the game warned of neither step. Now each asks first: no at the temple leaves
#   the party there to seal the core, no in the archives leaves it in Tyr.
ERUPTING, TAPESTRY_ON, VOLCANO_LOST = ("var", 141, 437), ("var", 141, 479), ("var", 141, 397)
LEAVE_TEMPLE = "The volcano is erupting! If you leave now, the temple is lost. Do you really want to leave?"
ENTER_LAVA = ("Searing heat pours from the tapestry. You hear magma bubbling on the other side! Do you really want to "
              "step through?")
_CLOSE_BOX = gpl.encode_op((scriptfixes.PRINT, [("n", 98), ("var", 134, 3)]))
_SAID_NO = bytes.fromhex("18e28c38e1d78f00")  # (if the yes or no answered is a no)


def _ask_first(when: bytes, question: str, then: bytes) -> Tuple[bytes, Tuple[int, ...]]:
    """THEN, the script's own commands, but if WHEN holds only after a yes to QUESTION (asked as GPL 218 at 22Eh asks
    a party that rests in the eruption); a no ends the script."""
    end = bytes((scriptfixes.ENDIF,))
    return scriptfixes.flow(when, (scriptfixes.IF, "go"), scriptfixes.say(question), _SAID_NO, (scriptfixes.IF, "yes"),
                            _CLOSE_BOX, bytes((scriptfixes.EXIT,)), ("label", "yes"), end, _CLOSE_BOX,
                            ("label", "go"), end, then)


_LEAVES = _test("(", ERUPTING, "and", TAPESTRY_ON, ")", "==", ("n", 1))  # (GPL 129 at 32h tests flags so)
_IS_ON = bytes.fromhex("18cd01dfd78f003e0a5d")  # (the game's test that the tapestry is active, its IF too)
_STEPS_IN = bytes.fromhex("4f007386031311f3")  # (the first command after the archives' own yes)
_LEAVE_NOW, _LEAVE_PLACES = _ask_first(_LEAVES, LEAVE_TEMPLE, _IS_ON)
_LAVA_NOW, _LAVA_PLACES = _ask_first(gpl.encode_op((scriptfixes.TEST, [VOLCANO_LOST])), ENTER_LAVA, _STEPS_IN)
SCRIPT_DETOURS += (
    scriptfixes.Repair(218, 0xA22, _IS_ON, _LEAVE_NOW, "tapestry_leaves_eruption", relocate=_LEAVE_PLACES),
    scriptfixes.Repair(163, 0x4B3, _STEPS_IN, _LAVA_NOW, "tapestry_into_lava", relocate=_LAVA_PLACES),
)



#   tome_filled, tome_read (TOME_READS, above): seven days after the read that left the tome blank its pages are full
#   again (the user's, 2026-12-27: seven reads, seven days). Each read notes the game clock's hour in number 186.
_TOME_FILLED, _TOME_PLACES = _code(
    _test("(", ("var", 135, TOME_READS), ">", ("n", 6), ")", "and",
          "(", "(", *_HOUR, "-", ("var", 135, TOME_HOUR), ")", ">=", ("n", TOME_WAIT), ")"), "if",
    gpl.encode_op((0x16, [("n", 0), ("var", 7, TOME_READS)])), "endif",
    _test(("var", 135, TOME_READS), ">", ("n", 6)), bytes.fromhex("3e025b"))  # (its IF too, as _RUMBLE_IF)
SCRIPT_DETOURS += (
    scriptfixes.Repair(184, 0x1FF, bytes.fromhex("18871cd98f06" "3e025b"), _TOME_FILLED, "tome_filled",
                       relocate=_TOME_PLACES),
    scriptfixes.Repair(184, 0x2D2, bytes.fromhex("06871c"), bytes((0x06, 0x87, TOME_READS)) + gpl.encode_op(
        (0x16, [("expr", _HOUR), ("var", 7, TOME_HOUR)])), "tome_read"),
)

#   font_raise: the healing font of the Veiled Alliance (GPL 165 at 45Ch) casts Raise Dead on whoever drinks, then Heal, so
#   the living were told "Cannot raise" as they were healed (the original's; playtest 2026-12-27). Now it is cast only on
#   a dead one (status, field 22, 7). A dead elf still gets the word: no spell raises an elf.
_RAISE = bytes.fromhex("228f2e892c85028b00a9ae4b")
_FONT_NOW, _FONT_PLACES = _code(_test(("field", 0x802C, [22]), "==", ("n", 7)), "if", _RAISE, "endif")
SCRIPT_DETOURS += (scriptfixes.Repair(165, 0x45C, _RAISE, _FONT_NOW, "font_raise", relocate=_FONT_PLACES),)


# Arslan leads the party to the Veiled Alliance's bath house (GPL 147, his state in number 26) by 83,77 and 55,77 to
# 19,94, and is meant to wait five minutes there. He never did, and that walk is the way to its hidden stairs:
# - his wait's start is long number 3, which other scripts write too and nothing cleared as he set off, so an old one
#   (eight hours in play, 2026-12-29) was over at his first look. Now each leg starts it anew.
# - at every stop he went home without a word if the party was more than 15 squares behind, before that wait was looked
#   at. With animations off he is at a stop at once, so nobody could follow. Now he stands and waits the same five minutes.
_ARSLAN_CLOCK = _set_long(3, ("n", 0))
_ARSLAN_HOME = bytes.fromhex("1600ff871a")
_ARSLAN_BEHIND, _ARSLAN_PLACES = _code(
    _test("(", ("var", 135, 26), ">", ("n", 0), ")", "and", "(", ("var", 135, 26), "<", ("n", 4), ")"), "if",
    _test(_long(3), "==", ("n", 0)), "if", _set_long(3, CLOCK), "endif",
    _test(CLOCK, "<=", "(", _long(3), "+", ("n", 5 * 60), ")"), "if",
    bytes.fromhex("098926" "3c892189228926" "31"),  # (he acts, stays on his own square, and looks again)
    "endif", "endif", _ARSLAN_HOME)
SCRIPT_DETOURS += tuple(
    scriptfixes.Repair(script, at, bytes.fromhex(f"168f{state:02x}871a"), bytes.fromhex(f"168f{state:02x}871a") + _ARSLAN_CLOCK,
                       f"arslan_waits_{script}_{at:x}")
    for script, at, state in ((131, 0x1531, 1), (132, 0x366, 1), (147, 0x16, 2), (147, 0x27, 3))) + (
    scriptfixes.Repair(147, 0x112, _ARSLAN_HOME, _ARSLAN_BEHIND, "arslan_waits_behind", relocate=_ARSLAN_PLACES),)


def _number(value: int, size: int) -> str:
    """VALUE as a script's number in SIZE bytes' form: 2 (a word under 8000h) or 5 (8Bh and a dword)."""
    return f"{value:04x}" if size == 2 else f"8b{value:08x}"


_LIMITS = [(200, at, f"16{old}8500", f"16{_number(new, len(old) // 2)}8500")
           for at, old, new in zip((0xCE6, 0xCF3, 0xD00, 0xD0A), ("8b0000d6d8", "8b0000a410", "7530", "4e20"),
                                   VOLCANO_LIMITS)]
_LIMITS += [(188, at, f"16{old}8209", f"16{new:04x}8209")
            for at, old, new in zip((0x935, 0x93F, 0x949, 0x951), ("3a98", "1f40", "1770", "1388"), ESCAPE_LIMITS)]
_LIMITS += [(200, 0xD57, "1636b08a0d", f"16{VOLCANO_OTHER_START:04x}8a0d"),
            (("MAS ", 62), 0x32F, "16e28a0dd20320e18a0c", f"16e28a0dd2{VOLCANO_BACK:04x}e18a0c"),
            (162, 0x633, "168929d1e28f06d38f3ce18a03", f"168929d1e28f{ROMILA_MINUTES:02x}d38f3ce18a03"),
            (229, 0x1364, "168201d38f188203", f"168201d38f{CRAFT_HOURS_A_DAY:02x}8203"),
            (230, 0x188, "16e28f18d38205e18772", f"16e28f{CRAFT_HOURS_A_DAY:02x}d38205e18772"),
            (230, 0x182A, "168205d38f188206", f"168205d38f{CRAFT_HOURS_A_DAY:02x}8206"),
            (218, 0x346, "7b87728f08", "7b87728f00"),
            # ... and that rest is the full eight hours: the ring's own script asked for a rest of 0, which healed but
            # left the clock where it was, so no craft and none of the verini's days moved on (playtest 2026-12-28)
            (218, 0x28A, "228f0489278f008f00", "228f0489278f088f00"),
            (218, 0x2C6, "228f0489278f008f00", "228f0489278f088f00")]
SCRIPT_FIXES.update({f"game_clock_{script if isinstance(script, int) else script[0].strip() + str(script[1])}_{at:x}":
                     (script, at, bytes.fromhex(was), bytes.fromhex(now)) for script, at, was, now in _LIMITS})
#   ... and the clocks the mod moved (potion_clock_*, craft_clock_*): their day's hours and a rest's 8 likewise,
#   and Kell's words of how far along (left under 3, 8, 14 or 23 of 24 hours) at 2, 3, 4 and 4 of 4.
_RETIMED = {(229, 0x1454): ("8f18", f"8f{CRAFT_HOURS_A_DAY:02x}"), (225, 0x7D3): ("8f18", f"8f{CRAFT_HOURS_A_DAY:02x}"),
            (221, 0x1205): ("8f18", f"8f{CRAFT_HOURS_A_DAY:02x}"),
            (218, 0x2E1): ("8f08", "8f00"), (218, 0x302): ("8f08", "8f00"), (218, 0x325): ("8f08", "8f00"),
            (225, 0x53F): ("8f03", "8f02"), (225, 0x586): ("8f08", "8f03"), (225, 0x5C0): ("8f0e", "8f04"),
            (225, 0x5FA): ("8f17", "8f04")}
for _name, (_script, _at, _was, _now) in list(SCRIPT_FIXES.items()):
    if (_script, _at) in _RETIMED:
        _old, _new = _RETIMED[_script, _at]
        if _now.hex().count(_old) != 1:
            raise RavagerError(f"{_name}: no {_old} to retime")
        SCRIPT_FIXES[_name] = (_script, _at, _was, bytes.fromhex(_now.hex().replace(_old, _new)))
# In 99 the two effects can change the last noted object. Its coordinates have
# already been saved in the local variables before either effect runs.
_MOVING_EFFECTS = bytes.fromhex("228f2f892782018f00 228f2e270f82028b00a35870")
_REMOVE_NOTED = bytes.fromhex("5e892800ff8f148f148f01")
SCRIPT_FIXES["remove_before_effects"] = (99, 0x6ED, _MOVING_EFFECTS + _REMOVE_NOTED,
                                         _REMOVE_NOTED + _MOVING_EFFECTS)

TEXT_FIXES += (
    (209, 0x12E0, " her quarters", " in her quarters"),
    (158, 0x28E, "if have a specific", "if you have a specific"),
    (150, 0x1C93, "suppose to get", "supposed to get"),
    (167, 0x148F, "west of the entry hall", "east of the entry hall"),
    (148, 0xCE5, "beneath a table in the back room", "inside the big chest"),
    (325, 0x1833, "get it over with.", "get it over with.'"),
    (96, 0x310, "Leave the underdark?", "Leave the Underdark?"),
    (33, 0xDD7, "It is magical.", "It is magical. "),
    (50, 0x17C3, "keep sharp.", "keep sharp. "),
    (248, 0x659, "only for food.", "only for food. "),
    (248, 0x2058, "I'm sorry.", "I'm sorry. "),
    (250, 0xC69, "not fawning.", "not fawning. "),
    (264, 206, "must be the Generoe's", "must be Generoe's"),
    (225, 0x603, "at least 24 hours", "at least 4 hours"),
    (225, 0x760, "in a day or so", "in a few hours"),
    (221, 0x115E, "in a day or so", "in a few hours"),
    # what the playthroughs of 2026-12-27 still met. (GPL 236 at 5A7h showed its writer's note on the trap; "Silvan" of the
    # temple, in GPL 216, 223 and 226, is a man of his own, not the healer Silvain)
    (9, 0x71E, "unmistakeable", "unmistakable"),
    (33, 0x1170, "about his area", "about this area"),
    (38, 0xFF1, "pry root the root", "pry the root"),
    (40, 0x1894, "for awhile", "for a while"),
    (48, 0x7DC, "for awhile", "for a while"),
    (55, 0xC64, "I have not time", "I have no time"),
    (69, 0x1622, "Guards, Let", "Guards, let"),
    (72, 0x332, "for awhile", "for a while"),
    (72, 0x879, "I've have the dye", "I have the dye"),
    (73, 0x321, "Tyrean", "Tyrian"),
    (73, 0x9AB, "Tyrean", "Tyrian"),
    *((script, at, "!", " experience points!")  # ("Each party member receives 50000!", as GPL 124 ends it)
      for script, at in ((5, 0x29C), (10, 0x12F2), (19, 0xD8), (20, 0x343), (162, 0x509))),
    # (the name of whoever leads stands right before these five)
    (16, 0x643, "does not find", " does not find"), (222, 0x112B, "bashes at", " bashes at"),
    (228, 0x33C, "marvels at", " marvels at"), (264, 0x4FC, "has jammed", " has jammed"),
    (75, 0x613, "is are shaken", " is shaken"),
    (35, 0x134F, "At the village", "at the village"),
    (201, 0x9B, "Tell me about something about", "Tell me something about"),
    (201, 0xCAE, "I'd like hear about", "I'd like to hear about"),
    (201, 0xECE, "young ones eyes", "young ones' eyes"),
    (242, 0x1061, "have you lead", "have you led"),
    (243, 0x151C, "affect my escape", "effect my escape"),
    (254, 0x114C, "There is wall", "There is a wall"),
    (10, 0x1D6, "You are a tougher than", "You are tougher than"),
    (18, 0xA66, "about and easily", " about and easily"),
    (76, 0x971, "useable", "usable"),
    (76, 0x16AD, "the mines comes first", "the mines come first"),
    (76, 0x1891, "your mate gave died", "your mate died"),
    (79, 0x1491, "tries to upright the car", "tries to right the car"),
    (80, 0x1278, " pick, sending", "pick, sending"),
    (86, 0x734, "useable", "usable"),
    (86, 0x1CC4, "and plunges into ", "and jams it into "),  # (what went into the miner's throat was missing)
    (87, 0xD69, " inserts in the key into", " inserts the key into"),
    (93, 0x684, "the magic in the sword refuse to", "the magic in the sword refuses to"),
    (98, 0x191, "This is a real progress. Where's my quill.", "This is real progress. Where's my quill?"),
    (98, 0x13E7, "to over-reaction", "to prevent an over-reaction"),
    (118, 0x10D6, "for awhile", "for a while"),
    (119, 0xA43, "useable", "usable"),
    (119, 0xCF6, "useable", "usable"),
    (132, 0x839, "volcanos", "volcanoes"),
    (148, 0x752, "have much need", "has much need"),
    (160, 0x156, "I should to talk", "I should talk"),
    (160, 0x7A6, "are doing what", "is doing what"),
    (161, 0x521, "appear to scholarly", "appear to be scholarly"),
    (171, 0x163, "one of the them", "one of them"),
    (181, 0x78, "she invokes", "she inspires"),
    (187, 0xD1C, "pulls it taught", "pulls it taut"),
    (187, 0x15AB, "S-sorval", "S-Sorval"),
    (187, 0x16D6, "N-nortemus", "N-Nortemus"),
    (191, 0x2, "assumably", "presumably"),
    (191, 0x3D, "ringing mountains", "Ringing Mountains"),
    (191, 0x139, "veiled alliance", "Veiled Alliance"),
    (191, 0x10AC, "cower then the water", "cower when the water"),
    (195, 0x188E, "ringing mountains", "Ringing Mountains"),
    (201, 0x1A0, "ringing mountains", "Ringing Mountains"),
    (201, 0x2E5, "volcanos", "volcanoes"),
    (206, 0x174B, "You name has", "Your name has"),
    (212, 0x119B, "volcanos", "volcanoes"),
    (218, 0x551, "there is folded", "there is a folded"),
    (229, 0x1F2E, "never know him", "never known him"),
    (232, 0x501, "ringing mountains", "Ringing Mountains"),
    (236, 0x5A7, "Runner has a chance to run away without the trap being sprung", "Runner sees a chance to slip away from the trap, and bolts!"),
    (250, 0x5ED, "would horde", "would hoard"),
    (252, 0x99E, "Jestrism", "Jestris"),
    (254, 0xD79, "or horde", "or hoard"),
    (257, 0xB5E, "KalaK", "Kalak"),
    (267, 0x3B, "Sorry to not disturb you", "Sorry to disturb you"),
    (328, 0x1318, "Make Sense! What are you taking about?!", "Make sense! What are you talking about?!"),
    (329, 0x359, "for awhile", "for a while"),
    (330, 0x889, "for awhile", "for a while"),
    (330, 0x13A5, "Again, thank you again", "Thank you again"),
    # the playtest of 2026-12-28, beyond Tyr
    (34, 0x10A4, "know about?", "know about? "),
    (34, 0x151E, "have to go to there", "have to go in there"),
    (36, 0x6F3, "concentrate out efforts", "concentrate our efforts"),
    (67, 0x2B1, "some time to that we", "some time so that we"),
    (71, 0x451, "If it damaged so", "If it's damaged so"),
    (198, 0x1852, "but out scouts", "but our scouts"),
    (198, 0x1B93, "locket his tomb", "locket in his tomb"),
    (70, 0x446, "I Akhmed Windcaller, sultan of the jann ", "I, Akhmed Windcaller, sultan of the jann, "),
    (70, 0x4A6, "say, am humbly", "am humbly"),
    (72, 0xC02, " the thread from the robe of", "the thread from the robes of"),
    (72, 0xCFD, "might have it.", "might have it. "),
    (107, 0x52C, "What do you mean,'us'?", "What do you mean, 'us'?"),
    (107, 0xC91, "The kidnapped you", "They kidnapped you"),
    (106, 0x6C9, "had too defend", "had to defend"),
    (217, 0x9A1, "That's all thank you", "That's all, thank you"),
    # (doubled spaces, the last found by a read of every line of Wake's)
    (35, 0x918, "helps me  ", "helps me "),
    (140, 0xB33, "all the  ", "all the "),
    (302, 0x1AC, "  Therefore", "Therefore"),
    (217, 0x1E1F, "can you sat that", "can you say that"),
    (252, 0x118E, "to resummon him!", "to resummon him! "),
)


def text_repairs(script: int, code: bytes) -> List[scriptfixes.Repair]:
    """TEXT_FIXES' for GPL SCRIPT (CODE, the game's) as scriptfixes.Repair's (scriptfixes.text_repairs);
    raises RavagerError for a command not as its fix expects."""
    try:
        return scriptfixes.text_repairs(TEXT_FIXES, script, code, strict=True)
    except gpl.ScriptError as e:
        raise RavagerError(f"{SCRIPT_FILE}'s script {script} is not as its text fixes expect ({e})")


def _arrive(region, at, original, actor, x, y, gate, script, name):
    """Register on each entry, create only if absent. No edits to saved maps."""
    was = bytes.fromhex(original)
    distance = ("op", gpl.Op(0, 0x80, [("var", 137, 37), ("n", -actor)]))
    spawn = gpl.encode_op((0x25, [("n", a) for a in (-actor, 1, x, y, 6, 0)]))
    # SSI encodes -455 as 91 01 C7, the writer as 90 FE 39. Keep the
    # original binding and only append a different speaker (Danya).
    binding = [("n", a) for a in (1, script, -actor)]
    extra = b"" if gpl.op_at(was, 0, b"").args == binding else gpl.encode_op((0x6E, binding))
    now, places = _code(gate, "if", _test("(", distance, ")", "==", ("n", 999)), "if",
                        spawn, "endif", "endif", was, extra)
    return scriptfixes.Repair(region, at, was, now, name, places)


FACE = 0x54  # (the command that sets the talk window's face)

# The Sultan's two tent guards (GPL 59) take their faces (155, 156) in the talk's first lines, which the talk
# they open themselves as the party comes near (their box trigger's part, 260h) never runs: they spoke with no
# face, and the Journal called them Narration. That part's own way in gives them theirs.
_THEIR_LINE = bytes.fromhex("418926168f018e00")
_GUARD_FACE, _GUARD_IF = _code(
    gpl.encode_op((FACE, [("n", 156)])), _test(("field", 32806, [0]), "==", ("n", -476)), "if",
    gpl.encode_op((FACE, [("n", 155)])), "endif", _THEIR_LINE)
SCRIPT_DETOURS += (scriptfixes.Repair(59, 0x311, _THEIR_LINE, _GUARD_FACE, "tent_guards_faces", _GUARD_IF),)


PICK_GIVEN, HIRED = 1024, 2048  # (number 136's)
BACK_ALREADY = "Back already? There's still plenty of ground to grub."


def _remember() -> Iterator[scriptfixes.Repair]:
    """People who forget what the party did or was told."""
    local = scriptfixes._flag  # (a talk's own flag set)
    # Ptar: "Who is the girl?" leads to buying her, and to her key, with her already free (his flag 1). And the offer he
    # turns down as a weakling's left the same menu up, for the same answer each time: he has said his last word, as
    # when the same offer is made in his other menu.
    yield scriptfixes.Repair(46, 0x6A7, local(8), gpl.encode_op((0x16, [
        ("expr", [("var", 142, 1), "==", ("n", 0)]), ("var", 14, 8)])), "ptar_sold_her_free")
    sold = bytes.fromhex("168f04872d")
    yield scriptfixes.Repair(46, 0x143A, sold, local(3) + sold, "ptar_repeats_himself")
    # Masina: "That's all I need about Magnolia." (flag 12) was never taken back, so that asking again gave no
    # questions; and the one about enemies (19), which has its answer, was never offered.
    yield scriptfixes.Repair(65, 0x10C9, local(14), local(14) + local(12, 0) + local(19), "masina_asked_again")
    # Kimindi: with the pick hers, money still made her ask for one, and on the next visit she dug with her hands
    # again. The talks here keep who has been met in the bits of number 136, 1 to 512; the next one is hers.
    paid, met = bytes.fromhex("217ffe1388"), ("var", 135, 136)
    yield scriptfixes.Repair(274, 0x730, paid, QUEST_SOUND + paid + local(10, 0) + gpl.encode_op((0x16, [
        ("expr", ["(", met, "|", ("n", PICK_GIVEN), ")"]), ("var", 7, 136)])), "kimindi_has_her_pick")
    asks = gpl.encode_op((0x16, [("expr", ["(", met, "&", ("n", PICK_GIVEN), ")", "==", ("n", 0)]), ("var", 14, 6)]))
    for at in (0x48B, 0x605):
        yield scriptfixes.Repair(274, at, local(6), asks, f"kimindi_hands_{at:x}")
    # The Pickmen's man in Stumbledowns took the party on, then met it as strangers and hired it again. He opens with
    # the work now, and the question that follows his offer is there at once.
    new, hired = (["(", met, "&", ("n", HIRED), ")", sign, ("n", 0)] for sign in ("==", ">"))
    ends = scriptfixes.WAITS
    yield scriptfixes.Repair(282, 0x4D3, ends, ends + gpl.encode_op((0x16, [
        ("expr", ["(", met, "|", ("n", HIRED), ")"]), ("var", 7, 136)])), "pickmen_hire")
    first = local(0)
    now, places = _code(first, _test(*hired), "if", local(8), gpl.encode_op((scriptfixes.PRINT, [
        ("n", 98), ("str", BACK_ALREADY)])), bytes((scriptfixes.ENDIF, scriptfixes.JUMP, 0, 0x9E)), "endif")  # (past his question, to its ENDIF)
    yield scriptfixes.Repair(282, 0x22, first, now, "pickmen_know_their_own", places)
    yield scriptfixes.Repair(282, 0xA4, local(2), gpl.encode_op((0x16, [("expr", new), ("var", 14, 2)])),
                             "pickmen_offer_once")


SCRIPT_DETOURS += tuple(_remember())


# The farmer sets 301 only after mentioning his wife. The shadow haunts the
# tunnels while at least one relic remains unclaimed. Keep SSI's 455 binding.
MASTER_DETOURS = (
    _arrive(65, 0x89, "6e000100769100d6", 216, 32, 35, _test(("var", 141, 301)), 118, "danya_returns"),
    _arrive(54, 0x277, "6e000100eb9101c7", 455, 35, 80,
            _test("(", ("var", 141, 522), "==", ("n", 0), ")", "or",
                  "(", ("var", 141, 523), "==", ("n", 0), ")"), 235, "el_appears"),
)


def _danya():
    from . import kalzith
    # Use the editor's dialogue writer and Helmine's giant portrait. The
    # actor being spoken to is field 27h, distinct from the active hero.
    talk = kalzith._Script()
    talk.op(0x54, ("n", 17))
    talk.say("Danya's my name. Gilad sent you, did he? I tracked a drake to the foot of the mountain.")
    talk.page()
    talk.say("Look for a low tunnel in the rock. I couldn't get my shoulders through it. You'll fit, little ones.")
    talk.page()
    talk.say("Climb the path on the far side. And keep an eye on the sky. Up there, the drakes do the hunting.")
    talk.page()
    portrait = bytes.fromhex("548f10")
    now, places = _code(_test(("field", 0x8027, [0]), "==", ("n", -216)), "if",
                        talk.bytes(), "endif", portrait)
    yield scriptfixes.Repair(118, 1, portrait, now, "danya_advice", places)
    # Gilad remembers the question about the drakes, so also offer the
    # follow-up on later visits even if that question has gone away.
    start = bytes.fromhex("168f018e08")
    flag = scriptfixes._flag
    now, places = _code(start, _test(("var", 141, 301)), "if", flag(25), "endif")
    yield scriptfixes.Repair(118, 0x1A7, start, now, "ask_about_danya", places)

    def line(text):
        return gpl.encode_op((0x4F, [("n", 115), ("str", text)]))

    away = line("She's on a long hunting trip, very far away. She won't be back for a long time. ")
    present = ("op", gpl.Op(0, 0x80, [("var", 137, 37), ("n", -216)]))
    now, places = scriptfixes.flow(
        _test("(", present, ")", "==", ("n", 999)), (scriptfixes.IF, "home"), away,
        ("label", "home"), (scriptfixes.ELSE, "end"), line("She's back from the hunt. Look for her here by the crops."),
        ("label", "end"), bytes([scriptfixes.ENDIF]))
    yield scriptfixes.Repair(118, 0xC7E, away, now, "gilad_hunting", places)


def _spirit():
    # GPL 252 marks the surrendered sword (522) and shield (523).
    # Enable the matching recorded replies in the empty IF. Never TAKE
    # or GIVE an item. The original transfers belong to GPL 236 and 252.
    flag = scriptfixes._flag
    was = bytes.fromhex("18e2cd020ad78f01e1 3e0194 3f0197 67")
    now, places = scriptfixes.flow(
        was[:9], (scriptfixes.IF, "shield"), flag(4), flag(3),
        ("label", "shield"), (scriptfixes.ELSE, "end"), flag(6), flag(5),
        ("label", "end"), bytes([scriptfixes.ENDIF]))
    yield scriptfixes.Repair(235, 0x188, was, now, "el_other_relic", places)
    # Only ask what he wants if the party carries one of the two items.
    # Use the very same slot and item filters as GPL 235 at 55Bh and 570h.
    was = flag(7)
    now, places = _code(was, flag(9),
                        bytes.fromhex("18e28c337ffe101200049102a9e1d6e28c337ffe10120004910321e1"),
                        "if", flag(1), "endif")
    yield scriptfixes.Repair(235, 0x19A, was, now, "el_relics", places)


SCRIPT_DETOURS += tuple(_danya()) + tuple(_spirit())


# GPL 246 starts Surrakina's attack at 96h (554) and sends 460 to
# (95,95), then away at GPL 245:B51. Use that exit for all three.
_HIRES = ((458, 231, 99), (459, 232, 97), (460, 233, 86))


def _desertion():
    def op(code, *args):
        return gpl.encode_op((code, [("n", a) if isinstance(a, int) else a for a in args]))

    def distance(actor):
        return ("op", gpl.Op(0, 0x80, [("var", 137, 37), ("n", -actor)]))

    # MAS 55's four hit triggers share this entry. Only the loss of
    # Surrakina during the assault can break the company. Ordinary hits,
    # including those on her hires, still run the original reaction.
    old = bytes.fromhex("18b180260100d7b180250100")
    fallen = _test("(", ("field", 32807, [0]), "==", ("n", -10), ")", "and",
                   "(", ("field", 32807, [22]), ">", ("n", 2), ")", "and", ("var", 141, 554))
    # GPL 245:6C2 rewards the party once all five enemies are gone.
    opponents = []
    for enemy in (433, 434, 467, 432, 6):
        if opponents:
            opponents.append("or")
        opponents.extend(("(", "(", distance(enemy), ")", "<", ("n", 900), ")"))
    now, reloc = _code(fallen, "if", _test(*opponents), "if",
                       op(0x14, 0xC8, 253), b"\x35", "endif", "endif", old)
    yield scriptfixes.Repair(246, 0xD8, old, now, "surrakina_falls", reloc)

    # The ordinary talk ends at C3. Move both flushes together and
    # use the second one's old entry as the hit handler's destination.
    # SSI's random speech at F0 ends in a local RETURN.
    flush = bytes.fromhex("4f00628602 4f00628603")
    yield scriptfixes.Repair(253, 0xC3, flush[:5], flush + b"\x31", "mercenary_talk_end")
    parts = []
    # RGN037 has two of each hire. Distance selects one in 40.
    # Removing that instance lets the next pass find the other.
    # CREATE in turn sets 40 to just the new runner.
    selected = ("var", 137, 40)
    for hire, runner, portrait in _HIRES * 2:
        parts.extend((
            _test("(", distance(hire), ")", "<", ("n", 900)), "if",
            _test(("field", 32808, [22]), "==", ("n", 1)), "if",
            op(0x09, selected),
            op(0x16, ("var", 137, 33), ("var", 2, 0)),
            op(0x16, ("var", 137, 34), ("var", 2, 1)),
            op(0x1D, selected), op(0x5E, selected, 255, 20, 20, 0),
            op(0x25, -runner, 1, ("var", 130, 0), ("var", 130, 1), 6, 0),
            op(0x3C, 95, 95, selected), op(0x1C, 0xB51, 245, selected, 10),
            op(0x54, portrait), op(0x13, 0xF0), flush, "endif", "endif"))
    now, reloc = _code(*parts, b"\x35")
    yield scriptfixes.Repair(253, 0xC8, flush[5:], now, "mercenaries_run", reloc)
    old = bytes.fromhex("18e2b180270100db9100e7e1d5e2b180270100dc9100e9e1")
    # Keep SSI's negative literals (91h), exchanging only the bounds.
    now = bytes.fromhex("18e2b180270100db9100e9e1d5e2b180270100dc9100e7e1")
    yield scriptfixes.Repair(253, 0x36, old, now, "mercenary_range")


def _finish_retreat(script, at, old, name, *, timer=False):
    # Timers can still be pending when the last yuan-ti dies or the
    # party leaves. Clear only runners present on this map. Don't set
    # the looting flag that SSI sets for victorious hires.
    parts = []
    if timer:
        # The six timers start together. Some never fire after combat.
        # The first one to expire ends the whole retreat. Leave SSI's
        # own timer for the original 460 alone.
        actor = ("field", 32806, [0])
        parts.extend((_test("(", actor, ">=", ("n", -233), ")", "and",
                            "(", actor, "<=", ("n", -231), ")"), "if"))
    who = ("var", 137, 40)
    for _, runner, _ in _HIRES * 2:
        distance = ("op", gpl.Op(0, 0x80, [("var", 137, 37), ("n", -runner)]))
        parts.extend((_test("(", distance, ")", "<", ("n", 900)), "if",
                      gpl.encode_op((0x1D, [who])),
                      gpl.encode_op((0x5E, [who, ("n", 255), ("n", 20), ("n", 20), ("n", 1)])),
                      "endif"))
    if timer:
        parts.extend((bytes([scriptfixes.EXIT]), "endif"))
    now, reloc = _code(*parts, old)
    return scriptfixes.Repair(script, at, old, now, name, reloc)


SCRIPT_DETOURS += tuple(_desertion()) + (
    _finish_retreat(245, 0xB51, bytes.fromhex("1d89265e892600ff8f148f148f01"),
                    "deserters_on_timer", timer=True),
    _finish_retreat(245, 0x762, bytes.fromhex("18e28c8089259101cae1da0384"), "deserters_after_victory"),)
_HIRE_TALKS = bytes.fromhex("6e000100fd9101ca6e000100fd9101cb6e000100fd9101cc")
_RUNNER_TALKS = b"".join(gpl.encode_op((0x6E, [("n", 1), ("n", 253), ("n", -runner)]))
                         for _, runner, _ in _HIRES)
_RETURN = _finish_retreat(55, 0x5B, _HIRE_TALKS, "deserters_on_return")
MASTER_DETOURS += (_RETURN._replace(now=_RETURN.now + _RUNNER_TALKS),)

# Melody (74), in Luckout after the Underdark, stops the party as it comes near ("Hold it right there!"). The region sets
# that call (405h) before it puts her there (57Fh), so it was lost, and she stood silent until spoken to
# (played 2026-12-28). It is set again once she and her four companions stand there,
# unless she has had her say (flag 126, her talk's first): they are put there anew at every arrival.
_HER_COMPANIONS = bytes.fromhex("259100898f048f2a8f3c8f068f00")
_HER_CALL, _HER_IF = _code(_HER_COMPANIONS, _test("(", ("var", 141, 605), "==", ("n", 1), ")", "and",
                                                    "(", ("var", 141, 126), "==", ("n", 0), ")"), "if",
                           gpl.encode_op((0x1B, [("n", a) for a in (1, 291, -74, 5)])), "endif")
MASTER_DETOURS += (scriptfixes.Repair(57, 0x58D, _HER_COMPANIONS, _HER_CALL, "melody_calls", _HER_IF),)


def _assault_ends():
    """The Draxans' assault on the Alliance's headquarters goes on when a fight ends (GPL 162:29D). A last
    Draxan killed with no fight on (one arrow at a wounded foe) ends none, and it stayed open for good."""
    def op(code, *args):
        return gpl.encode_op((code, [("n", a) if isinstance(a, int) else a for a in args]))

    def gone(*kinds):
        parts = []
        for kind in kinds:
            parts.extend((["and"] if parts else []) + [
                "(", "(", ("op", gpl.Op(0, 0x80, [("var", 137, 37), ("n", -kind)])), ")", ">=", ("n", 999), ")"])
        return _test(*parts)

    # What waits for a fight's end, and the Draxans of that fight: N32's stages 1, 4 and 5, and the last
    # fight's flag 19. In between, the next ones are still to come, and nothing is owed. Stage 1's are of two
    # sorts (GPL 183): 201 and 205, or, once the party has left by the stairs (N85's bit 4000h), 208, 211 and 213.
    stage = lambda n: _test(("var", 135, 32), "==", ("n", n))
    waits = ((stage(1), (201, 205, 208, 211, 213)), (stage(4), (200, 204)), (stage(5), (208, 211, 213)),
             (_test(("var", 141, 19)), (200, 204, 208, 211, 212)))
    parts = [_test("(", ("var", 137, 32), "==", ("n", 0), ")", "and", ("var", 141, 388)), "if"]
    for waiting, foes in waits:
        parts.extend((waiting, "if", gone(*foes), "if", op(0x14, 0x29D, 162), b"\x31", "endif", "endif"))
    # South of the hidden doors, with the Lord Warrior's scene played (flag 389), no more of them come: the
    # assault is over when no Draxan is left, whatever the stage.
    parts.extend((op(0x09, ("var", 137, 37)), _test(("var", 141, 389), "and", "(", ("var", 137, 34), ">", ("n", 20), ")"),
                  "if", gone(*range(200, 207)), "if", gone(*range(207, 214)), "if", op(0x14, 0x29D, 162), b"\x31",
                  "endif", "endif", "endif"))
    owed = parts + ["endif"]

    # The death handler's switch has no case for a Draxan (-213 to -200). The dying one still counts as
    # standing here, so the look round waits for the next pass: a watch for somebody within 10 squares of
    # the leader, which the leader is.
    fallen = ("field", 32806, [0])
    old = bytes.fromhex("17b180260100")
    watch = op(0x1B, 0x7FFF, 162, ("var", 137, 37), 10)
    parts = [_test("(", fallen, ">=", ("n", -213), ")", "and", "(", fallen, "<=", ("n", -200), ")", "and",
                   "(", ("var", 137, 32), "==", ("n", 0), ")", "and", ("var", 141, 388)),
             "if", watch, "endif", old, bytes((scriptfixes.JUMP,)) + (0x20E + len(old)).to_bytes(2, "big")]
    look = len(_code(*parts)[0])
    now, reloc = _code(*parts, *owed, b"\x31")
    at = now.index(watch) + 1
    now = now[:at] + look.to_bytes(2, "big") + now[at + 2:]
    reloc = tuple(sorted(reloc + (at,)))
    yield scriptfixes.Repair(162, 0x20E, old, now, "assault_last_draxan", reloc)

    # A save already left so: the stairs out of the headquarters, before their question.
    old = bytes.fromhex("2a18cd0184")
    now, reloc = _code(*owed, old)
    yield scriptfixes.Repair(163, 0x10CA, old, now, "assault_left_open", reloc)


SCRIPT_DETOURS += tuple(_assault_ends())


def _rhone_comes():
    """Rhone opens the Verini temple, and comes when the Draxans' attack on its guards is over (GPL 232 at C0Eh, run
    as a fight ends). A last Draxan killed with no fight on ended none, so Rhone never came and the temple stayed shut."""
    def op(code, *args):
        return gpl.encode_op((code, [("n", a) if isinstance(a, int) else a for a in args]))

    # The attack begun (flag 480) and not yet over (flag 513, set as Rhone is called).
    waits = [("var", 141, 480), "and", "(", ("var", 141, 513), "==", ("n", 0), ")"]
    # The area's death script. The dying one still counts as standing here, so the look round waits for the next
    # pass, as in _assault_ends: a watch for somebody within 10 squares of the leader, which the leader is.
    fallen = ("field", 32806, [0])
    old = bytes.fromhex("098925")
    now, reloc = _code(_test("(", ("var", 137, 32), "==", ("n", 0), ")", "and", *waits, "and",
                             "(", "(", fallen, "==", ("n", -207), ")", "or", "(", fallen, "==", ("n", -203), ")", ")"),
                       "if", op(0x1B, 0xC0E, 232, ("var", 137, 37), 10), "endif", old)
    yield scriptfixes.Repair(218, 0x1, old, now, "verini_last_draxan", reloc)

    # A save already left so: the squares where the Verini first came out, walked over again.
    old = bytes.fromhex("18cd01e0")
    now, reloc = _code(_test(*waits), "if", op(0x14, 0xC0E, 232), bytes((scriptfixes.EXIT,)), "endif", old)
    yield scriptfixes.Repair(232, 0xC, old, now, "verini_left_open", reloc)


SCRIPT_DETOURS += tuple(_rhone_comes())


def _last_shots():
    """Two smaller scenes with the gap of _assault_ends, a last foe killed with no fight on: what follows the Lord
    Warrior's and the Tarrasque's deaths in the Cosmos (GPL 123 at E4h, which asks for both deaths' flags), and the
    levels of the Lord Warrior's keep (GPL 5 at 1F8h: 100,000 experience for clearing one)."""
    def op(code, *args):
        return gpl.encode_op((code, [("n", a) if isinstance(a, int) else a for a in args]))

    calm = ["(", ("var", 137, 32), "==", ("n", 0), ")"]
    unset = lambda flag: ["(", ("var", 141, flag), "==", ("n", 0), ")"]
    fallen = ("field", 32806, [0])
    # The watch can end the script that sets it, so what the death script does comes before it: here the two
    # deaths' flags (317 the Tarrasque's, 318 the Lord Warrior's), which its own switch then sets again.
    parts = [_test(*calm, "and", *unset(54), "and", *unset(56)), "if"]
    for kind, flag in ((430, 317), (3, 318)):
        parts.extend((_test(fallen, "==", ("n", -kind)), "if", op(0x16, 1, ("var", 13, flag)),
                      op(0x1B, 0xE4, 123, ("var", 137, 37), 10), "endif"))
    old = bytes.fromhex("188d36d78f00")
    now, reloc = _code(*parts, "endif", old)
    yield scriptfixes.Repair(123, 0x2A9, old, now, "cosmos_last_shot", reloc)
    # In the keep the watch goes to the end of the death script's switch, after what the dead leave behind.
    old = bytes.fromhex("279101a201d2" "1301e6" "61" "31")
    done, reloc = _code(_test(*calm), "if", op(0x1B, 0x1F8, 5, ("var", 137, 37), 10), "endif")
    now = old[:4] + (9).to_bytes(2, "big") + old[6:10]  # (the case's own way to the switch's end)
    reloc = (4,) + tuple(len(now) + at for at in reloc)
    done = bytearray(done)
    for at in reloc[1:]:
        at -= len(now)
        done[at:at + 2] = (int.from_bytes(done[at:at + 2], "big") + len(now)).to_bytes(2, "big")
    yield scriptfixes.Repair(5, 0x1C9, old, now + bytes(done) + old[10:], "keep_last_shot", reloc)


SCRIPT_DETOURS += tuple(_last_shots())


def _runner_is_dead():
    """Runner's death in the halflings' cave of the snake tunnels is told by their own script (GPL 237 at 140h), which a
    death by a lasting cloud or wind never runs. The dagger in Runner's hand cast such a Whirlwind round them both
    (ravager's weapon_bonus_cast mends that; a caster's own cloud still may), and then Halla went on asking for a plan
    for ever. She and Leaftop now see for themselves, so stuck saves go on too."""
    # Runner has come and seen the party (flag 534), hasn't got away (526), isn't known to be dead (536), and is nowhere.
    seen = _test(("var", 141, 534), "and", "(", ("var", 141, 526), "==", ("n", 0), ")", "and",
                 "(", ("var", 141, 536), "==", ("n", 0), ")", "and", "(", ("var", 137, 32), "==", ("n", 0), ")", "and",
                 "(", "(", ("op", gpl.Op(0, 0x80, [("var", 137, 37), ("n", -7)])), ")", ">=", ("n", 999), ")")
    # (what the death script sets, but Runner's last words: the flag and the quest's number)
    told = gpl.encode_op((0x16, [("n", 1), ("var", 13, 536)])) + gpl.encode_op((0x16, [("n", 50), ("var", 7, 26)]))
    for script, at, old, who in ((240, 0x5E, "18cd020ed78f01", "halla"), (242, 0x4, "18cd0218d78f01", "leaftop")):
        old = bytes.fromhex(old)
        now, reloc = _code(seen, "if", told, "endif", old)
        yield scriptfixes.Repair(script, at, old, now, f"runner_dead_{who}", reloc)


SCRIPT_DETOURS += tuple(_runner_is_dead())


# Three talks of the playtest of 2026-12-28:
#   - Dmitri's (GPL 34): "done" (local flag 10), set as the questions about Dariya end, was never cleared before those about
#     the jungle, so that menu opened with no replies until the next talk;
#   - Cleave cured (GPL 31): "stand beside this" took the thing in the hand, which has no square, and Cleave stood in the
#     map's corner, out of reach: the bed they lay in (object 148) is what is meant;
#   - Xarax's potions (GPL 229): a No, or a price the party couldn't pay, was remembered for the rest of the talk (local
#     flag 17), and every later order in it was dropped without a word;
#   - the weaver Utella (GPL 72): the coins offered for her work were added to the party's purse, not taken from it;
#   - and with the dye and the thread in her hands, the talk still offered "I want the tapestry back." (local flags 15 and
#     16, the second to ask for what she needs): a Yes handed it over while she worked on, and the next talk a second one.
SCRIPT_DETOURS += (
    scriptfixes.Repair(72, 0x12F6, bytes.fromhex("0ce28703e1"), bytes.fromhex("0ce28703d38bffffffffe1"), "utella_paid"),
    scriptfixes.Repair(72, 0xEEC, bytes.fromhex("168f008e00"), bytes.fromhex("168f008e00" "168f008e0f" "168f008e10"),
                       "utella_keeps_the_tapestry"),
    scriptfixes.Repair(108, 0x1003, gpl.encode_op((0x4F, [("n", 98), ("str", "charisma, ")])),
                       gpl.encode_op((0x4F, [("n", 98), ("str", "charisma,")])), "hiuwar_charisma"),  # (two spaces)
    scriptfixes.Repair(34, 0x1125, bytes.fromhex("168f018e0f"), bytes.fromhex("168f008e0a" "168f018e0f"),
                       "dmitri_jungle_questions"),
    scriptfixes.Repair(31, 0xE84, bytes.fromhex("098927"), bytes.fromhex("09910094"), "cleave_by_the_bed"),
    # The Alliance's stairs: a click on their steps (alliance_stairs_east) asks about climbing them, and after a No the
    # party walked on over them and was asked again at every step. It steps back to the hall's floor now.
    scriptfixes.Repair(163, 0x11EC, bytes.fromhex("4f00738603"), bytes.fromhex("4f00738603") + gpl.encode_op((0x3C, [
        ("expr", ["(", ("var", 137, 33), "&", ("n", 64), ")", "+", ("n", 7)]), ("n", 45), ("var", 137, 38)])),
        "alliance_stairs_no"),
    scriptfixes.Repair(229, 0x1337, bytes.fromhex("4f00738100"), bytes.fromhex("168f008e11" "4f00738100"),
                       "xarax_order_afresh"))


NO_HINT = "gazit_no_larger_reward"  # (Acar hints at no reward: for a copy without the quest's second half)


def script_fix_names() -> List[str]:
    """Every script fix's name (SCRIPT_FIXES', SCRIPT_DETOURS' and TEXT_FIXES'), as a copy's SKIP takes them."""
    from . import elvenevenings, festivals, housegazit, tyrfeyrs
    return [tyrfeyrs.SKIP, elvenevenings.SKIP, housegazit.SKIP] + list(SCRIPT_FIXES) + [r.what for r in SCRIPT_DETOURS + MASTER_DETOURS] + [scriptfixes.text_name(t[0], t[1]) for t in TEXT_FIXES] \
        + festivals.greeting_names(True)


def script_key(chunk) -> Tuple[str, int]:
    """A SCRIPT_FIXES chunk as its GFF key: a number is a GPL script's."""
    return chunk if isinstance(chunk, tuple) else ("GPL ", chunk)


def script_fixed(data: bytes, skip=frozenset(), palette=None) -> Tuple[bytes, List[str]]:
    """GPLDATA.GFF's bytes with SCRIPT_FIXES applied (but those named in SKIP), and the names of those
    applied; anything not as a fix expects raises (a GPLDATA.GFF this module doesn't know), and so does a fix
    not as long as what it replaces (it would move the file after it: the table's slip). The talk
    portraits made Shattered Lands' size too (ravportraits, PALETTE the sequel's interface colours to make
    them smaller in) unless ravportraits.SKIP is in SKIP.

    House Gazit's second half goes in whole or not at all, and Acar's hint of its reward with it."""
    from . import housegazit
    if housegazit.SKIP not in skip:
        whole, done = _script_fixed(data, frozenset(skip) | {NO_HINT}, palette)
        if housegazit.SKIP in done:
            return whole, done + [NO_HINT]  # (nothing left for it to mend)
    return _script_fixed(data, frozenset(skip) | {housegazit.SKIP}, palette)


def _script_fixed(data: bytes, skip: frozenset, palette) -> Tuple[bytes, List[str]]:
    places = {kind: gff.index_places(data, kind) for kind in {script_key(f[0])[0] for f in SCRIPT_FIXES.values()}}
    out, done = bytearray(data), []
    for name, (chunk, offset, original, replacement) in SCRIPT_FIXES.items():
        if len(replacement) != len(original):
            raise RavagerError(f"the script fix {name} puts {len(replacement)} bytes in place of {len(original)}")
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
    masters = [r for r in MASTER_DETOURS if r.what not in skip]
    if detours or texts or masters:
        chunks = gff.read_gff(bytes(out))
        for r in masters:
            key = ("MAS ", r.script)
            code = chunks.get(key, b"")
            fixed = scriptfixes.repaired(r.script, code, [r], SEQUEL_LONGEST)
            if fixed == code:
                raise RavagerError(f"{SCRIPT_FILE}'s master {r.script} does not fit {r.what}")
            added[key] = fixed
            done.append(r.what)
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
    from . import elvenevenings, festivals, housegazit, tyrfeyrs  # (three merchants' festival greetings: festivals.GREETINGS)
    try:
        greeted = festivals.greeting_chunks(gff.read_gff(bytes(out)), added, True, longest=SEQUEL_LONGEST, skip=skip)
    except gff.GffError:
        greeted = {}
    added.update(greeted)
    done += [festivals.greeting_name(key[1]) for key in sorted(greeted)]
    if tyrfeyrs.SKIP not in skip:  # (the feyrs in Tyr's streets at night)
        try:
            feyrs = tyrfeyrs.script_chunks({**gff.read_gff(bytes(out)), **added}, skip)
        except gff.GffError:
            feyrs = {}
        if feyrs:
            added.update(feyrs)
            done.append(tyrfeyrs.SKIP)
    if elvenevenings.SKIP not in skip:  # (Shadow Square after dark)
        try:
            square = elvenevenings.script_chunks(gff.read_gff(bytes(out)), added, wake=True,
                                                 night=elvenevenings.STILL not in skip)
        except gff.GffError:
            square = {}
        if square:
            added.update(square)
            done.append(elvenevenings.SKIP)
    if housegazit.SKIP not in skip:  # (the quest's second half: Garzak, the psurlons' place, Oredon; its entries last)
        try:
            second = housegazit.script_chunks({**gff.read_gff(bytes(out)), **added}, SEQUEL_LONGEST)
        except gff.GffError:
            second = {}
        if second:
            added.update(second)
            done.append(housegazit.SKIP)
    if ravportraits.SKIP not in skip:
        try:
            faces = ravportraits.script_chunks(gff.read_gff(bytes(out)), palette)
        except gff.GffError:
            faces = {}
        if faces:
            added.update(faces)
            done.append(ravportraits.SKIP)
    return (icons.with_chunks(bytes(out), added) if added else bytes(out)), done

#   charm_drops: a charm that ends Kalaobuta's fight (Charm Person, Charm Mammal) takes her off the map, as the game
#   does with every charmed foe when its fight ends, with what she carries: the sequel's only Spellbook of Pebble to
#   Boulder (object 31033) and her Toothed Club +2 (30014). Her handler for leaving the fight (GPL 133 at 2C0h, run
#   at her death and at her charm's end alike) drops the note there unless storming the offices dropped it (flag
#   350); now, first, if she lives (her status 2 or less, as GPL 29 at 59Eh tells who is still up), each of the things below
#   she still holds is taken from her (5Ch) and left on the ground where she stood (25h), as the note is (the user's
#   choice, 2026-11-30). Killed, she keeps them for her body, as the game has it: until 2026-12-27 they came twice.
#   All of a thing is taken (32767, as the game's own scripts take a weapon): an item's word at +02h is how many only
#   for a stack, and its power for the rest, so a TAKE of 1 left her the thing with the power one before its own
#   (Stoneskin's picture on the book). The game's test of 350 and its IF come after (the jump back keeps no test),
#   the IF's ENDIF the game's own.
KALAOBUTA_DROPS = (-31033, -30014, -31411)  # (the book, the club, the mod's bracelet of Life Drain: ravgear.WHERE)
TAKE_ALL = 32767
_HER = ("var", 137, 38)  # (the one leaving: the game's command 09h at 2FAh gives her square from it)
_HER_STATUS = ("field", 0x8026, [22])
_NOTE_TEST = bytes.fromhex("18cd015ed78f00" "3e0354")  # (flag 350 clear, and its IF)
_SQUARE = (("var", 137, 33), ("var", 137, 34))
_DROPS_NOW, _DROPS_PLACES = _code(
    _test(_HER_STATUS, "<", ("n", 3)), "if",
    gpl.encode_op((0x09, [_HER])),
    *[part for item in KALAOBUTA_DROPS for part in (
        _test("(", ("op", gpl.Op(0, 0x5C, [("n", TAKE_ALL), ("n", item), _HER, ("n", 9999)])), ")", ">", ("n", 0)), "if",
        gpl.encode_op((0x25, [("n", item), ("n", 1), *_SQUARE, ("n", 6), ("n", 0)])), "endif")],
    "endif", _NOTE_TEST)
SCRIPT_DETOURS += (
    scriptfixes.Repair(133, 0x2EA, _NOTE_TEST, _DROPS_NOW, "charm_drops", relocate=_DROPS_PLACES),
)


# House Gazit's psurlons (Tyr; Acar -120, his servant Bohumir -121; Daaki's choice, 2026-12-29). SSI wrote the servant's
# call for help, the psurlons that come through Acar's tapestry and Acar's thanks, and left them out: the call (GPL 146
# at 7A0h) stands behind a test of a number set to 0 just before (249h), and nothing sets the quest's step (number 78)
# to 1. When a party Acar knows (322) comes back to Tyr from outside, once, Bohumir waits on the road from the gate it came
# by (number 22 keeps the way in until the party leaves: 32 the caravan's, 256 the mountains'; the sewers and houses have
# others, and "you have returned" would be wrong from there); saying yes sets the step, and SSI's scripts do the rest: 2 as the psurlons come (GPL 142), 3 if the
# party leaves Tyr with them alive (GPL 137).
GAZIT_STEP, GAZIT_ROADS = 78, {32: (73, 78), 256: (17, 27)}


def _op(code, *args) -> bytes:
    return gpl.encode_op((code, [("n", a) if isinstance(a, int) else a for a in args]))


def _here(who) -> list:
    """(A test's words: WHO, by object number, is alive on this map.)"""
    return ["(", ("op", gpl.Op(0, 0x80, [("var", 137, 37), ("n", who)])), ")", "<", ("n", 999)]


def _house_gazit() -> Iterator[scriptfixes.Repair]:
    yes = bytes.fromhex("168f01cd0140")  # (flag 320: the party helps)
    now, places = _code(yes, _test(("var", 135, GAZIT_STEP), "==", ("n", 0)), "if",
                        _op(0x16, 1, ("var", 7, GAZIT_STEP)), "endif")
    for script, at in ((146, 0x8FA), (146, 0xC29), (134, 0x242)):
        yield scriptfixes.Repair(script, at, yes, now, f"gazit_yes_{script}_{at:x}", places)
    # His call has no face of its own: Bohumir's is 20.
    turns = bytes.fromhex("228f3489288f088f00")
    yield scriptfixes.Repair(146, 0x7A0, turns, _op(FACE, 20) + turns, "gazit_call_face")
    # Psurlons beaten before the party leaves Tyr: Acar still has his thanks to give.
    lost = bytes.fromhex("168f03874e")
    now, places = _code(_test(*_here(-441)), "if", lost, "endif")
    yield scriptfixes.Repair(137, 0xFCD, lost, now, "gazit_thanks_kept", places)
    # Acar's thanks end by offering more for a tapestry nothing comes through, which the game has no way to do. The chest
    # stands there as he says "take this", and his thanks end with it (15h returns to the talk's start). Where the quest's
    # second half is in the copy he hints as SSI wrote it (NO_HINT left out: script_fixed).
    waits = bytes.fromhex("4f007386024f00738603")
    yield scriptfixes.Repair(128, 0x174, waits, b"\x64\x01\x7e" + bytes((scriptfixes.ENDIF,)) * 7, "gazit_chest_at_once")
    small, coins = bytes.fromhex("188200da8f03"), bytes.fromhex("098925259103888f01892189228f068f00")
    was, _ = _code(small, "if", coins, "endif")
    now, places = _code(small, "if", coins, "endif", b"\x15")
    yield scriptfixes.Repair(128, 0x1CF, was[:7] + b"\x01\xe9" + was[9:], now, NO_HINT, places)


SCRIPT_DETOURS += tuple(_house_gazit())


def _gazit_calls() -> scriptfixes.Repair:
    talk = bytes.fromhex("6e01560086910079")
    parts = [talk]
    # (353: the house's guards were called on the party)
    tests = [[("var", 141, 322)], [("var", 141, 353), "==", ("n", 0)], [("var", 141, 320), "==", ("n", 0)],
             [("var", 141, 321), "==", ("n", 0)], [("var", 135, GAZIT_STEP), "==", ("n", 0)], _here(-120), _here(-121)]
    for test in tests:
        parts += [_test(*test), "if"]
    for gate, road in GAZIT_ROADS.items():
        came = _test("(", ("var", 135, 22), "&", ("n", gate), ")", ">", ("n", 0))
        # (An errand of his left half done, number 19 its step, would walk him off again: it ends first.)
        parts += [came, "if", _op(0x62, -121), _op(0x6F, 0, 0, -121), _op(0x16, 0, ("var", 7, 19)),
                  _op(0x5E, -121, 50, *road, 0), _op(0x1B, 0x7A0, 146, -121, 3), _op(0x6E, 0x7A0, 146, -121), "endif"]
    parts += ["endif"] * len(tests)
    now, places = _code(*parts)
    return scriptfixes.Repair(50, 0x3E7, talk, now, "gazit_calls", places)


MASTER_DETOURS += (_gazit_calls(),)


def scenery(chunks):
    """Keep distinct numbers for the Verini crossing (removed by GPL 187)
    and the fallen miner (MAS 57 gives only this body GPL 273's look)."""
    from . import dataitems
    made = {}
    # The fleeing versions are peaceful, have no items and lack only a
    # picture. They must not award the original warrior's XP a second time.
    from . import game
    for hire, runner, _ in _HIRES:
        if (("OJFF", runner) in chunks or ("OJFF", hire) not in chunks
                or ("RDFF", runner) not in chunks):
            continue
        rows, end = dataitems.records(chunks["RDFF", runner])
        if [r.kind for r in rows] != [2, 3]:
            continue
        sheet = bytearray(rows[1].data)
        sheet[game.SHEET_XP_VALUE:game.SHEET_XP_VALUE + 4] = bytes(4)
        # The runtime also matches sheets by the signed ID at +0E.
        # Sharing the warrior's ID zeros his XP during a partial retreat.
        # The GOG records end at number 105 and ID -7113.
        number = 107 if runner == 233 else 106
        sheet[14:16] = (-7114 if runner != 233 else -7115).to_bytes(2, "little", signed=True)
        creature = bytearray(rows[0].data)
        creature[4:6] = number.to_bytes(2, "little")
        made["RDFF", runner] = dataitems.chunk([
            rows[0]._replace(data=bytes(creature)),
            rows[1]._replace(number=number, data=bytes(sheet))], end)
        made["OJFF", runner] = chunks["OJFF", hire]
    # Danya already has her own giant record. Use Helmine's figure.
    if ("RDFF", 216) in chunks and ("OJFF", 216) not in chunks and ("OJFF", 9) in chunks:
        made["OJFF", 216] = chunks["OJFF", 9]
    # The Shadow has no inventory. Use its own figure and body, on the
    # peaceful side used by the area editor. No XP or borrowed equipment.
    if all((k, 567) in chunks and (k, 455) not in chunks for k in ("OJFF", "RDFF")):
        from . import game, ravager
        rows, end = dataitems.records(chunks["RDFF", 567])
        if len(rows) == 2 and [r.kind for r in rows] == [2, 3]:
            person, sheet = (bytearray(r.data) for r in rows)
            person[ravager.creature_field(game.CREATURE_SIDE)] = 1
            at = ravager.creature_field(game.CREATURE_NAME)
            person[at:at+16] = b"El's spirit".ljust(16, b"\0")
            sheet[game.SHEET_XP_VALUE:game.SHEET_XP_VALUE + 4] = bytes(4)
            rows = [r._replace(data=bytes(buf)) for r, buf in zip(rows, (person, sheet))]
            made["RDFF", 455] = dataitems.renumbered(dataitems.chunk(rows, end), 455)
            made["OJFF", 455] = chunks["OJFF", 567]
    # The small ore car that comes to a switch (GPL 79, 5043) had no object. It is a thing of its own, with the picture of
    # the big car's right half (5044): shown as 5044 itself, "Stay here" sent the first 5044 it found away, the big car's.
    for obj, src in ((5001, 1334), (5890, 5891), (5043, 5044)):
        if any((kind, obj) in chunks or (kind, src) not in chunks for kind in ("OJFF", "RDFF")):
            continue
        made["OJFF", obj] = chunks["OJFF", src]
        made["RDFF", obj] = dataitems.renumbered(chunks["RDFF", src], obj)
    return made
