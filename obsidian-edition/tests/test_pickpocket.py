"""Picking pockets: the thieving tools used on someone (pickpocket.py)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import fasttalk, game, pickpocket, restrict, ring, tools
from test_dicelog import CREATURES, DS, ITEM_TYPES, ITEMS, LOAD_SEG, NAMES, SHEETS
from test_now import ThiefTests
from test_ring import free_objects

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

THINGS = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
GUARD, GUARD_COMBATANT = 5, 43
CLUB, SWORD, KEY, BOOTS = 80, 81, 82, 83


class PickTests(unittest.TestCase):
    def setUp(self):
        """Dag, a 4th level thief (pick pockets 40, move silently 33 with his sword in hand),
        leads, talking to a Guard (creature 5) who has a bag (item 80, type 66: weight 10, worn
        nowhere), a long sword (81, type 45: weight 30, in a hand) and a key (82); then boots
        (83, type 68: weight 1, on the feet)."""
        thief = ThiefTests()
        thief.setUp()
        self.log, m = thief.log, thief.log.guest.mem
        self.m = m
        guard = CREATURES + GUARD * game.CREATURE_SIZE
        m[guard + game.CREATURE_NAME:guard + game.CREATURE_NAME + 6] = b"Guard\0"
        struct.pack_into("<h", m, guard, 30)
        m[guard + game.CREATURE_ABILITIES:guard + game.CREATURE_ABILITIES + 6] = bytes((12,) * 6)
        struct.pack_into("<hhh", m, guard + 8, 450, game.NO_ITEM, game.NO_ITEM)
        struct.pack_into("<Bh", m, THINGS + GUARD_COMBATANT * 3, 2, GUARD)
        struct.pack_into("<Bh", m, THINGS + 450 * 3, game.THING_ITEM, CLUB)
        for item, nxt, slot, name, typ in ((CLUB, SWORD, 14, 20, 66), (SWORD, KEY, 15, 21, 45),
                                           (KEY, BOOTS, 16, 22, 66), (BOOTS, game.NO_ITEM, 17, 23, 68)):
            rec = ITEMS + item * game.ITEM_SIZE
            struct.pack_into("<h", m, rec + game.ITEM_NEXT, nxt)
            m[rec + game.ITEM_SLOT] = slot
            struct.pack_into("<H", m, rec + game.ITEM_NAME, name)
            struct.pack_into("<H", m, rec + game.ITEM_TYPE, typ)
        for typ, weight, worn in ((66, 10, 0), (45, 30, 5), (68, 1, 4)):
            struct.pack_into("<H", m, ITEM_TYPES + typ * game.ITEM_TYPE_SIZE + pickpocket.TYPE_WEIGHT, weight)
            m[ITEM_TYPES + typ * game.ITEM_TYPE_SIZE + pickpocket.TYPE_WORN] = worn
        m[ITEM_TYPES + 66 * game.ITEM_TYPE_SIZE + 0x08] = game.NO_MATERIAL_BIT
        for entry, text in ((20, b"Bag"), (21, b"Long Sword"), (22, b"Cell Key"), (23, b"Boots")):
            at = NAMES + 3 + entry * game.ITEM_NAME_SIZE
            m[at:at + len(text)] = text
        struct.pack_into("<h", m, (LOAD_SEG + game.TALK_SEG) * 16 + game.TALK_TARGET, GUARD_COMBATANT)
        struct.pack_into("<H", m, DS * 16 + game.WHOSE_TURN, 0)
        struct.pack_into("<H", m, DS * 16 + ring.FREE_THINGS, 505)
        free_objects(m)
        self.tried = set()
        self.d20 = 20  # (a caught thief's fast talk: not believed)
        self.quiet = 100  # (a failed pick's move silently: heard)

    def talk(self, gd, member, who):
        return fasttalk.talk(gd, member, who, lambda: self.d20, lambda excuses: excuses[2])

    def attempt(self, *rolls):
        rolls = [*rolls, self.quiet]
        return pickpocket.attempt(self.log.game, self.tried, lambda: rolls.pop(0), lambda: 3, talk=self.talk)

    def guard_items(self):
        return [i for i, _ in ring.Items(self.log.game).chain(450, inside=False)]

    def dag_items(self):
        """Dag's items: his backpack's list (pickpocket.PACK_LIST), then his first."""
        out = []
        for offset in (pickpocket.PACK_LIST, 8):
            thing, = struct.unpack_from("<h", self.m, CREATURES + offset)
            if 0 <= thing < ring.THING_COUNT:
                out += [(i, rec[game.ITEM_SLOT]) for i, rec in ring.Items(self.log.game).chain(thing, inside=False)]
        return out

    def test_lifts_what_is_small(self):
        """Not the sword (too heavy), the key or the boots (on his feet): the bag, into Dag's
        backpack's first cell. He may try again, and then finds nothing more: that ends it."""
        result = self.attempt(11)
        self.assertEqual(result.text, "Dag lifts Bag from Guard unnoticed.")
        self.assertEqual(self.guard_items(), [SWORD, KEY, BOOTS])
        self.assertEqual(self.dag_items()[0], (CLUB, 14))
        self.assertIn("d100 = 11, needs 40 or less -> success", result.log[0])
        self.assertIsNone(result.key)
        self.assertTrue(result.lifted)  # (the purse's sound)
        money = self.log.game.money()
        again = self.attempt(1)  # (Dag a 4th level thief: 3 for each level, as rolled here)
        self.assertEqual(again.text, "Dag lifts 12 ceramic pieces, all there was in Guard's purse.")
        self.assertIn("  coins: 4d4+4 (2 to 5 for each of 4 thief levels) = 12", again.log)
        self.assertEqual(self.log.game.money(), money + 12)
        self.assertIsNotNone(again.key)
        self.assertTrue(again.lifted)

    def test_thief_class_asleep(self):
        """A human 4th level thief turned preserver can't pick a pocket until the preserver level passes 4th
        (issue #568)."""
        sheet = SHEETS
        self.m[sheet + game.SHEET_RACE], self.m[sheet + game.SHEET_CLASSES] = game.HUMAN, game.PRESERVER
        self.m[sheet + game.SHEET_LEVELS] = 4
        result = self.attempt(1)
        self.assertEqual(result.text, "Dag can't use thief skills until the new class has a higher level than the thief class.")
        self.assertEqual(self.guard_items(), [CLUB, SWORD, KEY, BOOTS])
        self.m[sheet + game.SHEET_LEVELS] = 5
        self.assertEqual(self.attempt(1).text, "Dag lifts Bag from Guard unnoticed.")

    def test_kurzaks_sword(self):
        """Kurzak's short sword lifted (whatever its weight): SWORD_XP to the thief, in the text
        and for DSCLOG to give through the game's own routine."""
        m = self.m
        struct.pack_into("<H", m, ITEMS + CLUB * game.ITEM_SIZE + game.ITEM_TYPE, 45)  # (too heavy now)
        struct.pack_into("<H", m, ITEMS + SWORD * game.ITEM_SIZE + game.ITEM_TYPE, game.SHORT_SWORD_TYPE)
        typ = ITEM_TYPES + game.SHORT_SWORD_TYPE * game.ITEM_TYPE_SIZE
        struct.pack_into("<H", m, typ + pickpocket.TYPE_WEIGHT, 30)
        m[typ + pickpocket.TYPE_WORN] = 5  # (in a hand)
        result = self.attempt(11)
        self.assertEqual(result.text, "Dag lifts a metal short sword from Guard unnoticed. "
                                      f"Dag receives {pickpocket.SWORD_XP} experience points!")
        self.assertIn("Long Sword", result.log[1])  # (the log names it)
        self.assertEqual((result.xp_to, result.xp), (0, pickpocket.SWORD_XP))
        self.assertEqual(self.guard_items(), [CLUB, KEY, BOOTS])
        self.assertEqual(self.attempt(11).xp_to, None)  # (the bag's too heavy: just coins now)

    def test_kurzaks_sword_in_his_hand(self):
        """Kurzak's sword lifted from his held list (+0Ah), where people.py puts it as he comes on
        the map, as from his pack: the XP given, and it gone from the list."""
        m = self.m
        guard = CREATURES + GUARD * game.CREATURE_SIZE
        struct.pack_into("<hhh", m, guard + 8, game.NO_ITEM, 450, game.NO_ITEM)  # (the held list)
        struct.pack_into("<H", m, ITEMS + CLUB * game.ITEM_SIZE + game.ITEM_TYPE, 45)
        struct.pack_into("<H", m, ITEMS + SWORD * game.ITEM_SIZE + game.ITEM_TYPE, game.SHORT_SWORD_TYPE)
        m[ITEMS + SWORD * game.ITEM_SIZE + game.ITEM_SLOT] = 3  # (the right hand)
        typ = ITEM_TYPES + game.SHORT_SWORD_TYPE * game.ITEM_TYPE_SIZE
        struct.pack_into("<H", m, typ + pickpocket.TYPE_WEIGHT, 30)
        m[typ + pickpocket.TYPE_WORN] = 5
        result = self.attempt(11)
        self.assertEqual((result.xp_to, result.xp), (0, pickpocket.SWORD_XP))
        self.assertNotIn(SWORD, self.guard_items())

    def test_sword_xp_once(self):
        """The XP for a weapon worth it is paid once a game: lifted again (sold, and its buyer's
        pocket picked) it is only a thing lifted."""
        m = self.m
        struct.pack_into("<H", m, ITEMS + CLUB * game.ITEM_SIZE + game.ITEM_TYPE, 45)
        struct.pack_into("<H", m, ITEMS + SWORD * game.ITEM_SIZE + game.ITEM_TYPE, game.SHORT_SWORD_TYPE)
        typ = ITEM_TYPES + game.SHORT_SWORD_TYPE * game.ITEM_TYPE_SIZE
        struct.pack_into("<H", m, typ + pickpocket.TYPE_WEIGHT, 30)
        m[typ + pickpocket.TYPE_WORN] = 5
        first = self.attempt(11)
        self.assertEqual(first.xp, pickpocket.SWORD_XP)
        self.assertIsNotNone(first.paid)
        self.tried.add(first.paid)  # (as DiceLog remembers it)
        self.setUp()  # (a fresh game's memory: the sword on the Guard again)
        self.tried.add(first.paid)
        m = self.m
        struct.pack_into("<H", m, ITEMS + CLUB * game.ITEM_SIZE + game.ITEM_TYPE, 45)
        struct.pack_into("<H", m, ITEMS + SWORD * game.ITEM_SIZE + game.ITEM_TYPE, game.SHORT_SWORD_TYPE)
        typ = ITEM_TYPES + game.SHORT_SWORD_TYPE * game.ITEM_TYPE_SIZE
        struct.pack_into("<H", m, typ + pickpocket.TYPE_WEIGHT, 30)
        m[typ + pickpocket.TYPE_WORN] = 5
        again = self.attempt(11)
        self.assertEqual((again.xp_to, again.xp, again.paid), (None, 0, None))
        self.assertTrue(again.lifted)
        self.assertNotIn("experience", again.text)

    def test_churrrs_club(self):
        """Churrr's Gutterknot lifted (whatever its weight), by its name: SWORD_XP to the thief."""
        from dsloader import worldgear
        self.assertEqual(set(pickpocket.LIFTABLE_NAMES), {worldgear.GUTTERKNOT, worldgear.MINDSHARD})
        m = self.m
        struct.pack_into("<H", m, ITEMS + CLUB * game.ITEM_SIZE + game.ITEM_TYPE, 45)  # (too heavy now)
        struct.pack_into("<H", m, ITEMS + SWORD * game.ITEM_SIZE + game.ITEM_NAME, worldgear.GUTTERKNOT)
        result = self.attempt(11)
        self.assertEqual(result.text, "Dag lifts a knotted club from Guard unnoticed. "
                                      f"Dag receives {pickpocket.SWORD_XP} experience points!")
        self.assertEqual((result.xp_to, result.xp), (0, pickpocket.SWORD_XP))
        self.assertEqual(self.guard_items(), [CLUB, KEY, BOOTS])

    def test_maris_mindshard(self):
        """Maris's Mindshard (an obsidian short sword, weight 30) lifted by its name: SWORD_XP too."""
        from dsloader import worldgear
        m = self.m
        struct.pack_into("<H", m, ITEMS + CLUB * game.ITEM_SIZE + game.ITEM_TYPE, 45)  # (too heavy now)
        struct.pack_into("<H", m, ITEMS + SWORD * game.ITEM_SIZE + game.ITEM_NAME, worldgear.MINDSHARD)
        result = self.attempt(11)
        self.assertEqual(result.text, "Dag lifts an obsidian short sword from Guard unnoticed. "
                                      f"Dag receives {pickpocket.SWORD_XP} experience points!")
        self.assertEqual((result.xp_to, result.xp), (0, pickpocket.SWORD_XP))

    def test_drowsy_at_night(self):
        """At night (Day and night on) the owner is drowsy: +10 to the pick."""
        from test_dicelog import set_clock
        set_clock(self.log, 16 * 3600)  # (00:00: the clock's 0 is 08:00)
        result = self.attempt(100, 41)  # (seen hiding, then pick pockets 40 + 10)
        self.assertIn("-> seen", result.log[0])
        self.assertIn("d100 = 41, needs 50 or less (+10, drowsy at night) -> success", result.log[1])
        self.assertEqual(result.text, "Dag lifts Bag from Guard unnoticed.")

    def test_hides_in_shadows_at_night(self):
        """At night with no light on him he hides in shadows first: hidden, HIDDEN more to the pick, and the
        text says so; caught all the same if the pick fails."""
        from test_dicelog import set_clock
        set_clock(self.log, 16 * 3600)  # (00:00: the clock's 0 is 08:00)
        result = self.attempt(1, 70)  # (40 + 10 drowsy + 20 hidden)
        self.assertIn("Dag hides in shadows: d100 = 1, needs ", result.log[0])
        self.assertIn("-> hidden", result.log[0])
        self.assertIn("needs 70 or less (+10, drowsy at night) (+20, hidden in shadows) -> success", result.log[1])
        self.assertEqual(result.text, "From the shadows, Dag lifts Bag from Guard unnoticed.")
        self.assertEqual(self.attempt(1, 1).text, "From the shadows, Dag lifts 12 ceramic pieces, all there was in Guard's purse.")
        result = self.attempt(1, 71)
        self.assertEqual(result.text, "Guard catches Dag's hand in the dark! 'Sorry! I tripped.' Guard doesn't believe a word of it!")
        self.assertTrue(result.caught)

    def test_no_hiding_in_a_light(self):
        """By day, in a light or carrying one, there is no hiding: one roll, the pick's."""
        from unittest import mock
        from test_dicelog import set_clock
        self.assertEqual(len(self.attempt(100).log), 5)  # (12:00 or so: the pick, the slipping away, the fast talk, caught, attacks)
        set_clock(self.log, 16 * 3600)
        rolls = [41]
        result = pickpocket.attempt(self.log.game, set(), lambda: rolls.pop(0), lambda: 3, bright={0})
        self.assertIn("needs 50 or less (+10, drowsy at night) -> success", result.log[0])
        with mock.patch("dsloader.stealth.carried_light", lambda gd, member: "torch"):
            self.assertIn("picks Guard's pocket", self.attempt(100).log[0])

    def test_lights_by_day_only(self):
        """A torch, and a hooded lantern though it weighs 20, are lifted by day only: at night they are
        lit, and their owner would see the light go (the user's rule, 2026-12-16)."""
        from dsloader import lightart
        from test_dicelog import set_clock
        for picture in (lightart.LANTERN, lightart.TORCH):
            with self.subTest(picture=picture):
                self.setUp()
                m = self.m
                for item in (CLUB, KEY, BOOTS):  # (all too heavy now, as the sword)
                    struct.pack_into("<H", m, ITEMS + item * game.ITEM_SIZE + game.ITEM_TYPE, 45)
                struct.pack_into("<h", m, ITEMS + CLUB * game.ITEM_SIZE, -picture)  # (the bag drawn as the light)
                set_clock(self.log, 16 * 3600)  # (00:00, night: the clock's 0 is 08:00)
                self.assertEqual(pickpocket._carried(self.log.game, ring.Items(self.log.game), GUARD), [])
                result = self.attempt(100, 11)  # (seen hiding; no coins for it: the try isn't the last, the light waits for the day)
                self.assertTrue(result.text.startswith("Guard's ") and
                                result.text.endswith(" is lit, and Dag is unable to take it unseen."), result.text)
                self.assertFalse(result.lifted)
                self.assertIsNone(result.key)
                set_clock(self.log, 4 * 3600)  # (12:00, day)
                result = self.attempt(11)
                self.assertTrue(result.text.startswith("Dag lifts ") and "Bag from Guard" in result.text, result.text)
                self.assertEqual(self.dag_items()[0], (CLUB, 14))

    def test_caught(self):
        """Caught: the game's rules (the rules' bits clear) gate another try by the thief's level all
        the same (Thieves as in AD&D, always on)."""
        result = self.attempt(41)  # pick pockets 40
        self.assertFalse(result.lifted)
        self.assertTrue(result.caught)  # (every failed pick: the user's rule, 2026-12-23)
        self.assertEqual(result.text, "Guard catches Dag's hand! 'Sorry! I tripped.' Guard doesn't believe a word of it!")
        self.assertEqual(self.guard_items(), [CLUB, SWORD, KEY, BOOTS])
        self.assertIn("Guard attacks the party", result.log[-1])
        self.assertTrue(result.key.endswith("|caught|Dag|L4"))
        self.assertIn("(Dag may try Guard again once a thief level is gained)", result.log[-1])
        self.tried.add(result.key)  # (as the dice log does)
        barred = self.attempt(5)
        self.assertFalse(barred.caught)
        self.assertEqual(barred.text, "Guard remembers Dag, and keeps a tight hold on their purse.")
        self.assertNotIn("level", barred.text)
        self.assertIn("can try again after gaining a", barred.log[0])
        self.m[SHEETS + game.SHEET_LEVELS + 1] = 5  # (a thief level gained)
        self.assertEqual(self.attempt(5).text, "Dag lifts Bag from Guard unnoticed.")

    def test_slips_away(self):
        """A failed pick, then move silently (33 with his sword in hand): unnoticed, no fight, nothing remembered, and
        he may try again at once; missed, he is caught (the user's rule, 2026-12-27)."""
        self.quiet = 33
        result = self.attempt(41)
        self.assertEqual(result.text, "Dag fumbles at Guard's purse, but slips away unnoticed.")
        self.assertEqual(result.log[1:], ["  Dag moves silently to get away: d100 = 33, needs 33 or less -> success",
                                          "  " + result.text])
        self.assertEqual((result.caught, result.key, result.lifted), (False, None, False))
        self.assertEqual(self.attempt(5).text, "Dag lifts Bag from Guard unnoticed.")
        self.quiet = 34
        result = self.attempt(41)
        self.assertTrue(result.caught)
        self.assertEqual(result.log[1], "  Dag moves silently to get away: d100 = 34, needs 33 or less -> failed")

    def test_slips_away_at_night(self):
        """At night +10 to slipping away as to the pick, and back into the shadows for a thief who hid in them."""
        from test_dicelog import set_clock
        set_clock(self.log, 16 * 3600)  # (00:00: the clock's 0 is 08:00)
        self.quiet = 43
        result = self.attempt(100, 100)
        self.assertEqual(result.text, "Dag fumbles at Guard's purse, but slips away unnoticed.")
        self.assertIn("needs 43 or less (+10, drowsy at night) -> success", result.log[2])
        self.assertEqual(self.attempt(1, 100).text, "Dag fumbles at Guard's purse, but slips back into the shadows unnoticed.")
        self.quiet = 44
        self.assertTrue(self.attempt(1, 100).caught)

    def test_slips_away_by_the_fights_chance(self):
        """What helps moving silently in a fight helps here: worn boots, and the Elvenkind pair's 95, no more at night."""
        from unittest import mock
        from test_dicelog import set_clock
        gd = self.log.game
        with mock.patch("dsloader.stealth.worn_bonus", lambda *a: (10, " +10 boots")):
            self.assertEqual(pickpocket.slips_away(gd, 0, lambda: 43),
                             (True, "  Dag moves silently to get away: d100 = 43, needs 43 or less (33 +10 boots) -> success"))
        set_clock(self.log, 16 * 3600)
        with mock.patch("dsloader.stealth.wears", lambda *a: True):
            self.assertEqual(pickpocket.slips_away(gd, 0, lambda: 96),
                             (False, "  Dag moves silently to get away: d100 = 96, needs 95 or less (Boots of Elvenkind) -> failed"))

    def test_talks_the_way_out(self):
        """Believed, no fight; the thief is remembered all the same (the user's rule, 2026-12-25)."""
        abilities = CREATURES + game.CREATURE_ABILITIES
        self.m[abilities + fasttalk.CHA] = 13
        guard = abilities + GUARD * game.CREATURE_SIZE
        self.m[guard + fasttalk.INT], self.m[guard + fasttalk.WIS] = 12, 17
        self.d20 = 10
        result = self.attempt(41)
        self.assertFalse(result.caught)
        self.assertEqual(result.text, "Guard catches Dag's hand! 'Sorry! I tripped.' Guard lets go, but keeps a tight hold on the purse.")
        self.assertEqual(result.log[2], "  Dag fast-talks Guard: d20 = 10, needs 10 or less (CHA 13, Guard's WIS 17 -3) -> talks the way out")
        self.assertIn("Guard starts no fight", result.log[-1])
        self.tried.add(result.key)
        self.assertEqual(self.attempt(5).text, "Guard remembers Dag, and keeps a tight hold on their purse.")
        self.tried.clear()
        self.d20 = 11
        self.assertTrue(self.attempt(41).caught)
        self.m[guard + fasttalk.WIS] = 19  # (too wise for any story)
        self.d20 = 1
        result = self.attempt(41)
        self.assertTrue(result.caught)
        self.assertTrue(result.text.endswith("Guard sees through the lie at once!"))
        self.m[guard + fasttalk.WIS], self.m[guard + fasttalk.INT] = 12, 3  # (too dull to follow it)
        result = self.attempt(41)
        self.assertTrue(result.caught)
        self.assertEqual(result.text, "Guard catches Dag's hand!")

    def test_not_a_thief(self):
        from test_dicelog import SHEETS
        self.m[SHEETS + game.SHEET_CLASSES + 1] = 0
        self.assertEqual(self.attempt().text, "Dag is no thief.")

    def test_no_one_to_rob(self):
        struct.pack_into("<h", self.m, (LOAD_SEG + game.TALK_SEG) * 16 + game.TALK_TARGET, 2)  # a party member
        self.assertIsNone(self.attempt())

    def test_no_ones_turn(self):
        """Between areas no one leads (the turn out of range): no try, and no error."""
        struct.pack_into("<H", self.m, DS * 16 + game.WHOSE_TURN, 0xFFFF)
        self.assertIsNone(self.log.game.whose_turn())
        self.assertIsNone(self.attempt())

    def test_the_buttons_thief(self):
        """The Pick Pockets button's thief tries, whoever leads (no one, here)."""
        struct.pack_into("<H", self.m, DS * 16 + game.WHOSE_TURN, 0xFFFF)
        struct.pack_into("<h", self.m, (LOAD_SEG + game.TALK_SEG) * 16 + game.TALK_TARGET, -1)
        result = pickpocket.attempt(self.log.game, set(), lambda: 11, lambda: 3, who=GUARD, thief=0)
        self.assertEqual(result.text, "Dag lifts Bag from Guard unnoticed.")


