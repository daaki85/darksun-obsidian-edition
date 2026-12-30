"""The freeze report (dsloader/freeze.py), from a made-up memory."""

import os
import struct
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import freeze, game  # noqa: E402

TSR_SEG, HDR_AT, TICKS_AT = 0xC000, 0x40, 0x900  # DSCLOG's segment, its header's and TICKS's offsets
TAIL_SEG = 0xCF00  # (its tail's: TICKS')
DS = 0x4356 + 0x1A2


def memory(notes, seq=None):
    """1 MB + 64 KB with DSCLOG's header at C000:0040 and NOTES (CS, IP pairs) in TICKS, the last
    the newest, SEQ taken in all."""
    mem = bytearray(game.CONVENTIONAL_AND_UPPER)
    hdr = TSR_SEG * 16 + HDR_AT
    struct.pack_into("<H", mem, hdr + freeze.TSR_HDR_OFF, HDR_AT)
    seq = len(notes) if seq is None else seq
    struct.pack_into("<HH", mem, hdr + freeze.TSR_TICK_OFF, TICKS_AT, seq)
    struct.pack_into("<H", mem, hdr + freeze.TSR_TAIL_SEG, TAIL_SEG)
    for k, (cs, ip) in enumerate(notes):
        slot = (seq - len(notes) + k) % freeze.TICK_SLOTS
        struct.pack_into("<8H", mem, TAIL_SEG * 16 + TICKS_AT + slot * freeze.TICK_SIZE,
                         ip, cs, 0x0246, 0x4000, 0x0F00 + k, 0x0F10, DS, 0xA000)
    return mem, hdr


