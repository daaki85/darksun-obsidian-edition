"""Draj's arena after the war (areas/sl/draj-arena.json): Papan in the old Announcer's box, her two braxat and their
bargain, the shield, and nothing of it before the last battle."""
import copy
import json
import struct
import unittest
from pathlib import Path

from dsloader import (alagorn, areaart, areacheck, areaeditstory, areaitems, areas, areastory, art, dataitems, islesrules, onlookers,
                      spritegear, spriteparts, spriteshields, widesheet)
from tests.test_areahooks import GAMES, ops, ops_of
from tests.test_talk_lists import Party

LAYOUT = json.loads((Path(__file__).resolve().parents[1] / "areas/sl/draj-arena.json").read_text(encoding="utf-8"))
WAR_WON = {"fact": 138}
OLD = 409  # (the old Announcer beaten at the oasis: he runs)
BEARER, OTHER, PAPAN, *CROWD = LAYOUT["actors"]
MET, HEARD, ON, OUT, GONE, BEATEN = "Met Papan", "Heard of braxat", "Games on", "Braxat out", "Braxat gone", "Braxat beaten"
CROWDED, WALKED, SAND = "Crowd in", "Walked off", "On the sand"
# Every state she can be met in: (flags, whether the two are gone from the map).
STATES = [((), True), ((MET,), True), ((MET, HEARD), True), ((MET, HEARD, WALKED), True), ((MET, HEARD, ON, CROWDED), True),
          ((MET, HEARD, ON, OUT, CROWDED), False), ((MET, HEARD, ON, OUT, GONE), True), ((MET, HEARD, ON, OUT, BEATEN, CROWDED), True),
          ((MET, HEARD, ON, OUT, BEATEN, "Winners met", CROWDED), True), ((MET, HEARD, ON, OUT, BEATEN, "Winners met"), True)]


class Visit(Party):
    def holds(self, test):
        if isinstance(test, dict) and "fact" in test:
            return f"fact {test['fact']}" in self.flags
        return super().holds(test)


def screens(actor, flags=(), gone=()):
    """Every (visit, line, replies) of one talk with ACTOR."""
    talk = areastory.numbered(actor["talk"])
    todo, seen = [(frozenset(flags), None)], set()
    while todo:
        at = todo.pop()
        if at in seen:
            continue
        seen.add(at)
        known, line = at
        visit = Visit(known, (), gone)
        if line is None:
            line = visit.greeting(talk)
            visit.run(talk[line].get("actions"))
            todo.append((frozenset(visit.flags), line))
            continue
        replies = visit.replies(talk, line)
        yield visit, talk[line], replies
        for reply in replies or []:
            after = Visit(known, (), gone)
            to = after.answer(talk, line, reply)
            if to is not None:
                todo.append((frozenset(after.flags), to))


