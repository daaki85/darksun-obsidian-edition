"""The people's classes, weapon specs, kits and scores (npckits.py): the tables and the bytes by themselves, and, with
the games' folders (DSUN_SL, DSUN_WOTR), every record they change."""

import os
import re
import struct
import sys
import unittest
from collections import defaultdict
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import areasheet, dataitems, game, gff, kitpages, npckits, ownsheet, ravager, specialize, worldgear  # noqa: E402

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
PENS = "RGN29.GFF"
ASM = Path(__file__).resolve().parents[1] / "dos"


kits_on = mock.patch.object(game, "RULES_IN_FORCE", game.RULES_IN_FORCE | game.RULE_KITS)


def skill(kinds, cls, level, kind, kit=0):
    sheet = bytearray(game.SHEET_SIZE)
    sheet[game.SHEET_RACE] = 1
    sheet[game.SHEET_CLASSES], sheet[game.SHEET_LEVELS] = cls, level
    sheet[game.SPEC_SLOTS:game.SPEC_SLOTS + len(kinds)] = kinds
    sheet[game.KIT_SHEET] = kit
    return specialize.kind_skill(bytes(sheet), specialize.KINDS.index(kind))


@kits_on
class TableTests(unittest.TestCase):
    def test_each_person_once(self):
        for table in (npckits.SL, npckits.WAKE):
            objects = [obj for change in table for obj in change.objects]
            self.assertEqual(len(objects), len(set(objects)))

    def test_only_a_boss_has_mastery(self):
        guard = npckits.spec_bytes(("long sword", "javelin"), True, False)
        boss = npckits.spec_bytes(("long sword", "javelin"), True, False, boss=True)
        self.assertEqual(skill(guard, 9, 12, "long sword"), specialize.SPECIAL)
        self.assertEqual(skill(guard, 9, 12, "long sword", kit=1), specialize.SPECIAL)  # (a Myrmidon's two)
        self.assertEqual(skill(boss, 9, 12, "long sword"), specialize.GRAND)
        self.assertEqual(skill(boss, 9, 7, "long sword"), specialize.MASTER)
        with self.assertRaises(ValueError):
            npckits.spec_bytes(("long sword", "axe", "club"), True, False)

    def test_a_templar_and_a_defiler_have_kits(self):
        sheet = bytearray(game.SHEET_SIZE)
        sheet[game.SHEET_RACE], sheet[game.KIT_SHEET] = 1, 3
        for cls, kit in ((19, "Crusader"), (18, "Arcanist")):
            sheet[game.SHEET_CLASSES] = cls
            self.assertEqual(kitpages.kit_at(bytes(sheet), 0), kitpages.KIT_IDS[kit])

    def test_the_helpers_know_the_same_classes(self):
        for name in ("dsclog.asm", "dsclog2.asm"):
            row = re.search(r"^kit_class_of db ([\d, ]+)", (ASM / name).read_text("latin-1"), re.M).group(1)
            self.assertEqual([int(n) for n in row.split(",")], [kitpages.KIT_CLASS[c] for c in range(1, 20)], name)

    def test_hit_points(self):
        self.assertEqual(npckits.hit_points(9, 7, 17), 59)   # (7d10 + 21)
        self.assertEqual(npckits.hit_points(18, 9, 15), 31)  # (9d4 + 9)
        self.assertEqual(npckits.hit_points(12, 20, 20), 71)  # (9d6 + 18, and 2 a level after the 9th)

    def test_a_layouts_specs(self):
        with self.assertRaises(ValueError):
            areasheet.with_specs([None, None], False, ["long sword", "long sword"])
        with self.assertRaises(ValueError):
            areasheet.with_specs([None, None], False, ["butter knife"])


def read(rdff, wake):
    recs, _ = dataitems.records(rdff)
    return recs, areasheet.read(recs, wake)


