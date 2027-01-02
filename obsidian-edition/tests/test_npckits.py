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

from dsloader import bookmoves, areasheet, dataitems, game, gff, kitpages, npckits, ownsheet, ravager, ravgear, specialize, worldgear  # noqa: E402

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
        def points(cls, level, con, arcanist=False):
            return npckits.dice_points(cls, level, arcanist) + npckits.con_points(cls, level, con)
        self.assertEqual(points(9, 7, 17), 59)  # (7d10 + 21)
        self.assertEqual(points(18, 9, 15), 31)  # (9d4 + 9)
        self.assertEqual(points(18, 9, 15, arcanist=True), 27)  # (9d3 + 9: the kit's hit die)
        self.assertEqual(points(12, 20, 20), 71)  # (9d6 + 18, and 2 a level after the 9th)
        self.assertEqual([npckits.con_points(9, 1, con) for con in range(14, 26)], [0, 1, 2, 3, 4, 5, 5, 6, 6, 6, 7, 7])
        self.assertEqual([npckits.con_points(1, 1, con) for con in (14, 15, 16, 25)], [0, 1, 2, 2])

    def test_a_warriors_attacks(self):
        self.assertEqual([npckits.warrior_halves(n) for n in (1, 6, 7, 12, 13, 20)], [3, 3, 4, 4, 5, 5])

    def test_a_layouts_specs(self):
        with self.assertRaises(ValueError):
            areasheet.with_specs([None, None], False, ["long sword", "long sword"])
        with self.assertRaises(ValueError):
            areasheet.with_specs([None, None], False, ["butter knife"])


def read(rdff, wake):
    recs, _ = dataitems.records(rdff)
    return recs, areasheet.read(recs, wake)


def altered(rdff, wake, **fields):
    recs, end = dataitems.records(rdff)
    recs = list(recs)
    areasheet.apply(recs, wake, {key.replace("_", " "): value for key, value in fields.items()})
    return dataitems.chunk(recs, end)


