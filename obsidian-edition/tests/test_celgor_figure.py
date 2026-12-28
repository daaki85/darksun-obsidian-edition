"""Celgor's own figure and portrait (celgor.py's FIGURE and FACE, celgorart.py's pictures)."""

import os
import struct
import unittest
from unittest import mock

from dsloader import celgor, celgorart, game, icons, rings, speakers, sprites

ART = os.path.join(os.path.dirname(__file__), os.pardir, "art", "celgor")


def _png_rows(path):
    """A palette PNG's rows of indexes (PIL), or None without PIL."""
    try:
        from PIL import Image
    except ImportError:
        return None
    with Image.open(path) as im:
        if im.mode != "P":
            return None
        w, h = im.size
        data = list(im.tobytes())
    return [data[y * w:(y + 1) * w] for y in range(h)]


class ArtTests(unittest.TestCase):
    """The Loader's blobs are the art's PNGs, frame for frame."""

    def _same(self, frames, names, clear=True):
        for rows, name in zip(frames, names):
            png = _png_rows(os.path.join(ART, name))
            if png is None:
                self.skipTest("no PIL")
            want = [[None if clear and p == 0 else p for p in row] for row in png]
            self.assertEqual(rows, want, name)

    def test_walk(self):
        frames = celgorart.walk()
        self.assertEqual(len(frames), 15)
        self._same(frames, [f"celgor-{n:02d}.png" for n in range(15)])

    def test_fight(self):
        frames = celgorart.fight()
        self.assertEqual(len(frames), 12)
        self._same(frames, [f"celgor-fight-{n:02d}.png" for n in range(12)])

    def test_face(self):
        face = celgorart.face()
        self.assertEqual((len(face), len(face[0])), (32, 32))
        self._same([face], ["portrait.png"], clear=False)
        # (the portraits' palette: only the colours every portrait has, 16-79 and 128-223)
        self.assertTrue(all(16 <= p <= 79 or 128 <= p <= 223 for row in face for p in row))


class ChunkTests(unittest.TestCase):
    def test_figure_chunks(self):
        out = celgor.figure_chunks({})
        self.assertEqual(set(out), {("BMP ", celgor.FIGURE), ("BMP ", celgor.FIGURE + 1)})
        self.assertEqual(out[("BMP ", celgor.FIGURE)], sprites.encode_frames(celgorart.walk()))
        self.assertEqual(out[("BMP ", celgor.FIGURE + 1)], sprites.encode_frames(celgorart.fight()))

    def test_number_taken(self):
        """A copy of the game with either number taken: none of his (own_figure then never runs)."""
        self.assertEqual(celgor.figure_chunks({("BMP ", celgor.FIGURE + 1): b"x"}), {})

    def test_figure_in_the_copy_only_his_own(self):
        """The Loader's copy is taken to hold his figure only where both numbers hold his own pictures:
        another mod's at FIGURE, at FIGURE + 1, or at both (figure_chunks then added none) is not his (#862)."""
        from test_core import build_gff as copy
        walk, fight = celgor.figure_chunks({}).values()
        base = {("BMP ", 1781): b"someone"}
        self.assertTrue(celgor.figure_in(copy({**base, ("BMP ", celgor.FIGURE): walk, ("BMP ", celgor.FIGURE + 1): fight})))
        for taken in ({("BMP ", celgor.FIGURE): b"another mod's picture"},
                      {("BMP ", celgor.FIGURE + 1): b"another mod's picture"},
                      {("BMP ", celgor.FIGURE): b"another", ("BMP ", celgor.FIGURE + 1): b"mod's"},
                      {("BMP ", celgor.FIGURE): walk}):
            with self.subTest(taken=sorted(taken)):
                self.assertFalse(celgor.figure_in(copy({**base, **taken})))

    def test_figure_in_a_copy_whose_figures_move(self):
        """With the frames of a figure that moves while it stands after his own (idle.py, on Dark Sun Recompiled) it is
        still his picture (since 3.0.0 it wasn't, and he stayed the stock Defiler); another's with such frames is not."""
        from dsloader import art, idle
        from test_core import build_gff as copy
        walk, fight = celgor.figure_chunks({}).values()
        more = [art.decode_frame(walk, frame)[2] for frame in (0, 5, 10)]
        for picture, his in ((idle.with_frames(walk, more), True), (idle.with_frames(fight, more), False),
                             (idle.with_frames(sprites.encode_frames(more * 5), more), False), (walk[:-1], False)):
            with self.subTest(frames=idle.frame_count(picture), his=his):
                found = celgor.figure_in(copy({("BMP ", celgor.FIGURE): picture, ("BMP ", celgor.FIGURE + 1): fight}))
                self.assertEqual(found, his)

    def test_face_chunk(self):
        self.assertEqual(icons.decode(celgor.face_chunk()), celgorart.face())

    def test_numbers_free(self):
        """His face's number no portrait of the games' or the Loader's, his name for the Journal."""
        self.assertEqual(speakers.SL_NAMED.get(celgor.FACE), "Celgor")
        self.assertNotEqual(celgor.FACE, celgor.ANNOUNCER)
        from dsloader import kalzith
        self.assertNotEqual(celgor.FACE, kalzith.PORTRAIT)
        self.assertEqual(celgor.PORTRAIT, celgor.FACE)  # (his line at the gate)


class _Guest:
    def __init__(self, size):
        self.mem = bytearray(size)

    def read(self, at, n):
        return bytes(self.mem[at:at + n])

    def write(self, at, data):
        self.mem[at:at + len(data)] = data


