"""Region packing and playable layouts, including the saved doorway references."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areamap, areanumbers, areas, gff, gpl, kalzith, ravager

EXAMPLES = Path(__file__).resolve().parents[2] / "playtest" / "areas"


class PreviewTests(unittest.TestCase):
    def test_zero_ground_skips_tile_art(self):
        from dsloader import icons, regionmap
        tile = icons.encode([[7] * 16 for _ in range(16)])
        for kind in ("RMAP", "MAP "):
            with self.subTest(kind=kind):
                size = areas.COLS * areas.ROWS
                region = {(kind, 1): b"\x00\x01" + bytes(size-2), ("GMAP", 1): bytes(size),
                          ("ETAB", 1): b"", ("PAL ", 1): bytes([63])*768,
                          ("TILE", 0): tile, ("TILE", 1): tile}
                image = regionmap.render(regionmap.Files(chunks=[region]))
                self.assertIsNone(image.crop((0, 0, 16, 16)).getbbox())
                self.assertEqual(image.getpixel((16, 0)), (252, 252, 252))

    def test_plan_import_matches_picker(self):
        import struct
        from dsloader import areaart, art, regionmap
        for bits, data, opaque in [(0, b"\xfe", 0), (1, b"\x00\xfe\xa0", 2)]:
            with self.subTest(bits=bits):
                frame = struct.pack("<HH", 2, 2) + art.PLANAR + bytes([bits]) + data
                chunk = struct.pack("<IHI", 10 + len(frame), 1, 10) + frame
                picker = regionmap.first_frame(chunk)
                copied = regionmap.first_frame(areaart.picture(chunk, {254: 5}))
                self.assertEqual(picker.mask.tobytes().count(255), opaque)
                self.assertEqual(copied.mask.tobytes(), picker.mask.tobytes())


class NumberTests(unittest.TestCase):
    def test_the_helpers_open_every_area(self):
        """A region file missing from a helper's list is looked for among the game's own, and the game quits: one row
        with a "?" for each letter stands for them all."""
        dos = Path(areas.__file__).parents[1] / "dos"
        for game, helper in (("sl", "DSCLOG.EXE"), ("wotr", "DSCLOG2.EXE")):
            with self.subTest(game):
                data = (dos / helper).read_bytes()
                row = {"sl": b"\x09RGN??.GFF", "wotr": b"RGN0??.GFF"}[game]
                self.assertIn(row, data)
                self.assertTrue(all(0 < n < 256 for n in areas.SLOTS[game]))


class LevelTests(unittest.TestCase):
    """The games take a record's own height off on a map's first visit only (Draj's dragon heads hung 64 pixels up)."""
    def test_a_thing_laid_at_another_height_than_its_records_gets_a_copy_without_one(self):
        import struct
        from types import SimpleNamespace
        from dsloader import areaart
        for game, sign in (("sl", -1), ("wotr", 1)):
            with self.subTest(game):
                record = {n: struct.pack("<HhhhhbBHH", 9, 20, foot, 0, 0, up, 0, 1870, 5)
                          for n, foot, up in ((7, 30, 64), (8, 40, 0), (9, 50, 64))}
                objects = {("OJFF", n): data for n, data in record.items()}
                stock = SimpleNamespace(game=game, objects=objects, resources={}, files={})
                imports = areaart.Imports(stock, dict(objects))
                imports.chunks["OJFF", 9] = record[9]  # (the map's own copy of a stock thing)
                head, other, fair, own, private = [
                    (x, 500, up, 128, sign * n) for x, up, n in ((1, 0, 7), (2, 0, 8), (3, 64, 7), (4, 0, 7), (5, 0, 9))]
                rows = [head, other, fair, own, private, (6, *head[1:])]
                self.assertTrue(areaart.uneven(stock, {"objects": [[0, list(head)]]}))
                self.assertFalse(areaart.uneven(stock, {"objects": [[0, list(fair)], [1, list(other)], [2, None]]}))
                laid = imports.level(rows, {own})
                self.assertEqual(laid[1:5], rows[1:5])
                self.assertEqual(laid[0][:4], head[:4])
                self.assertEqual(laid[5][4], laid[0][4])  # one copy for both heads
                copy = abs(laid[0][4])
                self.assertNotEqual(copy, 7)
                self.assertGreater(laid[0][4] * sign, 0)
                for n, source in ((copy, 7), (9, 9)):
                    self.assertEqual(imports.chunks["OJFF", n], record[source][:10] + b"\0" + record[source][11:])
                self.assertEqual(objects["OJFF", 7], record[7])


class QuestWordTests(unittest.TestCase):
    def test_quest_words_exclude_loader_state(self):
        from dsloader import areastory
        for game, words in areastory.LOADER_WORDS.items():
            with self.subTest(game=game):
                self.assertTrue(areastory.POOLS[game])
                self.assertFalse(words & areastory.POOLS[game])


def dragon_source(path):
    """Stand-in for a later client's two banks. A green head and violet feet."""
    import hashlib
    import struct
    from zipfile import ZipFile
    from dsloader import sprites, zdragon
    rows = [[None] * 40 for _ in range(61)]
    rows[4][20] = 112
    rows[56][13] = rows[56][27] = 166
    pictures = {("BMP ", 4856): sprites.encode_frames([rows] * 15), ("CBMP", 4856): sprites.encode_frames([rows] * 9)}
    empty = struct.pack("<4s4xII12xH4s4x4s4x", b"GFFI", 20, 20, 2, b"BMP ", b"CBMP")
    with ZipFile(path, "w") as client:
        client.writestr("game/Objex.gff", gff.write_gff(empty, pictures))
    return patch.object(zdragon, "SOURCE", tuple(hashlib.sha256(p).hexdigest() for p in pictures.values()))


class DragonTests(unittest.TestCase):
    def test_dragon_redraw(self):
        from dsloader import art, isles, nighttint, picturelimit, ravshine
        for rav in (False, True):
            name = isles.key({"art": "obsidian/dragon"})
            motion = isles.motion(name, rav)
            for part, size in (("base", 15), ("combat", 11)):
                bank = isles.picture(name, part, rav)
                self.assertTrue(picturelimit.fits(bank, rav))
                self.assertEqual(picturelimit.shown(motion, part == "combat"), set(range(size)))
                frames = set()
                for i, (x, y) in enumerate(isles.bank(name, rav)[part]):
                    width, height, rows = art.decode_frame(bank, i)
                    self.assertTrue(0 <= x < width and 0 <= y < height)
                    colours = {p for row in rows for p in row if p is not None}
                    self.assertTrue(colours)
                    self.assertFalse(colours & (ravshine.CYCLED if rav else nighttint.CYCLED))
                    frames.add(tuple(map(tuple, rows)))
                self.assertEqual(len(frames), size)

    def test_local_import(self):
        import struct
        from zipfile import ZipFile
        from dsloader import art, isles, picturelimit, zdragon
        with tempfile.TemporaryDirectory() as tmp, patch.object(zdragon, "FILE", Path(tmp)/"zdragon.zip"):
            self.assertFalse(zdragon.installed())
            path = Path(tmp)/"client.zip"
            with dragon_source(path):
                zdragon.install(path)
                via_zip = zdragon.banks(zdragon.FILE.read_bytes())
                original = Path(tmp)/"OBJEX.GFF"
                with ZipFile(path) as client:
                    original.write_bytes(client.read("game/Objex.gff"))
                zdragon.install(original)
                self.assertEqual(zdragon.banks(zdragon.FILE.read_bytes()), via_zip)
            for rav, head, foot in ((False, 43, 48), (True, 112, 237)):
                base, fight = [isles.picture("dragon", part, rav) for part in ("base", "combat")]
                motion = isles.motion("dragon", rav)
                for combat, chunk, n in ((False, base, 15), (True, fight, 11)):
                    self.assertTrue(picturelimit.fits(chunk, rav))
                    self.assertEqual(picturelimit.shown(motion, combat), set(range(n)))
                slots = struct.unpack_from("<36H", motion)
                steps = list(struct.iter_unpack("<BBBbbBBB", motion[72:]))
                east, west = steps[slots[12]], steps[slots[28]]
                self.assertEqual(east[0], west[0])
                self.assertEqual(east[2] ^ west[2], 4)
                self.assertEqual(east[5]+west[5], art.decode_frame(fight, east[0])[0])
                self.assertEqual(art.decode_frame(base)[2][4][20], head)
                self.assertEqual(art.decode_frame(fight, 8)[2][4][20], head)
                recoil = art.decode_frame(fight, 9)[2]
                self.assertEqual(recoil[4][16], head)
                self.assertEqual(recoil[51][13], foot)
                self.assertTrue(any(p is not None for row in art.decode_frame(fight, 10)[2] for p in row))
            before = zdragon.FILE.read_bytes()
            with self.assertRaisesRegex(ValueError, "4856"):
                zdragon.install(path)
            path.write_bytes(b"bad zip")
            with self.assertRaisesRegex(ValueError, "Cannot read"):
                zdragon.install(path)
            self.assertEqual(zdragon.FILE.read_bytes(), before)
            zdragon.FILE.write_bytes(b"bad")
            self.assertFalse(zdragon.installed())
            with self.assertRaisesRegex(ValueError, "Import the Dragon"):
                isles.picture("dragon", "base", False)


class AreaChecks:
    def test_shared_power_sets_and_resistances(self):
        from dsloader import areapowers, areasheet, dataitems
        rav = self.game == "wotr"
        records, _ = dataitems.records(self.stock.objects["RDFF", 54 if rav else 105])
        original = [r.data for r in records]
        self.assertIn("Magic Missile", areapowers.choices(self.stock, False)[1])
        self.assertIn("Control Body" if rav else "Psychic Crush",
                      areapowers.choices(self.stock, True)[8 if rav else 9])
        self.assertTrue(areapowers.protections(self.stock)[3])
        sheet = {"spell set": 2, "psionic set": 3, "psp": 30, "max psp": 30,
                 "damage resistance class" if rav else "monster kind": 3}
        areasheet.apply(records, rav, sheet)
        actual = areasheet.read(records, rav)
        for k, v in sheet.items():
            self.assertEqual(v, actual[k])
        for i, r in enumerate(records):
            changed = {j for j, (x, y) in enumerate(zip(original[i], r.data)) if x != y}
            offsets = [{2, 3, 15 if rav else 22}, {12, 13, 56 if rav else 62, 64 if rav else 70}]
            self.assertFalse(changed - (offsets[i] if i < 2 else set()))
        with self.assertRaises(ValueError):
            areasheet.apply(records, rav, {"psionic set": 9 if rav else 10})

    def test_camp_policy(self):
        from dsloader import areaart, areastory
        rav = self.game == "wotr"
        ring, npc = (1317, 54) if rav else (1310, 105)
        actors = [dict(at=[200, 312, ring], rest="exposed"),
                  dict(at=[240, 312, npc], group="Hunters", mood="peaceful")]
        layout = dict(self.layout, actors=actors, objects=[
            [None, [200, 312, 0, 0, ring]], [None, [240, 312, 0, 0, npc]],
            [None, [280, 312, 0, 0, ring]]])

        def build(**policy):
            imp = areaart.Imports(self.stock)
            region, _ = self.stock.build(dict(layout, rest=policy), borrowed=imp)
            scripts = dict(self.stock.scripts)
            areas.doorway(scripts, layout)
            before = set(scripts)
            areastory.compile_story(imp, region, scripts)
            requests = [op.args[0][1] for k in scripts.keys()-before if k[0] == "GPL "
                        for op in gpl.decode(scripts[k], b"") if op.code == 0x22]
            rings = [r for r in areas.OBJECT.iter_unpack(region["ETAB", self.dst]) if abs(r[-1]) == ring]
            return sorted(requests), len(rings)

        self.assertEqual(build(allowed=False), ([], 0))
        self.assertEqual(build(chance=0), ([4], 1))
        self.assertEqual(build(chance=70, group="Hunters"), ([4, 18], 1))
        with self.assertRaisesRegex(ValueError, "group"):
            build(chance=10, group="Missing")
        actors[0]["rest"] = True
        self.assertEqual(build(allowed=False), ([], 1))
        self.assertEqual(build(chance=70, group="Hunters"), ([], 2))

    def test_key_door_lever_water_and_search(self):
        from dsloader import areaart, areastory, areaeditstory as ui
        rav = self.game == "wotr"
        door, lever, well, junk, gem = (2429, 1337, 2951, 1319, 950) if rav else (2191, 2243, 1332, 2029, 1347)
        placements, actors = [], []
        for x, obj, kind, text in [(8, door, "door", "if has @key"),
                                    (9, lever, "switch", "if count @key >= 1\nopen 8 10"),
                                    (10, well, "water", ""),
                                    (11, junk, "use", "if skill open locks\ngive @key\nmoney 10")]:
            node = ui.parse(text, False)
            self.assertEqual("\n".join(ui.instructions(node)), text)
            at = [16*x+8, 168, obj]
            actors.append(dict(at=at, **{kind: node}))
            placements.append([None, [*at[:2], 0, 0, obj]])
        layout = dict(self.layout, items={"key": dict(base=gem, name="Key", quest=True)},
                      actors=actors, objects=placements)

        def build():
            imports = areaart.Imports(self.stock)
            region, _ = self.stock.build(layout, borrowed=imports)
            scripts = dict(self.stock.scripts)
            areas.doorway(scripts, layout)
            areastory.compile_story(imports, region, scripts)
            return scripts

        scripts = build()
        ops = gpl.decode(scripts["MAS ", self.dst], b"")
        uses = {o.args[2][1] for o in ops if o.code == 0x6d}
        self.assertTrue({-20001, -20002, -20003} <= uses)
        leaf, = uses - {-20001, -20002, -20003}
        # A search's give counts the party's copies first and takes them back if any stayed out (a full pack).
        search = next(o.args[1][1] for o in ops if o.code == 0x6d and o.args[2][1] == -20003)
        found = gpl.decode(scripts["GPL ", search], b"")
        order = [o.code for o in gpl.walk(found)]
        self.assertTrue({0x33, 0x39, 0x5c, 0x0c} <= set(order), order)
        # The money comes only after the items are checked, so a retry with a full pack pays once.
        self.assertGreater(order.index(0x0c), order.index(0x5c))
        # One item given three times: each copy saves its own count, and the take-backs run last first.
        actors[3]["use"] = ui.parse("give @key\ngive @key\ngive @key", False)
        scripts = build()
        ops = gpl.decode(scripts["MAS ", self.dst], b"")
        search = next(o.args[1][1] for o in ops if o.code == 0x6d and o.args[2][1] == -20003)
        found = gpl.decode(scripts["GPL ", search], b"")
        locals_ = [n for kind, n in areastory.variables(found) if kind == 2]
        self.assertEqual(locals_, [4, 5, 6, 4, 5, 6, 6, 5, 4])
        # A message after the last item (an XP notice) waits for the items to fit; one before it doesn't.
        give, = ui.parse("give @key", False)["actions"]
        actors[3]["use"] = {"actions": [{"message": "Found."}, give, {"message": "Gained."}, {"xp": 10}]}
        scripts = build()
        ops = gpl.decode(scripts["MAS ", self.dst], b"")
        search = next(o.args[1][1] for o in ops if o.code == 0x6d and o.args[2][1] == -20003)
        found = list(gpl.walk(gpl.decode(scripts["GPL ", search], b"")))
        said = lambda text: next(i for i, o in enumerate(found) if o.code == 0x4f and text in str(o.args))
        codes = [o.code for o in found]
        self.assertLess(said("Found."), codes.index(0x39))
        self.assertGreater(said("Gained."), codes.index(0x5c))
        self.assertIn(-leaf, range(2401, 2949, 2) if rav else range(2051, 2200, 2))
        # The lever opens that exact leaf, state zero in both games.
        routine = next(o.args[1][1] for o in ops if o.code == 0x6d and o.args[2][1] == -20001)
        action, = [o for o in gpl.decode(scripts["GPL ", routine], b"") if o.code == gpl.DO_ACTION]
        self.assertEqual([n for _, n in action.args], [2, leaf, 0, 1])
        actors[1]["switch"] = ui.parse("open 10 10", False)
        with self.assertRaisesRegex(ValueError, "Door"):
            build()

    def test_merchant_price_is_local_and_cannot_sell_quest_items(self):
        from dsloader import areaart, areastory, dataitems
        npc, gem = (54, 950) if self.game == "wotr" else (105, 1347)
        stock = dict(name="Taint Cure", base=gem, value=10)
        actor = dict(at=[240, 300, npc], mood="merchant", shop=[dict(item="cure")], prices=[35])
        layout = dict(self.layout, actors=[actor], objects=[[None, [240, 300, 0, 0, npc]]],
                      items={"cure": stock})

        def build():
            imports = areaart.Imports(self.stock)
            region, _ = self.stock.build(layout, borrowed=imports)
            scripts = dict(self.stock.scripts)
            areas.doorway(scripts, layout)
            made = areastory.compile_story(imports, region, scripts)
            pack = [r.data for r in dataitems.records(made["RDFF", 20000])[0] if r.kind == 1]
            return pack[0][6:8], areastory.item(imports.chunks, 4600)[6:8]

        self.assertEqual(build(), (bytes([35, 0]), bytes([10, 0])))
        actor["prices"] = [9999]
        with self.assertRaises(ValueError):
            build()
        actor["prices"] = [35]
        stock["quest"] = True
        with self.assertRaisesRegex(ValueError, "sale price"):
            build()

    def test_ai_lists_and_private_settings(self):
        from dsloader import areasheet, dataitems
        rav = self.game == "wotr"
        sets = areasheet.power_sets(self.stock)
        self.assertEqual(len(sets["spell set"]), 13 if rav else 9)
        self.assertEqual(len(sets["psionic set"]), 9 if rav else 10)
        self.assertIn("Magic Missile", sets["spell set"][1])
        self.assertIn("Id Insinuation", sets["psionic set"][2 if rav else 1])
        records, _ = dataitems.records(self.stock.objects["RDFF", 54 if rav else 105])
        before = [r.data for r in records]
        changes = {"psionic set": 2, "spell set": 1, "psp": 40, "max psp": 42, "monster kind": 3}
        if rav:
            changes["damage resistance class"] = 2
        areasheet.apply(records, rav, changes)
        updated = areasheet.read(records, rav)
        self.assertEqual(changes, {k: updated[k] for k in changes})
        for i, rec in enumerate(records):
            touched = {j for j, pair in enumerate(zip(before[i], rec.data)) if pair[0] != pair[1]}
            allowed = ({2, 3, 14, 15} if rav else {2, 3, 22},
                       {12, 13, 56, 64} if rav else {12, 13, 62, 70})
            self.assertTrue(touched <= (allowed[i] if i < 2 else set()))
        for key, choices in sets.items():
            with self.assertRaises(ValueError):
                areasheet.apply(records, rav, {key: len(choices)})

    def test_rest_policy(self):
        from dsloader import areaart, areastory, areaeditstory as ui
        npc = 54 if self.game == "wotr" else 105
        layout = dict(self.layout, actors=[dict(at=[240, 300, npc], mood="peaceful", group="Raiders")],
                      objects=[[None, [240, 300, 0, 0, npc]]],
                      triggers=[dict(ui.parse("rest", False), rect=[8, 8, 1, 1])])

        def build(**policy):
            imports = areaart.Imports(self.stock)
            region, _ = self.stock.build(dict(layout, rest=policy), borrowed=imports)
            chunks = dict(self.stock.scripts)
            areas.doorway(chunks, layout)
            areastory.compile_story(imports, region, chunks)
            master = gpl.decode(chunks["MAS ", self.dst], b"")
            if policy.get("chance"):
                self.assertIn(0x65, {o.code for o in master})
            routine = next(o.args[5][1] for o in master if o.code == 0x6a and o.args[0][1] == 8)
            return gpl.decode(chunks["GPL ", routine], b"")

        self.assertFalse(any(o.code == 34 for o in build(allowed=False)))
        actions = [o.args for o in build(chance=25, group="Raiders") if o.code == 34]
        self.assertEqual([a[0][1] for a in actions], [18, 4])
        self.assertEqual([a[1] for a in actions[-1]], [4, gpl.PARTY, 8, 0])
        for policy in (dict(chance=101), dict(chance=1), dict(allowed=False, chance=1)):
            with self.assertRaises(ValueError):
                build(**policy)

    def test_locked_chest_fire_ring_and_healer(self):
        from dsloader import areaart, areastory, areaeditstory as ui, dataitems
        rav = self.game == "wotr"
        chest, gem, npc = (2201, 950, 54) if rav else (1063, 1347, 105)
        talk = ui.parse("Line Heal?\nAnswer end Yes.\nheal 5\nAnswer end No.", True)
        actors = [dict(at=[200, 300, chest], lock={"has": {"item": "key"}}, trap=True, loot=[gem]),
                  dict(at=[240, 300, gem], rest=True),
                  dict(at=[280, 300, npc], mood="talk", talk=talk)]
        layout = dict(self.layout, items={"key": dict(base=gem, name="Key", quest=True)},
                      actors=actors, objects=[[None, [*a["at"][:2], 0, 0, a["at"][2]]] for a in actors])
        imports = areaart.Imports(self.stock)
        region, _ = self.stock.build(layout, borrowed=imports)
        scripts = dict(self.stock.scripts)
        areas.doorway(scripts, layout)
        made = areastory.compile_story(imports, region, scripts)
        ring = 1317 if rav else -1310
        self.assertIn((240, 300, 0, 6 if rav else 14, ring),
                      areas.OBJECT.iter_unpack(region["ETAB", self.dst]))
        at = 20 if rav else 18
        self.assertEqual(areastory.item(made, 20000)[at:at+2],
                         areastory.item(self.stock.objects, chest)[at:at+2])
        self.assertFalse(dataitems.items_of(made["RDFF", 20000]))
        # The disarm roll is the party's best thief's, not the clicker's.
        rolls = [op.args[1] for key, data in scripts.items()
                 if key[0] == "GPL " and data is not self.stock.scripts.get(key)
                 for op in gpl.walk(gpl.decode(data, b""))
                 if op.code == gpl.DO_ACTION and op.args[0] == ("n", gpl.ACTION_SKILL) and op.args[2] == ("n", 2)]
        self.assertEqual(rolls, [("n", gpl.PARTY)])

    def test_a_locked_chest_says_what_was_in_it(self):
        from dsloader import areaart, areastory, kalzith
        chest, item = (2201, 603) if self.game == "wotr" else (1063, 1183)
        actor = dict(at=[200, 300, chest], lock={"skill": "open locks"}, loot=[item, {"item": "key"}])
        layout = dict(self.layout, items={"key": dict(base=item, name="Chest Key", quest=True)}, actors=[actor],
                      objects=[[None, [200, 300, 0, 0, chest]]])
        imports, said, say = areaart.Imports(self.stock), [], kalzith._Script.say
        region, _ = self.stock.build(layout, borrowed=imports)
        scripts = dict(self.stock.scripts)
        areas.doorway(scripts, layout)
        with patch.object(kalzith._Script, "say", lambda script, words, *a, **k: said.append(words) or say(script, words, *a, **k)):
            areastory.compile_story(imports, region, scripts)
        self.assertIn(f"You open the chest. Inside: {self.stock.names[item]}, Chest Key.", said)

    def test_friendly_gear_is_cosmetic(self):
        from dsloader import areaart, areastory, dataitems
        rav = self.game == "wotr"
        npc, base, weapon = (54, 813, 602) if rav else (105, 1033, 1019)
        gear = {"9": {"item": "grey"}}
        actor = dict(at=[240, 300, npc], mood="peaceful", gear=gear)
        layout = dict(self.layout, actors=[actor], objects=[[None, [240, 300, 0, 0, npc]]],
                      items={"grey": dict(name="Scale", base=base, worn="grey-scale")})

        def build():
            imports = areaart.Imports(self.stock)
            region, _ = self.stock.build(layout, borrowed=imports)
            scripts = dict(self.stock.scripts)
            areas.doorway(scripts, layout)
            edits = areastory.compile_story(imports, region, scripts)
            return edits, [r.data[:2] for r in dataitems.records(edits["RDFF", 20000])[0] if r.kind == 1]

        edits, pack = build()
        scale = (-4600).to_bytes(2, "little", signed=True)
        self.assertNotIn(scale, pack)
        self.assertNotEqual(self.stock.objects["OJFF", npc], edits["OJFF", 20000])
        actor.update(mood="talk", talk=[dict(text="Here.", answers=[
            dict(text="Thanks.", actions=[{"give": gear["9"]}])])])
        with self.assertRaisesRegex(ValueError, "give away"):
            build()
        del actor["talk"]
        actor.update(mood="merchant", shop=[gear["9"]])
        with self.assertRaisesRegex(ValueError, "sell their own"):
            build()
        del actor["shop"]
        actor["mood"] = "hostile"
        self.assertIn(scale, build()[1])
        gear.update({"3": weapon, "10": weapon})
        with self.assertRaisesRegex(ValueError, "two-handed"):
            build()
        gear.clear()
        gear["9"] = weapon
        with self.assertRaisesRegex(ValueError, "does not fit"):
            build()

    def test_stock_weapon_layers(self):
        from dsloader import areaart, areasheet
        rav = self.game == "wotr"
        if rav:
            self.stock.other_folder = os.getenv("DSUN_SL")
            if not self.stock.other_folder:
                self.skipTest("Wake outfit rendering needs both games")
        layers = areasheet.stock_layers(areaart.Imports(self.stock), self.stock.objects,
                                        {"3": 602 if rav else 1019}, 300, "Warrior")
        for combat, count in ((False, 15), (True, 14)):
            poses = [layers[combat, i] for i in range(count)]
            self.assertTrue(any(pixel for pose in poses for row in pose for pixel in row))

    def test_weapon_fits_narrow_pose(self):
        from dsloader import areasheet
        pose = [[None]*4 for _ in range(5)]
        areasheet.fit_layer(pose, [[None]*15 + [9]], 3)
        self.assertEqual(pose[2][3], 9)

    def test_door_pairing(self):
        from dsloader import areastory
        rav = self.game == "wotr"
        first, width = (2485, 29) if rav else (2191, 48)
        actors = [dict(at=[x+i*width, 762, first+i], door={})
                  for i in (1, 0) for x in (500, 900)]
        def numbers():
            return areastory.door_numbers(actors, self.stock.objects, rav)
        result = numbers()
        self.assertEqual(len(set(result.values())), 4)
        for x in (500, 900):
            self.assertEqual(result[x, 762, first]+1, result[x+width, 762, first+1])
        actors[0]["door"] = {"if": {"chance": 5}}
        with self.assertRaisesRegex(ValueError, "same lock"):
            numbers()
        actors[0]["at"][1] += 60
        with self.assertRaisesRegex(ValueError, "spacing"):
            numbers()

    def test_a_door_keeps_its_pair(self):
        """A second gate placed first in the list leaves the first gate's two numbers, and the switch that opens it,
        as a save knows them; a gate moved keeps its own; one taken away leaves its pair to no other kind of door."""
        from dsloader import areanumbers, areastory
        rav = self.game == "wotr"
        first, width = (2485, 29) if rav else (2191, 48)
        book = areanumbers.Book()

        def gate(x):
            return [dict(at=[x+i*width, 762, first+i], door={}) for i in (0, 1)]

        def numbers(*gates):
            mine = book.of(40)
            got = areastory.door_numbers([a for g in gates for a in g], self.stock.objects, rav, (), mine)
            mine.keep()
            return got
        old = numbers(gate(900))
        both = numbers(gate(500), gate(900))
        self.assertEqual({k: both[k] for k in old}, old)
        self.assertEqual(len(set(both.values())), 4)
        moved = numbers(gate(500), gate(1200))
        self.assertEqual([moved[1200+i*width, 762, first+i] for i in (0, 1)], list(old.values()))
        other = areastory.door_numbers(gate(900), self.stock.objects, rav, (), book.of(41))
        self.assertFalse(set(other.values()) & set(both.values()))  # (another map's)

    def test_doorway_on_a_map_with_the_loaders_own_scenes(self):
        # (Tyr's night feyrs run from past the end of its master script: a map entered from Tyr was left out)
        from dsloader import areahooks
        src = self.layout["door"]["from"]
        plain, longer = dict(self.stock.scripts), dict(self.stock.scripts)
        master = longer["MAS ", src]
        longer["MAS ", src] = master + areas._command(0x64, len(master) - 1)
        for scripts in (plain, longer):
            areas.doorway(scripts, self.layout)
        boxes = [[o.args for o in gpl.decode(scripts["MAS ", src], areahooks.fields(scripts)) if o.code == 0x6a]
                 for scripts in (plain, longer)]
        self.assertEqual(boxes[1][-1], boxes[0][-1])
        self.assertEqual(sorted(map(str, boxes[0])), sorted(map(str, boxes[1])))
        code = longer["MAS ", src]
        self.assertEqual(code[0], 0x64)  # (the script's first command is the jump to the doorway)

    def test_switch_targets_primary_from_right_leaf(self):
        from dsloader import areaart, areastory
        rav = self.game == "wotr"
        first, width, lever = (2485, 29, 1337) if rav else (2191, 48, 2243)
        right = 500 + width
        actors = [dict(at=[right, 762, first+1], door={}), dict(at=[500, 762, first], door={}),
                  dict(at=[400, 762, lever], switch={"actions": [{"open": [right//16, 47]}]})]
        layout = dict(self.layout, actors=actors,
                      objects=[[None, [x, y, 0, 0, n]] for x, y, n in (a["at"] for a in actors)])
        imports = areaart.Imports(self.stock)
        region, _ = self.stock.build(layout, borrowed=imports)
        scripts = dict(self.stock.scripts)
        areas.doorway(scripts, layout)
        made = areastory.compile_story(imports, region, scripts)
        primary = next(areastory.door_pairs(self.stock.objects, rav))
        self.assertIn(("RDFF", primary+1), made)
        uses = [o for o in gpl.decode(scripts["MAS ", self.dst], b"") if o.code == 0x6d]
        self.assertEqual({o.args[2][1] for o in uses}, {-primary, -primary-1, -20002})
        for use in uses:
            ops = gpl.decode(scripts["GPL ", use.args[1][1]], b"")
            targets = [o.args[1][1] for o in ops if o.code == gpl.DO_ACTION]
            self.assertEqual(set(targets), {-primary})

    def test_a_built_door_and_its_switch_keep_their_numbers(self):
        """As built: a second gate first in the list leaves both leaves of the first, and what its switch opens."""
        from dsloader import areaart, areanumbers, areastory
        rav = self.game == "wotr"
        first, width, lever = (2485, 29, 1337) if rav else (2191, 48, 2243)
        book = areanumbers.Book()

        def gate(x):
            return [dict(at=[x+i*width, 762, first+i], door={}) for i in (0, 1)]

        def build(gates):
            actors = [*gates, dict(at=[700, 762, lever], switch={"actions": [{"open": [900//16, 47]}]})]
            layout = dict(self.layout, actors=actors,
                          objects=[[None, [x, y, 0, 0, n]] for x, y, n in (a["at"] for a in actors)])
            imports = areaart.Imports(self.stock)
            imports.numbers = book.of(self.dst)
            region, _ = self.stock.build(layout, borrowed=imports)
            scripts = dict(self.stock.scripts)
            areas.doorway(scripts, layout)
            areastory.compile_story(imports, region, scripts)
            imports.numbers.keep()
            leaves = {r[0]: abs(r[4]) for r in areas.OBJECT.iter_unpack(region["ETAB", self.dst])
                      if r[1] == 762 and 900 <= r[0] <= 900+width}
            switch = [o.args[1][1] for o in gpl.decode(scripts["MAS ", self.dst], b"")
                      if o.code == 0x6d and abs(o.args[2][1]) >= 20000]
            opened = {o.args[1][1] for s in switch for o in gpl.decode(scripts["GPL ", s], b"") if o.code == gpl.DO_ACTION}
            return leaves, opened
        old = build(gate(900))
        self.assertEqual((len(old[0]), old[1]), (2, {-old[0][900]}))
        self.assertEqual(build(gate(500) + gate(900)), old)

    def test_stock_magic(self):
        from dsloader import areasheet, dataitems
        rav = self.game == "wotr"
        records, _ = dataitems.records(self.stock.objects["RDFF", 54 if rav else 105])
        fields = {"class 1": 18, "class 2": 0, "class 3": 0, "spell set": 3 if rav else 1}
        areasheet.apply(records, rav, fields, self.stock)
        values = areasheet.read(records, rav)
        self.assertEqual(fields, {key: values[key] for key in fields})
        with self.assertRaisesRegex(ValueError, "spell set"):
            areasheet.apply(records, rav, {"class 1": 1}, self.stock)

    def test_kit_choices_for_multiclass_groups(self):
        from dsloader import areasheet, dataitems
        rav = self.game == "wotr"
        for race, first, second, last in [(3, 1, 9, 1), (4, 9, 17, 2)]:
            with self.subTest(race=race):
                records, _ = dataitems.records(self.stock.objects["RDFF", 54 if rav else 105])
                fields = {"race": race, "class 1": first, "class 2": second, "class 3": 0, "spell set": 0}
                for kit in range(last + 1):
                    areasheet.apply(records, rav, dict(fields, kit=kit))
                    self.assertEqual(areasheet.read(records, rav)["kit"], kit)
                with self.assertRaisesRegex(ValueError, "kit .*unavailable"):
                    areasheet.apply(records, rav, dict(fields, kit=last+1))

    def test_dual_kit_order(self):
        from dsloader import areasheet, dataitems
        rav = self.game == "wotr"
        records, _ = dataitems.records(self.stock.objects["RDFF", 54 if rav else 105])
        fields = {"race": 1, "class 1": 9, "class 2": 11, "class 3": 12,
                  "kit": 3, "kit 2": 2, "kit 3": 1}
        areasheet.apply(records, rav, fields)
        at = areasheet.FIELDS["kit"].address(rav)
        self.assertEqual(records[1].data[at] & 63, 57)
        areasheet.apply(records, rav, {"kit 2": 1})
        self.assertEqual(records[1].data[at] & 63, 53)
        self.assertEqual(areasheet.read(records, rav)["kit"], 3)

    def test_named_item_sheet_and_placement(self):
        from dsloader import areaart, areastory, areasheet, dataitems
        rav = self.game == "wotr"
        base, gem, chest, foe = (813, 950, 2201, 54) if rav else (1033, 1347, 1063, 105)
        original = self.stock.objects["RDFF", foe]
        items = {"grey": dict(name="Grey's Scale", base=base, worn="grey-scale", icon="grey-scale",
                              bonus=2, weight=45),
                 "device": dict(name="Device", base=gem, icon="device", quest=True)}
        actors = [dict(at=[200, 300, chest], loot=[dict(item="grey")]),
                  dict(at=[240, 300, foe], mood="hostile", sheet={"name": "Foe", "max hp": 32, "hp": 32},
                       loot=[dict(item="device")])]
        layout = dict(self.layout, items=items, actors=actors,
                      objects=[[None, [*a["at"][:2], 0, 0, a["at"][2]]] for a in actors])

        def build():
            imports = areaart.Imports(self.stock)
            imports.numbers = areanumbers.Book({"6": {"item": {"record": 0}}, "7": {}}).of(7)
            region, _ = self.stock.build(layout, borrowed=imports)
            chunks = dict(self.stock.scripts)
            areas.doorway(chunks, layout)
            edits = areastory.compile_story(imports, region, chunks)
            return imports, edits

        imports, edits = build()
        self.assertEqual(imports.item_ids, {"grey": 4684, "device": 4683})
        self.assertEqual(actors[0]["loot"], [{"item": "grey"}])
        self.assertEqual(original, self.stock.objects["RDFF", foe])
        records, _ = dataitems.records(edits["RDFF", 20001])
        self.assertEqual(areasheet.read(records, rav)["hp"], 32)
        self.assertEqual(areasheet.read(records, rav)["name"], "Foe")
        before = records[0].data
        if rav:
            from dsloader import ravlog
            key, offset, high = "damage resistance class", ravlog.CREATURE_RESIST, 17
        else:
            key, offset, high = "monster kind", 0x16, 41
            self.assertNotIn("damage resistance class", areasheet.read(records, rav))
            with self.assertRaises(ValueError):
                areasheet.apply(records, rav, {"damage resistance class": 1})
        with self.assertRaises(ValueError):
            areasheet.apply(records, rav, {key: high + 1})
        areasheet.apply(records, rav, {key: high})
        self.assertEqual(records[0].data, before[:offset] + bytes([high]) + before[offset+1:])
        self.assertEqual(areasheet.read(records, rav)[key], high)
        device = areastory.item(imports.chunks, 4683)
        self.assertEqual(int.from_bytes(device[6:8], "little"), 9999)
        self.assertEqual(next(r.data[:2] for r in dataitems.records(edits["RDFF", 20000])[0][1:] if r.kind == 1),
                         (-4684).to_bytes(2, "little", signed=True))
        actors[1]["mood"] = "peaceful"
        with self.assertRaisesRegex(ValueError, "Friendly"):
            build()
        actors[1]["mood"] = "hostile"
        actors[1]["sheet"]["hp"] = 33
        with self.assertRaisesRegex(ValueError, "exceeds"):
            build()
        items["grey"]["weight"] = 65536
        with self.assertRaisesRegex(ValueError, "weight"):
            build()

    def setUp(self):
        folder = os.getenv("DSUN_" + self.game.upper())
        if not folder:
            self.skipTest("Needs the game's own folder")
        self.stock = areas.Stock(folder, self.game)
        # The editor's checks against a game with no layouts of its own: the Grey Isles' Act 1 in
        # areas/sl plays in every game (Daaki, 2026-12-20) and would hold its areas and quest words.
        empty = tempfile.TemporaryDirectory()
        self.addCleanup(empty.cleanup)
        layouts = patch.object(areas, "LAYOUTS", Path(empty.name))
        layouts.start()
        self.addCleanup(layouts.stop)
        self.layout = json.loads((EXAMPLES / self.example).read_text())
        self.src = self.layout["source"]
        self.dst = self.layout["area"]

    def isles_layout(self):
        from dsloader import isles
        additions = []
        for i, name in enumerate(isles.BASES):
            ref = isles.reference(self.stock, name)
            additions.append([None, [64+i*24, 112, 0, 0, ref]])
        return dict(self.layout, objects=additions)

    def test_isles_act_one_art(self):
        from dsloader import areaart, art, isles, islesart, nighttint, ravshine
        catalogue = islesart.catalogue(self.stock)
        rav = self.game == "wotr"
        cycled = ravshine.CYCLED if rav else nighttint.CYCLED
        names = (*isles.ART_BASES, *(n for n in islesart.ACT_TWO + islesart.OUTER + islesart.LANDSCAPE + islesart.LATER
                                     if n not in islesart.PAIRED))
        objects = [[None, [88 + 48*(i % 32), 88 + 64*(i // 32), 0, 0, catalogue.refs[catalogue.ids[name]]]]
                   for i, name in enumerate(names)]
        imports = areaart.Imports(self.stock)
        self.stock.build(dict(self.layout, objects=objects), borrowed=imports)
        for name in isles.ART_BASES:
            for part, count in (("base", 15), ("combat", 20 if name in isles.BLOWS else 11)):
                bank = isles.picture(name, part, rav)
                self.assertIn(bank, imports.chunks.values())
                anchors = isles.bank(name, rav)[part]
                self.assertEqual(len(anchors), count)
                for i, (x, y) in enumerate(anchors):
                    w, h, pixels = art.decode_frame(bank, i)
                    # (a bearer stands where the game stands the body it is drawn on: just under its last row; those on their
                    # own foot points may lunge or fly off them, but not by much)
                    off = 26 if name in isles.BLOWS else 0
                    self.assertTrue(-off <= x < w + off and 0 <= y < h + (name in isles.BEARERS) + off, (name, part, i))
                    colours = {p for row in pixels for p in row if p is not None}
                    # The game's own animated bodies go down to 9 colours a frame, its people to 12 (1610).
                    # Those drawn after the books have as many as Shattered Lands' finest, the reaper and the psurlon (36 to 47),
                    # or nearly: glass, wood and one bare arm need fewer. The sequel's palette has fewer of them.
                    least = (12 if rav else 20) if name in isles.BLOWS else 10
                    self.assertGreaterEqual(len(colours), least, (name, part, i))
                    if name == "survivor":  # (he tosses in 1, 2, 4 and 5; every other slot lies as the first)
                        same = (w, h, pixels) == art.decode_frame(bank, 0)
                        self.assertEqual(same, part == "combat" or i not in (1, 2, 4, 5), (part, i))
                    self.assertFalse(any(p in cycled for row in pixels for p in row))
                    if not rav:  # (these colours are each map's: a figure drawn with them turns magenta on the next one)
                        self.assertFalse(colours & {*range(80, 128), *range(224, 240)}, (name, part, i))
            ports = dict(self.stock.scripts) if rav else imports.chunks  # (Wake's faces take the frame of one of its own)
            face = isles.portrait(self.stock, ports, name)
            if name in isles.FACES or name == "heir":
                self.assertTrue(face)
                if not rav:
                    self.assertEqual(art.decode_frame(imports.chunks["PORT", face])[:2], (32, 32))
            else:
                self.assertEqual(face, 0)

    def test_isles_sheets_split_by_abilities(self):
        # Both engines share a sheet by its signed owner word: figures with other abilities need their own
        # (Codex's review on #1359, 2026-12-22).
        import struct
        from dsloader import areaart, dataitems, isles
        imports = areaart.Imports(self.stock)
        rav = self.game == "wotr"

        def owner(abilities):
            ref = dict(isles.reference(self.stock, "silt-spearman"), stats={"abilities": abilities})
            records, _ = dataitems.records(imports.chunks["RDFF", isles.build(imports, ref)])
            return struct.unpack_from("<h", records[1].data, 14 if rav else 16)[0]

        first = owner([17, 18, 18, 12, 16, 12])
        self.assertNotEqual(first, owner([12, 18, 18, 12, 16, 12]))
        self.assertEqual(first, owner([17, 18, 18, 12, 16, 12]))

    def test_isles_book_sheets(self):
        import struct
        from dsloader import areaart, areasheet, dataitems, isles, islesrules, sizes
        layout = self.isles_layout()
        imports = areaart.Imports(self.stock)
        region, art = self.stock.build(layout, borrowed=imports)
        rav = self.game == "wotr"
        identities = {}
        # (a figure built on a Shattered Lands creature takes a profile only to lose that creature's
        # defences: the silt spawn on the Dagolar slime, the silt runners on creatures of the game's; the people
        # drawn on game bodies, only to lose that body's class, race and spells; the meorty stands on one map, Shattered
        # Lands' own)
        self.assertEqual(set(isles.BASES), set(islesrules.PROFILES) -
                         {"silt-spawn", "silt-runner", "silt-spearman", "silt-leader", "wood-golem", "chief-giant",
                          "captain", "obsidian-golem", "jaguar", "white-jaguar", "braxat", "salt-trader", "survivor", "heir",
                          "heir-well", "survivor-well", "salt-guard", "cell-guard", "meorty", "court-guard",
                          "white-horror", "red-horror", "black-horror", "razorwing"})
        for n, ref in imports.refs.items():
            name = isles.key(ref)
            rules = isles.profile(ref)
            records, _ = dataitems.records(imports.chunks["RDFF", n])
            values = areasheet.read(records, rav)
            ident, = struct.unpack_from("<h", records[1].data, 14 if rav else 16)
            self.assertEqual(identities.setdefault(ident, rules), rules)
            self.assertEqual(values["max hp"], rules.hp)
            self.assertEqual(values["attacks x2"], sum(values[f"halves {i}"] for i in range(1, 4)))
            self.assertEqual(values["move"], rules.move)
            self.assertEqual(values["psp"], rules.psp)
            self.assertEqual((values["spell set"], values["psionic set"]),
                             (0, 0 if rav else rules.psionics))
            self.assertEqual(values["resistance"], rules.resistance)
            self.assertEqual(sizes.size(values["name"], values["race"]), rules.size)
            self.assertEqual(tuple(values[k] for k in values if k.startswith("save ")), rules.saves(rules.level))
            if name in ("doppelganger", "ruler", "erdlu"):
                self.assertEqual([values[k+" 3"] for k in ("halves", "dice", "sides", "bonus")], [2, 1, 4, 0])
        self.assertEqual(len(identities), 14)
        self.assertEqual(islesrules.FLOATER.psp, 90)
        self.assertEqual(islesrules.MASK.saves(6), (8, 10, 9, 9, 11))
        self.assertEqual(islesrules.GIANT.hp, 63)
        self.assertIsNone(isles.profile({"art": "ssi/giant"}))

    def test_lamp_keeper_and_hunter_scale(self):
        from dsloader import art, isles
        rav = self.game == "wotr"
        body = isles.picture("watcher", "base", rav)
        self.assertNotEqual(body, isles.picture("kivssan", "base", rav))
        self.assertIn(art.decode_frame(body)[1], range(21, 24))
        face = (isles.ROOT / ("wr" if rav else "sl") / "watcher" / "talk.chunk").read_bytes()
        w, h, pixels = art.decode_frame(face)
        self.assertEqual((w, h), (32, 32))
        if not rav:
            self.assertGreaterEqual(len({p for row in pixels for p in row if p}), 30)
        walker = isles.picture("wall-walker", "base", rav)
        for i in range(3):
            w, h, _ = art.decode_frame(walker, i)
            self.assertLessEqual(max(w, h), 54)  # (its legs' span: the book's stand far above its body and twice as wide)

    def test_isles_motion_advances_only_during_walks(self):
        import struct
        from dsloader import isles
        # In each group of eight SCMD slots the diagonal leads into
        # the next cardinal direction. One walk cycle crosses a tile.
        walks = {1: (0, -4), 7: (4, -4), 9: (4, 0), 15: (4, 4),
                 17: (0, 4), 23: (-4, 4), 25: (-4, 0), 31: (-4, -4)}
        for name, change in (("wall-walker", False), ("dirssa", True)):
            data = isles.motion(name, self.game == "wotr", change)
            offsets = struct.unpack_from("<36H", data)
            steps = list(struct.iter_unpack("<BBBbb3x", data[72:]))
            required = set(walks)
            if not change:
                required.update(range(4, 32, 8))
            for slot, start in enumerate(offsets):
                if slot and start in (0, 0xffff):
                    self.assertNotIn(slot, required)
                    continue
                with self.subTest(name=name, slot=slot):
                    cycle = []
                    for frame, speed, flags, x, y in steps[start:]:
                        self.assertEqual((x, y), walks.get(slot, (0, 0)))
                        if slot % 8 != 4 or name not in isles.BLOWS:  # (their blows have a pace of their own: test_idledrawn)
                            self.assertEqual(speed, 7 if slot in walks else 0)
                        if slot in walks:
                            self.assertEqual(bool(flags & 4), walks[slot][0] < 0)
                        cycle.append((bool(flags & 32), frame))
                        if flags & 2:
                            break
                    else:
                        self.fail("Unterminated animation")
                    if slot in walks:
                        self.assertEqual(len(cycle), 4)
                        self.assertEqual(len(set(cycle)), 4)
                    elif slot % 8 == 4:
                        facing = (1, 2, 0, 2)[slot // 8]
                        order = (11, 0, 12, 1, 2, 13) if name in isles.BLOWS else range(3)
                        self.assertEqual(cycle, [(True, facing*3 + i) for i in order] + [(False, facing)])

    def test_the_lying_throw_no_shadow(self):
        import struct
        from dsloader import art, isles
        rav = self.game == "wotr"
        for name in isles.LYING:
            for part in ("base", "combat"):
                bank = isles.picture(name, part, rav)
                drawn = isles.chunk(f"*/{name}/{part}.chunk", rav)
                self.assertEqual(len(bank), len(drawn))
                for i in range(struct.unpack_from("<H", bank, 4)[0]):
                    self.assertEqual(art.decode_frame(bank, i), art.decode_frame(drawn, i))
                    pos, listed = struct.unpack_from("<I", bank, 6 + 4*i)[0] + 4, []
                    while bank[pos] != 0xFF:
                        listed.append(bank[pos])
                        pos += 1
                        while True:
                            flags, size = bank[pos + 1], bank[pos + 3]
                            pos += 4 + size
                            if flags & 0x80:
                                break
                    self.assertEqual(listed[-1], min(listed))  # (the shadow's feet: FEET_ROW)
                    self.assertEqual(listed[:-1], sorted(listed[:-1]))

    def test_the_sick_toss_in_bed(self):
        import struct
        from dsloader import isles
        rav = self.game == "wotr"
        self.assertEqual(set(isles.RESTLESS), {"heir", "survivor"})
        for name in isles.RESTLESS:
            data = isles.motion(name, rav)
            slots = struct.unpack_from("<36H", data)
            self.assertEqual(slots, (0, *[0xFFFF if rav else 0]*35))  # (as each game's own sleepers)
            steps = [data[k:k+8] for k in range(72, len(data), 8)]
            self.assertEqual([tuple(step[:2]) for step in steps[:-1]], list(isles.TOSSING))
            self.assertEqual([step[2] for step in steps], [0]*(len(steps)-1) + [1])  # (over and over)
            self.assertEqual({step[3:5] for step in steps}, {b"\0\0"})  # (they never leave the bed)

    def test_wall_walker_motion(self):
        from dsloader import art, isles
        for part, count in (("base", 15), ("combat", 20), ("idle", 21)):
            bank = isles.picture("wall-walker", part, self.game == "wotr")
            points = isles.bank("wall-walker")[part]
            self.assertEqual(len(points), count)
            poses = set()
            for i, (x, y) in enumerate(points):
                width, height, rows = art.decode_frame(bank, i)
                self.assertTrue(0 <= x < width and 0 <= y < height + 12)  # (one point for a figure in all its poses)
                pixels = {(u-x, v-y): c for v, row in enumerate(rows)
                          for u, c in enumerate(row) if c is not None}
                self.assertTrue(pixels)
                poses.add(frozenset(pixels.items()))
            self.assertEqual(len(poses), count)

    def test_isles_banks_and_reveals(self):
        import struct
        from dsloader import areaart, areastory, dataitems, isles
        layout = self.isles_layout()
        layout["actors"] = []
        for _, (x, y, _, _, ref) in layout["objects"]:
            name = isles.key(ref)
            if "change" in isles.bank(name):
                layout["actors"].append(dict(at=[x, y, ref], group="masks", mood="peaceful"))
        self.assertEqual(len(layout["actors"]), 9)
        actor = next(a for a in layout["actors"] if isles.key(a["at"][2]) == "dirssa")
        actor.update(mood="talk", talk=[dict(text="Ready?", answers=[
            dict(text="Yes", actions=[dict(reveal="self")])])])
        layout["triggers"] = [dict(rect=[10, 20, 1, 1], actions=[dict(reveal="masks")])]
        imports = areaart.Imports(self.stock)
        region, _ = self.stock.build(layout, borrowed=imports)
        scripts = dict(self.stock.scripts)
        areas.doorway(scripts, layout)
        areastory.compile_story(imports, region, scripts)
        self.assertEqual(len(imports.refs), 19)
        chunks = imports.chunks
        for n, ref in imports.refs.items():
            name = isles.key(ref)
            records, _ = dataitems.records(chunks["RDFF", n])
            self.assertEqual(records[0].kind, 2)
            self.assertIn(name.title().encode(), records[0].data)
            pic, = struct.unpack_from("<H", chunks["OJFF", n], 12)
            self.assertEqual(chunks["BMP ", pic], isles.picture(name, "base", self.game == "wotr"))
            combat = ("BMP ", pic+1) if self.game == "sl" else ("CBMP", pic)
            self.assertEqual(chunks[combat], isles.picture(name, "combat", self.game == "wotr"))
            self.assertIn(("SCMD", pic), chunks)
        entries = [e[1:] for e in kalzith.ENTRY.iter_unpack(scripts[kalzith.ENTRIES])]
        mas = gpl.decode(scripts["MAS ", self.dst], b"")
        for code, arg, count in ((0x6e, 1, 1), (0x6a, 5, 9)):
            hook = [op for op in mas if op.code == code][-1]
            script = hook.args[arg][1]
            ops = gpl.decode(scripts["GPL ", script], b"")
            if code == 0x6e:
                port = next(op.args[0][1] for op in ops if op.code == 0x54)
                self.assertIn(("PORT", port), scripts)
            self.assertEqual(sum(op.code == 0x3c for op in ops), count)
            callback = next(op.args[1][1] for op in ops if op.code == 0x6f)
            self.assertNotEqual(script, callback)
            self.assertIn((1, callback), entries)
            finish = gpl.decode(scripts["GPL ", callback], b"")
            self.assertEqual(sum(op.code == 0x08 for op in finish), count)
            self.assertIn(0x35, [op.code for op in finish])

    def test_rock_crest_variation(self):
        for bank, tile in [("market", 26), ("tribe", 37), ("shore", 65)]:
            if self.game != "sl":
                continue
            edits = [[x, 6, {"art": "grey-isles/" + bank, "tile": tile}] for x in range(6)]
            layout = dict(self.layout, tiles=edits, grid=[], objects=[])
            region, _ = self.stock.build(layout)
            row = region["RMAP", self.dst][6*128:6*128+6]
            self.assertEqual(row, row[:2] * 3)
            self.assertNotEqual(region["TILE", row[0]], region["TILE", row[1]])
            plain, _ = self.stock.build(dict(layout, tiles=[]))
            self.assertEqual(region["GMAP", self.dst], plain["GMAP", self.dst])

    def test_isles_tiles_and_props(self):
        from dsloader import areaart, art, islesart, worldlights
        import struct
        layout = dict(self.layout, tiles=[], objects=[], grid=[])
        for name in islesart.SETS:
            donor = islesart.DONORS[name]
            numbers = islesart.tile_numbers(self.game, donor)
            self.assertGreaterEqual(len(numbers), 20)
            for t in numbers:
                layout["tiles"] = [[0, 0, dict(art="grey-isles/" + name, tile=t)]]
                region, extra = self.stock.build(layout)
                palette = (extra if self.game == "sl" else region)["PAL ", self.dst]
                tile = region[self.stock.ground, self.dst][0]
                self.assertGreater(tile, 0)
                chunk = region["TILE", tile]
                self.assertEqual(chunk, self.stock.tile(donor, t, palette))
                self.assertEqual(art.decode_frame(chunk)[:2], (16, 16))
        for i, n in enumerate(islesart.SCENERY):
            layout["objects"].append([None, [48*i+8, 88, 0, 0, {"art": "grey-isles/"+n}]])
        previous = None
        for _ in range(2):
            imports = areaart.Imports(self.stock, previous)
            region, _ = self.stock.build(layout, borrowed=imports)
            if previous is None:
                # Also exercise reusing the lit pictures across multiple areas.
                previous = {**self.stock.objects, **imports.chunks}
            rules = worldlights.SL if self.game == "sl" else worldlights.RAV
            for obj, ref in imports.refs.items():
                name = islesart.scenery(ref)
                pic, = struct.unpack_from("<H", imports.chunks["OJFF", obj], 12)
                self.assertEqual(pic in rules, name.startswith("lit-"))
                self.assertIn(("BMP ", pic), imports.chunks)
                if name != "cleared":
                    self.assertEqual(region["GMAP", self.dst][areas.square(3*islesart.SCENERY.index(name), 5)], 64)

    def test_isles_talk_and_ruler(self):
        from dsloader import areaart, areastory, isles
        ref = isles.reference(self.stock, "dirssa")
        ports = (34, 89, 90, 111) if self.game == "sl" else (9, 13, 38, 53, 78, 85, 114, 148, 171, 172, 174)
        for face in (*isles.EXTRA_FACES, *ports):
            actor = dict(at=[64, 112, ref], mood="talk", face=face,
                         talk=[dict(text="Enough.", actions=[{"reveal-ruler": "self"}])])
            layout = dict(self.layout, actors=[actor], objects=[[None, [64, 112, 0, 0, ref]]])
            imports = areaart.Imports(self.stock)
            region, _ = self.stock.build(layout, borrowed=imports)
            scripts = dict(self.stock.scripts)
            areas.doorway(scripts, layout)
            areastory.compile_story(imports, region, scripts)
            self.assertIn(isles.picture("ruler", "base", self.game == "wotr"), imports.chunks.values())
            hook = [op for op in gpl.decode(scripts["MAS ", self.dst], b"") if op.code == 0x6e][-1]
            ops = gpl.decode(scripts["GPL ", hook.args[1][1]], b"")
            port = next(op.args[0][1] for op in ops if op.code == 0x54)
            self.assertIn(("PORT", port), scripts)
            if isinstance(face, int):
                self.assertEqual(port, face)

    def test_isles_edit_and_save(self):
        import struct
        import tkinter as tk
        from types import SimpleNamespace
        from dsloader import areaart, areaeditnames, dataitems, editor, game, isles
        window = self.editor_window()
        window.switch("Objects")
        window.art_source("isles")
        window.brush.set("Dirssa")
        window.find()
        window.press(SimpleNamespace(x=4, y=4))
        window.properties()
        dialog = window.root.grab_current()

        def widgets(parent):
            for widget in parent.winfo_children():
                yield widget
                yield from widgets(widget)

        entries = [w for w in widgets(dialog) if isinstance(w, tk.Entry)]
        for w, text in zip(entries, ("Harbour master", "99", "47", "-2", "13", "4",
                                     "2", "6", "3", "575", "1")):
            if isinstance(w, areaeditnames.Pick):
                w.set(text)
                continue
            w.delete(0, "end")
            w.insert(0, text)
        next(w for w in widgets(dialog) if isinstance(w, tk.Button) and w["text"] == "Apply").invoke()
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            path = Path(tmp, self.game, "isles.json")
            with patch.object(editor.filedialog, "asksaveasfilename", return_value=str(path)):
                window.save()
            layout = json.loads(path.read_text())
        ref = layout["objects"][-1][-1][-1]
        stats = dict(name="Harbour master", level=30, hp=47, ac=-2, thac0=13,
                     attacks=4, dice=2, sides=6, bonus=3, xp=575, side=1)
        self.assertEqual(ref, dict(isles.reference(self.stock, "dirssa"), stats=stats))
        imports = areaart.Imports(self.stock)
        self.stock.build(layout, borrowed=imports)
        n, = imports.refs
        (c, s), _ = dataitems.records(imports.chunks["RDFF", n])
        self.assertEqual(struct.unpack_from("<h", c.data)[0], 47)
        self.assertEqual(struct.unpack_from("<I", s.data, game.SHEET_XP_VALUE)[0], 575)
        self.assertIn(b"Harbour master", c.data)
        creature = ravager.creature_field if self.game == "wotr" else int
        sheet = ravager.sheet_field if self.game == "wotr" else int
        self.assertEqual(c.data[creature(game.CREATURE_THAC0)], 13)
        self.assertEqual(c.data[creature(game.CREATURE_SIDE)], 1)
        for offset, expected in ((game.SHEET_LEVELS, 30), (game.SHEET_BASE_AC, 254),
                                 (game.SHEET_ATTACKS, 4), (game.SHEET_NATURAL_HALVES, 4),
                                 (game.SHEET_NATURAL_COUNT, 2), (game.SHEET_NATURAL_SIDES, 6),
                                 (game.SHEET_NATURAL_BONUS, 3)):
            self.assertEqual(s.data[sheet(offset)], expected)

    def test_missing_isles_art_is_left_out(self):
        from dsloader import icons, isles
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            folder = dos / self.game
            folder.mkdir()
            (folder / "lost.json").write_text(json.dumps(self.isles_layout()))
            rav = self.game == "wotr"
            scripts = dos / (ravager.SCRIPT_COPY if rav else "GPLDATA.GFF")
            scripts.write_bytes(self.stock.files["GPLDATA.GFF"].read_bytes())
            objects = dos / (ravager.OBJECTS_COPY if rav else icons.OBJECTS_FILE)
            objects.write_bytes(self.stock.files[ravager.OBJECTS_FILE if rav else icons.OBJECTS_FILE].read_bytes())
            with patch.object(isles, "ROOT", dos / "missing"):
                self.assertIsNone(areas.install(self.stock.folder, dos, self.game))
            self.assertIn("lost.json", str(areas.LEFT_OUT))
            self.assertFalse((dos / self.stock.filename(self.dst, True)).exists())
            self.assertIsNone(areas.install(self.stock.folder, dos, self.game))
            self.assertFalse(areas.LEFT_OUT)
            self.assertTrue((dos / self.stock.filename(self.dst, True)).is_file())

    def test_every_stock_script_round_trips(self):
        scripts, fields = gpl.load_scripts(self.stock.files["GPLDATA.GFF"].read_bytes())
        for key, data in scripts.items():
            with self.subTest(script=key):
                self.assertEqual(gpl.encode(gpl.decode(data, fields)), data)

    def story(self):
        return json.loads((EXAMPLES / "stories" / self.example).read_text())

    def test_script_flag_scan(self):
        from dsloader import areastory
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "GPLDATA.GFF")
            raw = self.stock.files[path.name].read_bytes()
            chunks = dict(self.stock.scripts)
            first, second = areastory.pool(self.stock)[:2]
            for tag, n, flag in (("MAS ", self.src, first), ("GPL ", 1, second)):
                op = (0x16, [("n", 1), ("var", 7, flag)])
                chunks[tag, n] = gpl.encode_op(op) + chunks[tag, n]
            path.write_bytes(gff.write_gff(raw, chunks))
            available = areastory.pool(areas.Stock(folder, self.game))
            self.assertTrue(available)
            self.assertFalse({first, second} & set(available))

    def test_flag_capacity_and_clashes(self):
        from dsloader import areastory
        first = areastory.pool(self.stock)[0]
        free = areastory.free_flags(self.stock, {})
        self.assertEqual(len(free), 704 + 320 if self.game == "sl" else 432 + 32)
        packed = {"number": first, "bit": 15}
        for a, b in ((first, first), (packed, first), (first, packed), (packed, packed)):
            with self.assertRaisesRegex(ValueError, "old"):
                areastory.validate_flags(self.stock, {"old": a, "new": b}, {})
            used = {first: "other.json"}
            with self.assertRaisesRegex(ValueError, "other.json"):
                areastory.validate_flags(self.stock, {"new": b}, used)
        old = areastory.validate_flags(self.stock, {"legacy": first}, {})
        self.assertEqual(areastory.free_flags(self.stock, old), [flag for flag in free if flag[0] != first])
        with self.assertRaisesRegex(ValueError, "other.json"):
            areastory.validate_flags(self.stock, {"new": dict(packed, bit=1)}, used)
        self.assertEqual(free[16], (areastory.places(self.stock)[1], 0))
        full = {str(i): {"number": word, "bit": bit} for i, (word, bit) in enumerate(free)}
        used = areastory.validate_flags(self.stock, full, {})
        self.assertFalse(areastory.free_flags(self.stock, used))
        del used[first, 5]
        self.assertEqual(areastory.free_flags(self.stock, used), [(first, 5)])
        for bad in (-1, 16, 0.5, True, "0", None):
            with self.assertRaises(ValueError):
                areastory.validate_flags(self.stock, {"bad": dict(packed, bit=bad)}, {})
        for word in areastory.LOADER_WORDS[self.game] | {False, 0, 200, "147"}:
            with self.assertRaises(ValueError):
                areastory.validate_flags(self.stock, {"bad": dict(packed, word=word)}, {})

    def test_long_numbers_hold_flags_alone(self):
        """The scripts' long numbers that no script uses: each half 16 flags, or both for one counter or whole flag."""
        from dsloader import areastory
        free = {"sl": range(7, 17), "wotr": [16]}[self.game]
        halves = [n for n in areastory.places(self.stock) if n >= 200]
        self.assertEqual(halves, [200 + 2*n + half for n in free for half in (0, 1)])
        # 17 is the druid's (shapeshift.LONG, 2026-12-26). Nothing could have it already: neither game's scripts use it,
        # maps got the long numbers after 2.21.7, the last release, and none of ours holds one of the Loader's.
        words = set(areanumbers.shipped_words(self.game)) | set(areastory.reservations(self.game, staged=True))
        self.assertTrue(words.isdisjoint(200 + 2*n + half for n in areastory.LOADER_LONGS[self.game] for half in (0, 1)))
        flag = {"number": halves[1], "bit": 15}
        words = areastory.pool(self.stock)
        other = halves[2:4] or words[:1]  # (the sequel has one long number free: a word there)
        areastory.validate_flags(self.stock, {"Seen": flag}, {halves[0]: "other.json"}, {"Finds 0": other[0]})
        for flags, counters in (({"Seen": halves[1]}, {}), ({}, {"Sheep": halves[1]}), ({"Seen": dict(flag, number=halves[0]-1)}, {})):
            with self.assertRaisesRegex(ValueError, "Invalid quest number"):
                areastory.validate_flags(self.stock, flags, {}, counters)
        with self.assertRaisesRegex(ValueError, "other.json"):
            areastory.validate_flags(self.stock, {"Seen": flag}, {halves[1]: "other.json"})
        # A counter has both halves to itself.
        claims = areastory.validate_flags(self.stock, {"Seen": other[0]}, {}, {"Sheep": halves[0]})
        self.assertEqual({word for word, _ in claims}, {*halves[:2], *other})
        for flags, taken in (({"Seen": flag}, {}), ({}, {halves[1]: "other.json (Seen)"})):
            with self.assertRaisesRegex(ValueError, "already used by"):
                areastory.validate_flags(self.stock, flags, taken, {"Sheep": halves[0]})
        # Counters take the words first, then the long numbers from the last, away from the flags.
        self.assertEqual(areastory.free_counters(self.stock, {}, {}), words + halves[-2::-2])
        taken = dict.fromkeys([*words, halves[-1]], "other.json")
        self.assertEqual(areastory.free_counters(self.stock, taken, {}), halves[-4::-2] if self.game == "sl" else [])

    def test_words_the_shipped_maps_took_for_themselves_are_taken(self):
        """Their layouts don't name them, so the editor offered them (2026-12-23)."""
        from dsloader import areastory
        words = areanumbers.shipped_words(self.game)
        taken = areastory.reservations(self.game, staged=False)
        self.assertLessEqual(words.keys(), taken.keys())
        for word, (file, part) in words.items():
            self.assertNotIn(word, areastory.free_counters(self.stock, taken, {}))
            theirs = areastory.reservations(self.game, areas.LAYOUTS / self.game / file, staged=False)
            self.assertNotIn(f"{file} ({part})", theirs.values())

    def test_automatic_counters_in_long_numbers(self):
        """With no word left, a group's death counter has a long number to itself, and no other map gets a half of it."""
        from dsloader import areastory
        layout = {"version": 1, "game": self.game, "area": self.dst, "source": self.src}
        book = areanumbers.Book()
        def story(area, taken):
            made = areastory.Story(self.stock, dict(layout, area=area), dict(self.stock.scripts), None, taken)
            made.numbers = book.of(area)
            return made
        halves = [n for n in areastory.places(self.stock) if n >= 200]
        full = dict.fromkeys(areastory.pool(self.stock), "other.json")
        first = story(900, full)
        self.assertEqual(first.automatic("Deaths: Raiders"), halves[-2])
        if self.game == "sl":
            self.assertEqual(first.automatic("Finds 0"), halves[0])
        first.numbers.keep()
        second = story(901, full)
        if self.game == "sl":
            self.assertEqual(second.automatic("Deaths: Raiders"), halves[-4])
            self.assertEqual(second.automatic("Finds 0"), halves[1])
        else:  # (one long number in all, and it is the first map's)
            for name in ("Deaths: Raiders", "Finds 0"):
                with self.assertRaisesRegex(ValueError, "No whole number left"):
                    second.automatic(name)
        again = story(900, full)
        if self.game == "sl":
            self.assertEqual(again.automatic("Finds 0"), halves[0])
        self.assertEqual(again.automatic("Deaths: Raiders"), halves[-2])
        script = kalzith._Script()
        first.change_count(script, "add", "Deaths: Raiders", 1)
        self.assertEqual({kind for kind, n in areastory.variables(gpl.decode(script.bytes(end=False), b"")) if n == (halves[-2]-200)//2}, {10})

    def test_a_flag_in_a_long_number_touches_no_other(self):
        """Each bit set, cleared and tested, as the game does its sums: in 32 bits, a word's sign carried up."""
        from dsloader import areastory
        def value(term, held):
            if isinstance(term, tuple) and term[0] == "var":
                return held
            return term[1]
        long = {"sl": 7, "wotr": 16}[self.game]
        for word, kind, wide in ((areastory.pool(self.stock)[0], 7, 16), (200 + 2*long, 10, 32), (201 + 2*long, 10, 32)):
            for bit in range(16):
                at = bit + (16 if word == 201 + 2*long else 0)
                for on in (True, False):
                    with self.subTest(word=word, bit=bit, on=on):
                        script = kalzith._Script()
                        areastory.set_bit(script, word, bit, on)
                        op, = gpl.decode(script.bytes(end=False), b"")
                        (what, terms), dest = op.args
                        self.assertEqual((op.code, what, dest), (0x16, "expr", ("var", kind, long if kind == 10 else word)))
                        held = 0 if on else -1
                        mask = value(terms[2], held)
                        made = held | mask if terms[1] == "|" else held & mask
                        everything = (1 << wide) - 1
                        self.assertEqual(made & everything, 1 << at if on else everything ^ (1 << at))
                        test = areastory.bit_is(word, bit, on)
                        self.assertEqual((test[1], test[5]), (("var", 0x80 | kind, dest[2]), "!=" if on else "=="))
                        self.assertEqual(test[3][1] & everything, 1 << at)

    def test_flag_operations(self):
        from dsloader import areastory
        layout = json.loads((EXAMPLES / "flags" / self.example).read_text())
        legacy = layout["flags"]["The watch"]
        word = layout["flags"]["Gate"]["number"]
        read, write = ("var", 0x87, word), ("var", 7, word)
        for bit in range(16):
            layout["flags"]["Beacon"]["bit"] = bit
            layout["flags"]["Gate"]["bit"] = (bit + 1) % 16
            region, _ = self.stock.build(layout)
            chunks = dict(self.stock.scripts)
            areas.doorway(chunks, layout)
            story = areastory.Story(self.stock, layout, chunks)
            story.build(region, self.stock.objects)
            ops = [op for tag, n in chunks.keys() - self.stock.scripts.keys() if tag == "GPL "
                   for op in gpl.decode(chunks[tag, n], b"")]
            stores = [op.args for op in ops if op.code == 0x16]
            self.assertIn([("n", 1), ("var", 7, legacy)], stores)
            mask = int.from_bytes((1 << bit).to_bytes(2, "little"), "little", signed=True)
            for operator, operand in (("|", mask), ("&", ~mask)):
                self.assertIn([("expr", [read, operator, ("n", operand)]), write], stores)
            replies = next(op.args[0]["replies"] for op in ops if op.code == 0x48)
            self.assertEqual(replies[4]["if"], ("expr", [("var", 0x87, legacy), "==", ("n", 1)]))
            for index, test in ((1, "!="), (2, "==")):
                self.assertEqual(replies[index]["if"], ("expr", [
                    "(", read, "&", ("n", mask), ")", test, ("n", 0)]))

    def test_editor_packs_and_reserves(self):
        from dsloader import areaeditstory, areastory, editor
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            folder = Path(tmp, self.game)
            folder.mkdir()
            first = areastory.pool(self.stock)[0]
            self.layout["flags"] = {"old": first}
            second, third = areastory.places(self.stock)[:2]
            other = folder / "other.json"
            reserved = {"number": second, "bit": 1}
            other.write_text(json.dumps(dict(self.layout, area=max(areas.FREE[self.game]),
                                             flags={"taken": reserved})))
            window = self.editor_window()
            window.path = folder / self.example
            page = areaeditstory.StoryDialog(window, (ValueError,))
            page.switch(page.flags)
            for name in ("Beacon", "Gate"):
                entry = page.body.winfo_children()[-1].winfo_children()[0]
                entry.insert(0, name)
                entry.focus_force()
                page.window.update()
                entry.event_generate("<Return>")
            page.apply()
            window.save()
            saved = json.loads(window.path.read_text())
            self.assertEqual(saved["flags"], {"old": first, "Beacon": {"number": third, "bit": 0},
                                             "Gate": {"number": third, "bit": 1}})
            window.layout["flags"]["Gate"] = dict(reserved, bit=0)
            with patch.object(editor.messagebox, "askyesno", return_value=False) as ask:  # (no free numbers wanted)
                window.save()
            self.assertIn("a quest flag or counter", ask.call_args.args[1])
            self.assertEqual(json.loads(window.path.read_text()), saved)

    def watch(self):
        return json.loads((EXAMPLES / "stories" / self.example.replace(".json", "-watch.json")).read_text())

    def test_quest_language(self):
        from dsloader import areastory, areaeditstory as ui, scriptchecks
        layout = self.watch()
        talk = layout["actors"][0]["talk"]
        self.assertEqual(ui.parse(ui.conversation(talk), True), talk)
        legacy = {"if": "Has a blade"}
        self.assertEqual(ui.parse("\n".join(ui.instructions(legacy)), False), legacy)
        first, second, third = areastory.pool(self.stock)[:3]
        del layout["counters"]["Deaths: Raiders"]
        from dsloader import areaart
        imports = areaart.Imports(self.stock)
        region, _ = self.stock.build(layout, borrowed=imports)
        chunks = dict(self.stock.scripts)
        areas.doorway(chunks, layout)
        areastory.compile_story(imports, region, chunks)
        layout["counters"] = imports.layout["counters"]
        self.assertEqual(layout["counters"]["Deaths: Raiders"], third)
        with self.assertRaisesRegex(ValueError, "Duty"):
            areastory.validate_flags(self.stock, layout["flags"], {}, {"Conflict": first})
        story = areastory.Story(self.stock, layout, {})
        story.groups["Raiders"] = [20000]
        story.objects = self.stock.objects
        rav = self.game == "wotr"

        def decoded(instructions, trigger=False):
            node = ui.parse(instructions, False)
            self.assertEqual(ui.parse("\n".join(ui.instructions(node)), False), node)
            encoded = gpl.encode_op((0x18, [story.condition(node, trigger)]))
            op, = gpl.decode(encoded, b"")
            self.assertEqual(gpl.encode_op(op), encoded)
            return op.args[0][1]

        for op in areastory.COMPARISONS:
            self.assertEqual(decoded(f"if count Blades {op} 3"), [("var", 135, second), op, ("n", 3)])
        self.assertEqual(decoded("if dead Raiders"), [("var", 135, third), ">=", ("n", 1)])
        self.assertEqual(decoded("if race Elf"), [("field", 0x8025, [15, 41] if rav else [71, 20]), "==", ("n", 3)])
        self.assertEqual(decoded("if class Ranger")[1:4],
                         [("field", 0x8025, [15, 40] if rav else [71, 17]), "&", ("n", 512)])
        carried = decoded("if has 615" if rav else "if has 1011")[1][1]
        self.assertEqual(carried.code, 0x33)
        self.assertEqual(carried.args, [("n", gpl.PARTY), 16, 18, [(0, 4, ("n", -615))]] if rav else
                         [("n", gpl.PARTY), 77, 80, [(72, 4, ("n", -1011))]])
        self.assertEqual(ui.parse("unless has sl/1011", False),
                         {"unless": {"has": {"game": "sl", "object": 1011}}})
        chance = decoded("if chance 25")
        self.assertEqual((chance[1][1].code, chance[1][1].args, chance[-2:]), (82, [("n", 99)], ["<", ("n", 25)]))
        for i, ability in enumerate(gpl.ABILITIES):
            term = decoded(f"if check {ability} 15 +2", trigger=True)
            self.assertEqual(term[1:4], [("field", 0, [(26 if rav else 23)+i]), ">=", ("n", 15)])
        if not rav:
            test = decoded("if check STR 15")
            self.assertFalse(scriptchecks.evaluate(test, 0, 14))
            self.assertTrue(scriptchecks.evaluate(test, 16, 17))
            self.assertFalse(scriptchecks.evaluate(test, 17, 17))
            log = scriptchecks.describe(scriptchecks.Check("test", 19, 0, test), 16, 17, "Kara")
            self.assertIn("d20 = 17", log[0])
            self.assertIn("minimum 15", log[0])
        self.assertEqual(decoded("if Duty\nif count Blades >= 3\nunless Ready").count("and"), 2)
        script = kalzith._Script()
        story.actions(script, ui.parse("add Blades 2\nsub Blades 1\nsetcount Blades 0", False))
        stores = [op.args[0] for op in gpl.decode(script.bytes(), b"") if op.code == 0x16]
        self.assertEqual(stores, [("expr", [("var", 135, second), "+", ("n", 2)]), ("n", 32767),
                                  ("expr", [("var", 135, second), "-", ("n", 1)]), ("n", 0), ("n", 0)])
        # A when branch: its own test, then its actions or its else (the tunnel's lamp count).
        branch = "when if count Blades == 1\n  setcount Blades 2\nelse\n  setcount Blades 0\nend"
        node = ui.parse(branch, False)
        self.assertEqual(node, {"actions": [{"when": {"if": {"count": ["Blades", "==", 1]},
                                                      "actions": [{"setcount": ["Blades", 2]}],
                                                      "else": [{"setcount": ["Blades", 0]}]}}]})
        self.assertEqual(ui.parse("\n".join(ui.instructions(node)), False), node)
        script = kalzith._Script()
        story.actions(script, node)
        ops = gpl.decode(script.bytes(), b"")
        self.assertEqual([op.code for op in ops if op.code in (0x16, 0x18, 0x3E, 0x3F)],
                         [0x18, 0x3E, 0x16, 0x3F, 0x16])
        self.assertEqual([op.args[0] for op in ops if op.code == 0x16], [("n", 2), ("n", 0)])
        for bad, message in (("when\nend", "if or unless"), ("when if Duty\n  give 1011\nend", "outside a when"),
                             ("when if Duty", "end"), ("else", "inside a when")):
            with self.assertRaisesRegex(ValueError, message):
                story.actions(kalzith._Script(), ui.parse(bad, False))

    def test_each_message_starts_with_a_clear_window(self):
        """The lines of the message before still counted, so a second one was cut in two, or an award asked for a
        click on an empty box first (the patriarch's 6,000 experience points)."""
        from dsloader import areastory
        script = kalzith._Script()
        story = areastory.Story(self.stock, self.watch(), {})
        long = "The stones ahead shift on their own, and something under them is breathing. " * 2
        story.actions(script, {"actions": [{"message": long}, {"message": long}]})
        told = [op.args[1] for op in gpl.decode(script.bytes(), b"") if op.code == 0x4F]
        self.assertEqual(told.count(kalzith.MORE), 2)

    def test_people_of_other_figures_share_a_sheet(self):
        """ "like" gives a figure another creature's character sheet, so a whole street needs one."""
        import struct
        from dsloader import areastory, dataitems
        donors = [n for (kind, n), chunk in self.stock.objects.items() if kind == "RDFF"
                  and [r.kind for r in dataitems.records(chunk)[0][:2]] == [2, 3 if self.game == "wotr" else 4]][:3]
        layout = self.watch()

        def words(sheets):
            made, story = {}, areastory.Story(self.stock, layout, dict(self.stock.scripts))
            for obj, (donor, sheet) in enumerate(zip(donors, sheets), 20000):
                actor = {"at": [0, 0, donor], "mood": "peaceful", "sheet": sheet}
                made.update(areastory.clone(self.stock, self.stock.objects, actor, donor, obj))
                story.share_sheet(made, actor, donor, obj)
            records = [dataitems.records(made["RDFF", obj])[0] for obj in range(20000, 20000+len(sheets))]
            return ([struct.unpack_from("<h", r[1].data, 14 if self.game == "wotr" else 16)[0] for r in records],
                    [r[0].data for r in records])
        sheet = {"like": donors[0], "max hp": 9, "hp": 5}
        own, creatures = words([sheet, {**sheet, "hp": 3, "name": "Potter"}, sheet])
        self.assertEqual(own, [-20000]*3)
        self.assertEqual(len(set(creatures)), 3)  # (each its own figure still)
        self.assertEqual(words([sheet, {**sheet, "max hp": 8}])[0], [-20000, -20001])
        with self.assertRaisesRegex(ValueError, "creatures"):
            words([{"like": 29999}])

    def test_replies_keep_their_indent(self):
        """A layout's replies come with their two spaces. The menu put in two more, so they stood four in (Draj, 2026-12-23)."""
        from dsloader import areastory
        layout = self.watch()
        layout["actors"][0]["talk"] = [{"text": "Yes?", "answers": [
            {"text": "  Who are you?", "next": 1}, {"text": "Where are we?", "next": 1}, {"text": "Leave him be."},
            {"text": "Not yet. Goodbye."}]}]
        chunks = dict(self.stock.scripts)
        areas.doorway(chunks, layout)
        areastory.Story(self.stock, layout, chunks).talk(layout["actors"][0], 20000)
        menu, = (op for key in chunks.keys()-self.stock.scripts.keys() if key[0] == "GPL "
                 for op in gpl.decode(chunks[key], b"") if op.code == 0x48)
        self.assertEqual([reply["text"][1] for reply in menu.args[0]["replies"]],
                         ["  Who are you?", "  Where are we?", "Leave him be.", "Not yet. Goodbye."])

    def test_eight_answers_show_at_once(self):
        """A line can hold more answers than the menu shows, as long as their tests keep them apart."""
        from dsloader import areastory
        met, item = {"if": "Met"}, {"has": {"item": "cord"}}
        always = [{"text": f"  Ask {i}"} for i in range(6)]
        apart = [{"text": "  Who are you?", "unless": "Met"}, {"text": "  How are you?", **met, "unless": item},
                 {"text": "  Here's your cord.", "if": [item]}]
        self.assertEqual(areastory.most_shown([]), 0)
        self.assertEqual(areastory.most_shown(always + apart), 8)  # (the first and the last of the three)
        self.assertEqual(areastory.most_shown(always + apart[:2]), 7)
        many = [{"text": "  Ask", "if": str(i)} for i in range(11)]
        self.assertEqual(areastory.most_shown(many), 11)  # (too many tests to try)
        layout = self.watch()
        layout["flags"] = {**layout.get("flags", {}), "Met": 24}

        def build(answers):
            layout["actors"][0]["talk"] = [{"text": "Yes?", "answers": answers}]
            chunks = dict(self.stock.scripts)
            areas.doorway(chunks, layout)
            areastory.Story(self.stock, layout, chunks).talk(layout["actors"][0], 20000)
            menu, = (op for key in chunks.keys()-self.stock.scripts.keys() if key[0] == "GPL "
                     for op in gpl.decode(chunks[key], b"") if op.code == 0x48)
            return len(menu.args[0]["replies"])
        self.assertEqual(build([*always, {"text": "Goodbye."}, *apart[:1], {"text": "  Well?", **met}]), 9)
        with self.assertRaisesRegex(ValueError, "more than eight"):
            build([*always, *always[:3]])
        # every answer with a test: the way out the menu gets by itself is one of the eight (#1496)
        ask = [{"text": f"  Ask {i}", **met} for i in range(8)]
        self.assertEqual(build([*ask[:7], {"text": "  Who are you?", "unless": "Met"}]), 9)
        with self.assertRaisesRegex(ValueError, "more than eight"):
            build([*ask, {"text": "  Who are you?", "unless": "Met"}])

    def test_long_loop(self):
        from dsloader import areastory
        layout = self.watch()
        talk = layout["actors"][0]
        talk["talk"] = [{"text": f"Where now? {i}", "answers": [
            {"text": "Go on", "next": i % 128 + 1}, {"text": "Go back", "next": 1},
            {"text": "Leave"}]} for i in range(1, 129)]
        chunks = dict(self.stock.scripts)
        areas.doorway(chunks, layout)
        story = areastory.Story(self.stock, layout, chunks)
        story.talk(talk, 20000)
        parts = {n: chunks[k, n] for k, n in chunks.keys()-self.stock.scripts.keys() if k == "GPL "}
        self.assertGreater(len(parts), 1)
        self.assertEqual(len(set(layout["counters"].values())), 4)
        for name in areastory.TALK_WORDS:
            for data in parts.values():
                self.assertIn((7, layout["counters"][name]), areastory.variables(gpl.decode(data, b"")))
        self.assertTrue(all(len(code) <= 8192 for code in parts.values()))
        ops = [op for code in parts.values() for op in gpl.decode(code, b"")]
        self.assertEqual(sum(op.code == 0x48 for op in ops), 128)
        self.assertFalse(any(op.code == 0x13 for op in ops))
        self.assertEqual({op.args[1][1] for op in ops if op.code == 0x14}, set(parts)-{max(parts)})
        talk["talk"][0]["answers"][0]["next"] = 1
        with self.assertRaisesRegex(ValueError, "line 2"):
            story.talk(talk, 20000)

    def test_sounds_and_reactions(self):
        from dsloader import areacheck, areaeditstory, areastory
        story = self.story()
        flag, = story["flags"]
        actor, chest, guard, other = story["actors"]
        guard["mood"] = other["mood"] = "peaceful"
        for creature in (guard, other):
            creature.pop("loot", None)
        actor["sight"] = {"range": 7, "unless": flag, "actions": [{"say": "You there!"}, {"talk": True}]}
        guard["group"] = other["group"] = "Kin"
        guard["attacked"] = {"actions": [{"say": "Help me!"}, {"fight": "Kin"}]}
        guard["killed"] = {"actions": [{"sound": 72}]}
        story["triggers"].append({"rect": [10, 30, 1, 1], "if": {"dead": "Kin"},
                                  "actions": [{"xp": 5}, {"message": "The party gains 5 experience points!"}]})
        region, _ = self.stock.build(story)
        chunks = dict(self.stock.scripts)
        areas.doorway(chunks, story)
        before = len(gpl.decode(chunks["MAS ", self.dst], b""))
        areastory.Story(self.stock, story, chunks).build(region, self.stock.objects)
        hooks = gpl.decode(chunks["MAS ", self.dst], b"")[before-1:]

        def code(op, at=1):
            return gpl.decode(chunks["GPL ", op.args[at][1]], b"")
        sight, = [op for op in hooks if op.code == 0x1b]
        self.assertEqual(sight.args[3], ("n", 7))
        talk, = [op for op in hooks if op.code == 0x6e and op.args[2] == sight.args[2]]
        call, = [op for op in code(sight) if op.code == 0x14]
        self.assertEqual(call.args[1], talk.args[1])
        # One script a creature, though the guard is in the counted group as well.
        struck = [op for op in hooks if op.code == 0x65]
        self.assertEqual(len({op.args[2][1] for op in struck}), 2)
        self.assertEqual(len(struck), 2)
        own, = [code(op) for op in struck if any(o.code == 0x35 for o in code(op))]
        self.assertTrue(any(o.code == 0x5d and o.args == [("n", 72)] for o in own))
        self.assertIn((7, story["counters"]["Deaths: Kin"]), areastory.variables([o.args for o in own]))
        # An award sounds the game's own fanfare.
        award = code([op for op in hooks if op.code == 0x6a][-1], 5)
        self.assertIn([("n", 53 if self.game == "sl" else 221)], [o.args for o in award if o.code == 0x5d])
        text = "\n".join(areaeditstory.instructions(actor["sight"]))
        self.assertEqual(areaeditstory.parse(text, False), {k: v for k, v in actor["sight"].items() if k != "range"})
        guard["killed"] = {"unless": "Nobody sets this", "actions": [{"set": "Nor reads this"}]}
        found = [f.text for f in areacheck.check(self.stock, story, region)]
        self.assertTrue(any("Nobody sets this" in f for f in found), found)
        actor["sight"]["actions"].reverse()
        with self.assertRaisesRegex(ValueError, "talk last"):
            areastory.Story(self.stock, story, dict(self.stock.scripts)).sight(actor, 20000)
        # The talk ends the script it is opened from: inside a when, and when struck, the rest was never run.
        when = {"when": {"if": flag, "actions": [{"talk": True}]}}
        for event, actions in (("sight", [when, {"set": flag}]), ("attacked", [{"talk": True}, {"xp": 5}])):
            struck = {"mood": "talk", event: {"actions": actions}}
            maker = areastory.Story(self.stock, story, dict(self.stock.scripts))
            maker.talks[20000] = 1
            with self.assertRaisesRegex(ValueError, "talk last"):
                maker.sight(struck, 20000) if event == "sight" else maker.struck(kalzith._Script(), struck, 20000)
        maker.actions(kalzith._Script(), {"actions": [{"set": flag}, when]}, 20000)

    def test_a_caught_thief_has_an_answer_of_their_own(self):
        """`caught` runs in place of `attacked` while the Loader's CAUGHT_NUMBER is 1, and puts it back to 0."""
        from dsloader import areastory, pickpocket
        word = pickpocket.CAUGHT_NUMBER
        self.assertNotIn(word, areastory.POOLS[self.game])
        maker = areastory.Story(self.stock, self.story(), dict(self.stock.scripts))
        thief, blow, dead = ({"actions": [{"sound": n}]} for n in (71, 72, 73))

        def sounds(**events):
            script = kalzith._Script()
            maker.struck(script, {"mood": "talk", **events}, 20000)
            ops = gpl.decode(script.bytes(), b"")
            return ops, [o.args[0][1] for o in ops if o.code == 0x5d]
        ops, heard = sounds(attacked=blow, caught=thief, killed=dead)
        self.assertEqual(heard, [73, 71, 72])
        test, = [i for i, o in enumerate(ops) if o.code == 0x18 and (areastory.NUMBER, word) in areastory.variables(o.args)]
        self.assertEqual((ops[test + 2].code, ops[test + 2].args), (0x16, [("n", 0), ("var", areastory.NUMBER, word)]))
        self.assertEqual(sounds(caught=thief)[1], [71])
        self.assertEqual(sounds(attacked=blow)[1], [72])
        self.assertFalse(any((areastory.NUMBER, word) in areastory.variables(o.args) for o in sounds(attacked=blow)[0]))

    def test_a_death_is_counted_at_the_killing_blow(self):
        """65h runs at every blow, a miss too: `dead` held after one swing at the last foe of a group."""
        from dsloader import areastory
        story = self.story()
        _, _, guard, other = story["actors"]
        for creature in (guard, other):
            creature["group"] = "Kin"
        guard["killed"] = {"actions": [{"sound": 72}]}  # (one counted in its own script, one in the group's)
        story["triggers"].append({"rect": [10, 30, 1, 1], "if": {"dead": "Kin"}, "actions": [{"xp": 5}]})
        region, _ = self.stock.build(story)
        chunks = dict(self.stock.scripts)
        areas.doorway(chunks, story)
        areastory.Story(self.stock, story, chunks).build(region, self.stock.objects)
        hooks = [op for op in gpl.decode(chunks["MAS ", self.dst], b"") if op.code == 0x65]
        self.assertEqual(len({op.args[1] for op in hooks}), 2)
        counter = ("var", 7, story["counters"]["Deaths: Kin"])
        fallen = ("expr", [("field", 0x8027, [73 if self.game == "sl" else 22]), ">", ("n", 2)])
        for hook in hooks:
            ops = gpl.decode(chunks["GPL ", hook.args[1][1]], b"")
            counts = [op.at for op in ops if op.code == 0x16 and op.args[1] == counter]
            self.assertEqual(ops[1].args, [fallen])
            self.assertEqual(ops[2].code, 0x3E)  # past the counting unless it holds
            self.assertTrue(counts)
            self.assertTrue(all(ops[2].at < at < ops[2].args[0][1] for at in counts))

    def test_a_death_calls_only_those_still_here(self):
        """A fight begun by a killing leaves out the one killed, and asks whether each of the others is still there."""
        from dsloader import areastory
        story = self.story()
        _, _, guard, other = story["actors"]
        for creature in (guard, other):
            creature["group"] = "Kin"
        guard["killed"] = {"actions": [{"fight": "Kin"}]}
        region, _ = self.stock.build(story)
        chunks = dict(self.stock.scripts)
        areas.doorway(chunks, story)
        kin = areastory.Story(self.stock, story, chunks)
        kin.build(region, self.stock.objects)
        dead, left = kin.groups["Kin"]
        hook, = [op for op in gpl.decode(chunks["MAS ", self.dst], b"") if op.code == 0x65]
        ops = gpl.decode(chunks["GPL ", hook.args[1][1]], b"")
        self.assertEqual([op.args[1] for op in ops if op.code == 0x22], [("n", -left)])
        turned = next(i for i, op in enumerate(ops) if op.code == 0x22)
        self.assertIn(repr(("n", -left)), repr([op.args for op in ops[:turned]]))
        self.assertEqual(sum(op.code == 0x35 for op in ops), 1)
        story = self.story()
        story["actors"][2]["killed"] = {"actions": [{"fight": "self"}]}
        region, _ = self.stock.build(story)
        chunks = dict(self.stock.scripts)
        areas.doorway(chunks, story)
        with self.assertRaisesRegex(ValueError, "Name others to fight"):
            areastory.Story(self.stock, story, chunks).build(region, self.stock.objects)

    def test_check_area(self):
        from dsloader import areacheck
        layout = self.watch()
        region, _ = self.stock.build(layout)
        roads, = areacheck.check(self.stock, layout, region)  # (a short scene, with one reply here and there)
        self.assertEqual((roads.actor, roads.line), (0, 1))
        self.assertIn("(lines 2 and 4 too)", roads.text)
        layout["actors"][0]["talk"][0]["answers"].append({"text": "Goodbye."})
        layout["actors"][0]["talk"][1]["answers"].append({"text": "Goodbye."})
        layout["actors"][0]["talk"][3]["answers"].append({"text": "Goodbye."})
        self.assertFalse(areacheck.check(self.stock, layout, region))
        layout["triggers"].append(dict(layout["triggers"][0]))
        overlap, = areacheck.check(self.stock, layout, region)
        self.assertEqual(overlap.trigger, 0)
        self.assertIn("Trigger 2 covers", overlap.text)
        actor = layout["actors"][0]
        actor["talk"].append({"text": "Take 4,000 experience and 50 ceramics.",
                              "answers": [{"text": "Thanks", "if": "Missing", "actions": [{"give": 32767}]}]})
        x, y = layout["door"]["enter"]
        layout["triggers"] = [{"rect": [x+1, y, 1, 1], "if": {"count": ["Other", ">", 2]},
                               "actions": [{"setcount": ["Other", 1]}, {"set": "Unused"}]},
                              {"rect": [-1, 0, 1, 1]}]
        region["GMAP", layout["area"]] = bytes([192]) * (areas.ROWS*areas.COLS)
        found = areacheck.check(self.stock, layout, region)
        for issue in ("blocked", "Outside", "No path", "Missing item", "Missing is never set", "Unused",
                      "Unreachable counter", "mentions xp", "mentions money", "No path to this line"):
            self.assertTrue(any(issue in f.text for f in found), issue)
        layout["external"] = ["Missing"]
        self.assertFalse(any("Missing is never set" in f.text for f in areacheck.check(self.stock, layout, region)))
        # A chest of the game's own by the wall is opened from the next square, so it needs only a way there.
        region["GMAP", layout["area"]] = bytes(192 if square == y*areas.COLS + x+1 else 0
                                               for square in range(areas.ROWS*areas.COLS))
        layout["triggers"], layout["objects"] = [], [[None, [16*x+20, 16*y+8, 0, 8, -1564]]]
        self.assertFalse(any("No path to placement" in f.text for f in areacheck.check(self.stock, layout, region)))
        actor["talk"][-1]["answers"][0]["actions"] = [{"pay": 50}]  # (a price is paid, not given)
        self.assertFalse(any("mentions money" in f.text for f in areacheck.check(self.stock, layout, region)))

    def test_check_area_before_apply(self):
        import tkinter as tk
        from dsloader import areaeditstory
        self.layout = self.watch()
        window = self.editor_window()
        window.switch("Objects")
        actor = self.layout["actors"][0]
        window.select(next(i for i, r in enumerate(window.placed) if list(r[:2]) == actor["at"][:2]))
        page = areaeditstory.StoryDialog(window, (ValueError,))
        page.text.insert("end", "\nLine Here is 4,000 experience.")
        dialog = window.check_area(page)
        dialog.update()
        widgets = [dialog]
        while widgets:
            widget = widgets.pop()
            if isinstance(widget, tk.Listbox):
                break
            widgets.extend(widget.winfo_children())
        self.assertIsInstance(widget, tk.Listbox)
        rows = widget.get(0, "end")
        self.assertTrue(any("mentions xp" in row for row in rows))
        widget.event_generate("<ButtonRelease-1>", x=4, y=4)
        self.assertEqual(page.text.get("insert", "insert lineend"), "Line Here is 4,000 experience.")
        page.window.destroy()

    def test_loader_rejects_even_different_bits_in_other_files(self):
        from dsloader import areastory
        word = areastory.pool(self.stock)[0]
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            folder = dos / self.game
            folder.mkdir()
            for bit, area in enumerate((self.dst, max(areas.FREE[self.game]))):
                data = dict(self.layout, area=area, flags={"A": {"number": word, "bit": bit}})
                (folder / f"area{bit}.json").write_text(json.dumps(data))
            scripts = dos / (ravager.SCRIPT_COPY if self.game == "wotr" else "GPLDATA.GFF")
            scripts.write_bytes(self.stock.files["GPLDATA.GFF"].read_bytes())
            self.assertIsNone(areas.install(self.stock.folder, dos, self.game))
            self.assertEqual(len(areas.LEFT_OUT), 1, areas.LEFT_OUT)
            for filename in ("area0.json", "area1.json"):
                self.assertIn(filename, areas.LEFT_OUT[0])

    def test_story_commands(self):
        from dsloader import areastory, dataitems
        story = self.story()
        flags = story["flags"]
        flag, = flags
        self.assertIn(flags[flag], areastory.pool(self.stock))
        with self.assertRaisesRegex(ValueError, "other.json"):
            areastory.validate_flags(self.stock, flags, {flags[flag]: "other.json"})
        actor, chest, guard, other = story["actors"]
        item, = chest["loot"]
        other["mood"] = "peaceful"
        actor["talk"][0]["answers"][0].update(unless=flag)
        actor["talk"][1].update(actions=[{"give": item}, {"take": item}, {"money": 3}, {"xp": 500},
                                        {"fight": "self"}, {"leave": True}], **{"if": flag})
        story["triggers"][0]["actions"].extend([{"fight": "Raiders"}, {"move": [self.src, 10, 20]}])
        region, _ = self.stock.build(story)
        chunks = dict(self.stock.scripts)
        areas.doorway(chunks, story)
        made = areastory.Story(self.stock, story, chunks).build(region, self.stock.objects)
        obj, container, first, second = sorted(n for k, n in made if k == "RDFF")
        recs = dataitems.records(made["RDFF", container])[0]
        self.assertEqual([int.from_bytes(r.data[:2], "little", signed=True) for r in recs
                          if r.kind == dataitems.ITEM and r.level == dataitems.FIRST], [-item])
        for n in (obj, container, first, second):
            self.assertIn(n, [abs(r[-1]) for r in areas.OBJECT.iter_unpack(region["ETAB", self.dst])])
        entries = [e[1:] for e in kalzith.ENTRY.iter_unpack(chunks[kalzith.ENTRIES])]
        mas = gpl.decode(chunks["MAS ", self.dst], b"")
        talk = next(op for op in mas if op.code == 0x6e and op.args[-1] == ("n", -obj))
        trigger = [op for op in mas if op.code == 0x6a][-1]
        for hook, i, expected in ((talk, 0, {0x48, 0x4f, 0x16, 0x39, 0x5c, 0x0c, 0x21, 0x35, 0x5e}),
                                  (trigger, 4, {0x18, 0x16, 0x4f, 0x22, 0x08, 0x35, 0x5e})):
            at, script = (a[1] for a in hook.args[i:i+2])
            self.assertNotIn(("GPL ", script), self.stock.scripts)
            self.assertIn((at, script), entries)
            ops = gpl.decode(chunks["GPL ", script], b"")
            self.assertTrue(expected <= {op.code for op in ops})
            self.assertIn((7, flags[flag]), areastory.variables(ops))
        # A full pack refuses a talk's item without a word (39h): the talk then says so.
        found = list(gpl.walk(gpl.decode(chunks["GPL ", talk.args[1][1]], b"")))
        full = next(i for i, op in enumerate(found) if op.code == 0x4f and "carry any more" in str(op.args))
        self.assertGreater(full, [op.code for op in found].index(0x39))
        self.assertEqual([op.args[0][1] for op in ops if op.code == 8], [-first, -second])
        self.assertEqual([op.args[2][1] for op in mas if op.code == 0x1b], [-first])

    def test_an_offer_gives_all_of_it_or_none(self):
        """What a talk trades for something: in a full pack nothing changes hands (#1455)."""
        from dsloader import areastory
        story = self.story()
        flag, = story["flags"]
        actor, chest, _, _ = story["actors"]
        item, = chest["loot"]
        offer = {"give": [item, item], "actions": [{"take": item}, {"set": flag}, {"money": 3}],
                 "else": [{"say": "No room."}]}

        def compiled(actions):
            actor["talk"][0]["actions"] = actions
            region, _ = self.stock.build(story)
            chunks = dict(self.stock.scripts)
            areas.doorway(chunks, story)
            made = areastory.Story(self.stock, story, chunks).build(region, self.stock.objects)
            speaker = min(n for k, n in made if k == "RDFF")
            mas = gpl.decode(chunks["MAS ", self.dst], b"")
            talk = next(op for op in mas if op.code == 0x6e and op.args[-1] == ("n", -speaker))
            return list(gpl.walk(gpl.decode(chunks["GPL ", talk.args[1][1]], b"")))

        ops = compiled([{"offer": offer}])
        at = lambda code: [i for i, op in enumerate(ops) if op.code == code]
        refused, = [i for i, op in enumerate(ops) if op.code == 0x4f and "No room." in str(op.args)]
        gives, takes = at(0x39), at(0x5c)
        self.assertEqual((len(gives), len(takes)), (2, 3))
        # Both given, then on one way both put back and the refusal said, on the other the party's side and the money.
        self.assertTrue(gives[-1] < takes[0] < takes[1] < refused < takes[2] < at(0x0c)[0], (gives, takes, refused))
        self.assertFalse([op for op in ops if op.code == 0x4f and "carry any more" in str(op.args)])
        # All of a bundle, or a fruit with its spell in the same word, goes back; the party's own side stays one.
        with patch.object(areastory.Story, "given_count", return_value=70):
            counts = [op.args[0][1] for op in compiled([{"offer": offer}]) if op.code == 0x5c]
        self.assertEqual(counts, [70, 70, 1])
        for bad, message in (({"give": [item], "actions": []}, "else"), ({**offer, "give": []}, "1 to 4"),
                             ({**offer, "give": [item] * 5}, "1 to 4"), ({**offer, "give": item}, "1 to 4")):
            with self.assertRaisesRegex(ValueError, message):
                compiled([{"offer": bad}])
        actor["talk"][0]["actions"] = []
        story["triggers"][0]["actions"] = [{"offer": offer}]
        with self.assertRaisesRegex(ValueError, "in a talk"):
            compiled([])

    def cross_story(self):
        layout = self.borrowed_layout()
        (_, npc), (_, gift), (_, chest) = layout["objects"]
        enemy = [128, 160, *npc[2:]]
        layout["objects"].append([None, enemy])
        layout["actors"] = [
            {"at": [*npc[:2], npc[-1]], "mood": "talk",
             "talk": [{"text": "Welcome.", "actions": [{"give": gift[-1]}, {"take": gift[-1]}]}]},
            {"at": [*chest[:2], chest[-1]], "loot": [gift[-1]]},
            {"at": [*enemy[:2], enemy[-1]], "mood": "hostile"},
        ]
        return layout

    def test_imported_talk_fight_and_loot(self):
        from dsloader import dataitems, icons
        layout = self.cross_story()
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            folder = dos / self.game
            folder.mkdir()
            (folder / self.example).write_text(json.dumps(layout))
            rav = self.game == "wotr"
            scripts = dos / (ravager.SCRIPT_COPY if rav else "GPLDATA.GFF")
            objects = dos / (ravager.OBJECTS_COPY if rav else icons.OBJECTS_FILE)
            scripts.write_bytes(self.stock.files["GPLDATA.GFF"].read_bytes())
            objects.write_bytes(self.stock.files["OBJEX.GFF" if rav else icons.OBJECTS_FILE].read_bytes())
            self.assertIsNone(areas.install(self.stock.folder, dos, self.game, self.stock.other_folder))
            self.assertEqual(areas.LEFT_OUT, [])
            made = gff.read_gff(objects.read_bytes())
            chunks = gff.read_gff(scripts.read_bytes())
            region = gff.read_gff((dos / self.stock.filename(self.dst, True)).read_bytes())
            placed = {(x, y): abs(n) for x, y, z, f, n in areas.OBJECT.iter_unpack(region["ETAB", self.dst])}
            speaker, gift, chest, enemy = (placed[x, y] for _, (x, y, *_) in layout["objects"])
            self.assertEqual(made["OJFF", speaker], made["OJFF", enemy])
            self.assertNotEqual(speaker, enemy)
            items = dataitems.records(made["RDFF", chest])[0]
            self.assertEqual([int.from_bytes(r.data[:2], "little", signed=True) for r in items
                              if r.kind == dataitems.ITEM and r.level == dataitems.FIRST], [-gift])
            mas = gpl.decode(chunks["MAS ", self.dst], b"")
            self.assertTrue(any(op.code == 0x1b and op.args[2] == ("n", -enemy) for op in mas))
            hook = next(op for op in mas if op.code == 0x6e and op.args[-1] == ("n", -speaker))
            talk = gpl.decode(chunks["GPL ", hook.args[1][1]], b"")
            self.assertEqual([op.args[1] for op in talk if op.code in (0x39, 0x5c)], [("n", -gift)] * 2)

    def test_imported_story_editor(self):
        from dsloader import areaeditstory as ui
        self.layout = self.cross_story()
        window = self.editor_window()
        window.switch("Objects")
        actor = self.layout["actors"][0]
        self.assertEqual(ui.parse(ui.conversation(actor["talk"]), True), actor["talk"])
        window.select(next(i for i, r in enumerate(window.placed) if list(r[:2]) == actor["at"][:2]))
        page = ui.StoryDialog(window, (ValueError,))
        _, ids = page.items(page.row())
        self.assertIn(self.layout["actors"][1]["loot"][0], ids)
        page.apply()
        window.replace([100, 150, *window.placed[window.selected][2:]])
        self.assertEqual(window.layout["actors"][0]["at"], [100, 150, actor["at"][2]])
        self.assertIsInstance(window.layout["actors"][0]["at"][2], dict)

    def test_bad_script_rolls_back(self):
        from dsloader import areastory, icons
        story = self.story()
        word = areastory.pool(self.stock)[0]
        story["flags"] = {next(iter(story["flags"])): {"number": word, "bit": 15}}
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            folder = dos / self.game
            folder.mkdir()
            (folder / self.example).write_text(json.dumps(story))
            broken = dict(story, triggers=[{"rect": [1, 1, 1, 1], "actions": [{"set": "missing"}]}])
            (folder / "0-bad.json").write_text(json.dumps(broken))
            duplicate = dict(story, area=max(areas.FREE[self.game]))
            (folder / "z.json").write_text(json.dumps(duplicate))
            rav = self.game == "wotr"
            scripts = dos / (ravager.SCRIPT_COPY if rav else "GPLDATA.GFF")
            objects = dos / (ravager.OBJECTS_COPY if rav else icons.OBJECTS_FILE)
            scripts.write_bytes(self.stock.files["GPLDATA.GFF"].read_bytes())
            objects.write_bytes(self.stock.files["OBJEX.GFF" if rav else icons.OBJECTS_FILE].read_bytes())
            self.assertIsNone(areas.install(self.stock.folder, dos, self.game))
            self.assertEqual(len(areas.LEFT_OUT), 2, areas.LEFT_OUT)
            self.assertIn("0-bad.json", areas.LEFT_OUT[0])
            self.assertIn(self.example, areas.LEFT_OUT[1])
            self.assertIn("z.json", areas.LEFT_OUT[1])
            changed = gff.read_gff(scripts.read_bytes())
            self.assertEqual(len(changed[kalzith.ENTRIES]) - len(self.stock.scripts[kalzith.ENTRIES]), 6*6)
            added = set(gff.read_gff(objects.read_bytes())) - self.stock.objects.keys()
            # Shattered Lands also gets the free slot's overhead map (BMP 20120 + the area): M showed an
            # empty window and an hourglass there before.
            overhead = {("BMP ", areamap.picture_number(self.dst))} if not rav else set()
            self.assertEqual(overhead, {key for key in added if key[0] == "BMP " and key[1] >= areamap.FIRST})
            self.assertEqual(len(added - overhead), 8)
            self.assertTrue((dos / self.stock.filename(self.dst, True)).exists())
            self.assertFalse((dos / self.stock.filename(duplicate["area"], True)).exists())
            self.assertIn("z.json", next(iter(areastory.reservations(self.game).values())))

    def test_apply_search_keeps_trap(self):
        import tkinter as tk
        from dsloader import areaart, areaeditstory as ui, areastory
        chest = 1063 if self.game == "sl" else 2201
        self.layout["objects"] = [[None, [200, 300, 0, 0, chest]]]
        self.layout["actors"] = [dict(at=[200, 300, chest],
                                      use=dict(trap=True, actions=[dict(message="You search.")]))]
        window = self.editor_window()
        window.switch("Objects")
        window.select(next(i for i, row in enumerate(window.placed)
                           if row[:2] == (200, 300) and row[4] == chest))
        for message in ("You search.", "You look inside."):
            with self.subTest(message=message):
                page = ui.StoryDialog(window, (ValueError,))
                if message != "You search.":
                    text, = [w for bar in page.body.winfo_children() for w in bar.winfo_children()
                             if isinstance(w, tk.Text)]
                    text.delete("1.0", "end")
                    text.insert("1.0", "message " + message)
                page.switch(page.apply)
                self.assertEqual(window.layout["actors"][0]["use"],
                                 dict(trap=True, actions=[dict(message=message)]))

        with tempfile.TemporaryDirectory() as tmp:
            window.path = Path(tmp) / "layout.json"
            window.save()
            layout = json.loads(window.path.read_text())
        imports = areaart.Imports(self.stock)
        region, _ = self.stock.build(layout, borrowed=imports)
        scripts = dict(self.stock.scripts)
        areas.doorway(scripts, layout)
        areastory.compile_story(imports, region, scripts)
        ops = gpl.decode(scripts["MAS ", self.dst], b"")
        routine, = [o.args[1][1] for o in ops if o.code == 0x6d and o.args[2][1] == -20000]
        body = gpl.decode(scripts["GPL ", routine], b"")
        actions = [o.args for o in gpl.walk(body) if o.code == gpl.DO_ACTION]
        self.assertTrue(any(a[0][1] == gpl.ACTION_SKILL and a[2][1] == 2 for a in actions))
        self.assertIn(gpl.ACTION_TRAP if self.game == "sl" else 46, [a[0][1] for a in actions])

    def test_searches_at_one_anchor_keep_their_own_counters(self):
        """Issue #1176: two Search once objects at one anchor each get a mark of their own.

        Since 2026-12-22 a find's mark is a bit of the layout's Finds word, sixteen to a word
        (the free words ran out); a layout that names a find's word keeps it."""
        from dsloader import areaart, areastory
        chest, gem = (1063, 1347) if self.game == "sl" else (2201, 950)

        def marks(objects, actors, counters=None):
            layout = dict(self.layout, objects=objects, actors=actors)
            if counters:
                layout["counters"] = dict(counters)
            imports = areaart.Imports(self.stock)
            region, _ = self.stock.build(layout, borrowed=imports)
            scripts = dict(self.stock.scripts)
            areas.doorway(scripts, layout)
            areastory.compile_story(imports, region, scripts)
            ops = gpl.decode(scripts["MAS ", self.dst], b"")
            hooks = {o.args[2][1]: o.args[1][1] for o in ops if o.code == 0x6d}
            written = {obj: [op.args[0] for op in gpl.decode(scripts["GPL ", routine], b"")
                             if op.code == 0x16 and op.args[1][0] == "var" and op.args[1][1] in (7, 10)]
                       for obj, routine in hooks.items()}
            return written, imports.layout.get("counters", {})

        search = lambda text: dict(actions=[dict(message=text)])
        two = [[None, [200, 300, 0, 0, chest]], [None, [200, 300, 0, 0, gem]]]
        written, counters = marks(two, [dict(at=[200, 300, chest], use=search("A chest.")),
                                        dict(at=[200, 300, gem], use=search("A gem."))])
        self.assertEqual(len(written), 2)
        self.assertEqual([name for name in counters if name.startswith("Used")], [])
        word = counters["Finds 0"]
        first, second = ({n for arg in w for n in map(str, arg[1]) if "('n'," in n} for w in written.values())
        self.assertTrue(first and second)
        self.assertNotEqual(first, second)  # bit 0 and bit 1 of the one word
        kind, n, _ = areastory.place(word, 0)
        self.assertTrue(all(str(("var", kind | 0x80, n)) in str(w) for w in written.values()))
        # A layout that names a find's word keeps it (the old saves' word).
        written, counters = marks([[None, [200, 300, 0, 0, chest]]],
                                  [dict(at=[200, 300, chest], use=search("A chest."))],
                                  counters={"Used 200 300": 175})
        self.assertNotIn("Finds 0", counters)
        self.assertEqual([w for ws in written.values() for w in ws], [("n", 1)])

    def test_check_area_knows_an_encounters_flags(self):
        """The flag an encounter sets when its people appear was called never set."""
        from dsloader import areacheck, areastory
        layout = self.watch()
        layout["encounter"] = {"visit": "Come", "appeared": "Seen", "chance": 50, "group": "Raiders"}
        layout["flags"].update(zip(("Come", "Seen"), areastory.wholes(self.stock)[-2:]))
        layout["triggers"][0]["if"] = ["Seen", "Come"]
        region, _ = self.stock.build(layout)
        found = [f.text for f in areacheck.check(self.stock, layout, region)]
        self.assertFalse([t for t in found if "never set" in t], found)

    def test_check_area_tells_of_a_reply_the_game_cuts(self):
        """Both games cut a reply over 50 characters to 49, two spaces before a question among them."""
        from dsloader import areacheck
        for extra, long, short in (({"next": 1}, 49, 48), ({}, 51, 50)):
            for length in (long, short):
                layout = self.watch()
                layout["actors"][0]["talk"][0]["answers"].append({"text": "W" * length, **extra})
                region, _ = self.stock.build(layout)
                found = [f.text for f in areacheck.check(self.stock, layout, region)]
                self.assertEqual(any("cuts this reply" in t for t in found), length == long, (length, found))

    def test_check_area_counts_group_deaths(self):
        """Issue #1189: a dead test registers a death count that other tests may read."""
        from dsloader import areacheck
        layout = self.watch()
        layout["triggers"][0]["if"] = {"count": ["Deaths: Raiders", ">=", 1]}
        region, _ = self.stock.build(layout)
        found = [f.text for f in areacheck.check(self.stock, layout, region)]
        self.assertFalse([t for t in found if "Deaths: Raiders" in t], found)
        # A counter name alone, with no dead test, is still reported.
        for actor in layout["actors"]:
            for line in actor.get("talk", []):
                for answer in line.get("answers", []):
                    for key in ("if", "unless"):
                        if answer.get(key) == {"dead": "Raiders"}:
                            del answer[key]
        found = [f.text for f in areacheck.check(self.stock, layout, region)]
        self.assertTrue(any("Deaths: Raiders is tested but never set" in t for t in found), found)

    def test_move_onto_another_anchor_keeps_selection(self):
        chest, gem = (1063, 1347) if self.game == "sl" else (2201, 950)
        self.layout["objects"] = [[None, [200, 300, 0, 0, chest]],
                                  [None, [280, 300, 0, 0, gem]]]
        window = self.editor_window()
        window.switch("Objects")
        window.select(next(i for i, row in enumerate(window.placed)
                           if row[:2] == (280, 300) and abs(row[4]) == gem))
        moved = list(window.placed[window.selected])
        moved[0] = 200
        window.replace(moved)
        self.assertEqual(abs(window.placed[window.selected][4]), gem)
        window.mirror()
        moved[3] ^= 128
        self.assertEqual(list(window.placed[window.selected]), moved)
        with patch.object(window.menu, "ask", return_value=f"200 299 1 {moved[3]} {gem}") as ask:
            window.properties()
        self.assertEqual(ask.call_args.args[-1], " ".join(map(str, moved)))
        self.assertEqual(window.placed[window.selected], (200, 299, 1, moved[3], gem))
        window.delete()
        self.assertEqual([row for key, row in window.layout["objects"] if key is None],
                         [[200, 300, 0, 0, chest]])

    def test_story_pages_and_drag(self):
        from dsloader import areaeditstory as ui
        from types import SimpleNamespace
        self.layout = self.story()
        window = self.editor_window()
        window.switch("Objects")
        npc = self.layout["actors"][0]
        self.assertEqual(ui.parse(ui.conversation(npc["talk"]), True), npc["talk"])
        window.select(window.placed.index(tuple(self.layout["objects"][0][1])))
        page = ui.StoryDialog(window, (ValueError,))
        for tab in (page.definitions, page.flags, page.triggers, page.read):
            page.switch(tab)
        page.window.destroy()
        window.replace([100, 150, *self.layout["objects"][0][1][2:]])
        self.assertEqual(npc["at"][:2], [100, 150])
        window.set_zoom(2)
        window.locate()
        x, y, w, h = window.layout["triggers"][0]["rect"]
        here = SimpleNamespace(x=x*32+8-window.map.canvasx(0), y=y*32+8-window.map.canvasy(0))
        there = SimpleNamespace(x=here.x+32, y=here.y)
        window.press(here)
        window.drag(there)
        window.release(there)
        self.assertEqual(window.layout["triggers"][0]["rect"], [x+1, y, w, h])
        window.undo()
        self.assertEqual(window.layout["triggers"][0]["rect"], [x, y, w, h])

    def test_all_regions_round_trip(self):
        files = {name for name in self.stock.files if name.startswith("RGN") and name.endswith(".GFF")}
        self.assertTrue({self.stock.filename(i) for i in areas.SLOTS[self.game] - areas.FREE[self.game]} <= files)
        for name in sorted(files):
            with self.subTest(name=name):
                raw = self.stock.files[name].read_bytes()
                self.assertEqual(gff.write_gff(raw, gff.read_gff(raw)), raw)

    def test_edits(self):
        stock, src, dst = self.stock, self.src, self.dst
        donor = 3 if self.game == "sl" else 1
        tile = 1 if self.game == "sl" else 0
        chunk = stock.region(donor)["TILE", tile]
        original = list(areas.OBJECT.iter_unpack(stock.region(src)["ETAB", src]))
        obj = original[0][-1]
        placed = [39, 40, -1, 128, obj]
        layout = dict(self.layout, grid=[[127, 97, 192]], tiles=[[0, 0, donor, tile], [1, 0, donor, tile]],
                      objects=[[0, None], [1, placed], [None, [52, 50, 2, 0, obj]]])
        if self.game == "wotr":
            layout["palette"] = [[42, 31, 0, 8]]
        else:
            layout["walls"] = [[2, 1, 1]]
        region, art = stock.build(layout)
        raw = stock.files[stock.filename(src)].read_bytes()
        result = gff.read_gff(gff.write_gff(raw, region))
        a, b = result[stock.ground, dst][:2]
        self.assertEqual(a, b)
        self.assertEqual(result["TILE", a], chunk)
        self.assertEqual(result["GMAP", dst][-1], 192)
        objects = list(areas.OBJECT.iter_unpack(result["ETAB", dst]))
        mark = 8 if self.game == "sl" else 0
        placed[3] |= mark
        self.assertEqual(objects, sorted(original[2:] + [tuple(placed), (52, 50, 2, mark, obj)], key=lambda o: o[1]))
        if self.game == "sl":
            # SL stops reading an area's things at the first row without 08h.
            self.assertTrue(all(o[3] & 8 for o in objects))
        if self.game == "wotr":
            self.assertEqual(result["RNME", dst], b"Tyr Gardens\0")
            self.assertEqual(result["PAL ", dst][126:129], bytes([31, 0, 8]))
        else:
            self.assertEqual(art["WALL", 101], stock.scripts["WALL", 100])
            self.assertEqual(art["PAL ", dst], stock.scripts["PAL ", src])

    def test_stock_placement_numbers_and_growing_table(self):
        stock, src = self.stock, self.src
        original = stock.region(src)["ETAB", src]
        obj = next(areas.OBJECT.iter_unpack(original))[-1]
        moved, added = [48, 1500, 0, 128, obj], [50, 10, 0, 0, obj]
        layout = dict(version=1, game=self.game, source=src, area=src,
                      objects=[[0, moved], [None, added]])
        region, _ = stock.build(layout)
        raw = stock.files[stock.filename(src)].read_bytes()
        result = gff.read_gff(gff.write_gff(raw, region))
        if self.game == "sl":
            moved[3] |= 8
            added[3] |= 8
        self.assertEqual(result["ETAB", src], areas.OBJECT.pack(*moved) + original[8:] + areas.OBJECT.pack(*added))

    def test_all_templates_and_free_slots(self):
        stock = self.stock
        for src in areas.SLOTS[self.game] - areas.FREE[self.game]:
            raw = stock.files[stock.filename(src)].read_bytes()
            past = areas.PAST[self.game]
            for dst in areas.FREE[self.game] - past | {min(past), max(past)}:
                with self.subTest(source=src, area=dst):
                    door = {**self.layout["door"], "from": src}
                    layout = dict(version=1, game=self.game, source=src, area=dst, door=door)
                    region, _ = stock.build(layout)
                    result = gff.read_gff(gff.write_gff(raw, region))
                    for key, chunk in region.items():
                        if key[0] != "GFFI":
                            self.assertEqual(result[key], chunk)
                    scripts = dict(stock.scripts)
                    areas.doorway(scripts, layout)
                    self.assertIn(("MAS ", dst), scripts)

    def borrowed_layout(self):
        folder = os.getenv("DSUN_" + self.stock.other_game.upper())
        if not folder:
            self.skipTest("Needs both games")
        self.stock.other_folder = folder
        return json.loads((EXAMPLES / "imports" / self.example).read_text())

    def test_unused_ssi_art(self):
        import struct
        from dsloader import areaart, art, dataitems, game, ravager, ssiart, worldlights
        self.borrowed_layout()
        stock = self.stock
        original = dict(stock.objects)
        edits = []
        for i, (name, (source, _, _)) in enumerate(ssiart.PICTURES.items()):
            ref = {"art": name}
            if name == "ssi/giant":
                ref["stats"] = {"name": "Gatekeeper", "hp": 77}
            edits.append([None, [64+i*48, 112, 0, 0, ref]])
            single = dict(game=self.game, objects=[edits[-1]])
            self.assertEqual(areaart.needs_other(single), source != self.game)
            self.assertFalse(areaart.needs_other(single, "tile"))
        layout = dict(self.layout, objects=edits)
        saved = json.dumps(layout)
        imports = areaart.Imports(stock)
        region, _ = stock.build(layout, borrowed=imports)
        self.assertEqual(json.dumps(layout), saved)
        self.assertEqual(stock.objects, original)
        chunks = imports.chunks
        rows = {abs(r[-1]): r for r in areas.OBJECT.iter_unpack(region["ETAB", self.dst])}
        sl = self.game == "sl"
        lights = worldlights.SL if sl else worldlights.RAV
        self.assertEqual(len(imports.refs), 4)
        for obj, ref in imports.refs.items():
            name = ref["art"]
            if sl:
                self.assertTrue(rows[obj][3] & 8)
            pic, script = struct.unpack_from("<HH", chunks["OJFF", obj], 12)
            self.assertEqual(pic in lights, name == "ssi/lit-campfire")
            if name != "ssi/giant":
                self.assertEqual(art.decode_frame(chunks["BMP ", pic])[:2], {
                    "ssi/cold-campfire": (32, 18), "ssi/lit-campfire": (32, 32),
                    "ssi/magic-circle": (47, 47)}[name])
                continue
            c = dataitems.records(chunks["RDFF", obj])[0][0].data
            offset = game.CREATURE_NAME if sl else ravager.creature_field(game.CREATURE_NAME)
            self.assertEqual(c[offset:offset+11], b"Gatekeeper\0")
            self.assertEqual(struct.unpack_from("<h", c)[0], 77)
            self.assertEqual(script, pic if sl else 0)
            motion = chunks["SCMD", pic]
            banks = [chunks["BMP ", pic], chunks[("BMP ", pic+1) if sl else ("CBMP", pic)]]
            for direction in range(0, 32, 8):
                for slot in (direction, direction+1, direction+4, direction+7):
                    step, = struct.unpack_from("<H", motion, 2*slot)
                    while True:
                        frame, _, flags = struct.unpack_from("<BBB", motion, 72+step*8)
                        self.assertLess(frame, struct.unpack_from("<H", banks[bool(flags & 32)], 4)[0])
                        if flags & 2:
                            break
                        step += 1

    @patch("dsloader.zdragon.installed", return_value=False)
    def test_ssi_picker_one_installation(self, installed):
        from dsloader import areaart, ssiart
        stock = self.stock
        with tempfile.TemporaryDirectory() as tmp:
            stock.other_folder = tmp
            imports = areaart.Imports(stock)
            stock.build(self.layout, borrowed=imports)
            picker = ssiart.Catalogue(stock, imports.palette, self.dst)
            local = {"ssi/giant"} if self.game == "wotr" else {
                "ssi/cold-campfire", "ssi/lit-campfire", "ssi/magic-circle"}
            self.assertEqual(set(picker.ids), local | {"obsidian/dragon"})
            missing = "ssi/giant" if self.game == "sl" else "ssi/lit-campfire"
            with self.assertRaisesRegex(ValueError, "Needs "):
                stock.build(dict(self.layout, objects=[[None, [32, 32, 0, 0, {"art": missing}]]]))

    def test_dragon_picker(self):
        from types import SimpleNamespace
        from dsloader import areaart, editor, isles, layoutfile, zdragon
        with tempfile.TemporaryDirectory() as tmp, patch.object(zdragon, "FILE", Path(tmp)/"zdragon.zip"):
            self.stock.other_folder = tmp
            window = self.editor_window()
            window.switch("Objects")
            window.art_source("ssi")
            self.assertNotIn("ssi/dragon", window.source.ids)
            window.brush.set("Dragon")
            window.find()
            self.assertIn("Obsidian Edition", window.status.get())
            window.press(SimpleNamespace(x=4, y=4))
            self.assertEqual(window.layout["objects"][-1][1][-1], {"art": "obsidian/dragon"})
            path = Path(tmp)/"client.zip"
            with dragon_source(path), patch.object(editor.filedialog, "askopenfilename", return_value=str(path)):
                window.import_dragon()
            self.assertIn("DSO picture 4856", window.status.get())
            window.press(SimpleNamespace(x=70, y=4))
            self.assertIn("Dragon", window.status.get())
            layout = json.loads(layoutfile.text(window.layout))
            ref = layout["objects"][-1][1][-1]
            self.assertEqual(ref, {"art": "ssi/dragon"})
            self.assertFalse(areaart.needs_other(layout))
            self.assertIsNone(isles.profile(ref))
            ref["stats"] = {"name": "Gatekeeper", "hp": 77}
            imports = areaart.Imports(self.stock)
            self.stock.build(layout, borrowed=imports)
            obj = next(n for n, r in imports.refs.items() if r == ref)
            self.assertIn(b"Gatekeeper", imports.chunks["RDFF", obj])
            rav = self.game == "wotr"
            self.assertEqual(imports.chunks["SCMD", obj], isles.motion("dragon", rav))
            self.assertEqual(imports.chunks[("CBMP", obj) if rav else ("BMP ", obj+1)], zdragon.picture("combat", rav))
            redraw = next(n for n, r in imports.refs.items() if r == {"art": "obsidian/dragon"})
            self.assertNotEqual(obj, redraw)
            self.assertEqual(imports.chunks["BMP ", redraw], isles.picture("green-dragon", "base", rav))
            self.assertEqual(imports.chunks["SCMD", redraw], isles.motion("green-dragon", rav))
            self.assertIn(b"Dragon\0", imports.chunks["RDFF", redraw])

    @patch("dsloader.zdragon.installed", return_value=False)
    def test_unused_picker(self, installed):
        from types import SimpleNamespace
        self.borrowed_layout()
        window = self.editor_window()
        window.switch("Objects")
        window.art_source("ssi")
        self.assertEqual(set(window.source.names.values()), {"Giant", "Cold Campfire", "Lit Campfire", "Magic Circle", "Dragon"})
        for x, query in ((4, "Giant"), (70, "Lit Campfire")):
            window.brush.set(query)
            window.find()
            window.press(SimpleNamespace(x=x, y=4))
            self.assertIn(query, window.status.get())
        window.switch("Ground")
        self.assertEqual(window.source, self.stock)

    def test_borrow_art(self):
        from dsloader import areaart, dataitems
        stock = self.stock
        layout = self.borrowed_layout()
        scenery = 9026 if self.game == "sl" else 9009
        layout["objects"].append([None, [42, 56, 0, 0, dict(game=stock.other_game, object=scenery)]])
        original = json.dumps(layout)
        borrowed = areaart.Imports(stock)
        region, extra = stock.build(layout, borrowed=borrowed)
        self.assertEqual(json.dumps(layout), original)
        x, y, ref = layout["tiles"][0]
        t = region[stock.ground, self.dst][areas.square(x, y)]
        self.assertGreater(t, 0)
        tile = stock.other.region(ref["area"])["TILE", ref["tile"]]
        self.assertEqual(region["TILE", t], areaart.picture(tile, stock.mapping(borrowed.palette, ref["area"])))
        self.assertNotEqual(region["TILE", t], tile)
        self.assertEqual(len(borrowed.refs), 4)
        self.assertFalse(borrowed.chunks.keys() & stock.resources.keys())
        placements = list(areas.OBJECT.iter_unpack(region["ETAB", self.dst]))
        for _, (x, y, z, flags, obj) in layout["objects"]:
            n = borrowed.ids[obj["object"]]
            self.assertEqual(borrowed.refs[n], obj)
            self.assertIn((x, y, -n if self.game == "sl" else n), [(p[0], p[1], p[4]) for p in placements])
            self.assertIn(("BMP ", n), borrowed.chunks)
            self.assertIn(("OJFF", n), borrowed.chunks)
            if obj["object"] != scenery:
                record = dataitems.records(borrowed.chunks["RDFF", n])[0][0]
                self.assertEqual(record.kind, 2 if obj == layout["objects"][0][1][-1] else 1)

    def test_missing_other_game(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            folder = dos / self.game
            folder.mkdir()
            scripts = dos / (ravager.SCRIPT_COPY if self.game == "wotr" else "GPLDATA.GFF")
            scripts.write_bytes(self.stock.files["GPLDATA.GFF"].read_bytes())
            layout = json.loads((EXAMPLES / "imports" / self.example).read_text())
            (folder / "a-import.json").write_text(json.dumps(layout))
            slot = next(s for s in areas.slots(self.stock) if s.number == self.dst)
            self.assertIn("needs both games", slot.state)
            (folder / "b-local.json").write_text(json.dumps(self.layout))
            self.assertIsNone(areas.install(self.stock.folder, dos, self.game, dos))
            self.assertEqual(len(areas.LEFT_OUT), 1)
            self.assertIn("a-import.json (Needs ", areas.LEFT_OUT[0])
            self.assertTrue((dos / self.stock.filename(self.dst, True)).exists())

    def test_editor_borrow_and_move(self):
        from types import SimpleNamespace
        self.borrowed_layout()
        window = self.editor_window()
        other = self.stock.other_game
        window.art_source(other)
        point = SimpleNamespace(x=4, y=4)
        window.press(point)
        window.release(point)
        ref = window.layout["tiles"][-1][-1]
        self.assertEqual(ref, dict(game=other, area=int(window.donor.get()), tile=int(window.brush.get())))
        window.art_source(self.game)
        window.pick(point)
        self.assertTrue(window.borrowing)
        from dsloader import regionmap
        n = 60 if other == "wotr" else 43
        source = regionmap.Files(chunks=[self.stock.other.objects])
        frame = regionmap.object_frame(source, n)[2]
        pixels = frame.pix.tobytes()
        window.switch("Objects")
        window.brush.set(str(n))
        window.find()
        self.assertEqual(frame.pix.tobytes(), pixels)
        window.press(point)
        window.release(point)
        window.mirror()
        last = SimpleNamespace(x=41, y=5)
        window.press(point)
        window.release(last)
        obj = window.layout["objects"][-1][1]
        self.assertEqual(obj[:2], [41, 5])
        self.assertEqual(obj[-1], dict(game=other, object=n))
        self.assertEqual(set(ref), {"game", "area", "tile"})
        self.assertEqual(self.stock.build(json.loads(json.dumps(window.layout)))[0], window.region)

    def test_a_removed_layouts_map_goes_without_its_index(self):
        """An earlier start's copy of a region, no layout left, and the index of them lost or cut short (#1477)."""
        for index in (None, "[2"):
            with self.subTest(index), tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
                copy = Path(tmp, areas.region_file(self.game, 2 if self.game == "sl" else 50, True))
                copy.write_bytes(b"an earlier start's")
                if index:
                    Path(tmp, self.game + "-areas.json").write_text(index)
                self.assertIsNone(areas.install(self.stock.folder, tmp, self.game))
                self.assertEqual((areas.LEFT_OUT, list(Path(tmp).iterdir())), ([], []))

    def test_install_and_remove(self):
        stock, src, dst = self.stock, self.src, self.dst
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            folder = dos / self.game
            folder.mkdir()
            path = folder / self.example
            path.write_text(json.dumps(self.layout))
            scripts = dos / (ravager.SCRIPT_COPY if self.game == "wotr" else "GPLDATA.GFF")
            scripts.write_bytes(stock.files["GPLDATA.GFF"].read_bytes())
            self.assertIsNone(areas.install(stock.files["GPLDATA.GFF"].parent, dos, self.game))
            target = dos / stock.filename(dst, True)
            result = gff.read_gff(target.read_bytes())
            self.assertEqual(result["ETAB", dst], stock.region(src)["ETAB", src])
            data = scripts.read_bytes()
            chunks = gff.read_gff(data)
            table = list(kalzith.ENTRY.iter_unpack(chunks[kalzith.ENTRIES]))
            scripts_by_id, fields = gpl.load_scripts(data)
            for area, target_id, side, arrival in [(src, dst, "outside", "enter"), (dst, src, "inside", "leave")]:
                ops = gpl.decode(scripts_by_id["MAS ", area], fields)
                trigger = [op for op in ops if op.code == 0x6A][-1]
                x, y, w, h, at, script, flags = [a[1] for a in trigger.args]
                self.assertEqual([x, y, w, h], self.layout["door"][side])
                self.assertEqual(flags, 0)
                self.assertIn((at, script), [e[1:] for e in table])
                move = gpl.op_at(scripts_by_id["GPL ", script], at, fields)
                self.assertEqual(move.code, 0x5E)
                self.assertEqual([a[1] for a in move.args], [0x7FFE, target_id, *self.layout["door"][arrival], 0])
            path.unlink()
            self.assertIsNone(areas.install(stock.files["GPLDATA.GFF"].parent, dos, self.game))
            self.assertFalse(target.exists())

    def test_a_half_written_map_beside_a_good_one(self):
        """What it says of itself is read before any map is built: that failed the whole build (Codex on #1827)."""
        stock = self.stock
        for wrong in {"was": None}, {"was": "x"}, {"items": None}, {"items": {"cure": 1}}, {"triggers": None}, {"actors": {}}:
            with self.subTest(wrong), tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
                dos = Path(tmp)
                (dos / self.game).mkdir()
                (dos / self.game / self.example).write_text(json.dumps(self.layout))
                (dos / self.game / "unfinished.json").write_text(json.dumps({"area": 89, **wrong}))
                scripts = dos / (ravager.SCRIPT_COPY if self.game == "wotr" else "GPLDATA.GFF")
                scripts.write_bytes(stock.files["GPLDATA.GFF"].read_bytes())
                self.assertIsNone(areas.install(stock.files["GPLDATA.GFF"].parent, dos, self.game))
                self.assertTrue((dos / stock.filename(self.dst, True)).exists())
                self.assertEqual(len(areas.LEFT_OUT), 1, areas.LEFT_OUT)
                self.assertIn("unfinished.json", areas.LEFT_OUT[0])

    def test_bad_layout_left_out(self):
        """A layout that can't be built is named in LEFT_OUT and the others still go in: never a stopped start."""
        rav = self.game == "wotr"
        dst = 64 if rav else 12
        self.check_left_out(dict(self.layout, area=7777))
        for art in ([], {}):
            with self.subTest(art=art):
                self.check_left_out(dict(self.layout, area=dst, tiles=[[0, 0, dict(art=art, tile=1)]]))
                self.assertIn("Tile art must be a string", areas.LEFT_OUT[0])
        npc = 54 if rav else 105
        sheet = {"race": 3, "class 1": 1, "class 2": 9, "class 3": 0, "spell set": 0, "kit": 2}
        self.check_left_out(dict(self.layout, area=dst, objects=[[None, [200, 300, 0, 0, npc]]],
                                 actors=[dict(at=[200, 300, npc], mood="peaceful", sheet=sheet)]))
        self.assertIn("kit 2 is unavailable", areas.LEFT_OUT[0])

    def test_a_layout_left_out_keeps_no_shared_item(self):
        rav = self.game == "wotr"
        key = {"base": 950 if rav else 2244, "name": "Skimmer Key", "quest": True, "shared": True}
        with patch.object(areas.areanumbers, "save") as save:
            self.check_left_out(dict(self.layout, area=64 if rav else 12, items={"key": key}, requires=3))
        self.assertIn("required layout filenames", areas.LEFT_OUT[0])
        self.assertNotIn("-1", save.call_args.args[0].own())

    def check_left_out(self, broken):
        stock, dst = self.stock, self.dst
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            folder = dos / self.game
            folder.mkdir()
            (folder / self.example).write_text(json.dumps(self.layout))
            (folder / "0-broken.json").write_text(json.dumps(broken))
            objects = "OBJEX.GFF" if self.game == "wotr" else "SEGOBJEX.GFF"
            copy = ravager.OBJECTS_COPY if self.game == "wotr" else objects
            (dos / copy).write_bytes(stock.files[objects].read_bytes())
            scripts = dos / (ravager.SCRIPT_COPY if self.game == "wotr" else "GPLDATA.GFF")
            scripts.write_bytes(stock.files["GPLDATA.GFF"].read_bytes())
            self.assertIsNone(areas.install(stock.files["GPLDATA.GFF"].parent, dos, self.game))
            self.assertEqual(len(areas.LEFT_OUT), 1)
            self.assertIn("0-broken.json", areas.LEFT_OUT[0])
            self.assertTrue((dos / stock.filename(dst, True)).exists())

    def test_staging_reserves_editor_slots_and_words_only(self):
        from dsloader import areastory
        with patch.object(areas, "LAYOUTS", areas.LAYOUTS / "areas"):
            folder = areas.LAYOUTS.parent / "grey-isles" / "areas" / self.game
            folder.mkdir(parents=True)
            path = folder / "planned.json"
            path.write_text(json.dumps(dict(self.layout, flags={"Night": 151}, counters={"Visits": 152})))
            slot = next(s for s in areas.slots(self.stock) if s.number == self.dst)
            self.assertIn("Staged in planned.json", slot.state)
            self.assertFalse(slot.free)
            self.assertEqual(set(areastory.reservations(self.game)), {151, 152})
            self.assertFalse(areastory.reservations(self.game, staged=False))
            self.assertFalse(areastory.reservations(self.game, path))
            areas.check_slot(self.stock, self.layout, path)
            with self.assertRaisesRegex(ValueError, "planned.json"):
                areas.check_slot(self.stock, self.layout, areas.LAYOUTS / self.game / "other.json")

    def test_fitted_doors(self):
        from dsloader import areaart, areastory, islesart, art
        import struct
        catalogue = islesart.catalogue(self.stock)
        for name in islesart.DOORS:
            ref = catalogue.refs[catalogue.ids[name]]
            layout = dict(self.layout, actors=[{"at": [520, 520, ref], "door": {}}],
                          objects=[[None, [520, 520, 0, 0, ref]]],
                          triggers=[{"rect": [10, 10, 1, 1], "actions": [{"open": [32, 32]}]}])
            borrowed = areaart.Imports(self.stock)
            region, _ = self.stock.build(layout, borrowed=borrowed)
            scripts = dict(self.stock.scripts)
            areas.doorway(scripts, layout)
            edits = areastory.compile_story(borrowed, region, scripts)
            x, y, _, _, obj = next(r for r in areas.OBJECT.iter_unpack(region["ETAB", self.dst])
                                  if ("OJFF", abs(r[-1])) in edits)
            self.assertEqual((x, y), (504, 504 if name == "glyph-door" else 520))
            self.assertEqual(region["GMAP", self.dst][areas.square(32, y//16)], 192)
            left, top, pic = struct.unpack_from("<hh6xH", edits["OJFF", abs(obj)], 2)
            w, h, _ = art.decode_frame(borrowed.chunks["BMP ", pic], 1)
            self.assertEqual((x-left, y-top), (520-w//2, 520-h+3))
            self.assertEqual(set(edits["SCMD", pic][72::8]), {0, 1})

    def test_timed_stalls(self):
        from contextlib import nullcontext
        from types import SimpleNamespace
        from dsloader import areaart, areaweather, game, islesart, npclights, worldlights, art
        import struct
        rav = self.game == "wotr"
        t = npclights.RAV_THING if rav else npclights.SL_THING
        catalogue = islesart.catalogue(self.stock)
        ref = catalogue.refs[catalogue.ids["silk-stall-timed"]]
        borrowed = areaart.Imports(self.stock)
        self.stock.build(dict(self.layout, objects=[[None, [520, 520, 0, 0, ref]]]), borrowed=borrowed)
        pic, = borrowed.refs
        self.assertNotEqual(*(art.decode_frame(borrowed.chunks["BMP ", pic], f) for f in (0, 1)))
        memory = bytearray(65536)
        at = t.things + 6*t.size
        struct.pack_into("<H", memory, at+t.picture, pic)
        gd = SimpleNamespace(ds=0, sequel=rav, region=lambda: self.dst,
                             guest=SimpleNamespace(read=lambda a, n: bytes(memory[a:a+n]),
                             write=lambda a, b: memory.__setitem__(slice(a, a+len(b)), b)))
        log = SimpleNamespace(game=gd, _writable=lambda ranges: nullcontext())
        with tempfile.TemporaryDirectory() as dos, patch.object(worldlights, "listed", return_value={6, 7}):
            Path(dos, self.game+"-areas.json").write_text(json.dumps({self.dst: [None, None, [pic]]}))
            areaweather.attach(gd, dos)
            for hour, expected in [(17, 0), (18, 1), (23, 1), (5, 1), (6, 0)]:
                areaweather.shutters(log, hour*3600 - game.CLOCK_START)
                self.assertEqual(memory[at+t.slot+2], expected)
                self.assertEqual(memory[at+t.size+t.slot+2], 0)

    def test_free_areas(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            rows = areas.slots(self.stock)
            self.assertEqual([s.number for s in rows if s.free], sorted(areas.FREE[self.game]))
            folder = Path(tmp, self.game)
            folder.mkdir()
            path = folder / self.example
            path.write_text(json.dumps(self.layout))
            used = [s for s in areas.slots(self.stock) if not s.free]
            self.assertEqual([s.number for s in used], [self.dst])
            self.assertIn(self.example, used[0].state)
            self.assertEqual(used[0].path, path)
            unnamed = dict(self.layout)
            unnamed.pop("name", None)
            path.write_text(json.dumps(unnamed))
            slot = next(s for s in areas.slots(self.stock) if s.path == path)
            self.assertEqual(slot.state.count(path.stem), 1)
            areas.check_slot(self.stock, self.layout, path)
            with self.assertRaisesRegex(ValueError, self.example):
                areas.check_slot(self.stock, self.layout, folder / "second.json")

    def test_modified_game_folder(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            fake = Path(tmp)
            raw = self.stock.files["GPLDATA.GFF"].read_bytes()
            (fake / "GPLDATA.GFF").write_bytes(raw)
            name = self.stock.filename(self.dst)
            (fake / name.lower()).touch()
            stock = areas.Stock(fake, self.game)
            slot = next(s for s in areas.slots(stock) if s.number == self.dst)
            self.assertFalse(slot.free)
            self.assertIn(name, slot.reason)
            (fake / name.lower()).unlink()
            chunks = gff.read_gff(raw)
            areas.doorway(chunks, self.layout)
            (fake / "GPLDATA.GFF").write_bytes(gff.write_gff(raw, chunks))
            slot = next(s for s in areas.slots(areas.Stock(fake, self.game)) if s.number == self.dst)
            self.assertFalse(slot.free)
            self.assertIn("moves here", slot.reason)

    def test_save_as_rejects_a_duplicate(self):
        from dsloader import editor
        window = self.editor_window()
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            folder = Path(tmp, self.game)
            folder.mkdir()
            window.path = folder / self.example
            window.save()
            other = folder / "duplicate.json"
            with patch.object(editor.filedialog, "asksaveasfilename", return_value=str(other)), \
                    patch.object(editor.messagebox, "askyesno", return_value=False) as ask:
                window.save(True)
            self.assertIn(f"which {self.example} has", ask.call_args.args[1])
            self.assertFalse(other.exists())

    def editor_window(self):
        import tkinter as tk
        from dsloader import editor
        try:
            root = tk.Tk()
        except tk.TclError as e:
            self.skipTest(f"No Tk display: {e}")
        self.addCleanup(root.destroy)
        for box in ("showerror", "askyesno"):  # (one that nobody answers would hold the test for good)
            asked = patch.object(editor.messagebox, box, side_effect=AssertionError)
            asked.start()
            self.addCleanup(asked.stop)
        window = editor.Editor(root)
        window.start(self.stock, self.layout)
        root.update_idletasks()
        return window

    def test_slot_dialog_scroll(self):
        import tkinter as tk
        editor = self.editor_window()
        root = editor.root
        root.update()
        rows = [areas.Slot(n, "", Path("a"*120 + ".json"), "") for n in range(30)]
        rows.append(areas.Slot(31, "", None, ""))
        with patch.object(areas, "slots", return_value=rows):
            for source in (None, self.src):
                editor.free_areas(source)
                root.update()
                dialog = root.grab_current()
                panel, = dialog.winfo_children()
                body = panel.winfo_children()[-1]
                canvas, = body.grid_slaves(row=1, column=0)
                bar, = body.grid_slaves(row=2)
                y = bar.winfo_rooty()
                self.assertLessEqual(y + bar.winfo_height(), root.winfo_screenheight())
                self.assertLessEqual(dialog.winfo_rootx()+dialog.winfo_width(), root.winfo_screenwidth())
                listing, = canvas.winfo_children()
                row, = listing.grid_slaves(row=1, column=1)
                row.event_generate("<MouseWheel>", delta=-120)
                root.update()
                self.assertGreater(canvas.yview()[0], 0)
                canvas.yview_moveto(1)
                root.update()
                self.assertEqual(bar.winfo_rooty(), y)
                actions = [w["text"] for w in bar.winfo_children() if isinstance(w, tk.Button)]
                self.assertEqual(actions, ["Close"] if source is None else ["Create", "Close"])
                dialog.destroy()

    def test_free_numbers_in_a_row_share_a_line(self):
        editor = self.editor_window()
        rows = [areas.Slot(n, "", Path("mine.json") if n == 48 else None, "") for n in (17, 46, 47, 48, 49, 50, 51)]
        with patch.object(areas, "slots", return_value=rows), \
                patch.object(editor.menu, "label", wraps=editor.menu.label) as label:
            editor.free_areas(self.src)
        words = [call.args[1] for call in label.call_args_list]
        self.assertEqual([w for w in words if w[0].isdigit()], ["17", "46 to 47", "48", "49 to 51"])
        editor.root.grab_current().destroy()

    def test_shadow_tiles_in_region(self):
        from dsloader import areaart, areashadows, gff
        layout = dict(self.layout, grid=[[x, y, 0] for y in range(6) for x in range(6)],
                      tiles=[[x, 2, {"art": "grey-isles/shore", "tile": 1}] for x in range(5)])
        plain, _ = self.stock.build(layout)
        layout["shadows"] = {"paint": [[2, 2, "full"], [3, 2, "full"], [4, 2, "west"]]}
        imports = areaart.Imports(self.stock)
        region, _ = self.stock.build(json.loads(json.dumps(layout)), borrowed=imports)
        template = self.stock.files[self.stock.filename(self.src)].read_bytes()
        built = gff.read_gff(gff.write_gff(template, region))
        self.assertEqual(built["GMAP", self.dst], plain["GMAP", self.dst])
        self.assertEqual(built["ETAB", self.dst], plain["ETAB", self.dst])
        ground = built[self.stock.ground, self.dst]
        self.assertEqual(ground[258], ground[259])
        self.assertEqual(imports.shadow_tiles, 2)
        def pixels(i):
            return areashadows.pixels(built["TILE", ground[i]])
        lit, dark, west = pixels(257), pixels(258), pixels(260)
        self.assertNotEqual(lit, dark)
        self.assertEqual(west, [dark[y][:y+1] + lit[y][y+1:] for y in range(16)])

    def test_editor_shadows(self):
        from types import SimpleNamespace
        window = self.editor_window()
        window.switch("Shadows")
        window.set_zoom(2, 0, 0)
        before = json.dumps(window.layout)
        window.press(SimpleNamespace(x=80, y=80, state=4))
        window.release(SimpleNamespace(x=144, y=144))
        self.assertEqual(len(window.layout["shadows"]["paint"]), 9)
        window.undo()
        self.assertEqual(json.dumps(window.layout), before)
        at = [72, 84, {"art": "grey-isles/tent"}]
        window.layout.setdefault("objects", []).append([None, [72, 84, 0, 0, at[2]]])
        window.draw()
        window.shadow_brush = "scenery"
        window.press(SimpleNamespace(x=144, y=168, state=0))
        self.assertEqual(window.layout["shadows"]["scenery"], [at])
        self.assertGreater(window.borrowed.shadow_tiles, 0)
        window.show_shadows = False
        window.draw()
        self.assertEqual(window.shown[self.stock.ground, self.dst], window.borrowed.lit_ground)
        window.switch("Objects")
        window.select(window.nearest(72, 84))
        row = list(window.placed[window.selected])
        row[0] = 99
        window.replace(row)
        self.assertEqual(window.layout["shadows"]["scenery"][0][0], 99)
        window.replace(None)
        self.assertFalse(window.layout["shadows"]["scenery"])

    def test_terrain_tools(self):
        from dsloader import terrain
        from types import SimpleNamespace
        window = self.editor_window()
        window.set_zoom(2, 0, 0)
        window.art_source("isles")
        start = SimpleNamespace(x=144, y=144, state=4)
        end = SimpleNamespace(x=80, y=80)
        self.assertIn("Rose sand on Silt", window.shapes["values"])
        window.tool.set("Rose sand on Silt")
        before = json.dumps(window.layout)
        window.press(start)
        window.drag(end)
        window.release(end)
        self.assertEqual(window.tile_refs[2, 2], (256, 67 if self.game == "sl" else 63))
        self.assertEqual(window.tile_refs[4, 4], (256, 67 if self.game == "sl" else 63))
        self.assertEqual(window.tile_refs[1, 1], (256, 28))
        self.assertEqual(window.tile_refs[5, 5], (256, 21))
        window.undo()
        self.assertEqual(json.dumps(window.layout), before)
        window.donor.set("tunnel")
        window.catalogue()
        window.tool.set("Broken paving on Dirt")
        window.press(end)
        window.drag(SimpleNamespace(x=208, y=80))
        window.release(SimpleNamespace(x=208, y=80))
        for col in range(2, 7):
            self.assertEqual(window.tile_refs[col, 2], (257, 125 if self.game == "sl" else 77))
        window.pick(end)
        self.assertEqual(window.tool.get(), terrain.SINGLE)
        window.tool.set(terrain.STAMP)
        window.press(start)
        window.release(start)
        self.assertEqual([window.tile_refs[x, y][1] for y in (4, 5) for x in (4, 5)], [13, 14, 15, 16])
        window.switch("Blocking")
        window.brush.set("64")
        window.press(start)
        window.release(end)
        self.assertEqual(window.region["GMAP", self.dst][areas.square(3, 3)], 64)
        window.path = areas.LAYOUTS / "paint.json"
        window.save()
        layout = json.loads(window.path.read_text())
        self.assertNotIn("brush", layout)
        built, _ = self.stock.build(layout)
        self.assertEqual(built[self.stock.ground, self.dst], window.region[self.stock.ground, self.dst])

    def test_zoom_pan_and_status(self):
        from types import SimpleNamespace
        window = self.editor_window()
        self.assertIn("Ground", window.status.get())
        window.set_zoom(2, 0, 0)
        # A 32-pixel square. These points straddle the right edge of (2, 3).
        point = SimpleNamespace(x=95, y=100)
        window.press(point)
        window.release(point)
        self.assertEqual(window.layout["tiles"][-1][:2], [2, 3])
        window.switch("Blocking")
        self.assertIn("Blocking", window.status.get())
        window.brush.set("64")
        window.pan(1, 0)
        window.press(SimpleNamespace(x=96, y=100))
        window.drag(SimpleNamespace(x=129, y=100))
        window.release(SimpleNamespace(x=129, y=100))
        self.assertEqual(window.layout["grid"][-2:], [[6, 3, 64], [7, 3, 64]])
        before = window.point(point)
        window.map.event_generate("<Control-MouseWheel>", x=point.x, y=point.y, delta=120)
        self.assertEqual(window.zoom, 3)
        self.assertEqual(window.point(point), before)
        if window.x11:
            window.map.event_generate("<Control-Button-5>", x=point.x, y=point.y)
            self.assertEqual(window.zoom, 2)
            window.map.event_generate("<Control-Button-4>", x=point.x, y=point.y)
            self.assertEqual(window.zoom, 3)
        window.switch("Objects")
        self.assertIn("Objects", window.status.get())
        self.assertNotIn("paint", window.status.get())
        window.space_key(True)
        window.press(point)
        window.drag(SimpleNamespace(x=47, y=100))
        window.release(point)
        window.space_key(False)
        self.assertGreater(window.point(point)[0], before[0])
        self.assertNotIn("objects", window.layout)

    def test_names_and_imports(self):
        window = self.editor_window()
        creature, item = (("Wyvern Master", 5), 1011) if self.game == "sl" else (("Aravinda", 2), 615)
        name, n = creature
        window.switch("Objects")
        window.brush.set(name.lower())
        window.find()
        self.assertEqual(window.brush.get(), str(n))
        self.assertIn(name, window.status.get())
        self.assertEqual(window.menu.names[item], "Gythka")
        window.brush.set(str(item))
        window.find()
        self.assertIn("Gythka", window.status.get())
        window.switch("Ground")
        donor, tile = (3, 1) if self.game == "sl" else (1, 0)
        window.layout["tiles"].append([1, 1, donor, tile])
        window.draw()
        window.catalogue()
        self.assertIn((donor, tile), zip(window.tile_sources, window.items))

    def test_drag_both_doorways(self):
        from types import SimpleNamespace
        window = self.editor_window()
        window.set_zoom(2)
        window.locate()
        for side, keys in ((False, ("inside", "enter")), (True, ("outside", "leave"))):
            self.assertEqual(bool(window.neighbour), side)
            for key in keys:
                record = window.layout["door"][key]
                x, y = record[:2]
                here = SimpleNamespace(x=x*32+8-window.map.canvasx(0), y=y*32+8-window.map.canvasy(0))
                there = SimpleNamespace(x=here.x+32, y=here.y)
                window.press(here)
                window.drag(there)
                window.release(there)
                self.assertEqual(window.layout["door"][key][:2], [x+1, y])
                window.undo()
                self.assertEqual(window.layout["door"][key][:2], [x, y])
            window.flip()

    def test_editor_paint_and_place(self):
        from types import SimpleNamespace
        window = self.editor_window()
        with tempfile.TemporaryDirectory() as tmp:
            first = SimpleNamespace(x=4, y=4)
            last = SimpleNamespace(x=41, y=5)
            window.choose(SimpleNamespace(x=25, y=30))
            window.press(first)
            window.drag(last)
            window.release(last)
            self.assertEqual(window.region[self.stock.ground, self.dst][:3], bytes([int(window.brush.get())])*3)
            window.mode.set("Blocking")
            window.tools()
            window.brush.set("192")
            window.press(first)
            window.release(first)
            self.assertEqual(window.region["GMAP", self.dst][0], 192)
            window.mode.set("Objects")
            window.tools()
            window.choose(SimpleNamespace(x=34, y=40))
            count = len(window.placed)
            window.press(first)
            window.release(first)
            self.assertEqual(len(window.placed), count + 1)
            window.press(first)
            window.release(last)
            window.mirror()
            self.assertEqual(window.placed[window.selected][:4], (41, 5, 0, 136 if self.game == "sl" else 128))
            window.delete()
            self.assertEqual(len(window.placed), count)
            window.undo()
            window.path = Path(tmp) / "layout.json"
            window.save()
            self.assertEqual(json.loads(window.path.read_text()), window.layout)
            self.assertEqual(self.stock.build(window.layout)[0], window.region)

    def test_reject_invalid_edits(self):
        for edit in (dict(area=99), dict(grid=[[128, 0, 1]]), dict(grid=[[0, 0, 256]]),
                     dict(objects=[[-1, None]]), dict(game="unknown")):
            with self.assertRaises(ValueError):
                self.stock.build(dict(self.layout, **edit))


class SL(AreaChecks, unittest.TestCase):
    game, example = "sl", "desert.json"

    def test_edit_lamp_switch(self):
        from dsloader import islesart
        window = self.editor_window()
        for name in islesart.LAMP_SWITCHES:
            ref = {"art": "grey-isles/" + name}
            window.start(self.stock, dict(self.layout, objects=[[None, [88, 88, 0, 8, ref]]]))
            window.switch("Objects")
            window.select(next(i for i, row in enumerate(window.placed)
                               if window.borrowed.refs.get(abs(row[-1])) == ref))
            with patch.object(window.menu, "ask", return_value=None) as ask:
                window.properties()
                ask.assert_called_once()

    def test_copied_wall_budget_matches_installed_files(self):
        from dsloader import areaart, arealimits
        stock = self.stock
        # Area 38 and slot 12 have no walls. Slot 32 starts with 30 banks.
        # Choose small distinct scenery banks to isolate the picture limit.
        scenery = {}
        for (kind, obj), record in stock.objects.items():
            if kind == "OJFF" and ("RDFF", obj) not in stock.objects and 0 < obj < 32768:
                pic = int.from_bytes(record[12:14], "little")
                if ("BMP ", pic) in stock.objects:
                    scenery.setdefault(pic, obj)
        smallest = sorted(scenery, key=lambda pic: (len(stock.objects["BMP ", pic]), pic))[:267]
        rows = [[i, None] for i in range(len(stock.region(38)["ETAB", 38]) // areas.OBJECT.size)]
        rows.extend([None, [64 + i % 20 * 48, 64 + i // 20 * 48, 0, 0, -scenery[pic]]]
                    for i, pic in enumerate(smallest))

        for objects, count in (([], 53), (rows, 272)):
            with self.subTest(pictures=count), tempfile.TemporaryDirectory() as tmp, patch.object(
                    areas, "LAYOUTS", Path(tmp)):
                dos = Path(tmp)
                (dos / "sl").mkdir()
                scripts = dos / kalzith.SCRIPTS_FILE
                scripts.write_bytes(stock.files["GPLDATA.GFF"].read_bytes())
                layouts = [dict(version=1, game="sl", source=38, area=n, objects=objects) for n in (12, 32)]
                expected = arealimits.preview(stock, layouts[0])[3:5]
                self.assertEqual(expected[0].used, count)
                for layout in layouts:
                    usage = arealimits.preview(stock, layout)
                    self.assertEqual(usage[3:5], expected)
                    arealimits.require_room(usage)
                    (dos / "sl" / f"{layout['area']}.json").write_text(json.dumps(layout))

                self.assertIsNone(areas.install(stock.folder, dos, "sl"))
                self.assertFalse(areas.LEFT_OUT)
                chunks = gff.read_gff(scripts.read_bytes())
                for layout in layouts:
                    n = layout["area"]
                    region = gff.read_gff((dos / stock.filename(n, True)).read_bytes())
                    imports = areaart.Imports(stock)
                    imports.layout = layout
                    self.assertEqual(arealimits.measure(imports, region, chunks, {})[3:5], expected)


class WotR(AreaChecks, unittest.TestCase):
    game, example = "wotr", "tyr.json"

    def test_paint_zero_and_import_tile_zero(self):
        # Use open ground so objects and walls cannot cover either square.
        x, y = 33, 40
        self.layout = dict(game="wotr", version=1, source=68, area=68,
                           tiles=[[x, y, 68, 0], [x+1, y, 61, 0]])
        window = self.editor_window()
        at = areas.square(x, y)
        clear, imported = window.region["MAP ", 68][at:at+2]
        self.assertEqual(clear, 0)
        self.assertNotEqual(imported, 0)
        self.assertEqual(window.region["TILE", imported], self.stock.region(61)["TILE", 0])
        left, top = x*16, y*16
        self.assertIsNone(window.bitmap.crop((left, top, left+16, top+16)).getbbox())
        self.assertIsNotNone(window.bitmap.crop((left+16, top, left+32, top+16)).getbbox())

    def test_fountain_palette_is_local_and_uses_stay_attached(self):
        from dsloader import areaart, areastory
        for area in (56, 58):
            imp = areaart.Imports(self.stock)
            actor = {"at": [240, 312, 2951], "water": {}}
            layout = dict(self.layout, source=area, actors=[actor],
                          objects=[[None, [240, 312, 0, 0, 2951]]])
            region, _ = self.stock.build(layout, borrowed=imp)
            private = imp.fountains[2951]
            self.assertEqual(imp.layout["actors"][0]["at"][-1], private)
            self.assertEqual(actor["at"][-1], 2951)
            self.assertEqual(imp.refs[private], 2951)
            old = int.from_bytes(self.stock.objects["OJFF", 2951][12:14], "little")
            self.assertNotEqual(imp.chunks["BMP ", private], self.stock.objects["BMP ", old])
            scripts = dict(self.stock.scripts)
            areas.doorway(scripts, layout)
            changes = areastory.compile_story(imp, region, scripts)
            self.assertEqual(changes["OJFF", 20000], imp.chunks["OJFF", private])
