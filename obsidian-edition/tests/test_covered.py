"""A held thing used on what stands behind somebody (covered.py): which things get an empty label, where, and when."""

import struct
import unittest

from dsloader import covered, game, hover, labels, targeting, usable
from tests.test_usable import DS, FOUNTAIN, Font, HDR, ITEMS, LOAD, POT, slot, world

POINTER_THING, HELD_ITEM = 523, 9


def holding(ident=-30119, on=FOUNTAIN, box=(1093, 667, 14, 13), feet=(1100, 680), fight=False):
    """The map of test_usable with a thing of id IDENT on the pointer and the picture of ON at BOX (left, top, wide,
    high), its feet at FEET."""
    gd = world(fight)
    m, ds = gd.guest.mem, DS * 16
    struct.pack_into("<HH", m, ds + covered.HELD_THING, POINTER_THING, 0)
    struct.pack_into("<Bh", m, (LOAD + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF + POINTER_THING * 3,
                     game.THING_ITEM, HELD_ITEM)
    struct.pack_into("<h", m, ITEMS + HELD_ITEM * game.ITEM_SIZE, ident)
    struct.pack_into("<H", m, ds + hover.ON_MAP, 1)
    at = ds + targeting.MAP_THINGS + on * 32
    m[at + hover.MAP_FLAGS] = hover.MAP_SHOWN
    struct.pack_into("<hh", m, at + hover.MAP_LEFT, box[0], box[1])
    struct.pack_into("<bb", m, at + hover.MAP_WIDTH, box[2], box[3])
    struct.pack_into("<hh", m, at + targeting.MAP_FEET, *feet)
    m[at + hover.MAP_PICTURE:at + hover.MAP_PICTURE + 2] = b"\1\0"
    return gd


def look(gd, now=1.0, alt=False, lab=None, cov=None):
    lab, cov = lab or labels.Labels(), cov or covered.Covered()
    cov.update(gd, HDR, lab, now, alt)
    return lab, cov


def up(gd):
    return [n for n in range(labels.SLOTS) if slot(gd, n)[0]]


class Covered(unittest.TestCase):
    def test_an_empty_label_over_what_the_held_thing_works_on(self):
        gd = holding()
        lab, _ = look(gd)
        self.assertEqual(up(gd), [0])
        s = slot(gd, 0)
        width, height, above = s[1:4]
        self.assertEqual((width, height, struct.unpack_from("<H", s, 6)[0]), (14, 11, FOUNTAIN))
        self.assertFalse(any(s[8:]))  # (nothing to see)
        self.assertEqual(labels.place((100, 180), (width, height), above), (93, 168))  # (inside the picture's 167 to 180)
        self.assertEqual(gd.guest.read(labels.slots_at(gd.guest, HDR) + labels.CLICK, 1), b"\1")
        self.assertFalse(lab.named())

    def test_the_held_one_is_the_first_of_the_two(self):
        gd = holding(ident=-1250, on=POT)
        self.assertEqual(usable.used_with(gd, -1250), set())
        self.assertEqual(usable.used_with(gd, -30119), {-1250})
        self.assertEqual(usable.used_with(gd, -2049), set())  # (a use trigger, not a use-with)
        look(gd)
        self.assertEqual(up(gd), [])

    def test_nothing_else(self):
        """Another thing held; nothing held; a fight; a window up; Alt; a picture too large, off its feet, or up where a
        label would be moved."""
        self.assertEqual(up_after(holding(ident=-1095)), [])
        gd = holding()
        struct.pack_into("<h", gd.guest.mem, DS * 16 + covered.HELD, -1)
        self.assertEqual(up_after(gd), [])
        self.assertEqual(up_after(holding(fight=True)), [])
        gd = holding()
        struct.pack_into("<H", gd.guest.mem, DS * 16 + hover.ON_MAP, 2)
        self.assertEqual(up_after(gd), [])
        gd = holding()
        look(gd, alt=True)
        self.assertEqual(up(gd), [])
        self.assertEqual(up_after(holding(box=(1080, 640, 40, 40))), [])
        self.assertEqual(up_after(holding(box=(1100, 680, 14, 13))), [])
        self.assertEqual(up_after(holding(box=(1093, 520, 14, 13), feet=(1100, 533))), [])

    def test_taken_off(self):
        """The thing laid down, and Alt's names in its place."""
        gd = holding()
        lab, cov = look(gd)
        struct.pack_into("<h", gd.guest.mem, DS * 16 + covered.HELD, -1)
        look(gd, 1.01, lab=lab, cov=cov)
        self.assertEqual(up(gd), [])
        self.assertEqual(gd.guest.read(labels.slots_at(gd.guest, HDR) + labels.CLICK, 1), b"\0")
        struct.pack_into("<h", gd.guest.mem, DS * 16 + covered.HELD, 0)
        look(gd, 1.02, lab=lab, cov=cov)
        self.assertEqual(up(gd), [0])
        lab.font = Font()
        lab.names(gd.guest, HDR, [(FOUNTAIN, "Fountain", (255, 236, 170), 12)], 1.03)
        self.assertEqual(lab.named(), {FOUNTAIN: 12})
        self.assertEqual(up(gd), [0])
        self.assertTrue(any(slot(gd, 0)[8:]))

    def test_kept_up_and_left_to_run_out(self):
        gd = holding()
        lab, cov = look(gd)
        number = slot(gd, 0)[0]
        for tenth in range(1, 30):
            look(gd, 1.0 + tenth / 10, lab=lab, cov=cov)
            lab.tick(gd.guest, HDR, 1.0 + tenth / 10)
        self.assertEqual(slot(gd, 0)[0], number)  # (the same label: not written again)
        lab.tick(gd.guest, HDR, 9.0)
        self.assertEqual(up(gd), [])


def up_after(gd):
    look(gd)
    return up(gd)


if __name__ == "__main__":
    unittest.main()
