"""The walls' shade in Wake of the Ravager's own areas (dos/wall_shade.inc): the table itself, DSCLOG2 drawing it
as the area editor's picture shows it (an emulated CPU and VGA: needs nasm and unicorn, else skipped), and with
DSUN_WOTR and numpy the table made again from the game's files."""
import os
from pathlib import Path
import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
import unittest.mock

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "obsidian-edition"), str(ROOT / "playtest"), str(Path(__file__).parent)]
from dsloader import gff, icons, regionmap, wallshade  # noqa: E402
from dsloader.areas import COLS, ROWS, SQ  # noqa: E402

try:
    from unicorn import Uc  # noqa: F401
    from test_dsclog_drawing import FAR, GAME_DS, SS, TSR, Scene
except ImportError:
    Uc = None

ASM = ROOT / "obsidian-edition" / "dos" / "dsclog2.asm"
WOTR = os.environ.get("DSUN_WOTR")
SHADED = {0x01, 0x32, 0x37}
SIZE = COLS*SQ, ROWS*SQ
DARK = bytes(max(c-1, 0) for c in range(256))       # a table of darker colours, as WS_BUILD would leave it
GROUND = (40, 41, 58, 79, 229, 251)                 # some that take turns in one area or another, some that don't


def rows(pieces):
    """(row, first x, last x) of every row of every piece."""
    return [(y+n, a+n*da, b+n*db) for y, count, a, b, da, db in pieces for n in range(count)]


class TableTests(unittest.TestCase):
    def test_the_areas(self):
        areas = wallshade.areas()
        self.assertEqual({n for n, (pieces, _) in areas.items() if pieces}, SHADED)
        self.assertEqual(set(areas) - SHADED, set(wallshade.OWN))

    def test_no_ground_is_darkened_twice(self):
        for number in SHADED:
            pieces = wallshade.areas()[number][0]
            self.assertEqual([p[0] for p in pieces], sorted(p[0] for p in pieces), "the topmost first")
            last = -1, -1
            for y, a, b in sorted(rows(pieces)):
                self.assertTrue(0 <= a <= b < SIZE[0] and 0 <= y < SIZE[1], (number, y, a, b))
                self.assertFalse(y == last[0] and a <= last[1], (hex(number), y, a, b))
                last = y, b

    def test_no_tone_moves(self):
        """The game turns colours 1 to 31 round by itself."""
        for number in SHADED:
            for n, pair in wallshade.areas()[number][1].items():
                self.assertTrue(all(32 <= c <= 255 for c in (n, *pair)), (hex(number), n, pair))

    def test_the_text_and_back(self):
        shaded = {n: wallshade.areas()[n] for n in SHADED}
        self.assertEqual(wallshade.walls().keys(), wallshade.areas().keys())
        self.assertEqual(wallshade.table(shaded, wallshade.walls()), wallshade.TABLE.read_text())


