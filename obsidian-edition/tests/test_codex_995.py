"""Codex's issue #995: a second transfer used an earlier transfer's object from RAVITEMS.GFF when only its
object chunk (OJFF) was there, so an item whose item record (RDFF) was lost became a money bag, and a lost
picture (BMP) was never made again. Now an earlier object is used again only whole; one with a chunk
missing is made anew, in both games' ways (the item records and the pictures are made the same for every
item). Needs the player's game files: DSUN_SL and DSUN_WOTR (skipped without them)."""

import os
import shutil
import tempfile
import unittest

from dsloader import folderlock, gff, ravitems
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
            os.mkdir(rav)
            os.mkdir(dos)
            for name in os.listdir(WOTR):
                path = os.path.join(WOTR, name)
                if os.path.isfile(path) and name.upper() != rt.ROSTER and name != folderlock.NAME:
                    os.symlink(path, os.path.join(rav, name))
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


if __name__ == "__main__":
    unittest.main()
