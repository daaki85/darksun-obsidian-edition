"""Kurzak's weapons for a bribed party with a broken one (kurzakweapons.py): the reply in his menu, his
lists, prices and lines; and, with the game's files, his whole talk and the weapons he hands over."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dataitems, game, gff, gpl, icons, itemwatch, kurzakweapons as k, specialize, weaponchoice
from dsloader.kalzith import BEGIN, _Script

FIELDS = bytes(7) + b"\x13" + bytes(64) + b"\x12" + bytes(16)  # (an item's value and picture take a value)
SL = os.environ.get("DSUN_SL", "")
MENU_SHOWS = 10  # the replies a talk's menu can show


def talk(last=k.GOODBYE) -> bytes:
    """A talk laid out as his: a loop round the menu while local 0 is 0, the answers as subroutines."""
    s = _Script()
    s.op(BEGIN)
    s.op(0x16, ("n", 1), ("var", 14, 5))
    s.label("loop")
    s.op(0x18, ("expr", [("var", 0x8E, 0), "==", ("n", 0)]))
    s.op(0x63, ("label", "out"))
    s.op(0x48, {"before": [], "title": ("var", 0x86, 1), "replies": [
        {"text": ("str", k.FIRST), "goto": ("label", "help"), "if": ("var", 0x8E, 5), "before": [], "after": []},
        {"text": last, "goto": ("label", "bye"), "if": ("n", 1), "before": [], "after": []}]})
    s.op(0x64, ("label", "loop"))
    s.label("out")
    s.op(0x15)
    s.label("help")
    s.op(0x4F, ("n", 115), ("str", "Just get moving. "))
    s.op(0x15)
    s.label("bye")
    s.op(0x16, ("n", 1), ("var", 14, 0))
    s.op(0x15)
    return s.bytes(end=False)


def menus(script: bytes, fields: bytes = FIELDS):
    return [o.args[0]["replies"] for o in gpl.decode(script, fields) if o.code == k.MENU]


def words(reply) -> str:
    return reply["text"][1]


class SaleTests(unittest.TestCase):
    def setUp(self):
        self.script = talk()
        self.out = k.with_sale(self.script, FIELDS, self.script)
        self.menus = menus(self.out)

    def test_reply_before_goodbye(self):
        """The reply is his menu's last but the goodbye, and is shown to a bribed party with a broken weapon."""
        menu = next(m for m in self.menus if len(m) == 3)
        self.assertEqual([m["text"] for m in menu], [("str", k.FIRST), ("str", k.ASK), k.GOODBYE])
        shown = str(menu[1]["if"])
        for part in (("var", 0x8D, k.BRIBED), ("var", 0x8E, k.REFUSED), (k.KIND, 4, ("n", -k.BROKEN)), (k.VALUE, 4, ("n", 0))):
            self.assertIn(str(part), shown)

    def test_another_menu_left_alone(self):
        other = talk(("str", "Farewell."))
        self.assertEqual(k.with_sale(other, FIELDS, other), other)

    def test_every_reply_can_be_chosen(self):
        """A menu shows ten replies and no more: one past it could never be picked. The way out is each
        list's last, flush left; the rest have two spaces in front and fit a line."""
        ours = [m for m in self.menus if m[-1]["text"] in (("str", k.NEVER_MIND), ("str", k.NO))]
        self.assertGreater(len(ours), 3)
        for menu in ours:
            self.assertLessEqual(len(menu), MENU_SHOWS)
            for reply in menu[:-1]:
                self.assertRegex(words(reply), r"^  \S.{0,45}$")

    def test_the_kinds_that_break(self):
        """Each kind once, with its materials; no kind that never breaks."""
        offered = [name for _, name in k.KINDS + k.OTHER_KINDS]
        self.assertEqual(len(offered), len(set(offered)))
        self.assertEqual(set(offered), {name for name in specialize.KINDS if k.weapons(name)})
        for name in offered:
            materials = [w.material for w in k.weapons(name)]
            self.assertEqual(len(materials), len(set(materials)), name)

    def test_prices(self):
        """Twice a merchant's price, and never under the flask's 40."""
        price = lambda name: [w.price for w in k.weapons(name)]
        self.assertEqual(price("long sword"), [90, 150])
        self.assertEqual(price("two-handed sword"), [200, 300])
        self.assertEqual(price("dagger"), [40, 40, 40])
        self.assertEqual(price("lotulis"), [40, 60])

    def test_the_broken_one_told_from_a_stone_pick(self):
        """The pick he sells is the Loader's own object, not the broken weapon's; with a pick about that still has
        that one (a saved game's), he leaves the broken one."""
        self.assertEqual([w.object for w in k.weapons("pick")], [icons.STONE_PICK])
        self.assertNotIn(k.BROKEN, [w.object for _, name in k.KINDS + k.OTHER_KINDS for w in k.weapons(name)])
        self.assertGreater(k.PICK_VALUE, 0)
        self.assertIn(str((k.VALUE, 4, ("n", k.PICK_VALUE))), str(k.NO_PICK))

    def test_his_taking_it_is_no_loss(self):
        """The missing-item watch writes no report about a broken weapon that goes."""
        was = game.ItemSeen(5, 0, "Cilla", None, "Broken Weapon", game.BROKEN_ITEM_TYPE, bytes(game.ITEM_SIZE), b"")
        self.assertTrue(itemwatch.ordinary_loss(was, b"\x01" * game.ITEM_SIZE, False, False))


