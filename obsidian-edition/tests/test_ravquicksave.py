"""Quick save, quick load and autosave in Wake of the Ravager (DSCLOG2's QUICK SAVES, quicksave.py on
ravlog.QUICK_LAYOUT): the Loader's side on the sequel's header fields and addresses (every write inside the
ranges a read-only view lets through), DSCLOG2's QS_KEY, SAVE_TICK (the game's save with the Loader's file
and name, its GREQ chunk written as the game's SAVE window writes a slot's, a fight refused, the LOAD
window) and GREQ_LOAD (site 84) run in an emulated CPU (needs nasm and unicorn, else skipped); the named
saves of the sequel's folder; with DSUN_WOTR the sequel's own bytes where the helper calls and patches."""

import os
import shutil
import struct
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import gff, namedsaves, ownsaves, quicksave as q, ravager, ravlog  # noqa: E402
from test_namedsaves import earlier  # noqa: E402
from test_ravsheet import gff_file  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE, UC_HOOK_MEM_READ
    from unicorn import x86_const as r
except ImportError:
    Uc = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASM = os.path.join(HERE, "dos", "dsclog2.asm")
WOTR = os.environ.get("DSUN_WOTR")
LAY = ravlog.QUICK_LAYOUT
HDR, DS, TAIL_SEG, SAVE_OFF = 0x20000, 0x5000, 0x2800, 0x100


class Guest:
    """The game's memory, every write checked against the ranges QuickSave.ranges gives."""

    def __init__(self):
        self.m = bytearray(0x100000)
        self.allowed = None

    def read(self, at, n):
        return bytes(self.m[at:at + n])

    def write(self, at, data):
        if self.allowed is not None:
            assert any(s <= at and at + len(data) <= s + n for s, n in self.allowed), hex(at)
        self.m[at:at + len(data)] = data


class Game:
    def __init__(self):
        self.guest, self.ds = Guest(), DS
        self.area, self.fight, self.clock = 0x32, False, 3600 * 1 + 60 * 5  # (15 Octavus, 09:05: the clock's 0 is 08:00)
        struct.pack_into("<H", self.guest.m, HDR + LAY.tail_seg, TAIL_SEG)
        struct.pack_into("<H", self.guest.m, HDR + LAY.save_off, SAVE_OFF)
        struct.pack_into("<HH", self.guest.m, HDR + LAY.keys, 0xFFFF, 0xFFFF)
        struct.pack_into("<H", self.guest.m, DS * 16 + LAY.screen_is, q.ON_MAP)

    def creature(self, n):
        return bytes((4,)) * 0x31  # (SL's camp byte would read 4 here: the sequel has none)

    def region(self):
        return self.area

    def fight_on(self):
        return self.fight

    def game_time(self):
        return self.clock

    def _word(self, at):
        return struct.unpack_from("<H", self.guest.m, self.ds * 16 + at)[0]

    def hdr(self, field, value=None):
        if value is not None:
            struct.pack_into("<H", self.guest.m, HDR + field, value)
        return struct.unpack_from("<H", self.guest.m, HDR + field)[0]


class LoaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.gd, self.qs, self.now, self.ticks = Game(), q.QuickSave(LAY, wotr=True), 100.0, 0
        self.gd.guest.allowed = self.qs.ranges(self.gd, HDR)
        self.free = mock.patch.multiple(q, disk_free=lambda *a: 500 * 1024 * 1024, TAKE_WATCH=0)
        self.free.start()

    def tearDown(self):
        self.free.stop()
        self.tmp.cleanup()

    def tick(self, seconds=1.0):
        self.now += seconds
        self.ticks += 5
        self.gd.hdr(LAY.main_ticks, self.ticks)
        return self.qs.tick(self.gd, HDR, self.tmp.name, False, self.now)

    def test_saved_preferences(self):
        from pathlib import Path
        from test_sfxvolume import roster
        path = Path(self.tmp.name, "CHARSAVE.GFF")
        path.write_bytes(roster(bytes(9)))
        for offset, data in [(0x143A, b"ab"), (0x26B4, b"cde"), (0x1435, b"fghXi")]:
            at = self.gd.ds * 16 + offset
            self.gd.guest.m[at:at + len(data)] = data
        self.tick()
        self.gd.area = 0x38
        for _ in range(6):
            self.tick()
        Path(self.tmp.name, q.slot_file(6)).write_bytes(save_file("Auto"))
        self.gd.hdr(LAY.req, q.DONE)
        self.tick()
        self.assertEqual(path.read_bytes(), roster(b"abcdefghi"))

    def test_the_layout(self):
        """DSCLOG2's fields past DSCLOG's (whose +1878 to +1889 are other fields in DSCLOG2), MAIN_TICKS at
        DSCLOG's +260; the game's addresses the sequel's."""
        self.assertEqual((LAY.keys, LAY.seq, LAY.req, LAY.save_off, LAY.greq, LAY.main_ticks), (1904, 1908, 1912, 1914, 1916, 260))
        self.assertEqual((LAY.screen_is, LAY.save_path, LAY.camp), (0x0DAB, 0x44F2, None))

    def test_quick_save_with_its_greq(self):
        self.tick()
        self.assertEqual((self.gd.hdr(LAY.keys), self.gd.hdr(LAY.keys + 2)), (q.KEY_SAVE, q.KEY_LOAD))
        self.gd.hdr(LAY.seq, 1)
        self.tick()
        text = self.gd.guest.read(TAIL_SEG * 16 + SAVE_OFF, q.SAVE_FILE + q.SAVE_NAME)
        self.assertEqual(text[:q.SAVE_FILE].split(b"\0")[0], b"SAVQ01.SAV")
        self.assertEqual(text[q.SAVE_FILE:].split(b"\0")[0], b"Quick - 15 Octavus, 09:05")
        self.assertEqual((self.gd.hdr(LAY.req), self.gd.hdr(LAY.greq)), (q.REQ_SAVE, q.GREQ_QUICK + 1))
        limits = struct.pack("<4H", 0, 0, 2048, 1568)
        at = self.gd.ds * 16 + LAY.limits
        self.gd.guest.m[at:at + 8] = limits
        roster = os.path.join(self.tmp.name, "CHARSAVE.GFF")
        for kept, count, told in ((limits + b"\0", 1, False), (limits + b"\0", 0, True), (bytes(9), 1, True), (None, 1, True)):
            with self.subTest(kept=kept, count=count):  # (the count: DSCLOG2 couldn't open the roster)
                slot = self.qs._asked[3]
                with open(roster, "wb") as f:
                    f.write(gff_file({("GREQ", q.GREQ_QUICK + slot): kept} if kept else {("GREQ", 1): limits}))
                self.gd.hdr(LAY.greq_saves, self.gd.hdr(LAY.greq_saves) + count)
                with open(os.path.join(self.tmp.name, q.slot_file(slot)), "wb") as f:
                    f.write(save_file(f"Quick {kept} {count}"))
                self.gd.hdr(LAY.req, q.DONE)
                line, *more = self.tick()
                made = f'Quick save: "Quick - 15 Octavus, 09:05" (the QUICK page, slot {slot})'
                self.assertEqual((line, ["edges" in m for m in more]), (made, [True] * told))
            os.remove(roster)
            self.gd.hdr(LAY.seq, self.gd.hdr(LAY.seq) + 1)
            self.tick()

    def test_quick_load(self):
        with open(os.path.join(self.tmp.name, "SAVQ07.SAV"), "wb") as f:
            f.write(save_file("Quick"))
        self.tick()
        self.gd.hdr(LAY.seq + 2, 1)
        self.tick()
        self.assertEqual(self.gd.hdr(LAY.req), q.REQ_LOAD)
        self.assertEqual(struct.unpack("<H", self.gd.guest.read(TAIL_SEG * 16 + SAVE_OFF, 2))[0], 6)  # (its row)

    def test_autosave_named_by_the_sequels_areas(self):
        self.tick()
        self.gd.area = 0x38
        for _ in range(6):
            self.tick()
        name = self.gd.guest.read(TAIL_SEG * 16 + SAVE_OFF + q.SAVE_FILE, q.SAVE_NAME).split(b"\0")[0]
        self.assertEqual(name, b"Auto 15, 09:05 Mines 1")  # (its narrow rows have no room for the month: the hour tells the saves of a day apart)
        self.assertEqual(self.gd.hdr(LAY.greq), q.GREQ_QUICK + 6)

    def test_autosave_names_fit_the_sequels_rows(self):
        """Every area's autosave name, and the fight's, at most RAV_NAME_MOST letters (its LOAD window cut
        "Auto - 1 Dominary, 00:06 - after a fight" at 29), on every day of the year (the festivals' names
        among them: "Highest Sun")."""
        self.assertEqual(q.auto_name(q.AFTER_FIGHT, 366, LAY.name_most, LAY.name_dots, True), "Auto 15 Octavus, 08:06 fight")
        for clock in [366] + [86400 * d + 86399 for d in range(375)]:
            for region in list(ravlog.REGIONS) + [0x77]:
                name = q.auto_name(LAY.region_name(region), clock, LAY.name_most, LAY.name_dots, True)
                self.assertLessEqual(len(name), ravlog.RAV_NAME_MOST, name)

    def test_no_camp(self):
        """SL's camp byte reads 4 in the sequel's records (Game.creature): the keys stay the Loader's."""
        self.tick()
        self.assertEqual(self.gd.hdr(LAY.keys), q.KEY_SAVE)

    def test_region_names(self):
        self.assertEqual(ravlog.region_name(0x32), "Tyr")
        self.assertEqual(ravlog.region_name(0x77), "Area 77h")
        self.assertEqual(ravlog.region_short(0x38), "Mines 1")
        self.assertEqual(set(ravlog.REGIONS_SHORT), set(ravlog.REGIONS))


