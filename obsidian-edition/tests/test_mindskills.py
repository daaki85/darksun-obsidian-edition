"""The psionicist's proficiencies (mindskills.py): the rolls after a rest and a fight, what a save keeps, and both helpers'
part of the power check and the damage dice, run in an emulator."""
import struct
import unittest
from pathlib import Path
from types import SimpleNamespace

try:
    from unicorn import UC_ARCH_X86, UC_MODE_16, Uc, x86_const as reg
except ImportError:  # (the emulator is optional: these cases skip without it)
    Uc = None

from dsloader import dicelog, game, kits, mindskills as ms, proficiencies as p, speciesenemy, vulture
from test_dsclog_drawing import DOS
from test_proficiencies import AT, FIGHTER, PSIONICIST, Attack, Helped, four

BALLISTIC, LIFE_DRAINING, CRUSH, DETONATE = 3, 8, 22, 0


class LearningTests(unittest.TestCase):
    def test_the_levels_and_kits(self):
        self.assertEqual(p.learned({PSIONICIST: 9}, []), {p.FOCUS: 3, p.REJUVENATION: 5, p.HARNESS: 7, p.MANIPULATION: 9})
        self.assertEqual(p.learned({PSIONICIST: 4}, []), {p.FOCUS: 3})
        self.assertNotIn(p.MANIPULATION, p.learned({PSIONICIST: 20}, [kits.MIND_WARRIOR]))
        self.assertEqual(p.learned({PSIONICIST: 4, FIGHTER: 12}, []), {p.FOCUS: 3, p.BLIND: 12})  # (each by its class's level)
        self.assertEqual([p.change(p.HARNESS, k) for k in ([], [kits.MIND_WARRIOR])], [-1, 1])
        self.assertEqual([p.change(what, []) for what in (p.FOCUS, p.REJUVENATION, p.MANIPULATION)], [1, -1, -4])

    def test_the_focus_by_kit(self):
        self.assertEqual([ms.focus_of(k) for k in ([], [kits.MIND_BENDER], [kits.KINETICIST], [kits.TITAN_MIND], [kits.MIND_WARRIOR])],
                         [(1, 1, 1), (0, 1, 2), (2, 1, 0), (1, 2, 0), (1, 1, 1)])
        self.assertEqual([ms.discipline(n) for n in (0, 5, 6, 19, 20, 33)], [0, 0, 1, 1, 2, 2])
        self.assertEqual(ms.focus_text([]), "power scores 1 better")
        self.assertEqual(ms.focus_text([kits.KINETICIST]), "power scores 2 better in psychokinesis, 1 better in psychometabolism")

    def test_the_bit_leaves_the_species_enemy(self):
        value = speciesenemy.with_enemy(123456, speciesenemy.GIANTS)
        on = ms.with_focus(value, True)
        self.assertTrue(ms.focused(on))
        self.assertEqual((speciesenemy.enemy_of(on), ms.with_focus(on, False)), (speciesenemy.GIANTS, value))
        self.assertTrue(ms.focused(speciesenemy.with_enemy(on, speciesenemy.UNDEAD)))
        self.assertEqual(ms.with_focus(123456, False), 123456)  # (the game's own number, a copy of the experience)
        self.assertFalse(ms.focused(ms.FOCUS_BIT | 5))


