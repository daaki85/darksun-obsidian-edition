"""People whose sheet gives them fewer hit points than their most (Draj's high templar once the bowl is turned on him):
the games put everyone down with the most, so the scripts set the rest."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areastory, gpl  # noqa: E402
from dsloader.areahooks import fields  # noqa: E402
from tests.test_areahooks import GAMES, build  # noqa: E402

GUARD = 213


def sets(scripts, field):
    """Each write to FIELD of a creature, in the parts the mod added: its script, the creature and the number."""
    found = []
    for key, data in scripts.items():
        if key[0] != "GPL ":
            continue
        try:
            code = gpl.decode(data, fields(scripts))
        except (gpl.GplError, ValueError, IndexError):
            continue
        for top in code:
            for op in gpl.walk(top):
                if op.code == 0x40 and op.args[0][0] == "field" and op.args[0][2] == [field] and op.args[0][1] > 5000:
                    found.append((key[1], op.args[0][1], op.args[1]))
    return found


@unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
class Wounded(unittest.TestCase):
    def person(self, group, sheet, x):
        return {"at": [x, 160, GUARD], "mood": "peaceful", "group": group, "sheet": sheet}

    def test_fewer_hit_points_are_set_by_the_scripts(self):
        few, whole = {"hp": 24, "max hp": 100, "rolled hp": 100}, {"hp": 30, "max hp": 30, "rolled hp": 30}
        come = [{"rect": [5, 5, 2, 2], "actions": [{"spawn": {"group": "Later", "at": [[12, 12]], "side": "foe"}}]}]
        actors = [self.person("Here", few, 160), self.person("Later", {**few, "hp": 10}, 192), self.person("Well", whole, 224)]
        _, scripts = build("sl", objects=[[x, 160, 0, 0, -GUARD] for x in (160, 192, 224)], actors=actors, triggers=come)
        found = sets(scripts, areastory.HIT_POINTS["sl"])
        self.assertEqual(sorted(value for _, _, value in found), [("n", 10), ("n", 24)])
        self.assertEqual(len({script for script, _, _ in found}), 2)  # (one as the party arrives, one as he comes)


if __name__ == "__main__":
    unittest.main()