class FreezeTests(unittest.TestCase):
    def test_ticks_oldest_first(self):
        notes = [(0x2000, 0x100 + k) for k in range(40)]  # more than the slots: the last 32 kept
        mem, hdr = memory(notes[-freeze.TICK_SLOTS:], seq=40)
        found = freeze.ticks(lambda a, n: bytes(mem[a:a + n]), hdr)
        self.assertEqual([(t.cs, t.ip) for t in found], notes[-freeze.TICK_SLOTS:])
        self.assertEqual(found[-1].sp, 0x0F00 + freeze.TICK_SLOTS - 1)

    def test_ticks_after_the_count_wraps(self):
        """The count past 65535 starts again at 0: every slot written, all 32 kept, the newest last."""
        notes = [(0x2000, 0x100 + k) for k in range(freeze.TICK_SLOTS)]
        mem, hdr = memory(notes, seq=3)  # (65536 + 3 taken)
        found = freeze.ticks(lambda a, n: bytes(mem[a:a + n]), hdr)
        self.assertEqual([(t.cs, t.ip) for t in found], notes)

    def test_places(self):
        load = DS - game.DGROUP
        self.assertEqual(freeze.place(TSR_SEG, 0x1234, TSR_SEG, load), "DSCLOG +1234")
        self.assertEqual(freeze.place(0xF000, 0x10, TSR_SEG, load), "the BIOS")
        self.assertEqual(freeze.place(load + 0x33A5, 0x4D9, TSR_SEG, load),
                         "game 33A5:04D9 (DSUN.EXE 39329h, unless an overlay)")

    def test_the_helpers_tail_is_not_the_game(self):
        """Both helpers run code from their tail's segment too: it was called the game's (#1646)."""
        for sig, name in ((None, "DSCLOG"), (freeze.SEQUEL_SIG, "DSCLOG2")):
            mem, hdr = memory([(TAIL_SEG, 0x120)] * 8)
            if sig:
                mem[hdr:hdr + len(sig)] = sig
            text = freeze.report_text(lambda a, n: bytes(mem[a:a + n]), hdr, DS, "now", "test", {}, "", "", None)
            self.assertIn(f"The last 8 notes are all at CF00:0120: {name}'s tail +0120.", text)
            self.assertEqual(text.count(f"{name}'s tail +0120"), 9)
            self.assertNotIn("DSUN.EXE", text)

    def test_stuck_in_one_place(self):
        load = DS - game.DGROUP
        mem, hdr = memory([(load + 0x33A5, 0x4D9)] * 10)
        read = lambda a, n: bytes(mem[a:a + n])
        text = freeze.report_text(read, hdr, DS, "now", "9.9", {"kits": True}, "a\nb", "", {"tick": 0, "main": 0})
        self.assertIn("The last 8 notes are all at 3547:04D9: game 33A5:04D9 (DSUN.EXE 39329h", text)
        self.assertIn("the timer was noted 0 times", text)
        self.assertIn("  kits: True", text)
        self.assertIn("The dice log's last lines:\na\nb", text)
        self.assertIn("The dialogue's last lines:\n(empty)", text)

    def test_spread(self):
        mem, hdr = memory([(0x2000 + k % 3, 0x10) for k in range(9)])
        text = freeze.report_text(lambda a, n: bytes(mem[a:a + n]), hdr, DS, "now", "9.9", {}, "", "", None)
        self.assertIn("The last notes are spread over", text)

    def test_no_helper(self):
        text = freeze.report_text(lambda a, n: bytes(n), None, None, "now", "9.9", {}, "", "", None)
        self.assertIn("DSCLOG wasn't found in memory", text)

    def test_game_data_overwritten(self):
        """The game's DS lost (its data segment overwritten): DSCLOG is found by its signature
        and the game's load segment from its DOS block, so the places still read as the game's."""
        mem, hdr = memory([(0x1A2 + 0x980, 0x70AB)] * 8)
        mem[hdr:hdr + len(freeze.HDR_SIG)] = freeze.HDR_SIG
        mem[0x191 * 16 + 8:0x191 * 16 + 16] = b"DSUNLOG\0"  # (the game's MCB: its PSP at 192h, loaded at 1A2h)
        self.assertEqual(freeze.find_header(bytes(mem)), hdr)
        self.assertEqual(freeze.load_from_block(bytes(mem)), 0x1A2)
        text = freeze.report_text(lambda a, n: bytes(mem[a:a + n]), hdr, None, "now", "9.9", {}, "", "", None)
        self.assertIn("load segment 01A2 (from its memory block", text)
        self.assertIn("game 0980:70AB", text)

    def test_the_sequel(self):
        """Wake of the Ravager's DSCLOG2 (its signature, SEQUEL_SIG): the sequel's DS, its program's header,
        its helper's name, its DOS block (DSUNLOG2) and its header found by its own signature."""
        from dsloader import ravager
        self.assertEqual(freeze.SEQUEL_DGROUP, ravager.DGROUP)
        ds = ravager.DGROUP + 0x1A2
        mem, hdr = memory([(0x1A2 + 0x3A00, 0x2C)] * 8)
        mem[hdr:hdr + 8] = freeze.SEQUEL_SIG
        read = lambda a, n: bytes(mem[a:a + n])
        text = freeze.report_text(read, hdr, ds, "now", "9.9", {}, "", "", None)
        self.assertIn("Wake of the Ravager", text)
        self.assertIn("DSCLOG2's segment C000; the game's load segment 01A2", text)
        self.assertIn("game 3A00:002C (DSUN.EXE 3F22Ch, unless an overlay)", text)
        self.assertIn("DSCLOG2's header", text)
        self.assertEqual(freeze.place(TSR_SEG, 0x10, TSR_SEG, 0x1A2, sequel=True), "DSCLOG2 +0010")
        mem[0x191 * 16 + 8:0x191 * 16 + 16] = b"DSUNLOG2"
        self.assertEqual((freeze.find_header(bytes(mem)), freeze.load_from_block(bytes(mem))), (hdr, 0x1A2))

    def test_header_to_the_overlay_buffer(self):
        """The header in the report reaches the overlay buffer's segments and UMB_NEED (+368 to +373)."""
        mem, hdr = memory([(0x2000, 0x10)])
        struct.pack_into("<3H", mem, hdr + 368, 0xC9AB, 0xCDEF, 0x1234)
        text = freeze.report_text(lambda a, n: bytes(mem[a:a + n]), hdr, None, "now", "9.9", {}, "", "", None)
        self.assertIn(f"DSCLOG's header ({freeze.HEADER_BYTES} bytes):", text)
        row = next(line for line in text.splitlines() if line.startswith("  +360 "))
        self.assertTrue(row.endswith("ab c9 ef cd 34 12"), row)

    def test_zip(self):
        mem, hdr = memory([(0x2000, 0x10)])
        with tempfile.TemporaryDirectory() as folder:
            first = freeze.write_report(folder, 0, "report", bytes(mem))
            second = freeze.write_report(folder, 0, "again", b"")
            self.assertTrue(first.endswith(".zip") and second.endswith("-2.zip"))
            with zipfile.ZipFile(first) as z:
                self.assertEqual(z.read("freeze-report.txt"), b"report")
                self.assertEqual(len(z.read("memory.bin")), game.CONVENTIONAL_AND_UPPER)


    def test_old_reports_pruned(self):
        """crash-logs keeps the newest KEEP_REPORTS freeze reports (about 1 MB each): the older
        ones go as a new one is written; the crash reports' text and anything else stay."""
        with tempfile.TemporaryDirectory() as folder:
            for k in range(freeze.KEEP_REPORTS + 3):  # (each a day older than the next)
                path = os.path.join(folder, f"freeze-2026-01-{k + 1:02d}-120000{'-2' if k == 0 else ''}.zip")
                open(path, "wb").close()
                os.utime(path, (86400 * (k + 1), 86400 * (k + 1)))
            for other in ("crash-2026-01-01-120000.txt", "notes.zip", "freeze-before-upgrade.zip"):
                open(os.path.join(folder, other), "w").close()
            newest = freeze.write_report(folder, 86400 * 400, "report", b"")
            kept = sorted(n for n in os.listdir(folder) if freeze.REPORT_NAME.fullmatch(n))
            self.assertEqual(len(kept), freeze.KEEP_REPORTS)
            self.assertIn(os.path.basename(newest), kept)
            self.assertNotIn("freeze-2026-01-04-120000.zip", kept)  # (the four oldest gone)
            self.assertNotIn("freeze-2026-01-01-120000-2.zip", os.listdir(folder))  # (a numbered one is the Loader's too)
            self.assertIn("freeze-2026-01-05-120000.zip", kept)
            self.assertTrue(os.path.exists(os.path.join(folder, "crash-2026-01-01-120000.txt")))
            self.assertTrue(os.path.exists(os.path.join(folder, "notes.zip")))
            self.assertTrue(os.path.exists(os.path.join(folder, "freeze-before-upgrade.zip")))  # (Codex #703)

def recompiled(mem, clock=1000, entered=5000, ticks=70, passes=3, waited=0, holder=b"", last=(0x0FA14,)):
    """MEM as Dark Sun Recompiled's: its name at F000:FFC0 and its status record below it."""
    mem[freeze.RECOMPILED_MARK_AT:freeze.RECOMPILED_MARK_AT + len(freeze.RECOMPILED_MARK)] = freeze.RECOMPILED_MARK
    at = freeze.RECOMPILED_STATUS
    mem[at:at + 8] = freeze.STATUS_SIG
    struct.pack_into("<7I", mem, at + 8, clock, entered, ticks, passes, 1, 0, waited)
    mem[at + 36:at + 40] = bytes((0, 0, 1, 0))
    mem[at + 40:at + 64] = holder.ljust(24, b"\0")
    struct.pack_into(f"<{freeze.STATUS_LAST}I", mem, at + 64, *([0] * (freeze.STATUS_LAST - len(last)) + list(last)))
    return mem


