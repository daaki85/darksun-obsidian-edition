"""The game's own party made ready for the rule changes (defaultparty.py)."""

import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import defaultparty as dp, game, specialize


def sheet(race, classes):
    s = bytearray(game.SHEET_SIZE)
    s[game.SHEET_RACE] = race
    s[game.SHEET_CLASSES:game.SHEET_CLASSES + 3] = bytes(classes)
    return bytes(s)


class FakeGame:
    def __init__(self, party):
        self.party = party  # [(name, sheet)]

    def creature_name(self, member):
        return self.party[member][0] if member < len(self.party) else ""

    def sheet(self, member):
        return self.party[member][1] if member < len(self.party) else b""


DEFAULT = [(name, sheet(m.race, m.classes)) for name, m in dp.PARTY.items()]


class DefaultPartyTests(unittest.TestCase):
    def test_known_by_name_race_and_classes(self):
        gd = FakeGame(DEFAULT + [("Gerakis", sheet(1, (10, 0, 0)))])  # (a human of that name)
        self.assertEqual([dp.who(gd, m) for m in range(5)], list(dp.PARTY) + [""])

    def test_kinds(self):
        """Each one past the kind's number, as the creation panel keeps them."""
        kinds = specialize.KINDS
        self.assertEqual(dp.kinds_bytes(dp.PARTY["Gerakis"]),
                         bytes((kinds.index("long sword") + 1, kinds.index("double spear") + 1, 0, 0)))
        self.assertEqual(dp.kinds_bytes(dp.PARTY["K'ratchek"]), bytes((kinds.index("chatkcha") + 1, 0, 0, 0)))
        self.assertEqual(dp.kinds_bytes(dp.PARTY["Cermak"]),
                         bytes((kinds.index("long sword") + 1, kinds.index("axe") + 1, 0, 0)))
        self.assertEqual(dp.kinds_bytes(dp.PARTY["Cilla"]), bytes(4))

    def ready(self, rules, done=None, new=True, gear=False):
        calls = []
        stub = lambda key: (lambda gd, member, name: calls.append((name, key)) or [f"{name} {key}"])
        with mock.patch("dsloader.tools.new_game", return_value=new), \
                mock.patch.object(dp, "set_kinds", stub("kinds")), \
                mock.patch.object(dp, "club_to_spear", stub("spear")), \
                mock.patch.object(dp, "spear_hand", stub("spear hand")), \
                mock.patch.object(dp, "take_armour", stub("armour")), \
                mock.patch.object(dp, "learn", stub("armor spell")), \
                mock.patch.object(dp, "set_kit", stub("kit")), \
                mock.patch.object(dp, "set_own", stub("own")), \
                mock.patch.object(dp, "gear", stub("gear")):
            lines = dp.ready(FakeGame(DEFAULT), rules, set() if done is None else done, gear)
        return calls, lines

    def test_by_the_rules(self):
        """The weapon kinds and Cilla's armour whatever the switches (weapon specialization and
        class restrictions always on); the double spear with the half-giants' switch, the kit and their
        own features with the kits'."""
        calls, _ = self.ready(game.RULE_HALF_GIANT)
        self.assertEqual(calls, [("Gerakis", "kinds"), ("Gerakis", "spear"), ("Gerakis", "spear hand"), ("K'ratchek", "kinds"),
                                 ("Cermak", "kinds"), ("Cilla", "kinds"), ("Cilla", "armour"), ("Cilla", "armor spell")])
        calls, _ = self.ready(0)  # (no double spear without the half-giants' rule)
        self.assertEqual(calls, [("Gerakis", "kinds"), ("K'ratchek", "kinds"), ("Cermak", "kinds"),
                                 ("Cilla", "kinds"), ("Cilla", "armour"), ("Cilla", "armor spell")])
        calls, _ = self.ready(game.RULE_KITS)  # (Cermak's kit; the others' features of their own)
        self.assertEqual(calls, [("Gerakis", "kinds"), ("Gerakis", "own"), ("K'ratchek", "kinds"),
                                 ("K'ratchek", "own"), ("Cermak", "kinds"), ("Cermak", "kit"), ("Cilla", "kinds"),
                                 ("Cilla", "own"), ("Cilla", "armour"), ("Cilla", "armor spell")])

    def test_starting_gear(self):
        """Fuller starting gear: each of them, after the other changes (Cilla's armour gone first)."""
        calls, _ = self.ready(0, gear=True)
        self.assertEqual([c for c in calls if c[1] != "kinds"],
                         [("Gerakis", "gear"), ("K'ratchek", "gear"), ("Cermak", "gear"),
                          ("Cilla", "armour"), ("Cilla", "armor spell"), ("Cilla", "gear")])
        self.assertNotIn("gear", [key for _, key in self.ready(0)[0]])

    def test_cermak_arcanist(self):
        """Set_kit writes Cermak's kit byte: the Arcanist for his preserver class (place 0, the
        one he has now), none for his gladiator class (place 1); a kit there already is kept."""
        from dsloader import kitpages, kits

        class Guest:
            def __init__(self):
                self.mem = bytearray(0x20000)

            def read(self, at, n):
                return bytes(self.mem[at:at + n])

            def write(self, at, data):
                self.mem[at:at + len(data)] = data

        class Gd:
            ds = 0x1000

            def __init__(self, cermak):
                self.guest = Guest()
                self.guest.write(self.ds * 16 + game.SHEETS_PTR, (0x10).to_bytes(2, "little") + (0x1100).to_bytes(2, "little"))
                self.at = 0x1100 * 16 + 0x10 + 2 * game.SHEET_SIZE
                self.guest.write(self.at, cermak)

            def sheet(self, member):
                return self.guest.read(self.at, game.SHEET_SIZE)

            def creature(self, member):
                rec = bytearray(game.CREATURE_SIZE)
                rec[game.CREATURE_SHEET_INDEX] = 2
                return bytes(rec)

            def max_spell_slots(self, member, bit, level):  # a 1st-level preserver's (kits.slots)
                kid = (kitpages.kit_ids(self.sheet(member)) or [0])[0]
                return kits.slots(kid, kits.WIZARD, 1, level, 1 if bit == 1 and level == 1 else 0)

            def left(self, member, level):
                return self.guest.read(self.ds * 16 + game.SLOTS_LEFT["Wizard"] + member * game.SLOTS_STRIDE + level, 1)[0]

        cermak = bytearray(sheet(1, (11, 10, 0)))
        gd = Gd(bytes(cermak))
        gd.guest.write(gd.ds * 16 + game.SLOTS_LEFT["Wizard"] + 1, b"\x01")  # as the game filled it: WIZ 1/1
        self.assertEqual(dp.set_kit(gd, 0, "Cermak"), ["Cermak is an Arcanist."])
        self.assertEqual(kitpages.kit_ids(gd.sheet(0)), [kits.ARCANIST])
        self.assertEqual(kitpages.kit_names(gd.sheet(0)), ["Arcanist"])
        self.assertEqual((gd.left(0, 1), gd.left(0, 2)), (1, 0))  # (the Arcanist has no slot more)
        self.assertEqual(dp.set_kit(gd, 0, "Cermak"), [])
        self.assertEqual(gd.left(0, 1), 1)
        # a Scholar at this INT gives no slot more (its bonus slots go by INT from 16): those left as they were
        gd = Gd(bytes(cermak))
        before = dp._most_slots(gd, 0)
        gd.guest.write(gd.at + kitpages.KIT_BYTE, bytes([kitpages.kit_byte(gd.sheet(0), 0, kitpages.KITS[5].index("Scholar") + 1)]))
        dp._add_slots(gd, 0, before)
        self.assertEqual(gd.left(0, 1), 0)

        # Cilla's own feature: the kit byte's OWN_BIT, her (no) kits as they were; once
        cilla = bytearray(sheet(3, (11, 6, 17)))
        cilla[kitpages.KIT_BYTE] = 0xFF
        gd = Gd(bytes(cilla))
        self.assertEqual(kits.own_race(gd.sheet(0)), 0)
        self.assertEqual(dp.set_own(gd, 0, "Cilla"), [dp.OWN_LINES["Cilla"]])
        self.assertEqual((kits.own_race(gd.sheet(0)), gd.sheet(0)[kitpages.KIT_BYTE]), (kits.ELF, kits.OWN_BIT))
        self.assertEqual(kitpages.kit_ids(gd.sheet(0)), [])
        self.assertEqual(dp.set_own(gd, 0, "Cilla"), [])
        # Gerakis, a gladiator with a kit: kept with it
        gerakis = bytearray(sheet(5, (10, 0, 0)))
        gerakis[kitpages.KIT_BYTE] = 1
        gd = Gd(bytes(gerakis))
        dp.set_own(gd, 0, "Gerakis")
        self.assertEqual((kits.own_race(gd.sheet(0)), kitpages.kit_ids(gd.sheet(0))), (kits.HALF_GIANT, [kits.CHAMPION]))

    def test_once_and_only_while_new(self):
        done = set()
        self.assertTrue(self.ready(game.RULE_RESTRICT, done)[0])
        self.assertEqual(self.ready(game.RULE_RESTRICT, done)[0], [])
        self.assertEqual(self.ready(game.RULE_RESTRICT, new=False)[0], [])


