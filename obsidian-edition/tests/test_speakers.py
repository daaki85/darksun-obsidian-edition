"""The dialogue portraits' names (dsloader/speakers.py): the tables hold together, and, with the games' files
(DSUN_SL, DSUN_WOTR: skipped without them), every face a script of either game shows has a
name (but two silent ones), and every face named is one a script shows."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import gpl, speakers  # noqa: E402

# Faces a script shows that never have a line under them (no one to name): the sequel's 123 (GPL 53) and 155
# (GPL 59), each set just before another face takes the window
SILENT = {False: set(), True: {123, 155}}
# Faces only the Loader's copy of GPLDATA has (named for the Journal, shown by no stock script): Celgor's own
# (celgor.FACE)
LOADER_FACES = {False: {121}, True: set()}


def faces_spoken(folder: str) -> dict:
    """{portrait: lines shown under it}, every script in FOLDER's GPLDATA.GFF read in order."""
    with open(os.path.join(folder, "GPLDATA.GFF"), "rb") as f:
        scripts, field_types = gpl.load_scripts(f.read())
    seen: dict = {}
    for data in scripts.values():
        face = None
        for op in gpl.decode(data, field_types):
            for sub in gpl.walk(op):
                value = sub.args[0] if sub.code == 0x54 and sub.args else None
                if value is not None:
                    face = value[1] if isinstance(value, tuple) and value[0] == "n" else None
                    if face:
                        seen.setdefault(face, 0)
                elif sub.code == 0x4F and face:
                    seen[face] += sum(1 for s in gpl.strings(sub.args[1:]) if s not in ("MORE", "CLEAR", "END"))
    return seen


class TablesTests(unittest.TestCase):
    def test_a_face_named_or_shared_never_both(self):
        for sequel, (named, shared) in ((False, (speakers.SL_NAMED, speakers.SL_SHARED)),
                                        (True, (speakers.RAV_NAMED, speakers.RAV_SHARED))):
            with self.subTest(sequel=sequel):
                self.assertFalse(set(named) & set(shared))
                self.assertTrue(all(name.strip() for name in list(named.values()) + list(shared.values())))
                self.assertNotIn(0, set(named) | set(shared))  # (0: the emblem, narration)

    def test_lookups(self):
        self.assertEqual(speakers.named(119), "The Announcer")
        self.assertIsNone(speakers.named(6))
        self.assertEqual(speakers.shared(6), "Guard")
        self.assertEqual(speakers.named(speakers.RAV_PORTRAITS + 18), "Uhubito")
        self.assertIsNone(speakers.named(speakers.RAV_PORTRAITS + 119 + 1000))


class GameFilesTests(unittest.TestCase):
    def check(self, folder, sequel):
        spoken = faces_spoken(folder)
        named = set(speakers.RAV_NAMED if sequel else speakers.SL_NAMED)
        shared = set(speakers.RAV_SHARED if sequel else speakers.SL_SHARED)
        self.assertEqual(set(spoken) - named - shared, SILENT[sequel], "faces shown with no name")
        # (the silent ones stay silent: a script that gives one a line needs its name)
        self.assertEqual({face: spoken.get(face) for face in SILENT[sequel]},
                         {face: 0 for face in SILENT[sequel]}, "a silent face has lines now: name it")
        self.assertEqual((named | shared) - set(spoken) - LOADER_FACES[sequel], set(), "names for faces no script shows")

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "needs DSUN_SL, the Shattered Lands folder")
    def test_shattered_lands(self):
        self.check(os.environ["DSUN_SL"], False)

    @unittest.skipUnless(os.environ.get("DSUN_WOTR"), "needs DSUN_WOTR, the Wake of the Ravager folder")
    def test_wake_of_the_ravager(self):
        self.check(os.environ["DSUN_WOTR"], True)


if __name__ == "__main__":
    unittest.main()
