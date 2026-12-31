"""Hiding in shadows and moving silently to backstab (RULE_STEALTH)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, stealth
from test_dicelog import CREATURES, DS, HDR, SHEETS, STALKER, far, fight_on, set_clock


def game_sheet():
    return SHEETS
from test_now import ThiefTests

MAP = 0x60000


def rolls(*faces):
    it = iter(faces)
    return lambda: next(it)


class StealthTests(unittest.TestCase):
    def setUp(self):
        """Dag (combatant 0), a 4th level thief: hide in shadows 25, move silently 33 (AD&D's table).
        The Mountain Stalker (combatant 0x29) is on the other side, three squares away. In the
        arena unless a test says otherwise."""
        thief = ThiefTests()
        thief.setUp()
        self.log = thief.log
        self.gd = self.log.game
        self.m = self.log.guest.mem
        self.place(0, 10, 10)
        self.place(0x29, 13, 10)
        self.m[CREATURES + STALKER * game.CREATURE_SIZE + game.CREATURE_STATUS] = game.STATUS_OKAY
        struct.pack_into("<h", self.m, CREATURES + STALKER * game.CREATURE_SIZE, 30)
        self.region(0x2A)
        self.m[DS * 16 + stealth.MAP_PTR:DS * 16 + stealth.MAP_PTR + 4] = far(MAP)

    def place(self, combatant, x, y):
        struct.pack_into("<HH", self.m, DS * 16 + stealth.POSITIONS + combatant * stealth.POSITION_SIZE,
                         x * 16 + 8, y * 16 + 8)

    def region(self, number):
        struct.pack_into("<H", self.m, DS * 16 + 0x117C, number)

    def test_outdoors_halved(self):
        lines, hidden = stealth.turn(self.gd, 0, rolls(12, 33))
        self.assertTrue(hidden)
        self.assertEqual(lines[0], "Dag hides in shadows: d100 = 12, needs 12 or less (25, halved in daylight) -> hidden")
        self.assertTrue(lines[1].startswith("  Dag moves silently: d100 = 33, needs 33 or less -> unheard"))

    def test_camouflage(self):
        """Its check passed, whatever skill it hides with, and only under the open sky."""
        plain = stealth.hide_chance(self.gd, 0, 0)[0]
        self.gd.camouflaged = {0}
        need, why = stealth.hide_chance(self.gd, 0, 0)[:2]
        self.assertEqual(need, plain + 10)
        self.assertIn("+10 Camouflage", why)
        self.region(0x27)  # (a roofed map)
        self.assertNotIn("Camouflage", stealth.hide_chance(self.gd, 0, 0)[1])

    def test_not_halved_by_the_sun(self):
        """A Military Scout, and Cilla (the game's own party's elf, the Elven Shadow-walker: kits.own_race),
        hide with their whole chance in daylight (the Scout with its +10 under the open sky)."""
        from unittest import mock
        from dsloader import kits
        with mock.patch.object(self.gd, "kit_ids", lambda creature: [kits.SCOUT]):
            lines, _ = stealth.turn(self.gd, 0, rolls(16, 99))
        self.assertEqual(lines[0], "Dag hides in shadows: d100 = 16, needs 35 or less (35, not halved in "
                                   "daylight for a Military Scout) -> hidden")
        with mock.patch.object(self.gd, "own_race", lambda creature: kits.ELF):
            lines, _ = stealth.turn(self.gd, 0, rolls(16, 99))
        self.assertIn("(25, not halved in daylight for the Elven Shadow-walker) -> hidden", lines[0])
        with mock.patch.object(self.gd, "own_race", lambda creature: kits.THRI_KREEN):
            lines, _ = stealth.turn(self.gd, 0, rolls(16, 99))
        self.assertIn("halved in daylight) -> seen", lines[0])

    def test_cloak_and_boots(self):
        """Worn, a cloak adds 10 to hiding in shadows (before daylight halves it) and boots 10 to
        moving silently; carried, nothing."""
        cloak, boots = bytearray(game.ITEM_SIZE), bytearray(game.ITEM_SIZE)
        cloak[game.ITEM_SLOT], boots[game.ITEM_SLOT] = game.CLOAK_SLOT, game.FOOT
        worn = [(1, bytes(cloak), b""), (2, bytes(boots), b"")]
        self.gd._worn = lambda member: iter(worn)
        lines, hidden = stealth.turn(self.gd, 0, rolls(17, 43))
        self.assertTrue(hidden)
        self.assertEqual(lines[0], "Dag hides in shadows: d100 = 17, needs 17 or less "
                                   "(25 +10 cloak = 35, halved in daylight) -> hidden")
        self.assertTrue(lines[1].startswith("  Dag moves silently: d100 = 43, needs 43 (33 +10 boots) or less -> unheard"))
        worn[:] = []
        self.assertIn("needs 12 or less (25, halved in daylight)", stealth.turn(self.gd, 0, rolls(99))[0][0])

    def elven(self, cloak=True, boots=True):
        worn = []
        for on, type_, slot in ((cloak, game.ELVEN_CLOAK_TYPE, game.CLOAK_SLOT), (boots, game.ELVEN_BOOTS_TYPE, game.FOOT)):
            if on:
                rec = bytearray(game.ITEM_SIZE)
                rec[game.ITEM_SLOT] = slot
                struct.pack_into("<H", rec, game.ITEM_TYPE, type_)
                worn.append((len(worn), bytes(rec), b""))
        self.gd._worn = lambda member: iter(worn)

    def test_elvenkind(self):
        """The Cloak of Elvenkind: 95 to hide under the open sky (no halving), 90 under a roof; the
        Boots of Elvenkind: 95 to move silently; the switch for plain gear makes no difference."""
        self.elven()
        lines, hidden = stealth.turn(self.gd, 0, rolls(95, 95), gear=False)
        self.assertTrue(hidden)
        self.assertEqual(lines[0], "Dag hides in shadows: d100 = 95, needs 95 or less "
                                   "(Cloak of Elvenkind, under the open sky) -> hidden")
        self.assertTrue(lines[1].startswith("  Dag moves silently: d100 = 95, needs 95 (Boots of Elvenkind) or less "
                                            "-> unheard: their next attack this turn is from behind (a backstab"))
        self.region(0x29)
        self.assertIn("needs 90 or less (Cloak of Elvenkind, under a roof)", stealth.turn(self.gd, 0, rolls(99))[0][0])

    def test_elvenkind_not_a_thief(self):
        """No thief or ranger (who couldn't put them on in the game): nothing."""
        self.m[game_sheet() + game.SHEET_CLASSES + 1] = 0  # (a fighter only)
        self.elven()
        self.assertEqual(stealth.turn(self.gd, 0, rolls()), ([], False))

    def test_elvenkind_ranger(self):
        """A ranger in the cloak indoors: 90, not their halved chance."""
        self.m[game_sheet() + game.SHEET_CLASSES + 1] = 13
        self.m[game_sheet() + game.SHEET_LEVELS + 1] = 10
        self.region(0x29)
        self.elven()
        lines, hidden = stealth.turn(self.gd, 0, rolls(90, 95))
        self.assertTrue(hidden)
        self.assertIn("needs 90 or less (Cloak of Elvenkind, under a roof)", lines[0])
        self.assertTrue(lines[1].endswith("their next attack this turn is from behind"))

    def test_cloak_and_boots_switched_off(self):
        """With the Options tab's switch off, a worn cloak and boots add nothing."""
        cloak, boots = bytearray(game.ITEM_SIZE), bytearray(game.ITEM_SIZE)
        cloak[game.ITEM_SLOT], boots[game.ITEM_SLOT] = game.CLOAK_SLOT, game.FOOT
        self.gd._worn = lambda member: iter([(1, bytes(cloak), b""), (2, bytes(boots), b"")])
        lines, hidden = stealth.turn(self.gd, 0, rolls(12, 33), gear=False)
        self.assertEqual(lines[0], "Dag hides in shadows: d100 = 12, needs 12 or less (25, halved in daylight) -> hidden")
        self.assertNotIn("boots", lines[1])

    def test_seen(self):
        self.assertEqual(stealth.turn(self.gd, 0, rolls(13)),
                         (["Dag hides in shadows: d100 = 13, needs 12 or less (25, halved in daylight) -> seen"], False))

    def test_heard(self):
        lines, hidden = stealth.turn(self.gd, 0, rolls(3, 34))
        self.assertFalse(hidden)
        self.assertEqual(lines[1], "  Dag moves silently: d100 = 34, needs 33 or less -> heard")

    def test_indoors(self):
        self.region(0x27)  # (a roofed map: Dagolar's)
        lines, hidden = stealth.turn(self.gd, 0, rolls(25, 1))
        self.assertTrue(hidden)
        self.assertIn("needs 25 or less (25, out of the sun)", lines[0])

    def at_hour(self, hour):
        """The game's clock at HOUR on the first day (its 0 is 08:00: game.CLOCK_START)."""
        set_clock(self.log, ((hour - 8) % 24) * 3600)

    def test_night_not_halved(self):
        """Under the open sky at night (18:00 to 06:00) a thief hides with the whole chance; by day,
        halved (the user's ask, 2026-12-06: hiding by night and day, not outdoors and indoors)."""
        for hour, need in ((17, 12), (18, 25), (23, 25), (5, 25), (6, 12), (12, 12)):
            self.at_hour(hour)
            line = stealth.turn(self.gd, 0, rolls(99))[0][0]
            self.assertIn(f"needs {need} or less", line, hour)
        self.at_hour(22)
        self.assertIn("(25, in the dark of night)", stealth.turn(self.gd, 0, rolls(99))[0][0])

    def test_night_switch_off(self):
        """With Day and night off (stealth.CLOCK), every hour is day, as before."""
        self.at_hour(22)
        stealth.CLOCK = False
        try:
            self.assertIn("halved in daylight", stealth.turn(self.gd, 0, rolls(99))[0][0])
        finally:
            stealth.CLOCK = True

    def test_switch_reaches_the_clock_at_once(self):
        """Day and night switched on the Options tab (the viewer sets the log's night_tint) reaches the
        hiding rule's clock at once, not from the next start."""
        from dsloader import dicelog
        log = object.__new__(dicelog.DiceLog)
        try:
            log.night_tint = False
            self.assertFalse(stealth.CLOCK)
            log.night_tint = True
            self.assertTrue(stealth.CLOCK)
        finally:
            stealth.CLOCK = True

    def test_pens_open_to_the_sun(self):
        """The roofless slave pens (SUN_ONLY): halved by day, whole at night; still under a roof to the
        outdoor kits and rangers (daylight)."""
        self.region(0x29)
        self.assertFalse(stealth.daylight(self.gd, 0))
        self.at_hour(12)
        self.assertIn("needs 12 or less (25, halved in daylight)", stealth.turn(self.gd, 0, rolls(99))[0][0])
        self.at_hour(2)
        self.assertIn("needs 25 or less (25, in the dark of night)", stealth.turn(self.gd, 0, rolls(99))[0][0])

    def test_best_sneak(self):
        """Out of a fight (haysneak.py): the party's best at hiding times moving silently, by the same chances."""
        from dsloader import haysneak
        self.assertIsNone(haysneak.best_sneak(self.gd))  # (Dag at 0 hit points: no one up and about)
        struct.pack_into("<h", self.m, CREATURES, 20)
        self.assertEqual(haysneak.best_sneak(self.gd), (0, 12, "25, halved in daylight", 33, ""))
        self.at_hour(21)
        self.assertEqual(haysneak.best_sneak(self.gd)[1:3], (25, "25, in the dark of night"))
        self.m[game_sheet() + game.SHEET_CLASSES + 1] = 0  # (a fighter only)
        self.assertIsNone(haysneak.best_sneak(self.gd))

    def light(self, obj, slot, fuel=1):
        from dsloader import torchfuel
        rec = bytearray(game.ITEM_SIZE)
        struct.pack_into("<h", rec, 0, -obj)
        rec[game.ITEM_SLOT] = slot
        rec[torchfuel.CHARGES] = fuel
        self.gd._worn = lambda member: iter([(1, bytes(rec), b"")])

    def test_light_at_night(self):
        """At night a lit torch, lantern or the coin halves the bearer's hiding, under a roof too; a spent
        torch doesn't, nor anything by day (the user's pick, 2026-12-06)."""
        from dsloader import lightart, lightslot
        self.at_hour(23)
        self.light(lightart.TORCH, lightslot.SLOTS[lightart.TORCH][0])
        self.assertIn("needs 12 or less (25, in the dark of night; halved, a lit torch in the dark)",
                      stealth.turn(self.gd, 0, rolls(99))[0][0])
        self.region(0x27)
        self.assertIn("needs 12 or less (25, out of the sun; halved, a lit torch in the dark)",
                      stealth.turn(self.gd, 0, rolls(99))[0][0])
        self.light(lightart.TORCH, lightslot.SLOTS[lightart.TORCH][0], fuel=0)
        self.assertIn("needs 25 or less (25, out of the sun)", stealth.turn(self.gd, 0, rolls(99))[0][0])
        self.light(lightart.LANTERN, lightslot.SLOTS[lightart.LANTERN][0])
        self.assertIn("a lit lantern", stealth.turn(self.gd, 0, rolls(99))[0][0])
        self.light(lightart.COIN, lightslot.SLOTS[lightart.COIN][0])
        self.assertIn("a lit Eternal Light coin", stealth.turn(self.gd, 0, rolls(99))[0][0])
        self.at_hour(12)
        self.assertIn("needs 25 or less (25, out of the sun)", stealth.turn(self.gd, 0, rolls(99))[0][0])

    def test_drowsy_guard_at_night(self):
        """Out of a fight at night, Merzol at the hay is drowsy: +10 to moving silently (haysneak)."""
        from dsloader import haysneak
        struct.pack_into("<h", self.m, CREATURES, 20)
        self.at_hour(2)
        self.assertEqual(haysneak.best_sneak(self.gd)[3:], (43, " (+10, Merzol drowsy at night)"))
        self.at_hour(10)
        self.assertEqual(haysneak.best_sneak(self.gd)[3:], (33, ""))

    def test_ranger_by_the_sky_at_night(self):
        """A ranger hides by the terrain, not the light: under the open sky at night, the whole chance."""
        self.ranger()
        self.at_hour(23)
        self.assertIn("(63, a ranger under the open sky)", stealth.turn(self.gd, 0, rolls(99))[0][0])

    def test_by_the_floor(self):
        """On a map with buildings (0Bh), the tile under the thief: an indoor floor, or not."""
        self.region(0x0B)
        self.m[MAP + 10 * stealth.MAP_WIDTH + 10] = 66
        self.assertFalse(stealth.daylight(self.gd, 0))
        self.m[MAP + 10 * stealth.MAP_WIDTH + 10] = 1
        self.assertTrue(stealth.daylight(self.gd, 0))

    def test_enemy_beside(self):
        self.place(0x29, 11, 11)
        self.assertEqual(stealth.turn(self.gd, 0, rolls()),
                         (["Dag can't hide in shadows: Mountain Stalker is right beside them"], False))

    def big(self, size):
        """The Mountain Stalker's footprint byte (+3Dh: squares to each side, & 7; squares north, / 8)."""
        rec = CREATURES + STALKER * game.CREATURE_SIZE
        index = struct.unpack_from("<H", self.m, rec + game.CREATURE_SHEET_INDEX)[0]
        self.m[SHEETS + index * game.SHEET_SIZE + stealth.SHEET_FOOTPRINT] = size

    def test_big_enemy_beside(self):
        """A big creature (an otyugh) covers more than its own square: the game's distance routine
        counts every square of it, and so does the rule. Two squares east, one square to each side
        of it: its west square touches the thief's."""
        self.place(0x29, 12, 10)
        self.assertTrue(stealth.turn(self.gd, 0, rolls(1, 1))[1])
        self.big(1)
        self.assertEqual(stealth.turn(self.gd, 0, rolls())[1], False)

    def test_big_enemy_north(self):
        """Its depth reaches north of its square: two squares south of the thief, one deep."""
        self.place(0x29, 10, 12)
        self.assertTrue(stealth.turn(self.gd, 0, rolls(1, 1))[1])
        self.big(1 << 3)
        self.assertEqual(stealth.turn(self.gd, 0, rolls())[1], False)
        self.place(0x29, 10, 8)  # (north of the thief, its depth away from them)
        self.assertTrue(stealth.turn(self.gd, 0, rolls(1, 1))[1])

    def test_shadowblade_beside(self):
        """A Shadowblade (a half-elf fighter/thief's kit) hides with an enemy right beside them."""
        from dsloader import kits
        self.place(0x29, 11, 11)
        self.gd.kit_ids = lambda creature: [kits.SHADOWBLADE] if creature == 0 else []
        lines, hidden = stealth.turn(self.gd, 0, rolls(1, 1))
        self.assertTrue(hidden)
        self.assertIn("a Shadowblade, with Mountain Stalker beside them", lines[0])

    def test_fallen_enemy_beside(self):
        self.place(0x29, 11, 11)
        struct.pack_into("<h", self.m, CREATURES + STALKER * game.CREATURE_SIZE, 0)
        self.assertTrue(stealth.turn(self.gd, 0, rolls(1, 1))[1])

    def test_friend_beside(self):
        self.place(1, 10, 11)
        self.m[CREATURES + game.CREATURE_SIZE + game.CREATURE_SIDE] = self.m[CREATURES + game.CREATURE_SIDE]
        self.assertTrue(stealth.turn(self.gd, 0, rolls(1, 1))[1])

    def test_summons_beside(self):
        """Someone on no one's side (4: the sequel's summons, Mislead's double) is no enemy."""
        self.place(0x29, 11, 11)
        self.assertIsNotNone(stealth.enemy_beside(self.gd, 0))
        self.m[CREATURES + STALKER * game.CREATURE_SIZE + game.CREATURE_SIDE] = stealth.NO_FOE
        self.assertIsNone(stealth.enemy_beside(self.gd, 0))

    def ranger(self, level=10, cls=13):
        """Dag a ranger (air) instead of a thief: AD&D's 63 to hide and 78 to move silently at
        10th level (no race or DEX adjustment in these tables)."""
        self.m[game_sheet() + game.SHEET_CLASSES + 1] = cls
        self.m[game_sheet() + game.SHEET_LEVELS + 1] = level

    def test_ranger_outdoors(self):
        """Under the open sky a ranger hides with the full chance; their attack is from behind,
        no backstab."""
        self.ranger()
        lines, hidden = stealth.turn(self.gd, 0, rolls(63, 78))
        self.assertTrue(hidden)
        self.assertEqual(lines, ["Dag hides in shadows: d100 = 63, needs 63 or less (63, a ranger under the open sky) "
                                 "-> hidden",
                                 "  Dag moves silently: d100 = 78, needs 78 or less -> unheard: their next attack "
                                 "this turn is from behind"])

    def test_ranger_indoors(self):
        self.ranger(level=1)
        self.region(0x29)
        lines, hidden = stealth.turn(self.gd, 0, rolls(6))
        self.assertEqual(lines, ["Dag hides in shadows: d100 = 6, needs 5 or less (10, halved away from the wilds for a ranger) -> seen"])  # (the pens: a thief there is in the sun)
        self.assertFalse(hidden)

    def test_stalker_indoors(self):
        """A Stalker (kits.py) hides with its full chance indoors too."""
        from unittest import mock
        from dsloader import kits
        self.ranger(level=1)
        self.region(0x29)
        with mock.patch.object(self.gd, "kit_ids", lambda creature: [kits.STALKER]):
            lines, _ = stealth.turn(self.gd, 0, rolls(99))
        self.assertIn("not halved away from the wilds for a Stalker", lines[0])
        need = int(lines[0].split("needs ")[1].split(" ")[0])
        self.assertEqual(need, int(lines[0].split("(")[1].split(",")[0].split(" = ")[-1]))

    def test_ranger_effects(self):
        """Not Okay: no hiding for a ranger either."""
        self.ranger()
        self.m[CREATURES + game.CREATURE_STATUS] = 3
        self.assertEqual(self.gd.ranger_skill_now(0, stealth.HIDE), 0)

    def test_thief_and_ranger(self):
        """Thief levels too: hiding as a thief (halved outdoors, the backstab)."""
        self.m[game_sheet() + game.SHEET_CLASSES + 2] = 13
        self.m[game_sheet() + game.SHEET_LEVELS + 2] = 10
        lines, _ = stealth.turn(self.gd, 0, rolls(8, 16))
        self.assertIn("halved in daylight", lines[0])
        self.assertIn("backstab", lines[1])

    def test_dual_class_asleep(self):
        """A human who was a 4th level thief, or ranger, and is now a preserver: no hiding (nor a move from
        behind) until the preserver level passes 4th, as the old class's other abilities (issue #568)."""
        self.m[game_sheet() + game.SHEET_RACE] = game.HUMAN
        self.m[game_sheet() + game.SHEET_CLASSES] = game.PRESERVER
        for old in (game.THIEF, 13):
            self.m[game_sheet() + game.SHEET_CLASSES + 1] = old
            for level, awake in ((1, False), (4, False), (5, True)):
                self.m[game_sheet() + game.SHEET_LEVELS] = level
                lines, hidden = stealth.turn(self.gd, 0, rolls(1, 1))
                self.assertEqual(hidden, awake, (old, level))
                self.assertEqual(bool(lines), awake, (old, level))
        self.m[game_sheet() + game.SHEET_RACE] = 0  # (not human: a multiclass, both classes at once)
        self.m[game_sheet() + game.SHEET_LEVELS] = 1
        self.assertTrue(stealth.turn(self.gd, 0, rolls(1, 1))[1])

    def test_not_a_thief(self):
        self.assertEqual(stealth.turn(self.gd, 1, rolls()), ([], False))
        self.assertEqual(stealth.turn(self.gd, 0x29, rolls()), ([], False))

    def test_in_the_log(self):
        """On Dag's turn in a fight: the rolls, and DSCLOG told; the next turn ends it."""
        log = self.log
        log.rules = game.RULE_STEALTH
        log.stealth_roll = rolls(2, 5)
        set_clock(log, 600)
        log._round_time = 600
        fight_on(log)
        struct.pack_into("<h", self.m, DS * 16 + game.WHOSE_TURN, 0)
        lines = log.turn_lines()
        self.assertEqual(lines[0], "Dag's turn")
        self.assertIn("-> hidden", lines[1])
        self.assertEqual(struct.unpack_from("<H", self.m, HDR + stealth.TSR_STEALTH)[0], 1)
        from dsloader import dicelog, sounds
        self.assertEqual(struct.unpack_from("<H", self.m, HDR + dicelog.TSR_SOUND_REQ)[0], sounds.HIDE_SOUND)
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_SOUND_REQ, 0xFFFF)  # (played, as DSCLOG does)
        self.score(0, -1)  # (his turn ended: the game's END TURN)
        struct.pack_into("<h", self.m, DS * 16 + game.WHOSE_TURN, 0x29)
        self.assertEqual(log.turn_lines(), ["Mountain Stalker's turn"])
        self.assertEqual(struct.unpack_from("<H", self.m, HDR + stealth.TSR_STEALTH)[0], 0)
        self.assertEqual(struct.unpack_from("<H", self.m, HDR + dicelog.TSR_SOUND_REQ)[0], 0xFFFF)  # (no sound)

    def fight(self, *faces):
        """Dag's turn in a fight just come, his hiding and moving silently rolled with FACES: the log's lines."""
        log = self.log
        log.stealth_roll = rolls(*faces)
        set_clock(log, 600)
        log._round_time = 600
        fight_on(log)
        self.score(0, 12)
        struct.pack_into("<h", self.m, CREATURES, 20)  # (his hit points)
        return self.passes(0)

    def score(self, creature, score):
        from test_dicelog import LOAD_SEG
        at = (LOAD_SEG + game.INITIATIVE_SEG) * 16 + game.INITIATIVE_OFF + creature * 4
        struct.pack_into("<h", self.m, at, score)

    def passes(self, combatant):
        struct.pack_into("<h", self.m, DS * 16 + game.WHOSE_TURN, combatant)
        return self.log.turn_lines()

    def hidden(self):
        return struct.unpack_from("<H", self.m, HDR + stealth.TSR_STEALTH)[0]

    def test_waiting_keeps_hidden(self):
        """WAIT puts the turn off (its initiative 1 less, not -1): a hidden thief stays hidden until it comes
        round again, with no new roll and no new sound; END TURN (-1) then ends the hiding (Daaki, 2026-12-27)."""
        from dsloader import dicelog
        self.assertIn("-> hidden", self.fight(2, 5)[1])
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_SOUND_REQ, 0xFFFF)
        self.score(0, 10)
        self.assertEqual(self.passes(0x29), ["Mountain Stalker's turn"])
        self.assertEqual(self.hidden(), 1)
        self.assertEqual(self.log.turn_lines(), [])
        self.assertEqual(self.passes(0), ["Dag's turn", "Dag is still hidden: their next attack this turn is from "
                                                        "behind (a backstab, if the weapon can do one)"])
        self.assertEqual(self.hidden(), 1)
        self.assertEqual(struct.unpack_from("<H", self.m, HDR + dicelog.TSR_SOUND_REQ)[0], 0xFFFF)
        self.score(0, -1)
        self.passes(0x29)
        self.assertEqual(self.hidden(), 0)

    def test_waiting_gives_no_second_try(self):
        """Seen, heard, or given away by an attack, a thief who waits doesn't roll again this round (rolls()
        would run out); the next round they try anew."""
        self.assertIn("-> seen", self.fight(99)[1])
        self.score(0, 10)
        self.passes(0x29)
        self.assertEqual(self.passes(0), ["Dag's turn", "Dag can't try to hide again this round"])
        self.assertEqual(self.hidden(), 0)
        self.log._hide_tried, self.log._turn = set(), None  # (a new round: _round_lines)
        self.log.stealth_roll = rolls(2, 5)
        self.assertIn("-> hidden", self.passes(0)[1])
        struct.pack_into("<H", self.m, HDR + stealth.TSR_STEALTH, 0)  # (he attacks: DSCLOG clears it)
        self.passes(0x29)
        self.assertEqual(self.passes(0)[1], "Dag can't try to hide again this round")
        self.assertEqual(self.hidden(), 0)

    def test_an_enemy_beside_is_no_try(self):
        """Nothing rolled as an enemy stood beside them: the turn come round again, the enemy gone, is the try."""
        from unittest import mock
        with mock.patch.object(stealth, "enemy_beside", return_value="Mountain Stalker"):
            self.assertIn("can't hide in shadows", self.fight(2, 5)[1])
        self.passes(0x29)
        self.assertIn("-> hidden", self.passes(0)[1])

    def test_waiting_and_found(self):
        """A foe's attack on a waiting thief, hit or miss, or a wound from anything ends the hiding, once."""
        from test_dicelog import dicelog, entry, locals_at, raw_for, words
        self.fight(2, 5)
        self.score(0, 10)
        self.passes(0x29)
        frame = words(0, 0, 0, 0, 11, 4, STALKER, 0, -1, 0, 1, 0x29, 0, 0, 0, 0)
        attack = entry(raw_for(1, 20), dicelog.ATTACK_SITE, frame, glob=(0, 0, 0, 0), parent_locals=locals_at(0x28, m20=11, m8=0))
        self.log.describe(attack)
        self.assertEqual(self.hidden(), 0)
        self.log.describe(attack)
        self.assertEqual(self.log.turn_lines(), ["Dag is found, and hidden no longer"])
        self.assertEqual(self.passes(0), ["Dag's turn", "Dag can't try to hide again this round"])
        self.log._hide_tried, self.log._turn = set(), None
        self.log.stealth_roll = rolls(2, 5)
        self.passes(0)
        self.score(0, 9)
        self.passes(0x29)
        struct.pack_into("<h", self.m, CREATURES, 12)
        self.assertEqual(self.log.turn_lines(), ["Dag is hurt, and hidden no longer"])
        self.assertEqual((self.hidden(), self.log.turn_lines()), (0, []))

    def test_found_before_the_turn_is_seen(self):
        """The foe's turn, its attack or the wound all in one pass, the turn not seen to change yet, or come back
        already: the hiding ends all the same (#1856). An attack before any WAIT doesn't end it."""
        from test_dicelog import dicelog, entry, locals_at, raw_for, words
        frame = words(0, 0, 0, 0, 11, 4, STALKER, 0, -1, 0, 1, 0x29, 0, 0, 0, 0)
        attack = entry(raw_for(1, 20), dicelog.ATTACK_SITE, frame, glob=(0, 0, 0, 0), parent_locals=locals_at(0x28, m20=11, m8=0))
        for foe_acts in (0x29, 0):  # (whose turn the game shows by then)
            self.log._hide_tried, self.log._turn = set(), None
            self.fight(2, 5)
            self.log.describe(attack)
            self.assertEqual((self.hidden(), self.log.turn_lines()), (1, []))
            self.score(0, 10)
            struct.pack_into("<h", self.m, DS * 16 + game.WHOSE_TURN, foe_acts)
            self.log.describe(attack)
            self.assertEqual(self.hidden(), 0)
            self.assertEqual(self.log.turn_lines()[0], "Dag is found, and hidden no longer")
            self.log._hide_tried, self.log._turn = set(), None
            self.fight(2, 5)
            self.score(0, 10)
            struct.pack_into("<h", self.m, CREATURES, 12)
            self.assertEqual(self.passes(foe_acts)[0], "Dag is hurt, and hidden no longer")
            self.assertEqual(self.hidden(), 0)

    def test_two_wait_hidden(self):
        """One member's hiding doesn't end another's who waits."""
        self.fight(2, 5)
        self.log._hide_tried.add(1)
        self.log._hidden_since[1] = 12, self.log._member_hp(1)
        self.score(1, 9)
        struct.pack_into("<H", self.m, HDR + stealth.TSR_STEALTH, 3)
        self.passes(0x29)
        self.assertEqual(self.hidden(), 3)
        self.log._found_hiding(1)
        self.assertEqual(self.hidden(), 1)

    def test_rule_bit_clear(self):
        """The stealth rule always on: its bit clear in the rules, a thief's turn still rolls its hiding."""
        log = self.log
        log.rules = 0
        set_clock(log, 600)
        log._round_time = 600
        fight_on(log)
        struct.pack_into("<h", self.m, DS * 16 + game.WHOSE_TURN, 0)
        lines = log.turn_lines()
        self.assertEqual(lines[0], "Dag's turn")
        self.assertTrue(lines[1].startswith("Dag hides in shadows: d100 = "), lines)