@unittest.skipIf(Uc is None, "unicorn not installed")
class CaughtTests(unittest.TestCase):
    """DSCLOG's CAUGHT_FAR in an emulated CPU: a caught thief's victim on the foes' side, a fight to start and the
    game's routine for someone attacked called with the thief and the victim, as a hostile spell does."""
    TSR, SS, GAME_DS, THING, CREATURE = 0x1000, 0x0800, 0x7356, 43, 5  # (the helper and its tail end below the game, at 3000h)

    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        cls.exe, cls.sym = build(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                              "dos", "dsclog.asm"))

    def run_far(self, taken):
        load = self.GAME_DS - 0x4356
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        image = bytearray(self.exe[struct.unpack_from("<H", self.exe, 8)[0] * 16:])
        struct.pack_into("<H", image, self.sym["use_taken"], taken)
        struct.pack_into("<H", image, self.sym["use_who"], self.THING)
        image[self.sym["pp_who"]] = 2
        mu.mem_write(self.TSR * 16, bytes(image))
        paras, = struct.unpack_from("<H", image, self.sym["tail_paras"])
        tail = self.TSR + paras
        mu.mem_write((load + 0x3972) * 16 + 0xC37 + 3 * self.THING, struct.pack("<h", self.CREATURE))
        mu.mem_write(self.GAME_DS * 16 + 0x1665, struct.pack("<HH", 4, 0x9000))
        mu.mem_write((load + 0x39D) * 16 + 0x2CD, b"\xcb")
        calls = []
        mu.hook_add(UC_HOOK_CODE, lambda uc, at, size, _: calls.append(struct.unpack(
            "<HH", uc.mem_read(self.SS * 16 + uc.reg_read(r.UC_X86_REG_SP) + 4, 4))),
            begin=(load + 0x39D) * 16 + 0x2CD, end=(load + 0x39D) * 16 + 0x2CD)
        mu.mem_write(self.SS * 16 + 0x7F0, struct.pack("<HH", 0xFFF0, 0xF000))
        for name, value in dict(cs=tail, ds=self.GAME_DS, ss=self.SS, gs=self.TSR, sp=0x7F0).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(self.TSR * 16 + self.sym["caught_far"], 0xFFFF0, count=500)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x7F4)
        side = mu.mem_read(0x9000 * 16 + 4 + self.CREATURE * 0x3A + 0x1D, 1)[0]
        return calls, side, struct.unpack("<H", mu.mem_read((load + 0x377E) * 16 + 0x19, 2))[0]

    def test_caught(self):
        from dsloader import dicelog
        self.assertEqual(self.run_far(dicelog.PICK_CAUGHT), ([(2, self.THING)], 2, 1))

    def test_not_caught(self):
        self.assertEqual(self.run_far(1), ([], 0, 0))


