"""DSCLOG2's THIEF GEAR in Wake of the Ravager (run in an emulated CPU): what a thief wears adds to its skills
as in Shattered Lands (DSCLOG's PROBE_BELT and PROBE_ITEM_BOX's lines, the Loader's game.thief_skills_now and
gear_skill): a worn belt 5 to picking pockets and opening locks in the game's own rolls (BELT_SITE) and on the
inventory (TH_GEAR), a cloak 10 to hiding and boots 10 to moving silently there (no more than 95), the Cloak and
Boots of Elvenkind 95 at least; and the item's box says so (IB_SKILLS). Two of the sequel's own do more (the
user's): its Boots (power 147h, movement) 20 to moving silently, its Gloves +3 (type 42, in a hand) 10 to climbing. With DSUN_WOTR naming the player's Wake of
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
from test_ravprotect import (BACK, COMBATANT, FOOT, GAME_DS, ITEMS, ITEM_SIZE, LEFT_HAND, RING, RIGHT_HAND, SS,  # noqa: E402
                             TSR, TYPES, WAIST, type_table)

try:
    from unicorn import Uc
    from unicorn import x86_const as r
except ImportError:
    Uc = r = None

ELVEN_CLOAK, ELVEN_BOOTS = ravager.mod_type(game.ELVEN_CLOAK_TYPE), ravager.mod_type(game.ELVEN_BOOTS_TYPE)
BOOTS = ravager.mod_type(game.SPEED_BOOTS_TYPE)
CLOAK = ravager.mod_type(game.CLOAK_TYPE)
ON = game.RULE_THIEF_TABLE
RANGER_BOOTS = (BOOTS, FOOT, "ranger")  # (the sequel's Boots: worn on the feet, power 147h; any feet type will do here)
GLOVES = 42
RANGER_QUIET, GLOVES_CLIMB = ravager.RANGER_QUIET, ravager.GLOVES_CLIMB


def panel(values, worn):
    """What the inventory shows (game.thief_skills_now's order of things, as gear_skill counts the cloak and boots):
    VALUES the six (pick, lock, traps, silent, hide, climb) before what's worn."""
    out = list(values)
    slots = {slot: typ for typ, slot, _ in worn}
    ranger = any(plus == "ranger" for _, _, plus in worn)
    gloves = any(typ == GLOVES and slot in (RIGHT_HAND, LEFT_HAND) for typ, slot, _ in worn)
    for s in (0, 1):
        if WAIST in slots and out[s] < game.THIEF_MOST:
            out[s] = min(game.THIEF_MOST, out[s] + game.BELT_BONUS)
    if gloves and out[5] < game.THIEF_MOST:
        out[5] = min(game.THIEF_MOST, out[5] + GLOVES_CLIMB)
    quiet = RANGER_QUIET if ranger else stealth.BOOTS_QUIET
    for s, slot, elven, bonus in ((3, FOOT, ELVEN_BOOTS, quiet), (4, BACK, ELVEN_CLOAK, stealth.CLOAK_HIDE)):
        if slots.get(slot) == elven:
            out[s] = max(out[s], stealth.ELVEN_HIDE_OUT if s == 4 else stealth.ELVEN_QUIET)
        elif slot in slots:
            out[s] = max(out[s], min(stealth.MOST, out[s] + bonus))
    return out


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class ThiefGearTests(unittest.TestCase):
    setUpClass = classmethod(rp.ProtectionTests.setUpClass.__func__)

    def machine(self, worn):
        """ProtectionTests' (creature 0 wearing WORN, as combatant COMBATANT), a plus "ranger" the sequel's Boots
        (power 147h, plus 0)."""
        mu = rp.ProtectionTests.machine(self, [(t, s, 0 if p == "ranger" else p) for t, s, p in worn])
        for n, (_, _, plus) in enumerate(worn):
            if plus == "ranger":
                mu.mem_write(ITEMS * 16 + n * ITEM_SIZE + 0x10, struct.pack("<H", 0x147))
        return mu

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
        self.assertEqual((int(equs["RANGER_QUIET"]), int(equs["GLOVES_CLIMB"])), (RANGER_QUIET, GLOVES_CLIMB))
        self.assertEqual((int(equs["RANGER_BOOTS_POWER"]), int(equs["GLOVES_TYPE"])),
                         (ravager.RANGER_BOOTS_POWER, ravager.GLOVES_TYPE))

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
                                          ([(BOOTS, FOOT, 0), (RING, WAIST, 0)], 1, 10, 15),
                                          ([(GLOVES, RIGHT_HAND, 3)], 6, 50, 60), ([(GLOVES, LEFT_HAND, 3)], 6, 90, 95),
                                          ([(GLOVES, RIGHT_HAND, 3)], 0, 50, 50), ([(GLOVES, BACK, 3)], 6, 50, 50),
                                          (belt, 6, 50, 50), ([RANGER_BOOTS], 3, 50, 50)):
            with self.subTest(worn=worn, skill=skill, chance=chance):
                self.assertEqual(self.belt_site(worn, skill, chance), want)

    def test_read_languages_int(self):
        """Read languages in the game's own rolls (the story's writing: ravscripts' thief_reads_*) has the mod's INT
        adjustment (RL_INT, game.int_read_adjustment) for a party member; no other skill does."""
        for intelligence in (3, 9, 12, 18, 22):
            for skill, chance in ((7, 40), (7, 90), (0, 40)):
                with self.subTest(intelligence=intelligence, skill=skill, chance=chance):
                    mu = self.machine([])
                    mu.mem_write(rp.CREATURES * 16 + 0x1C, bytes((intelligence,)))
                    self.machine = lambda worn, mu=mu: mu
                    try:
                        got = self.belt_site([], skill, chance)
                    finally:
                        del self.machine
                    want = chance + (game.int_read_adjustment(intelligence) if skill == 7 else 0)
                    self.assertEqual(got, min(game.THIEF_MOST, want))

    def test_inventory(self):
        """TH_GEAR: the inventory's six with what's worn, as the Loader counts them in Shattered Lands."""
        plain = [(RING, WAIST, 0), (CLOAK, BACK, 1), (BOOTS, FOOT, 0)]
        elven = [(ELVEN_CLOAK, BACK, 0), (ELVEN_BOOTS, FOOT, 0)]
        for worn in ([], plain, elven, plain[:1], plain[1:2], elven[:1], [plain[0], elven[1]], [RANGER_BOOTS],
                     [RANGER_BOOTS, (GLOVES, LEFT_HAND, 3)], [(GLOVES, RIGHT_HAND, 3), elven[0]], [(GLOVES, BACK, 3)]):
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
        for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=0x7FC, ebp=0x600, eflags=0x2, es=TYPES, ebx=typ * 15,
                                esi=typ).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.mem_write(SS * 16 + 0x7FC, struct.pack("<H", 0xFFF0))
        mu.emu_start(TSR * 16 + self.sym["ib_skills"], TSR * 16 + 0xFFF0, count=1000)
        dx = mu.reg_read(r.UC_X86_REG_DX)
        if not dx:
            return None
        seg = struct.unpack("<H", mu.mem_read(TSR * 16 + self.sym["ib_seg"], 2))[0]
        self.assertEqual(seg, TSR + self.sym["TAIL_PARAS"])  # (the lines are the tail's)
        text = bytes(mu.mem_read(seg * 16 + dx, 40))
        return text[:text.index(0)].decode()

    def test_item_box(self):
        """The item box's line (DSCLOG's text) for a cloak, boots, a belt, the Cloak and Boots of Elvenkind (by
        where the type is worn: +05h); none for a ring."""
        mu = self.machine([(BOOTS, FOOT, "ranger"), (BOOTS, FOOT, 0)])
        table = bytearray(type_table())
        table += bytes(max(0, (200 * 15) - len(table)))
        for typ, worn in ((150, 8), (151, 4), (152, 2)):
            table[typ * 15 + 5] = worn
        mu.mem_write(TYPES * 16, bytes(table))
        for typ, item, want in ((150, 1, "Hide +10"), (151, 1, "Silent +10"), (152, 1, "Pick +5, Lock +5"),
                                (151, 0, "Silent +20"), (GLOVES, 1, "Climb +10"),
                                (ELVEN_CLOAK, 1, "Hide 90-95%"), (ELVEN_BOOTS, 1, "Silent 95%"), (RING, 1, None)):
            with self.subTest(typ=typ, item=item):
                mu.mem_write(SS * 16 + 0x606, struct.pack("<H", item))
                self.assertEqual(self.box_line(mu, typ), want)

    def test_charge_line_uses_tail_segment(self):
        """The item-box handler passes the segment containing the formatted charges to the drawer."""
        for charges, expected in ((7, b"Charges: 7"), (255, b"Charges:255")):
            with self.subTest(charges=charges):
                mu = self.machine([(RING, rp.FINGER, 0)])
                mu.mem_write(ITEMS * 16 + 0x0E, struct.pack("<HH", charges, 1))
                # The original call to the drawer supplies a far pointer nine bytes before the return.
                mu.mem_write(TSR * 16 + 0xFFE7, struct.pack("<HH", 0x7000, GAME_DS))
                mu.mem_write(GAME_DS * 16 + 0x7000, b"\xcb")  # RETF
                rp.ProtectionTests.call(self, mu, "probe_item_box", esi=RING)
                segment, = struct.unpack("<H", mu.mem_read(TSR * 16 + self.sym["ib_seg"], 2))
                self.assertEqual(segment, TSR + self.sym["TAIL_PARAS"])
                text = mu.mem_read(TSR * 16 + self.sym["ib_charges_text"], len(expected) + 1)
                self.assertEqual(bytes(text), expected + b"\0")

    @unittest.skipUnless(ravager.is_wotr_dir(os.environ.get("DSUN_WOTR")), "needs the sequel (DSUN_WOTR)")
    def test_sequel_types(self):
        """The sequel's Cloak (28, the kits' starting cloak) is worn as a cloak by its type's +05h, as IB_SKILLS
        and the game read it; and the mod's types put there are SL's (the Elvenkind pair as a cloak and boots)."""
        from dsloader import gff
        with open(os.path.join(os.environ["DSUN_WOTR"], "OBJEX.GFF"), "rb") as f:
            objects = gff.read_gff(f.read())
        types = ravager.mod_types_table(ravager.materialled_table(objects[ravager.TYPES_CHUNK]))
        self.assertEqual(types[28 * 15 + 5], 8)
        self.assertEqual(types[44 * 15 + 5], 4)  # (the sequel's boots, its Boots' among them)
        self.assertEqual((types[ELVEN_CLOAK * 15 + 5], types[ELVEN_BOOTS * 15 + 5]), (8, 4))


