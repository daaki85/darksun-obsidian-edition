"""The class outfits on the sequel's party (ravdress): Shattered Lands' scripts in the sequel's form, the
colours mapped, the party's pictures found, and the running game's copy given new ones with the
pictures taken out of the cache and the party's map things given no slot; with DSUN_SL and DSUN_WOTR the
copy's party pictures made from Shattered Lands' objects."""

import os
import struct
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import gff, icons, ravdress  # noqa: E402
from test_ravtransfer import _gff  # noqa: E402
from dsloader.files import find_file

SL = os.environ.get("DSUN_SL")
WOTR = os.environ.get("DSUN_WOTR")


def _script(slots, steps):
    return struct.pack("<36H", *(slots + [0] * (36 - len(slots)))) + b"".join(bytes(s) for s in steps)


class ScriptTests(unittest.TestCase):
    def test_empty_slots_and_flag(self):
        sl = _script([0, 1, 0, 2], [[1, 0, 0, 0, 0, 0, 0, 0], [2, 0, 0x20, 0, 0, 0, 0, 0]])
        flagged = _script([0], [[1, 0, 0x40, 0, 0, 0, 0, 0]])
        got = ravdress.wr_script(sl, flagged)
        slots = struct.unpack_from("<36H", got)
        self.assertEqual(slots[:4], (0, 1, 0xFFFF, 2))
        self.assertEqual(got[72 + 2], 0x40)
        self.assertEqual(got[80 + 2], 0x60)
        self.assertEqual(ravdress.wr_script(sl, _script([0], [[1, 0, 0, 0, 0, 0, 0, 0]]))[72:], sl[72:])


    def test_each_step_stands_on_its_square(self):
        """The sequel puts a party figure by its script's own foot point, which Shattered Lands' scripts leave at
        another figure's: each step's is the middle of the bottom of the frame it shows, walking or fighting."""
        from dsloader import sprites
        walk = sprites.encode_frames([[[1] * 20] * 30, [[1] * 41] * 33])
        fight = sprites.encode_frames([[[1] * 50] * 36])
        script = _script([0], [[0, 0, 0x40, 0, 0, 9, 9, 7], [1, 0, 0x40, 0, 0, 9, 9, 7],
                               [0, 0, 0x60, 0, 0, 9, 9, 7], [5, 0, 0x40, 0, 0, 9, 9, 7]])
        got = ravdress.standing(script, walk, fight)
        steps = [got[72 + 8 * k:80 + 8 * k] for k in range(4)]
        self.assertEqual([tuple(s[5:7]) for s in steps], [(10, 30), (20, 33), (25, 36), (9, 9)])  # (5: no such frame)
        for k, step in enumerate(steps):
            self.assertEqual(step[:5] + step[7:], script[72 + 8 * k:][:5] + script[72 + 8 * k:][7:8])


class SmallTests(unittest.TestCase):
    def test_first_frame(self):
        from dsloader import art, sprites
        pic = sprites.encode_frames([[[1, None], [2, 3]], [[4]]])
        one = ravdress.first_frame(pic)
        self.assertEqual(struct.unpack_from("<H", one, 4)[0], 1)
        self.assertEqual(art.decode_frame(one, 0)[2], [[1, None], [2, 3]])


class ColourTests(unittest.TestCase):
    def test_nearest_stable(self):
        palette = [(0, 0, 0)] * 256
        palette[40], palette[41] = (60, 0, 0), (0, 0, 60)
        colours = ravdress.Colours(palette, [(10, (63, 0, 0)), (11, (0, 0, 63))])
        self.assertEqual((colours(0), colours(40), colours(41)), (0, 10, 11))

    def test_green_cloth_keeps_its_steps_of_light(self):
        """The four greens of a cape stay four colours, in the same order from dark to light."""
        palette = [(0, 0, 0)] * 256
        palette[53:57] = (0, 93, 64), (20, 117, 72), (56, 141, 85), (105, 165, 113)
        greens = [(156, (0, 101, 97)), (155, (0, 121, 113)), (154, (0, 141, 125)), (153, (0, 161, 141))]
        cloth = ravdress.Colours(palette, greens, cloth=True)
        self.assertEqual([cloth(p) for p in range(53, 57)], [n for n, _ in greens])
        without = ravdress.Colours(palette, greens[1:], cloth=True)  # (a region without one of them: the nearest)
        self.assertEqual({without(p) for p in range(53, 57)} - {155, 154, 153}, set())

    def test_glints_cycle(self):
        """Shattered Lands' cycled colours (a magic item's glint on the figure) go to the sequel's run of the same
        colour, not to a steady one: they shimmer as in Shattered Lands."""
        from dsloader import icons, ravshine
        colours = ravdress.Colours([(0, 0, 0)] * 256, [(10, (63, 0, 0))])
        self.assertEqual({colours(p) for p in icons.FIRE} <= set(ravshine.FIRE), True)
        self.assertTrue({colours(p) for p in icons.GREEN} <= set(ravshine.GREEN))
        self.assertTrue({colours(p) for p in icons.MIND} <= set(ravshine.VIOLET))


