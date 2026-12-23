"""quiver.py: the arrows a party archer has left floating over it after a shot."""

import struct
import unittest

from dsloader import game, quiver, weaponchoice

ARROWS, STONES = 62, 63


def stack(slot: int, count: int, kind: int = ARROWS, name: int = 0x36, plus: int = 0) -> bytearray:
    rec = bytearray(game.ITEM_SIZE)
    struct.pack_into("<H", rec, weaponchoice.ITEM_COUNT, count)
    struct.pack_into("<H", rec, game.ITEM_TYPE, kind)
    struct.pack_into("<H", rec, game.ITEM_NAME, name)
    rec[game.ITEM_PLUS] = plus
    rec[game.ITEM_SLOT] = slot
    return rec


BOW = stack(weaponchoice.MISSILE_SLOT, 0, kind=1, name=1)
CHATKCHA = stack(weaponchoice.MISSILE_SLOT, 0, kind=2, name=2)  # (thrown: no ammunition)


class FakeGd:
    """A member's items by number, and the counts written."""

    sequel = False

    def __init__(self, items):
        self.items = dict(items)

    def _worn(self, member):
        return [(index, bytes(rec), b"") for index, rec in self.items.items()]

    def creature_name(self, member):
        return "Ester"

    def item_type_record(self, rec):
        """The type's first word: SHOOTS_AMMO for the bow alone."""
        kind = struct.unpack_from("<H", rec, game.ITEM_TYPE)[0]
        return bytes([quiver.SHOOTS_AMMO if kind == 1 else 0x02, 0])

    def item_label(self, rec, typ):
        return "Wooden Arrows" if struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] == ARROWS else "Sling Stones"


class LabelTests(unittest.TestCase):
    def test_left(self):
        """What the quiver holds, after a shot (the pack's arrows aren't counted: they can't be shot
        until readied); "Out of arrows" at none, the kind named by the stack last shot from when the
        game has taken the quiver's away."""
        gd = FakeGd({10: BOW, 18: stack(weaponchoice.AMMO_SLOT, 17), 30: stack(20, 68)})
        self.assertEqual(quiver.left_label(gd, 2), "Arrows: 17 left")
        gd = FakeGd({10: BOW, 18: stack(weaponchoice.AMMO_SLOT, 0)})
        self.assertEqual(quiver.left_label(gd, 2), "Out of arrows")
        gd = FakeGd({10: BOW})
        self.assertEqual(quiver.left_label(gd, 2, bytes(stack(weaponchoice.AMMO_SLOT, 0))), "Out of arrows")
        self.assertEqual(quiver.left_label(gd, 2, bytes(stack(weaponchoice.AMMO_SLOT, 0, kind=STONES))), "Out of stones")
        self.assertIsNone(quiver.left_label(FakeGd({18: stack(weaponchoice.AMMO_SLOT, 3)}), 2))  # (no bow)
        self.assertIsNone(quiver.left_label(gd, 7))  # (a monster)
        self.assertIsNone(quiver.left_label(FakeGd({10: CHATKCHA}), 2))  # (thrown: not "Out of arrows")

    def test_loaded(self):
        """A bow shoots with ammunition in the quiver, not from a stack of none (issue #1368), with one in
        the pack alone or with no stack; a thrown weapon always can."""
        for left, can in ((17, True), (1, True), (0, False)):
            self.assertEqual(quiver.loaded(FakeGd({10: BOW, 18: stack(weaponchoice.AMMO_SLOT, left)}), 2), can, left)
        sequel = FakeGd({10: BOW, 18: stack(weaponchoice.AMMO_SLOT, 0)})
        sequel.sequel = True  # (Wake of the Ravager shoots from a stack of none)
        self.assertTrue(quiver.loaded(sequel, 2))
        self.assertFalse(quiver.loaded(FakeGd({10: BOW, 30: stack(20, 68)}), 2))
        self.assertFalse(quiver.loaded(FakeGd({10: BOW}), 2))
        self.assertTrue(quiver.loaded(FakeGd({10: CHATKCHA}), 2))
        self.assertTrue(quiver.loaded(FakeGd({10: CHATKCHA, 18: stack(weaponchoice.AMMO_SLOT, 0)}), 2))

    def test_a_name_in_the_singular(self):
        """Wake of the Ravager's arrows are named "Arrow": the label says "Arrows" all the same."""
        class Sequel(FakeGd):
            def item_label(self, rec, typ):
                return "Arrow"
        gd = Sequel({10: BOW, 18: stack(weaponchoice.AMMO_SLOT, 24)})
        self.assertEqual(quiver.left_label(gd, 2), "Arrows: 24 left")
        gd = Sequel({10: BOW, 18: stack(weaponchoice.AMMO_SLOT, 0)})
        self.assertEqual(quiver.left_label(gd, 2), "Out of arrows")


if __name__ == "__main__":
    unittest.main()
