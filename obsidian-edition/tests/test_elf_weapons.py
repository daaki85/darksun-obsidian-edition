"""An elf's +1 to hit with a bow, a long sword or a short sword (the user's, 2026-12-04, as a halfling's with a
sling), both games: game.elf_weapon's item types, the dice logs' part (DiceLog._elf_weapon, the sequel's too) and
the THAC0 the Loader shows. The helpers' own ELF_HIT runs in an emulated CPU in test_dsclog's SpecializeTests
(Shattered Lands) and test_ravpoison's test_elf_hit (the sequel)."""

import os
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dicelog, game, ravager, ravlog, specialize  # noqa: E402

ELF = bytes(game.SHEET_RACE) + bytes((game.ELF_RACE,))


def given(kinds, own=()):
    """The item types (0-3FFh) an elf's +1 comes with, specialize.KIND_OF_TYPE made KINDS, ELF_OWN_TYPES OWN."""
    with mock.patch.object(specialize, "KIND_OF_TYPE", kinds), mock.patch.object(game, "ELF_OWN_TYPES", own):
        return {t for t in range(0x400) if game.elf_weapon(ELF, t)}


def of_kinds(kinds, *names):
    return {t for t, k in kinds.items() if specialize.KINDS[k] in names}


class ElfWeaponTests(unittest.TestCase):
    def test_shattered_lands(self):
        """The bows (Bow, Seeker; Phrain's Bow), every long sword (the named ones and Moonlight too) and every short sword
        (the Loader's), nothing else: no spell's blade (the Flame Blade), no dagger, no two-handed sword."""
        got = given(specialize.KIND_OF_TYPE)
        self.assertEqual(got, of_kinds(specialize.KIND_OF_TYPE, "bow", "long sword", "short sword"))
        self.assertTrue({1, 69, 45, 63, 81, game.SHORT_SWORD_TYPE, game.METAL_SHORT_SWORD_TYPE} <= got)
        self.assertFalse({29, 17, 64, 0, game.TWOHAND_SWORD_TYPE, 48} & got)
        self.assertEqual(len(got), 16)

    def test_wake_of_the_ravager(self):
        """The sequel's: its Bow and the Longswords, the mod's short swords and long swords, and Bloodletter
        (ravager.ELF_OWN_TYPES, a 1d8 blade with no kind of its own); not the Rainbow (a spell's bow), the
        arrows, the Flameblade's spell or the Crystal sword (two-handed)."""
        kinds = ravager.rav_kinds()
        got = given(kinds, ravager.ELF_OWN_TYPES)
        self.assertEqual(got, of_kinds(kinds, "bow", "long sword", "short sword") | {13})
        self.assertTrue({18, 16, 13} <= got)
        self.assertFalse({87, 6, 7, 35, 101, 93, 98} & got)
        self.assertEqual(ravlog.ADDRESSES["ELF_OWN_TYPES"], ravager.ELF_OWN_TYPES)

    def test_nobody_else(self):
        for race in range(0, 16):
            if race != game.ELF_RACE:
                sheet = bytes(game.SHEET_RACE) + bytes((race,))
                self.assertFalse(any(game.elf_weapon(sheet, t) for t in range(0x400)), race)
        self.assertFalse(game.elf_weapon(b"", 45))
        self.assertFalse(game.elf_weapon(ELF, None))

    def test_the_dice_logs_part(self):
        """DiceLog._elf_weapon, the sequel's too: an elf's long sword in melee or a bow's shot, with a weapon in
        hand (the item 0 to NO_ITEM less 1)."""
        log = types.SimpleNamespace(game=types.SimpleNamespace(sheet=lambda creature: ELF))
        part = lambda item, item_type: dicelog.DiceLog._elf_weapon(log, 0, item, item_type)
        self.assertTrue(part(5, 45))
        self.assertTrue(part(0, 1))
        self.assertFalse(part(-1, 45))
        self.assertFalse(part(game.NO_ITEM, 45))
        self.assertFalse(part(None, 45))
        self.assertFalse(part(5, 22))  # (an axe)
        self.assertIs(ravlog.RavDiceLog._elf_weapon, dicelog.DiceLog._elf_weapon)


if __name__ == "__main__":
    unittest.main()
