"""USE_DRAW in both helpers: the USE screen's SPELLS LEFT line has the casts left as the game's own count stands when it is
drawn. The Loader's text had them once, and could be a cast behind the one paint (the playtest of 27 December 2026)."""
import os
import shutil
import struct
import unittest

try:
    from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16, Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = None

from dsloader import dicelog, ravlog
from test_dicelog import make_game

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
TSR, DS, SS, BACK = 0x1000, 0x5000, 0x7000, 0xFFF0


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class SpellsLeftTests(unittest.TestCase):
    def games(self):
        from dsloader import game
        from test_dsclog_drawing import build
        for asm, names in (("dsclog.asm", vars(game)), ("dsclog2.asm", ravlog.layout())):
            exe, sym = build(os.path.join(DOS, asm))
            yield asm, exe[struct.unpack_from("<H", exe, 8)[0] * 16:], sym, names["SLOTS_LEFT"], names["SLOTS_STRIDE"]

    def drawn(self, image, sym, wake, text, member, kind, level, counts):
        """The lines USE_DRAW draws, with the game's COUNTS {address: count}."""
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, bytes(image))
        mu.mem_write(TSR * 16 + sym["c_draw_line"], b"\xc2\x08\x00")
        mu.mem_write(TSR * 16 + sym["slots_text"] + member * dicelog.SLOTS_SIZE, text.encode("latin-1") + b"\0")
        seg, off = (0x3E71 - 0x47E0, 0xB44) if wake else (0x3931 - 0x4356, 0x25B)  # (USE_WHO_SEG)
        mu.mem_write((DS + seg) * 16 + off, struct.pack("<H", member))
        mu.mem_write(DS * 16 + (0x43E8 if wake else 0x4AE8) + member, bytes((dicelog.SLOT_LIST[kind],)))  # (USE_LIST)
        mu.mem_write(DS * 16 + (0x43EC if wake else 0x4AEC), bytes((level,)))  # (USE_LEVEL)
        for at, count in counts.items():
            mu.mem_write(DS * 16 + at, bytes((count,)))
        lines = []

        def line(mu, at, size, _):
            off, seg_ = struct.unpack("<2H", mu.mem_read(SS * 16 + mu.reg_read(r.UC_X86_REG_SP) + 2, 4))
            lines.append(bytes(mu.mem_read(seg_ * 16 + off, 40)).split(b"\0")[0].decode())
        at = TSR * 16 + sym["c_draw_line"]
        mu.hook_add(UC_HOOK_CODE, line, begin=at, end=at)
        mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", BACK))
        for name, value in dict(cs=TSR, ds=DS, ss=SS, esp=0x7FC, eflags=2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(TSR * 16 + sym["use_draw"], TSR * 16 + BACK, count=20000)
        self.assertEqual((mu.reg_read(r.UC_X86_REG_SP), mu.reg_read(r.UC_X86_REG_IP)), (0x7FE, BACK))
        return lines

    def test_the_games_own_count(self):
        log = make_game()
        log.game.no_spells = lambda member: False
        log.game.spell_slots = lambda member: [("Wizard", [(1, 9, 9), (2, 9, 12)]), ("Priest", [(1, 9, 9), (7, 9, 9)])]
        text = log.slots_lines(0)
        for asm, image, sym, left, stride in self.games():
            for member in range(4):
                for kind, level, most in (("Wizard", 1, 9), ("Wizard", 2, 12), ("Priest", 1, 9), ("Priest", 7, 9)):
                    for count in (0, 3, 9, 10, 12, 19):
                        with self.subTest(asm=asm, member=member, kind=kind, level=level, count=count):
                            at = left[kind] + member * stride + level
                            counts = {at - 1: 77, at + 1: 77, at: count}  # (its neighbours are others')
                            self.assertEqual(self.drawn(image, sym, asm != "dsclog.asm", text, member, kind, level, counts),
                                             ["SPELLS LEFT", f"{dicelog.SLOT_KINDS[kind]} {count}/{most}"])

    def test_no_line_for_the_level(self):
        """A heading alone keeps its words, and a list with nothing draws nothing."""
        key = dicelog.SLOT_KEY | dicelog.SLOT_LIST["Wizard"] << 4
        text = chr(key) + "NO SPELLS IN ARMOUR"
        for asm, image, sym, _, _ in self.games():
            wake = asm != "dsclog.asm"
            self.assertEqual(self.drawn(image, sym, wake, text, 1, "Wizard", 1, {}), ["NO SPELLS IN ARMOUR"])
            self.assertEqual(self.drawn(image, sym, wake, text, 1, "Priest", 1, {}), [])


if __name__ == "__main__":
    unittest.main()
