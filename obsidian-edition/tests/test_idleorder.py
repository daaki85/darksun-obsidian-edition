"""Who is drawn in front (playtest/idle/order.asm): a figure that moves where it stands keeps its place in the list the games draw
from, back to front. Run on the routines of the games' own programs (DSUN_SL, DSUN_WOTR), on made-up lists."""
import os
import random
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
MODULE = 0x154  # (how far into the module of the list's routines the one of ours is: the ones it calls are before it)
DATA, SIZE = 0x3000, (32, 37)  # (the segment of the data and the stack; how long a thing's record is)
CODE, STACK = 0x10000, 0xE000
LIST, ENTRY, THINGS = 0x4000, 0x3000, 0x6000


@unittest.skipUnless(Uc and all(FOLDERS), "needs unicorn and both games' files (DSUN_SL, DSUN_WOTR)")
class Order(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules = []
        for wake, folder in enumerate(FOLDERS):
            game = Path(find_file(folder, "DSUN.EXE")).read_bytes()
            (at, old, new), = idle.ORDERS[wake]
            module = game[at - MODULE:at + len(old) // 2]
            assert module[MODULE:] == bytes.fromhex(old)
            cls.modules.append((module, module[:MODULE] + bytes.fromhex(new)))

    def put(self, module, wake, entries, which, entry):
        """The routine in MODULE told that the thing at the place WHICH of the list ENTRIES is drawn as ENTRY now: (the list, each
        thing's place in it). The things are numbered as their entries' last word says."""
        cpu, size, much = Uc(UC_ARCH_X86, UC_MODE_16), SIZE[wake], len(entries)
        cpu.mem_map(0, 0x100000)
        cpu.mem_write(CODE, module)
        places = {number: n for n, (*_, number) in enumerate(entries)}
        things = b"".join(struct.pack("<BH", 0x10, places[n]).ljust(size, b"\0") for n in range(much))
        data = DATA * 16
        cpu.mem_write(data + LIST, b"".join(struct.pack("<HHbBH", *e) for e in entries))
        cpu.mem_write(data + ENTRY, struct.pack("<HHbBH", *entry))
        cpu.mem_write(data + THINGS, things)
        cpu.mem_write(data + STACK, struct.pack("<11H", 0xFFF0, CODE >> 4, which, ENTRY, DATA, LIST, DATA, much, THINGS, DATA, much))
        for register, value in ((r.UC_X86_REG_DS, DATA), (r.UC_X86_REG_SS, DATA), (r.UC_X86_REG_ES, 0), (r.UC_X86_REG_CS, CODE >> 4),
                                (r.UC_X86_REG_SP, STACK), (r.UC_X86_REG_BP, 0x1234), (r.UC_X86_REG_SI, 0x55), (r.UC_X86_REG_DI, 0x66)):
            cpu.reg_write(register, value)
        cpu.emu_start(CODE + MODULE, CODE + 0xFFF0, count=20000)
        kept = [cpu.reg_read(x) for x in (r.UC_X86_REG_SP, r.UC_X86_REG_BP, r.UC_X86_REG_SI, r.UC_X86_REG_DI, r.UC_X86_REG_DS)]
        self.assertEqual(kept, [STACK + 4, 0x1234, 0x55, 0x66, DATA])
        after = list(struct.iter_unpack("<HHbBH", cpu.mem_read(data + LIST, 8 * much)))
        found = [struct.unpack_from("<H", cpu.mem_read(data + THINGS + size * n + 1, 2))[0] for n in range(much)]
        found[entry[4]] = cpu.reg_read(r.UC_X86_REG_AX)  # (what called it writes that one down)
        self.assertEqual([after[place][4] for place in found], list(range(much)))
        self.assertEqual(sorted(after, key=lambda e: (e[1], e[0], e[2])), after)
        return after, found

    def crowd(self, rnd, much):
        """A list of MUCH things in the games' order, some on one spot: x, y, height, flags, number."""
        numbers = rnd.sample(range(much), much)
        spots = [(rnd.randrange(6), rnd.randrange(6), rnd.choice((0, 0, 3, -2))) for _ in range(much)]
        return [(*spot, rnd.randrange(256), n) for spot, n in zip(sorted(spots, key=lambda s: (s[1], s[0], s[2])), numbers)]

    def test_who_goes_elsewhere_is_put_there_as_the_games_do(self):
        rnd = random.Random(3)
        for wake, (games, ours) in enumerate(self.modules):
            for _ in range(300):
                entries = self.crowd(rnd, rnd.randrange(1, 14))
                which = rnd.randrange(len(entries))
                spot = rnd.randrange(6), rnd.randrange(6), rnd.choice((0, 3, -2))
                if spot != entries[which][:3]:
                    entry = (*spot, rnd.randrange(256), entries[which][4])
                    self.assertEqual(self.put(ours, wake, entries, which, entry), self.put(games, wake, entries, which, entry))

    def test_who_moves_where_they_stand_stays_behind_or_in_front(self):
        """The four of the party on one spot, each with a new step in turn: in the games they change places, with ours never."""
        for wake, (games, ours) in enumerate(self.modules):
            party = [(40, 50, 0, 0, n) for n in (2, 0, 3, 1)]
            changed = set()
            for which in range(4):
                entry = (*party[which][:3], 0x80, party[which][4])  # (the step has the picture the other way round)
                self.assertEqual(self.put(ours, wake, party, which, entry)[0], party[:which] + [entry] + party[which + 1:])
                changed.add(tuple(e[4] for e in self.put(games, wake, party, which, entry)[0]))
            self.assertGreater(len(changed), 1)