@kits_on
@unittest.skipUnless(SL and os.path.isfile(os.path.join(SL, "SEGOBJEX.GFF")), "needs the game's folder (DSUN_SL)")
class ShatteredLandsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = gff.read_gff(Path(SL, "SEGOBJEX.GFF").read_bytes())
        cls.before = {**cls.stock, **worldgear.data_chunks(cls.stock, {})}
        cls.made = npckits.object_chunks(cls.before)
        cls.after = {**cls.before, **cls.made}

    def test_everybody_is_changed(self):
        for change in npckits.SL:
            for obj in change.objects:
                recs, now = read(self.after["RDFF", obj], False)
                with self.subTest(obj=obj, name=now["name"]):
                    self.assertIn(("RDFF", obj), self.made)
                    if change.kit:
                        ids = kitpages.kit_ids(recs[1].data)
                        self.assertEqual(list(ids), [kitpages.KIT_IDS[change.kit]])
                    for name in change.specs:
                        want = (specialize.EXPERT if change.kit in ("Crusader", "Swashbuckler") else
                                specialize.SPECIAL)
                        have = specialize.kind_skill(recs[1].data, specialize.KINDS.index(name))
                        if change.boss and name == change.specs[0]:
                            self.assertGreater(have, specialize.SPECIAL)
                        elif change.kit != "Swashbuckler":
                            self.assertEqual(have, want, name)

    def test_the_shields(self):
        """Legcrusher's, whose polearm takes one of a half-giant's hands, but not the Guards' on the same sheet."""
        def shields(obj):
            return sum(npckits.item_type(r) == npckits.SHIELD for r in dataitems.items_of(self.after["RDFF", obj]))
        for change in npckits.SL:
            for obj in change.shield:
                self.assertEqual(shields(obj), 1, obj)
        self.assertEqual((shields(326), shields(293)), (1, 0))

    def test_the_named_foes_are_stronger_never_weaker(self):
        for obj, scores in npckits.SL_SCORES.items():
            now, was = read(self.after["RDFF", obj], False)[1], read(self.before["RDFF", obj], False)[1]
            for key, least in zip(("STR", "DEX", "CON"), scores):
                self.assertGreaterEqual(now[key], max(least, was[key]), (obj, key))
            self.assertGreaterEqual(now["max hp"], was["max hp"])
            self.assertEqual(now["hp"], now["max hp"])

    def sheets(self, chunks, path):
        words = defaultdict(set)
        for (kind, _), etab in gff.read_gff(path.read_bytes()).items():
            if kind != "ETAB":
                continue
            for at in range(0, len(etab) - 7, 8):
                rdff = chunks.get(("RDFF", -struct.unpack_from("<h", etab, at + 6)[0]))
                if rdff is None:
                    continue
                recs, _ = dataitems.records(rdff)
                if len(recs) > 1 and len(recs[1].data) >= game.SHEET_SIZE:
                    words[ownsheet.word(recs[1].data)].add(at)
        return len(words)

    def test_every_map_has_room_for_the_sheets(self):
        for path in Path(SL).glob("RGN*.GFF"):
            if path.name == "RGNFF.GFF":  # (no map: the people that scripts make)
                continue
            before, after = self.sheets(self.before, path), self.sheets(self.after, path)
            self.assertLessEqual(after, max(before, ownsheet.COUNT - ownsheet.FIRST - 1), path.name)
            if path.name == PENS:  # (Celgor's own there too)
                self.assertLessEqual(after, 10)

    def test_the_mods_maps_start_from_the_games_people(self):
        plain = npckits.without(self.after, self.stock)
        for (_, obj), rdff in plain.items():
            recs, was = dataitems.records(rdff)[0], dataitems.records(self.before["RDFF", obj])[0]
            self.assertEqual([r.data for r in recs[:2]], [r.data for r in dataitems.records(self.stock["RDFF", obj])[0][:2]])
            self.assertLessEqual(len(recs), len(was))
        self.assertTrue(set(self.made) <= set(plain) | {key for key in self.made if key not in self.stock})


@kits_on
@unittest.skipUnless(WOTR and os.path.isfile(os.path.join(WOTR, "OBJEX.GFF")), "needs the sequel's folder (DSUN_WOTR)")
class RavagerTests(unittest.TestCase):
    def test_everybody_is_changed(self):
        chunks = gff.read_gff(Path(WOTR, "OBJEX.GFF").read_bytes())
        chunks.update(ravager.resized_chunks(chunks, game.SHEET_SIZE + 1))
        made = npckits.object_chunks(chunks, wake=True)
        for change in npckits.WAKE:
            for obj in change.objects:
                recs, now = read(made["RDFF", obj], True)
                with self.subTest(obj=obj, name=now["name"]):
                    if change.kit:
                        self.assertEqual(now["kit"], npckits.kit_number(now, change.kit))
                    kinds = game.specs_of(recs[1].data[ravager.GAME_SHEET_SIZE:ravager.GAME_SHEET_SIZE + 4])[0]
                    names = [specialize.KINDS[k - 1] for k in kinds if k]
                    self.assertEqual(set(names) - {npckits.FILLER}, set(change.specs))
                    if change.specs and now["class 1"] == npckits.FIGHTER:
                        self.assertEqual(names[0] == npckits.FILLER, not change.boss)


if __name__ == "__main__":
    unittest.main()
