"""The item board's weapon rows for Recompiled (dsloader.widesheet.item_rows): each weapon in the game's
item table by its name, its kind, the hands each party member needs and its trait."""
import json
import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dsloader import areas, game, itemgate, specialize, widesheet  # noqa: E402

DS, ITEMS, TYPES = 0x1000, 0x20000, 0x30000
CHAIN_TYPE, SILK_TYPE = 200, 201  # (made-up types: a metal chest armour, a named one of leather)


class Guest:
    def __init__(self, memory: bytearray):
        self.memory = memory

    def read(self, at: int, n: int) -> bytes:
        return bytes(self.memory[at:at + n])


class Data:
    """A GameData's few calls item_rows makes."""
    NAMES = {1: "Kreenfang", 2: "Long Sword", 3: "Ring", 4: "Chain Chest Armor", 5: "Silk Armor",
             6: "Shillelagh", 7: "Pear"}
    TWO_HANDED = {game.GYTHKA_TYPE, game.CAHULAKS_TYPE}

    def __init__(self, records, races):
        memory = bytearray(TYPES + 0x200 * game.ITEM_TYPE_SIZE)
        struct.pack_into("<HH", memory, DS * 16 + game.ITEMS_PTR, ITEMS & 0xF, ITEMS >> 4)
        struct.pack_into("<HH", memory, DS * 16 + game.ITEM_TYPES_PTR, TYPES & 0xF, TYPES >> 4)
        for item_type, material in ((CHAIN_TYPE, 4), (SILK_TYPE, 5)):
            at = TYPES + item_type * game.ITEM_TYPE_SIZE
            memory[at + 0x0F], memory[at + 8], memory[at + 9] = 0x80, material, widesheet.CHEST
        memory[TYPES + game.RING_TYPE * game.ITEM_TYPE_SIZE + 9] = widesheet.FINGER
        for n, (item_type, name) in enumerate(records):
            at = ITEMS + n * game.ITEM_SIZE
            struct.pack_into("<H", memory, at + game.ITEM_TYPE, item_type)
            struct.pack_into("<H", memory, at + game.ITEM_NAME, name)
        self.guest, self.ds, self.races = Guest(memory), DS, races

    def sheet(self, member):
        sheet = bytearray(game.SHEET_SIZE)
        sheet[game.SHEET_RACE] = self.races[member]
        return bytes(sheet)

    def item_name(self, index):
        return self.NAMES.get(index, f"item {index}")

    def two_handed_type(self, item_type):
        return item_type in self.TWO_HANDED

    def creature_name(self, member):
        return ("Gerakis", "Cilla", "Cermak", "Kratchek")[member]


def rows(data: bytes):
    assert data[:4] == b"DSI4"
    names = [data[4 + 16 * m:20 + 16 * m].rstrip(b"\0").decode() for m in range(4)]
    count, = struct.unpack_from("<H", data, 68)
    size = struct.calcsize(widesheet.ITEM_ROW)
    out = {}
    for i in range(count):
        name, kind, hands, heading, sentence, info, blurb, full = struct.unpack_from(widesheet.ITEM_ROW, data, 70 + i * size)
        out[name.rstrip(b"\0").decode()] = (kind.rstrip(b"\0").decode(), list(hands), heading.rstrip(b"\0").decode(),
                                            sentence.rstrip(b"\0").decode(), info.rstrip(b"\0").decode())
    return names, out


def blurb_of(data, name):
    with mock.patch.object(game, "RULES_IN_FORCE", game.RULE_WEAPON_TRAITS):
        raw = widesheet.item_rows(data)
    size = struct.calcsize(widesheet.ITEM_ROW)
    count, = struct.unpack_from("<H", raw, 68)
    for i in range(count):
        row = struct.unpack_from(widesheet.ITEM_ROW, raw, 70 + i * size)
        if row[0].rstrip(b"\0").decode() == name:
            return row[6].rstrip(b"\0").decode()
    return ""


