"""The weapon specs offered before DONE on Dark Sun Recompiled's wide creation screen (its WEAPONS button:
DSCLOG's and DSCLOG2's BOARD_WEAPONS). The party slot's sheet has the classes by then, but not the kit, the
sphere or the class flags, which DONE puts in: a Spellarcher was offered every weapon and a Crusader none
(Daaki, 2026-12-27). BOARD_DRESS gives the sheet the three for the while, BOARD_UNDRESS puts it back; and
the sequel's ED_FRESH clears an EDIT's weapon specs when its classes or kit changed. Then the Loader's mending
of a Spellarcher made so (weaponchoice.archers_bow). The emulated checks need nasm and unicorn, else skipped."""

import os
import shutil
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import game, kits, ravager, ravlog, specialize, weaponchoice  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
TSR, SS, MADE, DS = 0x1000, 0x4000, 0x4100, 0x5000
RULES, KIT_OPEN = 270, 0xFF
SPHERES = {0: 0, 0x80: 1, 0x40: 2, 0x20: 3, 0x10: 4}  # the mark on the creation screen: air, earth, fire, water
BOW = 1 << specialize.KINDS.index("bow")


def flags_of(classes) -> int:
    """The class flags DONE gives a sheet (its +12h, the sequel's +10h)."""
    out = 0
    for c in classes:
        out |= 1 << (c - 1) if 1 <= c <= 4 else 0x10 if 5 <= c <= 8 else 0x20 << (c - 9) if 9 <= c <= 12 \
            else 0x200 if 13 <= c <= 16 else 0x400 if c == 17 else 0
    return out


