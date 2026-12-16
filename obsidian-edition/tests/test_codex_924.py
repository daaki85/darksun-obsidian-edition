"""Codex's #924, both games: in Wake of the Ravager, a picture written to OBJEX2.GFF whose reload (the game's cache entry
made stale, the map thing's slot emptied) a short read stopped was marked shown, and never reloaded: the old
outfit stayed on screen. Shattered Lands' Dresser had the same gap: a short read after the copy was written left
the object unmarked, and the next pass's reconnect shortcut found the copy holding it and loaded nothing. The
reload is now tried again on the next pass until it finishes, in both."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import ravdress  # noqa: E402
import tempfile  # noqa: E402

from dsloader import sprites  # noqa: E402
import test_ravdress  # noqa: E402
import test_sprites  # noqa: E402


class _Short:
    """The guest's reads, one of them at AT cut to a single byte (once)."""

    def __init__(self, guest, at):
        self.guest, self.at, self.armed = guest, at, True

    def __call__(self, at, n):
        data = self.guest.__class__.read(self.guest, at, n)
        if self.armed and at == self.at:
            self.armed = False
            return data[:1]
        return data


class ShortReadRetryTests(unittest.TestCase):
    def setUp(self):
        self.base = test_ravdress.DresserTests("test_dressed_in_place")
        self.base.setUp()
        self.addCleanup(self.base.doCleanups)

    def _state(self, gd):
        g, ds = gd.guest, gd.ds * 16
        cache = (gd.load_seg + ravdress.CACHE_SEG) * 16 + ravdress.CACHE_OFF
        numbers = [struct.unpack("<H", g.read(cache + k * ravdress.CACHE_ENTRY, 2))[0] for k in range(3)]
        slot = struct.unpack("<H", g.read(ds + ravdress.THINGS + ravdress.THING_SLOT, 2))[0]
        return numbers, slot

    def _run(self, short_at):
        gd = self.base._game([0])
        dresser = ravdress.RavDresser(gd, test_ravdress._Sources(), self.base.path)
        gd.guest.read = _Short(gd.guest, short_at(gd))
        with self.assertRaises(struct.error):
            dresser.update()
        self.assertEqual(dresser.update(), [25])  # (the reload tried again)
        self.assertEqual(self._state(gd), ([7, ravdress.STALE, ravdress.STALE], 0xFFFF))
        self.assertEqual(dresser.update(), [])  # (and then left alone)

    def test_short_cache_read(self):
        self._run(lambda gd: (gd.load_seg + ravdress.CACHE_SEG) * 16 + ravdress.CACHE_OFF + ravdress.CACHE_ENTRY)

    def test_short_thing_picture_read(self):
        self._run(lambda gd: gd.ds * 16 + ravdress.THINGS + ravdress.THING_PICTURE)

    def test_normal_reconnect_loads_nothing(self):
        """Nothing pending after a whole reload: a new dresser over the dressed copy still loads nothing anew."""
        gd = self.base._game([0])
        self.assertEqual(ravdress.RavDresser(gd, test_ravdress._Sources(), self.base.path).update(), [25])
        gd2 = self.base._game([0])
        self.assertEqual(ravdress.RavDresser(gd2, test_ravdress._Sources(), self.base.path).update(), [])
        self.assertEqual(self._state(gd2), ([7, 25, 25], 4))


class ShatteredLandsRetryTests(unittest.TestCase):
    """sprites.Dresser: a short read of the game's picture table after the copy was written."""

    def test_short_read_after_the_write(self):
        outfits = [({"right": (test_sprites.SWORD, test_sprites.METAL)}, ())]
        worn, sprites.worn = sprites.worn, lambda gd, member, chunks=None: outfits[0]
        self.addCleanup(setattr, sprites, "worn", worn)
        base = test_sprites.SpriteTests("test_outfit_written_to_the_copy")
        with tempfile.TemporaryDirectory() as d:
            dresser, _ = base.dressed_copy(d)
            gd = dresser.gd
            walk, fight = sprites.picture_ids(300)
            gd.entry(0, walk, 7)
            gd.loaded([1234, walk, fight, 99])
            table = (gd.load_seg + sprites.PICTURE_TABLE_SEG) * 16
            plain_read, armed = gd.guest.read, [False]

            def read(at, n):  # (the first read of the table after the copy is written: one byte)
                data = plain_read(at, n)
                if armed[0] and at == table:
                    armed[0] = False
                    return data[:1]
                return data
            gd.guest.read = read
            plain_write = dresser._write

            def write(pictures):
                done = plain_write(pictures)
                armed[0] = done
                return done
            dresser._write = write
            with self.assertRaises(struct.error):
                dresser.update(True, 1.0)
            self.assertEqual(gd.loaded_numbers(), [1234, walk, fight, 99])  # (stopped before the unload)
            self.assertEqual(dresser.update(True, 2.0), [300])  # (tried again)
            self.assertEqual(gd.loaded_numbers(), [1234, sprites.STALE, sprites.STALE, 99])
            self.assertEqual(gd.entry_fields(0), (walk, sprites.NO_SLOT))
            gd.entry(0, walk, 8)
            self.assertEqual(dresser.update(True, 3.0), [])  # (and then left alone)


if __name__ == "__main__":
    unittest.main()
