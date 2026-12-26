"""Questions and hooks that read a layout's flags inside the game's own scripts."""
import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areaart, areacheck, areaeditstock, areahooks, areas, areastory, gpl  # noqa: E402

GAMES = {"sl": os.environ.get("DSUN_SL"), "wotr": os.environ.get("DSUN_WOTR")}
FLAGS = {"Pact": {"number": 189, "bit": 0}, "Told": {"number": 189, "bit": 1}}

# maps whose own script calls a part that ends in 31h: the map, the part's script and its offset
ENDED = {"sl": [(11, 177, 1), (26, 28, 608), (28, 15, 963)],
         "wotr": [(56, 81, 932), (58, 96, 112), (61, 210, 1026), (69, 327, 118)]}


def build(game, objects=(), actors=(), **more):
    stock = areas.Stock(GAMES[game], game)
    source, area = (2, 12) if game == "sl" else (50, 64)
    layout = {"version": 1, "game": game, "source": source, "area": area, "name": "Test",
              "objects": [[None, r] for r in objects], "actors": list(actors), "flags": FLAGS, **more}
    imports = areaart.Imports(stock)
    region, art = stock.build(layout, borrowed=imports)
    scripts = dict(stock.scripts)
    areas.apply_art(scripts, layout, art)
    areas.doorway(scripts, layout)
    areastory.compile_story(imports, region, scripts)
    return stock, scripts


def ops(scripts, n):
    return gpl.decode(scripts["GPL ", n], areahooks.fields(scripts))


def ops_of(scripts, key):
    return gpl.decode(scripts[key], areahooks.fields(scripts))


def at(code, offset):
    return next(i for i, op in enumerate(code) if op.at == offset)


class WalkTriggers(unittest.TestCase):
    """The game runs a walk trigger at a party member's step in a fight too."""

    def trigger(self, game, node):
        """The code of NODE's script in GAME, and whether it is all inside "no fight is on"."""
        _, scripts = build(game, triggers=[{"rect": [5, 5, 2, 2], **node}])
        code = ops(scripts, max(n for kind, n in scripts if kind == "GPL "))
        test = ("expr", [("var", 0x89, areastory.IN_FIGHT), "==", ("n", 0)])
        return code, code[1].code == 0x18 and code[1].args[0] == test and [op.code for op in code[-2:]] == [0x67, 0x31]

    def test_a_question_waits_for_the_end_of_a_fight(self):
        ask = {"ask": "Do you go in?", "actions": [{"set": "Told"}]}
        for game in GAMES:
            if not GAMES[game]:
                continue
            for node in ({"actions": [{"when": ask}]}, {"unless": "Told", "actions": [{"set": "Pact"}, {"when": ask}]},
                         {"actions": [{"when": {"if": "Pact", "actions": [{"xp": 5}], "else": [{"when": ask}]}}]},
                         {"actions": [{"rest": True}]}):
                with self.subTest(game=game, node=node):
                    self.assertTrue(self.trigger(game, node)[1])

    def test_a_fight_waits_too(self):
        """A fight asked for in a fight spent its flag and placed its foes mid-fight: the dock raid's ambush,
        crossed while the masks fought (Codex's 1515)."""
        for actions in ([{"set": "Raid"}, {"ambush": "Raiders"}], [{"set": "Stirred"}, {"fight": "Stone"}],
                        [{"set": "Hall"}, {"reveal": ["Masks"]}],
                        [{"set": "Seen"}, {"when": {"if": "Night", "actions": [{"fight": "Guards"}]}}]):
            with self.subTest(actions=actions):
                self.assertTrue(areastory.stops_party({"actions": actions}))
        # People already there, who come again at the next step, still join one (the villa's door guards).
        self.assertFalse(areastory.stops_party({"unless": {"gone": "Door guards"}, "actions": [{"fight": "Door guards"}]}))
        # Nor does a flag that only their line spends make them wait (the pyramid's Jaguar Warriors).
        line = {"when": {"unless": "Stopped", "actions": [{"set": "Stopped"}, {"message": "Stop!"}]}}
        self.assertFalse(areastory.stops_party({"actions": [line, {"fight": "Guards"}]}))
        self.assertTrue(areastory.stops_party({"actions": [{"set": "Stopped"}, {"when": {"if": "News", "actions": [{"fight": "Guards"}]}}]}))
        # But one that a line's way sets, and that stops the fight itself the next time, does.
        warned = {"when": {"if": "Warned", "actions": [{"set": "Raided"}, {"message": "Too late!"}], "else": [{"set": "Raided"}]}}
        fight = {"fight": "Raiders"}
        self.assertTrue(areastory.stops_party({"unless": "Raided", "actions": [warned, fight]}))
        self.assertTrue(areastory.stops_party({"actions": [{"when": {"unless": "Raided", "actions": [fight]}}, warned]}))
        self.assertTrue(areastory.stops_party({"actions": [{"when": {"if": "Raided", "actions": [{"message": "Quiet."}], "else": [fight]}}, warned]}))
        self.assertFalse(areastory.stops_party({"unless": "Peace", "actions": [warned, fight]}))
        raid = next(t for t in json.loads((Path(areastory.__file__).resolve().parents[1] / "areas/sl/merchants-isle.json")
                                          .read_bytes())["triggers"] if {"ambush": "Raiders"} in t["actions"])
        self.assertTrue(areastory.stops_party(raid))

    def test_the_others_run_in_a_fight(self):
        for game in GAMES:
            if not GAMES[game]:
                continue
            for actions in ([{"message": "Feet scrape on stone."}], [{"move": [12, 9, 9]}] if game == "sl" else [{"set": "Pact"}],
                            [{"when": {"if": "Told", "actions": [{"set": "Pact"}]}}]):
                with self.subTest(game=game, actions=actions):
                    code, waits = self.trigger(game, {"actions": actions})
                    self.assertFalse(waits)
                    self.assertNotIn(("var", 0x89, areastory.IN_FIGHT), [v for op in code if op.code == 0x18 for v in op.args[0][1]])


