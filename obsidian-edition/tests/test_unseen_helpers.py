"""The night's sight and UNSEEN in the two assembled helpers, run in a CPU emulator (needs unicorn and nasm).

NIGHT_SIGHT (DSCLOG) and NIGHT_DARK (DSCLOG2) are checked against daynight's rule for every race the
games have, each kind of night and a target in and out of a light; UNSEEN, an interrupt handler that
reads its caller's stack frame, is entered as the line test enters it, once from each of the three
places it knows, with a stand-in for the game's distance routine that notes the pair it was asked about.
"""
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import daynight, ravager

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, x86_const as reg
except ImportError:  # (the emulator is optional: these cases skip without it)
    Uc = None

from test_dsclog_drawing import DOS, build

IMAGE = 0xA0000                 # (the helper, above the game's memory: the load segment is 0)
STACK, RECORDS, SHEETS, CALLER = 0x9000, 0x8000, 0x8800, 0x6000
NIGHT, DARK, STAR = daynight.DN_NIGHT, daynight.DN_DARK, daynight.DN_STARLIGHT
KEPT = (reg.UC_X86_REG_BX, reg.UC_X86_REG_CX, reg.UC_X86_REG_DX, reg.UC_X86_REG_SI, reg.UC_X86_REG_DI)
# The distance routine's stand-in: its two arguments noted at CS:40h and 42h, a call counted at 46h, AX CS:[44h].
DISTANCE = bytes.fromhex("55 89E5 8B4606 2EA34000 8B4608 2EA34200 2EFF064600 2EA14400 5D CB")
_tails = {}


def tail_label(asm, name):
    """A label's offset in DSCLOG's tail (build's map leaves SL's tail out)."""
    if asm not in _tails:
        with tempfile.TemporaryDirectory() as tmp:
            src, mp = os.path.join(tmp, "m.asm"), os.path.join(tmp, "m.map")
            with open(os.path.join(DOS, asm)) as f:
                text = f.read()
            with open(src, "w") as f:
                f.write(f"[map symbols {mp}]\n" + text)
            subprocess.run(["nasm", "-f", "bin", "-I", DOS + "/", "-o", os.path.join(tmp, "m.exe"), src], check=True)
            with open(mp) as f:
                block = f.read().split("Section tail ")[1].split("---- Section")[0]
        _tails[asm] = {p[2]: int(p[1], 16) for p in (line.split() for line in block.splitlines())
                       if len(p) == 3 and all(c in "0123456789ABCDEF" for c in p[1])}
    return _tails[asm][name]