class Helper:
    """One game's helper, its sheet's places and its creation screen's."""

    def __init__(self, asm, size, race, classes, flags, kit, made, marks, dress, undress):
        from test_dsclog_drawing import build
        self.size, self.race, self.classes, self.flags, self.kit = size, race, classes, flags, kit
        self.made, self.marks, self.dress, self.undress = made, marks, dress, undress
        exe, self.sym = build(os.path.join(DOS, asm))
        self.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(TSR * 16 + 0xFFF0, bytes((0xF4,)))
        mu.mem_write(TSR * 16 + self.sym["hdr"] + RULES, struct.pack("<H", 1))  # (the kits' rule)
        if "tail_seg" in self.sym:
            mu.mem_write(TSR * 16 + self.sym["tail_seg"], struct.pack("<H", TSR + self.sym["TAIL_PARAS"]))

    def sheet(self, classes, race=1, kit=0, flags=0x20) -> bytearray:
        s = bytearray(range(100, 100 + self.size))  # (every other byte its own: none may change)
        s[self.race] = race
        s[self.classes:self.classes + 3] = bytes(classes).ljust(3, b"\0")
        s[self.classes + 3:self.classes + 6] = bytes((3, 3, 3))
        struct.pack_into("<H", s, self.flags, flags)
        s[self.kit] = kit
        return s

    def tail(self, name: str, sheet: bytes) -> bytes:
        """The tail's routine NAME run through TAIL_CALL on SHEET: the sheet after; the registers kept."""
        mu = self.mu
        mu.mem_write(SS * 16 + 0x500, bytes(sheet))
        offset = self.sym[name] - self.sym["TAIL_PARAS"] * 16
        near = self.dress.endswith("_t")  # (DSCLOG2's: the routine pushed; DSCLOG's: in AX)
        sp = 0x7FC
        mu.mem_write(SS * 16 + sp, struct.pack("<H", 0xFFF0))
        if near:
            mu.mem_write(SS * 16 + sp, struct.pack("<HH", 0xFFF0, offset))
        regs = dict(cs=TSR, ds=DS, es=SS, ebx=0x500, ss=SS, esp=sp, eflags=2, esi=0x1234, edi=0x2345, ecx=0x3456,
                    edx=0x4567, eax=offset)
        for reg, value in regs.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["tail_call"], TSR * 16 + 0xFFF0, count=5000)
        for reg in ("ds", "es", "ebx", "esi", "edi", "ecx", "edx"):
            assert mu.reg_read(getattr(r, "UC_X86_REG_" + reg.upper())) == regs[reg], reg
        assert mu.reg_read(r.UC_X86_REG_IP) == 0xFFF0
        return bytes(mu.mem_read(SS * 16 + 0x500, self.size))

    def screen(self, kit: int, mark: int) -> None:
        """The creation screen's: the sheet being made (its kit), and the sphere marked."""
        made = bytearray(self.size)
        made[self.kit] = kit
        self.mu.mem_write(MADE * 16 + 0x30, bytes(made))
        self.mu.mem_write(DS * 16 + self.made, struct.pack("<HH", 0x30, MADE))
        self.mu.mem_write(DS * 16 + self.marks, bytes((mark, 0)))


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class BoardDressTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helpers = {
            "sl": Helper("dsclog.asm", 0x47, 0x18, 0x21, 0x12, 0x43, 0x119C, 0x4982, "board_dress_far", "board_undress_far"),
            "wotr": Helper("dsclog2.asm", ravager.SHEET_SIZE, 0x12, 0x1B, 0x10, 0x3D, 0x1429, 0x42C2, "board_dress_t",
                           "board_undress_t")}

    def test_as_done_makes_it(self):
        """The kit from the creation screen, a priest's and a ranger's class by the sphere marked (none marked: as
        it was), the flags of every class; nothing else changed; then the sheet put back whole."""
        cases = [(c,) for c in (1, 5, 9, 10, 11, 12, 13, 17)]
        cases += [(9, 11), (9, 17), (1, 9), (1, 13), (5, 9, 12), (9, 11, 17)]
        for name, h in self.helpers.items():
            for classes in cases:
                for mark, sphere in SPHERES.items():
                    for kit in (0, 1, 3, KIT_OPEN):
                        with self.subTest(game=name, classes=classes, mark=mark, kit=kit):
                            before = h.sheet(classes, race=4, flags=0x40)  # (a gladiator's flags left in it)
                            h.screen(kit, mark)
                            made = [c + sphere - 1 if sphere and c in (1, 5, 13) else c for c in classes]
                            want = h.sheet(made, race=4, kit=kit, flags=flags_of(made))
                            dressed = h.tail(h.dress, before)
                            self.assertEqual(dressed, bytes(want))
                            self.assertEqual(h.tail(h.undress, dressed), bytes(before))

    def test_spellarcher_offered_the_bow(self):
        """KINDS_ALLOWED and WP_KINDS on the dressed sheet of a Spellarcher: the bow, nothing else; on the slot's
        own, more (the fault)."""
        for name, h in self.helpers.items():
            with self.subTest(game=name):
                h.screen(1, 0)
                self.assertEqual(self.offered(h, h.tail(h.dress, h.sheet((9, 11), race=4))), BOW)

    @staticmethod
    def offered(h, sheet) -> int:
        mu = h.mu
        mu.mem_write(SS * 16 + 0x500, bytes(sheet))
        mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
        for reg, value in dict(cs=TSR, ds=DS, es=SS, ebx=0x500, ss=SS, esp=0x7FC, eflags=2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        at = h.sym["kinds_allowed" if "kinds_allowed" in h.sym else "wp_kinds"]
        mu.emu_start(TSR * 16 + at, TSR * 16 + 0xFFF0, count=100000)
        return mu.reg_read(r.UC_X86_REG_EAX)

    def test_edit_in_the_sequel(self):
        """ED_FRESH: the weapon specs cleared at DONE when an EDIT changed the race, the classes or the kit; kept
        when it changed none, and for a character who isn't an EDIT's. A species enemy goes with them, and from any
        new character: its sheet still has what the last one made there had."""
        h = self.helpers["wotr"]
        at = lambda name: TSR * 16 + h.sym[name]
        specs = slice(0x42, 0x48)
        for on, race, classes, kit, now, cleared in (
                (1, 4, (3, 0, 0), 0, ((9,), 4, 0), False),
                (1, 4, (3, 0, 0), KIT_OPEN, ((9,), 4, 0), False),       # (none chosen, either way)
                (1, 4, (3, 0, 0), 0, ((9, 11), 4, 1), True),            # (a fighter made a Spellarcher)
                (1, 4, (3, 5, 0), 0, ((9, 11), 4, 1), True),            # (the kit alone)
                (1, 4, (3, 5, 0), 0x81, ((9, 11), 4, 0x81), False),     # (Friends known: no kit's bit)
                (1, 1, (3, 0, 0), 0, ((9,), 4, 0), True),               # (another race)
                (1, 1, (1, 0, 0), 3, ((3,), 1, 3), False),              # (a fire Crusader: the class is the cleric)
                (0, 1, (0, 0, 0), 0, ((9, 11), 4, 1), False)):          # (NEW)
            with self.subTest(on=on, race=race, classes=classes, kit=kit, now=now):
                h.mu.mem_write(at("ed_on"), bytes((on,)))
                h.mu.mem_write(at("ed_race"), bytes((race,)))
                h.mu.mem_write(at("ed_kit"), bytes((kit,)))
                h.mu.mem_write(at("ed_classes"), bytes(classes) + b"\0")
                sheet = bytearray(h.sheet(now[0], race=now[1], kit=now[2]))
                sheet[4:8] = bytes.fromhex("00004041")  # (a species enemy: this member's, or the last one's made)
                after = h.tail("ed_fresh_t", sheet)
                want = bytearray(sheet)
                if cleared or not on:
                    want[4:8] = bytes(4)
                if cleared:
                    want[specs] = bytes(6)
                self.assertEqual(after, bytes(want))


class ArchersBowTests(unittest.TestCase):
    """weaponchoice.archers_bow in both games' layouts."""

    def mended(self, kinds, kit=1, rules=game.RULE_KITS | game.RULE_SPECIALIZE):
        size, index_at = game.SHEET_SIZE, game.CREATURE_SHEET_INDEX
        sheet = bytearray(size)
        sheet[game.SHEET_RACE] = 4
        sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 2] = bytes((9, 11))
        sheet[game.SHEET_LEVELS:game.SHEET_LEVELS + 2] = bytes((3, 3))
        from dsloader import kitpages
        sheet[kitpages.KIT_BYTE] = kit
        packed = game.packed_specs(kinds, 22, 7)
        sheet[game.SPEC_SLOTS:game.SPEC_SLOTS + 3] = packed[:3]
        memory = bytearray(0x1000)
        memory[0x100:0x100 + size] = sheet
        rec = bytearray(game.CREATURE_SIZE)
        rec[game.CREATURE_NAME] = ord("A")
        struct.pack_into("<H", rec, index_at, 0)

        class Guest:
            def read(self, at, n): return bytes(memory[at:at + n])
            def write(self, at, data): memory[at:at + len(data)] = data

        class Gd:
            guest, ds = Guest(), 0
            def creature(self, member): return bytes(rec) if member == 0 else b""
            def creature_name(self, member): return "Aeris"
        Gd.rules = rules
        with mock.patch.object(game, "table_pointer", return_value=0x100), \
                mock.patch.object(game, "RULES_IN_FORCE", rules):
            lines = weaponchoice.archers_bow(Gd())
        after = bytes(memory[0x100:0x100 + size])
        self.assertEqual(game.sheet_roll(after), 7)
        return [k for k in game.spec_kinds(after) if k], lines

    def check(self):
        bow, sword, trikal = (specialize.KINDS.index(k) + 1 for k in ("bow", "long sword", "trikal"))
        kinds, lines = self.mended([sword])
        self.assertEqual(kinds, [bow])
        self.assertEqual(lines, ["Aeris is a Spellarcher: specialized only in the bow, and no longer in the long sword."])
        self.assertEqual(self.mended([bow, trikal])[0], [bow])
        self.assertEqual(self.mended([bow]), ([bow], []))
        self.assertEqual(self.mended([]), ([], []))  # (its weapon window may be up)
        self.assertEqual(self.mended([sword], kit=0), ([sword], []))
        self.assertEqual(self.mended([sword], rules=game.RULE_KITS), ([sword], []))
        self.assertEqual(kits.BOW + 1, bow)

    def test_shattered_lands(self):
        self.check()

    def test_the_sequel(self):
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        self.check()


if __name__ == "__main__":
    unittest.main()