def region(number, gmap):
    """An area of one floor tile with GMAP's walls, as the area editor makes one."""
    return {("MAP ", number): bytes([1])*(COLS*ROWS), ("GMAP", number): gmap, ("ETAB", number): b"",
            ("PAL ", number): bytes(v for n in range(256) for v in (n//4, n//4, n//4)),
            ("TILE", 1): icons.encode([[200]*SQ for _ in range(SQ)])}


class EditedTests(unittest.TestCase):
    """A game map changed in place in the area editor keeps its number, but not the shade of walls it no longer has."""
    BARE = bytes(COLS*ROWS)
    WALLED = BARE[:12*COLS+30] + b"\xc0" + BARE[12*COLS+31:]

    def shaded(self, number, gmap):
        files = regionmap.Files(chunks=[region(number, gmap)])
        with_shade, without = (regionmap.render(files, wake_shadows=on) for on in (True, False))
        return {(i % SIZE[0]//SQ, i//SIZE[0]//SQ) for i, (a, b) in
                enumerate(zip(with_shade.convert("L").tobytes(), without.convert("L").tobytes())) if a != b}

    def test_the_editors_picture(self):
        for number in (0x32, 0x34, 53):     # (one with pieces, one with none, and a free number)
            with self.subTest(area=number):
                self.assertEqual(self.shaded(number, self.BARE), set())
                self.assertEqual(self.shaded(number, self.WALLED), {(31, 12), (30, 13), (31, 13)})

    def test_the_games_own_walls_keep_the_table(self):
        walls = {**wallshade.walls(), 0x32: wallshade.marks(self.WALLED)}
        with unittest.mock.patch.object(wallshade, "walls", lambda: walls):
            self.assertGreater(len(self.shaded(0x32, self.WALLED)), 100)

    def test_the_installed_maps(self):
        walls = {**wallshade.walls(), 0x37: wallshade.marks(self.WALLED)}
        with tempfile.TemporaryDirectory() as folder, unittest.mock.patch.object(wallshade, "walls", lambda: walls), \
                unittest.mock.patch.object(gff, "read_gff", lambda data: region(data[0], self.WALLED)):
            for number in (0x32, 0x37):
                (Path(folder)/f"RGN{number:03X}2.GFF").write_bytes(bytes([number]))
            self.assertEqual(wallshade.edited(folder, [0x32, 0x37, 53]), {0x32})    # (only the one with other walls)


@unittest.skipIf(Uc is None, "unicorn not installed")
class HelperTests(unittest.TestCase):
    """WALL_PASS over a floor of GROUND's colours, against the editor's picture of the same place."""
    def setUp(self):
        self.ground = Image.frombytes("L", SIZE, bytes(GROUND[(x//3+y//5) % len(GROUND)]
                                                       for y in range(SIZE[1]) for x in range(SIZE[0])))
        s = self.scene = Scene(str(ASM))
        for name in ("page_setup", "dark_check", "fig_pass", "dust_floor", "squares_pass", "ring_pass"):
            s.put(name, b"\xc3")        # (the page is set below, and the other passes have tests of their own)
        for name, value in (("game_ds", GAME_DS), ("far_seg", FAR), ("v_seg", 0xA000), ("v_y0", 0), ("v_x0", 0),
                            ("v_row", 80), ("wall_shadows", 1)):
            s.word(name, value)
        s.put("dark_ready", b"\x01")
        s.ds(0x0538, struct.pack("<HH", 0, 0x9800))     # (the GMAP: no walls in it)
        s.mu.mem_write(0x98000, bytes(COLS*ROWS))

    def draw(self, number, camera, clip=(0, 0, 319, 199)):
        """The screen after WALL_PASS in area NUMBER, seen from CAMERA."""
        s, (x, y) = self.scene, camera
        s.word("dark_region", number)
        s.put_at_far("FAR_DARK", DARK + bytes(256))
        s.put("ws_build_t.run", b"\xc3")               # (DARK itself: put in above)
        s.call("ws_build", fs=FAR)
        view = self.ground.crop((x, y, x+320, y+200)).tobytes()
        for plane in range(4):
            s.planes[plane][:16000] = view[plane::4]
        for name, value in zip(("clip_x0", "clip_y0", "clip_x1", "clip_y1"), clip):
            s.word(name, value)
        s.put("floor_kind", b"\x00")
        s.mu.mem_write(SS*16 + 0x1000 + 40, struct.pack("<HHH", 3, x, y))
        s.call("wall_pass", ebp=0x1000)
        return s.screen()

    def expected(self, number, camera, clip=(0, 0, 319, 199)):
        x, y = camera
        shaded = self.ground.copy()
        wallshade.draw(shaded, number, DARK)
        view = self.ground.crop((x, y, x+320, y+200))
        a, b, c, d = clip
        view.paste(shaded.crop((x+a, y+b, x+c+1, y+d+1)), (a, b))
        return view.tobytes()

    def test_as_the_editor_shows_it(self):
        for number in sorted(SHADED):
            pieces = wallshade.areas()[number][0]
            for y, _, a, *_ in pieces[::max(1, len(pieces)//6)]:
                camera = min(max(a-151, 0), SIZE[0]-320), min(max(y-93, 0), SIZE[1]-200)    # (odd and even both)
                with self.subTest(area=hex(number), camera=camera):
                    want = self.expected(number, camera)
                    self.assertNotEqual(want, self.ground.crop((*camera, camera[0]+320, camera[1]+200)).tobytes())
                    self.assertEqual(self.draw(number, camera), want)

    def test_only_inside_the_part_drawn_again(self):
        y, _, a, *_ = wallshade.areas()[0x32][0][40]
        camera, clip = (a-160, y-100), (121, 90, 214, 133)
        self.assertEqual(self.draw(0x32, camera, clip), self.expected(0x32, camera, clip))

    def test_none_over_a_floor_with_its_own(self):
        """Not even beside the walls of its walk map."""
        self.scene.mu.mem_write(0x98000, bytes((0xC0, 0))*(COLS*ROWS//2))
        self.assertEqual(self.draw(0x34, (320, 160)), self.ground.crop((320, 160, 640, 360)).tobytes())

    def test_a_made_map_by_its_walk_map(self):
        """An area that isn't the game's own has a square of shade beside each blocked square."""
        self.scene.mu.mem_write(0x98000 + 12*COLS + 30, b"\xc0")
        screen, plain = self.draw(0x60, (320, 160)), self.ground.crop((320, 160, 640, 360)).tobytes()
        changed = {(i % 320//SQ+20, i//320//SQ+10) for i, (a, b) in enumerate(zip(screen, plain)) if a != b}
        self.assertEqual(changed, {(31, 12), (30, 13), (31, 13)})

    def test_a_map_edited_in_place_by_its_walk_map(self):
        """The Loader takes its row out of the table: no shade where the game's own walls were."""
        s, tail = self.scene, self.scene.sym["wall_areas"]
        guest = SimpleNamespace(read=lambda at, n: bytes(s.mu.mem_read(at, n)), allow=lambda spans: None,
                                write=lambda at, data: s.mu.mem_write(at, data))
        s.word("hdr", TSR + s.sym["TAIL_PARAS"], wallshade.TAIL_SEG)
        table = wallshade.Table()
        table.update(SimpleNamespace(edited_walls=set(), guest=guest), TSR*16 + s.sym["hdr"])
        self.assertEqual(s.get("wall_areas", 2, 10), b"\x32\0")
        for _ in range(2):
            table.update(SimpleNamespace(edited_walls={0x32}, guest=guest), TSR*16 + s.sym["hdr"])
        self.assertEqual(s.get("wall_areas", 2, 10), b"\x32\x80")
        self.assertEqual(s.get("wall_areas", 2, 0), b"\x01\0")
        y, _, a, *_ = wallshade.areas()[0x32][0][40]
        camera = (a-160, y-100)
        self.assertEqual(self.draw(0x32, camera), self.ground.crop((*camera, camera[0]+320, camera[1]+200)).tobytes())


@unittest.skipUnless(WOTR, "DSUN_WOTR not set")
class GameFilesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import numpy  # noqa: F401
        except ImportError:
            raise unittest.SkipTest("numpy not installed")
        import importlib.util
        spec = importlib.util.spec_from_file_location("make_wallshade", ROOT / "playtest" / "wallshade.py")
        cls.maker = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.maker)

    def test_the_table_is_what_the_files_give(self):
        self.assertEqual(self.maker.made(WOTR), wallshade.TABLE.read_text())

    def test_painted_shade_is_not_darkened_again(self):
        """Two darknesses side by side showed as seams in Tyr's houses."""
        for number in sorted(SHADED):
            game = self.maker.files(WOTR, number)
            painted, (_, drawn) = self.maker.floor(game, number)[1], self.maker.walls(game, number)
            twice = [(y, a, b) for y, a, b in rows(wallshade.areas()[number][0])
                     if (painted & ~drawn)[y, a:b+1].any()]
            self.assertEqual(twice, [], hex(number))


if __name__ == "__main__":
    unittest.main()
