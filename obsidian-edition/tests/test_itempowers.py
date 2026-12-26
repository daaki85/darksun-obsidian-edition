"""The wide item box's rows of what an item does (dsloader.itempowers), both games' records."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsloader import game, itempowers, ravager, ravlog, spellarrows  # noqa: E402

FINGER, NECK, CHEST = 7, 1, 2  # (any slot but the hand's, the quiver's, the cloak's and none)
QUIVER, BOW = 11, 12
BETTER_RING = "With another", "Only the better ring counts"


class Data:
    SPELLS = {1: ("Resist Fire", 5), 2: ("Fireball", 4), 3: ("prot'n from normal missiles", 5), 4: ("Monster Summoning Iii", 4),
              5: ("Displacement", 5), 6: ("Bless", 5), 325: ("Friends", 4), 8: ("Invisibility", 5), 9: ("Invisibility to Undead", 5)}

    def spell_name(self, spell):
        return self.SPELLS.get(spell, ("?", 0))[0]

    def spell_record(self, spell):
        return bytes((self.SPELLS.get(spell, ("?", 0))[1],)) + bytes(31)


def item(item_type, name=1, power=0, charges=0, plus=0, obj=30000):
    rec = bytearray(game.ITEM_SIZE)
    struct.pack_into("<h", rec, 0, -obj)
    struct.pack_into("<H", rec, game.ITEM_TYPE, item_type)
    struct.pack_into("<H", rec, game.ITEM_NAME, name)
    rec[game.ITEM_POWER:game.ITEM_POWER + game.POWER_BYTES] = power.to_bytes(game.POWER_BYTES, "little")
    rec[itempowers.CHARGES] = charges
    struct.pack_into("b", rec, game.ITEM_PLUS, plus)
    return bytes(rec)


def kind(slot=FINGER, material=0):
    typ = bytearray(game.ITEM_TYPE_SIZE)
    typ[8], typ[9] = material, slot
    return bytes(typ)


def rows(rec, typ=None, name="Thing", blurb=""):
    return itempowers.rows(Data(), rec, typ or kind(), name, blurb)


class BothGames:
    mod = staticmethod(int)
    ring, cloak, neck, scores = game.RING_TYPE, game.CLOAK_TYPE, 200, itempowers.SL_SCORES
    fire = 4  # (1 and Resist Fire's 3: the sequel's is 4)
    scrolls = (1400, "Teaches"), (1499, "Teaches"), (1500, "Casts")
    named, own_name, sequel = staticmethod(int), 401, False  # (a mod name's number, an area's item's, the game)

    def test_protection(self):
        """A ring's and a cloak's AC, which the games' box leaves out, before their saving throws."""
        self.assertEqual(rows(item(self.ring, plus=1)), [("AC bonus", "1, or none with magical armor"), ("Saving throws", "+1"), BETTER_RING])
        self.assertEqual(rows(item(self.cloak, plus=2), kind(itempowers.CLOAK)),
                         [("AC bonus", "2"), ("Saving throws", "+2"), ("Not with", "A shield, or armor that is metal or magical")])

    def test_robes(self):
        robe = self.mod(game.ROBE_TYPE)
        self.assertEqual(rows(item(robe, plus=1), kind(CHEST)), [itempowers.UNARMORED, ("Saving throws", "+1 against spells")])
        self.assertEqual(rows(item(self.mod(game.BRACERS_TYPE), plus=4)), [itempowers.UNARMORED])
        self.assertEqual(rows(item(robe, plus=2), kind(CHEST)),
                         [itempowers.UNARMORED, ("Saving throws", "+1"), ("Wizard", "+1 spell a day at each level you can cast, 1 to 3")])
        self.assertEqual(rows(item(robe, power=2, plus=2), kind(CHEST)),
                         [itempowers.UNARMORED, ("Saving throws", f"+1, or +{self.fire} against fire"), ("While worn", "Resist Fire: half damage from fire"),
                          ("Druid", "+1 Shapeshift a day")])

    def test_scores(self):
        """Every ability item: added up to 0Fh, from 10h on the least the score is."""
        for n, score in enumerate(game.ABILITY_NAMES):
            self.assertEqual(rows(item(self.neck, power=self.scores + n, charges=3), kind(NECK)), [(score, "+3")])
        self.assertEqual(rows(item(self.neck, power=self.scores, charges=24)), [("STR", "At least 24")])

    def test_spells(self):
        self.assertEqual(rows(item(self.neck, power=3)), [("Casts", "Fireball")])
        self.assertEqual(rows(item(self.neck, power=5)), [("Casts", "Monster Summoning III")])
        self.assertEqual(rows(item(self.neck, power=4)),
                         [("While worn", "Protection from Normal Missiles: missiles that aren't magical do no harm")])
        self.assertEqual(rows(item(self.neck, power=7), kind(0), "Pear", "fruit"), [("Eating it", "Bless")])
        self.assertEqual(rows(item(self.neck, power=7), kind(0), "Potion", "potion"), [("Drinking it", "Bless")])

    def test_scrolls(self):
        """The scrolls the game teaches from, by their objects, and those it casts."""
        for obj, does in self.scrolls:
            self.assertEqual(rows(item(self.neck, power=3, obj=obj), kind(0)), [(does, "Fireball")], obj)

    def test_a_name_gives_nothing(self):
        """What the area editor's item is called neither gives it a spell nor hides its own (issue #1810)."""
        for name in ("Chill Arrows", "Grappling hook", "Fine Bow", "Lead Gloves", "Bright"):
            self.assertEqual(rows(item(self.neck, name=self.own_name), kind(QUIVER), name), [], name)
            self.assertEqual(rows(item(self.neck, name=self.own_name, power=2), kind(NECK), name),
                             [("Saving throws", f"+{self.fire - 1} against fire"), ("While worn", "Resist Fire: half damage from fire")], name)
            self.assertEqual(rows(item(self.neck, name=self.own_name, power=3), kind(NECK), name), [("Casts", "Fireball")], name)

    def test_spell_arrows(self):
        for arrow in spellarrows.ARROWS:
            self.assertEqual(rows(item(self.neck, name=self.named(arrow.name)), kind(QUIVER), "?"), [("On a hit", arrow.spell_name)])

    def test_unseen(self):
        """Invisibility helps a saving throw against who can't see the wearer (issue #1813)."""
        self.assertEqual(rows(item(self.neck, power=9), kind(itempowers.CLOAK)),
                         [("Saving throws", itempowers.UNSEEN[self.sequel]), ("While worn", "Invisibility")])
        self.assertEqual(rows(item(self.neck, power=10))[0], ("Saving throws", itempowers.UNSEEN_UNDEAD[self.sequel]))

    def test_nothing_to_say(self):
        self.assertEqual(rows(item(self.neck)), [])
        self.assertEqual(rows(item(self.neck, power=3), kind(material=itempowers.SCENERY)), [])  # (a door)

    def test_the_block(self):
        rec = item(self.ring, plus=1)
        out = itempowers.block({itempowers.key(rec): rows(rec)})
        self.assertEqual((out[:4], struct.unpack_from("<H", out, 4)[0]), (b"PWR1", 1))
        self.assertEqual(struct.unpack_from("<HHHhh", out, 6), (self.ring, 1, 0, 0, 1))
        self.assertEqual(len(out), 6 + 10 + itempowers.ROWS * (itempowers.LABEL + itempowers.VALUE))
        self.assertEqual(out[16:30].rstrip(b"\0"), b"AC bonus")


