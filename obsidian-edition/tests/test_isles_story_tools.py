"""The script tools Grey Isles Acts 3 and 4 need: tests, one-shot finds on a bit, gifts in talk, the bound ruler, starlight."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areacheck, areas, areastory, areaweather, dataitems, game, gpl, isles, worldgear

MOD = Path(__file__).resolve().parents[1]
SL = os.environ.get("DSUN_SL")
RULER = {"level": 12, "hp": 90, "ac": -6, "thac0": 9, "dice": 2, "sides": 4, "bonus": 6, "xp": 6000}


def person(name, base, x, y):
    return [x * 16, y * 16, 0, 0, {"art": "grey-isles/" + name, "base": base, "stats": {"name": name.title()}}]


class Editing(unittest.TestCase):
    def test_new_words_survive_the_editor(self):
        try:
            from dsloader import areaeditstory
        except ImportError:
            self.skipTest("needs Tk")
        node = {"if": [{"gone": "Hall masks"}, {"member": "Druid"}, {"here": 29}, {"letter": 3}],
                "actions": [{"rest": True}, {"rest": 2}, {"reveal-bound": ["self", "Court"]},
                            {"fight": ["self", "Camp"]}, {"fight": "Camp"}, {"give": {"gift": "Linebreaker"}}]}
        text = "\n".join(areaeditstory.instructions(node))
        self.assertEqual(areaeditstory.parse(text, False), node)
        # A number of a stock item, the other game's or a moved gift came back as a counter of that name,
        # and a list of one group as the group itself (each of it a ruler, not only the first).
        for test in ({"quantity": [1011, ">=", 2]}, {"quantity": [{"game": "wotr", "object": 5}, "<", 2]},
                     {"quantity": [{"gift": "Trikal"}, "==", 1]}, {"quantity": [{"item": "key"}, ">", 0]},
                     {"count": ["Hides", ">=", 3]}, {"count": ["1011", ">=", 3]}, "quantity of salt"):
            node2 = {"if": test, "actions": [{"reveal-ruler": ["Court"]}, {"reveal-ruler": "Court"}]}
            self.assertEqual(areaeditstory.parse("\n".join(areaeditstory.instructions(node2)), False), node2)
        talk = [{"text": "Take it.", **node}]
        self.assertEqual(areaeditstory.parse(areaeditstory.conversation(talk), True), talk)
        # The creature's own talk, and somebody else's after a search.
        for node in ({"actions": [{"talk": True}]}, {"actions": [{"message": "It wakes."}, {"talk": "Judge"}]},
                     {"actions": [{"when": {"ask": "Take it?", "actions": [{"talk": "Old Judge"}]}}]}):
            self.assertEqual(areaeditstory.parse("\n".join(areaeditstory.instructions(node)), False), node)


class Stars(unittest.TestCase):
    def test_starlight_is_midnight_to_three(self):
        layout = {"game": "sl", "area": 12, "sky": "open", "night flag": "Night", "starlight flag": "Stars",
                  "flags": {"Night": 181, "Stars": 182}, "external": ["Night", "Stars"]}
        row = areaweather.settings(layout)
        self.assertEqual(row, ["open", 181, [], 182])
        memory = bytearray(512)
        guest = SimpleNamespace(read=lambda at, size: memory[at:at+size],
                                write=lambda at, data: memory.__setitem__(slice(at, at+len(data)), data))
        gd = SimpleNamespace(guest=guest)
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "sl-areas.json").write_text(json.dumps({12: row}))
            areaweather.attach(gd, tmp)
        with patch.object(game, "numbers_pointer", return_value=4):
            for hour, night, stars in ((12, 0, 0), (18, 1, 0), (23, 1, 0), (0, 1, 1), (2, 1, 1), (3, 1, 0)):
                areaweather.mark(gd, hour*3600 - game.CLOCK_START)
                self.assertEqual((memory[4+2*181], memory[4+2*182]), (night, stars), hour)

    def test_the_two_clocks_need_a_word_each(self):
        layout = {"game": "sl", "area": 12, "sky": "open", "night flag": "Clock", "starlight flag": "Clock",
                  "flags": {"Clock": 181, "Stars": 181}, "external": ["Clock", "Stars"]}
        for stars in ("Clock", "Stars"):  # the same flag, and another name for its word
            layout["starlight flag"] = stars
            with self.assertRaisesRegex(ValueError, "different flags"):
                areaweather.settings(layout)
        del layout["night flag"], layout["starlight flag"]
        self.assertEqual(areaweather.settings(layout), ["open", None])  # no clock at all is no clash


@unittest.skipUnless(SL, "needs Shattered Lands")
class Building(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(SL, "sl")

    def compile(self, objects, actors, **more):
        layout = {"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test", "tiles": [], "grid": [],
                  "objects": [[None, r] for r in objects], "actors": actors, **more}
        imports = areaart.Imports(self.stock)
        region, art = self.stock.build(layout, borrowed=imports)
        scripts = dict(self.stock.scripts)
        areas.apply_art(scripts, layout, art)
        areas.doorway(scripts, layout)
        self.made = areastory.compile_story(imports, region, scripts)
        ops = gpl.decode(scripts["MAS ", 12], b"")
        return layout, imports, scripts, ops

    def script(self, scripts, ops, code, arg):
        hook = [op for op in ops if op.code == code][-1]
        return gpl.decode(scripts["GPL ", hook.args[arg][1]], b"")

    def test_silt_spawn_lose_the_slimes_defences(self):
        """The silt spawn's figure is built on the Dagolar slime (kind 22: crushing and pointed weapons
        can't hurt it, 2d6 acid). The book's silt spawn has neither: in the cove a party with a gythka
        and a club fought it for 40 rounds."""
        ref = {"art": "grey-isles/silt-spawn", "base": 157, "stats": {"name": "Silt Spawn"}}
        records, _ = dataitems.records(isles.creature(self.stock, self.stock.objects, ref, 4000))
        self.assertEqual(int.from_bytes(records[0].data[0x16:0x18], "little"), 0)
        self.assertEqual(isles.stats(self.stock, ref)["xp"], 65)

    def test_look_names_scenery_as_the_game_does(self):
        """Searched and switched Isles scenery showed the donor's name: "Junk" or "Lever". The tunnel's
        lamps showed "Lever" and "Brazier", the maze's stand "altar": the game has neither name, so the build
        adds them (islesart.NAMES)."""
        for art, mode, shown in (("device-stand", "use", "Stand"), ("mirror-door", "switch", "Mirrors"),
                                 ("curse-door", "switch", "Door"), ("lamp-switch-1", "switch", "Lamp"),
                                 ("lit-orb", "switch", "Lamp"), ("crate", "switch", "Crate"),
                                 ("jars", "water", "Water Jars"), ("jars", "use", "Jar"),
                                 ("skimmer", "switch", "Lever"), ("table", "use", "Junk"),
                                 (9902, "use", "Skeleton")):
            row = [320, 320, 0, 0, art if isinstance(art, int) else {"art": "grey-isles/" + art}]
            node = {"actions": [{"message": "Dust."}], **({"flag": "Seen"} if mode == "use" else {})}
            _, _, scripts, _ = self.compile([row], [{"at": [320, 320, row[4]], mode: node}],
                                            flags={"Seen": {"number": 175, "bit": 0}})
            table = scripts["NAME", 1]
            looks = [rows[0].data for key, data in self.made.items() if key[0] == "RDFF"
                     for rows in [dataitems.records(data)[0]] if rows[0].kind == dataitems.ITEM]
            names = {table[25 * n:25 * n + 25].split(b"\0")[0].decode() for n in
                     (int.from_bytes(d[game.ITEM_NAME:game.ITEM_NAME + 2], "little") for d in looks)}
            self.assertIn(shown, names, art)
            # (the eye finds only a thing with 10h in its first word)
            used = [data for (kind, n), data in self.made.items() if kind == "OJFF" and ("RDFF", n) in self.made]
            self.assertTrue(used and all(data[0] & 0x10 for data in used), art)

    def test_a_find_marks_its_own_bit(self):
        chest = 1063
        use = {"flag": "Taken", "if": "Asked", "closed": "Nothing here.",
               "actions": [{"message": "You take it."}, {"give": 1184}]}
        layout, imports, scripts, ops = self.compile(
            [[200, 304, 0, 0, chest]], [{"at": [200, 304, chest], "use": use}],
            flags={"Taken": {"number": 175, "bit": 3}, "Asked": {"number": 175, "bit": 4}}, external=["Asked"])
        self.assertFalse([n for n in imports.layout.get("counters", {}) if n.startswith("Used")])
        code = self.script(scripts, ops, 0x6d, 1)
        writes = [op.args[0] for op in code if op.code == 0x16 and op.args[1] == ("var", 7, 175)]
        self.assertEqual(len(writes), 2)  # marked, and unmarked again when the pack is full
        self.assertIn(("n", 1 << 3), writes[0][1])
        said = [t for op in code for t in map(str, op.args) if "Nothing here." in t]
        self.assertEqual(len(said), 2)  # before it can be taken, and after
        region, _ = self.stock.build(layout)
        self.assertFalse([f.text for f in areacheck.check(self.stock, layout, region) if "Taken" in f.text])

    def test_a_later_search_does_what_again_says(self):
        """Once the find is made, "again" runs at every search in place of the closed line, never in a fight. Before it, and
        for whoever may not have the find yet, the closed line stays."""
        chest = 1063
        flags = {name: {"number": 175, "bit": bit} for bit, name in enumerate(("Taken", "Asked", "Seen"))}
        def said(**more):
            use = {"flag": "Taken", "if": "Asked", "closed": "Nothing here.",
                   "actions": [{"message": "You take it."}, {"give": 1184}], **more}
            _, _, scripts, ops = self.compile([[200, 304, 0, 0, chest]], [{"at": [200, 304, chest], "use": use}],
                                              flags=flags, external=["Asked"])
            self.code = self.script(scripts, ops, 0x6d, 1)
            words = [t for op in self.code for t in map(str, op.args)]
            return {text: sum(text in t for t in words) for text in ("You take it.", "Nothing here.", "It is still here.", "Take it?")}
        self.assertEqual(said(), {"You take it.": 1, "Nothing here.": 2, "It is still here.": 0, "Take it?": 0})
        again = {"actions": [{"set": "Seen"}, {"message": "It is still here."},
                             {"when": {"ask": "Take it?", "actions": [{"message": "It is still here."}]}}]}
        self.assertEqual(said(again=again), {"You take it.": 1, "Nothing here.": 1, "It is still here.": 2, "Take it?": 1})
        at = next(i for i, op in enumerate(self.code) if "It is still here." in str(op.args))
        fight = ("var", 0x89, areastory.IN_FIGHT)
        self.assertIn(str(fight), str([op.args for op in self.code[:at] if op.code == 0x18][-1]))
        self.assertIn(("n", 1 << 2), next(op.args[0][1] for op in self.code[:at][::-1] if op.code == 0x16))  # (Seen's bit)
        # The checks read its flags too.
        self.assertIn({"set": "Seen"}, [a for part in areastory.branches({"actions": [], "again": again}) for a in part["actions"]])

    def test_a_shut_line_in_place_of_the_closed_one(self):
        """While its condition holds, "shut" is said to whoever may not have the find yet, and the closed line to the rest."""
        chest = 1063
        flags = {name: {"number": 175, "bit": bit} for bit, name in enumerate(("Taken", "Asked", "Late"))}
        use = {"flag": "Taken", "if": "Asked", "closed": "Leave it be.", "actions": [{"message": "You take it."}]}

        def compiled(**more):
            return self.compile([[200, 304, 0, 0, chest]], [{"at": [200, 304, chest], "use": {**use, **more}}],
                                flags=flags, external=["Asked", "Late"])
        shut = {"if": "Late", "message": "It won't open."}
        _, _, scripts, ops = compiled(shut=shut)
        code = self.script(scripts, ops, 0x6d, 1)
        words = [str(op.args) for op in code]
        at = next(i for i, text in enumerate(words) if "It won't open." in text)
        self.assertEqual(sum("It won't open." in text for text in words), 1)
        self.assertEqual(sum("Leave it be." in text for text in words), 2)  # (not yet, and after the find)
        self.assertIn(str(("n", 1 << 2)), " ".join(words[:at]))  # (Late's bit is looked at first)
        self.assertEqual(list(areastory.branches({"shut": shut})), [shut])  # (the checks read its flag)
        for wrong in ({"shut": {"if": "Late"}}, {"shut": {"message": "It won't open."}},
                      {"shut": shut, "pick": "It is locked.", "if": {"has": 1184}}):
            with self.subTest(wrong), self.assertRaisesRegex(ValueError, "Give a shut line its message and condition"):
                compiled(**wrong)

    def test_what_a_later_search_cannot_do(self):
        chest = 1063
        find = {"flag": "Taken", "actions": [{"message": "Dust."}]}
        for more, words in (({"again": {"actions": []}}, "repeatable actions without loot"),
                            ({"again": {}}, "repeatable actions without loot"),
                            ({"again": {"actions": [{"give": 1184}]}}, "repeatable actions without loot"),
                            ({"again": {"actions": [{"when": {"if": "Taken", "actions": [{"give": 1184}]}}]}},
                             "repeatable actions without loot"),
                            ({"again": {"actions": [{"message": "Dust."}]}, "empty": "Nothing."}, "in place of an empty line"),
                            ({"again": {"if": "Taken", "actions": [{"message": "Dust."}]}}, "Expected only actions$")):
            with self.subTest(more), self.assertRaisesRegex(ValueError, words):
                self.compile([[200, 304, 0, 0, chest]], [{"at": [200, 304, chest], "use": {**find, **more}}],
                             flags={"Taken": {"number": 175, "bit": 0}})
        with self.assertRaisesRegex(ValueError, "Expected only if unless actions$"):  # (a switch is the same each time)
            self.compile([[200, 304, 0, 0, chest]], [{"at": [200, 304, chest], "switch": {
                "actions": [{"message": "Click."}], "again": {"actions": [{"message": "Clack."}]}}}])

    def test_a_search_opens_the_talk_of_somebody_it_brings(self):
        """"talk Judge" calls that creature's own talk, wherever the layout lists the two, first find or later search."""
        chest, row = 1063, person("matriarch", 118, 20, 20)
        talk = [{"text": "That is mine.", "answers": [{"text": "  Keep it."}, {"text": "  No!", "actions": [{"fight": "self"}]}]}]
        judge = {"at": [320, 320, row[4]], "mood": "talk", "group": "Judge", "talk": talk}
        wake = [{"spawn": {"group": "Judge", "at": [[21, 20]], "side": "ally"}}, {"talk": "Judge"}]
        for use in ({"flag": "Taken", "actions": wake},
                    {"flag": "Taken", "actions": [{"message": "Dust."}],
                     "again": {"actions": [{"when": {"ask": "Pull?", "actions": wake, "else": [{"message": "You leave it."}]}}]}}):
            thing = {"at": [200, 304, chest], "use": use}
            for actors in ([thing, judge], [judge, thing]):
                _, _, scripts, ops = self.compile([[200, 304, 0, 0, chest], row], actors, flags={"Taken": {"number": 175, "bit": 0}})
                hook = [op for op in ops if op.code == 0x6e][-1]
                code = self.script(scripts, ops, 0x6d, 1)
                calls = [op.args for op in code if op.code == 0x14]
                self.assertEqual([list(args) for args in calls], [[("n", 1), hook.args[1]]])
                came = next(i for i, op in enumerate(code) if op.code == 0x25)
                self.assertLess(came, next(i for i, op in enumerate(code) if op.code == 0x14))

    def test_whose_talk_a_search_cannot_open(self):
        chest, rows = 1063, [person("matriarch", 118, 20, 20), person("patriarch", 78, 24, 20)]
        talk = [{"text": "Yes?", "answers": [{"text": "  Nothing."}, {"text": "  Who are you?"}]}]
        speaker = {"at": [320, 320, rows[0][4]], "mood": "talk", "group": "Judge", "talk": talk}
        other = {"at": [384, 320, rows[1][4]], "mood": "talk", "group": "Judge", "talk": talk}
        silent = {"at": [320, 320, rows[0][4]], "mood": "peaceful", "group": "Judge"}
        def built(actors, actions, **more):
            use = {"flag": "Taken", "actions": actions}
            return self.compile([[200, 304, 0, 0, chest], *rows], [{"at": [200, 304, chest], "use": use}, *actors],
                                flags={"Taken": {"number": 175, "bit": 0}}, **more)
        for actors in ([speaker], [speaker, other]):  # (of two who talk, the first speaks for both)
            built(actors, [{"talk": "Judge"}])
        for actors, name, words in (([silent], "Judge", "Nobody in Judge has a talk yet"), ([speaker], "Nobody", "Unknown group Nobody"),
                                    ([], "Judge", "Unknown group Judge")):
            with self.subTest(name=name, actors=len(actors)), self.assertRaisesRegex(ValueError, words):
                built(actors, [{"talk": name}])
        with self.assertRaisesRegex(ValueError, "Put talk last"):  # (nothing after it would run)
            built([speaker], [{"talk": "Judge"}, {"message": "Too late."}])
        built([speaker], [{"message": "Dust."}], triggers=[{"rect": [30, 30, 2, 1], "actions": [{"talk": "Judge"}]}])

    def test_a_gift_in_talk_leaves_its_owner_once(self):
        shield = {"gift": "Ironbulwark"}
        talk = [{"text": "Take it.", "actions": [{"give": shield}, {"when": {
            "if": {"has": shield}, "unless": "Given", "actions": [{"set": "Given"}]}}]}]
        record = areastory.gift_owner("Ironbulwark")
        base = self.stock.objects["RDFF", record[0]]
        carried = dataitems.with_items(base, [record[1]])
        row = person("matriarch", 118, 20, 20)
        with patch.dict(self.stock.objects, {("RDFF", record[0]): carried}):
            _, imports, _, _ = self.compile([row], [{"at": [320, 320, row[4]], "mood": "talk", "talk": talk}],
                                            flags={"Given": {"number": 189, "bit": 13}})
        self.assertNotIn(dataitems.placed(record[1]), dataitems.items_of(imports.chunks["RDFF", record[0]]))

    def test_a_trapped_find_pays_the_thief_once_it_is_kept(self):
        """The fear maze's lost pack holds the Boots of Speed: a full pack would have paid its trap's XP twice."""
        chest = 1063
        use = {"flag": "Taken", "trap": True, "skill_xp": 250, "closed": "Empty.",
               "actions": [{"message": "Boots."}, {"give": 1184}, {"money": 450}]}
        _, _, scripts, ops = self.compile([[200, 304, 0, 0, chest]], [{"at": [200, 304, chest], "use": use}],
                                          flags={"Taken": {"number": 175, "bit": 3}})
        code = self.script(scripts, ops, 0x6d, 1)
        paid = [i for i, op in enumerate(code) if op.code == 0x21 and op.args[1] == ("n", 250)]
        self.assertEqual(len(paid), 1)
        # The find is a part of its own, called first; then the award asks whether the find's bit stayed set.
        before = code[:paid[0]]
        call = max(i for i, op in enumerate(before) if op.code == 0x13)
        test = [op for op in before[call:] if op.code == 0x18]
        self.assertEqual(len(test), 1)
        self.assertIn("135, 175", repr(test[0]))

    def test_three_gifts_leave_their_owners(self):
        """Boots of Speed, Greenbright and Headsman (the user's picks, 2026-12-22)."""
        for file, gift, owner in (("fear-maze", "Boots of Speed", 202), ("curse-ruins", "Greenbright", 22),
                                  ("tsalaxa-outpost", "Headsman", 91)):
            with self.subTest(gift):
                layout = json.loads((MOD / "areas/sl" / f"{file}.json").read_bytes())
                holders = [a for a in layout["actors"] if f'{{"gift": "{gift}"}}' in json.dumps(a)]
                self.assertEqual(len(holders), 1)
                self.assertTrue("use" in holders[0] or areastory.fought(layout, holders[0]))
                self.assertEqual(areastory.gift_owner(gift)[0], owner)
                record = areastory.gift_owner(gift)[1]
                carried = dataitems.with_items(self.stock.objects["RDFF", owner], [record])
                imports = SimpleNamespace(stock=self.stock, chunks={},
                                          objects={**self.stock.objects, ("RDFF", owner): carried})
                n = areastory.world_gift(imports, gift)
                self.assertNotEqual(n, areastory.GIFTS[gift])
                self.assertEqual(worldgear.game_object_item(imports.chunks, n), dataitems.placed(record))
                self.assertNotIn(dataitems.placed(record), dataitems.items_of(imports.chunks["RDFF", owner]))

    def test_the_ruler_bound_and_unbound(self):
        rows = [person("patriarch", 78, 20, 20), person("guard", 105, 24, 20)]
        talk = [{"text": "Sit.", "answers": [
            {"text": "  Look.", "actions": [{"reveal-bound": ["self", "Court"]}]},
            {"text": "  Fight.", "actions": [{"reveal-ruler": ["self", "Court"]}]}]}]
        actors = [{"at": [320, 320, rows[0][4]], "mood": "talk", "group": "Ruler", "talk": talk,
                   "unmasked": RULER, "bound": {"ac": 2}},
                  {"at": [384, 320, rows[1][4]], "mood": "peaceful", "group": "Court"}]
        triggers = [{"rect": [30, 30, 2, 1], "if": {"gone": "Ruler"}, "actions": [{"message": "It is over."}]}]
        with patch.object(isles, "build", wraps=isles.build) as build:
            _, _, scripts, ops = self.compile(rows, actors, triggers=triggers)
        made = [(call.args[1]["art"].split("/")[1], call.args[1].get("stats", {}).get("ac"))
                for call in build.call_args_list if not call.kwargs.get("change")]
        self.assertEqual(sorted(made, key=str).count(("doppelganger", None)), 1)  # the guard's, for both endings
        self.assertIn(("ruler", 2), made)
        self.assertIn(("ruler", -6), made)
        # Gone asks about the disguise, the figure that changes and both true forms.
        near = self.script(scripts, ops, 0x6a, 5)
        self.assertEqual(repr(near).count("code=128"), 4)

    def test_the_true_form_carries_the_loot(self):
        """Dirssa wears Pehtucl's ring: the ssurran he passes for carries nothing, the doppelganger drops it."""
        rows = [person("patriarch", 78, 20, 20), person("guard", 105, 24, 20)]
        talk = [{"text": "Sit.", "answers": [{"text": "  Look.", "actions": [{"reveal": ["self", "Court"]}]}]}]
        actors = [{"at": [320, 320, rows[0][4]], "mood": "talk", "group": "Ruler", "talk": talk,
                   "unmasked": RULER, "loot": [1184]},
                  {"at": [384, 320, rows[1][4]], "mood": "peaceful", "group": "Court"}]
        _, imports, _, _ = self.compile(rows, actors)
        carried = [n for (kind, n), data in {**self.made, **imports.chunks}.items() if kind == "RDFF"
                   and dataitems.records(data)[0][0].kind == 2 and dataitems.items_of(data)]
        self.assertEqual(len(carried), 1)
        layout = json.loads((MOD / "areas/sl/tribe-village.json").read_bytes())
        dirssa = next(a for a in layout["actors"] if "loot" in a and "unmasked" in a)
        self.assertEqual(dirssa["loot"], [{"gift": "Ring of Protection +1"}])

    def test_the_giants_chief_brings_everyone(self):
        """A script's second fight brings nobody, so one names every group: played, the chief struck fought alone."""
        layout = json.loads((MOD / "areas/sl/giants-isle.json").read_bytes())
        chief = next(a for a in layout["actors"] if a["at"][2:] and isinstance(a["at"][2], dict)
                     and a["at"][2].get("art") == "grey-isles/chief-giant")
        self.assertEqual([a["fight"] for a in chief["attacked"]["actions"] if "fight" in a], [["self", "Camp", "Guards"]])
        self.assertTrue(areastory.fought(layout, chief))
        self.assertEqual(areastory.fought_groups(chief["attacked"]), {"self", "Camp", "Guards"})
        spawned = chief["attacked"]["actions"][2]["when"]["else"][1]["spawn"]
        self.assertEqual((spawned["group"], spawned["side"], len(spawned["at"])),
                         ("Guards", "foe", sum(a.get("group") == "Guards" for a in layout["actors"])))
        # The 800 ceramic pieces he pays for the spawn, once: killed after that he has none left.
        purse = chief["killed"]["actions"][1]["when"]
        self.assertEqual((purse["unless"], purse["actions"][-1]), ("Chief paid", {"money": 800}))

    def test_anyone_in_the_party(self):
        triggers = [{"rect": [30, 30, 2, 1], "if": {"member": "Druid"}, "actions": [{"message": "Leaves stir."}]}]
        _, _, scripts, ops = self.compile([], [], triggers=triggers)
        text = repr(self.script(scripts, ops, 0x6a, 5))
        # A field of object 1 to 3 reads an object's template, not a member: the party is walked
        # with 34h (the next member) into a local, each read through 8028h (played: the golem
        # bowed to a druid second in the party, 2026-12-21).
        self.assertIn("code=52", text)
        self.assertIn("32808, [71, 17]", text)
        self.assertNotIn("('field', 1, [71, 17])", text)
        with self.assertRaisesRegex(ValueError, "can't show or hide a reply"):
            self.compile([[480, 480, 0, 0, 118]], [{"at": [480, 480, 118], "mood": "talk",
                               "talk": [{"text": "Hi.", "answers": [{"text": "  Druid?", "if": {"member": "Druid"}},
                                                                    {"text": "Goodbye."}]}]}])


if __name__ == "__main__":
    unittest.main()
