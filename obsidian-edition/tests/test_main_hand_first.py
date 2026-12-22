"""The weapon picker written again so the main hand swings first (gamepatch.main_hand_first, both games;
Daaki's ask, 2026-12-06: Ar'Anda's backstab went to the Obsidian Dagger in her left hand, got before
Shadowseeker in her right). Run in the emulator with each game's records: the game's own picker
(gamepatch.PICKER_SL, ravager.PICKER_WOTR) takes the weapons in the item list's order, the new one the
right hand's first, with the same count and the same weapons for each distance."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn.x86_const import UC_X86_REG_CS, UC_X86_REG_DS, UC_X86_REG_ES, UC_X86_REG_SS, UC_X86_REG_SP, \
        UC_X86_REG_AX
except ImportError:  # (the suite's other emulator tests skip so too)
    Uc = None

CODE, DATA, LIST, ITEMS, TYPES = 0x1000, 0x2000, 0x3000, 0x4000, 0x5000  # (segments)
AT, HALT, COUNT = 0x0100, 0x0F00, 0x0E00  # (the picker's offset, the way back, the count's word in DS)
RIGHT, LEFT, MISSILE, PACK = 3, 10, 2, 14  # (the item's hand: game.WEAPON_HANDS, the missile slot, a pack cell)
# the in-hand answer's stand-in, in place of 58FBFh's walk up to the entry's holder: the entry's own +6
# ("push bp / mov bp,sp / les bx,[bp+6] / mov ax,[bp+0Ah] / imul ax,ax,0Ah / add bx,ax / mov ax,es:[bx+6] /
# pop bp / retf")
IN_HAND = bytes.fromhex("558bec c45e06 8b460a 6bc00a 03d8 268b4706 5d cb")


class Game:
    """One game's records as its picker reads them (main_hand_first's arguments)."""

    def __init__(self, name, real_at, item_size, items, slot, type_size, types, range_at, in_hand, hand_test,
                 original, unsigned_range=False):
        self.name, self.item_size, self.items, self.slot = name, item_size, items, slot
        self.type_size, self.types, self.range_at, self.hand_test = type_size, types, range_at, hand_test
        self.original = original
        # the stand-in where each copy's "call" lands: at AT the routine's own distance from the game's
        self.stub = (AT + in_hand - real_at) & 0xFFFF
        self.new = gamepatch.main_hand_first(AT, item_size, items, slot, type_size, types, range_at,
                                             self.stub, hand_test, len(original), unsigned_range)


SL = Game("Shattered Lands", gamepatch.MAIN_HAND_FIRST_SL, gamepatch.ITEM_RECORD, 0x165D, 0x11, 0x14, 0x1669,
          0x0A, 0x58FBF, 0x4E, gamepatch.PICKER_SL)
WOTR = Game("Wake of the Ravager", 0x5D73B, 0x17, 0x19C1, 0x13, 0x0F, 0x19CD, 6, 0x5D6F0, 0x11,
            ravager.PICKER_WOTR, unsigned_range=True)


@unittest.skipIf(Uc is None, "needs unicorn")
class PickerTests(unittest.TestCase):
    def machine(self, game, code, gear):
        """The emulator with CODE (a picker) and GEAR: (slot, range, in hand) a weapon, after the list's
        first entry (its holder)."""
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(CODE * 16 + AT, code)
        mu.mem_write(CODE * 16 + game.stub, IN_HAND)
        mu.mem_write(DATA * 16 + game.items, struct.pack("<HH", 0, ITEMS))
        mu.mem_write(DATA * 16 + game.types, struct.pack("<HH", 0, TYPES))
        entries = bytearray(10 * (len(gear) + 1))
        entries[1] = len(gear) + 1  # (the list's count, in its first entry)
        for n, (slot, reach, held) in enumerate(gear, 1):
            struct.pack_into("<HHH", entries, 10 * n + 2, 1, n, game.hand_test if held else 0)
            item = bytearray(game.item_size)
            struct.pack_into("<H", item, 0x0A, n)  # (its type: one a weapon)
            item[game.slot] = slot
            mu.mem_write(ITEMS * 16 + n * game.item_size, bytes(item))
            mu.mem_write(TYPES * 16 + n * game.type_size + game.range_at, bytes((reach,)))
        mu.mem_write(LIST * 16, bytes(entries))
        return mu

    def pick(self, mu, last, distance):
        """The picker's answer after LAST at DISTANCE, and its count."""
        sp = 0xF00
        mu.mem_write(DATA * 16 + sp, struct.pack("<HHHHHHH", HALT, CODE, last & 0xFFFF, 0, LIST, distance, COUNT))
        mu.mem_write(DATA * 16 + COUNT, b"\xAA\xAA")
        for reg, value in ((UC_X86_REG_CS, CODE), (UC_X86_REG_DS, DATA), (UC_X86_REG_ES, 0),
                           (UC_X86_REG_SS, DATA), (UC_X86_REG_SP, sp)):
            mu.reg_write(reg, value)
        mu.emu_start(CODE * 16 + AT, CODE * 16 + HALT, count=20000)
        answer = struct.unpack("<h", struct.pack("<H", mu.reg_read(UC_X86_REG_AX)))[0]
        return answer, struct.unpack("<H", mu.mem_read(DATA * 16 + COUNT, 2))[0]

    def order(self, mu, distance):
        """The weapons the attack set-up (58019h) is given in turn: from -2 until -1, and the counts."""
        out, counts, last = [], set(), -2
        while True:
            last, count = self.pick(mu, last, distance)
            counts.add(count)
            if last < 0:
                return out, counts
            out.append(last)
            self.assertLess(len(out), 10)

    def test_main_hand_first(self):
        """Ar'Anda's: the dagger in the left hand got first, the sword in the right: the game's picker
        gave the dagger first, the new one gives the sword, the same two and the same count."""
        gear = [(LEFT, 1, True), (RIGHT, 1, True)]
        for game in (SL, WOTR):
            with self.subTest(game.name):
                self.assertEqual(self.order(self.machine(game, game.original, gear), 1), ([1, 2], {2}))
                self.assertEqual(self.order(self.machine(game, game.new, gear), 1), ([2, 1], {2}))

    def test_as_the_game_otherwise(self):
        """The rest as the game had it: only items in hand; range 1 hand to hand, above 1 farther off (a
        bow, a thrown weapon in hand at both); none at range 0; after the right hand the list's order; -1
        given after -1 with a count of 0."""
        gear = [(PACK, 1, False), (MISSILE, 5, True), (LEFT, 1, True), (MISSILE, 0, True), (RIGHT, 1, True),
                (LEFT, 3, True)]
        for game in (SL, WOTR):
            for code in (game.original, game.new):
                with self.subTest(game.name, new=code == game.new):
                    mu = self.machine(game, code, gear)
                    first = [5] if code == game.new else []
                    self.assertEqual(self.order(mu, 1), (first + [3] + [5] * (not first), {2}))
                    self.assertEqual(self.order(mu, 0), (first + [3] + [5] * (not first), {2}))
                    self.assertEqual(self.order(mu, 4), ([2, 6], {2}))
                    self.assertEqual(self.pick(mu, -1, 1), (-1, 0))

    def test_no_right_hand(self):
        """No weapon in the right hand: the list's order, as the game's."""
        gear = [(MISSILE, 5, True), (LEFT, 1, True)]
        for game in (SL, WOTR):
            with self.subTest(game.name):
                for code in (game.original, game.new):
                    self.assertEqual(self.order(self.machine(game, code, gear), 1), ([2], {1}))
                    self.assertEqual(self.order(self.machine(game, code, gear), 3), ([1], {1}))

    def test_fits(self):
        """Each picker in the game's own bytes, NOPs after it, nothing past them."""
        for game in (SL, WOTR):
            self.assertEqual(len(game.new), len(game.original))
            self.assertLessEqual(len(game.new.rstrip(b"\x90")), len(game.original))


if __name__ == "__main__":
    unittest.main()