class LoaderGearTests(unittest.TestCase):
    """The Loader's side (its hiding and moving silently rolls, stealth.turn, and its numbers, gear_skill and
    thief_skills_now): the sequel's Boots add RANGER_QUIET to moving silently, its Gloves +3 in a hand GLOVES_CLIMB
    to climbing walls; Shattered Lands' boots BOOTS_QUIET, and nothing to climbing."""

    def setUp(self):
        from dsloader import ravlog
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        self.gd = object.__new__(ravlog.RavGameData)
        self.worn = []
        self.gd._worn = lambda creature: iter(self.worn)
        self.gd.belt = True  # (the Loader sets it: DiceLog.set_rules)

    def item(self, typ, slot, power=0):
        rec = bytearray(game.ITEM_SIZE)
        struct.pack_into("<H", rec, game.ITEM_TYPE, typ)
        rec[game.ITEM_SLOT] = slot
        rec[game.ITEM_POWER:game.ITEM_POWER + game.POWER_BYTES] = power.to_bytes(game.POWER_BYTES, "little")
        self.worn.append((len(self.worn), bytes(rec), b""))

    def test_boots(self):
        self.item(44, game.FOOT)
        self.assertEqual(self.gd.boots_quiet(0), stealth.BOOTS_QUIET)
        self.worn[:] = []
        self.item(44, game.FOOT, ravager.RANGER_BOOTS_POWER)
        self.assertEqual(self.gd.boots_quiet(0), RANGER_QUIET)
        self.assertEqual(self.gd.gear_skill(0, 3, 50), 70)
        self.assertEqual(self.gd.gear_skill(0, 3, 80), 95)
        self.worn[:] = []
        self.item(44, 255, ravager.RANGER_BOOTS_POWER)  # (carried: nothing)
        self.assertEqual(self.gd.gear_skill(0, 3, 50), 50)

    def test_gloves(self):
        self.assertEqual(self.gd.climb_gear(0), 0)
        self.item(GLOVES, LEFT_HAND)
        self.assertEqual(self.gd.climb_gear(0), GLOVES_CLIMB)
        self.worn[:] = []
        self.item(GLOVES, 255)
        self.assertEqual(self.gd.climb_gear(0), 0)

    def test_shattered_lands(self):
        gd = object.__new__(game.GameData)
        self.assertEqual((gd.boots_quiet(0), gd.climb_gear(0)), (stealth.BOOTS_QUIET, 0))


if __name__ == "__main__":
    unittest.main()
