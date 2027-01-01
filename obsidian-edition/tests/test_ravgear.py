"""The magic weapons the sequel lacks and the mod's plain items, put in its shops, people and containers
(dsloader/ravgear.py).

Made-up records here; with DSUN_WOTR (the player's Wake of the Ravager folder) and DSUN_SL (Shattered
Lands'), the whole set is built from their files."""

import os
import shutil
import struct
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import dataitems, defaultparty, game, gff, ravager, ravgear, ravitems, ravscripts, ravspells, ravtransfer  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

WOTR, SL = os.environ.get("DSUN_WOTR"), os.environ.get("DSUN_SL")
END = dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0)


def item(obj):
    data = bytearray(0x17)
    struct.pack_into("<h", data, 0, -obj)
    return bytes(data)


def person(lists):
    """A person's RDFF: kind 2 (the creature), then each list (flags, its items' objects)."""
    recs = [dataitems.Record(1, 0, 2, 1, 0, bytes(10))]
    for flags, objs in lists:
        first = len(recs)
        recs.append(dataitems.Record(dataitems.FIRST, 0, dataitems.ITEM, 0, flags, item(objs[0])))
        for o in objs[1:]:
            recs.append(dataitems.Record(dataitems.NEXT, first, dataitems.ITEM, 0, ravgear.NEXT_FLAGS, item(o)))
            first = len(recs) - 1
    return dataitems.chunk(recs, END)


def pack_chain(rdff):
    """The objects of the pack's items, in their chain's order."""
    recs, _ = dataitems.records(rdff)
    head = next(i for i, r in enumerate(recs) if r.kind == dataitems.ITEM and r.level == dataitems.FIRST
                and r.flags == ravgear.PACK)
    out, at = [], head
    while at is not None:
        out.append(-struct.unpack_from("<h", recs[at].data, 0)[0])
        at = next((i for i, r in enumerate(recs) if r.kind == dataitems.ITEM and r.level == dataitems.NEXT
                   and r.of == at), None)
    return out