class Game:
    """One helper in the emulator with the game's tables it reads. SL and the sequel differ only in numbers."""

    def __init__(self, sequel):
        self.sequel = sequel
        self.asm = "dsclog2.asm" if sequel else "dsclog.asm"
        exe, self.sym = build(os.path.join(DOS, self.asm))
        body = exe[16 * struct.unpack_from("<H", exe, 8)[0]:]
        self.cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        self.cpu.mem_map(0, 0x100000)
        self.cpu.mem_write(IMAGE, bytes(body))
        self.cs = IMAGE // 16
        if sequel:
            tail = self.cs + self.sym["TAIL_PARAS"]
            self.profiles = IMAGE + self.sym["world_profiles"]
            self.ds, self.things, self.record, self.sheet, self.race_at = 0x47E0, 0x3F490 + 0xC33, 0x31, 0x48, 0x12
            self.records_ptr, self.sheets_ptr, self.click = 0x19C9, 0x19C5, (0x426D, 0x4261)
            self.distance = 0x1D40, 0x35EF
            self.sites = {"click": (0x1000, 0x98AC), "choice": (CALLER, 0x1791), "range": (CALLER, 0x0283)}
        else:
            tail = self.cs + struct.unpack_from("<H", body, 1836)[0]  # (as DSCLOG's install sets TAIL_SEG)
            self.profiles = tail * 16 + tail_label(self.asm, "world_profiles")
            self.ds, self.things, self.record, self.sheet, self.race_at = 0x4356, 0x39720 + 0xC36, 0x3A, 0x47, 0x18
            self.records_ptr, self.sheets_ptr, self.click = 0x1665, 0x1661, (0x4979, 0x496E)
            self.distance = 0x1A0A, 0x2BA5
            self.sites = {"click": (CALLER, 0x0A95), "choice": (CALLER, 0x0FDE), "range": (CALLER, 0x0198)}
        self.word(IMAGE + self.sym["tail_seg"], tail)
        self.word(self.ds * 16 + self.records_ptr, 0, RECORDS)
        self.word(self.ds * 16 + self.sheets_ptr, 0, SHEETS)
        self.cpu.mem_write(self.distance[0] * 16 + self.distance[1], DISTANCE)

    def word(self, at, *values):
        self.cpu.mem_write(at, struct.pack("<%dH" % len(values), *values))

    def read(self, at):
        return struct.unpack("<H", self.cpu.mem_read(at, 2))[0]

    def night(self, flags):
        self.cpu.mem_write(IMAGE + self.sym["kit_outdoors"], bytes([flags]))

    def light(self, thing, lit):
        self.cpu.mem_write(self.profiles + 2 * thing, bytes([0x85 if lit else 0x05]))

    def fighter(self, thing, race):
        """Combatant THING a creature (its record THING + 1, its sheet THING + 2) of RACE."""
        self.cpu.mem_write(self.things + 3 * thing, struct.pack("<BH", 2, thing + 1))
        self.word(RECORDS * 16 + (thing + 1) * self.record + 4, thing + 2)
        self.cpu.mem_write(SHEETS * 16 + (thing + 2) * self.sheet + self.race_at, bytes([race]))

    def set(self, **registers):
        for name, value in registers.items():
            self.cpu.reg_write(getattr(reg, "UC_X86_REG_" + name.upper()), value)

    def get(self, name):
        return self.cpu.reg_read(getattr(reg, "UC_X86_REG_" + name.upper()))

    def sight(self, race, target):
        """NIGHT_SIGHT's or NIGHT_DARK's AX for an attacker of RACE at combatant TARGET, as a signed number."""
        self.cpu.mem_write(SHEETS * 16 + 0x100 + self.race_at, bytes([race]))
        self.word(STACK * 16 + 0x6FE, 0xFFF0)
        self.set(cs=self.cs, ds=self.ds, ss=STACK, sp=0x6FE, es=SHEETS, bx=0x100, ax=target,
                 cx=0x2222, dx=0x3333, si=0x4444, di=0x6666, bp=0x0800)
        self.cpu.emu_start(IMAGE + self.sym["night_dark" if self.sequel else "night_sight"], IMAGE + 0xFFF0, count=2000)
        state = [self.get(name) for name in ("ip", "sp", "cx", "dx", "si", "di", "bp", "ds")]
        assert state == [0xFFF0, 0x700, 0x2222, 0x3333, 0x4444, 0x6666, 0x0800, self.ds], state
        ax = self.get("ax")
        return ax - 0x10000 if ax & 0x8000 else ax

    def unseen(self, site, code=b"\x83\xc4\x0c\x0b\xc0", distance=2):
        """UNSEEN entered as the line test's INT enters it from SITE, the three callers' fields each holding
        another pair: (the AX the game gets, the pair the distance routine was asked about or None)."""
        stand_in, stack, (segment, offset) = self.distance[0] * 16, STACK * 16, self.sites.get(site, (CALLER, 0x0500))
        self.cpu.mem_write(segment * 16 + offset, code)
        self.word(stand_in + 0x40, 0, 0, distance, 0)
        self.word(self.ds * 16 + self.click[0], 7)       # (the click's attacker and target)
        self.word(self.ds * 16 + self.click[1], 12)
        self.word(stack + 0x7FC, 21, self.ds, 0x900, offset, segment)  # (the line test's frame: the caller's
        self.word(stack + 0x8FC, 22)                     # SI, DS and BP, its way back; the caller's [BP-4]
        self.word(stack + 0x906, 23)                     # and [BP+6])
        self.word(stack + 0x700, 0x1234, 0x5000, 0x0202)  # (the INT's frame)
        self.set(cs=self.cs, ds=0x7000, es=0x7100, ss=STACK, sp=0x700, bp=0x800, eax=0x5555, bx=0x1111,
                 cx=0x2222, edx=0x3333, si=0x4444, di=0x6666)
        self.cpu.emu_start(IMAGE + self.sym["unseen"], 0x51234, count=100000)
        state = [self.get(name) for name in ("ip", "cs", "sp", "bp", "ds", "es", "bx", "cx", "dx", "si", "di")]
        assert state == [0x1234, 0x5000, 0x706, 0x800, 0x7000, 0x7100, 0x1111, 0x2222, 0x3333, 0x4444, 0x6666], state
        assert self.get("eflags") & 0x200, "interrupts left off"
        asked = (self.read(stand_in + 0x40), self.read(stand_in + 0x42)) if self.read(stand_in + 0x46) else None
        return self.get("ax"), asked


