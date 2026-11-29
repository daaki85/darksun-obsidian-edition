"""DSCLOG2's THIEF GEAR in Wake of the Ravager (run in an emulated CPU): what a thief wears adds to its skills
as in Shattered Lands (DSCLOG's PROBE_BELT and PROBE_ITEM_BOX's lines, the Loader's game.thief_skills_now and
gear_skill): a worn belt 5 to picking pockets and opening locks in the game's own rolls (BELT_SITE) and on the
inventory (TH_GEAR), a cloak 10 to hiding and boots 10 to moving silently there (no more than 95), the Cloak and
Boots of Elvenkind 95 at least; and the item's box says so (IB_SKILLS). With DSUN_WOTR naming the player's Wake of
the Ravager folder, the sequel's own cloaks, boots and belts are found by their types' +05h as IB_SKILLS reads it.
Needs nasm and unicorn, else skipped."""

import os
import shutil
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import game, ravager, stealth  # noqa: E402
import test_ravprotect as rp  # noqa: E402
from test_ravprotect import BACK, COMBATANT, FOOT, GAME_DS, RING, SS, TSR, TYPES, WAIST, type_table  # noqa: E402

try:
    from unicorn import Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = r = None

ELVEN_CLOAK, ELVEN_BOOTS = ravager.mod_type(game.ELVEN_CLOAK_TYPE), ravager.mod_type(game.ELVEN_BOOTS_TYPE)
BOOTS = ravager.mod_type(game.SPEED_BOOTS_TYPE)
CLOAK = ravager.mod_type(game.CLOAK_TYPE)
ON = game.RULE_THIEF_TABLE