class TableTests(unittest.TestCase):
    def test_counts(self):
        magic = [k for k, g in ravgear.GEAR.items() if g.plus]
        self.assertEqual(len(magic), 26)  # (14 weapons, the shops' Bracers of Defense AC 8, the Ring and Cloak of
        # Protection, the Robe +3, the greater Chitinward, the Warden's Plate, and Ar'Anda's Shadowseeker)
        self.assertEqual(len(ravgear.GEAR) - len(magic), 20)  # (with the two continual lanterns)

    def test_greater_chitinward(self):
        """The greater Chitinward (the user's, 2026-11-30): the thri-kreen's types (ravager.KREEN_OWN on, made from
        Shattered Lands' records), +1 (the user's, 2026-12-22), 8,000 / 6,000 / 6,000, the chest of Free Action, amber shell plates with green
        shine, on Gamemaster Yiss (531), whom the party kills for his piece of the tri-key."""
        from dsloader import npcitems, ravager, ravobjects, worldgear
        gear = [ravgear.GEAR[k] for k in ravgear.GREATER_CHITINWARD]
        self.assertEqual([(g.type, g.plus, g.value, g.power, g.picture.sl) for g in gear],
                         [(ravager.KREEN_OWN, 1, 8000, ravobjects.FREE_ACTION_POWER, 2740),
                          (ravager.KREEN_OWN + 1, 1, 6000, 0, 2742), (ravager.KREEN_OWN + 2, 1, 6000, 0, 2744)])
        self.assertEqual([g.name for g in gear], [worldgear.CHITINWARD_CHEST, worldgear.CHITINWARD_ARMS,
                                                  worldgear.CHITINWARD_LEGS])
        self.assertEqual(ravgear.WHERE[531], ravgear.GREATER_CHITINWARD)
        self.assertEqual([ravager.mod_type(t) for t in game.KREEN_TYPES], [g.type for g in gear])
        table = ravager.mod_types_table(bytes(ravager.GAME_TYPES * ravager.TYPE_SIZE))
        self.assertEqual(len(table), ravager.RAV_TYPE_COUNT * ravager.TYPE_SIZE)
        for t in game.KREEN_TYPES:
            at = ravager.mod_type(t) * ravager.TYPE_SIZE
            self.assertEqual(table[at:at + ravager.TYPE_SIZE], ravager.wotr_type(npcitems.TYPES[t - game.GAME_TYPES]))
        objects = {("RDFF", 834): dataitems.chunk([dataitems.Record(dataitems.FIRST, 0, dataitems.ITEM, 0, 0, bytes.fromhex(
            "befcb0000f27c05d0f27200000000000b00006ff450003"))], dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0))}
        chest = ravgear.item_record("chitinward chest +1", objects, b"")
        arms = ravgear.item_record("chitinward arms +1", objects, b"")
        self.assertEqual(struct.unpack_from("<H", chest, 2)[0], ravobjects.FREE_ACTION_POWER)
        self.assertEqual(struct.unpack_from("<H", chest, 0x10)[0], ravobjects.FREE_ACTION_POWER)
        self.assertEqual((struct.unpack_from("<H", arms, 2)[0], struct.unpack_from("<H", arms, 0x10)[0]), (0, 0))
        self.assertEqual((chest[0x16], struct.unpack_from("<H", chest, 0x0A)[0]), (1, ravager.KREEN_OWN))

    def test_wardens_plate(self):
        """The Warden's Plate (Daaki's, 2026-12-21): Shattered Lands' set, piece for piece (its plus, price, name and
        picture; the mod's plate types, the sequel's metal helm), each on one carrier, none of whom is placed twice."""
        from dsloader import worldgear
        for key, sl in zip(ravgear.WARDENS_PLATE, worldgear.WARDENS_PLATE):
            g = ravgear.GEAR[key]
            self.assertEqual((0x10000 - struct.unpack_from("<H", sl)[0], struct.unpack_from("<H", sl, 6)[0],
                              struct.unpack_from("<H", sl, game.ITEM_NAME)[0], sl[game.ITEM_PLUS]),
                             (g.picture.sl, g.value, g.name, g.plus), key)
            self.assertEqual(bool(sl[ravtransfer.SL_ITEM_SPELL]), bool(g.power), key)
        self.assertEqual([ravgear.GEAR[k].type for k in ravgear.WARDENS_PLATE],
                         [ravager.mod_type(t) for t in (game.PLATE_CHEST_TYPE, game.PLATE_ARMS_TYPE,
                                                        game.PLATE_LEGS_TYPE)] + [ravgear.METAL_HELM])
        where = {k: obj for obj, keys in ravgear.WHERE.items() for k in keys if k in ravgear.WARDENS_PLATE}
        self.assertEqual(where, dict(zip(ravgear.WARDENS_PLATE, (210, 5164, 195, 496))))
        self.assertEqual(sum(k in ravgear.WARDENS_PLATE for keys in ravgear.WHERE.values() for k in keys), 4)

    def test_chitinward_shell_colours_and_shimmer(self):
        from dsloader import icons
        for key in ravgear.GREATER_CHITINWARD:
            picture = ravgear.GEAR[key].picture
            draw = next(make for _, _, obj, _, make in icons.ICONS if obj == picture.sl)
            green = draw([])
            amber = picture.make(green)
            self.assertNotEqual(amber, green)
            self.assertEqual(amber, icons.recolour(green, {69: 204, 70: 207, 53: 179, 54: 180,
                                                          55: 181, 56: 182, 57: 184}))
            lit = sum(p in icons.GREEN for row in amber for p in row)
            self.assertGreaterEqual(lit, 4)
            self.assertLessEqual(lit * 100, 15 * sum(p is not None for row in amber for p in row))

    def test_drawn_pictures_keep_their_object_numbers(self):
        # These numbers are saved in players' games: a drawn item added later goes at the end of GEAR's
        # drawn ones, never between them, or every saved piece after it shows the wrong picture.
        self.assertEqual({k: ravgear.picture_object(k) for k in ravgear.drawn()}, {
            "short sword +1": 19900, "short sword +2": 19901, "short sword +3": 19902, "pick +1": 19903,
            "pick +3": 19904, "great axe +2": 19905, "cahulaks +1": 19906, "chitinward chest +1": 19907,
            "chitinward arms +1": 19908, "chitinward legs +1": 19909})

    def test_saved_chitinward_as_it_is_now(self):
        """The greater set, +2 up to 2.21.7, is +1 on its own object (before #496 the lesser's); a lesser piece, +1
        then, has no plus; a piece as it is now is left alone."""
        from dsloader import worldgear
        for key, lesser in zip(ravgear.GREATER_CHITINWARD, worldgear.CHITINWARD_VALUES):
            gear = ravgear.GEAR[key]
            old = ravitems.own_object(gear.picture.sl)
            new = ravgear.picture_object(key)
            self.assertNotEqual(old, new)
            record = bytearray(item(old))
            struct.pack_into("<H", record, ravitems.ITEM_TYPE, gear.type)
            for picture, plus, want in ((old, 0, None), (old, 1, (old, 0, lesser)), (old, 2, (new, 1, gear.value)),
                                        (new, 1, None), (new, 2, (new, 1, gear.value))):
                struct.pack_into("<h", record, 0, -picture)
                record[ravgear.ITEM_PLUS] = plus
                self.assertEqual(ravgear.mended_shell(record), want, (key, picture, plus))
            struct.pack_into("<H", record, ravitems.ITEM_TYPE, 1)  # (another type's)
            record[ravgear.ITEM_PLUS] = 2
            self.assertIsNone(ravgear.mended_shell(record))

    def test_where_names_gear(self):
        for obj, keys in ravgear.WHERE.items():
            for k in keys:
                self.assertTrue(k in ravgear.GEAR or k in ravgear.OWN, (obj, k))

    def test_every_item_placed(self):
        used = {k for keys in ravgear.WHERE.values() for k in keys}
        used |= {k for rules in ravgear.REPLACED.values() for _, _, k in rules}
        self.assertEqual(used | set(ravgear.GIVEN), set(ravgear.GEAR) | set(ravgear.OWN))
        self.assertFalse(used & set(ravgear.GIVEN))  # (Shadowseeker: Ar'Anda's alone, placed nowhere)

    def test_own_items_placed_once(self):
        """The sequel's own items no one gave (the user's, 2026-11-29) each in one place; the transfer-only
        Wooden Longsword +1 (INT +3) with Solurnis and Stone Dagger +3 with the Runner; the transfer's own
        pairs (Belt, the Helms of STR +1 and Gaze Reflection) left out; the Helm +3 the nest's (ravscripts)."""
        where = [(obj, k) for obj, keys in ravgear.WHERE.items() for k in keys if k in ravgear.OWN]
        self.assertEqual(sorted(k for _, k in where), sorted(ravgear.OWN))
        self.assertIn((436, "wooden longsword +1"), where)
        self.assertIn((7, "stone dagger +3"), where)
        self.assertEqual((ravgear.OWN["wooden longsword +1"], ravgear.OWN["stone dagger +3"]), (685, 688))
        self.assertFalse({836, 837, 844, *ravscripts.NEST_DROPS} & set(ravgear.OWN.values()))
        self.assertEqual(len(set(ravgear.OWN.values())), len(ravgear.OWN))
        # (none where a usual playthrough can miss it, by the walkthrough, 2026-11-30: Zorani is scared off, a Mind
        # Flayer may be skipped, the Mosaic is a side trip, a pyramid Gladiator's or Draxan's fight isn't sure)
        found = {obj for obj, k in where if not k.startswith("bracelet of ")}
        self.assertFalse(found & {470, 533, 2217, 3089, 518, 503, 210})
        # (but the seven bracelets are where Daaki chose, 2026-12-27, each on its own)
        self.assertEqual({obj: ravgear.OWN[k] for obj, k in where if k.startswith("bracelet of ")},
                         {464: 31403, 139: 31407, 3089: 31408, 533: 31410, 290: 31411, 537: 31414, 527: 31416})

    def test_own_item_record(self):
        """An OWN item's record is its object's own first item record, as the sequel has it, but a named one's
        name (ravager.RAV_NAMED: the Wooden Longsword +1 the Agafari Sage)."""
        rec = bytes.fromhex("53fd00000f27e8fd0f27100000000300430106ff1a0001")
        objects = {("RDFF", 685): dataitems.chunk([dataitems.Record(dataitems.FIRST, 0, dataitems.ITEM, 0, 0, rec)],
                                                  dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0))}
        made = ravgear.item_record("wooden longsword +1", objects, b"")
        self.assertEqual(made[:0x14] + made[0x16:], rec[:0x14] + rec[0x16:])
        from dsloader import ravager
        self.assertEqual(struct.unpack_from("<H", made, 0x14)[0], ravager.rav_name(b"Agafari Sage"))
        self.assertEqual(ravgear.picture_object("wooden longsword +1"), 685)

    def test_own_ioun_stone(self):
        """The Ioun Stone of movement +0 (30012) placed is WIS +1 (ravobjects.ioun_record), with Tantris."""
        from dsloader import ravobjects
        rec = bytes.fromhex("c48a47010f27983a0f27360000000000470105ffe40000")
        objects = {("RDFF", 30012): dataitems.chunk([dataitems.Record(dataitems.FIRST, 0, dataitems.ITEM, 0, 0, rec)],
                                                    dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0))}
        made = ravgear.item_record("ioun stone wis", objects, b"")
        self.assertEqual(struct.unpack_from("<HHhH", made, 2)[0], 0x144)
        self.assertEqual(struct.unpack_from("<hH", made, 0x0E), (1, 0x144))
        self.assertEqual(struct.unpack_from("<H", made, 6)[0], ravobjects.IOUN_VALUE)
        self.assertIn("ioun stone wis", ravgear.WHERE[438])

    def test_shop_bracers(self):
        """The Armorer's and the Salesperson's plain leather Bracer (the sequel's type 20, +0) is the mod's
        Bracers of Defense AC 8 (its type, +2, the DMG's 6,000), the AC 8 pair's picture (the user's, 2026-11-29)."""
        from dsloader import ravager, worldgear
        self.assertEqual(set(ravgear.REPLACED), {152, 154})
        g = ravgear.GEAR[ravgear.BRACERS_AC8]
        self.assertEqual((g.type, g.name, g.value, g.plus, g.picture.sl),
                         (ravager.mod_type(game.BRACERS_TYPE), worldgear.BRACERS_NAME, 6000, 2, 2736))

    def test_replaced_in_place(self):
        """A replaced item keeps its place and slot in the seller's list; the rest are left be."""
        old = bytearray(0x17)
        struct.pack_into("<H", old, 0x0A, 20)
        old[0x13] = 3
        other = bytearray(0x17)
        struct.pack_into("<H", other, 0x0A, 20)
        other[0x16] = 1  # (a +1: not the plain one)
        like = bytearray(0x17)
        objects = {("RDFF", 825): dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, bytes(like))], END)}
        rdff = dataitems.chunk([dataitems.Record(1, 0, 1, 1, ravgear.PACK, bytes(old)),
                                dataitems.Record(2, 0, 1, 2, 2, bytes(other))], END)
        recs, _ = dataitems.records(ravgear.replaced_items(rdff, ((20, 0, ravgear.BRACERS_AC8),), objects, b""))
        self.assertEqual(struct.unpack_from("<H", recs[0].data, 0x0A)[0], 110)
        self.assertEqual((recs[0].data[0x13], recs[0].data[0x16]), (3, 2))
        self.assertEqual(struct.unpack_from("<h", recs[0].data, 0)[0], -ravitems.own_object(2736))
        self.assertEqual(recs[1].data, bytes(other))

    def test_short_sword_plus_one_at_notaku(self):
        self.assertEqual(ravgear.WHERE[58], ("short sword +1", "metal dagger +1", "torch", "hooded lantern"))

    def test_drawn_pictures_clear_of_the_transfer(self):
        # the transfer's numbers: 20000 + SL's below 10000, 14000 + SL's 30000 on (SL's highest is 32003);
        # 13000-13999 drew another picture in the game (2026-11-25)
        objs = [ravgear.picture_object(k) for k in ravgear.drawn()]
        self.assertTrue(objs)
        for o in objs:
            self.assertTrue(16004 <= o < 20000, o)
        self.assertEqual(len(set(objs)), len(objs))

    def test_plain_pictures_are_the_transfer_numbers(self):
        for key, g in ravgear.GEAR.items():
            if g.picture.make is None and key not in ravgear.ART:
                self.assertEqual(ravgear.picture_object(key), ravitems.own_object(g.picture.sl), key)

    def test_drawn_gear_has_its_own_objects(self):
        """The gear drawn for the sequel (ART): object numbers saved in players' games, nobody else's, each with its
        picture, one the item box draws small when it is taller or wider than 16."""
        from dsloader import icons, itemart, ravager
        self.assertEqual({k: n for k, (n, _) in ravgear.ART.items()}, {
            "cahulaks +2": 19950, "polearm +1": 19951, "polearm +2": 19952, "pick +2": 19953, "staff sling +1": 19954,
            "staff sling +2": 19955, "robe +3": 19956, "ring of protection +3": 19957})
        for key, (number, name) in ravgear.ART.items():
            self.assertIsNone(ravgear.GEAR[key].picture.make, key)
            rows = icons.decode(itemart.chunk(name, "wr"))
            self.assertEqual(max(len(rows), len(rows[0])) > icons.BOX_PICTURE, number in ravager.BOX_TALL, key)

    def test_saved_drawn_gear_gets_its_own_object(self):
        """A saved polearm +1 and the like leaves the object it shared with an item from Shattered Lands; that item,
        of the same type and plus but its own name, stays; a Fine Bow gets its own."""
        from dsloader import ravager
        for key, (number, _) in ravgear.ART.items():
            gear = ravgear.GEAR[key]
            record = bytearray(item(ravitems.own_object(gear.picture.sl)))
            struct.pack_into("<H", record, ravitems.ITEM_TYPE, gear.type)
            struct.pack_into("<H", record, ravitems.ITEM_NAME, 20)
            struct.pack_into("<H", record, ravgear.ITEM_VALUE, 777)
            record[ravgear.ITEM_PLUS] = gear.plus
            self.assertEqual(ravgear.mended(bytes(record)), (number, gear.plus, 777), key)
            if key not in (ravgear.ROBE, ravgear.RING_OF_PROTECTION):
                struct.pack_into("<H", record, ravitems.ITEM_NAME, ravager.NAMES_GAME + 5)
                self.assertIsNone(ravgear.mended(bytes(record)), key)
            struct.pack_into("<h", record, 0, -number)
            self.assertIsNone(ravgear.mended(bytes(record)), key)
        bow = bytearray(item(1017))
        struct.pack_into("<H", bow, ravitems.ITEM_NAME, ravager.FINE_BOW_NAME)
        self.assertEqual(ravgear.mended(bytes(bow))[0], ravgear.FINE_BOW)

    def test_magic_values(self):
        for key, g in ravgear.GEAR.items():
            if key == ravgear.ROBE:
                self.assertEqual(g.value, 40000 + 20000, key)  # (the Veiled Robe's and 20,000 for the plus more)
            elif key in (ravgear.RING_OF_PROTECTION, ravgear.CLOAK_OF_PROTECTION):
                self.assertEqual(g.value, ravgear.PROTECTION_PLUS * g.plus, key)
            elif key == ravgear.SHADOWSEEKER:
                self.assertEqual(g.value, 22000, key)  # (Shattered Lands' price: arms.SWORD_VALUE)
            elif g.plus and "sling" not in key and "cahulaks +1" != key and key != ravgear.BRACERS_AC8 \
                    and key not in ravgear.GREATER_CHITINWARD + ravgear.WARDENS_PLATE:  # (weapons: the armour's its own tests)
                self.assertEqual(g.value, ravgear.MELEE_PLUS * g.plus, key)

    def test_protection_items(self):
        """The Ring of Protection +3 (the sequel's Ring, DSCLOG2's PROT_RING) with Raenika and the Cloak of
        Protection +2 (the mod's cloak, PROT_CLOAK) with Keign (the user's ask, 2026-11-30), named and pictured as
        Shattered Lands' +1s."""
        from dsloader import npcitems, ravager, ring
        r, c = ravgear.GEAR[ravgear.RING_OF_PROTECTION], ravgear.GEAR[ravgear.CLOAK_OF_PROTECTION]
        self.assertEqual((r.type, r.name, r.plus, r.value), (45, ring.NAME_ENTRY, 3, 45000))
        self.assertEqual((c.type, c.name, c.plus, c.value), (ravager.mod_type(game.CLOAK_TYPE), npcitems.CLOAK, 2, 30000))
        self.assertEqual(c.type, 103)
        self.assertIn(ravgear.RING_OF_PROTECTION, ravgear.WHERE[496])
        self.assertIn(ravgear.CLOAK_OF_PROTECTION, ravgear.WHERE[195])

    def test_robe(self):
        """The Robe +3 (the user's ask, 2026-11-30): the mod's robe type, which the robes' rules know by its plus
        (the Veiled Robe's every-save +1 and slots at 2 or more), on Fermin at the Crypt's door."""
        from dsloader import kits, ravager, robes
        g = ravgear.GEAR[ravgear.ROBE]
        self.assertEqual((g.type, g.plus, g.value), (ravager.mod_type(game.ROBE_TYPE), 3, 60000))
        self.assertEqual(g.type, 127)
        self.assertEqual(robes.save(3, 500), 1)
        self.assertEqual(robes.slots(3, kits.WIZARD, 2, 3), 4)
        self.assertEqual(ravgear.WHERE[160], (ravgear.ROBE,))

    def test_carriers_fought(self):
        """No new item on a friendly person (the user's rule, 2026-11-30: on people the party fights, in its shops
        or in chests it can loot): the Humbleton halflings, Irma, Jumah, Dhukkar, Arslan, Alhena, Surrakina, a
        Veiled Alliance guard, a Thief the walkthrough never fights."""
        friendly = {98, 102, 87, 83, 100, 263, 143, 141, 8, 10, 166, 60}
        self.assertFalse(friendly & set(ravgear.placed()))