def words(node):
    """Everything a player reads in NODE: (its kind, the words)."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ("text", "say", "message", "ask") and isinstance(value, str):
                yield key, value
            else:
                yield from words(value)
    elif isinstance(node, list):
        for value in node:
            yield from words(value)


def done(visit, actions, hidden):
    """ACTIONS as the game runs them for VISIT, each group sent home added to HIDDEN."""
    for action in actions:
        if "when" in action:
            node = action["when"]
            tests = [node.get(key, []) for key in ("if", "unless")]
            wanted, barred = (value if isinstance(value, list) else [value] for value in tests)
            true = all(map(visit.holds, wanted)) and not any(map(visit.holds, barred))
            done(visit, node.get("actions" if true else "else", []), hidden)
        elif "hide" in action:
            hidden.append(action["hide"])
        else:
            visit.run([action])


class Talk(unittest.TestCase):
    def visits(self):
        for flags, gone in STATES:
            for old in ((), (f"fact {OLD}",)):
                yield {*flags, *old}, ("Braxat",) if gone else ()

    def test_every_menu_shows_its_way_out(self):
        """Five answers show, and a sixth is under MORE: she never has six."""
        said = set()
        for flags, gone in self.visits():
            for visit, line, replies in screens(PAPAN, flags, gone):
                said.add(line["text"])
                if "answers" in line:
                    with self.subTest(line=line["text"], flags=sorted(visit.flags)):
                        self.assertLessEqual(len(replies), 5, replies)
                        self.assertEqual(len(replies), len(set(replies)), replies)
                        self.assertTrue(replies[-1].endswith("Goodbye."), replies)
        self.assertEqual([line["text"] for line in PAPAN["talk"] if line["text"] not in said], [])

    def test_the_fight_is_offered_once_heard_of_and_only_once(self):
        fight, yes = "We'll fight your braxat.", "Yes. Open the gate!"
        for flags, gone in self.visits():
            seen = list(screens(PAPAN, flags, gone))
            offered = {reply for _, _, replies in seen for reply in replies or ()}
            with self.subTest(flags=sorted(flags)):
                self.assertEqual({fight, yes} <= offered, ON not in flags)
                for visit, _, replies in seen:
                    if fight in (replies or ()):
                        self.assertIn(HEARD, visit.flags)

    def test_she_says_what_became_of_the_old_one(self):
        """Killed, run away or never met: she can only say that he went after the runaways, and the party the rest."""
        ran = "We met him there. He ran away."
        for flags, gone in self.visits():
            offered = {reply for _, _, replies in screens(PAPAN, flags, gone) for reply in replies or ()}
            asked = "Where's the old Announcer?" in offered
            self.assertEqual(ran in offered, asked and f"fact {OLD}" in flags, sorted(flags))
            self.assertEqual(asked, not (OUT in flags and not gone), sorted(flags))  # (not with two braxat on the sand)

    def test_the_braxats_ends(self):
        """Each road out of their talk ends in the fight or at the west door, and every menu offers the fight."""
        ends = {}
        for visit, line, replies in screens(BEARER, (MET, HEARD, ON, OUT)):
            if replies:
                self.assertLessEqual(len(replies), 5)
                self.assertTrue(any("Fight!" in reply for reply in replies), replies)
                self.assertTrue(all(answer.get("next") for answer in line["answers"]))
            else:
                ends[line["text"].split()[0]] = [next(iter(action)) for action in line["actions"]]
        self.assertEqual(ends, {"Good.": ["set", "fight"], "We": ["set", "message", "leave", "voice", "when", "message", "message", "xp"]})
        (visit, line, replies), = screens(BEARER, (MET, HEARD, ON, OUT, "Braxat angry"))
        self.assertEqual((replies or [], line["actions"]), ([], [{"fight": "Braxat"}]))

    def test_the_words_fit(self):
        for actor in (PAPAN, BEARER):
            for line in actor["talk"]:
                for answer in line.get("answers", []):
                    self.assertLessEqual(len(answer["text"]), 48, answer["text"])
                    self.assertEqual(answer["text"].startswith("  "), "next" in answer, answer["text"])
        for kind, text in words([LAYOUT["actors"], LAYOUT["triggers"], LAYOUT["hooks"]]):
            self.assertLessEqual(len(text), 170, text)
            self.assertTrue(text.isascii(), text)

    def test_the_bartender_has_a_rumor_of_it(self):
        market = json.loads((Path(__file__).resolve().parents[1] / "areas/sl/draj-market.json").read_text(encoding="utf-8"))
        talk = next(a["talk"] for a in market["actors"] if any(line.get("id") == "arena" for line in a.get("talk", [])))
        named = {line["id"]: line for line in talk if "id" in line}
        for flags, line in (((), "arena"), ((GONE,), "arena-gone"), ((BEATEN,), "arena-won")):
            shown = [answer["next"] for answer in named["news"]["answers"] if answer["text"] == "  Tell me about the arena."
                     and Visit(flags).shows(answer)]
            self.assertEqual(shown, [line])


class Story(unittest.TestCase):
    def test_nothing_waits_there_before_the_war(self):
        for hook in LAYOUT["hooks"]:
            self.assertEqual((hook["if"], hook["instead"]), (WAR_WON, True))
        self.assertEqual((LAYOUT["encounter"]["if"], LAYOUT["encounter"]["group"]), (WAR_WON, "Papan"))
        # (what the sand does waits for her talk, and she for the war)
        sand, gate = LAYOUT["triggers"]
        first = sand["actions"][0]["when"]
        self.assertEqual((first["if"], first["unless"]), (ON, OUT))
        for branch in first["else"] + gate["actions"]:
            self.assertIn(OUT, branch["when"]["if"])

    def test_nobody_jeers_at_a_hurt_party_after_the_war(self):
        """GPL 3 at 1098: the crowd's sound, then the old Announcer's face. Papan calls down in his place, and once."""
        hook, = [hook for hook in LAYOUT["hooks"] if (hook["script"], hook["before"]) == (3, 1098)]
        once, = [action["when"] for action in hook["actions"]]
        self.assertEqual(once["unless"], "Papan worried")
        self.assertEqual(once["actions"][0], {"set": "Papan worried"})
        self.assertEqual(once["actions"][1], {"sound": 36})
        self.assertEqual(once["actions"][2]["voice"]["face"], "papan")

    def test_the_crowd_comes_once_and_goes_home(self):
        """In with her call. Out as the braxat leave, and on the next way in: by a party that left them waiting, whom she
        answers for it, or once the two are dead. They stay through a fight that was only left."""
        yes, = [line for line in PAPAN["talk"] if line.get("id") == "yes"]
        self.assertIn({"when": {"unless": CROWDED, "actions": [{"set": CROWDED}, {"show": "Crowd"}, {"show": SAND}]}}, yes["actions"])
        self.assertIn({"clear": WALKED}, yes["actions"])
        go, = [line for line in BEARER["talk"] if line.get("id") == "go"]
        self.assertIn({"when": {"if": CROWDED, "actions": [{"clear": CROWDED}, {"hide": "Crowd"}]}}, go["actions"])
        arrival, = [hook for hook in LAYOUT["hooks"] if hook["script"] == 2]
        for flags, gone, left in (((ON, CROWDED), True, {WALKED}), ((ON, OUT, CROWDED), False, {ON, OUT, CROWDED}),
                                  ((ON, OUT, BEATEN, CROWDED), True, {ON, OUT, BEATEN}), ((ON, OUT, BEATEN), True, {ON, OUT, BEATEN})):
            visit, hidden = Visit({*flags, MET, "Arena quiet"}, (), ("Braxat",) if gone else ()), []
            done(visit, arrival["actions"], hidden)
            with self.subTest(flags=flags):
                self.assertEqual(set(visit.flags) - {MET, "Arena quiet"}, left)
                home = ["Crowd"] if BEATEN in flags else ["Crowd", SAND]
                self.assertEqual(hidden, home if CROWDED in flags and CROWDED not in left else [])

    def test_nobody_is_on_the_sand_with_the_braxat(self):
        """The people on the sand run as the door goes up, before the two are set down: none in reach, in the way or in a spell."""
        out = LAYOUT["triggers"][0]["actions"][0]["when"]["actions"]
        told, run, put = (next(i for i, action in enumerate(out) if key in action) for key in ("message", "hide", "spawn"))
        self.assertEqual((out[run], run, put), ({"hide": SAND}, told + 1, told + 2))
        self.assertIn("run for the stands", out[told]["message"])
        self.assertEqual({actor["group"] for actor in CROWD if "onlooker" in actor}, {SAND})

    def test_everybody_is_in_the_crowd(self):
        """Nobody else stands about there, and the way from the box to the gate is clear."""
        self.assertTrue(CROWD)
        for actor in CROWD:
            self.assertTrue(areastory.pictured(actor), actor)
            self.assertEqual(actor["group"], SAND if "onlooker" in actor else "Crowd")
        people = [actor["at"][:2] for actor in CROWD if "onlooker" in actor]
        self.assertGreaterEqual(min(sum(x < 496 for x, _ in people), sum(x > 496 for x, _ in people)), 5)
        for x, y in people:
            self.assertFalse(26 <= x // 16 <= 35, (x, y))

    def test_clear_of_the_games_own_boxes(self):
        """The game runs the first box that holds a square (PLAYTESTING.md): the west door's and the corridor's stay free.
        The braxat stand between the gate and the sand, so the ground there asks after them too."""
        sand, gate = LAYOUT["triggers"]
        self.assertEqual(gate["actions"], sand["actions"][0]["when"]["else"])
        (left, top, width, height), (gate_left, _, gate_width, north) = gate["rect"], sand["rect"]
        self.assertEqual((left, width, top + height), (gate_left, gate_width, sand["rect"][1]))
        height += north
        for x, y in ((59, 15), (53, 21), (6, 18), (11, 23), (6, 31), (7, 30), (5, 32), *((x, 11) for x in range(28, 33)), (30, 12)):
            self.assertFalse(left <= x < left + width and top <= y < top + height, (x, y))

    def test_the_fight_starts_again_on_a_return(self):
        box = LAYOUT["triggers"][0]["actions"][0]["when"]["else"][0]["when"]
        self.assertEqual((box["if"], box["unless"], box["actions"]), (OUT, [GONE, {"gone": "Braxat"}], [{"fight": "Braxat"}]))

    def test_the_braxat(self):
        """The book's numbers (Dark Sun Campaign Setting p. 88): AC 0 and THAC0 11, with the +4 of a STR of 22, whose +10
        is the blow's. The DEX is ours (the page has none), as the Court Guards' is. Its two blows and 150 hit points follow the game's own set piece, the Animated Statue."""
        rules = islesrules.BRAXAT
        self.assertEqual((rules.level, rules.ac, rules.thac0 - 4, rules.xp, rules.abilities[:2]), (10, 0, 11, 5000, (22, 16)))
        self.assertEqual(rules.strikes, ((2, 2, 4, 0),))
        # (the shield is the one's gain over the page's armor class)
        self.assertEqual((BEARER["sheet"], rules.hp), (OTHER["sheet"], 150))
        self.assertEqual(rules.abilities[4] - 4, 15)  # (the page's score for its powers: Psychic Crush is WIS less 4)
        club, shield = {"item": "spiked-club"}, {"item": "braxat-shield"}
        self.assertEqual([thing in actor["loot"] for actor in (BEARER, OTHER) for thing in (club, shield)], [True, True, True, False])
        self.assertFalse({1347, 1348, 1349, 1350, 1351, 1352, 1107, 31031} & {n for n in OTHER["loot"] if isinstance(n, int)})

    def test_the_shields_story(self):
        self.assertLess(len(widesheet.BLURBS["braxat shield"]), 128)
        self.assertIn(("Braxat Shield", "braxat shield"), widesheet.NAMED)
        self.assertEqual(alagorn.AREA_ITEMS["Braxat Shield"], "42/braxat-shield")

    def test_the_shield_on_an_arm_is_shell(self):
        """Its item is bone (its rules), which the figures draw ivory: the drawing alone takes the shell's colours."""
        item, typ = bytearray(17), bytearray(20)
        struct.pack_into("<h", item, 0, -4600)
        typ[8] = LAYOUT["items"]["braxat-shield"]["material"]
        spec = dict(name="Braxat Shield", worn=None, base=91, slot=10)
        for shell, material in ((False, 1), (True, spritegear.SHELL)):
            ((_, _, drawn),), layers = areaitems.dressed([(1, bytes(item), bytes(typ))], {"4600": {**spec, "shell": shell}}, 9)
            self.assertEqual((drawn[8], layers), (material, {}))
        self.assertIn(LAYOUT["items"]["braxat-shield"]["icon"], areaitems.SHELLS)
        for facing in (spriteparts.FRONT, spriteparts.SIDE, spriteparts.BACK):  # (browns alone: no glints of a magic shield)
            rows = [[None] * 24 for _ in range(24)]
            spriteshields.shield(spritegear.SHELL, rows, [r[:] for r in rows], (12, 12), facing,
                                 spritegear.MATERIAL_COLOURS[spritegear.SHELL], False, glint=True, shine=spritegear.GLOWS[3])
            drawn = {c for row in rows for c in row} - {None}
            self.assertTrue(drawn and drawn <= {64, 128, 129, 168, 169, 171, 203, 205, 207}, (facing, drawn))