@unittest.skipUnless(os.path.isfile(os.path.join(SL, "GPLDATA.GFF")), "needs the game (DSUN_SL)")
class GameFileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def read(name):
            with open(os.path.join(SL, name), "rb") as f:
                return f.read()
        cls.scripts, cls.fields = gpl.load_scripts(read("GPLDATA.GFF"))
        cls.objects = gff.read_gff(read("SEGOBJEX.GFF"))

    def test_his_own_talk(self):
        """His talk takes the reply, still decodes, fits the game's script buffer and keeps its menus
        to what they can show."""
        key = ("GPL ", k.SCRIPT)
        out = k.script_chunks(self.scripts, self.fields, {})[key]
        self.assertLessEqual(len(out), 0x2E00 - 400)
        self.assertTrue(any(words(r) == k.ASK for m in menus(out, self.fields) for r in m))
        for op in gpl.decode(self.scripts[key], self.fields):
            for local in range(k.REFUSED, k.REFUSED + 1):
                self.assertNotIn(str(("var", 142, local)), str(op))
                self.assertNotIn(str(("var", 14, local)), str(op))

    def test_the_pick_is_the_loaders(self):
        self.assertFalse([key for key in self.objects if key[1] == icons.STONE_PICK])
        made = k.object_chunks(self.objects, {})
        self.assertIn(("RDFF", icons.STONE_PICK), made)
        rec = dataitems.records(made["RDFF", icons.STONE_PICK])[0][0].data
        self.assertEqual(struct.unpack_from("<h", rec)[0], -icons.STONE_PICK)
        for _, name in k.KINDS + k.OTHER_KINDS:
            for w in k.weapons(name):
                self.assertTrue(("RDFF", w.object) in made or ("RDFF", w.object) in self.objects, name)

    def test_the_broken_weapons_object_is_the_games(self):
        """Object 1210 is the game's Broken Weapon and no weapon of the Loader's has it."""
        rec = dataitems.records(self.objects["RDFF", k.BROKEN])[0][0].data
        self.assertEqual(struct.unpack_from("<H", rec, game.ITEM_TYPE)[0], game.BROKEN_ITEM_TYPE)
        plain = list(weaponchoice.PLAIN) + [w for others in weaponchoice.OTHERS.values() for w in others]
        self.assertNotIn(0x10000 - k.BROKEN, [w[2] for w in plain])


if __name__ == "__main__":
    unittest.main()
