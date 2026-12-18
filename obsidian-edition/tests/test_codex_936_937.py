"""Codex's #936 and #937, Shattered Lands.

#936: Celgor's opening show took a short read of a fighter's record (a live process's memory read in part) as
that fighter beaten: a one-byte read of Celgor wrote LOST, of the Rampager WON, and the true end that followed
was never written (RESULT kept the first). Now nothing is decided on a short record.
#937: a RESOURCE.GFF whose FONT 100 had a glyph's offset past the chunk was taken as the Loader's title font
and drawing it raised IndexError while the window was built. A damaged font is now no font: the Loader's own
letters, as for one missing, with the rest of the art kept."""
import os
import struct
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import art, celgor, game, gff, rings  # noqa: E402
import test_celgor  # noqa: E402
from test_core import build_gff  # noqa: E402

_Gd, _rec = test_celgor._Gd, test_celgor._rec


class ShortReadTests(unittest.TestCase):
    def setUp(self):
        self.written = []
        mock.patch.object(celgor.Show, "_result", staticmethod(
            lambda gd, value: (self.written.append(value), True)[1])).start()
        mock.patch.object(celgor.Show, "_strengthen", lambda *a: None).start()
        mock.patch.object(celgor.Show, "_give_back", lambda *a: None).start()
        self.addCleanup(mock.patch.stopall)

    def _gd(self, celgor_rec, rampager_rec, **kw):
        return _Gd({0: _rec(32000, b"Gerakis", side=rings.SIDE_NEUTRAL), 6: celgor_rec, 7: rampager_rec}, **kw)

    def _started(self):
        show = celgor.Show()
        show.watch(self._gd(_rec(celgor.OBJECT, b"Defiler"), _rec(celgor.RAMPAGER, b"Rampager")))
        self.assertEqual(show.fighters, (6, 7))
        return show

    def test_short_celgor_then_he_wins(self):
        show = self._started()
        show.watch(self._gd(_rec(celgor.OBJECT, b"Defiler")[:1], _rec(celgor.RAMPAGER, b"Rampager")))
        self.assertEqual(self.written, [])
        show.watch(self._gd(_rec(celgor.OBJECT, b"Defiler"), _rec(0, b"Rampager", hp=0, status=5)))
        self.assertEqual(self.written, [celgor.WON])

    def test_short_rampager_then_celgor_falls(self):
        show = self._started()
        show.watch(self._gd(_rec(celgor.OBJECT, b"Defiler"), _rec(celgor.RAMPAGER, b"Rampager")[:1]))
        self.assertEqual(self.written, [])
        show.watch(self._gd(_rec(0, b"Defiler", hp=0, status=5), _rec(celgor.RAMPAGER, b"Rampager")))
        self.assertEqual(self.written, [celgor.LOST])

    def test_short_read_after_the_fight(self):
        show = self._started()
        show.watch(self._gd(_rec(0, b"Defiler", hp=12)[:1], _rec(0, b"Rampager", hp=0, status=5), fighting=False))
        self.assertEqual((self.written, show.fighters, show.outcome), ([], (6, 7), None))  # (kept: told next)
        show.watch(self._gd(_rec(0, b"Defiler", hp=12), _rec(0, b"Rampager", hp=0, status=5), fighting=False))
        self.assertEqual((self.written, show.fighters), ([celgor.WON], None))


def _font(height=1):
    """A font chunk of HEIGHT rows: every glyph 1 pixel wide, at 0x308."""
    chunk = bytearray(0x308 + 2 + height)
    chunk[2] = height
    struct.pack_into("<256H", chunk, 0x108, *([0x308] * 256))
    chunk[0x308] = 1
    chunk[0x30A:0x30A + height] = bytes([art.FONT_INK]) * height
    return chunk


class DamagedFontTests(unittest.TestCase):
    def _art(self, chunk):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "RESOURCE.GFF"), "wb") as f:
                f.write(build_gff({("FONT", art.FONT_ID): bytes(chunk), ("BMP ", art.FIGURE_FIRST): b"fig"}))
            return art.GameArt(d)

    def test_whole_font_kept(self):
        got = self._art(_font())
        self.assertIsNotNone(got.font)
        self.assertEqual(len(got.font.render("Dark Sun", (1, 1, 1), (0, 0, 0))), 1)

    def test_offset_past_the_chunk_no_font(self):
        chunk = _font()
        struct.pack_into("<H", chunk, 0x108 + 2 * ord("D"), len(chunk))
        got = self._art(chunk)
        self.assertIsNone(got.font)
        self.assertIn(art.FIGURE_FIRST, got.figures)  # (the rest of the art kept)

    def test_pixels_past_the_chunk_no_font(self):
        chunk = _font()
        chunk[0x308] = 200  # (a glyph 200 wide: past the end)
        self.assertIsNone(self._art(chunk).font)

    def test_game_fonts_whole(self):
        from dsloader.files import find_file
        for env in ("DSUN_SL", "DSUN_WOTR"):
            folder = os.environ.get(env)
            path = find_file(folder, "RESOURCE.GFF") if folder else None
            if not path:
                continue
            chunk = gff.read_gff(open(path, "rb").read()).get(("FONT", art.FONT_ID))
            if chunk:
                self.assertTrue(art.Font(chunk).whole(), env)


if __name__ == "__main__":
    unittest.main()
