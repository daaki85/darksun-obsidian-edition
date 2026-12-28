"""Uses for the Sword Blank, a skull, Degula's Tear (leftovers.py) and Kel's Dreaming Eye (the Collapsed
Tunnel's layout): with the game's files, each talk as the player gets it; Shadowseeker +2 in both games."""

import json
import os
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import arms, game, gff, gpl, icons, itemgate, itemwatch, kalzith, leftovers as l, messengers, npcitems, pensasks

SL = os.environ.get("DSUN_SL", "")
TUNNEL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "areas", "sl", "collapsed-tunnel.json")
MENU, MENU_SHOWS = 0x48, 10


DS, LOAD, LONGS, ITEMS = 0x5000, 0x1000, 0x60000, 0x70000


class Gd:
    """A game whose party has the item records ITEMS, its scripts' long numbers all 0 but the bit FORGED if it is set."""
    ds, load_seg = DS, LOAD

    def __init__(self, records, forged):
        self.ram, self.held, self.count = bytearray(0x80000), 0, len(records)
        self.guest = self
        struct.pack_into("<HH", self.ram, (LOAD + game.MONEY_SEG) * 16 + game.LIVE_LONGS, 0, LONGS >> 4)
        struct.pack_into("<HH", self.ram, DS * 16 + game.ITEMS_PTR, 0, ITEMS >> 4)
        self.ram[ITEMS:ITEMS + 20 * self.count] = b"".join(records)
        if forged:  # (long number 19's bit 27: the scripts' own mask)
            struct.pack_into("<I", self.ram, LONGS + 4 * messengers.LONG, 1 << 27)

    def read(self, at, size):
        return bytes(self.ram[at:at + size])

    def write(self, at, data):
        self.ram[at:at + len(data)] = data

    def record(self, i):
        return self.read(ITEMS + i * game.ITEM_SIZE, game.ITEM_SIZE)

    def party_items(self):
        return [game.ItemSeen(i, 0, "Cilla", None, "", struct.unpack_from("<H", self.record(i), game.ITEM_TYPE)[0],
                              self.record(i), b"") for i in range(self.count)]


class SwordTests(unittest.TestCase):
    def forge(self, gd):
        with patch.object(itemgate, "hold", lambda g: setattr(g, "held", g.held + 1)):
            l.forge(gd)

    def test_made_better_where_it_is(self):
        """The party's Shadowseeker gets a plus and its price, once, and nothing else of it changes; a plain
        short sword and another sword +1 are left alone."""
        old = arms.shadowseeker(npcitems.SWORD)
        other = bytearray(old)
        struct.pack_into("<H", other, game.ITEM_NAME, 1)
        records = [npcitems.SWORD, bytes(other), old]
        gd = Gd(records, True)
        self.forge(gd)
        self.assertEqual([gd.record(i) for i in (0, 1)], records[:2])
        new = gd.record(2)
        self.assertEqual((new[game.ITEM_PLUS], struct.unpack_from("<H", new, arms.ITEM_VALUE)[0]), (2, l.SWORD_2_VALUE))
        self.assertEqual({i for i in range(game.ITEM_SIZE) if old[i] != new[i]},
                         {game.ITEM_PLUS, arms.ITEM_VALUE, arms.ITEM_VALUE + 1})
        self.assertEqual(icons.which(old), icons.which(new))
        self.forge(gd)
        self.assertEqual((gd.record(2), gd.held), (new, 1))

    def test_not_before_his_work(self):
        old = arms.shadowseeker(npcitems.SWORD)
        gd = Gd([old], False)
        self.forge(gd)
        self.assertEqual((gd.record(0), gd.held), (old, 0))

    def test_icon_of_either(self):
        self.assertLess(l.SWORD_2_VALUE, 0x10000)
        self.assertEqual(icons.which(arms.magic(npcitems.SWORD, 1, arms.SWORD_NAME)), "Shadowseeker")
        self.assertEqual(icons.which(npcitems.SWORD), "Short Sword")

    def test_bits_are_free(self):
        """The bits kept in the messengers' second number are above the letters' own."""
        bits = {l.SKULL_GIVEN, l.WELL_CLEAN, l.WELL_THANKED, l.FORGED}
        self.assertEqual(len(bits), 4)
        self.assertTrue(all(word == messengers.WORD + 1 and 8 <= bit < 16 for word, bit in bits))