class _Gd:
    ds = 0x1000

    def __init__(self, region, side, result):
        self.guest = _Guest(self.ds * 16 + celgor.THINGS + game.MAP_THING_COUNT * 32)
        self.area, self.side, self.res = region, side, result

    def region(self):
        return self.area

    def creature(self, index):
        rec = bytearray(game.CREATURE_SIZE)
        rec[game.CREATURE_SIDE] = self.side
        return bytes(rec)

    def number(self, n):
        return self.res if n == celgor.RESULT else 0

    def thing(self, n, picture, obj, slot=7):
        at = self.ds * 16 + celgor.THINGS + n * 32
        struct.pack_into("<H", self.guest.mem, at + celgor.THING_SLOT, slot)
        struct.pack_into("<Hh", self.guest.mem, at + celgor.THING_PICTURE, picture, obj)

    def picture(self, n):
        at = self.ds * 16 + celgor.THINGS + n * 32
        return struct.unpack_from("<H", self.guest.mem, at + celgor.THING_PICTURE)[0], \
            struct.unpack_from("<H", self.guest.mem, at + celgor.THING_SLOT)[0]


class OwnFigureTests(unittest.TestCase):
    """Only Celgor's map thing is given FIGURE, its cache slot let go; other things, other times: none."""

    def _run(self, region, side, result, obj):
        gd = _Gd(region, side, result)
        gd.thing(30, celgor.STOCK, obj)
        gd.thing(31, celgor.STOCK, 258)  # (the other object drawn as the arena Defiler)
        gd.thing(32, 1781, obj)  # (another picture)
        changed = celgor.own_figure(gd)
        self.assertEqual(gd.picture(31), (celgor.STOCK, 7))
        self.assertEqual(gd.picture(32), (1781, 7))
        return changed, gd.picture(30)

    def test_show(self):
        self.assertEqual(self._run(celgor.AREA, rings.SIDE_NEUTRAL, celgor.UNDECIDED, celgor.OBJECT),
                         (True, (celgor.FIGURE, celgor.NO_SLOT)))

    def test_walk_to_the_party(self):
        """After the fight the party's leader may be on its side again: told by RESULT."""
        for result in (celgor.WON, celgor.WALKING):
            self.assertEqual(self._run(celgor.AREA, 1, result, celgor.OBJECT), (True, (celgor.FIGURE, celgor.NO_SLOT)))

    def test_arena_bouts(self):
        """The waves' and the war's Defilers (object 296, the party on its side) keep the stock figure."""
        for result in (celgor.UNDECIDED, celgor.GONE, celgor.LOST, celgor.LOST_GONE):
            self.assertEqual(self._run(celgor.AREA, 1, result, celgor.OBJECT), (False, (celgor.STOCK, 7)))

    def test_pens(self):
        self.assertEqual(self._run(celgor.PENS, 1, celgor.GONE, celgor.KALZITH_OBJECT),
                         (True, (celgor.FIGURE, celgor.NO_SLOT)))

    def test_kalzith_stays(self):
        """A game from before (RESULT 0), or Celgor dead: Kalzith as he was."""
        for result in (celgor.UNDECIDED, celgor.LOST_GONE):
            self.assertEqual(self._run(celgor.PENS, 1, result, celgor.KALZITH_OBJECT), (False, (celgor.STOCK, 7)))

    def test_a_defiler_drawn_with_his_dagger(self):
        """npcgear.py gives the show's Defiler a picture of its own, his dagger in hand: still Celgor."""
        from dsloader import npcgear
        drawn = npcgear.pictures_of(celgor.STOCK) - {celgor.STOCK}
        self.assertTrue(drawn)
        for picture in drawn:
            gd = _Gd(celgor.AREA, rings.SIDE_NEUTRAL, celgor.UNDECIDED)
            gd.thing(30, picture, celgor.OBJECT)
            gd.thing(31, picture, 258)
            self.assertTrue(celgor.own_figure(gd))
            self.assertEqual((gd.picture(30), gd.picture(31)), ((celgor.FIGURE, celgor.NO_SLOT), (picture, 7)))

    def test_once(self):
        gd = _Gd(celgor.PENS, 1, celgor.GONE)
        gd.thing(30, celgor.STOCK, celgor.KALZITH_OBJECT)
        self.assertTrue(celgor.own_figure(gd))
        self.assertFalse(celgor.own_figure(gd))  # (nothing more to change: no redraw asked again)

    def test_watch_redraws(self):
        """Show.watch asks for the view drawn again after a change, only with his pictures in the copy."""
        gd = _Gd(celgor.PENS, 1, celgor.GONE)
        gd.in_combat = lambda: False
        gd.creatures = lambda seen: b""
        gd.thing(30, celgor.STOCK, celgor.KALZITH_OBJECT)
        sheets = mock.patch.object(celgor, "mend_slaves", return_value=False)  # (no sheets here: test_ownsheet.py)
        sheets.start()
        self.addCleanup(sheets.stop)
        show = celgor.Show()
        asked = []
        show.request_redraw = lambda: asked.append(1)
        show.watch(gd)
        self.assertEqual((asked, gd.picture(30)[0]), ([], celgor.STOCK))  # (figure_ready not yet)
        show.figure_ready = True
        show.watch(gd)
        self.assertEqual((asked, gd.picture(30)[0]), ([1], celgor.FIGURE))


if __name__ == "__main__":
    unittest.main()