def rule(sequel, flags, race, lit):
    """What daynight.night_to_hit gives (SL's NIGHT_SIGHT); the sequel's NIGHT_DARK is the darkness alone, positive."""
    dark = flags & DARK and race in daynight.NO_INFRAVISION and not lit
    worse = (daynight.STARLIGHT if flags & STAR else daynight.MOONLIGHT) if dark else 0
    if sequel:
        return worse
    if not flags & NIGHT:
        return 0
    return daynight.UNDEAD_HIT if race == 9 else -worse


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class NightSightTests(unittest.TestCase):
    def check_sight(self, sequel):
        game = Game(sequel)
        for flags in (0x2F, NIGHT | 0x0F, NIGHT | DARK, NIGHT | DARK | 0x0F, NIGHT | DARK | STAR, NIGHT | DARK | STAR | 0x0F):
            game.night(flags)
            for race in range(16):
                for target, lit in ((0, False), (0, True), (5, False), (5, True), (319, False), (319, True)):
                    game.light(target, lit)
                    self.assertEqual(game.sight(race, target), rule(sequel, flags, race, lit),
                                     (hex(flags), race, target, lit))
        # A combatant past the 320 profiles has no light: the byte after the table is never read as one.
        game.night(NIGHT | DARK | STAR)
        game.light(320, True)
        game.light(400, True)
        for target in (320, 400, 0xFFFF):
            self.assertEqual(abs(game.sight(1, target)), daynight.STARLIGHT, target)

    def test_shattered_lands_night_sight(self):
        self.check_sight(False)

    def test_ravager_night_dark(self):
        self.check_sight(True)


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class UnseenTests(unittest.TestCase):
    PAIRS = {"click": (7, 12), "choice": (21, 22), "range": (23, 21)}  # (the attacker, the target, by site)

    def starlit(self, sequel, race=1):
        game = Game(sequel)
        game.night(NIGHT | DARK | STAR)
        for attacker, target in self.PAIRS.values():
            game.fighter(attacker, race)
            game.light(target, False)
        return game

    def check_sites(self, sequel):
        # Each of the three callers has its own fields for the pair; a human in starlight can't see two squares off.
        game = self.starlit(sequel)
        for site, pair in self.PAIRS.items():
            self.assertEqual(game.unseen(site), (0xFFFF, pair), site)
            self.assertEqual(game.unseen(site, distance=1), (0, pair), site)   # (beside: seen)
            self.assertEqual(game.unseen(site, distance=0), (0, pair), site)
            self.assertEqual(game.unseen(site, distance=9), (0xFFFF, pair), site)

    def check_other_callers(self, sequel):
        # Any other caller of the line test gets its clear line, the distance routine never asked.
        game = self.starlit(sequel)
        self.assertEqual(game.unseen("other"), (0, None))
        for site in self.PAIRS:
            for code in (b"\x83\xc4\x0a\x0b\xc0", b"\x83\xc4\x0c\x09\xc0", b"\x90\x83\xc4\x0c\x0b"):
                self.assertEqual(game.unseen(site, code=code), (0, None), (site, code))  # (not the code after it)

    def check_seen(self, sequel):
        # Seen all the same: by moonlight, by day, by a race with infravision, and a target standing in a light.
        game = self.starlit(sequel)
        for flags in (NIGHT | DARK, NIGHT, 0x2F):
            game.night(flags)
            for site, pair in self.PAIRS.items():
                self.assertEqual(game.unseen(site), (0, pair), (site, hex(flags)))
        game.night(NIGHT | DARK | STAR)
        for site, (attacker, target) in self.PAIRS.items():
            game.light(target, True)
            self.assertEqual(game.unseen(site), (0, (attacker, target)), site)
            game.light(target, False)
            self.assertEqual(game.unseen(site), (0xFFFF, (attacker, target)), site)
        for race in range(16):
            game = self.starlit(sequel, race)
            want = 0xFFFF if race in daynight.NO_INFRAVISION else 0
            for site, pair in self.PAIRS.items():
                self.assertEqual(game.unseen(site), (want, pair), (site, race))

    def test_night_vision(self):
        """A thief with Night Vision shoots by starlight (worldlights.NIGHT_EYES on the attacker's own byte), but
        not into or out of magical darkness; the target's own changes nothing."""
        for sequel in (False, True):
            game = self.starlit(sequel)
            for site, (attacker, target) in self.PAIRS.items():
                for mine, its, want in ((0x20, 0, 0), (0, 0x20, 0xFFFF), (0x60, 0, 0xFFFF), (0x20, 0x40, 0xFFFF)):
                    with self.subTest(sequel=sequel, site=site, mine=mine, its=its):
                        for thing, marks in ((attacker, mine), (target, its)):
                            game.cpu.mem_write(game.profiles + 2 * thing, bytes([marks]))
                        self.assertEqual(game.unseen(site), (want, (attacker, target)))
                for thing in (attacker, target):
                    game.cpu.mem_write(game.profiles + 2 * thing, bytes(1))

    def test_shattered_lands_sites(self):
        self.check_sites(False)

    def test_ravager_sites(self):
        self.check_sites(True)

    def test_shattered_lands_other_callers(self):
        self.check_other_callers(False)

    def test_ravager_other_callers(self):
        self.check_other_callers(True)

    def test_shattered_lands_seen(self):
        self.check_seen(False)

    def test_ravager_seen(self):
        self.check_seen(True)

    def test_ravager_attacker_no_creature(self):
        # The sequel's alone: an attacker that is no creature (its combatant's kind not 2) sees.
        game = self.starlit(True)
        game.cpu.mem_write(game.things + 3 * 7, b"\x01")
        self.assertEqual(game.unseen("click"), (0, (7, 12)))


