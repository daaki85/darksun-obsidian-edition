"""Wake of the Ravager with no Shattered Lands on the computer: the combat log's letters come from the sequel's own
folder, and every item the Loader itself gives the party has a picture (2026-12-26)."""
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from dsloader import art, defaultparty, dicelog, gff, launch, ravager, ravfirstweapon, ravgear, ravlog, shopstock
from test_codex_936_937 import _font
from test_core import build_gff

WOTR = os.environ.get("DSUN_WOTR")


class FontTests(unittest.TestCase):
    def _font_of(self, sl, wotr):
        """dicelog._game_font with an SL folder and a Wake one holding the font chunks given (None: no such folder)."""
        with tempfile.TemporaryDirectory() as top:
            folders = []
            for name, chunk in (("sl", sl), ("wotr", wotr)):
                folder = os.path.join(top, name)
                if chunk is not None:
                    os.mkdir(folder)
                    with open(os.path.join(folder, "RESOURCE.GFF"), "wb") as f:
                        f.write(build_gff({("FONT", art.FONT_ID): bytes(chunk)}))
                folders.append(folder if chunk is not None else None)
            with mock.patch.object(launch, "find_game_dir", lambda *_: folders[0]), \
                    mock.patch.object(ravlog, "wotr_folder", lambda *_: folders[1]):
                return dicelog._game_font(None)

    def test_the_sequels_font_without_shattered_lands(self):
        self.assertEqual(self._font_of(None, _font(3)).height, 3)
        self.assertEqual(self._font_of(_font(2), _font(3)).height, 2)  # (Shattered Lands' first, as ever)
        self.assertIsNone(self._font_of(None, None))

    def test_a_damaged_one_gives_way(self):
        chunk = _font()
        chunk[0x308] = 200
        self.assertEqual(self._font_of(chunk, _font(3)).height, 3)


def _picture(record: bytes) -> int:
    return -struct.unpack_from("<h", record)[0]


class GivenTests(unittest.TestCase):
    def test_every_item_the_loader_gives_is_handed_a_picture(self):
        given = {_picture(w.record) for weapons in ravfirstweapon.PLUS_ONE.values() for w in weapons if w.new}
        given |= {_picture(rec) for rows in ravlog.RAV_PLAIN_NEW.values() for _, rec in rows}
        given.add(_picture(defaultparty.RAV_BLADE))
        self.assertEqual(given, {ravgear.picture_object(k) for k in ravgear.HANDED})

    @unittest.skipUnless(WOTR, "DSUN_WOTR (Wake of the Ravager's folder) not set")
    def test_the_copy_made_without_shattered_lands_has_them(self):
        with tempfile.TemporaryDirectory() as d:
            dest = os.path.join(d, ravager.OBJECTS_COPY)
            done = ravager.write_objects(WOTR, dest)
            with open(dest, "rb") as f:
                chunks = gff.read_gff(f.read())
            self.assertIn("given_items", done)
            original = gff.read_gff((Path(WOTR) / "OBJEX.GFF").read_bytes())
            additions = ravgear.given_from_files(original, WOTR)
            for obj in (600, 604):
                for kind in ("OJFF", "RDFF", "BMP "):
                    self.assertNotIn((kind, obj), additions)
            for key in ravgear.HANDED:
                obj = ravgear.picture_object(key)
                self.assertEqual({k for k in ("OJFF", "BMP ", "RDFF") if (k, obj) in chunks}, {"OJFF", "BMP ", "RDFF"}, key)
            self.assertEqual(shopstock.from_file(dest), {})  # (no seller marked as stocked with nothing)
            ravager.write_objects(WOTR, dest, {"new_items"})
            with open(dest, "rb") as f:
                self.assertNotIn(("OJFF", ravgear.picture_object(ravgear.SHADOWSEEKER)), gff.read_gff(f.read()))


if __name__ == "__main__":
    unittest.main()
