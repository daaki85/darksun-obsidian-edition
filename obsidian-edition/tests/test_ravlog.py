"""The dice log for Wake of the Ravager (dsloader.ravlog): the layout profile it swaps in (and back),
the item type records served in Shattered Lands' layout, the read-only view of the game's memory, and
the sequel's item names."""
import os
import struct
import types
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import aging, combatlog, tyrcalendar, defilerscrolls, dicelog, game, itemwatch, kits, ravager, ravhigh, ravlog, ravspells, tracker  # noqa: E402


class AreaNameTests(unittest.TestCase):
    def test_creature_spellings(self):
        gd = object.__new__(ravlog.RavGameData)
        with mock.patch.object(gd, "mislead_caster", return_value=None), mock.patch.object(
                game.GameData, "creature_name", side_effect=["Mindflayer", "Int.Devourer", "Mindflayer"]):
            self.assertEqual(gd.creature_name(5), "Mind Flayer")
            self.assertEqual(gd.creature_name(6), "Int. Devourer")
            self.assertEqual(gd.creature_name(0), "Mindflayer")

    def test_wake_names_write_only_to_the_helper_table(self):
        from dsloader import areaitems
        log = mock.Mock(tsr_hdr=1234, game=None)
        log._tail_at.return_value = 0x34567
        log.guest.read.return_value = struct.pack("<H", ravager.NAME_STORAGE_ROWS)
        book = {"active": {"4601": {"name": "Device", "slot": 1}}}
        with mock.patch.object(areaitems, "read", return_value=book), mock.patch.object(
                ravager, "read_added", return_value={}):
            ravlog.RavDiceLog._write_item_names(log)
        expected = bytearray(ravager.item_names())
        start = (ravager.RAV_NAMES_FIRST - 2 - ravager.NAMES_GAME) * ravager.NAME_KEPT
        expected[start:start+6] = b"Device"
        log.guest.guest.write.assert_called_once_with(0x34567, bytes(expected))


class FakeGuest:
    def __init__(self, size=0x110000):
        self.mem = bytearray(size)
        self.writes = 0

    def read(self, addr, size):
        return bytes(self.mem[addr:addr + size])

    def write(self, addr, data):
        self.writes += 1
        self.mem[addr:addr + len(data)] = data


class ProfileTests(unittest.TestCase):
    def tearDown(self):
        ravlog.restore_layout()

    def test_mod_bytes(self):
        """The kit byte and the second sphere / new spells byte at the sequel's +3Dh and +3Fh (SL's +43h,
        +45h) while the layout is on, in game, kitpages and kits alike; Shattered Lands' back after."""
        from dsloader import kitpages
        layout = ravlog.layout()
        self.assertEqual((layout["KIT_SHEET"], layout["KIT_BYTE"], layout["NEW_KNOWN_SHEET"], layout["SPHERE2"]),
                         (0x3D, 0x3D, 0x3F, 0x3F))
        self.assertEqual(layout["NEW_KNOWN"][ravspells.FRIENDS], (0x3D, 0x80))  # (the sequel's numbers, 320-325)
        self.assertEqual(layout["NEW_KNOWN"][ravspells.FOG], (0x3F, 0x40))
        self.assertEqual((layout["GRACE_SPELL"], layout["FRIENDS_EFFECT"]), (320, 116))
        sl = (game.KIT_SHEET, game.NEW_KNOWN_SHEET, kitpages.KIT_BYTE, kits.SPHERE2, dict(game.NEW_KNOWN))
        ravlog.apply_layout()
        self.assertEqual((game.KIT_SHEET, game.NEW_KNOWN_SHEET, kitpages.KIT_BYTE, kits.SPHERE2), (0x3D, 0x3F, 0x3D, 0x3F))
        ravlog.restore_layout()
        self.assertEqual((game.KIT_SHEET, game.NEW_KNOWN_SHEET, kitpages.KIT_BYTE, kits.SPHERE2, game.NEW_KNOWN), sl)

    def test_kits_read_from_a_sequel_sheet(self):
        """A transferred sheet (SL's through ravtransfer.sheet) reads the same kits, sphere, own feature
        and new spells under the sequel's layout as the SL sheet does under SL's."""
        from dsloader import kitpages, ravtransfer
        sl = bytearray(game.SHEET_SIZE)
        sl[game.SHEET_RACE], sl[game.SHEET_CLASSES], sl[game.SHEET_LEVELS] = 3, 11, 7  # (an elf preserver)
        sl[0x43] = kitpages.KIT_IDS["Battle Mage"] % 4  # (the class's second kit)
        sl[0x45] = 0x40 | 3  # (Fogbolt known; a second sphere's bits, an Elementalist's only)
        sl[0x42], sl[0x44] = 0x2A, 0x2B  # (the sounds)
        want = (kitpages.kit_names(bytes(sl)), kits.second_sphere(kits.ELEMENTALIST, bytes(sl)),
                game.knows_new_spell(bytes(sl), game.FOG_SPELL), kitpages.kit_level(bytes(sl), kitpages.KIT_IDS["Battle Mage"]))
        self.assertEqual(want, (["Battle Mage"], 2, True, 7))
        wotr = ravtransfer.sheet(bytes(sl))
        ravlog.apply_layout()
        try:
            got = (kitpages.kit_names(wotr), kits.second_sphere(kits.ELEMENTALIST, wotr),
                   game.knows_new_spell(wotr, game.FOG_SPELL), kitpages.kit_level(wotr, kitpages.KIT_IDS["Battle Mage"]))
            self.assertEqual(got, want)
            self.assertEqual((wotr[0x3C], wotr[0x3E]), (0x2A, 0x2B))
        finally:
            ravlog.restore_layout()

    def test_layout_maps_record_fields(self):
        layout = ravlog.layout()
        self.assertEqual(layout["CREATURE_NAME"], 0x21)
        self.assertEqual(layout["CREATURE_THAC0"], 0x16)
        self.assertEqual(layout["SHEET_LEVELS"], 0x1E)
        self.assertEqual(layout["ITEM_PLUS"], 0x16)
        self.assertEqual(layout["CREATURE_SIZE"], ravager.CREATURE_SIZE)
        self.assertEqual(layout["AC_ARMOUR_LOCAL"], -4)
        self.assertEqual(layout["SHEET_AGE"], 0x41)  # (its own byte in the sequel: AGE_PLAIN)
        self.assertNotIn("SHEET_FLAG_RANGER", layout)  # (a flag, not an offset)

    def test_apply_and_restore(self):
        sl = (game.CREATURE_NAME, game.DGROUP, dicelog.HDR_SIG, game.CREATURE_THAC0)
        self.assertGreater(ravlog.apply_layout(), 0)
        self.assertEqual((game.CREATURE_NAME, game.DGROUP, dicelog.HDR_SIG, game.CREATURE_THAC0),
                         (0x21, ravager.DGROUP, ravlog.HDR_SIG, 0x16))  # (dicelog's imported copy too)
        self.assertEqual(ravlog.apply_layout(), 0)  # (once)
        ravlog.restore_layout()
        self.assertEqual((game.CREATURE_NAME, game.DGROUP, dicelog.HDR_SIG, game.CREATURE_THAC0), sl)

    def test_weapon_specs_in_the_loaders_bytes(self):
        """The sequel's +14h..+17h are other fields (DEX 16 once read as a staff sling's spec, "+2
        specialized"): the specs and the roll are read at +42h (the Loader's 48h sheet), the age at +41h,
        and none for a sheet of the game's own (0 there); a respec writes the three bytes alone."""
        sheet = bytearray(ravager.SHEET_SIZE); sheet[0x14:0x18] = bytes((5, 18, 16, 15))
        self.assertEqual(game.spec_kinds(bytes(sheet)), bytes((5, 18, 16, 15)))
        ravlog.apply_layout()
        self.assertEqual((game.SPEC_SLOTS, game.SHEET_AGE), (0x42, 0x41))
        self.assertEqual((game.spec_kinds(bytes(sheet)), game.sheet_roll(bytes(sheet))), (bytes(8), None))
        sheet[0x41], sheet[0x42:0x45] = 7, game.packed_specs([4, 2], 0, 11)[:3]
        self.assertEqual((game.spec_kinds(bytes(sheet)), game.sheet_roll(bytes(sheet)), game.sheet_age(bytes(sheet))),
                         (bytes((4, 2, 0, 0, 0, 0, 0, 0)), 11, 7))
        new = game.with_specs(bytes(sheet), [1])
        self.assertEqual((len(new), new[:0x42], new[0x45:]), (ravager.SHEET_SIZE, bytes(sheet[:0x42]), bytes(3)))
        self.assertEqual((game.spec_kinds(new), game.sheet_roll(new), new[0x41]), (bytes((1, 0, 0, 0, 0, 0, 0, 0)), 11, 7))
        self.assertEqual(len(game.respecced(bytes(sheet), [1])), 3)
        # four more past SL's levels (a gladiator's 5th to 8th: the owner's 2026-11-26), 5 bits each at +45h..+47h,
        # as DSCLOG2's SPEC_SET_MORE writes them; the packed three and the roll untouched
        more = game.with_spec_more(game.with_spec_more(bytes(sheet), 4, 22), 7, 9)
        self.assertEqual((more[0x45:0x48], more[:0x45]), (bytes((0x16, 0x80, 0x04)), bytes(sheet[:0x45])))
        self.assertEqual(game.spec_kinds(more), bytes((4, 2, 0, 0, 22, 0, 0, 9)))
        self.assertEqual((game.sheet_roll(more), game.sheet_age(more)), (11, 7))

    def test_size_rule_takes_the_sequels_tables(self):
        from dsloader import sizes
        sl = (sizes.TABLE, sizes.SPELLS, sizes.SHILLELAGH_TYPE, sizes.HAMMER_TYPE)
        ravlog.apply_layout()
        try:
            self.assertEqual((sizes.SHILLELAGH_TYPE, sizes.HAMMER_TYPE), (90, 95))  # (as DSCLOG2's)
            self.assertIs(sizes.SPELLS, sizes.RAV_SPELLS)
            self.assertTrue(sizes.large_by_table("Giant Skeleton", 0))
            self.assertFalse(sizes.large_by_table("Draxan", 1))  # (a people's size is its race's)
        finally:
            ravlog.restore_layout()
        self.assertEqual((sizes.TABLE, sizes.SPELLS, sizes.SHILLELAGH_TYPE, sizes.HAMMER_TYPE), sl)

    def test_psionic_powers_by_the_sequels_numbers(self):
        # (DSCLOG2's records name a power from 0: the sequel's powers start at 0EBh, Cellular Adjustment 248)
        self.assertEqual(ravlog.RavGameData.psionic_first, 0xEB)
        self.assertEqual(game.GameData.psionic_first, game.PSIONIC_FIRST)

    def test_magic_resistance_reads_the_sequels_effects(self):
        # (Low Magic Res. 61 and Mind Barred 64 in the sequel's list, as its routine at 84AB5h tests them)
        ravlog.apply_layout()
        try:
            self.assertEqual((game.LOW_RESISTANCE_EFFECT, game.MIND_BAR_EFFECT), (61, 64))
        finally:
            ravlog.restore_layout()
        self.assertEqual((game.LOW_RESISTANCE_EFFECT, game.MIND_BAR_EFFECT), (31, 32))


class TypeTests(unittest.TestCase):
    def test_sl_type(self):
        """The sequel's type 18 and SL's type 1 (the same weapon): the fields from +8 on line up."""
        wotr = bytes.fromhex("0a2000fa400c1104080100407b1700")
        sl = ravlog.sl_type(wotr)
        self.assertEqual(len(sl), game.ITEM_TYPE_SIZE)
        self.assertEqual(sl[0], 0x0A)
        self.assertEqual(sl[2], 0x20)
        self.assertEqual(sl[6], 0xFA)
        self.assertEqual(sl[0x0B:0x10], bytes.fromhex("0408010040"))  # rate, sides, count, bonus, flags
        self.assertEqual(sl[0x10:0x13], bytes.fromhex("7b1700"))

    def test_view_serves_types_in_sl_layout(self):
        g = FakeGuest()
        ds = 0x4982
        base = 0x72B94
        struct.pack_into("<HH", g.mem, ds * 16 + ravlog.ADDRESSES["ITEM_TYPES_PTR"], base & 0xF, base >> 4)
        for k in range(3):
            g.mem[base + k * 15:base + (k + 1) * 15] = bytes([k + 1]) + bytes(range(2, 16))
        view = ravlog.ReadOnlyGuest(g)
        view.ds = ds
        two = view.read(base + 2 * game.ITEM_TYPE_SIZE, game.ITEM_TYPE_SIZE)
        self.assertEqual(two, ravlog.sl_type(bytes([3]) + bytes(range(2, 16))))
        across = view.read(base + game.ITEM_TYPE_SIZE - 2, 4)  # (a read across two records)
        self.assertEqual(across, ravlog.sl_type(bytes([1]) + bytes(range(2, 16)))[-2:] +
                         ravlog.sl_type(bytes([2]) + bytes(range(2, 16)))[:2])
        self.assertEqual(view.read(0x500, 2), bytes(2))  # (elsewhere: the memory as it is)

    def test_a_window_reads_the_types_without_the_log(self):
        """The window of a second Loader, whose dice log never attaches (another Loader follows the game), reads the
        sequel's item types in Shattered Lands' layout too: the armor worn was read as none, #2100."""
        try:
            from dsloader import viewer
        except ImportError:
            self.skipTest("needs tkinter")
        g = FakeGuest()
        ds, base = 0x4982, 0x72B94
        struct.pack_into("<HH", g.mem, ds * 16 + ravlog.ADDRESSES["ITEM_TYPES_PTR"], base & 0xF, base >> 4)
        record = bytes(range(1, 16))
        g.mem[base:base + 15] = record
        self.addCleanup(ravlog.restore_layout)
        log = ravlog.RavDiceLog(g)
        window = types.SimpleNamespace(dice=log, ds=ds, guest=g, _rules=lambda: 0)
        self.assertFalse(log.attached)
        data = viewer.Viewer._game_data(window)
        self.assertEqual(data.guest.read(base, game.ITEM_TYPE_SIZE), ravlog.sl_type(record))
        self.assertEqual(g.writes, 0)

    def test_view_drops_writes(self):
        g = FakeGuest()
        view = ravlog.ReadOnlyGuest(g)
        view.write(0x100, b"\x01")
        self.assertEqual((g.writes, view.dropped, g.mem[0x100]), (0, 1, 0))

    def test_view_writes_only_where_writable(self):
        g = FakeGuest()
        view = ravlog.ReadOnlyGuest(g)
        view.writable = [(0x200, 0x10)]
        view.write(0x208, b"\x01\x02")
        view.write(0x20F, b"\x01\x02")  # (past the end: dropped whole)
        self.assertEqual((g.writes, view.dropped, g.mem[0x208:0x20A], g.mem[0x20F]), (1, 1, b"\x01\x02", 0))


class WindowTests(unittest.TestCase):
    def tearDown(self):
        ravlog.restore_layout()

    def test_window_layout(self):
        """The party tabs' layout for the sequel, made from Shattered Lands' (layouts/shattered_lands.json)."""
        import json
        from dsloader import layout
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layouts", "shattered_lands.json")
        sl = json.load(open(path))
        raw = ravlog.window_layout(sl)
        lay = layout.Layout(raw)
        self.assertEqual((lay.name.offset, lay.records["creature"].stride, lay.records["sheet"].stride),
                         (0x21, ravager.CREATURE_SIZE, ravager.SHEET_SIZE))
        fields = {f.label: f for f in lay.fields}
        self.assertEqual((fields["THAC0"].offset, fields["Gender"].offset, fields["Level 1"].offset,
                          fields["Save: Spell"].offset), (0x16, 0x13, 0x1E, 0x35))
        self.assertEqual((fields["STR"].base.record, fields["STR"].base.offset), ("sheet", 0x15))
        self.assertEqual(lay.records["sheet"].link.match, [(0x15, 0x19, 6), (0x0E, 0x06, 2)])
        self.assertEqual(json.load(open(path)), sl)  # (Shattered Lands' left as it was)

    def test_profile_slots_and_thief_table(self):
        ravlog.apply_layout()
        self.assertEqual(game.SLOTS_LEFT, {"Wizard": 0x4469, "Priest": 0x4474})
        self.assertEqual((game.SLOTS_STRIDE, game.THIEF_TABLE_SEG, game.THIEF_DEX_LOW, game.THIEF_PENALTY_LIST),
                         (0x22, 0x449B, 0xA0, 0xE0))

    def test_item_attacks_named(self):
        """Items saving against acid: the sequel's powers that can destroy an item, named in the dice log
        (Crystal Brittle 103, the monsters' touches 275, 283, 284) in place of SL's 178, 186, 187."""
        ravlog.apply_layout()
        try:
            self.assertEqual(game.ITEM_ATTACKS[103], "Crystal Brittle")
            self.assertEqual(sorted(game.ITEM_ATTACKS), [103, 275, 283, 284])
            self.assertEqual(game.RULES_ALWAYS & ravager.RULES_PORTED & game.RULE_ITEM_SAVES, game.RULE_ITEM_SAVES)
        finally:
            ravlog.restore_layout()
        self.assertEqual(sorted(game.ITEM_ATTACKS), [game.ACID, game.TOUCH_ARMOUR, game.TOUCH_WEAPON])

    def test_multiclass_hp_ported(self):
        """Multiclass hit points: the rule's bit passed to DSCLOG2, and the dice log reading the sequel's
        hit point table (SL's bytes at the load + 45BEh) for CON's bonus."""
        self.assertEqual(ravager.RULES_PORTED & game.RULE_MULTI_HP, game.RULE_MULTI_HP)
        ravlog.apply_layout()
        try:
            self.assertEqual(game.LEVEL_HP_SEG, 0x45BE)
        finally:
            ravlog.restore_layout()
        self.assertEqual(game.LEVEL_HP_SEG, 0x40B1)

    def test_adnd_tables_ported(self):
        """AD&D's class tables: the rule's bit passed to DSCLOG2, and the slots the dice log counts
        AD&D's to 20th level with it (tables.rav_slots), the game's own rule without."""
        self.assertEqual(ravager.RULES_PORTED & game.RULE_ADND_TABLES, game.RULE_ADND_TABLES)
        data = ravlog.RavGameData.__new__(ravlog.RavGameData)
        data.rules = game.RULE_ADND_TABLES
        self.assertEqual([data.adnd_slots(11, 16, s) for s in range(1, 10)], [5, 5, 5, 5, 5, 3, 2, 1, 0])
        self.assertEqual(data.adnd_slots(5, 12, 3), 5)
        self.assertEqual([data.adnd_slots(13, 12, s) for s in (1, 2, 3)], [2, 2, 1])  # (a ranger's AD&D's)
        self.assertEqual(data.adnd_slots(5, 16, 1), 6)  # (a druid's 15th's past it)
        self.assertIsNone(data.adnd_slots(17, 12, 1))  # (a thief has none)
        data.rules = 0
        self.assertIsNone(data.adnd_slots(11, 16, 1))

    def test_con_ported(self):
        """CON as in AD&D: the rule's bit passed to DSCLOG2 (REGEN_SITE, CON_SAVE)."""
        self.assertEqual(ravager.RULES_PORTED & game.RULE_CON, game.RULE_CON)

    def test_class_magic_served(self):
        view = ravlog.ReadOnlyGuest(FakeGuest())
        magic = view.read(ravlog.CLASS_MAGIC_AT, 4 * 20)
        self.assertEqual([magic[c * 4] for c in (1, 8, 9, 10, 11, 12, 13, 17, 18, 19)],
                         [2, 2, 0, 0, 1, 0, 2, 0, 1, 2])  # (18 and 19 the sequel's new classes)


