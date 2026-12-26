"""The Cloak of Displacement (the Grey Isles', the maze ruler's), by the Dungeon Master's Guide: the first
attack on its wearer in a fight misses and every save is 2 better (DSCLOG's and DSCLOG2's DISPLACED_FIRST and
CLOAK_DISPLACES, run in Unicorn at the games' bytes), the AC 2 better the game's own effect of Displacement;
the dice log's lines for them; and its spell put on one of the game's people who wears it (wornpower.py)."""
import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import areaitems, combatlog, dicelog, game, ravlog, wornpower  # noqa: E402

import test_cahulaks as tc  # noqa: E402
import test_dicelog as tl  # noqa: E402
import test_dsclog as td  # noqa: E402
import test_ravprotect as tr  # noqa: E402

try:
    from unicorn import x86_const as r
except ImportError:  # pragma: no cover
    r = None

GAME_DS, SS, BP, TSR = td.GAME_DS, td.SS, td.BP, td.TSR
BACK, NONE = 12, 9999
FIGHT, FIGHT_2 = 0x4356 - 0x377E, 0x47E0 - 0x3C10  # (from the game's DS: the segment whose word 19h is not 0 in a fight)
DISPLACED, DISPLACED_2, PARALYZED = 58, 29, 34
POWER, POWER_2 = 153, 250
WEARER, CREATURE, OTHER = 20, 9, 21


def load_tests(loader, tests, pattern):  # (only this file's: not the classes', inherited, again)
    suite = unittest.TestSuite(loader.loadTestsFromTestCase(c) for c in (LogTests, ItemTests, WornTests))
    for case in (CloakTests, SequelCloakTests):
        suite.addTests(case(name) for name in sorted(vars(case)) if name.startswith("test_"))
    return suite


class ItemTests(unittest.TestCase):
    def test_the_rulers_cloak(self):
        """The maze's ruler carries it in both his forms' one place, its power Displacement's in this game."""
        import json
        from dsloader import isles
        layout = json.loads((isles.ROOT.parents[1] / "areas/sl/fear-maze.json").read_text())
        cloak = layout["items"]["displacement-cloak"]
        self.assertEqual((cloak["power"], cloak["value"]), (game.GameData.DISPLACEMENT_POWER, 17500))
        self.assertIn(cloak["icon"], areaitems.ICONS)
        carriers = [a for a in layout["actors"] if {"item": "displacement-cloak"} in a.get("loot", ())]
        self.assertEqual([a["group"] for a in carriers], ["Ruler"])
        self.assertIn("unmasked", carriers[0])

    def test_named_and_told(self):
        """The wide item box names it whole with a note of its own, not a plain cloak's, and Alagorn tells
        of it by the number the areas' book has for it: no line for it without its area."""
        import json
        from dsloader import alagorn, isles, widesheet
        layout = json.loads((isles.ROOT.parents[1] / "areas/sl/fear-maze.json").read_text())
        name = layout["items"]["displacement-cloak"]["name"]
        self.assertEqual(widesheet.FULL_NAMES[name], "Cloak of Displacement")
        typ = bytearray(game.ITEM_TYPE_SIZE)
        typ[9] = widesheet.CLOAK
        key = widesheet._blurb_key(object(), 65, name, bytes(typ), None)
        self.assertEqual(key, "displacement cloak")
        self.assertLess(len(widesheet.BLURBS[key]), 128)
        identity = f"{layout['area']}/displacement-cloak"
        self.assertEqual(alagorn.AREA_ITEMS["Cloak of Displacement"], identity)

        def clothes(numbers):
            return next(k for k in alagorn.kinds(script=alagorn.OTHER_SCRIPT, area_items=numbers)
                        if k.first_reply == alagorn.CLOTHES[0])
        kind = clothes({identity: 4620})
        self.assertEqual(kind.items[-1][0], "Cloak of Displacement")
        self.assertEqual(alagorn._carried("Cloak of Displacement", kind.pictures)[1].args[3][0][2], ("n", -4620))
        self.assertNotIn("Cloak of Displacement", [i for i, _ in clothes(None).items])

    def test_its_number_ships(self):
        """Every item Alagorn knows by its area has a number in the shipped book, the ones he is given: but
        Draj's market's (area 46), whose shops are still to come in (vendors' magic, 2026-12-22)."""
        from dsloader import alagorn, areas
        numbers = areas.item_numbers("sl")
        for name, identity in alagorn.AREA_ITEMS.items():
            if identity.startswith("46/") and not any(n.startswith("46/") for n in numbers):
                continue
            self.assertIn(identity, numbers, name)
            self.assertTrue(areaitems.OBJECT_FIRST <= numbers[identity] < areaitems.OBJECT_FIRST + 300)

    def test_the_two_games_numbers(self):
        self.assertEqual((game.GameData.DISPLACEMENT_POWER, game.EFFECT_DISPLACEMENT), (POWER, DISPLACED))
        self.assertEqual(ravlog.RavGameData.DISPLACEMENT_POWER, POWER_2)


