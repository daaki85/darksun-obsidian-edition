"""The party transfer's items the sequel lacks, as objects of the Loader's (dsloader/ravitems.py).

Made-up objects here; with DSUN_WOTR (the player's Wake of the Ravager folder) and DSUN_SL (Shattered
Lands'), the kit's trap-user party goes through with every item kept (no money bag)."""

import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gamefolder import stand_in  # noqa: E402
from dsloader import dataitems, game, gff, icons, inventoryart, names, npcitems, ravager, ravitems, ravtransfer as rt  # noqa: E402

WOTR, SL = os.environ.get("DSUN_WOTR"), os.environ.get("DSUN_SL")
SAVES = os.path.join(os.path.dirname(__file__), "..", "..", "playtest", "saves")


def record(obj, kind):
    data = bytearray(0x17)
    struct.pack_into("<hH", data, 0, -obj, 0)
    struct.pack_into("<H", data, 0x0A, kind)
    return dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, bytes(data))], dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0))


def sl_item(obj, kind, name):
    rec = bytearray(rt.SL_ITEM)
    struct.pack_into("<h", rec, 0, -obj)
    struct.pack_into("<H", rec, 0x0A, kind)
    struct.pack_into("<H", rec, 0x12, name)
    return bytes(rec)


class NumbersTests(unittest.TestCase):
    def test_own_object(self):
        self.assertEqual([ravitems.own_object(o) for o in (2427, 1095, 30032, 31999, 0, 36000)],
                         [22427, 21095, 14032, 15999, None, None])

    def test_type_map_most(self):
        sl = {("RDFF", 1): record(1, 66), ("RDFF", 2): record(2, 66), ("RDFF", 3): record(3, 66)}
        wotr = {("RDFF", 10): record(10, 10), ("RDFF", 11): record(11, 10), ("RDFF", 12): record(12, 5)}
        self.assertEqual(ravitems.type_map({1: 10, 2: 11, 3: 12}, sl, wotr), {66: 10})

    def test_sequel_type(self):
        self.assertEqual(ravitems.sequel_type(115, {}), 102)
        self.assertEqual(ravitems.sequel_type(66, {66: 10}), 10)
        self.assertEqual(ravitems.sequel_type(60, {}), ravitems.KEEPSAKE_TYPE)


    def test_backported_weapons_are_the_sequels(self):
        """SL's plain Ravager weapons backported (148-152) become the sequel's type of that weapon, not
        keepsakes."""
        from dsloader import game, specialize
        want = {"two-handed sword": 101, "lotulis": 61, "double spear": 39, "trikal": 100, "javelin": 59}
        for t in ravager.SEQUEL_OWN_WEAPONS:
            self.assertEqual(ravitems.sequel_type(t, {}), want[specialize.KINDS[specialize.KIND_OF_TYPE[t]]], t)

    def test_darts_keep_their_type(self):
        """SL's darts (wood) become the mod's own darts in the sequel (140), not its stone ones (43) or its
        ones of no material (38); game.RAVAGER_TYPES is what the transfer gives each (2026-11-27: it said 38,
        the transfer 43)."""
        from dsloader import game
        self.assertEqual(ravitems.sequel_type(game.DARTS_TYPE, {}), 140)
        for t, want in game.RAVAGER_TYPES.items():
            self.assertEqual(ravitems.sequel_type(t, {}), want, t)

    def test_material_weapons_keep_their_type(self):
        """The metal great sword, lotulis and javelin, the obsidian lotulis and the bone great sword (SL
        154-158) become the mod's own types in the sequel (141-145), SL's record (material, sphere bits,
        dice, weight) theirs: not the sequel's one type of the kind, which loses the material (a water
        cleric's bone great sword an obsidian one, a fire cleric's obsidian lotulis a stone one)."""
        from dsloader import game
        five = (game.METAL_TWOHAND_SWORD_TYPE, game.METAL_LOTULIS_TYPE, game.METAL_JAVELIN_TYPE,
                game.OBSIDIAN_LOTULIS_TYPE, game.BONE_GREAT_SWORD_TYPE)
        self.assertEqual([ravitems.sequel_type(t, {}) for t in five], [141, 142, 143, 144, 145])
        self.assertEqual([game.RAVAGER_TYPES[t] for t in five], [141, 142, 143, 144, 145])
        table = ravager.mod_types_table(bytes(ravager.GAME_TYPES * ravager.TYPE_SIZE))
        for t in five:
            sl = npcitems.TYPES[t - game.GAME_TYPES]
            w = ravager.mod_type(t)
            self.assertEqual(table[w * ravager.TYPE_SIZE:(w + 1) * ravager.TYPE_SIZE], ravager.wotr_type(sl), t)
            self.assertEqual(table[w * ravager.TYPE_SIZE + ravager.TYPE_WEIGHT], struct.unpack_from("<H", sl, 4)[0])
            self.assertEqual(table[w * ravager.TYPE_SIZE + 4], sl[8], t)  # (the material)
        bone = npcitems.TYPES[game.BONE_GREAT_SWORD_TYPE - game.GAME_TYPES]
        self.assertEqual(struct.unpack_from("<H", bone, 4)[0], 110)  # (11 lb, both games: the user's, 2026-11-27)


