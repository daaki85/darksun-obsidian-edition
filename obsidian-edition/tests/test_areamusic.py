"""A map's own music: from its layout to the file each game reads it from."""
import json
import os
import re
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areamusic, areas, areatest, gff, icons, prepcache, ravager
from test_core import build_gff

GAMES = {"sl": os.environ.get("DSUN_SL"), "wotr": os.environ.get("DSUN_WOTR")}
FIGHTS = [(255, 10, hurt, 3, track) for hurt, track in ((1, 4), (1, 7), (2, 2), (2, 9), (3, 1), (3, 5))]
ROWS = FIGHTS + [(255, 10, 1, 1, 11), (1, 10, 1, 1, 18), (255, 10, 1, 1, 20), (56, 3, 1, 2, 29)]


def track_list(rows):
    return bytes([len(rows)]) + b"\xe8\x03" + b"".join(areamusic.ROW.pack(*row) for row in rows)


def record(song, foes=0, own=0):
    """A region's RDAT chunk: the song, what its foes do to it, and bytes of the region's own round them."""
    return bytes([own] * 6 + [foes] * 41 + [song, own])


class Made(unittest.TestCase):
    """On files made up for the test."""
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.addCleanup(areas.LEFT_OUT.clear)

    def wake(self):
        path = self.root / "DJ.DAT"
        path.write_bytes(track_list(ROWS))
        music = self.root / "MUSIC"
        music.mkdir(exist_ok=True)
        for name in ("Track01.ogg", "Track37.ogg", "notes.txt"):
            (music / name).touch()
        return SimpleNamespace(game="wotr", files={"DJ.DAT": path, "MUSIC": music})

    def lands(self):
        resources = {("GSEQ", n): b"" for n in (1, 7, 17, 18, 23)}
        resources.update({("RDAT", 2): record(18, 6, 2), ("RDAT", 17): record(23, 5, 9), ("RDAT", 41): record(1, 3, 4)})
        return SimpleNamespace(game="sl", resources=resources, files={"RGN02.GFF", "RGN29.GFF"},
                               filename=lambda n: f"RGN{n:02X}.GFF")

    def test_nothing_chosen_changes_nothing(self):
        for stock in (self.wake(), self.lands()):
            self.assertEqual(areamusic.settings(stock, {"game": stock.game, "area": 17}), (None, None))
            self.assertEqual(areamusic.files(stock, self.root, {17: (None, None, 2)}), [])

    def test_wrong_choices_are_said(self):
        wake, lands = self.wake(), self.lands()
        for stock, more, words in ((lands, {"music": 2}, "no song 2"), (lands, {"music": "1"}, "no song"),
                                   (lands, {"music": True}, "no song"), (lands, {"fight music": 1}, "own song"),
                                   (wake, {"music": 99}, "no track 99"), (wake, {"fight music": 0}, "no track 0"),
                                   (wake, {"area": 57, "music": 11}, "area 56's")):
            with self.subTest(more), self.assertRaisesRegex(ValueError, words):
                areamusic.settings(stock, {"game": stock.game, "area": 17, **more})
        (self.root / "DJ.DAT").write_bytes(b"\x09")
        with self.assertRaisesRegex(ValueError, "another DJ.DAT"):
            areamusic.settings(wake, {"game": "wotr", "area": 53, "music": 11})

    def test_a_song_comes_with_its_fights(self):
        stock = self.lands()
        made = areamusic.record(stock, 17, 18)
        self.assertEqual((len(made), made[47], set(made[6:47]), set(made[:6]) | {made[48]}), (49, 18, {6}, {9}))
        self.assertEqual(areamusic.record(stock, 2, 18), stock.resources["RDAT", 2])
        nobodys = areamusic.record(stock, 17, 7)
        self.assertEqual((nobodys[47], nobodys[:47] + nobodys[48:]), (7, record(0, 5, 9)[:47] + b"\x09"))

    def test_songs_file(self):
        stock = self.lands()
        before = {("RDAT", 17): record(23, 5, 9), ("RDAT", 18): record(22), ("TEXT", 1): b"words"}
        copy = self.root / icons.RESOURCE_FILE
        copy.write_bytes(build_gff(before))
        prepcache.note(str(copy), "key", 1)
        (path, data), = areamusic.files(stock, self.root, {17: (1, None, 2)})
        self.assertEqual(path, copy)
        after = gff.read_gff(data)
        self.assertEqual(after.pop(("RDAT", 17))[47], 1)
        del before["RDAT", 17]
        self.assertEqual(after, before)
        self.assertFalse(prepcache.kept(str(copy), "key")[0])  # (the next start makes it anew)
        copy.unlink()
        self.assertEqual(areamusic.files(stock, self.root, {17: (1, None, 2)}), [])
        self.assertIn("music", areas.LEFT_OUT[0])

    def test_an_area_past_the_games_own_takes_the_copied_maps_record(self):
        stock = self.lands()
        copy = self.root / icons.RESOURCE_FILE
        copy.write_bytes(build_gff({("RDAT", 2): stock.resources["RDAT", 2]}))
        (_, data), = areamusic.files(stock, self.root, {46: (None, None, 2), 47: (1, None, 2), 17: (None, None, 2)})
        made = gff.read_gff(data)
        self.assertEqual(set(made), {("RDAT", 2), ("RDAT", 46), ("RDAT", 47)})
        self.assertEqual(made["RDAT", 46], stock.resources["RDAT", 2])
        self.assertEqual(made["RDAT", 47][47], 1)
        self.assertEqual(areamusic.files(stock, self.root, {46: (None, None, 99)}), [])  # (nor has the map it came from)
        self.assertEqual(areamusic.usual(stock, {"source": 2, "area": 46}, "music"),
                         areamusic.usual(stock, {"source": 2, "area": 2}, "music"))

    def test_track_list(self):
        stock = self.wake()
        self.assertEqual(areamusic.songs(stock), [1, 2, 4, 5, 7, 9, 11, 18, 20, 29, 36])
        (path, data), = areamusic.files(stock, self.root / "dos", {53: (None, 4, 50), 1: (36, None, 1), 64: (None, None, 50)})
        self.assertEqual(path.name, "DJ.DAT")
        fights = [row for n, row in enumerate(FIGHTS) if n % 2 == 0]
        self.assertEqual(data, track_list([
            row for pair in zip(fights, ((53, 10, hurt, 3, 4) for hurt in (1, 2, 3))) for row in pair] +
            [row for row in ROWS[6:] if row[0] != 1] + [(1, 10, 1, 1, 36)]))
        (_, only), = areamusic.files(stock, self.root, {53: (11, None, 50)})
        self.assertEqual(only, track_list([*ROWS, (53, 10, 1, 1, 11)]))
        for maps in (2, 19):
            made = areamusic.track_list(stock, {50 + n: (11, 4) for n in range(maps)})
            found = list(areamusic.ROW.iter_unpack(made[3:]))
            self.assertEqual(made[0], len(found))
            self.assertLess(made[0], 128)
            for hurt in (1, 2, 3):
                these = [row for row in found if row[2:4] == (hurt, 3)]
                self.assertLessEqual(len(these), 38)
                self.assertEqual(these[0], FIGHTS[2 * hurt - 2])
                self.assertEqual(len({row[0] for row in these}), maps + 1)

    def test_a_full_track_list(self):
        """Codex's review of PR 1407: 24 maps with both tracks made 131 rows, past the 127 the game has room for."""
        stock = self.wake()
        maps = sorted({50, 51} | areas.FREE["wotr"])
        full = {area: (30, 21) for area in maps}
        for count in (len(maps), 60):
            areas.LEFT_OUT.clear()
            made = areamusic.track_list(stock, full if count == len(maps) else {n: (30, 21) for n in range(1, count + 1)})
            found = list(areamusic.ROW.iter_unpack(made[3:]))
            self.assertEqual(made[0], len(found))
            self.assertLessEqual(made[0], 127)
            for hurt in (1, 2, 3):
                self.assertLessEqual(sum(row[2:4] == (hurt, 3) for row in found), 38)
        quiet = [int(row.split()[1][:-2]) for row in areas.LEFT_OUT]
        self.assertEqual(quiet, sorted(quiet, reverse=True))  # (the highest numbers do without)
        self.assertEqual(areas.LEFT_OUT[0], "area 60's fight music (the game's list of tracks is full)")
        self.assertEqual({row[0] for row in found if row[3] == 1} & set(range(1, 61)), set(range(1, 61)))  # (all keep their own to walk to)
        areas.LEFT_OUT.clear()

    def test_in_words(self):
        wake, lands = self.wake(), self.lands()
        self.assertEqual([areamusic.label(wake, n) for n in (4, 2, 11, 18, 20)], [
            "Track 4: fights", "Track 2: fights, the party hurt", "Track 11: most maps", "Track 18: Forest",
            "Track 20: on none of the maps"])
        rows = areamusic.choices(lands, {"source": 2, "area": 17}, "music")
        self.assertEqual(rows[:3], [(None, "The game's choice (song 23: on none of the maps)"),
                                    (18, "Song 18: Silt Sea north (as the copied map)"), (1, "Song 1: Slave pens")])
        self.assertEqual([n for n, _ in areamusic.choices(wake, {"source": 50, "area": 64}, "fight music")][:4], [None, 1, 2, 4])
        self.assertEqual(areamusic.usual(wake, {"area": 1}, "music"), "The game's choice (track 18: Forest)")