class SpearHandTests(unittest.TestCase):
    """Gerakis's double spear to the right hand (the weapon hand), the long sword to the left."""

    def run_hands(self, right_type, left_type, cell=40):
        from dsloader import startgear
        def item(type_, slot):
            rec = bytearray(game.ITEM_SIZE)
            rec[game.ITEM_TYPE:game.ITEM_TYPE + 2] = type_.to_bytes(2, "little")
            rec[game.ITEM_SLOT] = slot
            return bytes(rec)
        worn = [(7, item(right_type, startgear.RIGHT), None), (9, item(left_type, startgear.LEFT), None)]
        slots = {7: startgear.RIGHT, 9: startgear.LEFT}
        gd = mock.Mock(_worn=lambda member: worn, item_name=lambda n: "Long Sword")
        place = lambda gd_, member, index, slot: slots.__setitem__(index, slot) or True
        with mock.patch("dsloader.pickpocket.place", side_effect=place), \
                mock.patch("dsloader.pickpocket.free_cell", return_value=cell), \
                mock.patch("dsloader.ring.Items"):
            lines = dp.spear_hand(gd, 0, "Gerakis")
        return slots, lines

    def test_swapped(self):
        from dsloader import startgear
        slots, lines = self.run_hands(0x01, game.DOUBLE_SPEAR_TYPE)
        self.assertEqual(slots, {7: startgear.LEFT, 9: startgear.RIGHT})
        self.assertEqual(lines, ["Gerakis's double spear goes to the right hand, the weapon hand, and the Long Sword to the left."])

    def test_left_alone(self):
        """Already in the right hand, or no double spear in the left (the club, without the half-giants' rule)."""
        from dsloader import startgear
        for right, left in ((game.DOUBLE_SPEAR_TYPE, 0x01), (0x01, dp.CLUB_TYPE)):
            slots, lines = self.run_hands(right, left)
            self.assertEqual((slots, lines), ({7: startgear.RIGHT, 9: startgear.LEFT}, []))


