"""The sequel's talk portraits at Shattered Lands' size (ravportraits): a made-up 72 by 72 face cut to a 48 by 46
frame round a 32 by 32 face, the empty frame's two pictures, the talk window 58 high with its text at x 58,
the patches' bytes; with DSUN_WOTR the player's files: every face made smaller, the patches matching the
game's DSUN.EXE, and the Loader's copies holding them (none with the control's SKIP)."""

import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import art, gff, icons, ravager, ravportraits as rp, wotrart  # noqa: E402

WOTR = os.environ.get("DSUN_WOTR")
SL = os.environ.get("DSUN_SL")


def sequel_face(face_colour=50, border=200):
    """A sequel PORT's rows: 72 by 72, the frame BORDER (its corners 0), the face 56 by 58 at (8, 7)."""
    rows = [[border] * 72 for _ in range(72)]
    rows[0][0] = rows[0][71] = rows[71][0] = rows[71][71] = 0
    for y in range(7, 65):
        for x in range(8, 64):
            rows[y][x] = face_colour + (x + y) % 3
    return rows


def size(chunk, index=0):
    offset, = struct.unpack_from("<I", chunk, 6 + 4 * index)
    return struct.unpack_from("<HH", chunk, offset)


class ShapeTests(unittest.TestCase):
    def test_the_frame_is_cut_down_round_a_clear_middle(self):
        rows = rp.frame(sequel_face())
        self.assertEqual((len(rows[0]), len(rows)), (rp.WIDTH, rp.HEIGHT))
        self.assertEqual((rp.WIDTH, rp.HEIGHT), (48, 46))
        self.assertEqual(rows[0][0], 0)  # (the corners kept)
        self.assertEqual(rows[rp.HEIGHT - 1][rp.WIDTH - 1], 0)
        self.assertEqual(rows[rp.TOP][rp.LEFT], 0)  # (the face's place clear)
        self.assertEqual(rows[rp.TOP][rp.LEFT - 1], 200)
        self.assertEqual(rows[rp.TOP + rp.FACE][rp.LEFT], 200)

    def test_a_face_made_smaller_keeps_its_own_colours(self):
        palette = [(i, i, i) for i in range(256)]
        chunk = art.plnr_frames([sequel_face()])
        out = wotrart.decode_plnr(rp.portrait(chunk, rp.frame(sequel_face()), palette))
        self.assertEqual((len(out[0]), len(out)), (48, 46))
        face = {p for r in out[rp.TOP:rp.TOP + rp.FACE] for p in r[rp.LEFT:rp.LEFT + rp.FACE]}
        self.assertTrue(face <= {50, 51, 52})
        self.assertEqual(out[1][1], 200)

    def test_without_a_palette_the_middle_pixel(self):
        rows = sequel_face()
        small = rp.smaller(rows, 8, 8, 56, None)
        self.assertEqual((len(small), len(small[0])), (32, 32))

    def test_every_face_made_smaller_once(self):
        chunks = {("PORT", n): art.plnr_frames([sequel_face(40 + n)]) for n in (1, 2, 3)}
        out = rp.script_chunks(chunks)
        self.assertEqual(set(out), set(chunks))
        self.assertTrue(all(size(c) == (48, 46) for c in out.values()))
        self.assertEqual(rp.script_chunks(out), {})  # (already small: left)

    def test_late_decode_error_falls_back_for_already_decoded_faces(self):
        chunks = {("PORT", n): art.plnr_frames([sequel_face(40 + n)]) for n in (1, 2)}
        painting = [[99] * 32 for _ in range(32)]
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "faces.zip"
            with ZipFile(bundle, "w") as archive:
                for n in (1, 2):
                    archive.writestr(str(n), icons.encode(painting))
            with patch.object(rp, "ARCHIVE", bundle):
                stock = {key: rp.portrait(chunk) for key, chunk in chunks.items()}
                self.assertNotEqual(rp.script_chunks(chunks)["PORT", 1], stock["PORT", 1])
                with patch.object(icons, "decode", side_effect=[painting, IndexError("incomplete row")]):
                    self.assertEqual(rp.script_chunks(chunks), stock)

    def test_without_the_bundle_every_face_made_smaller(self):
        chunks = {("PORT", n): art.plnr_frames([sequel_face(40 + n)]) for n in (1, 2)}
        for broken in (os.devnull + ".missing.zip", __file__):  # (no zip; not a zip)
            with self.subTest(archive=broken), patch.object(rp, "ARCHIVE", broken):
                out = rp.script_chunks(chunks)
                self.assertEqual(set(out), set(chunks))
        with tempfile.TemporaryDirectory() as tmp:  # (a readable zip, a face's picture cut short)
            torn = os.path.join(tmp, "faces.zip")
            with ZipFile(torn, "w") as archive:
                archive.writestr("1", icons.encode([[5] * 32] * 32)[:19])  # (IndexError in the decoder)
            with patch.object(rp, "ARCHIVE", Path(torn)):
                self.assertEqual(rp.script_chunks(chunks), {k: rp.portrait(v) for k, v in chunks.items()})

    def test_import_puts_an_indexed_png_in_the_bundle(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("PIL not installed")
        face = [[(x * 7 + y) % 256 for x in range(32)] for y in range(32)]
        with tempfile.TemporaryDirectory() as tmp:
            image = Image.new("P", (32, 32))
            image.putpalette([c for i in range(256) for c in (i, 255 - i, i // 2)])
            image.putdata([p for row in face for p in row])
            image.save(os.path.join(tmp, "12.png"))
            bundle = os.path.join(tmp, "faces.zip")
            ZipFile(bundle, "w").close()
            with patch.object(rp, "ARCHIVE", Path(bundle)):
                self.assertEqual(rp.import_faces(tmp), 1)
                self.assertEqual(rp.painted_faces(), {12: face})

    def test_painted_faces_and_shrink_share_their_own_stock_frames(self):
        paintings = rp.painted_faces()
        self.assertTrue(paintings)
        for number, face in paintings.items():
            with self.subTest(port=number):
                self.assertEqual(len(face), 32)
                self.assertTrue(all(len(row) == 32 for row in face))
                self.assertFalse(any(1 <= pixel <= 95 for row in face for pixel in row))
        painted = next(iter(paintings))
        plain = max(paintings) + 1
        rows = {painted: sequel_face(border=202), plain: sequel_face(border=203)}
        out = rp.script_chunks({("PORT", i): art.plnr_frames([r]) for i, r in rows.items()})
        for number, expected in [(painted, paintings[painted]), (plain, rp.smaller(rows[plain], 8, 8, 56, None))]:
            result = rp._rows(out["PORT", number])
            self.assertEqual(result[1], rp.frame(rows[number])[1])
            self.assertEqual([r[8:40] for r in result[7:39]], expected)


class WindowTests(unittest.TestCase):
    def window(self, height=72, x=75):
        head = bytearray(rp.ITEM_AT)
        struct.pack_into("<H", head, rp.WIND_HEIGHT, height)
        struct.pack_into("<H", head, rp.WIND_COUNT, 2)
        items = bytes(4) + b"BUTN" + struct.pack("<IHH", 12300, 0, 0) + bytes(rp.ITEM_SIZE - 16)
        items += bytes(4) + b"EBOX" + struct.pack("<IHH", rp.TEXT_BOX, x, 6) + bytes(rp.ITEM_SIZE - 16)
        return bytes(head) + items

    def test_the_talk_window_as_shattered_lands(self):
        out = rp.talk_window(self.window())
        self.assertEqual(struct.unpack_from("<H", out, rp.WIND_HEIGHT)[0], 58)
        self.assertEqual(struct.unpack_from("<IHH", out, rp.ITEM_AT + rp.ITEM_SIZE + 8), (rp.TEXT_BOX, 58, 6))
        self.assertEqual(struct.unpack_from("<IHH", out, rp.ITEM_AT + 8), (12300, 0, 0))

    def shop(self, sell=(277, 159), more=(235, 159)):
        head = bytearray(rp.ITEM_AT)
        struct.pack_into("<H", head, rp.WIND_COUNT, 3)
        items = b""
        for tag, n, (x, y) in ((b"BUTN", 13304, sell), (b"BUTN", 13303, more), (b"APFM", 11242, (245, 80))):
            items += bytes(4) + tag + struct.pack("<IHH", n, x, y) + bytes(rp.ITEM_SIZE - 16)
        return bytes(head) + items

    def test_the_shop_buttons_as_shattered_lands(self):
        out = rp.shop_window(self.shop())
        at = rp.ITEM_AT + 8
        self.assertEqual(struct.unpack_from("<IHH", out, at), (13304, 255, 59))  # (SELL under the face)
        self.assertEqual(struct.unpack_from("<IHH", out, at + rp.ITEM_SIZE), (13303, 255, 159))  # (MORE alone)
        self.assertEqual(struct.unpack_from("<IHH", out, at + 2 * rp.ITEM_SIZE), (11242, 245, 80))  # (the list kept)
        self.assertIsNone(rp.shop_window(out))  # (already moved: left)
        self.assertIsNone(rp.shop_window(self.shop(sell=(1, 2))))

    def test_the_empty_frame_round_the_emblem(self):
        resource = {rp.EMPTY_FRAME: art.plnr_frames([sequel_face(), sequel_face(90)])}
        sun = [[7] * rp.FACE for _ in range(rp.FACE)]
        empty = rp.empty_frame(resource, {("PORT", 1): art.plnr_frames([sequel_face()])}, None, sun)
        washed = rp._frame_rows(empty, 1)
        self.assertEqual({p for r in washed[rp.TOP:rp.TOP + rp.FACE] for p in r[rp.LEFT:rp.LEFT + rp.FACE]}, {7})
        self.assertEqual(washed[1][1], 200)

    def resource(self):
        """A RESOURCE.GFF's chunks as the GOG release has them: the empty frame's two pictures, the talk window
        72 high, the shop's window."""
        clear = sequel_face()
        for y in range(7, 65):
            clear[y][8:64] = [0] * 56
        washed = sequel_face(90)
        return {rp.EMPTY_FRAME: art.plnr_frames([clear, washed]), ("WIND", rp.TALK_WINDOW): self.window(),
                rp.PALETTE: bytes(768), ("WIND", rp.SHOP_WINDOW): self.shop()}

    def test_the_empty_frame_has_both_pictures(self):
        resource = self.resource()
        out = rp.resource_chunks(resource, {("PORT", 1): art.plnr_frames([sequel_face()])})
        empty = out[rp.EMPTY_FRAME]
        self.assertEqual(struct.unpack_from("<H", empty, 4)[0], 2)
        self.assertEqual((size(empty, 0), size(empty, 1)), ((48, 46), (48, 46)))
        self.assertEqual(out[("WIND", rp.SHOP_WINDOW)], rp.shop_window(self.shop()))
        self.assertEqual(rp.resource_chunks(resource, None), {})
        self.assertEqual(rp.resource_chunks({**resource, ("WIND", rp.TALK_WINDOW): self.window(58)},
                                            {("PORT", 1): art.plnr_frames([sequel_face()])}), {})

    def test_no_small_faces_no_small_window(self):
        """The reverse of PrepareTests' gate: scripts whose faces can't all be made Shattered Lands' size (one of
        them no 72 by 72 picture, so script_chunks makes none) give no small window and empty frame either, and
        ravager.prepare then leaves the program's patches out with them: not the sequel's 72 by 72 faces drawn at
        (8, 6) in a window 58 high, 22 columns over its text (from x 58) and 20 rows out of its bottom."""
        big = art.plnr_frames([sequel_face()])
        made = rp.resource_chunks(self.resource(), {("PORT", 1): big, ("PORT", 2): big})
        self.assertEqual(set(made), {rp.EMPTY_FRAME, ("WIND", rp.TALK_WINDOW), ("WIND", rp.SHOP_WINDOW)})
        for what, other in (("already small", art.plnr_frames([[[5] * 32 for _ in range(32)]])),
                            ("no picture", b"torn")):
            with self.subTest(what):
                scripts = {("PORT", 1): big, ("PORT", 2): other}
                self.assertEqual(rp.script_chunks(scripts), {})
                self.assertEqual(rp.resource_chunks(self.resource(), scripts), {})


class PatchTests(unittest.TestCase):
    def test_the_patches(self):
        names = {p.name for p in ravager.PATCHES}
        self.assertTrue(rp.PATCH_NAMES <= names)
        for p in rp.PATCHES:
            self.assertEqual(len(p.original), len(p.replacement), p.name)
        at = next(p for p in rp.PATCHES if p.name == "small_portraits_at")
        self.assertEqual(at.replacement, bytes.fromhex("bf0800c646fe06"))  # (mov di,8 / mov byte [bp-2],6)
        self.assertEqual((rp.SHOP_X, rp.SHOP_Y), (252, 11))  # (Shattered Lands' frame in its shop)
        shop = next(p for p in rp.PATCHES if p.name == "small_portraits_shop")
        self.assertEqual(shop.replacement, bytes.fromhex("bffc00c746fe0b00"))


class PrepareTests(unittest.TestCase):
    def prepared(self, resource_parts, game=None):
        """ravager.prepare with a RESOURCE.GFF copy that holds RESOURCE_PARTS (write_resources' answer): the
        SKIP its program and its scripts are then made with, and the program's bytes when GAME's is patched."""
        skips = {}

        def writer(name, answer=()):
            def write(game_dir, dest, skip=frozenset(), *rest):
                skips[name] = frozenset(skip)
                with open(dest, "wb") as f:
                    f.write(name.encode())
                return list(answer)
            return write
        program = (patch.object(ravager, "write_patched", wraps=ravager.write_patched) if game
                   else patch.object(ravager, "write_patched", writer("program")))
        with tempfile.TemporaryDirectory() as empty, tempfile.TemporaryDirectory() as dos, \
                patch.object(ravager, "write_regions", return_value=[]), patch.object(ravager, "write_pointer"), \
                patch.object(ravager, "write_resources", writer("resources", resource_parts)), \
                program as patched, \
                patch.object(ravager, "write_scripts", writer("scripts")), \
                patch.object(ravager, "write_objects", writer("objects")):
            self.assertIsNone(ravager.prepare(game or empty, dos, {}))
            if game:
                skips["program"] = frozenset(patched.call_args[0][2])
                with open(os.path.join(dos, ravager.PATCHED_EXE), "rb") as f:
                    skips["exe"] = f.read()
        return skips

    def test_no_small_window_no_small_faces(self):
        """A RESOURCE.GFF whose talk window can't be made Shattered Lands' (resource_chunks' none: not the GOG
        release's) leaves all of it out, as SKIP does: the program's patches and the scripts' faces too, not
        small faces drawn at (8, 6) in the sequel's own 72-high window."""
        made = self.prepared(["light_slot"])
        self.assertIn(rp.SKIP, made["program"])
        self.assertIn(rp.SKIP, made["scripts"])
        made = self.prepared(["light_slot", rp.SKIP])  # (the window made: nothing of it left out)
        self.assertNotIn(rp.SKIP, made["program"])
        self.assertNotIn(rp.SKIP, made["scripts"])

    @unittest.skipUnless(WOTR, "DSUN_WOTR not set (the sequel's own files)")
    def test_no_small_window_the_games_own_program_sites(self):
        exe = self.prepared(["light_slot"], WOTR)["exe"]
        for p in rp.PATCHES:
            self.assertEqual(exe[p.offset:p.offset + len(p.original)], p.original, p.name)
        exe = self.prepared(["light_slot", rp.SKIP], WOTR)["exe"]
        for p in rp.PATCHES:
            self.assertEqual(exe[p.offset:p.offset + len(p.original)], p.replacement, p.name)

    @unittest.skipUnless(WOTR, "DSUN_WOTR not set (the sequel's own files)")
    def test_no_small_faces_the_games_own_window_and_program_sites(self):
        """The reverse, on the game's files: with a GPLDATA.GFF one of whose portraits is no 72 by 72 picture (the
        scripts' faces can't be made: they stay the game's), the talk window, the empty frame and the program's
        sites stay the game's too, and the start goes on."""
        find = ravager.find_file
        with open(find(WOTR, ravager.SCRIPT_FILE), "rb") as f:
            scripts = icons.with_chunks(f.read(), {("PORT", 7): art.plnr_frames([[[5] * 32 for _ in range(32)]])})
        with open(find(WOTR, ravager.RESOURCE_FILE), "rb") as f:
            game = gff.read_gff(f.read())

        def write(game_dir, dest, *rest):  # (the objects' copy: not this test's)
            with open(dest, "wb") as f:
                f.write(b"objects")
            return []
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as dos:
            other = os.path.join(tmp, ravager.SCRIPT_FILE)  # (outside the repository, gone with the test)
            with open(other, "wb") as f:
                f.write(scripts)
            with patch.object(ravager, "find_file", side_effect=lambda folder, name, *sure, **how:
                              other if name == ravager.SCRIPT_FILE else find(folder, name, *sure, **how)), \
                    patch.object(ravager, "write_regions", return_value=[]), patch.object(ravager, "write_pointer"), \
                    patch.object(ravager, "write_objects", write):
                self.assertIsNone(ravager.prepare(WOTR, dos, {}))
            with open(os.path.join(dos, ravager.SCRIPT_COPY), "rb") as f:
                faces = {k: v for k, v in gff.read_gff(f.read()).items() if k[0] == "PORT"}
            self.assertEqual(faces, {k: v for k, v in gff.read_gff(scripts).items() if k[0] == "PORT"})
            with open(os.path.join(dos, ravager.RESOURCE_COPY), "rb") as f:
                res = gff.read_gff(f.read())
            for key in (("WIND", rp.TALK_WINDOW), rp.EMPTY_FRAME):
                self.assertEqual(res[key], game[key], key)
            self.assertIsNotNone(rp.shop_window(res[("WIND", rp.SHOP_WINDOW)]))  # (SELL and MORE where the game has them)
            with open(os.path.join(dos, ravager.PATCHED_EXE), "rb") as f:
                exe = f.read()
            for p in rp.PATCHES:
                self.assertEqual(exe[p.offset:p.offset + len(p.original)], p.original, p.name)


@unittest.skipUnless(WOTR, "DSUN_WOTR not set (the sequel's own files)")
class GameFileTests(unittest.TestCase):
    def test_painted_pixels_use_only_the_matching_stock_faces_fixed_entries(self):
        with open(os.path.join(WOTR, "GPLDATA.GFF"), "rb") as f:
            scripts = gff.read_gff(f.read())
        paintings = rp.painted_faces()
        expected = {n for kind, n in scripts if kind == "PORT"} - {165, 178}  # (these two symbols: the shrink)
        self.assertEqual(set(paintings), expected)
        for number, face in paintings.items():
            with self.subTest(port=number):
                stock = rp._rows(scripts["PORT", number])
                allowed = {pixel for row in stock[rp.TOP:-rp.BOTTOM] for pixel in row[rp.LEFT:-rp.RIGHT]
                           if pixel == 0 or pixel >= 96}
                self.assertEqual(len(face), 32)
                self.assertTrue(all(len(row) == 32 for row in face))
                self.assertLessEqual({pixel for row in face for pixel in row}, allowed)

    def test_the_game_files(self):
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            exe = f.read()
        for p in rp.PATCHES:
            self.assertEqual(exe[p.offset:p.offset + len(p.original)], p.original, p.name)
        with tempfile.TemporaryDirectory() as tmp:
            scripts, resources = os.path.join(tmp, ravager.SCRIPT_COPY), os.path.join(tmp, ravager.RESOURCE_COPY)
            self.assertIn(rp.SKIP, ravager.write_scripts(WOTR, scripts))
            self.assertIn(rp.SKIP, ravager.write_resources(WOTR, resources))
            with open(scripts, "rb") as f:
                faces = {k: v for k, v in gff.read_gff(f.read()).items() if k[0] == "PORT"}
            self.assertGreater(len(faces), 100)
            self.assertTrue(all(size(c) == (48, 46) for c in faces.values()))
            with open(resources, "rb") as f:
                res = gff.read_gff(f.read())
            self.assertEqual(struct.unpack_from("<H", res[("WIND", rp.TALK_WINDOW)], rp.WIND_HEIGHT)[0], 58)
            self.assertIsNone(rp.shop_window(res[("WIND", rp.SHOP_WINDOW)]))  # (SELL and MORE already moved)
            if SL:  # (Shattered Lands' emblem in the empty frame)
                ravager.write_resources(WOTR, resources, set(), SL)
                with open(resources, "rb") as f:
                    res = gff.read_gff(f.read())
                with open(os.path.join(WOTR, "RESOURCE.GFF"), "rb") as f:
                    sun = rp.emblem(SL, WOTR, gff.read_gff(f.read()))
                self.assertEqual((len(sun[0]), len(sun)), (32, 32))
                washed = rp._frame_rows(res[rp.EMPTY_FRAME], 1)
                self.assertEqual([r[rp.LEFT:rp.LEFT + rp.FACE] for r in washed[rp.TOP:rp.TOP + rp.FACE]], sun)
            self.assertNotIn(rp.SKIP, ravager.write_scripts(WOTR, scripts, {rp.SKIP}))
            self.assertNotIn(rp.SKIP, ravager.write_resources(WOTR, resources, {rp.SKIP}))


if __name__ == "__main__":
    unittest.main()
