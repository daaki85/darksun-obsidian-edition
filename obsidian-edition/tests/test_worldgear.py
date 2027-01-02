import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import dataitems, game, icons, names, npcitems, restrict, weaponchoice, worldgear  # noqa: E402


def gift(name):
    return next(g for g in worldgear.GIFTS + worldgear.MAGIC if g.name == name)


class WorldGearTests(unittest.TestCase):
    def test_weapons(self):
        """Each weapon given is one of the Loader's own, with its picture, in no list or slot."""
        for spec, plus, name in ((worldgear.BONE_SHORT_SWORD, 0, "Bone Short Sword"),
                                 (worldgear.OBSIDIAN_SHORT_SWORD, 0, "Obsidian Short Sword"),
                                 (worldgear.BONE_AXE, 0, "Bone Axe"), (worldgear.OBSIDIAN_AXE, 0, "Obsidian Axe"),
                                 (worldgear.OBSIDIAN_MACE, 0, "Obsidian Mace"),
                                 (worldgear.METAL_SHORT_SWORD, 0, "Short Sword"),
                                 worldgear.CLUB_1 + ("Gutterknot",), worldgear.PICK_1 + ("Deepbiter",),
                                 worldgear.STAFF_SLING_1 + ("Windlash",),
                                 worldgear.SHORT_SWORD_2 + ("Greenbright",),
                                 (worldgear.METAL_DAGGER, 0, "Metal Dagger"), (worldgear.METAL_MACE, 0, "Metal Mace"),
                                 (worldgear.METAL_GREAT_AXE, 0, "Metal Great Axe"),
                                 (worldgear.METAL_PICK, 0, "Metal Pick"), (worldgear.METAL_POLEARM, 0, "Metal Polearm")):
            rec = worldgear.weapon(spec, plus)
            self.assertEqual(len(rec), game.ITEM_SIZE)
            self.assertEqual(icons.which(rec), name)
            self.assertEqual(struct.unpack_from("<H", rec, 0)[0], icons.PICTURES[name])
            self.assertEqual(struct.unpack_from("<H", rec, game.ITEM_NEXT)[0], game.NO_ITEM)
            self.assertEqual(rec[game.ITEM_SLOT], 0xFF)
            self.assertEqual(rec[game.ITEM_PLUS], plus)

    def test_merchants(self):
        """The Weapon Merchant stocks every new plain weapon (the great axes in every material, a
        warrior's starting one being bone) and metal cahulaks, Jark all but the
        obsidian axe and the metal ones, and obsidian cahulaks;
        the kinds of people carry theirs each; no one the party wouldn't fight has one (Krikor, Uskuye,
        Lt. Kwerin), and no one Thieves' Tools (a thief's Pick Pockets button instead: pickpocket.py)."""
        from dsloader import tools
        sold = [icons.which(r) for r in gift("Weapon Merchant").items]
        self.assertEqual(sold, ["Bone Short Sword", "Obsidian Short Sword", "Bone Axe", "Obsidian Axe", "Obsidian Mace",
                                "Short Sword", "Bone Great Axe", "Obsidian Great Axe", "Metal Great Axe", "Metal Pick", "Bone Dagger",
                                "Metal Cahulaks", "Great Sword", "Lotulis", "Javelin"])
        mul = gift("Wild Mul")  # (the game's bone cahulaks in place of both his clubs: Daaki's, 2026-12-22)
        self.assertEqual([struct.unpack_from("<H", r, game.ITEM_TYPE)[0] for r in mul.items], [game.CAHULAKS_TYPE])
        self.assertEqual((mul.instead, mul.drop), ((worldgear.CLUB_TYPE, 0), (worldgear.CLUB_TYPE,)))
        self.assertEqual(([icons.which(r) for r in gift("Scar's henchman").items[:1]], gift("Scar's henchman").objects),
                         (["Bone Great Axe"], (229,)))
        defilers = [(g.objects, [icons.which(r) or struct.unpack_from("<H", r, game.ITEM_TYPE)[0] for r in g.items])
                    for g in worldgear.GIFTS if g.name == "Defiler"]  # (a body to leave: a dagger each)
        self.assertEqual(defilers, [((258,), [17]), ((296,), ["Bone Dagger"])])
        self.assertEqual([icons.which(r) for r in gift("Jark").items],
                         ["Bone Short Sword", "Obsidian Short Sword", "Bone Axe", "Obsidian Mace", "Bone Great Axe",
                          "Obsidian Great Axe", "Bone Dagger", "Obsidian Cahulaks", "Double Spear", "Trikal"])
        self.assertFalse([g.name for g in worldgear.GIFTS + worldgear.MAGIC if any(tools.is_tools(r) for r in g.items)])
        self.assertFalse({"Krikor", "Uskuye", "Kwerin"} & {g.name for g in worldgear.GIFTS + worldgear.MAGIC})
        self.assertEqual([gift(n).objects for n in ("Tari", "Renegade", "Wild Mul")], [(60, 243), (289,), (290,)])

    def test_bare_people(self):
        """The bare people the party fights that Daaki picked (2026-12-22): the high warren's Tari guards and Zeefram.
        The Castle Guard whose polearm Zeefram has keeps his own object, with no gift, for saved games."""
        gifts = {g.objects: g for g in worldgear.GIFTS if g.objects in ((65,), (223,), (55,))}
        self.assertEqual([icons.which(r) for r in gifts[65,].items[:1]], ["Bone Axe"])
        self.assertEqual(struct.unpack_from("<H", gifts[65,].items[1], game.ITEM_TYPE)[0], worldgear.CLUB_TYPE)
        self.assertEqual(gifts[65,].items[2:], (worldgear.LEATHER_CHEST_ITEM,))
        self.assertEqual([icons.which(r) for r in gifts[223,].items], ["Metal Polearm"])
        more = {g.name: [icons.which(r) or struct.unpack_from("<H", r, game.ITEM_TYPE)[0] for r in g.items]
                for g in worldgear.GIFTS if g.name in ("Mirlon", "Trustee", "Dinos", "Demothi", "Seref", "Rogue Shaman")}
        self.assertEqual(more, {"Mirlon": ["Bone Short Sword", 6], "Trustee": [worldgear.CLUB_TYPE], "Dinos": ["Bone Dagger"],
                                "Demothi": ["Bone Short Sword", 6], "Seref": [6, 7], "Rogue Shaman": [6]})
        self.assertEqual((gifts[55,].items, gifts[55,].clone), ((), (121, 2560)))

    def test_drawn_armed(self):
        """People whose figures hold a weapon but who carried none (Daaki's pick, 2026-12-22) carry it; the two
        preservers a dagger, all their class may use."""
        kinds = {g.objects[0]: [struct.unpack_from("<H", r, game.ITEM_TYPE)[0] for r in g.items] for g in worldgear.GIFTS}
        for obj, kind in ((23, game.BONE_AXE_TYPE), (83, game.BONE_AXE_TYPE), (8, worldgear.CLUB_TYPE), (25, worldgear.CLUB_TYPE),
                          (17, 3), (72, 3), (19, game.BONE_DAGGER_TYPE), (78, game.BONE_DAGGER_TYPE)):
            self.assertEqual(kinds[obj], [kind], obj)

    def test_ravager_kinds(self):
        """Wake of the Ravager's weapon kinds: each its own type and name (DSCLOG's), sold (the Bowyer the
        thrown ones; no net), and the sequel's own type noted for each."""
        self.assertEqual([icons.which(r) for g in worldgear.GIFTS if g.name == "Bowyer" for r in g.items][:2],
                         ["Javelin", "Darts"])

    def test_lights_sold(self):
        """A torch and a hooded lantern at Melkor's, the Bowyer's and the Armor Merchant's (Daaki's 2026-12-09: more
        lights, for Combat and Tactics' moonlight and starlight)."""
        for name in ("Melkor", "Bowyer", "Armor Merchant"):
            self.assertEqual(gift(name).items[-2:], (worldgear.TORCH_ITEM, worldgear.LANTERN_ITEM), name)
        specs = (worldgear.TWOHAND_SWORD, worldgear.LOTULIS, worldgear.DOUBLE_SPEAR, worldgear.TRIKAL,
                 worldgear.JAVELIN, worldgear.DARTS)
        self.assertEqual([s[0] for s in specs], list(range(game.GAME_TYPES + 33, game.GAME_TYPES + 39)))
        metal = (game.METAL_TWOHAND_SWORD_TYPE, game.METAL_LOTULIS_TYPE, game.METAL_JAVELIN_TYPE,
                 game.OBSIDIAN_LOTULIS_TYPE, game.BONE_GREAT_SWORD_TYPE)
        self.assertEqual(metal, tuple(range(game.GAME_TYPES + 39, game.GAME_TYPES + 44)))
        self.assertEqual(sorted(game.RAVAGER_TYPES), [s[0] for s in specs] + list(metal))
        self.assertEqual(sorted(game.RAVAGER_TYPES.values()), [39, 59, 61, 100, 101, 140, 141, 142, 143, 144, 145])
        for spec in specs:
            self.assertIn(spec[1], worldgear.RAVAGER_NAMES)
            self.assertEqual(spec[2], icons.PICTURES[worldgear.RAVAGER_NAMES[spec[1]].decode()])
            typ = npcitems.TYPES[spec[0] - game.GAME_TYPES]
            self.assertTrue(typ[0] & 3, spec)  # (a weapon: melee or missile)
        for spec in specs[4:]:  # (thrown from the missile slot, never used up: no ammunition bit)
            typ = npcitems.TYPES[spec[0] - game.GAME_TYPES]
            self.assertEqual((typ[0], typ[9]), (0x12, 0x0C))
        for spec in specs[:4]:  # (two-handed)
            self.assertTrue(npcitems.TYPES[spec[0] - game.GAME_TYPES][0x0F] & 0x40)
        for spec in (worldgear.DOUBLE_SPEAR, worldgear.TRIKAL):  # (gladiators')
            self.assertEqual(npcitems.TYPES[spec[0] - game.GAME_TYPES][0x10] & 0x7FF, 0x40)

    def test_metal_kinds(self):
        """Each metal weapon is of its kind and of metal (an earth cleric's, not a fire cleric's)."""
        from dsloader import specialize
        for spec, kind in ((worldgear.METAL_DAGGER, "dagger"), (worldgear.METAL_MACE, "mace"),
                           (worldgear.METAL_GREAT_AXE, "great axe"), (worldgear.METAL_PICK, "pick"),
                           (worldgear.METAL_POLEARM, "polearm"), (worldgear.METAL_SHORT_SWORD, "short sword"),
                           (worldgear.METAL_TWOHAND_SWORD, "two-handed sword"), (worldgear.METAL_LOTULIS, "lotulis"),
                           (worldgear.METAL_JAVELIN, "javelin")):
            self.assertEqual(specialize.KINDS[specialize.KIND_OF_TYPE[spec[0]]], kind)
            self.assertEqual(npcitems.TYPES[spec[0] - game.GAME_TYPES][8], 4)

    def test_churrr(self):
        """The Club +1 is Churrr's own, as loot."""
        self.assertEqual(icons.which(gift("Churrr").items[0]), "Gutterknot")

    def test_priced_as_the_game(self):
        """Melee weapons 20,800 a plus, as the game's Obsidian Bloodwrath +1; the staff sling as
        its Sling +1."""
        for spec, plus in (worldgear.CLUB_1, worldgear.PICK_1, worldgear.SHORT_SWORD_2):
            self.assertEqual(spec[3], 20800 * plus)
        self.assertEqual(worldgear.STAFF_SLING_1[0][3], 2800)

    def test_bracers(self):
        """AC 5 and 4, as a plus of 10 - AC, worn on the arms; the Loader's icon and name (AC 6 the
        champions' defiler's, test_champions; no longer Mikquetzl's)."""
        acs = {}
        self.assertFalse([g for g in worldgear.MAGIC if g.name == "Mikquetzl"])
        for name in ("Wyrmias", "Balkazar", "Dagolar"):
            g = gift(name)
            rec = g.items[0]  # (Wyrmias has the Golden Girdle of Urnst too)
            model = icons.which(rec)
            self.assertEqual(model, f"Bracers of Defense AC {10 - rec[game.ITEM_PLUS]}")
            self.assertEqual(struct.unpack_from("<H", rec)[0], icons.picture(model, True))
            legacy = bytearray(rec)
            struct.pack_into("<H", legacy, 0, icons.PICTURES["Bracers of Defense"])
            self.assertEqual(icons.which(legacy), model)
            self.assertEqual(icons.picture(model, False), icons.PLAIN["Bracers of Defense"])
            self.assertEqual(struct.unpack_from("<H", rec, game.ITEM_TYPE)[0], game.BRACERS_TYPE)
            self.assertEqual(struct.unpack_from("<H", rec, game.ITEM_NAME)[0], worldgear.BRACERS_NAME)
            acs[name] = 10 - rec[game.ITEM_PLUS]
            self.assertEqual(struct.unpack_from("<H", rec, 6)[0], 3000 * rec[game.ITEM_PLUS])  # (the DMG's prices)
        self.assertEqual(acs, {"Wyrmias": 4, "Balkazar": 4, "Dagolar": 5})
        self.assertEqual(names.NAMES[worldgear.BRACERS_NAME], b"Bracers/Defns")

    def test_bracer_models_keep_distinct_profiles_and_their_glints(self):
        profiles = set()
        pictures = {name: draw for name, _, _, _, draw in icons.ICONS}
        for ac in (6, 5, 4, 2):
            model = icons.which(worldgear.bracers(ac))
            rows = pictures[model]([])
            self.assertEqual((len(rows), {len(row) for row in rows}), (14, {16}))
            run = icons.GREEN if ac >= 5 else icons.WATER  # (the sequel's Bracer +1's and +3's colours)
            self.assertTrue(any(p in run for row in rows for p in row))
            self.assertFalse(any(p in icons.FIRE for row in rows for p in row))
            profiles.add(tuple(tuple(p is not None for p in row) for row in rows))
        self.assertEqual(len(profiles), 4)
        self.assertEqual(icons.which(worldgear.bracers(7)), "Bracers of Defense")

    def test_head_items(self):
        """Arrowbane and the Sunking Crown: worn on the head, not armour, each with its spell (one
        past the game's number, its icon shown too), Kel's and Keldar's (worn)."""
        for item, type_, spell, name in ((worldgear.ARROWBANE_ITEM, game.CIRCLET_TYPE, 36, "Arrowbane"),
                                         (worldgear.CROWN_ITEM, game.CROWN_TYPE, 76, "Sunking Crown")):
            self.assertEqual(struct.unpack_from("<H", item, game.ITEM_TYPE)[0], type_)
            self.assertEqual(item[worldgear.ITEM_SPELL], spell + 1)
            self.assertEqual(struct.unpack_from("<H", item, worldgear.ITEM_SPELL_SHOWN)[0], spell + 1)
            self.assertEqual(icons.which(item), name)
            typ = npcitems.TYPES[type_ - game.GAME_TYPES]
            self.assertEqual(typ[9], 6)  # (the head)
            self.assertFalse(restrict.is_armour(typ))
            self.assertEqual(names.NAMES[struct.unpack_from("<H", item, game.ITEM_NAME)[0]], name.encode())
        self.assertEqual([g.items for g in worldgear.MAGIC if g.name == "Kel"], [(worldgear.ARROWBANE_ITEM, worldgear.VEILED_ROBE, worldgear.MR_AMULET_ITEM)])
        self.assertEqual(gift("Keldar").objects, (28,))

    def test_girdles_and_amulet(self):
        """The girdles (worn at the waist) and the Amulet of Magic Resistance (worn at the neck):
        their types, names of 15 letters at most, icons, and places (the Troop Leader, Wyrmias,
        Kel)."""
        waist, neck = game.EQUIP_SLOTS.index("waist"), game.EQUIP_SLOTS.index("neck")
        for item, type_, slot, name in ((worldgear.BACK_GIRDLE_ITEM, game.BACK_GIRDLE_TYPE, waist, "Girdle of Back Defense"),
                                        (worldgear.URNST_GIRDLE_ITEM, game.URNST_GIRDLE_TYPE, waist, "Golden Girdle of Urnst"),
                                        (worldgear.MR_AMULET_ITEM, game.MR_AMULET_TYPE, neck, "Amulet of Magic Resistance")):
            self.assertEqual(struct.unpack_from("<H", item, game.ITEM_TYPE)[0], type_)
            typ = npcitems.TYPES[type_ - game.GAME_TYPES]
            self.assertEqual(typ[9], {waist: 2, neck: 7}[slot])  # (the game's Belt's and Necklace's)
            self.assertFalse(restrict.is_armour(typ))
            self.assertEqual(icons.which(item), name)
            self.assertEqual(item[game.ITEM_PLUS], 0)
        self.assertEqual(icons.which(worldgear.weapon(*worldgear.BOW_1)), "Dunesong")
        for entry in (worldgear.BACK_GIRDLE, worldgear.URNST_GIRDLE, worldgear.MR_AMULET):
            self.assertLessEqual(len(names.NAMES[entry]), 15)
        self.assertIn(worldgear.BACK_GIRDLE_ITEM, gift("Troop Leader").items)
        self.assertIn(worldgear.URNST_GIRDLE_ITEM, gift("Wyrmias").items)
        self.assertIn(worldgear.MR_AMULET_ITEM, gift("Kel").items)

    def test_wardens_plate(self):
        """The Warden's Plate: plate +1 of AC 3, 2, 2 (metal armour to the class rules) and the
        game's metal helm +1; the chest Resist Fire, the helm Cloak of Bravery, the arms and legs
        none. No one has it here: it is the sequel's (ravgear), its records for older saves' pieces."""
        chest, arms, legs, helm = worldgear.WARDENS_PLATE
        for item, type_, slot, ac, spell, name in (
                (chest, game.PLATE_CHEST_TYPE, 1, 3, 87, "Warden's Chest"),
                (arms, game.PLATE_ARMS_TYPE, 3, 2, 0, "Warden's Arms"),
                (legs, game.PLATE_LEGS_TYPE, 0x0A, 2, 0, "Warden's Legs"),
                (helm, 89, None, None, 109, "Warden's Helm")):
            self.assertEqual(struct.unpack_from("<H", item, game.ITEM_TYPE)[0], type_)
            self.assertEqual(item[game.ITEM_PLUS], 1)
            self.assertEqual(item[worldgear.ITEM_SPELL], spell + 1 if spell else 0)
            self.assertEqual(struct.unpack_from("<H", item, worldgear.ITEM_SPELL_SHOWN)[0], spell + 1 if spell else 0)
            self.assertEqual(icons.which(item), name)
            self.assertEqual(names.NAMES[struct.unpack_from("<H", item, game.ITEM_NAME)[0]], name.encode())
            if slot is not None:
                typ = npcitems.TYPES[type_ - game.GAME_TYPES]
                self.assertEqual((typ[9], typ[0x12], typ[8]), (slot, ac, 4))  # (metal)
                self.assertTrue(restrict.is_armour(typ))
        self.assertFalse([g.name for g in worldgear.MAGIC + worldgear.GIFTS if set(g.items) & set(worldgear.WARDENS_PLATE)])

    def test_elvenkind(self):
        """The Cloak and Boots of Elvenkind: their own types (the Cloak's, the Boots'), names and
        icons, no plus; the cloak with the Elven Leader's Gythka +1, the boots in the caravan's
        buried chest."""
        for item, type_, slot, name in ((worldgear.ELVEN_CLOAK, game.ELVEN_CLOAK_TYPE, 8, "Cloak of Elvenkind"),
                                        (worldgear.ELVEN_BOOTS, game.ELVEN_BOOTS_TYPE, 4, "Boots of Elvenkind")):
            self.assertEqual(struct.unpack_from("<H", item, game.ITEM_TYPE)[0], type_)
            self.assertEqual((item[game.ITEM_PLUS], item[worldgear.ITEM_SPELL]), (0, 0))
            self.assertEqual(npcitems.TYPES[type_ - game.GAME_TYPES][9], slot)
            self.assertEqual(npcitems.TYPES[type_ - game.GAME_TYPES][0x10:0x12], b"\x00\x06")  # (thieves, rangers)
            self.assertEqual(icons.which(item), name)
        self.assertEqual(names.NAMES[worldgear.CLOAK_OF_ELVENKIND], b"Cloak/Elvenkind")
        self.assertEqual(gift("Buried chest").objects, (worldgear.CARAVAN_CHEST,))

    def test_searing_blade(self):
        """The Searing Blade (the Flame Blade, an obsidian long sword +1, up to 2.18.0): an obsidian
        short sword +2, Focus Heat on what it hits (one past the game's number, its icon shown
        too), priced as Shadowseeker (a plus and a spell) and 20,800 a plus more, on the Hot
        Springs' Templar with the Drake Shield."""
        item = worldgear.SEARING_BLADE
        self.assertEqual(struct.unpack_from("<H", item, game.ITEM_TYPE)[0], game.OBSIDIAN_SHORT_SWORD_TYPE)
        self.assertEqual((item[game.ITEM_PLUS], item[worldgear.ITEM_SPELL]), (2, 117))
        self.assertEqual(struct.unpack_from("<H", item, worldgear.ITEM_SPELL_SHOWN)[0], 117)
        self.assertEqual(struct.unpack_from("<H", item, 6)[0], 42800)  # (Greenbright, +2 without a spell: 41,600)
        self.assertEqual(icons.which(item), "Searing Blade")
        self.assertEqual(names.NAMES[worldgear.SEARING_BLADE_NAME], b"Searing Blade")
        templar = next(g for g in worldgear.MAGIC if item in g.items)
        self.assertEqual((templar.region, templar.name, templar.objects), (0x23, "Templar", (34,)))

    def test_mend_items(self):
        """A saved game's Flame Blade (an obsidian long sword +1 of the name's entry) made the
        Searing Blade wherever it is, once, and its Grey's Scale with no plus made +2, and
        its Chitinward +1 made plain, and its items at their prices now, Koeatl's Cloak at the game's own; any other obsidian long sword, and a piece as it is now, left alone."""
        from dsloader import greyscale
        from unittest import mock
        from dsloader import ring
        old = bytearray(worldgear.SEARING_BLADE)
        struct.pack_into("<H", old, game.ITEM_TYPE, worldgear.OBSIDIAN_LONG_SWORD)
        old[game.ITEM_PLUS] = 1
        struct.pack_into("<H", old, 6, 22000)
        self.assertEqual(icons.which(bytes(old)), "Searing Blade")  # (its own picture all along)
        plain = worldgear.weapon((worldgear.OBSIDIAN_LONG_SWORD, 0x15, 0x10000 - 1013, 150), 1)
        grey = bytearray(21)
        struct.pack_into("<H", grey, game.ITEM_TYPE, greyscale.ARMS_TYPE)
        records = [bytearray(old), bytearray(plain), bytearray(worldgear.SEARING_BLADE), grey,
                   bytearray(greyscale.plus2(bytes(grey))), *map(bytearray, worldgear.CHITINWARD)]
        records[5][game.ITEM_PLUS] = records[6][game.ITEM_PLUS] = 1
        struct.pack_into("<H", records[5], 6, 10000)
        whole = len(records)
        records += [bytearray.fromhex("adf500000000a00f00006d000000000005ff0f2701"),      # (chest 1205's helm, and its coins)
                    bytearray.fromhex("94fa01000000050000003c000000000006ff0f2700"),
                    bytearray.fromhex("1ffa00000000e80300003c000000000006ff0f2700"),      # (the Announcer's gem)
                    bytearray.fromhex("94fa010000000500000005000000000006ff0f2700")]      # (not coins)

        bone = worldgear.weapon(weaponchoice.PLAIN[worldgear.KIND("cahulaks")])
        pairs = len(records)
        for value, plus in ((1, 0), (10, 0), (12, 0), (11600, 1)):  # (the last two as they should be)
            records.append(bytearray(bone))
            struct.pack_into("<H", records[-1], 6, value)
            records[-1][game.ITEM_PLUS] = plus

        guava = bytearray.fromhex("c9867400c10064000f273c00000001780510770000")  # (Pehtucl's)
        records.append(guava)

        class Guest:
            def write(self, at, data):
                records[at // game.ITEM_SIZE][at % game.ITEM_SIZE:at % game.ITEM_SIZE + len(data)] = data

        class Items:
            items = 0

            def __init__(self, gd):
                pass

            def chain(self, thing):
                if thing == 0:
                    yield from ((i, bytes(r)) for i, r in enumerate(records))

        class Game:
            guest = Guest()
        with mock.patch.object(ring, "Items", Items):
            self.assertEqual(worldgear.mend_items(Game()), 10)
            self.assertEqual(records.pop()[worldgear.ITEM_SPELL_SHOWN], 120)
            self.assertEqual(bytes(records[0]), worldgear.SEARING_BLADE)
            self.assertEqual(bytes(records[1]), plain)
            self.assertEqual(records[3][game.ITEM_PLUS], greyscale.PLUS)
            self.assertEqual(records[3], records[4])
            self.assertEqual(tuple(map(bytes, records[5:whole])), worldgear.CHITINWARD)
            self.assertEqual([struct.unpack_from("<H", r, game.ITEM_NAME)[0] for r in records[whole:pairs]],
                             [worldgear.HELM_NAME, worldgear.COINS_NAME, worldgear.GEM_NAME, worldgear.NO_NAME])
            self.assertEqual([struct.unpack_from("<H", r, 6)[0] for r in records[pairs:]], [12, 12, 12, 11600])
            self.assertEqual(worldgear.mend_items(Game()), 0)

    def test_wrong_icon(self):
        """A fruit whose box shows another spell than it casts (Pehtucl's guava, 4 off: Dust Cloud for Poison) is told;
        a whole one, a thing with no power and a ring that shows no icon aren't."""
        guava = bytearray.fromhex("c9867400c10064000f273c00000001780510770000")
        self.assertTrue(worldgear.wrong_icon(bytes(guava)))
        for at, value in ((2, 120), (2, 0), (0x0F, 0), (game.ITEM_TYPE, 76)):
            other = bytearray(guava)
            other[at] = value
            self.assertFalse(worldgear.wrong_icon(bytes(other)), (at, value))

    def test_kin(self):
        """Every clone of a person is made its kind's object on the map, so the game's scripts, which
        name people by object, find it with the rest (Daaki's report, 2026-12-07: Scar's bout had two
        henchmen, the third, a clone, left in the pens); chests, racks and the skeleton are left be.
        Scar's henchmen are no clone in the pens' entity table any more, their old object kept."""
        self.assertEqual(worldgear.KIN[2611], worldgear.HENCHMAN)
        self.assertEqual(worldgear.KIN[2610], worldgear.ARENA_GLADIATOR)
        self.assertEqual(worldgear.KIN[2560], 55)  # (the Castle Guard who had the metal polearm, for saved games)
        for obj in (worldgear.PENS_RACK_OBJECT, 2585, 2629):  # (the rack, the skeleton, the chest)
            self.assertNotIn(obj, worldgear.KIN)
        for gift in worldgear.GIFTS + worldgear.MAGIC:
            if gift.clone and gift.objects[0] not in worldgear.NOT_PEOPLE:
                self.assertEqual(worldgear.KIN[gift.clone[1]], gift.objects[0], gift.name)
        self.assertNotIn(worldgear.PENS, [g.region for g in worldgear.GIFTS if g.name == "Scar's henchman"])
        etab = bytearray(dataitems.ENTITY.size * (worldgear.HENCHMAN_SWORD + 1))
        dataitems.ENTITY.pack_into(etab, dataitems.ENTITY.size * worldgear.HENCHMAN_SWORD, 1539, 1132, 0, 14,
                                   -worldgear.HENCHMAN)
        etab = bytes(etab)
        self.assertEqual(worldgear.region_chunks(worldgear.PENS, {("ETAB", worldgear.PENS): etab},
                                                 [g for g in worldgear.GIFTS if g.name == "Scar's henchman"]), {})
        self.assertNotIn(worldgear.PENS, worldgear.regions([g for g in worldgear.GIFTS if g.name == "Scar's henchman"]))

    def test_mend_kin(self):
        """The map's things of a clone's object and their creatures made their kind's: the thing's
        number (positive) and the creature's (+6, negated: what the scripts' moves look for; the
        first fix changed only the thing's, and Scar's bout still had two henchmen). Others left be,
        and a second pass finds none."""
        ds, creatures = 0x1000, 0x40000
        memory = bytearray(0x60000)
        struct.pack_into("<HH", memory, ds * 16 + game.CREATURES_PTR, 0, creatures // 16)
        things = {3: (229, 0), 7: (2611, 1), 9: (181, 2), 11: (181, 3), 300: (2560, 4), 301: (229, 5)}
        for thing, (obj, index) in things.items():
            struct.pack_into("<h", memory, ds * 16 + game.THING_OBJECT + thing * 32, obj)
            struct.pack_into("<h", memory, creatures + index * game.CREATURE_SIZE + 6, -obj)
        struct.pack_into("<h", memory, creatures + 2 * game.CREATURE_SIZE + 6, -2610)  # (its thing mended alone)
        struct.pack_into("<h", memory, creatures + 5 * game.CREATURE_SIZE + 6, -2611)  # (the first fix's leftover)

        class Guest:
            def read(self, at, size):
                return bytes(memory[at:at + size])

            def write(self, at, data):
                memory[at:at + len(data)] = data

        class Game:
            guest = Guest()

            def __init__(self):
                self.ds = ds

            def combatants(self):
                return {thing: index for thing, (_, index) in things.items()}
        self.assertEqual(worldgear.mend_kin(Game()), [7, 9, 300, 301])
        got = [(struct.unpack_from("<h", memory, ds * 16 + game.THING_OBJECT + t * 32)[0],
                -struct.unpack_from("<h", memory, creatures + i * game.CREATURE_SIZE + 6)[0])
               for t, (_, i) in sorted(things.items())]
        self.assertEqual(got, [(229, 229), (229, 229), (181, 181), (181, 181), (55, 55), (229, 229)])
        self.assertEqual(worldgear.mend_kin(Game()), [])

    def test_axes(self):
        """The magic axes: a bone axe +1 (Drakejaw) on one of the Magera guarding the wagon's
        prisoners (an object of his own), an obsidian axe +2 (Glasshewer) on the elven slavers'
        Templar, a metal great axe +2 (Headsman) in the arena Announcer's stash; each named and
        priced 20,800 a plus."""
        cases = ((worldgear.BONE_AXE_1, game.BONE_AXE_TYPE, 1, "Drakejaw", "Magera", (71,), 0x08),
                 (worldgear.OBSIDIAN_AXE_2, game.OBSIDIAN_AXE_TYPE, 2, "Glasshewer", "Templar", (131,), 0x14),
                 (worldgear.GREAT_AXE_2, game.METAL_GREAT_AXE_TYPE, 2, "Headsman", "Announcer", (91,), None))
        for spec, type_, plus, name, holder, objects, region in cases:
            item = worldgear.weapon(*spec)
            self.assertEqual((struct.unpack_from("<H", item, game.ITEM_TYPE)[0], item[game.ITEM_PLUS]), (type_, plus))
            self.assertEqual(struct.unpack_from("<H", item, 6)[0], plus * worldgear.PLUS_VALUE)
            self.assertEqual(icons.which(item), name)
            self.assertEqual(names.NAMES[struct.unpack_from("<H", item, game.ITEM_NAME)[0]], name.encode())
            g = next(g for g in worldgear.MAGIC if item in g.items)
            self.assertEqual((g.name, g.objects, g.region), (holder, objects, region))
        rack = next(g for g in worldgear.MAGIC if g.name == "Weapon Rack")
        self.assertEqual((rack.clone, rack.instead, rack.items),
                         ((131, worldgear.PENS_RACK_OBJECT), None, (worldgear.weapon(worldgear.METAL_JAVELIN),)))
        self.assertEqual(gift("Magera").clone, (122, 2562))
        # (the plain axes still the plain ones)
        self.assertEqual(icons.which(worldgear.weapon(worldgear.BONE_AXE)), "Bone Axe")
        self.assertEqual(icons.which(worldgear.weapon(worldgear.OBSIDIAN_AXE)), "Obsidian Axe")

    def test_weapons_for_the_few(self):
        """Galefang (an air cleric's dagger +2, DSCLOG's own type), Mindshard and Stillwater (a
        psionicist's short swords +1, obsidian and bone) and Linebreaker (a polearm +2): named,
        priced, with their holders (Stillwater in Chaya's chest); Galefang's type an air cleric's, the short
        swords' a lone psionicist's."""
        import test_restrict
        cases = ((worldgear.AIR_DAGGER_2, game.AIR_DAGGER_TYPE, 2, "Galefang", "Rogue Shaman", (77,), 0x0F),
                 (worldgear.OBSIDIAN_SHORT_SWORD_1, game.OBSIDIAN_SHORT_SWORD_TYPE, 1, "Mindshard", "Maris", (228,), 0x22),
                 (worldgear.BONE_SHORT_SWORD_1, game.BONE_SHORT_SWORD_TYPE, 1, "Stillwater", "Chaya's chest", (2249,), None),
                 (worldgear.POLEARM_2, game.METAL_POLEARM_TYPE, 2, "Linebreaker", "Troop Leader", (18,), 0x21))
        for spec, type_, plus, name, holder, objects, region in cases:
            item = worldgear.weapon(*spec)
            self.assertEqual((struct.unpack_from("<H", item, game.ITEM_TYPE)[0], item[game.ITEM_PLUS]), (type_, plus))
            self.assertEqual(struct.unpack_from("<H", item, 6)[0], plus * worldgear.PLUS_VALUE)
            self.assertEqual(icons.which(item), name)
            self.assertEqual(names.NAMES[struct.unpack_from("<H", item, game.ITEM_NAME)[0]], name.encode())
            g = next(g for g in worldgear.MAGIC if item in g.items)
            self.assertEqual((g.name, g.objects, g.region), (holder, objects, region))
        record = lambda t: npcitems.TYPES[t - game.GAME_TYPES]
        air = test_restrict.sheet(1, race=game.HUMAN)
        self.assertTrue(restrict.usable(air, game.AIR_DAGGER_TYPE, record(game.AIR_DAGGER_TYPE)))
        # (every dagger an air cleric's: DSCLOG gives the game's its bit too: test_dsclog)
        for t in (game.METAL_DAGGER_TYPE, game.BONE_DAGGER_TYPE):
            self.assertTrue(restrict.usable(air, t, record(t)))
        fire = test_restrict.sheet(3, race=game.HUMAN)
        self.assertFalse(restrict.usable(fire, game.AIR_DAGGER_TYPE, record(game.AIR_DAGGER_TYPE)))
        psionicist = test_restrict.sheet(12, race=game.HUMAN)
        for t in (game.OBSIDIAN_SHORT_SWORD_TYPE, game.BONE_SHORT_SWORD_TYPE):
            self.assertTrue(restrict.usable(psionicist, t, record(t)))
        # (the plain short swords and polearm still the plain ones)
        self.assertEqual(icons.which(worldgear.weapon(worldgear.BONE_SHORT_SWORD)), "Bone Short Sword")
        self.assertEqual(icons.which(worldgear.weapon(worldgear.OBSIDIAN_SHORT_SWORD)), "Obsidian Short Sword")
        self.assertEqual(icons.which(worldgear.weapon(worldgear.METAL_POLEARM)), "Metal Polearm")

    def test_chitinward_spread(self):
        """The Chitinward's arms on the Wyrm School's thri-kreen Guardian (with Ironbulwark) and its legs on
        Skycutter's Gemfields thri-kreen; the chest the champions' Tohr-kreen's alone (the user's, 2026-12-08)."""
        chest, arms, legs = worldgear.CHITINWARD
        # (no plus, and AC 1 each as leather's: the user's, 2026-12-22)
        self.assertEqual([p[game.ITEM_PLUS] for p in worldgear.CHITINWARD], [0, 0, 0])
        self.assertEqual([npcitems.TYPES[t - game.GAME_TYPES][0x12] for t in game.KREEN_TYPES], [1, 1, 1])
        holders = lambda item: [(g.name, g.objects, g.region, g.clone) for g in worldgear.GIFTS + worldgear.MAGIC
                                if item in g.items]
        self.assertEqual(holders(arms), [("Guardian", (worldgear.GUARDIAN,), worldgear.BALKAZARS, None)])
        self.assertEqual(holders(legs), [("Thrikreen", (worldgear.THRIKREEN,), worldgear.GEMFIELDS,
                                          (worldgear.GEMFIELDS_KREEN, 2598))])
        self.assertEqual(holders(chest), [])

    def test_magic_shields(self):
        """Gutterward (the game's wooden Shield +1) on a skeleton of the warrens, its own object;
        Ironbulwark (DSCLOG's metal shield +3) on the Guardian of Balkazar's fortress: named, priced,
        their icons; the metal shield a shield (not armour) for those who may hold the wooden one."""
        import test_restrict
        cases = ((worldgear.WOODEN_SHIELD_1, 16, 1, 25000, "Gutterward", "Skeleton", (2266,), 0x28, (85, 2585)),
                 (worldgear.METAL_SHIELD_3, game.METAL_SHIELD_TYPE, 3, 65000, "Ironbulwark", "Guardian", (216,), 0x0D, None))
        for item, type_, plus, value, name, holder, objects, region, clone in cases:
            self.assertEqual((struct.unpack_from("<H", item, game.ITEM_TYPE)[0], item[game.ITEM_PLUS]), (type_, plus))
            self.assertEqual(struct.unpack_from("<H", item, 6)[0], value)
            self.assertEqual(icons.which(item), name)
            self.assertEqual(names.NAMES[struct.unpack_from("<H", item, game.ITEM_NAME)[0]], name.encode())
            g = next(g for g in worldgear.MAGIC if item in g.items)
            self.assertEqual((g.name, g.objects, g.region, g.clone), (holder, objects, region, clone))
        metal = npcitems.TYPES[game.METAL_SHIELD_TYPE - game.GAME_TYPES]
        self.assertTrue(restrict.is_shield(metal))
        self.assertFalse(restrict.is_armour(metal))
        self.assertEqual(restrict.material(metal), 4)
        self.assertEqual(metal[0x10:0x12], test_restrict.record(16)[0x10:0x12])  # (the wooden one's classes)
        self.assertEqual(worldgear.BASE_TYPES[game.METAL_SHIELD_TYPE], 4)
        # (a plain wooden shield still the game's own)
        plain = bytearray(worldgear.WOODEN_SHIELD_1)
        plain[game.ITEM_PLUS] = 0
        self.assertIsNone(icons.which(bytes(plain)))

    def test_elven_gythka_2(self):
        """The Elven Leader's Gythka +1 a Gythka +2, in his pack and his script's object (an item),
        priced as two pluses; once."""
        from dsloader import dataitems as d
        gythka = bytearray(ITEM)
        struct.pack_into("<H", gythka, game.ITEM_TYPE, game.GYTHKA_TYPE)
        gythka[game.ITEM_PLUS] = 1
        gythka = bytes(gythka)
        chunks = {("RDFF", worldgear.ELVEN_LEADER): rdff(GUARD, [ITEM, gythka]),
                  ("RDFF", worldgear.ELVEN_GYTHKA): rdff(gythka)}
        out = worldgear.gythka_chunks(chunks, {})
        pack = d.items_of(out[("RDFF", worldgear.ELVEN_LEADER)])
        self.assertEqual([(r[game.ITEM_PLUS], struct.unpack_from("<H", r, 6)[0]) for r in pack],
                         [(0, 45), (2, 2 * worldgear.PLUS_VALUE)])
        recs, _ = d.records(out[("RDFF", worldgear.ELVEN_GYTHKA)])
        self.assertEqual(recs[0].data[game.ITEM_PLUS], 2)
        self.assertEqual(worldgear.gythka_chunks({k: out[k] for k in chunks}, {}), {})  # (not twice)
        self.assertNotEqual(icons.which(pack[1]), "Kreenfang")  # (Kreenfang is the gythka +1)

    def test_bracers_not_armour(self):
        """The bracers' type (as DSCLOG has it) isn't armour to the class rules; arm armour is."""
        bracers = npcitems.TYPES[game.BRACERS_TYPE - game.GAME_TYPES]
        self.assertFalse(restrict.is_armour(bracers))
        self.assertTrue(restrict.is_bracers(bracers))
        arm = bytes.fromhex("000000002400fa00" "0503000000000080" "6f170100")  # the leather Arm Armor's (7)
        self.assertTrue(restrict.is_armour(arm))
        self.assertFalse(restrict.is_bracers(arm))


def rdff(head: bytes, items=()) -> bytes:
    """An object's record (as the game's): HEAD (a person, 58 bytes, naming itself object 55;
    or an item, a chest) and ITEMS, each with its type and name, then the end."""
    from dsloader import dataitems as d
    recs = [d.Record(1, 0, 2 if len(head) != game.ITEM_SIZE else 1, 7, 71, head)]
    for i, item in enumerate(items):
        at = len(recs)
        recs.append(d.Record(2 if i == 0 else 4, 0 if i == 0 else at - 3, 1, 16 + i, 79 if i == 0 else 1, item))
        recs.append(d.Record(3, at, 5, struct.unpack_from("<H", item, 0x0A)[0], 4, b""))
        recs.append(d.Record(3, at, 3, struct.unpack_from("<H", item, 0x12)[0], 2, b""))
    return d.chunk(recs, b"\xff" + bytes(9))


GUARD = bytes(6) + struct.pack("<h", -55) + bytes(50)
ITEM = bytes.fromhex("0cfc000000002d000000510000000000" "04ff1c0000")  # (the bone long sword)


class DataTests(unittest.TestCase):
    """The items written into the objects' data (dataitems.py) and the clones' entities."""

    def setUp(self):
        self.chunks = {("RDFF", 55): rdff(GUARD, [ITEM]), ("OJFF", 55): b"guard's look",
                       ("RDFF", 1065): rdff(ITEM, [ITEM]), ("RDFF", 26): rdff(GUARD),
                       ("RDFF", 1564): rdff(ITEM, [ITEM, ITEM])}

    def test_read_and_written_back(self):
        from dsloader import dataitems as d
        for data in self.chunks.values():
            if data[:1] == b"\x01":
                self.assertEqual(d.chunk(*d.records(data)), data)

    def test_after_their_own(self):
        """Into a chest with an item of its own, and to a person with none: after theirs, each
        with its type and name, in no slot and no list."""
        from dsloader import dataitems as d
        gifts = [worldgear.Gift("Wagon Train chest", (worldgear.WARDENS_PLATE[2],), (1065,)),
                 worldgear.Gift("Dagolar", (worldgear.bracers(2), worldgear.WARDENS_PLATE[3]), (26,))]
        out = worldgear.object_chunks(self.chunks, gifts)
        chest = d.items_of(out[("RDFF", 1065)])
        self.assertEqual(len(chest), 2)
        self.assertEqual(icons.which(chest[1]), "Warden's Legs")
        self.assertEqual([icons.which(r) for r in d.items_of(out[("RDFF", 26)])], ["Bracers of Defense AC 2", "Warden's Helm"])
        recs, _ = d.records(out[("RDFF", 26)])
        self.assertEqual([(r.level, r.of, r.kind) for r in recs[1:]],
                         [(2, 0, 1), (3, 1, 5), (3, 1, 3), (4, 1, 1), (3, 4, 5), (3, 4, 3)])
        self.assertEqual((recs[2].number, recs[3].number), (game.BRACERS_TYPE, worldgear.BRACERS_NAME))
        for rec in chest[1:]:
            self.assertEqual((rec[game.ITEM_SLOT], rec[4:6], rec[8:10]), (0xFF, b"\0\0", b"\0\0"))

    def test_one_of_a_kind(self):
        """One Castle Guard's polearm: a new object for him (the kind's look, his record naming
        itself), the kind's own unchanged; his region's entity pointed to it."""
        from dsloader import dataitems as d
        guard = worldgear.Gift("Castle Guard", (worldgear.weapon(worldgear.METAL_POLEARM),), (55,), 0x1C, clone=(1, 2560))
        out = worldgear.object_chunks(self.chunks, [guard])
        self.assertNotIn(("RDFF", 55), out)
        self.assertEqual(out[("OJFF", 2560)], b"guard's look")
        self.assertEqual(struct.unpack_from("<h", out[("RDFF", 2560)], 10 + 6)[0], -2560)
        self.assertEqual([icons.which(r) for r in d.items_of(out[("RDFF", 2560)])], [None, "Metal Polearm"])
        entity = struct.Struct("<HHBBh")
        etab = entity.pack(1, 2, 0, 14, -9) + entity.pack(3, 4, 0, 14, -55) + entity.pack(5, 6, 0, 14, -55)
        new = worldgear.region_chunks(0x1C, {("ETAB", 0x1C): etab}, [guard])[("ETAB", 0x1C)]
        self.assertEqual([entity.unpack_from(new, i * 8)[4] for i in range(3)], [-9, -2560, -55])
        self.assertEqual(worldgear.region_chunks(0x1C, {("ETAB", 0x1C): new}, [guard]), {})  # (not twice)

    def test_a_clone_number_taken_is_left_alone(self):
        """A changed SEGOBJEX with the clone's number (2560) taken already, its OJFF, its RDFF or both: that
        object kept as it is, no clone made over it, and no half of one written (Codex's #859)."""
        guard = worldgear.Gift("Castle Guard", (worldgear.weapon(worldgear.METAL_POLEARM),), (55,), 0x1C, clone=(1, 2560))
        for taken in (("OJFF",), ("RDFF",), ("OJFF", "RDFF")):
            with self.subTest(taken=taken):
                chunks = dict(self.chunks)
                for kind in taken:
                    chunks[(kind, 2560)] = b"someone else's " + kind.encode()
                with self.assertLogs("dsloader.worldgear", "WARNING"):
                    out = worldgear.object_chunks(chunks, [guard])
                self.assertNotIn(("OJFF", 2560), out)
                self.assertNotIn(("RDFF", 2560), out)

    def test_switches(self):
        """The plain weapons, the magic ones (and the cloak's object), the bone scale set: each by
        its switch. What Kurzak sells is made whatever is on."""
        from dsloader import bonescale, dataitems as d, kurzakweapons
        kurzaks = set(kurzakweapons.object_chunks(self.chunks, {}))
        self.assertIn(("RDFF", icons.STONE_PICK), kurzaks)
        none = worldgear.data_chunks(self.chunks, {"world_gear": False, "world_magic": False, "pens_gear": False})
        self.assertEqual(set(none), kurzaks)
        pens = worldgear.data_chunks(self.chunks, {"world_gear": False, "world_magic": False})
        self.assertEqual(set(pens) - kurzaks, {("RDFF", 1564)})
        self.assertEqual([icons.which(r) for r in d.items_of(pens[("RDFF", 1564)])[2:]], [None, None, "Bone Helm"])
        self.assertEqual([r[:2] for r in d.items_of(pens[("RDFF", 1564)])[2:4]], [bonescale.ARM[:2], bonescale.LEG[:2]])
        magic = worldgear.data_chunks(self.chunks, {"world_gear": False, "pens_gear": False})
        self.assertIn(("RDFF", worldgear.ELVEN_CLOAK_OBJECT), magic)
        self.assertEqual(d.items_of(magic[("RDFF", worldgear.ELVEN_CLOAK_OBJECT)]), [])
        recs, _ = d.records(magic[("RDFF", worldgear.ELVEN_CLOAK_OBJECT)])
        self.assertEqual(icons.which(recs[0].data), "Cloak of Elvenkind")

    def test_every_object_named(self):
        """Every gift names objects; the clones' new numbers are free (past the icons' 2419-2551,
        none of the later icons' and none twice)."""
        pictures = {n for icon in icons.ICONS for n in icon[2:4]}
        clones = [g.clone[1] for g in worldgear.GIFTS + worldgear.MAGIC if g.clone]
        for g in worldgear.GIFTS + worldgear.MAGIC:
            self.assertTrue(g.objects, g.name)
        for n in clones:
            self.assertGreater(n, 2551)
            self.assertNotIn(n, pictures)
        self.assertEqual(len(set(clones)), len(clones))
        self.assertEqual(worldgear.regions(worldgear.GIFTS + worldgear.MAGIC),
                         [0x04, 0x05, 0x06, 0x08, 0x0D, 0x0F, 0x14, 0x1C, 0x1D, 0x1E, 0x23, 0x26, 0x28, 0x29])

    def test_records_fit(self):
        """No object gets more records than the game's object routine takes (gamepatch
        RECORDS_MOST, made larger from 80): the game's largest has 74 (Jark's), each item adds 3
        (the item, its type and its name)."""
        from collections import Counter
        from dsloader import gamepatch
        added = Counter()
        for g in worldgear.GIFTS + worldgear.MAGIC:
            for obj in g.objects:
                added[obj] += len(g.items)
        self.assertLess(74 + 3 * max(added.values()), gamepatch.RECORDS_MOST)

    def test_regions_opened(self):
        r"""Every region file the Loader copies for a clone is one DSCLOG opens in the game's place
        (one row for them all in its table of copies, its length first; the D:\ path is made from the name): else
        the game reads its own."""
        exe = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos", "DSCLOG.EXE")
        with open(exe, "rb") as f:
            data = f.read()
        for region in worldgear.regions(worldgear.GIFTS + worldgear.MAGIC):
            name = worldgear.region_file(region).encode()
            self.assertRegex(name, rb"^RGN[0-9A-F]{2}\.GFF$")
        self.assertIn(b"\x09RGN??.GFF", data)  # (any region's: a "?" stands for any letter)

    def test_spellthorn(self):
        """Spellthorn is a double spear +1. The bone polearm +1 it was up to 3.0.8, in a saved game, keeps
        its old picture's name, and an unnamed polearm +1 is neither."""
        item = worldgear.weapon(*worldgear.SPELLTHORN_1)
        self.assertEqual((struct.unpack_from("<H", item, game.ITEM_TYPE)[0], item[game.ITEM_PLUS]), (game.DOUBLE_SPEAR_TYPE, 1))
        self.assertEqual((struct.unpack_from("<H", item, 6)[0], icons.which(item)), (worldgear.PLUS_VALUE, "Spellthorn"))
        old = bytearray(item)
        struct.pack_into("<H", old, game.ITEM_TYPE, worldgear.BONE_POLEARM)
        self.assertEqual(icons.which(bytes(old)), "Spellthorn Polearm")
        struct.pack_into("<H", old, game.ITEM_NAME, 0)
        self.assertNotIn(icons.which(bytes(old)), ("Spellthorn", "Spellthorn Polearm"))

    def test_in_place_of_one(self):
        """The slave pens' weapon rack (a thing, its number first in its record): a new object, the
        weapons on it kept and a javelin (Wake of the Ravager's) put with them; the Lower Castle's rack, the same object, unchanged."""
        from dsloader import dataitems as d
        rack_head = bytes.fromhex("91f900000000010000006c000000000005ffef0000")
        polearm = bytes.fromhex("5efb000000000700000013000000000004ff120000")
        staff = bytes.fromhex("05fc000000000100000003000000000004ff040000")
        self.chunks[("RDFF", 1647)] = rdff(rack_head, [polearm, staff, polearm])
        self.chunks[("OJFF", 1647)] = b"rack's look"
        rack = next(g for g in worldgear.MAGIC if g.name == "Weapon Rack")
        out = worldgear.object_chunks(self.chunks, [rack])
        self.assertNotIn(("RDFF", 1647), out)
        self.assertEqual(out[("OJFF", worldgear.PENS_RACK_OBJECT)], b"rack's look")
        recs, _ = d.records(out[("RDFF", worldgear.PENS_RACK_OBJECT)])
        self.assertEqual(struct.unpack_from("<h", recs[0].data)[0], -worldgear.PENS_RACK_OBJECT)
        self.assertEqual(recs[0].data[2:], rack_head[2:])
        # (Spellthorn comes later, once Semyon has told of it: semyon.ship)
        items = d.items_of(out[("RDFF", worldgear.PENS_RACK_OBJECT)])
        self.assertEqual(items[:3], [polearm, staff, polearm])
        self.assertEqual([struct.unpack_from("<H", r, game.ITEM_TYPE)[0] for r in items[3:]], [game.METAL_JAVELIN_TYPE])
        self.assertEqual(len(recs), len(d.records(self.chunks[("RDFF", 1647)])[0]) + 3)  # (the javelin's three)
        # (none to replace: unchanged)
        self.assertEqual(d.with_item_replaced(self.chunks[("RDFF", 26)], lambda r: True, polearm), self.chunks[("RDFF", 26)])

    def test_pens_rack_with_kalzith(self):
        """The pens' copy, Kalzith's: the rack's entity pointed to its own object, and Kalzith
        after the game's entries."""
        from dsloader import kalzith
        entity = struct.Struct("<HHBBh")
        etab = b"".join(entity.pack(i, i, 0, 13, -9) for i in range(131)) + entity.pack(779, 550, 0, 13, -1647)
        rack = next(g for g in worldgear.MAGIC if g.name == "Weapon Rack")
        from unittest import mock
        with mock.patch.object(kalzith, "read_gff", lambda data: {("ETAB", kalzith.ETAB_ID): etab}):
            new = kalzith.region_chunks(b"", [rack])[("ETAB", kalzith.ETAB_ID)]
            plain = kalzith.region_chunks(b"")[("ETAB", kalzith.ETAB_ID)]
        self.assertEqual(entity.unpack_from(new, 131 * 8)[4], -worldgear.PENS_RACK_OBJECT)
        self.assertEqual(entity.unpack_from(new, 132 * 8)[4], -kalzith.OBJECT)
        self.assertEqual(entity.unpack_from(plain, 131 * 8)[4], -1647)

    def test_never_object_2563(self):
        """No object of the Loader's is numbered 2563 (with one, the game refuses to put an item down
        on another in a pack): the clones, the items' own pictures' objects, Kalzith's, the
        Elven Leader's cloak's and the hay stash's."""
        from dsloader import kalzith
        numbers = {g.clone[1] for g in worldgear.GIFTS + worldgear.MAGIC if g.clone}
        numbers |= set(icons.PICTURES.values()) | {kalzith.OBJECT, worldgear.ELVEN_CLOAK_OBJECT,
                                                    worldgear.HAYNEEDLE_OBJECT}
        self.assertNotIn(worldgear.NOT_AN_OBJECT, numbers)

if __name__ == "__main__":
    unittest.main()


class BaseTypesTests(unittest.TestCase):
    def test_every_loader_type_has_a_base(self):
        """Every item type the Loader adds (115 on) has a game type its header number is copied from:
        the girdles the Belt's (42), the amulet the Necklace's (36), the Boots of Speed the Boots' (68)."""
        from dsloader import npcitems
        for kind in range(game.GAME_TYPES, game.GAME_TYPES + len(npcitems.TYPES)):
            self.assertIn(kind, worldgear.BASE_TYPES)
            self.assertLess(worldgear.BASE_TYPES[kind], game.GAME_TYPES, kind)
        new = (game.BACK_GIRDLE_TYPE, game.URNST_GIRDLE_TYPE, game.MR_AMULET_TYPE, game.SPEED_BOOTS_TYPE)
        self.assertEqual([worldgear.BASE_TYPES[t] for t in new], [42, 42, 36, 68])
        # (each worn where its base is: the type record's +9, the Belt's waist 2, the Necklace's neck 7, the Boots' 4)
        self.assertEqual([npcitems.TYPES[t - game.GAME_TYPES][9] for t in new], [2, 2, 7, 4])

    @unittest.skipUnless(os.environ.get("DSUN_OBJECTS"), "needs the game's SEGOBJEX.GFF (DSUN_OBJECTS)")
    def test_base_numbers(self):
        """header_numbers gives the new types their base's number (the Belt 341, the Necklace 125, the Boots 333)."""
        from dsloader import gff
        with open(os.environ["DSUN_OBJECTS"], "rb") as f:
            chunks = gff.read_gff(f.read())
        numbers = worldgear.header_numbers(chunks)
        self.assertEqual([numbers.get(t) for t in (game.BACK_GIRDLE_TYPE, game.URNST_GIRDLE_TYPE,
                                                   game.MR_AMULET_TYPE, game.SPEED_BOOTS_TYPE)],
                         [341, 341, 125, 333])


class SerefTests(unittest.TestCase):
    def test_seref_carries_the_games_polearm(self):
        """Seref (object 203, in the Elven Caravan and made anew for his encounter) carries the game's
        own Polearm +1 (its object 1577, type 19, name 12h, +1, 20,000), which the game never placed."""
        gift = next(g for g in worldgear.MAGIC if g.name == "Seref")  # (with the magic items)
        self.assertEqual((gift.objects, gift.region, gift.clone, gift.instead), ((203,), 0x1A, None, None))
        rec, = gift.items
        self.assertEqual((struct.unpack_from("<H", rec, 0)[0], struct.unpack_from("<H", rec, game.ITEM_TYPE)[0],
                          struct.unpack_from("<H", rec, game.ITEM_NAME)[0], rec[game.ITEM_PLUS]),
                         (0x10000 - 1577, 19, 0x12, 1))


class FightersTests(unittest.TestCase):
    def test_kits_named(self):
        """The unarmed people the party fights: each copies an armed kind's items or gets the game's
        plain items of the types named (worldgear.fighters, with the game's data: test below)."""
        self.assertEqual(dict(worldgear.ARMED_LIKE), {213: 214, 195: 214, 281: 108, 267: 82})
        self.assertEqual(worldgear.KITS[292], (worldgear.GYTHKA_BONE,))
        self.assertEqual(worldgear.KITS[257], (worldgear.STONE_DAGGER_TYPE,))

    @unittest.skipUnless(os.environ.get("DSUN_OBJECTS"), "needs the game's SEGOBJEX.GFF (DSUN_OBJECTS)")
    def test_cahulaks_placed(self):
        """Legcrusher's two clubs a plain bone polearm, Arant with a plain Cahulaks +1 (the game's, object
        30003, its spell taken off), the caravan chest's Cahulaks +2 (32,400, its own object, 2672: its own glow), the arena body's plain gythka plain bone cahulaks (with the champions on), and the
        champions' mul with metal cahulaks (type 146, object 2670) in place of two bone axes."""
        from dsloader import arms, champions, dataitems, gff, npcitems
        with open(os.environ["DSUN_OBJECTS"], "rb") as f:
            chunks = gff.read_gff(f.read())
        out = worldgear.data_chunks(chunks, {})
        def items(obj):
            return [(struct.unpack_from("<H", r, game.ITEM_TYPE)[0], -struct.unpack_from("<h", r, 0)[0],
                     r[game.ITEM_PLUS], struct.unpack_from("<H", r, 6)[0])
                    for r in dataitems.items_of(out.get(("RDFF", obj)) or chunks[("RDFF", obj)])]
        legcrusher = items(npcitems.LEGCRUSHER)
        self.assertNotIn(18, [t for t, _, _, _ in legcrusher])
        self.assertEqual([p for t, _, p, _ in legcrusher if t == 19], [0])
        self.assertNotIn(21, [t for t, _, _, _ in legcrusher])
        self.assertIn((21, 30003, 1, 11600), items(worldgear.ARANT))
        for chief in (worldgear.DAGGER, worldgear.HOTOTO):  # (their magic weapon only, no spare long sword)
            self.assertNotIn(worldgear.LONG_SWORD_BONE, [t for t, _, _, _ in items(chief)])
        self.assertIn(worldgear.LONG_SWORD_BONE, [t for t, _, _, _ in items(201)])  # (their men keep theirs)
        self.assertIn(game.OBSIDIAN_CAHULAKS_TYPE, [t for t, _, _, _ in items(worldgear.SCAR)])
        cah = next(r for r in dataitems.items_of(out[("RDFF", worldgear.ARANT)])
                   if struct.unpack_from("<H", r, game.ITEM_TYPE)[0] == 21)
        self.assertEqual((cah[0x0F], struct.unpack_from("<H", cah, 2)[0]), (0, 0))  # (no Cause Light Wounds)
        self.assertIn((21, 2672, 2, 32400), items(worldgear.CARAVAN_CHEST))
        self.assertEqual([(t, p) for t, _, p, _ in items(arms.BODY)], [(21, 0)])
        mul = items(champions.MUL)
        self.assertEqual(mul[0][:3], (game.METAL_CAHULAKS_TYPE, 2670, 0))
        self.assertNotIn(game.BONE_AXE_TYPE, [t for t, _, _, _ in mul])
        for obj in (champions.MUL, arms.BODY):  # (both plain: no spell, no plus)
            cah = next(r for r in dataitems.items_of(out[("RDFF", obj)])
                       if struct.unpack_from("<H", r, game.ITEM_TYPE)[0] in game.CAHULAKS_TYPES)
            self.assertEqual((cah[0x0F], struct.unpack_from("<H", cah, 2)[0], cah[game.ITEM_PLUS]), (0, 0, 0), obj)

    @unittest.skipUnless(os.environ.get("DSUN_OBJECTS"), "needs the game's SEGOBJEX.GFF (DSUN_OBJECTS)")
    def test_from_the_games_data(self):
        from dsloader import dataitems, gff
        with open(os.environ["DSUN_OBJECTS"], "rb") as f:
            chunks = gff.read_gff(f.read())
        got = {obj: [struct.unpack_from("<H", r, game.ITEM_TYPE)[0] for r in items] for obj, items in worldgear.fighters(chunks)}
        self.assertEqual(sorted(got), [195, 199, 200, 201, 202, 213, 257, 267, 281, 292])
        self.assertEqual(got[292], [0x2C])
        self.assertEqual(sorted(got[213]), sorted(struct.unpack_from("<H", r, game.ITEM_TYPE)[0]
                                                   for r in dataitems.items_of(chunks[("RDFF", 214)])))
        # (with the gifts: the armed Drajian Guard's lotulis in place of his long sword, theirs too)
        got = {obj: [struct.unpack_from("<H", r, game.ITEM_TYPE)[0] for r in items]
               for obj, items in worldgear.fighters(chunks, worldgear.GIFTS)}
        for obj in (195, 213):
            self.assertIn(game.LOTULIS_TYPE, got[obj])
            self.assertNotIn(worldgear.OBSIDIAN_LONG_SWORD, got[obj])

    @unittest.skipUnless(os.environ.get("DSUN_OBJECTS"), "needs the game's SEGOBJEX.GFF (DSUN_OBJECTS)")
    def test_ravager_weapons_carried(self):
        """Wake of the Ravager's weapons on people of the like (the report's section 3): each object's
        item types after the gifts, the weapons they take the place of gone, the rest kept."""
        from dsloader import dataitems, gff
        with open(os.environ["DSUN_OBJECTS"], "rb") as f:
            chunks = gff.read_gff(f.read())
        out = worldgear.data_chunks(chunks, {})
        types = lambda obj: [struct.unpack_from("<H", r, game.ITEM_TYPE)[0]  # noqa: E731
                             for r in dataitems.items_of(out.get(("RDFF", obj)) or chunks[("RDFF", obj)])]
        L, J, D = game.LOTULIS_TYPE, game.JAVELIN_TYPE, game.DARTS_TYPE
        self.assertEqual(types(181), [game.DOUBLE_SPEAR_TYPE, 13, 6])  # (the arena's gladiators: the club's place, no shield, a leather chest)
        self.assertEqual(types(2610), [game.TRIKAL_TYPE, 13, 6])  # (one of them, its own object)
        self.assertEqual(types(229), [game.BONE_GREAT_AXE_TYPE, 6, 7])  # (Scar's henchmen: the user's great axe)
        self.assertEqual(types(2611), [game.BONE_GREAT_AXE_TYPE, 6, 7])  # (one of them, its own object: the axe too, 2026-12-05)
        self.assertEqual(types(294), [J, 62, 62, 63, 6, 7, 8])  # (the Village Heroes: the bow's place)
        self.assertEqual(types(272), [J, 62, 62, 63, 15, 55, 56])  # (the Elite Guards)
        self.assertEqual(types(291), [D, 81])  # (the Silt Runners: the sling's)
        for obj in (199, 201):  # (the White Sand Outlaws: beside their swords)
            self.assertEqual(types(obj), [D, 81, 6])
        for obj in (214, 213, 195):  # (the Drajian Guards)
            self.assertEqual(types(obj), [6, 1, L, 62])
        self.assertEqual(types(321), [12, 13, 14, L])  # (the pens' Templar: no shield beside the lotulis)
        rack = dataitems.items_of(out[("RDFF", worldgear.PENS_RACK_OBJECT)])[-1]  # (the pens' weapon rack: a metal javelin)
        self.assertEqual((struct.unpack_from("<H", rack, game.ITEM_TYPE)[0], rack[game.ITEM_PLUS]),
                         (game.METAL_JAVELIN_TYPE, 0))
        from dsloader import icons
        self.assertEqual(icons.which(rack), "Metal Javelin")
        self.assertEqual(sorted(g.clone[0] for g in worldgear.GIFTS if g.clone and g.region == worldgear.PENS),
                         [worldgear.ARENA_GLADIATOR_TRIKAL])  # (Scar's henchmen keep their object: test_kin)

    @unittest.skipUnless(os.environ.get("DSUN_OBJECTS"), "needs the game's SEGOBJEX.GFF (DSUN_OBJECTS)")
    def test_no_shield_with_a_two_handed_gift(self):
        """No one given a two-handed weapon of the Loader's (npcitems.TYPES' +0Fh, 40h) still carries a
        shield (Daaki's report, 2026-12-05: Merzol's gladiators held a double spear and a shield). The
        Guardian's Ironbulwark beside the game's own gythka is the game's two-handed weapon, not a gift."""
        from dsloader import dataitems, gff, npcitems
        with open(os.environ["DSUN_OBJECTS"], "rb") as f:
            chunks = gff.read_gff(f.read())
        out = worldgear.data_chunks(chunks, {})
        two_handed = {game.GAME_TYPES + n for n, t in enumerate(npcitems.TYPES) if t[0x0F] & 0x40}
        shields = {worldgear.SHIELD_TYPE, game.METAL_SHIELD_TYPE}
        for gift in worldgear.GIFTS + worldgear.MAGIC:
            if not any(struct.unpack_from("<H", i, game.ITEM_TYPE)[0] in two_handed for i in gift.items):
                continue
            for obj in ((gift.clone[1],) if gift.clone else gift.objects):
                key = ("RDFF", obj)
                if key not in out and key not in chunks:
                    continue
                kinds = {struct.unpack_from("<H", r, game.ITEM_TYPE)[0]
                         for r in dataitems.items_of(out.get(key) or chunks[key])}
                self.assertFalse(kinds & shields, f"{gift.name} ({obj}): a shield with a two-handed weapon")


class MagicCahulaksTests(unittest.TestCase):
    def test_magic_cahulaks(self):
        """Emberlash (an obsidian cahulaks +1) on Uzoma, Ironwhirl (a metal cahulaks +2) on the
        Subterranean Temple's weapon rack: their types, names (DSCLOG's 0x171, 0x172), pictures,
        prices (20,800 a plus) and icons; cahulaks, two-handed, of obsidian and of metal."""
        from dsloader import specialize
        cases = ((worldgear.OBSIDIAN_CAHULAKS_1, game.OBSIDIAN_CAHULAKS_TYPE, 1, "Emberlash", 0x171, 2676, "Uzoma", (196,), None, 3),
                 (worldgear.METAL_CAHULAKS_2, game.METAL_CAHULAKS_TYPE, 2, "Ironwhirl", 0x172, 2678, "Weapon rack", (2252,), 0x2D, 4))
        for spec, type_, plus, name, entry, obj, holder, objects, region, material in cases:
            item = worldgear.weapon(*spec)
            self.assertEqual((struct.unpack_from("<H", item, game.ITEM_TYPE)[0], item[game.ITEM_PLUS],
                              struct.unpack_from("<H", item, game.ITEM_NAME)[0], struct.unpack_from("<H", item, 0)[0]),
                             (type_, plus, entry, 0x10000 - obj))
            self.assertEqual(struct.unpack_from("<H", item, 6)[0], plus * worldgear.PLUS_VALUE)
            self.assertEqual(icons.which(item), name)
            self.assertEqual(icons.PICTURES[name], 0x10000 - obj)
            self.assertEqual(names.NAMES[entry], name.encode())
            self.assertLessEqual(len(name), 15)
            g = next(g for g in worldgear.MAGIC if item in g.items)
            self.assertEqual((g.name, g.objects, g.region, g.clone, g.instead), (holder, objects, region, None, None))
            self.assertEqual(specialize.KINDS[specialize.KIND_OF_TYPE[type_]], "cahulaks")
            record = npcitems.TYPES[type_ - game.GAME_TYPES]
            self.assertEqual(record[8], material)
            self.assertTrue(record[0x0F] & 0x40)  # (two-handed)
            self.assertIn(obj + 1, icons.BOX_TALL)  # (its icon 18 rows: the item box draws a copy)
        # (the plain ones still the plain ones)
        self.assertEqual(icons.which(worldgear.weapon(worldgear.METAL_CAHULAKS)), "Metal Cahulaks")
        self.assertEqual(icons.which(worldgear.weapon(worldgear.OBSIDIAN_CAHULAKS)), "Obsidian Cahulaks")
        self.assertEqual(worldgear.OBSIDIAN_CAHULAKS[3], 15)  # (as the other obsidian weapons, past bone's 10)
        self.assertEqual(worldgear.METAL_CAHULAKS[3], 200)

    @unittest.skipUnless(os.environ.get("DSUN_OBJECTS"), "needs the game's SEGOBJEX.GFF (DSUN_OBJECTS)")
    def test_placed_in_the_games_data(self):
        """Uzoma and the temple's rack are each one entity's (RGNFF's Uzoma, RGN2D's rack: no one else
        carries them), keep their own items, and get the cahulaks; the two sellers' stock stays
        within the 34 items a shop shows."""
        from dsloader import dataitems, gff
        with open(os.environ["DSUN_OBJECTS"], "rb") as f:
            chunks = gff.read_gff(f.read())
        out = worldgear.data_chunks(chunks, {})

        def kinds(obj):
            return [(struct.unpack_from("<H", r, game.ITEM_TYPE)[0], r[game.ITEM_PLUS])
                    for r in dataitems.items_of(out[("RDFF", obj)])]
        self.assertEqual(kinds(196)[-1], (game.OBSIDIAN_CAHULAKS_TYPE, 1))
        self.assertIn((22, 0), kinds(196))  # (his metal axe kept)
        self.assertEqual(kinds(2252), [(20, 2), (22, 0), (game.METAL_CAHULAKS_TYPE, 2)])
        for seller in (285, 106):
            self.assertLessEqual(len(dataitems.items_of(out[("RDFF", seller)])), 34, seller)
        game_dir = os.path.dirname(os.environ["DSUN_OBJECTS"])
        seen = {}
        for region in ("FF", "2D"):
            path = os.path.join(game_dir, f"RGN{region}.GFF")
            if not os.path.isfile(path):
                self.skipTest("needs the game's region files beside SEGOBJEX.GFF")
            with open(path, "rb") as f:
                rgn = gff.read_gff(f.read())
            for (kind, _), etab in rgn.items():
                if kind == "ETAB":
                    for i in range(len(etab) // dataitems.ENTITY.size):
                        obj = -dataitems.ENTITY.unpack_from(etab, i * dataitems.ENTITY.size)[4]
                        seen[obj] = seen.get(obj, 0) + 1
        self.assertEqual((seen.get(196), seen.get(2252)), (1, 1))


class SpeedBootsTests(unittest.TestCase):
    def test_boots_of_speed(self):
        """The Boots of Speed: DSCLOG's type (the game's Boots' copy, anyone's), its name entry, 20,000,
        carried by Dagger (202); the Gythka +3 on Hototo too (worldgear.HOTOTO)."""
        rec = worldgear.SPEED_BOOTS
        self.assertEqual((struct.unpack_from("<H", rec, game.ITEM_TYPE)[0], struct.unpack_from("<H", rec, game.ITEM_NAME)[0],
                          struct.unpack_from("<H", rec, 0)[0]), (game.SPEED_BOOTS_TYPE, 0x170, 0x10000 - 2668))
        self.assertEqual(npcitems.TYPES[game.SPEED_BOOTS_TYPE - game.GAME_TYPES],
                         bytes.fromhex("0000000001000a0085040000000000" "00ff1f0000"))  # (the game's Boots', type 68)
        gift = next(g for g in worldgear.MAGIC if g.name == "Dagger")
        self.assertEqual((gift.items, gift.objects), ((rec,), (202,)))
        self.assertEqual(worldgear.NAMES[0x170], b"Boots of Speed")
        self.assertEqual((worldgear.HOTOTO, worldgear.GYTHKA_3_OBJECT), (200, 2271))


@unittest.skipUnless(os.environ.get("DSUN_OBJECTS"), "DSUN_OBJECTS (the game's SEGOBJEX.GFF) not given")
class ScarTests(unittest.TestCase):
    def test_obsidian_cahulaks_for_his_long_sword(self):
        """Scar (object 87) gets plain obsidian cahulaks in place of his obsidian long sword (type 45),
        his armour kept."""
        import struct
        from dsloader import dataitems, game, gff
        with open(os.environ["DSUN_OBJECTS"], "rb") as f:
            chunks = gff.read_gff(f.read())
        gift = next(g for g in worldgear.GIFTS if g.name == "Scar")
        self.assertEqual((gift.objects, gift.instead), ((worldgear.SCAR,), (45, 0)))
        def types(data):
            return [struct.unpack_from("<H", r, game.ITEM_TYPE)[0] for r in dataitems.items_of(data)
                    if len(r) == game.ITEM_SIZE]
        before = types(chunks[("RDFF", worldgear.SCAR)])
        after = types(worldgear.object_chunks(chunks, [gift])[("RDFF", worldgear.SCAR)])
        self.assertIn(45, before)
        self.assertNotIn(45, after)
        self.assertIn(game.OBSIDIAN_CAHULAKS_TYPE, after)
        self.assertEqual(sorted(t for t in before if t != 45), sorted(t for t in after if t != game.OBSIDIAN_CAHULAKS_TYPE))

    def test_armour(self):
        """Scar's leather chest and arm armour (types 6, 7) made a full suit with leggings and a helm
        (8, 5), above Merzol's (object 180: chest and arm); his henchmen (229), who carried nothing,
        get a bone great axe and Merzol's leather chest and arm armour."""
        import struct
        from dsloader import dataitems, game, gff
        with open(os.environ["DSUN_OBJECTS"], "rb") as f:
            chunks = gff.read_gff(f.read())
        def types(data):
            return sorted(struct.unpack_from("<H", r, game.ITEM_TYPE)[0] for r in dataitems.items_of(data)
                          if len(r) == game.ITEM_SIZE)
        out = worldgear.object_chunks(chunks, worldgear.GIFTS)
        merzol = types(chunks[("RDFF", 180)])
        scar = types(out[("RDFF", worldgear.SCAR)])
        self.assertTrue({6, 7} <= set(merzol))
        self.assertEqual(sorted(t for t in scar if t in (5, 6, 7, 8)), [5, 6, 7, 8])
        self.assertIn(game.OBSIDIAN_CAHULAKS_TYPE, scar)
        self.assertNotIn(45, scar)
        self.assertEqual(types(chunks[("RDFF", 229)]), [])
        self.assertEqual(sorted(t for t in types(out[("RDFF", 229)]) if t in (6, 7)), [6, 7])
        from dsloader import champions
        for item, game_type in ((worldgear.LEATHER_CHEST_ITEM, 6), (worldgear.LEATHER_ARM_ITEM, 7),
                                (worldgear.LEATHER_LEGS_ITEM, 8)):
            self.assertEqual(dataitems.placed(item), dataitems.placed(champions.game_item(chunks, game_type)))
        self.assertEqual(worldgear.LEATHER_HELM_ITEM, champions.HELM)  # (the champions' helm)


class RavagerMagicTests(unittest.TestCase):
    """Wake of the Ravager's magic weapons (the user's, 2026-11-25): each in its place, on one of a
    group (an object of its own) or in its body or chest; the metal ones sold."""

    def test_places(self):
        R, G = game, worldgear
        want = {"Double Spear +1": (59, 0x26, (84, 2622)), "Trikal +1": (123, 0x14, (283, 2623)),
                "Lotulis +1": (98, 0x23, (168, 2624)), "Javelin +1": (84, 0x05, (431, 2625)),
                "Lotulis +2": (108, 0x1D, (17, 2626)), "Great Sword +2": (2265, 0x1C, None),
                "Trikal +2": (71, 0x0F, (49, 2627)), "Double Spear +2": (82, 0x04, (349, 2628)),
                "Great Sword +3": (1063, 0x0D, (337, 2629)),
                "Bone Great Sword +1": (worldgear.DAKAREN, None, None),
                "Obsidian Lotulis +1": (worldgear.DAGGER, None, None)}
        got = {icons.which(g.items[0]): (g.objects[0], g.region, g.clone) for g in G.RAVAGER_MAGIC}
        self.assertEqual(got, want)
        for g in G.RAVAGER_MAGIC:
            self.assertIn(g, G.MAGIC)
        news = [g.clone[1] for g in G.GIFTS + G.MAGIC if g.clone]
        self.assertEqual(len(news), len(set(news)))  # (each clone's object its own)
        sword = G.weapon(*G.TWOHAND_SWORD_3)
        self.assertEqual((struct.unpack_from("<H", sword, R.ITEM_TYPE)[0], sword[R.ITEM_PLUS]),
                         (R.METAL_TWOHAND_SWORD_TYPE, 3))

    def test_metal_sold(self):
        melkor = next(g for g in worldgear.GIFTS if g.name == "Melkor")
        self.assertEqual((melkor.objects, melkor.items),
                         ((233,), tuple(worldgear.weapon(w) for w in (worldgear.METAL_TWOHAND_SWORD, worldgear.METAL_LOTULIS,
                                                                      worldgear.OBSIDIAN_LOTULIS, worldgear.BONE_GREAT_SWORD))
                          + (worldgear.TORCH_ITEM, worldgear.LANTERN_ITEM)))
        for spec, name in ((worldgear.METAL_TWOHAND_SWORD, "Metal Great Sword"),
                           (worldgear.METAL_LOTULIS, "Metal Lotulis"), (worldgear.METAL_JAVELIN, "Metal Javelin"),
                           (worldgear.OBSIDIAN_LOTULIS, "Obsidian Lotulis"),
                           (worldgear.BONE_GREAT_SWORD, "Bone Great Sword")):
            self.assertEqual(icons.which(worldgear.weapon(spec)), name)

    def test_cleric_spheres(self):
        """The javelins air clerics' too (a thrown weapon: the user's, 2026-11-25), the darts water
        clerics' too (wood): in the type's class mask (+10h: the air cleric 1, the water 8)."""
        from dsloader import restrict
        for t, bits in ((game.JAVELIN_TYPE, 0x1), (game.METAL_JAVELIN_TYPE, 0x1), (game.DARTS_TYPE, 0x9)):
            typ = npcitems.TYPES[t - game.GAME_TYPES]
            mask = int.from_bytes(typ[restrict.TYPE_CLASSES:restrict.TYPE_CLASSES + 2], "little")
            self.assertEqual(mask & bits, bits, t)
            kind = restrict.specialize.kind_of(t)
            self.assertTrue(restrict.sphere_allows(restrict.AIR, typ, kind))
        typ = npcitems.TYPES[game.DARTS_TYPE - game.GAME_TYPES]
        self.assertTrue(restrict.sphere_allows(restrict.WATER, typ, restrict.specialize.kind_of(game.DARTS_TYPE)))

    def test_cleric_materials(self):
        """The obsidian lotulis fire clerics' (its mask's fire bit, 4, and obsidian), the bone great
        sword water clerics' (8, bone); the stone lotulis and obsidian great sword neither's (the
        user's, 2026-11-25)."""
        from dsloader import restrict
        for t, sphere, bit in ((game.OBSIDIAN_LOTULIS_TYPE, restrict.FIRE, 0x4),
                               (game.BONE_GREAT_SWORD_TYPE, restrict.WATER, 0x8)):
            typ = npcitems.TYPES[t - game.GAME_TYPES]
            self.assertEqual(int.from_bytes(typ[restrict.TYPE_CLASSES:restrict.TYPE_CLASSES + 2], "little") & bit, bit)
            self.assertTrue(restrict.sphere_allows(sphere, typ, restrict.specialize.kind_of(t)))
            self.assertEqual((typ[8], restrict.specialize.KINDS[restrict.specialize.kind_of(t)]),
                             {restrict.FIRE: (3, "lotulis"), restrict.WATER: (1, "two-handed sword")}[sphere])
            # (in Wake of the Ravager the mod's own type, not the sequel's stone lotulis or obsidian sword,
            # which the cleric couldn't wield: 2026-11-27)
            self.assertEqual(game.RAVAGER_TYPES[t], 102 + t - game.GAME_TYPES)
        for t, sphere in ((game.LOTULIS_TYPE, restrict.FIRE), (game.TWOHAND_SWORD_TYPE, restrict.WATER)):
            typ = npcitems.TYPES[t - game.GAME_TYPES]
            self.assertFalse(restrict.sphere_allows(sphere, typ, restrict.specialize.kind_of(t)))