class ClubToSpearTests(unittest.TestCase):
    """Gerakis's club made a plain double spear, only with its weapon spec: a game begun with an older
    version gave him the gythka's, and keeps what it has."""

    def run_club(self, kinds):
        from dsloader import startgear
        club = bytearray(game.ITEM_SIZE)
        club[game.ITEM_TYPE] = dp.CLUB_TYPE
        club[game.ITEM_SLOT] = startgear.LEFT
        sheet_ = game.respecced(sheet(5, (10, 0, 0)), [dp.KIND[k] + 1 for k in kinds] + [0, 0])
        rec = bytearray(sheet(5, (10, 0, 0)))
        rec[game.SPEC_SLOTS:game.SPEC_SLOTS + len(sheet_)] = sheet_
        gd = mock.Mock(_worn=lambda member: [(7, bytes(club), None)], sheet=lambda member: bytes(rec))
        with mock.patch.object(game, "far_pointer", return_value=0):
            lines = dp.club_to_spear(gd, 0, "Gerakis")
        return lines, [c.args for c in gd.guest.write.call_args_list]

    def test_made(self):
        from dsloader import startgear
        lines, ((at, item),) = self.run_club(("long sword", "double spear"))
        self.assertEqual(lines, ["Gerakis carries a double spear in place of the club."])
        self.assertEqual((at, item[game.ITEM_TYPE], item[game.ITEM_PLUS], item[game.ITEM_SLOT]),
                         (7 * game.ITEM_SIZE, game.DOUBLE_SPEAR_TYPE, 0, startgear.LEFT))

    def test_an_older_games_left_alone(self):
        self.assertEqual(self.run_club(("long sword", "gythka")), ([], []))