def save_file(name, size=ravager.SHEET_SIZE):
    """A sequel's save: STXT 1 its name, SAVE 6 its 17 sheets."""
    chunks = {("STXT", 1): name.encode().ljust(43, b"\0"), ravager.SHEETS_CHUNK: bytes(range(size)) * 17,
              ("SAVE", 5): bytes(0x31 * 4)}
    return gff_file(chunks)


class NamedSavesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.game, self.named = (os.path.join(self.tmp.name, n) for n in ("game", "named"))
        os.makedirs(self.game)
        settled = mock.patch.object(ownsaves, "SETTLED", 0)
        settled.start()
        self.addCleanup(settled.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def test_the_sequels_page(self):
        """Its saves copied under their names (four pages, MORE SAVES: "Page 2 slot NN"); the quick saves'
        page left out; Shattered Lands' tests don't take a sequel's save, nor its a Shattered Lands' one."""
        for name, title in (("SAVE01.SAV", "AFTER AMBUSH"), ("SAVE03.SAV", "AT THE ROOST"), ("SAVB02.SAV", "PAGE TWO"),
                            ("SAVQ01.SAV", "Quick")):
            with open(os.path.join(self.game, name), "wb") as f:
                f.write(save_file(title, ravager.GAME_SHEET_SIZE if name == "SAVE03.SAV" else ravager.SHEET_SIZE))
        made = namedsaves.sync(self.game, self.named, wotr=True)
        self.assertEqual(sorted(made), ["Page 1 slot 01 - AFTER AMBUSH.SAV", "Page 1 slot 03 - AT THE ROOST.SAV",
                                       "Page 2 slot 02 - PAGE TWO.SAV"])
        self.assertEqual(namedsaves.sync(self.game, self.named), [])  # (as Shattered Lands': none)
        self.assertIsNone(namedsaves.save_name(save_file("x")))
        self.assertTrue(namedsaves.is_wotr_save(os.path.join(self.game, "SAVE01.SAV")))

    def test_restore_makes_the_loaders_sheets(self):
        copy = os.path.join(self.tmp.name, "Page 1 slot 03 - OLD.SAV")
        with open(copy, "wb") as f:
            f.write(save_file("OLD", ravager.GAME_SHEET_SIZE))
        with open(os.path.join(self.game, "SAVE04.SAV"), "wb") as f:
            f.write(save_file("THERE"))
        self.assertEqual(namedsaves.restore(copy, self.game, 1, 4, self.named, wotr=True), "OLD")
        chunks = gff.read_gff(open(os.path.join(self.game, "SAVE04.SAV"), "rb").read())
        self.assertEqual(len(chunks[ravager.SHEETS_CHUNK]), 17 * ravager.SHEET_SIZE)
        self.assertEqual(earlier(self.named), {"Page 1 slot 04 - THERE.SAV": save_file("THERE")})
        self.assertEqual(namedsaves.restore(copy, self.game, 4, 10, self.named, wotr=True), "OLD")  # (page 4: SAVD)
        self.assertTrue(os.path.exists(os.path.join(self.game, "SAVD10.SAV")))
        with self.assertRaises(ValueError):
            namedsaves.restore(copy, self.game, 5, 4, self.named, wotr=True)  # (four pages)


class HelperRig(unittest.TestCase):
    """DSCLOG2 in the emulator, the game's DS and routines around it (HelperTests, PageKeyTests)."""
    TSR, GAME_DS, SS = 0x1000, 0x5000, 0x4000
    LOAD = GAME_DS - ravager.DGROUP

    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def setUp(self):
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(self.TSR * 16, self.image)
        mu.mem_write(self.TSR * 16 + 0xFFF0, bytes((0xF4,)))
        self.calls, self.results = [], {"save": 1, "check": 0}
        routines = {"save": (0x46EF, 0x84), "load": (0x4736, 0x20), "open": (0x46E9, 0x52), "close": (0x46E9, 0x57),
                    "check": (0x27ED, 0x64), "delete": (0x27FC, 0x5C5), "write": (0x27FC, 0xE8),
                    "script": (0x072C, 0x0C), "notice": (0x466A, 0x20)}
        mu.mem_write((self.LOAD + 0x1C5F) * 16 + 0x1F3, b"\xcb")  # (the view drawn again: WAY_CLEAR)
        for name, (seg, off) in routines.items():
            at = (self.LOAD + seg) * 16 + off
            mu.mem_write(at, b"\xcb")  # RETF
            mu.hook_add(UC_HOOK_CODE, lambda uc, *_, n=name: self.called(uc, n), begin=at, end=at)
        ds = self.GAME_DS * 16
        mu.mem_write(ds + 0x14D7, struct.pack("<HHHH", 0x10, 0x20, 0x300, 0x400))
        mu.mem_write(ds + 0x4458, bytes((0x58, 0x59)))
        mu.mem_write(ds + 0x144A, struct.pack("<HH", 0x1234, 0x5678))
        mu.mem_write(ds + 0x0DAB, struct.pack("<H", 1))
        mu.mem_write(ds + 0x2088, b"E")

    def called(self, uc, name):
        sp = uc.reg_read(r.UC_X86_REG_SS) * 16 + uc.reg_read(r.UC_X86_REG_SP)
        args = struct.unpack("<8H", uc.mem_read(sp + 4, 16))
        if name == "save":
            text = lambda off, seg: bytes(uc.mem_read(seg * 16 + off, 64)).split(b"\0")[0]
            self.calls.append((name, text(*args[0:2]), text(*args[2:4])))
        elif name == "script":
            self.calls.append((name, *args[:3]))
        elif name == "notice":
            self.calls.append((name, bytes(uc.mem_read(args[1] * 16 + args[0], 64)).split(b"\0")[0]))
        elif name == "check":
            self.calls.append((name, args[0] | args[1] << 16))
        elif name == "delete":
            self.calls.append((name, struct.pack("<HH", *args[0:2]), args[2] | args[3] << 16))
        elif name == "write":
            data = bytes(uc.mem_read(args[1] * 16 + args[0], 10))
            self.calls.append((name, data[:args[2]], struct.pack("<HH", *args[4:6]), args[6] | args[7] << 16))
        else:
            self.calls.append((name,))
        self.during = self.word("save_req")
        self.letters = self.letters_now()
        uc.reg_write(r.UC_X86_REG_AX, self.results.get(name, 0x7777))
        uc.reg_write(r.UC_X86_REG_BX, 0xDEAD)
        uc.reg_write(r.UC_X86_REG_ES, 0xBEEF)

    def letters_now(self):
        ds = self.GAME_DS * 16
        return bytes(self.mu.mem_read(ds + 0x2088, 1) + self.mu.mem_read(ds + 0x20B9, 1))

    def word(self, name, value=None):
        at = self.TSR * 16 + self.sym[name]
        if value is not None:
            self.mu.mem_write(at, struct.pack("<H", value))
        return struct.unpack("<H", self.mu.mem_read(at, 2))[0]

    def go(self, routine, **regs):
        mu = self.mu
        mu.mem_write(self.SS * 16 + 0x7F0, struct.pack("<H", 0xFFF0))
        regs = {**dict(cs=self.TSR, ds=self.GAME_DS, ss=self.SS, esp=0x7F0, eflags=0x2), **regs}
        for name, value in regs.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(self.TSR * 16 + self.sym[routine], self.TSR * 16 + 0xFFF0, count=200000)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_DS)), (0x7F2, regs["ds"]))

    def ask(self, request, greq=0, text=b"SAVQ03.SAV"):
        off = self.sym["save_text"]
        self.mu.mem_write(self.TSR * 16 + off, text.ljust(64, b"\0") + b"Quick - Day 1".ljust(48, b"\0"))
        self.word("save_greq", greq)
        self.word("save_req", request)
        for name, value in (("s_ip", 0x1111), ("s_cs", 0x2222), ("s_fl", 0x0202)):
            self.word(name, value)
        self.go("save_tick")
        self.assertEqual([self.word(n) for n in ("s_ip", "s_cs", "s_fl")], [0x1111, 0x2222, 0x0202])



