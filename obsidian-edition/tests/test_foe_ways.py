"""foeways.py and SHARED_foe_ways, both helpers: told to strike a foe further off, whoever's turn it is walks to the nearest
square beside it that there is a way to, not to a nearer one that is shut in (issue 1946)."""
import shutil
import struct
import unittest
from pathlib import Path
from unittest import mock

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, x86_const as reg
except ImportError:  # (the emulator is optional: these cases skip without it)
    Uc = None

from test_dsclog_drawing import DOS, build

from dsloader import clicknear, foeways, gamepatch, ravager, squares, stealth

W, H = squares.MAP_W, squares.MAP_H
FOE, OTHER = 9, 11


def floor(*rows):
    """A walk map with ROWS at its top left, '#' barred, everything past them barred."""
    out = bytearray(b"\x40" * (W * H))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            out[y * W + x] = 0x40 if c in "#F" else 0
    return bytes(out)


SHUT_IN = floor("..........",
                ".....###..",
                "@....#.F..",  # (the square to the foe's left is the nearest, and shut in)
                ".....###..",
                "..........")


class Shut(unittest.TestCase):
    def rows(self, walk_map, at=(0, 2), foes=((FOE, (7, 2, 7, 2)),)):
        gd = mock.Mock()
        gd.combatant_creature.side_effect = lambda thing: thing
        with mock.patch.object(stealth, "footprint", side_effect=lambda gd, thing, creature: dict(foes)[thing]):
            return foeways.shut_in(gd, 0, at, walk_map, [foe for foe, _ in foes])

    def test_the_shut_in_square_is_listed(self):
        self.assertEqual(self.rows(SHUT_IN), [(FOE, 6, 2)])

    def test_open_ground_lists_nothing(self):
        self.assertEqual(self.rows(floor(*["..........."] * 5)), [])

    def test_nobody_can_get_there(self):
        """With no way to any square beside the foe the game's own NO PATH FROM HERE stays: nothing listed."""
        self.assertEqual(self.rows(floor("...#......", "...#......", "@..#...F..", "...#......", "...#......")), [])

    def test_each_foe_has_its_own(self):
        """A square shut in beside two foes is listed for the one that can be got to by another."""
        walk = floor("..........#", ".....######", "@....#.F.##", ".....###.##", "........###")
        both = (FOE, (7, 2, 7, 2)), (OTHER, (12, 2, 12, 2))
        self.assertEqual({foe for foe, _, _ in self.rows(walk, foes=both)}, {FOE})


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class Helpers(unittest.TestCase):
    IMAGE, SS, BP, STOP = 0x5800, 0x9000, 0x600, 0xFFF0
    GAMES = {"sl": "dsclog.asm", "rav": "dsclog2.asm"}
    FAR = 0x2000  # (the sequel's far block, where its CLICK_NEAR is)

    def machine(self, name):
        exe, sym = build(str(Path(DOS) / self.GAMES[name]))
        header = 16 * struct.unpack_from("<H", exe, 8)[0]
        cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 0x100000)
        cpu.mem_write(self.IMAGE * 16, bytes(exe[header:]))
        tail = self.IMAGE + struct.unpack_from("<H", exe, header + 1836)[0]
        es, at = (tail, self.IMAGE * 16 + sym["click_near"]) if name == "sl" else (self.FAR, self.FAR * 16 + sym["FAR_CLICK_NEAR"])
        return cpu, sym, tail, es, at

    def far(self, name, cpu, sym, tail, es, mover, foe, col, row, how_far):
        """The helper's routine asked of a square, as the game's loop has it; how far it then is."""
        cpu.mem_write(self.SS * 16 + self.BP + 6, struct.pack("<H", foe))
        cpu.mem_write(self.SS * 16 + self.BP + 0x0C, struct.pack("<H", mover))
        si, di = (col, row) if name == "sl" else (0x7777, col)
        cpu.mem_write(self.SS * 16 + self.BP - 2, struct.pack("<H", 0x6666 if name == "sl" else row))
        cpu.mem_write(self.SS * 16 + 0x500, struct.pack("<H", self.STOP))
        kept = dict(BX=0x1111, CX=0x2222, DX=0x4444, SI=si, DI=di, BP=self.BP, DS=0x4356, ES=es)
        for key, value in dict(kept, CS=tail, SS=self.SS, SP=0x500, AX=how_far, EFLAGS=2).items():
            cpu.reg_write(getattr(reg, f"UC_X86_REG_{key}"), value)
        cpu.emu_start(self.IMAGE * 16 + sym["foe_way_t"], tail * 16 + self.STOP, count=20000)
        for key, value in dict(kept, SP=0x502).items():
            self.assertEqual(cpu.reg_read(getattr(reg, f"UC_X86_REG_{key}")), value, key)
        return cpu.reg_read(reg.UC_X86_REG_AX)

    def test_the_list_as_the_loader_writes_it(self):
        for name in self.GAMES:
            with self.subTest(game=name):
                cpu, sym, tail, es, near = self.machine(name)
                gd = mock.Mock()
                gd.guest.write.side_effect = lambda at, data: cpu.mem_write(at, bytes(data))
                ways = foeways.FoeWays()

                def far(*asked):
                    return self.far(name, cpu, sym, tail, es, *asked, 60)
                self.assertEqual(far(2, FOE, 6, 2), 60)  # (nothing listed yet)
                rows = [(OTHER, 6, n) for n in range(foeways.MOST - 1)] + [(FOE, 6, 2)]
                table = (struct.pack("<H", 2) + b"".join(struct.pack("<HBB", *row) for row in rows)).ljust(foeways.SIZE, b"\xff")
                self.assertLessEqual(foeways.AT + len(table), clicknear.SIZE)
                self.assertEqual(table[-4:], b"\xff" * 4)  # (the end, always there)
                with mock.patch.object(ways, "_made", return_value=table):
                    ways.update(gd, near, [FOE])
                self.assertEqual(bytes(cpu.mem_read(near, 2)), bytes(2))  # (clicknear.py's count: none in a fight)
                self.assertEqual(far(2, FOE, 6, 2), 0x7FFF)
                self.assertEqual(far(2, FOE, 6, 3), 60)  # (another square, the same foe)
                self.assertEqual(far(2, FOE, 7, 2), 60)
                self.assertEqual(far(1, FOE, 6, 2), 60)  # (somebody else walks)
                self.assertEqual(far(2, 12, 6, 2), 60)   # (another foe)
                self.assertEqual(far(2, OTHER, 6, 5), 0x7FFF)

    def test_out_of_a_fight_the_room_is_clicknears(self):
        gd = mock.Mock()
        gd.in_combat.return_value = False
        foeways.FoeWays().update(gd, 0x1000, [FOE])
        gd.guest.write.assert_not_called()


class Patches(unittest.TestCase):
    def test_both_games_have_it(self):
        for patches in (gamepatch.PATCHES, ravager.PATCHES):
            self.assertEqual(sum(p.name == "foe_way" for p in patches), 1)


if __name__ == "__main__":
    unittest.main()
