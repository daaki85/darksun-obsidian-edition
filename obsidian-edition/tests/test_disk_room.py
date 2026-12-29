"""No save on a disk with no room for it: the games' own check patched (gamepatch.disk_checks), run in an emulated CPU, and
the Loader's words that tell it (quicksave.QuickSave._room_told)."""
import struct
import unittest
from unittest import mock

from dsloader import gamepatch, quicksave as q, ravager, ravlog

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_INTR, UC_MODE_16, x86_const as r
except ImportError:
    Uc = None

CODE, SHOW, DS, SS = 0x1000, 0x3000, 0x4000, 0x6000
BP, SP = 0x800, 0x700
LAYOUTS = (("Shattered Lands", gamepatch, q.QuickSave().layout), ("Wake of the Ravager", ravager, ravlog.QUICK_LAYOUT))


def _patch(module):
    return next(p for p in module.PATCHES if p.name == "save_needs_room")


@unittest.skipIf(Uc is None, "needs unicorn")
class CheckTests(unittest.TestCase):
    def run_check(self, module, low, room, need, words):
        """(The texts shown, whether the save goes on, SP at the end) with ROOM free by DOS and NEED for a save."""
        code = bytearray(_patch(module).replacement)
        calls = [i for i in range(len(code) - 4) if code[i] == 0x9A]
        self.assertEqual(len(calls), 1)
        struct.pack_into("<HH", code, calls[0] + 1, 0, SHOW)  # (as the overlay loader does its segment)
        uc = Uc(UC_ARCH_X86, UC_MODE_16)
        uc.mem_map(0, 0x100000)
        uc.mem_write(CODE * 16, bytes(code))
        uc.mem_write(SHOW * 16, b"\xcd\x60\xcb")  # int 60h / retf
        uc.mem_write(DS * 16 + low, words)
        uc.mem_write(SS * 16 + BP - 0x12, struct.pack("<II", need, room))
        for reg, value in ((r.UC_X86_REG_CS, CODE), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_BP, BP),
                           (r.UC_X86_REG_SP, SP), (r.UC_X86_REG_EAX, need)):
            uc.reg_write(reg, value)
        shown = []

        def text(uc, number, _):
            sp = SS * 16 + uc.reg_read(r.UC_X86_REG_SP)
            at, seg = struct.unpack("<HH", uc.mem_read(sp + 4, 4))
            shown.append(bytes(uc.mem_read(seg * 16 + at, 24)).split(b"\0")[0])
        uc.hook_add(UC_HOOK_INTR, text)
        module_out = {gamepatch: 0x69211 - 0x6917D, ravager: 0x70CE5 - 0x70C4D}[module]
        on = CODE * 16 + len(code)
        ended = []
        uc.hook_add(4, lambda uc, at, size, _: (ended.append(at), uc.emu_stop()) if at in (on, CODE * 16 + module_out) else None)
        uc.emu_start(CODE * 16, 0, count=200)
        self.assertEqual(uc.reg_read(r.UC_X86_REG_SP), SP)
        return shown, ended[0] == on

    def test_both_games(self):
        for game, module, layout in LAYOUTS:
            for room, words, want in ((262 << 20, q.ROOM_LOW, ([], True)),
                                      (262 << 20, q.NO_ROOM, ([b"NO ROOM ON DISK"], False)),
                                      (2 << 20, q.ROOM_LOW, ([q.ROOM_LOW], False)),
                                      (1 << 20, q.ROOM_LOW, ([q.ROOM_LOW], False))):
                with self.subTest(game=game, room=room, words=words):
                    self.assertEqual(self.run_check(module, layout.room_low, room, 1350000, words + b"\0"), want)

    def test_the_call_is_where_the_game_relocates_it(self):
        """Both far calls' segment words stay where they were: the game writes its segments there as the overlay loads."""
        for game, module, _ in LAYOUTS:
            p = _patch(module)
            for i in range(len(p.original) - 4):
                if p.original[i] == 0x9A:
                    self.assertEqual(p.replacement[i + 3:i + 5], p.original[i + 3:i + 5], game)


class WordsTests(unittest.TestCase):
    def setUp(self):
        self.mem = {}
        self.gd = mock.Mock(ds=DS)
        self.gd.guest.read.side_effect = lambda at, n: self.mem[at]
        self.gd.guest.write.side_effect = lambda at, data: self.mem.__setitem__(at, data)

    def look(self, qs, free, now):
        with mock.patch.object(q, "disk_free", return_value=free):
            qs._room_told(self.gd, now)

    def test_told_and_taken_back(self):
        for game, _, layout in LAYOUTS:
            with self.subTest(game=game):
                qs = q.QuickSave()
                qs.layout, at = layout, DS * 16 + layout.room_low
                self.mem[at] = q.ROOM_LOW
                self.look(qs, 500 << 20, 1.0)
                self.assertEqual(self.mem[at], q.ROOM_LOW)
                self.look(qs, 0, 1.5)
                self.assertEqual(self.mem[at], q.ROOM_LOW)  # (once a second)
                self.look(qs, 0, 2.5)
                self.assertEqual(self.mem[at], q.NO_ROOM)
                self.look(qs, None, 4.0)  # (the disk not read: the game saves as it did)
                self.assertEqual(self.mem[at], q.ROOM_LOW)

    def test_never_over_anything_else(self):
        qs = q.QuickSave()
        at = DS * 16 + qs.layout.room_low
        self.mem[at] = b"not the game's text"[:len(q.ROOM_LOW)]
        self.look(qs, 0, 1.0)
        self.gd.guest.write.assert_not_called()


if __name__ == "__main__":
    unittest.main()