class RecordTests(unittest.TestCase):
    def test_pack_appended(self):
        rdff = person([(17, [600]), (4, [601, 602])])
        out = ravgear.with_pack_items(rdff, [item(700), item(701)])
        self.assertEqual(pack_chain(out), [601, 602, 700, 701])

    def test_new_pack(self):
        rdff = person([(17, [600])])
        out = ravgear.with_pack_items(rdff, [item(700)])
        self.assertEqual(pack_chain(out), [700])

    def test_item_record(self):
        like = ravgear.GEAR["short sword +1"].like
        template = bytearray(0x17)
        template[0x12] = 5
        objects = {("RDFF", like): dataitems.chunk([dataitems.Record(1, 0, 1, 1, 0, bytes(template))], END)}
        rec = ravgear.item_record("short sword +1", objects, b"")
        g = ravgear.GEAR["short sword +1"]
        self.assertEqual(struct.unpack_from("<h", rec, 0)[0], -ravgear.picture_object("short sword +1"))
        self.assertEqual(struct.unpack_from("<H", rec, ravgear.ITEM_VALUE)[0], g.value)
        self.assertEqual(struct.unpack_from("<H", rec, ravitems.ITEM_TYPE)[0], g.type)
        self.assertEqual(struct.unpack_from("<H", rec, ravitems.ITEM_NAME)[0],
                         ravager.mod_name(ravgear.SHORT_SWORD_NAME))
        self.assertEqual(rec[ravgear.ITEM_PLUS], 1)
        self.assertEqual(rec[0x12], 5)  # (the template's)


