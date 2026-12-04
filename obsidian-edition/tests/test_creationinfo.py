"""The wide creation panel's text (dsloader.creationinfo): every creation class and every kit has
its entry, each taken from the manual (PLAYER-GUIDE.md, KITS.md), in letters the game's font has."""
import os
import re
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsloader import creationinfo, game, kitpages, widesheet  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class CreationInfo(unittest.TestCase):
    def setUp(self):
        self.entries = dict(creationinfo.entries())

    def test_every_class_and_kit(self):
        for cls, name in game.CREATION_CLASS_NAMES.items():
            entry = self.entries["class %d" % cls]
            self.assertEqual(entry["title"], name)
            self.assertTrue(entry["text"] and entry["need"].endswith(("d4", "d6", "d8", "d10")))
        kits = [e for k, e in self.entries.items() if k.startswith("kit ")]
        self.assertEqual(len(kits), sum(len(n) for n in kitpages.KITS.values()))
        for e in kits:
            for field in ("title", "text", "need", "gives", "costs"):
                self.assertTrue(e.get(field), (e["title"], field))

    def test_keys_match_the_sheet(self):
        # a one-class kit: race 0, its creation class; a multiclass kit: its group's race and classes
        self.assertEqual(self.entries["kit 0 2 1"]["title"], "Grove Warden")
        self.assertEqual(self.entries["kit 4 3,8 2"]["title"], "Military Scout")
        self.assertEqual(self.entries["kit 8 2,3,6 1"]["title"], "Wasteland Seer")

    def test_text_is_the_manuals(self):
        with open(os.path.join(HERE, "PLAYER-GUIDE.md"), encoding="utf-8") as f:
            guide = creationinfo.plain(f.read())
        with open(os.path.join(HERE, "KITS.md"), encoding="utf-8") as f:
            kits = creationinfo.plain(f.read())
        for key, e in self.entries.items():
            self.assertIn(e["text"], guide, key)
            if key.startswith("kit "):
                self.assertIn(e["gives"], kits, key)
                self.assertIn(e["costs"], kits, key)

    def test_spheres_and_disciplines(self):
        extra = dict(creationinfo.spheres_and_disciplines())
        with open(os.path.join(HERE, "PLAYER-GUIDE.md"), encoding="utf-8") as f:
            guide = creationinfo.plain(f.read())
        for g in (1, 2):
            for n, sphere in enumerate(game.SPHERE_NAMES, 1):
                e = extra["sphere %d %d" % (g, n)]
                self.assertEqual(e["title"], "Sphere of " + sphere)
                self.assertIn(e["wield"], guide)
        # each game's own spells: the sequel's 7th level is its alone
        self.assertNotIn("7th", extra["sphere 1 3"]["spells"])
        self.assertIn("7th: Conjure Greater Fire Elemental", extra["sphere 2 3"]["spells"])
        self.assertIn("2nd: Flame Blade", extra["sphere 1 3"]["spells"])
        for n, name in enumerate(creationinfo.DISCIPLINES, 1):
            e = extra["discipline %d" % n]
            self.assertEqual(e["title"], name.capitalize())
            self.assertIn(e["text"], guide.replace(" (features)", ""))  # (the link to FEATURES.md left out)
        self.assertIn("Detonate (18)", extra["discipline 1"]["powers"])
        self.assertIn("Thought Shield (1)", extra["discipline 3"]["powers"])
        self.assertNotIn("Detonate", extra["discipline 2"]["powers"])
        self.assertIn("sphere 2 4\n", creationinfo.index())

    def test_plain_ascii(self):
        text = creationinfo.index()
        self.assertTrue(text.startswith("DSC1\n"))
        text.encode("ascii")
        self.assertNotRegex(text, r"\]\(|\*\*")
        self.assertEqual(creationinfo.plain("[a](#b) **c** −d · e’s"), "a c -d , e's")

    def test_launch_writes_it(self):
        env = widesheet.environment({})
        try:
            path = env["DS_WIDE_CREATION"]
            with open(path, encoding="ascii") as f:
                self.assertEqual(f.read(), creationinfo.index())
            self.assertNotIn("DS_WIDE_CREATION", widesheet.environment({"DS_WIDE": "0"}))
        finally:
            widesheet.environment({"DS_WIDE": "0"})

    def test_missing_table_leaves_it_out(self):
        """A manual without one of the tables (here the sequel's spell list) gives no index, and the
        launch still goes ahead with the stock board."""
        with open(os.path.join(HERE, "PLAYER-GUIDE.md"), encoding="utf-8") as f:
            lines = f.read().splitlines()
        heading = "| Level | Air | Earth | Fire | Water |"
        last = max(i for i, line in enumerate(lines) if line.startswith(heading))
        lines[last] = "| Cut |"
        with tempfile.TemporaryDirectory() as d:
            guide = os.path.join(d, "PLAYER-GUIDE.md")
            with open(guide, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
            with self.assertRaises(ValueError):
                creationinfo.spheres_and_disciplines(guide)
            real = creationinfo.spheres_and_disciplines
            with mock.patch.object(creationinfo, "spheres_and_disciplines", lambda: real(guide)):
                self.assertFalse(creationinfo.write(os.path.join(d, "creation")))
                env = widesheet.environment({})
                try:
                    self.assertNotIn("DS_WIDE_CREATION", env)
                finally:
                    widesheet.environment({"DS_WIDE": "0"})

    def test_write_failure_leaves_it_out(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(creationinfo.write(os.path.join(d, "missing", "creation")))


if __name__ == "__main__":
    unittest.main()


def test_every_kit_has_its_own_description():
    """No two kits share a description (a manual paragraph naming two kits gave both its whole text)."""
    texts = [fields["text"] for key, fields in creationinfo.entries() if key.startswith("kit ")]
    assert len(texts) == len(set(texts))
