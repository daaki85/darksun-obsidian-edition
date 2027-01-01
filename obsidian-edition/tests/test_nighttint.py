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
from functools import partial
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

TESTS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TESTS)
sys.path.insert(0, os.path.dirname(TESTS))

import test_dsclog_drawing as drawing  # noqa: E402
from dsloader import areapalette, nighttint, sunshade  # noqa: E402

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

    def test_fixture_uses_its_flame_and_requires_a_draw_entry(self):
        s = self.scene()
        thing = 48
        base, size, width, objects, count = ((0x67bb, 37, 0x13, 0x67b7, 0x264e) if self.ASM
                                             else (0x6694, 32, 0x12, 0x6690, 0x1f72))
        s.ds(base + thing * size + 3, struct.pack("<HH", 1035, 527))
        s.ds(base + thing * size + width, bytes([10]))
        s.ds(objects, struct.pack("<HH", 0, 0x5000))
        s.ds(count, struct.pack("<H", 1))
        s.mu.mem_write(0x50000, struct.pack("<HHBBH", 1037, 554, 0, 0, thing))
        profiles = bytearray(nighttint.worldlights.EMPTY)
        profiles[2*thing:2*thing+2] = bytes([4, 3])
        put_tail(s, "world_profiles", bytes(profiles), self.ASM)
        put_tail(s, "world_on", bytes([1]), self.ASM)
        put_tail(s, "light_tables", b"".join(bytes([v])*256 for v in range(1, 6)), self.ASM)
        self.run_site(s, 4)
        self.assertEqual(s.screen()[30*320+40], 3)  # (a wick's core: the brightest firelight since 2026-12-08)
        s.fill()
        before = s.screen()
        s.ds(count, bytes(2))
        self.run_site(s, 4)
        self.assertEqual(s.screen()[30*320+40], table()[before[30*320+40]])

    def test_isles_fixture_cores(self):
        s = self.scene()
        thing = 48
        base, size, width, objects, count = ((0x67bb, 37, 0x13, 0x67b7, 0x264e) if self.ASM
                                             else (0x6694, 32, 0x12, 0x6690, 0x1f72))
        s.ds(base + thing * size + 3, struct.pack("<HH", 1035, 527))
        s.ds(base + thing * size + width, bytes([10]))
        s.ds(objects, struct.pack("<HH", 0, 0x5000))
        s.ds(count, struct.pack("<H", 1))
        s.mu.mem_write(0x50000, struct.pack("<HHBBH", 1037, 554, 0, 0, thing))
        rules = nighttint.worldlights.RAV if self.ASM else nighttint.worldlights.SL
        for picture, expected in ((8100, 3), (8101, 3), (8102, 5)):
            kind, depth = rules[picture]
            profiles = bytearray(nighttint.worldlights.EMPTY)
            profiles[2*thing:2*thing+2] = bytes([kind, depth])
            put_tail(s, "world_profiles", bytes(profiles), self.ASM)
            put_tail(s, "world_on", bytes([1]), self.ASM)
            put_tail(s, "light_tables", b"".join(bytes([v])*256 for v in range(1, 6)), self.ASM)
            s.fill()
            self.run_site(s, 4)
            self.assertEqual(s.screen()[(27+depth)*320+40], expected)

    def test_carrier_light_in_a_clipped_page(self):
        s = self.scene()
        rav = self.ASM is not None
        obj_list, count = (0x67b7, 0x264e) if rav else (0x6690, 0x1f72)
        s.ds(obj_list, struct.pack("<HH", 0, 0x5000))
        s.ds(count, struct.pack("<H", 1))
        s.mu.mem_write(0x50000, struct.pack("<HHBBH", 1040, 538, 0, 0, 2))
        put_tail(s, "light_equipment", bytes((0, 0, 1, 0)), self.ASM)
        put_tail(s, "light_tables", b"".join(bytes([v])*256 for v in range(1, 6)), self.ASM)
        before = s.screen()
        self.run_site(s, 4)
        after = s.screen()
        for x, y, level in [(40, 30, 3), (55, 30, 2), (65, 30, 1)]:
            self.assertEqual(after[320*y+x], level)
        self.assertEqual(after[30*320+80], before[30*320+80])

    def test_overlapping_coin_and_torch_keep_the_brighter_band(self):
        s = self.scene()
        obj_list, count = (0x67b7, 0x264e) if self.ASM else (0x6690, 0x1f72)
        s.ds(obj_list, struct.pack("<HH", 0, 0x5000))
        s.ds(count, struct.pack("<H", 2))
        if self.ASM:
            s.ds(0x67bb + 0x25 + 1, struct.pack("<H", 1))
        # Coin at x=40, torch at x=69. Each centre falls in the other's outer area or beyond.
        s.mu.mem_write(0x50000, struct.pack("<HHHHHHHH", 1040, 538, 0, 0, 1069, 538, 0, 1))
        put_tail(s, "light_equipment", bytes((3, 1, 0, 0)), self.ASM)
        put_tail(s, "light_tables", b"".join(bytes([v]) * 256 for v in range(1, 6)), self.ASM)
        self.run_site(s, 4)
        row = s.screen()[30 * 320:31 * 320]
        self.assertEqual((row[40], row[69]), (5, 3))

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
    """Wake of the Ravager's NIGHT_SITE (DSCLOG2, site 128), the same cases: its FLOOR_ON (29EAh), its page
    routines' tables (PAGES_SEG 0BF3h past its load segment)."""
    ASM = os.path.join(os.path.dirname(TESTS), "dos", "dsclog2.asm")
    FLOOR_ON = 0x29EA
    PAGES = ((drawing.GAME_DS - 0x47E0 + 0x0BF3) & 0xFFFF) * 16

    def test_only_a_moving_carrier_extends_the_native_damage(self):
        # The native loop leaves its pointer at the end of the moved-sprite array.
        # One ordinary actor is far to the right. Its bounds must not grow.
        s = self.scene()
        frame = drawing.SS * 16 + 0x1000
        s.mu.mem_write(frame - 4, struct.pack("<HH", 20, 0x6000))
        s.mu.mem_write(frame + 6, struct.pack("<HHHH", 1000, 500, 3, 2))
        s.mu.mem_write(0x60000, struct.pack("<5H5H", 1100, 550, 24, 32, 2, 1280, 620, 24, 34, 7))
        s.ds(0x67bb + 2 * 0x25 + 10, struct.pack("<HH", 1144, 584))
        s.mu.mem_write(drawing.TSR * 16 + s.sym["fig_shadows"], bytes(2))
        for equipped, expected in ((0, (154, 50, 303, 100)), (3, (154, 0, 303, 40))):
            with self.subTest(equipped=equipped):
                s.mu.mem_write(frame - 18, struct.pack("<4H", 154, 50, 303, 100))
                put_tail(s, "light_equipment", bytes((0, 0, equipped, 0)), self.ASM)
                sp = 0x700
                s.mu.mem_write(drawing.SS * 16 + sp, struct.pack("<HHH", UNTIL, drawing.CALLER, 0x202))
                s.run(s.sym["fig_wide_all"], UNTIL, sp)
                self.assertEqual(struct.unpack("<4H", s.mu.mem_read(frame - 18, 8)), expected)

    def test_stale_party_index_cannot_light_another_figure(self):
        s = self.scene()
        s.ds(0x67b7, struct.pack("<HH", 0, 0x5000))
        s.ds(0x264e, struct.pack("<H", 1))
        s.mu.mem_write(0x50000, struct.pack("<HHHH", 1045, 547, 0, 7))
        self.run_site(s, 4)
        ambient = s.screen()
        put_tail(s, "light_equipment", bytes((1, 0, 0, 0)), self.ASM)
        for index in (0, 0xffff):
            with self.subTest(index=index):
                s.fill()
                s.ds(0x67bb + 1, struct.pack("<H", index))
                self.run_site(s, 4)
                self.assertEqual(s.screen(), ambient)

    def test_single_carrier_matches_falloff_on_every_vga_plane(self):
        s = self.scene()  # Reuse the cached stamp through moves and equipment changes.
        clip = (17, 20, 78, 59)
        for kind, radii, levels in ((1, (30, 20, 9), (1, 2, 3)),
                                    (2, (44, 29, 14), (1, 2, 3)),
                                    (3, (60, 42, 22), (1, 4, 5))):
            for cx, cy in ((45, 39), (-2, 22), (85, 66)):
                with self.subTest(kind=kind, centre=(cx, cy)):
                    s.fill()
                    for field, value in zip((0x404, 0x604, 0x804, 0xA04), clip):
                        s.mu.mem_write(self.PAGES + 8 + field, struct.pack("<H", value))
                    s.ds(0x67b7, struct.pack("<HH", 0, 0x5000))
                    s.ds(0x264e, struct.pack("<H", 1))
                    s.mu.mem_write(0x50000, struct.pack("<HHHH", 1000 + cx, 508 + cy, 0, 0))
                    put_tail(s, "light_equipment", bytes((kind, 0, 0, 0)), self.ASM)
                    put_tail(s, "light_tables", b"".join(bytes([i]) * 256 for i in range(1, 6)), self.ASM)
                    expected = bytearray(s.screen())
                    ambient = table()
                    for y in range(clip[1], clip[3] + 1):
                        dy = abs(y - cy)
                        for x in range(clip[0], clip[2] + 1):
                            pixel = y * 320 + x
                            colour = ambient[expected[pixel]]
                            for radius, level in zip(radii, levels):
                                if dy < radius and abs(x - cx) <= min(radius - dy // 2, 2 * (radius - dy)):
                                    colour = level
                            expected[pixel] = colour
                    self.run_site(s, 4)
                    self.assertEqual(s.screen(), bytes(expected))


class CarrierPriorityTests(unittest.TestCase):
    def test_widest_equipped_light_wins_in_any_inventory_order(self):
        from dsloader import game, lightart, torchfuel
        gd = Mock()
        gd.combatant_creature.side_effect = (lambda thing: 0 if thing == 0 else None)
        gd.creature.return_value = bytes(game.CREATURE_STATUS + 1)
        equipment = []
        for obj, slot in ((lightart.TORCH, 10), (lightart.LANTERN, 55), (lightart.COIN, 8)):
            rec = bytearray(game.ITEM_SIZE)
            struct.pack_into("<h", rec, 0, -obj)
            rec[game.ITEM_SLOT] = slot
            rec[torchfuel.CHARGES] = 1
            equipment.append((0, rec, None))
        for count in range(1, 4):
            for order in permutations(equipment[:count]):
                gd._worn.return_value = order
                self.assertEqual(nighttint.carriers(gd, 0), bytes((count, 0, 0, 0)))


class LitThingsTests(unittest.TestCase):
    def test_who_stands_in_a_light(self):
        """worldlights.lit_things (Daaki's 2026-12-08: a lit target is shot without the dark's -2): a combatant
        inside a party light's or a map light's outer octagon, the bearer itself too; one outside, or a thing
        that is no combatant, not."""
        from dsloader import targeting, worldlights
        size = targeting.MAP_THING_SIZE
        data = bytearray(worldlights.COUNT * size)

        def put(thing, feet=None, left_top=None, width=0):
            at = thing * size
            if feet:
                struct.pack_into("<hh", data, at + targeting.MAP_FEET, *feet)
            if left_top:
                struct.pack_into("<hh", data, at + 3, *left_top)
                data[at + 0x12] = width
        put(0, feet=(100, 108))                      # (a torch bearer: its light centred at (100, 100))
        put(5, feet=(125, 108))                      # (25 across: inside the torch's 30)
        put(6, feet=(135, 108))                      # (35 across: outside)
        put(7, feet=(400, 300))                      # (beside the brazier's centre)
        put(8, feet=(100, 120))                      # (inside the torch's pool, but no combatant)
        put(40, left_top=(390, 280), width=20)       # (a brazier: kind 1, its flame 12 below the top)
        world = bytearray(worldlights.EMPTY)
        world[80:82] = bytes((1, 12))
        gd = Mock()
        gd.ds = 0
        gd.guest.read.side_effect = lambda at, n: bytes(data[at - targeting.MAP_THINGS:][:n])
        gd.combatants.return_value = {0: 0, 5: 9, 6: 10, 7: 11}
        lit = worldlights.lit_things(gd, False, bytes(world), bytes((1, 0, 0, 0)))
        self.assertEqual(lit, {0, 5, 7})
        marked = worldlights.with_lit(bytes(world), lit)
        self.assertEqual((marked[0], marked[10], marked[12], marked[14], marked[80]), (0x80, 0x80, 0, 0x80, 1))
        self.assertEqual(worldlights.lit_things(gd, False, worldlights.EMPTY, bytes(4)), set())
        # As far as the Player's Handbook says, where the program draws it so: the torch 48 dots, a campfire 112, the coin 192.
        lit = partial(worldlights.lit_things, gd, False, bytes(world), book=True)
        self.assertEqual(lit(bytes((1, 0, 0, 0))), {0, 5, 6, 7})
        put(7, feet=(300, 300))                      # (100 from the fire)
        self.assertEqual(lit(bytes((1, 0, 0, 0))), {0, 5, 6})
        struct.pack_into("<H", data, 40 * size + 0x18, 158)
        self.assertEqual(lit(bytes((1, 0, 0, 0))), {0, 5, 6, 7})
        put(6, feet=(290, 108))
        self.assertEqual(lit(bytes((1, 0, 0, 0))), {0, 5, 7})
        self.assertEqual(lit(bytes((3, 0, 0, 0))), {0, 5, 6, 7})
        # Nobody behind a wall or a shut door stands in the light; an opened door, a window or a table lets it through.
        from dsloader import squares
        walls = bytearray(squares.MAP_W * squares.MAP_H)
        put(6, feet=(200, 108))
        for row in range(squares.MAP_H):
            walls[row * squares.MAP_W + 9] = 0xC0
        coin = partial(lit, bytes((3, 0, 0, 0)))
        self.assertEqual((coin(walls=bytes(walls)), coin()), ({0, 5, 7}, {0, 5, 6, 7}))     # (7 has the campfire beside it)
        for way in (0, 0x40, 0x60):
            walls[6 * squares.MAP_W + 9] = way
            self.assertEqual(coin(walls=bytes(walls)), {0, 5, 6, 7})
        # The darkness lantern's dark is as wide as ever, and the wider coin cancels more of it.
        dark = partial(worldlights.dark_things, gd, False, worldlights.EMPTY, book=True)
        put(1, feet=(280, 108))
        self.assertEqual(dark(bytes((6, 0, 0, 0))), {0, 5})
        self.assertEqual(dark(bytes((6, 3, 0, 0))), set())
        self.assertEqual(worldlights.dark_things(gd, False, worldlights.EMPTY, bytes((6, 3, 0, 0))), {0, 5})


class WallTests(unittest.TestCase):
    def test_a_light_and_the_walls_round_it(self):
        from dsloader import squares, worldlights
        walls = bytearray(squares.MAP_W * squares.MAP_H)
        for col in range(10, 31):
            walls[20 * squares.MAP_W + col] = 0xC0
        sees = partial(worldlights.sees, bytes(walls))
        self.assertTrue(sees((328, 360), (400, 380)))       # (the same side)
        self.assertFalse(sees((328, 360), (328, 300)))      # (through the wall)
        self.assertTrue(sees((100, 360), (100, 300)))       # (past its end)
        self.assertTrue(sees((328, 328), (328, 380)))       # (a torch on the wall shines before it, not behind)
        self.assertFalse(sees((328, 328), (328, 300)))
        self.assertTrue(sees((328, 360), (328, 360)))
        self.assertTrue(sees((5, 5), (2040, 5)))            # (the map's edge)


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

    def leader_square(self):
        return tuple(v >> 4 for v in self.pos)

    def combatant_creature(self, thing):
        return None

    def combatants(self):
        return {}


MIDNIGHT = 16 * 3600  # (the clock's 0 is 08:00 to the light: game.CLOCK_START)
HDR, TAIL, NIGHT, FAR, DAC = 0x10000, 0x2000, 0x40, 0x3000, 0x100


def game(seconds, outdoors=True):
    gd = Game(seconds, outdoors, 0x02 if outdoors else 0x28)  # (open desert; a roofed map)
    m = gd.guest
    m.write(HDR + nighttint.TSR_TAIL_SEG, struct.pack("<H", TAIL))
    m.write(HDR + nighttint.TSR_NIGHT_OFF, struct.pack("<H", NIGHT))
    m.write(TAIL * 16 + NIGHT - len(nighttint.MARK), nighttint.MARK)
    m.write(HDR + 142, struct.pack("<H", FAR))
    m.write(HDR + 238, struct.pack("<H", DAC))
    m.write(FAR * 16 + DAC, bytes((i * 7 + k * 13) % 64 for i in range(256) for k in range(3)))
    m.writes.clear()
    return gd


class HelperMarkTests(unittest.TestCase):
    def test_the_marks_where_the_loader_looks(self):
        """Both helpers as they ship have every mark the Loader asks for before it writes a light: the lanterns'
        and torches' right before the night's (2026-12-23: a table put between the two left every lamp of
        Shattered Lands dark), the world's lights', the darkness lantern's and the small
        lights' (gearlight.py) behind them."""
        for name in ("DSCLOG.EXE", "DSCLOG2.EXE"):
            with self.subTest(helper=name), open(os.path.join(drawing.DOS, name), "rb") as f:
                data = f.read()
                at = data.find(b"LIGHTNIGHT") + 10
                self.assertGreaterEqual(at, 10, "no LIGHTNIGHT")
                self.assertEqual(data[at + nighttint.LIGHT_BYTES:][:4], b"WLD1")
                self.assertEqual(data[at + nighttint.DARK_AT:][:4], b"DARK")
                self.assertEqual(data[at + nighttint.COOL_AT:][:4], b"COOL")


class LoaderTests(unittest.TestCase):
    def test_dead_carrier_extinguishes_the_native_pool_with_lantern_still_worn(self):
        from dsloader import game as layout, lightart, rings

        gd = game(MIDNIGHT)
        creature = bytearray(layout.CREATURE_SIZE)
        item = bytearray(layout.ITEM_SIZE)
        struct.pack_into("<h", item, 0, -lightart.LANTERN)
        item[layout.ITEM_SLOT] = layout.LIGHT_SLOT
        gd.combatant_creature = lambda thing: 0 if thing == 0 else None
        gd.creature = lambda member: creature
        gd._worn = lambda member: [(40, item, None)]
        gd.guest.write(TAIL * 16 + NIGHT - 10, b"LIGHTNIGHT")
        nt = nighttint.NightTint()
        for tick, (status, expected) in enumerate(((1, 2), (rings.STATUS_DEAD, 0), (1, 2))):
            creature[layout.CREATURE_STATUS] = status
            nt.update(gd, HDR, True, 1, tick)
            self.assertEqual(self.at(gd, nighttint.LIGHT_BYTES)[-4:], bytes((expected, 0, 0, 0)))

    def test_last_night_s_lit_forgotten_by_day(self):
        """Who stood in a light at night is no longer marked lit by day (the 2026-12-12 audit: the set was
        kept, and its LIT bits written into the empty world profiles)."""
        gd = game(4 * 3600)  # (12:00)
        gd.guest.write(TAIL * 16 + NIGHT - 10, b"LIGHTNIGHT")
        nt = nighttint.NightTint()
        nt.lit = {3}
        nt.update(gd, HDR, True, 1, 1.0)
        self.assertEqual(nt.lit, set())

    def test_the_light_stays_on_while_it_changes(self):
        """A new table, hour or lamp goes in with the night pass on: what the game draws meanwhile is never in daylight
        (Codex's playtest of 3.0.8 filmed it once, in a night fight). Off only when the light itself goes."""
        gd = game(MIDNIGHT)
        gd.guest.write(TAIL * 16 + NIGHT - 10, b"LIGHTNIGHT")
        gd.guest.write(TAIL * 16 + NIGHT + nighttint.LIGHT_BYTES, b"WLD1")
        nt = nighttint.NightTint()
        on, world = TAIL * 16 + NIGHT, TAIL * 16 + NIGHT + nighttint.LIGHT_BYTES + 4
        with patch.object(nighttint.worldlights, "profiles", return_value=nighttint.worldlights.EMPTY) as profiles, \
                patch.object(nighttint.worldlights, "lit_things", return_value=set()):
            nt.update(gd, HDR, True, 1, 1.0)
            self.assertEqual(gd.guest.read(on, 1), b"\1")
            for tick, kind in enumerate((1, 2, 1), 2):
                profiles.return_value = bytes((kind, 8)) + nighttint.worldlights.EMPTY[2:]
                gd.guest.write(FAR * 16 + DAC, bytes((tick * 9 + i) % 64 for i in range(768)))
                before = self.at(gd, 257)
                gd.guest.writes.clear()
                nt.update(gd, HDR, True, tick, float(tick))
                self.assertNotEqual(self.at(gd, 257), before)
                self.assertNotIn((on, b"\0"), gd.guest.writes)
                self.assertNotIn((world, b"\0"), gd.guest.writes)
                self.assertEqual(gd.guest.read(world, 1), b"\1")
        nt.update(gd, HDR, False, 5, 9.0)
        self.assertEqual(gd.guest.read(on, 1), b"\0")

    def test_recompiled_told_the_light(self):
        """Dark Sun Recompiled is told the hour's light once for each light, and nothing is written without its mark."""
        at, size = nighttint.EXACT_AT, nighttint.EXACT_SIZE
        for marked in (False, True):
            gd = game(MIDNIGHT)
            gd.guest.write(TAIL * 16 + NIGHT - 10, b"LIGHTNIGHT")
            if marked:
                gd.guest.write(at, nighttint.EXACT_MARK)
            gd.guest.writes.clear()
            nt = nighttint.NightTint()
            for tick in range(3):
                nt.update(gd, HDR, True, 1, float(tick))
            told = [data for where, data in gd.guest.writes if where == at]
            self.assertEqual(told, [nighttint.exact_record((0.36, 0.44, 0.74))] if marked else [])
        self.assertEqual(told[0][:11], b"LIT1" + struct.pack("<B3H", 1, 360, 440, 740))
        self.assertEqual(told[0][11], sum(told[0][:11]) & 255)
        nt.update(gd, HDR, False, 1, 4.0)  # (the option off: the colours as they are)
        self.assertEqual(gd.guest.read(at, size), nighttint.exact_record(None))

    def test_recompiled_told_the_light_across_the_wall(self):
        """On a map with houses the program is told the street's light while the party is in one, and the houses' from the
        street, only where it asks; at dusk too, when the rooms are as by day. A map of one kind has no other light."""
        from dsloader import stealth
        at, day = nighttint.OTHER_AT, nighttint.game.DAY
        tiles = bytearray([1] * (128 * 98))
        tiles[10 * 128 + 10] = min(stealth.INDOOR_TILES[0x03])
        night, dusk = nighttint.light(0), nighttint.light(int(17.5 * 3600))
        for seconds, col, rgb, other in (
                (MIDNIGHT, 10, nighttint.INDOOR_NIGHT, (nighttint.SKYS, night)),
                (MIDNIGHT, 11, night, (nighttint.HOUSES, nighttint.INDOOR_NIGHT)),
                (int(9.5 * 3600), 10, (1., 1., 1.), (nighttint.SKYS, dusk)),
                (int(9.5 * 3600), 11, dusk, (nighttint.HOUSES, (1., 1., 1.))),
                (2 * 3600, 10, None, None)):  # (10:00: both as drawn)
            for marked in (True, False):
                with self.subTest(seconds=seconds % day, col=col, marked=marked):
                    gd = game(seconds, outdoors=False)
                    gd.where, gd.pos = 0x03, (col * 16, 10 * 16)
                    gd.guest.write(TAIL * 16 + NIGHT - 10, b"LIGHTNIGHT")
                    gd.guest.write(nighttint.EXACT_AT, nighttint.EXACT_MARK)
                    if marked:
                        gd.guest.write(at, nighttint.OTHER_MARK)
                    gd.guest.writes.clear()
                    nt = nighttint.NightTint(floor_map=lambda r: bytes(tiles))
                    for tick in range(3):
                        nt.update(gd, HDR, True, 1, float(tick))
                    told = [data for where, data in gd.guest.writes if where == at]
                    self.assertEqual(told, [nighttint.other_record(other)] if marked else [])
                    if marked:
                        self.assertEqual(gd.guest.read(nighttint.EXACT_AT, nighttint.EXACT_SIZE), nighttint.exact_record(rgb))
        gd = game(MIDNIGHT)
        gd.guest.write(at, nighttint.OTHER_MARK)
        nt = nighttint.NightTint()
        nt.update(gd, HDR, True, 1, 0.0)
        self.assertEqual(gd.guest.read(at, nighttint.EXACT_SIZE), nighttint.other_record(None))

    def test_recompiled_told_the_hour(self):
        """The hour for its shadows, by day too, only where the program asks; none with Day and night off."""
        at = sunshade.RECORD_AT
        for marked in (False, True):
            gd = game(MIDNIGHT)
            if marked:
                gd.guest.write(at, sunshade.RECORD_MARK)
            gd.guest.writes.clear()
            nt = nighttint.NightTint()
            for tick in range(3):
                nt.update(gd, HDR, True, 1, float(tick))
            told = [data for where, data in gd.guest.writes if where == at]
            self.assertEqual(told, [sunshade.record(gd.game_time())] if marked else [])
        nt.update(gd, HDR, False, 1, 4.0)
        self.assertEqual(gd.guest.read(at, sunshade.RECORD_SIZE), sunshade.record(None))

    def test_the_rules_follow_recompiled_s_wider_light(self):
        """Who stands in a light goes by the Player's Handbook's reaches only while the program says it draws them."""
        for says in (b"", b"BOOK", bytes(4)):
            gd = game(MIDNIGHT)
            gd.guest.write(TAIL * 16 + NIGHT - 10, b"LIGHTNIGHT")
            gd.guest.write(TAIL * 16 + NIGHT + nighttint.LIGHT_BYTES, b"WLD1")
            gd.guest.write(nighttint.BOOK_AT, says)
            with patch.object(nighttint.worldlights, "profiles", return_value=nighttint.worldlights.EMPTY), \
                    patch.object(nighttint.worldlights, "lit_things", return_value=set()) as lit:
                nighttint.NightTint().update(gd, HDR, True, 1, 1.0)
            self.assertEqual(lit.call_args.args[-2:], (says == b"BOOK", b""))

    def test_walls_stop_the_light_only_while_the_program_says_so(self):
        for says, book in ((b"WALL", b"BOOK"), (bytes(4), b"BOOK"), (b"WALL", bytes(4))):
            gd = game(MIDNIGHT)
            gd.guest.write(TAIL * 16 + NIGHT - 10, b"LIGHTNIGHT")
            gd.guest.write(TAIL * 16 + NIGHT + nighttint.LIGHT_BYTES, b"WLD1")
            gd.guest.write(nighttint.BOOK_AT, book)
            gd.guest.write(nighttint.WALLS_AT, says)
            with patch.object(nighttint.worldlights, "profiles", return_value=nighttint.worldlights.EMPTY), \
                    patch.object(nighttint.squares, "walk_map", return_value=b"the map"), \
                    patch.object(nighttint.worldlights, "lit_things", return_value=set()) as lit:
                nighttint.NightTint().update(gd, HDR, True, 1, 1.0)
            self.assertEqual(lit.call_args.args[-1], b"the map" if says + book == b"WALLBOOK" else b"")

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

    def test_no_colour_stays_out_of_the_night(self):
        """Orange sand and pure green turn with the ground round them: a blue is there at midnight, none at dusk,
        and a colour with a blue of its own is as it was."""
        dac = bytearray(768)
        colours = {40: (50, 29, 0), 41: (0, 38, 0), 42: (30, 30, 40),           # sand, leaves, silt
                   60: (18, 13, 0), 61: (0, 17, 0), 62: (11, 13, 30), 63: (18, 13, 16), 64: (0, 17, 13)}
        for i, c in colours.items():
            dac[i * 3:i * 3 + 3] = bytes(c)
        midnight = nighttint.night_table(bytes(dac), nighttint.light(0))
        self.assertEqual([midnight[i] for i in (40, 41, 42)], [63, 64, 62])
        dusk = nighttint.night_table(bytes(dac), (0.36, 0.44, 0.36))
        self.assertEqual([dusk[i] for i in (40, 41)], [60, 61])

    def test_yellow_green_grass_turns_as_the_trees_do(self):
        """The sequel's grass, red and green nearly alike, goes to the trees' blue-green and not to gray; yellow doesn't."""
        dac = bytearray(768)
        colours = {40: (18, 20, 0), 41: (29, 35, 0), 42: (50, 50, 0),            # grass, bushes, gold
                   60: (8, 8, 8), 61: (13, 13, 13), 62: (0, 11, 11), 63: (0, 16, 16), 64: (22, 22, 27)}
        for i, c in colours.items():
            dac[i * 3:i * 3 + 3] = bytes(c)
        midnight = nighttint.night_table(bytes(dac), nighttint.light(0))
        self.assertEqual([midnight[i] for i in (40, 41, 42)], [62, 63, 64])
        by_day = nighttint.night_table(bytes(dac), (1.0, 1.0, 1.0))
        self.assertEqual([by_day[i] for i in (40, 41)], [40, 41])

    def test_still_ground_stays_still_and_a_ripple_whole(self):
        """Shattered Lands moves 224-239 too, in colours of each area's own: ground given one would pulse, and a run
        with some of its colours moved together or stopped would flicker."""
        from dsloader import ravlog
        ripples = set(range(224, 240))
        dac = bytearray(768)
        for i, value in ((40, 40), (50, 30), (60, 18), *((i, 34 + i % 8) for i in ripples)):
            dac[3*i:3*i+3] = bytes([value] * 3)
        dac, mild = bytes(dac), (0.95, 0.95, 0.95)
        tab = nighttint.night_table(dac, mild)
        self.assertEqual(tab[40], 40)  # (a ripple's 38 is the light's own shade: nearer)
        self.assertEqual({i: tab[i] for i in ripples}, {i: i for i in ripples})
        self.assertIn(nighttint.night_table(dac, mild, ravlog.RAV_CYCLED)[40], ripples)  # (still in the sequel)
        dark = nighttint.night_table(dac, nighttint.light(0))
        self.assertFalse({dark[i] for i in ripples} & ripples)
        for tables in (nighttint.light_tables(dac, mild, nighttint.CYCLED),
                       nighttint.dark_tables(dac, mild, nighttint.CYCLED)):
            for k in range(0, len(tables), 256):
                self.assertFalse({tables[k + i] for i in range(256) if i not in ripples} & ripples)
        dark = nighttint.dark_tables(dac, mild, nighttint.CYCLED)
        self.assertFalse(set(dark) & ripples)  # (a darkness lantern dims a ripple too, which then stands still)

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
        for args in ((1 * 3600, True, True, 1), (1 * 3600, False, True, 1), (MIDNIGHT, True, False, 1),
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

    def test_open_fields_and_pens_follow_the_clock(self):
        gd = game(MIDNIGHT, outdoors=False)
        self.assertEqual(nighttint.NightTint().wanted(gd, True), nighttint.INDOOR_NIGHT)
        for region in (0x06, 0x26, 0x29):
            with self.subTest(region=region):
                gd.where = region
                self.assertEqual(nighttint.NightTint().wanted(gd, True), nighttint.light(0))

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

    def test_an_area_come_into_has_its_own_palette_s_table_before_it_is_drawn(self):
        """The table made as the area loads, from its palette's file: DSCLOG's copy is still the last area's until
        the new one is on the screen (the City of Draj's sand came up bright pink, 2026-12-23)."""
        gd = game(MIDNIGHT)
        old = gd.guest.read(FAR * 16 + DAC, 768)
        new = bytes((i * 11 + k * 29) % 64 for i in range(256) for k in range(3))
        asked = []

        def palette(region):
            asked.append(region)
            return {0x02: old, 0x03: new}.get(region)
        nt = nighttint.NightTint(area_palette=areapalette.AreaPalette(palette))
        nt.update(gd, HDR, True, 1, 10.0)
        gd.where = 0x03  # (DSCLOG has read no palette since)
        nt.update(gd, HDR, True, 1, 10.25)

        def table(colours):
            cut = b"".join(bytes(3) if i in nighttint.CYCLED else colours[3 * i:3 * i + 3] for i in range(256))
            return b"\x01" + nighttint.night_table(cut, nighttint.light(0))
        self.assertNotEqual(table(old), table(new))
        self.assertEqual(self.at(gd, 257), table(new))
        nt.update(gd, HDR, True, 1, 11.0)  # (the view drawn again, then nothing more, DSCLOG's palettes read or not)
        gd.guest.writes.clear()
        nt.update(gd, HDR, True, 2, 12.0)
        nt.update(gd, HDR, True, 3, 13.0)
        self.assertEqual(gd.guest.writes, [])
        # On the screen, colours the area cycles beyond KEEP are followed (the mosaic museum's portal, 32-36).
        turned = new[:96] + new[108:111] + new[96:108] + new[111:]
        gd.guest.write(FAR * 16 + DAC, turned)
        nt.update(gd, HDR, True, 4, 13.5)
        self.assertEqual(self.at(gd, 257), table(turned))
        self.assertNotEqual(table(turned), table(new))
        self.assertEqual(asked, [0x02, 0x03])
        gd.where = 0x04  # (no palette to read: DSCLOG's copy, once it has been read again)
        gd.guest.write(FAR * 16 + DAC, old)
        nt.update(gd, HDR, True, 5, 14.0)
        self.assertEqual(self.at(gd, 257), table(old))

    def test_lava_glows_at_night_whichever_step_its_colours_are_at(self):
        """Wake of the Ravager's Volcano: 40 to 47 are lava there and cycle. At night they stay as they are, and a step of
        the cycle changes nothing in the table (it was made anew every second, and the wide map followed in patches).
        Magic darkness covers them, and in an area where they are plain ground the night does."""
        wake = frozenset(range(32))
        lava = bytes((53, 23, 0, 52, 21, 0, 51, 19, 0, 51, 17, 0, 51, 19, 0, 52, 21, 0, 53, 23, 1, 54, 26, 1))
        rest = bytes((i * 3 + k) % 48 for i in range(256) for k in range(3))
        volcano, plain = rest[:120] + lava + rest[144:], rest
        turned = rest[:120] + lava[3:] + lava[:3] + rest[144:]
        run = range(40, 48)
        self.assertEqual(nighttint.lava(volcano, wake), [tuple(run)])
        self.assertEqual(nighttint.lava(plain, wake), [])
        midnight = nighttint.light(0)
        table = nighttint.night_table(volcano, midnight, wake)
        self.assertEqual([table[i] for i in run], list(run))
        self.assertFalse({table[i] for i in range(256) if i not in run} & set(run))
        self.assertEqual(table, nighttint.night_table(turned, midnight, wake))
        self.assertNotEqual([nighttint.night_table(plain, midnight, wake)[i] for i in run], list(run))
        dark = nighttint.night_table(volcano, tuple(v * 0.5 for v in midnight), wake)
        self.assertFalse({dark[i] for i in run} & set(run))

    def test_a_fade_inside_an_area_is_not_its_palette(self):
        """The mine car's ride fades to black and back in one area: read then, every colour was the first one."""
        from dsloader import areapalette
        own = bytes(i * 7 % 64 for i in range(768))
        screen = [own]
        area = areapalette.AreaPalette(lambda region: own)
        self.assertIsNone(area.ahead(0x39, 1, lambda: screen[0]))
        for palettes, light in ((2, 0.5), (3, 0), (4, 0.6)):
            screen[0] = bytes(int(v * light) for v in own)
            self.assertEqual(area.ahead(0x39, palettes, lambda: screen[0]), own)
        screen[0] = own[96:108] + own[:96] + own[108:]  # (and in again, some of its colours cycled on)
        self.assertIsNone(area.ahead(0x39, 5, lambda: screen[0]))

    def test_a_region_s_palette_from_the_loader_s_copy_first(self):
        from dsloader import dicelog, launch, ravlog
        from test_core import build_gff

        ours, theirs = bytes([1, 2, 3]) * 256, bytes([4, 5, 6]) * 256
        with TemporaryDirectory() as dos, TemporaryDirectory() as folder:
            for reader, owner, lookup, name, region in (
                (dicelog.DiceLog._region_palette, launch, "find_game_dir", "GPLDATA.GFF", 46),
                (ravlog.RavDiceLog._region_palette, ravlog.ravager, "find_dir", "RGN02E.GFF", 46),
            ):
                with self.subTest(name=name), patch.object(owner, lookup, return_value=folder), \
                        patch.object(launch, "DOS_DIR", dos):
                    log = Mock(game_dir=folder)
                    self.assertIsNone(reader(log, region))
                    Path(folder, name.lower()).write_bytes(build_gff({("PAL ", region): theirs}))
                    self.assertEqual(reader(log, region), theirs)
                    Path(dos, name).write_bytes(build_gff({("PAL ", region): ours}))
                    self.assertEqual(reader(log, region), ours)
                    Path(dos, name).write_bytes(b"GFFI, cut short")
                    self.assertEqual(reader(log, region), theirs)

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
        palette = bytearray(guest.read(FAR * 16 + DAC, 768))
        for i in ravlog.RAV_CYCLED:
            palette[3*i:3*i+3] = bytes(3)
        for x, y, rgb in ((73, 86, nighttint.light(0)), (20, 20, nighttint.INDOOR_NIGHT)):
            with self.subTest(square=(x, y)):
                guest.write(base + ravlog.RAV_POSITIONS, struct.pack("<HH", x * 16, y * 16))
                log._night_pass(10.0)
                self.assertEqual(guest.read(TAIL * 16 + NIGHT, 1), b"\x01")
                self.assertEqual(guest.read(TAIL * 16 + NIGHT + 1, 256),
                                 nighttint.night_table(bytes(palette), rgb, ravlog.RAV_CYCLED))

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
        self.assertEqual(nt.wanted(gd2, True), nighttint.INDOOR_NIGHT)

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

    def test_ptars_cave_gets_the_warm_indoor_light(self):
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
        self.assertEqual(nt.wanted(gd, True), nighttint.INDOOR_NIGHT)  # (the cave, 20, 20)
        self.assertEqual(maps, [0x01])  # (read once)
        gd.where = 0x32  # (Tyr: all of it)
        self.assertIsNotNone(nt.wanted(gd, True))

    def test_tyr_office_door_and_open_market(self):
        from dsloader import ravlog
        gd = game(MIDNIGHT)
        gd.where = 0x32
        nt = nighttint.NightTint(outdoors=ravlog.RAV_NIGHT_OUTDOORS, buildings=ravlog.TYR_BUILDINGS)
        for x, y, indoor in ((73, 86, False), (80, 85, False), (81, 85, True),
                             (85, 85, True), (19, 56, False),
                             (93, 16, True), (93, 18, True), (93, 29, True), (93, 33, False),  # (the templars' hall)
                             (8, 75, True), (18, 88, True), (18, 93, False), (23, 85, False),  # (the bath house)
                             (82, 60, True), (52, 36, True), (75, 30, True), (75, 38, False), (92, 82, False),
                             # (the street behind the houses, then the rooms and doorways next to it)
                             (90, 37, False), (90, 38, False), (102, 41, False), (82, 47, False), (112, 47, False),
                             (70, 25, False), (55, 28, False), (7, 32, False), (7, 71, False), (18, 76, False),
                             (65, 81, False), (84, 81, False), (93, 85, False), (110, 81, False), (119, 56, False),
                             (73, 2, False), (90, 43, True), (90, 47, True), (102, 44, True), (102, 47, True),
                             (73, 10, True), (60, 5, True), (84, 90, True), (93, 90, True), (112, 55, True)):
            with self.subTest(x=x, y=y):
                gd.pos = (x * 16 + 8, y * 16 + 8)
                self.assertEqual(nt.under_sky(gd), not indoor)
                self.assertEqual(nt.wanted(gd, True), nighttint.INDOOR_NIGHT if indoor else nighttint.light(0))

    def test_a_town_s_roofed_floors_from_its_map(self):
        """Shattered Lands' maps with buildings (stealth.INDOOR_TILES) go by the region's map from its file, the
        game's own pointer being unset outside a fight; no map: the open ground's."""
        from dsloader import stealth
        floor = min(stealth.INDOOR_TILES[0x03])
        tiles = bytearray([1] * (128 * 98))
        tiles[10 * 128 + 10] = floor
        gd = game(MIDNIGHT, outdoors=False)
        gd.where, gd.pos = 0x03, (10 * 16, 10 * 16)
        self.assertEqual(nighttint.NightTint(floor_map=lambda r: bytes(tiles)).wanted(gd, True), nighttint.INDOOR_NIGHT)
        gd.pos = (11 * 16, 10 * 16)
        self.assertIsNotNone(nighttint.NightTint(floor_map=lambda r: bytes(tiles)).wanted(gd, True))
        gd.pos = (10 * 16, 10 * 16)
        self.assertIsNotNone(nighttint.NightTint(floor_map=lambda r: None).wanted(gd, True))
        gd.where = 0x28  # (the sewers)
        self.assertEqual(nighttint.NightTint(floor_map=lambda r: bytes(tiles)).wanted(gd, True), nighttint.INDOOR_NIGHT)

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
