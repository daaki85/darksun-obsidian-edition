"""The party's way into Wake of the Ravager (dsloader/ravtransfer.py): SSI's CHARTRAN in Python.

The records are made up here (no game file needed); with DSUN_WOTR naming the player's Wake of the
Ravager folder, the playtest kit's saves go through the real ITEMS.BIN and OBJEX.GFF too. On those
saves the module's chunks were found equal to CHARTRAN's byte for byte (2026-11-22,
playtest/logs/2026-11-22-ravager-transfer-format.md)."""

import json
import os
import shutil
import struct
import sys
import tempfile
import unittest
from unittest import mock
from unittest import mock
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gamefolder import link  # noqa: E402
from dsloader import dataitems, folderlock, game, gff, ravtransfer as rt  # noqa: E402

WOTR = os.environ.get("DSUN_WOTR")
SAVES = os.path.join(os.path.dirname(__file__), "..", "..", "playtest", "saves")


def sl_item(obj, nxt=rt.NONE, contents=rt.NONE, slot=4, plus=0):
    rec = bytearray(rt.SL_ITEM)
    struct.pack_into("<hHHHH", rec, 0, -obj, 0, nxt, 0, contents)
    rec[0x0A:0x0C] = struct.pack("<H", 60)
    rec[0x0C:0x0E] = b"\x83\x09"  # (dropped)
    rec[0x10], rec[0x11], rec[0x12], rec[0x14] = 6, slot, 0x46, plus
    return bytes(rec)


def wotr_record(obj, kind, power, name, uses=0):
    rec = bytearray(rt.ITEM)
    struct.pack_into("<hHHHHH", rec, 0, -obj, 0, rt.NONE, 0, rt.NONE, kind)
    rec[0x0E], rec[0x10], rec[0x12], rec[0x13], rec[0x14] = uses, power, 6, 0xFF, name
    head = dataitems.Record(1, 0, 1, 1, 0, bytes(rec))
    return dataitems.chunk([head], dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0))


def made_save(names=("Lex", "Jenna")):
    """Two members: Lex with a sword (counterpart 704) worn and a bag holding a ring (no counterpart);
    Jenna with nothing. Lex knows wizard spells 0, 35 and 34 (dropped) and a priest's 70; power 3."""
    creatures, sheets = bytearray(rt.SL_CREATURE * 4), bytearray(rt.SL_SHEET * 4)
    for m, name in enumerate(names):
        at = m * rt.SL_CREATURE
        struct.pack_into("<HHHH", creatures, at, 0x17 + m, 0x15, m, 0x8001 + m)
        struct.pack_into("<HHH", creatures, at + 8, 10 if m == 0 else rt.NONE, rt.NONE, rt.NONE)
        creatures[at + rt.SL_NAME:at + rt.SL_NAME + len(name)] = name.encode()
        creatures[at + 0x22:at + 0x28] = bytes([18, 17, 16, 15, 14, 13])  # (not these: the sheet's)
        sheets[m * rt.SL_SHEET:(m + 1) * rt.SL_SHEET] = bytes(range(m, m + rt.SL_SHEET))
    items = bytearray(rt.SL_ITEM * 4)
    items[1 * rt.SL_ITEM:2 * rt.SL_ITEM] = sl_item(1010, nxt=2, slot=0, plus=1)
    items[2 * rt.SL_ITEM:3 * rt.SL_ITEM] = sl_item(2419, contents=11)
    items[3 * rt.SL_ITEM:4 * rt.SL_ITEM] = sl_item(2431)
    lists = bytearray(3 * 12)
    struct.pack_into("<BH", lists, 30, 1, 1)
    struct.pack_into("<BH", lists, 33, 1, 3)
    spells = bytearray(rt.SL_SPELLS * 4)
    for s in (0, 34, 35, 70):
        spells[s] = 1
    powers = bytearray(rt.SL_POWERS * 4)
    powers[3] = 8
    return {("SAVE", rt.CREATURES): bytes(creatures), ("SAVE", rt.SHEETS): bytes(sheets),
            ("SAVE", rt.ITEMS): bytes(items), ("SAVE", rt.LISTS): bytes(lists),
            ("SAVE", rt.SPELLS): bytes(spells), ("SAVE", rt.POWERS): bytes(powers)}


def made_sequel():
    objects = {("RDFF", 704): wotr_record(704, 20, 0, 0x30), ("RDFF", rt.MONEY_BAG): wotr_record(900, 9, 0, 8)}
    return rt.Sequel({1010: 704}, objects)


class TablesTests(unittest.TestCase):
    def test_spells(self):
        self.assertEqual([rt.spell_place(s) for s in (0, 33, 34, 35, 41, 42, 43, 48, 49, 50, 51, 52, 63, 64, 65, 68, 69)],
                         [0, 33, 34, None, 40, None, 41, 46, None, 49, 50, 52, 63, 64, None, 67, None])

    @unittest.skipUnless(os.environ.get("DSUN_SL") and os.environ.get("DSUN_WOTR"), "needs both games")
    def test_spells_by_name(self):
        """Every wizard spell lands on the sequel's of its name, and only those the sequel has (#1472: Minor
        Malison and Lower Resistance were lost, and given for Monster Summoning I and III); an item's the same."""
        from dsloader import gff, ravlog
        with open(os.path.join(os.environ["DSUN_SL"], "RESOURCE.GFF"), "rb") as f:
            ours = gff.read_gff(f.read())
        with open(os.path.join(os.environ["DSUN_WOTR"], "RESOURCE.GFF"), "rb") as f:
            theirs = ravlog.spell_table(f.read())[1]
        plain = lambda name: name.upper().replace(" ", "")
        more = {"DOMINATION": "DOMINATE", "LOWER RESISTANCE": "LOWER RESISTANCE TO MAGIC",
                "MINOR GLOBE OF INVULNERABILITY": "M GLOBE OF INVULNERABILITY"}
        items = rt.spell_map(ours, theirs)
        for spell in range(rt.WIZARD_SPELLS):
            name = ours["SPIN", spell + 1].split(b":")[0].decode("latin1").strip().upper()
            place = rt.spell_place(spell)
            if place is None:
                self.assertNotIn(plain(name), map(plain, theirs))
            else:
                self.assertEqual(plain(theirs[place]), plain(more.get(name) or rt.SPELL_ALIASES.get(name, name)))
            self.assertEqual(items.get(spell), place, name)

    def test_powers(self):
        row = bytes([0, 8, 0x0C, 4] + [0] * 16 + [0x10] + [0] * 13)
        powers, disciplines = rt.powers_known(row)
        self.assertEqual(powers[:4], bytes([0, 2, 2, 0]))  # (4: not a bit CHARTRAN keeps)
        self.assertEqual(powers[20], 4)
        self.assertEqual(disciplines, bytes([1 | 4]))
        self.assertEqual(rt.powers_known(bytes(34))[1], b"\0")

    def test_counterparts_first_wins(self):
        self.assertEqual(rt.counterparts(struct.pack("<HHHH", 5, 6, 5, 7)), {5: 6})


