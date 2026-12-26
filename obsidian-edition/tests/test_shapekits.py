"""shapekits.py: the druid's forms by level, the day's changes, the healing and what each druid kit makes of
them. The numbers are written out here as the owner settled them (2026-12-26)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import beastforms, game, kitpages, kits, shapekits as sk  # noqa: E402

SHIFTER, WARDEN, LIFE = (kits.SHAPESHIFTER,), (kits.GROVE_WARDEN,), (kits.LIFEBINDER,)
AVENGER, SEER, FURY = (kits.AVENGER,), (kits.WASTE_SEER,), (kits.WILD_FURY,)
EVERY = ((), SHIFTER, WARDEN, LIFE, AVENGER, SEER, FURY)


def sheet(classes, levels, race=1, kit=0):
    out = bytearray(game.SHEET_SIZE)
    out[game.SHEET_RACE], out[kitpages.KIT_BYTE] = race, kit
    out[game.SHEET_CLASSES:game.SHEET_CLASSES + len(classes)] = bytes(classes)
    out[game.SHEET_LEVELS:game.SHEET_LEVELS + len(levels)] = bytes(levels)
    return bytes(out)


class ShapeshiftTests(unittest.TestCase):
    def test_forms(self):
        """Wyvern at 7, mastyrial at 12, fire drake at 17; a Shapeshifter's jaguar from 2 to 6, then the same."""
        want = [None] * 7 + ["wyvern"] * 5 + ["mastyrial"] * 5 + ["fire drake"] * 4
        for kids in EVERY:
            jaguar = kids == SHIFTER
            for wake in (True, False):
                self.assertEqual([sk.form(level, kids, wake) for level in range(21)],
                                 [None if name is None else name if wake or name != "fire drake" else "mastyrial"
                                  for name in (want[:2] + ["jaguar"] * 5 + want[7:] if jaguar else want)])

    def test_a_copy_without_the_beasts(self):
        """Wake of the Ravager with no Shattered Lands beside it: the jaguar where the wyvern and the mastyrial would be."""
        shown = {"jaguar", "fire drake"}
        self.assertEqual([sk.form(level, (), True, shown) for level in (6, 7, 12, 17)], [None, "jaguar", "jaguar", "fire drake"])
        self.assertEqual([sk.form(level, SHIFTER, True, shown) for level in (1, 2, 12)], [None, "jaguar", "jaguar"])
        self.assertIsNone(sk.form(12, (), True, {"fire drake"}))

    def test_every_form_has_its_picture(self):
        self.assertEqual({sk.JAGUAR} | {name for _, name in sk.FORMS}, set(beastforms.WAKE_FORMS))
        self.assertEqual({sk.JAGUAR} | {name for level, name in sk.FORMS if level < 17}, set(beastforms.SL_FORMS))

    def test_druid_level(self):
        """The druid class's own level, in any place; a human's earlier one asleep until it is passed; no druid none."""
        self.assertEqual(sk.druid_level(sheet((6,), (7,))), 7)
        self.assertEqual(sk.druid_level(sheet((5, 9), (4, 6), race=kitpages.HALF_ELF)), 4)
        self.assertEqual(sk.druid_level(sheet((12, 9, 8), (5, 6, 8), race=kitpages.THRI_KREEN)), 8)
        self.assertEqual([sk.druid_level(sheet((9, 5), (level, 7))) for level in (6, 7, 8)], [0, 0, 7])
        self.assertEqual(sk.druid_level(sheet((9, 1), (7, 7))), 0)

    def test_changes_a_day(self):
        self.assertEqual([(sk.changes_a_day(k, True), sk.changes_a_day(k, False)) for k in EVERY],
                         [(3, 3), (6, 6), (2, 2), (3, 3), (3, 3), (4, 2), (3, 3)])
        self.assertEqual([(sk.may_change(k, True), sk.may_change(k, False)) for k in EVERY],
                         [(True, k != WARDEN) for k in EVERY])

    def test_shapeshifter(self):
        """Its change free; stuck on a save against spells failed from the day's 4th change on, each earlier
        failure 1 off the roll; nobody else ever."""
        for kids in EVERY:
            self.assertEqual(sk.free_change(kids), kids == SHIFTER)
            self.assertEqual([sk.sticks(kids, change, 1, 15, 0) for change in range(1, 7)],
                             [False] * 3 + [kids == SHIFTER] * 3)
        self.assertEqual([sk.sticks(SHIFTER, 4, roll, 15, 0) for roll in (14, 15, 20)], [True, False, False])
        self.assertEqual([sk.sticks(SHIFTER, 6, roll, 15, 2) for roll in (15, 16, 17)], [True, True, False])

    def test_healing(self):
        """10 to 60% of the hit points lost; a Lifebinder 20 to 70%, a Wilderness Avenger 5 to 30%."""
        dice = range(1, sk.HEAL_DIE + 1)
        self.assertEqual([sk.heal_percent(LIFE, d) for d in dice], [20, 30, 40, 50, 60, 70])
        self.assertEqual([sk.heal_percent(AVENGER, d) for d in dice], [5, 10, 15, 20, 25, 30])
        for kids in ((), SHIFTER, WARDEN, SEER, FURY):
            self.assertEqual([sk.heal_percent(kids, d) for d in dice], [10, 20, 30, 40, 50, 60])
        self.assertEqual((sk.healed((), 6, 10, 60), sk.healed(LIFE, 6, 10, 60), sk.healed(AVENGER, 6, 10, 60)), (30, 35, 15))
        self.assertEqual((sk.healed((), 1, 51, 60), sk.healed((), 6, 60, 60), sk.healed((), 6, 70, 60)), (0, 0, 0))
        self.assertTrue(all(sk.healed(LIFE, d, hp, 97) + hp <= 97 for d in dice for hp in range(98)))


if __name__ == "__main__":
    unittest.main()