class ItemRows(unittest.TestCase):
    def setUp(self):
        widesheet._kinds.clear()
        self.sword = specialize._TYPES["long sword"][1]
        self.data = Data([(game.GYTHKA_TYPE, 1), (self.sword, 2), (game.RING_TYPE, 3), (CHAIN_TYPE, 4),
                          (SILK_TYPE, 5), (28, 6), (60, 7)],
                         [game.RACE_HALF_GIANT, 1, 1, 8])

    def test_kinds_hands_and_traits(self):
        with mock.patch.object(game, "RULES_IN_FORCE", game.RULE_HALF_GIANT | game.RULE_WEAPON_TRAITS):
            names, out = rows(widesheet.item_rows(self.data))
        self.assertEqual(names, ["Gerakis", "", "", ""])  # (a half-giant holds a gythka in one hand)
        # (every named item has a row, Daaki's ask of 7 December: Silk Armor by its silk)
        self.assertEqual(set(out), {"Kreenfang", "Long Sword", "Ring", "Chain Chest Armor", "Shillelagh", "Pear",
                                    "Silk Armor"})
        self.assertEqual(out["Ring"][:2], ("", [0, 0, 0, 0]))
        self.assertIn("finger", blurb_of(self.data, "Ring"))  # (by where it is worn)
        self.assertIn("fruit", blurb_of(self.data, "Pear"))  # (a potion, by its name)
        self.assertEqual(out["Chain Chest Armor"][:3], ("", [0, 0, 0, 0], ""))  # (no weapon rows)
        self.assertIn("rings", blurb_of(self.data, "Chain Chest Armor"))
        self.assertEqual(out["Shillelagh"][:2], ("", [1, 1, 1, 1]))  # (a spell's club: no kind row, held)
        self.assertIn("spell", blurb_of(self.data, "Shillelagh"))
        kind, hands, heading, sentence, info = out["Kreenfang"]
        self.assertEqual((kind, hands, heading), ("Gythka", [1, 2, 2, 2], "PIERCING STRIKE"))
        self.assertIn("-4 to hit", sentence)
        self.assertIn("never gets worse than 10", sentence)
        self.assertIn("normal", info)
        self.assertIn("thri-kreen", blurb_of(self.data, "Kreenfang"))
        self.assertEqual(out["Long Sword"][:3], ("Long sword", [1, 1, 1, 1], ""))

    def test_a_name_read_late_is_looked_up_again(self):
        """A poll before the names' table is readable ("item 2") keeps no row and doesn't hold the name back:
        the next poll reads it again and the row is there (Codex's #891); a name once read stays cached."""
        names = {}
        self.data.item_name = lambda index: names.get(index, f"item {index}")
        with mock.patch.object(game, "RULES_IN_FORCE", game.RULE_WEAPON_TRAITS):
            self.assertEqual(rows(widesheet.item_rows(self.data))[1], {})
            names.update(Data.NAMES)
            out = rows(widesheet.item_rows(self.data))[1]
            self.assertEqual(out["Long Sword"][:2], ("Long sword", [1, 1, 1, 1]))
            self.assertEqual(len(out), 7)
            names.clear()  # (read once: kept, the table needn't be read again)
            self.assertEqual(len(rows(widesheet.item_rows(self.data))[1]), 7)

    def test_cahulaks_both_hands_for_a_half_giant(self):
        """A blade in each hand: the cahulaks take both hands, a half-giant's too (restrict's rule)."""
        data = Data([(game.CAHULAKS_TYPE, 1)], [game.RACE_HALF_GIANT, 1, 1, 8])
        with mock.patch.object(game, "RULES_IN_FORCE", game.RULE_HALF_GIANT | game.RULE_WEAPON_TRAITS):
            names, out = rows(widesheet.item_rows(data))
        (row,) = out.values()
        self.assertEqual(row[1], [2, 2, 2, 2])
        self.assertIn("One more attack a round, for the same damage", row[3])

    def test_the_rainbow_spells_bow_takes_both_hands(self):
        """A bow by its item type's two-handed bit, though it has no weapon kind: its box says 2 (Recompiled's #563)."""
        data = Data([(87, 1)], [1, 1, 1, 8])
        data.NAMES, data.TWO_HANDED = {1: "Rainbow"}, {87}
        with mock.patch.object(game, "RULES_IN_FORCE", game.RULE_WEAPON_TRAITS):
            out = rows(widesheet.item_rows(data))[1]
        self.assertEqual(out["Rainbow"][:2], ("", [2, 2, 2, 2]))
        self.assertIn("shimmering color", blurb_of(data, "Rainbow"))

    def test_pack_names(self):
        """The vulture's blurb hints at a meal while the cooked vulture switch is on."""
        self.assertEqual(widesheet._worn_key(bytes(20), "Shovel"), "shovel")
        self.assertEqual(widesheet._worn_key(bytes(20), "Vulture"), "vulture meal")
        with mock.patch.object(widesheet, "VULTURE_MEAL", False):
            self.assertEqual(widesheet._worn_key(bytes(20), "Vulture"), "vulture")
        self.assertIn("cook", widesheet.BLURBS["vulture meal"])

    def test_sequel_things(self):
        """The sequel's story things by name; a thing marked for the hands is gloves only by its name; a
        gem anywhere is a gem; every name's key has a blurb."""
        hand = bytes(9) + bytes((widesheet.HAND,)) + bytes(10)
        self.assertEqual(widesheet._worn_key(bytes(20), "Cup of life"), "cup of life")
        self.assertEqual(widesheet._worn_key(bytes(20), "Randar"), "ingredient")
        self.assertEqual(widesheet._worn_key(hand, "Branch"), "")
        self.assertEqual(widesheet._worn_key(hand, "Cosmic scepter"), "cosmic scepter")
        # Promere's set is chain armour by the game's types (chest 31, arms 2) and its legs' own name (Daaki, 2026-12-07)
        self.assertIn(("Promere", "chain"), widesheet.ARMOUR_WORDS)
        self.assertEqual(widesheet._worn_key(bytes(20), "Coins"), "coins")
        self.assertEqual(widesheet._worn_key(bytes(20), "Beetle Wing"), "creature part")
        self.assertIn("thing", widesheet.BLURBS)  # (item_rows' fallback: every named item says something)
        self.assertEqual(widesheet._worn_key(hand, "Gloves"), "gloves")
        self.assertEqual(widesheet._worn_key(hand, "Gem"), "gem")
        self.assertEqual(widesheet._worn_key(bytes(20), "Psionic powerstone"), "psionic")
        for key in list(widesheet.PACK_NAMES.values()) + list(widesheet.RAV_PACK_NAMES.values()):
            self.assertIn(key, widesheet.BLURBS)

    def test_own_blurbs(self):
        """An item of the mod's with a name of its own has its own text; every name is one of the mod's or of the game's."""
        from dsloader import messengers, names, ravager
        self.assertEqual(blurb_of(self.data, "Kreenfang"), widesheet.OWN_BLURBS["Kreenfang"])
        ours = {n.decode() for n in (*names.NAMES.values(), *ravager.RAV_NAMES, *messengers.NAMES.values())}
        ours |= {"Grey's Scale", "Messenger's Scroll", "Kalkin's Necklace"}  # (the game's names; Draj's, draj-villa.json)
        ours |= {"Last Word", "Judge's Collar"}  # (the ruins', curse-ruins.json)
        ours |= {"Wyrm Silk Robe", "Ular's Collar"}  # (Draj's side stories)
        ours |= {"Llod's Rod", "Swiftbite", "Hornblade", "Draketooth", "El's Drinker", "Dark Flame"}  # (the game's: Alagorn's)
        self.assertLessEqual(set(widesheet.OWN_BLURBS), ours)

    def test_rules_off(self):
        """Without the half-giants' rule every member needs both hands; without Weapon traits the gythka
        has none."""
        with mock.patch.object(game, "RULES_IN_FORCE", 0):
            names, out = rows(widesheet.item_rows(self.data))
        self.assertEqual(names, ["", "", "", ""])
        self.assertEqual(out["Kreenfang"][1:3], ([2, 2, 2, 2], ""))

    def test_two_things_of_one_name(self):
        """A spell's scroll and the story's are both "Scroll" (Recompiled's #579): whichever comes first, each has its
        words, the later one's sent after the powers by its type and name. None are sent where the names tell."""
        plain, spell = (widesheet.BLURBS[key].encode() for key in ("rolled scroll", "spell scroll"))
        size = struct.calcsize(widesheet.ITEM_ROW)
        for records, first, other, item_type in (([(60, 9), (96, 9), (96, 9)], plain, spell, 96), ([(96, 9), (60, 9)], spell, plain, 60)):
            with self.subTest(first=first):
                data = Data(records, [1] * 4)
                with mock.patch.dict(Data.NAMES, {9: "Scroll"}), mock.patch.dict(widesheet._kinds, clear=True):
                    raw = widesheet.item_rows(data)
                self.assertEqual(struct.unpack_from("<H", raw, 68)[0], 1)
                self.assertEqual(struct.unpack_from(widesheet.ITEM_ROW, raw, 70)[6].rstrip(b"\0"), first)
                after = raw[70 + size:]
                self.assertEqual(after[:6], b"PWR1\0\0")
                self.assertEqual(after[6:12], b"TXT1\1\0")
                self.assertEqual((struct.unpack_from("<HH", after, 12), after[16:].rstrip(b"\0")), ((item_type, 9), other))
                self.assertEqual(len(after), 16 + 128)
        with mock.patch.object(game, "RULES_IN_FORCE", 0):
            self.assertTrue(widesheet.item_rows(self.data).endswith(b"TXT1\0\0"))

    def test_traits_fit(self):
        """Every trait's text fits its field, in letters the game's font has."""
        for heading, sentence, info, _ in widesheet.TRAITS.values():
            for text, size in ((heading, 24), (sentence, 224), (info, 224)):
                self.assertLess(len(text), size, text)
                text.encode("ascii")
        self.assertLessEqual(set(widesheet.TRAITS), set(specialize.KINDS))
        self.assertIn("One more attack a round, for the same damage", widesheet.TRAITS["cahulaks"][1])
        for blurb in [*widesheet.BLURBS.values(), *widesheet.OWN_BLURBS.values()]:
            self.assertLess(len(blurb), 128, blurb)
            blurb.encode("ascii")
        self.assertLessEqual(set(specialize.KINDS), set(widesheet.BLURBS))  # (every weapon kind has one)