class CillaFigureTests(unittest.TestCase):
    """Cilla, an elf, drawn with the elf woman's figure, not the half-elf woman's."""

    def record(self, figure, name=b"Cilla"):
        rec = bytearray(159)
        rec[0x32:0x32 + len(name) + 1] = name + b"\0"
        rec[dp.RDFF_FIGURE:dp.RDFF_FIGURE + 2] = figure.to_bytes(2, "little")
        return bytes(rec)

    def test_in_the_objects_file(self):
        game_ = {("RDFF", dp.CILLA_OBJECT): self.record(dp.HALF_ELF_WOMAN),
                 ("OJFF", dp.CILLA_OBJECT): bytes(12) + (2099).to_bytes(2, "little") + bytes(2),
                 ("OJFF", 305): bytes(12) + (2059).to_bytes(2, "little") + bytes(2)}
        copy = {**game_, ("OJFF", 305): bytes(12) + (2460).to_bytes(2, "little") + bytes(2)}
        out = dp.figure_chunks(game_, copy)
        self.assertEqual(out[("RDFF", dp.CILLA_OBJECT)][dp.RDFF_FIGURE], dp.ELF_WOMAN)
        self.assertEqual(out[("OJFF", dp.CILLA_OBJECT)][12:14], (2059).to_bytes(2, "little"))  # (the game's picture)
        self.assertEqual(dp.figure_chunks({("RDFF", dp.CILLA_OBJECT): self.record(dp.ELF_WOMAN)}), {})
        self.assertEqual(dp.figure_chunks({("RDFF", dp.CILLA_OBJECT): self.record(7, b"Other")}), {})
        self.assertEqual(dp.figure_chunks({}), {})

    def test_in_a_running_game(self):
        class Guest:
            def __init__(self):
                self.mem = bytearray(0x40000)

            def read(self, at, n):
                return bytes(self.mem[at:at + n])

            def write(self, at, data):
                self.mem[at:at + len(data)] = data

        class Gd(FakeGame):
            ds = 0x1000

            def __init__(self, party):
                super().__init__(party)
                self.guest = Guest()
                self.guest.write(self.ds * 16 + game.CREATURES_PTR, (0).to_bytes(2, "little") + (0x2000).to_bytes(2, "little"))
                self.base = 0x2000 * 16
                for m in range(len(party)):
                    self.guest.write(self.base + m * game.CREATURE_SIZE + dp.CREATURE_FIGURE, (dp.HALF_ELF_WOMAN).to_bytes(2, "little"))

            def creature(self, member):
                return self.guest.read(self.base + member * game.CREATURE_SIZE, game.CREATURE_SIZE)

        gd = Gd(DEFAULT)
        cilla = list(dp.PARTY).index("Cilla")
        self.assertTrue(dp.elf_figure(gd))
        self.assertEqual(gd.creature(cilla)[dp.CREATURE_FIGURE], dp.ELF_WOMAN)
        self.assertEqual(gd.creature(0)[dp.CREATURE_FIGURE], dp.HALF_ELF_WOMAN)  # (only hers)
        self.assertEqual(dp.elf_figure(gd), [])  # (once)


class SpellZeroTests(unittest.TestCase):
    def test_armor_is_a_spell(self):
        """Spell 0 (Armor) is one of the game's: named, levelled and listed."""
        self.assertEqual(game.SPELL_FIRST, 0)
        self.assertEqual(dp.KNOWN_STRIDE, 138)


if __name__ == "__main__":
    unittest.main()