@unittest.skipIf(td.Uc is None, "unicorn not installed")
class CloakTests(tc.CahulaksTests):
    def wear(self, power=POWER, slot=BACK, effect=DISPLACED, spent=False):
        """Creature CREATURE (combatant WEARER) with a cloak in SLOT, the attack's target."""
        self.target(thing=WEARER, creature=CREATURE)
        self.effects(*(((WEARER, effect),) if effect else ()))
        things = (GAME_DS - 0x9E4) * 16 + 0xC36
        self.mu.mem_write(things + 30 * 3, struct.pack("<BH", 1, 5))
        self.mu.mem_write(tc.CREATURES * 16 + CREATURE * 0x3A + 8, struct.pack("<HHH", 30, NONE, NONE))
        item = bytearray(21)
        struct.pack_into("<HHHH", item, 0, 0, power, NONE, 0)
        struct.pack_into("<H", item, 0x0A, 65)
        item[0x11] = slot
        self.mu.mem_write(tc.ITEMS * 16 + 5 * 21, bytes(item))
        self.mu.mem_write(TSR * 16 + self.sym["displaced_used"], bytes(66))
        self.mu.mem_write(TSR * 16 + self.sym["displaced_open"], bytes(2))
        self.fighting(1)

    def attack(self, d20):
        """HELD_HIT with the d20 rolled: the d20 the game goes on with, and whether its JE goes to the hit."""
        self.frame(m6=d20)
        self.assertEqual(self.where("held_hit", ()), "end")
        after, = struct.unpack("<h", self.mu.mem_read(SS * 16 + BP - 6, 2))
        return after, bool(self.mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40)

    def test_first_attack_misses(self):
        """Whatever the d20, a 20 too: made a 1. The next goes on as rolled."""
        for d20 in (20, 19, 1):
            self.wear()
            self.assertEqual(self.attack(d20), (1, False))
            self.assertEqual(self.attack(20), (20, True))
            self.assertEqual(self.attack(12), (12, False))

    def test_a_helpless_wearer(self):
        """Paralyzed: the first attack misses all the same, the next hits automatically."""
        self.wear()
        self.effects((WEARER, DISPLACED), (WEARER, PARALYZED))
        self.assertEqual(self.attack(7), (1, False))
        self.assertEqual(self.attack(7), (7, True))

    def test_only_worn_and_working(self):
        """Carried, another item's Displacement (the Serpent Boots', a psionicist's own) or the effect gone: nothing."""
        for change in (dict(slot=0xFF), dict(power=0), dict(power=13), dict(slot=13), dict(effect=None), dict(effect=55)):
            with self.subTest(**change):
                self.wear(**change)
                self.assertEqual(self.attack(12), (12, False))

    def test_each_fight_anew(self):
        self.wear()
        self.attack(12)
        self.first_round()
        self.assertEqual(self.attack(12), (1, False))

    def fighting(self, on):
        self.mu.mem_write((GAME_DS - FIGHT) * 16 + 0x19, struct.pack("<H", on))

    def first_round(self):
        self.mu.mem_write(SS * 16 + 0x7FE, struct.pack("<H", 0xFFF0))
        for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=0x7FE, eflags=2).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(TSR * 16 + self.sym["displaced_clear"], TSR * 16 + 0xFFF0)

    def test_the_attack_that_starts_the_fight(self):
        """It comes before the first round, which gave a second sure miss (#1510); and the last fight's mark doesn't
        cost it its own."""
        self.wear()
        for _ in range(2):  # (two fights)
            self.fighting(0)
            self.assertEqual(self.attack(20), (1, False))
            self.assertEqual(self.attack(20), (20, True))  # (its second blow)
            self.first_round()
            self.fighting(1)
            self.assertEqual(self.attack(20), (20, True))
        self.first_round()  # (a third, started another way)
        self.assertEqual(self.attack(20), (1, False))

    def test_saves(self):
        """CLOAK_SAVE: SI 2 more for the wearer, every other register kept."""
        for change, want in ((dict(), 7), (dict(slot=0xFF), 5), (dict(effect=None), 5)):
            self.wear(**change)
            self.mu.mem_write(SS * 16 + 0x7FE, struct.pack("<H", 0xFFF0))
            regs = dict(ax=0x1111, bx=0x2222, cx=0x3333, dx=0x4444, di=WEARER, bp=BP, es=0x6666)
            for name, value in dict(cs=TSR, ds=GAME_DS, ss=SS, esp=0x7FE, esi=5, eflags=2, **regs).items():
                self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
            self.mu.emu_start(TSR * 16 + self.sym["cloak_save"], TSR * 16 + 0xFFF0)
            self.assertEqual(self.mu.reg_read(r.UC_X86_REG_SI), want, change)
            self.assertEqual({n: self.mu.reg_read(getattr(r, "UC_X86_REG_" + n.upper())) for n in regs}, regs)