def panel(values, worn):
    """What the inventory shows (game.thief_skills_now's order of things, as gear_skill counts the cloak and boots):
    VALUES the six (pick, lock, traps, silent, hide, climb) before what's worn."""
    out = list(values)
    slots = {slot: typ for typ, slot, _ in worn}
    for s in (0, 1):
        if WAIST in slots and out[s] < game.THIEF_MOST:
            out[s] = min(game.THIEF_MOST, out[s] + game.BELT_BONUS)
    for s, slot, elven, bonus in ((3, FOOT, ELVEN_BOOTS, stealth.BOOTS_QUIET), (4, BACK, ELVEN_CLOAK, stealth.CLOAK_HIDE)):
        if slots.get(slot) == elven:
            out[s] = max(out[s], stealth.ELVEN_HIDE_OUT if s == 4 else stealth.ELVEN_QUIET)
        elif slot in slots:
            out[s] = max(out[s], min(stealth.MOST, out[s] + bonus))
    return out


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class ThiefGearTests(unittest.TestCase):
    setUpClass = classmethod(rp.ProtectionTests.setUpClass.__func__)
    machine = rp.ProtectionTests.machine  # (creature 0 wearing what's given, as combatant COMBATANT)

    def test_numbers(self):
        """The handler's numbers are the Loader's: the bonuses, the most, the Elvenkind types and chances."""
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos", "dsclog2.asm")) as f:
            equs = {p[0]: p[2] for p in (line.split() for line in f) if len(p) >= 3 and p[1] == "equ"}
        self.assertEqual(int(equs["BELT_BONUS"]), game.BELT_BONUS)
        self.assertEqual((int(equs["CLOAK_HIDE"]), int(equs["BOOTS_QUIET"])), (stealth.CLOAK_HIDE, stealth.BOOTS_QUIET))
        self.assertEqual(int(equs["ELVEN_CHANCE"]), stealth.ELVEN_QUIET)
        self.assertEqual(int(equs["ELVEN_CHANCE"]), stealth.ELVEN_HIDE_OUT)
        self.assertEqual((int(equs["ELVEN_CLOAK_TYPE"]), int(equs["ELVEN_BOOTS_TYPE"])), (ELVEN_CLOAK, ELVEN_BOOTS))
        self.assertEqual(int(equs["THIEF_MOST"]), game.THIEF_MOST)

    def belt_site(self, worn, skill, chance, rules=ON):
        """BELT_SITE (the game's thief skill routine's end) for COMBATANT wearing WORN: the chance it leaves."""
        mu = self.machine(worn)
        mu.mem_write(TSR * 16 + self.sym["rules"], struct.pack("<H", rules))
        mu.mem_write(SS * 16 + 0x608, struct.pack("<H", skill))
        mu.mem_write(SS * 16 + 0x7F8, struct.pack("<HHHH", 0xFFF0, TSR, 0x2, 0x4321))
        values = dict(cs=TSR, ds=GAME_DS, ss=SS, esp=0x7F8, ebp=0x600, eflags=0x2, esi=chance & 0xFFFF, edi=COMBATANT)
        for name, value in values.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(TSR * 16 + self.sym["belt_site"], TSR * 16 + 0xFFF0, count=200000)
        self.assertEqual(mu.reg_read(r.UC_X86_REG_DI), 0x4321)  # (the replaced "pop di")
        return struct.unpack("<h", struct.pack("<H", mu.reg_read(r.UC_X86_REG_AX)))[0]

    def test_belt_in_the_games_rolls(self):
        """A belt (anything worn as one: a girdle too) adds 5 to picking pockets and opening locks, no more than 95;
        not to the other skills, and nothing worn elsewhere does (a cloak, boots: the Loader rolls those)."""
        belt = [(RING, WAIST, 0)]
        for worn, skill, chance, want in ((belt, 0, 40, 45), (belt, 1, 40, 45), (belt, 2, 40, 40), (belt, 6, 40, 40),
                                          (belt, 0, 93, 95), ([], 0, 40, 40), ([(CLOAK, BACK, 0)], 1, 40, 40),
                                          ([(BOOTS, FOOT, 0), (RING, WAIST, 0)], 1, 10, 15)):
            with self.subTest(worn=worn, skill=skill, chance=chance):
                self.assertEqual(self.belt_site(worn, skill, chance), want)

    def test_inventory(self):
        """TH_GEAR: the inventory's six with what's worn, as the Loader counts them in Shattered Lands."""
        plain = [(RING, WAIST, 0), (CLOAK, BACK, 1), (BOOTS, FOOT, 0)]
        elven = [(ELVEN_CLOAK, BACK, 0), (ELVEN_BOOTS, FOOT, 0)]
        for worn in ([], plain, elven, plain[:1], plain[1:2], elven[:1], [plain[0], elven[1]]):
            for values in ((10, 20, 30, 40, 50, 60), (90, 94, 95, 88, 99, 70), (0, 0, 0, 0, 0, 0), (95, 95, 95, 95, 95, 95)):
                with self.subTest(worn=worn, values=values):
                    mu = self.machine(worn)
                    mu.mem_write(TSR * 16 + self.sym["c_who"], struct.pack("<H", 0))
                    mu.mem_write(TSR * 16 + self.sym["c_vals"], bytes(values) + bytes(2))
                    mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
                    for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=0x7FC, eflags=0x2, ebx=0x1111, esi=0x2222).items():
                        mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
                    mu.emu_start(TSR * 16 + self.sym["th_gear"], TSR * 16 + 0xFFF0, count=200000)
                    self.assertEqual(list(mu.mem_read(TSR * 16 + self.sym["c_vals"], 6)), panel(values, worn))
                    self.assertEqual((mu.reg_read(r.UC_X86_REG_BX), mu.reg_read(r.UC_X86_REG_SI)), (0x1111, 0x2222))

    def box_line(self, mu, typ):
        """IB_SKILLS for type TYP (ES:BX its record): the line's text, or None."""
        for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=0x7FC, eflags=0x2, es=TYPES, ebx=typ * 15, esi=typ).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
        mu.emu_start(TSR * 16 + self.sym["ib_skills"], TSR * 16 + 0xFFF0, count=1000)
        dx = mu.reg_read(r.UC_X86_REG_DX)
        if not dx:
            return None
        text = bytes(mu.mem_read(TSR * 16 + dx, 40))
        return text[:text.index(0)].decode()

    def test_item_box(self):
        """The item box's line (DSCLOG's text) for a cloak, boots, a belt, the Cloak and Boots of Elvenkind (by
        where the type is worn: +05h); none for a ring."""
        mu = self.machine([])
        table = bytearray(type_table())
        table += bytes(max(0, (200 * 15) - len(table)))
        for typ, worn in ((150, 8), (151, 4), (152, 2)):
            table[typ * 15 + 5] = worn
        mu.mem_write(TYPES * 16, bytes(table))
        for typ, want in ((150, "Hide +10"), (151, "Silent +10"), (152, "Pick +5, Lock +5"),
                          (ELVEN_CLOAK, "Hide 90-95%"), (ELVEN_BOOTS, "Silent 95%"), (RING, None)):
            with self.subTest(typ=typ):
                self.assertEqual(self.box_line(mu, typ), want)

    @unittest.skipUnless(ravager.is_wotr_dir(os.environ.get("DSUN_WOTR")), "needs the sequel (DSUN_WOTR)")
    def test_sequel_types(self):
        """The sequel's Cloak (28, the kits' starting cloak) is worn as a cloak by its type's +05h, as IB_SKILLS
        and the game read it; and the mod's types put there are SL's (the Elvenkind pair as a cloak and boots)."""
        from dsloader import gff
        with open(os.path.join(os.environ["DSUN_WOTR"], "OBJEX.GFF"), "rb") as f:
            objects = gff.read_gff(f.read())
        types = ravager.mod_types_table(ravager.materialled_table(objects[ravager.TYPES_CHUNK]))
        self.assertEqual(types[28 * 15 + 5], 8)
        self.assertEqual((types[ELVEN_CLOAK * 15 + 5], types[ELVEN_BOOTS * 15 + 5]), (8, 4))


if __name__ == "__main__":
    unittest.main()
