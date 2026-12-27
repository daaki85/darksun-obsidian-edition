"""The item box's own lines the Loader puts right: a torch's value, and who may read the two books (INFO)."""
import os
import struct
import sys
import unittest
from pathlib import Path

try:
    import unicorn
    from unicorn import x86_const as r
except ImportError:
    unicorn = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import gamepatch, ravager, tome, worldgear  # noqa: E402

SEG, DS, SS, TABLE = 0x1000, 0x4000, 0x5000, 0x6000


def patched(patches, names):
    """A stretch of the program with NAMES' patches in it alone: (first file offset, its bytes)."""
    chosen = sorted((p for p in patches if p[0] in names), key=lambda p: p[1])
    first = chosen[0][1]
    out = bytearray(b"\xf4" * 0x200)
    for _, at, _, new in chosen:
        out[at - first:at - first + len(new)] = new
    return bytes(out)


@unittest.skipUnless(unicorn, "needs unicorn")
class Boxes(unittest.TestCase):
    def machine(self, code, **regs):
        mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(SEG * 16, code)
        for name, value in {"CS": SEG, "DS": DS, "ES": TABLE, "SS": SS, "SP": 0x800, "BP": 0x900, **regs}.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name), value)
        return mu

    def test_a_torch_worth_one_has_a_value_line(self):
        for patches, field, torch in ((gamepatch.PATCHES, 0x12, struct.unpack_from("<H", worldgear.TORCH_ITEM, 0x12)[0]),
                                      (ravager.PATCHES, 0x0A, ravager.TORCH_TYPE)):
            patch = next(p for p in patches if p[0] == "box_torch_value")
            self.assertEqual(len(patch[2]), len(patch[3]))
            none = 7 + patch[2][6]  # (where the program goes with no line to draw)
            for value, kind, drawn in ((1, torch, True), (1, 60, False), (2, 60, True), (0, torch, True)):
                mu = self.machine(patch[3], BX=0x40)
                mu.mem_write(TABLE * 16 + 0x40 + 6, struct.pack("<H", value))
                mu.mem_write(TABLE * 16 + 0x40 + field, struct.pack("<H", kind))
                ends = []
                mu.hook_add(unicorn.UC_HOOK_CODE, lambda m, at, size, _: at - SEG * 16 in (none, len(patch[3]))
                            and (ends.append(at - SEG * 16), m.emu_stop()))
                mu.emu_start(SEG * 16, SEG * 16 + 0x1FF, count=50)
                self.assertEqual(ends, [len(patch[3]) if drawn else none], (value, kind))
                self.assertEqual(mu.reg_read(r.UC_X86_REG_BX), 0x40)

    def test_info_names_everyone_for_the_books(self):
        """The two books skip the game's question who may use a thing; anything else is asked, with the member's sheet."""
        code = patched(gamepatch.PATCHES, ("info_books",))
        for spell, asked in ((tome.TOME_SPELL + 1, False), (tome.MANUAL_SPELL + 1, False), (tome.TOME_SPELL, True),
                             (tome.MANUAL_SPELL + 2, True), (0, True)):
            mu = self.machine(code, SI=0x13)
            mu.mem_write(DS * 16 + 0x165D, struct.pack("<HH", 0x20, TABLE))         # the items
            mu.mem_write(DS * 16 + 0x1661, struct.pack("<HH", 0x10, TABLE + 0x200))  # the sheets
            mu.mem_write(TABLE * 16 + 0x20 + 3 * 0x15 + 0x0F, bytes([spell]))
            mu.mem_write((TABLE + 0x200) * 16 + 0x10 + 0x10, b"\x01\x00")
            mu.mem_write(SS * 16 + 0x906, struct.pack("<H", 3))
            ends = []
            mu.hook_add(unicorn.UC_HOOK_CODE, lambda m, at, size, _: at - SEG * 16 in (0x30, 0x35)
                        and (ends.append(at - SEG * 16), m.emu_stop()))
            mu.emu_start(SEG * 16, SEG * 16 + 0x1FF, count=80)
            self.assertEqual(ends, [0x30 if asked else 0x35], hex(spell))
            self.assertEqual(struct.unpack("<4H", mu.mem_read(SS * 16 + mu.reg_read(r.UC_X86_REG_SP), 8)),
                             (3, 0, 0x10, TABLE + 0x200))
            if not asked:
                self.assertNotEqual(mu.reg_read(r.UC_X86_REG_AX) & 0xFF, 0)


@unittest.skipUnless(os.environ.get("DSUN_SL"), "needs Shattered Lands")
class Sites(unittest.TestCase):
    def test_the_loop_goes_back_to_its_new_start(self):
        """INFO's loop is entered past the two instructions that start its count."""
        back = next(p for p in gamepatch.PATCHES if p[0] == "info_books_next")
        start = next(p for p in gamepatch.PATCHES if p[0] == "info_books")
        self.assertEqual(back[1] + 2 + struct.unpack("b", back[3][1:])[0], start[1] + 5)


if __name__ == "__main__":
    unittest.main()