@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class HelperTests(HelperRig):
    """DSCLOG2's QS_KEY, SAVE_TICK and GREQ_LOAD."""

    def test_header(self):
        """The fields at quicksave's layout (ravlog.QUICK_LAYOUT), past DSCLOG's header and the recent ones."""
        hdr = self.sym["hdr"]
        for name, field in (("qs_keys", LAY.keys), ("qs_seq", LAY.seq), ("save_req", LAY.req), ("save_off", LAY.save_off),
                            ("save_greq", LAY.greq), ("main_ticks", LAY.main_ticks), ("tail_seg", LAY.tail_seg),
                            ("greq_saves", ravlog.QUICK_GREQ_SAVES), ("greq_loads", ravlog.QUICK_GREQ_LOADS)):
            self.assertEqual(self.sym[name] - hdr, field, name)
        self.assertEqual(struct.unpack_from("<HH", self.image, hdr + LAY.keys), (0xFFFF, 0xFFFF))
        tail = self.sym["TAIL_PARAS"] * 16  # (SAVE_TEXT: the tail's, kept with the segment; its offset there)
        self.assertEqual(struct.unpack_from("<H", self.image, hdr + LAY.save_off)[0], self.sym["save_text"] - tail)
        self.assertTrue(tail <= self.sym["save_text"] < self.sym["INSTALL_PARAS"] * 16)
        self.assertLess(self.sym["greq_load"], self.sym["resident_end"])

    def test_save_and_its_greq(self):
        self.ask(q.REQ_SAVE, q.GREQ_QUICK + 3)
        limits = struct.pack("<HHHH", 0x10, 0x20, 0x300, 0x400) + bytes((0x59,))
        self.assertEqual(self.calls, [("save", b"SAVQ03.SAV", b"Quick - Day 1"), ("open",), ("check", 0x56781234),
                                      ("delete", b"GREQ", 103), ("write", limits, b"GREQ", 103), ("close",)])
        self.assertEqual((self.word("save_req"), self.word("greq_saves"), self.word("quick_saves")), (q.DONE, 1, 1))

    def test_save_without_greq(self):
        self.ask(q.REQ_SAVE)
        self.assertEqual(self.calls, [("save", b"SAVQ03.SAV", b"Quick - Day 1")])
        self.assertEqual(self.word("save_req"), q.DONE)

    def test_the_roster_refused(self):
        self.results["check"] = 1
        self.ask(q.REQ_SAVE, 104)
        self.assertEqual([c[0] for c in self.calls], ["save", "open", "check", "close"])

    def test_save_failed(self):
        self.results["save"] = 0x100  # (AL 0: the game's test is of AL)
        self.ask(q.REQ_SAVE, 103)
        self.assertEqual(([c[0] for c in self.calls], self.word("save_req")), (["save"], q.FAILED))

    def test_no_save_in_a_fight(self):
        self.mu.mem_write((self.LOAD + 0x3C10) * 16 + 0x19, struct.pack("<H", 1))
        self.ask(q.REQ_SAVE, 103)
        self.assertEqual((self.calls, self.word("save_req")), ([], q.IN_FIGHT))

    def test_load_window(self):
        """The QUICK page (Q) while F9's LOAD window is up (its routine returns with it up, the screen word 2,
        the main loop running it), the game's (E) at the first pass on the map once it shuts."""
        ds = self.GAME_DS * 16
        self.ask(q.REQ_LOAD)
        self.assertEqual((self.calls, self.during, self.word("save_req")), ([("load",)], 0, q.DONE))
        self.assertEqual((self.letters, self.letters_now()), (b"QQ", b"QQ"))
        self.mu.mem_write(ds + 0x0DAB, struct.pack("<H", 2))
        self.ask(q.DONE)
        self.assertEqual((self.letters_now(), self.word("pages_back")), (b"QQ", 0))
        self.mu.mem_write(ds + 0x0DAB, struct.pack("<H", 1))
        self.ask(q.DONE)
        self.assertEqual((self.letters_now(), self.word("pages_back")), (b"EE", 1))

    def test_the_row_after_a_quick_load(self):
        """The window's next opening is where the last ordinary one was: a save went to page 1's first row."""
        ds, rows = self.GAME_DS * 16, (self.LOAD + 0x3C4C) * 16
        self.mu.mem_write(ds + 0x2088, b"C")
        self.mu.mem_write(rows, struct.pack("<HH", 4, 0))
        self.ask(q.REQ_LOAD, text=struct.pack("<H", 6))
        self.assertEqual((self.letters_now(), struct.unpack("<HH", self.mu.mem_read(rows, 4))), (b"QQ", (6, 0)))
        self.ask(q.DONE)
        self.assertEqual((self.letters_now(), struct.unpack("<HH", self.mu.mem_read(rows, 4))), (b"CC", (4, 0)))

    def test_page_back(self):
        """The QUICK page left by its button: the game's again at the main loop's next pass, so F1's SAVE window
        never opens on it."""
        ds = self.GAME_DS * 16
        self.mu.mem_write(ds + 0x2088, b"Q")
        self.mu.mem_write(ds + 0x20B9, b"Q")
        self.ask(0)
        self.assertEqual((self.letters_now(), self.word("pages_back")), (b"EE", 1))
        self.ask(0)
        self.assertEqual((self.letters_now(), self.word("pages_back")), (b"EE", 1))
        self.mu.mem_write(ds + 0x2088, b"Q")
        self.word("s_fl", 0x0002)
        self.ask(q.REQ_LOAD)
        self.assertEqual((self.letters, self.letters_now(), self.word("pages_back")), (b"QQ", b"QQ", 2))

    def test_page_kept_off_the_map(self):
        """A window up (the screen word not 1; F9's LOAD window's 2, seen in play): the QUICK page kept."""
        ds = self.GAME_DS * 16
        self.mu.mem_write(ds + 0x2088, b"Q")
        self.mu.mem_write(ds + 0x20B9, b"Q")
        self.mu.mem_write(ds + 0x0DAB, struct.pack("<H", 2))
        self.ask(0)
        self.assertEqual((self.letters_now(), self.word("pages_back")), (b"QQ", 0))
        self.mu.mem_write(ds + 0x0DAB, struct.pack("<H", 1))
        self.ask(0)
        self.assertEqual((self.letters_now(), self.word("pages_back")), (b"EE", 1))

    def test_nothing_asked(self):
        for value in (0, q.DONE, q.FAILED, q.IN_FIGHT):
            self.ask(value)
            self.assertEqual((self.calls, self.word("save_req")), ([], value))

    def test_taken_back_at_the_last_moment(self):
        """The Loader puts the request back to 0 between SAVE_TICK's look at it and the work: nothing is saved."""
        hook = self.mu.hook_add(UC_HOOK_CODE, lambda *_: self.word("save_req", 0),
                                begin=self.TSR * 16 + self.sym["save_work"], end=self.TSR * 16 + self.sym["save_work"])
        self.addCleanup(self.mu.hook_del, hook)
        for request in (1, 2, 3917):
            self.ask(request)
            self.assertEqual((self.calls, self.word("save_req")), ([], 0), request)

    def test_a_script(self):
        """Any number past the answers is a script's, run from its first byte (travel.py)."""
        self.ask(3917)
        self.assertEqual((self.calls, self.during, self.word("save_req")), ([("script", 3917, 0, 1)], 0, q.DONE))

    def test_a_notice(self):
        """The game's banner with the Loader's words, two seconds of the BIOS clock, once: asked for, and as a fight starts
        (ACID_ROUND), its way back where the overlay manager says the game's code is by then."""
        looks = []

        def ticking(uc, *_):
            looks.append(1)
            uc.mem_write(0x46C, struct.pack("<H", len(looks)))
        self.addCleanup(self.mu.hook_del, self.mu.hook_add(UC_HOOK_MEM_READ, ticking, begin=0x46C, end=0x46D))
        words = self.TSR * 16 + self.sym["way_text"]
        self.assertEqual(self.sym["save_text"] - self.sym["way_text"], q.WAY_SIZE)
        self.mu.mem_write(words, b"HO!\0")
        for _ in range(2):
            self.ask(q.REQ_NOTICE)
            self.assertEqual((self.calls, self.during, self.word("save_req")), ([("notice", b"HO!")], 0, q.DONE))
        self.assertGreaterEqual(len(looks), 36)
        self.mu.mem_write(self.GAME_DS * 16 + 0x54E, b"\x01")

        def moved(uc, *_):
            frame = uc.reg_read(r.UC_X86_REG_SS) * 16 + uc.reg_read(r.UC_X86_REG_BP)
            self.assertEqual(struct.unpack("<HH", uc.mem_read(frame + 2, 4)), (0x10, 0x3F80))
            uc.mem_write(frame + 2, struct.pack("<HH", 0x10, 0x3F90))
        at = (self.LOAD + 0x466A) * 16 + 0x20
        self.addCleanup(self.mu.hook_del, self.mu.hook_add(UC_HOOK_CODE, moved, begin=at, end=at))
        self.mu.mem_write(words, b"HO!\0")
        for back, said in ((0x3F90, [("notice", b"HO!")]), (0x3F80, [])):
            self.calls.clear()
            self.mu.mem_write(self.SS * 16 + 0x700, struct.pack("<HHH", 0x10, 0x3F80, 2))
            for name, value in dict(CS=self.TSR, DS=self.GAME_DS, SS=self.SS, SP=0x700, BP=0x900, GS=0x7777).items():
                self.mu.reg_write(getattr(r, "UC_X86_REG_" + name), value)
            self.mu.emu_start(self.TSR * 16 + self.sym["acid_round"], back * 16 + 0x10, count=1_000_000)
            self.assertEqual([self.mu.reg_read(getattr(r, "UC_X86_REG_" + n)) for n in ("CS", "SP", "GS")], [back, 0x706, 0x7777])
            self.assertEqual(self.calls, said)

    def key(self, key, age=0, screen=1, loader=0, loop=1):
        mu = self.mu
        mu.mem_write(self.GAME_DS * 16 + 0x0D9C, struct.pack("<H", loop))  # (LOOP_ON: 0 with a window up)
        mu.mem_write(0x46C, struct.pack("<H", 500))
        self.word("map_tick", 500 - age)
        self.word("stats_stamp", 500 - loader)
        self.word("tail_seg", self.TSR + self.sym["TAIL_PARAS"])  # (as installed: OUR_KEY asks PICK_KEY there)
        self.word("pointer_ds", self.GAME_DS)
        mu.mem_write(self.GAME_DS * 16 + 0x0DAB, struct.pack("<H", screen))
        self.go("our_key", eax=key)
        return mu.reg_read(r.UC_X86_REG_EFLAGS) & 1, self.word("qs_seq"), struct.unpack(
            "<H", mu.mem_read(self.TSR * 16 + self.sym["qs_seq"] + 2, 2))[0]

    def test_keys(self):
        self.assertEqual(self.key(q.KEY_SAVE), (0, 0, 0))  # (none set: the game's: its F5, sound effects)
        self.mu.mem_write(self.TSR * 16 + self.sym["qs_keys"], struct.pack("<HH", q.KEY_SAVE, q.KEY_LOAD))
        self.assertEqual(self.key(q.KEY_SAVE), (1, 1, 0))
        self.assertEqual(self.key(q.KEY_LOAD, age=2), (1, 1, 1))
        self.assertEqual(self.key(q.KEY_SAVE, loop=0), (0, 1, 1))  # (a window up)
        self.assertEqual(self.key(q.KEY_SAVE, screen=2), (0, 1, 1))  # (not the map)
        self.assertEqual(self.key(q.KEY_SAVE, loader=200), (0, 1, 1))  # (the Loader gone)
        self.assertEqual(self.key(0x1E61), (0, 1, 1))  # (a: the game's)
        # The loop stands still while the game saves: its own F5 would switch the sound effects. Until its next pass.
        during = []
        at = (self.LOAD + 0x46EF) * 16 + 0x84
        self.mu.hook_add(UC_HOOK_CODE, lambda *_: during.append(self.word("qs_saving") & 0xFF), begin=at, end=at)
        self.ask(q.REQ_SAVE, 101)
        self.assertEqual(during, [1])
        self.assertEqual(self.key(q.KEY_LOAD, age=18, screen=2), (1, 1, 2))
        self.assertEqual(self.key(q.KEY_SAVE, age=18, loader=200), (0, 1, 2))
        self.go("panel_tick")
        self.assertEqual(self.key(q.KEY_SAVE, age=18, loop=0), (0, 1, 2))
        # The map on show, its loop slow (#1915: the sound effects switched, and no save): taken all the same.
        self.assertEqual(self.key(q.KEY_SAVE, age=18), (1, 2, 2))

    def test_greq_load(self):
        """Site 84: "mov ax,es:[2]", 100 more on the quick saves' page."""
        mu = self.mu
        mu.mem_write(0x3000 * 16 + 2, struct.pack("<H", 0))
        for letter, want in ((b"E", 0), (b"Q", 100)):
            mu.mem_write(self.GAME_DS * 16 + 0x2088, letter)
            mu.mem_write(self.SS * 16 + 0x7F0, struct.pack("<HHH", 0xFFF0, self.TSR, 0x2))
            for name, value in dict(cs=self.TSR, ds=self.GAME_DS, ss=self.SS, esp=0x7F0, es=0x3000, eax=0x9999).items():
                mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            mu.emu_start(self.TSR * 16 + self.sym["greq_load"], self.TSR * 16 + 0xFFF0, count=1000)
            self.assertEqual((mu.reg_read(r.UC_X86_REG_AX), mu.reg_read(r.UC_X86_REG_SP)), (want, 0x7F6), letter)
        self.assertEqual(self.word("greq_loads"), 1)

    def test_greq_by_page(self):
        """MORE SAVES: each page's saves keep their GREQ chunks apart: GREQ_LOAD (site 84) and GREQ_SAVE (site
        239, "mov ax,si / inc ax"), the page's base more (PAGE_BASE: B 200, C 300, D 400, QUICK 100)."""
        mu = self.mu
        mu.mem_write(0x3000 * 16 + 2, struct.pack("<H", 3))
        for letter, base in ((b"E", 0), (b"B", 200), (b"C", 300), (b"D", 400), (b"Q", 100), (b"?", 0)):
            mu.mem_write(self.GAME_DS * 16 + 0x2088, letter)
            for routine, want in (("greq_load", base + 3), ("greq_save", base + 5)):
                mu.mem_write(self.SS * 16 + 0x7F0, struct.pack("<HHH", 0xFFF0, self.TSR, 0x2))
                for name, value in dict(cs=self.TSR, ds=self.GAME_DS, ss=self.SS, esp=0x7F0, es=0x3000, eax=0x9999,
                                        esi=4, ebx=0x4321).items():
                    mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                mu.emu_start(self.TSR * 16 + self.sym[routine], self.TSR * 16 + 0xFFF0, count=1000)
                self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + n)) for n in ("AX", "BX", "SI", "SP")],
                                 [want, 0x4321, 4, 0x7F6], (letter, routine))

    def test_pages_kept_and_quick_back(self):
        """A page of 1 to 4 PgDn or its button turned to (C, say) kept once the map is the screen (the window
        opens on it again, as Shattered Lands'); QUICK back to it then, on its row."""
        ds = self.GAME_DS * 16
        lst = (self.LOAD + 0x3C4C) * 16
        self.mu.mem_write(ds + 0x2088, b"C")
        self.mu.mem_write(ds + 0x20B9, b"C")
        self.mu.mem_write(lst, struct.pack("<HH", 6, 3))
        self.ask(0)
        self.assertEqual((self.letters_now(), self.word("pages_back"), bytes(self.mu.mem_read(lst, 4))),
                         (b"CC", 0, struct.pack("<HH", 6, 3)))
        self.mu.mem_write(ds + 0x2088, b"Q")
        self.mu.mem_write(ds + 0x20B9, b"Q")
        self.mu.mem_write(lst, struct.pack("<HH", 1, 0))
        self.ask(0)
        self.assertEqual((self.letters_now(), self.word("pages_back"), bytes(self.mu.mem_read(lst, 4))),
                         (b"CC", 1, struct.pack("<HH", 6, 3)))


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class PageKeyTests(HelperRig):
    """DSCLOG2's PAGE_KEY (site 238, the window routine's way out for a key it has no use for) and PAGE_OPEN
    (site 216): the window's own routines (its overlay's, from the way back; the button and window routines,
    resident) stubbed and their calls kept."""
    OVL, BACK = 0x6000, 0x1000   # (the way back, the overlay's: 7DABFh)
    SAVES = 0x7000               # (the saves' records, 7Dh bytes each)

    def setUp(self):
        super().setUp()
        mu, sym = self.mu, self.sym
        self.page_calls = []
        back = 0x7DABF
        overlay = {"scan": 0x7D3F2, "row": 0x7E058, "pick": 0x7E0F4}
        for name, at in overlay.items():
            self.stub(self.OVL * 16 + self.BACK + at - back, name)
        self.stub((self.LOAD + 0x2EBE) * 16 + 0x071F, "button")
        self.stub((self.LOAD + 0x2A8E) * 16 + 0x060D, "window")
        self.stub((self.LOAD + 0x301B) * 16 + 0x0172, "text")
        ds = self.GAME_DS * 16
        mu.mem_write(ds + 0x6278, struct.pack("<HH", 0, self.SAVES))
        mu.mem_write((self.LOAD + 0x40AF) * 16, struct.pack("<HHB", 0x0004, 0x7E29, 1))  # (the load window)
        self.saves = {}

    def stub(self, at, name):
        self.mu.mem_write(at, b"\xcb")  # RETF
        self.mu.hook_add(UC_HOOK_CODE, lambda uc, *_, n=name: self.page_call(uc, n), begin=at, end=at)

    def page_call(self, uc, name):
        sp = uc.reg_read(r.UC_X86_REG_SS) * 16 + uc.reg_read(r.UC_X86_REG_SP)
        args = struct.unpack("<14H", uc.mem_read(sp + 4, 28))
        if name == "scan":  # (the folder searched: the page's saves put in the records)
            letter = bytes(uc.mem_read(self.GAME_DS * 16 + 0x2088, 1))
            for row in range(10):
                name_at = self.SAVES * 16 + row * 0x7D
                uc.mem_write(name_at, (b"x" if (letter, row) in self.saves else b"\0"))
            self.page_calls.append(("scan", letter.decode()))
        elif name == "button":
            self.page_calls.append(("button", args[2] - 0x4780, args[4]))
        elif name == "text":
            seg, off = args[13], args[12]
            text = bytes(uc.mem_read(seg * 16 + off, 16)).split(b"\0")[0]
            self.page_calls.append(("text", text.decode()))
        else:
            self.page_calls.append((name,) + ((args[0],) if name in ("row", "pick") else ()))
        uc.reg_write(r.UC_X86_REG_BX, 0xDEAD)
        uc.reg_write(r.UC_X86_REG_ES, 0xBEEF)

    def press(self, key, letter=b"E", load=True, button=None, chosen=0):
        """PAGE_KEY run for KEY (or, BUTTON given, a click on it) in the load (or save) window on page LETTER,
        row CHOSEN chosen: where the routine goes on ("ignored", "unknown", "done", "enter") and the page."""
        mu = self.mu
        ds = self.GAME_DS * 16
        mu.mem_write(ds + 0x2088, letter)
        mu.mem_write((self.LOAD + 0x40AF) * 16 + 4, bytes((1 if load else 0,)))
        mu.mem_write((self.LOAD + 0x3C4C) * 16, struct.pack("<HH", chosen, 0))
        bp = self.SS * 16 + 0x700
        mu.mem_write(bp + 6, struct.pack("<HH", 6 if button is None else 2, button or 0))  # (the event, the button)
        mu.mem_write(bp + 0x12, struct.pack("<H", key))   # (the routine's BP+12h)
        back = self.BACK + (0 if button is None else 0x7DD54 - 0x7DABF)
        mu.mem_write(self.SS * 16 + 0x7F0, struct.pack("<HHH", back, self.OVL, 0x2))
        for name, value in dict(cs=self.TSR, ds=self.GAME_DS, ss=self.SS, esp=0x7F0, ebp=0x700, eflags=0x2,
                                esi=0x5555).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        at = lambda a: self.OVL * 16 + self.BACK + a - 0x7DABF
        ends = {at(0x7E00F): "ignored", at(0x7E008): "unknown", at(0x7DBD7): "done", at(0x7DE21): "enter"}
        self.ended = None
        hooks = [mu.hook_add(UC_HOOK_CODE, lambda uc, *_, e=e: (setattr(self, "ended", e), uc.emu_stop()), begin=a, end=a)
                 for a, e in ends.items()]
        mu.emu_start(self.TSR * 16 + self.sym["page_key_s"], 0, count=200000)
        for h in hooks:
            mu.hook_del(h)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_BP), mu.reg_read(r.UC_X86_REG_DS)),
                         (0x7F6, 0x700, self.GAME_DS))
        self.si = mu.reg_read(r.UC_X86_REG_SI)
        return self.ended, bytes(mu.mem_read(ds + 0x2088, 1)).decode()

    def buttons(self, calls=None):
        """The page buttons' and LOAD's states set (PAGE_BUTTONS), then the window drawn."""
        return [c for c in (self.page_calls if calls is None else calls) if c[0] in ("button", "window") and
                (c[0] == "window" or c[1] < 0 or c[1] >= 10)]

    def states(self, page, load_out=None):
        """PAGE_BUTTONS' calls: PAGE PAGE's button out of use, the others in use; LOAD's (the load window)."""
        calls = [("button", 0x478A + i - 0x4780, int(i == page)) for i in range(5)]
        if load_out is not None:
            calls.append(("button", 0x477D - 0x4780, int(load_out)))
        return calls + [("window",)]

    def test_other_keys(self):
        for key in (0x1E61, 0x4800, 0x011B):
            self.assertEqual(self.press(key), ("ignored", "E"))
        self.assertEqual(self.page_calls, [])

    def test_pgdn_on_the_save_window(self):
        """The save window: the next page, its rows drawn again, its row chosen kept, the buttons; QUICK after
        D (as Shattered Lands'), none past it."""
        self.assertEqual(self.press(0x5100, load=False, chosen=3), ("done", "B"))
        self.assertEqual(self.page_calls, [("scan", "B")] + [("row", n) for n in range(10)] + [
            ("button", 3, 5), ("button", 3, 4), ("pick", 3)] + self.states(1))
        self.assertEqual(self.si, 0x5555)  # (a key's: SI as it was)
        self.page_calls.clear()
        self.assertEqual(self.press(0x5100, b"D", load=False), ("done", "Q"))
        self.assertEqual(self.buttons(), self.states(4))
        self.page_calls.clear()
        self.assertEqual(self.press(0x5100, b"Q", load=False), ("ignored", "Q"))
        self.assertEqual(self.page_calls, [])
        self.assertEqual(self.press(0x49E0, b"B", load=False)[1], "E")  # (the grey PgUp, as the pad's)

    def test_the_load_window_passes_empty_pages(self):
        """The load window: PgDn on to the next page with a save (its first chosen), QUICK last; PgUp back."""
        self.saves = {(b"D", 3), (b"Q", 0)}
        self.assertEqual(self.press(0x5100), ("done", "D"))
        self.assertEqual([c for c in self.page_calls if c[0] in ("scan", "pick")],
                         [("scan", "B"), ("scan", "C"), ("scan", "D"), ("pick", 3)])
        self.assertEqual(self.buttons(), self.states(3, load_out=False))
        self.page_calls.clear()
        self.assertEqual(self.press(0x5100, b"D"), ("done", "Q"))
        self.page_calls.clear()
        self.assertEqual(self.press(0x5100, b"Q"), ("ignored", "Q"))  # (no page after QUICK)
        self.saves = set()
        self.assertEqual(self.press(0x4900, b"D"), ("ignored", "D"))  # (none before with a save: D searched again)
        self.assertEqual([c[1] for c in self.page_calls if c[0] == "scan"], ["C", "B", "E", "D"])

    def test_page_buttons(self):
        """A click on PAGE 1 to PAGE 4 or QUICK (478Ah on): that page, with saves or none (an empty one shown, its
        first row chosen, LOAD out of use), the routine returning 0 (SI); the page shown's own, or another
        button the routine doesn't know: its end for those (SI 0 there)."""
        self.saves = {(b"Q", 2)}
        self.assertEqual(self.press(0, button=0x478E), ("done", "Q"))
        self.assertEqual([c for c in self.page_calls if c[0] in ("scan", "pick")], [("scan", "Q"), ("pick", 2)])
        self.assertEqual(self.buttons(), self.states(4, load_out=False))
        self.assertEqual(self.si, 0)
        self.page_calls.clear()
        self.assertEqual(self.press(0, b"Q", button=0x478B, chosen=2), ("done", "B"))
        self.assertEqual([c for c in self.page_calls if c[0] in ("scan", "pick")], [("scan", "B"), ("pick", 0)])
        self.assertEqual(self.buttons(), self.states(1, load_out=True))
        for button in (0x478B, 0x4799, 0x4700):
            self.page_calls.clear()
            self.assertEqual(self.press(0, b"B", button=button), ("unknown", "B"), hex(button))
            self.assertEqual(self.page_calls, [])
        self.page_calls.clear()
        self.assertEqual(self.press(0, b"B", load=False, button=0x478A, chosen=7), ("done", "E"))
        self.assertEqual([c for c in self.page_calls if c[0] == "pick"], [("pick", 7)])  # (the save window's row)
        self.assertEqual(self.buttons(), self.states(0))

    def test_enter(self):
        """Enter (out of the game's key table): LOAD (or SAVE) as the table did, but not on a row with no save in
        the load window."""
        for row in range(10):  # (the page's saves as the window's search left them: row 1's alone)
            self.mu.mem_write(self.SAVES * 16 + row * 0x7D, b"x" if row == 1 else b"\0")
        self.assertEqual(self.press(0x1C0D, chosen=1), ("enter", "E"))
        self.assertEqual(self.press(0x1C0D, chosen=2), ("ignored", "E"))
        self.assertEqual(self.press(0x1C0D, load=False, chosen=2), ("enter", "E"))
        self.assertEqual(self.page_calls, [])

    def test_page_open(self):
        """Site 216 in place of "add sp,4" after the window is drawn as it opens: the buttons, then that add."""
        mu = self.mu
        mu.mem_write(self.GAME_DS * 16 + 0x2088, b"Q")
        mu.mem_write((self.LOAD + 0x3C4C) * 16, struct.pack("<HH", 0, 0))
        mu.mem_write(self.SS * 16 + 0x7EC, struct.pack("<HHHHH", 0x1111, 0x2222, 0x0202, 0xAAAA, 0xBBBB))
        for name, value in dict(cs=self.TSR, ds=self.GAME_DS, ss=self.SS, esp=0x7EC, ebp=0x700, esi=7).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        end = 0x2222 * 16 + 0x1111
        mu.mem_write(end, bytes((0xF4,)))
        mu.emu_start(self.TSR * 16 + self.sym["page_open_s"], end, count=200000)
        self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + n)) for n in ("SP", "BP", "SI", "DS", "CS", "IP")],
                         [0x7F6, 0x700, 7, self.GAME_DS, 0x2222, 0x1111])
        self.assertEqual(self.page_calls, self.states(4, load_out=True))
        self.assertEqual(self.word("pg_opens"), 1)

    def pick(self, row, load=True):
        """Site 216 in place of "mov si,[bp+6]" (7E0F8h) where the window shows row ROW as chosen (a click, Up, Down)."""
        mu = self.mu
        mu.mem_write((self.LOAD + 0x40AF) * 16 + 4, bytes((1 if load else 0,)))
        mu.mem_write((self.LOAD + 0x3C4C) * 16, struct.pack("<HH", row, 0))
        mu.mem_write(self.SS * 16 + 0x706, struct.pack("<H", row))  # (the routine's [BP+6])
        back = self.BACK + 0x7E0FB - 0x7DABF
        mu.mem_write(self.SS * 16 + 0x7F0, struct.pack("<HHH", back, self.OVL, 0x2))
        for name, value in dict(cs=self.TSR, ds=self.GAME_DS, ss=self.SS, esp=0x7F0, ebp=0x700, esi=0x5555, edi=0x6666,
                                es=0x3000).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.page_calls.clear()
        mu.emu_start(self.TSR * 16 + self.sym["page_open_s"], self.OVL * 16 + back, count=200000)
        self.assertEqual([mu.reg_read(getattr(r, "UC_X86_REG_" + n)) for n in ("SP", "BP", "SI", "DI", "DS", "ES", "CS", "IP")],
                         [0x7F6, 0x700, row, 0x6666, self.GAME_DS, 0x3000, self.OVL, back])
        self.assertEqual(self.word("pg_opens"), 0)
        return self.page_calls

    def test_a_row_chosen_sets_load(self):
        """A save in the second row alone (2026-12-26: LOAD stayed out of use): in use once that row is chosen, out
        of use again on an empty one; the save window's button left alone."""
        for row in range(10):
            self.mu.mem_write(self.SAVES * 16 + row * 0x7D, b"x" if row == 1 else b"\0")
        load = 0x477D - 0x4780
        self.assertEqual(self.pick(1), [("button", load, 0)])
        self.assertEqual(self.pick(2), [("button", load, 1)])
        self.assertEqual(self.pick(2, load=False), [])