@unittest.skipIf(tr.Uc is None or not tr.shutil.which("nasm"), "needs unicorn and nasm")
class SequelCloakTests(tr.ProtectionTests):
    def wearing(self, power=POWER_2, slot=BACK, effect=DISPLACED_2):
        mu = self.machine([(32, slot, 0)])
        mu.mem_write(tr.ITEMS * 16 + 0x10, struct.pack("<H", power))
        mu.mem_write(tr.GAME_DS * 16 + 0x2100, struct.pack("<H", 1))
        mu.mem_write((tr.GAME_DS - (0x47E0 - 0x3E71)) * 16 + 0x24D, struct.pack("<HHHB", tr.COMBATANT, 0, 0, effect))
        mu.mem_write(tr.GAME_DS * 16 + 0x4206, struct.pack("<H", tr.COMBATANT))
        mu.mem_write((tr.GAME_DS - FIGHT_2) * 16 + 0x19, struct.pack("<H", 1))
        return mu

    def attack(self, mu, d20):
        mu.mem_write(tr.SS * 16 + 0x600 - 6, struct.pack("<h", d20))
        self.call(mu, "held_hit")
        return (struct.unpack("<h", mu.mem_read(tr.SS * 16 + 0x600 - 6, 2))[0],
                bool(mu.reg_read(r.UC_X86_REG_EFLAGS) & 0x40))

    def test_first_attack_misses(self):
        mu = self.wearing()
        self.assertEqual(self.attack(mu, 20), (1, False))
        self.assertEqual(self.attack(mu, 20), (20, True))
        for change in (dict(slot=0xFF), dict(power=14), dict(effect=13)):
            with self.subTest(**change):
                self.assertEqual(self.attack(self.wearing(**change), 12), (12, False))

    def test_the_attack_that_starts_the_fight(self):
        """#1510, as Shattered Lands'."""
        mu = self.wearing()
        fighting = lambda on: mu.mem_write((tr.GAME_DS - FIGHT_2) * 16 + 0x19, struct.pack("<H", on))
        for _ in range(2):
            fighting(0)
            self.assertEqual(self.attack(mu, 20), (1, False))
            self.assertEqual(self.attack(mu, 20), (20, True))
            self.call(mu, "displaced_clear")
            fighting(1)
            self.assertEqual(self.attack(mu, 20), (20, True))
        self.call(mu, "displaced_clear")
        self.assertEqual(self.attack(mu, 20), (1, False))

    def test_saves(self):
        self.assertEqual(self.save(self.wearing(), 5)[0], 2)
        self.assertEqual(self.save(self.wearing(slot=0xFF), 5)[0], 0)


class LogTests(unittest.TestCase):
    def test_the_first_attack(self):
        """A 20 told as the miss it is, with why; the same roll without the mark a hit."""
        for state, last in ((dicelog.Entry.DISPLACED, " -> miss (Cloak of Displacement)"), (0x8000, " -> HIT")):
            log = tl.make_game()
            e = tl.AttackTests.attack(None, 20, 14, 2, 0, 0, 0, 0, 0)
            object.__setattr__(e, "target_state", state)
            out = log.describe(e)
            self.assertTrue(any(line.endswith(last) for line in out), out)
            self.assertEqual(any("Cloak of Displacement: the first attack" in line for line in out), "miss" in last)
            short = combatlog.shorten(next(line for line in out if line.endswith(last)), combatlog.SHORT)
            self.assertEqual("(Cloak of Displacement)" in short, "miss" in last, short)

    def test_saves_named(self):
        """GameData.displaced: the cloak on the back with its effect on, in the saves' lists."""
        item = bytearray(21)
        struct.pack_into("<H", item, 2, POWER)
        item[game.ITEM_SLOT] = game.CLOAK_SLOT
        gd = game.GameData.__new__(game.GameData)
        on = [mock.Mock(id=DISPLACED)]
        for effects, slot, want in ((on, game.CLOAK_SLOT, 2), ([], game.CLOAK_SLOT, 0), (on, 0xFF, 0)):
            item[game.ITEM_SLOT] = slot
            with mock.patch.multiple(gd, effects=lambda: [], _mine=lambda c, e: effects,
                                     _worn=lambda c: [(0, bytes(item), b"")]):
                self.assertEqual(sum(n for n, _ in gd.displaced(0)), want)


