"""A chest left on the ground keeps what the player put in it when an area runs out of room for its things
(gamepatch and ravager "chest_kept"): both games' own loop and the Loader's, run on a small made-up area."""
import os
import struct
import sys
import unittest

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dsloader import gamepatch, ravager

SL, WOTR = os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR")
CODE, DS, SS, ENTRIES, ITEMS = 0x1000, 0x5000, 0x7000, 0x8000, 0x9000  # segments
STOP = 0xFFF0
NEAR, FAR = 100, 3000  # places in sight and out of it
BODY = (("chest, full", 1, 5, FAR, True), ("chest, empty", 1, 5, FAR, False), ("plain", 0, 3, FAR, False),
        ("chest in sight", 1, 5, NEAR, False), ("matters more", 0, 6, FAR, False), ("person", 2, 5, FAR, True))


class Game:
    def __init__(self, folder, patches, loop, code_base, entries, count, on, window, things, size, object_at,
                 thing_seg, thing_at, items, item_size, drop, delete, most):
        self.__dict__.update({k: v for k, v in locals().items() if k != "self"})


GAMES = {
    "Shattered Lands": Game(SL, gamepatch.PATCHES, 0x242AC, 0x20000, 0x6690, 0x1F72, 0x1F80,
                            (0x574A, 0x5746, 0x5748, 0x5744), 0x6694, 32, 0x1A, 0x4356 - 0x3972, 0xC36, 0x165D, 0x15,
                            0x4117, 0x3C39, 0x4E2),
    "Wake of the Ravager": Game(WOTR, ravager.PATCHES, 0x27D09, 0x20000, 0x67B7, 0x264E, 0x265B,
                                (0x6569, 0x6565, 0x6567, 0x6563), 0x67BB, 37, 0x1B, 0x47E0 - 0x3F49, 0xC33, 0x19C1,
                                0x17, 0x7B4A, 0x75BB, 0x5DC),
}


@unittest.skipIf(Uc is None or not (SL and WOTR), "needs unicorn and both games' files")
class ChestKeptTests(unittest.TestCase):
    def run_loop(self, game, patched, ask=5, everywhere=0, delete=0, entries=None):
        """The names of BODY's things dropped (a call of the routine that frees one), and of those deleted for good."""
        with open(os.path.join(game.folder, "DSUN.EXE"), "rb") as f:
            f.seek(game.code_base)
            code = bytearray(f.read(0x10000))
        if patched:
            patch = next(p for p in game.patches if p.name == "chest_kept")
            at = patch.offset - game.code_base
            self.assertEqual(bytes(code[at:at + len(patch.original)]), patch.original)
            self.assertEqual(len(patch.original), len(patch.replacement))
            code[at:at + len(patch.original)] = patch.replacement
        for routine in (game.drop, game.delete):
            code[routine:routine + 4] = bytes.fromhex("b80100cb")  # mov ax,1 / retf
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(CODE * 16, bytes(code))
        data = DS * 16
        mu.mem_write(data + game.on, struct.pack("<H", 1))
        mu.mem_write(data + game.entries, struct.pack("<HH", 0, ENTRIES))
        mu.mem_write(data + game.count, struct.pack("<H", entries or len(BODY)))
        mu.mem_write(data + game.items, struct.pack("<HH", 0, ITEMS))
        for at, value in zip(game.window, (0, 320, 0, 200)):
            mu.mem_write(data + at, struct.pack("<h", value))
        if game.folder == WOTR:
            for at, value in ((0x14D7, 0), (0x14DB, 320), (0x14D9, 0), (0x14DD, 200)):
                mu.mem_write(data + at, struct.pack("<h", value))
        for i, (_, kind, matters, x, holds) in enumerate(BODY):
            thing = 60 + i
            mu.mem_write(ENTRIES * 16 + i * 8, struct.pack("<hhbBh", x, 100, 0, matters, thing))
            mu.mem_write(data + game.things + thing * game.size + game.object_at, struct.pack("<h", 1000 + i))
            mu.mem_write((DS - game.thing_seg) * 16 + game.thing_at + thing * 3, struct.pack("<BH", kind, i))
            mu.mem_write(ITEMS * 16 + i * game.item_size + 8, struct.pack("<H", 400 if holds else 9999))
        calls = {"drop": [], "delete": []}

        def watch(mu, address, size, _):
            offset = address - CODE * 16
            top = SS * 16 + mu.reg_read(r.UC_X86_REG_SP)
            if offset == game.drop:
                calls["drop"].append(BODY[struct.unpack("<H", mu.mem_read(top + 4, 2))[0] - 60][0])
            elif offset == game.delete:
                calls["delete"].append(BODY[struct.unpack("<H", mu.mem_read(top + 4, 2))[0]][0])

        from unicorn import UC_HOOK_CODE
        mu.hook_add(UC_HOOK_CODE, watch)
        mu.reg_write(r.UC_X86_REG_DS, DS)
        mu.reg_write(r.UC_X86_REG_SS, SS)
        mu.reg_write(r.UC_X86_REG_SP, 0x800)
        mu.reg_write(r.UC_X86_REG_SI, 0x1234)
        mu.mem_write(SS * 16 + 0x800, struct.pack("<HHHHH", STOP, CODE, ask, everywhere, delete))
        mu.reg_write(r.UC_X86_REG_CS, CODE)
        mu.emu_start(CODE * 16 + game.loop - game.code_base, CODE * 16 + STOP, count=200000)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SI), 0x1234)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_SP), 0x804)
        table = [struct.unpack_from("<h", mu.mem_read(ENTRIES * 16 + i * 8 + 6, 2))[0] for i in range(len(BODY))]
        for i, (name, *_) in enumerate(BODY):  # a dropped one's entry is its object again, to be made anew
            self.assertEqual(table[i], -(1000 + i) if name in calls["drop"] else 60 + i, name)
        return calls["drop"], calls["delete"]

    def test_only_the_full_chest_differs(self):
        for name, game in GAMES.items():
            for case in (dict(), dict(ask=3), dict(ask=9), dict(everywhere=1), dict(ask=6, everywhere=1),
                         dict(delete=1, entries=game.most - 50), dict(delete=1, ask=6, entries=game.most - 50)):
                with self.subTest(name, **case):
                    own, ours = self.run_loop(game, False, **case), self.run_loop(game, True, **case)
                    self.assertEqual(ours, tuple([n for n in went if n != "chest, full"] for went in own))

    def test_what_goes(self):
        for name, game in GAMES.items():
            with self.subTest(name):
                self.assertEqual(self.run_loop(game, False)[0], ["chest, full", "chest, empty", "plain", "person"])
                self.assertEqual(self.run_loop(game, True)[0], ["chest, empty", "plain", "person"])

    def test_a_deletion_for_good_stops_at_the_first(self):
        """With the area's table filling up, the loop deletes until 100 places are free: here after one."""
        for name, game in GAMES.items():
            with self.subTest(name):
                self.assertEqual(self.run_loop(game, False, delete=1), ([], ["chest, full"]))
                self.assertEqual(self.run_loop(game, True, delete=1), ([], ["chest, empty"]))


if __name__ == "__main__":
    unittest.main()