class RosterTests(unittest.TestCase):
    def setUp(self):
        self.out, self.moved = rt.roster(made_save(), made_sequel())

    def test_members_and_numbers(self):
        self.assertEqual([m.name for m in self.moved], ["Lex", "Jenna"])
        self.assertEqual(sorted(k for k in self.out if k[0] == "CHAR"), [("CHAR", 34), ("CHAR", 35)])
        self.assertEqual(self.out[("CACT", 35)], struct.pack("<H", 0x8001))

    def test_records(self):
        recs, end = dataitems.records(self.out[("CHAR", 35)])
        self.assertEqual([(r.level, r.of, r.kind, r.number, r.flags) for r in recs],
                         [(1, 5, 2, 0, 0), (3, 0, 3, 0, 15), (2, 0, 1, 1, 16), (4, 2, 1, 2, 2), (2, 3, 1, 3, 4)])
        self.assertEqual(end, dataitems.HEADER.pack(0xFF, 5, 2, 0, 0, 0))
        cre, sheet = recs[0].data, recs[1].data
        self.assertEqual((len(cre), cre[0x21:0x24], cre[0x19:0x1F], cre[0x17]), (0x31, b"Lex", bytes(range(0x1B, 0x21)), 7))
        self.assertEqual((len(sheet), sheet[0x0E], sheet[0x12], sheet[0x37]), (0x42, 0x10, 0x18, 0x3D))

    def test_mod_bytes_kept(self):
        """SL +42h-+45h whole at +3Ch-+3Fh both ways: the kit's and the new spells' bytes stay above the
        sound words (the Loader's copy of the game reads only their low bytes: ravager's sound_3c, sound_3e)."""
        self.assertEqual(rt.MOD_SHEET_BYTES, (0x3D, 0x3F))
        self.assertEqual(dataitems.records(self.out[("CHAR", 35)])[0][1].data[0x3C:0x40], bytes((0x42, 0x43, 0x44, 0x45)))
        out, _ = rt.roster(made_save(), scroll_sequel())
        self.assertEqual(dataitems.records(out[("CHAR", 35)])[0][1].data[0x3C:0x40], bytes((0x42, 0x43, 0x44, 0x45)))

    def test_specs_on_the_loader_sheet(self):
        """The Loader's way: a 48h sheet (ravager.SHEET_SIZE), SL's weapon specs and starting roll packed
        at +42h..+44h (the age at +41h), +45h..+47h 0; nothing there for a sheet with neither; SPST
        CHARTRAN's 9 bytes both ways; CHARTRAN's way the game's 42h sheet."""
        from dsloader import game, ravager
        save = made_save()
        sheets = bytearray(save[("SAVE", rt.SHEETS)])
        sheets[game.SPEC_SLOTS:game.SPEC_SLOTS + 4] = game.packed_specs([3, 0, 5], age=5, roll=9)
        sheets[rt.SL_SHEET + game.SPEC_SLOTS:rt.SL_SHEET + game.SPEC_SLOTS + 4] = bytes(4)
        save[("SAVE", rt.SHEETS)] = bytes(sheets)
        out, _ = rt.roster(save, scroll_sequel())
        lex, jenna = (dataitems.records(out[("CHAR", n)])[0][1].data for n in (35, 34))
        self.assertEqual((len(lex), len(jenna)), (ravager.SHEET_SIZE, ravager.SHEET_SIZE))
        # (V3: the first spec, then the others ascending)
        self.assertEqual(game.specs_of(lex[0x42:0x45] + b"\0"), (bytes((3, 5, 0, 0)), 9))
        self.assertEqual((lex[0x41], lex[0x45:]), (5, bytes(3)))
        self.assertEqual(jenna[0x42:], bytes(6))
        self.assertEqual(lex[4:0x42], rt.sheet(sheets[:rt.SL_SHEET])[4:0x41] + lex[0x41:0x42])
        self.assertEqual(struct.unpack_from("<I", lex, 0)[0], game.XP_CAP // 3)  # (its XP held: sl_xp_share)
        self.assertEqual(out[("SPST", 35)], bytes([1, 0, 0, 0, 4, 0, 0, 0, 0]))
        chartran, _ = rt.roster(save, made_sequel())
        self.assertEqual(len(dataitems.records(chartran[("CHAR", 35)])[0][1].data), 0x42)
        self.assertEqual(chartran[("SPST", 35)], bytes([1, 0, 0, 0, 4, 0, 0, 0, 0]))
        # (whatever layout is on: the transfer reads SL's sheet as SL's)
        from dsloader import ravlog
        ravlog.apply_layout()
        try:
            again = dataitems.records(rt.roster(save, scroll_sequel())[0][("CHAR", 35)])[0][1].data
        finally:
            ravlog.restore_layout()
        self.assertEqual(again, lex)
        # (an old unpacked SL sheet: its specs a byte each, packed here, no roll)
        sheets[game.SPEC_SLOTS:game.SPEC_SLOTS + 4] = bytes((2, 1, 0, 0))
        save[("SAVE", rt.SHEETS)] = bytes(sheets)
        old = dataitems.records(rt.roster(save, scroll_sequel())[0][("CHAR", 35)])[0][1].data
        self.assertEqual((game.specs_of(old[0x42:0x45] + b"\0"), old[0x41]), ((bytes((2, 1, 0, 0)), None), 0))

    def test_xp_held_at_sl_cap(self):
        """The Loader's way, XP past Shattered Lands' cap stays behind (the owner's, 2026-11-25): a fighter's
        2,000,000 arrives as 749,999, a fighter/thief's as 374,999, a human's as the cap less its old
        class's level's XP, XP below the share as it is; CHARTRAN's way, as it is; the report says so."""
        def sl_sheet(xp, race, classes, levels):
            rec = bytearray(rt.SL_SHEET)
            struct.pack_into("<I", rec, 0, xp)
            rec[rt.SL_SHEET_RACE] = race
            rec[rt.SL_SHEET_CLASSES:rt.SL_SHEET_CLASSES + 3] = bytes(classes)
            rec[rt.SL_SHEET_LEVELS:rt.SL_SHEET_LEVELS + 3] = bytes(levels)
            return bytes(rec)
        from dsloader import tables
        cases = ((sl_sheet(2000000, 3, (9, 0, 0), (10, 0, 0)), 749999),
                 (sl_sheet(2000000, 3, (9, 17, 0), (9, 11, 0)), 374999),
                 (sl_sheet(2000000, 3, (9, 11, 17), (8, 9, 11)), 249999),
                 (sl_sheet(2000000, 1, (11, 2, 0), (10, 7, 0)), 749999 - tables.XP["cleric"][6]),
                 (sl_sheet(100000, 3, (9, 0, 0), (7, 0, 0)), 100000))
        for rec, want in cases:
            self.assertEqual(struct.unpack_from("<I", rt.sheet(rec, loader=True), 0)[0], want)
            self.assertEqual(struct.unpack_from("<I", rt.sheet(rec), 0)[0], struct.unpack_from("<I", rec, 0)[0])
        moved = [rt.Moved(0, "Lex", [], 35, "", {}, (2000000, 749999))]
        self.assertIn("Lex: add them with ADD, under CREATE CHARACTERS; XP 749,999 (the save had 2,000,000, "
                      "Shattered Lands' cap)", rt.player_report(moved, None, [], {}.get))

    def test_items(self):
        recs, _ = dataitems.records(self.out[("CHAR", 35)])
        sword, bag, ring = (r.data for r in recs[2:])
        self.assertEqual(struct.unpack_from("<hH", sword, 0x00)[0], -704)
        self.assertEqual((sword[0x0A], sword[0x13], sword[0x16], sword[0x14]), (20, 0, 1, 0x30))
        self.assertEqual(struct.unpack_from("<H", bag, rt.ITEM_CONTENTS)[0], 11)
        self.assertEqual((struct.unpack_from("<h", ring, 0)[0], ring[0x0A], ring[0x0C]), (-900, 9, 0))
        self.assertEqual(self.moved[0].items, [(1010, 704), (2419, 900), (2431, 900)])

    def test_spells_and_powers(self):
        self.assertEqual(self.out[("SPST", 35)], bytes([1, 0, 0, 0, 4, 0, 0, 0, 0]))
        self.assertEqual(self.out[("PSST", 35)][3], 2)
        self.assertEqual(self.out[("PSIN", 35)], b"\x01")

    def test_bags_last_first(self):
        save = made_save()
        items = bytearray(save[("SAVE", rt.ITEMS)] + rt.SL_ITEM * b"\0")
        items[1 * rt.SL_ITEM:2 * rt.SL_ITEM] = sl_item(2419, nxt=2, contents=12)  # two bags, the first holding item 4
        items[4 * rt.SL_ITEM:5 * rt.SL_ITEM] = sl_item(2431)
        lists = bytearray(save[("SAVE", rt.LISTS)] + bytes(3))
        struct.pack_into("<BH", lists, 36, 1, 4)
        save[("SAVE", rt.ITEMS)], save[("SAVE", rt.LISTS)] = bytes(items), bytes(lists)
        out, _ = rt.roster(save, made_sequel())
        recs, _ = dataitems.records(out[("CHAR", 35)])
        self.assertEqual([(r.level, r.of, r.number, r.flags) for r in recs[2:]],
                         [(2, 0, 1, 16), (4, 2, 2, 2), (2, 3, 3, 4), (2, 2, 4, 4)])

    def test_counterpart_without_record(self):
        sequel = made_sequel()
        sequel.counterparts[1010] = 2228  # (as ITEMS.BIN pairs 1572: a picture, no record)
        _, moved = rt.roster(made_save(), sequel)
        self.assertEqual(moved[0].items[0], (1010, rt.MONEY_BAG))

    def test_broken_list(self):
        save = made_save()
        items = bytearray(save[("SAVE", rt.ITEMS)])
        items[2 * rt.SL_ITEM + rt.ITEM_NEXT:2 * rt.SL_ITEM + rt.ITEM_NEXT + 2] = struct.pack("<H", 1)
        save[("SAVE", rt.ITEMS)] = bytes(items)
        with self.assertRaises(gff.GffError):
            rt.roster(save, made_sequel())


def sl_scroll(obj, kind, word):
    rec = bytearray(sl_item(obj))
    struct.pack_into("<H", rec, rt.SL_TYPE, kind)
    struct.pack_into("<H", rec, rt.SCROLL_SPELL, word)
    return bytes(rec)


def scroll_sequel():
    """The sequel with a One-use Scroll of spell 1 (31300, SL 1400's pair), a Spellbook of spell 1
    (31002), a Rod (31201) and a priest's scroll of 242 (31407)."""
    objects = dict(made_sequel().objects)
    objects[("RDFF", 31300)] = wotr_record(31300, rt.WIZARD_SCROLL, 1, 3, uses=1)
    objects[("RDFF", 31002)] = wotr_record(31002, rt.WIZARD_SCROLL, 1, 4)
    objects[("RDFF", 31201)] = wotr_record(31201, rt.WIZARD_SCROLL, 5, 167)
    objects[("RDFF", 31407)] = wotr_record(31407, rt.PRIEST_SCROLL, 242, 73)
    objects[("RDFF", 21440)] = wotr_record(21440, 9, 0, 8)
    sequel = rt.Sequel({1010: 704, 1400: 31300}, objects)
    return sequel._replace(scrolls=rt.scroll_objects(sequel))


class ScrollTests(unittest.TestCase):
    def test_spells(self):
        self.assertEqual(rt.scroll_spell(sl_scroll(1400, rt.SL_WIZARD_SCROLL, 1)), (rt.WIZARD_SCROLL, 1))
        self.assertEqual(rt.scroll_spell(sl_scroll(1400, rt.SL_WIZARD_SCROLL, 46)), (rt.WIZARD_SCROLL, 44))
        self.assertEqual(rt.scroll_spell(sl_scroll(1400, rt.SL_WIZARD_SCROLL, 35)), (rt.WIZARD_SCROLL, 35))
        self.assertIsNone(rt.scroll_spell(sl_scroll(1400, rt.SL_WIZARD_SCROLL, 36)))  # (35, dropped)
        self.assertIsNone(rt.scroll_spell(sl_scroll(1440, rt.SL_WIZARD_SCROLL, 197)))  # (Cat's Grace)
        self.assertEqual(rt.scroll_spell(sl_scroll(1419, rt.SL_PRIEST_SCROLL, 145)), (rt.PRIEST_SCROLL, 242))
        self.assertIsNone(rt.scroll_spell(sl_item(1010)))

    def test_objects(self):
        objs = scroll_sequel().scrolls
        self.assertEqual(objs[(rt.WIZARD_SCROLL, 1)], 31300)  # (ITEMS.BIN's pair before the lower one)
        self.assertEqual(objs[(rt.WIZARD_SCROLL, 0)], 31300)  # (a One-use Scroll)
        self.assertNotIn((rt.WIZARD_SCROLL, 5), objs)  # (a rod)
        self.assertEqual(objs[(rt.PRIEST_SCROLL, 242)], 31407)

    def test_items(self):
        sequel = scroll_sequel()
        rec, new = rt.item(sl_scroll(1440, rt.SL_WIZARD_SCROLL, 10), sequel)  # (Kalzith's Shield)
        self.assertEqual((new, struct.unpack_from("<HH", rec, 2)[0], struct.unpack_from("<H", rec, 0x10)[0],
                          rec[rt.SCROLL_USES]), (31300, 10, 10, 1))
        rec, new = rt.item(sl_scroll(1400, rt.SL_PRIEST_SCROLL, 145), sequel)
        self.assertEqual((new, struct.unpack_from("<H", rec, 0x10)[0]), (31407, 242))
        self.assertEqual(rt.item(sl_scroll(1440, rt.SL_WIZARD_SCROLL, 197), sequel)[1], 21440)  # (a keepsake)
        self.assertEqual(rt.item(sl_scroll(1400, rt.SL_WIZARD_SCROLL, 36), sequel)[1], rt.MONEY_BAG)  # (none made)
        # CHARTRAN's way (no scrolls): the pair, the spell word copied, the power the object's
        rec, new = rt.item(sl_scroll(1400, rt.SL_WIZARD_SCROLL, 10), sequel._replace(scrolls=None))
        self.assertEqual((new, struct.unpack_from("<H", rec, 2)[0], rec[0x10]), (31300, 10, 1))

    def test_lacking(self):
        save = made_save()
        items = bytearray(save[("SAVE", rt.ITEMS)])
        items[3 * rt.SL_ITEM:4 * rt.SL_ITEM] = sl_scroll(1440, rt.SL_WIZARD_SCROLL, 197)
        items[2 * rt.SL_ITEM:3 * rt.SL_ITEM] = sl_scroll(1441, rt.SL_WIZARD_SCROLL, 2)[:rt.ITEM_CONTENTS] + \
            struct.pack("<H", 11) + sl_scroll(1441, rt.SL_WIZARD_SCROLL, 2)[rt.ITEM_CONTENTS + 2:]
        save[("SAVE", rt.ITEMS)] = bytes(items)
        sequel = scroll_sequel()
        self.assertEqual(sorted(rt.lacking(save, sequel)), [1440])
        self.assertEqual(sorted(rt.lacking(save, sequel._replace(scrolls=None))), [1440, 1441])


class SpellMadeTests(unittest.TestCase):
    def setUp(self):
        save = made_save()
        items = bytearray(save[("SAVE", rt.ITEMS)]) + bytearray(rt.SL_ITEM)
        items[1 * rt.SL_ITEM:2 * rt.SL_ITEM] = sl_item(1010, nxt=4, slot=0, plus=1)
        hammer = bytearray(sl_item(1123, nxt=2))
        struct.pack_into("<H", hammer, rt.SL_TYPE, 30)
        items[4 * rt.SL_ITEM:5 * rt.SL_ITEM] = hammer
        save[("SAVE", rt.ITEMS)] = bytes(items)
        self.save = save

    def test_left_behind(self):
        _, moved = rt.roster(self.save, scroll_sequel())
        self.assertEqual(moved[0].items, [(1010, 704), (1123, rt.LEFT), (2419, 900), (2431, 900)])
        self.assertIn("left behind", rt.report(moved))

    def test_list_closes_over_it(self):
        out, _ = rt.roster(self.save, scroll_sequel())
        recs, _ = dataitems.records(out[("CHAR", 35)])
        self.assertEqual([(r.level, r.of, r.number) for r in recs[2:]], [(2, 0, 1), (4, 2, 2), (2, 3, 3)])
        self.assertEqual(struct.unpack_from("<H", recs[2].data, rt.ITEM_NEXT)[0], 2)

    def test_chartran_keeps_it(self):
        _, moved = rt.roster(self.save, made_sequel())
        self.assertEqual(moved[0].items[1], (1123, rt.MONEY_BAG))


class AgeTests(unittest.TestCase):
    def wotr(self, race, age_byte, scores=(16, 15, 14, 13, 12, 11)):
        cre, sh = bytearray(rt.CREATURE), bytearray(rt.SHEET)
        sh[rt.WOTR_SHEET_RACE], sh[rt.WOTR_SHEET_AGE] = race, age_byte
        sh[rt.WOTR_SHEET_ABILITIES:rt.WOTR_SHEET_ABILITIES + 6] = bytes(scores)
        cre[rt.CREATURE_SCORES:rt.CREATURE_SCORES + 6] = bytes(scores)
        return bytes(cre), bytes(sh)

    def test_middle_age_reached(self):
        cre, sh = self.wotr(1, 39 - 15 + 1)  # (a human of 39)
        cre2, sh2, line = rt.aged(cre, sh, "Lex", 1)
        self.assertEqual(sh2[rt.WOTR_SHEET_AGE], 40 - 15 + 1)
        want = bytes((15, 15, 13, 14, 13, 11))  # (STR -1, CON -1, INT +1, WIS +1)
        self.assertEqual(sh2[rt.WOTR_SHEET_ABILITIES:rt.WOTR_SHEET_ABILITIES + 6], want)
        self.assertEqual(cre2[rt.CREATURE_SCORES:rt.CREATURE_SCORES + 6], want)
        self.assertEqual(line, "a year older: 40, middle-aged: STR -1, CON -1, INT +1, WIS +1")

    def test_plain_year_and_none(self):
        cre, sh = self.wotr(1, 5)
        self.assertEqual(rt.aged(cre, sh, "Lex", 1)[2], "a year older: 20")
        self.assertEqual(rt.aged(cre, sh, "Lex", 0), (cre, sh, "still 19"))
        self.assertEqual(rt.aged(*self.wotr(1, 0), "Lex", 1)[2], "no age yet")

    def test_most_age_not_reached(self):
        from dsloader import aging
        most = aging.most_age("Lex", 7)
        cre, sh = self.wotr(7, most - 1 - 15 + 1)  # (a mul a year short of the most)
        cre2, sh2, line = rt.aged(cre, sh, "Lex", 1)
        self.assertEqual((cre2, sh2), (cre, sh))
        self.assertIn("the most a mul lives", line)

    def test_gap(self):
        import random
        rng = random.Random(5)
        self.assertTrue(all(3 <= rt.roll_gap(rng) <= 12 for _ in range(50)))
        self.assertEqual(set(rt.gap_years(range(4), 12, rng).values()), {1})
        counts = sum(sum(rt.gap_years(range(4), 3, rng).values()) for _ in range(1000))
        self.assertAlmostEqual(counts / 4000, 0.25, delta=0.03)

    def test_carried_the_loaders_way(self):
        save = made_save()
        sheets = bytearray(save[("SAVE", rt.SHEETS)])
        sheets[0x16] |= 0x80  # (Lex's sheet packed: +17h its age)
        sheets[0x17], sheets[0x18] = 9, 1  # (a human of 23)
        save[("SAVE", rt.SHEETS)] = bytes(sheets)
        out, moved = rt.roster(save, scroll_sequel(), years={0: 1})
        sheet = dataitems.records(out[("CHAR", 35)])[0][1].data
        self.assertEqual((sheet[rt.WOTR_SHEET_AGE], moved[0].age), (10, "a year older: 24"))
        out, _ = rt.roster(save, made_sequel())
        self.assertEqual(dataitems.records(out[("CHAR", 35)])[0][1].data[rt.WOTR_SHEET_AGE], 0)  # (CHARTRAN's)


class PlayerReportTests(unittest.TestCase):
    def test_report(self):
        moved = [rt.Moved(0, "Lex", [(1010, 704), (2419, 22419), (1123, rt.LEFT), (2431, 900), (1010, 704)], 35,
                          "a year older: 24", {1010: 1, 2419: 2, 1123: 3, 2431: 4})]
        names = {1: "Long Sword", 2: "Short Sword", 3: "Shillelagh", 4: "Ring"}
        text = rt.player_report(moved, 7, [(2431, "no picture")], names.get)
        self.assertIn("7 months have passed", text)
        self.assertIn("Lex: add them with ADD, under CREATE CHARACTERS; a year older: 24", text)
        self.assertIn("  items that Wake has too: Long Sword (2)", text)
        self.assertIn("  made for Wake by the Loader: Short Sword", text)
        self.assertIn("  left behind (a spell made it, and the spell is over): Shillelagh", text)
        self.assertIn("  a money bag (no picture): Ring", text)


class FileTests(unittest.TestCase):
    def test_take_party_keeps_the_rest(self):
        with tempfile.TemporaryDirectory() as d:
            roster = _gff({("CHAR", 40): b"other", ("PREF", 100): b"p", ("CACT", 40): b"a", ("SPST", 40): b"s",
                            ("PSST", 40): b"t", ("PSIN", 40): b"i"})
            sequel = made_sequel()
            with open(os.path.join(d, "CHARSAVE.GFF"), "wb") as f:
                f.write(roster)
            with open(os.path.join(d, "ITEMS.BIN"), "wb") as f:
                f.write(struct.pack("<HH", 1010, 704))
            with open(os.path.join(d, "OBJEX.GFF"), "wb") as f:
                f.write(_gff(sequel.objects))
            save = os.path.join(d, "SAVE01.SAV")
            with open(save, "wb") as f:
                f.write(_gff(made_save()))
            moved, failed = rt.take_party(save, d)
            got = gff.read_gff(open(os.path.join(d, "CHARSAVE.GFF"), "rb").read())
            self.assertEqual((got[("CHAR", 40)], got[("PREF", 100)]), (b"other", b"p"))
            self.assertIn(("CHAR", 35), got)
            self.assertTrue(os.path.exists(os.path.join(d, "CHARSAVE.GFF.BAK")))
            self.assertIn("Lex (roster place 35): 3 items, 2 of them a money bag", rt.report(moved))


class DeadAgainTests(unittest.TestCase):
    """dead_again: who crossed Animated, before the Loader renumbered the status, is Dead after a load."""

    def test_party(self):
        creatures = 0x100
        mem = bytearray(0x400)
        states = ((48, 1), (2, rt.ANIMATED), (-10, rt.ANIMATED), (-10, 6), (0, rt.ANIMATED))  # (the last not of the party)
        with mock.patch.object(game, "CREATURE_SIZE", 0x31), mock.patch.object(game, "far_pointer", return_value=creatures):
            for n, (hp, status) in enumerate(states):
                struct.pack_into("<h", mem, creatures + n * 0x31, hp)
                mem[creatures + n * 0x31 + rt.CREATURE_STATUS] = status
            gd = mock.Mock(ds=0)
            gd.guest.write = lambda at, data: mem.__setitem__(slice(at, at + len(data)), data)
            gd.creature = lambda n: bytes(mem[creatures + n * 0x31:creatures + (n + 1) * 0x31])
            gd.creature_name = lambda n: "ABCD"[n]
            lines = rt.dead_again(gd)
            self.assertEqual([line[0] for line in lines], ["B", "C"])
            now = [(struct.unpack_from("<h", mem, creatures + n * 0x31)[0], mem[creatures + n * 0x31 + rt.CREATURE_STATUS])
                   for n in range(5)]
            self.assertEqual(now, [(48, 1), (0, rt.DEAD), (-10, rt.DEAD), (-10, 6), (0, rt.ANIMATED)])
            self.assertEqual(rt.dead_again(gd), [])  # (once)


class SafetyTests(unittest.TestCase):
    """What a transfer must never lose (Codex's follow-up audit, 6, 7, 8, 10)."""

    def folder(self, d, backup=None):
        roster = _gff({("CHAR", 40): b"other", ("CACT", 40): b"a"})
        sequel = made_sequel()
        with open(os.path.join(d, "CHARSAVE.GFF"), "wb") as f:
            f.write(roster)
        if backup is not None:
            with open(os.path.join(d, "CHARSAVE.GFF.BAK"), "wb") as f:
                f.write(backup)
        with open(os.path.join(d, "ITEMS.BIN"), "wb") as f:
            f.write(struct.pack("<HH", 1010, 704))
        with open(os.path.join(d, "OBJEX.GFF"), "wb") as f:
            f.write(_gff(sequel.objects))
        save = os.path.join(d, "SAVE01.SAV")
        with open(save, "wb") as f:
            f.write(_gff(made_save()))
        return save, roster

    def test_an_interrupted_first_backup_then_a_retry(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            save, roster = self.folder(d)
            with mock.patch("os.fsync", side_effect=OSError(28, "No space left on device")):
                with self.assertRaises(OSError):
                    rt.take_party(save, d)
            self.assertFalse(os.path.exists(os.path.join(d, "CHARSAVE.GFF.BAK")))
            self.assertEqual(open(os.path.join(d, "CHARSAVE.GFF"), "rb").read(), roster)
            rt.take_party(save, d)
            self.assertEqual(open(os.path.join(d, "CHARSAVE.GFF.BAK"), "rb").read(), roster)
            self.assertIn(("CHAR", 35), gff.read_gff(open(os.path.join(d, "CHARSAVE.GFF"), "rb").read()))

    def test_each_transfer_keeps_the_roster_it_changes(self):
        """Under a new name where an earlier one's is there, whatever that holds: none is written over."""
        for there in (_gff({("CHAR", 39): b"from before", ("CACT", 39): b"a"}), b"broken"):
            with tempfile.TemporaryDirectory() as d:
                save, roster = self.folder(d, there)
                rosters, path = [], os.path.join(d, "CHARSAVE.GFF")
                for _ in range(2):
                    rosters.append(open(path, "rb").read())
                    rt.take_party(save, d)
                    with open(path, "ab") as f:  # (played on)
                        f.write(b"\0")
                self.assertEqual(rosters[0], roster)
                self.assertEqual([open(f"{path}.BAK{n}", "rb").read() for n in ("", "-2", "-3")], [there, *rosters])

    def test_a_transfer_that_is_refused_keeps_nothing(self):
        """A full roster (the review's round four): what was kept then stood for the roster before the transfer that
        came later, and that one was nowhere."""
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            save, roster = self.folder(d)
            dos, path = os.path.join(d, "dos"), os.path.join(d, "CHARSAVE.GFF")
            os.makedirs(dos)
            with mock.patch.object(rt, "places", side_effect=ValueError(r"needs 1 more place\.")), \
                    mock.patch.object(rt, "with_added", side_effect=AssertionError("written")), self.assertRaises(ValueError):
                rt.take_party(save, d, d, dos)
            self.assertFalse(os.path.exists(path + ".BAK"))
            now = _gff({("CHAR", 40): b"played on", ("CACT", 40): b"a"})
            with open(path, "wb") as f:
                f.write(now)
            rt.take_party(save, d)
            self.assertEqual(open(path + ".BAK", "rb").read(), now)

    def test_a_copy_kept_by_a_try_that_failed(self):
        """Its folder couldn't be flushed: it counts once that is done, and isn't made twice."""
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            path, flushed = os.path.join(d, "CHARSAVE.GFF"), []
            with mock.patch.object(gff, "flush_folder", side_effect=OSError(5, "Input/output error")):
                for _ in range(2):
                    with self.assertRaises(OSError):
                        rt.kept_backup(path, b"now")
            with mock.patch.object(gff, "flush_folder", flushed.append):
                rt.kept_backup(path, b"now")
            self.assertEqual((flushed, os.listdir(d)), ([d], ["CHARSAVE.GFF.BAK"]))

    def test_earlier_transfers_items_unreadable(self):
        """No file: nothing kept yet. One that can't be read or isn't whole: {} for a start, but a
        transfer (strict) stops, naming it, so the items of the earlier transfers aren't written over."""
        from dsloader import ravager, ravitems
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(ravager.read_added(d, strict=True), {})
            path = os.path.join(d, ravitems.ADDED_FILE)
            with open(path, "wb") as f:
                f.write(b"GFFI part of one")
            self.assertEqual(ravager.read_added(d), {})
            with self.assertRaisesRegex(gff.GffError, ravitems.ADDED_FILE):
                ravager.read_added(d, strict=True)
            good = _gff({("OJFF", 21010): b"x"})
            with open(path, "wb") as f:
                f.write(good)
            real = open

            def denied(name, *args, **kwargs):
                if os.path.basename(str(name)) == ravitems.ADDED_FILE:
                    raise PermissionError(13, "held by a scan")
                return real(name, *args, **kwargs)
            with mock.patch("builtins.open", side_effect=denied):
                with self.assertRaises(gff.GffError):
                    ravager.read_added(d, strict=True)
            self.assertEqual(open(path, "rb").read(), good)
            self.assertIn(("OJFF", 21010), ravager.read_added(d, strict=True))

    def test_a_start_with_items_that_cannot_be_read(self):
        """The copy of the game's objects would lack them, and be kept for every later start: none is made."""
        from dsloader import ravager, ravitems
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, ravitems.ADDED_FILE)
            with open(path, "wb") as f:
                f.write(_gff({("OJFF", 21010): b"x"}))
            for error in (FileNotFoundError(2, "gone for a moment"), PermissionError(13, "held by a scan")):
                with mock.patch("builtins.open", side_effect=error), mock.patch.object(ravager, "_write_copy") as copy:
                    with self.assertRaisesRegex(gff.GffError, "take the file away"):
                        ravager.write_objects(d, os.path.join(d, "OBJEX2.GFF"))
                copy.assert_not_called()

    def test_the_items_go_with_the_sequels_saves(self):
        """A new version of the Loader is a new folder: its first start, or transfer, has the earlier transfers' items."""
        from dsloader import ravager, ravitems
        from unittest import mock
        both = _gff({("OJFF", 21010): b"x", ("OJFF", 21011): b"y", ("OJFF", 21012): b"z"})
        one, two = _gff({("OJFF", 21010): b"x"}), _gff({("OJFF", 21010): b"x", ("OJFF", 21011): b"y"})
        other = _gff({("OJFF", 21012): b"z"})
        with tempfile.TemporaryDirectory() as d:
            old, new, game = (os.path.join(d, name) for name in ("old", "new", "game"))
            for folder in (old, new, game):
                os.mkdir(folder)

            def put(folder, data):
                with open(os.path.join(folder, ravitems.ADDED_FILE), "wb") as f:
                    f.write(data)

            def has(folder):
                path = os.path.join(folder, ravitems.ADDED_FILE)
                return Path(path).read_bytes() if os.path.exists(path) else None
            ravager.share_added(old, game)
            self.assertEqual((has(old), has(game)), (None, None))
            for data in (one, two):  # (a transfer more)
                put(old, data)
                before = has(game)
                ravager.share_added(old, game, beside=False)  # (the files' making alone: the player may not go on to the game)
                self.assertEqual((has(old), has(game)), (data, before))
                ravager.share_added(old, game)
                self.assertEqual(has(game), data)
            ravager.share_added(new, game)
            self.assertEqual(has(new), two)
            for mine, then in (one, two), (other, both):  # (another mod folder's: each gets what the other has, 9S1)
                put(new, mine)
                ravager.share_added(new, game)
                self.assertEqual([gff.read_gff(has(folder)) for folder in (new, game)], [gff.read_gff(then)] * 2)
                put(game, two)
            put(new, other)
            part = b"GFFI part of one"
            for damaged, whole, there in ((game, new, other), (new, game, other)):  # (the whole one of the two is taken)
                for _ in range(2):  # (the damaged one kept once)
                    put(damaged, part)
                    ravager.share_added(new, game)
                    self.assertEqual((has(new), has(game)), (there, there))
                self.assertEqual(sorted(os.listdir(damaged)), [ravitems.ADDED_FILE, ravitems.ADDED_FILE + ".damaged-1"])
                self.assertEqual(Path(damaged, ravitems.ADDED_FILE + ".damaged-1").read_bytes(), part)
            put(game, part)
            with self.assertRaises(gff.GffError):  # (a transfer goes on from two whole ones)
                ravager.share_added(new, game, must=True)
            for mine in (part, None):  # (no whole one)
                put(new, part) if mine else os.remove(os.path.join(new, ravitems.ADDED_FILE))
                with self.assertRaisesRegex(gff.GffError, "take the file away"):
                    ravager.share_added(new, game)
                self.assertEqual((has(new), has(game)), (mine, part))
            os.remove(os.path.join(game, ravitems.ADDED_FILE))
            put(new, part)
            with self.assertRaises(gff.GffError):
                ravager.share_added(new, game)
            put(new, two)
            read = ravager.added_bytes
            put(game, one)

            def held(path):
                if path.startswith(game):
                    raise PermissionError(13, "held open", path)
                return read(path)
            with mock.patch.object(ravager, "added_bytes", held):
                ravager.share_added(new, game)  # (stops no start whose own is whole)
                self.assertEqual((has(new), has(game)), (two, one))
                with self.assertRaises(gff.GffError):
                    ravager.share_added(new, game, must=True)
                os.remove(os.path.join(new, ravitems.ADDED_FILE))
                with self.assertRaises(gff.GffError):  # (it has none, and the other's may be lacking)
                    ravager.share_added(new, game)
            put(game, one)
            put(new, two)
            with mock.patch.object(gff, "write_save", side_effect=OSError(13, "read only")):
                ravager.share_added(new, game)  # (stops no start)
                with self.assertRaises(OSError):
                    ravager.share_added(new, game, must=True)

    def test_added_items_of_saves_with_a_folder_of_their_own(self):
        """RecompLauncher's: the saves were brought there, and a new Loader's folder has no items file. The one beside the
        game's saves is taken, and one that is with the saves already is never written over."""
        from unittest import mock
        from dsloader import ownsaves, ravager, ravitems
        one, two = (_gff({("ITEM", n): b"x"}) for n in (1, 2))
        with tempfile.TemporaryDirectory() as d:
            dos, game, saves = (Path(d, name) for name in ("dos", "game", "saves"))
            for folder in (dos, game, saves):
                folder.mkdir()

            def share(at_game, at_saves, mine=None):
                """What the Loader's folder and the saves' have after a start."""
                for folder, data in ((dos, mine), (game, at_game), (saves, at_saves)):
                    path = folder / ravitems.ADDED_FILE
                    path.unlink(missing_ok=True)
                    if data is not None:
                        path.write_bytes(data)
                with mock.patch.object(ownsaves, "folder", lambda *a, **k: str(saves)):
                    ravager.share_added(str(dos), str(game))
                self.assertEqual((game / ravitems.ADDED_FILE).read_bytes(), at_game)
                return tuple((folder / ravitems.ADDED_FILE).read_bytes() for folder in (dos, saves))
            self.assertEqual(share(one, None), (one, one))
            for at_saves, mine in (two, None), (None, two):  # (all that any of the three has)
                for data in share(one, at_saves, mine):
                    self.assertEqual(gff.read_gff(data), {("ITEM", n): b"x" for n in (1, 2)})
            for part in (b"GFFI", b""):
                with self.assertRaises(gff.GffError):
                    share(part, None)

    @unittest.skipIf(os.name == "nt", "names there have no case")
    def test_the_items_file_in_small_letters(self):
        """A folder whose files were all renamed so: the start and the next transfer stopped."""
        from dsloader import ravager, ravitems
        with tempfile.TemporaryDirectory() as d:
            dos, game = Path(d, "dos"), Path(d, "game")
            dos.mkdir(), game.mkdir()
            (game / "ravitems.gff").write_bytes(_gff({("OJFF", 21010): b"x"}))
            ravager.share_added(str(dos), str(game))
            self.assertEqual(set(ravager.read_added(str(dos))), {("OJFF", 21010)})
            (dos / ravitems.ADDED_FILE).write_bytes(_gff({("OJFF", 21010): b"x", ("OJFF", 21011): b"y"}))
            ravager.share_added(str(dos), str(game))
            self.assertEqual([path.name for path in game.iterdir()], ["ravitems.gff"])
            self.assertEqual(set(ravager.read_added(str(game))), {("OJFF", 21010), ("OJFF", 21011)})

    def test_the_first_transfer_with_a_folder_of_their_own(self):
        """The file went to the game's folder, which that start may not write (round 9, 9S2)."""
        from unittest import mock
        from dsloader import ownsaves, ravager, ravitems
        with tempfile.TemporaryDirectory() as d:
            dos, game, saves = (Path(d, name) for name in ("dos", "game", "saves"))
            dos.mkdir(), game.mkdir()
            (dos / ravitems.ADDED_FILE).write_bytes(_gff({("OJFF", 21010): b"x"}))
            with mock.patch.object(ownsaves, "folder", lambda *a, **k: str(saves)):
                ravager.share_added(str(dos), str(game), must=True)
            self.assertEqual((list(game.iterdir()), len(list(saves.iterdir()))), ([], 1))

    def test_two_folders_items_joined(self):
        """What saves know by its row stays there: a keepsake's name and a changed item. One with its row taken moves."""
        from dsloader import dataitems, ravager, ravitems
        first = ravager.KEEPSAKE_NAMES_FIRST

        def file(names, book, items):
            out = {ravitems.NAMES_CHUNK: b"".join(n + b"\n" for n in names), ravitems.CHANGED_CHUNK: b"".join(b + b"\n" for b in book)}
            for i, (obj, row) in enumerate(items.items()):
                out["OJFF", obj] = out["BMP ", obj] = b"%d" % obj
                out["RDFF", obj] = ravitems.item_records(obj, ravitems.ITEM_NUMBER_FIRST + i, bytes(15), 9, first + row, 0)
            return out

        def name(added, obj):
            names = added[ravitems.NAMES_CHUNK].split(b"\n")
            return names[struct.unpack_from("<H", dataitems.records(added["RDFF", obj])[0][0].data, ravitems.ITEM_NAME)[0] - first]
        changed = ravitems.OWN_CHANGED
        long = b"A name of seventeen"
        near = file([b"Key", b"Map"], [b"X"], {21001: 0, 21002: 1, changed: 0})
        more = file([b"Ring", b"Map", long, ravitems.SECOND_ROW], [b"Y", b"Z"], {21001: 0, 21003: 0, 21004: 2, changed: 0, changed + 1: 1})
        out = ravitems.joined(near, more)
        self.assertEqual({obj: name(out, obj) for obj in (21001, 21002, 21003, 21004, changed + 1)},
                         {21001: b"Key", 21002: b"Map", 21003: b"Ring", 21004: long, changed + 1: b"Map"})
        self.assertEqual(out[ravitems.NAMES_CHUNK], b"\n".join([b"Key", b"Map", long, ravitems.SECOND_ROW, b"Ring", b""]))
        self.assertEqual(out[ravitems.CHANGED_CHUNK], b"X\nZ\nY\n")
        numbers = [dataitems.records(data)[0][0].number for key, data in out.items() if key[0] == "RDFF"]
        self.assertEqual(len(set(numbers)), len(numbers))
        self.assertIs(ravitems.joined(out, more), out)  # (settled: neither folder's next start changes it)
        self.assertIs(ravitems.joined(near, out), out)
        later = {**out, ravitems.NAMES_CHUNK: b"\n".join([b"Key", b"Map", long, b"Coin", b"Ring", b""])}
        self.assertIs(ravitems.joined(out, later), later)  # (with no row left a new name took a long one's second)

    def test_the_report_is_read_before_the_roster_is_written(self):
        """GPLDATA.GFF (the report's names) unreadable: the transfer fails before anything is taken
        across, never after (a retry would roll the months and the ages again)."""
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            with mock.patch.object(rt, "take_party") as take:
                with self.assertRaises(OSError):
                    rt.transfer("SAVE01.SAV", d, d, d)
            take.assert_not_called()

    def test_a_character_of_the_same_name(self):
        """An unrelated character of a member's name: asked about (same_named_in), kept when the
        player says no (free places), replaced only when the player says yes."""
        chunks = {}
        for p, n in zip(range(32, 40), (b"A", b"B", b"C", b"D", b"E", b"F", b"Jenna", b"G")):
            chunks.update(listed(p, n))
        for p in (32, 33, 34):
            del chunks[("CACT", p)]  # (free places)
        self.assertEqual(rt.same_named(made_save(), chunks), {1: 38})
        self.assertEqual(rt.places(made_save(), chunks), {1: 38, 0: 32})
        self.assertEqual(rt.places(made_save(), chunks, replace=False), {0: 33, 1: 32})
        for p in range(24, 32):
            chunks.update(listed(p, b"Y%d" % p))  # (the places below 32 taken too)
        with tempfile.TemporaryDirectory() as d:
            save = os.path.join(d, "SAVE01.SAV")
            with open(save, "wb") as f:
                f.write(_gff(made_save()))
            with open(os.path.join(d, "CHARSAVE.GFF"), "wb") as f:
                f.write(_gff(chunks))
            self.assertEqual(rt.same_named_in(save, d), [("Jenna", 38)])
        full = {}
        for p in rt.ROSTER_PLACES:
            full.update(listed(p, b"Jenna" if p == 36 else b"X%d" % p))
        with self.assertRaisesRegex(gff.GffError, r"needs 1 more place\."):  # (a full roster, before anything is written)
            rt.places(made_save(), full)
        with self.assertRaisesRegex(gff.GffError, "needs 2 more places"):
            rt.places(made_save(), full, replace=False)

    def test_the_ready_made(self):
        """A party's Meggyn doesn't take the place of the sequel's own, but does an earlier transfer's there."""
        chunks = {**listed(37, b"Jenna", b"\x17\x80"), **listed(38, b"Zontorra", b"\x16\x80")}
        with mock.patch.object(rt, "READY_MADE", {(37, b"Jenna", 0x8017)}):
            self.assertEqual(rt.same_named(made_save(), chunks), {})
            chunks[("CERA", 37)] = rt.ceramics_record(5, b"Jenna", 0x8017)
            self.assertEqual(rt.same_named(made_save(), chunks), {1: 37})
            del chunks[("CERA", 37)]
            chunks[("CACT", 37)] = b"\x02\x80"  # (SSI's transfer, or an older Loader's)
            self.assertEqual(rt.same_named(made_save(), chunks), {1: 37})

    def test_numbers_of_their_own(self):
        """Two parties taken across have no number twice (the sequel wrote one's member over the other's)."""
        chunks = {**listed(39, b"Borzak", b"\x15\x80"), **listed(36, b"A", b"\xfc\x82"), **listed(35, b"B", b"\0\0")}
        numbers = rt.numbers_for(chunks, [0, 1])
        self.assertEqual(numbers, {0: 0x82FB, 1: 0x82FA})
        out, _ = rt.roster(made_save(), scroll_sequel(), {0: 38, 1: 32}, numbers=numbers)
        for place, number in ((38, 0x82FB), (32, 0x82FA)):
            cre, sh = (r.data for r in dataitems.records(out[("CHAR", place)])[0][:2])
            self.assertEqual([struct.unpack_from("<H", d, at)[0] for d, at in
                              ((cre, rt.CREATURE_NUMBER), (sh, rt.SHEET_NUMBER), (out[("CACT", place)], 0),
                               (out[("CERA", place)], 20))], [number] * 4)

    def test_the_status_by_its_name(self):
        """Shattered Lands' Dead is another number in the sequel, where a dead member came across Animated."""
        from dsloader import ravlog
        for sl, name in game.STATUS_NAMES.items():
            save = made_save()
            creatures = bytearray(save[("SAVE", rt.CREATURES)])
            creatures[rt.SL_STATUS] = sl
            save[("SAVE", rt.CREATURES)] = bytes(creatures)
            out, moved = rt.roster(save, scroll_sequel())
            status = dataitems.records(out[("CHAR", 35)])[0][0].data[rt.CREATURE_STATUS]
            self.assertEqual(ravlog.ADDRESSES["STATUS_NAMES"][status], name)
            self.assertEqual([m.dead for m in moved], [name == "Dead", False])
            self.assertEqual("; dead" in rt.player_report(moved, 7, [], {}.get), name == "Dead")
            out, _ = rt.roster(save, made_sequel())  # (SSI's own way: the number as it is)
            self.assertEqual(dataitems.records(out[("CHAR", 35)])[0][0].data[rt.CREATURE_STATUS], sl)


def listed(place, name, act=b"\x18\x80"):
    """A roster's chunks for a character NAME listed at PLACE (ACT its CACT: 0 not listed)."""
    cre = bytearray(rt.CREATURE)
    cre[rt.CREATURE_NAME:rt.CREATURE_NAME + len(name)] = name
    chunk = dataitems.chunk([dataitems.Record(1, 1, 2, 0, 0, bytes(cre))], dataitems.HEADER.pack(dataitems.END, 1, 2, 0, 0, 0))
    return {("CHAR", place): chunk, ("CACT", place): act}


class PlacesTests(unittest.TestCase):
    def test_install(self):
        """The install's roster: 32-35 not listed (CACT 0), 36-39 its four: the party takes 32-35."""
        chunks = {}
        for p in range(32, 36):
            chunks.update(listed(p, b"Frin'kal", b"\0\0"))
        for p, n in zip(range(36, 40), (b"Clk'whrr", b"Meggyn", b"Zontorra", b"Borzak")):
            chunks.update(listed(p, n))
        self.assertEqual(rt.places(made_save(), chunks), {0: 33, 1: 32})
        self.assertIsNone(rt.roster_name(chunks, 32))
        self.assertEqual(rt.roster_name(chunks, 37), b"Meggyn")

    def test_own_place_again_then_free(self):
        chunks = {}
        for p, n in zip(range(32, 40), (b"A", b"Jenna", b"B", b"C", b"D", b"E", b"F", b"G")):
            chunks.update(listed(p, n))
        del chunks[("CACT", 36)]  # (a free place)
        self.assertEqual(rt.places(made_save(), chunks), {1: 33, 0: 36})

    def test_full(self):
        chunks = {}
        for p in range(32, 40):
            chunks.update(listed(p, b"X%d" % p))
        self.assertEqual(rt.places(made_save(), chunks), {0: 31, 1: 30})  # (a second party: below 32)
        for p in range(24, 32):
            chunks.update(listed(p, b"X%d" % p))
        with self.assertRaisesRegex(gff.GffError, "needs 2 more places"):
            rt.places(made_save(), chunks)

    def test_roster_at_places(self):
        out, moved = rt.roster(made_save(), made_sequel(), {0: 38, 1: 32})
        self.assertEqual(sorted(k for k in out if k[0] == "CHAR"), [("CHAR", 32), ("CHAR", 38)])
        self.assertEqual([m.place for m in moved], [38, 32])


class CeramicsTests(unittest.TestCase):
    """The party's ceramic pieces (SAVE 38) across, the Loader's way (Daaki's ask, 2026-12-12): a share each in its
    roster place's CERA chunk, for the dice log to add once the member is in a new game's party."""

    def save(self, money):
        save = made_save()
        save[("SAVE", rt.MONEY)] = struct.pack("<I", money)
        return save

    def test_money(self):
        self.assertEqual(rt.party_money(self.save(1234)), 1234)
        self.assertEqual(rt.party_money(made_save()), 0)  # (no chunk: none)

    def test_shares(self):
        self.assertEqual(rt.ceramic_shares(1001, [0, 1, 2]), {0: 335, 1: 333, 2: 333})
        self.assertEqual(rt.ceramic_shares(0, [0, 1]), {0: 0, 1: 0})
        self.assertEqual(rt.ceramic_shares(5, []), {})
        self.assertEqual(sum(rt.ceramic_shares(987654, [0, 1, 2, 3]).values()), 987654)

    def test_in_the_roster(self):
        out, moved = rt.roster(self.save(1001), scroll_sequel(), {0: 38, 1: 32})
        self.assertEqual([m.ceramics for m in moved], [501, 500])
        self.assertEqual(rt.CERAMICS.unpack(out[("CERA", 38)]), (501, b"Lex".ljust(16, b"\0"), int.from_bytes(out[("CACT", 38)], "little")))
        self.assertEqual(rt.ceramics_of(out), [(32, b"Jenna", 0x8002, 500), (38, b"Lex", 0x8001, 501)])
        # (none still writes the chunk: the place's older share goes)
        out, moved = rt.roster(made_save(), scroll_sequel(), {0: 38, 1: 32})
        self.assertEqual(rt.CERAMICS.unpack(out[("CERA", 38)])[0], 0)
        # (a share of 0 still counts: the empty purse in place of the new game's 5,000, Codex's review)
        self.assertEqual(rt.ceramics_of(out), [(32, b"Jenna", 0x8002, 0), (38, b"Lex", 0x8001, 0)])

    def test_not_chartrans(self):
        out, moved = rt.roster(self.save(1001), made_sequel())
        self.assertFalse([k for k in out if k[0] == "CERA"])
        self.assertEqual([m.ceramics for m in moved], [0, 0])

    def test_only_for_its_own_character(self):
        """A share stays with the character it was written for, by its number or, an older Loader's, by its name:
        deleted in the sequel (CACT 0) or another made at its place, none."""
        chunks = dict(listed(33, b"Lex"))
        chunks[("CERA", 33)] = rt.ceramics_record(50, b"Lex", 0x8018)
        self.assertEqual(rt.ceramics_of(chunks), [(33, b"Lex", 0x8018, 50)])
        chunks.update(listed(33, b"Rex"))  # (EDIT NAME)
        self.assertEqual(rt.ceramics_of(chunks), [(33, b"Rex", 0x8018, 50)])
        chunks.update(listed(33, b"Lex", act=b"\x15\x80"))  # (another of the same name)
        self.assertEqual(rt.ceramics_of(chunks), [])
        chunks.update(listed(33, b"Lex"))
        chunks[("CERA", 33)] = rt.CERAMICS_NO_NUMBER.pack(50, b"Lex")
        self.assertEqual(rt.ceramics_of(chunks), [(33, b"Lex", 0, 50)])
        chunks.update(listed(33, b"Lex", act=b"\0\0"))
        self.assertEqual(rt.ceramics_of(chunks), [])
        chunks.update(listed(33, b"Mara"))
        self.assertEqual(rt.ceramics_of(chunks), [])
        chunks[("CERA", 33)] = b"short"
        self.assertEqual(rt.ceramics_of(chunks), [])

    def test_reports(self):
        moved = [rt.Moved(0, "Lex", [], 35, ceramics=501), rt.Moved(1, "Jenna", [], 34, ceramics=500)]
        text = rt.player_report(moved, 7, [], {}.get)
        self.assertIn("The party's 1,001 ceramic pieces come along", text)
        self.assertIn("Lex: add them with ADD, under CREATE CHARACTERS; 501 ceramic pieces", text)
        self.assertIn("Lex (roster place 35): 0 items, 0 of them a money bag; 501 ceramic pieces", rt.report(moved))
        self.assertNotIn("ceramic", rt.player_report([rt.Moved(0, "Lex", [], 35)], 7, [], {}.get))


def _gff(chunks):
    """A GFF file holding CHUNKS, each type's listed one by one (as a roster's are)."""
    types = {}
    for kind, cid in sorted(chunks):
        types.setdefault(kind, []).append(cid)
    data = bytearray(b"GFFI" + bytes(24))
    places = {}
    for key in sorted(chunks):
        places[key] = (len(data), len(chunks[key]))
        data += chunks[key]
    toc = bytearray(struct.pack("<IIH", 0, 0, len(types)))
    for kind, ids in types.items():
        toc += struct.pack("<4sI", kind.encode("latin1"), len(ids))
        for cid in ids:
            toc += struct.pack("<III", cid, *places[(kind, cid)])
    struct.pack_into("<II", data, 12, len(data), len(toc))
    return bytes(data + toc)


@unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager folder")
class SequelTests(unittest.TestCase):
    def test_kit_saves(self):
        sequel = rt.load_sequel(WOTR)
        for name in ("trap-user", "selling-junk-user", "rest-no-call-user"):
            with open(os.path.join(SAVES, name, "SAVE01.SAV"), "rb") as f:
                out, moved = rt.roster(gff.read_gff(f.read()), sequel)
            self.assertEqual(len(moved), 4, name)
            for m in moved:
                recs, _ = dataitems.records(out[("CHAR", 35 - m.member)])
                self.assertEqual(len(recs) - 2, len(m.items), name)

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "needs both games")
    def test_a_stone_pick_and_a_broken_weapon(self):
        """Carried together, whichever comes first, each stays what it is: the pick (a saved game's, with the Broken
        Weapon's object, or one as it is now) the sequel's stone pick, the broken weapon no weapon."""
        from dsloader import game, icons, ravitems
        for first, pick in ((0, icons.BROKEN_WEAPON), (1, icons.BROKEN_WEAPON), (0, icons.STONE_PICK)):
            save = made_save()
            items = bytearray(save["SAVE", rt.ITEMS])
            # (Lex's two, one after the other: the first at 1 worn, the second at 2 with nothing in it)
            for number, (obj, kind, value) in zip((1 + first, 2 - first), (
                    (pick, icons.PICK_TYPE, 8), (icons.BROKEN_WEAPON, game.BROKEN_ITEM_TYPE, 0))):
                rec = bytearray(sl_item(obj, nxt=2 if number == 1 else rt.NONE))
                struct.pack_into("<H", rec, 6, value)
                struct.pack_into("<H", rec, rt.SL_TYPE, kind)
                struct.pack_into("<H", rec, rt.SL_ITEM_NAME, 0xAD if value else 0xCB)
                items[number * rt.SL_ITEM:(number + 1) * rt.SL_ITEM] = rec
            save["SAVE", rt.ITEMS] = bytes(items)
            with self.subTest(first=first, pick=pick), tempfile.TemporaryDirectory() as folder, \
                    tempfile.TemporaryDirectory() as dos:
                for name in os.listdir(WOTR):
                    if name.upper() in ("ITEMS.BIN", "OBJEX.GFF", "RESOURCE.GFF") or name.upper().startswith("RGN"):
                        link(os.path.join(WOTR, name), os.path.join(folder, name))
                with open(os.path.join(folder, rt.ROSTER), "wb") as f:
                    f.write(_gff({("CHAR", 40): b"other"}))
                path = os.path.join(folder, "PARTY.SAV")
                with open(path, "wb") as f:
                    f.write(_gff(save))
                moved, failed = rt.take_party(path, folder, os.environ["DSUN_SL"], dos)
                self.assertEqual(failed, [])
                with open(os.path.join(folder, rt.ROSTER), "rb") as f:
                    recs, _ = dataitems.records(gff.read_gff(f.read())["CHAR", moved[0].place])
                kinds = {r.number: struct.unpack_from("<hxxxxxxxxH", r.data) for r in recs if r.kind == dataitems.ITEM}
                self.assertEqual(kinds[1 + first], (-628, 79))  # (the sequel's stone pick)
                self.assertEqual(kinds[2 - first], (-ravitems.own_object(icons.BROKEN_WEAPON), ravitems.KEEPSAKE_TYPE))


