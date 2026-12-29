"""Both helpers' DEAD_HELD, run in an emulated CPU: a creature killed by a weapon that casts a spell on a hit
(the Obsidian Chatkcha +1's Produce Fire) stays in the game's list of the dead until the attack's own end, so
that its script (its 65h) runs and its death counts for a quest, and the fire doesn't give the kill's
experience a second time. Needs nasm and unicorn, else skipped."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
TSR, GAME_DS, SS, CREATURES, CODE = 0x1000, 0x5800, 0x4000, 0x8000, 0x9000
SITE_IP, SP = 0x0123, 0x1000
KEPT = dict(ax=0x1111, bx=0x2222, cx=0x3333, dx=0x4444, si=0x5555, di=0x6666, bp=0x7777)
ZERO, COMPARE = 0x40, 0x08D5  # (the flags a compare sets)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class DeadHeld:
    def setUp(self):
        from test_dsclog_drawing import build
        exe, self.sym = build(os.path.join(DOS, self.ASM))
        self.mu = Uc(UC_ARCH_X86, UC_MODE_16)
        self.mu.mem_map(0, 0x100000)
        self.mu.mem_write(TSR * 16, exe[struct.unpack_from("<H", exe, 8)[0] * 16:][:0x10000])

    def held(self, value=None):
        at = TSR * 16 + self.sym["dead_held"]
        if value is not None:
            self.mu.mem_write(at, bytes((value,)))
        return self.mu.mem_read(at, 1)[0]

    def run_site(self, name, after=(), **regs):
        """NAME run as its interrupt would, from CODE:SITE_IP with the words AFTER on the stack: where it
        came back to (segment, offset), the registers and the stack pointer."""
        mu = self.mu
        frame = (SITE_IP, CODE, 0x0202) + tuple(after)
        mu.mem_write(SS * 16 + SP, struct.pack(f"<{len(frame)}H", *frame))
        for reg, value in {**dict(ss=SS, sp=SP, cs=TSR, ds=GAME_DS, es=CREATURES, eflags=0x0202), **KEPT, **regs}.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        for _ in range(400):
            cs, ip = mu.reg_read(r.UC_X86_REG_CS), mu.reg_read(r.UC_X86_REG_IP)
            if _ and cs != TSR:
                return (cs, ip), {n: mu.reg_read(getattr(r, "UC_X86_REG_" + n.upper()))
                                  for n in ("sp", "ax", "bx", "cx", "dx", "si", "di", "bp", "ds", "es", "eflags")}
            mu.emu_start(cs * 16 + (ip if _ else self.sym[name]), 0, count=1)
        self.fail(f"{name} never came back")

    def assertKept(self, regs, *but):
        for name, value in dict(KEPT, ds=GAME_DS, es=CREATURES).items():
            if name not in but:
                self.assertEqual(regs[name], value, name)

    def test_lasting_damage_before_cleanup(self):
        patches = gamepatch.PATCHES if self.EXE == "DSUN_SL" else ravager.PATCHES
        sites = {p.name: p for p in patches}
        code = sites["area_struck"].replacement
        self.assertEqual(code[:3], sites["dead_listed"].replacement[:3])
        self.mu.mem_write(CODE * 16 + SITE_IP, code[3:])
        seg, ip = ((GAME_DS - 0x4356 + 0x39D, 0x2CD) if self.EXE == "DSUN_SL"
                   else (GAME_DS - 0x47E0 + 0x695, 0x2AD))
        self.mu.mem_write(seg * 16 + ip, b"\xcb")
        for status, held in ((0, 0), (1, 0), (2, 0), (3, 0), (5, 0), (7, 0), (5, 1)):
            self.held(held)
            self.mu.mem_write(CREATURES * 16 + KEPT["bx"] + self.STATUS, bytes([status]))
            back, regs = self.run_site("dead_listed")
            if status > 2 and not held:
                self.assertEqual(back, (seg, ip))
                self.assertEqual(struct.unpack("<HH", self.mu.mem_read(SS * 16 + regs["sp"] + 4, 4)),
                                 (0, KEPT["si"]))
                # Return from the script through the overlay frame.
                for _ in range(100):
                    cs = self.mu.reg_read(r.UC_X86_REG_CS)
                    if cs == CODE:
                        break
                    self.mu.emu_start(cs * 16 + self.mu.reg_read(r.UC_X86_REG_IP), 0, count=1)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SP), SP + 6)
                self.assertEqual(self.mu.reg_read(r.UC_X86_REG_IP), SITE_IP)
                self.assertFalse(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & ZERO)
            else:
                self.assertEqual(back, (CODE, SITE_IP))
                self.assertEqual(bool(regs["eflags"] & (ZERO | 1)), status <= 1)
                self.assertKept(regs)

    def test_list_emptied_as_the_game_does(self):
        """No weapon's spell under way: the routine goes on, its "push bp / mov bp,sp" made."""
        self.held(0)
        back, regs = self.run_site("dead_leave", (0x0BAD, 0xC0DE))
        self.assertEqual(back, (CODE, SITE_IP))
        self.assertEqual(regs["sp"], SP + 6 - 2)  # (BP pushed under the far return)
        self.assertEqual(regs["bp"], regs["sp"])
        self.assertKept(regs, "bp")
        self.assertEqual(struct.unpack("<3H", self.mu.mem_read(SS * 16 + regs["sp"], 6)), (0x7777, 0x0BAD, 0xC0DE))

    def test_a_spell_empties_nothing(self):
        """After a weapon has cast, any caller but the attack's end gets its return at once, the list kept."""
        self.held(1)
        back, regs = self.run_site("dead_leave", (0x0BAD, 0xC0DE))
        self.assertEqual(back, (0xC0DE, 0x0BAD))
        self.assertEqual(regs["sp"], SP + 6 + 4)
        self.assertKept(regs)
        self.assertEqual(self.held(), 1)

    def test_the_attacks_own_end_empties_it(self):
        self.held(1)
        back, regs = self.run_site("dead_leave", (self.END, 0xC0DE))
        self.assertEqual(back, (CODE, SITE_IP))
        self.assertEqual(self.held(), 0)
        self.assertEqual(regs["bp"], regs["sp"])

    def test_the_end_is_the_attacks_own_call(self):
        """END is where the attack's call of the list's routine (its patch's place) comes back to: "push cs /
        call", in the game's program when it is here."""
        at = self.END_FILE
        exe = os.environ.get(self.EXE)
        if not exe or not os.path.exists(os.path.join(exe, "DSUN.EXE")):
            self.skipTest(f"needs {self.EXE}")
        with open(os.path.join(exe, "DSUN.EXE"), "rb") as f:
            f.seek(at - 4)
            code = f.read(4)
        self.assertEqual(code[:2], b"\x0E\xE8")
        self.assertEqual(at + struct.unpack("<h", code[2:])[0], self.LEAVE)

    def test_an_attack_over_ends_the_wait(self):
        """"add sp,0Ah" made after every call of the attack routine, and nothing waits any more."""
        self.held(1)
        back, regs = self.run_site("attack_over", range(1, 9))
        self.assertEqual(back, (CODE, SITE_IP))
        self.assertEqual(regs["sp"], SP + 6 + 0x0A)
        self.assertKept(regs)
        self.assertEqual(self.held(), 0)

    def hurt(self, status, thing, dead):
        """The flags after "cmp byte es:[bx+status],2" for THING hurt, with the DEAD listed."""
        table = (GAME_DS - self.LIST_FROM_DS) * 16
        self.mu.mem_write(table + 4, struct.pack("<H", len(dead)))
        self.mu.mem_write(table + self.LIST_AT, struct.pack("<8H", *(tuple(dead) + (0xEEEE,) * 8)[:8]))
        self.mu.mem_write(CREATURES * 16 + 0x2222 + self.STATUS, bytes((status,)))
        back, regs = self.run_site("dead_listed", di=thing)
        self.assertEqual(back, (CODE, SITE_IP))
        self.assertEqual(regs["sp"], SP + 6)
        self.assertKept(regs, "di")
        self.assertEqual(regs["di"], thing)
        return regs["eflags"] & COMPARE

    def test_a_kill_counts_once(self):
        """One in the list already is no new kill; anybody else goes by the status, as the game has it."""
        for status in range(8):
            out = status > 2
            for thing, dead, new in ((5, (), out), (5, (4, 6), out), (5, (5,), False), (5, (4, 6, 5), False)):
                with self.subTest(status=status, thing=thing, dead=dead):
                    flags = self.hurt(status, thing, dead)
                    self.assertEqual(not flags & (ZERO | 1), new)  # ("jbe" past the kill)
                    signed_less = bool(flags & 0x80) != bool(flags & 0x800)
                    self.assertEqual(not (flags & ZERO or signed_less), new)  # ("jle")

    def test_a_weapons_cast_starts_the_wait(self):
        """The routine a weapon's spell goes through sets DEAD_HELD."""
        with open(os.path.join(DOS, self.ASM)) as f:
            code = f.read().split(f"\n{self.CAST}:", 1)[1].split("iret", 1)[0]
        self.assertIn("mov byte [cs:dead_held], 1", code)


