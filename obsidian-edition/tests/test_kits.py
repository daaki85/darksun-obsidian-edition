import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import kits  # noqa: E402


class KitEffectTests(unittest.TestCase):
    def test_shinobi_weapon_list_in_both_guides(self):
        """The kit's weapon list should include every allowed kind in both editions."""
        from pathlib import Path
        from dsloader import specialize

        root = Path(__file__).resolve().parents[1]
        for guide in (root / "KITS.md", root / "manual" / "kits.html"):
            with self.subTest(guide=guide.name):
                heading = 'id="shinobi"' if guide.suffix == ".html" else "#### Shinobi"
                text = " ".join(guide.read_text(encoding="utf-8").split(heading, 1)[1].split())
                weapons = text.split("You can use only the ", 1)[1].split(".", 1)[0]
                listed = weapons.replace(" and ", ", ").split(", ")
                self.assertCountEqual(listed, [specialize.KINDS[k] for k in kits.SHINOBI_KINDS])

    def test_ravager(self):
        self.assertEqual((kits.melee(kits.RAVAGER, False), kits.melee(kits.RAVAGER, True), kits.move(kits.RAVAGER)),
                         (1, 1, 0))
        self.assertEqual(kits.name(kits.RAVAGER), "Ravager")
        # the table by level (1-15, 0 from 15th: the owner's 2026-11-26; past 10th only the sequel reaches), where
        # it betters the sheet's base AC
        self.assertEqual([kits.ac(kits.RAVAGER, False, level) for level in (1, 2, 3, 9, 10, 11, 12, 13, 15, 18, 30)],
                         [-3, -3, -4, -7, -7, -8, -8, -9, -10, -10, -10])
        self.assertEqual(kits.ac(kits.RAVAGER, False, 1, base=5), 0)
        self.assertEqual(kits.ac(kits.RAVAGER, False, 3, base=8), -2)

    def test_brute(self):
        self.assertEqual((kits.melee(kits.BRUTE, True), kits.melee(kits.BRUTE, False)), (2, 0))
        self.assertEqual(kits.melee(kits.BRUTE, True, both_armed=True), 0)  # (a half-giant's two greatweapons)
        self.assertEqual(kits.melee(kits.RAVAGER, True, both_armed=True), 1)
        from dsloader import specialize
        axe, sword, staff = (specialize.KINDS.index(k) for k in ("great axe", "two-handed sword", "quarterstaff"))
        for right, left, metal, want in ((axe, sword, False, True), (sword, sword, False, True), (axe, axe, True, False),
                                         (axe, staff, False, False), (staff, axe, False, False), (None, axe, False, False)):
            self.assertEqual(kits.brute_pair(True, True, right, left, metal), want, (right, left, metal))
        self.assertFalse(kits.brute_pair(False, True, axe, sword, False))
        self.assertFalse(kits.brute_pair(True, False, axe, sword, False))

    def test_shapeshifter(self):
        """The Shapeshifter has the Wanderer's number (11, a druid's kit byte 3), so a Wanderer of an older save
        is one; nothing of the Wanderer's is left (AC 1 worse, +3 on saves against fire and cold)."""
        self.assertEqual(kits.SHAPESHIFTER, 11)
        self.assertEqual(kits.ac(kits.SHAPESHIFTER, True), 0)
        self.assertEqual({kits.save(kits.SHAPESHIFTER, s) for s in range(256)}, {0})
        self.assertEqual(kits.save(kits.SENTINEL, 0), -1)

    def test_champion(self):
        self.assertEqual((kits.ac(kits.CHAMPION, True), kits.ac(kits.CHAMPION, False)), (-1, 0))
        self.assertEqual([kits.champion(kits.CHAMPION, s, m) for s in (True, False) for m in (True, False)],
                         [(1, 1), (0, 0), (-1, 0), (0, 0)])
        self.assertEqual([kits.champion(kits.SENTINEL, s, m) for s in (True, False) for m in (True, False)],
                         [(0, 0), (0, 0), (-1, 0), (0, 0)])  # (a Sentinel: -1 without its shield, in melee)
        self.assertEqual((kits.initiative(kits.SENTINEL), kits.initiative(kits.MYRMIDON)), (0, -2))

    def test_sentinel(self):
        self.assertEqual((kits.ac(kits.SENTINEL, True), kits.ac(kits.SENTINEL, False)), (-2, 0))
        self.assertEqual((kits.melee(kits.SENTINEL, True), kits.move(kits.SENTINEL)), (0, 0))

    def test_none(self):
        self.assertEqual((kits.melee(0, True), kits.ac(0, True), kits.move(0), kits.name(0)), (0, 0, 0, ""))

    def test_seeker(self):
        """A Seeker's sphere weapons, as a cleric's of that sphere, the bow too (a wooden one: not for
        fire)."""
        def weapon(flags, mat):
            t = bytearray(0x14)
            t[0], t[8] = flags, mat
            return bytes(t)
        S = kits.SEEKER
        obsidian_sword, bone_sword, bow = weapon(kits.MELEE, 3), weapon(kits.MELEE, 1), weapon(kits.MISSILE, 0)
        self.assertEqual([kits.forbids(S, obsidian_sword, 0, False, sphere=s) for s in range(4)], [True, False, False, True])
        self.assertEqual([kits.forbids(S, bone_sword, 0, False, sphere=s) for s in range(4)], [True, True, True, False])
        self.assertEqual([kits.forbids(S, bow, kits.BOW, False, sphere=s) for s in range(4)], [False, False, True, False])
        self.assertFalse(kits.forbids(S, weapon(kits.MELEE, 3), 2, False, sphere=0))  # (air: a dagger)
        self.assertFalse(kits.forbids(kits.JUSTIFIER, bone_sword, 0, False, sphere=2))
        # a Grove Warden: its druid sphere's weapons, the bow too (a wooden one: not for fire)
        W = kits.GROVE_WARDEN
        self.assertEqual([kits.forbids(W, obsidian_sword, 0, False, sphere=s) for s in range(4)], [True, False, False, True])
        self.assertEqual([kits.forbids(W, bone_sword, 0, False, sphere=s) for s in range(4)], [True, True, True, False])
        self.assertEqual([kits.forbids(W, bow, kits.BOW, False, sphere=s) for s in range(4)], [False, False, True, False])
        self.assertFalse(kits.forbids(W, weapon(kits.MELEE, 3), None, False, sphere=2))  # (no kind: as the game has it)

    def test_forbids(self):
        def typ(flags=0, kinds=0, mat=0x40):
            t = bytearray(0x14)
            t[0], t[0x0F], t[8] = flags, kinds, mat
            return bytes(t)
        R = kits.RAVAGER
        self.assertTrue(kits.forbids(R, typ(kits.SHIELD), None, False))
        self.assertTrue(kits.forbids(R, typ(kits.MISSILE), 13, False))
        self.assertTrue(kits.forbids(R, typ(kits.MELEE | kits.THROWN), 2, False))
        self.assertTrue(kits.forbids(R, typ(0, kits.ARMOUR, kits.METAL), None, False))
        self.assertFalse(kits.forbids(R, typ(0, kits.ARMOUR, kits.LEATHER), None, False))
        self.assertFalse(kits.forbids(R, typ(kits.MELEE, kits.TWO_HANDED, kits.METAL), 6, False))
        D = kits.BATTLE_DANCER  # no shield, the long sword and the bow only
        self.assertTrue(kits.forbids(D, typ(kits.SHIELD, kits.ARMOUR), None, False))
        self.assertFalse(kits.forbids(D, typ(0, kits.ARMOUR, kits.METAL), None, False))
        self.assertTrue(all(not kits.forbids(D, typ(kits.MELEE), k, False) for k in kits.DANCER_KINDS))


