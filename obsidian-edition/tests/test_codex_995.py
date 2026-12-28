"""Codex's issue #995: a second transfer used an earlier transfer's object from RAVITEMS.GFF when only its
object chunk (OJFF) was there, so an item whose item record (RDFF) was lost became a money bag, and a lost
picture (BMP) was never made again. Now an earlier object is used again only whole; one with a chunk
missing is made anew, in both games' ways (the item records and the pictures are made the same for every
item). Needs the player's game files: DSUN_SL and DSUN_WOTR (skipped without them)."""

import os
import shutil
import tempfile
import unittest
from unittest import mock

from gamefolder import stand_in
from dsloader import gff, ravager, ravitems
from dsloader import ravtransfer as rt

SL = os.environ.get("DSUN_SL")
WOTR = os.environ.get("DSUN_WOTR")
SAVE = os.path.join(os.path.dirname(__file__), "..", "..", "playtest", "saves", "trap-user", "SAVE01.SAV")


def roster_from(rav: str) -> bytes:
    for path in (os.path.join(rav, rt.ROSTER), os.path.join(rav, "__support", "save", rt.ROSTER)):
        if os.path.exists(path):
            with open(path, "rb") as f:
                return f.read()
    raise unittest.SkipTest("no starting roster in DSUN_WOTR")


