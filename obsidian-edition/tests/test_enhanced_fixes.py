"""Fixes from Shattered Lands Enhanced's list of the original's bugs, run in an emulated CPU where they are
code (needs unicorn, else skipped): the thri-kreen bite's race test (gamepatch's kreen_bite_race), and the
halfling's +1 with a sling or a staff sling and nothing else, in both games (the Loader's halfling_range and
halfling_sling; game.halfling_shot, the dice logs' and the THAC0 shown). With DSUN_SL and DSUN_WOTR naming the
games' folders the halfling's block is each game's own code, patched."""

import os
import struct
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dsloader import dicelog, game, gamepatch, ravager, ravlog, specialize  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    Uc = None

CODE = 0x1000      # CS 0: the patch at IP 1000h, so its jumps land at 1000h + (7A6DDh, 7A6E0h - 7A6BAh)
DATA = 0x20000     # DS
STACK = 0x30000    # SS, BP 100h
CREATURE = 0x8000  # the attacker's creature (the far pointer at [bp-0Eh]): its word +16h
SHEETS = 0x9000    # what DS:1661h points at: 47h-byte records, the race at +18h
SKIP, GO = 0x1000 + 0x7A6DD - 0x7A6BA, 0x1000 + 0x7A6E0 - 0x7A6BA


def run(monster_word: int, race: int):
    """The patched block for an attacker whose sheet is record 2: where it goes on, and [bp-4]'s byte."""
    code = {p.name: p for p in gamepatch.PATCHES}["kreen_bite_race"].replacement
    uc = Uc(UC_ARCH_X86, UC_MODE_16)
    uc.mem_map(0, 0x40000)
    uc.mem_write(CODE, code)
    uc.mem_write(DATA + 0x1661, struct.pack("<HH", 0, SHEETS >> 4))
    uc.mem_write(SHEETS + 2 * 0x47 + 0x18, bytes((race,)))
    uc.mem_write(CREATURE + 0x16, struct.pack("<H", monster_word))
    bp = 0x100
    uc.mem_write(STACK + bp - 0x0E, struct.pack("<HH", 0, CREATURE >> 4))
    uc.mem_write(STACK + bp - 0x08, struct.pack("<H", 2))
    uc.mem_write(STACK + bp - 0x04, struct.pack("<H", 0x5C5C))  # (a stale word)
    uc.reg_write(r.UC_X86_REG_DS, DATA >> 4)
    uc.reg_write(r.UC_X86_REG_SS, STACK >> 4)
    uc.reg_write(r.UC_X86_REG_SP, 0x80)
    uc.reg_write(r.UC_X86_REG_BP, bp)
    stops = []
    uc.hook_add(__import__("unicorn").UC_HOOK_CODE,
                lambda u, address, size, data: (stops.append(address), u.emu_stop()) if address in (SKIP, GO) else None)
    uc.emu_start(CODE, CODE + 0x100, timeout=1000000, count=100)
    return stops[0], uc.mem_read(STACK + bp - 4, 1)[0]


@unittest.skipIf(Uc is None, "unicorn not installed")
class KreenBiteTests(unittest.TestCase):
    def test_a_person_goes_on_only_as_a_thri_kreen(self):
        self.assertEqual(run(0, 8), (GO, 8))
        self.assertEqual(run(0, 3), (SKIP, 3))

    def test_a_monster_goes_on_with_its_race_read(self):
        self.assertEqual(run(1, 8), (GO, 8))
        self.assertEqual(run(15, 1), (GO, 1))  # (no longer the stale word: no bite by chance)

    def test_the_bite_test_reads_a_byte(self):
        """DSCLOG's, which leaves a druid's beast out (SHAPE_KREEN)."""
        self.assertEqual({p.name: p for p in gamepatch.PATCHES}["kreen_bite_test"].replacement, gamepatch._site(gamepatch.SHAPE_KREEN_SITE, 4))


# The halfling's block of the to-hit modifiers, by file offset: its range test ("start"), the Loader's
# halfling_sling (15h before halfling_sling_types in both games), the +1 itself ("inc si": "plus") and where
# the routine goes on ("out"); the game's folder's variable, and its item types' weapon kinds
HALFLING_BLOCKS = {
    "Shattered Lands": dict(patches=gamepatch.PATCHES, start=0x7C4DA, plus=0x7C539, out=0x7C53A, folder="DSUN_SL",
                            kinds=lambda: dict(specialize.KIND_OF_TYPE)),
    "Wake of the Ravager": dict(patches=ravager.PATCHES, start=0x85B28, plus=0x85B89, out=0x85B8A,
                                folder="DSUN_WOTR", kinds=ravager.rav_kinds),
}
TO_HIT_BP, SETUP_BP = 0x200, 0x300  # the to-hit routine's frame and its caller's (the attack set-up's)