if __name__ == "__main__":
    unittest.main()


class CosmosSpellTests(unittest.TestCase):
    """kits.cosmos_spells: a Healer in the party knows the sphere of the cosmos's spells (those a
    Healer casts and its cleric doesn't), marked as the game marks a priest's known."""

    def make(self, kid, cls):
        import struct
        from dsloader import game

        masks = {112: 0x1003C2, 108: 0x120222, 116: 0x110112, 69: 0x13C3FE}  # (Cure Serious, Blood Flow, Focus Heat, Bless)
        known = bytearray(game.SPELL_COUNT + 1)
        known[108] = 0x01
        known[112] = 0x20  # (bits above the low four kept)
        tables = bytearray((max(kits.PRIEST_SPELLS) + 1) * game.SPELL_SPHERES_SIZE)
        for spell, mask in masks.items():
            struct.pack_into("<I", tables, spell * game.SPELL_SPHERES_SIZE, mask)
        rec = bytearray(game.CREATURE_SIZE)
        rec[game.CREATURE_NAME] = ord("G")
        written = {}

        class Guest:
            def read(self, at, n):
                return bytes(tables[:n]) if at == "masks" else bytes(known[:n])

            def write(self, at, data):
                written[at] = data

        class GD:
            guest, load_seg, ds = Guest(), 0, 0
            creature = staticmethod(lambda m: bytes(rec))
            kit_ids = staticmethod(lambda m: [kid])
            sheet = staticmethod(lambda m: b"")
            creature_name = staticmethod(lambda m: "Garyn")
            spell_name = staticmethod(lambda s: f"spell {s}")

        from unittest import mock
        base = (0 + game.SPELL_SPHERES_SEG) * 16 + game.SPELL_SPHERES_OFF
        real_read = Guest.read
        Guest.read = lambda self, at, n: real_read(self, "masks" if at == base else at, n)
        with mock.patch("dsloader.kitpages.kit_class_of", lambda sheet, k: cls), \
                mock.patch("dsloader.game.far_pointer", lambda *a: 1000):
            lines = kits.cosmos_spells(GD(), 0)
        return lines, written

    def test_water_healer(self):
        lines, written = self.make(kits.HEALER, 4)
        self.assertEqual(written, {1000 + 112: bytes((0x21,))})  # (Cure Serious; Blood Flow known, Focus Heat and Bless not the cosmos's)
        self.assertEqual(lines, ["Garyn, a Healer, knows the spells of the sphere of the cosmos: spell 112"])

    def test_not_a_healer(self):
        self.assertEqual(self.make(kits.CRUSADER, 4), ([], {}))
        self.assertEqual(self.make(kits.HEALER, 13), ([], {}))  # (not a cleric's kit class)