class Installed(unittest.TestCase):
    """On the players' real files."""
    COPIES = {"sl": {n: n for n in ("GPLDATA.GFF", "RESOURCE.GFF", "SEGOBJEX.GFF")},
              "wotr": {"GPLDATA.GFF": ravager.SCRIPT_COPY, "RESOURCE.GFF": ravager.RESOURCE_COPY,
                       "OBJEX.GFF": ravager.OBJECTS_COPY}}

    def install(self, game, layout):
        """What a start leaves in the Loader's folder, {file: bytes}."""
        if not GAMES[game]:
            self.skipTest(f"needs {game}")
        for name, copy in self.COPIES[game].items():
            shutil.copy(Path(GAMES[game], name), self.dos / copy)
        for old in (self.root / game).glob("*"):
            old.unlink()
        if layout:
            (self.root / game / "shore.json").write_text(json.dumps({"version": 1, "game": game, **layout}))
        with patch.object(areas, "LAYOUTS", self.root), patch.object(areatest, "CURRENT", None):
            self.assertIsNone(areas.install(GAMES[game], self.dos, game))
        self.assertEqual(areas.LEFT_OUT, [])
        return {path.name: path.read_bytes() for path in self.dos.iterdir() if path.name != prepcache.CACHE_FILE}

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.dos = self.root / "dos"
        for folder in ("dos", "sl", "wotr"):
            (self.root / folder).mkdir()

    def differing(self, game, layout, **music):
        plain, tuned = self.install(game, layout), self.install(game, {**layout, **music})
        again = self.install(game, layout)
        self.assertEqual(again, plain)
        return {name for name in tuned if tuned[name] != plain.get(name)}, tuned

    def test_shattered_lands(self):
        layout = {"source": 2, "area": 17, "name": "Shore", "arrivals": [[91, 28]]}
        changed, files = self.differing("sl", layout, music=18)
        self.assertEqual(changed, {"RESOURCE.GFF"})
        old, new = (gff.read_gff(data) for data in (Path(GAMES["sl"], "RESOURCE.GFF").read_bytes(), files["RESOURCE.GFF"]))
        self.assertEqual({key for key in old if old[key] != new[key]}, {("RDAT", 17)})
        self.assertEqual(new["RDAT", 17][6:48], old["RDAT", 2][6:48])

    def test_our_maps_fights_have_their_music(self):
        """The game ignores a step the song lacks: seven maps of the Isles stayed calm in a fight."""
        if not GAMES["sl"]:
            self.skipTest("needs sl")
        stock = areas.Stock(GAMES["sl"], "sl")
        layouts = [json.loads(path.read_text(encoding="utf-8")) for path in sorted((areas.LAYOUTS / "sl").glob("*.json"))]
        self.assertEqual(len(layouts), 19)
        for layout in layouts:
            with self.subTest(layout["name"]):
                made = areamusic.record(stock, layout["area"], areamusic.settings(stock, layout)[0], layout["source"])
                score = stock.resources["GSEQ", made[areamusic.SONG]]
                steps = {step[0] for step in re.findall(rb"[\xb0-\xbf]\x78(.)", score, re.DOTALL)}
                if steps:  # (Teaquetzl's song has none: nobody fights there)
                    self.assertIn(made[areamusic.SONG - 1], steps)

    def test_wake(self):
        layout = {"source": 50, "area": 64, "name": "Shore", "arrivals": [[41, 35]]}
        changed, files = self.differing("wotr", layout, **{"music": 30, "fight music": 21})
        self.assertEqual(changed, {"DJ.DAT"})
        self.assertNotIn("DJ.DAT", self.install("wotr", None))
        old = Path(GAMES["wotr"], "DJ.DAT").read_bytes()
        self.assertEqual(files["DJ.DAT"][:3], bytes([old[0] + 1]) + old[1:3])


