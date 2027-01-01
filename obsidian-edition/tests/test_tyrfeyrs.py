"""The feyrs in Tyr's streets at night (dsloader/tyrfeyrs.py): when they come, how many and when they go."""

import os
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areastory, dataitems, gff, gpl, journal, kalzith, ravager, ravscripts, sequelicons, sizes, stealth  # noqa: E402
from dsloader import tyrfeyrs as tf  # noqa: E402
from test_nighthunters import Run  # noqa: E402

RAV = os.environ.get("DSUN_WOTR", "")
NIGHTS, DAYS = [h for h in range(24) if stealth.night_hour(h)], [h for h in range(24) if not stealth.night_hour(h)]


class Street(Run):
    """What the script does from AT: the feyrs made and where, taken off, the lines said and the number kept."""

    def __init__(self, script, hour, at, night=0, settled=False, about=tf.AWAY, dice=0, day=1):
        super().__init__(script, hour)
        self.clock += (day - 1) * 86400
        self.night, self.settled, self.about, self.dice = night, settled, about, dice
        self.made, self.gone, self.text, self.fight, self.square = [], 0, "", False, {}
        self.play(at)

    def term(self, x):
        if x[0] == "expr":
            return super().term(x)
        if x[0] == "op":
            return {0x80: lambda: self.about, 0x52: lambda: self.dice}[x[1].code]()
        if x[0] == "var":
            return {(141, tf.SETTLED): int(self.settled), (135, tf.NUMBER): self.night,
                    **{(130, i): v for i, v in self.square.items()}}.get(tuple(x[1:3]), self.clock)
        return super().term(x)

    def run(self, parts):
        if "!=" in parts:  # (the only one: the night kept is not tonight's)
            at = parts.index("!=")
            return self.run(parts[:at] + ["=="] + parts[at + 1:]) ^ 1 if "and" not in parts else self._both(parts)
        return super().run(parts)

    def _both(self, parts):
        at = parts.index("and")
        return int(bool(self.run(parts[1:at - 1])) and bool(self.run(parts[at + 2:-1])))

    def play(self, at):
        test = True
        while (op := self.ops[at]).code != tf.EXIT:
            after = next((n for n in self.order if n > at), None)
            if op.code == 0x18:
                test = bool(self.term(op.args[0]))
            elif op.code == 0x3E and not test or op.code == 0x64:
                after = op.args[0][1]
            elif op.code == 0x5E:
                self.gone, self.about = self.gone + 1, tf.AWAY
            elif op.code == 0x25:
                self.made.append((op.args[0][1], self.term(op.args[1]), (self.term(op.args[2]), self.term(op.args[3]))))
            elif op.code == 0x16:
                value, where = self.term(op.args[0]), op.args[1]
                if where[1] == 2:
                    self.square[where[2]] = value
                else:
                    self.night = value
            elif op.code == 0x14:
                self.fight = True
            elif op.code == 0x4F and op.args[1][0] == "str":
                self.text += op.args[1][1]
            at = after


class Nights(unittest.TestCase):
    def setUp(self):
        self.code, self.streets, self.great = tf.script()

    def at(self, street=0, **how):
        return Street(self.code, how.pop("hour", 22), self.streets[street], **how)

    def test_only_at_night(self):
        for hour in range(24):
            self.assertEqual(len(self.at(hour=hour).made), int(hour in NIGHTS), hour)

    def test_one_to_four_at_the_streets_end(self):
        for street, (_, square) in enumerate(tf.STREETS):
            for dice in range(4):
                self.assertEqual(self.at(street, dice=dice).made, [(-tf.OBJECT, dice + 1, square)])

    def test_one_pack_a_night(self):
        for day in (1, 2, 40):
            night = self.at(hour=18, day=day).night
            for hour in (18, 23, 0, 5):  # (one night, over midnight: Run's days start at 08:00)
                run = self.at(hour=hour, day=day, night=night)
                self.assertEqual((run.made, run.night), ([], night), (day, hour))
            later = self.at(hour=18, day=day + 1, night=night)
            self.assertEqual((len(later.made), later.night), (1, night + 1))

    def test_a_great_one_every_third_night_but_never_first(self):
        for day in range(1, 13):
            night = self.at(day=day).night
            self.assertEqual(self.at(day=day).made[0][0], -tf.OBJECT)  # (none has come yet)
            for dice in (0, 3):
                made, = self.at(day=day, night=night - 1 or 99, dice=dice).made
                self.assertEqual(made[:2], (-tf.GREAT, 1) if night % 3 == 0 else (-tf.OBJECT, dice + 1))

    def test_a_great_one_near_is_a_fight_by_night_and_gone_by_day_without_a_word(self):
        for hour in range(24):
            run = Street(self.code, hour, self.great, about=5)
            self.assertEqual((run.fight, run.gone, run.text), (hour in NIGHTS, int(hour in DAYS), ""), hour)

    def test_the_parts_a_saved_game_calls_stay_where_they_were(self):
        self.assertEqual((tf.NEAR_PART, self.streets), (1, [480, 493, 506]))  # (3.0.6's)

    def test_the_line_is_said_the_first_time_only(self):
        self.assertIn("Golden eyes", self.at().text)
        self.assertEqual(self.at(night=1, day=9).text, "")

    def test_none_once_the_mistress_is_dead_or_while_some_are_about(self):
        self.assertEqual(self.at(settled=True).made, [])
        self.assertEqual(self.at(about=30).made, [])

    def test_near_one_it_is_a_fight_by_night_and_gone_by_day(self):
        for hour in range(24):
            run = Street(self.code, hour, tf.NEAR_PART, about=5)
            self.assertEqual((run.fight, run.gone), (hour in NIGHTS, int(hour in DAYS)), hour)
            self.assertEqual("sunlight" in run.text, hour in DAYS)
        self.assertEqual(Street(self.code, 12, tf.NEAR_PART).text, "")  # (none about)

    def test_day_and_night_off_does_nothing(self):
        code, streets, _ = tf.script(night=False)
        self.assertEqual((len(code), streets), (len(self.code), self.streets))  # (a saved game's places stay good)
        for at in (tf.NEAR_PART, *streets):
            self.assertEqual(code[at], tf.EXIT)

    def test_the_switch(self):
        self.assertNotIn(tf.STILL, ravager.skipped({}))
        self.assertIn(tf.STILL, ravager.skipped({"night_tint": False}))
        self.assertIn(tf.SKIP, ravscripts.script_fix_names())

    def test_small(self):
        self.assertEqual(sizes.RAV_NAMES["Feyr"], "S")
        self.assertIn(tf.NUMBER, areastory.LOADER_WORDS["wotr"])
        self.assertNotIn(tf.NUMBER, journal.NUMBERS)


