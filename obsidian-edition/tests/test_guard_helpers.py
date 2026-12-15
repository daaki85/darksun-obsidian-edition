"""The walk's free blow and the Guard strike (AOO_TEST) in the two assembled helpers, run in a CPU emulator
(needs unicorn and nasm): the handler entered as the walk routine's INT enters it, with the walk's frame
(the striker's creature [BP-0Ch], the mover's [BP-0Eh], the walk's far pointer) and the game's tables.
"""
import shutil
import struct
import unittest

try:
    from unicorn import UC_HOOK_CODE
except ImportError:  # (the emulator is optional: these cases skip without it)
    UC_HOOK_CODE = None

from test_unseen_helpers import IMAGE, RECORDS, SHEETS, STACK, Game, Uc

STRIKER, MOVER = (9, 4), (3, 2)     # (each a combatant and its creature)
GUARD = 0x80
SL_ATTACK, SL_NEXT = 0x1AD4B - 0x1AD07, 0x1ADE0 - 0x1AD07  # (DSCLOG's AOO_ATTACK and AOO_NEXT, from the INT's IP)
WALK = 0x7800


class Walk(Game):
    def __init__(self, sequel):
        super().__init__(sequel)
        if sequel:
            self.react, self.squares, self.thing, self.status, self.walk_at = 0x3E710 + 0xB1A, 0x67C5, 0x25, 0x14, 0x1C
            self.effects, self.count, self.held, self.afraid, self.classes = 0x3E710 + 0x24D, 0x2100, 69, 35, 0x1B
        else:
            self.react, self.squares, self.thing, self.status, self.walk_at = 0x39310 + 0x231, 0x669D, 32, 0x1C, 0x1E
            self.effects, self.count, self.held, self.afraid, self.classes = 0x3BF60 + 0x106, 0x1E24, 34, 17, 0x21
            self.landed = None
            self.cpu.hook_add(UC_HOOK_CODE, self.land, begin=0x50000, end=0x5FFFF)
        self.cpu.mem_write(IMAGE + self.sym["mn_rec"], b"\xc3")  # (omit only publication to the dice log)
        for (fighter, creature), side in ((STRIKER, 7), (MOVER, 0)):
            self.cpu.mem_write(self.things + 3 * fighter, struct.pack("<BH", 2, creature))
            record = RECORDS * 16 + creature * self.record
            self.word(record, 10, 0, creature + 2)  # (alive; its sheet)
            self.cpu.mem_write(record + self.status, bytes((1, side)))
        self.cpu.mem_write(SHEETS * 16 + (STRIKER[1] + 2) * self.sheet + self.classes, b"\x01")  # (a character)
        self.place(STRIKER[0], 10, 10)
        self.blows(GUARD | 1)

    def land(self, cpu, address, size, data):
        self.landed = address - 0x51234
        cpu.emu_stop()

    def place(self, fighter, x, y):
        self.word(self.ds * 16 + self.squares + fighter * self.thing, x * 16 + 8, y * 16 + 8)

    def blows(self, value=None):
        if value is not None:
            self.cpu.mem_write(self.react + STRIKER[1], bytes([value]))
        return self.cpu.mem_read(self.react + STRIKER[1], 1)[0]

    def side(self, fighter_creature, side):
        self.cpu.mem_write(RECORDS * 16 + fighter_creature * self.record + self.status + 1, bytes([side]))

    def effect(self, number):
        self.word(self.ds * 16 + self.count, 1 if number else 0)
        self.cpu.mem_write(self.effects, struct.pack("<H4xB3x", STRIKER[0], number or 0))

    def step(self, x, y, way=0xFF):
        """AOO_TEST for the mover now at X, Y after a step WAY (0 north to 7 north-west; 0FFh none yet):
        True for the blow. The registers, the segments and the stack are checked kept."""
        self.place(MOVER[0], x, y)
        stack = STACK * 16
        self.word(stack + 0x800 - 0x0C, STRIKER[1])
        self.word(stack + 0x800 - 0x0E, MOVER[1])
        self.word(stack + 0x800 - self.walk_at, 0x20, WALK)
        self.cpu.mem_write(WALK * 16 + 0x20 + 0x11, bytes([way]))
        self.word(stack + 0x700, 0x1234, 0x5000, 0x0202)
        entry = dict(eax=0x12343931, ebx=0x11111111, ecx=0x22222222, edx=0x33333333, si=MOVER[0], di=STRIKER[0],
                     bp=0x800, sp=0x700, ds=self.ds, es=0x7100, ss=STACK, gs=0x7200,
                     cs=self.cs + (self.sym["TAIL_PARAS"] if self.sequel else 0))
        self.set(**entry)
        self.landed = None
        self.cpu.emu_start(IMAGE + self.sym["aoo_test"], 0x51234 if self.sequel else 0x5FFFF, count=100000)
        entry.update(sp=0x706, cs=0x5000)
        state = {name: self.get(name) for name in entry}
        assert state == entry, (state, entry)
        flags = self.get("eflags")
        assert flags & 0x200, "interrupts left off"
        if self.sequel:  # (the game's JNG after the INT: to the blow)
            assert self.get("ip") == 0x1234
            return bool(flags & 0x40) or bool(flags & 0x80) != bool(flags & 0x800)
        assert self.landed in (SL_ATTACK, SL_NEXT), self.landed
        return self.landed == SL_ATTACK

    def one_swing(self):
        return self.cpu.mem_read(IMAGE + self.sym["aoo_one"], 1)[0]


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class GuardTests(unittest.TestCase):
    def check_guard(self, sequel):
        # Beside a foe on Guard after a step: its one guarded strike, the whole set (a character's too), the
        # Guard and the blow spent; so a second step beside it draws none.
        game = Walk(sequel)
        self.assertTrue(game.step(11, 10, 2))
        self.assertEqual((game.blows(), game.one_swing()), (0, 0))
        self.assertFalse(game.step(11, 11, 4))
        # Beside it and not on Guard: none, its blows kept for a step away.
        game = Walk(sequel)
        game.blows(3)
        self.assertFalse(game.step(11, 10, 2))
        self.assertFalse(game.step(9, 9, 7))
        self.assertEqual(game.blows(), 3)
        # On Guard with no blow left (the top bit alone), and on the mover's own side: none, the Guard kept.
        game = Walk(sequel)
        game.blows(GUARD)
        self.assertFalse(game.step(11, 10, 2))
        self.assertEqual(game.blows(), GUARD)
        game = Walk(sequel)
        game.side(STRIKER[1], 0)
        self.assertFalse(game.step(11, 10, 2))
        self.assertEqual(game.blows(), GUARD | 1)

    def check_walk(self, sequel):
        # A step out of reach (the last square beside the striker, this one not): a blow, a character's one swing,
        # and the Guard kept (the blow is the walk's).
        game = Walk(sequel)
        game.blows(GUARD | 2)
        self.assertTrue(game.step(12, 10, 2))
        self.assertEqual((game.blows(), game.one_swing()), (GUARD | 1, 1))
        self.assertFalse(game.step(12, 10, 2))      # (the same step again: it struck this mover since its own turn)
        self.assertEqual(game.blows(), GUARD | 1)   # (its second blow kept for another)
        # Each way's last square: only the step that left the striker's side draws the blow.
        for way, (dx, dy) in enumerate(((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))):
            game = Walk(sequel)
            self.assertTrue(game.step(10 + 2 * dx, 10 + 2 * dy, way), way)
            self.assertEqual(game.blows(), GUARD)
            game = Walk(sequel)
            self.assertFalse(game.step(10 + 3 * dx, 10 + 3 * dy, way), way)
            self.assertEqual(game.blows(), GUARD | 1)
        # No step yet (the walk's way 0FFh, and any other past 7): none, wherever the mover stands out of reach.
        for way in (0xFF, 8, 9):
            game = Walk(sequel)
            self.assertFalse(game.step(12, 10, way), way)
            self.assertEqual(game.blows(), GUARD | 1)

    def check_helpless(self, sequel):
        # A Paralyzed or an Afraid striker strikes neither on Guard nor at a step away, and keeps its Guard.
        for number in ("held", "afraid"):
            for x, way in ((11, 2), (12, 2)):
                game = Walk(sequel)
                game.effect(getattr(game, number))
                self.assertFalse(game.step(x, 10, way), (number, x))
                self.assertEqual(game.blows(), GUARD | 1)
                game.effect(None)
                self.assertTrue(game.step(x, 10, way), (number, x))

    def test_shattered_lands_guard(self):
        self.check_guard(False)

    def test_ravager_guard(self):
        self.check_guard(True)

    def test_shattered_lands_walk(self):
        self.check_walk(False)

    def test_ravager_walk(self):
        self.check_walk(True)

    def test_shattered_lands_helpless(self):
        self.check_helpless(False)

    def test_ravager_helpless(self):
        self.check_helpless(True)


if __name__ == "__main__":
    unittest.main()
