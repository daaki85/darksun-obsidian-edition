"""The cooked vulture: Dinos's spices, then a meal as good as a full rest."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dicelog, game, pickpocket, tools, vulture
from dsloader.guestmem import WriteRefused
from test_dicelog import CREATURES, DS, HDR, ITEMS, LOAD_SEG, SHEETS, set_clock
from test_slots import set_character, with_tables

DINOS, ITEM = 6, 70


def cooked():
    return bytes.fromhex("b4f501000000010000003c000000000006ff010100")  # the game's own template


def set_fight(m, on):
    """The game's own test for a fight (game.fight_on): the fight state's word at +19h."""
    struct.pack_into("<H", m, (DS - game.FIGHT_STATE_FROM_DS) * 16 + game.FIGHT_STATE_ON, on)


class VultureTests(unittest.TestCase):
    def setUp(self):
        """Dag, Daaki and Jellybelly (the party, Jellybelly a 7th level cleric with WIS 18), and
        Dinos (creature 6); the cooked vulture is item 70."""
        self.log = with_tables()
        self.gd = self.log.game
        self.m = self.log.guest.mem
        rec = CREATURES + DINOS * game.CREATURE_SIZE
        self.m[rec + game.CREATURE_NAME:rec + game.CREATURE_NAME + 5] = b"Dinos"
        struct.pack_into("<H", self.m, rec + game.CREATURE_SHEET_INDEX, DINOS)
        for member in range(3):
            self.m[CREATURES + member * game.CREATURE_SIZE + game.CREATURE_STATUS] = game.STATUS_OKAY
            struct.pack_into("<I", self.m, SHEETS + member * game.SHEET_SIZE + game.SHEET_XP, 1000 * (member + 1))
        set_character(self.log, 2, (1, 0, 0), (7, 0, 0), 18)
        self.put(cooked())
        self.flags = set()
        self.gd.flag = lambda n: n in self.flags
        self.gd.set_flag = lambda n, on=True: self.flags.add(n)
        self.region, self.talking = vulture.PENS, "Dinos"
        self.gd.region = lambda: self.region
        self.gd.talk_target = lambda: self.talking

    def put(self, rec):
        self.m[ITEMS + ITEM * game.ITEM_SIZE:ITEMS + (ITEM + 1) * game.ITEM_SIZE] = rec

    def item(self):
        return bytes(self.m[ITEMS + ITEM * game.ITEM_SIZE:ITEMS + (ITEM + 1) * game.ITEM_SIZE])

    def xp(self):
        return [struct.unpack_from("<I", self.m, SHEETS + member * game.SHEET_SIZE)[0] for member in range(3)]

    def test_meal(self):
        """Dinos's script has set MEAL: XP and a full rest for each, once."""
        jelly = CREATURES + 2 * game.CREATURE_SIZE
        sheet = SHEETS + 2 * game.SHEET_SIZE
        struct.pack_into("<hh", self.m, sheet + game.SHEET_MAX_HP, 40, 0)
        struct.pack_into("<h", self.m, sheet + vulture.SHEET_MAX_PSP, 30)
        struct.pack_into("<hh", self.m, jelly, 3, 4)
        self.m[jelly + game.CREATURE_STATUS] = 3  # Out Cold
        priest = DS * 16 + game.SLOTS_LEFT["Priest"] + 2 * game.SLOTS_STRIDE
        self.m[priest:priest + 10] = bytes(10)
        self.assertEqual(vulture.meal(self.gd), [])  # (not asked yet)
        self.flags.add(vulture.MEAL)
        lines = vulture.meal(self.gd)
        self.assertIn("restored as after a full rest", lines[0])
        self.assertEqual(self.xp(), [1000, 2000, 3000])  # (the XP is the game's, from Dinos's script)
        self.assertEqual(struct.unpack_from("<hh", self.m, jelly), (40, 30))
        self.assertEqual(self.m[jelly + game.CREATURE_STATUS], game.STATUS_OKAY)
        self.assertEqual(list(self.m[priest + 1:priest + 6]),
                         [self.gd.max_spell_slots(2, 2, level) for level in range(1, 6)])
        self.assertGreater(self.m[priest + 1], 0)
        self.assertEqual(vulture.meal(self.gd), [])  # (once)

    def test_a_refused_write_leaves_the_meal_due(self):
        """A write refused part way (the second member's HP): the flag and the first member's rest put
        back, and the next look feeds both, once (#1307)."""
        del self.gd.flag, self.gd.set_flag  # (the game's own flags, in the guest's memory)
        table = 0x9000
        self.addCleanup(setattr, game, "flags_pointer", game.flags_pointer)
        game.flags_pointer = lambda gd: table
        self.m[table:table + game.FLAG_COUNT // 8 + 1] = bytes(game.FLAG_COUNT // 8 + 1)
        at = [CREATURES + member * game.CREATURE_SIZE for member in range(2)]
        for member in range(2):
            struct.pack_into("<h", self.m, SHEETS + member * game.SHEET_SIZE + game.SHEET_MAX_HP, 40)
            struct.pack_into("<h", self.m, at[member], 3)
        self.gd.set_flag(vulture.MEAL)
        was, write = bytes(self.m), self.gd.guest.write

        def refuse(addr, data):
            if addr == at[1]:
                raise WriteRefused("refused")
            write(addr, data)

        self.gd.guest.write = refuse
        with self.assertRaises(WriteRefused):
            vulture.meal(self.gd)
        self.assertEqual(bytes(self.m), was)
        self.gd.guest.write = write
        self.assertIn("restored as after a full rest", vulture.meal(self.gd)[0])
        self.assertEqual([struct.unpack_from("<h", self.m, a)[0] for a in at], [40, 40])
        self.assertEqual(vulture.meal(self.gd), [])

    def test_only_while_talking_with_him(self):
        """MEAL read while a game loads (anything, for a moment), or anywhere but his talk in the
        pens: no reward, and none marked given."""
        self.flags.add(vulture.MEAL)
        for region, talking in ((vulture.PENS, None), (vulture.PENS, "Kalzith"), (0x2A, "Dinos")):
            self.region, self.talking = region, talking
            self.assertEqual(vulture.meal(self.gd), [])
        self.assertNotIn(vulture.EATEN, self.flags)
        self.assertEqual(self.xp(), [1000, 2000, 3000])
        self.region, self.talking = vulture.PENS, "Dinos"
        self.assertIn("restored as after a full rest", vulture.meal(self.gd)[0])

    def test_the_dead_get_none(self):
        self.m[CREATURES + game.CREATURE_STATUS] = vulture.STATUS_DEAD
        self.flags.add(vulture.MEAL)
        self.assertNotIn("Dag", vulture.meal(self.gd)[0])

    def test_eaten_by_the_party(self):
        """Used on a party member (the cooked vulture, item 70, on object 0x30, as DSCLOG asks):
        the Loader leaves it to the game, with no message of its own."""
        log = self.log
        table = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
        struct.pack_into("<Bh", self.m, table + 0x30 * 3, 2, 1)
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_USE_ITEM, ITEM)
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_USE_WHO, 0x30)
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_USE_SEQ, 1)
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_HDR_OFF, 0)
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_PICK_OFF, 0x600)
        set_clock(log, 5000)
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_PICK_SOUND, 141)
        log._answer_use()
        self.assertEqual(struct.unpack_from("<H", self.m, HDR + dicelog.TSR_USE_TAKEN)[0], 0)
        self.assertEqual(struct.unpack_from("<H", self.m, HDR + dicelog.TSR_PICK_SOUND)[0], 0xFFFF)  # (no purse's sound)
        self.assertEqual(bytes(self.m[HDR + 0x600:HDR + 0x700]), bytes(0x100))

    def test_pick_sound(self):
        """A thing or the coins lifted: the purse's sound with the text (PICK_SOUND); a weapon
        worth the quest's XP: no purse's sound (DSCLOG plays the quest's with the XP); nothing
        lifted: none."""
        from dsloader import pickpocket, sounds
        log = self.log
        def sound(result):
            log._write_xp(result)
            return struct.unpack_from("<HH", self.m, HDR + dicelog.TSR_XP_WHO)[0], \
                struct.unpack_from("<H", self.m, HDR + dicelog.TSR_PICK_SOUND)[0]
        self.assertEqual(sound(pickpocket.Attempt("Dag lifts Bag.", [], lifted=True)), (0xFFFF, sounds.PICK_SOUND))
        self.assertEqual(sound(pickpocket.Attempt("Dag lifts a sword.", [], xp_to=0, xp=200, lifted=True)),
                         (0, 0xFFFF))  # (DSCLOG's GIVE_XP: the quest's sound, with the XP)
        self.assertEqual(sound(pickpocket.Attempt("Dag fumbles.", [])), (0xFFFF, 0xFFFF))
        self.assertEqual(sound(None), (0xFFFF, 0xFFFF))

    def ask(self, item, rec):
        """DSCLOG asks about ITEM (REC; None: not an item) used on object 0x30, Dinos: the lines,
        and the reply's text."""
        log = self.log
        if rec is not None:
            self.m[ITEMS + item * game.ITEM_SIZE:ITEMS + (item + 1) * game.ITEM_SIZE] = rec
        table = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
        struct.pack_into("<Bh", self.m, table + 0x30 * 3, 2, DINOS)
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_USE_ITEM, item)
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_USE_WHO, 0x30)
        seq = struct.unpack_from("<H", self.m, HDR + dicelog.TSR_USE_SEQ)[0] + 1
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_USE_SEQ, seq)
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_HDR_OFF, 0)
        struct.pack_into("<H", self.m, HDR + dicelog.TSR_PICK_OFF, 0x600)
        lines = log._answer_use()
        return lines, bytes(self.m[HDR + 0x600:HDR + 0x700]).split(b"\0")[0].decode("cp437")

    def test_fighting_is_the_games_flag(self):
        """A fight is on while the game's own test says so (game.fight_on, the fight state's +19h,
        as its rest's): not for the minutes after it, as when only the game clock was looked at
        (it hardly moves outside fights: Dinos wouldn't take the vulture until the party rested),
        nor with IN_COMBAT alone, which stays up while the party walks spread out."""
        log = self.log
        set_clock(log, 5000)
        log._round_time = 4990  # (a round a moment ago, by the clock)
        struct.pack_into("<H", self.m, DS * 16 + game.IN_COMBAT, 1)
        set_fight(self.m, 0)
        self.assertFalse(log._fighting())
        set_fight(self.m, 1)
        self.assertTrue(log._fighting())

    def test_no_pockets_picked_in_a_fight(self):
        """The Pick Pockets button's pick (PICKED_BY and the thief) does nothing in a fight; out of
        one, that thief tries."""
        set_fight(self.m, 1)
        lines, text = self.ask(dicelog.PICKED_BY + 2, None)
        self.assertEqual((lines, text), ([pickpocket.NOT_IN_A_FIGHT], pickpocket.NOT_IN_A_FIGHT))
        self.assertEqual(struct.unpack_from("<H", self.m, HDR + dicelog.TSR_USE_TAKEN)[0], 1)
        set_fight(self.m, 0)
        tried = []
        real = pickpocket.attempt
        pickpocket.attempt = lambda gd, picked, **kw: tried.append(kw) or pickpocket.Attempt("tried", [])
        try:
            lines, text = self.ask(dicelog.PICKED_BY + 2, None)
        finally:
            pickpocket.attempt = real
        self.assertEqual((text, tried), ("tried", [{"who": DINOS, "thief": 2, "bright": set()}]))

    def test_tools_do_nothing(self):
        """Thieves' Tools an earlier version gave, used on someone: the game's own doing (no pick)."""
        lines, text = self.ask(71, tools.ITEM)
        self.assertEqual((lines, text), ([], ""))
        self.assertEqual(struct.unpack_from("<H", self.m, HDR + dicelog.TSR_USE_TAKEN)[0], 0)


if __name__ == "__main__":
    unittest.main()