class AvengerHealTests(unittest.TestCase):
    """kits.avenger_heals: a Wilderness Avenger in the party (one made with 2.10.0 or earlier) has the
    healing spells it knows (AVENGER_NO_HEAL) marked not known, the bits above the low four kept."""

    def make(self, kid):
        from unittest import mock
        from dsloader import game
        known = bytearray(game.SPELL_COUNT + 1)
        known[71], known[72], known[112], known[127] = 0x01, 0x01, 0x21, 0x00
        rec = bytearray(game.CREATURE_SIZE)
        rec[game.CREATURE_NAME] = ord("A")
        written = {}

        class Guest:
            def read(self, at, n):
                return bytes(known[:n])

            def write(self, at, data):
                written[at] = data

        class GD:
            guest, ds = Guest(), 0
            creature = staticmethod(lambda m: bytes(rec))
            kit_ids = staticmethod(lambda m: [kid])
            creature_name = staticmethod(lambda m: "Asha")
            spell_name = staticmethod(lambda s: f"spell {s}")

        with mock.patch("dsloader.game.far_pointer", lambda *a: 1000):
            return kits.avenger_heals(GD(), 0), written

    def test_avenger(self):
        lines, written = self.make(kits.AVENGER)
        self.assertEqual(written, {1071: bytes((0,)), 1112: bytes((0x20,))})  # (Cause Light Wounds, 72, kept)
        self.assertEqual(lines, ["Asha, a Wilderness Avenger, can't know healing spells. Taken away: spell 71, spell 112"])

    def test_healer_and_lifebinder(self):
        """A Healer or Lifebinder (one made with 2.17 or earlier) has the harming spells it knows
        (NO_HARM) marked not known; its cures kept."""
        for kid, name in ((kits.HEALER, "Healer"), (kits.LIFEBINDER, "Lifebinder")):
            lines, written = self.make(kid)
            self.assertEqual(written, {1072: bytes((0,))})  # (Cause Light Wounds; Cure Light, 71, kept)
            self.assertEqual(lines, [f"Asha, a {name}, can't know harming spells. Taken away: spell 72"])

    def test_not_an_avenger(self):
        self.assertEqual(self.make(kits.GROVE_WARDEN), ([], {}))


