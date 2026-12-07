"""Light drawings keep their placement and palette through both games' picture writers."""

import os
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import art, game, gff, icons, lightart, ravitems, ravshine, sprites


class LightArtTests(unittest.TestCase):
    def test_inventory_palette(self):
        sizes = {lightart.TORCH: (8, 15), lightart.LANTERN: (10, 12), lightart.COIN: (10, 10)}
        steady = set(range(30, 80)) | set(range(128, 223))
        for obj, size in sizes.items():
            rows = lightart.drawing(obj)
            self.assertEqual((len(rows[0]), len(rows)), size)
            self.assertEqual(icons.decode(icons.encode(rows)), rows)
            pixels = [p for row in rows for p in row if p is not None]
            coin = obj == lightart.COIN
            run = icons.WATER if coin else icons.FIRE
            self.assertFalse(set(pixels) - steady - set(run))
            glow = [p for p in pixels if p in run]
            self.assertIn(13 if coin else 244, glow)  # brightest phase of each reference run
            if coin:
                lit = {(x, y) for y, row in enumerate(rows) for x, p in enumerate(row) if p in run}
                self.assertEqual(lit, {(3, 6), (2, 7), (6, 7), (3, 9)})
                self.assertLessEqual(len(glow) * 100, len(pixels) * 15)
            stable = [(p, (p, p, p)) for p in range(40, 200)]
            converted = ravitems.picture(icons.encode(rows), [(p, p, p) for p in range(256)], stable)
            sequel_pixels = [p for row in icons.decode(converted) for p in row]
            sequel_run = ravshine.WATER if coin else ravshine.FIRE
            self.assertEqual(sum(p in sequel_run for p in sequel_pixels), len(glow))
            if coin:
                self.assertTrue(set(ravshine.FIRE).isdisjoint(sequel_pixels))

    def test_worn_slots_in_both_games(self):
        for sequel in (False, True):
            for obj, slot, expected in (
                (lightart.TORCH, "right hand", "torch"), (lightart.TORCH, "left hand", "torch"),
                (lightart.LANTERN, "waist", "lantern"), (lightart.COIN, "neck", None),
                (lightart.LANTERN, "right hand", None),
            ):
                picture = ravitems.own_object(obj) if sequel else obj
                item = bytearray(game.ITEM_SIZE)
                struct.pack_into("<h", item, 0, -picture)
                item[game.ITEM_SLOT] = game.EQUIP_SLOTS.index(slot)
                gear, armour = sprites.worn_gear([(0, item, b"")], lambda *_: None, lambda _: None, sequel=sequel)
                self.assertEqual(set(gear), {expected} if expected else set())
                self.assertEqual(armour, ())

    def test_dedicated_slot_only_draws_the_lantern(self):
        for sequel in (False, True):
            for obj, expected in ((lightart.TORCH, set()), (lightart.COIN, set()),
                                  (lightart.LANTERN, {"lantern"})):
                pic = ravitems.own_object(obj) if sequel else obj
                item = bytearray(game.ITEM_SIZE)
                struct.pack_into("<h", item, 0, -pic)
                item[game.ITEM_SLOT] = game.LIGHT_SLOT
                gear, _ = sprites.worn_gear([(0, item, b"")], lambda *_: None,
                                            lambda _: 0, sequel=sequel)
                self.assertEqual(set(gear), expected)

    def test_off_hand_is_reserved_for_the_torch(self):
        torch, other = bytearray(game.ITEM_SIZE), bytearray(game.ITEM_SIZE)
        struct.pack_into("<h", torch, 0, -lightart.TORCH)
        torch[game.ITEM_SLOT] = game.EQUIP_SLOTS.index("right hand")
        other[game.ITEM_SLOT] = game.EQUIP_SLOTS.index("left hand")
        items = [(0, torch, b""), (1, other, b"")]
        for order in (items, items[::-1]):
            gear, _ = sprites.worn_gear(order, lambda *_: (18, 0), lambda _: 0)
            self.assertEqual(gear, {"torch": (lightart.TORCH, 0), "right": (18, 0)})
            gear, _ = sprites.worn_gear(order, lambda *_: (4, 0), lambda _: 0)
            self.assertEqual(gear, {"left": (4, 0)})

    @unittest.skipUnless(os.getenv("DSUN_SL"), "needs Shattered Lands frame data")
    def test_light_pixels_survive_every_emitted_pose(self):
        path = Path(os.environ["DSUN_SL"]) / icons.OBJECTS_FILE
        icons._palette(str(path))
        pics = sprites.Pictures(gff.read_gff(path.read_bytes()))
        for obj in sprites.PARTY_OBJECTS:
            for combat in (False, True):
                for key, count in (("torch", 4), ("lantern", 2)):
                    chunk = pics.build(obj, combat, {key: (0, 0)}, ())
                    for frame in range(14 if combat else 15):
                        pixels = art.decode_frame(chunk, frame)[2]
                        self.assertEqual(sum(p in icons.FIRE for r in pixels for p in r), count,
                                         (obj, combat, frame, key))


@unittest.skipUnless(os.environ.get("DSUN_SL") and os.environ.get("DSUN_WOTR"), "both installed games")
class PlacedLightTests(unittest.TestCase):
    def test_shops_and_treasure_contain_the_equippable_picture_objects(self):
        from dsloader import dataitems, ravgear, worldgear
        sl, rav = Path(os.environ["DSUN_SL"]), Path(os.environ["DSUN_WOTR"])
        original = gff.read_gff((sl / "SEGOBJEX.GFF").read_bytes())
        sl_copy = worldgear.data_chunks(original, {})
        original = gff.read_gff((rav / "OBJEX.GFF").read_bytes())
        rav_copy = ravgear.from_files(original, str(sl), str(rav))
        for objects, shop, chest, offset in ((sl_copy, 233, 1568, 0), (rav_copy, 58, 5164, 20000)):
            for source, pic, price in ((shop, lightart.TORCH, 1), (shop, lightart.LANTERN, 10),
                                       (chest, lightart.COIN, 500)):
                obj = pic + offset
                records, _ = dataitems.records(objects["RDFF", source])
                matches = [r.data for r in records if r.kind == dataitems.ITEM
                           and struct.unpack_from("<h", r.data)[0] == -obj]
                self.assertEqual(len(matches), 1, (source, obj))
                item = matches[0]
                self.assertEqual(struct.unpack_from("<H", item, 6)[0], price)
                if pic == lightart.TORCH:
                    self.assertEqual(item[0x0E], 60)
                own, _ = dataitems.records(objects["RDFF", obj])
                self.assertEqual(own[0].data, item)


@unittest.skipUnless(os.environ.get("DSUN_SL") and os.environ.get("DSUN_WOTR"), "both installed games")
class LightSquareTests(unittest.TestCase):
    def test_the_stone_is_left_alone(self):
        # The creation screen draws BMP 13001 too: the lantern square, painted there, showed beside the
        # new character's scores (Daaki, 2026-12-05). The inventory draws the square itself (frame 23).
        from dsloader import lightslot
        for folder in (os.environ["DSUN_SL"], os.environ["DSUN_WOTR"]):
            chunks = lightslot.chunks(gff.read_gff((Path(folder) / "RESOURCE.GFF").read_bytes()))
            self.assertIn(("BMP ", 13007), chunks)
            self.assertNotIn(("BMP ", 13001), chunks)