class Limits(unittest.TestCase):
    def test_tests_too_deep_for_the_game(self):
        """At 32 tests inside one another the game stops with BAD GPL EXIT."""
        def chain(n):
            node = {"when": {"if": "Told", "actions": [{"xp": 1}]}}
            for _ in range(n - 1):
                node = {"when": {"if": "Pact", "actions": [{"xp": 1}], "else": [node]}}
            return [{"rect": [5, 5, 2, 2], "actions": [node]}]
        for game in GAMES:
            if not GAMES[game]:
                continue
            with self.subTest(game=game):
                build(game, triggers=chain(20))
                with self.assertRaisesRegex(ValueError, "Too many tests inside one another"):
                    build(game, triggers=chain(32))

    def test_no_hook_between_a_test_and_what_turns_it_around(self):
        for game in GAMES:
            if not GAMES[game]:
                continue
            chunks = areas.Stock(GAMES[game], game).scripts
            script, turned = next((n, op.at) for kind, n in sorted(chunks) if kind == "GPL "
                                  for op in ops_of(chunks, (kind, n)) if op.code == 0x0E)
            with self.subTest(game=game, script=script), self.assertRaisesRegex(ValueError, "between a test"):
                build(game, hooks=[{"script": script, "before": turned, "actions": [{"set": "Told"}]}])