class RecompiledTests(unittest.TestCase):
    """The report on Dark Sun Recompiled: its status record, not the helper's notes; and the watch
    that writes one by itself."""

    def test_status_read(self):
        mem = recompiled(bytearray(game.CONVENTIONAL_AND_UPPER), waited=2500, holder=b"wide_flip")
        status = freeze.recompiled_status(lambda a, n: bytes(mem[a:a + n]))
        self.assertEqual((status.clock_ms, status.entered, status.window_waited_ms, status.holder, status.int_depth),
                         (1000, 5000, 2500, "wide_flip", 1))
        self.assertEqual(status.last[-1], 0x0FA14)
        self.assertIsNone(freeze.recompiled_status(lambda a, n: bytes(n)))  # (DOSBox: none)

    def test_report(self):
        mem, hdr = memory([(0x2000, 0x10)] * 8)
        recompiled(mem, waited=2500, holder=b"wide_flip", last=(0x2644A, 0x0FA14))
        read = lambda a, n: bytes(mem[a:a + n])
        before = freeze.recompiled_status(read)
        recompiled(mem, clock=1000, entered=5000, waited=3500, holder=b"wide_flip", last=(0x2644A, 0x0FA14))
        text = freeze.report_text(read, hdr, DS, "now", "9.9", {}, "", "", {"tick": 0, "main": 0},
                                  (before, freeze.recompiled_status(read)), "[wide] a map pass ran away")
        self.assertIn("Dark Sun Recompiled", text)
        self.assertIn("Its window has stopped: its clock didn't move", text)
        self.assertIn("The game's code has stopped: no function entered", text)
        self.assertIn("The window has gone 3.5 s without the map (held by wide_flip)", text)
        self.assertIn("fn_0FA14 fn_2644A", text)
        self.assertNotIn("Where the game was as its timer struck", text)  # (the last call's place there)
        self.assertIn("DSCLOG's header", text)
        self.assertIn("its last lines:\n[wide] a map pass ran away", text)

    def test_report_running(self):
        mem, hdr = memory([(0x2000, 0x10)])
        read = lambda a, n: bytes(mem[a:a + n])
        recompiled(mem)
        before = freeze.recompiled_status(read)
        recompiled(mem, clock=2000, entered=900000, ticks=190, passes=40)
        text = freeze.report_text(read, hdr, DS, "now", "9.9", {}, "", "", None, (before, freeze.recompiled_status(read)))
        self.assertIn("Its window still runs (its clock moved 1000 ms)", text)
        self.assertIn("ran: 895,000 functions entered, the timer struck 120 times, 37 wide map passes", text)
        self.assertIn("dsun.log), its last lines:\n(not found)", text)

    def test_the_sequel(self):
        """Wake of the Ravager on Dark Sun Recompiled: both said, DSCLOG2's header kept."""
        mem, hdr = memory([(0x2000, 0x10)] * 8)
        mem[hdr:hdr + 8] = freeze.SEQUEL_SIG
        recompiled(mem)
        read = lambda a, n: bytes(mem[a:a + n])
        text = freeze.report_text(read, hdr, None, "now", "9.9", {}, "", "", None, (None, freeze.recompiled_status(read)))
        self.assertIn("Wake of the Ravager\nDark Sun Recompiled\n", text)
        self.assertIn("DSCLOG2's header", text)
        self.assertNotIn("Its window", text)  # (read once: nothing to compare)

    def test_dosbox_unchanged(self):
        mem, hdr = memory([(0x2000, 0x10)] * 8)
        text = freeze.report_text(lambda a, n: bytes(mem[a:a + n]), hdr, DS, "now", "9.9", {}, "", "", None)
        self.assertNotIn("Recompiled", text)
        self.assertIn("Where the game was as its timer struck", text)

    def test_watch(self):
        mem = recompiled(bytearray(game.CONVENTIONAL_AND_UPPER))
        read = lambda a, n: bytes(mem[a:a + n])
        watch = freeze.Watch()
        self.assertIsNone(watch.look(read, 0.0))
        for t in range(1, 8):  # (both moving)
            recompiled(mem, clock=1000 + t, entered=5000 + t)
            self.assertIsNone(watch.look(read, float(t)))
        told = [watch.look(read, float(t)) for t in range(8, 20)]  # (the window still from 7 s)
        self.assertEqual(sum(1 for w in told if w), 1)  # (once)
        self.assertIn("window has stopped answering", next(w for w in told if w))
        recompiled(mem, clock=5000, entered=6000)
        self.assertIsNone(watch.look(read, 20.0))  # (moving again: looks afresh)
        self.assertFalse(watch.told)

    def test_calendar_is_a_pause_but_the_window_must_still_answer(self):
        mem = recompiled(bytearray(game.CONVENTIONAL_AND_UPPER))
        read = lambda a, n: bytes(mem[a:a + n])
        watch = freeze.Watch()
        for t in range(30):
            recompiled(mem, clock=1000 + t)
            mem[freeze.RECOMPILED_STATUS + 39] = 1
            self.assertIsNone(watch.look(read, float(t)))
        self.assertIn("window has stopped answering", watch.look(read, 39.0))

    def test_watch_code_still(self):
        mem = recompiled(bytearray(game.CONVENTIONAL_AND_UPPER))
        read = lambda a, n: bytes(mem[a:a + n])
        watch = freeze.Watch()
        said = []
        for t in range(0, 20):
            recompiled(mem, clock=1000 + t)  # (the window answers; the game's code is still)
            said.append(watch.look(read, float(t)))
        self.assertEqual([w for w in said if w], ["The game's code has stopped running in Dark Sun Recompiled (15 s)"])

    def test_watch_nothing_on_dosbox(self):
        watch = freeze.Watch()
        self.assertTrue(all(watch.look(lambda a, n: bytes(n), float(t)) is None for t in range(30)))


