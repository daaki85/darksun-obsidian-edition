"""The talk menu's fixes, run in an emulated CPU (needs unicorn, else skipped): the paging (gamepatch's
menu_page, ravager's menu_page_up and menu_page_down), a new menu paged from its first line, not from
where the last menu's paging left off (a kept bug of the original that Shattered Lands Enhanced lists);
and the menu command itself (menu_command, both games): a line past the 12th not written over the running
scripts' return places, and a menu with no line on closing the talk, not asked for ever."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

CODE, DATA = 0x1000, 0x20000  # the code (CS 0) and the data segment, linear


def run(code: bytes, words: dict, bytes_: dict = None, ax: int = 0x1234):
    """Run CODE with DS's words and bytes set; the data segment after it."""
    uc = Uc(UC_ARCH_X86, UC_MODE_16)
    uc.mem_map(0, 0x40000)
    uc.mem_write(CODE, code)
    for at, value in words.items():
        uc.mem_write(DATA + at, struct.pack("<H", value & 0xFFFF))
    for at, value in (bytes_ or {}).items():
        uc.mem_write(DATA + at, bytes((value,)))
    uc.reg_write(r.UC_X86_REG_DS, DATA >> 4)
    uc.reg_write(r.UC_X86_REG_SS, 0x3000)
    uc.reg_write(r.UC_X86_REG_SP, 0x100)
    uc.reg_write(r.UC_X86_REG_AX, ax)
    uc.emu_start(CODE, CODE + len(code), timeout=1000000, count=200)
    word = lambda at: struct.unpack("<h", uc.mem_read(DATA + at, 2))[0]
    byte = lambda at: uc.mem_read(DATA + at, 1)[0]
    return word, byte