class GearPriceTests(unittest.TestCase):
    def test_cloaks_boots_and_belts(self):
        """Plain ones worn as a cloak, on the feet or as a belt cost GEAR_VALUE (an earlier
        version's 100 too); magic ones (a plus, or dearer) and other things keep their prices."""
        from dsloader import ring
        from test_dicelog import ITEM_TYPES, ITEMS
        from test_ring import arena
        log = arena()
        m, gd = log.guest.mem, log.game
        kinds = ((50, stealth.WORN_CLOAK), (51, stealth.WORN_FEET), (52, 5), (53, stealth.WORN_BELT))
        for typ, worn in kinds:
            m[ITEM_TYPES + typ * game.ITEM_TYPE_SIZE + stealth.TYPE_WORN] = worn
        # item, type, price, plus
        items = ((90, 50, 20, 0), (91, 51, 1, 0), (92, 50, 5000, 1), (93, 52, 10, 0), (94, 53, 2, 0),
                 (95, 51, 100, 0), (96, 50, 3000, 0), (97, 53, 20, 1))
        for n, (item, typ, value, plus) in enumerate(items):
            rec = ITEMS + item * game.ITEM_SIZE
            nxt = items[n + 1][0] if n + 1 < len(items) else game.NO_ITEM
            struct.pack_into("<h", m, rec + game.ITEM_NEXT, nxt)
            struct.pack_into("<H", m, rec + game.ITEM_TYPE, typ)
            struct.pack_into("<H", m, rec + stealth.ITEM_VALUE, value)
            m[rec + game.ITEM_PLUS] = plus
        struct.pack_into("<Bh", m, ring.Items(gd).things + 410 * 3, game.THING_ITEM, 90)
        self.assertEqual(stealth.reprice(gd), 4)
        price = lambda item: struct.unpack_from("<H", m, ITEMS + item * game.ITEM_SIZE + stealth.ITEM_VALUE)[0]
        self.assertEqual([price(item) for item, *_ in items], [24, 24, 5000, 10, 24, 24, 3000, 20])
        self.assertEqual(stealth.reprice(gd), 0)

if __name__ == "__main__":
    unittest.main()
