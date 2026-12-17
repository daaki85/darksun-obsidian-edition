"""Codex's #1031: `python -m dsloader.inventoryart import` took any class number, so 0 or 9 rewrote the garment
archive with a broken or miskeyed layer and reported success; now a class outside 1-8 (or a figure outside
FIGURES) is refused before anything is read or written. Codex's #1033: a layout whose sheet link Assign can't
use (no match, a match of two numbers, a link to an unknown record) was accepted by Reload layout, replacing the
working one, and Assign then raised; now Layout refuses it (ValueError), so reload_layout keeps the working
layout and says why. Both games: the sequel's layout is made from the same file (ravlog.window_layout), and a
link its conversion empties is refused the same way."""
import copy
import json
import os
import unittest
from unittest import mock

from dsloader import inventoryart, layout, ravlog

LAYOUT = os.path.join(os.path.dirname(__file__), "..", "layouts", "shattered_lands.json")


class ImportClassTests(unittest.TestCase):
    def test_class_out_of_range_refused_before_anything(self):
        for figure, cls in ((0, 0), (0, 9), (0, -1), (len(inventoryart.FIGURES), 1)):
            with self.subTest(figure=figure, cls=cls), \
                    mock.patch.object(inventoryart, "_rewrite") as rewrite, \
                    mock.patch.object(inventoryart.art, "GameArt") as gameart, \
                    mock.patch("sys.stderr"):
                self.assertEqual(inventoryart.main(["import", "GAME", str(figure), str(cls), "x.png"]), 2)
                rewrite.assert_not_called()
                gameart.assert_not_called()


class LayoutLinkTests(unittest.TestCase):
    def setUp(self):
        with open(LAYOUT, encoding="utf-8") as f:
            self.raw = json.load(f)

    def broken(self, **link):
        raw = copy.deepcopy(self.raw)
        raw["records"]["sheet"]["link"].update(link)
        return raw

    def test_the_shipped_layout_loads_in_both_games(self):
        layout.Layout(copy.deepcopy(self.raw))
        layout.Layout(ravlog.window_layout(copy.deepcopy(self.raw)))

    def test_unusable_links_refused(self):
        for link in ({"match": []}, {"match": [[27, 34]]}, {"match": [["0x1b", "0x22", 0]]},
                     {"to": "creatur"}):
            with self.subTest(link=link):
                with self.assertRaises(ValueError):
                    layout.Layout(self.broken(**link))

    def test_a_link_the_sequel_cannot_map_refused(self):
        raw = self.broken(match=[[23, 6, 1]])  # (the sheet's 0x17 has no place in the sequel's: none left)
        layout.Layout(copy.deepcopy(raw))  # (fine for Shattered Lands)
        with self.assertRaises(ValueError):
            layout.Layout(ravlog.window_layout(raw))


if __name__ == "__main__":
    unittest.main()