@unittest.skipIf(Uc is None, "unicorn not installed")
class MenuPagingTests(unittest.TestCase):
    def test_sl_new_menu_sets_the_paging_to_0(self):
        p = {x.name: x for x in gamepatch.PATCHES}["menu_page"]
        word, byte = run(p.replacement, {0x1F0A: 0x0700, 0x5502: 0x0903})
        self.assertEqual((byte(0x1F0A), word(0x1F0B), byte(0x5502)), (0xFF, 0, 0))
        self.assertEqual(byte(0x5503), 9)  # (the menu's count, beside the first line, kept)

    def _sequel(self, name, top, count, stale):
        p = {x.name: x for x in ravager.PATCHES}[name]
        word, byte = run(p.replacement, {0x044C: stale}, {0x6321: top, 0x6322: count})
        return word(0x044C), byte(0x6321)

    def _sequel_original(self, name, top, count):
        """The game's own block with its paging word in step with the first line (as it is within one menu)."""
        p = {x.name: x for x in ravager.PATCHES}[name]
        word, byte = run(p.original, {0x044C: top}, {0x6321: top, 0x6322: count})
        return word(0x044C), byte(0x6321)

    def test_sequel_pages_from_the_menu_s_first_line(self):
        # a new menu of 12 lines (first line 0) after a menu left its paging at 3: down shows line 5 on
        self.assertEqual(self._sequel("menu_page_down", 0, 12, 3), (5, 5))
        self.assertEqual(self._sequel("menu_page_up", 5, 12, 8), (0, 0))

    def test_sequel_same_as_the_game_within_one_menu(self):
        for count in range(0, 20):
            for top in range(0, max(1, count - 4)):
                for name in ("menu_page_down", "menu_page_up"):
                    self.assertEqual(self._sequel(name, top, count, 77), self._sequel_original(name, top, count),
                                     (name, top, count))

    SCRIPTS = 0x2000  # (the scripts' data segment, where DOS would have put it)

    def _menu(self, patches, lines, answers=(1,), old=False):
        """The menu command's block (menu_command) run on LINES, (place, on) each, the window answering ANSWERS in
        turn: (what it called, the scripts' data from 27Dh to 311h). Calls out of the block are met by stand-ins."""
        p = {x.name: x for x in patches}["menu_command"]
        near, far, scripts, end, close = (
            ((0x98E4, 0xD55D, 0xD15F, 0xC619, 0xC5F8, 0x99D5, 0xB29A, 0xAB89), 0x4251, 0x3781, 0x1F1D, 0x1F11)
            if patches is gamepatch.PATCHES else
            ((0xC5BE, 0xFB29, 0xF738, 0xECDB, 0xECC5, 0xC681, 0xDB98, 0xD5E7), 0x4702, 0x3C13, 0x25D4, 0x25C8))
        names = dict(zip(near, ("skip", "text", "value", "peek", "step", "enter", "show", "stop")))
        code = p.original if old else p.replacement
        code = code.replace(struct.pack("<H", scripts), struct.pack("<H", self.SCRIPTS))  # (as DOS relocates them)
        code = code.replace(b"\x00" + struct.pack("<H", far), b"\x00\x30\x00")
        uc = Uc(UC_ARCH_X86, UC_MODE_16)
        uc.mem_map(0, 0x40000)
        uc.mem_write(p.offset, code)
        uc.reg_write(r.UC_X86_REG_DS, 0x4000)
        uc.reg_write(r.UC_X86_REG_SS, 0x3000)
        uc.reg_write(r.UC_X86_REG_SP, 0x1F0)
        uc.reg_write(r.UC_X86_REG_BP, 0x200)
        uc.mem_write(0x30200, b"\xFF\xFF")  # (the caller's bp, beside the count)
        uc.mem_write(0x301FF, b"\0")
        values = [v for place, on in lines for v in (place, on)]
        calls, answers, peeks = [], list(answers), [0]
        reg = lambda name: uc.reg_read(getattr(r, "UC_X86_REG_" + name))
        stack = lambda n: struct.unpack("<H", uc.mem_read(0x30000 + reg("SP") + 2 * n, 2))[0]
        ended = p.offset + len(code)

        def leave_to(drop, ax=None):
            back = stack(0)
            uc.reg_write(r.UC_X86_REG_SP, reg("SP") + drop)
            if ax is not None:
                uc.reg_write(r.UC_X86_REG_AX, ax)
            uc.reg_write(r.UC_X86_REG_CS, 0)  # (back from a far call too)
            uc.reg_write(r.UC_X86_REG_IP, back)

        def step(_uc, at, _size, _user):
            if at == ended:
                uc.emu_stop()
            elif at in (0x300 + 0x48, 0x300 + 0x25):
                if at == 0x348:
                    calls.append(("line", stack(2) & 0xFF))
                    leave_to(4)
                else:
                    calls.append(("ask",))
                    if not answers:
                        uc.emu_stop()
                    else:
                        leave_to(4, 0x5500 | answers.pop(0))
            elif at in names and not p.offset <= at < ended:
                name = names[at]
                if name == "peek":
                    leave_to(2, 0x4A if peeks[0] == len(lines) else 1)
                    peeks[0] += 1
                elif name == "value":
                    leave_to(2, values.pop(0))
                elif name == "show":
                    calls.append(("say", stack(2) & 0xFF, stack(0), stack(1)))
                    uc.reg_write(r.UC_X86_REG_SP, reg("SP") + 6)  # (its own end: add sp,6 / ret)
                    leave_to(2)
                elif name == "stop":
                    calls.append(("stop", reg("SP"), reg("BP")))
                    uc.emu_stop()
                else:
                    if name == "enter":
                        calls.append(("enter", stack(1)))
                    leave_to(2, 0x1111)

        uc.hook_add(UC_HOOK_CODE, step)
        # the far calls go to segment 30h: 300h + the entry; the loop is entered as the game enters it, at the look for the end
        uc.emu_start(p.offset + 0x61, 0, timeout=5000000, count=20000)
        return calls, bytes(uc.mem_read(self.SCRIPTS * 16 + 0x27D, 0x311 - 0x27D)), (end, close)

    def test_the_lines_and_the_answer_as_the_game_s(self):
        for patches in (gamepatch.PATCHES, ravager.PATCHES):
            for lines, answers in (([(0x111, 1)], (1,)), ([(0x111, 1), (0x222, 0), (0x333, 1)], (0, 3, 2)),
                                   ([(0x100 + n, n % 3 != 0) for n in range(12)], (0, 8))):
                game = self._menu(patches, lines, answers, old=True)
                self.assertEqual(self._menu(patches, lines, answers), game)
                self.assertEqual(game[0][-1][0], "enter")

    def test_a_menu_with_no_line_on_closes_the_talk(self):
        for patches in (gamepatch.PATCHES, ravager.PATCHES):
            for lines in ([], [(0x111, 0)], [(0x111, 0), (0x222, 0)]):
                self.assertEqual(self._menu(patches, lines, (0, 0), old=True)[0], [("ask",)] * 3)  # (for ever)
                calls, _, (end, close) = self._menu(patches, lines)
                # (what was said waits for its click, the talk closes, every script ends; the stack as the caller left it)
                self.assertEqual(calls, [("say", 115, end, 0x4000), ("say", 115, close, 0x4000), ("stop", 0x202, 0xFFFE)])

    def test_a_line_past_the_12th_leaves_the_scripts_places(self):
        for patches in (gamepatch.PATCHES, ravager.PATCHES):
            for count in range(1, 26):  # (the menu command stops at 25 lines)
                lines = [(0x1000 + n, 1) for n in range(count)]
                calls, ours, _ = self._menu(patches, lines)
                calls_then, game, _ = self._menu(patches, lines, old=True)
                self.assertEqual(calls, calls_then)
                self.assertEqual(ours[0x7C:], game[0x7C:])  # (each line on or off, at 2F9h)
                self.assertEqual(ours[:24], game[:24])
                self.assertEqual(ours[24:0x7C], bytes(0x7C - 24))
                self.assertEqual(any(game[24:0x7C]), count > 12, count)  # (the game's own fault: the places from 295h)


if __name__ == "__main__":
    unittest.main()