class MaterialTests(unittest.TestCase):
    """SL's own weapons keep their kind and material in the sequel (the user's, 2026-11-27)."""

    @staticmethod
    def tables():
        """An SL type table: type 81 a bone long sword (SL's), 33 a stone dagger, 2 a metal great axe, 84 a
        metal melee dagger; and the sequel's: 73 an obsidian long sword, 37 a stone dagger, 99 a thrown metal
        dagger (ravager.rav_kinds' kinds; its other bytes 0), the mod's and SL's extra types after them."""
        sl = bytearray(game.GAME_TYPES * 20)
        def put(t, flags, material):
            sl[t * 20], sl[t * 20 + 8] = flags, material
        put(81, 1, 1); put(33, 1, 2); put(2, 1, 4); put(84, 0x11, 4)
        wotr = bytearray(ravager.GAME_TYPES * ravager.TYPE_SIZE)
        for t, flags, material in ((73, 1, 3), (37, 1, 2), (99, 0x12, 4)):
            wotr[t * 15], wotr[t * 15 + 4] = flags, material
        return bytes(sl) + b"".join(npcitems.TYPES), ravager.mod_types_table(bytes(wotr))

    def test_same_kind_and_material(self):
        sl, wotr = self.tables()
        self.assertEqual(ravitems.sequel_type(81, {81: 73}, sl, wotr), ravager.EXTRA_FIRST)  # (bone: SL's copy)
        self.assertEqual(ravitems.sequel_type(33, {33: 72}, sl, wotr), 37)  # (stone: the sequel's own)
        self.assertEqual(ravitems.sequel_type(2, {}, sl, wotr), ravager.mod_type(game.METAL_GREAT_AXE_TYPE))
        self.assertEqual(ravitems.sequel_type(84, {}, sl, wotr), ravager.mod_type(game.METAL_DAGGER_TYPE))  # (not 99)
        self.assertEqual(ravitems.sequel_type(33, {33: 72}), 72)  # (no tables: ITEMS.BIN's, as before)

    def test_pairs_of_another_material_dropped(self):
        sl, wotr = self.tables()
        sl_objects = {("RDFF", 1012): record(1012, 81), ("RDFF", 1190): record(1190, 33), ("RDFF", 5): record(5, 60)}
        sequel_objects = {("RDFF", 614): record(614, 73), ("RDFF", 648): record(648, 37), ("RDFF", 9): record(9, 9)}
        seq = rt.Sequel({1012: 614, 1190: 648, 5: 9}, sequel_objects)
        self.assertEqual(rt.weapon_pairs(seq, sl_objects, sl, wotr), {1190: 648, 5: 9})

    def test_worn_things_without_a_pair(self):
        """SL's worn things whose ITEMS.BIN pairs name objects the sequel lacks take the sequel's own type of the
        same thing (SL_WORN_TYPES), not a keepsake's (2026-12-09: the Drake Armor +1 was a keepsake)."""
        for sl_type, want in ((79, 32), (82, 32), (76, 45), (86, 70), (105, 44)):
            self.assertEqual(ravitems.sequel_type(sl_type, {}), want, sl_type)
        self.assertEqual(ravitems.sequel_type(88, {88: 31}), 83)  # (before a pair of another AC: Tanelyv's chest piece)
        kept = {("RDFF", 14013): record(14013, ravitems.KEEPSAKE_TYPE)}
        self.assertTrue(ravitems.stale(kept, 14013, sl_item(30013, 79, 1)))  # (an earlier transfer's keepsake)
        kept = {("RDFF", 14013): record(14013, 32)}
        self.assertFalse(ravitems.stale(kept, 14013, sl_item(30013, 79, 1)))

    def test_stale_weapon_made_anew(self):
        sl, wotr = self.tables()
        kept = {("RDFF", 21012): record(21012, 73)}
        self.assertTrue(ravitems.stale(kept, 21012, sl_item(1012, 81, 1), sl, wotr))
        kept = {("RDFF", 21012): record(21012, ravager.EXTRA_FIRST)}
        self.assertFalse(ravitems.stale(kept, 21012, sl_item(1012, 81, 1), sl, wotr))
        kept = {("RDFF", 21012): record(21012, 61)}
        self.assertTrue(ravitems.stale(kept, 21012, sl_item(1012, game.OBSIDIAN_LOTULIS_TYPE, 1)))

    def test_a_broken_weapon_once_a_pick(self):
        """An earlier transfer's object for the Broken Weapon that came out a stone pick (both had 1210) is made anew."""
        broken = sl_item(1210, game.BROKEN_ITEM_TYPE, 1)
        self.assertTrue(ravitems.stale({("RDFF", 21210): record(21210, 79)}, 21210, broken))
        self.assertFalse(ravitems.stale({("RDFF", 21210): record(21210, ravitems.KEEPSAKE_TYPE)}, 21210, broken))


