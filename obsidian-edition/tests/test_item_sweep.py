"""Every item of both games, with the mod's own and those of the Grey Isles and Draj, in the Loader's real copies: its wide
box names each power, saving throw, ability score and class extra that its record holds, and none that it doesn't
(itemsweep.py; Daaki's ask, 2026-12-26). It needs the games' folders, as test_start_files does."""
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
import gamefolder  # noqa: E402
import itemsweep  # noqa: E402
from dsloader import gff, launch, ravager  # noqa: E402

SL = os.environ.get("DSUN_SL")
WOTR = os.environ.get("DSUN_WOTR")


@unittest.skipUnless(SL and WOTR, "needs DSUN_SL and DSUN_WOTR (the games' folders)")
class ItemSweepTests(unittest.TestCase):
    def test_shattered_lands(self):
        with tempfile.TemporaryDirectory() as dos:
            with mock.patch.object(launch, "DOS_DIR", dos):
                self.assertIsNone(launch.prepare_patched_game(SL, dict(launch.SWITCH_DEFAULTS)))
            items, spoken = itemsweep.check(self, dos, SL, False)
        print(f"Shattered Lands: {items} different items, {spoken} with powers")
        self.assertGreaterEqual((items, spoken), (369, 115))  # (as of 2026-12-26: fewer, and the sweep missed some)

    def test_taken_across(self):
        """Those of Shattered Lands' that say something, brought into Wake by a party: the same rows there."""
        with open(os.path.join(HERE, "..", "..", "playtest", "saves", "trap-user", "SAVE01.SAV"), "rb") as f:
            save = gff.read_gff(f.read())
        with tempfile.TemporaryDirectory() as dos:
            with mock.patch.object(launch, "DOS_DIR", dos):
                self.assertIsNone(launch.prepare_patched_game(SL, dict(launch.SWITCH_DEFAULTS)))
            with tempfile.TemporaryDirectory() as games:  # (the items' file is written beside the sequel's saves)
                rav = gamefolder.stand_in(WOTR, os.path.join(games, "rav"))
                items = itemsweep.check_taken_across(self, dos, SL, rav, save)
        print(f"Taken into Wake: {items} items with powers")
        self.assertGreaterEqual(items, 82)

    def test_wake_of_the_ravager(self):
        with tempfile.TemporaryDirectory() as dos:
            self.assertIsNone(ravager.prepare(WOTR, dos, dict(launch.SWITCH_DEFAULTS), SL))
            items, spoken = itemsweep.check(self, dos, WOTR, True)
        print(f"Wake of the Ravager: {items} different items, {spoken} with powers")
        self.assertGreaterEqual((items, spoken), (441, 194))  # (one name less: a heap of coins was a Fountain)


if __name__ == "__main__":
    unittest.main()
