"""What a party brings into Wake of the Ravager (dsloader/carried.py): its story, its letters, its changed items."""

import json
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gamefolder import link  # noqa: E402
from test_ravtransfer import made_save  # noqa: E402
from dsloader import (areaitems, areanumbers, areas, areastory, carried, dataitems, gff, gpl, icons,  # noqa: E402
                      itemtables, kalzith, launch, messengers, quests, ravager, ravgear, ravitems, ravtransfer as rt)

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")


def saved(flags=(), bits=()):
    """A save's three chunks of story, with FLAGS and the BITS (number, bit) set: the long numbers, as numbers from
    200 on, follow the short ones."""
    marks, numbers, longs = (bytearray(size) for size in carried.SAVED_SIZES)
    for n in flags:
        marks[n // 8] |= 1 << n % 8
    for n, bit in bits:
        held, at = (numbers, n * 2) if n < 200 else (longs, (n - 200) * 2)
        struct.pack_into("<H", held, at, struct.unpack_from("<H", held, at)[0] | 1 << bit)
    return {key: bytes(data) for key, data in zip(carried.SAVED, (marks, numbers, longs))}


def holds(words, fact):
    word, bit = carried.place(fact)
    return bool(struct.unpack_from("<H", words, (word - carried.WORDS[0]) * 2)[0] >> bit & 1)


class StoryTests(unittest.TestCase):
    def test_each_fact_from_its_own_flag(self):
        for fact, conditions in carried.FACTS.items():
            for kind, *at in conditions:
                save = saved([at[0]]) if kind == "flag" else saved(bits=[at])
                words = carried.words(carried.story(save))
                self.assertTrue(words[0] >> carried.CAME & 1)
                told = {f for f in carried.FACTS if holds(words, f)}
                self.assertIn(fact, told)
                self.assertTrue(all((kind, *at) in carried.FACTS[f] for f in told), (fact, told))

    def test_places_are_kept(self):
        """A saved game holds the bits: a new fact goes at the end."""
        self.assertEqual(carried.place("escaped the slave pens"), (188, 1))
        self.assertEqual(carried.place("won the last battle"), (188, 2))
        self.assertEqual(carried.place("stopped Pehtucl's last letter"), (189, 0))
        self.assertEqual(carried.place("made the pact"), (190, 15))
        self.assertLess(len(carried.FACTS), 16 * len(carried.WORDS))
        self.assertTrue(set(carried.WORDS) <= areastory.LOADER_WORDS["wotr"])
        with self.assertRaisesRegex(ValueError, "no story fact"):
            carried.place("won the war")

    def test_a_short_save(self):
        self.assertEqual(carried.story({}), bytes(carried.STORY_SIZE))
        self.assertEqual(carried.words(bytes(carried.STORY_SIZE)), b"\x01" + bytes(15))

    def test_the_layouts_flags(self):
        """The facts the mod's own maps set are read where those keep them."""
        flags = {}
        for path in (areas.LAYOUTS / "sl").glob("*.json"):
            flags.update({name: areastory.location(at) for name, at in json.loads(path.read_text()).get("flags", {}).items()})
        for fact, name in {"met Kalkin": "Met Kalkin", "spared Kurzak": "Kurzak spared", "stopped the basin": "Basin done",
                           "fed the hungry in Draj": "Fed the hungry", "heard news of Raam": "Raam news",
                           "worked for House Tsalaxa": "Hired", "freed the young ssurrans": "Pens freed",
                           "cured the heir": "Heir cured", "the Druid died": "Druid dead", "made the pact": "Pact",
                           "Toma died": "Toma dead", "killed the shapechangers' ruler": "Ruler fallen"}.items():
            self.assertIn(("bit", *flags[name]), carried.FACTS[fact], fact)
        for n, fact in enumerate(("stopped Pehtucl's first letter", "stopped Kalkin's first letter",
                                  "stopped Kalkin's second letter", "stopped Pehtucl's last letter"), 1):
            self.assertEqual(carried.FACTS[fact], (("bit", *messengers.intercepted(n)),))


class NameTests(unittest.TestCase):
    def test_two_rows(self):
        kept = [b"Key", b"Messenger's Scroll"]  # (an older transfer's, cut)
        first = ravager.KEEPSAKE_NAMES_FIRST
        self.assertEqual(ravitems.kept_name(kept, b"Key"), first)
        self.assertEqual(ravitems.kept_name(kept, b"Messenger's Scroll"), first + 2)
        self.assertEqual(ravitems.kept_name(kept, b"Messenger's Scroll"), first + 2)
        self.assertEqual(ravitems.kept_name(kept, b"Unsent Letter"), first + 4)
        table = ravager.item_names(kept)
        shown = lambda n: table[(n - ravager.NAMES_GAME) * 16:].split(b"\0")[0]  # noqa: E731
        self.assertEqual([shown(first + i) for i in (0, 1, 2, 4)],
                         [b"Key", b"Messenger's Scr", b"Messenger's Scroll", b"Unsent Letter"])

    def test_no_room_for_a_second_row(self):
        room = ravager.RAV_NAMES_FIRST - ravager.KEEPSAKE_NAMES_FIRST
        kept = [b"%d" % n for n in range(room - 1)]
        self.assertEqual(ravitems.kept_name(kept, b"Messenger's Scroll"), ravager.RAV_NAMES_FIRST - 1)
        self.assertEqual(ravitems.kept_name(kept, b"Letter"), ravager.NO_NAME)
        self.assertEqual(len(ravager.item_names(kept)), ravager.NAME_STORAGE_ROWS * 16)
        at = (ravager.RAV_NAMES_FIRST - 1 - ravager.NAMES_GAME) * 16
        self.assertEqual(ravager.item_names(kept)[at:at + 32].split(b"\0")[0], b"Messenger's Scr")


    def test_a_name_wider_than_the_item_box(self):
        class Font:
            def glyph(self, ch):
                return (2 if ch in "il' " else 6), b""
        names = ravitems.Names(bytes(25 * 4), b"", font=Font(), area={440: b"Wandering Trader's Sword", 441: b"Mmmmmmmmmmmmmmm",
                                                                    442: b"Illili's Illili Illil"})
        self.assertEqual([names.fitting(names.area[n]) for n in (440, 441, 442)],
                         [b"Wandering Trader", b"Mmmmmmmmmmmmmmm", names.area[442]])
        names.number(440)
        self.assertEqual(names.kept, [b"Wandering Trader", ravitems.SECOND_ROW])


class PaperTests(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual(set(ravitems.PAPERS), {messengers.STOCK_LETTER, messengers.UNSENT, *(m.letter for m in messengers.PEOPLE)})
        self.assertTrue(all(30000 <= n <= 30999 for n in ravitems.PAPERS.values()))
        self.assertEqual({ravitems.own_object(sl): new for sl, new in ravitems.PAPERS.items()},
                         {new: new for new in ravitems.PAPERS.values()})
        self.assertTrue(all(rt.is_own(n) for n in (*ravitems.PAPERS.values(), 19100, 20001)))
        self.assertEqual([ravitems.own_object(n) for n in (9849, 9900, 9999)], [29849, 19100, 19199])

    def test_an_older_transfers_letter(self):
        old, new = 14058, ravitems.PAPERS[30058]
        kept = {("OJFF", old): bytes(20), ("BMP ", old): b"picture", ravitems.NAMES_CHUNK: b"Messenger's Scroll\n",
                ("RDFF", old): ravitems.item_records(old, 2000, bytes(15), 14, ravager.KEEPSAKE_NAMES_FIRST, 0)}
        moved = ravitems.papers_moved(kept)
        self.assertEqual(moved[("BMP ", new)], b"picture")
        self.assertEqual(struct.unpack_from("<H", moved[("OJFF", new)], ravitems.OJFF_ICON)[0], new)
        rec = dataitems.records(moved[("RDFF", new)])[0][0].data
        self.assertEqual((-struct.unpack_from("<h", rec)[0], struct.unpack_from("<H", rec, ravitems.ITEM_NAME)[0]),
                         (new, ravager.KEEPSAKE_NAMES_FIRST + 1))
        self.assertEqual({k: v for k, v in moved.items() if k in kept and k != ravitems.NAMES_CHUNK},
                         {k: v for k, v in kept.items() if k != ravitems.NAMES_CHUNK})
        self.assertEqual(ravitems.papers_moved(moved), moved)  # (once)
        item = dataitems.records(kept[("RDFF", old)])[0][0].data
        self.assertEqual(ravgear.mended(item)[0], new)
        self.assertIsNone(ravgear.mended(rec))


class LayoutTests(unittest.TestCase):
    def test_editor_words(self):
        try:
            from dsloader import areaeditstory
        except ImportError as e:
            self.skipTest(str(e))  # (no tkinter here)
        for text, test in (("past won the last battle", {"past": "won the last battle"}),
                           ("has brought 30063", {"has": {"brought": 30063}}),
                           ("has brought 60/letter", {"has": {"brought": {"area": 60, "item": "letter"}}}),
                           ("quantity brought 1017 >= 2", {"quantity": [{"brought": 1017}, ">=", 2]})):
            self.assertEqual(areaeditstory.parse_test(text), test)
            self.assertEqual(areaeditstory.test_text(test), text)
        node, = areaeditstory.parse("Line A letter.\ntake brought 30063", True)
        self.assertEqual(node["actions"], [{"take": {"brought": 30063}}])

    def test_a_maps_own_item(self):
        with tempfile.TemporaryDirectory() as dos:
            areanumbers.own_file(dos, "sl").write_text(json.dumps({"60": {"item": {"letter": 41}}}))
            self.assertEqual(carried.brought({"area": 60, "item": "letter"}, dos=dos), 24641)
            self.assertEqual(carried.brought({"area": 60, "item": "other"}, dos=dos), carried.NOBODYS)
        for wrong in ({"area": 60}, {"area": "60", "item": "letter"}, "letter", 0):
            with self.assertRaises(ValueError):
                carried.brought(wrong)


@unittest.skipUnless(SL and WOTR, "needs both games")
class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.read = staticmethod(lambda folder, name: gff.read_gff(Path(folder, name).read_bytes()))
        cls.sl_scripts, cls.scripts = cls.read(SL, "GPLDATA.GFF"), cls.read(WOTR, "GPLDATA.GFF")
        cls.stock = areas.Stock(WOTR, "wotr", SL)

    def test_letters_in_every_map(self):
        made = carried.script_chunks(self.scripts, self.sl_scripts)
        maps = [k for k in self.scripts if k[0] == "MAS " and k[1] != 99]
        for key in maps:
            uses = {op.args[2][1]: op.args[1][1] for op in gpl.decode(made[key], b"") if op.code == 0x6D}
            self.assertLessEqual({-obj: n for obj, n in carried.SCRIPTS.items()}.items(), uses.items(), key)
            # (the game's letter, renamed by a map, still opens)
            self.assertEqual(uses[-ravitems.KNOWN[messengers.STOCK_LETTER]], uses[-ravitems.PAPERS[messengers.STOCK_LETTER]])
        entries = made[kalzith.ENTRIES]
        for n in carried.SCRIPTS.values():
            self.assertIn(kalzith.ENTRY.pack(carried.ENTRY + n - carried.SCRIPT, kalzith.START, n), entries)
        said = {}
        for obj, n in carried.SCRIPTS.items():
            said[obj] = "".join(a[1] for op in gpl.decode(made["GPL ", n], b"") if op.code == 0x4F for a in op.args if a[0] == "str")
        signed = {sl: said[new][-30:] for sl, new in ravitems.PAPERS.items()}
        for sl in (30058, 30062):
            self.assertTrue(signed[sl].endswith("Regards,Templar Pehtucl"), signed)
        for sl in (30060, 30061):
            self.assertTrue(signed[sl].endswith("Regards,Count Kalkin"), signed)
        self.assertIn("Tectuktitlay", said[ravitems.PAPERS[messengers.UNSENT]])
        self.assertEqual(carried.script_chunks({**self.scripts, ("GPL ", carried.SCRIPT): b"\x19"}, self.sl_scripts), {})

    def test_the_games_names_fit_the_item_box(self):
        from dsloader import names as own
        font = rt._font(self.read(WOTR, "RESOURCE.GFF"))
        table = next(v for k, v in sorted(self.sl_scripts.items()) if k[0] == "NAME")
        names = ravitems.Names(table, b"", font=font)
        for text in {*own.NAMES.values(), *messengers.NAMES.values(), b"Toma's Tally Cord", b"Spiritual Hammer",
                     b"Two-handed Sword"}:
            self.assertEqual(names.fitting(text), text)
        self.assertEqual(names.fitting(b"Wandering Trader's Sword"), b"Wandering Trader")

    def test_what_an_item_becomes(self):
        self.assertEqual(carried.brought(30063, self.stock), ravitems.PAPERS[30063])
        self.assertEqual(carried.brought(1013, self.stock), 614)  # (the Long Sword: the sequel's)
        self.assertEqual(carried.brought(1012, self.stock), 21012)  # (none there: the Loader's)
        with self.assertRaisesRegex(ValueError, "not an item"):
            carried.brought(194, self.stock)

    def test_tests_compile(self):
        story = areastory.Story.__new__(areastory.Story)
        story.stock, story.imports, story.objects, story.members = self.stock, None, self.stock.objects, []
        word, bit = carried.place("won the last battle")
        self.assertEqual(story.predicate({"past": "won the last battle"}, False), areastory.bit_is(word, bit))
        self.assertIn(("n", -ravitems.PAPERS[30063]), list(_leaves(story.predicate({"has": {"brought": 30063}}, False))))
        story.stock = areas.Stock(SL, "sl", WOTR)
        for test in ({"past": "won the last battle"}, {"has": {"brought": 30063}}):
            with self.assertRaisesRegex(ValueError, "Only Wake"):
                story.predicate(test, False)

    def test_a_changed_sword(self):
        """A Long Sword (1013) that a map maker renamed crosses as itself, the same one in every transfer; one as the
        game has it stays the sequel's or the Loader's plain one."""
        objects = self.read(SL, "SEGOBJEX.GFF")
        table = next(v for k, v in sorted(self.sl_scripts.items()) if k[0] == "NAME")
        entry = next(i for i in range(300) if table[i * 25:i * 25 + 25].split(b"\0")[0] == b"Bloodwrath")
        names = ravitems.Names(table, b"", area={440: b"The Long Night of Raam"})
        plain = dataitems.records(objects["RDFF", 1013])[0][0].data
        named, area, spell = (bytearray(plain) for _ in range(3))
        struct.pack_into("<H", named, ravitems.SL_ITEM_NAME, entry)
        struct.pack_into("<H", area, ravitems.SL_ITEM_NAME, 440)
        spell[ravitems.SL_ITEM_POWER] = 11
        items, book = bytes(plain + named + area + spell), []
        out = carried.changed(items, {0, 1, 2, 3}, objects, names, book)
        got = [rt.sl_object(out[i * rt.SL_ITEM:]) for i in range(4)]
        ours = areaitems.OBJECT_FIRST + 440 - areaitems.SL_NAME_FIRST  # (a map's: its slot's object, so Wake's maps find it)
        self.assertEqual(got, [1013, 9900, ours, 9901])
        self.assertTrue({("OJFF", ours), ("OJFF", 9901)} <= set(objects))
        again = carried.changed(items, {2}, objects, names, book)
        self.assertEqual([rt.sl_object(again[i * rt.SL_ITEM:]) for i in range(4)], [1013, 1013, ours, 1013])
        self.assertEqual(len(book), 2)


@unittest.skipUnless(SL and WOTR, "needs both games")
class MapItemTests(unittest.TestCase):
    """The items of a player's own map across: Codex's #1548 and #1551."""

    def setUp(self):
        self.folder = self.enterContext(tempfile.TemporaryDirectory())
        self.dos, self.wake = Path(self.folder, "dos"), Path(self.folder, "wake")
        self.maps = Path(self.folder, "areas")
        for path in (self.dos, self.wake, self.maps / "sl"):
            path.mkdir(parents=True)
        self.enterContext(mock.patch.object(areas, "LAYOUTS", self.maps))
        self.enterContext(mock.patch.object(launch, "DOS_DIR", str(self.dos)))
        for name in os.listdir(WOTR):
            if name.upper() in ("ITEMS.BIN", "OBJEX.GFF", "RESOURCE.GFF") or name.upper().startswith("RGN"):
                link(os.path.join(WOTR, name), self.wake / name)
        (self.wake / rt.ROSTER).write_bytes(rt._gff_file({("CHAR", 40): b"other"}))

    def start(self, items):
        """A start of Shattered Lands with map 60, whose ITEMS are these."""
        layout = {"version": 1, "game": "sl", "source": 2, "area": 60, "name": "Test", "tiles": [], "items": items}
        (self.maps / "sl" / "test.json").write_text(json.dumps(layout))
        objects = os.path.join(SL, "SEGOBJEX.GFF")
        icons.write_objects(objects, str(self.dos / icons.OBJECTS_FILE), launch.content({}))
        itemtables.write(os.path.join(SL, "GPLDATA.GFF"), str(self.dos / kalzith.SCRIPTS_FILE))
        self.assertIsNone(areas.install(SL, str(self.dos), "sl"), areas.LEFT_OUT)
        self.assertEqual(areas.LEFT_OUT, [])

    def cross(self, *held):
        """HELD, objects of Shattered Lands' as the start made them, taken across in the packs of the party's first
        two: each one's record in Wake, and the report's lines on what went wrong."""
        objects = gff.read_gff((self.dos / icons.OBJECTS_FILE).read_bytes())
        path = Path(self.folder, "PARTY.SAV")
        path.write_bytes(rt._gff_file(party([dataitems.records(objects["RDFF", obj])[0][0].data for obj in held])))
        moved, failed = rt.take_party(str(path), str(self.wake), SL, str(self.dos))
        roster = gff.read_gff((self.wake / rt.ROSTER).read_bytes())
        records = [r.data for m in moved for r in dataitems.records(roster["CHAR", m.place])[0] if r.kind == dataitems.ITEM]
        self.assertEqual(len(records), len(held))
        return records, failed

    def test_an_edited_stock_item(self):
        """"Edit stock" keeps the game's number in Shattered Lands. Wake's maps find it by its map and name."""
        blade = {"base": 1013, "name": "Night of Raam", "bonus": 2, "power": 11}
        self.start({"blade": {**blade, "edit": True}, "other": blade, "dawn": {"base": 30008, "name": "Isle Dawn", "edit": True}})
        stock = areas.Stock(WOTR, "wotr", SL)
        ref = {"area": 60, "item": "blade"}
        new = areaitems.OBJECT_FIRST + areanumbers.load(self.dos, "sl").maps["60"][areanumbers.ITEM]["other"]
        for _ in range(2):  # (the same in every transfer)
            records, failed = self.cross(*[1013] * 3, new)
            self.assertEqual(failed, [])
            got = [-struct.unpack_from("<h", r)[0] for r in records]
            self.assertEqual(got, [carried.brought(ref, stock)] * 3 + [carried.brought({**ref, "item": "other"}, stock)])
            self.assertNotEqual(got[0], got[3])
            self.assertEqual({r[ravitems.ITEM_PLUS] for r in records}, {2})
        self.assertEqual(carried.edited(1013), ["60/blade"])
        self.assertEqual(carried.edited(30008), ["60/dawn"])  # (past the new items' numbers, #1576)
        self.assertEqual((carried.edited(1012), carried.edited(new)), ([], []))

    def test_the_hundred_and_first_changed_item(self):
        """A Long Sword with another spell keeps it whatever has crossed before, until every number is used. The report
        then says that it crossed as the plain one (#1591)."""
        self.start({})
        objects = gff.read_gff((self.dos / icons.OBJECTS_FILE).read_bytes())
        sword = bytearray(dataitems.records(objects["RDFF", 1013])[0][0].data)
        sword[ravitems.SL_ITEM_POWER] = 11
        path = Path(self.folder, "PARTY.SAV")
        path.write_bytes(rt._gff_file(party([bytes(sword)])))
        for used, number in ((99, 19199), (100, 19200), (len(carried.CHANGED), 614)):
            book = b"".join(b"1013 %d Other sword\n" % i for i in range(used))
            for folder in (self.dos, self.wake):  # (both, or the last round's would be taken in again)
                (folder / ravitems.ADDED_FILE).write_bytes(rt._gff_file({ravitems.CHANGED_CHUNK: book}))
            (self.wake / rt.ROSTER).write_bytes(rt._gff_file({("CHAR", 40): b"other"}))
            with self.subTest(used=used):
                moved, failed = rt.take_party(str(path), str(self.wake), SL, str(self.dos))
                roster = gff.read_gff((self.wake / rt.ROSTER).read_bytes())
                record = next(r.data for m in moved for r in dataitems.records(roster["CHAR", m.place])[0]
                              if r.kind == dataitems.ITEM)
                self.assertEqual(-struct.unpack_from("<h", record)[0], number)
                report = rt.player_report(moved, None, failed, lambda e: "Long Sword")
                if number == 614:
                    self.assertEqual(failed, [(1013, rt.NO_NUMBER)])
                    self.assertIn(f"replaced by the same plain item from Wake ({rt.NO_NUMBER}): Long Sword", report)
                else:
                    self.assertEqual(failed, [])
                    self.assertGreater(struct.unpack_from("<H", record, ravitems.ITEM_POWER)[0], 0)
                    self.assertNotIn(rt.NO_NUMBER, report)

    def test_changed_items_numbers(self):
        """A saved game holds them: the first hundred stay. None is an item's in either game, a map's or KNOWN's."""
        own = [ravitems.own_object(n) for n in carried.CHANGED]
        self.assertEqual(own, list(range(19100, 19500)))
        self.assertEqual((carried.CHANGED[0], carried.CHANGED[99]), (9900, 9999))
        self.assertTrue(set(carried.CHANGED).isdisjoint(ravitems.EDITED.values()))
        sl, wake = (gff.read_gff(Path(folder, name).read_bytes()) for folder, name in ((SL, "SEGOBJEX.GFF"), (WOTR, "OBJEX.GFF")))
        self.assertFalse([n for n in carried.CHANGED if ("RDFF", n) in sl])
        pictures = gff.read_gff(Path(WOTR, "RESOURCE.GFF").read_bytes())
        self.assertFalse([(kind, n) for n in own for kind in ravitems.OBJECT_KINDS if (kind, n) in wake or (kind, n) in pictures])

    def shown(self, record):
        name, = struct.unpack_from("<H", record, ravitems.ITEM_NAME)
        table = ravager.item_names(ravager.read_added(str(self.dos))[ravitems.NAMES_CHUNK].splitlines())
        return table[(name - ravager.NAMES_GAME) * 16:].split(b"\0")[0].decode()

    def test_a_renamed_item_wake_knows_by_its_number(self):
        """A map's renamed Lemon, letter or ring is still eaten, read or lit in Wake (#1574, #1575)."""
        held = list(ravitems.KNOWN)
        self.start({f"item{sl}": {"base": sl, "edit": True, "name": f"Isle {sl}"} for sl in held})
        stock = areas.Stock(WOTR, "wotr", SL)
        for _ in range(2):  # (the same in every transfer)
            records, failed = self.cross(*held)
            self.assertEqual(failed, [])
            for sl, record in zip(held, records):
                got = -struct.unpack_from("<h", record)[0]
                with self.subTest(item=sl):
                    self.assertEqual(got, ravitems.KNOWN[sl])
                    self.assertEqual(got, carried.brought({"area": 60, "item": f"item{sl}"}, stock))
                    self.assertEqual(ravitems.plain(got), ravitems.own_object(sl))
                    self.assertTrue(sl not in ravitems.FRUIT or 31900 <= got <= 31999)
                    self.assertTrue(sl not in ravitems.PAPERS or 30000 <= got <= 30999)
                    self.assertEqual(self.shown(record), f"Isle {sl}")

    def test_a_renamed_stack_keeps_its_count(self):
        self.start({"arrows": {"base": 1070, "edit": True, "name": "Isle Arrows"}})
        records, failed = self.cross(1070)
        self.assertEqual((failed, struct.unpack_from("<H", records[0], 2)[0]), ([], 24))

    def test_two_renamed_lemons_at_once(self):
        """Only one of two can have the Lemon's number. The other keeps its name, and its map's number."""
        objects = gff.read_gff(Path(SL, "SEGOBJEX.GFF").read_bytes())
        lemon, items = bytearray(dataitems.records(objects["RDFF", 31028])[0][0].data), b""
        for entry in (440, 441, 440):
            struct.pack_into("<H", lemon, ravitems.SL_ITEM_NAME, entry)
            items += lemon
        names = ravitems.Names(bytes(25 * 400), b"", area={440: b"Isle Lemon", 441: b"Draj Lemon"})
        out = carried.changed(items, {0, 1, 2}, objects, names, [])
        first, other = ravitems.EDITED[31028], areaitems.OBJECT_FIRST + 441 - areaitems.SL_NAME_FIRST
        self.assertEqual([rt.sl_object(out[i * rt.SL_ITEM:]) for i in range(3)], [first, other, first])

    def test_the_known_numbers_are_free(self):
        for name in ("OBJEX.GFF", "RESOURCE.GFF"):
            taken = {n for _, n in gff.read_gff(Path(WOTR, name).read_bytes())}
            self.assertFalse(taken & set(ravitems.KNOWN.values()), name)
        self.assertEqual(len({*ravitems.KNOWN.values(), *ravitems.FRUIT.values(), *ravitems.PAPERS.values()}),
                         len(ravitems.KNOWN) + len(ravitems.FRUIT) + len(ravitems.PAPERS))

    def test_more_long_names_than_rows(self):
        """A new name takes a long one's second row when none is left. Past the last an item has the plain name of its
        type, and the report tells it."""
        self.start({f"blade{n}": {"base": 1013, "name": f"A{n:02} Willow Blade"} for n in range(96)})
        slots = areanumbers.load(self.dos, "sl").maps["60"][areanumbers.ITEM]
        objects = [areaitems.OBJECT_FIRST + slots[f"blade{n}"] for n in range(96)]
        room = ravager.RAV_NAMES_FIRST - ravager.KEEPSAKE_NAMES_FIRST
        told, lost = [], []
        for at in range(0, 96, 24):
            records, failed = self.cross(*objects[at:at + 24])
            told += [struct.unpack_from("<H", r, ravitems.ITEM_NAME)[0] for r in records]
            lost += failed
            kept = ravager.read_added(str(self.dos))[ravitems.NAMES_CHUNK].splitlines()
            self.assertLessEqual(len(kept), room)
            table = ravager.item_names(kept)
            shown = [table[(n - ravager.NAMES_GAME) * 16:].split(b"\0")[0].decode() for n in told if n >= ravager.NAMES_GAME]
            for n, name in enumerate(shown):
                self.assertIn(name, (f"A{n:02} Willow Blade", f"A{n:02} Willow Blad"))
            if at == 24:  # (Codex's two transfers: the first one's names are still whole)
                self.assertEqual(shown[:24], [f"A{n:02} Willow Blade" for n in range(24)])
        self.assertEqual(len(shown), room)
        self.assertEqual(lost, [(obj, ravitems.NAMELESS) for obj in objects[room:]])
        self.assertEqual(len(set(told[room:])), 1)
        self.assertIn(b"SWORD", gff.read_gff((self.wake / "RESOURCE.GFF").read_bytes())["TEXT", 1000].split(b"\n")[told[-1] - 1].upper())


def party(records):
    """A save whose first two members carry RECORDS, twelve at most each, in their packs."""
    save = made_save()
    items = bytearray(rt.SL_ITEM)
    creatures, lists = bytearray(save["SAVE", rt.CREATURES]), bytearray(3 * 12)
    for m, pack in enumerate((records[:12], records[12:24])):
        at = m * rt.SL_CREATURE + 8
        struct.pack_into("<HHH", creatures, at, 10 + m if pack else rt.NONE, rt.NONE, rt.NONE)
        struct.pack_into("<BH", lists, (10 + m) * 3, 1, len(items) // rt.SL_ITEM)
        for n, record in enumerate(pack):
            row = bytearray(record)
            last = n == len(pack) - 1
            struct.pack_into("<HHH", row, 4, rt.NONE if last else len(items) // rt.SL_ITEM + 1, 0, rt.NONE)
            row[17] = 14 + n
            items += row
    return {**save, ("SAVE", rt.CREATURES): bytes(creatures), ("SAVE", rt.ITEMS): bytes(items),
            ("SAVE", rt.LISTS): bytes(lists)}


def _leaves(tree):
    if isinstance(tree, gpl.Op):
        tree = tree.args
    if isinstance(tree, (list, tuple)):
        if len(tree) == 2 and tree[0] == "n":
            yield tree
            return
        for part in tree:
            yield from _leaves(part)


if __name__ == "__main__":
    unittest.main()