class Register(unittest.TestCase):
    def test_a_script_whose_last_byte_only_looks_like_its_end(self):
        """The Loader's addition to a map's script ends with a jump back, here to 131h: its last byte is an end's."""
        jump = lambda to: areas._command(0x64, to)  # noqa: E731
        key = ("MAS ", 4)
        main = b"".join(jump(at + 3) for at in range(0, 0x132, 3)) + b"\x31"
        chunks = {key: main + jump(0x131)}
        new = jump(0x20)
        areahooks.register(chunks, key, new)
        found = [op.args[0][1] for op in gpl.decode(chunks[key], b"") if op.code == 0x64]
        self.assertIn(0x131, found)
        self.assertIn(0x20, found)
        # The first command now goes to the new ones, past itself moved and its jump back.
        self.assertEqual(found[0], len(main) + 3 + 6)

    def reaches(self, chunks, area, stop, without=None):
        """Whether map AREA's script can come to its call of (SCRIPT, OFFSET), and if WITHOUT names a door's
        script, whether it can without setting that door."""
        code = ops_of(chunks, ("MAS ", area))
        index, ways, seen = {op.at: n for n, op in enumerate(code)}, [0], set()
        while ways:
            i = ways.pop()
            op = code[i]
            if i in seen or op.code == 0x6A and op.args[5][1] == without:
                continue
            seen.add(i)
            if op.code == 0x14 and [v for _, v in op.args] == [stop[1], stop[0]]:
                return True
            if op.code in (0x3E, 0x3F, 0x63, 0x64):
                ways.append(index[op.args[0][1]])
            if op.code not in (0x31, 0x64):
                ways.append(i + 1)
        return False

    def test_what_is_added_comes_before_a_part_that_ends_the_arrival(self):
        """A part ending in 31h ends the map's script that called it too: a door, a talk or a letter
        set after the call never worked there (the sequel's mines, volcano and Under Tyr)."""
        for game, places in ENDED.items():
            if not GAMES[game]:
                continue
            stock = areas.Stock(GAMES[game], game)
            for area, script, offset in places:
                with self.subTest(game=game, area=area):
                    chunks = dict(stock.scripts)
                    for n in (7001, 7002):  # (twice: a door from another map, then the map's own)
                        areahooks.register(chunks, ("MAS ", area), areas._command(0x6A, 1, 2, 3, 4, 1, n, 0))
                    self.assertTrue(self.reaches(chunks, area, (script, offset)))
                    for n in (7001, 7002):
                        self.assertFalse(self.reaches(chunks, area, (script, offset), without=n))

    def test_a_door_from_such_a_map(self):
        for game, (area, script, offset) in ((game, places[0]) for game, places in ENDED.items()):
            if not GAMES[game]:
                continue
            with self.subTest(game=game):
                _, scripts = build(game, door={"from": area, "outside": [5, 5, 1, 1], "enter": [10, 10],
                                               "inside": [12, 12, 1, 1], "leave": [7, 7]})
                self.assertTrue(self.reaches(scripts, area, (script, offset)))
                self.assertFalse(self.reaches(scripts, area, (script, offset), without=80 if game == "sl" else 39))

    def test_a_door_from_a_script_whose_last_byte_only_looks_like_its_end(self):
        for game, area in (("sl", 2), ("wotr", 50)):
            if not GAMES[game]:
                continue
            with self.subTest(game=game):
                chunks, key = dict(areas.Stock(GAMES[game], game).scripts), ("MAS ", area)
                main = areas._command(0x64, 3) + b"\x61" * 0x12E + b"\x31"
                chunks[key] = main + areas._command(0x64, 0x131)
                free = 12 if game == "sl" else 64
                areas.doorway(chunks, {"game": game, "area": free, "flags": {}, "door": {
                    "from": area, "outside": [5, 5, 1, 1], "enter": [10, 10], "inside": [12, 12, 1, 1], "leave": [7, 7]}})
                code = ops_of(chunks, key)
                jump = code[0]
                self.assertEqual(code[at(code, jump.args[0][1])].code, 0x6A)
                self.assertIn(0x131, [op.args[0][1] for op in code if op.code == 0x64])


@unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
class ShatteredLands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = areas.Stock(GAMES["sl"], "sl")

    def test_a_question_waits_for_its_flag_and_sets_another(self):
        question = {"menu": 78, "beside": "Who are you?", "question": "The young are free.", "answer": "Free!",
                    "if": "Pact", "unless": "Told", "actions": [{"set": "Told"}]}
        stock, scripts = build("sl", questions=[question])
        old, new = stock.scripts["GPL ", 78], scripts["GPL ", 78]
        code = ops(scripts, 78)
        jump = code[at(code, 743)]
        self.assertEqual(jump.code, 0x64)
        self.assertGreaterEqual(jump.args[0][1], len(old))
        menu = code[at(code, jump.args[0][1])]
        before = ops(stock.scripts, 78)[at(ops(stock.scripts, 78), 743)].args[0]["replies"]
        replies = menu.args[0]["replies"]
        self.assertEqual([r["goto"] for r in replies[1:]], [r["goto"] for r in before])
        self.assertIn(("var", 135, 189), replies[0]["if"][1])
        # In the script itself: loading another one would clear what she has been asked.
        answer = code[at(code, replies[0]["goto"][1]):][:3]
        self.assertEqual([op.code for op in answer], [0x4F, 0x16, 0x15])
        self.assertEqual(answer[1].args[1], ("var", 7, 189))
        # Nothing before the script's old end moved, but the command jumped from.
        self.assertEqual(old[:743], new[:743])
        self.assertEqual(old[910:], new[910:len(old)])

    def test_a_question_in_every_menu_that_has_the_words(self):
        question = {"menu": 78, "beside": "How is the tribe doing?", "question": "Kivssan can rest.",
                    "answer": "Good.", "if": "Pact"}
        with self.assertRaisesRegex(ValueError, "found 2"):
            build("sl", questions=[question])
        _, scripts = build("sl", questions=[{**question, "all": True, "ends": True}])
        code = ops(scripts, 78)
        for menu in (6212, 6694):
            replies = code[at(code, code[at(code, menu)].args[0][1])].args[0]["replies"]
            self.assertEqual(replies[0]["text"][1].strip(), "Kivssan can rest.")
            way_out = code[at(code, replies[0]["goto"][1]) + 1]
            # Past "May you always find prey."
            self.assertEqual((way_out.code, way_out.args[0][1]), (0x64, 7214))

    def test_two_questions_share_a_menu(self):
        rows = [{"menu": 78, "beside": "Who are you?", "question": q, "answer": "Yes.", "if": "Pact"} for q in "AB"]
        _, scripts = build("sl", questions=rows)
        code = ops(scripts, 78)
        first = code[at(code, code[at(code, 743)].args[0][1])]   # the first copy, now a jump itself
        replies = code[at(code, first.args[0][1])].args[0]["replies"]
        self.assertEqual([r["text"][1].strip() for r in replies[:3]], ["A", "B", "Who are you?"])

    def test_the_last_battle_gains_an_ally(self):
        row = [320, 320, 0, 0, {"art": "grey-isles/warrior", "base": 84, "stats": {"name": "Hunter"}}]
        actor = {"at": [320, 320, row[4]], "mood": "peaceful", "group": "War band"}
        hooks = [{"script": 62, "before": 2647, "if": "Pact",
                  "actions": [{"message": "The tribe is here."},
                              {"spawn": {"group": "War band", "at": [[87, 20]], "side": "ally"}}]},
                 {"script": 62, "before": 5032, "if": "Pact", "unless": {"gone": "War band"},
                  "actions": [{"send": {"group": "War band", "to": [10, 85, 22]}}]}]
        stock, scripts = build("sl", [row], [actor], hooks=hooks)
        code = ops(scripts, 62)
        start = code[at(code, 2647)].args[0][1]
        # The moved test and its branch are the game's, and the script goes on after them.
        was = ops(stock.scripts, 62)
        added = code[at(code, start):]
        moved = code[at(code, len(stock.scripts["GPL ", 62])):]
        self.assertEqual([op.args for op in moved[:2]], [op.args for op in was[at(was, 2647):][:2]])
        self.assertEqual((moved[2].code, moved[2].args[0][1]), (0x64, 2663))
        body = added[:next(i for i, op in enumerate(added) if op.code == 0x64) + 1]
        self.assertEqual([op.code for op in body[:3]], [0x18, 0x3E, 0x4F])
        self.assertEqual(body[-1].args[0][1], moved[0].at)
        made = next(op for op in body if op.code == 0x25)
        self.assertEqual([a[1] for a in made.args[2:4]], [87, 20])
        self.assertIn([("n", 18), made.args[0], ("n", 1), ("n", 0)], [op.args for op in body if op.code == 0x22])
        self.assertNotIn(0x14, [op.code for op in body])
        # The figure isn't standing on the layout's own map.
        self.assertFalse([op for op in gpl.decode(scripts["MAS ", 12], b"") if op.code == 0x25])

    def test_instead_ends_the_stock_scene(self):
        hook = {"script": 78, "before": "What do you wish of me, unscaled one?", "if": "Told", "instead": True,
                "actions": [{"message": "She turns away."}]}
        _, scripts = build("sl", hooks=[hook])
        code = ops(scripts, 78)
        added = code[at(code, code[at(code, 324)].args[0][1]):]
        # The message is nobody's line, so it goes under the emblem and her face (30) comes back.
        self.assertEqual([op.code for op in added[:10]],
                         [0x18, 0x3E, 0x54, 0x4F, 0x4F, 0x4F, 0x54, 0x31, 0x67, 0x64])
        self.assertEqual([added[i].args[0][1] for i in (2, 6)], [0, 30])

    def test_narration_wears_no_speakers_face(self):
        """Where nobody is speaking in the stock script, a scene's message still goes under the emblem: the last person
        spoken to, on another map even, kept their face over "The pens are quiet" (played, 2026-12-23)."""
        hook = {"script": 137, "before": 1930, "if": "Told", "instead": True}
        for actions, codes in (([{"message": "The pens are quiet."}], [0x18, 0x3E, 0x54, 0x4F]),
                               ([{"set": "Pact"}], [0x18, 0x3E, 0x16, 0x19])):
            with self.subTest(actions):
                code = ops(build("sl", hooks=[hook | {"actions": actions}])[1], 137)
                added = code[at(code, code[at(code, 1930)].args[0][1]):]
                self.assertEqual([op.code for op in added[:4]], codes)
                if codes[2] == 0x54:
                    self.assertEqual(added[2].args[0], ("n", 0))

    def test_a_scene_ends_as_the_part_it_stands_in_for(self):
        """31h ends everything, the area's arrival too: a part of a script that the map's own calls goes back by 19h
        or 15h (Draj's old pens: GPL 137 at 78Ah brings the guards back, and 31h there left the doors shut)."""
        own = ops(self.stock.scripts, 137)
        found = {areahooks.ending(own, i) for i in range(len(own))}
        self.assertEqual(found, {0x15, 0x19, 0x31})
        self.assertEqual(areahooks.ending(own, at(own, 1930)), 0x19)
        hook = {"script": 137, "before": 1930, "if": "Told", "instead": True, "actions": [{"set": "Pact"}]}
        code = ops(build("sl", hooks=[hook])[1], 137)
        added = code[at(code, code[at(code, 1930)].args[0][1]):]
        self.assertEqual([op.code for op in added[:6]], [0x18, 0x3E, 0x16, 0x19, 0x67, 0x64])

    def test_llods_rod_goes_to_a_new_obelisk(self):
        """A seventh stop (Draj's market): its reply once the flag is set, its place in the count, and the move."""
        spec = {"flag": "Pact", "reply": "Market of Draj.", "name": "the market of Draj", "at": [13, 85]}
        stock, scripts = build("sl", obelisk=spec)
        old, new = ops(stock.scripts, areahooks.ROD), ops(scripts, areahooks.ROD)
        texts = lambda op: [str(r["text"][-1]) for r in op.args[0]["replies"]]  # noqa: E731
        menu, = (op for op in new if op.code == 0x48 and "  Market of Draj." in texts(op))
        texts = texts(menu)
        self.assertEqual(texts.index("  Market of Draj.") + 1, texts.index(areahooks.ROD_STAYS))
        chosen = new[at(new, menu.args[0]["replies"][texts.index("  Market of Draj.")]["goto"][1]):][:3]
        self.assertEqual([op.code for op in chosen], [0x16, 0x0A, 0x15])
        self.assertEqual(chosen[0].args, [("n", 12), areahooks.ROD_STOP])
        self.assertEqual(chosen[1].args[1], ("str", "the market of Draj"))
        moves = lambda code: [op.args[1:4] for op in code if op.code == 0x5E]  # noqa: E731
        self.assertEqual([m for m in moves(new) if m not in moves(old)], [[("n", 12), ("n", 13), ("n", 85)]])
        # One more in the count: the second half goes up by one, before the two are added.
        more = [("expr", [("var", 0x82, 1), "+", ("n", 1)]), ("var", 2, 1)]
        self.assertEqual(sum(op.args == more for op in new) - sum(op.args == more for op in old), 1)
        for bad, why in (({**spec, "flag": "Nobody"}, "flag"), ({**spec, "more": 1}, "only flag")):
            with self.assertRaisesRegex(ValueError, why):
                build("sl", obelisk=bad)

    def test_a_long_scene_goes_in_a_script_of_its_own(self):
        """The arena's script (GPL 2) has almost no room left once the Loader's patches are in it."""
        hook = {"script": 2, "before": 1, "if": "Told", "instead": True, "actions": [{"message": "It is quiet."}]}
        room = len(self.stock.scripts["GPL ", 2]) + areahooks.SCENE_ROOM + 200
        for longest, alone in ((room, False), (room - 190, True)):
            with self.subTest(longest), patch.object(areahooks.pensasks, "LONGEST", longest):
                stock, scripts = build("sl", hooks=[hook])
                self.assertLessEqual(len(scripts["GPL ", 2]), longest)
                code = ops(scripts, 2)
                added = code[at(code, code[1].args[0][1] if code[1].code == 0x64 else code[0].args[0][1]):]
                calls = [op for op in added if op.code == 0x14]
                self.assertEqual(bool(calls), alone)
                if alone:
                    scene = ops(scripts, calls[0].args[1][1])
                    self.assertTrue(any(op.code == 0x4F for op in scene))
                    self.assertEqual(scene[-1].code, 0x19)

    def test_check_area_reads_them(self):
        stock = areas.Stock(GAMES["sl"], "sl")
        layout = {"version": 1, "game": "sl", "source": 2, "area": 12, "name": "Test", "flags": FLAGS,
                  "questions": [{"menu": 78, "beside": "Who are you?", "question": "Q", "answer": "A",
                                 "if": "Pact"}],
                  "hooks": [{"script": 62, "before": 2647, "actions": [{"set": "Told"}]}]}
        found = [f.text for f in areacheck.check(stock, layout, stock.build(layout)[0])]
        self.assertTrue(any("Pact is never set" in text for text in found), found)
        self.assertTrue(any("Told changes but is never tested" in text for text in found), found)

    def test_the_window_adds_both_from_the_script_read(self):
        import tkinter as tk
        from dsloader import areaeditstory, editor
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        errors = patch.object(areaeditstory.messagebox, "showerror", side_effect=AssertionError)
        errors.start()
        self.addCleanup(errors.stop)
        # The staged acts own the flags' words.
        nothing = patch.object(areas, "LAYOUTS", Path("/nowhere/areas"))
        nothing.start()
        self.addCleanup(nothing.stop)
        window = editor.Editor(root)
        window.start(areas.Stock(GAMES["sl"], "sl"), {"version": 1, "game": "sl", "source": 2, "area": 12,
                                                      "name": "Test", "flags": FLAGS})
        page = areaeditstory.StoryDialog(window, (ValueError,))

        def widgets(kind, parent):
            for child in parent.winfo_children():
                if isinstance(child, kind):
                    yield child
                yield from widgets(kind, child)

        def add(at, words, label):
            page.switch(lambda: page.read(at))
            text, = widgets(tk.Text, page.body)
            text.mark_set("insert", text.search(words, text.index("insert")))
            next(b for b in widgets(tk.Button, page.body) if b["text"] == label).invoke()
        add((78, 743), "Who are you?", "Add a question here")
        fields = list(widgets(tk.Entry, page.body))  # (the first is the list of additions)
        fields[3].delete(0, "end")
        fields[3].insert(0, "The young are free.")
        text, = widgets(tk.Text, page.body)
        text.insert("1.0", "if Pact\nunless Told\nset Told\n")
        add((78, 324), "What do you wish", "Add before this step")
        page.switch(page.apply)
        layout = window.layout
        self.assertEqual(layout["questions"], [{
            "menu": 78, "beside": "Who are you?", "question": "The young are free.", "answer": "New reply.",
            "if": "Pact", "unless": "Told", "actions": [{"set": "Told"}]}])
        self.assertEqual(layout["hooks"], [{
            "script": 78, "before": "What do you wish of me, unscaled one?",
            "actions": [{"message": "Something new happens."}]}])

        # Read it shows the script the fields name now, not the one the page opened with (#1617).
        first, second = [n for kind, n in sorted(self.stock.scripts) if kind == "GPL "][:2]
        page = areaeditstory.StoryDialog(window, (ValueError,))
        page.data["hooks"] = [{"script": first, "before": 1, "actions": [{"message": "Hello."}]}]
        page.data.pop("questions")
        page.switch(lambda: areaeditstock.page(page))
        script = next(e for e in widgets(tk.Entry, page.body) if type(e) is tk.Entry and e.get() == str(first))
        script.delete(0, "end")
        script.insert(0, str(second))
        next(b for b in widgets(tk.Button, page.body) if b["text"] == "Read it").invoke()
        box, = widgets(tk.Listbox, page.body)
        self.assertEqual(box.get(box.curselection()[0]), f"Script {second} at 1")
        self.assertEqual(page.data["hooks"][0]["script"], second)

    def test_a_step_is_named_so_that_it_is_found_again(self):
        """Two lines apart only by spaces, and a line that is a number, go by their offsets (#1615, #1616)."""
        for game, alike, number in (("sl", (46, 23), (159, 3382)), ("wotr", (30, 182), (300, 723))):
            scripts = areas.Stock(GAMES[game], game).scripts
            for n, at in (alike, number):
                with self.subTest(game=game, script=n):
                    code = ops(scripts, n)
                    self.assertEqual(areahooks.named(code, code[areahooks.place(code, at, n)]), at)
            said = 0
            for n in (alike[0], number[0]):
                code = ops(scripts, n)
                for i, op in enumerate(code):
                    name = areahooks.named(code, op)
                    said += isinstance(name, str)
                    self.assertEqual(areahooks.place(code, name, n), i)
            self.assertTrue(said)

    def test_the_window_text_keeps_the_figures_squares(self):
        from dsloader import areaeditstory
        for action in ({"spawn": {"group": "War band", "at": [[87, 20], [88, 21]], "side": "foe"}},
                       {"spawn": {"group": "War band", "at": [[87, 20]]}},
                       {"send": {"group": "War band", "to": [10, 85, 22]}}):
            text = "\n".join(areaeditstory.instructions({"actions": [action]}))
            self.assertEqual(areaeditstory.parse(text, False), {"actions": [action]})

    def test_a_scene_keeps_its_own_numbers(self):
        n = next(n for (kind, n) in sorted(self.stock.scripts) if kind == "GPL "
                 and (2, 8) in areastory.variables(ops(self.stock.scripts, n)))
        code = ops(self.stock.scripts, n)
        spot = next(op.at for op in code if op.code == 0x4F)
        hook = {"script": n, "before": spot, "if": {"member": "Druid"}, "actions": [{"set": "Told"}]}
        with self.assertRaisesRegex(ValueError, "keeps its own numbers"):
            build("sl", hooks=[hook])

    def test_refusals(self):
        good = {"script": 78, "before": 324, "actions": [{"set": "Told"}]}
        for change, message in (({"before": 325}, "No command"), ({"before": "Nobody says this"}, "found 0"),
                                ({"script": 9999}, "No script"), ({"actions": []}, "an action"),
                                ({"before": 317}, "between a test"), ({"if": {"class": "Ranger"}}, "Use member"),
                                ({"actions": [{"send": {"group": "Nobody", "to": [10, 5, 5]}}]}, "Unknown group")):
            with self.subTest(change), self.assertRaisesRegex(ValueError, message):
                build("sl", hooks=[{**good, **change}])


