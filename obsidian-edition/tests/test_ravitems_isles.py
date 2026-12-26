"""The Grey Isles' items in the party transfer (dsloader/ravitems.py, areaitems.sl_made): the types and names a
layout makes in Shattered Lands (SL types 170 on, names 400 on) cross to Wake of the Ravager as things worn or
wielded, under their own names (before 2026-12-22 Grey's Scale's chest and helm, the silt runners' Javelin and Short
Sword were nameless keepsakes, worn nowhere, and the Isles' quest items lost their names).

Made-up tables here; with DSUN_WOTR and DSUN_SL (the player's two game folders) the real layouts' items, and a
trap-user party carrying some of them across."""

import json
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gamefolder import stand_in  # noqa: E402
from dsloader import areaitems, areas, dataitems, game, gff, names, ravager, ravitems, ravtransfer as rt  # noqa: E402

WOTR, SL = os.environ.get("DSUN_WOTR"), os.environ.get("DSUN_SL")
SAVES = os.path.join(os.path.dirname(__file__), "..", "..", "playtest", "saves")
END = dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0)


def item_chunk(obj, kind):
    data = bytearray(0x15)
    struct.pack_into("<h", data, 0, -obj)
    struct.pack_into("<H", data, 0x0A, kind)
    return dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, bytes(data))], END)


def sl_type(material, slot, sides=0, dice=0, damage=0, ac=0, armour=True, melee=False):
    rec = bytearray(20)
    rec[0] = 1 if melee else 0
    rec[8], rec[9], rec[12], rec[13], rec[14], rec[18] = material, slot, sides, dice, damage, ac
    rec[15] = 0x80 if armour else 0
    return bytes(rec)


def layouts(folder, items):
    (Path(folder) / "sl").mkdir()
    (Path(folder) / "sl" / "isle.json").write_text(json.dumps({"area": 25, "items": items}))


class MadeTests(unittest.TestCase):
    """areaitems.sl_made: what the layouts made, by the slots the Loader's book keeps."""

    def setUp(self):
        self.table = bytearray(20 * 115)
        self.table[20 * 15:20 * 16] = sl_type(1, 1, ac=2)  # (a bone chest armour's)
        self.table[20 * 60:20 * 61] = sl_type(0x40, 0, armour=False)  # (a key's)
        self.objects = {("RDFF", 1033): item_chunk(1033, 15), ("RDFF", 2244): item_chunk(2244, 60)}
        self.items = {"chest": {"base": 1033, "name": "Grey's Scale", "material": 4, "ac": 3},
                      "key": {"base": 2244, "name": "Skimmer Key", "quest": True, "shared": True},
                      "lost": {"base": 2244, "name": "Not Reserved"}}

    def made(self, numbers, book=None, scripts=None):
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as dos:
            layouts(root, self.items)
            Path(dos, "sl-area-numbers.json").write_text(json.dumps(numbers))
            Path(dos, "sl-area-items.json").write_text(json.dumps(book or {}))
            if scripts:
                Path(dos, "GPLDATA.GFF").write_bytes(rt._gff_file(scripts))
            with mock.patch.object(areas, "LAYOUTS", Path(root)):
                return areaitems.sl_made(dos, self.objects, bytes(self.table))

    def test_layouts_and_reserved_slots(self):
        types, names_ = self.made({"25": {"item": {"chest": 3}}, "0": {"item": {"key": 4}}})
        self.assertEqual(names_, {403: b"Grey's Scale", 404: b"Skimmer Key"})
        self.assertEqual(types, {173: (15, sl_type(4, 1, ac=3))})  # (the key's type is the key's: no flag to take off)

    def test_the_games_tables_win(self):
        """The Loader's copy of GPLDATA.GFF holds the tables the game had: its rows win, the book's last start gives
        the bases."""
        table = bytearray(20 * 180)
        table[20 * 173:20 * 174] = sl_type(4, 1, ac=5)
        table[20 * 175:20 * 176] = sl_type(4, 6, ac=1)
        text = bytearray(25 * 406)
        text[25 * 405:25 * 405 + 9] = b"Old Thing"
        types, names_ = self.made({"25": {"item": {"chest": 3}}},
                                  {"active": {"4605": {"name": "Old Thing", "base": 5, "slot": 5, "worn": None}}},
                                  {("IT1R", 1): bytes(table), ("NAME", 1): bytes(text)})
        self.assertEqual(types, {173: (15, sl_type(4, 1, ac=5)), 175: (5, sl_type(4, 6, ac=1))})
        self.assertEqual(names_, {403: b"Grey's Scale", 405: b"Old Thing"})

    def test_a_bad_active_list_leaves_the_saved_tables(self):
        text = bytearray(25 * 406)
        text[25 * 405:25 * 405 + 9] = b"Old Thing"
        for active in (None, []):
            with self.subTest(active=active):
                _, names_ = self.made({}, {"active": active}, {("NAME", 1): bytes(text)})
                self.assertEqual(names_.get(405), b"Old Thing")

    def test_no_book(self):
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as dos:
            layouts(root, self.items)  # (no shipped numbers there, and none of the player's)
            with mock.patch.object(areas, "LAYOUTS", Path(root)):
                self.assertEqual(areaitems.sl_made(dos, self.objects, bytes(self.table)), ({}, {}))


