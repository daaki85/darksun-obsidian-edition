"""Our creatures in Shattered Lands' arena (arenafoes.py): their numbers, their objects, the arena's script."""

import json
import os
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import arenafoes, champions, dataitems, game, gff, gpl, islesrules  # noqa: E402

MOD = Path(__file__).resolve().parents[1]
SL = os.environ.get("DSUN_SL")


def layout_stats():
    """{figure: the stats each Isles map gives it}."""
    found = {}

    def look(x):
        if isinstance(x, dict):
            if isinstance(x.get("art"), str) and "stats" in x:
                found.setdefault(x["art"].removeprefix("grey-isles/"), []).append(x["stats"])
            for v in x.values():
                look(v)
        elif isinstance(x, list):
            for v in x:
                look(v)

    for folder in (MOD / "areas" / "sl", MOD / "grey-isles" / "areas" / "sl"):
        for path in folder.glob("*.json"):
            look(json.loads(path.read_text(encoding="utf-8")))
    return found


class FoeTests(unittest.TestCase):
    def test_numbers_are_the_isles(self):
        """Each creature is as strong in the arena as on the Isles' maps, but for the kank and the silt runners, weaker there."""
        maps = layout_stats()
        for foe in arenafoes.FOES:
            with self.subTest(foe=foe.art):
                rules = islesrules.PROFILES.get(foe.art)
                full = lambda stats: {**(rules.defaults() if rules else {}), "bonus": 0, **stats}
                ours = full(foe.stats)
                placed = [full(s) for s in maps.get(foe.art, ())]
                if foe.art in ("silt-runner", "silt-spearman"):  # (a young party's wave; the Isles' are for the 8th level)
                    self.assertTrue(placed and all(s["level"] > ours["level"] for s in placed))
                elif foe.art == "kank":  # (the arena's has no paralyzing bite: that comes at the 5th level)
                    self.assertLess(ours["level"], 5)
                    self.assertTrue(all(s["level"] > ours["level"] for s in placed))
                elif placed:
                    self.assertIn(ours, placed)
                else:
                    self.assertIsNotNone(rules)

    def test_no_change_to_another_script(self):
        script = gpl.encode([(0x13, [("n", 5)]), (0x31, [])])
        self.assertEqual(arenafoes.with_foes(script), script)
        self.assertEqual(arenafoes.script_chunks({}, b"", {}), {})

    def test_nothing_without_the_games_records(self):
        self.assertEqual(arenafoes.object_chunks({}), {})


@unittest.skipUnless(SL, "needs Shattered Lands (DSUN_SL)")
class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = Path(SL)
        cls.objects = gff.read_gff((folder / "SEGOBJEX.GFF").read_bytes())
        cls.scripts, cls.fields = gpl.load_scripts((folder / "GPLDATA.GFF").read_bytes())
        cls.script = cls.scripts["GPL ", arenafoes.SCRIPT]

    def test_objects(self):
        out = arenafoes.object_chunks(self.objects)
        self.assertEqual(sorted(n for k, n in out if k == "RDFF"), list(arenafoes.OBJECTS))
        self.assertFalse(set(out) & set(self.objects))
        for number, foe in zip(arenafoes.OBJECTS, arenafoes.FOES):
            creature, sheet = (r.data for r in dataitems.records(out["RDFF", number])[0][:2])
            self.assertEqual(struct.unpack_from("<h", creature, dataitems.SELF)[0], -number)
            self.assertEqual(creature[game.CREATURE_NAME:].split(b"\0")[0].decode(), foe.stats["name"])
            self.assertEqual(struct.unpack_from("<h", sheet, 0x10)[0], -number)  # (a sheet of its own)
            picture, = struct.unpack_from("<H", out["OJFF", number], 12)
            self.assertTrue({("BMP ", picture), ("BMP ", picture + 1), ("SCMD", picture)} <= set(out))
        kinds = [struct.unpack_from("<H", r, game.ITEM_TYPE)[0] for r in dataitems.items_of(out["RDFF", arenafoes.SPEARMAN])]
        self.assertEqual(kinds, [arenafoes.POLEARM_TYPE, game.JAVELIN_TYPE])
        self.assertEqual(dataitems.items_of(out["RDFF", arenafoes.RUNNER]), [])

    def test_a_taken_number(self):
        self.assertEqual(arenafoes.object_chunks({**self.objects, ("BMP ", arenafoes.FIRST_PICTURE + 3): b""}), {})

    def test_script(self):
        out = arenafoes.with_foes(self.script, self.fields)
        self.assertGreater(len(out), len(self.script))
        self.assertLessEqual(len(out), champions._longest())
        ops = {o.at: o for o in gpl.decode(out, self.fields)}
        places = [arenafoes.PAIR_AT, *arenafoes.RANDOM, *arenafoes.STRONG]
        for at in places:  # (each place a jump to a command of ours, which jumps back to the game's next)
            self.assertEqual(ops[at].code, arenafoes.GOTO)
            self.assertGreaterEqual(ops[at].args[0][1], len(self.script))
            self.assertIn(ops[at].args[0][1], ops)
        back = [o.args[0][1] for at, o in ops.items() if at >= len(self.script) and o.code == arenafoes.GOTO]
        stock = [o.at for o in gpl.decode(self.script, self.fields)]
        self.assertEqual(sorted(back), sorted(stock[stock.index(at) + 1] for at in places))
        self.assertEqual(arenafoes.with_foes(out, self.fields), out)  # (once)


if __name__ == "__main__":
    unittest.main()
