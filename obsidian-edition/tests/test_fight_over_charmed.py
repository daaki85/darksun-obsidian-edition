"""A fight whose only foe left is one of the party, charmed, is over (gamepatch's and ravager's fight_over_charmed).
The games' own test for whether a fight goes on runs in an emulated CPU (needs unicorn), with the routines it calls
done here in Python; the game's own bytes come from DSUN_SL and DSUN_WOTR, each game skipped without its folder."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import gamepatch, ravager  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

NAME = "fight_over_charmed"
CS, DS, CREATURES, OUT = 0x1000, 0x5000, 0x7000, 0xFFF0
FAR_EFFECT = 0x608 * 16 + 0x20  # Wake's "has it this effect" (0608:0020h)
SIDES = 0x5B278  # ... and its mask of the sides in conflict


class Game:
    def __init__(self, name, folder, patches, **at):
        self.name, self.folder = name, folder
        self.patch = {p.name: p for p in patches}[NAME]
        self.__dict__.update(at)

    def exe(self):
        path = os.path.join(os.environ.get(self.folder, ""), "DSUN.EXE")
        return bytearray(open(path, "rb").read()) if os.environ.get(self.folder) else None


# start: the test's routine; near: the list of creatures near and in sight; table, things, stride: what each thing is
# and its place on the map; creatures: the far pointer to their records, and in one its size, status and side
SL = Game("Shattered Lands", "DSUN_SL", gamepatch.PATCHES, start=0x594DF, near=0x56CC0, table=0x360 * 16 + 0xC36,
          things=0x6694, stride=0x20, place=9, creatures=0x1665, size=0x3A, status=0x1C, side=0x1D, party=1, foe=2)
WAKE = Game("Wake of the Ravager", "DSUN_WOTR", ravager.PATCHES, start=0x5DC24, near=0x5A920, table=0x388 * 16 + 0xC33,
            things=0x67BB, stride=0x25, place=10, creatures=0x19C9, size=0x31, status=0x14, side=0x15, party=0, foe=7)
OKAY, DEAD = 1, 5


class Patches(unittest.TestCase):
    def test_the_games_bytes(self):
        for game in (SL, WAKE):
            self.assertEqual(len(game.patch.original), len(game.patch.replacement), game.name)
            exe = game.exe()
            if exe is not None:
                at = game.patch.offset
                self.assertEqual(bytes(exe[at:at + len(game.patch.original)]), game.patch.original, game.name)


@unittest.skipIf(Uc is None, "needs unicorn")
class Emulated(unittest.TestCase):
    def goes_on(self, game, patched, fighters, blind=()):
        """What the test answers for FIGHTERS, {thing: (side, status, x square)}; a pair (a, b) in BLIND: a can't see b."""
        exe = game.exe()
        if exe is None:
            self.skipTest(game.folder + " names no game folder")
        if patched:
            exe[game.patch.offset:game.patch.offset + len(game.patch.original)] = game.patch.replacement
        base = game.start - 0x4000  # (the routines it calls lie before it)
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(CS * 16, bytes(exe[base:base + 0x4800]))
        mu.mem_write(DS * 16 + game.creatures, struct.pack("<HH", 0, CREATURES))
        for thing, (side, status, x) in fighters.items():
            mu.mem_write(game.table + thing * 3, struct.pack("<Bh", 2, thing))
            mu.mem_write(DS * 16 + game.things + thing * game.stride + game.place, struct.pack("<HH", x * 16, 160))
            mu.mem_write(CREATURES * 16 + thing * game.size + game.status, bytes([status, side]))
        sp = 0xF000
        mu.mem_write(DS * 16 + sp, struct.pack("<HH", OUT, CS))
        for reg, value in ((r.UC_X86_REG_CS, CS), (r.UC_X86_REG_DS, DS), (r.UC_X86_REG_SS, DS), (r.UC_X86_REG_SP, sp),
                           (r.UC_X86_REG_BP, 0x1234), (r.UC_X86_REG_SI, 0x5678), (r.UC_X86_REG_DI, 0x9ABC)):
            mu.reg_write(reg, value)

        def come_back(value):
            sp = mu.reg_read(r.UC_X86_REG_SP)
            ip, cs = struct.unpack("<HH", mu.mem_read(DS * 16 + sp, 4))
            mu.reg_write(r.UC_X86_REG_SP, sp + 4)
            for reg in (r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_DX, r.UC_X86_REG_ES):
                mu.reg_write(reg, 0xDEAD)  # (what a routine may leave)
            mu.reg_write(r.UC_X86_REG_AX, value)
            mu.reg_write(r.UC_X86_REG_CS, cs)
            mu.reg_write(r.UC_X86_REG_IP, ip)

        def hook(_mu, address, _size, _data):
            if address == CS * 16 + game.near - base:
                sp = mu.reg_read(r.UC_X86_REG_SP)
                x, y, sides, far, to, last = struct.unpack("<6H", mu.mem_read(DS * 16 + sp + 4, 12))
                self.assertEqual((y, far, last), (10, 24, 2 if patched else 1))  # (2: test_fight_in_cloud.py)
                me = next(t for t, f in fighters.items() if f[2] == x)
                if game is SL:
                    self.assertEqual(sides, 2)
                    self.assertEqual(fighters[me][0] & 1, 1)
                seen = []
                for thing, (side, status, at) in fighters.items():
                    named = side & sides if game is SL else sides >> side & 1
                    if named and status <= 2 and abs(at - x) <= far and (me, thing) not in blind:
                        seen.append((abs(at - x), thing))
                mu.mem_write(DS * 16 + to, b"".join(struct.pack("<HH", *s) for s in sorted(seen)))
                come_back(len(seen))
            elif game is WAKE and address == FAR_EFFECT:
                come_back(0)
            elif game is WAKE and address == CS * 16 + SIDES - base:
                up = {side for side, status, _x in fighters.values() if status <= 2}
                come_back(sum(1 << s for s in up) if 0 in up and up - {0} else 0)

        mu.hook_add(UC_HOOK_CODE, hook)
        mu.emu_start(CS * 16 + game.start - base, CS * 16 + OUT, count=200000)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_IP), OUT)
        self.assertEqual([mu.reg_read(x) for x in (r.UC_X86_REG_BP, r.UC_X86_REG_SI, r.UC_X86_REG_DI, r.UC_X86_REG_SP)],
                         [0x1234, 0x5678, 0x9ABC, sp + 4])
        return mu.reg_read(r.UC_X86_REG_AX) & 0xFF

    def party(self, game, *charmed):
        return {m: (game.foe if m in charmed else game.party, OKAY, 10 + m) for m in range(4)}

    def both(self, fighters_of, want, **more):
        """FIGHTERS_OF(game) with the game's own bytes and the patched ones: the same answer, WANT."""
        for game in (SL, WAKE):
            with self.subTest(game.name):
                own = self.goes_on(game, False, fighters_of(game), **more)
                self.assertEqual(bool(own), want)
                self.assertEqual(self.goes_on(game, True, fighters_of(game), **more), own)

    def test_a_charmed_member_alone_ends_the_fight(self):
        for game in (SL, WAKE):
            for who in ((0,), (3,), (1, 2), (0, 1, 2)):
                with self.subTest(game.name, charmed=who):
                    dead = {20: (game.foe, DEAD, 16)}
                    self.assertTrue(self.goes_on(game, False, {**self.party(game, *who), **dead}))  # the game's own
                    self.assertFalse(self.goes_on(game, True, {**self.party(game, *who), **dead}))

    def test_an_ally_does_not_go_on_against_the_member(self):
        for game in (SL, WAKE):  # (a creature called up, or a foe charmed over)
            with self.subTest(game.name):
                self.assertFalse(self.goes_on(game, True, {**self.party(game, 2), 9: (game.party, OKAY, 15)}))

    def test_a_foe_left_keeps_it_going(self):
        self.both(lambda game: {**self.party(game), 20: (game.foe, OKAY, 16)}, True)
        self.both(lambda game: {**self.party(game, 1), 20: (game.foe, OKAY, 16)}, True)
        self.both(lambda game: {**self.party(game, 0, 1, 3), 4: (game.foe, OKAY, 30), 47: (game.foe, DEAD, 9)}, True)

    def test_nobody_left_ends_it(self):
        self.both(self.party, False)
        self.both(lambda game: {**self.party(game), 20: (game.foe, DEAD, 16)}, False)
        self.both(lambda game: {**self.party(game), 20: (game.foe, OKAY, 60)}, False)  # (too far off)

    def test_the_fallen_do_not_keep_it_going(self):
        """Three members down beside a foe, the fourth far from everybody: the game's own test never ended it."""
        for game in (SL, WAKE):
            for status in (3, 4, DEAD):
                with self.subTest(game.name, status=status):
                    fallen = {m: (game.party, status, 10 + m) for m in range(3)}
                    foe = {20: (game.foe, OKAY, 14)}
                    far = {**fallen, 3: (game.party, OKAY, 90), **foe}
                    self.assertTrue(self.goes_on(game, False, far))
                    self.assertFalse(self.goes_on(game, True, far))
                    near = {**fallen, 3: (game.party, OKAY, 30), **foe}
                    self.assertTrue(self.goes_on(game, True, near))
                    held = {**fallen, 3: (game.party, 2, 30), **foe}  # (stunned or asleep, not down)
                    self.assertTrue(self.goes_on(game, True, held))

    def test_a_foe_that_sees_you_first_in_wake(self):
        """Wake asks both ways: a foe who sees a member the member can't see keeps the fight going, as before."""
        blind = [(m, 20) for m in range(4)]
        foe = {20: (WAKE.foe, OKAY, 16)}
        for charmed in ((), (2,)):
            for patched in (False, True):
                self.assertTrue(self.goes_on(WAKE, patched, {**self.party(WAKE, *charmed), **foe}, blind=blind))


if __name__ == "__main__":
    unittest.main()
