"""A fight goes on though a cloud (flames, fog) hides the last foe: gamepatch's and ravager's fight_in_cloud_* patches.
The games' trace from tile to tile, and the start of the routine that asks for it, run in an emulated CPU (needs unicorn);
the games' bytes come from DSUN_SL and DSUN_WOTR, each game skipped without its folder."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

STACK, MAP, OUT, WIDTH = 0x9000, 0xA000, 0xF0000, 128
# (the folder's variable, the patches, the header's bytes, the trace, the tiles' far pointer; the routine that lists who is
# in sight: from its test of the last argument to its call of the trace)
GAMES = {"Shattered Lands": ("DSUN_SL", gamepatch.PATCHES, 0x5400, 0xDE24, 0x4356 * 16 + 0x556, (0x56D4C, 0x56D76)),
         "Wake of the Ravager": ("DSUN_WOTR", ravager.PATCHES, 0x5200, 0x10354, 0x47E0 * 16 + 0x538, (0x5AA20, 0x5AA4D))}
FLOOR, TAKEN, CLOUD, BODY_IN_CLOUD, WALL = 0x00, 0x60, 0x80, 0xE0, 0xC0


def game_file(name, patched):
    folder, patches, *_ = GAMES[name]
    if not os.environ.get(folder):
        raise unittest.SkipTest(folder + " names no game folder")
    with open(os.path.join(os.environ[folder], "DSUN.EXE"), "rb") as f:
        exe = bytearray(f.read())
    for p in patches:
        if p.name.startswith("fight_in_cloud"):
            assert exe[p.offset:p.offset + len(p.original)] == p.original, (name, p.name)
            if patched:
                exe[p.offset:p.offset + len(p.original)] = p.replacement
    return exe


def machine(at, code):
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x100000)
    mu.mem_write(at, bytes(code))
    mu.reg_write(r.UC_X86_REG_SS, STACK)
    mu.reg_write(r.UC_X86_REG_SP, 0x8000)
    return mu


def blocked(name, tiles, height, patched=True):
    """Whether the trace along a row with TILES between its two ends, floor both, stops; HEIGHT is both ends' third number."""
    exe, (_, _, header, trace, pointer, _) = game_file(name, patched), GAMES[name]
    mu = machine(0, exe[header:header + 0x60000])
    mu.mem_write(pointer, struct.pack("<HH", 0, MAP))
    mu.mem_write(MAP * 16 + 5 * WIDTH + 11, bytes(tiles))
    end = 11 + len(tiles)
    mu.mem_write(STACK * 16 + 0x8000, struct.pack("<8H", 0, OUT >> 4, 10, 5, height, end, 5, height))
    mu.reg_write(r.UC_X86_REG_CS, (trace - header - 0xA4) >> 4)     # (its segment: it is at A4h there)
    mu.emu_start(trace - header, OUT, count=5000)
    assert mu.reg_read(r.UC_X86_REG_SP) == 0x8004, name
    return {0: False, 0xFFFF: True}[mu.reg_read(r.UC_X86_REG_AX)]


def heights(name, sight, patched=True):
    """The heights handed to the trace for the routine's last argument SIGHT, or None when it asks for none."""
    exe, (start, call) = game_file(name, patched), GAMES[name][5]
    mu = machine(0x1000, exe[start:call + 0x40])
    mu.reg_write(r.UC_X86_REG_BP, 0x9000)
    mu.reg_write(r.UC_X86_REG_DX, 0x7777)
    mu.mem_write(STACK * 16 + 0x9010, struct.pack("<H", sight))
    ends = []
    mu.hook_add(4, lambda m, at, *_: (ends.append(at), m.emu_stop()) if at >= 0x1000 + call - start else None)
    mu.emu_start(0x1000, 0, count=100)
    if ends[0] != 0x1000 + call - start:
        return None
    pushed = struct.unpack("<6H", mu.mem_read(STACK * 16 + mu.reg_read(r.UC_X86_REG_SP), 12))
    return pushed[2], pushed[5]


@unittest.skipIf(Uc is None, "needs unicorn")
class FightInCloudTests(unittest.TestCase):
    def test_only_a_wall_stops_the_fights_own_trace(self):
        for name in GAMES:
            with self.subTest(name):
                for tiles, wall, cloud in (((FLOOR, TAKEN, FLOOR), False, False), ((CLOUD,), False, True),
                                           ((FLOOR, CLOUD, BODY_IN_CLOUD, CLOUD), False, True), ((FLOOR, WALL), True, False),
                                           ((CLOUD, CLOUD, WALL, FLOOR), True, True)):
                    self.assertEqual(blocked(name, tiles, 0), wall or cloud, tiles)     # (everybody else's)
                    self.assertEqual(blocked(name, tiles, 0, False), wall or cloud, tiles)
                    self.assertEqual(blocked(name, tiles, 1), wall, tiles)

    def test_the_list_hands_its_last_argument_on(self):
        for name in GAMES:
            with self.subTest(name):
                self.assertEqual([heights(name, n) for n in (0, 1, 2)], [None, (0, 0), (1, 1)])
                self.assertEqual([heights(name, n, False) for n in (0, 1)], [None, (0, 0)])

    def test_the_fights_test_asks_with_two(self):
        for patches in (gamepatch.PATCHES, ravager.PATCHES):
            code = next(p for p in patches if p.name == "fight_over_charmed").replacement
            self.assertEqual(code.count(bytes.fromhex("6a028d86")), 1)


if __name__ == "__main__":
    unittest.main()