def strangers(chunks, path, sign, wake):
    """The pairs of people of a map's own placements who share a sheet's word with other numbers on the sheet, and how
    many sheets the map's people take."""
    words = defaultdict(lambda: defaultdict(set))
    for (kind, _), etab in gff.read_gff(path.read_bytes()).items():
        for at in range(0, len(etab) - 7, 8) if kind == "ETAB" else ():
            obj = sign * struct.unpack_from("<h", etab, at + 6)[0]
            if ("RDFF", obj) in chunks:
                found = npckits._sheet(chunks["RDFF", obj], 14 if wake else 16)
                if found is not None:
                    words[found[0]][found[1]].add(obj)
    return {obj for sheets in words.values() if len(sheets) > 1 for people in sheets.values() for obj in people}, len(words)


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
                self.assertGreaterEqual(now[key], max(least, was[key], was["base " + key]), (obj, key))
                self.assertEqual(now["base " + key], now[key], (obj, key))
            self.assertGreaterEqual(now["hp"], max(was["max hp"], was["hp"]))
            self.assertEqual(now["hp"], now["max hp"])
            self.assertEqual(now["rolled hp"], now["max hp"] - npckits.con_points(now["class 1"], now["level 1"], now["CON"]))

    def test_nobody_gets_anothers_sheet(self):
        """The first of a word's people on a map gives all of them its sheet: only the game's own villagers differ."""
        for path in Path(SL).glob("RGN*.GFF"):
            if path.name != "RGNFF.GFF":  # (no map)
                self.assertEqual(strangers(self.after, path, -1, False)[0] & {obj for _, obj in self.made}, set(), path.name)
        word = {obj: npckits._sheet(self.after["RDFF", obj], 16)[0] for obj in (85, 100, 181, 229, 14, 72)}
        self.assertNotEqual(word[85], word[100])  # (the Dag Prisoner and the Dagolar Guard)
        self.assertEqual((word[181], word[14]), (word[229], word[72]))
        self.assertEqual(npckits._sheet(self.after["RDFF", 85], 16), npckits._sheet(self.before["RDFF", 85], 16))

    def test_the_words_are_nobody_elses(self):
        stock = {npckits._sheet(rdff, 16)[0] for (kind, _), rdff in self.before.items() if kind == "RDFF" and npckits._sheet(rdff, 16)}
        self.assertFalse(stock & set(range(npckits.APART - 100, npckits.WORDS + 1)))
        self.assertLess(len(npckits.SL), npckits.WORDS - npckits.APART)

    def test_attacks_by_the_rule(self):
        for change in npckits.SL:
            for obj in change.objects if change.specs and change.halves else ():
                now = read(self.after["RDFF", obj], False)[1]
                self.assertEqual(now["attacks x2"], npckits.warrior_halves(now["level 1"]), (obj, now["name"]))
        self.assertEqual(read(self.after["RDFF", 272], False)[1]["attacks x2"], 4)  # (Elite Guards, level 12)

    def test_an_unexpected_record_stays_whole(self):
        """Another class than the kit's, another level than the attacks', a record cut short: as they were, and no others changed."""
        odd = {200: altered(self.before["RDFF", 200], False, **{"class 1": 17}),
               22: altered(self.before["RDFF", 22], False, **{"class 1": 17}),
               23: altered(self.before["RDFF", 23], False, **{"class 1": 17}),
               195: altered(self.before["RDFF", 195], False, **{"level 1": 13}),
               77: self.before["RDFF", 77][:40]}
        made = npckits.object_chunks({**self.before, **{("RDFF", obj): rdff for obj, rdff in odd.items()}})
        for obj, rdff in odd.items():
            self.assertEqual(made.get(("RDFF", obj), rdff), rdff, obj)
        self.assertEqual(made["RDFF", 29], self.made["RDFF", 29])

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
        walking = {**self.stock, **bookmoves.changed(self.stock, False)}
        for (_, obj), rdff in plain.items():
            recs, was = dataitems.records(rdff)[0], dataitems.records(self.before["RDFF", obj])[0]
            self.assertEqual([r.data for r in recs[:2]], [r.data for r in dataitems.records(walking["RDFF", obj])[0][:2]])
            self.assertLessEqual(len(recs), len(was))
        self.assertTrue(set(self.made) <= set(plain) | set(bookmoves.changed(self.before, False)) | {key for key in self.made if key not in self.stock})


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
                    self.assertEqual(now["kit"], npckits.kit_number(now, change.kit) if change.kit else 0)
                    kinds = game.specs_of(recs[1].data[ravager.GAME_SHEET_SIZE:ravager.GAME_SHEET_SIZE + 4])[0]
                    names = [specialize.KINDS[k - 1] for k in kinds if k]
                    self.assertEqual(set(names) - {npckits.FILLER}, set(change.specs))
                    if change.specs and now["class 1"] == npckits.FIGHTER:
                        self.assertEqual(names[0] == npckits.FILLER, not change.boss)
                        if not change.boss:  # (the later places' mastery begins at 17, and the filler's is for nothing)
                            self.assertLess(now["level 1"], 17)
                            carried = {specialize.kind_of(npckits.item_type(r)) for r in npckits.all_items(made["RDFF", obj])}
                            self.assertNotIn(specialize.KINDS.index(npckits.FILLER), carried)
                    if obj in change.shield:
                        self.assertEqual(sum(npckits.item_type(r) == npckits.WAKE_SHIELD
                                             for r in npckits.all_items(made["RDFF", obj])), 1)
                        shield = next(r for r in recs if r.kind == dataitems.ITEM and npckits.item_type(r.data) == npckits.WAKE_SHIELD)
                        first = shield
                        while first.level == dataitems.NEXT:
                            first = recs[first.of]
                        self.assertEqual(first.flags, ravgear.WORN)  # (in the pack it would be for nothing)

    def test_nobody_gets_anothers_sheet(self):
        chunks = gff.read_gff(Path(WOTR, "OBJEX.GFF").read_bytes())
        chunks.update(ravager.resized_chunks(chunks, game.SHEET_SIZE + 1))
        after = {**chunks, **npckits.object_chunks(chunks, wake=True)}
        for path in Path(WOTR).glob("RGN*.GFF"):
            if path.name != "RGN0FF.GFF":
                people, count = strangers(after, path, 1, True)
                self.assertEqual(people, set(), path.name)
                self.assertLessEqual(count, 9, path.name)


if __name__ == "__main__":
    unittest.main()