if __name__ == "__main__":
    unittest.main()


class ItemSpellTests(unittest.TestCase):
    """An item's spell, the Loader's way (ravtransfer.spell_map, item_spell): the mod's items keep it."""

    def test_spell_map(self):
        sl = {("SPIN", 117): b"FOCUS HEAT:  Inflicts 2 to 12 pts\r\n", ("SPIN", 73): b"CAUSE LIGHT WOUNDS: x",
              ("SPIN", 14): b"DETECT INVISIBILITY: x", ("SPIN", 200): b"NOTHING THERE: x", ("TEXT", 1): b"X: y"}
        names = [""] * 200
        names[174], names[118], names[13] = "Focus Heat", "Cause Light Wounds", "Detect Invisible"
        self.assertEqual(rt.spell_map(sl, names), {116: 174, 72: 118, 13: 13})

    def test_own_objects(self):
        sequel = made_sequel()
        objects = dict(sequel.objects)
        objects[("RDFF", 21500)] = wotr_record(21500, 106, 0, 30)  # (a Loader's object: the Searing Blade's)
        sequel = sequel._replace(counterparts={1010: 704, 1500: 21500}, objects=objects,
                                 scrolls={}, spells={116: 174, 3: 3})
        blade = bytearray(sl_item(1500))
        blade[rt.SL_ITEM_SPELL] = 117
        rec, new = rt.item(bytes(blade), sequel)
        self.assertEqual((new, struct.unpack_from("<H", rec, rt.ITEM_POWER)[0],
                          struct.unpack_from("<H", rec, rt.ITEM_SPELL_SHOWN)[0]), (21500, 175, 175))
        objects = dict(objects)
        objects[("RDFF", 21500)] = wotr_record(21500, rt.NECKLACE, 0, 30)  # (Kalkin's Necklace: its type doesn't stack)
        rec, _ = rt.item(bytes(blade), sequel._replace(objects=objects))
        self.assertEqual((struct.unpack_from("<H", rec, rt.ITEM_POWER)[0],
                          struct.unpack_from("<H", rec, rt.ITEM_SPELL_SHOWN)[0]), (175, 175))
        objects[("RDFF", 704)] = wotr_record(704, rt.NECKLACE, 0, 30)  # (and the sequel's own silver one: no power, so none shown)
        silver = bytearray(sl_item(1010))
        struct.pack_into("<H", silver, 0x02, 150)
        rec, _ = rt.item(bytes(silver), sequel._replace(objects=objects))
        self.assertEqual(struct.unpack_from("<H", rec, rt.ITEM_SPELL_SHOWN)[0], 0)
        arrows = bytearray(sl_item(1500))
        struct.pack_into("<H", arrows, 0x12, 0x16D)  # (Chill Arrows, by name)
        struct.pack_into("<H", arrows, 0x02, 17)  # (17 of them)
        made = rt.item(bytes(arrows), sequel)[0]
        self.assertEqual(struct.unpack_from("<H", made, rt.ITEM_POWER)[0], 4)
        self.assertEqual(struct.unpack_from("<H", made, 0x02)[0], 17)  # (their count kept, not the spell's icon)
        blade[rt.SL_ITEM_SPELL], blade[0x0E] = 250, 3  # (Draketooth's STR +3: the sequel's own STR power, its +0Eh kept)
        made = rt.item(bytes(blade), sequel)[0]
        self.assertEqual((struct.unpack_from("<H", made, rt.ITEM_POWER)[0], made[0x0E]), (0x140, 3))
        blade[rt.SL_ITEM_SPELL] = 255  # (Dag's Dagger's CHA)
        self.assertEqual(struct.unpack_from("<H", rt.item(bytes(blade), sequel)[0], rt.ITEM_POWER)[0], 0x145)
        blade[rt.SL_ITEM_SPELL] = 50  # (a spell the sequel lacks: none)
        self.assertEqual(struct.unpack_from("<H", rt.item(bytes(blade), sequel)[0], rt.ITEM_POWER)[0], 0)
        # the sequel's own object keeps its spell; CHARTRAN's way (no spells) changes nothing
        sword = bytearray(sl_item(1010))
        sword[rt.SL_ITEM_SPELL] = 117
        self.assertEqual(rt.item(bytes(sword), sequel)[0][rt.ITEM_POWER], 0)
        self.assertEqual(rt.item(bytes(blade), sequel._replace(spells=None))[0][rt.ITEM_POWER], 0)

    def test_read_with_the_sequel_attached(self):
        """A Shattered Lands item (21 bytes) read the same while the Loader has the sequel's layout (game.py's
        ITEM_PLUS, ITEM_POWER and ITEM_NAME then the sequel's, past its end): by SL's own offsets (#756)."""
        from dsloader import ravitems, ravlog
        arrows = bytearray(sl_item(1500))
        struct.pack_into("<H", arrows, 0x12, 0x16D)  # (Chill Arrows, by name: no spell byte)
        plus = bytearray(sl_item(1500))
        plus[0x14] = 2  # (+2)

        def reading():
            return (rt.item_spell(bytes(arrows), {3: 3}), ravitems.sl_magic(bytes(arrows)),
                    ravitems.sl_magic(bytes(plus)), ravitems.sl_magic(sl_item(1500)))

        before = reading()
        ravlog.apply_layout()
        try:
            self.assertEqual(reading(), before)
        finally:
            ravlog.restore_layout()
        self.assertEqual(before, (4, False, True, False))  # (the arrows' spell by name; magic only by the plus)

    def test_tome(self):
        """The Tome of Understanding: the Loader's object of it with the power DSCLOG2's TOME knows (spell
        WOTR_TOME_SPELL + 1), on the item and shown; made a wizard scroll with a sequel scroll's OJFF."""
        from dsloader import ravitems, tome
        sequel = made_sequel()
        objects = dict(sequel.objects)
        own = ravitems.own_object(tome.TOME_OBJECT)
        objects[("RDFF", own)] = wotr_record(own, rt.WIZARD_SCROLL, 0, 30)
        sequel = sequel._replace(objects=objects, scrolls={}, spells={})
        rec, new = rt.item(tome.item(), sequel)
        self.assertEqual((new, struct.unpack_from("<H", rec, rt.ITEM_POWER)[0],
                          struct.unpack_from("<H", rec, rt.ITEM_SPELL_SHOWN)[0]), (21446, 318, 318))
        self.assertEqual(own, 21446)  # (DSCLOG2's TM_OBJECT)
        self.assertIn("TM_POWER    equ 317 + 1", open(os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "dos", "dsclog2.asm")).read())

    @unittest.skipUnless(WOTR and os.environ.get("DSUN_SL"), "needs DSUN_WOTR and DSUN_SL (the games' folders)")
    def test_real_names(self):
        from dsloader import ravlog
        with open(os.path.join(os.environ["DSUN_SL"], "RESOURCE.GFF"), "rb") as f:
            sl = gff.read_gff(f.read())
        with open(os.path.join(WOTR, "RESOURCE.GFF"), "rb") as f:
            names = ravlog.spell_table(f.read())[1]
        spells = rt.spell_map(sl, names)
        # the mod's items' spells: Focus Heat, Cause Light Wounds, Detect Invisibility, Resist Fire,
        # Cloak of Bravery, Protection from Normal Missiles, Protection from Evil; the arrows' touches
        self.assertEqual([spells.get(s) for s in (116, 72, 13, 87, 109, 36, 76, 3, 10, 39)],
                         [174, 118, 13, 138, 167, 35, 122, 3, 10, 38])
        # Kalkin's Necklace in Draj: Mind Bar, which the sequel spells another way
        layout = Path(__file__).resolve().parents[1] / "areas/sl/draj-villa.json"
        necklace, = json.loads(layout.read_text(encoding="utf-8"))["items"].values()
        rec = bytearray(21)
        rec[rt.SL_ITEM_SPELL] = necklace["power"]
        self.assertEqual((sl["SPIN", necklace["power"]].split(b":")[0], names[rt.item_spell(bytes(rec), spells) - 1]),
                         (b"MIND BAR", "Psionic Mind Bar"))