class PicturesTests(unittest.TestCase):
    def test_party_pictures(self):
        rec = bytearray(16)
        struct.pack_into("<H", rec, ravdress.PICTURE, 599)
        got = ravdress.party_pictures({("OJFF", 300): bytes(rec), ("OJFF", 299): bytes(rec), ("OJFF", 301): b"x"})
        self.assertEqual(got, {300: 599})


class _Guest:
    def __init__(self):
        self.mem = bytearray(0x60000)

    def read(self, at, n):
        return bytes(self.mem[at:at + n])

    def write(self, at, data):
        self.mem[at:at + len(data)] = data


class _Game:
    ds, load_seg = 0x1000, 0

    def __init__(self, figures):
        self.guest = _Guest()
        self.figures = figures

    def creature(self, member):
        rec = bytearray(0x31)
        if member < len(self.figures):
            struct.pack_into("<H", rec, ravdress.CREATURE_FIGURE, self.figures[member])
            rec[0] = 1
        return bytes(rec)

    def sheet(self, member):
        return bytes([member])

    def combatants(self):
        return {n: n for n in range(len(self.figures))}

    def in_combat(self):
        return True  # (nobody's standing looked at: _Sources' pictures have no frames)


class _Sources:
    sl, sl_table, pairs = {}, b"", {}
    pics = SimpleNamespace(breathe=lambda objects: None)

    def __init__(self):
        self.asked = []

    def role(self, obj, sheet):
        return ("fighter", "mage", "thief", "cleric")[sheet[0]]

    def pictures(self, obj, role=None, gear=None, armour=(), stage=0):
        self.asked.append((obj, role))
        size = {"fighter": 30, "mage": 20}.get(role, 10)
        return bytes([1]) * size, bytes([2]) * size