class BadLuckTests(unittest.TestCase):
    def test_swashbuckler(self):
        """A Swashbuckler's bad luck on the Loader's own rolls (kits.bad_luck, 0 to 25 each time): taken
        off the chance, no less than 0, and said; anyone else's chance as it is."""
        from unittest import mock
        from dsloader import kits, pickpocket

        class Gd:
            def __init__(self, kids):
                self.kids = kids

            def kit_ids(self, member):
                return self.kids
        with mock.patch("random.randint", lambda a, b: 17):
            self.assertEqual(pickpocket._luck(Gd([kits.SWASHBUCKLER]), 0, 40),
                             (23, " (40 - 17, a Swashbuckler's bad luck)"))
            self.assertEqual(pickpocket._luck(Gd([kits.SWASHBUCKLER]), 0, 10)[0], 0)
            self.assertEqual(pickpocket._luck(Gd([kits.ASSASSIN]), 0, 40), (40, ""))


if __name__ == "__main__":
    unittest.main()


class ToolsTests(unittest.TestCase):
    """Thieves' Tools an earlier version gave: kept by their name and picture (they pick nothing now)."""
    def setUp(self):
        self.pick = PickTests()
        self.pick.setUp()
        self.gd = self.pick.log.game
        struct.pack_into("<HH", self.pick.m, DS * 16 + ring.FREE_ITEMS, 90, 0)
        struct.pack_into("<h", self.pick.m, ITEMS + 90 * game.ITEM_SIZE + game.ITEM_NEXT, 91)

    def give(self):
        """A set of tools put in Dag's backpack (item 90, from the free list), as an earlier
        version's Kel or Mirlon gave."""
        gd = self.gd
        member = next(m for m in range(game.PARTY_SIZE) if gd.creature_name(m) == "Dag")
        it = ring.Items(gd)
        cell = pickpocket.free_cell(gd, it, member)
        gd.guest.write(gd.ds * 16 + ring.FREE_ITEMS, it.item(90)[game.ITEM_NEXT:game.ITEM_NEXT + 2])
        gd.guest.write(it.items + 90 * game.ITEM_SIZE, tools.ITEM)
        self.assertTrue(pickpocket.give(gd, ring.Items(gd), member, 90, cell))

    def test_earlier_tools_renamed(self):
        """Tools an earlier version gave (named "pick") get today's name entry."""
        self.give()
        m = self.pick.m
        struct.pack_into("<H", m, ITEMS + 90 * game.ITEM_SIZE + game.ITEM_NAME, 0xAD)
        self.assertTrue(tools.is_tools(ring.Items(self.gd).item(90)))
        tools.repaint(self.gd)
        self.assertEqual(struct.unpack_from("<H", m, ITEMS + 90 * game.ITEM_SIZE + game.ITEM_NAME)[0],
                         tools.NAME_ENTRY)

    def test_tools_on_someone(self):
        """Used on the Guard (creature 5)."""
        struct.pack_into("<h", self.pick.m, (LOAD_SEG + game.TALK_SEG) * 16 + game.TALK_TARGET, -1)
        result = pickpocket.attempt(self.gd, set(), lambda: 11, lambda: 3, who=GUARD)
        self.assertEqual(result.text, "Dag lifts Bag from Guard unnoticed.")
        self.assertIsNone(pickpocket.attempt(self.gd, set(), lambda: 11, lambda: 3, who=0))  # the party


