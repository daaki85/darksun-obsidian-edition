"""Ravager allows one summon at a time, even with New Spells off."""
import os
from pathlib import Path
import struct
import unittest

from unicorn import UC_HOOK_CODE

from test_far_init import ASMS, Machine, STACK_SEG, TSR


class SummonGuardTests(unittest.TestCase):
    def path_taken(self, spell, occupied, rules):
        machine = Machine(ASMS["DSCLOG2"])
        cpu = machine.mu
        base = TSR * 16
        cpu.mem_write(base + machine.sym["rules"], bytes([rules]))
        # Site 168 consumed its site number. IRET resumes at file 86720h.
        # Relocate both the helper's DS-relative read and the game's 0388h selector
        # to the same combatants segment (ravlog's layout).
        load = 0x1000
        combatants = load + 0x3F49
        cpu.mem_write(combatants * 16 + 0xC3F, bytes([occupied]))
        machine.set(CS=TSR, DS=load + 0x47E0, SS=STACK_SEG, SP=0x100, BP=0x200, SI=0, DI=0)
        cpu.mem_write(STACK_SEG * 16 + 0x206, struct.pack("<H", spell))
        cpu.mem_write(STACK_SEG * 16 + 0x100, struct.pack("<HHH", 0x6720, 0, 2))
        paths = {0x6730: "reject", 0x673F: "switch", 0x6887: "place"}
        if os.environ.get("DSUN_WOTR"):
            # Run through the game's check with the combatants segment relocated.
            with (Path(os.environ["DSUN_WOTR"]) / "DSUN.EXE").open("rb") as game:
                game.seek(0x86720)
                cpu.mem_write(0x6720, game.read(0x1F))
            self.assertEqual(bytes(cpu.mem_read(0x6723, 3)), bytes.fromhex("b8 88 03"))
            cpu.mem_write(0x6724, struct.pack("<H", combatants))
        else:
            # Model the guard at the original return point on machines without game files.
            paths[0x6720] = "reject" if occupied else "switch"

        def stop(mu, address, size, data):
            if address in paths:
                mu.emu_stop()

        cpu.hook_add(UC_HOOK_CODE, stop)
        cpu.emu_start(base + machine.sym["hs_summon_s"], 0x6888, count=400)
        return paths[machine.reg("IP")]

    def test_one_summon_at_a_time(self):
        # Mordenkainen's Sword, Bigby's Clenched Fist, Monster Summoning VI and VII.
        for spell in (88, 92, 96, 106):
            for rules in (0, 32):
                with self.subTest(spell=spell, rules=rules):
                    self.assertIn(self.path_taken(spell, False, rules), ("switch", "place"))
                    self.assertEqual(self.path_taken(spell, True, rules), "reject")
