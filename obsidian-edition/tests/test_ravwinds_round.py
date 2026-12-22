"""How long Reverse Winds' marks last (DSCLOG2's ACID_ROUND at each round's start: RW_ROUND): the round a creature was
touched and the next, with the New spells rule on or off (the spell is the game's own), and never into another
fight. Run in an emulated CPU (needs unicorn and nasm, else skipped)."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_far_init import ASMS, STACK_SEG, TSR, Machine, Uc, shutil  # noqa: E402

DS = 0x5000                     # the game's data (all zero but FIRST_ROUND)
FIRST_ROUND = 0x54E
NEW_SPELLS = 32                 # (the rules' bit: DSCLOG2's RULE_NEW_SPELLS)
BACK = 0x3F80                   # where ACID_ROUND returns to


@unittest.skipUnless(Uc and shutil.which("nasm"), "needs unicorn and nasm")
class WindsRoundTests(unittest.TestCase):
    def rounds(self, new_spells, first):
        """Whether a combatant marked just before is in the winds after each of three rounds' starts; `first`:
        the first of them starts a fight."""
        machine = Machine(ASMS["DSCLOG2"])
        at, mu = TSR * 16, machine.mu
        mu.mem_write(at + machine.sym["rules"], bytes([NEW_SPELLS if new_spells else 0]))
        mu.mem_write(DS * 16, bytes(0x10000))
        now, last = at + machine.sym["rw_now"], at + machine.sym["rw_last"]
        mu.mem_write(now, b"\x01")
        mu.mem_write(last, b"\x01")
        got = []
        for n in range(3):
            mu.mem_write(DS * 16 + FIRST_ROUND, bytes([first and n == 0]))
            mu.mem_write(STACK_SEG * 16 + 0x700, struct.pack("<HHH", 0, BACK, 2))
            machine.set(CS=TSR, DS=DS, ES=0, SS=STACK_SEG, SP=0x700, BP=0x900)
            mu.emu_start(at + machine.sym["acid_round"], BACK * 16, count=300000)
            self.assertEqual((machine.reg("CS"), machine.reg("SP")), (BACK, 0x706))
            got.append(bool((mu.mem_read(now, 1)[0] | mu.mem_read(last, 1)[0]) & 1))
        return got

    def test_the_round_and_the_next(self):
        for new_spells in (True, False):
            with self.subTest(new_spells=new_spells):
                self.assertEqual(self.rounds(new_spells, first=False), [True, False, False])

    def test_not_into_another_fight(self):
        for new_spells in (True, False):
            with self.subTest(new_spells=new_spells):
                self.assertEqual(self.rounds(new_spells, first=True), [False, False, False])


if __name__ == "__main__":
    unittest.main()
