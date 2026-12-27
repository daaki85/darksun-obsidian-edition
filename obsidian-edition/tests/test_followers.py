"""Those who follow the party keep up with it (gamepatch and ravager "follower_pace", "far_search"): the search for a far
way, the games' own code and the Loader's, run on made-up places."""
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
CODE, DS, SS = 0x3000, 0x5000, 0x7000  # segments
BP, LONG = 0x700, 87  # (LONG: the test's own length; a search is made if it is run to its end)
# (the program, the patches, the test's place, the game's clock, the last far search's time)
GAMES = {"Shattered Lands": (SL, gamepatch.PATCHES, 0x203C8, 0x11D6, 0x164C),
         "Wake of the Ravager": (WOTR, ravager.PATCHES, 0x23C3B, 0x145E, 0x19AE)}


def patch(patches, name):
    return next(p for p in patches if p.name == name)


@unittest.skipIf(Uc is None or not (SL and WOTR), "needs unicorn and both games' files")
class FarSearchTests(unittest.TestCase):
    def searches(self, game, patched, distance, since, who=9, last=0):
        """Whether creature WHO, DISTANCE squares from its goal, looks for a way SINCE ticks after LAST's search; the
        time noted then (None: the old one) and by whom."""
        folder, patches, at, clock, noted = GAMES[game]
        base, now = at - 0x1000, 100000
        with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
            f.seek(base)
            code = bytearray(f.read(0x2000))
        test = patch(patches, "far_search")
        self.assertEqual((bytes(code[0x1000:0x1000 + LONG]), len(test.original), len(test.replacement)),
                         (test.original, LONG, LONG))
        if patched:
            code[0x1000:0x1000 + LONG] = test.replacement
        measure = code.index(b"\x9a", 0x1000) + 1  # (the call that measures: here it answers DISTANCE)
        struct.pack_into("<HH", code, measure, 0, CODE - 0x100)
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(CODE * 16, bytes(code))
        mu.mem_write((CODE - 0x100) * 16, b"\xb8" + struct.pack("<H", distance) + b"\xcb")
        mu.mem_write(DS * 16 + clock, struct.pack("<I", now))
        mu.mem_write(DS * 16 + noted, struct.pack("<I", now - since))
        if patched:
            mu.mem_write(DS * 16 + noted + 2, struct.pack("<H", last))
        for register, value in ((r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, SS), (r.UC_X86_REG_CS, CODE),
                                (r.UC_X86_REG_SP, 0x600), (r.UC_X86_REG_BP, BP), (r.UC_X86_REG_SI, who)):
            mu.reg_write(register, value)
        ip = 0x1000
        for _ in range(80):
            mu.emu_start(mu.reg_read(r.UC_X86_REG_CS) * 16 + ip, 0, count=1)
            ip = mu.reg_read(r.UC_X86_REG_IP)
            if mu.reg_read(r.UC_X86_REG_CS) == CODE and not 0x1000 <= ip < 0x1000 + LONG:
                break
        else:
            self.fail("never ended")
        time, by = struct.unpack("<HH", mu.mem_read(DS * 16 + noted, 4))
        return ip == 0x1000 + LONG, None if time == (now - since) & 0xFFFF else time == now & 0xFFFF, by

    def test_a_near_way_is_always_looked_for(self):
        for game in GAMES:
            self.assertEqual(self.searches(game, True, 24, 0)[:2], (True, None))

    def test_a_far_one_notes_its_time(self):
        for game in GAMES:
            with self.subTest(game):
                self.assertEqual(self.searches(game, True, 25, 40), (True, True, 9))
                # the game's own notes it only once a way is found, so one with no way looks at every turn
                self.assertEqual(self.searches(game, False, 25, 40)[:2], (True, None))

    def test_the_next_waits_and_all_get_their_turn(self):
        for game in GAMES:
            for who, last, since, looks in ((9, 5, 10, False), (9, 5, 18, True), (5, 9, 18, False), (5, 9, 26, True),
                                            (9, 9, 18, False), (9, 9, 26, True)):
                with self.subTest(game, who=who, last=last, since=since):
                    self.assertEqual(self.searches(game, True, 40, since, who, last)[0], looks)

    def test_the_games_own_note_is_gone(self):
        for game, (folder, patches, *_rest) in GAMES.items():
            note = patch(patches, "far_search_time")
            self.assertEqual(note.replacement, b"\x90" * len(note.original), game)


if __name__ == "__main__":
    unittest.main()