class MindTests(unittest.TestCase):
    """Whole rests and fights, the party's psionicist first; scores: INT 12, WIS 14."""

    def setUp(self):
        old, p.place = p.place, lambda guest, tsr_hdr: AT
        self.addCleanup(setattr, p, "place", old)
        self.addCleanup(setattr, p, "ON", p.ON)

    def party(self, level=9, kit=(), psp=30, most=50, scores=(18, 16, 15, 12, 14, 12)):
        gd = four("Yath", 1, [PSIONICIST], level=level, kit=kit, scores=scores)
        gd.put(0, vulture.SHEET_MAX_PSP, struct.pack("<h", most))
        gd.guest.write(0x30000 + game.CREATURE_PSP, struct.pack("<h", psp))
        creature = gd.creature
        gd.creature = lambda i: creature(i)[:2] + (gd.guest.read(0x30000 + 2, 2) if i == 0 else b"\0\0") + creature(i)[4:]
        return gd

    @staticmethod
    def psp(gd):
        return struct.unpack("<h", gd.guest.read(0x30000 + game.CREATURE_PSP, 2))[0]

    @staticmethod
    def focus(gd):
        return tuple(gd.guest.read(AT + p.PR_FOCUS, 3))

    def rest(self, gd, helped, full=True):
        """What the games' rest does with the PSP: the most the sheet says."""
        for member in range(3):
            helped.mind.rest(member)
        if full:
            most, = struct.unpack_from("<h", gd.sheet(0), vulture.SHEET_MAX_PSP)
            gd.guest.write(0x30000 + game.CREATURE_PSP, struct.pack("<h", most))
        return helped.go(gd, 0.05) + helped.go(gd)

    def test_a_rest_told_in_two_passes(self):
        """Its members' healing read bit by bit: one roll of each, and those not told yet rolled once they are."""
        for wait in (0.01, 0.5):
            gd, rolls = self.party(psp=50), [1]
            helped = Helped(lambda a, b: rolls[0])
            helped.go(gd)
            helped.mind.rest(0)
            said = helped.go(gd, wait) + helped.go(gd, wait)
            helped.mind.rest(1)
            said += helped.go(gd, wait) + helped.go(gd, 1.0) + helped.go(gd, 1.0)
            self.assertEqual((len(said), self.psp(gd), self.focus(gd)), (2, 60, (1, 1, 1) if wait < ms.REST_QUIET else (0, 0, 0)), wait)

    def test_two_rests_before_a_look(self):
        """The later one's PSP and rolls are the ones that stand."""
        gd, rolls = self.party(psp=50), [1]
        helped = Helped(lambda a, b: rolls[0])
        helped.go(gd)
        self.assertEqual(len(self.rest(gd, helped)), 2)
        rolls[0] = 20
        for member in (0, 1, 0, 1):
            helped.mind.rest(member)
        gd.guest.write(0x30000 + game.CREATURE_PSP, struct.pack("<h", 50))
        self.assertEqual(len(helped.go(gd, 0.05) + helped.go(gd)), 2)
        self.assertEqual((self.psp(gd), self.focus(gd)), (50, (0, 0, 0)))

    def test_one_who_did_not_rest(self):
        """The stunned: no rolls, and the last rest's focus is over."""
        gd, helped = self.party(), Helped(lambda a, b: 10)
        helped.go(gd)
        self.rest(gd, helped)
        gd.guest.write(0x30000 + game.CREATURE_PSP, struct.pack("<h", 30))
        helped.mind.rest(1)
        self.assertEqual((helped.go(gd, 0.05) + helped.go(gd), self.psp(gd), self.focus(gd)), ([], 30, (0, 0, 0)))

    def test_no_save_before_the_rolls(self):
        """A game saved between a rest and its rolls would lose them: F5 and the autosave wait."""
        gd, helped = self.party(), Helped(lambda a, b: 10)
        helped.go(gd)
        asked = []
        log = SimpleNamespace(proficient=helped, _trip=None, _quick_dir="", _quick_look=(0, 0), game=gd, tsr_hdr=0,
                              quicksave=SimpleNamespace(tick=lambda *a: asked.append(1) or [], log_going=False, label=None))
        helped.mind.rest(0)
        self.assertEqual((dicelog.DiceLog._quick_pass(log, False, 1.0), asked), ([], []))
        helped.go(gd, 0.05)
        helped.go(gd)
        self.assertFalse(helped.mind.pending)
        dicelog.DiceLog._quick_pass(log, False, 2.0)
        self.assertEqual(asked, [1])

    def test_a_rest(self):
        gd, helped = self.party(), Helped(lambda a, b: 10)
        self.assertEqual((helped.go(gd), self.focus(gd)), ([], (0, 0, 0)))
        self.assertEqual(self.rest(gd, helped), [
            "Yath uses Meditative Focus: d20 = 10, needs 15 or less (WIS 14 + 1) -> power scores 1 better until the next rest",
            "Yath uses Harness Subconscious: d20 = 10, needs 13 or less (WIS 14 - 1) -> wakes with 60 PSP, 10 more than a rest gives"])
        self.assertEqual((self.psp(gd), self.focus(gd)), (60, (1, 1, 1)))
        self.assertEqual(struct.unpack_from("<h", gd.sheet(0), vulture.SHEET_MAX_PSP)[0], 50)  # (never the most)
        self.assertEqual(helped.go(gd), [])
        self.assertEqual(self.rest(gd, helped)[1].rsplit("-> ")[1], "wakes with 60 PSP, 10 more than a rest gives")  # (it doesn't add up)

    def test_a_rest_that_fails(self):
        gd, rolls = self.party(), [10]
        helped = Helped(lambda a, b: rolls[0])
        helped.go(gd)
        self.rest(gd, helped)
        rolls[0] = 20
        said = self.rest(gd, helped)
        self.assertEqual([line.rsplit(" -> ")[1] for line in said], ["fails", "fails"])
        self.assertEqual((self.psp(gd), self.focus(gd)), (50, (0, 0, 0)))

    def test_the_focus_after_a_load(self):
        gd, helped = self.party(), Helped(lambda a, b: 10)
        helped.go(gd)
        self.rest(gd, helped)
        gd.guest.write(AT, bytes(p.TABLE))
        another = Helped(lambda a, b: 20)  # (the game quit, and its save loaded by a new Loader)
        self.assertEqual(another.go(gd), [])
        self.assertEqual((self.focus(gd), self.psp(gd)), ((1, 1, 1), 60))

    def test_the_rolls_wait_for_the_rest(self):
        gd, helped = self.party(), Helped(lambda a, b: 10)
        helped.go(gd)
        helped.mind.rest(0)
        self.assertEqual(helped.go(gd, 0.01), [])  # (the game sets the PSP a few instructions after the healing)
        gd.guest.write(0x30000 + game.CREATURE_PSP, struct.pack("<h", 50))
        self.assertEqual(len(helped.go(gd, 0.1)), 2)
        helped.mind.rest(0)
        helped.update(gd, 0, "another load", 99.0)
        self.assertFalse(helped.mind.pending)  # (a game loaded in between)

    def test_no_psionicist_no_rolls(self):
        gd, helped = self.party(level=2), Helped(lambda a, b: 10)
        self.assertEqual((self.rest(gd, helped), self.psp(gd)), ([], 50))
        gd = four("Lara", 1, [FIGHTER], level=12)
        self.assertEqual(self.rest(gd, Helped(lambda a, b: 10), full=False), [])

    def test_the_switch_off(self):
        gd, helped = self.party(), Helped(lambda a, b: 10)
        helped.go(gd)
        self.rest(gd, helped)
        helped.on = False
        self.assertEqual((helped.go(gd), self.focus(gd), self.psp(gd)), ([], (0, 0, 0), 50))
        self.assertFalse(ms.focused(speciesenemy.value_of(gd, 0)))
        helped.on = True
        self.assertEqual((helped.go(gd), self.focus(gd), self.psp(gd)), ([], (0, 0, 0), 50))  # (nothing before the next rest)
        helped.on = False
        self.assertEqual((self.rest(gd, helped), self.psp(gd)), ([], 50))

    def test_a_save_loaded_with_the_switch_off(self):
        gd, helped = self.party(), Helped(lambda a, b: 10)
        helped.go(gd)
        self.rest(gd, helped)
        value = speciesenemy.value_of(gd, 0)
        gd.guest.write(AT, bytes(p.TABLE))
        another = Helped(lambda a, b: 10)
        another.on = False
        self.assertEqual((another.go(gd), self.psp(gd)), ([], 50))
        self.assertEqual(speciesenemy.value_of(gd, 0), value & ~ms.FOCUS_BIT)

    def test_rejuvenation_wants_one_awake(self):
        for status, rolls in ((0, 1), (1, 1), (2, 0), (3, 0), (4, 0), (5, 0)):
            gd, helped = self.party(psp=10), Helped(lambda a, b: 10)
            gd.statuses = {0: status}
            self.assertEqual(len(helped.mind.after_fight(gd, lambda ranges: None)), rolls, status)

    def test_rejuvenation_after_every_fight(self):
        """One begun with no look between or soon after, as an arena's next wave, too."""
        for gap in (None, 0.5, 3.0):
            gd, helped = self.party(psp=10), Helped(lambda a, b: 10)
            helped.go(gd)
            helped.begin(gd)
            if gap is not None:
                gd.fight = False
                helped.go(gd, 0.1)
                helped.go(gd, gap)
            helped.begin(gd)
            gd.fight = False
            helped.go(gd)
            helped.go(gd, 3.0)
            self.assertEqual(self.psp(gd), 46, gap)

    def test_power_manipulation_rolled_ahead(self):
        gd, rolls = self.party(level=15, scores=(18, 16, 15, 18, 14, 12)), [10]
        helped = Helped(lambda a, b: rolls[0])
        helped.go(gd)
        self.assertEqual(gd.guest.read(AT + p.PR_MANIP, 1)[0], 5)
        rolls[0] = 17
        gd.guest.write(AT + p.PR_MANIP, b"\0")  # (the helper takes it)
        self.assertEqual(helped.go(gd), ["Yath uses Power Manipulation: d20 = 10, needs 14 or less (INT 18 - 4) -> "
                                         "5 more damage dice for 5 more PSP"])
        self.assertEqual(gd.guest.read(AT + p.PR_MANIP, 1)[0], ms.FAILED)
        gd.guest.write(AT + p.PR_MANIP, b"\0")
        self.assertEqual(helped.go(gd), ["Yath uses Power Manipulation: d20 = 17, needs 14 or less (INT 18 - 4) -> fails"])
        self.assertEqual(helped.go(gd), [])
        gd.kits = [kits.MIND_WARRIOR]
        helped.go(gd)
        self.assertEqual(gd.guest.read(AT + p.PR_MANIP, 1)[0], 0)