class VectorTests(unittest.TestCase):
    def test_ravager_vectors_distinct(self):
        """DSCLOG2's twin of test_gamepatch's test_vectors_distinct: each interrupt vector one probe's only,
        none among 66h-77h (the game's drivers, the IRQs), and ravager's VEC_ names the same numbers."""
        with open(os.path.join(DOS, "dsclog2.asm"), encoding="utf-8") as f:
            text = f.read()
        found = re.findall(r"^(VEC_\w+)\s+equ\s+(0x[0-9A-Fa-f]+|\d+)", text, re.M)
        self.assertEqual(len(found), len(re.findall(r"^VEC_\w+\s+equ\b", text, re.M)))  # (none an expression)
        vectors = {name: int(value, 0) for name, value in found}
        self.assertEqual(len(vectors), len(found))
        by_number = {}
        for name, number in vectors.items():
            by_number.setdefault(number, []).append(name)
        self.assertEqual({n: v for n, v in by_number.items() if len(v) > 1}, {})
        self.assertFalse([n for n, v in vectors.items() if 0x66 <= v <= 0x77])
        named = [name for name in vectors if hasattr(ravager, name)]
        self.assertTrue(named)
        for name in named:
            self.assertEqual(getattr(ravager, name), vectors[name], name)


if __name__ == "__main__":
    unittest.main()