class NamesTests(unittest.TestCase):
    def test_names(self):
        sl = bytearray(25 * 4)
        sl[25:25 + 4], sl[50:50 + 12], sl[75:75 + 4] = b"Gem\0", b"Slavepen key", b"Gem\0"
        n = ravitems.Names(bytes(sl), b"Tombstone\r\nGem\r\n", [b"Old one"])
        self.assertEqual(n.number(1), 2)  # (the sequel's Gem: line 1, name 2)
        self.assertEqual(n.number(npcitems.SHORT_SWORD), 258)
        self.assertEqual(n.number(2), ravager.KEEPSAKE_NAMES_FIRST + 1)
        self.assertEqual(n.number(2), ravager.KEEPSAKE_NAMES_FIRST + 1)
        self.assertEqual(n.kept, [b"Old one", b"Slavepen key"])

    def test_item_names_table(self):
        table = ravager.item_names([b"Slavepen key"])
        at = (ravager.KEEPSAKE_NAMES_FIRST - ravager.NAMES_GAME) * ravager.NAME_KEPT
        self.assertEqual(table[at:at + 13], b"Slavepen key\0")
        self.assertEqual(len(table), ravager.NAME_STORAGE_ROWS * ravager.NAME_KEPT)

    def test_keepsakes_after_the_mods_names(self):
        """The keepsakes' names come after every one of the mod's (names.NAMES at ravager.mod_name): none of
        the mod's is overwritten (2026-11-27: the first keepsake's "Long Sword" took the Great Sword's 306)."""
        from dsloader import names
        self.assertEqual(ravager.KEEPSAKE_NAMES_FIRST, 315)  # saved keepsakes keep their names
        table = ravager.item_names([b"Long Sword"] * ravager.NAMES_ROOM)
        for entry, name in names.NAMES.items():
            at = (ravager.mod_name(entry) - ravager.NAMES_GAME) * ravager.NAME_KEPT
            self.assertEqual(table[at:].split(b"\0", 1)[0], name, hex(entry))


