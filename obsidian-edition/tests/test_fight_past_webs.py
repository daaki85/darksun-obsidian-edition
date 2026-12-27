"""A Web, a cloud or a fog between the party and the last foes doesn't end the fight (gamepatch's and ravager's fight_past_webs
and sight_past_webs). The list of foes in sight and the sight line itself run in an emulated CPU (needs unicorn) over a small
map; the game's own bytes come from DSUN_SL and DSUN_WOTR, each game skipped without its folder."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

NAMES = ("fight_past_webs", "sight_past_webs")
LIST, SIGHT, MAIN, DS, CREATURES, GRID, OUT = 0x1000, 0x2000, 0x3000, 0x5000, 0x7000, 0x8000, 0xFFF0
WEB, WALL = 0x80, 0xC0


class Game:
    def __init__(self, name, folder, patches, **at):
        self.name, self.folder = name, folder
        self.patches = [p for p in patches if p.name in NAMES]
        self.__dict__.update(at)

    def exe(self):
        path = os.path.join(os.environ.get(self.folder, ""), "DSUN.EXE")
        return bytearray(open(path, "rb").read()) if os.environ.get(self.folder) else None


# near: the list of foes; sight: the sight line; cell: its look at one square, and look that one's offset in its segment;
# group: the overlay's number for the sight line's segment
SL = Game("Shattered Lands", "DSUN_SL", gamepatch.PATCHES, near=0x56CC0, table=0x360 * 16 + 0xC36, things=0x6694,
          stride=0x20, place=9, creatures=0x1665, size=0x3A, status=0x1C, side=0x1D, foe=2, sides=2,
          sight=0xDE24, cell=0x1A4F2, grid=0x556, group=0x20, look=2)
WAKE = Game("Wake of the Ravager", "DSUN_WOTR", ravager.PATCHES, near=0x5A920, table=0x388 * 16 + 0xC33, things=0x67BB,
            stride=0x25, place=10, creatures=0x19C9, size=0x31, status=0x14, side=0x15, foe=7, sides=1 << 7,
            sight=0x10354, cell=0x1C986, grid=0x538, group=0x40, look=6)


@unittest.skipIf(Uc is None, "needs unicorn")
class FightPastWebs(unittest.TestCase):
    def seen(self, game, squares, asked, patched=True):
        """How many foes the list names for a member at (10, 10) and a foe at (16, 10), with SQUARES, {(x, y): bits}."""
        exe = game.exe()
        if exe is None:
            self.skipTest(game.folder + " names no game folder")
        for p in game.patches:
            self.assertEqual(bytes(exe[p.offset:p.offset + len(p.original)]), p.original, p.name)
            if patched:
                exe[p.offset:p.offset + len(p.original)] = p.replacement
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        near = game.near & 0xF
        mu.mem_write(LIST * 16 + near, bytes(exe[game.near:game.near + 0x800]))
        mu.mem_write(SIGHT * 16, bytes(exe[game.sight - 0x1C:game.sight + 0x200]))
        mu.mem_write(MAIN * 16, bytes(exe[game.cell:game.cell + 0x40]))
        mu.mem_write(MAIN * 16 + 4, struct.pack("<H", DS))
        mu.mem_write(DS * 16 + game.creatures, struct.pack("<HH", 0, CREATURES))
        mu.mem_write(DS * 16 + game.grid, struct.pack("<HH", 0, GRID))
        for (x, y), bits in squares.items():
            mu.mem_write(GRID * 16 + y * 128 + x, bytes([bits]))
        mu.mem_write(game.table + 60, struct.pack("<Bh", 2, 20))
        mu.mem_write(DS * 16 + game.things + 20 * game.stride + game.place, struct.pack("<HH", 16 * 16, 10 * 16))
        mu.mem_write(CREATURES * 16 + 20 * game.size + game.status, bytes([1, game.foe]))
        if game is WAKE:  # (the foe within the part of the map on the view)
            mu.mem_write(DS * 16 + 0x14D7, struct.pack("<4H", 0, 0, 0x7F0, 0x7F0))
        sp = 0xF000
        mu.mem_write(DS * 16 + sp, struct.pack("<HH6H", OUT, LIST, 10, 10, game.sides, 24, 0xE000, asked))
        for reg, value in ((r.UC_X86_REG_CS, LIST), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, DS), (r.UC_X86_REG_SP, sp)):
            mu.reg_write(reg, value)

        def hook(_mu, address, _size, _data):
            code = bytes(mu.mem_read(address, 5))
            if code[0] != 0x9A:
                return
            offset, segment = struct.unpack("<HH", code[1:])
            sp = mu.reg_read(r.UC_X86_REG_SP)
            back = address - mu.reg_read(r.UC_X86_REG_CS) * 16 + 5
            if (segment, offset) == (game.group, 0xA4):
                to = (SIGHT, 0x1C)
            elif (segment, offset) == (game.group, 0x0C):  # (the distance)
                x, y, a, b = struct.unpack("<4H", mu.mem_read(DS * 16 + sp, 8))
                mu.reg_write(r.UC_X86_REG_AX, max(abs(x - a), abs(y - b)))
                mu.reg_write(r.UC_X86_REG_IP, back)
                return
            else:
                self.assertEqual(offset, game.look)  # (the look at one square)
                to = (MAIN, 0)
            mu.mem_write(DS * 16 + sp - 4, struct.pack("<HH", back, mu.reg_read(r.UC_X86_REG_CS)))
            mu.reg_write(r.UC_X86_REG_SP, sp - 4)
            mu.reg_write(r.UC_X86_REG_CS, to[0])
            mu.reg_write(r.UC_X86_REG_IP, to[1])

        mu.hook_add(UC_HOOK_CODE, hook)
        mu.emu_start(LIST * 16 + near, LIST * 16 + OUT, count=200000)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_IP), OUT)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), sp + 4)
        return mu.reg_read(r.UC_X86_REG_AX)

    def each(self, squares, asked, want, own=None):
        for game in (SL, WAKE):
            with self.subTest(game.name):
                self.assertEqual(self.seen(game, squares, asked), want)
                if own is not None:
                    self.assertEqual(self.seen(game, squares, min(asked, 1), patched=False), own)

    def test_both_games_have_them(self):
        for game in (SL, WAKE):
            self.assertEqual(sorted(p.name for p in game.patches), sorted(NAMES), game.name)
            for p in game.patches:
                self.assertEqual(len(p.original), len(p.replacement), p.name)

    def test_a_web_does_not_end_the_fight(self):
        web = {(x, y): WEB for x in range(11, 16) for y in range(8, 13)}
        self.each(web, 2, 1, own=0)

    def test_others_still_ask_for_a_clear_sight(self):
        self.each({(13, 10): WEB}, 1, 0, own=0)

    def test_a_wall_still_ends_it(self):
        self.each({(13, 10): WALL}, 2, 0, own=0)
        self.each({(12, 10): WEB, (13, 10): WALL | 5}, 2, 0, own=0)

    def test_open_floor(self):
        for asked in (0, 1, 2):
            self.each({(13, 10): 0x40, (12, 10): 0x65}, asked, 1, own=1)


if __name__ == "__main__":
    unittest.main()