class Page(unittest.TestCase):
    """The chooser on This map."""
    def combos(self, page):
        found, todo = [], [page.body]
        while todo:
            widget = todo.pop(0)
            todo.extend(widget.winfo_children())
            if widget.winfo_class() == "TCombobox" and str(widget["values"]).count("The game's choice"):
                found.append(widget)
        return found

    def test_chosen_and_taken_back(self):
        import tkinter as tk
        from dsloader import areaeditpages, areaeditstory, editor
        for game, source, area, count, key, words in (("sl", 2, 17, 1, "music", "Song 1: Slave pens"),
                                                      ("wotr", 50, 64, 2, "fight music", "Track 4: fights")):
            with self.subTest(game):
                if not GAMES[game]:
                    self.skipTest(f"needs {game}")
                try:
                    root = tk.Tk()
                except tk.TclError as error:
                    self.skipTest(f"No Tk display: {error}")
                self.addCleanup(lambda root=root: root.children and root.destroy())
                window = editor.Editor(root)
                window.start(areas.Stock(GAMES[game], game), {"version": 1, "game": game, "source": source, "area": area,
                                                              "name": "Test"}, None)
                page = areaeditstory.StoryDialog(window, (ValueError,))
                show = lambda: page.switch(lambda: areaeditpages.map_page(page))
                show()
                boxes = self.combos(page)
                self.assertEqual(len(boxes), count)
                self.assertEqual(boxes[0].current(), 0)
                show()
                self.assertFalse(set(page.data) & set(areamusic.KEYS))
                self.combos(page)[-1].set(words)
                show()
                self.assertEqual({k: page.data.get(k) for k in areamusic.KEYS if k in page.data}, {key: int(words.split(":")[0][-1])})
                self.assertEqual(self.combos(page)[-1].get(), words)
                self.combos(page)[-1].current(0)
                show()
                self.assertFalse(set(page.data) & set(areamusic.KEYS))
                root.destroy()