class ReplacedScriptTests(unittest.TestCase):
    def test_a_script_that_ends_there_is_left_alone(self):
        """#1538: the villagers' script replaced by one with nothing after the warning, or only a way out."""
        warning = gpl.encode_op((l.SAY, [("n", 98), ("str", l.VILLAGER_BAD)]))
        for after in (b"", b"\x19"):
            with self.subTest(after=after):
                script = warning + after
                self.assertEqual([op.code for op in gpl.decode(script, b"")], [l.SAY, *after])
                self.assertEqual(l.script_chunks({("GPL ", l.VILLAGER_SCRIPT): script}, b"", {}, False), {})


@unittest.skipUnless(os.path.isfile(os.path.join(SL, "GPLDATA.GFF")), "needs the game (DSUN_SL)")
class GameFileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(SL, "GPLDATA.GFF"), "rb") as f:
            raw = f.read()
        cls.stock, cls.fields = gpl.load_scripts(raw)
        cls.made = kalzith.script_chunks(raw)
        cls.no_arms = kalzith.script_chunks(raw, arms=False)
        with open(os.path.join(SL, "SEGOBJEX.GFF"), "rb") as f:
            cls.objects = gff.read_gff(f.read())

    def ops(self, number):
        return list(gpl.decode(self.made["GPL ", number], self.fields))

    def text(self, number, stock=False):
        ops = gpl.decode(self.stock["GPL ", number], self.fields) if stock else self.ops(number)
        said = "".join(o.args[1][1] for o in ops if o.code == l.SAY and o.args[1][0] == "str")
        return " ".join(said.split())

    def menu(self, number, ask):
        return next(o.args[0]["replies"] for o in self.ops(number)
                    if o.code == MENU and any(r["text"] == ("str", ask) for r in o.args[0]["replies"]))

    def test_every_script_changed_fits(self):
        for number in (l.ELLIAM_SCRIPT, l.GUARDIAN_SCRIPT, l.WELL_SCRIPT, l.VILLAGER_SCRIPT):
            self.assertLessEqual(len(self.made["GPL ", number]), pensasks.LONGEST)
            self.assertGreater(len(self.made["GPL ", number]), len(self.stock["GPL ", number]))

    def test_replies_before_the_way_out(self):
        for number, asks in ((l.ELLIAM_SCRIPT, l.ELLIAM_ASKS), (l.GUARDIAN_SCRIPT, l.GUARDIAN_ASKS)):
            menu = self.menu(number, asks[0].text)
            self.assertEqual(menu[-1]["text"], l.GOODBYE)
            self.assertEqual([r["text"][1] for r in menu[-1 - len(asks):-1]], [a.text for a in asks])
            # (the skull's two replies are never up together)
            self.assertLessEqual(len(menu) - (number == l.GUARDIAN_SCRIPT), MENU_SHOWS)
            for a in asks:
                self.assertRegex(a.text, r"^  \S.{0,45}$")

    def test_elliam(self):
        text = self.text(l.ELLIAM_SCRIPT)
        for line in (l.GOOD_METAL, l.NO_SWORD, l.GIVE_SWORD, l.AT_WORK, l.DONE, l.SUIT_YOURSELF):
            self.assertIn(line, text)
        shown = next(r["if"] for r in self.menu(l.ELLIAM_SCRIPT, l.ASK_BLANK) if r["text"] == ("str", l.ASK_BLANK))
        self.assertIn(str((l.KIND, 4, ("n", -l.BLANK))), str(shown))
        # he takes the blank alone, and knows Kurzak's sword by its picture and its price, never one he has made
        taken = [o.args[1] for o in self.ops(l.ELLIAM_SCRIPT) if o.code == l.TAKE and o.at >= len(self.stock["GPL ", 101])]
        self.assertEqual(taken, [("n", -l.BLANK)])
        self.assertIn(str((l.VALUE, 4, ("n", arms.SWORD_VALUE))), str(l.SWORD_1))

    def test_no_shadowseeker_no_smith(self):
        """With the magic arms off there is no Shadowseeker, and Elliam says nothing of a blank."""
        ops = gpl.decode(self.no_arms["GPL ", l.ELLIAM_SCRIPT], self.fields)  # (there for his gift alone: gifts.py)
        replies = [r["text"] for o in ops if o.code == MENU for r in o.args[0]["replies"]]
        self.assertFalse([a.text for a in l.ELLIAM_ASKS if ("str", a.text) in replies])
        self.assertIn(("GPL ", l.WELL_SCRIPT), self.no_arms)

    def test_the_games_items(self):
        """The four are quest items (type 60), whose going the item watch passes in silence."""
        from dsloader import worldgear
        for obj in (l.BLANK, *l.SKULLS, l.TEAR, 1601):
            rec = worldgear.game_object_item(self.objects, obj)
            self.assertEqual(struct.unpack_from("<h", rec)[0], -obj)
            self.assertIn(struct.unpack_from("<H", rec, game.ITEM_TYPE)[0], itemwatch.USED_UP)

    def test_well_and_villagers_keep_the_games_lines(self):
        for number in (l.WELL_SCRIPT, l.VILLAGER_SCRIPT):
            for line in (l.HANDHOLDS.strip(), l.VILLAGER_BAD):
                self.assertEqual(line in self.text(number, stock=True), line in self.text(number))
        for line in (l.BAD_WATER, l.DROP_TEAR, l.CLEANED, l.GOOD_WATER):
            self.assertIn(line, self.text(l.WELL_SCRIPT))
        for line in (l.VILLAGER_THANKS, l.VILLAGER_GOOD):
            self.assertIn(line, self.text(l.VILLAGER_SCRIPT))

    def test_question_about_bad_water_goes_with_the_warning(self):
        """What lets the party ask about the water is set only beside the warning, and only while it is bad."""
        opens = [o for o in self.ops(l.VILLAGER_SCRIPT) if o.code == 0x16 and o.args == [("n", 1), ("var", 14, 4)]]
        in_reach = [o for o in opens if o.at >= len(self.stock["GPL ", l.VILLAGER_SCRIPT])]
        self.assertEqual(len(in_reach), 1)


class WatcherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(TUNNEL) as f:
            layout = json.load(f)
        cls.talk = next(a["talk"] for a in layout["actors"] if "talk" in a)

    def nodes(self, text):
        """The nodes (numbered as the layout does, from 1) that a reply of these words leads to."""
        return {a["next"] for node in self.talk for a in node.get("answers", ()) if a["text"] == text}

    def line(self, start):
        """The number of the line that starts with these words."""
        found, = [i for i, node in enumerate(self.talk, 1) if node["text"].startswith(start)]
        return found

    def test_only_once_promised_and_with_the_eye(self):
        asks = [a for node in self.talk for a in node.get("answers", ()) if a["text"] == "  Would you look into the Dreaming Eye?"]
        promise = self.talk[self.line("Then listen. We keepers had a way around") - 1]
        for ask in asks:
            self.assertIn({"has": 1601}, ask["if"])
            self.assertIn("Promised", ask["if"])
        for node in self.talk:
            for a in node.get("answers", ()):
                if a.get("next") == self.line(promise["text"]):
                    self.assertIn({"set": "Promised"}, a["actions"])
        self.assertTrue(any(ask in promise["answers"] for ask in asks))  # (it can be shown as soon as the promise is made)
        self.assertEqual({a["next"] for a in asks}, {self.line("What, that? Hold it up to my lamp.")})

    def test_what_he_sees(self):
        """The sledge while the crawlway is shut, else his brother; each keeps the Eye and pays once."""
        shows = [a for node in self.talk for a in node.get("answers", ()) if a["text"] == "  You can have it. What do you see?"]
        self.assertEqual({a["next"] for a in shows}, {self.line("The last sledge, with its lamp still lit!"), self.line("My brother! He's got dirt"),
                                                      self.line("There's my brother, shouting")})
        for show in shows:
            self.assertEqual(show["actions"][0], {"take": 1601})
            self.assertEqual(show["actions"][-1], {"xp": 1500})

    def test_the_order_can_be_asked_for_again(self):
        """The way on is a reply after the first look, and on every later visit until the crawlway is open."""
        look = self.talk[self.line("What, that? Hold it up to my lamp.") - 1]
        self.assertIn({"set": "Saw the sledge"}, look["answers"][0]["actions"])
        first = self.line("The west one in the north hall!")
        back = self.talk[self.line("I still haven't heard those stones open.") - 1]
        self.assertTrue(any(a.get("next") == first and "Saw the sledge" in a.get("if", ()) for a in back["answers"]))
        self.assertEqual(self.nodes("  Where does it go next?"), {self.line("Down the road to the lamp before the bend.")})


if __name__ == "__main__":
    unittest.main()
