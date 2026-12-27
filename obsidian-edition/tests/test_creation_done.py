"""A click or a key while the creation screen's DONE is running: no button's of the screen (both games' "cr_done_clicks").

The start of the screen's own handler is in the patch, so its choice by message runs here without the game's files."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16, Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = None

STACK, AT = 0x8000, 0x100
OPEN, CLICK, KEY = 1, 2, 6
NOTHING, REFUSED, BUTTONS, KEYS = "nothing", "refused", "buttons", "keys"
MARK = 0x46                             # (its DS address: a byte of a message the C library never prints in play)
#: each game's: the place the opening sets to 0 and its size, and where the handler goes on
#: from its start (nothing, no answer at all, a button's click, a key), counted from the patch's first byte
GAMES = ((gamepatch, 0x11DA, 2, {0x163: NOTHING, 0x181: REFUSED, 0x43: BUTTONS, 0x21: KEYS}),
         (ravager, 0x1462, 1, {0x15A: NOTHING, 0x178: REFUSED, 0x42: BUTTONS, 0x20: KEYS}))


def handled(code, message, mark, opened_at, ways):
    """(where the handler goes on or its answer, the mark after, the opening's word after)"""
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x10000)
    mu.mem_write(AT, code)
    mu.mem_write(MARK, bytes([mark]))
    mu.mem_write(opened_at, b"\x34\x12")
    mu.reg_write(r.UC_X86_REG_BP, STACK)
    mu.reg_write(r.UC_X86_REG_SP, STACK - 2)
    mu.mem_write(STACK, struct.pack("<HHHH", 0, 0, 0, message))
    went = []

    def step(mu, at, size, _):
        if not AT <= at < AT + len(code):
            went.append(at - AT)
            mu.emu_stop()
        elif bytes(mu.mem_read(at, 1)) == b"\xcb":          # (the handler's own end: LEAVE, RETF)
            assert mu.reg_read(r.UC_X86_REG_SP) == STACK + 2
            went.append(mu.reg_read(r.UC_X86_REG_AX))
            mu.emu_stop()

    mu.hook_add(UC_HOOK_CODE, step)
    mu.emu_start(AT, 0, count=40)
    return ways.get(went[0], went[0]), mu.mem_read(MARK, 1)[0], struct.unpack("<H", mu.mem_read(opened_at, 2))[0]


def machine(code):
    mu = Uc(UC_ARCH_X86, UC_MODE_16)
    mu.mem_map(0, 0x10000)
    mu.mem_write(AT, code)
    mu.reg_write(r.UC_X86_REG_BP, STACK)
    mu.reg_write(r.UC_X86_REG_SP, STACK - 2)
    return mu


def marked(patches, name, first, last, marks, sheet, second_at, second):
    """The answer (AX) of the routine that reads the marks of rows FIRST to LAST, MARKS' bits set from the first."""
    head, tail = getattr(patches["cr_marked_first"], name), getattr(patches["cr_marked_second"], name)
    mu = machine(head + b"\x90" * 5 + tail)                     # (the game's call to a button's state: played by the hook)
    call = AT + len(head)
    frame = STACK - 2
    mu.mem_write(STACK, struct.pack("<HHHIHH", 0, 0, 0, 0x12345678, first, last))
    mu.reg_write(r.UC_X86_REG_SP, frame - 2)                    # ([BP-2] the state, SI below it)
    mu.mem_write(sheet, struct.pack("<HH", 0x4000, 0))
    mu.mem_write(0x4000 + second_at, bytes([0xF8 | second]))

    def step(mu, at, size, _):
        if at == call:
            window, row, state = struct.unpack("<IIH", mu.mem_read(mu.reg_read(r.UC_X86_REG_SP), 10))
            assert window == 0x12345678 and first <= row <= last
            mu.mem_write(state, struct.pack("<H", 2 if marks >> (row - first) & 1 else 0))

    mu.hook_add(UC_HOOK_CODE, step)
    mu.emu_start(AT, AT + len(head) + 5 + len(tail), count=400)
    assert mu.reg_read(r.UC_X86_REG_SP) == frame - 2
    return mu.reg_read(r.UC_X86_REG_AX)


