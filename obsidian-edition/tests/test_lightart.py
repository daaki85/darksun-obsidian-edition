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
            self.assertFalse(set(pixels) - steady - set(icons.FIRE))
            glow = [p for p in pixels if p in icons.FIRE]
            self.assertIn(244, glow)
            if obj == lightart.COIN:
                self.assertEqual(set(glow), {244})
                self.assertGreaterEqual(len(glow), 4)
                self.assertLessEqual(len(glow) * 100, len(pixels) * 15)
            stable = [(p, (p, p, p)) for p in range(40, 200)]
            converted = ravitems.picture(icons.encode(rows), [(p, p, p) for p in range(256)], stable)
            self.assertEqual(sum(p in ravshine.FIRE for r in icons.decode(converted) for p in r), len(glow))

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