class BruteBanTests(unittest.TestCase):
    def test_brute_no_air_cleric(self):
        """A Brute needs a two-handed melee weapon: a psionicist has none, nor an air cleric now the
        cahulaks are none for a Brute (2.18); the other clerics have."""
        from dsloader import kits
        self.assertTrue(kits.dual_banned(kits.BRUTE, 12))
        self.assertTrue(kits.dual_banned(kits.BRUTE, 1))
        self.assertFalse(any(kits.dual_banned(kits.BRUTE, c) for c in (2, 3, 4)))

    def test_cahulaks(self):
        """The cahulaks (a blade in each hand): a Twin-blade's own, two-handed as they are; not a
        Brute's (no +2 for each head)."""
        from dsloader import kits
        cah = bytearray(0x14)
        cah[0], cah[0x0F] = kits.MELEE, kits.TWO_HANDED
        self.assertFalse(kits.forbids(kits.TWIN_BLADE, bytes(cah), 5, False, cahulaks=True))
        self.assertTrue(kits.forbids(kits.TWIN_BLADE, bytes(cah), 5, False))  # (another two-handed weapon)
        self.assertTrue(kits.forbids(kits.BRUTE, bytes(cah), 5, False, cahulaks=True))
        self.assertFalse(kits.forbids(kits.BRUTE, bytes(cah), 5, False))


class DualBansInHelperTests(unittest.TestCase):
    def test_helper_table_matches(self):
        """DSCLOG's dual_bans (each kit's byte and its dword of banned classes) is kits.DUAL_BANS:
        the DUAL window greys by DSCLOG's, the Loader checks by its own (the audit, 2026-11-10)."""
        import re
        with open(os.path.join(os.path.dirname(__file__), "..", "dos", "dsclog.asm"), encoding="latin-1") as f:
            text = f.read()
        consts = {m.group(1): m.group(2).split(";")[0].strip()
                  for m in re.finditer(r"^(\w+)\s+equ\s+(.+)$", text, re.M)}

        def value(expr):
            expr = re.sub(r"\b0x[0-9A-Fa-f]+\b|\b\d+\b", lambda m: str(int(m.group(0), 0)), expr)
            names = re.findall(r"\b[A-Z_][A-Z0-9_]*\b", expr)
            return eval(expr, {n: value(consts[n]) for n in names})  # (the asm's own constant expressions)
        block = text[text.index("dual_bans   db"):]
        block = block[:block.index("\n            db 0\n")]
        lines = [line.split(";")[0].strip() for line in block.splitlines()]
        lines[0] = lines[0][len("dual_bans"):].strip()
        table = {}
        for kit_line, bans_line in zip(lines[0::2], lines[1::2]):
            self.assertTrue(kit_line.startswith("db ") and bans_line.startswith("dd "), (kit_line, bans_line))
            mask = value(bans_line[3:])
            table[value(kit_line[3:])] = frozenset(c for c in range(1, 18) if mask >> c & 1)
        self.assertEqual(table, dict(kits.DUAL_BANS))


class SpellarcherBareTests(unittest.TestCase):
    def test_no_armour(self):
        """A Spellarcher (kits.BARE_KITS) wears no armour, helm or shield at all, leather too; bracers
        of defense, a robe and a cloak of protection aren't armour (DSCLOG's KIT_LIGHT, its BARE)."""
        from dsloader import kits

        def typ(flags=0, material=0, worn=0, kinds=0x80, classes=b"\xff\xff"):
            t = bytearray(0x14)
            t[0], t[8], t[9], t[0x0F] = flags, material, worn, kinds
            t[0x10:0x12] = classes
            return bytes(t)
        leather_chest, metal_chest = typ(material=5, worn=1), typ(material=4, worn=1)
        helm, shield = typ(material=1, worn=7), typ(flags=0x04, material=0, worn=0)
        bracers, robe = typ(material=0x40, worn=3), typ(material=0x40, worn=1, classes=b"\x90\x01")
        cloak, bow = typ(material=0x40, worn=8), typ(flags=0x02, kinds=0)
        for t, no in ((leather_chest, True), (metal_chest, True), (helm, True), (shield, True),
                      (bracers, False), (robe, False), (cloak, False), (bow, False)):
            with self.subTest(t=t.hex()):
                self.assertEqual(kits.light_only(kits.SPELLARCHER, t), no)
        self.assertFalse(kits.light_only(kits.SHADOWBLADE, leather_chest))  # (light armour: as before)
        self.assertTrue(kits.light_only(kits.SHADOWBLADE, metal_chest))
        self.assertNotIn(kits.SPELLARCHER, kits.LIGHT_KITS)
