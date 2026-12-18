"""Codex #1078: a tool's write outside a dice-log pass is refused while the item or creature
table is absent (an area loading), even when nothing else changed over the wait, and goes
ahead on a later try once the tables are back."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, itemgate
from test_itemgate import CREATURES, DS, ITEMS, far, setup


class OutOfPassTablesAbsent(unittest.TestCase):
    def _check(self, ptr, back):
        proc, _, _, gate, clock = setup()
        proc.write(DS * 16 + ptr, b"\x00\x00\x00\x00")
        with self.assertRaises(itemgate.ItemsBusy):
            gate.open()
        self.assertEqual((gate.refusals, proc.pauses), (1, 0))
        self.assertEqual(clock.slept, [itemgate.WAIT])  # (the wait kept, unpaused)
        proc.write(DS * 16 + ptr, far(back))
        gate.open()  # (the tables back: a fresh try goes ahead)
        self.assertEqual(gate.refusals, 1)

    def test_item_table_absent(self):
        self._check(game.ITEMS_PTR, ITEMS)

    def test_creature_table_absent(self):
        self._check(game.CREATURES_PTR, CREATURES)


if __name__ == "__main__":
    unittest.main()
