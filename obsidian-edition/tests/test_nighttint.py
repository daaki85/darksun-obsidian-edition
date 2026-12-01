"""DSCLOG's NIGHT_PASS (the map's colours for the hour, nighttint.py) run in an emulator: after the game
draws the walls and things of a part of the view, that part's pixels (and none beside it) go through
NIGHT_TAB, plane by plane; nothing without NIGHT_ON or with no map drawn (FLOOR_ON 0); the INT's frame
and the game's 8 bytes of arguments taken off, interrupts back as the caller had them, the VGA's
registers put back. And the Loader's side: the hour's light, the table, the areas under the sky.

Skipped without nasm or unicorn, as test_dsclog_drawing."""

import os
import shutil
import struct
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

TESTS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TESTS)
sys.path.insert(0, os.path.dirname(TESTS))

import test_dsclog_drawing as drawing  # noqa: E402
from dsloader import nighttint  # noqa: E402

FLOOR_ON = 0x2F44
UNTIL = 0x1234
_tail = {}


def tail_labels(asm=None):
    """{label: offset in the tail} of DSCLOG's (or ASM's) tail section (a build with a symbol map)."""
    asm = asm or drawing.ASM
    if asm not in _tail:
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            src, out, mp = (os.path.join(tmp, n) for n in ("m.asm", "m.exe", "m.map"))
            with open(asm, encoding="latin-1") as f:
                text = f.read()
            with open(src, "w", encoding="latin-1") as f:
                f.write(f"[map symbols {mp}]\n" + text)
            subprocess.run(["nasm", "-f", "bin", "-I", drawing.DOS + "/", "-o", out, src], check=True)
            with open(mp) as f:
                block = f.read().split("Section tail ")[1].split("---- Section")[0]
        labels = _tail[asm] = {}
        for line in block.splitlines():
            parts = line.split()
            if len(parts) == 3 and all(c in "0123456789ABCDEF" for c in parts[1]):
                labels[parts[2]] = int(parts[1], 16)
    return _tail[asm]


def put_tail(s, name, data, asm=None):
    paras = struct.unpack_from("<H", s.image, 1836)[0]
    s.mu.mem_write((drawing.TSR + paras) * 16 + tail_labels(asm)[name], data)


def table():
    """A table that moves every colour the pass may change, and none of the others."""
    return bytes(((c * 5 + 17) % 208) + 16 if c not in nighttint.CYCLED else c for c in range(256))