def sling_types(kinds) -> set:
    """The item types of game.HALFLING_KINDS in KINDS (a game's kind by item type)."""
    return {t for t, k in kinds.items() if specialize.KINDS[k] in game.HALFLING_KINDS}


class HalflingBlock:
    """A game's halfling block in an emulated CPU: the Loader's patches where they go, around them the game's
    own code (EXE: the game's program) or nothing that may run (hlt), but the +1's "inc si"."""

    def __init__(self, block, exe: bytes = b""):
        self.start, self.plus, self.out = block["start"], block["plus"], block["out"]
        by = {p.name: p for p in block["patches"]}
        self.patches = [by[name] for name in ("halfling_range", "halfling_sling", "halfling_sling_types")]
        image = bytearray(exe[self.start:self.out]) if exe else bytearray(b"\xF4" * (self.out - self.start))
        image[self.plus - self.start] = 0x46  # inc si
        for p in self.patches:
            at = p.offset - self.start
            if exe:
                assert image[at:at + len(p.original)] == p.original, p.name
            image[at:at + len(p.replacement)] = p.replacement
        self.real = bool(exe)
        self.uc = Uc(UC_ARCH_X86, UC_MODE_16)
        self.uc.mem_map(0, 0x40000)
        self.uc.mem_write(CODE, bytes(image))
        self.ran = []
        self.uc.hook_add(__import__("unicorn").UC_HOOK_CODE, self._step)

    def _step(self, uc, address, size, data):
        self.ran.append(address - CODE + self.start)
        if address == CODE + self.out - self.start:
            uc.emu_stop()

    def run(self, item_type: int, index: int = 0, distance: int = 2, weapons: int = 0x12345678):
        """The block for an attack at DISTANCE with the weapons list WEAPONS (a far pointer), the set-up's weapon
        of this attack the list's INDEX (below 0: none) of ITEM_TYPE: the +1 or 0 it adds, with the game's own
        code from the range test, else from halfling_sling (the tests before it are the game's)."""
        uc = self.uc
        uc.mem_write(STACK + TO_HIT_BP, struct.pack("<H", SETUP_BP))
        uc.mem_write(STACK + TO_HIT_BP + 0x0A, struct.pack("<IH", weapons, distance))
        uc.mem_write(STACK + SETUP_BP - 0x18, struct.pack("<h", index))
        uc.mem_write(STACK + SETUP_BP - 0x04, struct.pack("<H", item_type))
        for reg, value in ((r.UC_X86_REG_DS, DATA >> 4), (r.UC_X86_REG_ES, 0x3333), (r.UC_X86_REG_SS, STACK >> 4),
                           (r.UC_X86_REG_SP, 0x180), (r.UC_X86_REG_BP, TO_HIT_BP), (r.UC_X86_REG_SI, 0),
                           (r.UC_X86_REG_DI, 0x0D1D)):
            uc.reg_write(reg, value)
        first = self.start if self.real else self.patches[1].offset
        self.ran = []
        uc.emu_start(CODE + first - self.start, CODE + 0x200, timeout=1000000, count=40)
        kept = [uc.reg_read(reg) for reg in (r.UC_X86_REG_DI, r.UC_X86_REG_BP, r.UC_X86_REG_SP, r.UC_X86_REG_DS,
                                             r.UC_X86_REG_SS)]
        assert kept == [0x0D1D, TO_HIT_BP, 0x180, DATA >> 4, STACK >> 4], kept
        assert self.ran[-1] == self.out, [hex(a) for a in self.ran]
        # nothing ran but the tests before the patches, the patches and the +1: not the weapon finder's call,
        # whose segment word the program's loader relocates, nor the type flags' tests after it
        may = set(range(self.start, self.patches[1].offset)) | {self.plus, self.out}
        for p in self.patches[1:]:
            may |= set(range(p.offset, p.offset + len(p.replacement)))
        assert set(self.ran) <= may, [hex(a) for a in self.ran if a not in may]
        return uc.reg_read(r.UC_X86_REG_SI)


