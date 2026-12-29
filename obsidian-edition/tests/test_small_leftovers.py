"""The small faults of the 2026-12-28 playtests that were left over: names, doors, faces and lines."""

import os
import struct
import types
import unittest

from dsloader import dataitems, dicelog, fighttally, gff, gpl, ravager, ravlog, ravobjects, ravscripts, scriptfixes, targeting, widesheet

SL, WOTR = os.environ.get("DSUN_SL", ""), os.environ.get("DSUN_WOTR", "")


def files(folder, name):
    with open(os.path.join(folder, name), "rb") as f:
        return f.read()


class KeyTests(unittest.TestCase):
    def test_each_key_once_and_named_in_the_log(self):
        objects = [obj for _, _, them in ravager.KEY_NAMES.values() for obj in them]
        self.assertEqual(len(objects), len(set(objects)))
        for obj, (_, name) in ravager.KEYS.items():
            self.assertEqual(name, ravlog.RavGameData._ITEM_LABELS[obj, "Key"])  # (a save from before the names)
            self.assertEqual("rav key", widesheet.RAV_PACK_NAMES[name])

    @unittest.skipUnless(WOTR, "needs the game's files (DSUN_WOTR)")
    def test_the_places_no_item_carries(self):
        resources, objects = (gff.read_gff(files(WOTR, name)) for name in ("RESOURCE.GFF", "OBJEX.GFF"))
        lines = resources["TEXT", 1000].splitlines()
        self.assertEqual({entry: old for entry, (old, _, _) in ravager.KEY_NAMES.items()},
                         {entry: lines[entry - 1] for entry in ravager.KEY_NAMES})
        carried = set()
        for (kind, _), data in objects.items():
            if kind == "RDFF":
                try:
                    carried |= {struct.unpack_from("<H", r.data, 0x14)[0] for r in dataitems.records(data)[0]
                                if r.kind == dataitems.ITEM and len(r.data) >= 0x16}
                except (ValueError, struct.error):
                    pass
        self.assertFalse(carried & set(ravager.KEY_NAMES))
        named = ravobjects.key_names(objects)
        for obj, (entry, _) in ravager.KEYS.items():
            item = dataitems.records(named["RDFF", obj])[0][0].data
            self.assertEqual(entry, struct.unpack_from("<H", item, 0x14)[0])

    def test_another_releases_list_keeps_its_keys(self):
        self.assertEqual({}, ravobjects.key_names({}))
        self.assertIn(ravager.KEYS_SKIP, [name for name, _ in ravobjects.OBJECT_MENDS])


class ScriptTests(unittest.TestCase):
    @unittest.skipUnless(SL, "needs the game's files (DSUN_SL)")
    def test_shattered_lands(self):
        scripts, _ = gpl.load_scripts(files(SL, "GPLDATA.GFF"))
        for script, at in ((138, 0x6A8), (93, 0x1026), (93, 0x10CF)):
            fixed = scriptfixes.repaired(script, scripts["GPL ", script])
            self.assertEqual(scriptfixes.JUMP, fixed[at])

    @unittest.skipUnless(WOTR, "needs the game's files (DSUN_WOTR)")
    def test_wake(self):
        scripts, _ = gpl.load_scripts(files(WOTR, "GPLDATA.GFF"))
        for script, places in ((326, (0x2B6,)), (131, (0xE8E, 0xEAA, 0xF12, 0xF33))):
            repairs = [r for r in ravscripts.SCRIPT_DETOURS if r.script == script]
            fixed = scriptfixes.repaired(script, scripts["GPL ", script], repairs, ravscripts.SEQUEL_LONGEST)
            self.assertEqual({scriptfixes.JUMP}, {fixed[at] for at in places})


class BarrierTests(unittest.TestCase):
    """Prismatic Sphere's layers run the wall's code: which one stands is read from the map."""

    def data(self, *areas, members=()):
        memory = bytearray(0x80000)
        gd = ravlog.RavGameData.__new__(ravlog.RavGameData)
        gd.ds, gd.load_seg = 0x1000, 0x2000
        gd.guest = types.SimpleNamespace(read=lambda at, n: bytes(memory[at:at + n]))
        for n, row in enumerate(areas):
            memory[gd.ds * 16 + targeting.MAP_THINGS + (60 + n) * targeting.MAP_THING_SIZE + ravlog.THING_AREA] = row + 1
        struct.pack_into("<H", memory, gd.ds * 16 + ravlog.AREA_MEMBERS, len(members))
        for n, (who, row) in enumerate(members):
            struct.pack_into("<HB", memory, (gd.load_seg + ravlog.AREA_MEMBERS_SEG) * 16 + ravlog.AREA_MEMBERS_OFF + 3 * n, who, row)
        return gd

    def test_which_one_stands(self):
        wall, sphere = ravlog.WALL_AREA, ravlog.SPHERE_AREA
        self.assertEqual(109, self.data(sphere).barrier(100, 5))
        self.assertEqual(100, self.data(wall).barrier(100, 5))
        self.assertEqual(100, self.data().barrier(100, 5))
        both = self.data(wall, sphere, members=((5, sphere), (6, wall)))
        self.assertEqual((109, 100, 100), tuple(both.barrier(100, who) for who in (5, 6, 7)))

    def test_other_spells_are_left_alone(self):
        self.assertEqual(52, self.data(ravlog.SPHERE_AREA).barrier(52, 5))


class LineTests(unittest.TestCase):
    def test_a_lost_fight_is_told_as_lost(self):
        tally = fighttally.FightTally(lambda name: False)
        tally.feed(["Round 1: Lex 25", "Round 2: Lex 25"])
        self.assertTrue(tally.end(lost=True)[0].startswith("Fight lost, with the whole party down: "))

    def log(self, creature):
        log = dicelog.DiceLog.__new__(dicelog.DiceLog)
        log.game = types.SimpleNamespace(combatant_creature=lambda c: creature)
        log._cast = (77, 105)
        return log

    def test_a_chests_spell_is_a_traps(self):
        self.assertEqual("a trap's ", self.log(None)._thing_casts(105))
        self.assertEqual("", self.log(3)._thing_casts(105))
        self.assertEqual("", self.log(None)._thing_casts(106))
        self.assertEqual("", self.log(None)._thing_casts(None))


if __name__ == "__main__":
    unittest.main()