@unittest.skipUnless(drawing.Uc and shutil.which("nasm"), "needs unicorn and nasm")
class NightPassTests(unittest.TestCase):
    ASM, FLOOR_ON, PAGES = None, FLOOR_ON, drawing.PAGES  # (DSCLOG's; RavNightPassTests: DSCLOG2's)

    def scene(self, on=1, floor=1):
        real = drawing.Uc

        def no_in(*args):  # (the scene's IN, which reads 0, left out: this one reads back what was written)
            mu = real(*args)
            add = mu.hook_add

            def hook_add(kind, cb, data=None, begin=1, end=0, arg1=0, *a):
                if kind == drawing.UC_HOOK_INSN and arg1 == drawing.r.UC_X86_INS_IN:
                    return None
                return add(kind, cb, data, begin, end, arg1, *a)
            mu.hook_add, mu.plain_hook_add = hook_add, add
            return mu
        drawing.Uc = no_in
        try:
            s = drawing.Scene(self.ASM or drawing.ASM)
        finally:
            drawing.Uc = real
        s.fill()
        s.ds(self.FLOOR_ON, struct.pack("<H", floor))
        put_tail(s, "night_on", bytes((on,)), self.ASM)
        put_tail(s, "night_tab", table(), self.ASM)
        regs = {}  # (the VGA's registers, read back as written: the save and put back)

        def out(uc, port, size, value, _):
            for k, v in enumerate((value & 0xFF, value >> 8)[:size]):
                p = port + k
                if p in (0x3C4, 0x3CE):
                    regs[p] = v
                elif p in (0x3C5, 0x3CF):
                    regs[(p, regs.get(p - 1, 0))] = v
            s._out(uc, port, size, value, _)

        def inp(uc, port, size, _):
            if port in (0x3C4, 0x3CE):
                return regs.get(port, 0)
            idx = regs.get(port - 1, 0)
            if port == 0x3C5 and idx == 2:
                return s.mask
            if port == 0x3CF and idx == 4:
                return s.readmap
            return regs.get((port, idx), 0)

        s.mu.hook_add(drawing.UC_HOOK_INSN, out, None, 1, 0, drawing.r.UC_X86_INS_OUT)
        s.mu.plain_hook_add(drawing.UC_HOOK_INSN, inp, None, 1, 0, drawing.r.UC_X86_INS_IN)
        # page 4: a part of page 3 (the screen), as 980:282D makes one (its parent's place in the table)
        if self.PAGES != drawing.PAGES:  # (page 3, the screen, where this helper's page routines keep it)
            for field, value in ((4, 0xA000), (0x404, 0), (0x604, 0), (0x804, 319), (0xA04, 199), (0xC04, 0)):
                s.mu.mem_write(self.PAGES + 6 + field, struct.pack("<H", value))
        for field, value in ((4, 6), (0x404, 16), (0x604, 20), (0x804, 79), (0xA04, 59), (0xC04, 0x40)):
            s.mu.mem_write(self.PAGES + 8 + field, struct.pack("<H", value))
        return s

    def run_site(self, s, page, flags=0x0202):
        sp = 0x700
        frame = struct.pack("<HHH", UNTIL, drawing.CALLER, flags) + struct.pack("<HHHH", 1000, 500, page, 1)
        s.mu.mem_write(drawing.SS * 16 + sp, frame)
        s.run(s.sym["night_site"], UNTIL, sp, eflags=0x0002)
        r = drawing.r
        self.assertEqual(s.mu.reg_read(r.UC_X86_REG_SP), sp + 6 + 8)
        return s.mu.reg_read(r.UC_X86_REG_EFLAGS)

    def test_the_part_drawn_alone(self):
        s = self.scene()
        before = s.screen()
        fl = self.run_site(s, 4)
        after = s.screen()
        tab = table()
        for y in range(200):
            for x in range(320):
                was, now = before[y * 320 + x], after[y * 320 + x]
                inside = 16 <= x <= 79 and 20 <= y <= 59
                self.assertEqual(now, tab[was] if inside else was, (x, y))
        self.assertTrue(fl & 0x200)  # (interrupts on again, as the caller had them)

    def test_clip_preserves_pixels_sharing_a_vga_byte_with_the_map(self):
        s = self.scene()
        # One row between two UI edges. Both edges share a planar byte with the map.
        for field, value in ((0x404, 17), (0x604, 20), (0x804, 78), (0xA04, 20)):
            s.mu.mem_write(self.PAGES + 8 + field, struct.pack("<H", value))
        before = s.screen()
        expected = bytearray(before)
        start, end = 20 * 320 + 17, 20 * 320 + 79
        expected[start:end] = before[start:end].translate(table())
        self.run_site(s, 4)
        self.assertEqual(s.screen()[20 * 320:21 * 320], bytes(expected[20 * 320:21 * 320]))

    def test_whole_screen(self):
        s = self.scene()
        before = s.screen()
        self.run_site(s, 3)
        tab = table()
        self.assertEqual(s.screen(), bytes(tab[c] for c in before))

    def test_interrupts_kept_off(self):
        s = self.scene()
        self.assertFalse(self.run_site(s, 4, flags=0x0002) & 0x200)

    def test_off_nothing(self):
        for on, floor in ((0, 1), (1, 0)):
            s = self.scene(on, floor)
            before = s.screen()
            self.run_site(s, 3)
            self.assertEqual(s.screen(), before, (on, floor))

    def test_vga_registers_put_back(self):
        s = self.scene()
        s.mask, s.readmap = 0b0101, 2
        self.run_site(s, 4)
        self.assertEqual((s.mask, s.readmap), (0b0101, 2))


class RavNightPassTests(NightPassTests):
    """Wake of the Ravager's NIGHT_SITE (DSCLOG2, site 127), the same cases: its FLOOR_ON (29EAh), its page
    routines' tables (PAGES_SEG 0BF3h past its load segment)."""
    ASM = os.path.join(os.path.dirname(TESTS), "dos", "dsclog2.asm")
    FLOOR_ON = 0x29EA
    PAGES = ((drawing.GAME_DS - 0x47E0 + 0x0BF3) & 0xFFFF) * 16


class Memory:
    def __init__(self):
        self.mem = bytearray(0x110000)
        self.writes = []

    def read(self, at, n):
        return bytes(self.mem[at:at + n])

    def write(self, at, data):
        self.mem[at:at + len(data)] = data
        self.writes.append((at, bytes(data)))