class StableColourTests(unittest.TestCase):
    def test_screen_own_left_out(self):
        base = bytes(range(256)) * 3
        resources = {("PAL ", 1000): base}
        numbers = [c for c, _ in ravitems.stable_colours(resources, [base])]
        self.assertEqual(numbers[0], 16)
        self.assertNotIn(2, numbers)


class BookTests(unittest.TestCase):
    """The new wizard spells' spellbooks (ravgear.BOOKS)."""

    def objects(self):
        rdff = {like: dataitems.chunk([dataitems.Record(1, 0, dataitems.ITEM, 0, 0, item(like)),
                                       dataitems.Record(3, 0, 4, 77, 5, bytes(15))], END)
                for like in ravgear.BOOK_LIKE.values()}
        out = {("RDFF", like): chunk for like, chunk in rdff.items()}
        out.update({("OJFF", like): bytes([like & 0xFF]) * 16 for like in rdff})
        return out

    def test_one_of_each_spell_in_the_taught_numbers(self):
        self.assertEqual(sorted(b.spell for b in ravgear.BOOKS.values()), sorted(ravspells.SPELLS))
        objects = [b.object for b in ravgear.BOOKS.values()]
        self.assertEqual(len(set(objects)), len(objects))  # (a shop shows items of one object as one)
        for obj in objects:
            self.assertIn(obj, ravgear.SPELLBOOKS)
            self.assertNotIn(obj, range(31300, 31400))  # (a one-use scroll: cast, not learnt)

    def test_prices_a_level(self):
        for key, b in ravgear.BOOKS.items():
            self.assertEqual(b.value, 6000 if b.spell == ravspells.GRACE else 3000, key)

    def test_record_teaches_its_spell(self):
        objects = self.objects()
        for key, b in ravgear.BOOKS.items():
            rec = ravgear.item_record(key, objects, b"")
            self.assertEqual(struct.unpack_from("<h", rec, 0)[0], -b.object)
            self.assertEqual(struct.unpack_from("<H", rec, ravgear.ITEM_POWER)[0], b.spell + 1)
            self.assertEqual(struct.unpack_from("<H", rec, ravgear.ITEM_SPELL)[0], b.spell + 1)
            self.assertEqual(struct.unpack_from("<H", rec, ravgear.ITEM_VALUE)[0], b.value)
            chunks = ravgear.book_chunks(key, objects)
            self.assertEqual(chunks[("OJFF", b.object)], objects[("OJFF", b.like)])  # (the book's picture)
            recs, _ = dataitems.records(chunks[("RDFF", b.object)])
            self.assertEqual(recs[0].data, rec)
            self.assertEqual(ravgear.picture_object(key), b.object)

    def test_notaku_sells_all_six(self):
        self.assertEqual(ravgear.BOOK_WHERE[58], tuple(ravgear.BOOKS))
        self.assertEqual(ravgear.placed()[58], ravgear.WHERE[58] + tuple(ravgear.BOOKS))
        self.assertEqual(ravgear.placed(books=False), ravgear.WHERE)

    def test_switch(self):
        """The books with the new spells' switch only (ravager.write_objects: ravspells.SKIP)."""
        for skip, want in ((frozenset(), True), (frozenset({ravspells.SKIP}), False)):
            asked = []
            with mock.patch.object(ravager, "_write_copy", lambda g, n, d, fixed, s: fixed(b"", s)), \
                    mock.patch.object(ravager, "read_added", lambda d, strict=False: {}), \
                    mock.patch.object(ravager, "objects_fixed", lambda d, s, added, gear, arrows=None, party=None, funnel=None, pictures=None, glows=None, beasts=None, given=None: (gear({}), [])), \
                    mock.patch.object(ravgear, "from_files", lambda c, sl, g, books=True: asked.append(books) or {}):
                ravager.write_objects("wotr", "dos/OBJEX2.GFF", skip, sl_dir="sl")
            self.assertEqual(asked, [want], skip)


