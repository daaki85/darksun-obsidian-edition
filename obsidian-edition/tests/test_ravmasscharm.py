"""Mass Charm spares its caster's side (a bug of the game's, reports/spells-all-levels-review.md): DSCLOG2's MC_FRIEND
(from PROBE_SAVE's SIZE_SPARED) run in an emulated CPU on fake creatures, and the dice log's line for it
(ravlog.RavDiceLog.charm_friend). Needs nasm and unicorn for the helper's part."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import deathrules, dicelog, game, ravlog  # noqa: E402
from test_ravkits import ASM  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

TSR, GDS, SS = 0x1000, 0x6000, 0x7000
CREATURES = 0x4800
FIGHTERS = GDS + 0x3F49 - 0x47E0  # (the combatants' segment: DSCLOG2's FIGHTERS_SEG)
HLT = 0xFFF0
MASS_CHARM, CHARM_PERSON = 94, 2


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class HelperTests(unittest.TestCase):
    """SIZE_SPARED's first step, MC_FRIEND: a save's total ([BP-2]) made 101 when the spell ([BP+0Ah]) is Mass
    Charm and the target ([BP+6]) is on the caster's ([BP+8]) side (the creature's +15h; the party's summons, 4,
    counted as the party, 0). Combatant N is creature N + 10 here."""

    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(ASM)
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def save(self, spell, caster_side, target_side, caster=0, target=5):
        bp = 0x600
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(TSR * 16, self.image)
        mu.mem_write(GDS * 16 + 0x19C9, struct.pack("<HH", 0, CREATURES))
        for thing, side in ((caster, caster_side), (target, target_side)):
            mu.mem_write(FIGHTERS * 16 + 0xC33 + thing * 3, struct.pack("<BH", 2, thing + 10))
            mu.mem_write(CREATURES * 16 + (thing + 10) * 0x31 + 0x15, bytes((side,)))
        mu.mem_write(SS * 16 + bp + 6, struct.pack("<HHH", target, caster, spell))
        mu.mem_write(SS * 16 + bp - 2, bytes((12,)))
        sp = 0x7F0
        mu.mem_write(SS * 16 + sp - 2, struct.pack("<H", HLT))
        for reg, value in dict(cs=TSR, ds=GDS, es=0x1234, ss=SS, esp=sp - 2, ebp=bp, esi=0x3333, edi=0x4444,
                               eax=0x1111, ebx=0x2222, ecx=0x5555, edx=0x6666, eflags=0x2).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + reg.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["size_spared"], TSR * 16 + HLT, count=100000)
        self.assertEqual([mu.reg_read(x) & 0xFFFF for x in (
            r.UC_X86_REG_SP, r.UC_X86_REG_BP, r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_DX,
            r.UC_X86_REG_SI, r.UC_X86_REG_DI, r.UC_X86_REG_ES)],
            [sp, bp, 0x1111, 0x2222, 0x5555, 0x6666, 0x3333, 0x4444, 0x1234])
        return mu.mem_read(SS * 16 + bp - 2, 1)[0]

    def test_the_party_spared(self):
        self.assertEqual(self.save(MASS_CHARM, 0, 0), 101)
        self.assertEqual(self.save(MASS_CHARM, 0, 0, target=0), 101)  # (the caster herself)

    def test_the_partys_summons_spared(self):
        self.assertEqual(self.save(MASS_CHARM, 0, 4), 101)
        self.assertEqual(self.save(MASS_CHARM, 4, 0), 101)

    def test_a_foes_own_side_spared(self):
        self.assertEqual(self.save(MASS_CHARM, 7, 7), 101)

    def test_the_other_side_saves_as_ever(self):
        self.assertEqual(self.save(MASS_CHARM, 0, 7), 12)
        self.assertEqual(self.save(MASS_CHARM, 0, 1), 12)
        self.assertEqual(self.save(MASS_CHARM, 7, 0), 12)

    def test_other_spells_as_ever(self):
        self.assertEqual(self.save(CHARM_PERSON, 0, 0), 12)


class Game:
    def __init__(self, sides):
        self.sides = sides

    def _side(self, combatant):
        side = self.sides.get(combatant)
        return ravlog.RavGameData.side_of(ravlog.RavGameData.__new__(ravlog.RavGameData),
                                          b"" if side is None else bytes(game.CREATURE_SIDE) + bytes((side,)))

    def combatant_name(self, c):
        return {0: "Ar'Anda", 2: "Thy'rokh", 26: "Draxan"}.get(c, f"#{c}")

    def barrier(self, spell, target):
        return spell

    def energy_contained(self, combatant, spell):
        return False, False

    def spell_name(self, spell):
        return {MASS_CHARM: "Mass Charm"}.get(spell, "Charm Person")


class DiceLogTests(unittest.TestCase):
    """The dice log's line for a creature Mass Charm left alone: its save of 101 said as 'on the caster's side'."""

    def log(self, sides):
        log = ravlog.RavDiceLog.__new__(ravlog.RavDiceLog)
        log._stink, log._last_damage, log.deaths = None, None, deathrules.Rules(lambda *_: None)
        log.game = Game(sides)
        log._name = log.game.combatant_name
        return log

    def test_a_friend(self):
        log = self.log({0: 0, 2: 0, 26: 7, 30: 4})
        self.assertEqual(log._save_line(2, 0, MASS_CHARM, 5, 13, 101, 14),
                         "Thy'rokh's saving throw vs Mass Charm from Ar'Anda (spell): on Ar'Anda's side -> unaffected")
        self.assertTrue(log.charm_friend(MASS_CHARM, 0, 30))
        self.assertTrue(log.charm_friend(MASS_CHARM, 0, 0))

    def test_a_foe(self):
        log = self.log({0: 0, 26: 7})
        self.assertFalse(log.charm_friend(MASS_CHARM, 0, 26))
        self.assertFalse(log.charm_friend(CHARM_PERSON, 0, 0))
        self.assertFalse(log.charm_friend(MASS_CHARM, 0, None))
        self.assertFalse(dicelog.DiceLog.charm_friend(None, MASS_CHARM, 0, 0))  # (Shattered Lands: none)


if __name__ == "__main__":
    unittest.main()