class Onlookers(unittest.TestCase):
    def test_a_raised_arm_leaves_the_feet_where_they_are(self):
        stand = {(x, y): 1 for x in range(-3, 4) for y in range(-20, 6)}
        pose = {(x + 9, y + 8): 2 for x in range(-3, 4) for y in range(-24, 6)}
        self.assertEqual(onlookers.planted(pose, stand).keys(), {(x, y) for x in range(-3, 4) for y in range(-24, 6)})

    def test_the_shade_falls_southeast_and_not_on_a_fence(self):
        pixels = {(0, y): 1 for y in range(-7, 1)}
        self.assertEqual(onlookers.shade(pixels, (100, 100), lambda x, y: 9 if x < 106 else None),
                         {(0, 0): 9, (2, 1): 9, (4, 2): 9})

    def test_a_script_is_read_to_the_step_that_ends_it(self):
        step = struct.Struct("<BBBbbbbB")
        script = struct.pack("<36H", *[0] * 35, 1) + step.pack(4, 5, 2, 0, 0, 6, 7, 0) + step.pack(8, 0, 32, 0, 0, 9, 10, 0) + \
            step.pack(1, 0, 2, 0, 0, 3, 4, 0)
        self.assertEqual(onlookers.steps(script, 0), [(4, 2, 6, 7)])
        self.assertEqual(onlookers.steps(script, 35), [(8, 32, 9, 10), (1, 2, 3, 4)])


