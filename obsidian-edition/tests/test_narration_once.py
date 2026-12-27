"""The sequel's opening narration once: the patches narration_once* (dsloader.ravager), run in an emulator on the
game's own code from the end of the wait for the narration (69BF9h) to the last call they touch (69C47h). With
DSUN_WOTR naming the player's own Wake of the Ravager folder (never in the repository)."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import ravager

try:
    import unicorn
    from unicorn import x86_const as x86
except ImportError:
    unicorn = None

WOTR = os.environ.get("DSUN_WOTR")
START, END = 0x69BF9, 0x69C47
CODE = 0x20000          # (where the piece runs)
DGROUP = 0x5000         # (DS; the note's segment is 96Fh below it, as 3E71h is below 47E0h)
NOTE = (DGROUP - 0x96F) * 16 + 4
CALLS = {(0x58, 0x4723): 4, (0x160, 0xD83): 0, (0x1D0, 0x8): 8, (0x108, 0x514): 8, (0x1D0, 0x92): 4}  # (bytes of arguments)


def run(code):
    """The piece run once: (the calls made, each with its arguments; the stack pointer at the end; the note)."""
    mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_16)
    mu.mem_map(0, 0x100000)
    mu.mem_write(CODE, code)
    for seg, off in CALLS:
        mu.mem_write(seg * 16 + off, b"\xcb")
    mu.mem_write(NOTE, b"\x31")
    for reg, value in ((x86.UC_X86_REG_CS, CODE >> 4), (x86.UC_X86_REG_DS, DGROUP), (x86.UC_X86_REG_SS, DGROUP),
                       (x86.UC_X86_REG_SP, 0xF000), (x86.UC_X86_REG_BP, 0xF100), (x86.UC_X86_REG_SI, 4)):
        mu.reg_write(reg, value)
    made = []

    def called(mu, address, size, _):
        for (seg, off), arguments in CALLS.items():
            if address == seg * 16 + off:
                sp = mu.reg_read(x86.UC_X86_REG_SP)
                made.append(((seg, off), bytes(mu.mem_read(DGROUP * 16 + sp + 4, arguments))))
                # (what a called routine may change; 1D0h:8 gives the far pointer the next two take)
                mu.reg_write(x86.UC_X86_REG_ES, 0x7777)
                mu.reg_write(x86.UC_X86_REG_AX, 0x1234)
                mu.reg_write(x86.UC_X86_REG_DX, 0x5678)
                mu.reg_write(x86.UC_X86_REG_BX, 0x9999)
                mu.reg_write(x86.UC_X86_REG_CX, 0x9999)

    mu.hook_add(unicorn.UC_HOOK_CODE, called)
    mu.emu_start(CODE, CODE + len(code), count=1000)
    return made, mu.reg_read(x86.UC_X86_REG_SP), mu.mem_read(NOTE, 1)[0]


@unittest.skipUnless(WOTR and unicorn, "DSUN_WOTR (the player's Wake of the Ravager folder) and unicorn")
class NarrationOnce(unittest.TestCase):
    def test_the_note_is_cleared_and_all_else_is_the_same(self):
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            theirs = f.read()
        ours = bytearray(theirs)
        patches = [p for p in ravager.PATCHES if p.name.startswith("narration_once")]
        self.assertEqual(len(patches), 4)
        for p in patches:
            self.assertEqual(theirs[p.offset:p.offset + len(p.original)], p.original, p.name)
            self.assertEqual(len(p.original), len(p.replacement), p.name)
            ours[p.offset:p.offset + len(p.replacement)] = p.replacement
        before, after = run(theirs[START:END]), run(bytes(ours[START:END]))
        self.assertEqual(len(before[0]), 5)
        self.assertEqual(before[0], after[0])   # (the same calls with the same arguments)
        self.assertEqual(before[1], after[1])   # (the stack)
        self.assertEqual((before[2], after[2]), (0x31, 0x63))

    def test_the_segment_words_filled_in_as_the_code_loads_stay(self):
        """A far call's segment is written in as the overlay loads: each stays at its place."""
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            theirs = f.read()
        for p in ravager.PATCHES:
            if p.name.startswith("narration_once"):
                self.assertNotIn(0x9A, theirs[p.offset:p.offset + len(p.original)], p.name)


if __name__ == "__main__":
    unittest.main()