class PatchTests(unittest.TestCase):
    def test_site(self):
        p = next(p for p in ravager.PATCHES if p.name == "greq_load")
        self.assertEqual((p.offset, p.original.hex(), p.replacement), (0x7DA30, "26a10200", bytes((0xCD, ravager.VEC_SITE, 84, 0x90))))
        src = open(ASM).read()
        self.assertRegex(src, r"\n        dw greq_load +; 84 SITE_GREQ_LOAD")
        scroll = src[src.index("\nprobe_scroll:"):]
        self.assertIn("call save_tick", scroll[:scroll.index("iret")])
        self.assertIn("inc word [cs:main_ticks]", scroll[:scroll.index("iret")])
        ours = src[src.index("\nour_key:"):]
        self.assertIn("call qs_key", ours[:ours.index(".tabs:")])

    def test_page_sites(self):
        """MORE SAVES' sites in the window's overlay: none on a far call's fixed-up segment."""
        for name, at, before, site in (("save_page", 0x7DABC, "e95005", 238), ("save_click", 0x7DD51, "e9b402", 238),
                                       ("save_page_open", 0x7D691, "83c404", 216), ("load_pick", 0x7E0F8, "8b7606", 216),
                                       ("greq_save", 0x7D8A1, "8bc640", 239), ("greq_save_2", 0x7D8BA, "8bc640", 239)):
            p = next(p for p in ravager.PATCHES if p.name == name)
            self.assertEqual((p.offset, p.original.hex(), p.replacement), (at, before, bytes((0xCD, ravager.VEC_SITE, site))))
        p = next(p for p in ravager.PATCHES if p.name == "save_enter")  # (Enter out of the key table: Esc, Enter, Up, Down)
        self.assertEqual((p.offset, p.original, p.replacement), (0x7E04A, struct.pack("<H", 0x1C0D), b"\xff\xff"))

    @unittest.skipUnless(WOTR, "DSUN_WOTR (the sequel's folder) not given")
    def test_the_games_bytes(self):
        """Where DSCLOG2 calls and patches, in the sequel's program: the SAVE window's wrapper (its save
        call, the roster's GREQ written), the load's GREQ read, F2's LOAD window, the selectors' segments
        (the table at file 4B080h, 8 bytes a selector), the two file names and the window's chosen row."""
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            exe = f.read()
        table = 0x4B080
        seg = lambda sel: struct.unpack_from("<H", exe, table + sel)[0]
        self.assertEqual([seg(s) for s in (0x5D8, 0x600, 0x5D0, 0x110, 0x118, 0x2E0, 0x2F8, 0x388)],
                         [0x46EF, 0x4736, 0x46E9, 0x27ED, 0x27FC, 0x3C10, 0x3C4C, 0x3F49])
        self.assertEqual(exe[0x7D84A:0x7D856], bytes.fromhex("9a8400d80583c408b4000bc0"))  # save(file, name); AL
        self.assertEqual(exe[0x7D85F:0x7D86E], bytes.fromhex("9a5200d00566ff364a149a64001001"))  # open, check
        self.assertEqual(exe[0x7D8AA:0x7D8B5], bytes.fromhex("666847524551" "9ac5051801"))  # GREQ taken out
        self.assertEqual(exe[0x7D8C3:0x7D8D9], bytes.fromhex("666847524551666a09168d46ec509ae800180183c410"))
        self.assertEqual(exe[0x7D735:0x7D756], bytes.fromhex("a1d7148946eca1d9148946eea1db148946f0a1dd148946f2a05944"
                                                             "8846f4a05844"))
        self.assertEqual(exe[0x7D8D9:0x7D8DE], bytes.fromhex("9a5700d005"))  # close
        self.assertEqual(exe[0x7DA2B:0x7DA48], bytes.fromhex("b8f8028ec026a1020003c640660fbfc06650666847524551"
                                                             "9aab042801"))
        self.assertEqual(exe[0x79B74:0x79B79], bytes.fromhex("9a20000006"))  # F2: the LOAD window
        self.assertEqual(exe[0x79AFD:0x79B08], bytes.fromhex("b8e0028ec026833e190000"))  # F1: not in a fight
        data = 0x5200 + ravager.DGROUP * 16
        self.assertEqual(exe[data + 0x2085:data + 0x2090], b"SAVE??.SAV\0")
        self.assertEqual(exe[data + 0x20B6:data + 0x20C3], b"SAVE%.2d.SAV\0")
        self.assertEqual(exe[0x7D778:0x7D77B], bytes.fromhex("1e68f2"))  # (the save path, DS:44F2h)
        self.assertEqual(exe[0x7DB1E:0x7DB29], bytes.fromhex("b8f8028ec026833e000009"))  # (the chosen row, 2F8h:0)


if __name__ == "__main__":
    unittest.main()
