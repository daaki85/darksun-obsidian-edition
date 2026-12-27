"""PSI_DEFEND, both helpers: a party member's psionic defence is the best defence mode it knows (or Intellect
Fortress lent by a member a square away), at the manual's power score, picked and paid for; a monster's is the
game's own. Each case runs the site's routine in the emulator on the game's memory as both games lay it out,
with the game's distance routine a stub, and checks it against the same rule worked out here."""
import shutil
import struct
import unittest
from pathlib import Path

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, x86_const as reg
except ImportError:  # (the emulator is optional: these cases skip without it)
    Uc = None

from test_dsclog_drawing import DOS, build

# the defence modes: power, the manual's adjustment, PSP (the games' own tables hold the same)
MODES = {24: (-2, 6), 27: (-3, 4), 28: (-2, 3), 30: (-7, 0), 33: (-3, 1)}
FORTRESS = 27
NONE = 0xFFFF
SS, BP, RET_CS, RET_IP = 0x9000, 0x600, 0xF000, 0x1000
RECORDS = 0x80000  # (the creature records, far 8000h:0)


def expected(target, members, near):
    """(score, cost, mode, payer) of the rule: MEMBERS {n: (wis, psp, okay, {power: rank})}, NEAR the members
    a square from the target. (WIS - 7, 0, None, None) where no mode does better."""
    best = (members[target][0] - 7, 0, None, None)
    tries = [(target, p) for p in MODES] + [(n, FORTRESS) for n in near if n != target and members[n][2]]
    for who, power in tries:
        wis, psp, _, ranks = members[who]
        rank = ranks.get(power, 0)
        if not rank:
            continue
        score, cost = wis + MODES[power][0] + rank - 1, MODES[power][1]
        if cost > psp:
            continue
        if score > best[0] or (score == best[0] and best[2] is not None and cost < best[1]):
            best = (score, cost, power, who)
    return best


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class PsionicDefenceTests(unittest.TestCase):
    # per game: the helper, the game's DS, the combatants (kind 2, creature) and their stride offset, the creature
    # records' pointer, size, PSP, status, WIS; the powers known (base, rank shift); the powers' table (base,
    # stride); the distance routine; the site's ways on
    GAMES = {
        "sl": dict(asm="dsclog.asm", ds=0x4356, fighters=0x39720 + 0xC36, ptr=0x1665, size=0x3A, status=0x1C,
                   wis=0x26, known=0x37F00 + 0x77, shift=3, table=0x3FB90, stride=8, distance=0x1A0A0 + 0x2BA5,
                   monster=0x5D826 - 0x5D764, done=0x5D864 - 0x5D764),
        "rav": dict(asm="dsclog2.asm", ds=0x47E0, fighters=0x3F490 + 0xC33, ptr=0x19C9, size=0x31, status=0x14,
                    wis=0x1D, known=0x3E710 + 0x9CD, shift=1, table=0x41F10 + 0x7E0, stride=3,
                    distance=0x1D400 + 0x35EF, monster=0x61FA7 - 0x61EE3, done=0x61FE8 - 0x61EE3),
    }

    def setup(self, g):
        exe, sym = build(str(Path(DOS) / g["asm"]))
        cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 0x100000)
        image = 0x58000  # (past both games' data and below RECORDS: the distance routine lies at 1xxxxh)
        body = bytearray(exe[16 * struct.unpack_from("<H", exe, 8)[0]:])
        if g["asm"] == "dsclog.asm":  # (TAIL_SEG, as the install sets it)
            body[1834:1836] = struct.pack("<H", image // 16 + struct.unpack_from("<H", body, 1836)[0])
        cpu.mem_write(image, bytes(body))
        ds = g["ds"]
        cpu.mem_write(ds * 16 + g["ptr"], struct.pack("<HH", 0, RECORDS // 16))
        for n in range(8):
            cpu.mem_write(g["fighters"] + n * 3, struct.pack("<BH", 2, n))
        # the distance routine: AL from a table at its segment's 100h by the first argument (the member)
        cpu.mem_write(g["distance"], bytes.fromhex("558bec8b5e062e8a87000132e45dcb"))
        powers = bytearray(34 * g["stride"])
        for p, (adj, cost) in MODES.items():
            powers[p * g["stride"]] = ((adj & 0x1F) << 3) | 4
            powers[p * g["stride"] + 1] = cost
        cpu.mem_write(g["table"], bytes(powers))
        return cpu, image, sym

    def run_case(self, game, target, members, near, monster=False):
        g = self.GAMES[game]
        cpu, image, sym = self.setup(g)
        dist_seg = (g["distance"] - (0x2BA5 if game == "sl" else 0x35EF)) // 16
        cpu.mem_write(dist_seg * 16 + 0x100, bytes(1 if n in near else 3 for n in range(8)))
        for n, (wis, psp, okay, ranks) in members.items():
            rec = RECORDS + n * g["size"]
            cpu.mem_write(rec, struct.pack("<HH", 10, psp))
            cpu.mem_write(rec + g["status"], bytes((1 if okay else 3,)))
            cpu.mem_write(rec + g["wis"], bytes((wis,)))
            for p in range(34):
                cpu.mem_write(g["known"] + n * 0x22 + p, bytes((ranks.get(p, 0) << g["shift"],)))
        cpu.mem_write(SS * 16 + BP - 6, struct.pack("<H", target))
        cpu.mem_write(SS * 16 + BP - 4, struct.pack("<HH", 0, 0x5555))
        cpu.mem_write(SS * 16 + BP + 6, struct.pack("<H", 9 if monster else target))
        cpu.mem_write(SS * 16 + 0x500, struct.pack("<HHH", RET_IP, RET_CS, 0x202))
        wis = members[target][0] if target in members else 10
        for r, v in ((reg.UC_X86_REG_CS, image // 16), (reg.UC_X86_REG_DS, g["ds"]), (reg.UC_X86_REG_SS, SS),
                     (reg.UC_X86_REG_SP, 0x500), (reg.UC_X86_REG_BP, BP), (reg.UC_X86_REG_DI, wis - 7),
                     (reg.UC_X86_REG_SI, 0x1234), (reg.UC_X86_REG_EFLAGS, 0x2)):
            cpu.reg_write(r, v)
        way = g["monster"] if monster else g["done"]
        cpu.emu_start(image + sym["psi_defend"], RET_CS * 16 + RET_IP + way, count=200000)
        self.assertEqual((cpu.reg_read(reg.UC_X86_REG_CS), cpu.reg_read(reg.UC_X86_REG_IP)), (RET_CS, RET_IP + way))
        self.assertEqual(cpu.reg_read(reg.UC_X86_REG_SI), 0x1234)
        self.assertEqual(cpu.reg_read(reg.UC_X86_REG_SP), 0x506)
        psp = {n: struct.unpack("<H", cpu.mem_read(RECORDS + n * g["size"] + 2, 2))[0] for n in members}
        local = struct.unpack("<HH", cpu.mem_read(SS * 16 + BP - 4, 4))
        return cpu.reg_read(reg.UC_X86_REG_DI), psp, local

    CASES = [
        # (target, members {n: (WIS, PSP, okay, {power: rank})}, the members a square from the target)
        (0, {0: (16, 30, True, {})}, ()),  # (none known: WIS - 7)
        (0, {0: (16, 30, True, {30: 1})}, ()),  # (Mind Blank alone: WIS - 7 all the same)
        (0, {0: (16, 30, True, {24: 1, 28: 1, 30: 1})}, ()),  # (Tower and Barrier: Barrier, the cheaper)
        (0, {0: (16, 30, True, {24: 2, 28: 1})}, ()),  # (Tower practised: the better)
        (0, {0: (16, 2, True, {24: 1, 28: 1, 33: 1})}, ()),  # (only Thought Shield's PSP)
        (0, {0: (16, 0, True, {24: 1, 33: 1})}, ()),  # (no PSP)
        (1, {0: (17, 9, True, {27: 1}), 1: (12, 0, True, {})}, (0,)),  # (Fortress lent, its owner pays)
        (1, {0: (17, 9, True, {27: 1}), 1: (12, 0, True, {})}, ()),  # (... not from two squares)
        (1, {0: (17, 9, False, {27: 1}), 1: (12, 0, True, {})}, (0,)),  # (... nor a member knocked out)
        (2, {0: (17, 3, True, {27: 1}), 2: (12, 0, True, {})}, (0,)),  # (... nor without its PSP)
        (2, {0: (18, 9, True, {27: 1, 24: 1}), 2: (16, 9, True, {28: 1})}, (0,)),  # (the lent Fortress, 15, over its own Barrier, 14)
        (3, {3: (14, 9, True, {33: 1}), 1: (14, 9, True, {27: 1})}, (1,)),  # (equal: Shield, the cheaper)
    ]

    def check(self, game):
        for target, members, near in self.CASES:
            with self.subTest(game=game, target=target, members=members, near=near):
                di, psp, (cost, who) = self.run_case(game, target, members, near)
                score, want_cost, mode, payer = expected(target, members, near)
                self.assertEqual(di, score & 0xFFFF)
                self.assertEqual(who, NONE if mode is None else mode | payer << 8)
                for n, (_, before, _, _) in members.items():
                    self.assertEqual(psp[n], before - (want_cost if n == payer else 0))
                if mode is not None:
                    self.assertEqual(cost, want_cost)
        members = {0: (16, 30, True, {24: 1})}
        di, psp, (cost, who) = self.run_case(game, 0, members, (), monster=True)
        self.assertEqual((di, psp[0], cost, who), (9, 30, 0, 0x5555))  # (a monster: the game's own, untouched)

    def test_shattered_lands(self):
        self.check("sl")

    def test_wake_of_the_ravager(self):
        self.check("rav")

    def test_cases_cover_each_choice(self):
        picked = {expected(t, m, n)[2] for t, m, n in self.CASES}
        self.assertEqual(picked, {None, 24, 27, 28, 33})


if __name__ == "__main__":
    unittest.main()
