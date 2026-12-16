"""The leader's CHA and shop prices (prices.py)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import prices


class PricesTests(unittest.TestCase):
    def test_discount(self):
        self.assertEqual([prices.discount(c) for c in (3, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26)],
                         [0, 0, 5, 10, 15, 20, 25, 30, 35, 40, 40])

    def test_sell_price(self):
        """60%, rounded down, never below 1; never more than the best discounted price (40% off),
        and the same as it at CHA 25."""
        self.assertEqual([prices.sell_price(v) for v in (0, 1, 3, 1000, prices.NOT_FOR_SALE)],
                         [0, 1, 1, 600, prices.NOT_FOR_SALE])
        for value in (1, 2, 7, 15, 3000, 65000):
            self.assertEqual(prices.sell_price(value), prices.price(value, 25))
            self.assertLessEqual(prices.sell_price(value), prices.price(value, 24))  # (1 is 1 either way)

    def test_price(self):
        self.assertEqual(prices.price(1000, 18), 950)
        self.assertEqual(prices.price(1000, 25), 600)
        self.assertEqual(prices.price(1000, 12), 1000)
        self.assertEqual(prices.price(10, 20), 8)

    def test_festival(self):
        """A festival day: 10% more off at any CHA, the CHA's and the festival's 40% at the most."""
        self.assertEqual([prices.discount(cha, True) for cha in (3, 17, 18, 20, 23, 24, 25)], [10, 10, 15, 25, 40, 40, 40])
        self.assertEqual(prices.price(1000, 12, festival=True), 900)
        self.assertEqual(prices.price(1000, 25, festival=True), prices.price(1000, 25))
        for value in (1, 10, 999, 43500):
            self.assertGreaterEqual(prices.price(value, 25, festival=True), prices.sell_price(value))
        self.assertEqual(prices.price(1, 25), 1)
        self.assertEqual(prices.price(prices.NOT_FOR_SALE, 25), prices.NOT_FOR_SALE)
        self.assertEqual(prices.price(0, 25), 0)


if __name__ == "__main__":
    unittest.main()