@unittest.skipUnless(WOTR and os.environ.get("DSUN_SL"), "needs DSUN_WOTR and DSUN_SL (the games' folders)")
class LowerCaseFilesTests(unittest.TestCase):
    """Both games' folders with their files' names in small letters (a copy on Linux, or one moved by hand: the
    Loader starts either game from one, files.find_file): the transfer reads and writes them as they are spelt."""

    def lowered(self, source, dest, copied=()):
        os.mkdir(dest)
        for name in os.listdir(source):
            path = os.path.join(source, name)
            if not os.path.isfile(path) or name == folderlock.NAME:  # (an earlier start's)
                continue
            to = os.path.join(dest, name.lower())
            shutil.copyfile(path, to) if name.upper() in copied else link(path, to)

    def test_transfer(self):
        import random
        with tempfile.TemporaryDirectory() as tmp:
            sl, rav, dos = (os.path.join(tmp, n) for n in ("sl", "rav", "dos"))
            self.lowered(os.environ["DSUN_SL"], sl)
            self.lowered(WOTR, rav, copied=(rt.ROSTER,))
            if not os.path.exists(os.path.join(rav, rt.ROSTER.lower())):  # (GOG's starting roster, as setup_ravager.sh has it)
                with open(os.path.join(WOTR, "__support", "save", rt.ROSTER), "rb") as f, \
                        open(os.path.join(rav, rt.ROSTER.lower()), "wb") as out:
                    out.write(f.read())
            os.mkdir(dos)
            save = os.path.join(SAVES, "pens-after-arena", "SAVE01.SAV")
            self.assertEqual(rt.same_named_in(save, rav), [])
            report = rt.transfer(save, rav, sl, dos, random.Random(1))
            self.assertIn("months have passed", report)
            self.assertNotIn(rt.ROSTER, os.listdir(rav))  # (the roster as spelt written, not a second one beside it)
            with open(os.path.join(rav, rt.ROSTER.lower()), "rb") as f:
                roster = gff.read_gff(f.read())
            with open(save, "rb") as f:
                party = rt.party_names(gff.read_gff(f.read()))
            listed = {rt.roster_name(roster, p) for p in rt.ROSTER_PLACES}
            self.assertEqual(len(party), 4)
            self.assertLessEqual(set(party.values()), listed)  # (the four members in the roster as read back)
