"""When a figure told to walk or strike begins (playtest/idle/start.asm): at once, whatever step it rested on. Run on the routines of
the games' own programs (DSUN_SL, DSUN_WOTR)."""
import os
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import idle
from dsloader.files import find_file

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

FOLDERS = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
CODE, DATA, STACK, SLOTS = 0x10000, 0x3000, 0xE000, 0x5000  # (segments of the data; places in it)
RUNNING, TIED = 0x01, 0x20
NOW, STEP, WALK = 0x12345, 7, 21


class Lay:
    """Where a game has what the routine reads. FIRST: the file's place the code is taken from."""
    def __init__(self, wake: bool):
        self.first, self.start, self.loader = (0x28800, 0x2971E, 0x28808) if wake else (0x24CC0, 0x25690, 0x24CC9)
        self.things, self.size, self.wait = (0x67BB, 37, 0x15) if wake else (0x6694, 32, 0x14)
        self.script, self.since = self.wait + 1, self.wait + 8
        self.clock, self.ready = (0x145E, 0x265B) if wake else (0x11D6, 0x1F80)


@unittest.skipUnless(Uc and all(FOLDERS), "needs unicorn and both games' files (DSUN_SL, DSUN_WOTR)")
class Start(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.programs = []
        for wake, folder in enumerate(FOLDERS):
            game, lay = Path(find_file(folder, "DSUN.EXE")).read_bytes(), Lay(bool(wake))
            ours = bytearray(game)
            for at, old, new in idle.STARTS[wake]:
                assert game[at:at + len(old) // 2] == bytes.fromhex(old)
                ours[at:at + len(new) // 2] = bytes.fromhex(new)
            cls.programs.append([bytes(program[lay.first:lay.first + 0x1100]) for program in (game, ours)])

    def begun(self, program, wake, *things, script=4):
        """The things, each (flags, wait), after the first is told to begin the step WALK: each its (flags, wait, step, since when).
        In the sequel each is tied to the next."""
        lay, cpu = Lay(bool(wake)), Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 0x100000)
        cpu.mem_write(CODE, program)
        cpu.mem_write(CODE + lay.loader - lay.first, b"\xCB")  # (the script is in memory)
        data = DATA * 16
        for n, (flags, wait) in enumerate(things):
            thing = bytearray(lay.size)
            thing[0], thing[lay.wait] = flags, wait
            struct.pack_into("<hB", thing, lay.script, script, STEP)
            struct.pack_into("<I", thing, lay.since, 0x99)
            if wake:
                struct.pack_into("<H", thing, 0x21, n + 1 if n + 1 < len(things) else 0xFFFF)
            cpu.mem_write(data + lay.things + n * lay.size, bytes(thing))
        for at, form, value in ((lay.clock, "<I", NOW), (lay.ready, "<H", 1), (0x6573, "<HH", (SLOTS, DATA)),
                                (STACK, "<4H", (0xFFF0, CODE >> 4, 0, WALK))):
            cpu.mem_write(data + at, struct.pack(form, *(value if isinstance(value, tuple) else (value,))))
        for register, value in ((r.UC_X86_REG_DS, DATA), (r.UC_X86_REG_SS, DATA), (r.UC_X86_REG_ES, 0), (r.UC_X86_REG_CS, CODE >> 4),
                                (r.UC_X86_REG_SP, STACK), (r.UC_X86_REG_BP, 0x1234), (r.UC_X86_REG_SI, 0x55), (r.UC_X86_REG_DI, 0x66)):
            cpu.reg_write(register, value)
        cpu.emu_start(CODE + lay.start - lay.first, CODE + 0xFFF0, count=2000)
        kept = [cpu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BP, r.UC_X86_REG_SI, r.UC_X86_REG_DI, r.UC_X86_REG_DS)]
        self.assertEqual(kept, [STACK + 4, 0x1234, 0x55, 0x66, DATA])
        out = []
        for n in range(len(things)):
            thing = bytes(cpu.mem_read(data + lay.things + n * lay.size, lay.size))
            out.append((thing[0], thing[lay.wait], thing[lay.script + 2], struct.unpack_from("<I", thing, lay.since)[0]))
        return out

    def test_a_figure_that_moves_at_rest_begins_at_once(self):
        for wake, (games, ours) in enumerate(self.programs):
            for wait in (idle.SETTLE, idle.idlerounds.SETTLED, idle.idlerounds.LONGEST):
                with self.subTest(wake=wake, wait=wait):
                    self.assertEqual(self.begun(games, wake, (0x10, wait)), [(0x10 | RUNNING, wait, WALK, NOW)])  # (as the games were)
                    self.assertEqual(self.begun(ours, wake, (0x10, wait)), [(0x10 | RUNNING, 0, WALK, NOW)])

    def test_all_else_begins_as_in_the_games(self):
        for wake, (games, ours) in enumerate(self.programs):
            for flags, wait in ((0x10, 0), (0x10, 7), (0x10, 10), (0x11, 0), (0x11, 48), (0x11, 200)):
                with self.subTest(wake=wake, flags=flags, wait=wait):
                    self.assertEqual(self.begun(ours, wake, (flags, wait)), self.begun(games, wake, (flags, wait)))
            self.assertEqual(self.begun(ours, wake, (0x10, 48), script=-4), self.begun(games, wake, (0x10, 48), script=-4))  # (no room for its script)

    def test_what_is_tied_to_it_begins_with_it(self):
        games, ours = self.programs[True]
        (_, *was), (_, *now) = (self.begun(program, True, (0x10, 48), (0x10, 48), (0x11, 48)) for program in (games, ours))
        self.assertEqual([thing[0] for thing in was], [0x10 | RUNNING | TIED] * 2)
        self.assertEqual([thing[1] for thing in now], [0, 48])
        self.assertEqual([(a, c, d) for a, _, c, d in now], [(a, c, d) for a, _, c, d in was])


if __name__ == "__main__":
    unittest.main()