class AbilityCheckTests(unittest.TestCase):
    """An ability check's line in the sequel (DiceLog._check): the routine is Shattered Lands' (the same code
    after its d20, dicelog.CHECK_SITE), but it reads the difficulty's modifier in its data segment
    ("mov al,[si+1943h]"), where SL has a segment of its own for the table (dicelog.CHECK_MODS)."""
    LOAD, CREATURES = 0x200, 0x60000

    def tearDown(self):
        ravlog.restore_layout()

    def test_the_modifier_is_read_from_the_sequels_table(self):
        g = FakeGuest()
        log = ravlog.RavDiceLog(g)  # (the sequel's layout from here)
        ds = self.LOAD + ravager.DGROUP
        log.rand_addr = self.LOAD * 16 + dicelog.RAND_IP
        struct.pack_into("<HH", g.mem, ds * 16 + game.CREATURES_PTR, 0, self.CREATURES >> 4)
        g.mem[self.CREATURES + game.CREATURE_ABILITIES] = 18  # (STR)
        g.mem[self.CREATURES + game.CREATURE_NAME:self.CREATURES + game.CREATURE_NAME + 7] = b"Gerakis"
        g.mem[ds * 16 + 0x1943 + 2] = 0xFB  # (the sequel's table, a hard check's: -5)
        g.mem[(self.LOAD + 0x3971) * 16 + 4 + 2] = 3  # (where SL's table would be: the sequel's code there)
        log.game = ravlog.RavGameData(log.guest, ds, 0)
        record = bytearray(dicelog.Entry.SIZE)
        struct.pack_into("<H", record, 6, 19661)  # (rand() for a d20 of 13)
        struct.pack_into("<3H", record, 20, 0, 2, 0)  # ([BP+6] the creature, [BP+8] the difficulty, [BP+0Ah] STR)
        record[104:104 + len(dicelog.CHECK_SITE)] = dicelog.CHECK_SITE
        self.assertEqual(log.describe(dicelog.Entry.parse(bytes(record))),
                         ["Gerakis STR check: d20 = 13, needs 13 or less (STR 18 -5) -> success"])