@unittest.skipUnless(GAMES["wotr"], "needs Wake of the Ravager")
class Ravager(unittest.TestCase):
    def test_a_hook_in_a_sequel_script(self):
        stock = areas.Stock(GAMES["wotr"], "wotr")
        n, op = next((n, op) for (kind, n) in sorted(stock.scripts) if kind == "GPL "
                     for op in ops(stock.scripts, n) if op.code == 0x4F and op.args[1][0] == "str")
        flags = {"Pact": {"number": areastory.pool(stock)[0], "bit": 0}}
        hook = {"script": n, "before": op.at, "unless": "Pact", "actions": [{"message": "Wait."}, {"set": "Pact"}]}
        _, scripts = build("wotr", flags=flags, hooks=[hook])
        code = ops(scripts, n)
        added = code[at(code, code[at(code, op.at)].args[0][1]):]
        self.assertEqual([o.code for o in added[:6]], [0x18, 0x3E, 0x4F, 0x4F, 0x4F, 0x16])
        moved = code[at(code, len(stock.scripts["GPL ", n]))]
        self.assertEqual(moved.args, op.args)

    def test_a_question_joins_a_sequel_menu(self):
        """The menu command (48h) is Shattered Lands', its scripts without their table of field types."""
        stock = areas.Stock(GAMES["wotr"], "wotr")
        word = areastory.pool(stock)[0]
        flags = {"Pact": {"number": word, "bit": 0}, "Told": {"number": word, "bit": 1}}
        plain = {"menu": 140, "beside": "Tell me about your inn.", "question": "Do you know the shore?",
                 "answer": "I have never seen it."}
        told = {**plain, "if": "Pact", "unless": "Told", "actions": [{"set": "Told"}], "ends": True}
        was = ops(stock.scripts, 140)
        menu = was[at(was, 952)]
        for question, codes in ((plain, [0x4F, 0x15]), (told, [0x4F, 0x16, 0x64])):
            with self.subTest(question):
                _, scripts = build("wotr", flags=flags, questions=[question])
                self.assertEqual(scripts["GPL ", 140][:952], stock.scripts["GPL ", 140][:952])
                code = ops(scripts, 140)
                jump = code[at(code, 952)]
                self.assertEqual(jump.code, 0x64)
                new = at(code, jump.args[0][1])
                replies = code[new].args[0]["replies"]
                self.assertEqual(replies[1]["text"][1], "  Do you know the shore?")
                self.assertEqual(replies[:1] + replies[2:], menu.args[0]["replies"])
                # Back to what the game does after its menu.
                self.assertEqual((code[new+1].code, code[new+1].args[0][1]), (0x64, was[at(was, 952) + 1].at))
                answer = code[at(code, replies[1]["goto"][1]):][:len(codes)]
                self.assertEqual([op.code for op in answer], codes)
        # Past Reyhan's farewell, where the talk's own "done" is set.
        self.assertEqual(code[at(code, answer[-1].args[0][1])].args[1], ("var", 14, 16))

    def test_an_answer_too_long_for_the_window(self):
        question = {"menu": 140, "beside": "Tell me about your inn.", "question": "Q" * 49, "answer": "A."}
        flags = {"Pact": {"number": areastory.pool(areas.Stock(GAMES["wotr"], "wotr"))[0], "bit": 0}}
        with self.assertRaisesRegex(ValueError, "1 to 48"):
            build("wotr", flags=flags, questions=[question])

    def test_the_window_offers_it(self):
        import tkinter as tk
        from dsloader import areaeditstory, editor
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No Tk display: {error}")
        self.addCleanup(root.destroy)
        window = editor.Editor(root)
        window.start(areas.Stock(GAMES["wotr"], "wotr"), {"version": 1, "game": "wotr", "source": 50, "area": 64,
                                                          "name": "Test"})
        page = areaeditstory.StoryDialog(window, (ValueError,))
        page.switch(lambda: page.read((140, 952)))

        def widgets(kind, parent):
            for child in parent.winfo_children():
                if isinstance(child, kind):
                    yield child
                yield from widgets(kind, child)
        text, = widgets(tk.Text, page.body)
        text.mark_set("insert", text.search("Tell me about your inn", text.index("insert")))
        with patch.object(areaeditstory.messagebox, "showerror", side_effect=AssertionError):
            next(b for b in widgets(tk.Button, page.body) if b["text"] == "Add a question here").invoke()
        self.assertEqual([(q["menu"], q["beside"]) for q in page.data["questions"]], [(140, "Tell me about your inn.")])


if __name__ == "__main__":
    unittest.main()