class Game:
    def __init__(self, seconds, outdoors=True, region=0x02):
        self.guest, self.seconds, self.out, self.where = Memory(), seconds, outdoors, region
        self.pos = (73 * 16, 86 * 16)

    def region(self):
        return self.where

    def game_time(self):
        return self.seconds

    def outdoors(self, member):
        return self.out

    def party_position(self):
        return self.pos


MIDNIGHT = 16 * 3600  # (the clock's 0 is 08:00 to the light: nighttint.START)
HDR, TAIL, NIGHT, FAR, DAC = 0x10000, 0x2000, 0x40, 0x3000, 0x100


def game(seconds, outdoors=True):
    gd = Game(seconds, outdoors, 0x02 if outdoors else 0x06)  # (open desert; a roofed map)
    m = gd.guest
    m.write(HDR + nighttint.TSR_TAIL_SEG, struct.pack("<H", TAIL))
    m.write(HDR + nighttint.TSR_NIGHT_OFF, struct.pack("<H", NIGHT))
    m.write(TAIL * 16 + NIGHT - len(nighttint.MARK), nighttint.MARK)
    m.write(HDR + 142, struct.pack("<H", FAR))
    m.write(HDR + 238, struct.pack("<H", DAC))
    m.write(FAR * 16 + DAC, bytes((i * 7 + k * 13) % 64 for i in range(256) for k in range(3)))
    m.writes.clear()
    return gd