if __name__ == "__main__":
    unittest.main()


class PackAndWorn(unittest.TestCase):
    def test_keys(self):
        """The things that are neither weapon nor armour, by type (SL's scrolls and wands), slot and name."""
        for item_type, name, slot, key in ((96, "Wall of Fog", 0, "spell scroll"), (96, "Scroll", 0, "spell scroll"),
                                           (60, "Scroll", 0, "rolled scroll"), (99, "Ego Whip", 0, "psionic"),
                                           (70, "Metal Detection", 0, "wand"), (60, "Llod's Rod", 0, "rod"),
                                           (60, "Metal Rod", 0, "metal rod"), (60, "Messenger's Scroll", 0, "rolled scroll"),
                                           (96, "Messenger's Scroll", 0, "rolled scroll"), (96, "Unsent Letter", 0, "rolled scroll"),
                                           (60, "Torch", widesheet.HAND, "torch"),
                                           (60, "Eternal Light Coin", widesheet.NECK, "light coin"),
                                           (60, "Ioun Stone", widesheet.HEAD, "ioun stone"),
                                           (60, "Pants", widesheet.WAIST, "clothing"),
                                           (60, "Golden Torque", widesheet.NECK, "necklace"),
                                           (60, "Arrowbane", widesheet.HEAD, "circlet"),
                                           (96, "Tome/Understand", 0, "tome"),
                                           (96, "Manual/Quicknss", 0, "manual"),
                                           (60, "Feather", 0, "feather")):
            typ = bytearray(game.ITEM_TYPE_SIZE)
            typ[9] = slot
            self.assertEqual(widesheet._blurb_key(object(), item_type, name, bytes(typ), None), key, name)
            self.assertTrue(not key or key in widesheet.BLURBS)


class FullNames(unittest.TestCase):
    def test_fit(self):
        """Every full name fits its field and the game's font."""
        for short, full in widesheet.FULL_NAMES.items():
            self.assertLess(len(full), 40, full)
            full.encode("ascii")
            self.assertNotEqual(short, full)

    def test_new_areas_things(self):
        """Every quest thing of the new areas, and the mysk, says what it is (not item_rows' fallback)."""
        for path in sorted((areas.LAYOUTS / "sl").glob("*.json")):
            for key, spec in json.loads(path.read_text()).get("items", {}).items():
                if spec.get("quest") or key == "mysk":
                    name = spec["name"]
                    self.assertIn(widesheet._blurb_key(object(), 60, name, bytes(game.ITEM_TYPE_SIZE), None),
                                  widesheet.BLURBS, name)
                    # (an obelisk's gem is the game's own, 1347-1352, and keeps its picture)
                    self.assertTrue("icon" in spec or 1347 <= spec["base"] <= 1352, f"{path.name}: {name}")