class TypeTests(unittest.TestCase):
    """ravitems.area_type: a sequel type that fits the layout's."""

    def setUp(self):
        self.wotr = bytearray(15 * 160)
        for w, rec in ((20, sl_type(1, 1, ac=2)), (31, sl_type(4, 1, ac=2)), (40, sl_type(4, 1, ac=3)),
                       (56, sl_type(4, 6, ac=1)), (24, sl_type(1, 5, 6, 1, melee=True, armour=False)),
                       (60, sl_type(1, 5, 8, 1, melee=True, armour=False)),
                       (105, sl_type(1, 5, 6, 1, melee=True, armour=False))):
            self.wotr[15 * w:15 * (w + 1)] = ravager.wotr_type(rec)

    def area(self, rec, base, name=b"", types=None):
        return ravitems.area_type(rec, base, types or {}, bytes(20 * 115), bytes(self.wotr), name)

    def test_armour_by_material_slot_and_ac(self):
        """Grey's Scale's chest (metal, AC 3, on a bone chest armour) the metal chest armour of AC 3; its helm the
        metal helm."""
        self.assertEqual(self.area(sl_type(4, 1, ac=3), 15, types={15: 20}), 40)
        self.assertEqual(self.area(sl_type(4, 6, ac=1), 5), 56)

    def test_the_bases_own_where_it_fits(self):
        self.assertEqual(self.area(sl_type(4, 1, ac=2), 15, types={15: 31}), 31)

    def test_weapon_of_the_kind_its_name_says(self):
        """A bone short sword made from a bone long sword: of the sequel's types that fit, the short sword's (3),
        not the first (24, cahulaks)."""
        kinds = {24: 11, 60: 0, 105: 3}
        with mock.patch.object(ravager, "rav_kinds", return_value=kinds):
            rec = sl_type(1, 5, 6, 1, melee=True, armour=False)
            self.assertEqual(self.area(rec, 81, b"Short Sword", {81: 60}), 105)
            self.assertEqual(self.area(rec, 81, b"Bone Blade", {81: 60}), 60)  # (no fit of its kind: its base's)

    def test_nothing_fits(self):
        self.assertEqual(self.area(sl_type(3, 4, ac=9), None), ravitems.KEEPSAKE_TYPE)
        self.assertEqual(self.area(sl_type(3, 4, ac=9), 15, types={15: 20}), 20)

    def test_sequel_type_takes_the_areas(self):
        self.assertEqual(ravitems.sequel_type(181, {}, area={181: 118}), 118)
        self.assertEqual(ravitems.sequel_type(181, {}), ravitems.KEEPSAKE_TYPE)