class SpellRollTests(unittest.TestCase):
    """The rolls of the sequel's spell routines that are Shattered Lands' but for a jump after the dice call
    (the level cast at in [BP+14h], the target [BP+6]): the code after the call is the sequel's own."""
    LOAD, CREATURES, SHEETS = 0x200, 0x60000, 0x70000

    def tearDown(self):
        ravlog.restore_layout()

    def make(self):
        g = FakeGuest()
        log = ravlog.RavDiceLog(g)  # (the sequel's layout from here)
        ds = self.LOAD + ravager.DGROUP
        struct.pack_into("<HH", g.mem, ds * 16 + game.CREATURES_PTR, 0, self.CREATURES >> 4)
        struct.pack_into("<HH", g.mem, ds * 16 + game.SHEETS_PTR, 0, self.SHEETS >> 4)
        g.mem[self.CREATURES + game.CREATURE_NAME:self.CREATURES + game.CREATURE_NAME + 4] = b"Slig"

        class Game(ravlog.RavGameData):
            def combatant_creature(self, combatant):
                return combatant

            def combatant_name(self, combatant):
                return self.creature_name(combatant)

        log.game = Game(log.guest, ds, 0)
        return g, log

    @staticmethod
    def roll(face, sides, level, parent_code, effect=0, count=1, under=0):
        """The dice routine's 1dSIDES (one die of its COUNT) showing FACE, called by a spell's routine cast at
        LEVEL on combatant 0, EFFECT in its [BP-2], PARENT_CODE after the call, UNDER the word below the dice's arguments."""
        record = bytearray(dicelog.Entry.SIZE)
        struct.pack_into("<H", record, 6, (face - 1) * 0x8000 // sides + 1)
        struct.pack_into("<3H", record, 20, count, sides, under)  # (the dice routine's own arguments, then UNDER)
        struct.pack_into("<H", record, 48 + 0x14 - 2, level)
        record[104:104 + len(dicelog.DICE_SITE)] = dicelog.DICE_SITE
        record[128:128 + len(parent_code)] = parent_code
        struct.pack_into("<H", record, 144 + 0x28 - 2, effect)
        return dicelog.Entry.parse(bytes(record))

    def test_spells_past_shattered_lands_numbers(self):
        """The sequel's priest spells of the 4th level up (172-234) and psionic powers (235-268), past Shattered
        Lands' last number, are spells cast and not monsters' powers: Flame Strike's 6d8 and Rift's 6d6 rounds,
        rolled behind the overlay manager's stub, have their lines and don't wait for a save as nameless dice."""
        g, log = self.make()
        for spell in (172, 198, 234, 235, 268):
            self.assertTrue(game.cast_spell(spell), spell)
        self.assertFalse(game.cast_spell(269) or game.cast_spell(306))  # (monsters' powers)
        strike, rift = bytearray(game.SPELL_SIZE), bytearray(game.SPELL_SIZE)
        strike[0x1D], strike[0x1E] = 6 << 3 | 1, 8
        rift[4] = 6 << 4 | 6
        struct.pack_into("<HH", rift, 5, 0, 60)
        log.game.spell_record = lambda spell: bytes({198: strike, 234: rift}[spell])
        log.game.spell_name = lambda spell: {198: "Flame Strike", 234: "Rift"}[spell]

        def rolls(spell, count, sides):
            out = []
            for _ in range(count):
                record = bytearray(dicelog.Entry.SIZE)
                struct.pack_into("<H", record, 6, 1)  # (each die a 1)
                struct.pack_into("<4H", record, 20, count, sides, 0, spell)  # (the dice routine's arguments)
                struct.pack_into("<2H", record, 48 + 6 - 2, spell, 12)  # (its caller's: the spell, the caster level)
                record[104:104 + len(dicelog.DICE_SITE)] = dicelog.DICE_SITE
                record[128:130] = dicelog.OVERLAY_TRAP
                out += log.describe(dicelog.Entry.parse(bytes(record)), now=1.0)
            return out
        self.assertIn("Flame Strike damage: 6d8", "".join(rolls(198, 6, 8)))
        self.assertIn("Rift lasts 6 rounds", "".join(rolls(234, 6, 6)))
        record = bytearray(dicelog.Entry.SIZE)  # the target's magic resistance: a d100, the caller's (target, spell)
        struct.pack_into("<2H", record, 20, 1, 100)
        struct.pack_into("<2H", record, 48 + 6 - 2, 0, 198)
        record[104:104 + len(dicelog.DICE_SITE)] = dicelog.DICE_SITE
        log.describe(dicelog.Entry.parse(bytes(record)), now=1.0)
        self.assertEqual(log._pending[-1].resistance[:2], (0, 198))
        self.assertEqual(log._power_lasts(234, "6d6 = 6"), "")  # (only a monster's power is said so)

    def test_dispel_magic(self):
        """Dispel Magic at level 7 on Slig's Blessed, by the chance the game pushed before its d100, as SL's line. On
        2026-12-23 the line worked the chance out itself and said "dispelled" of Turn Undead's fear, which stayed."""
        _, log = self.make()
        code = bytes.fromhex("83c4045a3bd07c138a46")
        self.assertEqual(log.describe(self.roll(60, 100, 7, code, effect=7, under=85)),
                         ["    Dispel Magic on Slig's Blessed: d100 = 60, needs 85 or less (50 + 5 x caster level 7) -> dispelled"])
        self.assertEqual(log.describe(self.roll(75, 100, 6, code, effect=7, under=45)),
                         ["    Dispel Magic on Slig's Blessed: d100 = 75, needs 45 or less "
                          "(50 + 5 x caster level 6 - 5 x the effect's caster level 7) -> stays"])

    def test_abjure(self):
        """Abjure at level 5 on a summoned creature (kind 14) of level 6, both on its sheet at the sequel's
        offsets: a d20 of 11 - 5 + 6 or more sends it away, as SL's line."""
        g, log = self.make()
        g.mem[self.SHEETS + game.SHEET_LEVELS], g.mem[self.SHEETS + game.SHEET_RACE] = 6, dicelog.ABJURE_KIND
        e = self.roll(14, 20, 5, bytes.fromhex("83c4045a3bd07e03e941"))
        self.assertEqual(log.describe(e), ["    Abjure on Slig: d20 = 14, needs 12 or more (11 - caster level 5 "
                                           "+ its level 6) -> sent away"])

    def test_spell_switch_rolls(self):
        """Rolls of the sequel's own spells' cases in its spell switch (65653h), which read as nameless dice: Power
        Word Stun's dice by hit points, Heal's and Harm's 1d4, Reincarnation's race and sex."""
        _, log = self.make()
        for face, sides, count, code, line in (
                (3, 4, 2, dicelog.STUN_ROLL_RETURN, "    Power Word Stun: 2d4 = [3 + 3] = 6 rounds stunned (by its "
                 "target's hit points: 4d4 under 31, 2d4 under 61, 1d4 under 91)"),
                (3, 4, 1, dicelog.HEAL_ROLL_RETURN, "    Heal: 1d4 = 3: healed to all but 3 of its hit points"),
                (2, 4, 1, dicelog.HARM_ROLL_RETURN, "    Harm: 1d4 = 2: left with 2 hit points"),
                (6, 8, 1, dicelog.REINCARNATE_RACE_RETURN, "    Reincarnation: 1d8 = 6 picks the new race: halfling"),
                (1, 8, 1, dicelog.REINCARNATE_RACE_RETURN, "    Reincarnation: 1d8 = 1 picks the new race: human "
                 "(rolled again unless the dead was human)"),
                (2, 2, 1, dicelog.REINCARNATE_SEX_RETURN, "    Reincarnation: 1d2 = 2 picks the sex (for a mul or a "
                 "thri-kreen, the race decides it)")):
            lines = []
            for _ in range(count):  # (one entry a die)
                lines += log.describe(self.roll(face, sides, 0, code, count=count), show_all=True)
            lines += log.flush(10 ** 9, force=True)
            self.assertEqual(lines, [line], line)

    def test_the_other_saving_throw(self):
        """The sequel's second saving-throw routine (8DF0Eh; none in Shattered Lands): a d20 against the save of its
        [BP+8] on the sheet of combatant [BP+6], its adjustments (the effects', race and the abilities': 8DFC4h)
        added after. A natural 1 fails and a natural 20 saves whatever they are. It read as nameless dice."""
        g, log = self.make()
        g.mem[self.SHEETS + game.SHEET_SAVES] = 13  # (paralysis/poison/death's, the first)
        code = bytes.fromhex("83c4048846fe807efe017437807efe14")
        for face, after in ((7, ""), (1, " -> failed (a natural 1)"), (20, " -> saved (a natural 20)")):
            e = self.roll(face, 20, 0, code)
            e.parent = bytes(4) + struct.pack("<hh", 0, 1) + bytes(24)  # ([BP+6] combatant 0, [BP+8] save 1)
            self.assertEqual(log.describe(e, show_all=True) + log.flush(10 ** 9, force=True),
                             [f"    Slig's saving throw vs paralysis/poison/death: d20 = {face}, needs 13 with the "
                              f"game's adjustments{after}"])

    def test_item_save_against_acid_told_once(self):
        """The acid's d20 against a weapon (7CF22h) and armour (7D0BEh): DSCLOG2's ITEM_WEAPON and ITEM_ARMOUR
        sites (22 and 24) stand right after the dice call, and their record says the roll with the item and the
        number. The roll itself was told too, as nameless dice ("Dice: 1d20 = [7] = 7")."""
        g, log = self.make()
        for site in (22, 24):
            code = bytes.fromhex("83c404") + bytes((0xCD, ravager.VEC_SITE, site)) + b"\x90" * 3
            self.assertEqual(log.describe(self.roll(7, 20, 0, code), show_all=True) + log.flush(10 ** 9, force=True), [],
                             site)

    def test_turn_undead(self):
        """The game's own Turn Undead by a 2nd level priest (Tamar, combatant 1) on an undead of 3 HD: the d20
        against the routine's number in its [BP-6] (10 + 3 x (3 - 2)), as SL's line."""
        g, log = self.make()
        other = self.CREATURES + game.CREATURE_SIZE
        g.mem[other + game.CREATURE_NAME:other + game.CREATURE_NAME + 5] = b"Tamar"
        g.mem[self.SHEETS + game.SHEET_LEVELS], g.mem[self.SHEETS + game.SHEET_RACE] = 3, game.UNDEAD
        e = self.roll(15, 20, 0, bytes.fromhex("83c4043b46fa7c166668ffffe803"))
        e.parent = struct.pack("<6h", 0, 0, 0, 1, 0, 2) + bytes(20)  # ([BP+6] the target, [BP+8] the caster, [BP+0Ch] the level)
        e.parent_locals = bytes(0x28 - 6) + struct.pack("<h", 13) + bytes(4)
        self.assertEqual(log.describe(e), ["Tamar turns Slig: d20 = 15, needs 13+ (priest level 2 vs 3 HD) -> destroyed"])

    # the 16 bytes after the dice call of each of the sequel's summoning picks (its routine at 86715h), the
    # die's faces and the creatures they pick from
    SUMMON_PICKS = (("83c404488bd883fb0b7603e99400d1e3", 12, 12),  # Monster Summoning IV
                    ("83c404488bd883fb0b7603e9e100d1e3", 12, 7),  # Monster Summoning V: 1-3, 4-6, 7, 8, 9, 10, 11-12
                    ("83c404488bd883fb037726d1e32effa7", 4, 4),  # Conjure Elemental
                    ("83c404488bd883fb037707d1e32effa7", 4, 4))  # Conjure Greater Elemental

    def test_summoning_picks(self):
        """The sequel's summoning spells pick their creature by a jump table after the roll (no pick tests
        its roll as Shattered Lands' Monster Summonings do): SL's line for each, not dice with no name; and
        Monster Summoning V's twelve faces pick from seven creatures."""
        _, log = self.make()
        for after, sides, creatures in self.SUMMON_PICKS:
            e = self.roll(3, sides, 0, bytes.fromhex(after))
            self.assertEqual(log.describe(e), [f"    Summoning: 1d{sides} = 3 picks which of its {creatures} "
                                               f"creatures comes"], after)
        self.assertEqual(log.flush(60.0, force=True), [])

    def test_summoning_picks_in_the_programs(self):
        """With the games' files (DSUN_WOTR, DSUN_SL): each pick's code is in the sequel's program once and
        not in Shattered Lands', and none of SL's picks' is in the sequel's."""
        folders = [os.environ.get(env) for env in ("DSUN_WOTR", "DSUN_SL")]
        if not all(folders):
            self.skipTest("needs both games' files (DSUN_WOTR, DSUN_SL)")
        sl_picks = dicelog.SUMMON_ROLL_RETURN
        self.make()  # (the sequel's layout: its own picks in dicelog's place)
        programs = []
        for folder in folders:
            with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
                programs.append(f.read())
        self.assertEqual(len(dicelog.SUMMON_ROLL_RETURN), len(self.SUMMON_PICKS))
        for code in dicelog.SUMMON_ROLL_RETURN:
            self.assertEqual([exe.count(code) for exe in programs], [1, 0], code.hex())
            self.assertEqual(sum(bytes.fromhex(after).startswith(code) for after, _, _ in self.SUMMON_PICKS), 1)
        self.assertEqual([programs[0].count(code) for code in sl_picks], [0] * len(sl_picks))

    def test_aid_vampiric_touch_and_life_drain(self):
        """The sequel's spell handler rolls Aid's 1d8 (66574h), Vampiric Touch's (level / 2)d6 (665A3h) and Life
        Drain's 1d6 (665DFh) with Shattered Lands' code after the dice call ("push ax / push [bp+8] / push
        di", the spell its [BP+0Eh]): the spell's line, as SL's, not dice with no name left to wait."""
        _, log = self.make()
        names = [""] * 244
        names[38], names[127], names[243] = "Vampiric Touch", "Aid", "Life Drain"  # (the sequel's numbers)
        with mock.patch.object(ravlog.RavGameData, "spell_names", names):
            for spell, sides, faces, after, line in (
                    (127, 8, (5,), "83c40450ff7608579a4800280683c408", "Aid: 1d8 = [5] = 5"),
                    (38, 6, (2, 4, 6), "83c40450ff7608579a4d00280683c408", "Vampiric Touch: 3d6 = [2 + 4 + 6] = 12"),
                    (243, 6, (4,), "83c40450ff7608579a4d00280683c408", "Life Drain: 1d6 = [4] = 4")):
                out = []
                for face in faces:
                    e = self.roll(face, sides, 6, bytes.fromhex(after), count=len(faces))
                    e.parent = struct.pack("<7h", 0, 0, 0, 1, 0, 0, spell) + e.parent[14:]  # ([BP+8] the caster, [BP+0Eh])
                    out += log.describe(e)
                self.assertEqual(out, [line])
                self.assertEqual(log._spell_name, names[spell])  # (and the hit points it changes put down to it)
        self.assertEqual(log.flush(60.0, force=True), [])

    def test_the_handlers_shared_dice_code(self):
        """That code is in both games' lists, with nothing the game adds; with the games' files (DSUN_WOTR,
        DSUN_SL) three times in each program (the three rolls)."""
        shared = (bytes.fromhex("83c40450ff7608"), 0)
        self.assertIn(shared, dicelog.SPELL_HANDLER_RETURNS)  # (Shattered Lands' layout)
        self.make()  # (the sequel's)
        self.assertIn(shared, dicelog.SPELL_HANDLER_RETURNS)
        for env in ("DSUN_WOTR", "DSUN_SL"):
            if os.environ.get(env):
                with open(os.path.join(os.environ[env], "DSUN.EXE"), "rb") as f:
                    self.assertEqual(f.read().count(shared[0]), 3, env)

    def image_roll(self, target, caster, spell=20):
        """The sequel's Mirror Images routine's d100 (84BEAh) showing 60 for SPELL cast by combatant CASTER on
        TARGET, the patched game's 16 bytes after its dice call (DSCLOG2's IMAGE_SPELL in the compare's place)."""
        e = self.roll(60, 100, 0, bytes.fromhex("83c404cdcc907f1f6a2e569a57000806"))
        # ([BP+6] the target, [BP+8] the caster, [BP+12h] the spell)
        e.parent = struct.pack("<9h", 0, 0, target, caster, 0, 0, 0, 0, spell) + bytes(14)
        return e

    def test_mirror_images_against_a_spell(self):
        """A foe's spell on a creature with Mirror Images: the d100 an image takes it on, as SL's line (the
        code after the dice call the sequel's patch's, not SL's); a spell from its own side, which no image
        takes; and the roll for the game's own sight of an image vanishing (the sequel's "spell" 133h, the
        creature's on itself) says nothing. No dice left over for a line of their own."""
        _, log = self.make()
        ravlog.rebind("EFFECT_NAMES", {game.MIRROR_EFFECT: "Mirror Images"})  # (the sequel's names, from its program)
        self.assertEqual(log.describe(self.image_roll(0, 9)),
                         ["    Mirror Images on Slig: d100 = 60, 75 or less strikes an image -> an image is struck "
                          "instead and the spell is lost"])
        self.assertEqual(log.describe(self.image_roll(0, 1)),
                         ["    Mirror Images on Slig: d100 = 60, but the caster is on the same side -> the images don't stop the spell"])
        self.assertEqual(log.describe(self.image_roll(0, 0, spell=0x133)), [])
        self.assertEqual(log.flush(60.0, force=True), [])

    def test_mirror_images_code_is_the_patchs(self):
        """The code the log knows the roll by is what the Loader's patch leaves after the dice call (ns_image:
        the game's "cmp ax,4Bh" under "add sp,4"; with the sequel's files, DSUN_WOTR, those bytes its own)."""
        patch = next(p for p in ravager.PATCHES if p.name == "ns_image")
        self.make()  # (the sequel's layout)
        self.assertEqual(dicelog.IMAGE_SPELL_RETURN, bytes.fromhex("83c404") + patch.replacement)
        folder = os.environ.get("DSUN_WOTR")
        if folder:
            with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
                exe = f.read()
            self.assertEqual(exe[patch.offset - 3:patch.offset + 3], bytes.fromhex("83c404") + patch.original)
            self.assertEqual(exe.count(dicelog.IMAGE_SPELL_RETURN), 0)  # (nowhere before the patch)


class BreakCheckTests(unittest.TestCase):
    """The weapon break check in the sequel (DiceLog._break_check, game.item_breaks): the routine is Shattered
    Lands' with the sequel's records (its file's 5E3BFh, SL's 59B58h): the type's material and its 80h at +4
    of its 15 bytes (SL's +8 of 20), the item's plus at +16h (SL's +14h), and its power a word at +10h ("cmp
    word [bx+10h],0"; SL's a byte at +0Fh), the sequel's spells and powers going past 255."""
    LOAD, ITEMS, TYPES = 0x200, 0x60000, 0x70000
    ITEM, TYPE = 6, 10

    def tearDown(self):
        ravlog.restore_layout()

    def make(self, power=0, plus=0, material=0):
        """The log on a quarterstaff of the sequel's: its POWER and PLUS, its type's MATERIAL byte (0 wood)."""
        g = FakeGuest()
        log = ravlog.RavDiceLog(g)  # (the sequel's layout from here)
        ds = self.LOAD + ravager.DGROUP
        log.guest.ds = ds  # (the view serves the type table in SL's layout by the data segment's pointer to it)
        struct.pack_into("<HH", g.mem, ds * 16 + game.ITEMS_PTR, 0, self.ITEMS >> 4)
        struct.pack_into("<HH", g.mem, ds * 16 + game.ITEM_TYPES_PTR, 0, self.TYPES >> 4)
        item = self.ITEMS + self.ITEM * game.ITEM_SIZE
        struct.pack_into("<H", g.mem, item + 0x10, power)
        g.mem[item + 0x16] = plus
        g.mem[self.TYPES + self.TYPE * ravlog.TYPE_SIZE + 4] = material

        class Game(ravlog.RavGameData):
            def item_name(self, name_index):
                return "Quarterstaff"

        log.game = Game(log.guest, ds, 0)
        log._last_attacker = "Gerakis"
        return log

    def roll(self, number, sides):
        """The break routine's roll of 0 to SIDES - 1 showing NUMBER (8 sides its first, 20 its second), its
        arguments the item and its type."""
        record = bytearray(dicelog.Entry.SIZE)
        struct.pack_into("<H", record, 6, number * 0x8000 // sides + 1)
        struct.pack_into("<2H", record, 20, self.ITEM, self.TYPE)
        code = dicelog.BREAK_ROLL_1 if sides == 8 else dicelog.BREAK_ROLL_2
        record[104:104 + len(code)] = code
        return dicelog.Entry.parse(bytes(record))

    def test_a_plain_wooden_weapon_can_break(self):
        log = self.make()
        self.assertTrue(log.game.item_breaks(self.ITEM, self.TYPE))
        self.assertEqual(log.describe(self.roll(0, 8), show_all=True), [])  # (a 0: one more roll, which says it)
        self.assertEqual(log.describe(self.roll(5, 20)),
                         ["    Gerakis's Wooden Quarterstaff nearly broke: rolled 0 on 0-7, then 5 on 0-19 (two 0s break it)"])

    def test_what_the_game_rules_out(self):
        """A plus, a power, metal (material 4) and the type's 80h each: can't break."""
        for case in (dict(plus=1), dict(power=11), dict(material=4), dict(material=0x80)):
            self.assertFalse(self.make(**case).game.item_breaks(self.ITEM, self.TYPE), case)

    def test_a_power_past_255_is_a_power(self):
        """A power of 256 (the sequel's spell 255, one past it as the game keeps it): the word's low byte is
        0, and the game tests the word, so the weapon can't break."""
        log = self.make(power=0x100)
        self.assertFalse(log.game.item_breaks(self.ITEM, self.TYPE))
        self.assertEqual(log.describe(self.roll(3, 8), show_all=True), ["    Gerakis's Wooden Quarterstaff can't break"])

    def test_a_first_roll_kept_goes_with_the_rolls_missed(self):
        """A first roll kept from the check before (a 3: no second came) is dropped when rolls are lost from
        the ring or the log attaches anew (DiceLog._forget_partial_rolls, the sequel's as it is): a second
        roll whose own first was lost says the 0 the game rolled before it, as in Shattered Lands."""
        log = self.make()
        self.assertEqual(log.describe(self.roll(3, 8)), [])
        log._forget_partial_rolls()
        self.assertEqual(log.describe(self.roll(5, 20)),
                         ["    Gerakis's Wooden Quarterstaff nearly broke: rolled 0 on 0-7, then 5 on 0-19 (two 0s break it)"])


class SecondHeadTests(unittest.TestCase):
    """The double spear's second head in the sequel (DiceLog's "-1 second foe" on a hit's line, DSCLOG2's
    SF_LESS): the helper knows the weapon by its kind (the sequel's Double Spear is type 39, not Shattered
    Lands' 150) and writes the wielder's combatant, the attack's [BP+18h], in its MN_SECOND line (DSCLOG the
    creature, [BP+0Eh])."""
    LOAD, CREATURES, SHEETS, ITEMS, TYPES = 0x200, 0x60000, 0x70000, 0x80000, 0x90000
    DOUBLE_SPEAR, LOTULIS, SLIG = 39, 61, 5

    def tearDown(self):
        ravlog.restore_layout()

    def make(self):
        g = FakeGuest()
        log = ravlog.RavDiceLog(g)  # (the sequel's layout from here)
        ds = self.LOAD + ravager.DGROUP
        log.guest.ds = ds
        for pointer, at in ((game.CREATURES_PTR, self.CREATURES), (game.SHEETS_PTR, self.SHEETS),
                            (game.ITEMS_PTR, self.ITEMS), (game.ITEM_TYPES_PTR, self.TYPES)):
            struct.pack_into("<HH", g.mem, ds * 16 + pointer, 0, at >> 4)
        for index, name in ((0, b"Gerakis"), (2, b"Tamar"), (self.SLIG, b"Slig")):
            rec = self.CREATURES + index * game.CREATURE_SIZE
            g.mem[rec + game.CREATURE_NAME:rec + game.CREATURE_NAME + len(name)] = name
            struct.pack_into("<H", g.mem, rec + game.CREATURE_SHEET_INDEX, index)

        class Game(ravlog.RavGameData):
            def combatant_creature(self, combatant):
                return {3: 2}.get(combatant, combatant)  # (combatant 3 is Tamar, creature 2)

            def combatant_name(self, combatant):
                return self.creature_name(self.combatant_creature(combatant))

        log.game = Game(log.guest, ds, 0)
        return log

    @staticmethod
    def entry(raw, frame, kind=dicelog.KIND_ROLL, parent=b"", target=0):
        record = bytearray(dicelog.Entry.SIZE)
        struct.pack_into("<H", record, 6, raw)
        record[16:16 + len(frame)] = frame
        record[48:48 + len(parent)] = parent
        struct.pack_into("<H", record, 80, target)  # (the attack's target, a combatant)
        if kind == dicelog.KIND_ROLL:
            record[104:104 + len(dicelog.DICE_SITE)] = dicelog.DICE_SITE
            record[128:128 + len(dicelog.WEAPON_DAMAGE_RETURN)] = dicelog.WEAPON_DAMAGE_RETURN
        struct.pack_into("<H", record, 184, kind)
        return dicelog.Entry.parse(bytes(record))

    def hit(self, log, item_type, spear, second=SLIG, target=SLIG, creature=0, combatant=0):
        """DSCLOG2's MN_SECOND line (the SECOND foe, the wielder's COMBATANT, the first target, SPEAR 1 for
        the double spear), then the wielder's hit on TARGET with a weapon of ITEM_TYPE: 1d8 showing 5."""
        log.describe(self.entry(dicelog.MANUAL_SECOND, struct.pack("<6h", 0, 0, second, combatant, 1, spear),
                                kind=dicelog.KIND_MANUAL))
        # (the attack's frame: [BP+0Eh] the attacker's creature, +12h no item, +14h its type, +16h melee,
        # +18h the attacker's combatant)
        parent = struct.pack("<12h", 0, 0, 0, 0, 10, 4, creature, 0, -1, item_type, 1, combatant)
        return log.describe(self.entry(4 * 0x8000 // 8 + 1, struct.pack("<5h", 0, 0, 1, 8, 0), parent=parent,
                                       target=target))

    def test_the_double_spears_hit_on_the_second_foe_is_1_less(self):
        self.assertEqual(self.hit(self.make(), self.DOUBLE_SPEAR, 1), ["  Gerakis hits Slig for 4: 1d8 = [5] -1 second foe"])

    def test_the_wielder_by_its_combatant(self):
        """DSCLOG2's line has the wielder's combatant, which need not be its creature's number."""
        self.assertEqual(self.hit(self.make(), self.DOUBLE_SPEAR, 1, creature=2, combatant=3),
                         ["  Tamar hits Slig for 4: 1d8 = [5] -1 second foe"])

    def test_no_less_for_the_lotulis_or_another_foe(self):
        self.assertEqual(self.hit(self.make(), self.LOTULIS, 0), ["  Gerakis hits Slig for 5: 1d8 = [5]"])
        self.assertEqual(self.hit(self.make(), self.DOUBLE_SPEAR, 1, second=6), ["  Gerakis hits Slig for 5: 1d8 = [5]"])
        # (nor for Shattered Lands' double spear type, which is no double spear of the sequel's)
        self.assertEqual(self.hit(self.make(), 150, 1), ["  Gerakis hits Slig for 5: 1d8 = [5]"])


class AgingTests(unittest.TestCase):
    """Ages in the sequel (RULE_AGING: RavDiceLog._aging_pass), on a party in fake memory: the age alone
    at the sheet's +41h, the years the clock passes, Haste's aging, the sequel's dead status."""
    DS, SHEETS, CREATURES = 0x1000, 0x20000, 0x30000

    def tearDown(self):
        ravlog.restore_layout()

    def make(self, rules=game.RULE_AGING):
        g = FakeGuest()
        log = ravlog.RavDiceLog(g)  # (the sequel's layout from here)
        struct.pack_into("<HH", g.mem, self.DS * 16 + game.SHEETS_PTR, 0, self.SHEETS >> 4)
        struct.pack_into("<HH", g.mem, self.DS * 16 + game.CREATURES_PTR, 0, self.CREATURES >> 4)
        for m, (name, race) in enumerate((("Gerakis", 5), ("Ar'Anda", 3))):
            c = self.CREATURES + m * game.CREATURE_SIZE
            struct.pack_into("<hH", g.mem, c, 50, 0)
            struct.pack_into("<H", g.mem, c + game.CREATURE_SHEET_INDEX, m)
            g.mem[c + game.CREATURE_STATUS] = 1
            g.mem[c + game.CREATURE_ABILITIES:c + game.CREATURE_ABILITIES + 6] = bytes((18, 15, 25, 13, 15, 14))
            g.mem[c + game.CREATURE_NAME:c + game.CREATURE_NAME + len(name)] = name.encode()
            s = self.SHEETS + m * game.SHEET_SIZE
            g.mem[s + game.SHEET_RACE] = race
            g.mem[s + game.SHEET_ABILITIES:s + game.SHEET_ABILITIES + 6] = bytes((18, 15, 25, 13, 15, 14))
        class Game(ravlog.RavGameData):
            clock, hastes = 100, []

            def game_time(self):
                return self.clock

            def effect_records(self):
                return [(game.Effect(o, 1, game.HASTED_EFFECT), 41, h) for o, h in self.hastes]

            def combatant_creature(self, combatant):
                return combatant

            def combatant_name(self, combatant):
                return self.creature_name(combatant)

        log.game = Game(log.guest, self.DS, rules)
        return g, log

    def test_a_birthday_on_the_caravan(self):
        """The caravan's ten days, with some seconds of play between the looks (#1561)."""
        for extra in (0, 1, 600):
            with self.subTest(extra=extra):
                g, log = self.make()
                log._aging_pass(), log._aging_pass()
                log.game.clock = tyrcalendar.birthday_clock(tyrcalendar.birthday("Gerakis", 5), True) - 3600
                log._aging_pass()
                before = g.mem[self.SHEETS + game.SHEET_AGE]
                log.game.clock += 240 * 3600 + extra
                self.assertIn("Gerakis's birthday", log._aging_pass()[0])
                self.assertEqual(g.mem[self.SHEETS + game.SHEET_AGE], before + 1)
                self.assertEqual(log._aging_pass(), [])

    def test_a_clock_that_may_be_a_loads(self):
        hours = [n for n in (0, 49, 50, 72, 239, 240, 241, 242, 480) if ravlog.RavDiceLog._steady_clock(n * 3600)]
        self.assertEqual(hours, [0, 49, 240, 241])
        self.assertFalse(ravlog.RavDiceLog._steady_clock(-1))

    def test_ages_given_alone_in_their_byte(self):
        g, log = self.make()
        self.assertEqual(log._aging_pass(), [])  # (the first look only records)
        self.assertEqual(log._aging_pass(), [])  # (given, and not told: Daaki's pick, 2026-12-24)
        age = g.mem[self.SHEETS + game.SHEET_AGE]
        self.assertTrue(6 <= age <= 21, age)  # (a half-giant: 20 + 5d4, the byte the age less 19)
        self.assertEqual(game.SHEET_AGE, 0x41)
        self.assertEqual(log.guest.dropped, 0)
        self.assertNotEqual(age, 0)
        self.assertEqual(log._aging_pass(), [])
        self.assertEqual(g.mem[self.SHEETS + game.SHEET_AGE], age)  # (given once)

    def test_a_birthday(self):
        """Gerakis a year older on his birthday (16 Fortuary, tyrcalendar.birthday), as the clock passes
        it on a steady look; a long jump past one (a load) gives none."""
        g, log = self.make()
        log._aging_pass(), log._aging_pass()
        before = g.mem[self.SHEETS + game.SHEET_AGE]
        day = tyrcalendar.birthday("Gerakis", 5)
        self.assertEqual(tyrcalendar.day_name(day), "16 Fortuary")
        birthday = tyrcalendar.birthday_clock(day, True)
        log.game.clock = birthday + aging.YEAR + 50  # (a long jump, as a load: waits for a steady look)
        self.assertEqual(log._aging_pass(), [])
        self.assertEqual(log._aging_pass(), [])
        log.game.clock = birthday + 2 * aging.YEAR - 10
        log._aging_pass()
        log.game.clock = birthday + 2 * aging.YEAR + 10
        lines = log._aging_pass()
        self.assertTrue(lines[0].startswith("16 Fortuary is Gerakis's birthday: Gerakis is "), lines)
        self.assertEqual(g.mem[self.SHEETS + game.SHEET_AGE], before + 1)
        self.assertEqual(log.guest.dropped, 0)

    def test_festival_days(self):
        """A festival's day told once (dicelog._festival_pass, the sequel's): the clock passing into 1
        Assalia (16 days after 15 Octavus), not again that day, the next day's, none on an everyday day;
        and the in-game log keeps the line out of a fight."""
        g, log = self.make()
        assalia = (246 - 230) * tyrcalendar.DAY - game.CLOCK_START
        log.game.clock = 0
        self.assertEqual(log._festival_pass(), [])  # (15 Octavus: no festival)
        log.game.clock = assalia + 60
        self.assertEqual(log._festival_pass(), ["Today is 1 Assalia, the first day of the festival."])
        log.game.clock = assalia + 8 * 3600
        self.assertEqual(log._festival_pass(), [])  # (the same day: told once)
        log.game.clock = assalia + tyrcalendar.DAY + 5
        self.assertEqual(log._festival_pass(), ["Today is 2 Assalia, the second day of the festival."])
        log.game.clock = None
        self.assertEqual(log._festival_pass(), [])
        panel = combatlog.Log()
        panel.add(["Today is 2 Assalia, the second day of the festival.", "Gerakis walks."], rolls_only=True)
        self.assertEqual([text for _kind, text in panel.lines], ["Today is 2 Assalia, the second day of the festival."])
        self.assertIn("festival", [step.name for step in ravlog.RavDiceLog.PASS])
        self.assertIn("festival", [step.name for step in dicelog.DiceLog.PASS])  # (Shattered Lands too)

    def test_festival_shops(self):
        """DSCLOG2's FESTIVAL_DAY (+2140, the shops' discount) 1 through a festival's days and 0 after, written only to
        a helper whose header holds it (HDR_LEN 2142 or more)."""
        g, log = self.make()
        hdr = 0x9000
        log.tsr_hdr = hdr
        assalia = (246 - 230) * tyrcalendar.DAY - game.CLOCK_START
        for hdr_len, clock, want in ((2140, assalia + 60, 0), (2142, assalia + 60, 1), (2142, assalia + 5 * tyrcalendar.DAY, 0)):
            with self.subTest(hdr_len=hdr_len, clock=clock):
                log.guest.guest.write(hdr + ravlog.HDR_LEN, struct.pack("<H", hdr_len))
                log.game.clock = clock
                log._festival_pass()
                self.assertEqual(struct.unpack("<H", log.guest.read(hdr + ravlog.RAV_FESTIVAL_DAY, 2))[0], want)

    def test_festival_number_written(self):
        """The festival's number (festivals.NUMBER, 165) at the day's festival through the read-only guest: the play
        found it left 0 (the guest dropped the write), so the sequel's greetings never came."""
        from dsloader import festivals
        g, log = self.make()
        numbers = 0x40000
        struct.pack_into("<HH", g.mem, (log.game.load_seg + game.MONEY_SEG) * 16 + game.LIVE_NUMBERS, 0, numbers >> 4)
        log.game.clock = (246 - 230) * tyrcalendar.DAY - game.CLOCK_START + 60  # (1 Assalia)
        log._festival_pass()
        at = numbers + festivals.NUMBER[True] * 2
        self.assertEqual(struct.unpack_from("<h", g.mem, at)[0], festivals.value(log.game.clock, True))
        self.assertNotEqual(struct.unpack_from("<h", g.mem, at)[0], 0)
        self.assertEqual(log.guest.dropped, 0)

    def test_a_birthday_waits_for_the_new_map(self):
        """A trip's hours pass as the new map is read in, and the game puts the sheets back after them: the
        birthday on the way waits for the map (seen in the game, 2026-12-24)."""
        g, log = self.make()
        log._aging_pass(), log._aging_pass()
        birthday = tyrcalendar.birthday_clock(tyrcalendar.birthday("Gerakis", 5), True)
        log.game.clock = birthday - 10
        log._aging_pass()
        before = g.mem[self.SHEETS + game.SHEET_AGE]
        log.game.clock = birthday + 2 * 86400
        with mock.patch.object(log, "_map_loads", return_value=True):
            self.assertEqual([log._aging_pass() for _ in range(3)], [[], [], []])
        self.assertEqual(g.mem[self.SHEETS + game.SHEET_AGE], before)
        self.assertTrue(any("Gerakis's birthday" in line for line in log._aging_pass()))
        self.assertEqual(g.mem[self.SHEETS + game.SHEET_AGE], before + 1)
        self.assertEqual(log._aging_pass(), [])

    def test_a_short_read_loses_no_birthday(self):
        """Codex's review of #945: Gerakis's sheet read short in the pass that crosses his birthday: that
        pass gives none and keeps the last clock, so the next whole pass gives it."""
        g, log = self.make()
        log._aging_pass(), log._aging_pass()
        before = g.mem[self.SHEETS + game.SHEET_AGE]
        birthday = tyrcalendar.birthday_clock(tyrcalendar.birthday("Gerakis", 5), True)
        log.game.clock = birthday - 10
        log._aging_pass()
        log.game.clock = birthday + 10
        sheet = log.game.sheet
        log.game.sheet = lambda member: sheet(member)[:-1]
        self.assertFalse(any("birthday" in line for line in log._aging_pass()))
        self.assertEqual(g.mem[self.SHEETS + game.SHEET_AGE], before)
        log.game.sheet = sheet
        log.game.clock = birthday + 20
        lines = log._aging_pass()
        self.assertTrue(any(line.startswith("16 Fortuary is Gerakis's birthday") for line in lines), lines)
        self.assertEqual(g.mem[self.SHEETS + game.SHEET_AGE], before + 1)

    def test_watched_years_are_the_new_years(self):
        """Codex's second review of #922: a new party watched from the start has lived the 375-day
        year's years alone (day 370: none, so a Haste year is magic's to take back); a game the
        watch began on at day 740 may hold an earlier Loader's year of the 365-day year (2 there,
        3 once the log gives day 750's), so Restore Youth never takes that one back."""
        g, log = self.make()
        log._aging_pass(), log._aging_pass()
        for day in range(1, 371):
            log.game.clock = day * 86400
            log._aging_pass()
        self.assertEqual(aging.natural_years(log.game), 0)
        log.game.clock = 740 * 86400  # (another save loaded: a long jump)
        log._aging_pass(), log._aging_pass()
        self.assertEqual(aging.natural_years(log.game), 2)
        for day in range(741, 761):
            log.game.clock = day * 86400
            log._aging_pass()
        self.assertEqual(aging.natural_years(log.game), 3)

    def test_hastes_age_a_year(self):
        g, log = self.make()
        log.game.hastes = [(1, 7)]  # (Ar'Anda's, there at the first look: not news)
        log._aging_pass(), log._aging_pass()
        before = g.mem[self.SHEETS + game.SHEET_AGE]
        log.game.hastes = [(1, 7), (0, 8)]
        lines = log._aging_pass()  # (who gives Hasted to whom: effect_changes' line)
        self.assertIn("system shock (Haste's aging)", lines[0])
        self.assertIn("survives", lines[0])  # (CON 25: 100%)
        self.assertEqual(log._haste_aging(0), [])  # (effect_changes ages no one in the sequel: this pass does)
        self.assertEqual(g.mem[self.SHEETS + game.SHEET_AGE], before + 1)
        self.assertEqual(log._aging_pass(), [])  # (the same effect: once)

    def test_restore_youth_cast_returns_a_magical_year(self):
        guest, log = self.make()
        log._aging_pass()
        log._aging_pass()
        target_age = self.SHEETS + game.SHEET_SIZE + game.SHEET_AGE
        before = guest.mem[target_age]
        aging.age_by(log.game, 1, 1, "Haste")
        self.assertEqual(guest.mem[target_age], before + 1)
        record = bytearray(dicelog.Entry.SIZE)
        struct.pack_into("<H", record, 6, ravspells.RESTORE_YOUTH)
        struct.pack_into("<HHH", record, 20, 0, 1, ravspells.RESTORE_YOUTH)
        struct.pack_into("<H", record, 184, dicelog.KIND_CAST)
        lines = log.describe(dicelog.Entry.parse(bytes(record)))
        self.assertIn("grows younger 1 year (Restore Youth)", lines[-1])
        self.assertEqual(guest.mem[target_age], before)

    def test_dead_is_the_sequels_status(self):
        from dsloader import kalzith
        g, log = self.make()
        aging.kill(log.game, 1)
        self.assertEqual(kalzith.DEAD_STATUS, (4, 7))
        self.assertEqual(g.mem[self.CREATURES + game.CREATURE_SIZE + game.CREATURE_STATUS], 1)  # (read-only: not writable yet)
        log._aging_writable([1])
        aging.kill(log.game, 1)
        self.assertEqual(g.mem[self.CREATURES + game.CREATURE_SIZE + game.CREATURE_STATUS], 7)

    def test_rule_off_nothing(self):
        g, log = self.make(rules=0)
        log.hp_changes = lambda now: []
        log._after_rolls(False, 1.0), log._after_rolls(False, 2.0)
        self.assertEqual(g.mem[self.SHEETS + game.SHEET_AGE], 0)

    def test_aging_ported(self):
        self.assertEqual(ravager.RULES_PORTED & game.RULE_AGING, game.RULE_AGING)


class PassTests(unittest.TestCase):
    def tearDown(self):
        ravlog.restore_layout()

    def test_wake_talk_receipt(self):
        log = ravlog.RavDiceLog(FakeGuest())
        log.game = mock.Mock()
        log.game.game_time.return_value = 600
        log.game.money.return_value = 10
        log.game.creature_name.side_effect = ("Garyn", "Nira", "Dinos", "Ester").__getitem__
        log.game.party_items.return_value = []
        self.assertEqual(log._items_pass(10), [])
        log.dialogue.add(ravlog.textlog.TextRecord(dicelog.KIND_TEXT, 0, 98, "Here is the key."), 11)
        log.game.party_items.return_value = [
            game.ItemSeen(7, 1, "Nira", None, "Triangular Key", 9, bytes(game.ITEM_SIZE), b"")]
        self.assertEqual(log._items_pass(12), ["Nira receives Triangular Key"])
        self.assertEqual(log._items_pass(13), [])

    def test_safe_attempts_have_no_roll(self):
        log = ravlog.RavDiceLog(FakeGuest())
        log.game = mock.Mock()
        log._reply_choice = lambda: []
        log.text = mock.Mock()
        for ending, expected in (
                (" strains against the safe, pulling and yanking, but is unable to open it. ",
                 ["Dag pulls at the safe, but it holds"]),
                (" hacks on the safe, but does not even chip the stone. ",
                 ["Dag hacks at the safe, but it holds"]),
                (" inserts in the key into the lock, and turns it. Immediately, the safe opens. ", [])):
            log.text.poll.return_value = [ravlog.textlog.TextRecord(dicelog.KIND_TEXT, 0, 98, piece)
                                          for piece in ("Dag", ending, "END")]
            self.assertEqual(log._take_text(10), expected)
            self.assertEqual(log.take_dialogue()[0].text, "Dag" + ending.rstrip())

    def test_attach_makes_the_lights_and_dresser_again(self):
        """A restart reattaches the same log: the tint, the ghosts and the Dresser are made again from the new
        game (the tint had kept the old helper's address), as Shattered Lands' attach makes its own."""
        log = ravlog.RavDiceLog(FakeGuest())
        log._rav_night, log._rav_ghosts, log._rav_dresser = object(), object(), object()
        with mock.patch.object(dicelog.DiceLog, "attach", lambda self: "attached"), \
                mock.patch.object(ravlog.game, "find_data_segment", lambda guest: None), \
                mock.patch.object(ravlog.RavDiceLog, "_write_item_names", lambda self: None):
            self.assertEqual(log.attach(), "attached")
        self.assertIsNone(log._rav_night)
        self.assertIsNone(log._rav_ghosts)
        self.assertIsNone(log._rav_dresser)

    def test_after_rolls_runs_the_hp_watch_only(self):
        """The hit points' changes follow the rolls (each hit matched with its fall: else the round's
        end calls every hit "takes none"); nothing else of Shattered Lands' pass (the text, with no helper
        attached, not read either)."""
        log = ravlog.RavDiceLog(FakeGuest())
        log.hp_changes = lambda now: ["  Gerakis now 64/165 HP (-12)"]
        log._changes = log._answer_use = lambda *a: self.fail("not ported")
        self.assertEqual(log._after_rolls(False, 1.0), ["  Gerakis now 64/165 HP (-12)"])

    def test_the_tracker_said(self):
        """Shattered Lands' tracker (kills, XP lines, level-ups: tracker.PartyTracker.check) follows the hit
        points, for the fight's tally (the sequel's every summary said "0 kills" without the kills); nothing
        while a game loads."""
        log = ravlog.RavDiceLog(FakeGuest())
        log.hp_changes = lambda now: ["  Draxan now 0/70 HP (-3)"]
        log.tracker = types.SimpleNamespace(check=lambda now: ["Draxan is killed", "XP for Draxan (worth 120):", "  Gerakis +120 XP"])
        log._party_check = lambda now: False
        self.assertEqual(log._after_rolls(False, 1.0), ["  Draxan now 0/70 HP (-3)", "Draxan is killed",
                                                        "XP for Draxan (worth 120):", "  Gerakis +120 XP"])
        log._party_check = lambda now: True
        self.assertEqual(log._after_rolls(False, 2.0), ["  Draxan now 0/70 HP (-3)"])

    def test_the_tracker_writes_the_xp(self):
        """While the tracker runs, each party member's sheet XP (+0, a dword) is writable (the read-only view
        dropped the prime requisites' bonus, and the next look took it back: 2026-11-27's play), and nothing
        else; read only again after."""
        ravlog.apply_layout()
        log = ravlog.RavDiceLog(FakeGuest())
        ds, sheets = 0x4982, 0x72014
        struct.pack_into("<HH", log.guest.mem, ds * 16 + game.SHEETS_PTR, sheets & 0xF, sheets >> 4)
        names = (b"Gerakis", b"", b"Thy'rokh", b"")
        def creature(i):
            rec = bytearray(game.CREATURE_SIZE)
            rec[game.CREATURE_NAME:game.CREATURE_NAME + len(names[i])] = names[i]
            struct.pack_into("<H", rec, game.CREATURE_SHEET_INDEX, i)
            return bytes(rec)
        log.game = types.SimpleNamespace(creature=creature, guest=log.guest, ds=ds)
        seen = []
        log.tracker = types.SimpleNamespace(check=lambda now: seen.append(list(log.guest.writable)) or [])
        log._party_check = lambda now: False
        before = list(log.guest.writable)
        self.assertEqual(log._tracker_pass(1.0), [])
        base = (sheets >> 4) * 16 + (sheets & 0xF)
        self.assertEqual(seen, [before + [(base + game.SHEET_XP, 4), (base + 2 * game.SHEET_SIZE + game.SHEET_XP, 4)]])
        self.assertEqual(log.guest.writable, before)

    def test_the_sequels_xp_cap(self):
        """The tracker holds a sequel member's XP at its share of RAV_XP_CAP (ravager.xp_share), not at
        Shattered Lands' cap: a fighter's whole 5,625,000, a fighter/thief's half; Shattered Lands' back after."""
        ravlog.apply_layout()
        sheet = bytearray(game.SHEET_SIZE)
        sheet[game.SHEET_RACE], sheet[game.SHEET_CLASSES], sheet[game.SHEET_LEVELS] = 2, 9, 15
        self.assertEqual(tracker.CAP, ravager.RAV_XP_CAP)
        self.assertEqual(tracker.SHARE(bytes(sheet)), ravager.RAV_XP_CAP)
        sheet[game.SHEET_CLASSES + 1], sheet[game.SHEET_LEVELS + 1] = 17, 15
        self.assertEqual(tracker.SHARE(bytes(sheet)), ravager.RAV_XP_CAP // 2)
        self.assertEqual(tracker.cap_why(bytes(sheet)), f" ({ravager.RAV_XP_CAP:,} shared by 2 classes)")
        ravlog.restore_layout()
        self.assertEqual((tracker.CAP, tracker.SHARE), (game.XP_CAP, game.xp_share))
        self.assertEqual(tracker.CAP, game.XP_CAP)

    def test_the_sequels_item_watch(self):
        """The missing-item report runs in the sequel (PASS's itemwatch step) with the sequel's item types
        for the ordinary losses: an arrow (6), a scroll (77), a Shillelagh (90) or a Broken Weapon (21) gone is
        no news there, Shattered Lands' arrow type (62) is; Shattered Lands' sets back after."""
        self.assertIn("itemwatch", [step.name for step in ravlog.RavDiceLog.PASS])
        ravlog.apply_layout()
        try:
            seen = lambda typ: game.ItemSeen(5, 0, "Thy'rokh", None, "x", typ, bytes(game.ITEM_SIZE), b"")
            for typ in (6, 7, 9, 14, 77, 78, 47, 87, 90, 95):
                self.assertTrue(itemwatch.ordinary_loss(seen(typ), b"", False, False), typ)
            self.assertIsNone(itemwatch.ordinary_loss(seen(62), b"", False, False))
            self.assertIn(21, itemwatch.BROKEN)
        finally:
            ravlog.restore_layout()
        self.assertIn(62, itemwatch.USED_UP)
        self.assertEqual(itemwatch.BROKEN, frozenset((93, 107)))

    def test_the_sequels_defiler_scrolls(self):
        """Defilers' scrolls run in the sequel (PASS's item_watches step) with its names: its defiler objects,
        a spellbook of its book object teaching the spell (its +2 and power the spell + 1, 3000 a level), its
        wizard spells of levels 1 to 9 and the new ones; Shattered Lands' back after."""
        self.assertIn("item_watches", [step.name for step in ravlog.RavDiceLog.PASS])
        ravlog.apply_layout()
        try:
            self.assertEqual(defilerscrolls.DEFILER_OBJECTS, ravlog.RAV_DEFILER_OBJECTS)
            self.assertTrue({363, 369} <= ravlog.RAV_DEFILER_OBJECTS)  # (the Pyramid's Defilers run as 363)
            rec = defilerscrolls.scroll(40, 6)
            self.assertEqual(len(rec), ravager.ITEM_SIZE)
            self.assertTrue(defilerscrolls.is_ours(rec))
            self.assertEqual(struct.unpack_from("<hHHHHH", rec, 0), (-31002, 41, game.NO_ITEM, 18000, game.NO_ITEM, 77))
            self.assertEqual(struct.unpack_from("<H", rec, 0x10)[0], 41)
            self.assertEqual((rec[0x13], struct.unpack_from("<H", rec, ravager.ITEM_NAME)[0]), (0xFF, 4))
            levels = lambda spell: 9 if spell == 100 else 6 if spell == 40 else 0 if spell > 0x72 and spell < 320 else 1
            pool = defilerscrolls.spells(levels, True)
            self.assertIn(100, pool)
            self.assertIn(40, pool)
            self.assertIn(325, pool)
            self.assertNotIn(0x73, pool)
            self.assertNotIn(320, defilerscrolls.spells(levels, False))
        finally:
            ravlog.restore_layout()
        self.assertEqual(defilerscrolls.MOST_LEVEL, 5)
        self.assertIsNone(defilerscrolls.MAKE)
        self.assertIn(258, defilerscrolls.DEFILER_OBJECTS)
        self.assertEqual(struct.unpack_from("<h", defilerscrolls.scroll(3, 1), 0)[0], -defilerscrolls.SCROLL_OBJECT)

    def test_an_older_header_gets_no_arrows_words(self):
        """SPELL ARROWS' words (+2098 up) are written only to a helper whose HDR_LEN (+30) reaches past them: an
        older DSCLOG2, its word 0 (glob's fourth capture, none), may have its code there and gets no write;
        one whose HDR_LEN holds them has ARROWS_ON set."""
        for hdr_len, writes in ((0, 0), (ravlog.AR_ROW, 0), (ravlog.AR_DRAWN + 2, 1)):
            g = FakeGuest()
            seg_base, hdr = 0xC91B0, 0x20
            struct.pack_into("<H", g.mem, seg_base + hdr + dicelog.TSR_HDR_OFF, hdr)
            struct.pack_into("<H", g.mem, seg_base + hdr + ravlog.PP_TEXT_OFF, 0x900)
            struct.pack_into("<H", g.mem, seg_base + hdr + ravlog.HDR_LEN, hdr_len)
            log = ravlog.RavDiceLog(g)
            log.tsr_hdr = seg_base + hdr
            log.game = types.SimpleNamespace(guest=log.guest, rules=0)
            log.spell_arrows, log._arrows_ready = True, lambda: True
            self.assertEqual(log._answer_arrows(), [], hdr_len)
            self.assertEqual(g.writes, writes, hdr_len)
            self.assertEqual(log.header_holds(ravlog.AR_ROW + 2), bool(writes))

    def test_after_rolls_flushes_dice_no_spell_claimed(self):
        """Dice held to learn which spell they belong to (PendingDice) are said once PENDING_SECONDS
        pass, as in Shattered Lands' pass, not kept until the next roll forces them out (2026-11-27's
        code audit: the sequel's pass had no flush)."""
        log = ravlog.RavDiceLog(FakeGuest())
        log._pending.append(dicelog.PendingDice("2d4 = 1 + 3 = 4", 1.0))
        self.assertNotIn("Dice: 2d4 = 1 + 3 = 4", log._after_rolls(False, 1.5))  # (still waiting)
        self.assertIn("Dice: 2d4 = 1 + 3 = 4", log._after_rolls(False, 1.0 + dicelog.PENDING_SECONDS))
        self.assertEqual(log._pending, [])


    def test_slots_written_to_the_helper(self):
        """The USE screen's lines go into DSCLOG2's SLOTS_TEXT (its header's +148, an offset in its tail,
        whose segment is the header's +1834), a member's in each SLOTS_SIZE bytes, and nowhere else."""
        g = FakeGuest()
        seg_base, hdr, slots, tail = 0xC91B0, 0x20, 0x900, 0xD4A0
        struct.pack_into("<H", g.mem, seg_base + hdr + dicelog.TSR_HDR_OFF, hdr)
        struct.pack_into("<H", g.mem, seg_base + hdr + dicelog.TSR_SLOTS_OFF, slots)
        struct.pack_into("<H", g.mem, seg_base + hdr + 1834, tail)
        log = ravlog.RavDiceLog(g)
        log.tsr_hdr = seg_base + hdr
        log.slots_lines = lambda member: "\x80SPELLS LEFT|\x81WIZ /4" if member == 1 else ""
        log._write_slots()
        at = tail * 16 + slots + dicelog.SLOTS_SIZE
        self.assertEqual(bytes(g.mem[at:at + 24]), b"\x80SPELLS LEFT|\x81WIZ /4".ljust(24, b"\0"))
        self.assertEqual(log.guest.dropped, 0)
        writes = g.writes
        log._write_slots()  # (unchanged: not written again)
        self.assertEqual(g.writes, writes)

    def test_labels_written_to_the_helper(self):
        """Names over figures go into DSCLOG2's LBL_SLOTS (its header's +1834:+1838), in the colours of
        the palette it read (DAC, +238 in its far block), and come off when their time is up."""
        from dsloader import combatlog, labels
        g = FakeGuest()
        seg, hdr, off, far = 0xC91B, 0x20, 0x2000, 0xD000
        base = seg * 16 + hdr
        struct.pack_into("<H", g.mem, base + dicelog.TSR_HDR_OFF, hdr)
        struct.pack_into("<HHH", g.mem, base + labels.TSR_TAIL_SEG, seg, 0, off)
        struct.pack_into("<H", g.mem, base + combatlog.TSR_FAR_SEG, far)
        struct.pack_into("<H", g.mem, base + combatlog.TSR_DAC, 0x10)
        g.mem[far * 16 + 0x10:far * 16 + 0x10 + 768] = bytes(range(64)) * 12

        class Font:
            height = 7
            def glyph(self, c):
                return 4, bytes([combatlog.FONT_INK] * 28)

        log = ravlog.RavDiceLog(g)
        log.tsr_hdr = base
        log.game = types.SimpleNamespace(guest=log.guest, rules=0)  # (as attach makes it: on the read-only view)
        log._labels_font_tried, log._labels.font = True, Font()
        log._float(7, labels.MISS, labels.MISS_INK, 100.0)
        at = seg * 16 + off
        self.assertEqual(g.mem[at], 1)                       # (the label's number)
        self.assertEqual(g.mem[at + 1], labels.width(Font(), labels.MISS))
        self.assertEqual(struct.unpack_from("<H", g.mem, at + 6)[0], 7)  # (over thing 7)
        self.assertEqual(log.guest.dropped, 0)
        log.hp_changes = lambda now: []
        log._after_rolls(False, 100.0 + labels.SHOW_FOR + 1)
        self.assertEqual(g.mem[at], 0)

    def test_key_and_fruit_labels_use_the_object_number(self):
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        gd = ravlog.RavGameData(FakeGuest(), 0x4982)
        for obj, generic, want in ((3138, "Key", "Inquisitor's Key"), (3140, "Key", "Chef's Key"),
                                   (3142, "Key", "Primarch's Key"), (31990, "Fruit", "Lemon"),
                                   (3138, "Old Key", "Old Key"), (0, "Key", "Key")):
            rec = struct.pack("<h", -obj).ljust(game.ITEM_SIZE, b"\0")
            with mock.patch.object(gd, "item_name", return_value=generic):
                self.assertEqual(gd.item_label(rec, b""), want)

    def test_in_combat_is_a_byte(self):
        """A fight on: the byte at DS:13FAh (the next byte whatever it is) and the fight's state at
        (DS - 47E0h + 3C10h):19h."""
        ravlog.apply_layout()
        g = FakeGuest()
        ds = 0x4982
        data = ravlog.RavGameData(g, ds)
        g.mem[ds * 16 + 0x13FA:ds * 16 + 0x13FC] = b"\x00\x05"
        state = (ds - 0x47E0 + 0x3C10) * 16 + 0x19
        g.mem[state] = 2
        self.assertFalse(data.in_combat())
        g.mem[ds * 16 + 0x13FA] = 1
        self.assertTrue(data.in_combat())
        g.mem[state] = 0
        self.assertFalse(data.in_combat())
        ravlog.restore_layout()

    def test_the_elder_brains_tank_is_named_and_breaks(self):
        """Any attack on it runs the script that breaks it ("Shandra misses ? (16 vs 20+)", issue 2120). Another thing with a
        picture that moves (kind 5) is in the way."""
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        g, ds = FakeGuest(), 0x4982
        data = ravlog.RavGameData(g, ds)
        for thing, obj in ((101, ravlog.ELDER_BRAIN_TANK), (22, 5167)):
            g.mem[(data.load_seg + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF + thing * 3] = 5
            struct.pack_into("<h", g.mem, ds * 16 + ravlog.RAV_THING_OBJECT + thing * ravlog.RAV_POSITION_SIZE, obj)
        self.assertEqual([data.target_name(t) for t in (101, 22)], ["the Elder Brain's tank", game.SCENERY])
        self.assertEqual([bool(data.breaks_at_once(t)) for t in (101, 22, -1)], [True, False, False])

    def test_stone_to_flesh_is_no_new_stone(self):
        """Stone to Flesh (78) frees by giving Petrified for no time: its record is left out of the effects the log
        goes by, so only the old stone's end is said. Flesh to Stone's (79) stays."""
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        g = FakeGuest()
        ds = 0x4982
        data = ravlog.RavGameData(g, ds)
        g.mem[ds * 16 + game.EFFECT_COUNT:ds * 16 + game.EFFECT_COUNT + 2] = struct.pack("<H", 3)
        at = (data.load_seg + game.EFFECTS_SEG) * 16 + game.EFFECTS_OFF
        for i, (owner, spell, effect) in enumerate(((1, 78, 70), (2, 78, 25), (26, 79, 70))):
            struct.pack_into("<hhhBB", g.mem, at + i * 10, owner, 0, spell, effect, i)
        self.assertEqual([(e.owner, e.id, spell) for e, spell, _ in data.effect_records()], [(2, 25, 78), (26, 70, 79)])

    def test_power_score_parts_from_the_sequels_places(self):
        """A power check's parts in the sequel (2026-12-04: SL's places gave garbage, the check not logged
        before then): the powers' table at selector 3D0h:7E0h, three bytes a power, and the member's own
        byte at selector 370h:9CDh + 22h a member, its own number in bits 1-7. Ego Whip (25): WIS, -3;
        a member's own number 3 counts 2."""
        g = FakeGuest()
        ds = 0x4982
        data = ravlog.RavGameData(g, ds)
        g.mem[(ds - 0x47E0 + 0x41F1) * 16 + 0x7E0 + 25 * 3] = ((-3 & 0x1F) << 3) | 4
        g.mem[(ds - 0x47E0 + 0x3E71) * 16 + 0x9CD + 2 * 0x22 + 25] = 3 << 1
        self.assertEqual(data.power_score_parts(2, 25), ("WIS", -3, 2))
        self.assertEqual(data.power_score_parts(5, 25), ("WIS", -3, 0))  # (a monster's: none)
        self.assertIsNone(data.power_score_parts(0, 34))

    def test_helper_records_the_psionic_rolls(self):
        """DSCLOG2's filters hold DSCLOG's random(low, high) one (RANGE_SITE), so the power check's d20 and
        the defence's rolls reach the sequel's dice log (they never did before 2026-12-04)."""
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(here, "dos", "DSCLOG2.EXE"), "rb") as f:
            exe = f.read()
        self.assertIn(bytes([8]) + dicelog.RANGE_SITE[:8], exe)

    def test_panel_colours_from_the_interface(self):
        """The sequel's panel picks its colours from 16-253 (its interface's blue-greys are 232-239);
        Shattered Lands' range comes back with its layout."""
        from dsloader import combatlog
        ravlog.apply_layout()
        try:
            self.assertEqual(combatlog.LAST, ravlog.PALETTE_LAST)
            dac = bytearray(768)
            for i in range(256):
                dac[i * 3:i * 3 + 3] = bytes((40, 10, 40))  # (purple everywhere ...)
            dac[236 * 3:236 * 3 + 3] = bytes((22, 22, 27))  # (... but the interface's 88,88,108)
            self.assertEqual(combatlog.nearest(bytes(dac), (88, 88, 108)), 236)
        finally:
            ravlog.restore_layout()
        self.assertEqual(combatlog.LAST, 223)

    def test_only_ported_rules(self):
        """The sequel's game data takes only the mod's rules ported to it (the Loader's settings name
        SL's): the better hit die, and none of the spell slots' rules."""
        data = ravlog.RavGameData(FakeGuest(), 0x4982, rules=0xFFFFFFFF)
        self.assertEqual(data.rules, ravager.RULES_PORTED)
        self.assertTrue(data.rules & game.RULE_HP_BEST)
        self.assertFalse(data.no_spells(0))

    def test_restrictions_ported(self):
        """Class restrictions: a thief in heavy armour loses its skills (DSCLOG2's BELT_SITE) with the rule
        on, and a multiclass preserver in armour casts no preserver spells (CAST_ARMOUR)."""
        real = game.GameData.no_spells, game.GameData.thief_heavy
        game.GameData.no_spells = game.GameData.thief_heavy = lambda self, c: True
        try:
            data = ravlog.RavGameData(FakeGuest(), 0x4982, rules=0xFFFFFFFF)
            self.assertTrue(data.no_spells(0))
            self.assertTrue(data.thief_heavy(0))
            data = ravlog.RavGameData(FakeGuest(), 0x4982, rules=0)
            self.assertFalse(data.no_spells(0))
            self.assertFalse(data.thief_heavy(0))
        finally:
            game.GameData.no_spells, game.GameData.thief_heavy = real

    def test_spell_level(self):
        """A spell's level from the sequel's table of each level's first spell (DS:0656h)."""
        g = FakeGuest()
        ds = 0x4982
        g.mem[ds * 16 + ravlog.SPELL_STARTS:ds * 16 + ravlog.SPELL_STARTS + 22] = bytes(
            [0, 12, 25, 39, 56, 68, 81, 92, 102, 111, 115, 115, 127, 143, 165, 189, 208, 216, 231, 232, 233, 235])
        data = ravlog.RavGameData(g, ds)
        self.assertEqual([data.spell_level(s) for s in (0, 11, 12, 27, 105, 111, 115, 126, 127, 0xEB)],
                         [1, 1, 2, 3, 9, 10, 1, 1, 2, 0])

    def test_new_spells_level_and_defiler_scrolls(self):
        """The mod's six new wizard spells (320-325, past the sequel's table) have their own levels, so the
        production reader puts them in a defiler's scroll pool with New spells on, and only then (issue #566:
        it read 0 for every spell past 234, and none of the six could drop)."""
        g = FakeGuest()
        ds = 0x4982
        g.mem[ds * 16 + ravlog.SPELL_STARTS:ds * 16 + ravlog.SPELL_STARTS + 22] = bytes(
            [0, 12, 25, 39, 56, 68, 81, 92, 102, 111, 115, 115, 127, 143, 165, 189, 208, 216, 231, 232, 233, 235])
        data = ravlog.RavGameData(g, ds)
        self.assertEqual({s: data.spell_level(s) for s in ravspells.SPELLS}, ravspells.LEVELS)
        self.assertEqual(data.spell_level(326), 0)  # (Whirlwind's number past them: no wizard spell)
        ravlog.apply_layout()
        try:
            on, off = defilerscrolls.spells(data.spell_level, True), defilerscrolls.spells(data.spell_level, False)
        finally:
            ravlog.restore_layout()
        self.assertEqual({s: data.spell_level(s) for s in ravhigh.SPELLS}, ravhigh.LEVELS)
        self.assertEqual(set(on) - set(off), set(ravspells.SPELLS))  # (not the 8th and 9th: no item has them, ravhigh)
        self.assertTrue(set(ravspells.SPELLS).isdisjoint(off))

    def test_effect_caster_level(self):
        """The sequel's caster level routine (97DC5h): a wizard spell the preserver's level, a priest
        spell the best priest class's (a ranger's 7 less), a psionic power the psionicist's, a
        monster's power none."""
        data = ravlog.RavGameData(FakeGuest(), 0x4982)
        levels = {11: 6, 12: 5, 15: 12, 2: 3}
        data.class_level = lambda creature, cls: levels.get(cls, 0)
        self.assertEqual(data.effect_caster_level(0, 5), 6)       # Enlarge
        self.assertEqual(data.effect_caster_level(0, 126), 5)     # Shillelagh: the ranger's 12 less 7
        self.assertEqual(data.effect_caster_level(0, 0xEB), 5)    # a psionic power
        self.assertIsNone(data.effect_caster_level(0, 0x10D))

    def test_ranger_caster_level_kits_and_cap(self):
        """A ranger's caster level as DSCLOG2's KIT_RANGER_CAST has it (#525): with the kits a Seeker 5 less, a
        Justifier 9 less, else 7; with the XP cap (RULE_LEVEL_10) no more than 9 (a Seeker 11, a Justifier 7)."""
        from dsloader import kits
        both = game.RULE_KITS | game.RULE_LEVEL_10
        for level, kit, rules, want in ((12, 0, both, 5), (12, kits.SEEKER, both, 7), (12, kits.JUSTIFIER, both, 3),
                                        (18, 0, both, 9), (18, 0, 0, 11), (12, kits.SEEKER, 0, 5),
                                        (22, kits.SEEKER, both, 11), (20, kits.JUSTIFIER, both, 7)):
            data = ravlog.RavGameData(FakeGuest(), 0x4982, rules=rules)
            data.class_level = lambda creature, cls, level=level: level if cls == 15 else 0
            data.kit_ids = lambda creature, kit=kit: [kit] if kit else []
            self.assertEqual(data.effect_caster_level(0, 126), want, (level, kit, rules))

    def test_chitinward_is_armour_in_both_games(self):
        """The Chitinward's three pieces count as armour for a gladiator's armour optimisation in both games,
        its arm piece too (DSCLOG's ARMOUR_WORN, and DSCLOG2's since #528: KREEN_DX before ARMOUR_TYPE)."""
        from dsloader import restrict
        def typ(worn):
            t = bytearray(game.ITEM_TYPE_SIZE)
            t[8], t[9], t[0x0F] = 0x40, worn, 0x80
            t[restrict.TYPE_CLASSES:restrict.TYPE_CLASSES + 2] = restrict.KREEN_CLASSES
            return bytes(t)
        pieces = [typ(w) for w in (1, restrict.BRACERS_SLOT, 10)]  # (the chest, the arms, the legs)
        self.assertTrue(all(restrict.is_chitin(p) for p in pieces))
        for data in (game.GameData(FakeGuest(), 0x4982), ravlog.RavGameData(FakeGuest(), 0x4982)):
            self.assertTrue(all(data.armour_piece(p) for p in pieces), type(data).__name__)

    def test_helm_counts_with_the_rule(self):
        """A worn Helm of type 55 counts AC 1 with RULE_HELMS (its type reads 0); a hat of the same
        type, and anything without the rule, doesn't."""
        def item(kind, name):
            rec = bytearray(ravager.ITEM_SIZE)
            struct.pack_into("<H", rec, 0x0A, kind)
            struct.pack_into("<H", rec, ravager.ITEM_NAME, name)
            return bytes(rec)
        typ = bytearray(game.ITEM_TYPE_SIZE)
        typ[0x0F] = 0x80
        worn = [(1, item(ravager.HELM_TYPE, 0x24), bytes(typ)), (2, item(ravager.HELM_TYPE, 0x27), bytes(typ)),
                (3, item(ravager.BONE_HELM_TYPE, 0x103), bytes(typ))]  # (the mod's Bone Helm counts too)
        real = game.GameData.counted_ac
        game.GameData.counted_ac = lambda self, c: 7
        try:
            for rules, ac in ((game.RULE_HELMS, 5), (0, 7)):
                data = ravlog.RavGameData(FakeGuest(), 0x4982, rules=rules)
                data._worn = lambda c, lists=None: worn
                self.assertEqual(data.counted_ac(0), ac)
            worn[:] = [(1, item(ravager.HELM_TYPE, ravager.rav_name(b"Cloud Helm")), bytes(typ))]  # (a name of its own)
            data = ravlog.RavGameData(FakeGuest(), 0x4982, rules=game.RULE_HELMS)
            data._worn = lambda c, lists=None: worn
            self.assertEqual(data.counted_ac(0), 6)
        finally:
            game.GameData.counted_ac = real

    def test_slots_test_switch_is_a_byte(self):
        """The slot routine's test switch is a byte at DS:13F8h (the next byte whatever it is)."""
        g = FakeGuest()
        ds = 0x4982
        data = ravlog.RavGameData(g, ds)
        g.mem[ds * 16 + ravlog.SLOTS_ALL_19:ds * 16 + ravlog.SLOTS_ALL_19 + 2] = b"\x01\x47"
        self.assertEqual(data.max_spell_slots(0, 1, 1), 19)
        self.assertEqual(data.robe_slots(0, 1, 1, 3), 3)

    def test_slots_test_switch_not_sls(self):
        """Only the sequel's own switch counts: SL's word at DS:1164h set to 1 gives a non-caster no
        slots (#583); every pair of the two values gives what the sequel's byte says."""
        ds = 0x4982
        for byte, word in ((0, 0), (0, 1), (1, 0), (1, 1)):
            g = FakeGuest()
            data = ravlog.RavGameData(g, ds)
            data._worn = lambda c, lists=None: []
            g.mem[ds * 16 + ravlog.SLOTS_ALL_19] = byte
            struct.pack_into("<H", g.mem, ds * 16 + game.SLOTS_ALL_19, word)
            with self.subTest(byte=byte, word=word):
                self.assertEqual(data.max_spell_slots(0, 1, 1), 19 if byte else 0)

    def test_bad_creature_index(self):
        """The sequel's map things too: a creature record number out of the 512 is no creature (#584)."""
        g = FakeGuest()
        data = ravlog.RavGameData(g, 0x4982)
        at = (data.load_seg + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF + 285 * 3
        for index, want in ((-1, None), (512, None), (0, 0), (511, 511)):
            struct.pack_into("<Bh", g.mem, at, 2, index)
            with self.subTest(index=index):
                self.assertEqual(data.combatant_creature(285), want)
                if want is None:
                    self.assertIsNone(data.magic_resistance(285))

    def test_veiled_robe_slots(self):
        """The Veiled Robe (the mod's robe type in the sequel, plus 2, on the chest) gives a wizard a slot more
        at spell levels 1-3 where there are any (DSCLOG2's VEILED_SLOT); the Ashen Robe, a robe in the pack,
        a priest and level 4 don't."""
        data = ravlog.RavGameData(FakeGuest(), 0x4982)

        def robe(plus, slot=0x09):
            rec = bytearray(ravager.ITEM_SIZE)
            struct.pack_into("<H", rec, 0x0A, ravager.mod_type(game.ROBE_TYPE))
            rec[0x13], rec[0x16] = slot, plus
            return [(1, bytes(rec), bytes(game.ITEM_TYPE_SIZE))]
        for worn, bit, level, total, want in ((robe(2), kits.WIZARD, 1, 3, 4), (robe(2), kits.WIZARD, 3, 2, 3),
                                              (robe(2), kits.WIZARD, 4, 2, 2), (robe(2), kits.WIZARD, 2, 0, 0),
                                              (robe(1), kits.WIZARD, 1, 3, 3), (robe(2, 20), kits.WIZARD, 1, 3, 3),
                                              (robe(2), kits.PRIEST, 1, 3, 3), ([], kits.WIZARD, 1, 3, 3)):
            data._worn = lambda c, lists=None, worn=worn: worn
            with self.subTest(worn=worn, bit=bit, level=level):
                self.assertEqual(data.robe_slots(0, bit, level, total), want)


class CeramicsPassTests(unittest.TestCase):
    """The transferred party's ceramic pieces (ravtransfer's CERA chunks) added to the party's money once a member
    is in a new game's party (RavDiceLog._ceramics_pass), once a roster place (the game's number CERAMICS_PAID)."""

    def tearDown(self):
        ravlog.restore_layout()

    def setUp(self):
        import tempfile
        from dsloader import ravtransfer as rt
        self.dir = tempfile.TemporaryDirectory()
        chunks = {}
        for place, name, share in ((38, b"Lex", 501), (32, b"Jenna", 500)):
            cre = bytearray(rt.CREATURE)
            cre[rt.CREATURE_NAME:rt.CREATURE_NAME + len(name)] = name
            chunks[("CHAR", place)] = dataitems_chunk(bytes(cre))
            chunks[("CACT", place)] = bytes((place, 0x80))
            chunks[("CERA", place)] = rt.ceramics_record(share, name, 0x8000 + place)
        with open(os.path.join(self.dir.name, rt.ROSTER), "wb") as f:
            f.write(rt._gff_file(chunks))
        ravlog.apply_layout()
        self.log = log = ravlog.RavDiceLog(FakeGuest())
        self.ds, self.numbers = 0x4982, 0x60000
        self.money_at = (0x1000 + game.MONEY_SEG) * 16 + game.MONEY
        self.pointer = (0x1000 + game.MONEY_SEG) * 16 + game.LIVE_NUMBERS
        struct.pack_into("<HH", log.guest.mem, self.pointer, 0, self.numbers >> 4)
        struct.pack_into("<I", log.guest.mem, self.money_at, 5000)
        self.names = [b"Lex", b"Mara", b"Jenna", b""]
        self.known = {b"Lex": 0x8026, b"Mara": 0x8015, b"Jenna": 0x8020}  # (their numbers)
        self.clock = 233

        def creature(i):
            rec = bytearray(game.CREATURE_SIZE)
            rec[rt.CREATURE_NAME:rt.CREATURE_NAME + len(self.names[i])] = self.names[i]
            struct.pack_into("<H", rec, rt.CREATURE_NUMBER, self.known.get(self.names[i], 0))
            return bytes(rec)
        log.game = types.SimpleNamespace(creature=creature, guest=log.guest, ds=self.ds, load_seg=0x1000,
                                         game_time=lambda: self.clock, creating=lambda: False)
        log._quick_dir = self.dir.name
        log._party_changed_at = 0.0

    def run_pass(self):
        self.log._ceramics_at, self.log._ceramics_up = None, 0.0
        with mock.patch.object(ravlog.ravager, "is_wotr_dir", lambda d, *_: d == self.dir.name), \
                mock.patch.object(ravlog.ownsaves, "bring", side_effect=AssertionError("a look copies no save")):
            return self.log._ceramics_pass()

    def money(self):
        return struct.unpack_from("<I", self.log.guest.mem, self.money_at)[0]

    def bring(self, **stories):
        """The roster with a story (its flags) for each member named."""
        from dsloader import carried, gff, ravtransfer as rt
        path = os.path.join(self.dir.name, rt.ROSTER)
        with open(path, "rb") as f:
            chunks = gff.read_gff(f.read())
        for (place, name) in ((38, "Lex"), (32, "Jenna")):
            if name in stories:
                chunks[(rt.STORY_CHUNK, place)] = bytes(stories[name]).ljust(carried.STORY_SIZE, b"\0")
        with open(path, "wb") as f:
            f.write(rt._gff_file(chunks))

    def words(self):
        from dsloader import carried
        return bytes(self.log.guest.mem[self.numbers + carried.WORDS[0] * 2:][:len(carried.WORDS) * 2])

    def test_the_story_once(self):
        """The first member with a story tells it, with the money, once in a game; another's never mixes in."""
        from dsloader import carried
        lex, jenna = bytearray(95), bytearray(95)
        lex[138 // 8] |= 1 << 138 % 8  # (the last battle won)
        jenna[64 // 8] |= 1 << 64 % 8
        self.bring(Lex=lex, Jenna=jenna)
        self.assertEqual(self.run_pass()[-1], "Lex brings the story so far from Shattered Lands")
        told = self.words()
        self.assertEqual(told, carried.words(bytes(lex).ljust(carried.STORY_SIZE, b"\0")))
        self.names = [b"Jenna", b"", b"", b""]
        self.assertNotIn("Jenna brings the story so far from Shattered Lands", self.run_pass())
        self.assertEqual(self.words(), told)

    def test_no_story(self):
        """A party taken across by an older Loader, or one whose chunk is damaged, starts with none."""
        self.assertFalse([line for line in self.run_pass() if "story" in line])
        self.assertEqual(self.words(), bytes(16))

    def test_no_later_story(self):
        """A game begun with an older transfer doesn't get the story of a later one in the same roster place (#1549).
        One who joins it now brings theirs."""
        self.names = [b"Lex", b"", b"", b""]
        self.run_pass()
        before = self.words()
        won = bytearray(95)
        won[138 // 8] |= 1 << 138 % 8
        self.bring(Lex=won, Jenna=won)
        self.assertEqual(self.run_pass(), [])
        self.assertEqual(self.words(), before)
        self.names[1] = b"Jenna"
        self.assertEqual(self.run_pass()[-1], "Jenna brings the story so far from Shattered Lands")

    def test_paid_once(self):
        self.addCleanup(self.dir.cleanup)
        out = self.run_pass()
        self.assertEqual(out, ["The party keeps the ceramic pieces it brought from Shattered Lands, and doesn't get a new game's 5,000",
                               "Lex brings 501 ceramic pieces from Shattered Lands (the party's money: 501)",
                               "Jenna brings 500 ceramic pieces from Shattered Lands (the party's money: 1,001)"])
        self.assertEqual(self.money(), 1001)
        paid = struct.unpack_from("<H", self.log.guest.mem, self.numbers + ravlog.CERAMICS_PAID * 2)[0]
        self.assertEqual(paid, (1 << 6) | 1)
        self.assertEqual(self.run_pass(), [])  # (dropped and added again, a game loaded again: nothing more)
        self.assertEqual(self.money(), 1001)

    def write_roster(self, shares):
        """A roster of an older Loader's: the shares by name alone."""
        from dsloader import ravtransfer as rt
        chunks = {}
        for place, name, share in shares:
            cre = bytearray(rt.CREATURE)
            cre[rt.CREATURE_NAME:rt.CREATURE_NAME + len(name)] = name
            chunks[("CHAR", place)] = dataitems_chunk(bytes(cre))
            chunks[("CACT", place)] = b"\x18\x80"
            chunks[("CERA", place)] = rt.CERAMICS_NO_NUMBER.pack(share, name)
        with open(os.path.join(self.dir.name, rt.ROSTER), "wb") as f:
            f.write(rt._gff_file(chunks))

    def test_an_empty_purse_leaves_the_5000_out(self):
        """A party that had no money in Shattered Lands starts with none, not the new game's 5,000 (Codex's review)."""
        self.addCleanup(self.dir.cleanup)
        self.write_roster(((38, b"Lex", 0), (32, b"Jenna", 0)))
        out = self.run_pass()
        self.assertEqual(out[0], "The party keeps the ceramic pieces it brought from Shattered Lands, and doesn't get a new game's 5,000")
        self.assertEqual(self.money(), 0)
        paid = struct.unpack_from("<H", self.log.guest.mem, self.numbers + ravlog.CERAMICS_PAID * 2)[0]
        self.assertEqual(paid, (1 << 6) | 1)

    def test_a_new_name(self):
        """EDIT NAME on a crossed member before START GAME: the share and the story come all the same, by its number
        (the roster keeps the old name), and another of the old name brings none of it."""
        self.addCleanup(self.dir.cleanup)
        self.bring(Lex=b"\1")
        self.names[:2] = b"Rex", b"Lex"
        self.known.update({b"Rex": 0x8026, b"Lex": 0x8015})
        self.assertEqual(self.run_pass()[1:],
                         ["Rex brings 501 ceramic pieces from Shattered Lands (the party's money: 501)",
                          "Jenna brings 500 ceramic pieces from Shattered Lands (the party's money: 1,001)",
                          "Rex brings the story so far from Shattered Lands"])

    def test_two_members_of_one_name(self):
        """Two members named alike each bring their own share (Codex's review of PR 755)."""
        self.addCleanup(self.dir.cleanup)
        self.write_roster(((38, b"Lex", 501), (32, b"Lex", 500)))
        self.names[:] = [b"Lex", b"Mara", b"Lex", b""]
        self.assertEqual(len(self.run_pass()), 3)
        self.assertEqual(self.money(), 1001)
        paid = struct.unpack_from("<H", self.log.guest.mem, self.numbers + ravlog.CERAMICS_PAID * 2)[0]
        self.assertEqual(paid, (1 << 6) | 1)
        self.assertEqual(self.run_pass(), [])
        self.assertEqual(self.money(), 1001)

    def test_one_of_two_of_one_name_after_a_load(self):
        """One of two members named alike in the party, paid, then a load: the other's share isn't paid to him
        (Codex's #882): the name's Nth member in the party is its Nth place in the roster, paid or not."""
        self.addCleanup(self.dir.cleanup)
        self.write_roster(((32, b"Lex", 500), (38, b"Lex", 500)))
        self.names[:] = [b"Lex", b"Mara", b"", b""]
        self.assertEqual(len(self.run_pass()), 2)  # (the 5,000 left out, Lex's 500)
        self.assertEqual(self.money(), 500)
        at = self.numbers + ravlog.CERAMICS_PAID * 2
        self.assertEqual(struct.unpack_from("<H", self.log.guest.mem, at)[0], 1)
        for _ in range(2):  # (an ordinary pass, and one after a load: the same party, the same mask)
            self.assertEqual(self.run_pass(), [])
            self.assertEqual(self.money(), 500)
            self.assertEqual(struct.unpack_from("<H", self.log.guest.mem, at)[0], 1)
        self.names[:] = [b"Lex", b"Mara", b"Lex", b""]  # (the second Lex joins: his own share)
        self.assertEqual(len(self.run_pass()), 1)
        self.assertEqual(self.money(), 1000)
        self.assertEqual(struct.unpack_from("<H", self.log.guest.mem, at)[0], (1 << 6) | 1)

    def test_an_unreadable_roster_is_tried_again(self):
        """The roster unreadable for one pass (the game writing it) doesn't lose the party's money (Codex's review)."""
        from dsloader import ravtransfer as rt
        self.addCleanup(self.dir.cleanup)
        path = os.path.join(self.dir.name, rt.ROSTER)
        os.rename(path, path + ".away")
        self.log._ceramics_at, self.log._ceramics_up = None, 0.0
        with mock.patch.object(ravlog.ravager, "is_wotr_dir", lambda d, *_: d == self.dir.name):
            self.assertEqual(self.log._ceramics_pass(), [])
            os.rename(path + ".away", path)
            self.assertEqual(len(self.log._ceramics_pass()), 3)
        self.assertEqual(self.money(), 1001)

    def test_money_already_changed_is_kept(self):
        """Only the new game's own 5,000 is left out: money other than that (spent, or found) stays, the shares on it."""
        self.addCleanup(self.dir.cleanup)
        struct.pack_into("<I", self.log.guest.mem, self.money_at, 4200)
        self.assertEqual(len(self.run_pass()), 2)
        self.assertEqual(self.money(), 5201)

    def test_no_one_transferred_keeps_the_5000(self):
        self.addCleanup(self.dir.cleanup)
        self.names[:] = [b"Mara", b"", b"", b""]
        self.assertEqual(self.run_pass(), [])
        self.assertEqual(self.money(), 5000)

    def test_not_past_the_first_day_nor_on_the_creation_screen(self):
        self.addCleanup(self.dir.cleanup)
        self.clock = game.DAY
        self.assertEqual(self.run_pass(), [])
        self.clock = 233
        self.log.game.creating = lambda: True
        self.assertEqual(self.run_pass(), [])
        self.assertEqual(self.money(), 5000)

    def test_not_before_the_game_starts(self):
        """The party ADDed on the title menu is there before the game, its money 0, and START GAME then sets the
        money. Nothing paid then (nor with no numbers), nor while the money is new; the party change not used up."""
        self.addCleanup(self.dir.cleanup)
        mem = self.log.guest.mem
        pointer = self.pointer
        kept = bytes(mem[pointer:pointer + 4])
        mem[pointer:pointer + 4] = bytes(4)
        self.assertEqual(self.run_pass(), [])
        self.assertIsNone(self.log._ceramics_up)
        mem[pointer:pointer + 4] = kept
        struct.pack_into("<I", mem, self.money_at, 0)  # (the title menu's 0: START GAME makes it 5000)
        self.assertEqual(self.run_pass(), [])
        self.assertIsNone(self.log._ceramics_up)
        struct.pack_into("<I", mem, self.money_at, 5000)
        with mock.patch.object(ravlog.ravager, "is_wotr_dir", lambda d, *_: d == self.dir.name):
            self.assertEqual(self.log._ceramics_pass(), [])  # (the numbers just there: LOAD_SETTLE first)
            self.log._ceramics_up -= dicelog.LOAD_SETTLE
            self.assertEqual(len(self.log._ceramics_pass()), 3)
        self.assertEqual(self.money(), 1001)

    def test_only_once_a_party_change(self):
        self.addCleanup(self.dir.cleanup)
        self.log._ceramics_at = self.log._party_changed_at
        with mock.patch.object(ravlog.ravager, "is_wotr_dir", lambda d, *_: d == self.dir.name):
            self.assertEqual(self.log._ceramics_pass(), [])
        self.assertEqual(self.money(), 5000)

    def test_read_only_after(self):
        self.addCleanup(self.dir.cleanup)
        self.run_pass()
        dropped = self.log.guest.dropped
        self.log.guest.write(self.money_at, b"\0\0\0\0")
        self.assertEqual((self.log.guest.dropped, self.money()), (dropped + 1, 1001))


def dataitems_chunk(cre):
    from dsloader import dataitems
    return dataitems.chunk([dataitems.Record(1, 1, 2, 0, 0, cre)], dataitems.HEADER.pack(dataitems.END, 1, 2, 0, 0, 0))


class LookTests(unittest.TestCase):
    """The sequel's damage resistance (85052h's classes) and the Look box's lines from it."""

    def test_resist_percent(self):
        # class 9 (1038h): weapons only from +1; class 6 (half 86h): fire, cold, electricity halved
        self.assertEqual(ravlog.resist_percent(0x1038, 0, 0x10), 0)
        self.assertEqual(ravlog.resist_percent(0x1038, 0, 0x10 | 0x1000), 100)
        self.assertEqual(ravlog.resist_percent(0x3038, 0, 0x10 | 0x1000), 0)
        self.assertEqual(ravlog.resist_percent(0, 0x86, 0x202), 50)
        self.assertEqual(ravlog.resist_percent(0x7FF, 0x14, 0x202), 0)
        self.assertEqual(ravlog.resist_percent(0x7FF, 0x14, 0x10), 50)  # (weapons: no magic needed)

    def _lines(self, resist, immune, half, hp=25, mr=0):
        ravlog.apply_layout()
        try:
            from dsloader import ravager
            rec = bytearray(ravager.CREATURE_SIZE)
            rec[0:2] = hp.to_bytes(2, "little")
            rec[ravager.creature_field(0x1F)] = 15
            rec[ravlog.CREATURE_RESIST] = resist
            rec[0x21:0x2F] = b"Giant Skeleton"
            sheet = bytearray(ravager.SHEET_SIZE)
            sheet[0x08:0x0A] = (25).to_bytes(2, "little")
            gd = types.SimpleNamespace(creature=lambda i: bytes(rec), sheet=lambda i: bytes(sheet),
                                       counted_ac=lambda i: 6, creature_name=lambda i: "Giant Skeleton")
            real = ravlog.resist_masks
            ravlog.resist_masks = lambda g, r: (immune, half)
            try:
                return ravlog.monster_lines(gd, 20, None, mr)
            finally:
                ravlog.resist_masks = real
        finally:
            ravlog.restore_layout()

    def test_more_hit_points_than_the_sheets(self):
        """One the game made with more than its sheet's most: "HP 53/50" (a psurlon, 2026-12-27)."""
        self.assertEqual(self._lines(2, 0x7FF, 0x14, 28)[0][0], "HP 28/28 AC 6")

    def test_spells_immune(self):
        short, full = self._lines(2, 0x7FF, 0x14)
        self.assertEqual(short, ["HP 25/25 AC 6", "THAC0 15", "IMM SPELLS PSI"])
        self.assertIn("Immune to spells and psionic attacks.", full)

    def test_needs_a_magic_weapon(self):
        short, full = self._lines(9, 0x1038, 0)
        self.assertEqual(short[-1], "NEEDS +1 WEAPON")
        self.assertIn("Only +1 or better weapons hurt it.", full)

    def test_magic_resistance_as_spells_meet_it(self):
        """The number handed in (resistance.against's), not the sheet's (issue 1961)."""
        short, full = self._lines(0, 0, 0, mr=40)
        self.assertEqual(short[0], ravlog.monsters.LOOK_SIDE + "MR 40")
        self.assertIn("magic resistance 40%", full[0])

    def test_the_sequels_amulet_and_lower_resistance_count(self):
        ravlog.apply_layout()
        try:
            effect = types.SimpleNamespace(owner=30, id=game.LOW_RESISTANCE_EFFECT)
            gd = types.SimpleNamespace(magic_resistance=lambda c: 50, combatant_creature=lambda c: 20, effects=lambda: [effect],
                                       wears_type=lambda c, kind, slot: (c, kind, slot) == (20, 131, 8), spells_manual=lambda: True,
                                       effect_amount=lambda owner, e: 9)
            self.assertEqual(ravlog.resistance.against(gd, 30)[0], 26)  # 50 + 15 - (30 + 9)
            self.assertEqual(ravlog.resistance.against(gd, 31)[0], 65)  # (the effect is another's)
        finally:
            ravlog.restore_layout()

    def test_devourer(self):
        short, full = self._lines(17, 0, 0)
        self.assertEqual(short[-1], "+3 WPN 1/HIT")
        self.assertTrue(full[-1].startswith("Only +3 or better weapons hurt it, for 1 point a hit. A spell does 1 point"))


class EffectTests(unittest.TestCase):
    def tearDown(self):
        ravlog.restore_layout()

    def test_names_from_the_program(self):
        g = FakeGuest()
        load = 0x1A2
        names = ["None", "Acid", "Adrenalin Control", "Animal Affinity", "Anti Magic Shell", "Armor"] + [""] * 107
        for n, name in enumerate(names):
            at = load * 16 + ravlog.EFFECT_RECORDS + n * ravlog.EFFECT_RECORD
            g.mem[at:at + len(name)] = name.encode()
        got = ravlog.effect_names(g, load)
        self.assertEqual((got[5], got[1], 12 in got), ("Armor", "Acid", False))
        # the new spells' records are past the game's own, which writes there as it runs
        at = load * 16 + ravlog.EFFECT_RECORDS + ravspells.GRACE_EFFECT * ravlog.EFFECT_RECORD
        g.mem[at:at + 6] = b"C\x15\0\2\0\2"
        got = ravlog.effect_names(g, load)
        self.assertEqual((got[5], got[ravspells.GRACE_EFFECT]), ("Armor", "Cat's Grace"))
        g.mem[load * 16 + ravlog.EFFECT_RECORDS + 7 * ravlog.EFFECT_RECORD] = 0xFF  # (not names: none)
        self.assertEqual(ravlog.effect_names(g, load), {})

    def test_profile_effect_numbers(self):
        ravlog.apply_layout()
        self.assertEqual((game.PARALYZED_EFFECT, game.MIRROR_EFFECT, game.EFFECT_BLESSED, game.AFRAID_EFFECT),
                         (69, 46, 9, 35))
        self.assertEqual(game.STINK_EFFECT, ravager.NAUSEATED)  # (DSCLOG2's stinkpots)
        self.assertEqual((game.EFFECTS_SEG, game.EFFECTS_OFF), (0x3E71, 0x24D))


class ChangeLineTests(unittest.TestCase):
    """Shattered Lands' effect, PSP and ability score lines in the sequel (RavDiceLog: effect_changes,
    _psp_ability_changes), on a party in fake memory at the sequel's creature layout."""
    DS, CREATURES = 0x1000, 0x30000

    def tearDown(self):
        ravlog.restore_layout()

    def make(self):
        g = FakeGuest()
        log = ravlog.RavDiceLog(g)
        struct.pack_into("<HH", g.mem, self.DS * 16 + game.CREATURES_PTR, 0, self.CREATURES >> 4)
        for m, name in enumerate(("Gerakis", "Ar'Anda")):
            c = self.CREATURES + m * game.CREATURE_SIZE
            struct.pack_into("<hh", g.mem, c, 50, 40)  # (HP, PSP)
            g.mem[c + game.CREATURE_STATUS] = 1
            g.mem[c + game.CREATURE_ABILITIES:c + game.CREATURE_ABILITIES + 6] = bytes((18, 15, 16, 13, 15, 14))
            g.mem[c + game.CREATURE_NAME:c + game.CREATURE_NAME + len(name)] = name.encode()
        test = self

        class Game(ravlog.RavGameData):
            effects: list = []

            def game_time(self):
                return 100

            def party_signature(self):
                return ("Gerakis", "Ar'Anda")

            def effect_records(self):
                return list(self.effects)

            def effect_deadlines(self):
                return {}

            def combatant_name(self, combatant):
                return self.creature_name(combatant)

            def spells_manual(self):
                return False

        log.game = Game(log.guest, self.DS, 0)
        log._party_changed_at = -1000.0  # (no load settling)
        log._party = log.game.party_signature()
        return g, log

    def test_psp_spent_and_regained(self):
        g, log = self.make()
        self.assertEqual(game.CREATURE_PSP, 2)  # (the sequel's: SL's, below 0Eh)
        self.assertEqual(log._psp_ability_changes(10.0), [])  # (the first look only records)
        struct.pack_into("<h", g.mem, self.CREATURES + game.CREATURE_SIZE + game.CREATURE_PSP, 32)
        self.assertEqual(log._psp_ability_changes(11.0), ["    Ar'Anda spends 8 PSP (40 -> 32)"])
        struct.pack_into("<h", g.mem, self.CREATURES + game.CREATURE_SIZE + game.CREATURE_PSP, 35)
        self.assertEqual(log._psp_ability_changes(12.0), ["    Ar'Anda regains 3 PSP (32 -> 35)"])

    def test_an_ability_score_once_it_holds(self):
        g, log = self.make()
        self.assertEqual(game.CREATURE_ABILITIES, 0x19)  # (the sequel's: SL's 22h less 9)
        log._psp_ability_changes(10.0)
        g.mem[self.CREATURES + game.CREATURE_ABILITIES] = 21  # (Gerakis's STR: Strength)
        self.assertEqual(log._psp_ability_changes(11.0), [])  # (seen once: it must hold)
        self.assertEqual(log._psp_ability_changes(12.0), ["    Gerakis's STR 18 -> 21"])

    def test_none_while_a_game_loads(self):
        g, log = self.make()
        log._psp_ability_changes(10.0)
        struct.pack_into("<h", g.mem, self.CREATURES + game.CREATURE_PSP, 1)
        log._party_changed_at = 11.0
        self.assertEqual(log._psp_ability_changes(11.5), [])

    def test_the_round_in_view_gone_with_a_game_loaded(self):
        """The round the window's line and the panel's header keep in view (DiceLog.round_status, the
        sequel's as it is): gone once an earlier save is loaded in the fight (_party_check: the clock gone
        back), as in Shattered Lands."""
        _, log = self.make()
        clock = [600]
        log.game.game_time = lambda: clock[0]
        log._party_check(100.0)
        log._round_time, log.round_number = 600, 3
        log.round_order = [(0, "Gerakis", 25), (1, "Ar'Anda", 22)]
        self.assertEqual(log.round_status()["round"], 3)
        clock[0] = 300
        log._party_check(200.0)
        self.assertIsNone(log.round_status())

    def test_a_spells_hp_lines_end_with_a_game_loaded(self):
        """... and a spell rolled shortly before the load is not the doing of hit points changed after it
        has settled (the hit points' lines are Shattered Lands': DiceLog.hp_changes)."""
        g, log = self.make()
        clock = [600]
        log.game.game_time = lambda: clock[0]
        log.game.combatants = lambda: {0: 0, 1: 1}
        log.game.spell_name = lambda spell: "Fireball"
        log.hp_changes(100.0)  # (the first look)
        log._party_check(100.0)
        log._spell_cast(27, 101.0)
        clock[0] = 300
        log.hp_changes(102.0)
        self.assertTrue(log._party_check(102.0))
        after = 102.0 + dicelog.LOAD_SETTLE
        self.assertFalse(log._party_check(after))
        struct.pack_into("<h", g.mem, self.CREATURES, 55)
        self.assertEqual(log.hp_changes(after), ["  Gerakis now 55 HP (+5)"])

    def test_another_saves_hit_points_are_no_wounds(self):
        """A game loaded: the difference between the two saves' hit points isn't told ("Terrannus now 1/64 HP (-39)",
        2026-12-27), and the next wound is."""
        g, log = self.make()
        clock = [600]
        log.game.game_time = lambda: clock[0]
        log.game.combatants = lambda: {0: 0, 1: 1}
        log._hp_pass(100.0)
        log._hp_pass(110.0)
        clock[0] = 300
        struct.pack_into("<h", g.mem, self.CREATURES, 9)
        self.assertEqual(log._hp_pass(111.0), [])
        struct.pack_into("<h", g.mem, self.CREATURES, 4)
        self.assertEqual(log._hp_pass(120.0), ["  Gerakis now 4 HP (-5)"])

        def read_in():  # (the map begins to be read in the middle of the look)
            struct.pack_into("<h", g.mem, self.CREATURES, 50)
            screen[0] = dicelog.quicksave.MAP_LOADS
            return changes(121.0)
        changes, screen = log.hp_changes, [dicelog.quicksave.ON_MAP]
        log._map_loads = lambda: screen[0] == dicelog.quicksave.MAP_LOADS
        log.hp_changes = lambda now: read_in()
        self.assertEqual(log._hp_pass(121.0), [])
        self.assertEqual(log._hp[0], 4)

    def test_brain_eater_owns_the_effect(self):
        g, log = self.make()
        ravlog.rebind("EFFECT_NAMES", {24: "Devouring Brain"})
        ravlog.rebind("EFFECT_RULES", {})
        log._name = lambda n: ("Mind Flayer", "Shandra")[n]
        log.effect_changes(10.0)
        log.game.effects = [(game.Effect(0, 1, 24), 3, 1)]
        self.assertEqual(log.effect_changes(11.0), ["Mind Flayer uses Devouring Brain on Shandra"])

    def test_effects_start_and_end_with_the_sequels_names_and_rules(self):
        g, log = self.make()
        names = {9: "Blessed", 13: "Blur", 42: "Hasted", 120: "Own Effect"}
        sl = {name: n for n, name in ravlog.SL_EFFECT_NAMES.items()}
        rules = ravlog.effect_rules(names, ravlog.SL_EFFECT_RULES)
        self.assertEqual(rules[9], ravlog.SL_EFFECT_RULES[sl["Blessed"]])  # (SL's 7: "+1 to hit, +1 on saves")
        self.assertEqual(rules[42], ravlog.SL_EFFECT_RULES[sl["Hasted"]])
        self.assertNotIn(120, rules)  # (a name only the sequel has: no rule)
        # two are named Berserk: Tenser's Transformation's (102) is no fighting for a random side
        rules = ravlog.effect_rules({7: "Berserk", 102: "Berserk"}, ravlog.SL_EFFECT_RULES)
        self.assertEqual(rules[7], ravlog.SL_EFFECT_RULES[sl["Berserk"]])
        self.assertEqual(rules[102], ravlog.OWN_EFFECT_RULES[102])
        rules = ravlog.effect_rules(names, ravlog.SL_EFFECT_RULES)
        ravlog.rebind("EFFECT_NAMES", names)
        ravlog.rebind("EFFECT_RULES", rules)
        self.assertEqual(log.effect_changes(10.0), [])  # (the first look only records)
        log.game.effects = [(game.Effect(0, 1, 9), 3, 1), (game.Effect(1, 1, 42), 41, 2)]
        lines = log.effect_changes(11.0)
        self.assertEqual(lines, ["Ar'Anda gives Blessed to Gerakis: +1 to hit, +1 on saves",
                                 "Hasted on Ar'Anda: double movement and attacks; ends Slow"])
        log.game.effects = [(game.Effect(1, 1, 42), 41, 2)]
        self.assertEqual(log.effect_changes(12.0), ["Blessed ends on Gerakis"])

    def test_what_only_brings_a_spell_is_no_news(self):
        """Dispel Magic reaches its creatures by a Can't Cast of no time: the log said it was given and had ended."""
        g, log = self.make()
        ravlog.rebind("EFFECT_NAMES", {68: "Can't Cast", 70: "Petrified"})
        ravlog.rebind("EFFECT_RULES", {})
        kept = (game.Effect(0, 1, 68), 232, 1)  # (Disruption's: one that lasts)
        self.assertEqual(log.effect_changes(10.0), [])
        log.game.effects = [kept, (game.Effect(1, 1, 68), 26, 2)]
        self.assertEqual(log.effect_changes(11.0), ["Ar'Anda gives Can't Cast to Gerakis"])
        log.game.effects = [(game.Effect(0, 1, 68), 150, 3), (game.Effect(0, 1, 70), 78, 4)]
        self.assertEqual(log.effect_changes(12.0), ["Can't Cast ends on Gerakis"])  # (dispelled)
        log.game.effects = []
        self.assertEqual(log.effect_changes(13.0), [])

    def test_initiative_effects(self):
        """The sequel's initiative routine (8594Bh): Improved Haste's Hasted goes first, Haste's gets +2."""
        effects = ravlog.EFFECTS["INITIATIVE_EFFECTS"]
        self.assertEqual({n: effects[n] for n in (112, 10, 42, 51, 91, 103)}, {112: -4, 10: -2, 42: 2, 51: 40, 91: -2, 103: 50})

    def test_after_rolls_runs_them(self):
        g, log = self.make()
        calls = []
        log._psp_ability_changes = lambda now: calls.append("psp") or []
        log.effect_changes = lambda now=0.0: calls.append("effects") or []
        log._after_rolls(False, 1.0)
        self.assertEqual(calls, ["psp", "effects"])


class NameTests(unittest.TestCase):
    def test_names_by_line_from_one(self):
        g = FakeGuest()
        names = ["Tombstone", "Olive Branch", "One-use Scroll"] + [f"n{i}" for i in range(20)] + ["Lotulis", "Polearm", "Longsword"]
        at = 0x73000
        data = "\r\x00".join(names).encode("latin1") + b"\r\x00\x00\x00"
        g.mem[at:at + len(data)] = data
        gd = ravlog.RavGameData.__new__(ravlog.RavGameData)
        gd.guest = g
        self.assertEqual(gd.item_name(1), "Tombstone")
        self.assertEqual(gd.item_name(26), "Longsword")  # (Ar'anda's, in a running game)
        self.assertEqual(gd.item_name(24), "Lotulis")  # (the Draxans', as the Look box has it)
        self.assertEqual(gd.item_name(999), "item 999")



class PowerNameTests(unittest.TestCase):
    def test_monster_power_named_as_sl_names_it(self):
        """The sequel's table labels its monsters' powers "Mons305": named by the effect the power puts on, taken
        by its name (the sequel's Paralyzed is 69, SL's 34), as a thri-kreen's bite is in Shattered Lands."""
        from unittest import mock
        gd = ravlog.RavGameData.__new__(ravlog.RavGameData)
        ravlog.apply_layout()  # (its own numbers for the effects, POWER_EFFECT_NAMES among them: taken for Shattered
        self.addCleanup(ravlog.restore_layout)  #  Lands', a feyr's fear was "special attack 294", 2026-12-27)
        effects = {305: 69, 294: 35, 272: 66}
        with mock.patch.object(ravlog.RavGameData, "spell_names", [""] * 270 + [f"Mons{n}" for n in range(270, 308)]), \
                mock.patch.object(ravlog.RavGameData, "power_effect", lambda self, s: effects.get(s, 0)), \
                mock.patch.object(ravlog.RavGameData, "_power_dice", lambda self, s: ""):
            self.assertEqual([gd.spell_name(n) for n in (305, 294, 272, 307, 275, 283)],
                             ["Paralyzing attack", "Fear attack", "Entangling attack", "special attack",
                              "Corroding touch", "Corroding touch"])

    def test_turn_undead_is_the_sequels_spell(self):
        """Turn Undead is the sequel's spell 306 (the table's "Mons306"); SL's 190 is its Conjure Fire
        Elemental, which floated "Turn Undead" over its caster and counted as it in the fight's summary."""
        from unittest import mock
        names = [""] * 190 + ["Conjure Fire Elemental"] + [""] * 115 + ["Mons306"]
        log = ravlog.RavDiceLog(FakeGuest(0x10000))  # (the sequel's layout from here)
        self.addCleanup(ravlog.restore_layout)
        log.game = ravlog.RavGameData.__new__(ravlog.RavGameData)
        floated = []
        with mock.patch.object(ravlog.RavGameData, "spell_names", names), \
                mock.patch.object(log, "_name", lambda c: "Dag"), \
                mock.patch.object(log, "_float", lambda who, text, *a: floated.append(text)), \
                mock.patch.object(log, "_fire_sun", lambda *a: ""), \
                mock.patch("dsloader.sizes.not_person", lambda *a: None), \
                mock.patch("dsloader.immunity.reason", lambda *a: None):
            for spell in (190, 306):
                record = bytearray(dicelog.Entry.SIZE)
                struct.pack_into("<H", record, 6, spell)
                struct.pack_into("<HHH", record, 20, 0, 1, spell)
                struct.pack_into("<H", record, 184, dicelog.KIND_CAST)
                log.describe(dicelog.Entry.parse(bytes(record)))
        self.assertEqual(floated, ["Conjure Fire Elemental", "Turn Undead"])

    def test_power_past_255_keeps_its_dice(self):
        """Issue #550: the damage dice come from the sequel's own record (its powers go past 255), so power 278,
        6d6 fire, is "Fire attack (6d6)" as SL's record 181 is, not a "special attack"."""
        from unittest import mock
        gd = ravlog.RavGameData.__new__(ravlog.RavGameData)
        rec = bytearray(game.SPELL_SIZE)
        rec[0x1D], rec[0x1E] = 6 << 3, 6  # six dice, of six sides, none more by level
        struct.pack_into("<H", rec, 0x1A, 0x0002)  # fire
        with mock.patch.object(ravlog.RavGameData, "spell_names", [""] * 278 + ["Mons278"]), \
                mock.patch.object(ravlog.RavGameData, "spell_record", lambda self, s: bytes(rec) if s == 278 else b""), \
                mock.patch.object(ravlog.RavGameData, "power_effect", lambda self, s: 0):
            rule = gd.spell_damage(278)
            self.assertEqual((rule.base_dice, rule.sides), (6, 6))
            self.assertEqual(gd.spell_name(278), "Fire attack (6d6)")


class LayoutHolderTests(unittest.TestCase):
    """apply_layout rebinds the sequel's values in its declared holders only (ravlog._layout_holders: the
    code audit's S1); any other module reads them through game at the time of use. This fails on a module
    keeping a copy of one of those names with Shattered Lands' value (from .game import NAME, or its own
    constant equal to it): the sequel would read Shattered Lands' value, or a constant of its own that is
    the same by chance would once have been rebound unasked."""

    def test_no_copies(self):
        import importlib
        import pkgutil
        import dsloader
        for info in pkgutil.iter_modules(dsloader.__path__):
            try:
                importlib.import_module("dsloader." + info.name)
            except ImportError:  # (the window's own modules, without tkinter)
                pass
        profile = ravlog.layout()
        holders = ravlog._layout_holders()
        copies = []
        for name, module in sorted(sys.modules.items()):
            if not name.startswith("dsloader.") or module is None or module in holders:
                continue
            for key in profile:
                if key not in vars(module) or not hasattr(game, key) or getattr(game, key) == profile[key]:
                    continue
                # (the sequel's value too, but in its own modules: one first imported while the sequel is
                # attached, as spellbook by an earlier test here, copies that)
                own = name.startswith("dsloader.rav")
                if vars(module)[key] == getattr(game, key) or not own and vars(module)[key] == profile[key]:
                    copies.append(f"{name}.{key}")
        self.assertEqual(copies, [], "read these through game (game.NAME), not a copy")
class PassStepTests(unittest.TestCase):
    """The sequel's pass is taken from Shattered Lands' named steps (dicelog.DiceLog.PASS, the code
    audit's S2): every one of those is in the sequel's pass or left out with a reason, so a step added to
    Shattered Lands' pass can't be missed by the sequel without a word (as its flush once was)."""

    def test_every_step_taken_or_left_out(self):
        sl = [s.name for s in dicelog.DiceLog.PASS]
        sequel = [s.name for s in ravlog.RavDiceLog.PASS]
        self.assertEqual(len(set(sl)), len(sl))
        self.assertEqual(len(set(sequel)), len(sequel))
        self.assertEqual(sorted(set(sl) - set(sequel) - set(ravlog.PASS_LEFT_OUT)), [],
                         "Shattered Lands' new steps: take them in ravlog.RavDiceLog.PASS or say why not in PASS_LEFT_OUT")
        self.assertEqual(sorted(set(ravlog.PASS_LEFT_OUT) & set(sequel)), [])
        self.assertEqual(sorted(set(ravlog.PASS_LEFT_OUT) - set(sl)), [])
        self.assertTrue(all(ravlog.PASS_LEFT_OUT.values()))

    def test_phases(self):
        for steps in (dicelog.DiceLog.PASS, ravlog.RavDiceLog.PASS):
            phases = [s.phase for s in steps]
            self.assertEqual(phases.count(dicelog.CHECK), 1)
            check = phases.index(dicelog.CHECK)
            self.assertNotIn(dicelog.EFFECTS, phases[check:])  # (effects before the loading check)
            self.assertFalse({dicelog.LOADED, dicelog.AFTER_CHECK} & set(phases[:check]))
            self.assertEqual(steps[-1].name, "flush")

    def test_dressed_as_a_game_begins(self):
        # (both games dress the party on every pass, a game just loaded or begun too: SL's waited
        #  LOAD_SETTLE (LOADED), and the new game's opening, drawn once behind its messages, showed
        #  Gerakis stock at the gate till "Step forward", in DOSBox and on Dark Sun Recompiled alike)
        for steps in (dicelog.DiceLog.PASS, ravlog.RavDiceLog.PASS):
            dress = next(s for s in steps if s.name == "dress")
            self.assertEqual(dress.phase, dicelog.EACH)

if __name__ == "__main__":
    unittest.main()


class StealthPortTests(unittest.TestCase):
    """SL's stealth (stealth.py) in the sequel: its positions, regions, footprint, dying and dead, the
    Elvenkind types; the Loader's word in DSCLOG2's header (STEALTH, +204) the only write."""
    DS = 0x4982

    def tearDown(self):
        ravlog.restore_layout()

    def test_tyr_roofs_apply_to_each_member(self):
        from dsloader import stealth
        ravlog.apply_layout()
        gd = mock.Mock(area_sky={})
        gd.region.return_value = 0x32
        with mock.patch.object(stealth, "square", side_effect=[(107, 8), (90, 82)]):
            self.assertFalse(stealth.daylight(gd, 0))
            self.assertTrue(stealth.daylight(gd, 1))

    def test_rule_ported(self):
        self.assertEqual(ravager.RULES_PORTED & game.RULE_STEALTH, game.RULE_STEALTH)

    def test_layout(self):
        from dsloader import stealth
        sl = (stealth.POSITIONS, stealth.POSITION_SIZE, stealth.OUTDOORS, stealth.STATUS_GONE, game.ELVEN_CLOAK_TYPE)
        ravlog.apply_layout()
        self.assertEqual((stealth.POSITIONS, stealth.POSITION_SIZE), (0x67C5, 0x25))
        self.assertEqual(stealth.STATUS_GONE, (4, 7))
        self.assertEqual(stealth.SHEET_FOOTPRINT, ravager.sheet_field(0x3D))
        self.assertEqual((game.ELVEN_CLOAK_TYPE, game.ELVEN_BOOTS_TYPE),
                         (ravager.mod_type(134), ravager.mod_type(135)))
        self.assertEqual((game.BACK_GIRDLE_TYPE, game.URNST_GIRDLE_TYPE, game.MR_AMULET_TYPE), (129, 130, 131))
        ravlog.restore_layout()
        self.assertEqual((stealth.POSITIONS, stealth.POSITION_SIZE, stealth.OUTDOORS, stealth.STATUS_GONE,
                          game.ELVEN_CLOAK_TYPE), sl)

    def test_thief_effects_by_the_sequels_numbers(self):
        """The effects that rule a thief skill out are SL's by name in the sequel's numbers: its 25 is Detect
        Invisible (a thief in Tyr hid at 0 with it), Mirror Images (46) rules hiding out."""
        ravlog.apply_layout()
        self.assertNotIn(25, game.THIEF_BLOCKED)
        self.assertEqual(game.THIEF_BLOCKED[46], (4,))
        self.assertEqual(game.THIEF_CERTAIN, {26: (2,), 53: (4,)})

    def test_daylight_by_region(self):
        """Under the open sky in Tyr, the forest, the Jann's desert, the Silt Sea islands and the clouds;
        not in the Veiled Alliance's headquarters, the mines, the volcano, Under Tyr."""
        from dsloader import stealth
        g = FakeGuest()
        ravlog.apply_layout()
        data = ravlog.RavGameData(g, self.DS)
        for region, sun in ((0x32, True), (0x01, True), (0x3B, True), (0x41, True), (0x42, True),
                            (0x33, False), (0x38, False), (0x3D, False), (0x45, False), (0x36, False)):
            struct.pack_into("<H", g.mem, self.DS * 16 + 0x140C, region)
            with self.subTest(region=hex(region)):
                self.assertEqual(stealth.daylight(data, 0), sun)

    def test_square_from_the_sequels_positions(self):
        from dsloader import stealth
        g = FakeGuest()
        ravlog.apply_layout()
        struct.pack_into("<HH", g.mem, self.DS * 16 + 0x67C5 + 2 * 0x25, 0x123, 0x456)
        self.assertEqual(stealth.square(ravlog.RavGameData(g, self.DS), 2), (0x12, 0x45))

    def test_hidden_word_written(self):
        """_set_stealth writes DSCLOG2's STEALTH and, hidden, the hiding's sound (SOUND_REQ, by SL's number:
        DSCLOG2's PLAY_SOUND turns it into the sequel's); on a change it asks for the view drawn again
        (VIEW_REDRAW), so the see-through figure turns solid at once; no change, no redraw."""
        from dsloader import sounds, stealth
        g = FakeGuest()
        log = ravlog.RavDiceLog(g)
        log.tsr_hdr = 0xC91D0
        redraw = log.tsr_hdr + ravlog.FK_VIEW_REDRAW
        struct.pack_into("<H", g.mem, log.tsr_hdr + dicelog.TSR_SOUND_REQ, 0xFFFF)
        log._set_stealth(True, 2)
        self.assertEqual(struct.unpack_from("<H", g.mem, log.tsr_hdr + stealth.TSR_STEALTH)[0], 4)
        self.assertEqual(struct.unpack_from("<H", g.mem, log.tsr_hdr + dicelog.TSR_SOUND_REQ)[0], sounds.HIDE_SOUND)
        self.assertEqual(struct.unpack_from("<H", g.mem, redraw)[0], 1)
        self.assertEqual(g.writes, 3)
        struct.pack_into("<H", g.mem, redraw, 0)  # (the helper drew it)
        log._set_stealth(True, 1, keep=4)  # (another member hides while the first waits, hidden)
        self.assertEqual(struct.unpack_from("<H", g.mem, log.tsr_hdr + stealth.TSR_STEALTH)[0], 6)
        log._set_stealth(False, keep=4)
        struct.pack_into("<H", g.mem, redraw, 0)
        log._set_stealth(True, 2)
        self.assertEqual(struct.unpack_from("<H", g.mem, redraw)[0], 0)
        struct.pack_into("<H", g.mem, log.tsr_hdr + dicelog.TSR_SOUND_REQ, 0xFFFF)  # (played)
        log._set_stealth(False)
        self.assertEqual(struct.unpack_from("<H", g.mem, log.tsr_hdr + stealth.TSR_STEALTH)[0], 0)
        self.assertEqual(struct.unpack_from("<H", g.mem, log.tsr_hdr + dicelog.TSR_SOUND_REQ)[0], 0xFFFF)
        self.assertEqual(struct.unpack_from("<H", g.mem, redraw)[0], 1)

    def test_turn_lines_with_the_rule(self):
        log = ravlog.RavDiceLog(FakeGuest())
        log.hp_changes = lambda now: []
        log.turn_lines = lambda: ["Lex's turn"]
        log.game = ravlog.RavGameData(log.guest, self.DS, rules=game.RULE_STEALTH)
        self.assertIn("Lex's turn", log._after_rolls(False, 1.0))
        log.game = ravlog.RavGameData(log.guest, self.DS, rules=0)
        self.assertNotIn("Lex's turn", log._after_rolls(False, 2.0))


class ChargeLabelTests(unittest.TestCase):
    """Names over figures' charges ("Armor: 3 left", labels.py) in the sequel: SL's charges pass (DiceLog.
    count_charges) on the sequel's effect records (load + 3E71h:24Dh) and event queues (DS:2A63h, 2A6Bh),
    so the charge routine's 2d4 is known behind the overlay manager's INT 3Fh stub too."""
    DS = 0x4982

    def tearDown(self):
        ravlog.restore_layout()

    def test_queue_places(self):
        ravlog.apply_layout()
        self.assertEqual((game.EVENT_QUEUE, game.EVENT_COUNT, game.EVENT_SIZE), (0x2A63, 0x2A6B, 0x11))

    def test_armor_charge_floats_over_its_owner(self):
        from unittest import mock
        from dsloader import labels
        from test_dicelog import entry, raw_for, words
        g = FakeGuest()
        seg, hdr, off = 0xC91B, 0x20, 0x2000
        base = seg * 16 + hdr
        struct.pack_into("<H", g.mem, base + dicelog.TSR_HDR_OFF, hdr)
        struct.pack_into("<HHH", g.mem, base + labels.TSR_TAIL_SEG, seg, 0, off)
        log = ravlog.RavDiceLog(g)
        log.tsr_hdr = base
        load = self.DS - ravager.DGROUP
        ravlog.rebind("SPELLS_SEG", (ravlog.SPELLS_AT + 0x10 - game.SPELLS_OFF) // 16 - load)  # (as attach)
        ravlog.rebind("EFFECT_NAMES", {5: "Armor"})  # (... the sequel's names, from its program)
        armor, owner, eid = 5, 2, 5  # (the sequel's Armor effect, 5; its spell's record lasting by charges)
        table = bytearray(ravlog.SPELL_COUNT * 32)
        struct.pack_into("<h", table, armor * 32 + 7, -1)
        log.guest.spells = bytes(table)
        log.game = ravlog.RavGameData(log.guest, self.DS, rules=0)
        struct.pack_into("<h", g.mem, self.DS * 16 + 0x2100, 1)  # (EFFECT_COUNT: one effect)
        struct.pack_into("<hhhBBB", g.mem, (load + 0x3E71) * 16 + 0x24D, owner, owner, armor, eid, 0, 3)
        trap = dicelog.OVERLAY_TRAP + bytes(8)  # (the charge routine's return made a stub: in the sequel's overlays)
        e = [entry(raw_for(f, 4), dicelog.DICE_SITE, words(0, 0, 2, 4), words(0, 0, owner, eid), parent_code=trap)
             for f in (3, 1, 2, 4)]
        shown = []
        log._labels_font_tried = True
        with mock.patch.object(ravlog.RavGameData, "spell_names", [""] * armor + ["Armor"]), \
                mock.patch.object(log._labels, "show", lambda guest, hdr, thing, text, *a: shown.append((thing, text))):
            log.count_charges(e)
            lines = [line for x in e for line in log.describe(x)]
        self.assertEqual(lines, ["    Armor on {}: one charge used, 4 left".format(log._name(owner)),
                                 "    Armor on {}: one charge used, 3 left".format(log._name(owner))])
        self.assertEqual(shown, [(owner, "Armor: 4 left"), (owner, "Armor: 3 left")])
        self.assertEqual(log.guest.dropped, 0)

    def test_effect_ends_from_the_queue(self):
        """An effect's end in the sequel's event queue, found by its owner and handle."""
        g = FakeGuest()
        ravlog.apply_layout()
        load = self.DS - ravager.DGROUP
        data = ravlog.RavGameData(ravlog.ReadOnlyGuest(g), self.DS)
        struct.pack_into("<h", g.mem, self.DS * 16 + 0x2100, 1)
        struct.pack_into("<hhhBBB", g.mem, (load + 0x3E71) * 16 + 0x24D, 1, 1, 300, 9, 7, 15)
        queue = 0x6F100
        struct.pack_into("<HH", g.mem, self.DS * 16 + 0x2A63, queue & 0xF, queue >> 4)
        struct.pack_into("<h", g.mem, self.DS * 16 + 0x2A6B, 1)
        struct.pack_into("<iBhB", g.mem, queue, 5000, 7, 1, 7)
        self.assertEqual(data.effect_deadlines(), {(1, 7): 5000})


class BlastSaveCreationTests(unittest.TestCase):
    """Psionic Blast's wounds given back (DSCLOG2's BLAST_HP, +1814), the sequel's saving throw's d20 (its
    frame's [BP-0Ah] pointer) and the creation screen's tries (RL_TRY, +280/+282)."""
    DS, CREATURES, SHEETS, HDR = 0x1000, 0x30000, 0x20000, 0xC91B0

    def tearDown(self):
        ravlog.restore_layout()

    def make(self):
        g = FakeGuest()
        log = ravlog.RavDiceLog(g)  # (the sequel's layout from here)
        log.tsr_hdr = self.HDR
        struct.pack_into("<HH", g.mem, self.DS * 16 + game.SHEETS_PTR, 0, self.SHEETS >> 4)
        struct.pack_into("<HH", g.mem, self.DS * 16 + game.CREATURES_PTR, 0, self.CREATURES >> 4)
        fighting = [True]

        class Game(ravlog.RavGameData):
            def combatant_creature(self, combatant):
                return combatant

            def in_combat(self):
                return fighting[0]

            def game_time(self):
                return 100

        log.game = Game(log.guest, self.DS, 0)
        c = self.CREATURES + game.CREATURE_SIZE  # (member 1: 8 of 40 HP, Okay)
        struct.pack_into("<h", g.mem, c, 8)
        g.mem[c + game.CREATURE_STATUS] = game.STATUS_OKAY
        struct.pack_into("<H", g.mem, c + game.CREATURE_SHEET_INDEX, 1)
        g.mem[c + game.CREATURE_NAME:c + game.CREATURE_NAME + 4] = b"Lex\0"
        struct.pack_into("<h", g.mem, self.SHEETS + game.SHEET_SIZE + game.SHEET_MAX_HP, 40)
        return g, log, fighting

    def test_blast_given_back_at_the_fight_end(self):
        from dsloader import psiblast
        g, log, fighting = self.make()
        self.assertEqual(psiblast.TSR_BLAST, 1814)
        struct.pack_into("<4h", g.mem, self.HDR + psiblast.TSR_BLAST, 0, 24, 0, 0)
        self.assertEqual(log._blast_pass(0.0), [])
        fighting[0] = False
        self.assertEqual(log._blast_pass(1.0), [])
        out = log._blast_pass(1.0 + psiblast.FIGHT_OVER)
        self.assertEqual(len(out), 1, out)
        self.assertIn("+24 HP, now 32/40", out[0])
        self.assertEqual(struct.unpack_from("<h", g.mem, self.CREATURES + game.CREATURE_SIZE)[0], 32)
        self.assertEqual(struct.unpack_from("<4h", g.mem, self.HDR + psiblast.TSR_BLAST), (0, 0, 0, 0))
        self.assertEqual(log.guest.dropped, 0)

    def test_save_roll_by_the_sequels_frame(self):
        """The d20 is the saving throw's when its frame's [BP-0Ah]:[BP-8] points at the target's record."""
        g, log, _ = self.make()
        at = self.CREATURES + game.CREATURE_SIZE
        frame = {-0x0A: at & 0xF, -0x08: at >> 4, -0x1E: 0, -0x1C: 0}
        e = types.SimpleNamespace(parent_arg=lambda off: 1 if off == 6 else None,
                                  parent_local=lambda off: frame.get(off), parent_code=b"")
        self.assertTrue(log._is_save_roll(e))
        e.parent_code = dicelog.ABJURE_ROLL_RETURN  # (Abjure's d20, its frame the same there: "from spell -980")
        self.assertFalse(log._is_save_roll(e))
        e.parent_code = b""
        frame[-0x08] += 1
        self.assertFalse(log._is_save_roll(e))

    def test_creation_tries(self):
        """Each ability's best of its four 4d4, +4 and the race's adjustment, from DSCLOG2's RL_TRIES once
        RL_SEQ has moved; the scores read from the creature being made (DS:142Dh)."""
        g, log, _ = self.make()
        sheet, creature, load = 0x40000, 0x40100, 0x100
        log.game.load_seg = load
        struct.pack_into("<HH", g.mem, self.DS * 16 + 0x1429, 0, sheet >> 4)
        struct.pack_into("<HH", g.mem, self.DS * 16 + 0x142D, 0, creature >> 4)
        g.mem[sheet + game.SHEET_RACE] = 1
        g.mem[sheet + game.SHEET_CLASSES:sheet + game.SHEET_CLASSES + 3] = bytes((0, 0, 0))
        adjust = (load + 0x3E4F) * 16 + 0x120 + 6  # (race 1's: +1 DEX)
        g.mem[adjust + 1] = 1
        g.mem[creature + game.CREATURE_ABILITIES:creature + game.CREATURE_ABILITIES + 6] = \
            bytes((16, 17, 14, 12, 10, 9))
        log._creation_tries_moved(0.0)  # (the first look: the count noted)
        g.mem[self.HDR + 282:self.HDR + 306] = bytes((12, 9, 8, 7, 12, 11, 10, 9, 10, 8, 6, 5,
                                                       8, 6, 5, 4, 6, 6, 5, 4, 5, 5, 4, 4))
        struct.pack_into("<H", g.mem, self.HDR + 280, 24)
        self.assertEqual(log._creation_pass(1.0), [])  # (the die still moving)
        out = log._creation_pass(1.0 + dicelog.CREATION_HP_WAIT)
        self.assertEqual(out[0], "Character creation, STR 16: best of four 4d4 (12, 9, 8, 7) = 12, +4 = 16")
        self.assertIn("DEX 17: best of four 4d4 (12, 11, 10, 9) = 12, +4, +1 ", out[1])
        self.assertEqual(out[-1], "Character creation: the six scores add up to 78")
        # (a gladiator: the manual's least STR 13, as the Loader's least_scores has the sequel raise it)
        g.mem[sheet + game.SHEET_CLASSES] = 4
        g.mem[self.HDR + 282:self.HDR + 286] = bytes((5, 4, 4, 4))
        g.mem[creature + game.CREATURE_ABILITIES] = 13
        struct.pack_into("<H", g.mem, self.HDR + 280, 48)
        log._creation_pass(2.0)
        out = log._creation_pass(3.0)
        self.assertEqual(out[0], "Character creation, STR 13: best of four 4d4 (5, 4, 4, 4) = 5, +4 = 9, "
                                 "raised to 13 (the Gladiator's minimum)")

    def test_the_rings_creation_dice_say_nothing(self):
        """An ability's 4d4 reaches the ring too (DSCLOG2 records every call of the dice routine), the few of
        a tumbling die's that the ring keeps: the creation lines are RL_TRIES' (test_creation_tries), so the
        ring's dice say nothing, and are not kept as dice no spell claimed ("Dice: 4d4 = [1 + 2 + 3 + 4] = 10"
        for each try). The 16 bytes after the routine's dice call (6C57Dh) are the patched game's."""
        _, log, _ = self.make()
        for face in (1, 2, 3, 4):
            e = SpellRollTests.roll(face, 4, 0, bytes.fromhex("83c404cdf551908946fe3bc67e038b76"), count=4)
            self.assertEqual(log.describe(e), [])
        self.assertEqual(log.flush(60.0, force=True), [])

    def test_the_rings_creation_hit_dice_say_nothing(self):
        """A hit die on the creation screen is rolled on a party member's sheet: no "7th Ranger level" of that
        member's, with that member's CON; a real level, with the screen gone, still has its line."""
        g, log, _ = self.make()
        sheet = self.SHEETS
        g.mem[sheet + game.SHEET_CLASSES], g.mem[sheet + game.SHEET_LEVELS] = 11, 7
        g.mem[sheet + game.SHEET_ABILITIES + 2] = 19
        e = SpellRollTests.roll(8, 10, 0, dicelog.LEVEL_HP_RETURNS[1])
        e.parent_arg = {6: 0, 8: 11, 0x0A: 7}.get
        with mock.patch.object(log, "_level_hp", return_value=["a level"]):
            self.assertEqual(log.describe(e), ["a level"])
            struct.pack_into("<HH", g.mem, self.DS * 16 + ravlog.RAV_CREATION_WINDOWS[0], 0, 0x5000)
            self.assertEqual(log.describe(e), [])

    def test_creation_dice_code_is_the_patchs(self):
        """The code the log knows the 4d4 by is what the Loader's patch leaves after the dice call (rl_try: the
        game's "add ax,[42DAh]" under "add sp,4"; with the sequel's files, DSUN_WOTR, those bytes its own),
        which neither game's program has (Shattered Lands' with DSUN_SL)."""
        patch = next(p for p in ravager.PATCHES if p.name == "rl_try")
        self.make()  # (the sequel's layout)
        self.assertEqual(dicelog.CREATION_ABILITY_RETURN, bytes.fromhex("83c404") + patch.replacement)
        folder = os.environ.get("DSUN_WOTR")
        if folder:
            with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
                exe = f.read()
            self.assertEqual(exe[patch.offset - 3:patch.offset + 4], bytes.fromhex("83c404") + patch.original)
            self.assertEqual(exe.count(dicelog.CREATION_ABILITY_RETURN), 0)  # (nowhere before the patch)
        folder = os.environ.get("DSUN_SL")
        if folder:
            with open(os.path.join(folder, "DSUN.EXE"), "rb") as f:
                self.assertEqual(f.read().count(dicelog.CREATION_ABILITY_RETURN), 0)


class StartGearTests(unittest.TestCase):
    """The sequel's items for fuller starting gear (ravlog.RAV_PLAIN, RAV_LEATHER, RAV_CLOAK): each record its
    type at +0Ah, a weapon of the kind it is listed under (ravager.rav_kinds), in no list and no slot; with
    the sequel there, each the record of one of OBJEX.GFF's objects (its own picture, value and name)."""

    def test_records(self):
        from dsloader import ravager, ravlog
        kinds = ravager.rav_kinds()
        for kind, choices in ravlog.RAV_PLAIN.items():
            for type_, rec in choices:
                self.assertEqual(len(rec), ravager.ITEM_SIZE)
                self.assertEqual(struct.unpack_from("<H", rec, 0x0A)[0], type_)
                self.assertEqual(kinds.get(type_), kind, type_)
                self.assertEqual((struct.unpack_from("<H", rec, 4)[0], rec[0x13], rec[0x16]), (9999, 0xFF, 0))
        self.assertEqual([struct.unpack_from("<H", r, 0x0A)[0] for _, r in ravlog.RAV_LEATHER], [32, 3, 64])

    @unittest.skipUnless(os.environ.get("DSUN_WOTR"), "DSUN_WOTR: the player's Wake of the Ravager folder")
    def test_from_the_game(self):
        import glob
        from dsloader import dataitems, gff, itemprices, ravlog
        path = next(f for f in glob.glob(os.path.join(os.environ["DSUN_WOTR"], "*")) if f.lower().endswith("objex.gff"))
        objects = gff.read_gff(open(path, "rb").read())
        records = set()
        for key, chunk in objects.items():
            if key[0] == "RDFF":
                try:
                    recs, _ = dataitems.records(chunk)
                except Exception:
                    continue
                for r in recs[:1]:  # (at its price as the Loader's copy has it)
                    data = r.data[:0x17]
                    price = itemprices.sequel_price(data) if len(data) == 0x17 else None
                    records.add(data if price is None else itemprices.repriced(data, price))
        ours = [r for c in ravlog.RAV_PLAIN.values() for _, r in c] + [r for _, r in ravlog.RAV_LEATHER] + [ravlog.RAV_CLOAK]
        for rec in ours:
            self.assertIn(rec, records, rec.hex())

    def test_rebound(self):
        """While the sequel's layout is on, startgear's items are the sequel's."""
        from dsloader import ravlog, startgear
        sl = startgear.LEATHER
        ravlog.apply_layout()
        try:
            self.assertIs(startgear.LEATHER, ravlog.RAV_LEATHER)
            self.assertIs(startgear._weapon, ravlog.rav_weapon)
            from dsloader import ravarrows, weaponchoice  # (a Battle Dancer's bow and the sequel's Arrows)
            self.assertEqual(weaponchoice.arrows(ravlog.RAV_PLAIN[weaponchoice.BOW][0][1]), ravarrows.PLAIN_ARROWS)
        finally:
            ravlog.restore_layout()
        self.assertIs(startgear.LEATHER, sl)
        from dsloader import weaponchoice
        self.assertIsNot(weaponchoice.arrows, ravlog.rav_arrows)
