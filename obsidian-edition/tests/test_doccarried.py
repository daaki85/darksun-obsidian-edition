"""What the creatures' page says each creature carries (dsloader.doccarried)."""
import os
import re
import sys
import tempfile
import unittest
from collections import Counter
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import dataitems, doccarried, doccreatures, gff  # noqa: E402
from dsloader.doccarried import ARMOUR, OTHER, WEAPON, Item  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SL = os.environ.get("DSUN_SL")
WOTR = os.environ.get("DSUN_WOTR")
SWORD, BOW, PEAR = Item("Bone Long Sword", WEAPON), Item("Bow", WEAPON), Item("Pear", OTHER)
ARROWS = Item("Arrows", WEAPON, many=24)
CHEST, ARMS = (Item("Leather Armor", ARMOUR, part) for part in ("chest", "arms"))


def text(*packs):
    carried = doccarried.Carried.__new__(doccarried.Carried)
    carried.place, carried.gifts, carried.packs = "", {}, {("Guard", 1): list(packs)}
    return carried.text(("Guard", 1)).replace(doccarried.TIMES, " ×")


class CellTests(unittest.TestCase):
    def test_one_pack(self):
        """Weapons come first, then armour with a suit's pieces together, then the rest."""
        self.assertEqual(text([PEAR, ARMS, SWORD, CHEST]), "Bone Long Sword, Leather Armor (chest, arms), Pear")
        self.assertEqual(text([ARROWS, ARROWS, PEAR, PEAR]), "Arrows ×48, Pear ×2")
        self.assertEqual(text([CHEST, CHEST, ARMS]), "Leather Armor (chest ×2, arms)")
        self.assertEqual(text([]), "nothing")

    def test_several_packs(self):
        """What all carry, then what only some do."""
        self.assertEqual(text([SWORD, CHEST], [SWORD, CHEST]), "Bone Long Sword, Leather Armor (chest)")
        self.assertEqual(text([SWORD, CHEST], [CHEST, ARMS, BOW]),
                         "Leather Armor (chest); some also: Bone Long Sword, Bow, Leather Armor (arms)")
        self.assertEqual(text([], [SWORD]), "some: Bone Long Sword")
        self.assertEqual(text([PEAR], [PEAR, PEAR]), "Pear; some also: another Pear")

    def test_a_person_in_two_places(self):
        """One person the layouts place twice: what they have, and where they have nothing. Then what they give."""
        carried = doccarried.Carried.__new__(doccarried.Carried)
        key = ("Kurzak", 1)
        carried.place, carried.packs, carried.gifts = doccarried.DRAJ, {key: [[], [SWORD]]}, {}
        self.assertEqual(carried.text(key), "Bone Long Sword; nothing in chains")
        carried.gifts = {key: Counter({PEAR: 2})}
        self.assertEqual(carried.text(key).replace(doccarried.TIMES, " ×"),
                         "Bone Long Sword; nothing in chains; gives: Pear ×2")


class GivenTests(unittest.TestCase):
    def given(self, *offers):
        carried = doccarried.Carried.__new__(doccarried.Carried)
        with mock.patch.object(carried, "_named", side_effect=lambda ref, items: ref, create=True):
            return carried._given({"talk": [{"actions": [{"offer": offer}]} for offer in offers]}, {})

    def test_gifts_for_two_things_add_up(self):
        """Count Kalkin gives two gems for one letter and one for another: three in all."""
        self.assertEqual(self.given({"give": [PEAR, PEAR], "actions": [{"take": 1}]},
                                    {"give": [PEAR], "actions": [{"take": 2}]}), {PEAR: 3})

    def test_one_gift_in_two_replies(self):
        """The same gift behind two replies is given once."""
        self.assertEqual(self.given({"give": SWORD}, {"give": [SWORD]}), {SWORD: 1})
        self.assertEqual(self.given({"give": PEAR, "actions": [{"take": 1}]}, {"give": PEAR, "actions": [{"take": 1}]}), {PEAR: 1})


class PlacedTests(unittest.TestCase):
    def test_a_folder_with_brackets(self):
        """A game folder named "Dark Sun [GOG]" has its maps read as any other's."""
        entry = dataitems.ENTITY.pack(*[0] * (len(dataitems.ENTITY.unpack(bytes(dataitems.ENTITY.size))) - 1), -7)
        with tempfile.TemporaryDirectory() as parent:
            folder = os.path.join(parent, "Dark Sun [GOG]")
            os.mkdir(folder)
            with open(os.path.join(folder, "RGN01.GFF"), "wb") as f:
                f.write(b"map")
            with mock.patch.object(gff, "read_gff", return_value={("ETAB", 1): entry}):
                self.assertEqual(doccarried._placed(folder), {7})


@unittest.skipUnless(SL and WOTR, "needs DSUN_SL and DSUN_WOTR (both games' folders)")
class PageTests(unittest.TestCase):
    """CREATURES.md is as doccreatures would write it now: an item moved or added needs the page made again
    (python -m dsloader.doccreatures GAME_FOLDER WOTR_FOLDER, then python -m dsloader.manual)."""

    def cells(self, heading):
        with open(os.path.join(ROOT, "CREATURES.md"), encoding="utf-8") as f:
            part = f.read().partition(f"\n## {heading}\n")[2].partition("\n## ")[0]
        rows = [re.split(r" \| ", line.strip("| ")) for line in part.splitlines() if line.startswith("| ")]
        return [(row[1], row[-1]) for row in rows if row[1] != "Creature"]

    def chunks(self, folder, name):
        with open(os.path.join(folder, name), "rb") as f:
            return gff.read_gff(f.read())

    def test_shattered_lands(self):
        carried = doccarried.shattered_lands(SL)
        rows = doccreatures.creatures(self.chunks(SL, "SEGOBJEX.GFF"))
        self.assertEqual(self.cells("Shattered Lands"), [(doccreatures.name_text(c), carried.text((c.name, c.race))) for c in rows])
        for place, there in carried.places().items():
            with self.subTest(place):
                rows = doccreatures.place_creatures(there)
                notes = doccreatures.ISLES_NOTES if place == doccarried.ISLES else {}
                self.assertEqual(self.cells(place), [(doccreatures.name_text(c, notes), there.text((c.name, c.race)))
                                                     for c in rows])
                self.assertLessEqual(set(notes), set(there.packs))
                for where, name in doccarried.WITHOUT:  # (one of their places with a pack, another with none)
                    if where == place:
                        self.assertEqual({bool(p) for key, packs in there.packs.items() if key[0] == name for p in packs},
                                         {True, False}, name)

    def test_wake(self):
        carried = doccarried.wake(WOTR, SL)
        chunks, mod = doccreatures.rav_mod_chunks(WOTR)
        rows = [c for c in doccreatures.rav_creatures(chunks, mod) if ("OJFF", c.obj) in mod]
        self.assertEqual(self.cells("Wake of the Ravager"), [(c.name, carried.text((c.name, c.race))) for c in rows])


if __name__ == "__main__":
    unittest.main()