def chunks(name):
    with open(os.path.join(RAV, name), "rb") as f:
        return gff.read_gff(f.read())


@unittest.skipUnless(os.path.isfile(os.path.join(RAV, "GPLDATA.GFF")), "needs the sequel's files (DSUN_WOTR)")
class GameFile(unittest.TestCase):
    def test_the_streets_are_added_and_the_rest_stays(self):
        scripts = chunks("GPLDATA.GFF")
        self.assertNotIn(("GPL ", tf.SCRIPT), scripts)
        master = scripts["MAS ", tf.AREA]
        for skip, boxes in ((frozenset(), len(tf.STREETS)), (frozenset([tf.STILL]), 0)):
            made = tf.script_chunks(scripts, skip)
            self.assertEqual(set(made), {("MAS ", tf.AREA), ("GPL ", tf.SCRIPT), kalzith.ENTRIES})
            entries = made[kalzith.ENTRIES]  # (a save keeps a hook by its entry)
            places = {e[1] for e in kalzith.ENTRY.iter_unpack(entries) if e[2] == tf.SCRIPT}
            self.assertEqual(len(places), 2 + len(tf.STREETS))
            now = made["MAS ", tf.AREA]
            self.assertEqual(now[:tf.AT], master[:tf.AT])
            ours = [op for op in gpl.decode(now, b"") if op.code == 0x6A and op.args[5] == ("n", tf.SCRIPT)]
            self.assertEqual(len(ours), boxes)
            self.assertTrue(gpl.decode(made["GPL ", tf.SCRIPT], b""))
        self.assertEqual(tf.script_chunks({**scripts, ("MAS ", tf.AREA): master[:tf.AT] + bytes(40)}), {})

    def test_no_script_uses_the_number(self):
        scripts = chunks("GPLDATA.GFF")

        def names(node):
            if isinstance(node, gpl.Op):
                node = node.args
            if isinstance(node, dict):
                node = list(node.values())
            if isinstance(node, (list, tuple)):
                if len(node) == 3 and node[0] == "var" and node[1] in (7, 135):
                    yield node[2]
                for part in node:
                    yield from names(part)
        for key, script in scripts.items():
            if key[0] in ("GPL ", "MAS "):
                for op in gpl.decode(script, b""):
                    self.assertNotIn(tf.NUMBER, list(names(op.args)), key)

    def test_the_creature(self):
        objects = chunks("OBJEX.GFF")
        self.assertFalse([k for k in objects if k[1] == tf.OBJECT and k[0] != "GPL "])
        made = tf.object_chunks(objects)
        great, = struct.unpack_from("<H", objects["OJFF", tf.GREAT], 12)
        self.assertEqual(struct.unpack_from("<H", made["OJFF", tf.OBJECT], 12)[0], tf.OBJECT)
        records, _ = dataitems.records(made["RDFF", tf.OBJECT])
        self.assertIn(b"Feyr\0", records[0].data)
        self.assertNotIn(b"Great", records[0].data)
        for kind in ("BMP ", "CBMP"):
            small, big = made[kind, tf.OBJECT], objects[kind, great]
            self.assertEqual(small[4:6], big[4:6])  # (as many frames)
            rows = sequelicons.decode(small, 0)
            whole = sequelicons.decode(big, 0)
            self.assertEqual(len(rows), -(-len(whole) * tf.SCALE[0] // tf.SCALE[1]))
        self.assertEqual(tf.object_chunks({k: v for k, v in objects.items() if k != ("OJFF", tf.GREAT)}), {})
        self.assertEqual(tf.object_chunks({**objects, ("BMP ", tf.OBJECT): b""}), {})


if __name__ == "__main__":
    unittest.main()