class BundleTests(unittest.TestCase):
    """The saves, settings and logs a freeze report carries, to play the freeze again."""

    def test_private(self):
        self.assertEqual(freeze.private(r"C:\Users\Milen Ko\Downloads\dsun.exe and D:\Games"),
                         r"C:\Users\<you>\Downloads\dsun.exe and D:\Games")
        self.assertEqual(freeze.private('{"game_dir": "C:\\\\Users\\\\milen\\\\Dark Sun"}'),
                         '{"game_dir": "C:\\\\Users\\\\<you>\\\\Dark Sun"}')
        self.assertEqual(freeze.private("c:/users/x/a /home/pat/b /Users/kim/c C:\\Program Files"),
                         "c:/users/<you>/a /home/<you>/b /Users/<you>/c C:\\Program Files")

    def test_private_name_as_settings_json_writes_it(self):
        """A name with letters outside ASCII as settings.json has it (json.dump's \\uXXXX): all of it
        goes and the file still reads, with the game's folder after the name ("ubeef": no such letter)."""
        import json
        for name in ("J\u00f6rg M\u00fcller", "Ren\u00e9", "\u0141ukasz", "ubeef"):
            text = json.dumps({"game_dir": f"C:\\Users\\{name}\\Dark Sun", "wotr": f"C:/Users/{name}/Ravager",
                               "home": f"/home/{name}/dsun"}, indent=2)
            self.assertEqual(json.loads(freeze.private(text)),
                             {"game_dir": "C:\\Users\\<you>\\Dark Sun", "wotr": "C:/Users/<you>/Ravager",
                              "home": "/home/<you>/dsun"}, name)
        self.assertEqual(freeze.private("C:\\Users\\Pat\\u1234abc\\dsun.log"),  # (plain text: a folder, not a letter)
                         "C:\\Users\\<you>\\u1234abc\\dsun.log")

    def test_private_name_with_an_apostrophe(self):
        """An apostrophe inside the name (O'Brien) is one of its letters: all of the name goes, in plain
        text, in settings.json and in a message that quotes the path. A quote that ends a path at the
        name still ends it, so the words after it stay."""
        import json
        for name in ("O'Brien", "D'Arcy N'Golo", "Ren\u00e9 O'Brien", "O'\u00c9cu"):
            self.assertEqual(freeze.private(f"C:\\Users\\{name}\\Downloads\\dsun.exe and D:\\Games"),
                             "C:\\Users\\<you>\\Downloads\\dsun.exe and D:\\Games", name)
            self.assertEqual(freeze.private(f"saved /home/{name}/dsun/a.sav"), "saved /home/<you>/dsun/a.sav", name)
            text = json.dumps({"game_dir": f"C:\\Users\\{name}\\Dark Sun", "wotr": f"C:/Users/{name}/Ravager",
                               "home": f"/home/{name}/dsun"}, indent=2)
            self.assertEqual(json.loads(freeze.private(text)),
                             {"game_dir": "C:\\Users\\<you>\\Dark Sun", "wotr": "C:/Users/<you>/Ravager",
                              "home": "/home/<you>/dsun"}, name)
            self.assertEqual(freeze.private("No such file: " + repr(f"C:\\Users\\{name}\\x")),
                             'No such file: "C:\\\\Users\\\\<you>\\\\x"', name)
        # A space, a dot or nothing may follow the apostrophe (D' Angelo; Codex's review of #790): it is
        # still the name's, in settings.json with either slash, in plain text and in a message's double quotes.
        for name in ("D' Angelo", "O' Neil Jr.", "Jo'", "'t Hooft"):
            text = json.dumps({"game_dir": f"C:\\Users\\{name}\\Games", "wotr": f"C:/Users/{name}/Games",
                               "mac": f"/Users/{name}/dsun", "last": f"C:/Users/{name}"}, indent=2)
            self.assertEqual(json.loads(freeze.private(text)),
                             {"game_dir": "C:\\Users\\<you>\\Games", "wotr": "C:/Users/<you>/Games",
                              "mac": "/Users/<you>/dsun", "last": "C:/Users/<you>"}, name)
            self.assertEqual(freeze.private(f"started C:\\Users\\{name}\\Games\\dsun.exe"),
                             "started C:\\Users\\<you>\\Games\\dsun.exe", name)
            self.assertEqual(freeze.private("No such file: " + repr(f"C:\\Users\\{name}\\x")),
                             'No such file: "C:\\\\Users\\\\<you>\\\\x"', name)
        # (a path written in apostrophes keeps a name like O'Brien whole too)
        self.assertEqual(freeze.private("'C:\\Users\\O'Brien\\x' is locked"), "'C:\\Users\\<you>\\x' is locked")
        # (controls: a path that ends at the name inside quotes loses the name alone)
        self.assertEqual(freeze.private("'C:\\Users\\Pat' is not a folder, see D:\\Games"),
                         "'C:\\Users\\<you>' is not a folder, see D:\\Games")
        self.assertEqual(freeze.private("['/home/pat', '/home/pat/x'] and \"C:/Users/pat\" too"),
                         "['/home/<you>', '/home/<you>/x'] and \"C:/Users/<you>\" too")

    def test_private_name_with_an_apostrophe_in_a_path_in_apostrophes(self):
        """A path written in apostrophes that goes on after the name ('C:/Users/D' Angelo/Games/save', as
        a log can have it; Codex's second review of #790): the apostrophe before the space was taken for
        the path's end and the rest of the name stayed. It is the name's when a folder follows it and the
        path closes later in the line."""
        for name in ("D' Angelo", "O' Neil Jr.", "Jo'", "'t Hooft", "O'Brien", "Pat"):
            for path in (f"C:/Users/{name}/Games/save", f"C:\\Users\\{name}\\Games\\save", f"c:\\users\\{name}/x",
                         f"/home/{name}/dsun/a.sav", f"/Users/{name}/x"):
                gone = path.replace(name, "<you>")
                self.assertEqual(freeze.private(f"opened '{path}'"), f"opened '{gone}'", (name, path))
                self.assertEqual(freeze.private(f"opened '{path}' and 'D:/Games/x' too\nnext line's own"),
                                 f"opened '{gone}' and 'D:/Games/x' too\nnext line's own", (name, path))
        # (controls: a path that ends at the name still ends there, whatever the line goes on to say)
        for line, want in (
                ("can't copy 'C:\\Users\\Pat' to D:\\backup\\x: it isn't there",
                 "can't copy 'C:\\Users\\<you>' to D:\\backup\\x: it isn't there"),
                ("'/home/pat' and /mnt/x aren't the same", "'/home/<you>' and /mnt/x aren't the same"),
                ("rename 'C:\\Users\\Pat' -> 'D:\\x'", "rename 'C:\\Users\\<you>' -> 'D:\\x'"),
                ("'C:/Users/Pat' is not 'C:/Users/Pat/x'", "'C:/Users/<you>' is not 'C:/Users/<you>/x'"),
                ("'/Users/kim' has no dsun/saves folder", "'/Users/<you>' has no dsun/saves folder"),
                ("'C:\\Users\\Pat'\n'D:\\Games\\x'", "'C:\\Users\\<you>'\n'D:\\Games\\x'")):
            self.assertEqual(freeze.private(line), want)

    def test_private_takes_the_players_own_home_out_by_its_name(self):
        """The player's own home folder is known on the machine that writes the report, so its name goes
        whole with no rule about where a name ends: 'C:/Users/D' Angelo', a path in apostrophes that ends at
        such a name, kept " Angelo" (what no rule on the text can tell from 'C:/Users/Pat' said 'x'), and a
        home that is not under Users or /home was not touched at all."""
        import json

        def private(home, text):
            with mock.patch.object(freeze.os.path, "expanduser", lambda path: home):
                return freeze.private(text)
        home = "C:\\Users\\D' Angelo"
        for text, want in (("'C:/Users/D' Angelo'", "'C:/Users/<you>'"),
                           ("'c:\\users\\d' angelo' is not a folder, see 'D:\\Games'",
                            "'c:\\users\\<you>' is not a folder, see 'D:\\Games'"),
                           ("['C:\\\\Users\\\\D\\' Angelo', 'D:\\\\x']", "['C:\\\\Users\\\\<you>', 'D:\\\\x']"),
                           ("opened 'C:/Users/D' Angelo/Games/save'", "opened 'C:/Users/<you>/Games/save'"),
                           # (another's folder that begins as the player's is not the player's: the rules take it)
                           ("C:\\Users\\D' Angelou\\x", "C:\\Users\\<you>\\x")):
            self.assertEqual(private(home, text), want, text)
        home = "D:\\Profiles\\J\u00f6rg O'Neil"  # (no Users folder: only the name tells)
        self.assertEqual(private(home, f"started {home}\\Games\\dsun.exe, then d:/profiles/j\u00f6rg o'neil/x"),
                         "started D:\\Profiles\\<you>\\Games\\dsun.exe, then d:/profiles/<you>/x")
        text = json.dumps({"game_dir": home + "\\Dark Sun", "last": home}, indent=2)  # (\\ doubled, \u00f6 for the letter)
        self.assertEqual(json.loads(private(home, text)),
                         {"game_dir": "D:\\Profiles\\<you>\\Dark Sun", "last": "D:\\Profiles\\<you>"})
        self.assertEqual(private(home, f"{home}son\\x and {home}"), f"{home}son\\x and D:\\Profiles\\<you>")
        home = "/srv/players/Jo'"
        self.assertEqual(private(home, f"saved '{home}/dsun/a.sav', not '{home}' or /srv/players/Jo'e/x"),
                         "saved '/srv/players/<you>/dsun/a.sav', not '/srv/players/<you>' or /srv/players/Jo'e/x")
        self.assertEqual(private("C:\\Users\\Jo", "C:\\Users\\Jo'Anne\\x and 'C:\\Users\\Jo'Anne\\x' and C:\\Users\\Jo"),
                         "C:\\Users\\<you>\\x and 'C:\\Users\\<you>\\x' and C:\\Users\\<you>")
        for home in ("/root", "/", "C:\\", "~", "", "relative/folder"):  # (no name in it, or no folder of the machine's)
            text = "/root/x and C:\\x and relative/folder/y and /home/pat/z"
            self.assertEqual(private(home, text), "/root/x and C:\\x and relative/folder/y and /home/<you>/z", home)

    def test_private_takes_the_players_own_home_out_as_settings_json_writes_it(self):
        """settings.json writes a double quote in a folder's name as \\" and a control character as \\t or
        \\u0007 (Linux and macOS allow both in a name; Codex's review of #792): the player's own home folder,
        known by its name, goes from the attached settings whatever its letters are. A home outside /home
        and /Users stayed whole there (/srv/players/Jo"Lee), and one under them kept what follows the quote
        and lost the backslash before it, so the attached settings.json no longer read as JSON."""
        import json

        def private(home, text):
            with mock.patch.object(freeze.os.path, "expanduser", lambda path: home):
                return freeze.private(text)
        for home in ('/srv/players/Jo"Lee', '/home/Jo"Lee', '/Users/"Jo"', '/srv/"teams"/Jo', '/srv/players/tab\there',
                     '/srv/players/bell\x07', '/srv/players/Zo\u00eb "Zed" O\'Neil', '/srv/players/back\\slash"q'):
            gone = home[:home.rindex("/")] + "/<you>"
            want = {"game_dir": gone + "/Games", "last": gone, "other": "/srv/games/x"}
            for ascii_only in (True, False):  # (\u00eb or the letter itself)
                text = json.dumps({"game_dir": home + "/Games", "last": home, "other": "/srv/games/x"},
                                  indent=2, ensure_ascii=ascii_only)
                self.assertEqual(json.loads(private(home, text)), want, (home, ascii_only))
            if "\t" not in home:  # (plain text, as a log has it: a name with a tab in it would end a line's word)
                self.assertEqual(private(home, f"started {home}/Games/dsun and {home}"),
                                 f"started {gone}/Games/dsun and {gone}", home)
        # the route a report takes: the settings file as the Loader wrote it, through bundle_files
        home = '/srv/players/Jo"Lee'
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "settings.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"game_dir": home + "/Games", "wotr_dir": home + "/Games/Ravager"}, f, indent=2)
            with mock.patch.object(freeze.os.path, "expanduser", lambda path: home):
                files, _ = freeze.bundle_files(None, False, True, [path])
        self.assertEqual(json.loads(dict(files)["logs/settings.json"].decode("utf-8")),
                         {"game_dir": "/srv/players/<you>/Games", "wotr_dir": "/srv/players/<you>/Games/Ravager"})
        # (controls: another's folder that only begins as the player's stays, here and in plain text)
        text = json.dumps({"a": home + "son/x", "b": "/srv/players/Jo/x"})
        self.assertEqual(private(home, text), text)
        self.assertEqual(private(home, f"{home}son/x"), f"{home}son/x")

    def game(self, root):
        """A game folder with GOG's cloud_saves: seven saves an hour apart (SAVQ02 the newest), the
        running files in cloud_saves, a stale DARKRUN in the folder beneath it."""
        cloud = os.path.join(root, "cloud_saves")
        os.makedirs(cloud)
        names = ["SAVE01.SAV", "SAVE02.SAV", "SAVB03.SAV", "SAVC10.SAV", "SAVD05.SAV", "SAVQ01.SAV", "SAVQ02.SAV"]
        for k, name in enumerate(names):
            path = os.path.join(cloud, name)
            with open(path, "wb") as f:
                f.write(name.encode())
            os.utime(path, (3600 * (k + 1), 3600 * (k + 1)))
        for name in ("DARKRUN.GFF", "CHARSAVE.GFF"):
            with open(os.path.join(cloud, name), "wb") as f:
                f.write(b"new " + name.encode())
        with open(os.path.join(root, "DARKRUN.GFF"), "wb") as f:
            f.write(b"old")
        with open(os.path.join(root, "notes.txt"), "w") as f:
            f.write("not a save")
        return names

    def test_saves_and_logs(self):
        with tempfile.TemporaryDirectory() as root:
            names = self.game(root)
            log = os.path.join(root, "dsun.log")
            with open(log, "wb") as f:  # (bytes: Windows' text mode would write \r\n)
                f.write(b"x" * 10 + b"\nstarted C:\\Users\\pat\\dsun.exe\n")
            with mock.patch.object(freeze, "LOG_BYTES", 40):
                files, lines = freeze.bundle_files(root, False, True, [log, os.path.join(root, "gone.log")])
            got = dict(files)
            self.assertEqual(got["saves/DARKRUN.GFF"], b"new DARKRUN.GFF")  # (the one the game sees)
            self.assertNotIn("saves/DARKSAVE.GFF", got)
            self.assertEqual([n for n, _ in files if n.endswith(".SAV")],
                             ["saves/" + n for n in reversed(names[-freeze.SAVES_KEPT:])])  # newest first
            self.assertEqual(got["logs/dsun.log"], b"started C:\\Users\\<you>\\dsun.exe\n")
            self.assertIn("  logs/dsun.log (its end)", lines)
            self.assertTrue(any(line.startswith("  saves/SAVQ02.SAV, written ") for line in lines))
            files, _ = freeze.bundle_files(root, False, False)  # (no overlay: the folder's own)
            self.assertEqual(dict(files)["saves/DARKRUN.GFF"], b"old")

    def test_a_whole_line_at_the_cut_is_kept(self):
        """A log's last LOG_BYTES start with a whole line when the cut falls just after a line's end:
        that line was thrown away as if it were the end of a longer one (Codex's review of #790). A cut
        inside a line still starts at the next one, and a cut between \\r and \\n loses nothing more."""
        with tempfile.TemporaryDirectory() as root:
            log = os.path.join(root, "dsun.log")
            for text, kept, listed in ((b"old\none\ntwo\n", b"one\ntwo\n", "  logs/dsun.log (its end)"),
                                       (b"old!one\ntwo\n", b"two\n", "  logs/dsun.log (its end)"),
                                       (b"old\r\none\ntw\n", b"one\ntw\n", "  logs/dsun.log (its end)"),
                                       (b"old\r\none\ntwo\n", b"one\ntwo\n", "  logs/dsun.log (its end)"),
                                       (b"one\ntwo\n", b"one\ntwo\n", "  logs/dsun.log"),
                                       (b"a line longer than the cut", b" the cut", "  logs/dsun.log (its end)")):
                with open(log, "wb") as f:
                    f.write(text)
                with mock.patch.object(freeze, "LOG_BYTES", 8):
                    files, lines = freeze.bundle_files(None, False, True, [log])
                self.assertEqual(dict(files)["logs/dsun.log"], kept, text)
                self.assertEqual(lines[-1], listed, text)

    def test_a_save_that_cannot_be_read_is_named(self):
        """A save that is there but can't be read (another program holds it, as Windows lets one) was
        left out of the zip without a word: the report's list names it."""
        with tempfile.TemporaryDirectory() as root:
            self.game(root)
            read = freeze._read

            def held(path, limit=None):
                return None if os.path.basename(path) == "DARKRUN.GFF" else read(path, limit)
            with mock.patch.object(freeze, "_read", held):
                files, lines = freeze.bundle_files(root, False, True)
            self.assertNotIn("saves/DARKRUN.GFF", dict(files))
            self.assertIn("  (saves/DARKRUN.GFF is there but could not be read, so it is not in this zip.)", lines)
            self.assertEqual(dict(files)["saves/CHARSAVE.GFF"], b"new CHARSAVE.GFF")  # (the rest as before)
            self.assertFalse(any("wasn't found" in line for line in lines))

    def test_a_log_written_to_meanwhile_is_whole(self):
        """The game's program writes its log on while the report is made: one shorter than LOG_BYTES is
        there from its first line (the program's version), and not called its end."""
        with tempfile.TemporaryDirectory() as root:
            log = os.path.join(root, "dsun.log")
            with open(log, "wb") as f:
                f.write(b"Dark Sun Recompiled 0.2.3\nframe 1\n")
            size = os.path.getsize

            def grown(path):  # (the program's next line, written once the Loader has read the file)
                with open(path, "ab") as f:
                    f.write(b"frame 2\n")
                return size(path)
            with mock.patch("os.path.getsize", grown):
                files, lines = freeze.bundle_files(None, False, True, [log])
            self.assertEqual(dict(files)["logs/dsun.log"], b"Dark Sun Recompiled 0.2.3\nframe 1\n")
            self.assertEqual(lines[-1], "  logs/dsun.log")

    def test_no_folder(self):
        files, lines = freeze.bundle_files(None, False, True)
        self.assertEqual((files, lines), ([], ["  (The game's folder isn't known, so no saves are in it.)"]))

    def test_in_the_report(self):
        """freeze_report puts the bundle in its zip and lists it; the sequel told from the helper."""
        mem, hdr = memory([(0x2000, 0x10)] * 8)
        mem[hdr:hdr + 8] = freeze.SEQUEL_SIG
        asked = []
        def bundle(sequel):
            asked.append(sequel)
            return [("saves/DARKRUN.GFF", b"run")], ["  saves/DARKRUN.GFF, written now"]
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(freeze, "WATCH_SECONDS", 0):
            path = freeze.freeze_report(lambda a, n: bytes(mem[a:a + n]), hdr, None, "9.9",
                                        {"dir": "C:\\Users\\pat\\x"}, "", "", folder, bundle=bundle)
            with zipfile.ZipFile(path) as z:
                text = z.read("freeze-report.txt").decode()
                self.assertEqual(z.read("saves/DARKRUN.GFF"), b"run")
        self.assertEqual(asked, [True])
        self.assertIn("This zip also has the files you need to play up to the freeze again", text)
        self.assertIn("  saves/DARKRUN.GFF, written now", text)
        self.assertIn("C:\\\\Users\\\\<you>\\\\x", text)  # (the repr of the switch's path)

    def test_loader_bundle_folder(self):
        """The folder the Loader started; the sequel's found from the Options tab's when the helper
        says the game isn't the one started from that folder."""
        from dsloader import launch, ravager
        with tempfile.TemporaryDirectory() as root:
            sl, wotr = os.path.join(root, "sl"), os.path.join(root, "wotr")
            seen = []
            def bundle(game_dir, is_wotr, overlay, logs):
                seen.append((game_dir, is_wotr))
                return [], []
            with mock.patch.object(launch, "STARTED_DIR", sl), mock.patch.object(launch, "STARTED", None), \
                    mock.patch.object(ravager, "is_wotr_dir", lambda d, *_: d == wotr), \
                    mock.patch.object(ravager, "find_dir", lambda chosen, given=None: wotr), \
                    mock.patch.object(launch, "saves_overlay", lambda settings=None: True), \
                    mock.patch.object(freeze, "bundle_files", bundle):
                freeze.loader_bundle({"game_dir": sl}, False, False)
                freeze.loader_bundle({"game_dir": sl}, None, False)
                freeze.loader_bundle({"game_dir": sl}, True, False)
            with mock.patch.object(launch, "STARTED_DIR", None), mock.patch.object(freeze, "bundle_files", bundle), \
                    mock.patch.object(launch, "saves_overlay", lambda settings=None: True):
                freeze.loader_bundle({"game_dir": sl}, None, False)
        self.assertEqual(seen, [(sl, False), (sl, False), (wotr, True), (sl, False)])

    def test_a_recompiled_game_the_loader_did_not_start(self):
        """Dark Sun Recompiled that a Loader opened later is attached to (launch.STARTED None): the
        report's text said its dsun.log was "(not found)" while the zip carried it, each finding the
        program its own way. Both take the program the Loader would start, so the text gives that
        log's last lines. A log older than the start the report is told is still not shown as this
        run's: the text says when the one in the zip was written. Either game."""
        import json
        import time
        from dsloader import gamereports, launch, ravager
        for sequel in (False, True):
            mem, hdr = memory([(0x2000, 0x10)] * 8)
            mem[hdr:hdr + 8] = freeze.SEQUEL_SIG if sequel else freeze.HDR_SIG
            recompiled(mem)
            with tempfile.TemporaryDirectory() as root:
                program = os.path.join(root, "recompiled", launch.RECOMPILED_EXE)
                os.makedirs(os.path.dirname(program))
                with open(program, "wb") as f:
                    f.write(b"\x7fELF" + bytes(60))  # (a program of the computer's own: launch.native_program)
                log = os.path.join(os.path.dirname(program), gamereports.RECOMPILED_LOG)
                with open(log, "wb") as f:
                    f.write(b"[main] Dark Sun Recompiled, started\n[port] 3C8\n[wide] a map pass ran away\n")
                settings = os.path.join(root, "settings.json")
                started = int(time.time()) - 600

                def report(by_loader=False):
                    """The report written (BY_LOADER: of a game this Loader started, the settings naming no
                    program); its text's words on dsun.log, the rest of the text and the zip's files."""
                    with open(settings, "w") as f:
                        json.dump({} if by_loader else {"recompiled": program}, f)
                    with mock.patch.object(gamereports, "CRASH_DIR", os.path.join(root, "crash-logs")), \
                            mock.patch.multiple(launch, STARTED=program if by_loader else None, STARTED_DIR=None,
                                             SETTINGS=settings, HERE=root, DBX_LOG=os.path.join(root, "dosbox-x.log"),
                                             GAME_LOCK=os.path.join(root, "game.lock")), \
                            mock.patch.object(ravager, "find_dir", lambda chosen, given=None: None), \
                            mock.patch.object(freeze, "WATCH_SECONDS", 0):
                        path = freeze.loader_report(lambda a, n: bytes(mem[a:a + n]), None, "", "", started)
                    with zipfile.ZipFile(path) as z:
                        text = z.read("freeze-report.txt").decode()
                        files = {name: z.read(name) for name in z.namelist()}
                    at = text.index("Dark Sun Recompiled's log (dsun.log), its last lines:\n")
                    listed = text.index("This zip also has")
                    return text[at:listed].split("\n", 1)[1].rstrip("\n"), text[:at] + text[listed:], files
                for by_loader in (True, False):  # (a game the Loader started, as before; then one it attached to)
                    said, rest, files = report(by_loader)
                    self.assertIn("Wake of the Ravager\nDark Sun Recompiled\n" if sequel else "\nDark Sun Recompiled\n", rest)
                    self.assertEqual(said, "[main] Dark Sun Recompiled, started\n[wide] a map pass ran away",
                                     (sequel, by_loader))
                    self.assertIn(b"[wide] a map pass ran away\n", files["logs/dsun.log"])  # (the same log)
                    self.assertIn("\n  logs/dsun.log\n", rest)
                # (a run before this one's: its log in the zip as it is, its lines not given as this run's)
                os.utime(log, (started - 3600, started - 3600))
                written = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(started - 3600))
                for by_loader in (True, False):
                    said, rest, files = report(by_loader)
                    self.assertEqual(said, f"(last written {written}: taken for an older run's, not shown)",
                                     (sequel, by_loader))
                    self.assertIn(b"[wide] a map pass ran away\n", files["logs/dsun.log"])
                    self.assertIn("\n  logs/dsun.log\n", rest)
                # (no log beside the program: not found, and none in the zip)
                os.remove(log)
                said, rest, files = report()
                self.assertEqual(said, "(not found)")
                self.assertNotIn("logs/dsun.log", files)
                self.assertNotIn("logs/dsun.log", rest)
                # (no program the Loader would start: the same, whatever log lies there)
                with open(log, "wb") as f:
                    f.write(b"[wide] another program's\n")
                with mock.patch.object(launch, "recompiled_program", lambda settings=None: None):
                    said, rest, files = report()
                self.assertEqual(said, "(not found)")
                self.assertNotIn("logs/dsun.log", files)

    def test_a_log_with_no_line_to_show_is_not_called_missing(self):
        """Dark Sun Recompiled's dsun.log of this run with no line the text shows (empty, or its end all
        the [port], [sb] and [resume] lines the text leaves out, as a full log's can be at a freeze): the
        text said "(not found)" while the zip carried the log. It says why nothing is shown and where the
        log is; one that is there but can't be read is said so, and is not in the zip. Either game."""
        import time
        from dsloader import gamereports, launch, ravager
        noise = b"[port] 3C8\n[sb] dsp 14\n(more lines like the last 3)\n[resume] 1\n"
        nothing = ("(nothing to show: it is empty, or its end holds only lines left out here ([resume], [port], "
                   "[sb] and their repeats); the zip has it as logs/dsun.log)")
        for sequel in (False, True):
            mem, hdr = memory([(0x2000, 0x10)] * 8)
            mem[hdr:hdr + 8] = freeze.SEQUEL_SIG if sequel else freeze.HDR_SIG
            recompiled(mem)
            with tempfile.TemporaryDirectory() as root:
                program = os.path.join(root, "recompiled", launch.RECOMPILED_EXE)
                os.makedirs(os.path.dirname(program))
                log = os.path.join(os.path.dirname(program), gamereports.RECOMPILED_LOG)
                started = int(time.time()) - 600

                def report():
                    """The report of a game this Loader started: its text's words on dsun.log, the rest of
                    the text and the zip's files."""
                    with mock.patch.object(gamereports, "CRASH_DIR", os.path.join(root, "crash-logs")), \
                            mock.patch.multiple(launch, STARTED=program, STARTED_DIR=None, HERE=root,
                                             SETTINGS=os.path.join(root, "settings.json"),
                                             DBX_LOG=os.path.join(root, "dosbox-x.log"),
                                             GAME_LOCK=os.path.join(root, "game.lock")), \
                            mock.patch.object(ravager, "find_dir", lambda chosen, given=None: None), \
                            mock.patch.object(freeze, "WATCH_SECONDS", 0):
                        path = freeze.loader_report(lambda a, n: bytes(mem[a:a + n]), None, "", "", started)
                    with zipfile.ZipFile(path) as z:
                        text = z.read("freeze-report.txt").decode()
                        files = {name: z.read(name) for name in z.namelist()}
                    at = text.index("Dark Sun Recompiled's log (dsun.log), its last lines:\n")
                    listed = text.index("This zip also has")
                    return text[at:listed].split("\n", 1)[1].rstrip("\n"), text[:at] + text[listed:], files
                for data in (noise, b""):
                    with open(log, "wb") as f:
                        f.write(data)
                    said, rest, files = report()
                    self.assertEqual(said, nothing, (sequel, data))
                    self.assertEqual(files["logs/dsun.log"], data)
                    self.assertIn("\n  logs/dsun.log\n", rest)
                # (an older run's, all such lines: its age said, as for any older log)
                with open(log, "wb") as f:
                    f.write(noise)
                os.utime(log, (started - 3600, started - 3600))
                said, rest, files = report()
                self.assertTrue(said.startswith("(last written ") and said.endswith("an older run's, not shown)"), said)
                self.assertEqual(files["logs/dsun.log"], noise)
                # (there, but not a file that opens: a folder of that name, on any system)
                os.remove(log)
                os.mkdir(log)
                written = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(log)))
                said, rest, files = report()
                self.assertEqual(said, f"(there, last written {written}, but it could not be read: not in the zip either)")
                self.assertNotIn("logs/dsun.log", files)
                self.assertNotIn("logs/dsun.log", rest)


if __name__ == "__main__":
    unittest.main()