class Chosen(unittest.TestCase):
    """The sequel's own code picks a track from the list (DSUN.EXE 1D54Ch)."""
    LOAD, HEAP, BACK, STACK = 0x100, 0x9800, 0x9F00, 0xF000  # (its stack is in its data segment)
    PLAY, STOP, BUSY = (0x3A32, 0x11), (0x3A32, 0x185), (0x3ABF, 0x1E5)  # (the CD's: as if it is always free)
    STATE, ROWS_AT, COUNT = 0x8BC, 0x424E, 0x4252

    def setUp(self):
        try:
            import unicorn
        except ImportError:
            self.skipTest("needs unicorn")
        if not GAMES["wotr"]:
            self.skipTest("needs Wake of the Ravager")
        from unicorn import x86_const as x86
        self.x86, data = x86, Path(GAMES["wotr"], "DSUN.EXE").read_bytes()
        relocations, header, table = (struct.unpack_from("<H", data, at)[0] for at in (6, 8, 0x18))
        pages, = struct.unpack_from("<H", data, 4)
        image = bytearray(data[header * 16:pages * 512])
        for off, seg in struct.iter_unpack("<HH", data[table:table + 4 * relocations]):
            word, = struct.unpack_from("<H", image, seg * 16 + off)
            struct.pack_into("<H", image, seg * 16 + off, word + self.LOAD)
        self.cpu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_16)
        self.cpu.mem_map(0, 0x100000)
        self.cpu.mem_write(self.LOAD * 16, bytes(image[:0x8F000]))
        self.ds = self.LOAD + ravager.DGROUP
        self.played = []
        for place in (self.PLAY, self.STOP, self.BUSY):
            at = (self.LOAD + place[0]) * 16 + place[1]
            self.cpu.mem_write(at, b"\x31\xc0\xcb")  # (xor ax,ax / retf)
            if place == self.PLAY:
                self.cpu.hook_add(unicorn.UC_HOOK_CODE, lambda cpu, *_: self.played.append(self.argument()), begin=at, end=at)

    def argument(self):
        stack = self.cpu.reg_read(self.x86.UC_X86_REG_SP)
        return struct.unpack("<H", self.cpu.mem_read(self.ds * 16 + stack + 4, 2))[0]

    def play(self, tracks, state, area, hurt):
        def words(seg, off, *values):
            self.cpu.mem_write(seg * 16 + off, struct.pack(f"<{len(values)}H", *values))
        self.cpu.mem_write(self.HEAP * 16, tracks[3:])
        self.cpu.mem_write(self.ds * 16 + self.COUNT, tracks[:3])
        words(self.ds, self.ROWS_AT, 0, self.HEAP)
        words(self.ds, self.STATE - 2, 0, state, 0)  # (nothing to wait for, the state, the last state)
        words(self.ds, self.STACK, 0, self.BACK, area, hurt)
        self.played.clear()
        for name, value in (("CS", self.LOAD + 0x1834), ("DS", self.ds), ("SS", self.ds), ("SP", self.STACK)):
            self.cpu.reg_write(getattr(self.x86, "UC_X86_REG_" + name), value)
        self.cpu.emu_start((self.LOAD + 0x1834) * 16 + 0xC, self.BACK * 16, count=100000)
        self.assertEqual(self.cpu.reg_read(self.x86.UC_X86_REG_CS), self.BACK)
        return self.played[:]

    def test_the_game_plays_it(self):
        stock = areas.Stock(GAMES["wotr"], "wotr")
        own = stock.files["DJ.DAT"].read_bytes()
        made = areamusic.track_list(stock, {64: (30, 21), 1: (31, None)})
        for hurt in (1, 5, 10):
            for _ in range(8):
                self.assertEqual(self.play(made, 1, 64, hurt), [30])
                self.assertEqual(self.play(made, 3, 64, hurt), [21])
                self.assertEqual(self.play(made, 1, 1, hurt), [31])
                self.assertEqual(self.play(own, 1, 1, hurt), [18])
        two = areamusic.track_list(stock, {64: (30, 21), 53: (31, 22)})
        for step, hurt in ((1, 1), (2, 5), (3, 10)):
            self.assertEqual((self.play(two, 3, 64, hurt), self.play(two, 3, 53, hurt)), ([21], [22]))
            for kind in (areamusic.WALK, areamusic.FIGHT):
                tracks = {row[-1] for row in areamusic.drawn(areamusic.rows(stock), kind, step)}
                for listed in (own, made):  # (one map with its own changes nothing elsewhere)
                    heard = {track for _ in range(80) for track in self.play(listed, kind, 50, hurt)}
                    self.assertEqual(heard, tracks)
        for area in (56, 64):
            self.assertEqual(self.play(made, 2, area, 1), [])  # (after a fight: nothing, whatever kind 2's rows say)


if __name__ == "__main__":
    unittest.main()
