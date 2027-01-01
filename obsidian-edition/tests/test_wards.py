"""wards.py: a blow a script turned away has no damage left untold (issue 1930)."""
import glob
import os
import unittest

from dsloader import combatlog, gpl, wards

WARD = "Your attack is blocked by a magical ward. "


class WardTests(unittest.TestCase):
    def test_the_message_after_the_damage(self):
        w = wards.Wards()
        self.assertEqual(w.hit(7, "Announcer", 6, 10.0) + w.hit(7, "Announcer", 3, 10.4), [])
        self.assertEqual(w.said("Uunh.... ", 11.0), [])
        self.assertEqual(w.said(WARD, 11.0), ["  Announcer takes none of the 9 damage: a magical ward blocked the attack"])
        self.assertEqual(w.said(WARD, 30.0), [])  # (a volley that missed: no damage to take back)

    def test_the_message_before_the_damage(self):
        w = wards.Wards()
        w.hit(7, "Announcer", 6, 10.0)
        w.said(WARD, 10.5)
        self.assertEqual(w.hit(7, "Announcer", 3, 11.0),
                         ["  Announcer takes none of the 3 damage: a magical ward blocked the attack"])
        self.assertEqual(w.hit(8, "Gladiator", 4, 11.5), [])   # (somebody else)
        self.assertEqual(w.hit(7, "Announcer", 5, 20.0), [])   # (a new attack: its own message comes)
        self.assertEqual(w.said(WARD, 21.0), ["  Announcer takes none of the 5 damage: a magical ward blocked the attack"])

    def test_an_old_hit_is_not_the_messages(self):
        w = wards.Wards()
        w.hit(7, "Announcer", 6, 10.0)
        self.assertEqual(w.said(WARD, 10.0 + wards.KEEP + 1), [])

    def test_the_line_is_shown_with_the_hit(self):
        line = "  Announcer takes none of the 6 damage: a magical ward blocked the attack"
        self.assertEqual(combatlog.shorten(line, combatlog.MINIMAL), line.strip())

    def test_the_games_still_say_so(self):
        """Every message is one of the games' own scripts'."""
        for env, count in (("DSUN_SL", 2), ("DSUN_WOTR", 2)):
            root = os.environ.get(env)
            found = [p for p in glob.glob(os.path.join(root or "", "**", "*"), recursive=True)
                     if os.path.basename(p).upper() == "GPLDATA.GFF"] if root else []
            if not found:
                continue
            with open(found[0], "rb") as f:
                scripts, types = gpl.load_scripts(f.read())
            said = set()
            for data in scripts.values():
                try:
                    texts = [t for op in gpl.decode(data, types) for t in gpl.strings(op.args)]
                except gpl.ScriptError:
                    continue
                said |= {words for words, _ in wards.TURNED if any(words in t for t in texts)}
            with self.subTest(env):
                self.assertEqual(len(said), count, said)


if __name__ == "__main__":
    unittest.main()
