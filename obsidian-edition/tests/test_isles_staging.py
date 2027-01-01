"""The staged art can be walked without enlisting any encounters."""
import collections
import itertools
import json
import re
import struct
import os
import sys
import unittest
from pathlib import Path

MOD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOD))
from dsloader import (areaart, areacheck, arealimits, areapowers, areas, areasheet, areastory, art, dataitems, game, idle, idlepeople,
                      isles, islesart, islesrules, monsters, sizes)

SL = os.environ.get("DSUN_SL")
LIVE = MOD / "areas/sl"
STAGE = MOD / "areas/sl"  # Acts 2 to 4 ship (Daaki, 2026-12-22)


def checked(stock, layout, region):
    """What Check area finds, but for where people stand, which scenes they walk past and how a talk runs: the maps'
    owners weigh those."""
    return [f for f in areacheck.check(stock, layout, region)
            if not re.search("past the end|way round|even rows|replies show at once|only one reply|other questions", f.text)]


class Pictures(unittest.TestCase):
    def test_alternate_frames(self):
        pairs = [("glyph-door", "glyph-open"), ("hold-bars", "hold-open"), ("crawl-seal", "crawl-open")]
        pairs.extend((f"{kind}-stall", f"{kind}-stall-shut") for kind in ("spice", "silk", "relic"))
        for name, alternate in pairs:
            def frame(key, index):
                path = isles.ROOT / "scenery/sl" / (key + ".chunk")
                return art.decode_frame(path.read_bytes(), index)
            first = frame(name, 0)
            second = frame(name, 1)
            self.assertEqual(first[:2], second[:2])
            self.assertNotEqual(first, second)
            self.assertEqual(second, frame(alternate, 0))

    def test_tents_huts_and_stalls_throw_shade_past_themselves(self):
        for name, size in islesart.SHADED.items():
            chunk = (isles.ROOT / "scenery/sl" / (name + ".chunk")).read_bytes()
            for frame in range(struct.unpack_from("<H", chunk, 4)[0]):
                width, height, rows = art.decode_frame(chunk, frame)
                with self.subTest(name=name, frame=frame):
                    shade = [(x, y) for y, row in enumerate(rows) for x, p in enumerate(row) if p in islesart.SHADE]
                    self.assertGreater(width, size[0])
                    self.assertGreaterEqual(height, size[1])
                    # South-east only: more of it right of the middle, none above the walls' feet.
                    self.assertGreater(sum(x for x, _ in shade)/len(shade), size[0]/2)
                    self.assertGreater(min(y for _, y in shade), size[1]*2//3)

    def test_drawn_shade_takes_the_map_colours(self):
        for name, (width, height) in islesart.SHADED.items():
            for source, colours in ((7, {117, 118, 119, 120}), (9, {89, 90, 91, 92}), (35, set())):
                chunks = {}
                islesart.place(chunks, "sl", name, 9000, 9100, source)
                used = {p for row in art.decode_frame(chunks["BMP ", 9100])[2] for p in row}
                with self.subTest(name=name, source=source):
                    # (the pieces themselves use none of these runs)
                    self.assertEqual(used & {*range(88, 93), *range(117, 121)}, colours)
                    self.assertEqual(struct.unpack_from("<hh", chunks["OJFF", 9000], 2), (width//2, height-3))

    def test_sl_poses_have_their_own_feet(self):
        for name in ("patriarch", "matriarch", "daughter", "guard", "agent", "dirssa",
                     "chief", "warrior", "female", "druid", "doppelganger", "ruler"):
            # The historical banks sometimes anchor below the last
            # opaque row. Preserve those exact Wake registration points.
            original = json.loads((isles.ROOT / "anchors.json").read_bytes())[name]
            self.assertEqual(isles.bank(name, True), original)
            for part, anchors in isles.bank(name).items():
                chunk = isles.picture(name, part, False)
                for i, (x, y) in enumerate(anchors):
                    w, h, _ = art.decode_frame(chunk, i)
                    if name in isles.BEARERS:  # (as the game stands the original: just under its last row)
                        h += 1
                    self.assertTrue(0 <= x < w and 0 <= y < h, (name, part, i))

    def test_a_weapon_held_out_does_not_push_its_bearer(self):
        """Both games stand a picture on its middle, but for steps with the flag 40h, which name the foot point."""
        for name in isles.BEARERS:
            for rav, change in itertools.product((False, True), (False, True) if name == "guard" else (False,)):
                data, points = isles.motion(name, rav, change), isles.bank(name, rav)
                for frame, _, flags, _, _, x, y, _ in struct.iter_unpack("<BBBbbBBB", data[72:]):
                    part = "change" if change else "combat" if flags & 32 else "base"
                    if flags & 4:  # (to the west the picture is turned round, and its foot point with it)
                        x = art.decode_frame(isles.picture(name, part, rav), frame)[0] - x
                    self.assertTrue(flags & 0x40, name)
                    self.assertEqual([x, y], points[part][frame])
            for i, (_, y) in enumerate(isles.bank(name)["base"]):  # (feet on the ground; a shaft may end a dot lower)
                self.assertIn(art.decode_frame(isles.picture(name, "base", False), i)[1] - y, (0, 1), (name, i))
            # In the blow from behind the weapon is all on one side, so the body stands far off the picture's middle.
            width = art.decode_frame(isles.picture(name, "combat", False), 5)[0]
            self.assertGreaterEqual(abs(isles.bank(name)["combat"][5][0] - width // 2), 5, name)
        self.assertFalse(any(step[2] & 0x40 for step in struct.iter_unpack("<BBB5x", isles.motion("agent", False)[72:])))

    def test_a_bearer_who_breathes_stands_on_the_same_place(self):
        """To the west the picture is turned round, and so is the foot point of every drawing of the breath."""
        for name, rav in itertools.product(isles.BEARERS, (False, True)):
            script = isles.motion(name, rav)
            picture, places, loops = idle.breathing(isles.picture(name, "base", rav), script, poses=idlepeople.POSES)
            shown = [step for step in idle.steps(idle.idling(script, places, loops)) if step[2] & idle.IDLE and not step[2] & idle.JUMP]
            self.assertTrue(any(step[2] & idle.MIRROR for step in shown), name)
            for step in shown:
                width, _ = idle.frame_size(picture, step[0])
                self.assertTrue(step[2] & idle.FOOT, name)
                self.assertEqual(places[step[0]], (width - step[5] if step[2] & idle.MIRROR else step[5], step[6]), (name, step[0]))


@unittest.skipUnless(SL, "needs Shattered Lands")
class Staging(unittest.TestCase):
    def test_scenery_shade_takes_the_map_colours(self):
        layout = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
        imports = areaart.Imports(self.stock)
        region, _ = self.stock.build(layout, borrowed=imports)
        pillar = imports.fountains[10158]
        self.assertEqual(imports.refs[pillar], 10158)
        placed = [row[4] for row in areas.OBJECT.iter_unpack(region["ETAB", 24])]
        self.assertNotIn(-10158, placed)
        self.assertEqual(placed.count(-pillar), sum(1 for _, row in layout["objects"] if row and row[-1] == -10158))
        pic, = struct.unpack_from("<H", self.stock.objects["OJFF", 10158], 12)
        before = art.decode_frame(self.stock.objects["BMP ", pic])[2]
        after = art.decode_frame(imports.chunks["BMP ", pillar])[2]
        self.assertEqual(after, [[p + 6 if p is not None and 80 <= p < 86 else p for p in row] for row in before])

    def test_isles_sets_number_past_a_map(self):
        # Only the map is held to 255 designs. The game's own areas stop there too.
        layout = {"version": 1, "game": "sl", "source": 9, "area": 36, "fill": 1, "grid": [], "objects": [],
                  "tiles": [[4, 4, {"art": "grey-isles/market", "tile": 260}]]}
        region, _ = self.stock.build(layout)
        self.assertEqual(region["TILE", region["RMAP", 36][4*areas.COLS+4]],
                         islesart.tile("sl", islesart.DONORS["market"], 260, self.stock.scripts["PAL ", 9]))
        with self.assertRaises(ValueError):
            self.stock.build(dict(layout, tiles=[[4, 4, 10, 260]]))

    def test_an_action_follows_its_recoloured_scenery(self):
        # The editor places scenery by negative number and names it by the positive one in actors.
        for source, dst, obj in ((35, 24, 10158), (30, 22, 10158), (9, 36, 9008)):
            with self.subTest(source=source):
                layout = {"version": 1, "game": "sl", "source": source, "area": dst, "fill": 1,
                          "tiles": [], "grid": [], "objects": [[None, [200, 304, 0, 0, -obj]]],
                          "actors": [{"at": [200, 304, obj], "use": {"actions": [{"message": "A worn stone."}]}}],
                          "shadows": {"scenery": [[200, 304, obj]]}}
                imports = areaart.Imports(self.stock)
                region, chunks = self.stock.build(layout, borrowed=imports)
                self.assertEqual(imports.layout["actors"][0]["at"], [200, 304, imports.fountains[obj]])
                scripts = {**self.stock.scripts, **chunks}
                areas.doorway(scripts, layout)
                areastory.compile_story(imports, region, scripts)

    def test_tunnel_replacements_share_only_their_own_reservations(self):
        for folder in (LIVE, STAGE):
            path = folder / "collapsed-tunnel.json"
            layout = json.loads(path.read_bytes())
            with self.subTest(path=path):
                self.assertEqual(layout["area"], 22)
                areas.check_slot(self.stock, layout, path)
                taken = areastory.reservations("sl", path)
                self.assertNotIn(170, taken)
                areastory.validate_flags(self.stock, layout["flags"], taken, layout.get("counters", {}))
        for other in (LIVE / "third.json", STAGE / "other.json", MOD / path.name):
            with self.subTest(other=other):
                with self.assertRaisesRegex(ValueError, "collapsed-tunnel.json"):
                    areas.check_slot(self.stock, layout, other)
                with self.assertRaisesRegex(ValueError, "collapsed-tunnel.json"):
                    areastory.validate_flags(self.stock, {"Other": 170}, areastory.reservations("sl", other))

    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(SL, "sl")

    def test_existing_tunnel_objects_and_drawing_order(self):
        layout = json.loads((LIVE / "collapsed-tunnel.json").read_bytes())

        def build(source):
            imports = areaart.Imports(self.stock)
            region, extra = self.stock.build(source, borrowed=imports)
            scripts = dict(self.stock.scripts)
            areas.apply_art(scripts, source, extra)
            areas.doorway(scripts, source)
            edits = areastory.compile_story(imports, region, scripts)
            # (the numbers of the map's own things from 20000 on are given in turn, so fewer of them move the rest)
            rows = [(*row[:4], "own" if row[4] <= -20000 else row[4]) for row in areas.OBJECT.iter_unpack(region["ETAB", 22])]
            self.numbered = list(areas.OBJECT.iter_unpack(region["ETAB", 22]))
            return rows, imports, edits

        fitted = {tuple(row[:2]) for _, row in layout["objects"][-4:]}
        old, _, _ = build(dict(layout, objects=layout["objects"][:-4],
                               actors=[a for a in layout["actors"] if tuple(a["at"][:2]) not in fitted]))
        new, imports, edits = build(layout)
        self.assertEqual(new, sorted(new, key=lambda row: row[1]))
        additions = [row for row in new if tuple(row[:2]) in fitted]
        self.assertEqual([row for row in new if tuple(row[:2]) not in fitted], old)
        self.assertEqual(len(additions), 4)
        self.assertCountEqual([row[-1]["art"].split("/")[1] for _, row in layout["objects"][-4:]],
                              [*islesart.LAMP_SWITCHES, "crawl-seal"])
        switches = {(x // 16, y // 16): -n for x, y, _, flags, n in self.numbered
                    if ("RDFF", -n) in imports.chunks or ("RDFF", -n) in edits}
        lamps = [switches[pos] for pos in [(52, 16), (57, 20), (59, 52), (89, 68), (95, 59)]]
        self.assertEqual(len(set(lamps)), 5)
        self.assertTrue(all(row[3] & 8 for row in additions))
        self.assertIn((1736, 383), [row[:2] for row in additions])

    def test_the_druids_grey_scale_is_armour(self):
        # The chest is metal scale +2 with Resist Fire while worn (AC bonus 5 in its box), the helm a metal
        # helm made +2 (AC bonus 3): plan section 5, Daaki's picks of 21 December, played 2026-12-22.
        layout = json.loads((STAGE / "druids-isle.json").read_bytes())
        imports = areaart.Imports(self.stock)
        self.stock.build(layout, borrowed=imports)
        table = self.stock.scripts["IT1R", 1]
        for key, ac, power, value in (("chest", 3, 88, 40000), ("helm", 1, 0, 30000)):
            with self.subTest(key):
                obj = imports.item_ids[key]
                record = areastory.item(imports.chunks, obj)
                base = struct.unpack_from("<H", record, 10)[0]
                kind = imports.types[obj]
                self.assertEqual((kind[8], kind[18], kind[9]), (4, ac, table[20 * base + 9]))  # metal, AC, slot
                self.assertEqual((record[20], record[15], struct.unpack_from("<H", record, 2)[0]), (2, power, power))
                self.assertEqual(struct.unpack_from("<H", record, 6)[0], value)

    def test_the_twelve_captives_are_weaker_than_adults(self):
        pens = json.loads((LIVE / "tsalaxa-outpost.json").read_bytes())
        young = [a["at"][2] for a in pens["actors"] if a.get("group") == "Young"]
        self.assertEqual(len(young), 12)
        for n, ref in enumerate(young, 20201):
            rows, _ = dataitems.records(isles.creature(self.stock, self.stock.objects, ref, n))
            sheet = areasheet.read(rows, False)
            self.assertEqual([sheet[k] for k in ("name", "level 1", "base CON", "hp", "max hp", "thac0",
                                                 "dice 1", "sides 1", "bonus 1", "award")],
                             ["Ssurran Young", 2, 12, 9, 9, 19, 1, 4, 0, 65])
            self.assertEqual(tuple(sheet[k] for k in sheet if k.startswith("save ")), (14, 16, 15, 17, 17))
            self.assertLess(sheet["hp"], islesrules.SSURRAN.hp)
            self.assertGreater(sheet["thac0"], islesrules.SSURRAN.thac0)

    def test_the_foes_carry_their_gear(self):
        # Terrors of the Desert's silt runner (PDF p. 82): two claws and a bite, or one blow by weapon; the
        # spearmen's javelin is ours (1d6, thrown as the chatkcha). Talking guards a fight or ambush names may
        # carry loot; one nobody fights may not (2026-12-22, the user's ask).
        self.assertEqual(islesrules.SILT_RUNNER.strikes, ((2, 1, 3, 0), (1, 1, 6, 0)))
        self.assertEqual((islesrules.SILT_LEADER.level, islesrules.SILT_LEADER.ac, islesrules.SILT_LEADER.xp), (4, 6, 120))
        # The spearmen and leaders bite beside their weapon (the user's ask, 2026-12-22).
        for armed in (islesrules.SILT_SPEARMAN, islesrules.SILT_LEADER):
            self.assertEqual(armed.strikes[1], (1, 1, 6, 0))
        sands = json.loads((STAGE / "far-sands.json").read_bytes())
        self.assertEqual(sands["items"]["javelin"]["icon"], "javelin")
        spear = [a for a in sands["actors"] if isinstance(a["at"][2], dict) and a["at"][2].get("art") == "grey-isles/silt-spearman"]
        self.assertTrue(spear and all(a["loot"] == [1186, {"item": "javelin"}] for a in spear))
        house = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
        guard = next(a for a in house["actors"] if a.get("group") == "Pens guard")
        self.assertEqual(guard["mood"], "talk")
        self.assertTrue(areastory.fought(house, guard))
        # The guards and the captain take their AC from what they wear: bare sheets, leather on, the captain's
        # second Inixhide (the user's ask, 2026-12-22).
        armed = [a for a in house["actors"] if a.get("group") in ("Pens guard", "House guards")]
        self.assertEqual(len(armed), 6)
        for a in armed:
            self.assertEqual(a["at"][2]["stats"]["ac"], 10)
            self.assertEqual(a["at"][2]["stats"]["abilities"], [17, 18, 18, 12, 16, 12])
            self.assertTrue({1023, 1026} <= set(i for i in a["loot"] if isinstance(i, int)))
        self.assertEqual(sum({"gift": "Inixhide"} in a["loot"] for a in armed), 1)
        self.stock.build(house, borrowed=areaart.Imports(self.stock))
        barracks = next(a for a in house["actors"] if a.get("group") == "Barracks")
        self.assertFalse(areastory.fought(house, barracks))

    def test_people_on_borrowed_bodies_drop_the_bodys_class(self):
        # The traders, Toma, the heir, the hauler, the pilots and Garr are drawn on game bodies (the Sage, Linara, a
        # halfling cleric, an elf). Built, each is a human fighter (the pilots and Garr the mul the figure shows) with
        # no spell list of the donor's (2026-12-23, the gear check).
        for art, race in (("salt-trader", 1), ("survivor", 1), ("heir", 1), ("heir-well", 1), ("survivor-well", 1),
                          ("cell-guard", 1), ("salt-guard", 7)):
            with self.subTest(art):
                ref = {"art": "grey-isles/" + art, "base": isles.base_object(self.stock, art)}
                data = isles.creature(self.stock, self.stock.objects, ref, 30000)
                sheet = dataitems.records(data)[0][1].data
                self.assertEqual((sheet[game.SHEET_RACE], sheet[game.SHEET_CLASSES], sheet[0x3e]), (race, 9, 0))

    def test_the_judges_court_by_the_book(self):
        """Terrors Beyond Tyr's meorty (pp. 70-71) with the numbers of its printed judge, a 15th-level Law-Keeper of Bodach,
        and its thinking zombie (p. 127) two HD over the least the book gives one. The build puts each number on the sheet."""
        judge, guard = islesrules.MEORTY, islesrules.COURT_GUARD
        # The Law-Keeper's 94 hp and THAC0 6, two blows, AC 0, MV 12, 25% magic resistance and 80 PSP.
        self.assertEqual((judge.level, judge.hp, judge.ac, judge.thac0, judge.move, judge.size), (15, 94, 0, 6, 12, "M"))
        self.assertEqual((judge.resistance, judge.psp), (25, 80))
        self.assertEqual(judge.xp, 20000 + 2000 * (judge.level - 10))
        self.assertEqual(judge.strikes, ((2, 1, 6, 0),))
        # "As in life" with a minimum of 5+6 HD and THAC0 15, two blows, 420 XP and 65 for each HD over 5.
        self.assertEqual((guard.level, guard.hp, guard.ac, guard.thac0, guard.move, guard.size, guard.xp),
                         (7, 7 * 9 // 2 + 6, 6, 13, 12, "M", 420 + 65 * 2))
        # DEX, "as in life": the printed zombies have 13 to 17, the printed judges 15 and 17. The judge's 18 is the user's pick.
        self.assertEqual([p.abilities[1] for p in (judge, guard)], [18, 16])
        self.assertEqual(guard.strikes, ((2, 1, 6, 0),))
        # STR 19: one more damage than the book's 18/00 for the judge, and the user's pick for the guards (the book has 18/76, +4).
        self.assertEqual([game.STR_DAMAGE[p.abilities[0]] for p in (judge, guard)], [7, 7])
        self.assertEqual([monsters.ALIGNMENTS[p.alignment][0] for p in (judge, guard)], ["LE", "NE"])
        kinds = areapowers.protections(self.stock)
        self.assertEqual((kinds[judge.sl_kind], kinds[guard.sl_kind]), (["Only +1 or better weapons hurt it."], ["Half damage from fire."]))
        self.assertTrue({"Domination", "Mass Domination", "Life Draining"} <= set(areapowers.choices(self.stock, True)[judge.psionics]))
        layout = json.loads((LIVE / "curse-ruins.json").read_bytes())
        court = [a for a in layout["actors"] if a.get("group") in ("Judge", "Court guards")]
        self.assertEqual(sorted({isles.key(a["at"][2]) for a in court}), ["court-guard", "meorty"])
        for actor in court:
            ref = actor["at"][2]
            rules = isles.profile(ref)
            with self.subTest(isles.key(ref)):
                self.assertEqual(set(ref["stats"]), {"name"})  # (the layout changes none of the numbers)
                rows, _ = dataitems.records(isles.creature(self.stock, self.stock.objects, ref, 30000))
                sheet = areasheet.read(rows, False)
                self.assertEqual([sheet[k] for k in ("level 1", "max hp", "hp", "base ac", "thac0", "base move", "award", "alignment",
                                                     "monster kind", "psionic set", "max psp", "resistance", "spell set")],
                                 [rules.level, rules.hp, rules.hp, rules.ac, rules.thac0, rules.move, rules.xp, rules.alignment,
                                  rules.sl_kind, rules.psionics, rules.psp, rules.resistance, 0])
                self.assertEqual([sheet[k + " 1"] for k in ("halves", "dice", "sides", "bonus")], [4, 1, 6, 0])
                self.assertEqual((sheet["race"], sheet["attacks x2"]), (monsters.UNDEAD_RACE, 4))
                self.assertEqual(tuple(sheet["base " + k] for k in game.ABILITY_NAMES), rules.abilities)
                self.assertEqual(tuple(sheet[k] for k in sheet if k.startswith("save ")), rules.saves(rules.level))
                self.assertEqual(sizes.size(sheet["name"], sheet["race"]), rules.size)

    def test_the_jaguar_and_the_soldier_kanks(self):
        """Both at twice the book's hit dice (the user's pick, 2026-12-25): the jaguar's hind claws on an attack set of
        their own, and the kanks' race the thri-kreen's from 5th level up, which is what paralyzes in both games."""
        jaguar = islesrules.JAGUAR
        self.assertEqual((jaguar.level, jaguar.hp, jaguar.thac0, jaguar.xp), (8, 8 * 9 // 2 + 8 * 5, 13, 1400))
        ref = {"art": "grey-isles/jaguar", "base": isles.base_object(self.stock, "jaguar"), "stats": {"name": "Jaguar"}}
        sheet = areasheet.read(dataitems.records(isles.creature(self.stock, self.stock.objects, ref, 30000))[0], False)
        self.assertEqual([[sheet[f"{k} {n}"] for k in ("halves", "dice", "sides", "bonus")] for n in (1, 2, 3)],
                         [[4, 1, 3, 0], [4, 1, 4, 1], [2, 1, 8, 0]])
        layout = json.loads((LIVE / "far-sands.json").read_bytes())
        soldiers = [a for a in layout["actors"] if a.get("group") == "Soldiers"]
        self.assertEqual(len(soldiers), 5)
        for actor in soldiers:
            sheet = areasheet.read(dataitems.records(isles.creature(self.stock, self.stock.objects, actor["at"][2], 30000))[0], False)
            self.assertEqual([sheet[k] for k in ("race", "level 1", "max hp", "thac0", "award", "base DEX", "base CON")],
                             [8, 6, 51, 15, 650, 16, 18])
            self.assertEqual(sizes.size(sheet["name"], sheet["race"]), "L")
        self.assertEqual(sizes.size("Thri-kreen", 8), sizes.RACES[8])

    def test_the_judges_staff_and_collar(self):
        """Last Word is the game's quarterstaff made +3, casting Bestow Curse on whoever it hits, at the price rule's 20,800 a
        plus and 1,200 for the spell. The collar is gold with no magic, worth the book's treasure as it was rolled."""
        layout = json.loads((LIVE / "curse-ruins.json").read_bytes())
        imports = areaart.Imports(self.stock)
        self.stock.build(layout, borrowed=imports)
        made = {key: areastory.item(imports.chunks, imports.item_ids[key]) for key in ("last-word", "judges-collar")}
        value = {key: struct.unpack_from("<H", record, 6)[0] for key, record in made.items()}
        staff, collar = made["last-word"], made["judges-collar"]
        self.assertEqual(staff[10:12], areastory.item(self.stock.objects, 1019)[10:12])  # (the quarterstaff's type)
        self.assertEqual((staff[20], staff[15], struct.unpack_from("<H", staff, 2)[0]), (3, 105, 105))
        self.assertEqual(areapowers.spell_name(self.stock, 105 - 1), "Bestow Curse")
        self.assertEqual(value, {"last-word": 3 * 20800 + 1200, "judges-collar": 18000})
        self.assertEqual((collar[20], struct.unpack_from("<H", collar, 2)[0]), (0, 0))

    def test_crawlway_approaches(self):
        # Travel is staged. Test the approach to each proposed crossing
        # without adding a live trigger or moving the Act 1 rockfall.
        for path, start, step in (
            (LIVE / "collapsed-tunnel.json", (108, 27), (108, 24)),
            (STAGE / "merchants-isle.json", (30, 39), (30, 35)),
        ):
            layout = json.loads(path.read_bytes())
            region, _ = self.stock.build(layout)
            grid = region["GMAP", layout["area"]]
            x, y = step
            self.assertFalse(areacheck.walkable(grid, x, y - 1))
            self.assertTrue(all(areacheck.walkable(grid, x, j) for j in range(y, start[1] + 1)))
            self.assertIn(start, areacheck.flood(grid, layout["arrivals"], {step}))

    def test_outpost_matches_island(self):
        def build(slug):
            layout = json.loads((STAGE / (slug + ".json")).read_bytes())
            imports = areaart.Imports(self.stock)
            region, _ = self.stock.build(layout, borrowed=imports)
            objects = {}
            for x, y, _, _, obj in areas.OBJECT.iter_unpack(region["ETAB", layout["area"]]):
                name = islesart.scenery(imports.refs.get(-obj))
                objects.setdefault(name, []).append((x // areas.SQ, y // areas.SQ))
            for _, row in layout["objects"]:  # (laid in parts: islesart.cut)
                if row and islesart.scenery(row[-1]) == "warehouse":
                    objects.setdefault("warehouse", []).append((row[0] // areas.SQ, row[1] // areas.SQ))
            return layout, region, objects

        isle, outside, fronts = build("merchants-isle")
        house, inside, backs = build("tsalaxa-outpost")
        self.assertCountEqual(fronts["skimmer-parked-mast-2"], [(46, 88), (73, 88)])
        # Twenty beds for the guards: twelve pallets and eight of the game's own bone beds.
        # The heir lies on the 21st bed in the sickroom (the house, slice B).
        bone = [row for _, row in house["objects"] if row and row[-1] in (-9494, -9528)]
        self.assertEqual((len(backs["pallet"]), len(bone)), (12, 8))
        self.assertEqual([a["at"][:2] for a in house["actors"] if isles.lying(a["at"][2])], [[1632, 720]])
        self.assertEqual(backs["water-trough"], [(77, 66)])

        # The outside pictures stand one square north of the thresholds.
        offsets = []
        for facade, arch in [("house-gate", "hall-arch"), ("warehouse", "freight-arch")]:
            (x, y), = fronts[facade]
            (u, v), = backs[arch]
            offsets.append((u - x, v - (y + 1)))
            self.assertTrue(areacheck.walkable(outside["GMAP", 36], x, y + 1))
            self.assertTrue(areacheck.walkable(inside["GMAP", 24], u, v))
        self.assertEqual(offsets, [(0, 35), (0, 35)])
        dx, dy = offsets[0]

        # The ridge cuts into both slopes and crosses the four rows of facade.
        # At ground level only rows 18 and 19 bridge the two buildings.
        link = {(x, y) for x, y, bank, t in self.stock.tiles(isle)
                if bank == islesart.DONORS["house"] and 215 <= t <= 234}
        self.assertEqual(link, areacheck.squares([86, 12, 4, 11]))

        # Use the installed tile numbers. These two banks provide the roof,
        # facade, passage and sills. All other exterior tiles are landscape.
        ids = {outside["RMAP", 36][areas.square(x, y)]
               for x, y, bank, t in self.stock.tiles(isle)
               if (bank == islesart.DONORS["house"] and (192 <= t <= 199 or 215 <= t <= 234))
               or (bank == islesart.DONORS["market"] and 144 <= t <= 154)}
        shell = {(i % areas.COLS, i // areas.COLS)
                 for i, t in enumerate(outside["RMAP", 36]) if t in ids}
        void = inside["RMAP", 24][0]
        footprint = {(i % areas.COLS - dx, i // areas.COLS - dy)
                     for i, t in enumerate(inside["RMAP", 24]) if t != void}
        self.assertEqual(footprint, shell)  # includes walls, steps and pens
        for y in range(areas.ROWS):
            for x in range(areas.COLS):
                if areacheck.walkable(inside["GMAP", 24], x, y):
                    self.assertIn((x - dx, y - dy), shell)
        self.assertTrue(areacheck.squares([93, 33, 8, 7]) <= shell)
        for x, y in fronts["house-gate"] + fronts["warehouse"]:
            self.assertFalse(any((x, j) in footprint for j in range(y + 2, areas.ROWS)))

    def test_open_glyph_copy(self):
        for name, alternate, at, block, start, target in [
            ("glyph-door", "glyph-open", (1544, 1080), (96, 66), (96, 65), (96, 70)),
            ("hold-bars", "hold-open", (1304, 1096), (81, 68), (81, 69), (81, 66)),
        ]:
            with self.subTest(name=name):
                layout = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
                closed, _ = self.stock.build(layout)
                door, = [row for _, row in layout["objects"]
                         if row and islesart.scenery(row[-1]) == name]
                self.assertEqual(tuple(door[:2]), at)
                self.assertTrue(door[3] & 8)
                self.assertNotIn(target, areacheck.flood(closed["GMAP", 24], [start], set()))

                # Open only this door in memory, leaving the staged map locked.
                door[-1]["art"] = "grey-isles/" + alternate
                layout["grid"].append([*block, 0])
                imports = areaart.Imports(self.stock)
                opened, _ = self.stock.build(layout, borrowed=imports)
                self.assertEqual(closed["ETAB", 24], opened["ETAB", 24])
                gate, = [row for row in areas.OBJECT.iter_unpack(opened["ETAB", 24])
                         if row[:2] == at]
                self.assertEqual(islesart.scenery(imports.refs[-gate[-1]]), alternate)
                expected = bytearray(closed["GMAP", 24])
                self.assertEqual(expected[areas.square(*block)], 64)
                expected[areas.square(*block)] = 0
                self.assertEqual(opened["GMAP", 24], expected)
                self.assertIn(target, areacheck.flood(opened["GMAP", 24], [start], set()))

    def test_scenery_and_routes(self):
        for slug, num, sky, points in (
            ("merchants-isle", 36, "open", [(30, 35), (59, 39), (41, 66), (51, 83), (69, 83),
                                              (63, 30), (88, 41), (126, 57), (72, 44), (121, 57)]),
            ("tribe-village", 16, "open", [(23, 57), (64, 41), (83, 45), (82, 48), (43, 25),
                                            (60, 52), (69, 55), (12, 59), (40, 60), (59, 65), (75, 66)]),
            ("tsalaxa-outpost", 24, "roofed", [(63, 64), (63, 43), (63, 54), (78, 46), (87, 46),
                                               (95, 46), (35, 53), (41, 61), (58, 47), (102, 46), (69, 46),
                                               (49, 61), (77, 72), (71, 51), (53, 54), (88, 54), (96, 65), (81, 69)]),
        ):
            path = STAGE / (slug + ".json")
            layout = json.loads(path.read_bytes())
            self.assertEqual((layout["area"], layout["sky"]), (num, sky))
            # Act 2's content goes in slice by slice: the landing first (the crossing).
            # Then the house (slice B): its people, doors and the patriarch's offer; then the village (C).
            # Acts 3 and 4 add the signet and the relic, given in talk, and the village's
            # questions for Laussa (GPL 78).
            story = {"actors", "triggers", "items", "questions"}
            self.assertFalse(set(layout) & {"door", "actors", "questions", "triggers", "items", "rest"} - story)
            region, extra = self.stock.build(layout)
            # The outpost's rooms are built from the desert town's houses, area 11, in its colours.
            colours = 11 if num == 24 else num
            self.assertEqual(self.stock.scripts["PAL ", colours], extra["PAL ", num])
            self.assertEqual(checked(self.stock, layout, region), [])
            for u in arealimits.preview(self.stock, layout):
                self.assertLessEqual(u.used, u.limit, u.name)
            g = bytearray(region["GMAP", num])
            route = areacheck.flood(g, layout["arrivals"][:1], set())
            self.assertFalse(set(points) - route)
            for _, row in layout["objects"]:
                if row and isinstance(row[-1], dict) and "stats" not in row[-1]:
                    self.assertIsNotNone(islesart.scenery(row[-1]))
            if num == 24:
                # A party must be able to change wings without tripping either
                # exterior exit. Check area also needs a start in each locked room.
                exits = areacheck.squares([62, 65, 3, 1]) | areacheck.squares([87, 76, 3, 1])
                hall, warehouse, pens, hold = (63, 61), (88, 73), (96, 70), (81, 66)
                self.assertEqual(layout["arrivals"], list(map(list, (hall, warehouse, pens, hold))))
                places = {(a["at"][0] // areas.SQ, a["at"][1] // areas.SQ) for a in layout["actors"]
                          if a.get("group") == "Young"}
                self.assertEqual(len(places), 12)
                closed = areacheck.flood(g, [hall], exits)
                self.assertIn(warehouse, closed)
                self.assertTrue({(96, y) for y in range(62, 66)} <= closed)
                self.assertTrue(exits | set(points) <= closed)
                self.assertFalse((places | {pens, hold}) & route)
                self.assertTrue(places <= areacheck.flood(g, [pens], set()))
                g[areas.square(96, 66)] = 0
                self.assertNotIn(hold, areacheck.flood(g, [warehouse], exits))
                g[areas.square(81, 68)] = 0
                opened = areacheck.flood(g, [warehouse], exits)
                self.assertTrue(closed | places | {pens, hold} <= opened)
                self.assertEqual(opened, {(x, y) for x in range(areas.COLS)
                                          for y in range(areas.ROWS) if areacheck.walkable(g, x, y)})
            else:
                lane = [107, 55, 21, 5] if num == 36 else [0, 55, 17, 5]
                self.assertTrue(areacheck.squares(lane) <= route)
                if num == 36:
                    self.assertTrue({(63, y) for y in range(30, 88)} <= route)
                    # Keep both banks accessible but require the pier to cross the silt.
                    self.assertTrue({(12, 58), (27, 29), (51, 70), (70, 70)} <= route)
                    self.assertFalse(any(areacheck.walkable(g, x, 75) for x in (52, 69)))
                    # Every stall needs a customer square, including the relic trader.
                    stalls = {(row[0] // 16, row[1] // 16 + 1) for _, row in layout["objects"]
                              if row and isinstance(row[-1], dict) and row[-1]["art"].endswith("-stall")}
                    self.assertEqual(len(stalls), 7)
                    self.assertTrue(stalls <= route)
                    for rect in ([29, 35, 3, 1], [62, 30, 3, 1], [87, 41, 3, 1]):
                        self.assertTrue(areacheck.squares(rect) <= route)
                    # One continuous roof connects the hall and southeast warehouse.
                    roof = (areacheck.squares([25, 6, 29, 23]) | areacheck.squares([54, 4, 19, 26])
                            | areacheck.squares([73, 5, 34, 13]) | areacheck.squares([85, 18, 6, 2])
                            | areacheck.squares([75, 20, 27, 21]))
                    self.assertTrue(all(not areacheck.walkable(g, *p) for p in roof))
                    self.assertFalse(any((row[0] // 16, row[1] // 16) in roof
                                         and (isinstance(row[-1], int)
                                              or islesart.scenery(row[-1]) == "tent")
                                         for _, row in layout["objects"] if row))
                    # Level ground separates the eaves from the cliff, including
                    # the back of the hall and the salt cargo side of the bay.
                    apron = (areacheck.squares([25, 5, 29, 1])
                             | areacheck.squares([24, 6, 1, 23])
                             | areacheck.squares([103, 27, 1, 15]))
                    self.assertTrue(apron <= route, apron - route)

    def test_shores_a_party_walks_have_no_hidden_wall(self):
        # The village's shallows and the giants' cove run into the land by ragged shore
        # squares. Where silt and land are both open, those have to be open as well.
        for slug, num, squares in (
            ("tribe-village", 16, {(x, y) for x in range(18) for y in range(55, 60)} | {(5, 54), (15, 53), (4, 60)}),
            ("giants-isle", 37, {(x, y) for x in range(98, 108) for y in range(37, 43)}),
        ):
            layout = json.loads((STAGE / (slug + ".json")).read_bytes())
            region, _ = self.stock.build(layout)
            route = areacheck.flood(region["GMAP", num], layout["arrivals"][:1], set())
            self.assertFalse(squares - route, slug)


@unittest.skipUnless(SL, "DSUN_SL not set")
class ArenaBox(unittest.TestCase):
    def test_papan_covers_the_old_announcer(self):
        # The game's picture of the balcony has him in it: what she leaves uncovered of him would stand beside her.
        stock = areas.Stock(SL, "sl")
        (x, y, *_), = (row for row in areas.OBJECT.iter_unpack(stock.region(42)["ETAB", 42]) if row[-1] == -1203)
        dx, dy, picture = struct.unpack_from("<hh6xH", stock.objects["OJFF", 1203], 2)
        balcony = art.decode_frame(stock.objects["BMP ", picture])[2]
        chunks = {}
        islesart.place(chunks, "sl", "papan-box", 1, 1, 42)
        ours, down = struct.unpack_from("<hh", chunks["OJFF", 1], 2)
        width, height, papan = art.decode_frame(chunks["BMP ", 1])
        layout = json.loads((MOD / "areas/sl/draj-arena.json").read_bytes())
        (her_x, her_y, _), = (actor["at"] for actor in layout["actors"] if "papan-box" in str(actor["at"][2]))
        left, top = (her_x - ours) - (x - dx), (her_y - down) - (y - dy)  # her corner in his picture
        self.assertEqual(top + height, 44)
        for row in papan[-2:]:  # The rim cuts her where it cuts him: only the fingers of her two hands lie over it.
            over = [left + col for col, dot in enumerate(row) if dot is not None]
            self.assertTrue(all(37 <= col <= 43 or 51 <= col <= 55 for col in over), over)
        for row in range(21, 42):
            dark = {254} if row < 27 else {80, 81, 82}
            for col in range(35, 57):
                if balcony[row][col] not in dark:
                    self.assertIsNotNone(papan[row - top][col - left], (col, row))


class SkimmerRide(unittest.TestCase):
    """The ride's moving pictures: what the game needs of them so the silt never shows a gap or stands still."""

    @staticmethod
    def size(name):
        data = (MOD / f"art/grey-isles/scenery/sl/{name}.chunk").read_bytes()
        frames, first = struct.unpack_from("<HI", data, 4)
        return frames, *struct.unpack_from("<HH", data, first)

    def steps(self, name):
        file = islesart.SILT[name][0] if name in islesart.SILT else name
        frames, _, height = self.size(file)
        data = islesart.crossing_script(name, height, frames)
        self.assertEqual(data[:72], bytes(72))
        return list(struct.iter_unpack("<BBBbbbbB", data[72:]))

    def test_silt_runs_round_without_a_gap(self):
        for name, (file, period, slide, start, west, far) in islesart.SILT.items():
            frames, width, height = self.size(file)
            *shown, jump = self.steps(name)
            self.assertEqual((jump[0], jump[2]), (0, 1))
            self.assertTrue(all(step[1:5] == (0, 0, 0, 0) for step in shown))
            # Counted along the sea, each step goes on by the same few pixels, the round's end included.
            along = [step[0] * slide + step[5] - west for step in shown]
            self.assertEqual({(b - a) % period for a, b in zip(along, along[1:] + along[:1])}, {islesart.SILT_SPEED})
            self.assertEqual(max(step[0] for step in shown), frames - 1)
            self.assertEqual({step[6] for step in shown}, {height + 1 if far else 0})
            # It slides out of its own way: a stretch covers its place at every step.
            self.assertGreater(width, 2 * slide if slide < 96 else slide)

    def test_pictures_the_game_can_draw(self):
        # It takes the anchor and the height as signed bytes.
        for name in islesart.CROSSING + tuple(islesart.PARKED):
            _, width, height = self.size(islesart.SILT[name][0] if name in islesart.SILT else name)
            self.assertLess(height, 128, name)
            self.assertLess(width, 256, name)
        for x, y in (*islesart.CRAFT.values(), *islesart.PARKED.values()):
            self.assertLess(max(x, y), 128)

    def test_a_parked_craft_is_drawn_whole(self):
        # The game leaves out what is anchored over 64 pixels from its view, so a piece reaching further is cut there.
        for name, (x, y) in islesart.PARKED.items():
            _, width, height = self.size(name)
            self.assertLessEqual(max(x, y, width - x, height - y), 64, name)

    def test_the_great_skull_is_whole(self):
        # The game's skull is two pictures side by side, 9402 the right one, always at this step from 9403.
        objects = [row for _, row in json.loads((LIVE / "far-sands.json").read_bytes())["objects"] if row]
        for (x, y, *_), in ([r] for r in objects if r[-1] == -9402):
            self.assertIn([x - 41, y + 17, 0, 13, -9403], objects)

    def test_a_large_piece_is_laid_in_parts_the_game_keeps(self):
        # A save made by the giants' chief's hut came back with the hut 256 pixels too far south (2026-12-24).
        class Imports:
            refs = {n: {"art": "grey-isles/" + name}
                    for n, name in enumerate(("chief-hut", "fallen-hut", "squat-hut", "warehouse", "tent"), 1)}
            source, cut_parts, chunks = 6, {}, {}

            def allocate(self, part, **_):
                return 100 + len(self.cut_parts)
        imports = Imports()
        for n, ref in imports.refs.items():
            islesart.place(imports.chunks, "sl", islesart.scenery(ref), n, n, 6)
        self.assertEqual(islesart.cuts(imports, 5), [])
        self.assertEqual(islesart.cut(imports, [(9, 8, 0, 8, -5)]), [(9, 8, 0, 8, -5)])
        for (n, count), mirrored in itertools.product(((1, 4), (2, 4), (3, 2), (4, 2)), (False, True)):
            turn = (lambda line: list(line)[::-1]) if mirrored else list
            whole = art.decode_frame(imports.chunks["BMP ", n])
            half, foot = struct.unpack_from("<hh", imports.chunks["OJFF", n], 2)
            rows = islesart.cut(imports, [(500, 600, 0, 136 if mirrored else 8, -n)])
            self.assertEqual(len(rows), count)
            laid = [[None] * whole[0] for _ in range(whole[1])]
            for x, y, _, _, obj in rows:
                width, height, picture = art.decode_frame(imports.chunks["BMP ", -obj])
                dx, dy = struct.unpack_from("<hh", imports.chunks["OJFF", -obj], 2)
                self.assertLessEqual(max(dx, width - dx), 64)
                self.assertLess(max(dy, height), 128)
                for j, line in enumerate(picture):
                    for i, colour in enumerate(turn(line)):
                        laid[y - dy + j - 600 + foot][x - dx + i - 500 + half] = colour
            self.assertEqual(laid, [turn(line) for line in whole[2]])

    def test_the_wide_view_is_all_silt(self):
        # The game moves what is anchored within 64 pixels of its view; Dark Sun Recompiled shows 160 more a side.
        ride = json.loads((LIVE / "skimmer-crossing.json").read_bytes())
        view = ride["arrivals"][0][0] * 16 + 8 - 160
        rows = {}
        for old, place in ride["objects"]:
            name = place and islesart.scenery(place[4])
            if name in islesart.SILT:
                file, _, slide, _, west, _ = islesart.SILT[name]
                x = place[0]
                self.assertTrue(view - 65 <= x <= view + 320 + 65, (name, x))
                steps = [step[5] for step in self.steps(name)[:-1]]
                width = self.size(file)[1]
                rows.setdefault(place[1], []).append((x - min(steps), x - max(steps) + width))
        self.assertEqual(len(rows), 10)
        for y, spans in rows.items():
            at = view - 160
            for west, east in sorted(spans):
                if west <= at:
                    at = max(at, east)
                elif 744 < y < 816 and west <= view + 248:  # the craft lies between its two plain rows' halves
                    at = max(at, east)
            self.assertGreaterEqual(at, view + 480, y)


@unittest.skipUnless(SL, "needs Shattered Lands")
class SkimmerTrip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(SL, "sl")
        cls.ride = json.loads((LIVE / "skimmer-crossing.json").read_bytes())

    def story(self, layout):
        imports = areaart.Imports(self.stock)
        region, extra = self.stock.build(layout, borrowed=imports)
        scripts = dict(self.stock.scripts)
        areas.apply_art(scripts, layout, extra)
        areas.doorway(scripts, layout)
        areastory.compile_story(imports, region, scripts, {})
        return scripts

    def test_the_ride_ends_where_it_is_bound(self):
        from dsloader import gpl
        scripts = self.story(self.ride)
        ops = [op for (kind, n), data in scripts.items()
               if kind == "GPL " and ("GPL ", n) not in self.stock.scripts for op in gpl.decode(data, b"")]
        moves = [[a[1] for a in op.args[1:4]] for op in ops if op.code == 0x5e]
        self.assertCountEqual(moves, [[25, 61, 79], [37, 60, 85], [12, 64, 86], [16, 23, 57], [36, 69, 82]])

    def test_every_skimmer_goes_by_the_ride(self):
        aboard = self.ride["arrivals"][0]
        bound = {name for name in json.loads((LIVE / "merchants-isle.json").read_bytes())["flags"]
                 if name.startswith("Skimmer to")}
        self.assertEqual(len(bound), 4)
        read = json.dumps(self.ride["actors"])
        for name in bound:
            self.assertEqual(read.count(f'"if": "{name}"'), 1)
            self.assertIn(f'{{"clear": "{name}"}}, {{"move"', read)
        for isle, trips in (("merchants-isle", 10), ("druids-isle", 22), ("giants-isle", 19), ("curse-ruins", 16)):
            text = json.dumps(json.loads((LIVE / f"{isle}.json").read_bytes()))
            self.assertEqual(text.count(json.dumps({"move": [49, *aboard]})), trips, isle)
            # (with the old pilot dead the party sails by his chart, and straight there: tests/test_isles_way_on.py)
            text = re.sub(r'old pilot\'s chart across the silt."}, {"move": [^}]*}', "", text)
            for landing in ([25, 61, 79], [37, 60, 85], [12, 64, 86], [16, 23, 57], [36, 69, 82]):
                self.assertNotIn(f'"move": {json.dumps(landing)}', text)

    def test_only_the_peaceful_walk_in(self):
        for change, message in ((dict(mood="hostile"), "peaceful"),
                                (dict(arrive={"walk": [], "actions": []}), "at least one square")):
            layout = json.loads(json.dumps(self.ride))
            layout["actors"][0].update(change)
            with self.assertRaisesRegex(ValueError, message):
                self.story(layout)


@unittest.skipUnless(SL, "needs Shattered Lands")
class Crossing(unittest.TestCase):
    """Act 2's way over: the tunnel's lamp count opens the keepers' crawlway to the isle."""

    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(SL, "sl")
        cls.live = json.loads((LIVE / "collapsed-tunnel.json").read_bytes())
        cls.staged = json.loads((STAGE / "collapsed-tunnel.json").read_bytes())

    def build(self, layout):
        imports = areaart.Imports(self.stock)
        region, extra = self.stock.build(layout, borrowed=imports)
        scripts = dict(self.stock.scripts)
        areas.apply_art(scripts, layout, extra)
        areas.doorway(scripts, layout)
        edits = areastory.compile_story(imports, region, scripts, {})
        return region, scripts, edits

    def test_lamps_open_the_crawlway(self):
        from dsloader import gpl
        region, scripts, _ = self.build(self.staged)
        self.assertEqual(checked(self.stock, self.staged, region), [])
        seal = next(-n for x, y, _, _, n in areas.OBJECT.iter_unpack(region["ETAB", 22])
                    if (x, y) == (1736, 383))
        added = {n: data for (kind, n), data in scripts.items()
                 if kind == "GPL " and ("GPL ", n) not in self.stock.scripts}
        ops = [op for data in added.values() for op in gpl.decode(data, b"")]
        toggles = [op.args[1] for op in ops if op.code == gpl.DO_ACTION and op.args[0] == ("n", 5)]
        # The last lamp's switch opens it, once for a party that promised and once for one whose lamp keeper
        # is dead; the seal's own Use plays it once to cancel the lever donor's automatic play, so looking at
        # it leaves the picture alone.
        self.assertEqual(toggles, [("n", -seal)] * 3)
        moves = [op.args for op in ops if op.code == 0x5e and op.args[1] == ("n", 36)]
        self.assertEqual([[a[1] for a in m[1:4]] for m in moves], [[36, 30, 39]])
        self.assertIn(("n", 170), [("n", w) for op in ops for k, w in areastory.variables([op])])

    def test_house_doors_and_offer(self):
        # Slice B, part 1: the gate opens by day only; both of the house's exits lead back out.
        isle = json.loads((STAGE / "merchants-isle.json").read_bytes())
        house = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
        gate = next(t for t in isle["triggers"] if t["rect"] == [62, 30, 3, 1])
        # (barred for good once the party has freed the pens: part 2b)
        barred = gate["actions"][0]["when"]
        self.assertEqual(barred["if"], "Pens freed")
        branch = barred["else"][0]["when"]
        self.assertEqual((branch["if"], branch["else"]), ("Night", [{"move": [24] + house["arrivals"][0]}]))
        exits = {tuple(t["rect"]): t["actions"] for t in house["triggers"] if "move" in t["actions"][-1]}
        self.assertEqual(exits, {(62, 65, 3, 1): [{"move": [36] + isle["arrivals"][1]}],
                                 (87, 76, 3, 1): [{"move": [36] + isle["arrivals"][2]}]})
        # The patriarch receives visitors by day; any yes to his offer hires the party.
        patriarch = next(a for a in house["actors"] if a.get("group") == "Audience")
        # (not once he is unmasked: Acts 3 and 4's drafts, 2026-12-22)
        self.assertEqual(house["encounter"][0], {"visit": "Audience roll", "every": True,
                                                 "unless": ["Night", "Patriarch unmasked"],
                                                 "chance": 100, "group": "Audience"})
        hired = [i for i, line in enumerate(patriarch["talk"], 1) if "The raiders climb onto my pier after dark." in line["text"]]
        self.assertEqual(len(hired), 2)  # (the second closes a bargain over the price)
        said_yes = [answer for line in patriarch["talk"] for answer in line.get("answers", []) if answer.get("next") in hired]
        self.assertGreaterEqual(len(said_yes), 3)
        self.assertTrue(all(answer["actions"][-1] == {"set": "Hired"} for answer in said_yes))
        self.assertEqual(json.dumps(patriarch["talk"]).count('{"set": "Hired"}'), len(said_yes))
        from dsloader import gpl
        for layout in (isle, house):
            region, scripts, _ = self.build(layout)
            self.assertEqual(checked(self.stock, layout, region), [])
            if layout is isle:
                # A message in a walk trigger's branch clears the last talker's face as well
                # (the barred gate showed the patriarch's, played 2026-12-21).
                gate = next(ops for (kind, n), data in scripts.items()
                            if kind == "GPL " and ("GPL ", n) not in self.stock.scripts
                            for ops in [gpl.decode(data, b"")]
                            if any(op.code == 0x5e and op.args[1] == ("n", 24) for op in ops))
                codes = [op.code for op in gate]
                self.assertLess(codes.index(0x54), codes.index(0x4f))
        # The bell's narration clears the last talker's face (it showed the patriarch's).
        # (the house's three switches, the bell, the glyph door and the hold's bars, after 19h;
        # talk routines start with their speaker's face instead)
        firsts = [gpl.decode(data, b"")[1] for (kind, n), data in scripts.items()
                  if kind == "GPL " and ("GPL ", n) not in self.stock.scripts]
        self.assertEqual(sum((op.code, op.args) == (0x54, [("n", 0)]) for op in firsts), 3)

    def test_dock_raid_shares_flags_across_the_two_maps(self):
        # Slice B, part 2: the isle reads the outpost's Hired, the outpost the isle's Raid fought.
        isle = json.loads((STAGE / "merchants-isle.json").read_bytes())
        house = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
        # (the old pilot goes by who of the family is dead: tests/test_talk_pilot.py)
        self.assertEqual({k: v for k, v in areastory.shared_flags("sl", isle).items() if k in house["flags"]},
                         {name: house["flags"][name] for name in (
                             "Hired", "Pens freed", "Plea heard", "Daughter dead", "Matriarch dead", "Heir dead", "Told of the ruler", "Saw the pens", "Paid for the raid")})
        self.assertEqual(areastory.shared_flags("sl", house),
                         {name: value for name, value in areastory.shared_flags("sl", house).items()
                          if name not in isle["flags"]} | {name: isle["flags"][name] for name in (
                             "Raid fought", "Heard the raider", "Patriarch unmasked", "Hall called", "Signet given",
                             "Saw a false face", "Let in", "Daughter called", "Pilot dead", "Asked too much",
                             "Caught him out", "Dared", "Mourned her son", "Told her he is dead")})
        # The owner must be required (built or left out with it) and the name not one of this map's own.
        with self.assertRaisesRegex(ValueError, "required layouts"):
            areastory.shared_flags("sl", dict(isle, requires=["collapsed-tunnel.json"]))
        with self.assertRaisesRegex(ValueError, "this layout's own"):
            areastory.shared_flags("sl", dict(isle, flags=dict(isle["flags"], Hired=170)))
        with self.assertRaisesRegex(ValueError, "not one of"):
            areastory.shared_flags("sl", dict(isle, shared={"Paid": "tsalaxa-outpost.json"}))
        # Six raiders come up at night once hired, a fight started once; the raid is fought only once
        # they are gone (issue 1458: tests/test_isles_quest_order.py), and not once the young are free (their
        # tribe has no reason to raid: the bug hunt of 2026-12-24); the dying raider speaks only
        # after the kills, behind the party (a walk trigger fires in a fight too: played).
        raid = next(t for t in isle["triggers"] if any("ambush" in a for a in t["actions"]))
        hiss = next(t for t in isle["triggers"] if t.get("unless") == "Heard the raider")
        self.assertEqual((raid["if"], raid["unless"], raid["actions"][0], raid["actions"][-1]),
                         (["Hired", "Night"], ["Raid started", "Raid fought", "Pens freed"], {"set": "Raid started"},
                          {"ambush": "Raiders"}))
        self.assertEqual(hiss["if"], ["Raid started", {"gone": "Raiders"}])
        self.assertLess(hiss["rect"][1], raid["rect"][1])
        self.assertEqual(sum(a.get("group") == "Raiders" for a in isle["actors"]), 6)
        # The patriarch pays once, after the raid.
        patriarch = next(a for a in house["actors"] if a.get("group") == "Audience")
        paid = [line for line in patriarch["talk"] if {"money": 500} in line.get("actions", [])]
        self.assertEqual([line["if"] for line in paid], [["Hired", "Raid fought"]])
        self.assertIn({"set": "Paid for the raid"}, paid[0]["actions"])
        for layout in (isle, house):
            region, _, _ = self.build(layout)
            self.assertEqual(checked(self.stock, layout, region), [])
        # A shared flag set here and read only on its owner's map is no "never tested" (Codex's
        # review of PR 1250); a local flag set and never read still is.
        writer = json.loads(json.dumps(isle))
        writer["flags"]["Unread"] = {"number": 231, "bit": 15}
        trigger = writer["triggers"][-2]
        trigger["if"] = "Night"
        trigger["actions"][1:1] = [{"set": "Hired"}, {"set": "Unread"}]
        region, _, _ = self.build(writer)
        self.assertEqual([f.text.split("  ")[-1] for f in checked(self.stock, writer, region)],
                         ["Unread changes but is never tested"])

    def test_pens_glyph_door_and_the_choice(self):
        # Slice B, part 2b: the word (a bribe or the dead guard's key), the glyph door, the young, the fight.
        from dsloader import gpl
        house = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
        actors = house["actors"]
        door = next(a for a in actors if a["at"][2] == {"art": "grey-isles/glyph-door"})
        text = json.dumps(door["switch"])
        # Every way that opens it shows the open frame and clears the square in front of it.
        self.assertEqual(text.count('{"toggle": [96, 67]}, {"unblock": [96, 66]}'), 2)
        self.assertEqual(text.count('{"set": "Pens open"}'), 2)
        guard = next(a for a in actors if a.get("group") == "Pens guard")
        bribe = next(answer for line in guard["talk"] for answer in line.get("answers", [])
                     if answer.get("if") == {"purse": 100})
        self.assertEqual(bribe["actions"], [{"pay": 100}, {"set": "Know the word"}, {"set": "Lock open"},
                                            {"set": "Guard bribed"}])
        # Only a bribed guard says he never saw you: the shaman's word sets Know the word too.
        self.assertEqual(guard["talk"][2]["if"], "Guard bribed")
        # The guard keeps the steps by day; the young are gone for good once freed.
        self.assertIn({"visit": "Watch roll", "every": True, "unless": "Night", "chance": 100,
                       "group": "Pens guard"}, house["encounter"])
        self.assertEqual(sum(a.get("group") == "Young" for a in actors), 12)
        free = next(answer for a in actors if a.get("group") == "Young" and "talk" in a
                    for line in a["talk"] for answer in line.get("answers", []) if answer.get("actions"))
        self.assertEqual(free["actions"][0], {"set": "Pens freed"})
        self.assertEqual(free["actions"][-1], {"leave": "Young"})
        fight = next(t for t in house["triggers"] if any("ambush" in a for a in t["actions"]))
        self.assertEqual((fight["if"], fight["unless"]), ("Pens freed", "House fought"))
        # Keeping the secret pays, once the party has told the patriarch what it saw.
        patriarch = next(a for a in actors if a.get("group") == "Audience")
        kept = [node for line in patriarch["talk"] for node in (line, *line.get("answers", []))
                if {"set": "Kept the secret"} in node.get("actions", [])]
        self.assertTrue(kept and all({"money": 1000} in node["actions"] for node in kept))
        region, scripts, _ = self.build(house)
        self.assertEqual(checked(self.stock, house, region), [])
        added = [op for (kind, n), data in scripts.items() if kind == "GPL " and ("GPL ", n) not in self.stock.scripts
                 for op in gpl.decode(data, b"")]
        # The visit makes each of the twelve on its own square (25h), and leave Young takes every one
        # off the map again (5Eh), not only the one talking.
        places = [(a["at"][0] // areas.SQ, a["at"][1] // areas.SQ) for a in actors if a.get("group") == "Young"]
        young = {op.args[0][1] for op in added
                 if op.code == 0x25 and (op.args[2][1], op.args[3][1]) in places}
        self.assertEqual(len(young), 12)
        self.assertEqual({op.args[0][1] for op in added if op.code == 0x5e} & young, young)
        # The bribe costs 100 ceramic (0Ch with -100), only after a test of the purse.
        self.assertIn([("n", -100)], [op.args for op in added if op.code == 0x0c])
        # The lever donor plays a toggle picture's script on every Use, so each such switch plays
        # it once more first: the door flips on its two openings only (its re-show on arrival is gone: the
        # game keeps a flipped picture across maps and saves, bug hunt 2026-12-24), the hold bars never (both
        # flipped at every look in play, 2026-12-21).
        at = {(x, y): -n for x, y, _, _, n in areas.OBJECT.iter_unpack(region["ETAB", 24])}
        flips = collections.Counter(op.args[1][1] for op in added
                                    if op.code == 0x22 and op.args[0] == ("n", 5))
        self.assertEqual(flips[-at[1544, 1080]], 3)
        self.assertEqual(flips[-at[1304, 1096]], 1)

    def test_village_trial_shaman_and_the_plea(self):
        # Slice C: the wade lane and the pilot reach the village; Dirssa's trial, the shaman's word,
        # and the plea from the matriarch (kept the secret) or her daughter (freed the young).
        from dsloader import gpl
        isle = json.loads((STAGE / "merchants-isle.json").read_bytes())
        house = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
        village = json.loads((STAGE / "tribe-village.json").read_bytes())
        self.assertTrue(any({"move": [16, 6, 57]} in trigger["actions"] for trigger in isle["triggers"]))
        self.assertEqual(village["triggers"][0], {"rect": [1, 55, 1, 5], "actions": [{"move": [36, 121, 57]}]})
        pilot = next(a for a in isle["actors"] if a["at"][2].get("stats", {}).get("name") == "Skimmer Pilot")
        rides = [answer["actions"] for line in pilot["talk"] for answer in line.get("answers", [])
                 if "actions" in answer]
        self.assertTrue(rides and all(
            r == [{"pay": 20}, {"set": "Skimmer to the village"}, {"move": [49, 66, 49]}] for r in rides))
        messenger = {"visit": "Messenger roll", "every": True, "if": "Pens freed",
                     "unless": ["Plea heard", "Daughter dead", "Heir dead", "Matriarch dead", "Pact"], "chance": 100, "group": "Messenger"}
        self.assertIn(messenger, isle["encounter"])
        # A death counter lives under counters: as a flag it crashed the village on entry.
        self.assertEqual(village["counters"], {"Deaths: Champion": 171})
        self.assertEqual(house["counters"], {"Deaths: Pens guard": 172})
        dirssa = next(a for a in village["actors"] if a["at"][2]["art"] == "grey-isles/dirssa")
        self.assertTrue(any({"fight": "Champion"} in line.get("actions", []) for line in dirssa["talk"]))
        self.assertTrue(any(line.get("if") == {"gone": "Champion"} for line in dirssa["talk"]))
        shaman = next(a for a in village["actors"] if a["at"][2]["art"] == "grey-isles/shaman")
        self.assertTrue(any({"set": "Know the word"} in line.get("actions", []) for line in shaman["talk"]))
        matriarch = next(a for a in house["actors"] if a["at"][2]["art"] == "grey-isles/matriarch")
        plea = [i for i, line in enumerate(matriarch["talk"], 1) if {"set": "Plea heard"} in line.get("actions", [])]
        self.assertEqual(len(plea), 2)  # (on her pilot, alive or dead, whichever yes leads to it)
        self.assertEqual({answer["text"].strip() for line in matriarch["talk"] for answer in line.get("answers", [])
                          if answer.get("next") in plea}, {"We'll find the Druid.", "Where is the Druid?"})
        door = next(line for line in matriarch["talk"] if line["text"].startswith("Come in, and close the door"))
        self.assertEqual(door["if"], "Kept the secret")
        region, scripts, _ = self.build(village)
        self.assertEqual(checked(self.stock, village, region), [])
        for layout in (isle, house):
            region, _, _ = self.build(layout)
            self.assertEqual(checked(self.stock, layout, region), [])
        broken = json.loads(json.dumps(village))
        broken["flags"]["Deaths: Champion"] = broken.pop("counters")["Deaths: Champion"]
        # (the champion is counted gone now: a dead test needs the counter again)
        line = next(line for line in broken["actors"][0]["talk"] if line.get("if") == {"gone": "Champion"})
        line["if"] = {"dead": "Champion"}
        with self.assertRaisesRegex(ValueError, "under counters"):
            self.build(broken)

    def test_content_beside_the_stock_maps(self):
        # What the comparison with the game's own maps found missing (2026-12-22): foes who come
        # back, people who speak first, neighbours who help, and a trader with things to sell.
        layouts = {n: json.loads((STAGE / f"{n}.json").read_bytes()) for n in
                   ("merchants-isle", "tribe-village", "tsalaxa-outpost", "druids-isle", "giants-isle",
                    "curse-ruins", "fear-maze")}
        rolls = {n: [e["group"] for e in layout.get("encounter", []) if e.get("chance") == 35]
                 for n, layout in layouts.items()}
        self.assertEqual(rolls, {
            "merchants-isle": ["Shore floaters"], "tribe-village": ["Lane runners"], "tsalaxa-outpost": [],
            "druids-isle": ["Shore floaters"], "giants-isle": ["Shoal horrors"],
            "curse-ruins": ["Street horrors", "Night floaters", "Wyvern"], "fear-maze": []})
        first = {n: sum("sight" in a for a in layout["actors"]) for n, layout in layouts.items()}
        self.assertEqual(first, {"merchants-isle": 4, "tribe-village": 1, "tsalaxa-outpost": 2, "druids-isle": 0,
                                 "giants-isle": 1, "curse-ruins": 2, "fear-maze": 1})
        isle = layouts["merchants-isle"]
        trader = next(a for a in isle["actors"] if a.get("group") == "Trader")
        self.assertEqual(trader["shop"][:2], [{"item": "fire-ring"}, 1447])  # (his ring and manual)
        self.assertEqual([i["gift"] for i in trader["shop"][2:7]],
                         ["Veiled Robe", "Metal Great Sword", "Metal Lotulis", "Double Spear", "Trikal"])
        # One the party kills stays dead: the group's roll reads his death.
        roll = next(e for e in isle["encounter"] if e["group"] == "Trader")
        self.assertEqual((roll["unless"], trader["killed"]), (["Night", "Trader dead"], {"actions": [{"set": "Trader dead"}]}))
        for name, group, flag in (("tribe-village", "Villagers", "Village roused"), ("giants-isle", "Camp", "Camp roused")):
            struck = [a["attacked"] for a in layouts[name]["actors"] if "attacked" in a and a.get("group") == group]
            self.assertTrue(len(struck) >= 3 and all(
                s["unless"] == flag and {"fight": group} in s["actions"] for s in struck))

    def test_night_faces_and_the_unmasking(self):
        # Acts 3 and 4 (slices 3D and 4A): two guards on the isle by night, a hunter at the
        # village fire who also watches the lane, Kivssan's spirit; then the matriarch's question
        # in the hall and the whole tribe before Dirssa unmask the two greater doppelgangers.
        isle = json.loads((STAGE / "merchants-isle.json").read_bytes())
        house = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
        village = json.loads((STAGE / "tribe-village.json").read_bytes())
        self.assertIn({"visit": "Dock roll", "every": True, "if": "Night", "unless": "Two guards",
                       "chance": 100, "group": "Dock masks"}, isle["encounter"])
        self.assertEqual(village["night flag"], "Night")
        greater = {"level": 9, "hp": 65, "ac": 0, "thac0": 11, "xp": 3000}
        patriarch = next(a for a in house["actors"] if a.get("group") == "Audience")
        dirssa = next(a for a in village["actors"] if a["at"][2]["art"] == "grey-isles/dirssa")
        for leader, guards in ((patriarch, "Hall masks"), (dirssa, "Chief's guard")):
            self.assertEqual(leader["unmasked"], greater)
            # One reveal changes the leader and the guards: two left the first half changed (played).
            reveals = [a for line in leader["talk"] for a in line.get("actions", []) if "reveal" in a]
            self.assertTrue(reveals)
            self.assertTrue(all(a == {"reveal": ["self", guards]} for a in reveals), reveals)
        # The reward flags and XP wait until the item is in a pack (a full pack refused the relic).
        for layout, item in ((house, "signet"), (village, "relic")):
            given = [line for actor in layout["actors"] for line in actor.get("talk", [])
                     if {"give": {"item": item}} in line.get("actions", [])]
            self.assertEqual(len(given), 1)
            self.assertEqual(given[0]["actions"][1]["when"]["if"], {"has": {"item": item}})
        for layout in (isle, house, village):
            region, _, _ = self.build(layout)
            self.assertEqual(checked(self.stock, layout, region), [])

    def test_a_struck_disguise_changes_at_the_first_blow(self):
        # Struck before the talk, the ruler and the two false leaders died as old men of 15 hit points, their
        # guards watching and their treasure gone (played, 2026-12-28).
        for name, flag, guards in (("tsalaxa-outpost", "Patriarch unmasked", ["Hall masks"]),
                                   ("tribe-village", "Dirssa unmasked", ["Chief's guard"]),
                                   ("fear-maze", "Ruler fight", ["Court", "Court two"])):
            layout = json.loads((STAGE / f"{name}.json").read_bytes())
            leader = next(a for a in layout["actors"] if "unmasked" in a)
            for event in ("attacked", "killed"):
                self.assertEqual(leader[event]["unless"], flag)
                self.assertIn({"set": flag}, leader[event]["actions"])
                self.assertIn(json.dumps(["self", *guards]), json.dumps(leader[event]))

    def test_the_false_prisoner_cannot_be_killed_as_an_old_man(self):
        # Struck in his cell, he died as a man of 15 hit points (played, 2026-12-29): he slips away, as he does when
        # the party has seen the bones, but only that talk tells of the bones ("Caught out").
        maze = json.loads((STAGE / "fear-maze.json").read_bytes())
        prisoner = next(a for a in maze["actors"] if a.get("group") == "Prisoner")
        slips = [line for line in prisoner["talk"] if {"set": "Caught out"} in line.get("actions", [])][0]
        for event in ("attacked", "killed"):
            self.assertEqual(prisoner[event], {"actions": [a for a in slips["actions"] if "set" not in a]})

    def test_a_killed_disguise_is_left_for_the_game_to_clear(self):
        # The true form took the dead one's place in the fight and died with it when the script removed the body.
        from unittest import mock
        house = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
        calls, struck = [], areastory.Story.reveal_struck

        def spy(story, script, group, form, **more):
            sent = []
            with mock.patch.object(areastory, "command", lambda script, code, *args: sent.append((code, *args[:1]))):
                struck(story, script, group, form, **more)
            calls.append((story.dying, group, sent))
        with mock.patch.object(areastory.Story, "reveal_struck", spy):
            self.build(house)
        self.assertEqual(sorted(bool(dying) for dying, _, _ in calls), [False, True])
        for dying, group, sent in calls:
            self.assertEqual([-obj for code, *of in sent for obj in of if code == 0x5e], [obj for obj in group if obj != dying])
            self.assertEqual(sum(op[0] == 0x25 for op in sent), len(group))
            self.assertEqual(sent[-1][0], 0x35)

    def test_an_empty_reveal_is_refused_by_name(self):
        # An empty list used to stop the whole installation with UnboundLocalError (#1267):
        # a ValueError leaves just this layout out.
        house = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
        empty = json.loads(json.dumps(house))
        lines = [line for actor in empty["actors"] for line in actor.get("talk", [])
                 if {"reveal": ["self", "Hall masks"]} in line.get("actions", [])]
        self.assertTrue(lines)
        for line in lines:
            line["actions"][line["actions"].index({"reveal": ["self", "Hall masks"]})] = {"reveal": []}
        with self.assertRaisesRegex(ValueError, "at least one figure"):
            self.build(empty)

    def test_editor_writes_a_reveal_of_several(self):
        from dsloader import areaeditstory
        lines = areaeditstory.parse("Line Enough!\nreveal self, Hall masks", True)
        self.assertEqual(lines[0]["actions"], [{"reveal": ["self", "Hall masks"]}])
        self.assertIn("reveal self, Hall masks", areaeditstory.conversation(lines))

    def test_editor_writes_pay_purse_and_group_leave(self):
        from dsloader import areaeditstory
        rows = "Line A hundred.\nAnswer end  Here.\nif purse 100\npay 100\nleave Young\nAnswer end Goodbye."
        lines = areaeditstory.parse(rows, True)
        self.assertEqual(lines[0]["answers"][0], {"text": " Here.", "if": {"purse": 100},
                                                  "actions": [{"pay": 100}, {"leave": "Young"}]})
        self.assertIn("if purse 100", areaeditstory.conversation(lines))
        self.assertIn("leave Young", areaeditstory.conversation(lines))
        self.assertEqual(areaeditstory.parse("Line Bye.\nleave", True)[0]["actions"], [{"leave": True}])

    def test_toggled_scenery_gets_a_second_frame_script(self):
        # 22h 5 plays the object's SCMD slot 34; with no SCMD the picture never
        # changed (the seal stayed shut in play, 2026-12-21).
        for name in islesart.TOGGLES:
            chunks = {}
            islesart.place(chunks, "sl", name, 9000, 9100)
            self.assertEqual(struct.unpack_from("<H", chunks["OJFF", 9000], 14)[0], 9100, name)
            slots = struct.unpack_from("<36H", chunks["SCMD", 9100])
            self.assertEqual((slots[0], slots[34]), (0, 1), name)
            # The game takes a scripted object's anchor from the step (the ruins'
            # door stood on its own stairs in play, 2026-12-22).
            anchor = struct.unpack_from("<hh", chunks["OJFF", 9000], 2)
            for step in (72, 80):
                self.assertEqual(tuple(chunks["SCMD", 9100][step+5:step+7]), anchor, name)
            art.decode_frame(chunks["BMP ", 9100], 1)  # (the open frame exists)
        chunks = {}
        islesart.place(chunks, "sl", "salt-stack", 9000, 9100)
        self.assertNotIn(("SCMD", 9100), chunks)
        self.assertEqual(struct.unpack_from("<H", chunks["OJFF", 9000], 14)[0], 0)

    def test_isle_stair_leads_back(self):
        layout = json.loads((STAGE / "merchants-isle.json").read_bytes())
        self.assertEqual(layout["requires"], ["collapsed-tunnel.json", "tsalaxa-outpost.json", "druids-isle.json",
                                              "tribe-village.json", "skimmer-crossing.json"])
        stair = layout["triggers"][0]
        self.assertEqual(stair, {"rect": [29, 35, 3, 1], "actions": [{"move": [22, 108, 27]}]})
        # The landing's words come before the move, in the tunnel: a walk trigger
        # doesn't fire on the square a party arrives on.
        crawl = self.staged["triggers"][-1]
        self.assertEqual(crawl["actions"][-1], {"move": [36] + layout["arrivals"][0]})

    def test_the_tribe_gathers_and_the_talk_ends(self):
        # Answers after a message come under a box with only the speaker's name in it.
        layout = json.loads((STAGE / "tribe-village.json").read_bytes())
        node, = [n for a in layout["actors"] for n in a.get("talk", []) if {"set": "Tribe gathered"} in n.get("actions", [])]
        self.assertNotIn("answers", node)

    def test_the_envoy_knows_of_the_pact(self):
        layout = json.loads((STAGE / "tsalaxa-outpost.json").read_bytes())
        envoy, = [a for a in layout["actors"] if a.get("group") == "Envoy"]
        self.assertEqual([n.get("if") for n in envoy["talk"]], ["Pact", None])

    def test_no_answers_come_after_a_message(self):
        # The message takes the line's place, and the answers then come up with no line over them, only the
        # speaker's name in the log (the patriarch paying for the raid, 2026-12-24).
        for path in sorted((MOD / "areas").glob("*/*.json")):
            for actor in json.loads(path.read_bytes()).get("actors", []):
                for node in actor.get("talk", []):
                    shown = [a for n in [node, *areastory.branches(node)] for a in n.get("actions", [])
                             if a.keys() & {"message", "xp"}]
                    self.assertFalse(shown and node.get("answers"), (path.name, node.get("text")))

    def test_no_two_triggers_share_a_rectangle(self):
        # The game keeps one box trigger a rectangle, so the other would never run (the giants' cove, 2026-12-24).
        for path in sorted((MOD / "areas").glob("*/*.json")):
            layout = json.loads(path.read_bytes())
            rects = collections.Counter(tuple(t["rect"]) for t in layout.get("triggers", []) if "rect" in t)
            with self.subTest(area=path.name):
                self.assertEqual([r for r, n in rects.items() if n > 1], [])