class SequelPartyTests(unittest.TestCase):
    """Wake of the Ravager's own party (defaultparty.rav_ready) in the sequel's layout: their weapon specs,
    Terrannus's Crusader, each one's OWN_BIT, once; written to their sheets in memory."""

    def setUp(self):
        from dsloader import ravlog
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)

    def game(self, party):
        from dsloader import kitpages, ravager
        mem = bytearray(0x10000)
        sheets = 0x2000

        class Guest:
            def read(self, at, n):
                return bytes(mem[at:at + n])

            def write(self, at, data):
                mem[at:at + len(data)] = data

        class Gd:
            guest, ds = Guest(), 0
            def creature_name(self, member):
                return party[member][0] if member < len(party) else ""
            def sheet(self, member):
                return bytes(mem[sheets + member * game.SHEET_SIZE:sheets + (member + 1) * game.SHEET_SIZE])
            def max_spell_slots(self, member, bit, level):  # (a stand-in: the rules' count is test_slots')
                return 3 if bit == 2 and level <= 4 and any(1 <= c <= 8 for c in party[member][2]) else 0
            clock, place = 48, 0x32  # (a game just begun: Tyr, the opening talk's clock)
            def game_time(self):
                return self.clock
            def region(self):
                return self.place
            def creature(self, member):
                rec = bytearray(game.CREATURE_SIZE)
                rec[game.CREATURE_SHEET_INDEX:game.CREATURE_SHEET_INDEX + 2] = member.to_bytes(2, "little")
                return bytes(rec)
        for m, (name, race, classes, byte) in enumerate(party):
            at = sheets + m * game.SHEET_SIZE
            mem[at + game.SHEET_RACE] = race
            mem[at + game.SHEET_CLASSES:at + game.SHEET_CLASSES + 3] = bytes(classes)
            mem[at + game.SHEET_LEVELS:at + game.SHEET_LEVELS + 3] = bytes(7 if c else 0 for c in classes)
            mem[at + kitpages.KIT_BYTE] = byte
        return Gd()

    def test_ready(self):
        from dsloader import kitpages, kits
        party = [("Ar'Anda", 3, (11, 12, 17), 0), ("Terrannus", 1, (2, 0, 0), 0xFF), ("Thy'rokh", 8, (9, 7, 0), 0),
                 ("Gerakis", 5, (10, 0, 0), 0)]
        with mock.patch.object(game, "table_pointer", return_value=0x2000):
            gd = self.game(party)
            priest = lambda m: gd.guest.read(game.SLOTS_LEFT["Priest"] + m * game.SLOTS_STRIDE + 1, 5)
            gd.guest.write(game.SLOTS_LEFT["Priest"] + 2 * game.SLOTS_STRIDE + 1, bytes((3, 2, 3, 1)))  # (spent)
            lines = dp.rav_ready(gd, game.RULE_KITS | game.RULE_SPECIALIZE)
            # (a game just begun: every slot there, as Shattered Lands' party starts; Thy'rokh's spent ones too)
            self.assertEqual([priest(m) for m in (1, 2)], [bytes((3, 3, 3, 3, 0))] * 2)
            self.assertEqual(len(lines), 7)
            self.assertEqual([line for line in lines if "long sword" in line],  # (Terrannus's is his Crusader's)
                             ["Terrannus has weapon expertise with the long sword.",
                              "Gerakis specializes in the long sword and the double spear and the trikal."])
            names = lambda m: [specialize.KINDS[k - 1] for k in game.spec_kinds(gd.sheet(m)) if k]
            self.assertEqual([names(m) for m in range(4)], [[], ["long sword"], ["gythka"], ["long sword", "double spear", "trikal"]])
            self.assertEqual(kitpages.kit_ids(gd.sheet(1)), [kits.CRUSADER])
            self.assertEqual([kits.own_features(gd.sheet(m)) for m in range(4)],
                             [kits.OWN_LIGHT_CAST, (), kits.OWN_WARDEN, ("Wild Fighting",)])
            self.assertTrue(kits.own_light_cast(gd.sheet(0)))
            self.assertEqual(kits.own_warden_level(gd.sheet(2)), 7)
            self.assertEqual(dp.rav_ready(gd, game.RULE_KITS | game.RULE_SPECIALIZE), [])  # (once)
            gd.guest.write(game.SLOTS_LEFT["Priest"] + 2 * game.SLOTS_STRIDE + 1, bytes((2,)))  # (a cast after)
            self.assertEqual(dp.rav_ready(gd, game.RULE_KITS | game.RULE_SPECIALIZE), [])
            self.assertEqual(priest(2)[0], 2)  # (not filled again: only as the game begins)
            self.assertEqual(len(dp.rav_ranges(gd)), 16)
            later = self.game(party)  # (a saved game further on, the rules just switched on: SL's party's way)
            later.clock = 7200
            later.guest.write(game.SLOTS_LEFT["Priest"] + 2 * game.SLOTS_STRIDE + 1, bytes((1, 2, 3, 1)))
            self.assertEqual(len(dp.rav_ready(later, game.RULE_KITS | game.RULE_SPECIALIZE)), 7)
            left = lambda g: g.guest.read(game.SLOTS_LEFT["Priest"] + 2 * game.SLOTS_STRIDE + 1, 4)
            self.assertEqual(left(later), bytes((1, 2, 3, 1)))  # (made ready, the slots left as they were)
            later = self.game(party)
            later.place = 0x33  # (elsewhere than Tyr, however young)
            later.guest.write(game.SLOTS_LEFT["Priest"] + 2 * game.SLOTS_STRIDE + 1, bytes((1, 2, 3, 1)))
            dp.rav_ready(later, game.RULE_KITS | game.RULE_SPECIALIZE)
            self.assertEqual(left(later), bytes((1, 2, 3, 1)))
            other = self.game([("Terrannus", 1, (11, 0, 0), 0), ("Gerakis", 1, (10, 0, 0), 0)])  # (not them)
            self.assertEqual(dp.rav_ready(other, game.RULE_KITS | game.RULE_SPECIALIZE), [])