class Editor(unittest.TestCase):
    def test_somebody_elses_talk_and_a_thing_set_up_anew_in_the_text_form(self):
        node = {"actions": [{"anew": 2059}, {"talk": "Papan"}]}
        text = "\n".join(areaeditstory.instructions(node))
        self.assertEqual((text, areaeditstory.parse(text, False)), ("anew 2059\ntalk Papan", node))
        self.assertEqual(areaeditstory.parse("talk", False), {"actions": [{"talk": True}]})

    def test_show_and_hide_in_the_text_form(self):
        node = {"actions": [{"show": "Crowd"}, {"hide": "Crowd"}]}
        text = "\n".join(areaeditstory.instructions(node))
        self.assertEqual((text, areaeditstory.parse(text, False)), ("show Crowd\nhide Crowd", node))

    def test_a_picture_that_talks_is_a_talker(self):
        self.assertEqual(areaeditstory.role(PAPAN), "talk")
        self.assertEqual(areaeditstory.parse(areaeditstory.conversation(PAPAN["talk"]), True), PAPAN["talk"])


def arena(layout=LAYOUT):
    """(the stock game, its scripts with the arena's in them), as the Loader builds them."""
    stock = areas.Stock(GAMES["sl"], "sl")
    layout = copy.deepcopy(layout)
    imports = areaart.Imports(stock)
    region, art = stock.build(layout, borrowed=imports)
    scripts = dict(stock.scripts)
    areas.apply_art(scripts, layout, art)
    arena.made = areastory.compile_story(imports, region, scripts)
    arena.region, arena.imports = region, imports
    return stock, scripts


@unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
class Game(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock, cls.scripts = arena()
        cls.region, cls.imports, cls.made = arena.region, arena.imports, arena.made

    def test_check_area_finds_nothing(self):
        self.assertEqual(areacheck.check(self.stock, copy.deepcopy(LAYOUT), self.region), [])

    def test_the_stock_map_is_as_it_was(self):
        """The people are put there on the way in, so the arena before the war has the game's own things and no more."""
        self.assertEqual(self.region["GMAP", 42], self.stock.region(42)["GMAP", 42])
        self.assertEqual(self.region["ETAB", 42], self.stock.region(42)["ETAB", 42])

    def test_the_map_script_only_gains(self):
        """MAS 42's own commands are all there in their order, ours after them."""
        code, stock = ops_of(self.scripts, ("MAS ", 42)), ops_of(self.stock.scripts, ("MAS ", 42))
        kept = [(op.code, op.args) for op in stock if op.code not in (0x3E, 0x3F, 0x31, 0x12)]
        found = iter((op.code, op.args) for op in code)
        self.assertTrue(all(any(op == other for other in found) for op in kept))

    def test_papan_talks_from_a_picture(self):
        talked = [abs(op.args[-1][1]) for op in ops_of(self.scripts, ("MAS ", 42)) if op.code == 0x6E]
        papan = next(n for n in talked if struct.unpack_from("<3H", self.made.get(("OJFF", n), bytes(6)))[1:] == (11, 103))
        self.assertTrue(self.made["OJFF", papan][0] & 0x10)
        record = dataitems.records(self.made["RDFF", papan])[0][0]
        old, = dataitems.records(self.stock.objects["RDFF", areastory.ANNOUNCER])[0][:1]
        self.assertEqual(record.data[2:], old.data[2:])  # (all but its own number)

    def test_the_shield_and_the_club(self):
        made = {name: self.imports.chunks["RDFF", obj] for name, obj in self.imports.item_ids.items()}
        self.assertEqual(set(made), {"braxat-shield", "spiked-club"})

    def test_only_a_plain_picture_talks_without_a_mood(self):
        for extra in ({"sheet": {}}, {"loot": [1500]}):
            layout = copy.deepcopy(LAYOUT)
            layout["actors"][2].update(extra)
            with self.assertRaises(ValueError):
                arena(layout)

    def moves(self):
        """What the scripts that only set things down and take them away do: (the coming of the crowd and of those on the
        sand, their going)."""
        found = [ops(self.scripts, key[1]) for key in self.scripts if key[0] == "GPL " and key not in self.stock.scripts]
        found = [code for code in found if {op.code for op in code} <= {0x5E, 0x25, 0x22, 0x19, 0x31}]
        coming, going = [], []
        for code in found:
            (coming if any(op.code == 0x25 for op in code) else going).extend(code)
        return coming, going

    def crowd(self):
        """{object: its actor} for everybody in the crowd, by the squares they are set down on."""
        put = {(op.args[2][1], op.args[3][1]): -op.args[0][1] for op in self.moves()[0] if op.code == 0x25}
        self.assertEqual(set(put), {(actor["at"][0] // 16, actor["at"][1] // 16) for actor in CROWD})
        return {put[actor["at"][0] // 16, actor["at"][1] // 16]: actor for actor in CROWD}

    def test_the_crowd_is_shown_and_hidden_whole(self):
        crowd, (show, hide) = self.crowd(), self.moves()
        self.assertEqual(len(crowd), len(CROWD))
        for code in (show, hide):
            self.assertEqual({-op.args[0][1] for op in code if op.code == 0x5E}, set(crowd))
        grid, shut = self.region["GMAP", 42], 0
        for i, op in enumerate(show):  # (a seat on a shut square is opened for as long as it takes, and shut again)
            if op.code == 0x25 and grid[areas.square(op.args[2][1], op.args[3][1])] & 0x40:
                shut += 1
                self.assertEqual([[a[1] for a in show[j].args[:2]] for j in (i - 1, i + 1)], [[11, 42], [10, 42]])
        self.assertEqual(sum(op.code == 0x22 for op in show), 2 * shut)

    def test_the_games_own_people_look_on(self):
        """An onlooker is the player's own picture of one of the townsfolk with a shade under it: no creature, and
        nothing of it in the mod's files."""
        for obj, actor in self.crowd().items():
            if "onlooker" not in actor:
                continue
            original, left, top = actor["at"][2], *struct.unpack_from("<hh", self.made["OJFF", obj], 2)
            picture, script = struct.unpack_from("<HH", self.made["OJFF", obj], 12)
            with self.subTest(actor=actor):
                self.assertNotEqual(dataitems.records(self.made["RDFF", obj])[0][0].kind, 2)
                frames = self.imports.chunks["BMP ", picture]
                self.assertEqual(struct.unpack_from("<H", frames, 4)[0], 2 if actor["onlooker"].get("cheers") else 1)
                steps = onlookers.steps(self.imports.chunks["SCMD", script], 0)
                self.assertEqual({(x, y) for _, _, x, y in steps}, {(left, top)})
                objects, own, _ = onlookers.empty_handed(self.stock.objects, original)
                self.assertLess(own, 7000)  # (the game's own figure, not one the Loader armed: npcgear.py)
                own = objects["BMP ", own]
                facing = actor["onlooker"]["facing"]
                stood = art.decode_frame(own, 0 if facing == "south" else 2)[2]
                width, height, rows = art.decode_frame(frames, 0)
                across = left + actor["at"][0] % 16 - 8 - (10 if facing == "south" else 6 if facing == "east" else len(stood[0]) - 6)
                down = top + actor["at"][1] % 16 - 8 - 20
                for y, row in enumerate(stood):
                    for x, colour in enumerate(row[::-1] if facing == "west" else row):
                        if colour is not None:
                            self.assertEqual(rows[down + y][across + x], colour)
                self.assertGreater(height, down + len(stood))  # (its shade, below its feet)

    def test_an_onlooker_is_one_of_the_people(self):
        for change in ({"onlooker": {"facing": "up"}}, {"onlooker": {"facing": "east", "waves": True}}, {"mood": "peaceful"}):
            layout = copy.deepcopy(LAYOUT)
            next(actor for actor in layout["actors"] if "onlooker" in actor).update(change)
            with self.assertRaises(ValueError):
                arena(layout)
        layout = copy.deepcopy(LAYOUT)
        next(actor for actor in layout["actors"] if actor.get("group") == "Crowd")["onlooker"] = {"facing": "east"}
        with self.assertRaisesRegex(ValueError, "onlooker"):
            arena(layout)

    def test_a_talk_needs_a_talker_placed_before(self):
        layout = copy.deepcopy(LAYOUT)
        layout["hooks"][1]["actions"] = [{"talk": "Nobody"}]
        with self.assertRaisesRegex(ValueError, "Nobody"):
            arena(layout)

    def test_the_gate_stands_open_again(self):
        """Off the map and back on its own square: whichever way the save has it, that shows it as the map does, open."""
        code = next(code for key in self.scripts if key[0] == "GPL " and key not in self.stock.scripts
                    for code in [ops(self.scripts, key[1])] if any(op.args[:1] == [("n", -2059)] for op in code))
        away = next(i for i, op in enumerate(code) if op.code == 0x5E and op.args[0] == ("n", -2059))
        self.assertEqual((code[away + 1].code, [a[1] for a in code[away + 1].args[:4]]), (0x25, [-2059, 1, 31, 21]))
        walk = [[a[1] for a in op.args] for op in code[away + 2:] if op.code == 0x22][:6]
        self.assertEqual(walk, [[11, 42, 30, 21], [13, 42, 30, 21], [11, 42, 31, 21], [13, 42, 31, 21], [10, 42, 32, 21], [12, 42, 32, 21]])


if __name__ == "__main__":
    unittest.main()