class NameTests(unittest.TestCase):
    def test_area_names(self):
        n = ravitems.Names(bytes(25 * 330), b"Javelin\r\nHelm\r\n", [b"Old one"],
                           {400: b"Skimmer Key", 401: b"Javelin", 402: b"Inixhide"})
        self.assertEqual(n.sl_name(400), b"Skimmer Key")
        self.assertEqual(n.number(401), 1)  # (the sequel's own)
        inixhide = next(e for e, t in names.NAMES.items() if t == b"Inixhide")
        self.assertEqual(n.number(402), ravager.mod_name(inixhide))  # (the mod's)
        self.assertEqual(n.number(400), ravager.KEEPSAKE_NAMES_FIRST + 1)  # (a keepsake's, after the kept)
        self.assertEqual(n.kept, [b"Old one", b"Skimmer Key"])

    def test_stale(self):
        """An earlier transfer's object of an Isles item is made anew: it was a nameless keepsake."""
        rec = bytearray(rt.SL_ITEM)
        struct.pack_into("<H", rec, 0x0A, 181)
        self.assertTrue(ravitems.stale({}, 24625, bytes(rec), area={181: 118}))
        struct.pack_into("<H", rec, 0x0A, 60)
        struct.pack_into("<H", rec, 0x12, 425)
        self.assertTrue(ravitems.stale({}, 24625, bytes(rec), area_names={425}))
        self.assertFalse(ravitems.stale({}, 24625, bytes(rec)))