@unittest.skipUnless(SL and WOTR and os.path.exists(SAVE), "needs DSUN_SL and DSUN_WOTR (the game files)")
class RepeatTransferTests(unittest.TestCase):
    def run_twice(self, kind: str):
        """The trap-user party moved, one of its own objects' KIND chunk taken out of RAVITEMS.GFF,
        and the party moved again from the same starting roster: (first items, second items, the
        object whose chunk went, the chunks kept after the second)."""
        with tempfile.TemporaryDirectory() as tmp:
            rav, dos = os.path.join(tmp, "rav"), os.path.join(tmp, "dos")
            stand_in(WOTR, rav, [rt.ROSTER])
            os.mkdir(dos)
            start = roster_from(WOTR)

            def move():
                with open(os.path.join(rav, rt.ROSTER), "wb") as f:
                    f.write(start)
                for extra in (rt.ROSTER + ".BAK",):
                    if os.path.exists(os.path.join(rav, extra)):
                        os.remove(os.path.join(rav, extra))
                moved, failed = rt.take_party(SAVE, rav, SL, dos)
                return {old: new for m in moved for old, new in m.items}, failed

            first, _ = move()
            path = os.path.join(dos, ravitems.ADDED_FILE)
            with open(path, "rb") as f:
                kept = gff.read_gff(f.read())
            own = sorted(k[1] for k in kept if k[0] == "OJFF")
            self.assertTrue(own, "the first transfer made none of the Loader's own objects")
            gone = own[0]
            sl = next(old for old, new in first.items() if new == gone)
            del kept[(kind, gone)]
            with open(path, "wb") as f:
                f.write(rt._gff_file(kept))
            second, failed = move()
            with open(path, "rb") as f:
                after = gff.read_gff(f.read())
            return first, second, sl, gone, after, failed

    def check(self, kind: str):
        first, second, sl, gone, after, failed = self.run_twice(kind)
        self.assertNotEqual(second[sl], rt.MONEY_BAG, f"SL object {sl} became a money bag ({kind} lost)")
        self.assertEqual(second[sl], first[sl])
        for k in ravitems.OBJECT_KINDS:
            self.assertIn((k, gone), after, f"{k} of {gone} not made again")
        self.assertEqual(failed, [])
        self.assertEqual({o: n for o, n in second.items()}, first)  # (every other item as the first time)

    def test_lost_item_record(self):
        self.check("RDFF")

    def test_lost_picture(self):
        self.check("BMP ")

    def test_lost_object(self):
        self.check("OJFF")

    def test_a_transfer_whose_earlier_items_are_gone(self):
        """Said before anything is written (without_items), and only for what a transfer made; with the player's word it
        goes on. The items are kept with the sequel's saves too: gone from one place, they come from the other."""
        with tempfile.TemporaryDirectory() as tmp:
            rav, dos = os.path.join(tmp, "rav"), os.path.join(tmp, "dos")
            stand_in(WOTR, rav, [rt.ROSTER])
            os.mkdir(dos)
            with open(os.path.join(rav, rt.ROSTER), "wb") as f:
                f.write(roster_from(WOTR))
            self.assertEqual(rt.without_items(rav, SL, dos), [])
            moved, _ = rt.take_party(SAVE, rav, SL, dos)
            places = [os.path.join(folder, ravitems.ADDED_FILE) for folder in (dos, rav)]
            items = [open_bytes(path) for path in places]
            self.assertEqual(items[0], items[1])
            os.remove(places[0])
            with open(places[1], "wb") as f:  # (with one more, another party's)
                f.write(rt._gff_file({**gff.read_gff(items[1]), ("OJFF", 21999): b"other"}))
            self.assertEqual(rt.without_items(rav, SL, dos), [])
            rt.take_party(SAVE, rav, SL, dos)
            for path in places:
                self.assertIn(("OJFF", 21999), gff.read_gff(open_bytes(path)))
            write, roster = gff.write_save, open_bytes(os.path.join(rav, rt.ROSTER))

            def full(path, *args):
                if path == places[1]:
                    raise OSError(28, "No space left on device")
                write(path, *args)
            with open(places[0], "wb") as f:
                f.write(rt._gff_file({("OJFF", 21999): b"other"}))
            os.remove(places[1])
            with mock.patch.object(gff, "write_save", full), self.assertRaisesRegex(OSError, "No space"):
                rt.take_party(SAVE, rav, SL, dos, without=True)
            self.assertEqual(open_bytes(os.path.join(rav, rt.ROSTER)), roster)
            for path in places:
                with open(path, "wb") as f:
                    f.write(items[0])
            for path in places:
                os.remove(path)
            lost = {m.name for m in moved if any(rt.is_own(new) for _, new in m.items)}
            self.assertTrue(lost)
            self.assertEqual(set(rt.without_items(rav, SL, dos)), lost)
            before = {name: open_bytes(os.path.join(rav, name)) for name in os.listdir(rav) if name.startswith(rt.ROSTER)}
            with self.assertRaisesRegex(gff.GffError, "doesn't have the items"):
                rt.take_party(SAVE, rav, SL, dos)
            self.assertEqual({name: open_bytes(os.path.join(rav, name)) for name in before}, before)
            self.assertFalse(any(map(os.path.exists, places)))
            rt.take_party(SAVE, rav, SL, dos, without=True)
            self.assertEqual([open_bytes(path) for path in places], items)
            for path in places:
                os.remove(path)
            os.remove(os.path.join(rav, rt.ROSTER))  # (and one that only a save has)
            with open(os.path.join(rav, rt.ROSTER), "wb") as f:
                f.write(roster_from(WOTR))
            own = b"".join((-new).to_bytes(2, "little", signed=True).ljust(rt.ITEM, b"\0")
                           for m in moved for _, new in m.items if rt.is_own(new))
            with open(os.path.join(rav, "SAVE02.SAV"), "wb") as f:
                f.write(rt._gff_file({("SAVE", rt.WOTR_ITEMS): own}))
            self.assertEqual(rt.without_items(rav, SL, dos), ["SAVE02.SAV"])
            with open(places[1], "wb") as f:  # (a file with another party's alone has none of them)
                f.write(rt._gff_file({("OJFF", 21999): b"other"}))
            self.assertEqual(rt.without_items(rav, SL, dos), ["SAVE02.SAV"])
            objects = os.path.join(dos, ravager.OBJECTS_COPY)
            for added, told in (gff.read_gff(items[0]), False), ({}, True):  # (and a start says so, 9S1)
                with open(objects, "wb") as f:
                    f.write(rt._gff_file({("OJFF", 21999): b"other", **added}))
                said = rt.money_bags(rav, dos) or ""
                self.assertEqual(("SAVE02.SAV" in said, "money bags" in said), (told, told))
            os.remove(objects)
            os.remove(places[1])
            copy = os.path.join(tmp, "OBJEX.GFF")  # (the Loader's own for every game are no transfer's)
            ravager.write_objects(rav, copy, sl_dir=SL)
            stock = {n for kind, n in gff.read_gff(open_bytes(os.path.join(rav, "OBJEX.GFF"))) if kind == "OJFF"}
            made = [n for kind, n in gff.read_gff(open_bytes(copy)) if kind == "OJFF" and rt.is_own(n) and n not in stock]
            self.assertTrue(made)
            with open(os.path.join(rav, "SAVE02.SAV"), "wb") as f:
                f.write(rt._gff_file({("SAVE", rt.WOTR_ITEMS): b"".join(
                    (-n).to_bytes(2, "little", signed=True).ljust(rt.ITEM, b"\0") for n in made)}))
            self.assertEqual(rt.without_items(rav, SL, dos), [])
            ravager.write_objects(rav, objects, skip={"new_items"}, sl_dir=SL)  # (with "New items" off they are missing on purpose)
            self.assertIn("SAVE02.SAV", rt.money_bags(rav, dos) or "")
            self.assertIsNone(rt.money_bags(rav, dos, new_items=False))


def open_bytes(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()

if __name__ == "__main__":
    unittest.main()