class SwitchTests(unittest.TestCase):
    def test_switch(self):
        """DSCLOG's switch: items used on the map asked about (bit 0), and the Pick Pockets button
        (bit 1) always (picking pockets' switch gone after 2.18)."""
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from test_dicelog import HDR, make_game
        from dsloader import dicelog
        log = make_game()
        flags = lambda: struct.unpack("<H", log.guest.read(HDR + dicelog.TSR_PICK_ON, 2))[0]
        log.set_pickpockets()
        self.assertEqual(flags(), dicelog.USE_ASK | dicelog.PICK_BUTTON)


class ListTests(unittest.TestCase):
    """A party member's worn list and backpack list (pickpocket.place, mend_lists; npcitems.add_to)."""

    def setUp(self):
        from unittest import mock
        patch = mock.patch.object(ring, "RESERVE", 0)  # (a small fake game's few free records)
        patch.start()
        self.addCleanup(patch.stop)
        self.pick = PickTests()
        self.pick.setUp()
        self.gd, self.m = self.pick.log.game, self.pick.m
        free_objects(self.m, (505, 506))  # (two free objects for new lists)
        # Dag's sword and bow weapons (their types' kinds), held as the game holds them: his
        # list as the held one (+0Ah)
        for item, kind in ((5, restrict.MELEE), (6, restrict.MISSILE)):
            typ, = struct.unpack_from("<H", self.m, ITEMS + item * game.ITEM_SIZE + game.ITEM_TYPE)
            self.m[ITEM_TYPES + typ * game.ITEM_TYPE_SIZE] = kind
        thing, = struct.unpack_from("<h", self.m, CREATURES + 8)
        struct.pack_into("<hh", self.m, CREATURES + 8, game.NO_ITEM, thing)

    def items_in(self, offset):
        thing, = struct.unpack_from("<h", self.m, CREATURES + offset)
        if not 0 <= thing < ring.THING_COUNT:
            return []
        return [(i, rec[game.ITEM_SLOT]) for i, rec in ring.Items(self.gd).chain(thing, inside=False)]

    def test_put_away_and_taken_out(self):
        """Dag's sword put in the backpack goes to the backpack's list (a new one), and back in
        his hand to the held list."""
        self.assertTrue(pickpocket.place(self.gd, 0, 5, 14))
        self.assertEqual(self.items_in(pickpocket.PACK_LIST), [(5, 14)])
        self.assertEqual(self.items_in(pickpocket.HOLD_LIST), [(6, game.MISSILE_SLOT)])
        self.assertTrue(pickpocket.place(self.gd, 0, 5, game.WEAPON_HANDS[0]))
        self.assertEqual(self.items_in(pickpocket.HOLD_LIST), [(5, game.WEAPON_HANDS[0]), (6, game.MISSILE_SLOT)])
        self.assertEqual(self.items_in(pickpocket.PACK_LIST), [])

    def test_no_list_to_be_had(self):
        """With the game's things all in use, no new list for the backpack: the sword stays where
        it was, in his held list (it was once taken out first, and was then in no list at all)."""
        struct.pack_into("<H", self.m, DS * 16 + ring.FREE_THINGS, ring.THING_COUNT)
        self.assertFalse(pickpocket.place(self.gd, 0, 5, 14))
        self.assertEqual(self.items_in(pickpocket.HOLD_LIST), [(5, game.WEAPON_HANDS[0]), (6, game.MISSILE_SLOT)])
        self.assertEqual(self.items_in(pickpocket.PACK_LIST), [])

    def test_mend(self):
        """A backpack item in the held list (as earlier versions gave it) is put in the backpack's
        list, once; what is held stays."""
        self.m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = 15  # (the bow in the backpack, in the held list)
        out = pickpocket.mend_lists(self.gd)
        self.assertEqual(len(out), 1)
        self.assertIn("put away in the backpack", out[0])
        self.assertEqual(self.items_in(pickpocket.PACK_LIST), [(6, 15)])
        self.assertEqual(self.items_in(pickpocket.HOLD_LIST), [(5, game.WEAPON_HANDS[0])])
        self.assertEqual(pickpocket.mend_lists(self.gd), [])

    def test_mend_a_missile_weapon_left_in_the_pack(self):
        """A weapon in the missile place but the backpack's list (a new character's darts, made of a long sword in
        the backpack: a turn under computer control never ended) goes to the held list, once; where another
        weapon has the place, to a cell of the backpack."""
        from unittest import mock
        self.assertTrue(pickpocket.place(self.gd, 0, 6, 15))
        self.m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = game.MISSILE_SLOT
        with mock.patch.object(pickpocket, "_hand_weapon", lambda typ: True):
            out = pickpocket.mend_lists(self.gd)
            self.assertEqual(len(out), 1, out)
            self.assertIn("now held, ready to use", out[0])
            self.assertEqual(self.items_in(pickpocket.PACK_LIST), [])
            self.assertEqual(sorted(self.items_in(pickpocket.HOLD_LIST)),
                             [(5, game.WEAPON_HANDS[0]), (6, game.MISSILE_SLOT)])
            self.assertEqual(pickpocket.mend_lists(self.gd), [])
            self.assertTrue(pickpocket.place(self.gd, 0, 6, 15))
            self.m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = game.WEAPON_HANDS[0]
            out = pickpocket.mend_lists(self.gd)
            self.assertIn("another weapon has its place", "".join(out))
            self.assertEqual(self.items_in(pickpocket.PACK_LIST)[0][0], 6)
            self.assertEqual(pickpocket.mend_lists(self.gd), [])

    def test_mend_worn(self):
        """Armour worn but in the held list (as earlier versions' starting gear gave it: there it
        counted for no AC) is moved to the worn list, once; the weapons stay held."""
        self.m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = game.EQUIP_SLOTS.index("chest")
        typ, = struct.unpack_from("<H", self.m, ITEMS + 6 * game.ITEM_SIZE + game.ITEM_TYPE)
        self.m[ITEM_TYPES + typ * game.ITEM_TYPE_SIZE] = 0  # (the bow made chest armour: no weapon kind)
        out = pickpocket.mend_lists(self.gd)
        self.assertEqual(len(out), 1)
        self.assertIn("now counted as worn", out[0])
        self.assertEqual(self.items_in(pickpocket.WEAR_LIST), [(6, game.EQUIP_SLOTS.index("chest"))])
        self.assertEqual(self.items_in(pickpocket.HOLD_LIST), [(5, game.WEAPON_HANDS[0])])
        self.assertEqual(pickpocket.mend_lists(self.gd), [])

    def test_mend_a_weapon_over_the_armour(self):
        """A new character's bow in the chest's place (it hid the armour there once the character was dropped and added
        again) goes to the backpack, once; without a free cell it stays."""
        from unittest import mock
        chest = game.EQUIP_SLOTS.index("chest")
        typ, = struct.unpack_from("<H", self.m, ITEMS + 6 * game.ITEM_SIZE + game.ITEM_TYPE)
        self.m[ITEM_TYPES + typ * game.ITEM_TYPE_SIZE + pickpocket.TYPE_WORN] = 12
        self.m[ITEMS + 6 * game.ITEM_SIZE + game.ITEM_SLOT] = chest
        with mock.patch.object(pickpocket, "free_cell", lambda *_: None):
            self.assertEqual(pickpocket.mend_lists(self.gd), [])
        out = pickpocket.mend_lists(self.gd)
        self.assertEqual(len(out), 1, out)
        self.assertIn("is put away in the backpack (it lay over the armor)", out[0])
        self.assertEqual(self.items_in(pickpocket.PACK_LIST), [(6, 14)])
        self.assertEqual(self.items_in(pickpocket.HOLD_LIST), [(5, game.WEAPON_HANDS[0])])
        self.assertEqual(pickpocket.mend_lists(self.gd), [])

    def test_mend_bow_and_arrows(self):
        """A bow in the worn list and its arrows in the held one (an earlier bow_ahead's swap across
        the two: the game didn't shoot with the bow until it was put on again): the bow to the held
        list, the arrows to the worn one, once, with lines that say so (no AC for the arrows)."""
        ammo = game.EQUIP_SLOTS.index("ammo") if "ammo" in game.EQUIP_SLOTS else 1
        self.m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = ammo  # (the sword made the arrows)
        typ, = struct.unpack_from("<H", self.m, ITEMS + 5 * game.ITEM_SIZE + game.ITEM_TYPE)
        self.m[ITEM_TYPES + typ * game.ITEM_TYPE_SIZE] = 0
        # the bow (item 6) alone in the worn list, the arrows (item 5) alone in the held one
        held, = struct.unpack_from("<h", self.m, CREATURES + pickpocket.HOLD_LIST)
        struct.pack_into("<h", self.m, ITEMS + 5 * game.ITEM_SIZE + game.ITEM_NEXT, game.NO_ITEM)
        struct.pack_into("<Bh", self.m, THINGS + held * 3, game.THING_ITEM, 5)
        struct.pack_into("<Bh", self.m, THINGS + 505 * 3, game.THING_ITEM, 6)
        struct.pack_into("<H", self.m, DS * 16 + ring.FREE_THINGS, 506)
        free_objects(self.m, (506,))
        struct.pack_into("<h", self.m, CREATURES + pickpocket.WEAR_LIST, 505)
        out = pickpocket.mend_lists(self.gd)
        self.assertEqual(len(out), 2, out)
        self.assertTrue(any("now held, ready to use" in line for line in out), out)
        self.assertTrue(any("now counted as worn (it had been counted as held)" in line and "AC" not in line
                            for line in out), out)
        self.assertEqual(self.items_in(pickpocket.HOLD_LIST), [(6, game.MISSILE_SLOT)])
        self.assertEqual(self.items_in(pickpocket.WEAR_LIST), [(5, ammo)])
        self.assertEqual(pickpocket.mend_lists(self.gd), [])

    def test_list_for(self):
        """The inventory screen's lists: a backpack cell's, else the held one for a melee, missile
        or thrown weapon, the worn one for the rest (a shield in the hand too)."""
        kind = lambda k: bytes((k,)) + bytes(game.ITEM_TYPE_SIZE - 1)
        hand = game.WEAPON_HANDS[0]
        self.assertEqual(pickpocket.list_for(14, kind(restrict.MELEE)), pickpocket.PACK_LIST)
        for k in (restrict.MELEE, restrict.MISSILE, restrict.THROWN, restrict.MISSILE | 8, restrict.MISSILE | restrict.THROWN):
            self.assertEqual(pickpocket.list_for(hand, kind(k)), pickpocket.HOLD_LIST)
        self.assertEqual(pickpocket.list_for(game.WEAPON_HANDS[1], kind(restrict.SHIELD)), pickpocket.WEAR_LIST)
        self.assertEqual(pickpocket.list_for(game.EQUIP_SLOTS.index("chest"), kind(0)), pickpocket.WEAR_LIST)

    def test_add_to(self):
        """npcitems.add_to gives a party member an item for the backpack in the backpack's list,
        one to wear in the worn list, a weapon in the held one."""
        from dsloader import npcitems
        struct.pack_into("<HH", self.m, DS * 16 + ring.FREE_ITEMS, 60, 0)
        struct.pack_into("<h", self.m, ITEMS + 60 * game.ITEM_SIZE + game.ITEM_NEXT, 61)
        struct.pack_into("<h", self.m, ITEMS + 61 * game.ITEM_SIZE + game.ITEM_NEXT, game.NO_ITEM)
        rec = bytes(game.ITEM_SIZE)
        self.assertTrue(npcitems.add_to(self.gd, 0, rec))
        self.assertEqual(self.items_in(pickpocket.PACK_LIST), [(60, 14)])
        self.assertTrue(npcitems.add_to(self.gd, 0, rec, game.CLOAK_SLOT))
        self.assertEqual(self.items_in(pickpocket.WEAR_LIST), [(61, game.CLOAK_SLOT)])
        struct.pack_into("<HH", self.m, DS * 16 + ring.FREE_ITEMS, 62, 0)
        struct.pack_into("<h", self.m, ITEMS + 62 * game.ITEM_SIZE + game.ITEM_NEXT, game.NO_ITEM)
        self.m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_SLOT] = 20  # (his right hand free)
        sword = bytearray(rec)
        sword[game.ITEM_TYPE:game.ITEM_TYPE + 2] = self.m[ITEMS + 5 * game.ITEM_SIZE + game.ITEM_TYPE:ITEMS + 5 * game.ITEM_SIZE + game.ITEM_TYPE + 2]
        self.assertTrue(npcitems.add_to(self.gd, 0, bytes(sword), game.WEAPON_HANDS[0]))
        self.assertEqual(self.items_in(pickpocket.HOLD_LIST)[0], (62, game.WEAPON_HANDS[0]))