class ObjectTests(unittest.TestCase):
    def test_picture_mapped(self):
        sl_palette = [(0, 0, 0)] * 256
        sl_palette[50], sl_palette[60] = (250, 0, 0), (0, 0, 250)
        stable = [(40, (255, 10, 10)), (41, (10, 10, 255))]
        out = icons.decode(ravitems.picture(icons.encode([[0, 50], [60, None]]), sl_palette, stable))
        self.assertEqual(out, [[0, 40], [41, None]])
        # (the colours Shattered Lands cycles: the sequel's of the same colour, so a magic item still shines)
        out = icons.decode(ravitems.picture(icons.encode([[1, 6, 11, 240]]), sl_palette, stable))
        self.assertEqual(out, [[11, 6, 24, 16]])

    def test_item_records(self):
        recs, end = dataitems.records(ravitems.item_records(22427, 2000, b"t" * 15, 102, 258, 0))
        self.assertEqual([(r.level, r.of, r.kind, r.number, r.flags) for r in recs], [(1, 0, 1, 2000, 0), (3, 0, 4, 102, 5)])
        item = recs[0].data
        self.assertEqual((len(item), struct.unpack_from("<h", item, 0)[0], struct.unpack_from("<H", item, 0x0A)[0],
                          struct.unpack_from("<H", item, 0x14)[0], item[0x12:0x14]), (0x17, -22427, 102, 258, b"\x04\xff"))

    def test_make(self):
        pic = icons.encode([[1, 2]])
        sl_objects = {("OJFF", 2427): bytes(12) + struct.pack("<H", 900) + bytes(2), ("BMP ", 900): pic,
                      ("OJFF", 1095): bytes(12) + struct.pack("<H", 901) + bytes(2)}
        table = bytes(range(15)) * 102 + ravager.wotr_type(npcitems.TYPES[0])
        names_ = ravitems.Names(bytes(25 * 400), b"", [])
        pairs, chunks, failed = ravitems.make({2427: sl_item(2427, 115, npcitems.SHORT_SWORD), 1095: sl_item(1095, 60, 5)},
                                              sl_objects, {}, {}, names_, [(0, 0, 0)] * 256, [(1, (0, 0, 0))], table)
        self.assertEqual((pairs, failed), ({2427: 22427}, [(1095, "no picture")]))
        self.assertEqual(struct.unpack_from("<H", chunks[("OJFF", 22427)], 12)[0], 22427)
        recs, _ = dataitems.records(chunks[("RDFF", 22427)])
        self.assertEqual(recs[1].data, ravager.wotr_type(npcitems.TYPES[0]))

    def test_pictures_clear_of_the_figures(self):
        # (the Black Earth, 4608: 24608 is a figure of the inventory screens' in the resource copy, drawn for it)
        figures = {inventoryart.picture_id(f, c) for f in range(14) for c in inventoryart.THRI_KREEN}
        self.assertIn(24608, figures | {inventoryart.picture_id(0, (6,))})
        added = {("OJFF", o): bytes(12) + struct.pack("<H", o) + bytes(2) for o in (22427, 24608, 24899)}
        added.update({("BMP ", o): b"%d" % o for o in (22427, 24608, 24899)})
        out = ravitems.clear_of_figures(added)
        self.assertEqual(sorted(i for k, i in out if k == "BMP "), [4608, 4899, 22427])
        for o in (22427, 24608, 24899):
            icon, = struct.unpack_from("<H", out[("OJFF", o)], 12)
            self.assertEqual((out[("BMP ", icon)], icon < inventoryart.FIRST), (b"%d" % o, True))