class ShatteredLands(DeadHeld, unittest.TestCase):
    ASM, EXE, CAST = "dsclog.asm", "DSUN_SL", "arrow_level"
    END, END_FILE = 0x189D, 0x5855D
    LIST_FROM_DS, LIST_AT, STATUS = 0x4356 - 0x37BD, 7, 0x1C
    LEAVE = 0x587A1

    def test_patches(self):
        names = {p.name: p for p in gamepatch.PATCHES}
        self.assertEqual({n for n in names if n.startswith("attack_over_")},
                         {"attack_over_%x" % at for at in gamepatch.ATTACK_OVER_SITES})
        for name, length in (("dead_leave", 3), ("dead_listed", 5)):
            self.assertEqual((len(names[name].original), len(names[name].replacement)), (length, length))


class WakeOfTheRavager(DeadHeld, unittest.TestCase):
    ASM, EXE, CAST = "dsclog2.asm", "DSUN_WOTR", "weapon_cast"
    END, END_FILE = 0x2293, 0x5CBB3
    LIST_FROM_DS, LIST_AT, STATUS = 0x47E0 - 0x3C4F, 0x0A, 0x14
    LEAVE = 0x5CDE7

    def test_patches(self):
        names = {p.name: p for p in ravager.PATCHES}
        self.assertEqual(len([n for n in names if n.startswith("attack_over_")]), 4)
        for name, length in (("dead_leave", 3), ("dead_listed", 5)):
            self.assertEqual((len(names[name].original), len(names[name].replacement)), (length, length))


if __name__ == "__main__":
    unittest.main()