class DresserTests(unittest.TestCase):
    def setUp(self):
        rec = bytearray(16)
        struct.pack_into("<H", rec, ravdress.PICTURE, 25)
        rec2 = bytearray(16)
        struct.pack_into("<H", rec2, ravdress.PICTURE, 599)
        base = _gff({("OJFF", 300): bytes(rec), ("OJFF", 305): bytes(rec2), ("BMP ", 1): b"x", ("CBMP", 1): b"y",
                     ("SCMD", 1): b"z"})
        data = icons.with_chunks(base, {("BMP ", 25): b"a" * 10, ("CBMP", 25): b"b" * 10,
                                        ("BMP ", 599): b"c" * 10, ("CBMP", 599): b"d" * 10},
                                 {("BMP ", 25): 30, ("CBMP", 25): 30, ("BMP ", 599): 5, ("CBMP", 599): 5})
        fd, self.path = tempfile.mkstemp(suffix=".GFF")
        os.write(fd, data)
        os.close(fd)
        self.addCleanup(os.remove, self.path)

    def _game(self, figures):
        gd = _Game(figures)
        g, ds = gd.guest, gd.ds * 16
        cache = (gd.load_seg + ravdress.CACHE_SEG) * 16 + ravdress.CACHE_OFF
        g.write(ds + ravdress.CACHE_COUNT, struct.pack("<H", 3))
        for k, number in enumerate((7, 25, 25)):
            g.write(cache + k * ravdress.CACHE_ENTRY, struct.pack("<H", number))
        for n, picture in enumerate((25, 599)):
            at = ds + ravdress.THINGS + n * ravdress.THING_SIZE
            g.write(at + ravdress.THING_PICTURE, struct.pack("<H", picture))
            g.write(at + ravdress.THING_SLOT, struct.pack("<H", 4))
        return gd

    def test_dressed_in_place(self):
        gd = self._game([0, 5, 0])
        sources = _Sources()
        dresser = ravdress.RavDresser(gd, sources, self.path)
        # (the second member with figure 0 is not drawn; figure 5's mage picture has no room, so it stays)
        self.assertEqual(dresser.update(), [25])
        self.assertEqual(sources.asked, [(300, "fighter"), (305, "mage")])
        with open(self.path, "rb") as f:
            got = gff.read_gff(f.read())
        self.assertEqual(got[("BMP ", 25)], bytes([1]) * 30)
        self.assertEqual(got[("CBMP", 25)], bytes([2]) * 30)
        self.assertEqual(got[("BMP ", 599)], b"c" * 10)
        g, ds = gd.guest, gd.ds * 16
        cache = (gd.load_seg + ravdress.CACHE_SEG) * 16 + ravdress.CACHE_OFF
        numbers = [struct.unpack("<H", g.read(cache + k * 16, 2))[0] for k in range(3)]
        self.assertEqual(numbers, [7, ravdress.STALE, ravdress.STALE])
        slots = [struct.unpack("<H", g.read(ds + ravdress.THINGS + n * ravdress.THING_SIZE + ravdress.THING_SLOT,
                                            2))[0] for n in range(2)]
        self.assertEqual(slots, [0xFFFF, 4])
        # (nothing changed: nothing written again)
        self.assertEqual(dresser.update(), [])

    def test_a_beast_is_left_alone(self):
        """A member in a beast's shape has its gear put by: its figure stays as it was until it is itself again."""
        dresser = ravdress.RavDresser(self._game([0]), _Sources(), self.path)
        self.assertEqual(dresser.update({0: "wyvern"}), [])
        self.assertEqual(dresser.update(), [25])

    def test_a_reconnect_loads_nothing_anew(self):
        """A new RavDresser (the dice log connected again) finding the copy already dressed so: nothing written
        and no cache slot made stale, as Shattered Lands' Dresser (_same_in_copy)."""
        gd = self._game([0])
        self.assertEqual(ravdress.RavDresser(gd, _Sources(), self.path).update(), [25])
        gd2 = self._game([0])
        with open(self.path, "rb") as f:
            before = f.read()
        self.assertEqual(ravdress.RavDresser(gd2, _Sources(), self.path).update(), [])
        with open(self.path, "rb") as f:
            self.assertEqual(f.read(), before)
        cache = (gd2.load_seg + ravdress.CACHE_SEG) * 16 + ravdress.CACHE_OFF
        self.assertEqual(struct.unpack("<H", gd2.guest.read(cache + ravdress.CACHE_ENTRY, 2))[0], 25)

    def test_a_second_member_of_a_figure_gets_a_spare(self):
        """The third member, of the first's figure, is drawn from the spare of their place (SPARES), in their own
        outfit, with the figure's script; their thing names it, its slot emptied; the game putting the figure's
        own picture back is undone at the next update."""
        with open(self.path, "rb") as f:
            data = f.read()
        spare = ravdress.SPARES[2]
        data = icons.with_chunks(data, {("SCMD", 25): b"s" * 8, ("BMP ", spare): b"e" * 10, ("CBMP", spare): b"f" * 10,
                                        ("SCMD", spare): b"t" * 8},
                                 {("BMP ", spare): 30, ("CBMP", spare): 30, ("SCMD", spare): 8})
        with open(self.path, "wb") as f:
            f.write(data)
        gd = self._game([0, 5, 0])
        g, ds = gd.guest, gd.ds * 16
        third = ds + ravdress.THINGS + 2 * ravdress.THING_SIZE
        g.write(third + ravdress.THING_PICTURE, struct.pack("<H", 25))
        g.write(third + ravdress.THING_SLOT, struct.pack("<H", 4))
        sources = _Sources()
        dresser = ravdress.RavDresser(gd, sources, self.path)
        self.assertEqual(dresser.update(), [25, spare])
        self.assertEqual(sources.asked, [(300, "fighter"), (305, "mage"), (300, "thief")])
        with open(self.path, "rb") as f:
            got = gff.read_gff(f.read())
        self.assertEqual(got[("BMP ", spare)], bytes([1]) * 10)
        self.assertEqual(got[("SCMD", spare)], b"s" * 8)
        self.assertEqual(struct.unpack("<HH", g.read(third + ravdress.THING_PICTURE, 2) + g.read(third + ravdress.THING_SLOT, 2)),
                         (spare, 0xFFFF))
        g.write(third + ravdress.THING_PICTURE, struct.pack("<H", 25))  # (the game made the thing anew)
        self.assertEqual(dresser.update(), [])
        self.assertEqual(struct.unpack("<H", g.read(third + ravdress.THING_PICTURE, 2))[0], spare)

    def test_a_save_with_the_games_pictures_stands_right(self):
        """A figure standing on a frame of another size (a save made without the mod's pictures) is put where its
        next step would put it, outside a fight only."""
        from dsloader import sprites
        frames = [[[1] * (20 + f)] * (30 + f) for f in range(16)]
        pictures = sprites.encode_frames(frames), sprites.encode_frames([[[1] * 50] * 36])
        for fighting in (False, True):
            gd = self._game([0])
            gd.in_combat = lambda: fighting
            sources = _Sources()
            sources.pictures = lambda *a, **k: pictures
            at = gd.ds * 16 + ravdress.THINGS
            gd.guest.write(at + sprites.THING_PLACE, struct.pack("<hhBh", 1191, 1374, 9, 26))  # (standing at 1200, 1400)
            gd.guest.write(at + ravdress.THING_SLOT - 6, struct.pack("<hh", 1200, 1400))
            gd.guest.write(at + ravdress.THING_SLOT + 2, bytes((4, 18, 26)))
            dresser = ravdress.RavDresser(gd, sources, self.path)
            dresser.copy.write = lambda chunks: True  # (the test's copy has no room for real pictures)
            dresser.update()
            self.assertEqual(struct.unpack("<hhBh", gd.guest.read(at + sprites.THING_PLACE, 7)),
                             (1191, 1374, 9, 26) if fighting else (1188, 1366, 12, 34))
            self.assertEqual(tuple(gd.guest.read(at + ravdress.THING_SLOT + 2, 3)), (4, 18, 26) if fighting else (4, 24, 34))

    def test_no_copy(self):
        dresser = ravdress.RavDresser(self._game([0]), _Sources(), self.path + ".none")
        self.assertEqual(dresser.update(), [])

    def test_writable_covers_writes(self):
        gd = self._game([0])
        spans = ravdress.RavDresser(gd, _Sources(), self.path).writable()
        cache = (gd.load_seg + ravdress.CACHE_SEG) * 16 + ravdress.CACHE_OFF
        self.assertIn((cache, ravdress.CACHE_MOST * ravdress.CACHE_ENTRY), spans)