class SequelBladeTests(unittest.TestCase):
    """Ar'Anda's Longsword +1, which her psionicist class may not use, made Shadowseeker (defaultparty.rav_blades,
    the user's choice, 2026-12-04), in the hand that held it; anyone who may use the sword keeps it."""

    def setUp(self):
        from dsloader import ravlog
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)

    def game(self, name, race, classes, flags, slot=10, picture=-633):
        mem = bytearray(0x10000)
        types, items = 0x4000, 0x8000

        def record(flags_, material, mask):
            r = bytearray(game.ITEM_TYPE_SIZE)
            r[0], r[8] = flags_, material
            r[0x10:0x12] = mask.to_bytes(2, "little")
            return bytes(r)
        mem[types + 97 * game.ITEM_TYPE_SIZE:types + 98 * game.ITEM_TYPE_SIZE] = record(0x01, 0x04, 0x1672)
        sword = bytearray(game.ITEM_SIZE)
        struct.pack_into("<hH", sword, 0, picture, 1)
        struct.pack_into("<H", sword, 6, 30000)
        struct.pack_into("<H", sword, game.ITEM_TYPE, 97)
        sword[game.ITEM_SLOT] = slot
        struct.pack_into("<H", sword, game.ITEM_NAME, 26)
        sword[game.ITEM_PLUS] = 1
        mem[items + 5 * game.ITEM_SIZE:items + 6 * game.ITEM_SIZE] = sword
        s = bytearray(game.SHEET_SIZE)
        s[game.SHEET_RACE] = race
        s[game.SHEET_CLASSES:game.SHEET_CLASSES + 3] = bytes(classes)
        s[game.SHEET_FLAGS:game.SHEET_FLAGS + 2] = flags.to_bytes(2, "little")

        class Guest:
            def read(self, at, n):
                return bytes(mem[at:at + n])

            def write(self, at, data):
                mem[at:at + len(data)] = data

        class Gd:
            guest, ds, load_seg = Guest(), 0, 0x100 - game.EFFECTS_SEG  # (the effects at 0x1000 + EFFECTS_OFF)
            def creature_name(self, member):
                return name if member == 0 else ""
            def sheet(self, member):
                return bytes(s) if member == 0 else b""
            def _worn(self, member):
                return [(5, bytes(mem[items + 5 * game.ITEM_SIZE:items + 6 * game.ITEM_SIZE]), None)] if member == 0 else []
        pointers = {game.ITEM_TYPES_PTR: types, game.ITEMS_PTR: items}
        patch = mock.patch.object(game, "far_pointer", side_effect=lambda guest, ds, at: pointers[at])
        patch.start()
        self.addCleanup(patch.stop)
        gd = Gd()
        gd.item = lambda: bytes(mem[items + 5 * game.ITEM_SIZE:items + 6 * game.ITEM_SIZE])
        return gd

    def test_ar_anda_gets_shadowseeker(self):
        gd = self.game("Ar'Anda", 3, (11, 12, 17), 0x580)
        before = gd.item()
        due = dp.rav_blades_due(gd)
        self.assertEqual([(m, i) for m, i, _ in due], [(0, 5)])
        self.assertEqual(dp.rav_blades(gd, due),
                         ["Ar'Anda has Shadowseeker in place of the Longsword +1: a psionicist may not use a long sword"])
        after = gd.item()
        self.assertEqual(-struct.unpack_from("<h", after)[0], 22448)
        self.assertEqual(struct.unpack_from("<H", after, game.ITEM_TYPE)[0], 102)  # (the mod's short sword, Kurzak's)
        self.assertEqual(struct.unpack_from("<H", after, game.ITEM_NAME)[0], 261)  # ("Shadowseeker")
        self.assertEqual((after[game.ITEM_PLUS], struct.unpack_from("<H", after, 0x10)[0]), (1, 14))  # (+1, Detect Invisible)
        self.assertEqual((after[game.ITEM_SLOT], after[game.ITEM_NEXT:game.ITEM_NEXT + 2]),
                         (before[game.ITEM_SLOT], before[game.ITEM_NEXT:game.ITEM_NEXT + 2]))  # (the same hand, list)
        self.assertEqual(dp.rav_blades_due(gd), [])  # (once)
        # (its power on her as the game puts it on when the sword is readied: Detect Invisible, effect 25)
        table, count_at = dp.rav_effects_at(gd)
        self.assertEqual(gd.guest.read(count_at, 2), b"\x01\x00")
        self.assertEqual(gd.guest.read(table, 10).hex(), "000000000d0019000f00")  # (as the game's, seen 2026-12-04)
        self.assertFalse(dp.rav_blade_power(gd, 0))  # (not twice)
        self.assertEqual(gd.guest.read(count_at, 2), b"\x01\x00")

    def test_full_effect_table(self):
        """Issue #577: with the game's 192 effects in play, no record is written past the table (the game's limit,
        game.EFFECTS_MAX); she keeps the Longsword +1 and the next load tries again."""
        gd = self.game("Ar'Anda", 3, (11, 12, 17), 0x580)
        table, count_at = dp.rav_effects_at(gd)
        gd.guest.write(count_at, struct.pack("<h", game.EFFECTS_MAX))
        sentinel = bytes(range(0xA0, 0xAA))
        past = table + game.EFFECTS_MAX * dp.EFFECT_SIZE
        gd.guest.write(past, sentinel)
        before = gd.item()
        self.assertEqual(dp.rav_blade_ranges(gd), [])
        self.assertIsNone(dp.rav_blade_power(gd, 0))
        self.assertEqual(dp.rav_blades(gd, dp.rav_blades_due(gd)),
                         ["Ar'Anda keeps the Longsword +1 for now: no room for Shadowseeker's Detect Invisible "
                          "among the game's effects"])
        self.assertEqual(gd.guest.read(count_at, 2), struct.pack("<h", game.EFFECTS_MAX))
        self.assertEqual(gd.guest.read(past, dp.EFFECT_SIZE), sentinel)
        self.assertEqual(gd.item(), before)
        self.assertEqual(len(dp.rav_blades_due(gd)), 1)  # (still due: retried at the next load)
        # (a slot free at the next load: the table's last record hers, the sword made over, the sentinel kept)
        gd.guest.write(count_at, struct.pack("<h", game.EFFECTS_MAX - 1))
        self.assertEqual(dp.rav_blade_ranges(gd)[1], (past - dp.EFFECT_SIZE, dp.EFFECT_SIZE))
        self.assertEqual(len(dp.rav_blades(gd, dp.rav_blades_due(gd))), 1)
        self.assertEqual(dp.rav_blades_due(gd), [])
        self.assertEqual(gd.guest.read(count_at, 2), struct.pack("<h", game.EFFECTS_MAX))
        self.assertEqual(gd.guest.read(past, dp.EFFECT_SIZE), sentinel)
        self.assertFalse(dp.rav_blade_power(gd, 0))  # (a full table already holding her power: nothing to add)
        for bad in (-1, game.EFFECTS_MAX + 1):
            gd.guest.write(count_at, struct.pack("<h", bad))
            self.assertIsNone(dp.rav_blade_power(gd, 0))
            self.assertEqual(dp.rav_blade_ranges(gd), [])

    def test_effects_max_both_games(self):
        """game.EFFECTS_MAX is the effect table's room in both games (the sequel's layout keeps it); with the
        player's files (DSUN_SL, DSUN_WOTR), each game's own CMP [count],0C0h is where game.py says."""
        from dsloader import ravlog
        self.assertEqual(game.EFFECTS_MAX, 192)
        ravlog.restore_layout()
        self.assertEqual(game.EFFECTS_MAX, 192)
        sl_count = game.EFFECT_COUNT
        ravlog.apply_layout()
        checks = ((os.environ.get("DSUN_SL"), sl_count, (0x76409, 0x76465)),
                  (os.environ.get("DSUN_WOTR"), game.EFFECT_COUNT, (0x7F987,)))
        for folder, count_at, sites in checks:
            if not folder:
                continue
            with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
                exe = f.read()
            for at in sites:
                with self.subTest(folder=folder, at=hex(at)):  # (CMP WORD [count],imm16)
                    self.assertEqual(exe[at:at + 6], b"\x81\x3e" + struct.pack("<HH", count_at, game.EFFECTS_MAX))

    def test_left_alone(self):
        """A sword its holder may use (a fighter's), one in the backpack, another long sword, or someone who isn't
        the sequel's own Ar'Anda: kept."""
        for args, kw in ((("Gerakis", 5, (10, 0, 0), 0x40), {}),
                         (("Ar'Anda", 3, (11, 12, 17), 0x580), {"slot": 0x0E}),
                         (("Ar'Anda", 3, (11, 12, 17), 0x580), {"picture": -603}),
                         (("Ar'Anda", 3, (11, 17, 0), 0x480), {})):
            with self.subTest(args=args, kw=kw):
                self.assertEqual(dp.rav_blades_due(self.game(*args, **kw)), [])

    def test_shadowseeker_hers(self):
        """Ar'Anda may use Shadowseeker: the mod's short sword type's classes (Kurzak's) and her classes' rules."""
        from dsloader import npcitems, restrict
        from test_restrict import sheet
        record = bytes.fromhex(npcitems.TYPES[0]) if isinstance(npcitems.TYPES[0], str) else npcitems.TYPES[0]
        blade_type = struct.unpack_from("<H", dp.RAV_BLADE, game.ITEM_TYPE)[0]
        self.assertEqual(blade_type, 102)  # (the sequel's number for it: ravager.mod_type)
        self.assertTrue(restrict.usable(sheet(11, 12, 17), blade_type, record))