@unittest.skipUnless(WOTR and SL, "needs DSUN_WOTR and DSUN_SL")
class FilesTests(unittest.TestCase):
    def test_every_carrier_in_the_copy(self):
        """In the whole copy the Loader writes, every carrier has its own items and all of the mod's: Raenika, Fermin
        and the Runner, whose bracers the copy also changes, had none of the mod's up to 2026-12-21."""
        with tempfile.TemporaryDirectory() as d:
            copy = os.path.join(d, "OBJEX2.GFF")
            ravager.write_objects(WOTR, copy, frozenset(), SL)
            with open(copy, "rb") as f:
                made = gff.read_gff(f.read())
        with open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb") as f:
            objects = gff.read_gff(f.read())

        def held(chunks, obj):
            return [r for r in dataitems.records(chunks[("RDFF", obj)])[0]
                    if r.kind == dataitems.ITEM and len(r.data) >= 0x17]
        short = [obj for obj, keys in ravgear.WHERE.items() if len(held(made, obj)) < len(held(objects, obj)) + len(keys)]
        self.assertEqual(short, [])

    def test_built(self):
        with open(os.path.join(WOTR, ravager.OBJECTS_FILE), "rb") as f:
            objects = gff.read_gff(f.read())
        out = ravgear.from_files(objects, SL, WOTR)
        for key in ravgear.GEAR:
            obj = ravgear.picture_object(key)
            for kind in ("OJFF", "BMP ", "RDFF"):
                self.assertIn((kind, obj), out, key)
        for key, book in ravgear.BOOKS.items():
            for kind in ("OJFF", "RDFF", "BMP "):
                self.assertNotIn((kind, book.object), objects, key)  # (numbers free in the sequel)
            for kind in ("OJFF", "RDFF"):
                self.assertIn((kind, book.object), out, key)
            recs, _ = dataitems.records(out[("RDFF", book.object)])
            self.assertEqual(struct.unpack_from("<H", recs[0].data, ravgear.ITEM_POWER)[0], book.spell + 1)
            like, = struct.unpack_from("<H", objects[("OJFF", book.like)], ravitems.OJFF_ICON)
            self.assertEqual(struct.unpack_from("<H", out[("OJFF", book.object)], ravitems.OJFF_ICON)[0], like)
        for obj, keys in ravgear.placed().items():
            chain = pack_chain(out[("RDFF", obj)])
            self.assertEqual(chain[-len(keys):], [ravgear.picture_object(k) for k in keys], obj)
        # (Ar'Anda's Shadowseeker: the record defaultparty gives her, and its picture the transfer's object for SL's)
        with open(os.path.join(WOTR, ravager.RESOURCE_FILE), "rb") as f:
            text = gff.read_gff(f.read())[("TEXT", 1000)]
        self.assertEqual(ravgear.item_record(ravgear.SHADOWSEEKER, objects, text), defaultparty.RAV_BLADE)
        self.assertEqual(ravgear.picture_object(ravgear.SHADOWSEEKER), ravitems.own_object(ravgear.SL_SHADOWSEEKER))
        self.assertEqual(-struct.unpack_from("<h", defaultparty.RAV_BLADE)[0], ravgear.picture_object(ravgear.SHADOWSEEKER))
        bare = ravgear.from_files(objects, SL, WOTR, books=False)
        self.assertFalse([k for k in bare if k[1] in ravgear.SPELLBOOKS])


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class BoneHelmTests(unittest.TestCase):
    """DSCLOG2's PROBE_HELM_AC and PROBE_BOX_AC give the mod's Bone Helm (its type 104, AC 0 in its record)
    AC 1 with RULE_HELMS, whatever its name; another type keeps its record's AC."""

    @classmethod
    def setUpClass(cls):
        from test_dsclog_drawing import build
        exe, cls.sym = build(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos", "dsclog2.asm"))
        cls.image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]

    def ac(self, probe, kind, rules, type_ac=0, name=0):
        tsr, types, ss, items = 0x1000, 0x6000, 0x4000, 0x7000
        mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.mem_write(tsr * 16, self.image)
        mu.mem_write(tsr * 16 + self.sym["rules"], struct.pack("<H", rules))
        mu.mem_write(tsr * 16 + 0xFFF0, b"\xf4")
        mu.mem_write(types * 16 + 0x0E, bytes([type_ac]))
        mu.mem_write(0x5000 * 16 + 0x19C1, struct.pack("<HH", 0, items))  # (ITEMS_PTR; the item worn, record 3)
        mu.mem_write(items * 16 + 3 * ravager.ITEM_SIZE + ravager.ITEM_NAME, struct.pack("<H", name))
        mu.mem_write(ss * 16 + 0x606, struct.pack("<H", 3))
        mu.mem_write(ss * 16 + 0x600 - 0x324, struct.pack("<H", 3))  # (HELM_LIST's first entry)
        mu.mem_write(ss * 16 + 0x7FA, struct.pack("<HHH", 0xFFF0, tsr, 0x202))
        regs = dict(cs=tsr, ds=0x5000, es=types, ss=ss, esp=0x7FA, ebp=0x600, ebx=0, eax=0x7777, edi=0)
        regs["ecx" if probe == "probe_helm_ac" else "esi"] = kind
        for name, value in regs.items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(tsr * 16 + self.sym[probe], tsr * 16 + 0xFFF0)
        return mu.reg_read(r.UC_X86_REG_AX)

    def test_bone_helm(self):
        for probe in ("probe_helm_ac", "probe_box_ac"):
            self.assertEqual(self.ac(probe, ravager.BONE_HELM_TYPE, game.RULE_HELMS), 1, probe)
            self.assertEqual(self.ac(probe, ravager.BONE_HELM_TYPE, 0), 0, probe)
            self.assertEqual(self.ac(probe, 60, game.RULE_HELMS, 3), 3, probe)

    def test_named_helms_count_as_the_plain_one(self):
        """The Cloud Helm and the Helm of Might (RAV_NAMED) are helms too; the hat of their type isn't."""
        for name, want in ((0x24, 1), (ravager.rav_name(b"Cloud Helm"), 1), (ravager.rav_name(b"Helm of Might"), 1),
                           (ravager.HAT_NAME, 0)):
            for probe in ("probe_helm_ac", "probe_box_ac"):
                with self.subTest(name=name, probe=probe):
                    self.assertEqual(self.ac(probe, ravager.HELM_TYPE, game.RULE_HELMS, name=name), want)

    def test_the_gears_helm_is_that_type(self):
        self.assertEqual(ravgear.GEAR["bone helm"].type, ravager.BONE_HELM_TYPE)