class LoaderTests(unittest.TestCase):
    def test_light_through_the_day(self):
        self.assertEqual(nighttint.light(0), (0.36, 0.44, 0.74))
        self.assertEqual(nighttint.light(18 * 3600), (1.0, 0.7, 0.48))
        self.assertEqual(nighttint.light(18 * 3600 + 14 * 60), nighttint.light(18 * 3600))  # (a quarter's steps)
        self.assertNotEqual(nighttint.light(18 * 3600 + 15 * 60), nighttint.light(18 * 3600))
        self.assertEqual(nighttint.light(3 * 86400 + 3600), nighttint.light(3600))  # (any day)
        self.assertTrue(nighttint.plain(nighttint.light(9 * 3600)))

    def test_table_keeps_the_animated_colours(self):
        dac = bytes((i * 7 + k * 13) % 64 for i in range(256) for k in range(3))
        tab = nighttint.night_table(dac, (0.36, 0.44, 0.74))
        cycled = sorted(nighttint.CYCLED)
        self.assertEqual(cycled, list(range(16)) + list(range(240, 249)))  # (icons.FIRE and the low runs)
        self.assertEqual([tab[c] for c in cycled], cycled)
        # every other colour is given one the game doesn't cycle: the wall tops' 249-255 too
        self.assertTrue(all(tab[c] not in nighttint.CYCLED for c in range(256) if c not in nighttint.CYCLED))
        self.assertNotEqual(bytes(tab[249:]), bytes(range(249, 256)))
        same = nighttint.night_table(dac, (1.0, 1.0, 1.0))
        for c in range(256):  # (each its own nearest, or a colour just like it)
            self.assertEqual(dac[same[c] * 3:same[c] * 3 + 3], dac[c * 3:c * 3 + 3])

    def at(self, gd, n=1):
        return gd.guest.read(TAIL * 16 + NIGHT, n)

    def test_night_on_under_the_sky(self):
        gd = game(MIDNIGHT)
        nt = nighttint.NightTint()
        nt.update(gd, HDR, True, 1, 10.0)
        self.assertEqual(self.at(gd), b"\x01")
        self.assertEqual(len(self.at(gd, 257)), 257)
        nt.update(gd, HDR, True, 1, 10.5)  # (the view drawn again after it)
        self.assertEqual(gd.guest.read(HDR + 242, 2), b"\x01\x00")

    def test_off_by_day_indoors_switched_off_or_no_palette(self):
        for args in ((1 * 3600, True, True, 1), (MIDNIGHT, False, True, 1), (MIDNIGHT, True, False, 1),
                     (MIDNIGHT, True, True, 0)):
            gd = game(args[0], args[1])
            nighttint.NightTint().update(gd, HDR, args[2], args[3], 10.0)
            self.assertEqual(self.at(gd), b"\x00", args)

    def test_reconnecting_to_the_previous_helper_leaves_guest_memory_alone(self):
        from dsloader import dicelog
        from test_dicelog import make_game, HDR as log_header

        old = make_game()
        # Before #497 the first instruction after SMALL_PICS occupied +1901.
        old.guest.write(log_header, b"DSCLOGvf")
        old.guest.write(log_header + nighttint.TSR_NIGHT_OFF, bytes.fromhex("83 c4"))
        old.guest.write(log_header + nighttint.TSR_TAIL_SEG, struct.pack("<H", TAIL))
        fresh = dicelog.DiceLog(old.guest)
        try:
            fresh.attach()
        except dicelog.DiceLogError:
            return  # rejecting the older ABI at attach is also safe
        old.guest.write(TAIL * 16 + 0xC483, b"Q")
        before = bytes(old.guest.mem)
        fresh._night.update(fresh.game, log_header, False, 0, 1.0)
        self.assertTrue(old.guest.mem == before, "disabling tint changed memory on an older helper")

    def test_the_first_day_starts_in_the_morning(self):
        self.assertEqual(nighttint.NightTint().wanted(game(0), True), nighttint.light(8 * 3600))
        self.assertEqual(nighttint.NightTint().wanted(game(MIDNIGHT), True), (0.36, 0.44, 0.74))

    def test_the_pens_follow_the_clock(self):
        gd = game(MIDNIGHT, outdoors=False)
        self.assertIsNone(nighttint.NightTint().wanted(gd, True))
        gd.where = 0x29  # (the slave pens: no roofs, though stealth's OUTDOORS leaves them out)
        self.assertEqual(nighttint.NightTint().wanted(gd, True), (0.36, 0.44, 0.74))

    def test_no_mark_no_write(self):
        gd = game(MIDNIGHT)
        gd.guest.write(TAIL * 16 + NIGHT - len(nighttint.MARK), b"\x83\xc4\x08\x90\x90")
        gd.guest.writes.clear()
        nt = nighttint.NightTint()
        nt.update(gd, HDR, True, 1, 1.0)
        nt.update(gd, HDR, False, 1, 2.0)
        self.assertEqual(gd.guest.writes, [])

    def test_written_once_per_light(self):
        gd = game(MIDNIGHT)
        nt = nighttint.NightTint()
        nt.update(gd, HDR, True, 1, 10.0)
        n = len(gd.guest.writes)
        nt.update(gd, HDR, True, 1, 10.1)
        self.assertEqual(len(gd.guest.writes), n)
        gd.seconds = 6 * 3600  # (dawn: a new table)
        nt.update(gd, HDR, True, 1, 10.2)
        self.assertGreater(len(gd.guest.writes), n)

    def test_cycling_reserved_colours_does_not_redraw_the_map(self):
        from dsloader import ravlog

        for keep in (nighttint.CYCLED, ravlog.RAV_CYCLED):
            with self.subTest(keep=keep):
                gd = game(MIDNIGHT)
                nt = nighttint.NightTint(keep=keep)
                nt.update(gd, HDR, True, 1, 10.0)
                nt.update(gd, HDR, True, 1, 10.5)
                # Animate only reserved DAC entry 1. Its table entry and
                # every candidate for the other colours stay the same.
                gd.guest.write(FAR * 16 + DAC + 3, bytes([9, 10, 11]))
                gd.guest.writes.clear()
                nt.update(gd, HDR, True, 2, 11.0)
                nt.update(gd, HDR, True, 2, 11.5)
                self.assertEqual(gd.guest.writes, [])

    def test_ravager_humbleton_cave_and_forest_at_midnight(self):
        # The cave entrance in Humbleton moves the party within region 1.
        # Both squares are documented in playtest/RESEARCH-RAVAGER.md.
        from dsloader import ravlog

        from test_core import build_gff

        guest = game(MIDNIGHT).guest
        log = ravlog.RavDiceLog(guest)
        self.addCleanup(ravlog.restore_layout)
        gd = log.game = ravlog.RavGameData(log.guest, 0x5000)
        log.tsr_hdr = HDR
        for offset, value in ((ravlog.HDR_LEN, ravlog.NIGHT_HDR_END), (ravlog.RAV_NIGHT_OFF, NIGHT),
                              (ravlog.DSCLOG2_DAC_CHANGES, 1)):
            guest.write(HDR + offset, struct.pack("<H", value))
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        floors = bytearray(128 * 98)
        floors[20 * 128 + 20] = 132
        Path(directory.name, "RGN001.GFF").write_bytes(build_gff({("MAP ", 1): floors}))
        folder = patch.object(ravlog.ravager, "find_dir", return_value=directory.name)
        folder.start()
        self.addCleanup(folder.stop)
        base = gd.ds * 16
        guest.write(base + ravlog.ADDRESSES["REGION"], struct.pack("<H", 1))
        guest.write(base + ravlog.ADDRESSES["GAME_TIME_SCALE"], bytes([1]))
        guest.write(base + ravlog.ADDRESSES["GAME_TIME_PTR"], struct.pack("<HH", 0, 0x4000))
        guest.write(0x40000, struct.pack("<i", MIDNIGHT))
        for x, y, outdoors in ((73, 86, True), (20, 20, False)):
            with self.subTest(square=(x, y)):
                guest.write(base + ravlog.RAV_POSITIONS, struct.pack("<HH", x * 16, y * 16))
                log._night_pass(10.0)
                self.assertEqual(guest.read(TAIL * 16 + NIGHT, 1), bytes([outdoors]))

    def test_game_region_files_allow_lowercase_names(self):
        from dsloader import dicelog, launch, ravlog
        from test_core import build_gff

        tile_map = bytes([132]) * (128 * 98)
        with TemporaryDirectory() as directory:
            for reader, owner, lookup, filename, chunk, region in (
                (dicelog.DiceLog._region_map, launch, "find_game_dir", "rgn03.gff", "RMAP", 3),
                (ravlog.RavDiceLog._rav_region_map, ravlog.ravager, "find_dir", "rgn001.gff", "MAP ", 1),
            ):
                with self.subTest(filename=filename), patch.object(owner, lookup, return_value=directory):
                    original = Path(directory, filename.upper())
                    original.write_bytes(build_gff({(chunk, region): tile_map}))
                    log = Mock(game_dir=directory)
                    self.assertEqual(reader(log, region), tile_map)
                    original.rename(Path(directory, filename))
                    tiles = reader(log, region)
                    self.assertIsNotNone(tiles)
                    self.assertEqual(tiles, tile_map)

    def test_the_sequel_s_offsets_colours_and_redraw_word(self):
        """Wake of the Ravager (ravlog._night_pass): NIGHT_ON's offset at the header's +2138, its own 0-31
        kept, the pens' region not special, the view drawn again by +1922 (DSCLOG2's VIEW_REDRAW)."""
        from dsloader import ravlog
        gd = game(MIDNIGHT)
        gd.guest.write(HDR + ravlog.RAV_NIGHT_OFF, struct.pack("<H", NIGHT))
        nt = nighttint.NightTint(ravlog.RAV_CYCLED, ravlog.RAV_NIGHT_OFF, frozenset(), ravlog.FK_VIEW_REDRAW)
        nt.update(gd, HDR, True, 1, 10.0)
        tab = self.at(gd, 257)
        self.assertEqual(tab[0], 1)
        self.assertTrue(all(tab[1 + c] == c for c in range(32)))
        nt.update(gd, HDR, True, 1, 10.5)
        self.assertEqual(gd.guest.read(HDR + 1922, 2), b"\x01\x00")
        self.assertNotEqual(gd.guest.read(HDR + 242, 2), b"\x01\x00")
        gd2 = game(MIDNIGHT, outdoors=False)
        gd2.where = 0x29
        self.assertIsNone(nt.wanted(gd2, True))

    def test_cycling_reserved_colours_does_not_redraw_the_map(self):
        """A palette changed only in the colours the game cycles (both games' KEEP) leaves the table and the
        view alone (Codex's review of #497 and its #524)."""
        from dsloader import ravlog

        for keep in (nighttint.CYCLED, ravlog.RAV_CYCLED):
            with self.subTest(keep=keep):
                gd = game(MIDNIGHT)
                nt = nighttint.NightTint(keep=keep)
                nt.update(gd, HDR, True, 1, 10.0)
                nt.update(gd, HDR, True, 1, 10.5)
                gd.guest.write(FAR * 16 + DAC + 3, bytes([9, 10, 11]))  # (only colour 1, cycled in both)
                gd.guest.writes.clear()
                nt.update(gd, HDR, True, 2, 11.0)
                nt.update(gd, HDR, True, 2, 11.5)
                self.assertEqual(gd.guest.writes, [])
                gd.guest.write(FAR * 16 + DAC + 100 * 3, bytes([60, 60, 60]))  # (a matched colour: a new table)
                gd.guest.writes.clear()
                nt.update(gd, HDR, True, 3, 12.0)
                nt.update(gd, HDR, True, 3, 12.5)
                self.assertTrue(any(at == HDR + 242 for at, _ in gd.guest.writes))

    def test_ptars_cave_keeps_its_colours(self):
        """Humbleton's map (the sequel's region 1): the forest at night, Ptar's cave in its west corner not
        (its floors, 132-177, from the region's map; Codex's review of #497)."""
        from dsloader import ravlog
        tiles = bytearray([40] * (128 * 98))
        for y in range(57):
            tiles[y * 128:y * 128 + 24] = bytes([140] * 24)
        maps = []
        nt = nighttint.NightTint(ravlog.RAV_CYCLED, ravlog.RAV_NIGHT_OFF, frozenset(), ravlog.FK_VIEW_REDRAW,
                                 lambda region: maps.append(region) or bytes(tiles), ravlog.RAV_NIGHT_OUTDOORS,
                                 ravlog.RAV_NIGHT_INDOOR)
        gd = game(MIDNIGHT, outdoors=False)
        gd.where = 0x01
        self.assertEqual(nt.wanted(gd, True), (0.36, 0.44, 0.74))  # (the forest, 73, 86)
        gd.pos = (20 * 16 + 8, 20 * 16 + 8)
        self.assertIsNone(nt.wanted(gd, True))  # (the cave, 20, 20)
        self.assertEqual(maps, [0x01])  # (read once)
        gd.where = 0x32  # (Tyr: all of it)
        self.assertIsNotNone(nt.wanted(gd, True))

    def test_a_town_s_roofed_floors_from_its_map(self):
        """Shattered Lands' maps with buildings (stealth.INDOOR_TILES) go by the region's map from its file, the
        game's own pointer being unset outside a fight; no map: the open ground's."""
        from dsloader import stealth
        floor = min(stealth.INDOOR_TILES[0x03])
        tiles = bytearray([1] * (128 * 98))
        tiles[10 * 128 + 10] = floor
        gd = game(MIDNIGHT, outdoors=False)
        gd.where, gd.pos = 0x03, (10 * 16, 10 * 16)
        self.assertIsNone(nighttint.NightTint(floor_map=lambda r: bytes(tiles)).wanted(gd, True))
        gd.pos = (11 * 16, 10 * 16)
        self.assertIsNotNone(nighttint.NightTint(floor_map=lambda r: bytes(tiles)).wanted(gd, True))
        gd.pos = (10 * 16, 10 * 16)
        self.assertIsNotNone(nighttint.NightTint(floor_map=lambda r: None).wanted(gd, True))
        gd.where = 0x06  # (not a map with open ground)
        self.assertIsNone(nighttint.NightTint(floor_map=lambda r: bytes(tiles)).wanted(gd, True))

    def test_region_files_found_in_either_case(self):
        """The two Loaders' map readers find RGNxx.GFF and rgnxx.gff alike (files.find_file, as the game's
        other files; Codex's review of #497): a lower-case name read as no map made a cave open ground."""
        import tempfile
        from unittest import mock
        from dsloader import dicelog, launch, ravager, ravlog
        for name, reader, finder in (
                ("rgn03.gff", lambda: dicelog.DiceLog._region_map(log, 3), (launch, "find_game_dir")),
                ("rgn001.gff", lambda: ravlog.RavDiceLog._rav_region_map(log, 1), (ravager, "find_dir"))):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                open(os.path.join(tmp, name), "wb").close()
                log = mock.Mock(game_dir=tmp)
                with mock.patch.object(finder[0], finder[1], lambda *a, **k: tmp), \
                        mock.patch.object(nighttint, "region_map", lambda path, chunk, region: path):
                    self.assertEqual(reader(), os.path.join(tmp, name))

    def test_the_real_maps(self):
        """With the games' files: Humbleton's cave square 20, 20 and its forest 73, 86; SL's region maps read."""
        from dsloader import ravlog, stealth
        wotr, sl = os.environ.get("DSUN_WOTR"), os.environ.get("DSUN_SL")
        if not (wotr or sl):
            self.skipTest("needs DSUN_WOTR or DSUN_SL")
        if wotr:
            m = nighttint.region_map(os.path.join(wotr, "RGN001.GFF"), "MAP ", 1)
            floors = ravlog.RAV_NIGHT_INDOOR[1]
            self.assertIn(m[20 * 128 + 20], floors)
            self.assertNotIn(m[86 * 128 + 73], floors)
            self.assertNotIn(m[83 * 128 + 73], floors)  # (the cave's mouth, from the forest)
        if sl:
            for region, floors in stealth.INDOOR_TILES.items():
                m = nighttint.region_map(os.path.join(sl, "RGN%02X.GFF" % region), "RMAP", region)
                self.assertTrue(m and any(t in floors for t in m), hex(region))


if __name__ == "__main__":
    unittest.main()