@unittest.skipUnless(WOTR and SL, "DSUN_WOTR and DSUN_SL: the player's two game folders")
class GameTests(unittest.TestCase):
    def test_trap_user_every_item(self):
        wake = stand_in(WOTR, os.path.join(self.enterContext(tempfile.TemporaryDirectory()), "wake"))
        save = gff.read_gff(open(os.path.join(SAVES, "trap-user", "SAVE01.SAV"), "rb").read())
        with tempfile.TemporaryDirectory() as d:
            sequel, failed = rt.with_added(save, rt.load_sequel(WOTR), SL, wake, d)
            self.assertEqual(failed, [])
            _, moved = rt.roster(save, sequel)
            self.assertFalse([old for m in moved for old, new in m.items if new == rt.MONEY_BAG])
            again, _ = rt.with_added(save, rt.load_sequel(WOTR), SL, wake, d)  # (kept, not made again)
            self.assertEqual(again.counterparts, sequel.counterparts)
            copy, done = ravager.objects_fixed(open(os.path.join(WOTR, "OBJEX.GFF"), "rb").read(), frozenset(),
                                               ravager.read_added(d))
            self.assertEqual(done, ["mod_types", "object_types", "bracers_of_defense", "great_feyr", "skeleton_warrior", "free_action_potion", "devourers", "crystal_rod_picture", "pictureless_items", "ioun_stone", "item_names", "key_names", "mind_bar_bracelet", "coin_heap_name", "still_script", "stand_in_picture", "cloud_mounds", "item_prices", "transfer_items", "weights", "melee_range", "materials", ravager.RATES_SKIP, ravager.NECKS_SKIP, ravager.DICE_SKIP,
                                    "item_shine", "item_icons", ravager.BOX_DONE, "figures", "wall_of_ash_art", ravager.SWORD_SKIP, "clenched_fist", "gazit_second_half", "tyr_feyrs", "elven_evenings",
                                    "wide_sheets", "npc_kits"])  # (the monsters' sheets 48h too)
            chunks = gff.read_gff(copy)
            at = ravager.creature_field(game.CREATURE_NAME)
            feyr = dataitems.records(chunks["RDFF", 494])[0][0].data
            self.assertEqual(feyr[at:at + 11], b"Great Feyr\0")
            for number in (406, 407, 548):
                self.assertEqual(dataitems.records(chunks["RDFF", number])[0][0].data[at:at + 16], b"Skel. Warrior\0\0\0")
            table = chunks["ALL ", 2]  # (both names in the one table)
            self.assertEqual((table.count(b"\x0aGreat Feyr"), table.count(b"\x0dSkel. Warrior\0\0"), table.count(b"SkeletonW")), (3, 4, 0))
            self.assertIn(("RDFF", 22427 if ("OJFF", 22427) in sequel.objects else 22419), chunks)
            types = chunks[ravager.TYPES_CHUNK]
            for key in ravager.read_added(d):  # (the added objects' copies of their types weighed as ALL 4)
                if key[0] == "RDFF":
                    for r in dataitems.records(chunks[key])[0]:
                        if r.kind == ravager.TYPE_KIND_RECORD and r.number < ravager.GAME_TYPES:
                            self.assertEqual(r.data, types[r.number * 15:(r.number + 1) * 15], key)


    def test_every_weapon_keeps_kind_and_material(self):
        """Every one of Shattered Lands' weapon objects (337 in the GOG release) becomes in the sequel a weapon
        of its kind and material, melee or missile as it is: ITEMS.BIN's counterpart where that is one
        (rt.weapon_pairs), else the Loader's object of such a type (ravitems.sequel_type) (the user's,
        2026-11-27: SSI's pairs made a bone Long Sword an obsidian one, a Polearm +1 a Double Spear)."""
        from dsloader import icons, itemtables
        sl_objects = gff.read_gff(open(os.path.join(SL, "SEGOBJEX.GFF"), "rb").read())
        sl_objects.update(icons.new_chunks(sl_objects))
        gpl = gff.read_gff(open(os.path.join(SL, "GPLDATA.GFF"), "rb").read())
        sl_table = itemtables.types_chunk(gpl[itemtables.TYPES_CHUNK])
        sequel = rt.load_sequel(WOTR)
        table = ravager.mod_types_table(ravager.materialled_table(sequel.objects[ravager.TYPES_CHUNK]))
        sequel = sequel._replace(counterparts=rt.weapon_pairs(sequel, sl_objects, sl_table, table))
        self.assertEqual(sequel.counterparts.get(2605), 675)  # (SL's Dragonsbane the sequel's own, metal now)
        types = ravitems.type_map(sequel.counterparts, sl_objects, sequel.objects)
        kinds, weapons = ravitems.sl_kinds(), 0
        for key in sorted(sl_objects):
            rec = ravitems._first_record(sl_objects, key[1]) if key[0] == "RDFF" else None
            if rec is None or struct.unpack_from("<H", rec, 0x0A)[0] not in kinds:
                continue
            weapons += 1
            sl_type = struct.unpack_from("<H", rec, 0x0A)[0]
            pair = ravitems._first_record(sequel.objects, sequel.counterparts.get(key[1], -1))
            wotr = struct.unpack_from("<H", pair, 0x0A)[0] if pair else ravitems.sequel_type(sl_type, types, sl_table, table)
            self.assertTrue(ravitems.same_weapon(sl_type, sl_table, wotr, table), (key[1], sl_type, wotr))
        self.assertGreater(weapons, 300)
        for sl_type in game.RAVAGER_TYPES:  # (the mod's Ravager weapons, which no SL object of the game has)
            wotr = ravitems.sequel_type(sl_type, types, sl_table, table)
            self.assertTrue(ravitems.same_weapon(sl_type, sl_table, wotr, table), (sl_type, wotr))

    def test_every_worn_thing_worn_in_the_sequel(self):
        """Every one of Shattered Lands' armour, shields, rings, necklaces and other worn things that ITEMS.BIN gives
        no object the sequel has becomes the Loader's object of a sequel type worn where SL's is (its +9, the
        sequel's +5), never a keepsake (2026-12-09: the Drake Armor, Shimmer Armor, Drake Shield, Storm Ring, Iron
        Necklace and Serpent Boots were keepsakes, worn nowhere)."""
        from dsloader import icons, itemtables
        sl_objects = gff.read_gff(open(os.path.join(SL, "SEGOBJEX.GFF"), "rb").read())
        sl_objects.update(icons.new_chunks(sl_objects))
        gpl = gff.read_gff(open(os.path.join(SL, "GPLDATA.GFF"), "rb").read())
        sl_table = itemtables.types_chunk(gpl[itemtables.TYPES_CHUNK])
        sequel = rt.load_sequel(WOTR)
        table = ravager.mod_types_table(ravager.materialled_table(sequel.objects[ravager.TYPES_CHUNK]))
        pairs, typed = rt.loader_pairs(sequel, sl_objects, sl_table, table)
        types = ravitems.type_map(typed, sl_objects, sequel.objects)
        kinds, made = ravitems.sl_kinds(), []
        for key in sorted(sl_objects):
            rec = ravitems._first_record(sl_objects, key[1]) if key[0] == "RDFF" else None
            if rec is None or len(rec) < 0x14 or ("RDFF", pairs.get(key[1], -1)) in sequel.objects:
                continue
            sl_type = struct.unpack_from("<H", rec, 0x0A)[0]
            typ = sl_table[sl_type * 20:(sl_type + 1) * 20]
            worn = len(typ) == 20 and (typ[9] not in (0, 5) or typ[0x0F] & 0x80)  # (armour and shields' bit)
            if not worn or sl_type in kinds or game.GAME_TYPES <= sl_type:
                continue
            wotr = ravitems.sequel_type(sl_type, types, sl_table, table)
            self.assertNotEqual(wotr, ravitems.KEEPSAKE_TYPE, (key[1], sl_type))
            if sl_type not in types:  # (a type ITEMS.BIN's pairs teach is theirs: SL's Nagi's Talisman, 1094, its 14)
                self.assertEqual(table[wotr * ravager.TYPE_SIZE + 5], typ[9], (key[1], sl_type, wotr))
            made.append(key[1])
        self.assertTrue({30013, 30014, 30016, 31010, 31012, 31013} <= set(made), made)

    def test_every_pair_worn_where_it_was(self):
        """What a party wears in Shattered Lands (armour, shields, cloaks and the rest) is worn in the same place in
        the sequel with the same AC or better, by ITEMS.BIN's pair or the Loader's own (before 2026-12-24 a plain
        Shield became an Armor, the brigandine leg piece a Chest, Tanelyv's arm piece leg armour and the leg piece arm
        armour, his chest piece of AC 4 a Chain Armor of AC 2, Koeatl's Cloak a Robe)."""
        from dsloader import icons, itemtables, ravtransfer
        sl_objects = gff.read_gff(open(os.path.join(SL, "SEGOBJEX.GFF"), "rb").read())
        sl_objects.update(icons.new_chunks(sl_objects))
        gpl = gff.read_gff(open(os.path.join(SL, "GPLDATA.GFF"), "rb").read())
        sl_table = itemtables.types_chunk(gpl[itemtables.TYPES_CHUNK])
        sequel = rt.load_sequel(WOTR)
        table = ravager.mod_types_table(ravager.materialled_table(sequel.objects[ravager.TYPES_CHUNK]))
        pairs, typed = rt.loader_pairs(sequel, sl_objects, sl_table, table)
        types = ravitems.type_map(typed, sl_objects, sequel.objects)
        kinds, wrong, became = ravitems.sl_kinds(), [], {}
        for key in sorted(sl_objects):
            rec = ravitems._first_record(sl_objects, key[1]) if key[0] == "RDFF" else None
            if rec is None or len(rec) != ravtransfer.SL_ITEM:
                continue
            sl_type, = struct.unpack_from("<H", rec, 0x0A)
            typ = sl_table[sl_type * 20:(sl_type + 1) * 20]
            if len(typ) != 20 or sl_type in kinds or not (typ[9] not in (0, 5) or typ[0x0F] & 0x80):
                continue
            pair = ravitems._first_record(sequel.objects, pairs.get(key[1], -1))
            wotr = struct.unpack_from("<H", pair, 0x0A)[0] if pair else ravitems.sequel_type(sl_type, types, sl_table, table)
            row = table[wotr * ravager.TYPE_SIZE:(wotr + 1) * ravager.TYPE_SIZE]
            became[key[1]] = wotr
            if row[5] != typ[9] or row[14] < typ[18]:
                wrong.append(key[1])
        self.assertEqual(wrong, [])
        shield = ravager.DRAKE_SHIELD_TYPE * 20
        self.assertEqual(sl_table[shield:shield + 20], ravager.SL_DRAKE_SHIELD_RECORD)
        self.assertEqual(table[became[30016] * ravager.TYPE_SIZE + 14], 2)
        self.assertEqual({o: became[o] for o in (1020, 1064, 1362, 1363, 1600, 2004, 2008, 30016)},
                         {1020: 91, 1064: 62, 1362: 2, 1363: 63, 1600: 28, 2004: 83, 2008: 32,
                          30016: ravager.DRAKE_SHIELD_OWN})
        # an earlier transfer's own objects of the wrong type are made anew
        for obj, was in ((1362, 63), (1363, 2), (2008, 30), (30016, 91)):
            rec = ravitems._first_record(sl_objects, obj)
            for wotr, old in ((was, True), (became[obj], False)):
                own = 20000 + obj % 10000
                kept = {("RDFF", own): ravitems.item_records(own, 2000, bytes(15), wotr, 0, 0)}
                self.assertEqual(ravitems.stale(kept, own, rec, sl_table, table, types=types), old, obj)

    # Plain things the sequel only calls something else: all of Shattered Lands' names an ITEMS.BIN pair may change
    RENAMED = {"Chatkcha": "Chatchka", "Long Sword": "Longsword", "Arrows": "Arrow", "Gythka +3": "Gythka",
               "pick": "Pick", "": "Gem", "Chest Armor": "Armor", "Arm Armor": "Armor", "Leg Armor": "Armor",
               "Ring Chest Armor": "Ring Armor", "Ring Arm Armor": "Ring Armor", "Ring Leg Armor": "Ring Armor",
               "Brgnd.Chst Armor": "Brigandine Armor", "Brgnd. Arm Armor": "Brigandine Armor",
               "Brgnd.Leg Armor": "Brigandine Armor", "Scale Chest Armor": "Scale Armor",
               "Scale Arm Armor": "Scale Armor", "Scale Leg Armor": "Scale Armor", "Chain Chest Armor": "Chain Armor",
               "Chain Arm Armor": "Chain Armor", "Chain Leg Armor": "Chain Armor"}
    SCROLL_TYPES = (96, 97, 99)  # (scrolls and the psionic ones: the sequel's of the same spell, Spellbooks and Bracelets)

    def test_no_item_becomes_another(self):
        """Every pair of ITEMS.BIN's the Loader keeps gives the same thing: its name or the sequel's word for a plain
        one (RENAMED) and its spell (Daaki's, 2026-12-24: the Light of Dawn, a ring, became a Rod; Dagolar's Wand a
        Chatchka, the Lime of Dispel Magic a Fruit of Cure Critical Wounds, a Rope a Grappling hook)."""
        from dsloader import greyscale, itemtables, ravlog, ravobjects

        def read(folder, name):
            with open(os.path.join(folder, name), "rb") as f:
                return f.read()
        sl_objects = gff.read_gff(read(SL, "SEGOBJEX.GFF"))
        sl_objects.update(greyscale.object_chunks(sl_objects, {}))
        gpl = gff.read_gff(read(SL, "GPLDATA.GFF"))
        sl_table = itemtables.types_chunk(gpl[itemtables.TYPES_CHUNK])
        sequel = rt.load_sequel(WOTR)
        table = ravager.mod_types_table(ravager.materialled_table(sequel.objects[ravager.TYPES_CHUNK]))
        pairs, _ = rt.loader_pairs(sequel, sl_objects, sl_table, table)
        resources = read(WOTR, "RESOURCE.GFF")
        text = [n.strip().decode("latin1") for n in gff.read_gff(resources)[("TEXT", 1000)].split(b"\n")]
        spells = rt.spell_map(gff.read_gff(read(SL, "RESOURCE.GFF")), ravlog.spell_table(resources)[1])
        sl_names = ravitems.Names(next(v for k, v in sorted(gpl.items()) if k[0] == "NAME"), b"")
        wrong, seen = [], 0
        for sl, wotr in sorted(pairs.items()):
            a, b = ravitems._first_record(sl_objects, sl), ravitems._first_record(sequel.objects, wotr)
            if a is None or b is None or struct.unpack_from("<H", a, 0x0A)[0] in self.SCROLL_TYPES:
                continue
            seen += 1
            entry, = struct.unpack_from("<H", ravobjects.named(b), ravitems.ITEM_NAME)
            theirs = ravager.RAV_NAMES[entry - ravager.RAV_NAMES_FIRST].decode() if entry >= ravager.RAV_NAMES_FIRST \
                else text[entry - 1]
            ours = sl_names.sl_name(struct.unpack_from("<H", a, 0x12)[0]).decode("latin1")
            power, = struct.unpack_from("<H", b, ravitems.ITEM_POWER)
            if theirs != self.RENAMED.get(ours, ours) or a[0x0F] and power != rt.item_spell(a, spells):
                wrong.append((sl, ours, wotr, theirs, power))
        self.assertGreater(seen, 60)
        self.assertEqual(wrong, [])

    def test_what_was_something_else(self):
        """The Light of Dawn crosses as a ring, the Dagolar's Wand as itself with Control Body, a Lime as a fruit eaten
        for its own spell, Tynan's Heart worn at the neck, the Chatkcha +1 with its Produce Fire, Balk's Staff in the
        sequel's picture of it, whose small copy the item box has."""
        wake = stand_in(WOTR, os.path.join(self.enterContext(tempfile.TemporaryDirectory()), "wake"))
        import test_carried
        with open(os.path.join(SL, "SEGOBJEX.GFF"), "rb") as f:
            sl_objects = gff.read_gff(f.read())
        want = {30008: (14008, 45, 61, b"Light of Dawn"), 31006: (15006, 9, 240, b"Dagolar's Wand"),
                31022: (31987, 9, 151, b"Lime"), 31028: (31994, 9, 0x146, b"Lemon"), 30030: (14030, 70, 0, b"Tynan's Heart"),
                2646: (22646, 25, 181, b"Chatkcha"), 30004: (14004, 85, None, b"Balk's Staff"),
                30106: (14106, 14, 0, b"Rope"), 1384: (21384, 14, 0, b"")}
        recs = {sl: ravitems._first_record(sl_objects, sl) for sl in want}
        with tempfile.TemporaryDirectory() as dos:
            sequel, failed = rt.with_added(test_carried.party(list(recs.values())), rt.load_sequel(WOTR), SL, wake, dos)
            kept = ravager.read_added(dos)
        self.assertEqual(failed, [])
        with open(os.path.join(WOTR, "RESOURCE.GFF"), "rb") as f:
            text = gff.read_gff(f.read())[("TEXT", 1000)].split(b"\n")
        names_kept = kept[ravitems.NAMES_CHUNK].split(b"\n")
        for sl, (own, kind, power, name) in want.items():
            out, new = rt.item(recs[sl], sequel)
            entry, = struct.unpack_from("<H", out, ravitems.ITEM_NAME)
            self.assertEqual((new, struct.unpack_from("<H", out, ravitems.ITEM_TYPE)[0]), (own, kind), sl)
            if power is not None:
                self.assertEqual(struct.unpack_from("<H", out, ravitems.ITEM_POWER)[0], power, sl)
            if name:
                said = text[entry - 1].strip() if entry < ravager.NAMES_GAME else names_kept[entry - ravager.KEEPSAKE_NAMES_FIRST]
                self.assertEqual(said, name, sl)
        icon = lambda obj: sequel.objects[("OJFF", obj)][ravitems.OJFF_ICON:][:2]  # noqa: E731
        self.assertEqual(icon(14004), icon(687))
        self.assertTrue(all(len(icons.decode(v)) <= 16 for k, v in kept.items() if k[0] == "BMP " and k[1] != 14004))

    def test_the_fruits_numbers_are_free(self):
        """No object or picture of the sequel's has the numbers of Shattered Lands' fruit."""
        for name in ("OBJEX.GFF", "RESOURCE.GFF"):
            with open(os.path.join(WOTR, name), "rb") as f:
                taken = {k[1] for k in gff.read_gff(f.read()) if k[0] in ravitems.OBJECT_KINDS}
            self.assertFalse(taken & set(ravitems.FRUIT.values()), name)
        self.assertTrue(all(31900 <= n <= 31999 and rt.is_own(n) for n in ravitems.FRUIT.values()))


if __name__ == "__main__":
    unittest.main()
