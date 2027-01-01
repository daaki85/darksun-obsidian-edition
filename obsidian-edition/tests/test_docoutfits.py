import os
import re
import sys
import unittest
from zipfile import ZipFile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import docoutfits, inventoryart  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "OUTFITS.md")


def page() -> str:
    with open(PAGE, encoding="utf-8") as f:
        return f.read()


def table() -> dict:
    """OUTFITS.md's count table: {race: (outfits on the map, inventory paintings)}, the cells' text."""
    rows = re.findall(r"^\| ([A-Z][a-z-]+) \| ([^|]+) \| ([^|]+) \|$", page(), re.M)
    return {race.lower(): (outfits, paintings) for race, outfits, paintings in rows if race != "Race"}


class OutfitsPageTests(unittest.TestCase):
    def test_every_picture_shown_and_there(self):
        """Each picture docoutfits draws is on the page, in docs/outfits, and the page shows no other of that folder."""
        shown = re.findall(r"\]\(docs/outfits/([^)]+)\)", page())
        self.assertEqual(sorted(set(shown)), sorted(docoutfits.pictures()))
        for name in docoutfits.pictures():
            self.assertTrue(os.path.isfile(os.path.join(ROOT, "docs", "outfits", name)), name)

    def test_outfit_counts(self):
        """The table's outfits on the map are each race's roster (classoutfits'), the humans' eight."""
        counts = table()
        for race, _, woman, roles in docoutfits.RACES:
            expected = 8 if roles is None else len(roles)
            self.assertTrue(counts[race][0].startswith(f"{expected}"), (race, counts[race][0]))
        self.assertTrue(counts["thri-kreen"][0].startswith("none"))

    def test_painting_counts(self):
        """The table's paintings are the layers in inventory-garments.zip, the man's and the woman's (the elf woman's
        one more, Cilla's), and the thri-kreen's one."""
        with ZipFile(inventoryart.ARCHIVE) as archive:
            painted = inventoryart.builds(archive.namelist())
        counts = table()
        for race, man, woman, _ in docoutfits.RACES:
            numbers = re.findall(r"\d+", counts[race][1])
            mine = len(painted[man - 300])
            if woman is None or len(painted[woman - 300]) == mine:
                self.assertEqual(numbers, [str(mine)], race)
            else:
                self.assertEqual(numbers, [str(mine), str(len(painted[woman - 300]))], race)
        self.assertEqual(counts["thri-kreen"][1].strip(), "1")

    def test_class_lists(self):
        """Each race's section names the classes its outfits are drawn for."""
        sections = dict(re.findall(r"^## ([^\n]+)\n\n(.+?)(?=^## )", page(), re.M | re.S))
        heading = {"dwarf": "Dwarves", "elf": "Elves", "half-giant": "Half-giants", "halfling": "Halflings",
                   "mul": "The mul"}
        for race, _, _, roles in docoutfits.RACES:
            if race not in heading:
                continue
            classes = sorted({docoutfits.NAMES[c] for combo in roles for c in combo})
            listed = re.search(r" can be (.+?), or (?:a combination|two) of ", sections[heading[race]]).group(1)
            named = set(re.findall("|".join(docoutfits.NAMES[1:]), listed))
            if listed.startswith("any class but"):
                named = set(docoutfits.NAMES[1:]) - named
            self.assertEqual(sorted(named), classes, race)


if __name__ == "__main__":
    unittest.main()