if __name__ == "__main__":
    unittest.main()


class MendTests(unittest.TestCase):
    def test_every_record_mended_bags_too(self):
        # A save from before #496: one +2 chest worn, one +2 legs in a bag (no thing's list reaches it
        # directly), and a lesser +1 chest, which loses its plus; and a +2 chest on its own object. The mend reads the whole table under the item gate.
        import contextlib
        from dsloader import icons, itemgate, ring, ravlog
        size, base = ravager.ITEM_SIZE, 0x9000  # (the sequel's layout, as the running log has game's)
        memory = bytearray(itemgate.ITEM_RECORDS * size)
        chest, legs = "chitinward chest +1", "chitinward legs +1"

        def put(index, key, plus):
            rec = bytearray(item(ravitems.own_object(ravgear.GEAR[key].picture.sl)))
            struct.pack_into("<H", rec, ravitems.ITEM_TYPE, ravgear.GEAR[key].type)
            rec[ravgear.ITEM_PLUS] = plus
            struct.pack_into("<H", rec, icons.PICTURE_CACHE, 1234)
            memory[index * size:index * size + len(rec)] = rec
        put(3, chest, 2)
        put(250, legs, 2)
        put(7, chest, 1)
        put(9, chest, 2)
        struct.pack_into("<h", memory, 9 * size, -ravgear.picture_object(chest))

        class Guest:
            def read(self, at, n):
                return bytes(memory[at - base:at - base + n])

            def write(self, at, data):
                memory[at - base:at - base + len(data)] = data

        class Items:
            items = base

            def item(self, index):
                return bytes(memory[index * size:(index + 1) * size])

        log = object.__new__(ravlog.RavDiceLog)
        log.__dict__.update(guest=Guest(), tsr_hdr=0, _party_changed_at=0.0,
                            game=mock.Mock(region=lambda: 1, ds=0))
        log._writable = lambda ranges: contextlib.nullcontext()
        objects = {("BMP ", ravgear.picture_object(k)): b"" for k in ravgear.GREATER_CHITINWARD}
        with mock.patch.object(game, "ITEM_SIZE", size), mock.patch.object(game, "far_pointer", return_value=base), \
                mock.patch.object(ring, "held", return_value=Items()), \
                mock.patch.object(itemgate, "release"), \
                mock.patch("builtins.open", mock.mock_open(read_data=b"")), \
                mock.patch.object(gff, "read_gff", return_value=objects):
            log._mend_items()
        number = lambda i: struct.unpack_from("<h", memory, i * size)[0]
        cache = lambda i: struct.unpack_from("<H", memory, i * size + icons.PICTURE_CACHE)[0]
        plus = lambda i: memory[i * size + ravgear.ITEM_PLUS]
        self.assertEqual([plus(i) for i in (3, 250, 7, 9)], [1, 1, 0, 1])
        self.assertEqual([struct.unpack_from("<H", memory, i * size + ravgear.ITEM_VALUE)[0] for i in (3, 250, 7, 9)],
                         [8000, 6000, 1500, 8000])
        self.assertEqual((number(9), cache(9)), (-ravgear.picture_object(chest), 1234))
        self.assertEqual((number(3), cache(3)), (-ravgear.picture_object(chest), 0))
        self.assertEqual((number(250), cache(250)), (-ravgear.picture_object(legs), 0))
        self.assertEqual((number(7), cache(7)), (-ravitems.own_object(ravgear.GEAR[chest].picture.sl), 1234))

    def test_a_necks_charges(self):
        """#1802: a neck item worn before neck items stopped stacking has its power for its charges. It gets those it had
        when new, Shattered Lands' or the sequel's own, once; one with its own charges keeps them."""
        def neck(number, charges, power, kind=ravager.NECK_TYPE):
            rec = bytearray(ravager.ITEM_SIZE)
            struct.pack_into("<h", rec, 0, -number)
            struct.pack_into("<H", rec, ravitems.ITEM_TYPE, kind)
            struct.pack_into("<HH", rec, ravgear.ITEM_CHARGES, charges, power)
            return bytes(rec)

        def sl_record(charges):
            rec = bytearray(21)
            rec[ravgear.ITEM_CHARGES] = charges
            return bytes(rec)
        sl = {("RDFF", 31012): 12, ("RDFF", 4642): 3}
        sequel = {("RDFF", 1209): neck(1209, 0, 247), ("RDFF", ravitems.own_object(4642)): neck(ravitems.own_object(4642), 0, 0)}
        asked = mock.Mock(return_value=sl)
        records = lambda chunks, obj: chunks.get(("RDFF", obj)) if chunks is sequel else sl_record(sl[("RDFF", obj)])
        with mock.patch.object(ravitems, "_first_record", side_effect=records):
            for number, power, want in ((1209, 247, 0), (ravitems.own_object(31012), 28, 12),
                                        (ravitems.own_object(4642), 321, 3), (ravitems.own_object(4700), 325, None),
                                        (ravitems.own_object(31012), 5, None)):  # (maybe used down to 5: left alone)
                with self.subTest(number=number):
                    worn = neck(number, power, power)
                    self.assertTrue(ravgear.lost_charges(worn))
                    self.assertEqual(ravgear.first_charges(worn, sequel, asked), want)
                    self.assertFalse(ravgear.lost_charges(neck(number, want or power - 1, power)))
        self.assertFalse(ravgear.lost_charges(neck(1209, 0, 0)))
        self.assertFalse(ravgear.lost_charges(neck(1209, 28, 28, ravager.NECK_TYPE + 1)))

    def test_fruit_spell(self):
        """A magic fruit that shows another spell than it holds (Abelard's, #1998) gets its spell back; nothing else does."""
        def item(number, shown, power, kind=ravitems.KEEPSAKE_TYPE):
            rec = bytearray(ravager.ITEM_SIZE)
            struct.pack_into("<hH", rec, 0, -number, shown)
            struct.pack_into("<H", rec, ravitems.ITEM_TYPE, kind)
            struct.pack_into("<H", rec, ravgear.ITEM_POWER, power)
            return bytes(rec)
        self.assertEqual(ravgear.fruit_spell(item(31950, 127, 128)), 128)
        for other in (item(31950, 128, 128), item(31950, 0, 128), item(31950, 127, 0), item(735, 136, 137),
                      item(31950, 127, 128, ravitems.KEEPSAKE_TYPE + 1)):
            self.assertIsNone(ravgear.fruit_spell(other))