class BladesFreshTests(unittest.TestCase):
    """RavDiceLog._party_pass looks at Ar'Anda's Longsword +1 again with the item gate held: one she moved into a
    backpack list during the stillness wait (the free heads and count as they were) is not made over from the record
    read before, its old slot and link written back, nor her Detect Invisible given (Codex's #856)."""

    def test_moved_during_the_wait_left_alone(self):
        import contextlib
        import time
        from dsloader import dicelog, itemgate, ravlog
        log = ravlog.RavDiceLog.__new__(ravlog.RavDiceLog)
        stale = [(1, 5, b"\x00" * game.ITEM_SIZE)]
        moved = []

        class Gd:
            rules = 0
            def in_combat(self): return False
        log.game, log.tsr_hdr, log._settings = Gd(), 0x1000, {"new_items": True}
        log._party_changed_at = time.monotonic() - dicelog.LOAD_SETTLE - 1
        log._items_still = lambda: moved.append(True) or True  # (the wait: she moves the sword in it)
        log._items_writable = contextlib.nullcontext
        held = []
        due = lambda gd: [] if moved else stale
        with mock.patch.object(dp, "rav_hands_due", lambda gd: []), \
                mock.patch.object(dp, "rav_blades_due", due), \
                mock.patch.object(dp, "rav_blades", lambda gd, blades: [f"made {len(blades)}"] if blades else []), \
                mock.patch.object(dp, "rav_hands", lambda gd, members: []), \
                mock.patch.object(itemgate, "hold", lambda gd: held.append(True)), \
                mock.patch.object(itemgate, "release", lambda gd: None):
            self.assertEqual(log._party_pass(), [])
        self.assertEqual(held, [True])
        self.assertEqual(log._hands_at, log._party_changed_at)