class ShatteredLands(BothGames, unittest.TestCase):
    pass


class Ravager(BothGames, unittest.TestCase):
    mod = staticmethod(ravager.mod_type)
    ring, cloak, scores = ravlog.PROT_RING, ravlog.PROT_CLOAK, itempowers.RAV_SCORES
    fire = 5
    named, own_name, sequel = staticmethod(ravager.mod_name), 398, True
    scrolls = (31000, "Teaches"), (31199, "Teaches"), (31302, "Casts"), (31400, "Teaches")

    def setUp(self):
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)

    def test_fine_bow(self):
        """The Spellarcher's bow is one better to hit; the sequel's own box doesn't say so (issue #1809)."""
        self.assertEqual(rows(item(18, name=ravager.FINE_BOW_NAME), kind(BOW), "Fine Bow"), [("Hit", "+1")])
        self.assertEqual(rows(item(18, name=52), kind(BOW), "Bow"), [])

    def test_the_sequels_own(self):
        self.assertEqual(rows(item(self.neck, power=itempowers.RAV_MOVEMENT, charges=6)), [("Movement", "+6")])
        self.assertEqual(rows(item(self.neck, power=318), kind(0)), [("Reading it", "+1 WIS for good")])
        # (the mod's spells in the sequel have the scores' and Psionic Restore's numbers: on a scroll they are spells)
        self.assertEqual(rows(item(77, power=itempowers.RAV_RESTORE, obj=31195), kind(0)),
                         [("Teaches", "Friends")])
        self.assertEqual(rows(item(77, power=itempowers.RAV_RESTORE), kind(0)),
                         [("Casts", "Psionic Restore: all psionic strength back")])


class Words(unittest.TestCase):
    def test_every_text_fits(self):
        """No row's words are cut: the labels' 13 letters, the values' 95, plain ASCII."""
        for name, (saves, does) in itempowers.KEPT.items():
            whole = itempowers.WHOLE.get(name, name)
            self.assertLess(len(f"{whole}: {does}"), itempowers.VALUE, name)
            self.assertLess(len(saves), itempowers.VALUE)
            self.assertTrue((saves + does).isascii())
        for words in (*itempowers.UNSEEN.values(), *itempowers.UNSEEN_UNDEAD.values()):
            self.assertLess(len(words), itempowers.VALUE)
        for label in ("Saving throws", "Reading it", "With another", "Drinking it", "In a fight", "While worn", itempowers.AC):
            self.assertLess(len(label), itempowers.LABEL)


if __name__ == "__main__":
    unittest.main()