@unittest.skipUnless(SL and WOTR, "needs DSUN_SL and DSUN_WOTR")
class FilesTests(unittest.TestCase):
    def test_copy_chunks(self):
        from dsloader import art, ravager
        sources = ravdress.Sources.from_files(SL, WOTR)
        self.assertIsNotNone(sources)
        with open(find_file(WOTR, ravager.OBJECTS_FILE), "rb") as f:
            objects = gff.read_gff(f.read())
        chunks, room = ravdress.copy_chunks(objects, sources)
        pictures = set(ravdress.party_pictures(objects).values())
        self.assertTrue(pictures)
        for n in pictures:
            for kind in ("BMP ", "CBMP", "SCMD"):
                self.assertIn((kind, n), chunks)
            self.assertGreater(room[("BMP ", n)], 0)
        small = [k for k in chunks if k[0] == "BMP " and ravdress.SMALL_BASE <= k[1] < ravdress.SPARE_BASE]
        self.assertEqual(len(small), 291)
        cilla = ravdress.SMALL_BASE + (5 << 8) + 0x92  # elf woman, Druid/Preserver/Thief
        self.assertIn(("BMP ", cilla), chunks)
        for spare in ravdress.SPARES:  # (each place's spare: room for any figure's dressed pictures and script)
            for kind in ("BMP ", "CBMP", "SCMD"):
                self.assertIn((kind, spare), chunks)
            for kind in ("BMP ", "CBMP"):
                self.assertGreaterEqual(len(chunks[(kind, spare)]) + room[(kind, spare)],
                                        max(len(chunks[(kind, n)]) + room[(kind, n)] for n in pictures))
        self.assertIn(("BMP ", ravdress.SMALL_BASE + 0x04), chunks)  # (the human man fighter: group 3)
        for key in small:
            self.assertEqual(struct.unpack_from("<H", chunks[key], 4)[0], 1)  # (frame 0 alone)


    def test_gear_types(self):
        """The sequel's types read as Shattered Lands' of their kind and material: its armour pieces SL's (arms,
        chest, legs), its weapons by kind and material, the mod's types their own SL ones."""
        from dsloader import game, ravager, spritegear as sg
        sources = ravdress.Sources.from_files(SL, WOTR)
        with open(find_file(WOTR, ravager.OBJECTS_FILE), "rb") as f:
            objects = gff.read_gff(f.read())
        types = ravdress.gear_types(sources.sl, objects, sources.sl_table, sources.pairs)
        self.assertEqual(types[2][0], 58)  # (chain arms)
        self.assertEqual(types[31][0], 57)  # (chain chest)
        self.assertEqual(types[63][0], 59)  # (chain legs)
        self.assertEqual(types[83], (88, 4))  # (Tanelyv's chest piece, metal: no pair, by hand)
        self.assertEqual(types[32][0], 6)  # (leather chest: not the shield its pairs also give)
        self.assertEqual(types[20][0], game.BRACERS_TYPE)
        self.assertEqual((types[13], types[81], types[68]), ((47, 4), (125, 4), (125, 4)))  # (Bloodletter; Promere's Hammer, Jasmine)
        self.assertEqual(types[ravager.GAME_TYPES + 2][0], game.GAME_TYPES + 2)
        for w, (sl, material) in types.items():
            self.assertGreaterEqual(material, 0)
        self.assertEqual(sg.WEAPON_SHAPES[types[61][0]], sg.GYTHKA)  # (the lotulis, drawn as SL's)


