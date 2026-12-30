"""The games' animation step routine as the Loader has it (dsloader/idle.py's SL_STEPPER and WAKE_STEPPER), run piece by piece."""
import random
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import game, idle, ravlog

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

DATA = 0x3000  # (the segment of all the data here, the stack too)
FRAME = 0xF000
GAMES = ((idle.SL_STEPPER, False), (idle.WAKE_STEPPER, True))
THINGS, SIZE = (0x6694, 0x67BB), (32, 37)  # (the map's list of figures)
CLOCK = (0x11D6, 0x145E)
FIGHT = [16 * -gap + game.FIGHT_STATE_ON for gap in (game.FIGHT_STATE_FROM_DS, ravlog.ADDRESSES["FIGHT_STATE_FROM_DS"])]  # (under DS)


def run(code, at, end, registers, memory):
    """CODE, whose place is AT, from its first byte to the address END: the data afterwards, and the machine."""
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 0x100000)
    cpu.mem_write(at, code)
    for place, data in memory:
        cpu.mem_write(DATA * 16 + place, data)
    for segment in (r.UC_X86_REG_DS, r.UC_X86_REG_SS, r.UC_X86_REG_ES):
        cpu.reg_write(segment, DATA)
    cpu.reg_write(r.UC_X86_REG_CS, (at & ~0xFFFF) >> 4)
    cpu.reg_write(r.UC_X86_REG_BP, FRAME)
    cpu.reg_write(r.UC_X86_REG_SP, 0xE000)
    for register, value in registers:
        cpu.reg_write(register, value)
    cpu.emu_start(at, end, count=200)
    return bytearray(cpu.mem_read(DATA * 16, 0x10000)), cpu


@unittest.skipUnless(Uc, "unicorn is not installed")
class Stepper(unittest.TestCase):
    def test_a_figure_with_no_script_in_memory_stops_nothing(self):
        """Its flags are whatever lies at 0:2. With 80h there and no jump the routine went round for ever (Balkazar in the
        temple, 2026-12-28); with a jump, to a step past the end, too."""
        for parts, wake in GAMES:
            thing, (at, _, code) = THINGS[wake], parts[2]
            for flags in range(256):
                cpu = Uc(UC_ARCH_X86, UC_MODE_16)
                cpu.mem_map(0, 0x100000)
                for place, _, ours in parts:
                    cpu.mem_write(place, bytes.fromhex(ours))
                cpu.mem_write(0, bytes((0xBC, 0x1F, flags)))
                for register, value in ((r.UC_X86_REG_DS, DATA), (r.UC_X86_REG_SS, DATA), (r.UC_X86_REG_CS, at >> 16 << 12),
                                        (r.UC_X86_REG_BP, FRAME), (r.UC_X86_REG_SP, 0xE000),
                                        (r.UC_X86_REG_DI if wake else r.UC_X86_REG_SI, thing)):
                    cpu.reg_write(register, value)
                end = at + len(code) // 2
                cpu.emu_start(at, end, count=200)
                self.assertEqual((cpu.reg_read(r.UC_X86_REG_CS) << 4) + cpu.reg_read(r.UC_X86_REG_IP), end, (wake, flags))

    def test_what_is_in_view_is_found_as_the_games_find_it(self):
        """The routine's end was written shorter, to make room for the choice (below)."""
        rnd = random.Random(5)
        for parts, wake in GAMES:
            at, old, new = parts[4]
            old, new, found = bytes.fromhex(old), bytes.fromhex(new), set()
            self.assertEqual(len(old), len(new))

            def point():
                return struct.pack("<hh", rnd.randrange(-80, 400), rnd.randrange(-80, 280))
            for _ in range(250):
                figure, place = THINGS[wake] + SIZE[wake] * rnd.randrange(300), rnd.randrange(400)
                thing = bytearray(rnd.randbytes(SIZE[wake]))
                thing[1:3], thing[3:7] = struct.pack("<H", place), point()
                thing[0x12 + wake:0x14 + wake] = rnd.randrange(130), rnd.randrange(130)
                was = point() + struct.pack("<hhH", rnd.randrange(90), rnd.randrange(90), 7)
                left, top = rnd.randrange(-20, 200), rnd.randrange(-20, 100)
                view = struct.pack("<hhhh", left, top, left + rnd.randrange(200), top + rnd.randrange(150))
                memory = [(figure, bytes(thing)), (FRAME + 6, view), (FRAME - 0xE, bytes(14)), (0x5800, was),
                          ((0x6690, 0x67B7)[wake], struct.pack("<HH", 0x9000, DATA)), (0x9000 + 8 * place, rnd.randbytes(8))]
                if wake:
                    registers = [(r.UC_X86_REG_DI, figure), (r.UC_X86_REG_SI, 3)]
                    memory.append((FRAME - 0xC, struct.pack("<HH", 0x5800, DATA)))
                else:
                    registers = [(r.UC_X86_REG_SI, figure), (r.UC_X86_REG_DI, 0x5800)]
                after = []
                for code in (old, new):
                    data, cpu = run(code, at, at + len(code), registers, memory)
                    self.assertEqual((cpu.reg_read(r.UC_X86_REG_IP), cpu.reg_read(r.UC_X86_REG_SP)), ((at + len(code)) & 0xFFFF, 0xE000))
                    data[0xDF00:0xE000] = bytes(256)  # (what its calls left under the stack)
                    after.append(data)
                self.assertEqual(*after)
                found.add(after[0][FRAME - (0xE if wake else 0xA)])
            self.assertEqual(found, {1, 3})  # (out of view, and in it)

    def test_a_jump_with_bits_of_chance_goes_to_a_step_they_let_through(self):
        """And in a fight to one that its second byte lets through too."""
        rnd = random.Random(9)
        for parts, wake in GAMES:
            (at, _, new), (rest_at, _, rest) = parts[3:5]
            code = bytes.fromhex(new)
            start = code.index(bytes.fromhex("0faf06") + struct.pack("<H", CLOCK[wake])) - 13  # (test al,1, the way out, and where the fight's state is)
            rest = bytes.fromhex(rest)
            end = rest.index(b"\xc3", rest.index(bytes.fromhex("65803e"))) + rest_at
            both = code + bytes(rest_at - at - len(code)) + rest
            for bits, calm in ((27, 11), (25, 9), (11, 3), (3, 3)):
                for fight in (0, 1):
                    goals = set()
                    for _ in range(120):
                        figure, clock = THINGS[wake] + SIZE[wake] * rnd.randrange(300), rnd.randrange(0x10000)
                        record = bytes((120, calm, idle.JUMP, 0, 0, 0, 0, bits))
                        data, _ = run(both[start:], at + start, end, [(r.UC_X86_REG_DI if wake else r.UC_X86_REG_SI, figure),
                                      (r.UC_X86_REG_BX, 0x9000), (r.UC_X86_REG_AX, idle.JUMP)],
                                      [(CLOCK[wake], struct.pack("<H", clock)), (FIGHT[wake], bytes((fight,))), (0x9000, record)])
                        goals.add(data[figure + 0x17 + wake] - 120)
                    let = calm if fight else bits
                    self.assertEqual(goals, {n for n in range(bits + 1) if n & let == n})


if __name__ == "__main__":
    unittest.main()
