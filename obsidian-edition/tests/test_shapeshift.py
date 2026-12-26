"""shapeshift.py: the druid's forms by level, the day's changes, the healing and what each druid kit makes of
them. The numbers are written out here as the owner settled them (2026-12-26)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import beastforms, game, kitpages, kits, shapeshift as ss  # noqa: E402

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
            self.assertEqual([ss.form(level, kids) for level in range(21)],
                             want[:2] + ["jaguar"] * 5 + want[7:] if jaguar else want)

    def test_every_form_has_its_picture(self):
        self.assertEqual({ss.JAGUAR} | {name for _, name in ss.FORMS}, set(beastforms.WAKE_FORMS))
        self.assertEqual({ss.JAGUAR} | {name for level, name in ss.FORMS if level < 17}, set(beastforms.SL_FORMS))

    def test_druid_level(self):
        """The druid class's own level, in any place; a human's earlier one asleep until it is passed; no druid none."""
        self.assertEqual(ss.druid_level(sheet((6,), (7,))), 7)
        self.assertEqual(ss.druid_level(sheet((5, 9), (4, 6), race=kitpages.HALF_ELF)), 4)
        self.assertEqual(ss.druid_level(sheet((12, 9, 8), (5, 6, 8), race=kitpages.THRI_KREEN)), 8)
        self.assertEqual([ss.druid_level(sheet((9, 5), (level, 7))) for level in (6, 7, 8)], [0, 0, 7])
        self.assertEqual(ss.druid_level(sheet((9, 1), (7, 7))), 0)

    def test_changes_a_day(self):
        self.assertEqual([(ss.changes_a_day(k, True), ss.changes_a_day(k, False)) for k in EVERY],
                         [(3, 3), (6, 6), (2, 0), (3, 3), (3, 3), (4, 2), (3, 3)])
        self.assertEqual([ss.may_change((), made, False) for made in range(5)], [True] * 3 + [False] * 2)
        # a Wasteland Seer with two made under a roof has two more once outside, and none back inside
        self.assertEqual([ss.may_change(SEER, made, False) for made in (1, 2, 3)], [True, False, False])
        self.assertEqual([ss.may_change(SEER, made, True) for made in (2, 3, 4)], [True, True, False])
        self.assertFalse(ss.may_change(WARDEN, 0, False))

    def test_shapeshifter_risk(self):
        """The save from the day's 4th change on, a Shapeshifter's alone; its change free."""
        self.assertEqual([ss.needs_save(SHIFTER, n) for n in range(1, 7)], [False] * 3 + [True] * 3)
        for kids in EVERY:
            self.assertEqual(ss.free_change(kids), kids == SHIFTER)
            self.assertEqual(any(ss.needs_save(kids, n) for n in range(1, 7)), kids == SHIFTER)

    def test_healing(self):
        """10 to 60% of the hit points lost; a Lifebinder 20 to 70%, a Wilderness Avenger 5 to 30%."""
        dice = range(1, ss.HEAL_DIE + 1)
        self.assertEqual([ss.heal_percent(LIFE, d) for d in dice], [20, 30, 40, 50, 60, 70])
        self.assertEqual([ss.heal_percent(AVENGER, d) for d in dice], [5, 10, 15, 20, 25, 30])
        for kids in ((), SHIFTER, WARDEN, SEER, FURY):
            self.assertEqual([ss.heal_percent(kids, d) for d in dice], [10, 20, 30, 40, 50, 60])
        self.assertEqual((ss.healed((), 6, 10, 60), ss.healed(LIFE, 6, 10, 60), ss.healed(AVENGER, 6, 10, 60)), (30, 35, 15))
        self.assertEqual((ss.healed((), 1, 51, 60), ss.healed((), 6, 60, 60), ss.healed((), 6, 70, 60)), (0, 0, 0))
        self.assertTrue(all(ss.healed(LIFE, d, hp, 97) + hp <= 97 for d in dice for hp in range(98)))

    def test_attacks(self):
        """A Wilderness Avenger's +1 to hit and damage, a Lifebinder's -1 damage (a hit does 1 at least), a Wild
        Fury's -3 to hit fighting wild and +3 damage with its check passed."""
        self.assertEqual([ss.to_hit(k, wild=True) for k in EVERY], [0, 0, 0, 0, 1, 0, -3])
        self.assertEqual([ss.to_hit(k) for k in EVERY], [0, 0, 0, 0, 1, 0, 0])
        self.assertEqual([ss.damage(k, wild_passed=True) for k in EVERY], [0, 0, 0, -1, 1, 0, 3])
        self.assertEqual([ss.damage(k) for k in EVERY], [0, 0, 0, -1, 1, 0, 0])
        self.assertEqual((ss.hit_damage(LIFE, 1), ss.hit_damage(LIFE, 2), ss.hit_damage(AVENGER, 1)), (1, 1, 2))

    def test_ac(self):
        """A Grove Warden's beast 2 better at 7th level, 4 at 12th, 5 at 17th; a Wild Fury's 3 worse fighting wild,
        no worse than 10; the rest the beast's own."""
        self.assertEqual([ss.ac(f, WARDEN, level) for f, level in ((3, 7), (0, 12), (-3, 17))], [1, -4, -8])
        self.assertEqual([ss.ac(f, FURY, 7, wild=True) for f in (3, -3, 8)], [6, 0, 10])
        self.assertEqual(ss.ac(3, FURY, 7), 3)
        for kids in ((), SHIFTER, LIFE, AVENGER, SEER):
            self.assertEqual(ss.ac(6, kids, 9, wild=True), 6)


if __name__ == "__main__":
    unittest.main()
