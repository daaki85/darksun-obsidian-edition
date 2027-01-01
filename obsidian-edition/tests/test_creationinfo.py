"""The wide creation panel's text (dsloader.creationinfo): every creation class and every kit has
its entry, each taken from the manual (CHARACTERS.md, MAGIC.md, KITS.md), in letters the game's font has."""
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
        with open(os.path.join(HERE, "CHARACTERS.md"), encoding="utf-8") as f:
            guide = creationinfo.plain(f.read())
        with open(os.path.join(HERE, "KITS.md"), encoding="utf-8") as f:
            kits = creationinfo.plain(f.read())
        for key, e in self.entries.items():
            self.assertIn(e["text"], kits if key.startswith("kit ") else guide, key)
            if key.startswith("kit "):
                self.assertIn(e["gives"], kits, key)
                self.assertIn(e["costs"], kits, key)

    def test_spheres_and_disciplines(self):
        extra = dict(creationinfo.spheres_and_disciplines())
        with open(os.path.join(HERE, "CHARACTERS.md"), encoding="utf-8") as f:
            characters = creationinfo.plain(f.read())
        with open(os.path.join(HERE, "MAGIC.md"), encoding="utf-8") as f:
            guide = creationinfo.plain(f.read())
        for n, sphere in enumerate(game.SPHERE_NAMES, 1):
            e = extra["sphere %d" % n]
            self.assertEqual(e["title"], "Sphere of " + sphere)
            self.assertIn(e["text"], characters)
            self.assertTrue(e["wield"])
        self.assertEqual(extra["sphere 3"]["wield"], "Weapons made of obsidian")
        self.assertEqual(extra["sphere 1"]["wield"], "Missile and thrown weapons, daggers and cahulaks")
        for n, name in enumerate(creationinfo.DISCIPLINES, 1):
            e = extra["discipline %d" % n]
            self.assertEqual(e["title"], name.capitalize())
            self.assertIn(e["text"], guide)
            self.assertNotIn("about", e)  # (no general psionics line: the user's edit, 2026-12-04)
            self.assertNotIn("PSP", e["text"])  # (a description, not the powers)

    def test_multiclasses(self):
        """Every combination of classes the races allow has its entry (what it gives, what it may use,
        its scores and races), its classes sorted as the panel keys them; a cleric's bound by its sphere."""
        multi = dict(creationinfo.multiclasses())
        self.assertEqual(len(multi), 40)
        self.assertEqual(multi["multi 3,8"]["title"], "Fighter/Thief")
        self.assertIn("no thief skills", multi["multi 3,8"]["uses"].lower())
        self.assertTrue(multi["multi 3,8"]["need"].startswith("STR, DEX; "))
        self.assertIn("No shield, and no armour except magic robes", multi["multi 2,3"]["uses"])
        self.assertNotIn("multi 3,7", multi)  # (no fighter/ranger)
        self.assertNotIn("multi 1,2", multi)  # (no cleric/druid)
        self.assertEqual(multi["multi 1,7"]["text"], "A cleric's spells of its sphere; a ranger's THAC0, weapon "
                         "expertise, hiding and skill with two weapons.")
        self.assertEqual(multi["multi 7,8"]["text"], "A ranger's THAC0, weapon expertise and skill with two weapons; "
                         "a thief's skills and backstab.")
        index = creationinfo.index()
        self.assertIn("multi 1,8\ntitle Cleric/Thief\n", index)
        self.assertIn("limits wield", index.split("multi 1,8\n")[1].split("end")[0])
        self.assertNotIn("limits", index.split("multi 3,8\n")[1].split("end")[0])

    def test_races(self):
        races = dict(creationinfo.races())
        self.assertEqual(sorted(races), ["race %d" % n for n in sorted(game.RACE_NAMES)])
        self.assertEqual(races["race 5"]["title"], "Half-giant")
        self.assertEqual(races["race 5"]["scores"], "STR +4, DEX -5, CON +2, INT -5, WIS -3, CHA -3")
        self.assertEqual(races["race 2"]["classes"], "Cleric, Fighter, Gladiator, Psionicist, Thief")
        self.assertTrue(races["race 4"]["classes"].endswith("(every one)"))
        self.assertFalse(races["race 1"]["classes"].endswith("(every one)"))
        self.assertNotIn("](", races["race 6"]["notes"])

    def test_sphere_limits_whom_it_binds(self):
        text = creationinfo.index()
        records = {r.split("\n")[0]: r for r in text[len("DSC1\n"):].split("end\n")}
        def limits(key):
            line = [l for l in records[key].split("\n") if l.startswith("limits ")]
            return line[0][7:] if line else None
        self.assertEqual(limits("class 1"), "wield")           # cleric
        self.assertIsNone(limits("class 2"))                   # druid: its sphere doesn't bind it
        self.assertIsNone(limits("class 7"))                   # ranger
        self.assertEqual(limits("kit 0 2 1"), "wield")         # Grove Warden
        self.assertEqual(limits("kit 0 7 3"), "wield")         # Seeker
        self.assertEqual(limits("kit 0 1 2"), "wield")         # Healer
        self.assertIsNone(limits("kit 0 2 2"))                 # Lifebinder: its own list, not by sphere
        self.assertTrue(limits("kit 3 1,3 1").startswith("Long swords and bows only"))  # Battle Dancer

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
        """A manual without one of the tables (here the weapons by sphere) gives no index, and the
        launch still goes ahead with the stock board."""
        with open(os.path.join(HERE, "CHARACTERS.md"), encoding="utf-8") as f:
            lines = f.read().splitlines()
        heading = "| Sphere | May wield |"
        lines[lines.index(next(l for l in lines if l.startswith(heading)))] = "| Cut |"
        with tempfile.TemporaryDirectory() as d:
            guide = os.path.join(d, "CHARACTERS.md")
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