@unittest.skipUnless(WOTR and SL, "DSUN_WOTR and DSUN_SL: the player's two game folders")
class GameTests(unittest.TestCase):
    def setUp(self):
        from dsloader import icons, itemtables
        self.sl_objects = gff.read_gff(open(os.path.join(SL, "SEGOBJEX.GFF"), "rb").read())
        self.sl_objects.update(icons.new_chunks(self.sl_objects))
        gpl = gff.read_gff(open(os.path.join(SL, "GPLDATA.GFF"), "rb").read())
        self.sl_table = itemtables.types_chunk(gpl[itemtables.TYPES_CHUNK])
        self.sequel = rt.load_sequel(WOTR)
        self.table = ravager.mod_types_table(ravager.materialled_table(self.sequel.objects[ravager.TYPES_CHUNK]))
        from dsloader import areanumbers
        maps = areanumbers.read(areanumbers.shipped_file("sl"))  # (the shipped maps' item slots)
        self.reserved = {}
        for path in sorted((areas.LAYOUTS / "sl").glob("*.json")):
            layout = json.loads(path.read_text(encoding="utf-8"))
            for key, spec in (layout.get("items") or {}).items():
                area = str(areanumbers.SHARED) if spec.get("shared") else str(layout["area"])
                self.reserved[areaitems.item_identity(layout, key, spec)] = maps[str(spec.get("of", area))][areanumbers.ITEM][key]

    def book(self, dos):
        pass  # (the shipped maps' numbers are the Loader's own: nothing to write)

    def test_every_layout_item_worn_wielded_and_named(self):
        from dsloader import specialize
        with tempfile.TemporaryDirectory() as dos:
            self.book(dos)
            made, area_names = areaitems.sl_made(dos, self.sl_objects, self.sl_table)
        _, typed = rt.loader_pairs(self.sequel, self.sl_objects, self.sl_table, self.table)
        types = ravitems.type_map(typed, self.sl_objects, self.sequel.objects)
        area = ravitems.area_types(made, types, self.sl_table, self.table, area_names)
        by_key = {k: areaitems.TYPE_FIRST + slot for k, slot in self.reserved.items()}
        kind = {k.split("/")[1]: area[t] for k, t in by_key.items() if t in area}
        row = {k: self.table[w * 15:(w + 1) * 15] for k, w in kind.items()}
        self.assertEqual((row["chest"][4] & 15, row["chest"][5], row["chest"][14]), (4, 1, 3))  # (metal chest, AC 3)
        self.assertEqual((row["helm"][4] & 15, row["helm"][5], row["helm"][14]), (4, 6, 1))  # (metal helm, AC 1)
        # (the javelin and the short sword are the Loader's own weapon types, areaitems.LOADER_TYPES: no type of
        # their own to map, the mod's own types in Wake)
        self.assertNotIn("javelin", kind)
        self.assertNotIn("short-sword", kind)
        for loader_type, want in ((game.JAVELIN_TYPE, "javelin"), (game.BONE_SHORT_SWORD_TYPE, "short sword")):
            self.assertEqual(specialize.KINDS[ravager.rav_kinds()[ravitems.sequel_type(loader_type, types)]], want)
        self.assertNotIn(ravitems.KEEPSAKE_TYPE, area.values())
        # (Wake has no shield of bone and no club of 2d4: its own shield of the same AC, worn in the same hand, and its club)
        near = {by_key["42/braxat-shield"]: 91, by_key["42/spiked-club"]: 29}
        for t, (_, rec) in made.items():
            self.assertEqual(ravitems.fits(rec, area[t], self.table), t not in near, t)
        self.assertEqual({t: area[t] for t in near}, near)
        self.assertEqual((row["braxat-shield"][5], row["braxat-shield"][14]), (5, 1))
        self.assertEqual(specialize.KINDS[ravager.rav_kinds()[29]], "club")
        layout_names = {areaitems.SL_NAME_FIRST + slot for slot in self.reserved.values()}
        self.assertEqual(set(area_names), layout_names)
        self.assertTrue(all(area_names.values()))

    def test_trap_user_carries_isles_items(self):
        """The trap-user party with Grey's Scale's chest, a Javelin and the Skimmer Key in place of three of its
        items: each the Loader's object of the type the layout's fits, under its own name."""
        wake = stand_in(WOTR, os.path.join(self.enterContext(tempfile.TemporaryDirectory()), "wake"))
        save = gff.read_gff(open(os.path.join(SAVES, "trap-user", "SAVE01.SAV"), "rb").read())
        _, moved = rt.roster(save, self.sequel)
        carried = [old for m in moved for old, _ in m.items][:3]
        slot = {k.split("/")[1]: s for k, s in self.reserved.items()}
        made = [(slot["chest"], 1033, True), (slot["javelin"], 1010, game.JAVELIN_TYPE), (slot["skimmer-key"], 2244, False)]
        items = bytearray(save[("SAVE", rt.ITEMS)])
        objects = {}
        swap = {}
        for (s, base, typed), old in zip(made, carried):
            obj = areaitems.OBJECT_FIRST + s
            swap[old] = obj
            rows, end = dataitems.records(self.sl_objects["RDFF", base])
            data = bytearray(rows[0].data)
            struct.pack_into("<h", data, 0, -obj)
            if typed:
                struct.pack_into("<H", data, 0x0A, areaitems.TYPE_FIRST + s if typed is True else typed)
            struct.pack_into("<H", data, 0x12, areaitems.SL_NAME_FIRST + s)
            rows[0] = rows[0]._replace(data=bytes(data))
            objects["RDFF", obj] = dataitems.chunk(rows, end)
            oj = bytearray(self.sl_objects["OJFF", base])
            icon, = struct.unpack_from("<H", oj, 12)
            struct.pack_into("<H", oj, 12, obj)
            objects["OJFF", obj] = bytes(oj)
            objects["BMP ", obj] = self.sl_objects["BMP ", icon]
        for at in range(0, len(items) - rt.SL_ITEM + 1, rt.SL_ITEM):
            old = rt.sl_object(bytes(items[at:at + rt.SL_ITEM]))
            if old in swap:  # (the save's record kept, its place in the lists with it; its object, type, name the item's)
                rec = dataitems.records(objects["RDFF", swap[old]])[0][0].data
                items[at:at + 2] = rec[:2]
                items[at + 0x0A:at + 0x0C] = rec[0x0A:0x0C]
                items[at + 0x12:at + 0x14] = rec[0x12:0x14]
        self.assertEqual(len(swap), 3)
        save[("SAVE", rt.ITEMS)] = bytes(items)
        with tempfile.TemporaryDirectory() as dos:
            self.book(dos)
            Path(dos, "SEGOBJEX.GFF").write_bytes(rt._gff_file(objects))
            sequel, failed = rt.with_added(save, rt.load_sequel(WOTR), SL, wake, dos)
            kept = ravager.read_added(dos)
        self.assertEqual(failed, [])
        text = gff.read_gff(open(os.path.join(WOTR, "RESOURCE.GFF"), "rb").read())[("TEXT", 1000)].split(b"\n")
        keepsakes = [n for n in kept.get(ravitems.NAMES_CHUNK, b"").split(b"\n") if n]
        for (s, base, typed), obj in zip(made, swap.values()):
            own = sequel.counterparts[obj]
            rec = dataitems.records(sequel.objects["RDFF", own])[0][0].data
            wotr_type, = struct.unpack_from("<H", rec, ravitems.ITEM_TYPE)
            name, = struct.unpack_from("<H", rec, ravitems.ITEM_NAME)
            if name >= ravager.KEEPSAKE_NAMES_FIRST:
                shown = keepsakes[name - ravager.KEEPSAKE_NAMES_FIRST]
            elif name >= ravager.NAMES_GAME:
                shown = ravager.item_names()[(name - ravager.NAMES_GAME) * 16:].split(b"\0")[0]
            else:
                shown = text[name - 1].rstrip(b"\r")
            want = {1033: b"Grey's Scale", 1010: b"Javelin", 2244: b"Skimmer Key"}[base]
            self.assertEqual(shown.upper(), want.upper(), obj)
            if typed:
                self.assertNotEqual(wotr_type, ravitems.KEEPSAKE_TYPE, obj)

    def test_a_loader_that_never_started_shattered_lands(self):
        """Its dos folder has no copy of the objects yet: Moonlight and Moonscale are made for the transfer, not
        money bags (#1470), and nothing is left in that folder but the transfer's own file."""
        wake = stand_in(WOTR, os.path.join(self.enterContext(tempfile.TemporaryDirectory()), "wake"))
        with tempfile.TemporaryDirectory() as dos:
            made = rt.made_objects(SL, dos)
            ours = areanumbers.read(areanumbers.shipped_file("sl"))["48"][areanumbers.ITEM]
            wanted = [areaitems.OBJECT_FIRST + ours[key] for key in ("moonlight", "moonscale-chest", "moonscale-arms", "moonscale-legs")]
            save = gff.read_gff(open(os.path.join(SAVES, "trap-user", "SAVE01.SAV"), "rb").read())
            _, moved = rt.roster(save, self.sequel)
            swap = dict(zip([old for m in moved for old, _ in m.items], wanted))
            items = bytearray(save[("SAVE", rt.ITEMS)])
            for at in range(0, len(items) - rt.SL_ITEM + 1, rt.SL_ITEM):
                obj = swap.get(rt.sl_object(bytes(items[at:at + rt.SL_ITEM])))
                if obj:
                    rec = dataitems.records(made["RDFF", obj])[0][0].data
                    for a, b in ((0, 2), (0x0A, 0x0C), (0x12, 0x14)):
                        items[at + a:at + b] = rec[a:b]
            save[("SAVE", rt.ITEMS)] = bytes(items)
            sequel, failed = rt.with_added(save, rt.load_sequel(WOTR), SL, wake, dos)
            _, moved = rt.roster(save, sequel)
            self.assertEqual(os.listdir(dos), [ravitems.ADDED_FILE])
        self.assertEqual(failed, [])
        became = {old: new for m in moved for old, new in m.items}
        self.assertEqual([became[obj] for obj in wanted], [ravitems.own_object(obj) for obj in wanted])


if __name__ == "__main__":
    unittest.main()