@unittest.skipUnless(Uc, "needs unicorn")
class HelperTests(unittest.TestCase):
    #        the first power's spell, Detonate's blast, the creatures' pointer, a creature's size
    GAMES = {"dsclog.asm": (138, 195, 0x1665, 0x3A), "dsclog2.asm": (0xEB, 311, 0x19C9, 0x31)}

    def setUp(self):
        self.helpers = [(Attack(asm), *self.GAMES[asm]) for asm in Attack.SLOTS]

    def give(self, a, member, *row):
        a.cpu.mem_write(a.label("prof_next") + member * p.ROW + p.PR_FOCUS, bytes(row))

    def test_the_focus_in_a_power_check(self):
        for a, *_ in self.helpers:
            self.give(a, 1, 2, 1, 3, 0)
            for user, power, want in ((1, 5, 2), (1, 6, 1), (1, 19, 1), (1, 20, 3), (1, 33, 3), (0, 5, 0), (9, 5, 0)):
                a.frame(0x0A, 0)
                a.cpu.mem_write(a.label("prof_dice"), b"\7")
                after, before = a.call("prof_focus_t", si=user, di=power)
                self.assertEqual((after, a.frame(0x0A)), (before, want), (user, power))
                self.assertEqual(a.cpu.mem_read(a.label("prof_dice"), 1), b"\0")
            after, before = a.call("prof_shield_t", si=1, dx=9)
            self.assertEqual((after["dx"], after["ax"]), (12, before["ax"]))

    def test_power_manipulation(self):
        for a, first, blast, creatures, size in self.helpers:
            a.cpu.mem_write(a.DS * 16 + creatures, struct.pack("<HH", 0x40, 0x9000))
            for member, power, ready, psp, cost, dice in (
                    (1, BALLISTIC, 3, 10, 5, 3), (1, BALLISTIC, 3, 9, 5, None), (1, BALLISTIC, ms.FAILED, 10, 5, 0),
                    (1, CRUSH, 3, 50, 7, 3), (1, LIFE_DRAINING, 4, 50, 7, 4), (1, DETONATE, 4, 50, 7, 4), (1, 1, 3, 50, 7, None),
                    (1, 16, 3, 50, 7, None), (1, 19, 3, 50, 7, None), (1, 32, 3, 50, 7, None), (6, BALLISTIC, 3, 50, 7, None),
                    (1, BALLISTIC, 0, 50, 7, 0)):
                case = (a.wake, member, power, ready, psp)
                for i in (1, 6):
                    self.give(a, i, 0, 0, 0, ready)
                a.cpu.mem_write(0x90000 + 0x40 + member * size + 2, struct.pack("<H", psp))
                a.frame(-0x0C, cost)
                a.cpu.mem_write(a.label("prof_dice"), b"\0")
                after, before = a.call("prof_manip_t", si=member, di=power)
                self.assertEqual(after, before, case)
                left = a.cpu.mem_read(a.label("prof_next") + member * p.ROW + p.PR_MANIP, 1)[0]
                self.assertEqual(left, ready if dice is None else 0, case)
                self.assertEqual(a.frame(-0x0C), cost + (ms.MANIP_COST if dice else 0), case)
                spell = blast if power == DETONATE else first + power
                self.assertEqual(a.call("prof_more_t", ax=first + 1)[0]["ax"], 0, case)
                self.assertEqual(a.call("prof_more_t", ax=spell)[0]["ax"], dice or 0, case)
                again = a.call("prof_more_t", ax=spell)[0]["ax"]
                self.assertEqual(again, (dice or 0) if power == DETONATE else 0, case)

    def test_two_casters(self):
        """One's row only: the second's power has the second's dice, and the next check forgets the first's."""
        for a, first, _, creatures, size in self.helpers:
            a.cpu.mem_write(a.DS * 16 + creatures, struct.pack("<HH", 0x40, 0x9000))
            a.cpu.mem_write(0x90040, bytes((50, 0) * (2 * size)))
            self.give(a, 0, 0, 0, 0, 3)
            self.give(a, 1, 0, 0, 0, 5)
            for member, dice in ((0, 3), (1, 5), (0, 0)):
                a.frame(0x0A, 0)
                a.frame(-0x0C, 5)
                a.call("prof_focus_t", si=member, di=BALLISTIC)
                a.call("prof_manip_t", si=member, di=BALLISTIC)
                self.assertEqual(a.frame(-0x0C), 5 + (ms.MANIP_COST if dice else 0))
                if member == 0:  # (the second's: never rolled for damage)
                    self.assertEqual(a.call("prof_more_t", ax=first + BALLISTIC)[0]["ax"], dice)

    def test_the_damages_are_the_loaders(self):
        for a, first, *_ in self.helpers:
            taken = set()
            for power in range(34):
                self.give(a, 0, 0, 0, 0, 1)
                a.cpu.mem_write(0x90000, bytes([255, 0x7F]) * 0x40)
                a.cpu.mem_write(a.DS * 16 + self.GAMES["dsclog2.asm" if a.wake else "dsclog.asm"][2], struct.pack("<HH", 0, 0x9000))
                a.frame(-0x0C, 1)
                a.call("prof_manip_t", si=0, di=power)
                if not a.cpu.mem_read(a.label("prof_next") + p.PR_MANIP, 1)[0]:
                    taken.add(power)
            self.assertEqual(taken, ms.DAMAGES)

    def test_the_psp_by_the_hour(self):
        """psp_over_most: N PSP more, no more than the most, but what is over the most already is left."""
        for wake in (False, True):
            patch = next(x for x in ms.patches(wake) if x.name == "psp_over_most")
            self.assertEqual(len(patch.original), len(patch.replacement))
            sheets, size = (0x19C5, 0x48) if wake else (0x1661, 0x47)
            for old, more, want in ((10, 5, 15), (48, 5, 50), (50, 5, 50), (60, 5, 60), (51, 96, 51)):
                cpu = Uc(UC_ARCH_X86, UC_MODE_16)
                cpu.mem_map(0, 0x100000)
                cpu.mem_write(0x10000, patch.replacement)
                cpu.mem_write(0x60000 + sheets, struct.pack("<HH", 0x10, 0x8000))
                cpu.mem_write(0x80010 + 2 * size + vulture.SHEET_MAX_PSP, struct.pack("<H", 50))
                for name, value in dict(CS=0x1000, DS=0x6000, ES=0x9000, BX=0x74, AX=more, DX=old, CX=2, SS=0x7000, SP=0x800).items():
                    cpu.reg_write(getattr(reg, "UC_X86_REG_" + name), value)
                cpu.emu_start(0x10000, 0x10000 + len(patch.replacement), count=100)
                self.assertEqual(struct.unpack("<H", cpu.mem_read(0x90074 + 2, 2))[0], want, (wake, old, more))
                self.assertEqual([cpu.reg_read(getattr(reg, "UC_X86_REG_" + r)) for r in ("SP", "CX", "ES", "BX")], [0x800, 2, 0x9000, 0x74])

    def test_the_dead_regain_nothing(self):
        """regen_dead, in the games' files with every patch on: CON 20's hit points go to the living, up to the most; a dead
        companion stays at 0, and one with 8 from an older save goes back to it (issue 2049). In Wake a dying one isn't made
        whole (regen_signed)."""
        from dsloader import gamepatch, ravager
        for wake, patches, at, end, size, creatures, status, gone, sheet, sheets in (
                (False, gamepatch.PATCHES, 0x228CA, 0x22919, 0x3A, 0x1665, 0x1C, 5, 0x47, 0x1661),
                (True, ravager.PATCHES, 0x265A4, 0x265F3, 0x31, 0x19C9, 0x14, 7, 0x48, 0x19C5)):
            mine = [x for x in patches if at <= x.offset < end]
            dead = next(x for x in mine if x.name == "regen_dead")
            self.assertEqual(len(dead.original), len(dead.replacement))
            code = bytearray(end - at)
            # (the rest of the routine as the games have it: AX against the most, and the most put in)
            code[33:] = bytes.fromhex("8bd16bd242c41ec51903da263b4708761d8bc16bc0428b1ec51903d8268b47088bd16bd231c41ec91903da268907" if wake else
                                      "8bd16bd247c41e611603da263b47087e1d8bc16bc0478b1e611603d8268b47088bd16bd23ac41e651603da268907")
            for x in mine:
                if x.name != "regen_dead":
                    self.assertEqual(code[x.offset - at:x.offset - at + len(x.original)], x.original, x.name)
                code[x.offset - at:x.offset - at + len(x.replacement)] = x.replacement
            for state, hp, more, want in ((1, 10, 8, 18), (1, 48, 8, 50), (1, 50, 0, 50), (gone, 0, 8, 0), (gone, 8, 8, 0), (gone, 8, 0, 0),
                                          (gone, -3, 8, -3), (4, -3, 0, -3), (4, -3, 1, -2)):
                cpu = Uc(UC_ARCH_X86, UC_MODE_16)
                cpu.mem_map(0, 0x100000)
                cpu.mem_write(0x10000, bytes(code))
                cpu.mem_write(0x60000 + sheets, struct.pack("<HH", 0x10, 0x8000))
                cpu.mem_write(0x60000 + creatures, struct.pack("<HH", 0, 0x9000))
                cpu.mem_write(0x80010 + 2 * sheet + 8, struct.pack("<H", 50))
                cpu.mem_write(0x90000 + 2 * size, struct.pack("<h", hp))
                cpu.mem_write(0x90000 + 2 * size + status, bytes((state,)))
                for name, value in dict(CS=0x1000, DS=0x6000, ES=0x9000, BX=2 * size, AX=more, CX=2, SS=0x7000, SP=0x800).items():
                    cpu.reg_write(getattr(reg, "UC_X86_REG_" + name), value)
                cpu.emu_start(0x10000, 0x10000 + len(code), count=100)
                self.assertEqual(cpu.reg_read(reg.UC_X86_REG_IP), len(code))
                self.assertEqual(struct.unpack("<h", cpu.mem_read(0x90000 + 2 * size, 2))[0], want, (wake, state, hp, more))

    def test_the_numbers(self):
        inc = (Path(DOS) / "shared_routines.inc").read_text(encoding="latin-1")
        for name, value in (("PR_FOCUS", p.PR_FOCUS), ("PR_MANIP", p.PR_MANIP), ("MANIP_COST", ms.MANIP_COST),
                            ("PSI_PM_FIRST", kits.PK_LAST + 1), ("PSI_TP_FIRST", kits.TP_FIRST)):
            self.assertRegex(inc, rf"(?m)^{name}\s+equ\s+{value}\b")


if __name__ == "__main__":
    unittest.main()