class HalflingTests(unittest.TestCase):
    def test_the_slings_and_nothing_else(self):
        """game.halfling_shot: a halfling's sling or staff sling in each game, no other weapon's type (a
        chatkcha, a javelin, darts, a bow, the sequel's Rainbow and Spirit hammer), and nobody else's sling."""
        halfling, human = bytes(game.SHEET_RACE) + bytes((6,)), bytes(game.SHEET_RACE) + bytes((1,))
        self.assertEqual(sling_types(specialize.KIND_OF_TYPE), {64, 0})
        self.assertEqual({t for t in range(0x400) if game.halfling_shot(halfling, t)}, {64, 0})
        self.assertFalse(any(game.halfling_shot(human, t) for t in range(0x400)))
        self.assertFalse(game.halfling_shot(b"", 64))
        self.assertEqual(sling_types(ravager.rav_kinds()), {93, 98})
        with mock.patch.object(specialize, "KIND_OF_TYPE", ravager.rav_kinds()):  # (as ravlog's layout makes it)
            self.assertEqual({t for t in range(0x400) if game.halfling_shot(halfling, t)}, {93, 98})
            for other in (25, 59, 38, 43, 71, 99, 87, 95, 18, 6, 7):
                self.assertFalse(game.halfling_shot(halfling, other), other)

    def test_the_dice_logs_part(self):
        """DiceLog._halfling_shot, the sequel's dice log's too: a shot (a distance over 1) with a weapon in
        hand, a sling or a staff sling."""
        halfling = bytes(game.SHEET_RACE) + bytes((6,))
        log = types.SimpleNamespace(game=types.SimpleNamespace(sheet=lambda creature: halfling))
        entry = lambda item: types.SimpleNamespace(arg=lambda at: item if at == 0x12 else None)
        shot = lambda mode, item_type, item=5: dicelog.DiceLog._halfling_shot(log, 0, mode, item_type, entry(item))
        self.assertTrue(shot(2, 64))
        self.assertTrue(shot(7, game.STAFF_SLING_TYPE))
        self.assertFalse(shot(1, 64))                              # (beside its target: no shot)
        self.assertFalse(shot(None, 64))
        self.assertFalse(shot(2, game.STAFF_SLING_TYPE, item=-1))  # (no weapon: type 0 is no staff sling then)
        self.assertFalse(shot(2, None))
        self.assertFalse(shot(2, 48))                              # a chatkcha
        self.assertFalse(shot(2, 1))                               # a bow
        self.assertIs(ravlog.RavDiceLog._halfling_shot, dicelog.DiceLog._halfling_shot)

    def test_both_games_ask_for_a_shot(self):
        for name, block in HALFLING_BLOCKS.items():
            by = {p.name: p for p in block["patches"]}
            self.assertEqual(by["halfling_range"].replacement, bytes((1,)), name)   # (a distance over 1: a shot)
            self.assertEqual(by["halfling_range"].offset, block["start"] + 3, name)
            self.assertEqual(by["halfling_sling_types"].offset - by["halfling_sling"].offset, 0x15, name)
            self.assertNotIn("halfling_weapon", by)  # (the first weapon the finder met, whatever the attack's)
            self.assertNotIn("halfling_thrown", by)

    def _check(self, name: str, cpu: "HalflingBlock"):
        """The patched block gives the +1 for exactly the types game.halfling_shot does, for the weapon of this
        attack alone, and never with no weapon."""
        kinds = HALFLING_BLOCKS[name]["kinds"]()
        halfling = bytes(game.SHEET_RACE) + bytes((6,))
        with mock.patch.object(specialize, "KIND_OF_TYPE", kinds):
            want = {t for t in range(0x400) if game.halfling_shot(halfling, t)}
        self.assertEqual(want, sling_types(kinds), name)
        self.assertEqual({t for t in range(0x400) if cpu.run(t)}, want, name)
        for t in sorted(want):
            self.assertEqual(cpu.run(t), 1, name)
            self.assertEqual(cpu.run(t, index=3), 1, name)   # (a later weapon of the list)
            self.assertEqual(cpu.run(t, index=-1), 0, name)  # (no weapon: a natural attack, a stale type)
            self.assertEqual(cpu.run(t, index=-2), 0, name)

    @unittest.skipIf(Uc is None, "unicorn not installed")
    def test_the_patches_give_it_for_the_weapon_of_the_attack(self):
        for name, block in HALFLING_BLOCKS.items():
            self._check(name, HalflingBlock(block))

    @unittest.skipIf(Uc is None, "unicorn not installed")
    def test_each_games_own_block_patched(self):
        """With the games' programs: the block from its range test on, the game's code but the Loader's
        patches. A shot alone (a distance over 1) with a weapons list (a spell's roll passes none)."""
        ran = 0
        for name, block in HALFLING_BLOCKS.items():
            folder = os.environ.get(block["folder"])
            if not folder:
                continue
            with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
                cpu = HalflingBlock(block, f.read())
            self._check(name, cpu)
            sling = min(sling_types(block["kinds"]()))
            self.assertEqual(cpu.run(sling, distance=1), 0, name)
            self.assertEqual(cpu.run(sling, distance=0x18), 1, name)
            self.assertEqual(cpu.run(sling, weapons=0), 0, name)
            ran += 1
        if not ran:
            self.skipTest("DSUN_SL, DSUN_WOTR: the games' folders")


if __name__ == "__main__":
    unittest.main()