class WornTests(unittest.TestCase):
    def test_worn(self):
        """A sequel member's items (game.py's fields rebound to the sequel's, as the dice log has them) as
        spritegear takes them: SL types, a magic one's glint its icon's run."""
        from dsloader import game, ravlog, ravshine, spritegear as sg
        icon = bytearray(16)
        struct.pack_into("<H", icon, 0x0C, 900)
        rows = [[ravshine.GREEN[0]] * 4] * 4
        from dsloader import icons
        objects = {("OJFF", 700): bytes(icon), ("BMP ", 900): icons.encode(rows)}

        def item(obj, kind, slot, plus):
            rec = bytearray(0x17)
            struct.pack_into("<h", rec, 0, -obj)
            struct.pack_into("<H", rec, 0x0A, kind)
            rec[0x13], rec[0x16] = slot, plus
            return bytes(rec)

        class GD:
            def _worn(self, member):
                return [(0, item(700, 97, game.EQUIP_SLOTS.index("right hand"), 2), b""),
                        (1, item(701, 31, game.EQUIP_SLOTS.index("chest"), 0), b""),
                        (2, item(702, 9999, game.EQUIP_SLOTS.index("head"), 0), b""),
                        (3, item(703, 1, game.EQUIP_SLOTS.index("left hand"), 0), b"")]
        ravlog.apply_layout()
        try:
            gear, armour = ravdress.worn(GD(), 0, {97: (47, 4), 31: (57, 4), 91: (16, 1)}, objects,
                                         {"703": dict(name="Braxat Shield", worn=None, base=91, slot=10, shell=True)})
        finally:
            ravlog.restore_layout()
        self.assertEqual(gear, {"right": (47, 4, sg.MAGIC, sg.GREEN_GLOW), "left": (16, sg.SHELL)})  # (bone by its rules)
        self.assertEqual(armour, (57,))


if __name__ == "__main__":
    unittest.main()