class WornTests(unittest.TestCase):
    def test_of_item(self):
        """An Isles item's power, and no other item's: what the game's own are given is left as it was."""
        for obj, power, want in ((4620, POWER, 152), (4620, 0, None), (1053, POWER, None)):
            record = struct.pack("<hH", -obj, power) + bytes(17)
            self.assertEqual(wornpower.of_item(record), want)

    def test_worn(self):
        """What a person has on puts its spell on them: not the pack's, nor a weapon's (for whoever it hits)."""
        gd = mock.Mock(sequel=False)
        gd.creature.return_value = bytes(game.CREATURE_SIZE)
        cloak = struct.pack("<hH", -4620, POWER) + bytes(17)
        dagger = struct.pack("<hH", -4622, POWER) + bytes(6) + struct.pack("<H", 1) + bytes(9)
        flags = {1: wornpower.restrict.MELEE}
        gd.item_type_record.side_effect = lambda data: bytes(wornpower.restrict.TYPE_FLAGS) + bytes(
            [flags.get(struct.unpack_from("<H", data, game.ITEM_TYPE)[0], 0)]) + bytes(8)
        with mock.patch.object(wornpower.ring, "Items") as items:
            chain = items.return_value.chain
            for lists, want in (([[(5, cloak)], []], [152]), ([[], [(6, bytes(21)), (5, cloak)]], [152]),
                                ([[(7, dagger)], []], [])):
                chain.side_effect = lists
                self.assertEqual(wornpower.worn(gd, 31), want)
                self.assertEqual(chain.call_count, 2)  # (hands and body, not the pack)
                chain.reset_mock()
            gd.sequel = True
            self.assertEqual(wornpower.worn(gd, 31), [])

    def test_a_spell_stays_with_its_wearer(self):
        """A map numbers its things afresh as its people arrive: the helm of Draj's high templar put its Blur on a
        Jaguar Warrior (played, 2026-12-23)."""
        entry = lambda owner, spell, effect, handle: struct.pack("<hhhBBBb", owner, owner, spell, effect, handle, 0, 0)
        others = [entry(3, 13, 15, 2), entry(9, 152, DISPLACED, 7), entry(9, 11, 40, wornpower.FIRST_HANDLE)]
        class Guest:  # the effects' table, and its count apart
            def __init__(self): self.data, self.count = b"".join(others), len(others)
            def read(self, at, size): return self.data[:size]
            def write(self, at, data):
                if len(data) == 2: self.count, = struct.unpack("<H", data)
                else: self.data = data
        gd = mock.Mock(sequel=False, load_seg=0, ds=0, guest=Guest())
        gd._word.side_effect = lambda at: gd.guest.count
        gd.power_effect.return_value = DISPLACED
        def ours():
            rows = [struct.unpack("<hhhBBBb", gd.guest.data[i * 10:i * 10 + 10]) for i in range(gd.guest.count)]
            self.assertEqual([row for row in rows if row[2:5] != (152, DISPLACED, wornpower.FIRST_HANDLE)],
                             [struct.unpack("<hhhBBBb", entry) for entry in others])
            return [row[0] for row in rows if row[2:5] == (152, DISPLACED, wornpower.FIRST_HANDLE)]
        with mock.patch.object(wornpower, "worn", return_value=[152]), mock.patch.object(wornpower.itemgate, "hold"):
            wearers = {31: wornpower.NEW}
            for clock, number, on in ((1, 45, []), (2, 296, []), (4, 296, []), (5, 296, [296]), (6, 21, []), (8, 21, []),
                                      (9, 21, [21]), (10, 21, [21])):
                gd.combatants.return_value = {4: 30, number: 31}
                with mock.patch.object(wornpower.time, "monotonic", return_value=clock):
                    wearers = wornpower.keep(gd, wearers)
                self.assertEqual((wearers[31][0], ours()), (number, on))
            gd.combatants.return_value = {4: 30}
            self.assertEqual(wornpower.keep(gd, wearers), {})  # (gone from the map)


if __name__ == "__main__":
    unittest.main()