@unittest.skipUnless(Uc, "needs unicorn")
class CreationDoneTests(unittest.TestCase):
    def test_a_click_and_a_key_are_refused_only_while_done_runs(self):
        for module, opened_at, size, ways in GAMES:
            patches = {p.name: p for p in module.PATCHES}
            code, begun = patches["cr_done_clicks"].replacement, patches["cr_done_begun"].replacement
            self.assertEqual(begun, b"\xc6\x06" + struct.pack("<HB", MARK, 0xFE))
            for mark in (0xFF, 0xFE):
                with self.subTest(game=module.__name__, mark=mark):
                    run = lambda message: handled(code, message, mark, opened_at, ways)  # noqa: E731
                    self.assertEqual(run(OPEN), (0xFFFF, 0xFF, 0 if size == 2 else 0x1200))
                    self.assertEqual(run(CLICK), (BUTTONS if mark == 0xFF else REFUSED, mark, 0x1234))
                    self.assertEqual(run(KEY), (KEYS if mark == 0xFF else REFUSED, mark, 0x1234))
                    self.assertEqual(run(3)[1:], (mark, 0x1234))
                    self.assertNotIn(run(3)[0], (BUTTONS, KEYS))

    def test_done_s_end_takes_the_mark_back(self):
        """The next character's board takes clicks again, and the stack and the window's place are as the game leaves them."""
        for module, window in ((gamepatch, 0xEA2), (ravager, 0x1134)):
            patches = {p.name: p for p in module.PATCHES}
            for name in ("original", "replacement"):
                mu = machine(getattr(patches["cr_done_over"], name) + b"\x90" * 12
                             + getattr(patches["cr_done_over_stack"], name))
                mu.mem_write(MARK, b"\xfe")
                mu.mem_write(window, b"\x11\x22\x33\x44")
                mu.reg_write(r.UC_X86_REG_SP, STACK - 12)       # (two calls' six bytes each)
                mu.emu_start(AT, AT + 27)
                self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), STACK)
                self.assertEqual(bytes(mu.mem_read(window, 4)), bytes(4))
                self.assertEqual(mu.mem_read(MARK, 1)[0], 0xFE if name == "original" else 0)

    def test_the_board_itself_is_closed(self):
        """DONE's last window to close is the list's first, whatever the spells' window left as the window on show."""
        for module, shown, first in ((gamepatch, 0x11A4, 0xA12F), (ravager, 0x1431, 0xA105)):
            patch = {p.name: p for p in module.PATCHES}["cr_done_board"]
            for code, left in ((patch.original, 0), (patch.replacement, 0x5A460004)):
                mu = machine(code)
                mu.mem_write(shown, bytes(4))
                mu.mem_write(first, struct.pack("<I", 0x5A460004))
                mu.emu_start(AT, AT + len(code))
                self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), STACK - 6)
                self.assertEqual(struct.unpack("<I", mu.mem_read(STACK - 6, 4))[0], left)

    def test_the_second_sphere_is_not_among_the_marks(self):
        """The routine that reads a page's marks: the game's answer, less the row of an Elementalist's second sphere."""
        for module, sheet, second_at in ((gamepatch, 0x119C, 0x45), (ravager, 0x1429, 0x3F)):
            patches = {p.name: p for p in module.PATCHES}
            for first, last in ((0x7FA, 0x7FD), (0x7F6, 0x7F8)):
                for marks in range(1 << (last - first + 1)):
                    for second in range(5):
                        answers = [marked(patches, name, first, last, marks, sheet, second_at, second)
                                   for name in ("original", "replacement")]
                        own = 0x80 >> (second - 1) if second and first == 0x7FA else 0
                        self.assertEqual(answers, [answers[0], answers[0] & ~own])

    def test_done_is_out_of_use_without_a_sphere(self):
        """The loop over the classes: a cleric, druid or ranger without a sphere clears the answer (CX, the sequel's CL)."""
        for module, sheet, classes, sphere in ((gamepatch, 0x119C, 0x21, 0x4982), (ravager, 0x1429, 0x1B, 0x42C2)):
            code = {p.name: p for p in module.PATCHES}["cr_done_ranger"].replacement
            for which in range(1, 9):
                for marked_sphere in (0, 0x40):
                    mu = machine(code)
                    mu.mem_write(sheet, struct.pack("<HH", 0x4000, 0))
                    mu.mem_write(0x4000 + classes, bytes([which]))
                    mu.mem_write(sphere, struct.pack("<H", marked_sphere))
                    mu.reg_write(r.UC_X86_REG_AX, 0)
                    mu.reg_write(r.UC_X86_REG_CX, 1)
                    mu.emu_start(AT, AT + len(code))
                    self.assertEqual(mu.reg_read(r.UC_X86_REG_CX), 0 if which in (1, 2, 7) and not marked_sphere else 1)

    def test_the_last_character_s_new_spells_are_forgotten(self):
        self.blanked("cr_blank_new_spells", 0x45, 0x3F)

    def test_the_slot_s_last_status_is_forgotten(self):
        """(in a dead member's place the next was dead too, and got no spells to choose)"""
        self.blanked("cr_new_alive", 0x1C, 0x14)

    def blanked(self, name, in_the_first, in_the_sequel):
        """Patch NAME writes what the game's code there writes, and 0 to one byte more."""
        for module, more_at in ((gamepatch, in_the_first), (ravager, in_the_sequel)):
            patch = {p.name: p for p in module.PATCHES}[name]
            records = []
            for code in (patch.original, patch.replacement):
                mu = machine(code)
                mu.mem_write(0x4000, b"\xa5" * 0x48)
                mu.reg_write(r.UC_X86_REG_BX, 0x4000)
                mu.reg_write(r.UC_X86_REG_DI, 0x1234)
                mu.emu_start(AT, AT + len(code))
                self.assertEqual((mu.reg_read(r.UC_X86_REG_BX), mu.reg_read(r.UC_X86_REG_DI), mu.reg_read(r.UC_X86_REG_SP)),
                                 (0x4000, 0x1234, STACK - 2))
                records.append(bytearray(mu.mem_read(0x4000, 0x48)))
            self.assertEqual(records[1][more_at], 0)
            records[1][more_at] = 0xA5
            self.assertEqual(*records)

    def test_the_sequel_s_powers_to_pick(self):
        """Every row: Mind Blank (30) once, no power twice, and Detonate (0) not given but to a psionicist's picks."""
        table = {p.name: p for p in ravager.PATCHES}["psi_table"].replacement
        rows = [table[i:i + 5] for i in (0, 5, 10)] + [table[15:]]
        for row, picks in zip(rows, (4, 4, 4, 17)):
            given = [power for power in row if power != 0xFF]
            self.assertEqual(len(set(given)), len(given))
            self.assertIn(30, given)
            self.assertNotIn(0, given)
            self.assertEqual(len(given) - 1, picks)


if __name__ == "__main__":
    unittest.main()
