"""Private campaign fixtures stay outside the active layouts."""
import hashlib
import json
import os
import struct
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

MOD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOD))
from dsloader import areaart, areacheck, arealimits, arealook, areas, areastory, areaweather, game, gff, gpl, icons, kalzith, stealth
from tests.test_isles_staging import checked  # noqa: E402

STAGED = MOD / "areas" / "sl"  # Act 1 ships and plays (Daaki, 2026-12-20); Acts 2 to 4 (2026-12-22)
ACT_ONE = ("elven-pass.json", "far-sands.json", "cliff.json", "collapsed-tunnel.json")
SL = os.environ.get("DSUN_SL")


class TextTests(unittest.TestCase):
    def test_smooth_silt_above_the_blackwash(self):
        village = json.loads((STAGED / "tribe-village.json").read_bytes())
        tiles = {(x, y): t for x, y, t, *_ in village["tiles"]}
        for y in range(61, 65):
            for x in range(7, 14):
                self.assertEqual(tiles[x, y], tiles[x, y + 4])
        scout, fall = [t for t in village["triggers"] if t.get("unless") == "Lane found"]
        self.assertEqual(scout["rect"], [8, 55, 1, 5])
        self.assertEqual(fall["rect"], [9, 59, 5, 1])
        self.assertEqual(fall["actions"][0], {"set": "Lane found"})
        # The hole shows once somebody finds it, however they do, and for a save that had found it before.
        show = {"show": "Sinkhole"}
        self.assertEqual(fall["actions"][1], show)
        spotted = scout["actions"][0]["when"]
        for finder in (spotted, spotted["else"][0]["when"]):
            self.assertEqual(finder["actions"][:2], [{"set": "Lane found"}, show])
        found = [t["rect"] for t in village["triggers"] if t.get("if") == "Lane found"]
        self.assertEqual(found, [[7, 55, 1, 5], [14, 55, 1, 5]])  # (clear of the two above: the game runs one of those that overlap)
        hole, = [a for a in village["actors"] if a.get("group") == "Sinkhole"]
        self.assertEqual(hole["at"], [168, 984, {"art": "grey-isles/blackwash"}])

    def test_brew_at_any_hour(self):
        grove = json.loads((STAGED / "druids-isle.json").read_bytes())
        talk, = [a["talk"] for a in grove["actors"] if "talk" in a and any(
            line["text"].startswith("I can. Rest by the fire") for line in a["talk"])]
        waits = [(line, reply) for line in talk[53:55] for reply in line["answers"]
                 if reply["text"].strip() == "We'll wait."]
        self.assertEqual(len(waits), 4)
        for line, reply in waits:
            self.assertNotIn("night", line["text"].lower())
            self.assertEqual(reply["actions"], [
                {"take": {"item": "bloom"}},
                {"message": "A pot hisses over the fire as you settle down to sleep. The whole grove smells of wet leaves."},
                {"rest": True}, {"set": "Cure brewed"}, {"give": {"item": "cure"}}])

    def test_floaters_come_back_and_toma_gives_one_cord(self):
        cliff = json.loads((STAGED / "cliff.json").read_bytes())
        # Both exits rearm the night flock, so a later night's crossing meets it again.
        exits = [t for t in cliff["triggers"] if any("move" in a for a in t["actions"])]
        self.assertEqual(len(exits), 2)
        for trigger in exits:
            self.assertIn({"clear": "Flock"}, trigger["actions"])
        # Toma never offers the cord again once the party took it (it may be with Hadra by then).
        toma, = [a for a in cliff["actors"] if isinstance(a["at"][2], dict) and a["at"][2].get("stats", {}).get("name") == "Toma"]
        offers = [(line, answer) for line in toma["talk"] for answer in line.get("answers", [])
                  if any("give" in action for action in answer.get("actions", []))]
        self.assertGreater(len(offers), 3)  # While he is bitten, and from a cured Toma (#1459).
        for line, answer in offers:
            guards = [part.get("unless", []) for part in (line, answer)]
            unless = [guard for part in guards for guard in (part if isinstance(part, list) else [part])]
            if {"set": "Found Toma"} not in answer["actions"]:
                self.assertIn("Cord given", unless)
                continue
            # The first promise: only the lines that ask for it have it, and nobody comes to them once he is found.
            ways = [a for n in toma["talk"] for a in n.get("answers", []) if a.get("next") and toma["talk"][a["next"] - 1] is line]
            self.assertTrue(ways)
            asks = [toma["talk"].index(n) + 1 for n in toma["talk"] if any({"set": "Found Toma"} in a.get("actions", ()) for a in n.get("answers", []))]
            for way in ways:
                from_ask = any(way in toma["talk"][i - 1]["answers"] for i in asks)
                self.assertTrue(from_ask or "Found Toma" in way.get("unless", []), way)

    def test_no_route_gets_a_second_tally_cord(self):
        """Walk every talk with Toma and Hadra, with the pack full or not: the party gets one cord (#1230)."""
        layouts = [json.loads((STAGED / name).read_bytes()) for name in ("cliff.json", "far-sands.json")]
        # Hadra of the Far Sands holds the cord's ending; on the Cliff she only asks for a cure.
        toma, hadra = [actor["talk"] for layout, name in zip(layouts, ("Toma", "Hadra")) for actor in layout["actors"]
                       if actor.get("talk") and actor["at"][-1].get("stats", {}).get("name") == name]

        def holds(node, state):
            for negate, test in areastory.conditions(node):
                if isinstance(test, str):
                    value = test in state["flags"]
                elif set(test) == {"class"}:  # A healer's look at the bite: no cord either way.
                    value = test["class"] == "Cleric"
                else:
                    self.assertEqual(set(test), {"has"})
                    if test["has"] == {"item": "cure"}:  # Act 3's cure: no cord either way.
                        value = False
                    else:
                        self.assertEqual(test["has"], {"item": "toma-tally"})
                        value = state["cords"] > 0
                if value == negate:
                    return False
            return True

        def act(node, state):
            for action in node.get("actions", []):
                (key, value), = action.items()
                if key == "set":
                    state["flags"] = state["flags"] | {value}
                elif key == "give" and value == {"item": "toma-tally"} and not state["full"]:
                    state["cords"] += 1
                    state["received"] += 1
                elif key == "take" and value == {"item": "toma-tally"}:
                    state["cords"] = 0

        def talks(lines, state):
            """Every end state of one talk: the game's greeting, then each choice of reply."""
            start = next(i for i in areastory.greetings(lines) if holds(lines[i - 1], state))
            pending, ends, said = [(start, state)], [], set()
            while pending:
                i, state = pending.pop()
                if (i, key(state)) in said:  # (her questions lead back to one another)
                    continue
                said.add((i, key(state)))
                line = lines[i - 1]
                if not holds(line, state):  # A line's own test also guards a reply's next line.
                    ends.append(state)
                    continue
                state = {**state}
                act(line, state)
                answers = [a for a in line.get("answers", []) if holds(a, state)]
                if not any(not list(areastory.conditions(a)) for a in line.get("answers", [])):
                    answers.append({})  # The compiler's own Goodbye.
                if not answers:
                    ends.append(state)
                for answer in answers:
                    after = {**state}
                    act(answer, after)
                    (pending if "next" in answer else ends).append((answer["next"], after) if "next" in answer else after)
            return ends

        def key(state):
            return (frozenset(state["flags"]), state["cords"], state["full"], state["received"])

        start = {"flags": frozenset(), "cords": 0, "full": False, "received": 0}
        seen, pending, delivered = {key(start)}, [start], False
        while pending:
            state = pending.pop()
            self.assertLessEqual(state["received"], 1, state)
            delivered |= "Told Hadra" in state["flags"]
            for after in talks(toma, state) + talks(hadra, state) + [{**state, "full": not state["full"]}]:
                if key(after) not in seen:
                    seen.add(key(after))
                    pending.append(after)
        self.assertTrue(delivered)
        # A full pack at the first offer leaves the cord to take later: talk with a full pack, make room, talk again.
        refused = [end for end in talks(toma, {**start, "full": True})
                   if "Found Toma" in end["flags"] and end["received"] == 0]
        self.assertTrue(refused)
        for state in refused:
            self.assertNotIn("Cord given", state["flags"])
            again = talks(toma, {**state, "full": False})
            self.assertTrue(any(end["received"] == 1 and "Cord given" in end["flags"] for end in again))

    def test_hadra_leaves_for_the_cliff_once_she_has_the_cord(self):
        sands = json.loads((STAGED / "far-sands.json").read_bytes())
        hadra, = [a for a in sands["actors"] if isinstance(a["at"][2], dict) and a["at"][2].get("stats", {}).get("name") == "Hadra"]
        talk = hadra["talk"]
        handover = [line for line in talk if {"set": "Told Hadra"} in line.get("actions", [])]
        self.assertEqual([{"money": 300} in line["actions"] for line in handover], [True, False])  # (her money taken, or not)
        for line in handover:
            self.assertEqual(line["actions"][-1], {"leave": True})
            self.assertIn({"take": {"item": "toma-tally"}}, line["actions"])
            self.assertIn({"xp": 1500}, line["actions"])
        self.assertIn({"leave": True}, talk[0]["actions"])  # Her greeting once told, if she is still there.
        cord = next(line for line in talk if line["text"].startswith("His tally cord!"))
        for line in talk:  # Each offer of the cord leads to it, and it to where he is and how (issue 1459).
            for answer in line.get("answers", []):
                if "sent you this" in answer["text"]:
                    self.assertIs(talk[answer["next"] - 1], cord)
        self.assertEqual([(a["text"].strip(), a.get("if"), a.get("unless")) for a in cord["answers"]],
                         [("At the cliff. He says to stay away.", None, ["Toma cured", "Toma dead"]),
                          ("At the cliff, and he's hurt.", None, ["Toma cured", "Toma dead"]),
                          ("At the cliff, and he's well.", "Toma cured", "Toma dead"),
                          ("At the cliff. Go and see for yourself.", None, "Toma dead"),
                          ("He's dead. We're sorry.", "Toma dead", None),
                          ("He's dead. What's the cord worth to you?", "Toma dead", None), ("Goodbye.", None, None)])
        cliff = json.loads((STAGED / "cliff.json").read_bytes())
        sister, = cliff["encounter"]
        self.assertEqual((sister["group"], sister["if"], sister["chance"]), ("Sister", "Told Hadra", 100))
        self.assertEqual(sister["unless"], ["Toma dead", "Hadra dead"])  # (not the cord gone from the packs: issue 1488)
        here = [a for a in cliff["actors"] if a.get("group") == "Sister"]
        self.assertEqual([a["mood"] for a in here], ["talk"])

    def test_the_text_fits_the_original_boxes(self):
        import re

        def box(text, limit=170):
            self.assertTrue(text.isascii() and text.isprintable(), text)
            self.assertLessEqual(len(text), limit, text)
            self.assertNotIn('"', text)
            self.assertNotIn("!!", text)
            # (The owner's wording, kept whole: in two sentences, "He ran" could be the father, 2026-12-30.)
            most = 20 if text.startswith("No! But father says a trader once saw my feet") else 15
            for sentence in re.split(r"[.!?]", text):
                self.assertLessEqual(len(sentence.split()), most, text)

        def last_word(actor, reply):
            """The line REPLY leads to, by its id or its number, ends the talk."""
            line, = (line for i, line in enumerate(actor["talk"], 1) if reply["next"] in (line.get("id"), i))
            return "answers" not in line

        for path in STAGED.glob("*.json"):
            layout = json.loads(path.read_bytes())
            for hook in layout.get("questions", []):
                box(hook["question"], 45)  # Two spaces added by areaanswers.
                box(hook["answer"])
            nodes = list(layout.get("triggers", []))
            for actor in layout.get("actors", []):
                nodes.extend(actor[key] for key in ("use", "switch") if key in actor)
                for line in actor.get("talk", []):
                    if "text" in line:  # (a line can be its actions alone)
                        box(line["text"])
                    nodes.append(line)
                    replies = line.get("answers", [])
                    if any("next" not in reply and "actions" not in reply for reply in replies):
                        # (Replies that all lead on are a moment with no way out: Dirssa's unmasking.)
                        # The way out, flush left: "Goodbye.", or "Not yet. Goodbye." and the like.
                        self.assertTrue("next" not in replies[-1] and not replies[-1]["text"].startswith(" "),
                                        replies[-1])
                    for reply in replies:
                        box(reply["text"], 45)
                        nodes.append(reply)
                        # A reply that leads on is indented; the way out is not, though a last word may answer it.
                        if "next" in reply and not (reply["text"].endswith("Goodbye.") and last_word(actor, reply)):
                            self.assertTrue(reply["text"].startswith("  "), (path.name, reply["text"]))
            for node in nodes:
                if "pick" in node:
                    box(node["pick"])
                for action in node.get("actions", []):
                    if "message" in action:
                        box(action["message"])
                    if "voice" in action:
                        box(action["voice"]["text"])


class ClockTests(unittest.TestCase):
    def test_marker_and_hour_boundaries(self):
        memory = bytearray(512)
        guest = SimpleNamespace(read=lambda at, size: memory[at:at+size],
                                write=lambda at, data: memory.__setitem__(slice(at, at+len(data)), data))
        gd = SimpleNamespace(guest=guest, region=lambda: 22)
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp, "sl-areas.json")
            for old in (None, [1, 19]):
                if old:
                    marker.write_text(json.dumps(old))
                areaweather.attach(gd, tmp)
                self.assertFalse(hasattr(gd, "night_words"))
            marker.write_text(json.dumps({1: ["open", 148], 22: ["roofed", 149], 20: None}))
            areaweather.attach(gd, tmp)
        self.assertEqual(gd.area_sky, {1: True, 22: False})
        self.assertFalse(stealth.daylight(gd, 0))
        with patch.object(game, "numbers_pointer", return_value=4):
            for hour, expected in ((17, 0), (18, 1), (23, 1), (5, 1), (6, 0)):
                areaweather.mark(gd, hour*3600 - game.CLOCK_START)
                self.assertEqual(memory[298:306], bytes([0, 0, expected, 0, expected, 0, 0, 0]))

    def test_the_sequel_keeps_the_same_flags(self):
        """Its dice log's guest drops every write but to the numbers named (ravlog.RavDiceLog._festival_mark)."""
        from dsloader import festivals, ravlog
        from tests.test_nighttint import MIDNIGHT, game as fake
        layout = {"game": "wotr", "area": 64, "sky": "open", "night flag": "Night", "starlight flag": "Stars",
                  "flags": {"Night": 152, "Stars": 153}, "external": ["Night", "Stars"]}
        row = areaweather.settings(layout)
        self.assertEqual(row, ["open", 152, [], 153])
        with self.assertRaisesRegex(ValueError, "added area"):
            areaweather.settings({**layout, "area": 50})
        log = ravlog.RavDiceLog(fake(MIDNIGHT).guest)
        self.addCleanup(ravlog.restore_layout)
        gd = log.game = ravlog.RavGameData(log.guest, 0x5000)
        base = gd.ds * 16
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "wotr-areas.json").write_text(json.dumps({64: row, 53: ["roofed", None], 50: None}))
            areaweather.attach(gd, tmp)
        self.assertEqual(gd.area_sky, {64: True, 53: False})
        for area, sky in ((64, True), (53, False)):
            log.guest.guest.write(base + ravlog.ADDRESSES["REGION"], struct.pack("<H", area))
            self.assertEqual((stealth.daylight(gd, 0), gd.outdoors(0)), (sky, sky))
        numbers = 0x3000
        with patch.object(game, "numbers_pointer", return_value=numbers):
            for hour, night, stars in ((12, 0, 0), (18, 1, 0), (0, 1, 1), (3, 1, 0), (6, 0, 0)):
                log._festival_mark(hour*3600 + 2*game.DAY - game.CLOCK_START)
                self.assertEqual([log.guest.read(numbers + 2*word, 2)[0] for word in (152, 153)], [night, stars], hour)
            # (the day's festival still marked beside them, and nothing left writable)
            log._festival_mark(next(day*game.DAY for day in range(400) if festivals.value(day*game.DAY, True)))
            self.assertTrue(any(log.guest.read(numbers + 2*festivals.NUMBER[True], 2)))
        self.assertNotIn((numbers + 304, 2), log.guest.writable)

    def test_clock_requires_a_reserved_external_word(self):
        layout = {"game": "sl", "area": 1, "sky": "open", "night flag": "Night", "flags": {"Night": 148}}
        with self.assertRaises(ValueError):
            areaweather.settings(layout)
        layout["external"] = ["Night"]
        self.assertEqual(areaweather.settings(layout), ["open", 148])
        layout["flags"]["Night"] = {"number": 148, "bit": 0}
        with self.assertRaises(ValueError):
            areaweather.settings(layout)


def repr_vars(op):
    """Every ("var", ...) inside OP's arguments, however deep."""
    found = []

    def walk(x):
        if isinstance(x, tuple) and x and x[0] == "var":
            found.append(x)
        elif isinstance(x, (list, tuple)):
            for y in x:
                walk(y)
        elif hasattr(x, "args"):
            walk(x.args)
    walk(op.args)
    return found


def written(flag, on):
    """What command 16h is given to set a layout's packed FLAG, or to clear it."""
    return gpl.decode(gpl.encode_op((0x16, areastory.flag_write(flag, on))), b"")[0].args


@unittest.skipUnless(SL and STAGED.is_dir(), "requires the private test tree and Shattered Lands")
class CampaignTests(unittest.TestCase):
    def test_tunnel_water_jars_clear_the_rocks(self):
        layout = json.loads((STAGED / "collapsed-tunnel.json").read_bytes())
        water, = [a["at"] for a in layout["actors"] if "water" in a]
        self.assertEqual(water, [1560, 984, {"art": "grey-isles/jars"}])
        place = arealook.layout_map(areas.Stock(SL, "sl"), layout)
        self.assertIn((97, 61), areacheck.flood(place.grid, [(95, 59)], set()))
        jars, = [t for t in place.things if t[:2] == tuple(water[:2])]
        _, _, l, top, frame, _, _ = jars
        for thing in place.things:
            if thing is not jars:
                _, _, x, y, other, _, obj = thing
                self.assertTrue(x >= l + frame.w or y >= top + frame.h or
                                x + other.w <= l or y + other.h <= top, obj)

    def test_sign_stays_read_and_night_messages_reset_only_after_leaving_the_strip(self):
        stock = areas.Stock(SL, "sl")
        for name, spots in (("collapsed-tunnel", {(14, 87): "Night", (109, 32): None}),
                            ("far-sands", {(13, 42): "Night"})):
            layout = json.loads((STAGED / (name + ".json")).read_bytes())
            grid = stock.build(layout)[0]["GMAP", layout["area"]]
            triggers = layout["triggers"]
            for spot, condition in spots.items():
                with self.subTest(layout=name, spot=spot):
                    message, = [t for t in triggers if spot in areacheck.squares(t["rect"])]
                    self.assertEqual(message.get("if"), condition)
                    flag = message["unless"]
                    self.assertEqual(message["actions"][0], {"set": flag})
                    self.assertIn("message", message["actions"][1])
                    strip = areacheck.squares(message["rect"])
                    reset = set()
                    for t in triggers:
                        if t["actions"] == [{"clear": flag}]:
                            self.assertFalse(list(areastory.conditions(t)))
                            reset.update(areacheck.squares(t["rect"]))
                    if spot == (109, 32):
                        self.assertEqual(flag, "At the sign")
                        self.assertEqual(layout["flags"][flag], {"number": 177, "bit": 2})
                        self.assertIn("Leave these stones alone", message["actions"][1]["message"])
                        self.assertFalse(reset)
                        self.assertNotIn('"clear": "At the sign"', json.dumps(layout))
                        continue
                    # Include diagonal steps around the ends. Rock closes
                    # the ends of the lamp row.
                    exits = {(x + dx, y + dy) for x, y in strip
                             if areacheck.walkable(grid, x, y)
                             for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                             if areacheck.walkable(grid, x + dx, y + dy)} - strip
                    self.assertTrue(strip.isdisjoint(reset))
                    self.assertFalse(exits - reset)

    def test_route_and_budgets(self):
        stock = areas.Stock(SL, "sl")
        layouts = [json.loads((STAGED / name).read_bytes()) for name in ACT_ONE]
        grids = {l["area"]: stock.build(l)[0]["GMAP", l["area"]] for l in layouts}
        starts = {20: (95, 40), 19: (3, 40), 1: (3, 56), 22: (14, 94)}
        self.assertEqual(set(grids), set(starts))
        # Start on the mainland. Testing the doorway alone misses the ridge
        # between the party and the small strip of sand east of it.
        original = stock.region(20)["GMAP", 20]
        self.assertFalse(areacheck.walkable(original, 110, 40))
        for x in range(95, 127):
            self.assertTrue(areacheck.walkable(grids[20], x, 40))
        door = next(l["door"] for l in layouts if l["area"] == 19)
        self.assertEqual(door["from"], 20)
        # Stock GPL 80 +3CCh brings a party from Sand Oasis to (37,94).
        # They can reach the pass without entering the northern slaver camp.
        south = areacheck.flood(grids[20], [(37, 94)], {(x, 39) for x in range(128)})
        self.assertIn((126, 40), south)
        self.assertEqual(tuple(door["enter"]), starts[19])
        self.assertEqual(door["outside"][1:], door["inside"][1:])
        landmarks = {
            20: areacheck.squares(door["outside"]) | {tuple(door["leave"])},
            19: areacheck.squares(door["inside"]) | {(43, 20), (37, 65), (126, 56)},
            1: {(1, 56), (43, 23), (30, 63), (103, 21)},
            22: {(14, 96), (91, 64), (109, 32)},
        }
        moves = set()
        for layout in layouts:
            n = layout["area"]
            with self.subTest(area=n):
                region, _ = stock.build(layout)
                self.assertFalse(checked(stock, layout, region))
                for use in arealimits.preview(stock, layout):
                    self.assertLessEqual(use.used, use.limit, use)
                path = areacheck.flood(grids[n], [starts[n]], set())
                self.assertFalse(landmarks[n] - path)
                if n in (19, 1):
                    # The two shores have no separate playable islands.
                    ground = {(x, y) for y in range(areas.ROWS) for x in range(areas.COLS)
                              if areacheck.walkable(grids[n], x, y)}
                    self.assertFalse(ground - path, "Isolated open ground along the shore")
                    for arrival in layout["arrivals"]:
                        self.assertIn(tuple(arrival), path)
                for trigger in layout.get("triggers", []):
                    self.assertTrue(path & areacheck.squares(trigger["rect"]))
                    for action in trigger["actions"]:
                        if "move" in action:
                            dst, x, y = action["move"]
                            if dst not in grids:  # The crawl on to the later acts' isle.
                                continue
                            # The entire crossing must be usable, even when
                            # the bank curves close to the edge of the map.
                            if {n, dst} == {19, 1}:
                                self.assertFalse(areacheck.squares(trigger["rect"]) - path)
                            moves.add((n, dst))
                            self.assertTrue(areacheck.walkable(grids[dst], x, y))
                            other = next(l for l in layouts if l["area"] == dst)
                            self.assertIn([x, y], other["arrivals"])

        self.assertEqual(moves, {(19, 1), (1, 19), (1, 22), (22, 1)})

    def test_regional_sand_remap_is_opt_in(self):
        stock = areas.Stock(SL, "sl")
        layout = dict(version=1, game="sl", source=20, area=19, tiles=[[0, 0, 2, 12]])
        original = stock.region(2)["TILE", 12]
        mapping = areaart.colours(stock.scripts["PAL ", 2], stock.scripts["PAL ", 20],
                                  True, same_game=True)
        remapped = areaart.picture(original, mapping)
        self.assertNotEqual(remapped, original)
        for expected in (original, remapped):
            region, _ = stock.build(layout)
            self.assertEqual(region["TILE", region["RMAP", 19][0]], expected)
            layout["remap tiles"] = True

    def test_five_lamps_are_separate_reachable_objects(self):
        stock = areas.Stock(SL, "sl")
        layout = json.loads((STAGED / "collapsed-tunnel.json").read_bytes())
        lamps = [(row[0] // 16, row[1] // 16) for _, row in layout["objects"]
                 if row and row[4] == {"art": "grey-isles/lit-orb"}]
        self.assertCountEqual(lamps, [(52, 16), (57, 20), (59, 52), (89, 68), (95, 59)])
        grid = stock.build(layout)[0]["GMAP", 22]
        self.assertTrue(set(lamps) <= areacheck.flood(grid, layout["arrivals"], set()))

    def test_foliage_stays_off_cliff_faces(self):
        from dsloader import regionmap
        stock = areas.Stock(SL, "sl")
        files = regionmap.Files(chunks=[stock.objects])
        # The mesa scrub grows right and down from its anchor. Check every
        # square under the sprite, including the last row of hanging leaves.
        scrub = {9361, 9362}
        plants = {9366, 9367, 9379, 9382, 9383, 9004, 9007, 9008, 9010, 9013,
                  9014, 9021, 9039, 9049, 9052}
        plateau = {1, 2, 3, 12, 89}
        sand = {10, 11, 21, 22, 70, 71, 77, 78, 85, 86, 87, 88}
        for name in ("elven-pass", "far-sands", "cliff"):
            layout = json.loads((STAGED / (name + ".json")).read_bytes())
            src = layout["source"]
            ground = stock.region(src)["RMAP", src]
            paints = {(x, y): (area, t) for x, y, area, t in stock.tiles(layout)}
            level = {(20, t) for t in plateau}
            flat = level | {(20, t) for t in sand} | {(2, t) for t in (12, 13, 22, 23)}
            for _, row in layout["objects"]:
                if not row or not isinstance(row[-1], int):
                    continue
                x, y, lift, _, obj = row
                obj = abs(obj)
                if obj not in scrub | plants:
                    continue
                dx, dy, frame = regionmap.object_frame(files, obj)
                left, top = x - dx, y - dy - lift
                for j in range(top // 16, (top + frame.h - 1) // 16 + 1):
                    for i in range(left // 16, (left + frame.w - 1) // 16 + 1):
                        base = layout.get("fill", ground[areas.square(i, j)])
                        paint = paints.get((i, j), (src, base))
                        self.assertIn(paint, level if obj in scrub else flat, (name, obj, i, j))

    def test_outdoor_cliffs_taper_into_the_ground(self):
        stock = areas.Stock(SL, "sl")
        # Area 2's faces need one more row at their feet. Area 4 has the
        # dry-land ends for these slopes, including the two rounded corners.
        faces = {(2, t) for t in (82, 83, 96, 97, 137, 138)}
        plateau = {(2, t) for t in (12, 13, 22, 23)}
        for name in ("far-sands", "cliff"):
            layout = json.loads((STAGED / (name + ".json")).read_bytes())
            tiles = {(x, y): (area, t) for x, y, area, t in stock.tiles(layout)}
            for (x, y), tile in tiles.items():
                if tile in faces:
                    self.assertNotIn(tiles.get((x, y+1)), plateau, (name, x, y))
            if name == "far-sands":
                # Two columns were cut short where the pink ridge meets the wash.
                for x in (106, 107):
                    self.assertEqual([tiles[x, y] for y in range(25, 28)],
                                     [(20, t + x - 106) for t in (53, 63, 72)])

    def test_mainland_and_islets_have_a_rock_rim(self):
        shore = json.loads((STAGED / "cliff.json").read_bytes())
        built, _ = areas.Stock(SL, "sl").build(shore)
        grid, ground = built["GMAP", 1], built["RMAP", 1]
        # The northern route around the floaters still reaches the arch.
        north = areacheck.flood(grid, [(3, 56)], areacheck.squares([64, 38, 10, 26]))
        self.assertIn((103, 21), north)
        # Check the mainland and all six islets. The rear lip is a WALL
        # drawn over deep silt. The front face is part of the ground.
        shelf = {12, 13, 22, 23, 51, 52, 67, 68}
        for x, y in ((11, 10), (74, 4), (77, 80), (108, 73), (56, 93), (124, 90), (28, 80)):
            self.assertIn(ground[areas.square(x, y)], shelf)
        # The southern bay and the inlets at the east and north stay open.
        for x, y in ((55, 65), (107, 58), (68, 26)):
            self.assertIn(ground[areas.square(x, y)], (1, 2, 3, 4))
        for j in range(areas.ROWS):
            for i in range(areas.COLS):
                if ground[areas.square(i, j)] not in shelf:
                    continue
                for x, y in ((i-1, j), (i+1, j), (i, j-1), (i, j+1)):
                    if 0 <= x < areas.COLS and 0 <= y < areas.ROWS:
                        k = areas.square(x, y)
                        self.assertTrue(grid[k] & 31 or ground[k] not in (1, 2, 3, 4), (x, y))

    def test_tunnel_paving_has_a_broken_edge_against_rock(self):
        from dsloader import islesart
        tunnel = json.loads((STAGED / "collapsed-tunnel.json").read_bytes())
        # Solid cave rock must give way to rubble or worn paving before
        # meeting the intact floor. Check all chambers, including the pillars.
        tiles = list(areas.Stock(SL, "sl").tiles(tunnel))
        rock = {(x, y) for x, y, source, tile in tiles if source == 30 and 1 <= tile <= 25}
        paving = {(x, y) for x, y, source, tile in tiles
                  if source == islesart.DONORS["tunnel"] and (1 <= tile <= 16 or 119 <= tile <= 124)}
        self.assertTrue(rock and paving)
        for x, y in paving:
            self.assertFalse(rock.intersection({(x-1, y), (x+1, y), (x, y-1), (x, y+1)}), (x, y))

    def test_tunnel_rock_and_shore_surface(self):
        from dsloader import regionmap
        stock = areas.Stock(SL, "sl")
        tunnel = json.loads((STAGED / "collapsed-tunnel.json").read_bytes())
        # The void tile is only for the exterior. Every such square
        # must connect to the outside of the map through other voids.
        void = {(x, y) for x, y, *tile in tunnel["tiles"] if tile == [28, 1]}
        edge = [(x, y) for x, y in void if x in (0, 127) or y in (0, 97)]
        while edge:
            x, y = edge.pop()
            if (x, y) in void:
                void.remove((x, y))
                edge.extend(((x+1, y), (x-1, y), (x, y+1), (x, y-1)))
        self.assertFalse(void)
        shore = json.loads((STAGED / "cliff.json").read_bytes())
        built, _ = stock.build(shore)
        tile = built["TILE", built["RMAP", 1][areas.square(64, 46)]]
        self.assertEqual(tile, stock.region(2)["TILE", 12])
        self.assertGreater(len(set(regionmap.first_frame(tile).pix.tobytes())), 1)

    def test_one_elemental_then_repeat_hunts(self):
        from dsloader import areasheet, dataitems
        stock = areas.Stock(SL, "sl")
        layout = json.loads((STAGED / "collapsed-tunnel.json").read_bytes())
        imports = areaart.Imports(stock)
        region, art = stock.build(layout, borrowed=imports)
        crossing, = [t for t in layout["triggers"] if '{"fight": "Stone"}' in json.dumps(t)]
        first, again = [a["when"] for a in crossing["actions"]]
        guard = first["unless"]
        self.assertEqual(first["actions"], [{"set": guard}, {"sound": 67}])
        # The fight is called again while it stands there: a cloud can hide it at the first step (issue 1564).
        self.assertEqual(again, {"unless": {"gone": "Stone"}, "actions": [{"set": guard}, {"fight": "Stone"}]})
        watcher, = [a for a in layout["actors"] if "talk" in a]
        # (Act 3's line for the Watcher's brother goes first, behind the same guard.)
        self.assertIn(guard, watcher["talk"][0]["if"])
        told = [n for n in watcher["talk"][1:7] if guard in n.get("if", ())]
        self.assertTrue(told and all({"gone": "Stone"} in n["if"] for n in told))  # (he thanks only for a dead one)
        self.assertNotIn("answers", watcher["talk"][6])
        # Stopping at the fight strip must cut off both the Watcher and the fall.
        # (From the Cliff's way in: the crawl's return from the isle, (108,27), is past the fall.)
        path = areacheck.flood(region["GMAP", 22], layout["arrivals"][:1], areacheck.squares(crossing["rect"]))
        self.assertTrue(path.isdisjoint({(91, 64), (109, 32)}))
        chunks = dict(stock.scripts)
        areas.apply_art(chunks, layout, art)
        areas.doorway(chunks, layout)
        made = areastory.compile_story(imports, region, chunks)
        master = gpl.decode(chunks["MAS ", 22], b"")
        # 65h fired even on a resisted hit in DOSBox: the elemental has none, and the Watcher's is for a thief alone.
        self.assertIn("caught", watcher)
        self.assertEqual(sum(o.code == 0x65 for o in master), 1)
        hook, = [o for o in master if o.code == 0x6a and [a[1] for a in o.args[:4]] == crossing["rect"]]
        off, script = (a[1] for a in hook.args[4:6])
        ops = gpl.decode(chunks["GPL ", script][off:], b"")
        self.assertLess(next(i for i, o in enumerate(ops) if o.code == 0x16),
                        next(i for i, o in enumerate(ops) if o.code == 0x35))
        stone, = [-o.args[0][1] for o in ops if o.code == 0x08]
        self.assertNotIn(("RDFF", stone), stock.objects)
        sheet = areasheet.read(dataitems.records(made["RDFF", stone])[0], False)
        self.assertEqual([sheet[k] for k in ("level 1", "hp", "ac", "thac0", "award", "move",
                                             "halves 1", "dice 1", "sides 1", "monster kind")],
                         [14, 63, 1, 7, 10000, 9, 2, 4, 12, 7])
        self.assertEqual(watcher["at"][2]["art"], "grey-isles/watcher")
        self.assertTrue(any(a["at"] == [1096, 952, 165] for a in layout["actors"]))
        # The only spawn on a return is the east fork pair.
        call, = [o for o in master if o.code == 0x14]
        roll = gpl.decode(chunks["GPL ", call.args[1][1]], b"")
        visit = layout["flags"]["Hunt roll"]
        self.unset_only(visit, roll[1])
        self.assertEqual(roll[3].args, written(visit, True))
        ready = layout["flags"]["Hunt ready"]
        word, mask = ready["number"], 1 << ready["bit"]
        self.assertEqual(roll[4].args[0][1], ["(", ("var", 135, word), "&", ("n", mask), ")",
                                             "!=", ("n", 0)])
        chance = roll[6].args[0][1]
        self.assertEqual((chance[1][1].code, chance[1][1].args), (0x52, [("n", 99)]))
        self.assertEqual(chance[-2:], ["<", ("n", 35)])
        self.assertEqual([o for o in roll if o.code == 0x16], [roll[3]])
        self.assertEqual(roll[-1].code, 0x19)
        hunters = [-o.args[0][1] for o in roll if o.code == 0x25]
        self.assertEqual(len(hunters), 2)
        self.assertEqual(set(hunters), {abs(r[-1]) for r in imports.ambush_rows})
        self.assertEqual(set(hunters), {-o.args[2][1] for o in master if o.code == 0x1b})
        self.assertEqual(len(set([stone] + hunters)), 3)
        placed = {abs(row[-1]) for row in areas.OBJECT.iter_unpack(region["ETAB", 22])}
        self.assertIn(stone, placed)
        self.assertTrue(placed.isdisjoint(hunters))
        exit_hook, = [o for o in master if o.code == 0x6a and o.args[1] == ("n", 96)]
        off, script = (a[1] for a in exit_hook.args[4:6])
        travel = gpl.decode(chunks["GPL ", script][off:], b"")
        # Leaving before victory, or leaving a hunter alive, cannot
        # rearm the visit. The move itself is outside this condition.
        present = travel[0].args[0][1]
        checks = [p[1] for p in present if isinstance(p, tuple) and p[0] == "op"]
        self.assertEqual([op.code for op in checks], [0x80]*3)
        self.assertEqual([-op.args[1][1] for op in checks], [stone] + hunters)
        self.assertEqual(present.count("and"), 2)
        self.assertEqual(present.count(("n", 999)), 3)
        self.assertEqual(travel[2].args, [("expr", [("var", 135, word), "|", ("n", mask)]),
                                          ("var", 7, word)])
        self.assertEqual(travel[3].args, written(visit, False))
        self.assertEqual(travel[4].code, 0x67)
        self.assertEqual(travel[5].code, 0x5e)

        from dsloader import isles
        picture, = {struct.unpack_from("<H", made["OJFF", n], 12)[0] for n in hunters}
        self.assertEqual(imports.chunks["BMP ", picture], isles.picture("wall-walker", "base", False))
        self.assertEqual(imports.chunks["BMP ", picture+1], isles.picture("wall-walker", "combat", False))
        self.assertEqual(imports.chunks["SCMD", picture], isles.motion("wall-walker", False))
        for number in hunters:
            self.assertNotIn(("RDFF", number), stock.objects)
            sheet = areasheet.read(dataitems.records(made["RDFF", number])[0], False)
            self.assertEqual([sheet[k] for k in ("name", "level 1", "hp", "ac", "thac0", "award",
                                                 "move", "psp", "monster kind", "alignment", "footprint")],
                             ["Wall-Walker", 6, 27, 3, 14, 1500, 9, 80, 28, 3, 0])
            self.assertEqual([[sheet[f"{k} {i}"] for k in ("halves", "dice", "sides", "bonus")]
                              for i in (1, 2, 3)], [[2, 2, 6, 0], [2, 2, 6, 0], [2, 2, 4, 0]])
            self.assertEqual([sheet["save " + k] for k in ("death", "wand", "petrify", "breath", "spell")],
                             [11, 13, 12, 13, 14])

    def test_thief_skill_xp_goes_to_the_thief(self):
        """The locker (pick) and the keeper's box (trap) pay their XP to the acting character, never the party."""
        from dsloader import kalzith
        for name, amount in (("cliff.json", 250), ("collapsed-tunnel.json", 250)):
            stock = areas.Stock(SL, "sl")
            layout = json.loads((STAGED / name).read_bytes())
            imports = areaart.Imports(stock)
            region, art = stock.build(layout, borrowed=imports)
            chunks = dict(stock.scripts)
            areas.apply_art(chunks, layout, art)
            areas.doorway(chunks, layout)
            areastory.compile_story(imports, region, chunks)
            xp = [op.args for (kind, n), data in chunks.items() if kind == "GPL " and (kind, n) not in stock.scripts
                  for op in gpl.decode(data, b"") if op.code == 0x21 and op.args[1] == ("n", amount)]
            self.assertIn([kalzith.ACTOR, ("n", amount)], xp, name)
            # Every party award of that size is a deed's own "xp" action (Toma's tale on the Cliff).
            deeds = json.dumps(layout).count(f'{{"xp": {amount}}}')
            self.assertEqual(xp.count([("n", gpl.PARTY), ("n", amount)]), deeds, name)
            if name == "cliff.json":  # The locker's key: 100 to each member.
                party = [args for (kind, n), data in chunks.items() if kind == "GPL " and (kind, n) not in stock.scripts
                         for op in gpl.decode(data, b"") if op.code == 0x21 for args in [op.args]]
                self.assertEqual(party.count([("n", gpl.PARTY), ("n", 100)]), 1)  # The key alone.
        layout = json.loads((STAGED / "collapsed-tunnel.json").read_bytes())
        box = next(a for a in layout["actors"] if a.get("use", {}).get("trap"))
        box["use"]["actions"].append({"give": 1184})
        self.assertTrue(arealimits.preview(areas.Stock(SL, "sl"), layout))  # paid only once the find is kept

    def test_floaters_and_hadra_are_created_never_placed(self):
        stock = areas.Stock(SL, "sl")
        layout = json.loads((STAGED / "cliff.json").read_bytes())
        imports = areaart.Imports(stock)
        region, art = stock.build(layout, borrowed=imports)
        chunks = dict(stock.scripts)
        areas.apply_art(chunks, layout, art)
        areas.doorway(chunks, layout)
        areastory.compile_story(imports, region, chunks)
        created = {abs(row[-1]) for row in imports.ambush_rows}
        self.assertEqual(len(created), 9)  # Four floaters, four razorwings, and Hadra once she has the cord.
        for row in areas.OBJECT.iter_unpack(region["ETAB", 1]):
            self.assertNotIn(abs(row[-1]), created)
        ops = [op for (kind, n), data in chunks.items() if kind == "GPL " and (kind, n) not in stock.scripts
               for op in gpl.decode(data, b"")]
        self.assertEqual([op.code for op in ops].count(0x35), 2)  # (as they come, and again while a cloud hid them)
        self.assertEqual({abs(op.args[0][1]) for op in ops if op.code == 0x25}, created)
        coming, = [a["when"] for t in layout["triggers"] for a in t["actions"] if {"ambush": "Drifters"} in a.get("when", {}).get("actions", [])]
        coming["actions"].reverse()
        with self.assertRaisesRegex(ValueError, "Guard the ambush"):
            arealimits.preview(stock, layout)

    def unset_only(self, flag, op):
        """OP asks that the packed FLAG isn't set, and reads no other flag of its word."""
        test = op.args[0][1]
        at = test.index(("var", 135, flag["number"]))
        self.assertEqual(test[at-1:at+6], ["(", ("var", 135, flag["number"]), "&", ("n", 1 << flag["bit"]), ")", "==", ("n", 0)])
        self.assertEqual(test.count(("var", 135, flag["number"])), 1)

    def test_far_sands_roll_returns_to_the_master_and_both_exits_reset_the_visit(self):
        stock = areas.Stock(SL, "sl")
        layout = json.loads((STAGED / "far-sands.json").read_bytes())
        imports = areaart.Imports(stock)
        region, art = stock.build(layout, borrowed=imports)
        chunks = dict(stock.scripts)
        areas.apply_art(chunks, layout, art)
        areas.doorway(chunks, layout)
        made = areastory.compile_story(imports, region, chunks)
        master = gpl.decode(chunks["MAS ", 19], b"")
        call, reaper_call, mastyrial_call, raid_call, howler_call = [op for op in master if op.code == 0x14]
        body = gpl.decode(chunks["GPL ", call.args[1][1]], b"")
        # 31h here would end MAS before it registered the east crossing.
        self.assertEqual(body[-1].code, 0x19)
        visit = layout["flags"]["On watch"]
        # The kanks come back on later visits (Daaki, 2026-12-21): no permanent flag guards them.
        self.unset_only(visit, body[1])
        self.assertEqual(body[3].args, written(visit, True))
        roll = body[4].args[0][1]
        self.assertEqual((roll[1][1].code, roll[1][1].args), (0x52, [("n", 99)]))
        self.assertEqual(roll[-2:], ["<", ("n", 35)])
        created = [abs(op.args[0][1]) for op in body if op.code == 0x25]
        from dsloader import areasheet, dataitems
        for n in created:
            sheet = areasheet.read(dataitems.records(made["RDFF", n])[0], False)
            self.assertEqual([sheet[k] for k in ("name", "level 1", "hp", "thac0", "sides 1", "award")],
                             ["Soldier Kank", 6, 51, 15, 8, 650])
        self.assertEqual(len(set(created)), 5)
        ambush = {abs(r[-1]) for r in imports.ambush_rows}
        self.assertLessEqual(set(created), ambush)
        self.assertFalse(ambush & {abs(r[-1]) for r in areas.OBJECT.iter_unpack(region["ETAB", 19])})
        sighted = {-o.args[2][1] for o in master if o.code == 0x1b}
        travel = chunks["GPL ", 80][len(stock.scripts["GPL ", 80]):]
        self.assertTrue(travel.startswith(areas._command(0x14, 1, 99)))
        for x in (1, 126):
            hook, = [o for o in master if o.code == 0x6a and o.args[0] == ("n", x)]
            off, script = (a[1] for a in hook.args[4:6])
            ops = gpl.decode(chunks["GPL ", script][off:], b"")
            self.assertEqual([op.args for op in ops[:5]], [written(flags[name], False)
                                                           for name in ("On watch", "Reaper roll", "Mastyrial roll", "Raid roll", "Howler roll")])
            self.assertEqual(ops[5].code, 0x5e)
        # The silt runners' raid rolls on every daytime visit: no permanent flag, the night
        # word tested before the roll, and its twelve runners created only behind both gates.
        raid = gpl.decode(chunks["GPL ", raid_call.args[1][1]], b"")
        self.assertEqual(raid[-1].code, 0x19)
        rolled = layout["flags"]["Raid roll"]
        self.unset_only(rolled, raid[1])
        sets = [op for op in raid if op.code == 0x16 and op.args[1][1] == 7]  # (kind 2 is the place chosen)
        self.assertEqual([op.args for op in sets], [written(rolled, True)])
        text = repr(raid)
        self.assertIn(("var", 135, layout["flags"]["Night"]), [a for op in raid for a in repr_vars(op)])
        self.assertIn("('n', 50)", text)
        runners = [abs(op.args[0][1]) for op in raid if op.code == 0x25]
        self.assertEqual(len(set(runners)), 12)
        names = {areasheet.read(dataitems.records(made["RDFF", n])[0], False)["name"] for n in runners}
        self.assertEqual(names, {"Silt Runner", "Runner Guard", "Runner Leader"})
        # Dune reapers by day, two or three, in place of the raid; sand howlers by night (Daaki, 2026-12-25).
        wild = {}
        for name, called in (("reapers", reaper_call), ("howlers", howler_call)):
            wild[name] = {abs(op.args[0][1]) for op in gpl.decode(chunks["GPL ", called.args[1][1]], b"") if op.code == 0x25}
        self.assertEqual({name: len(found) for name, found in wild.items()}, {"reapers": 3, "howlers": 8})
        self.assertEqual({name: {areasheet.read(dataitems.records(made["RDFF", n])[0], False)["name"] for n in found}
                          for name, found in wild.items()},
                         {"reapers": {"Dune Reaper"}, "howlers": {"Sand Howler"}})
        mastyrial = {abs(op.args[0][1]) for op in gpl.decode(chunks["GPL ", mastyrial_call.args[1][1]], b"") if op.code == 0x25}
        self.assertEqual([areasheet.read(dataitems.records(made["RDFF", n])[0], False)["name"] for n in mastyrial], ["Mastyrial"])
        rolls = {e["visit"]: e for e in layout["encounter"]}
        self.assertEqual(rolls["Raid roll"]["if"], [{"gone": "Reapers"}, {"gone": "Mastyrial"}])
        self.assertEqual(rolls["Reaper roll"]["more"], {"Third reaper": 25})
        self.assertEqual(rolls["Howler roll"]["if"], "Night")
        # They hunt as the game's own packs do (GPL 98): sight from 18 squares, and then its script 74.
        packs = [op for op in master if op.code == 0x1b and op.args[:2] == [("n", 22), ("n", 74)]]
        self.assertEqual({-op.args[2][1] for op in packs}, set(runners).union(mastyrial, *wild.values()))
        self.assertEqual({op.args[3] for op in packs}, {("n", 18)})
        self.assertEqual(set(created).union(runners, mastyrial, *wild.values()), ambush)
        self.assertEqual(ambush, sighted)

    def test_rewards_follow_the_complete_route_and_new_items_switch(self):
        from dsloader import dataitems, launch, worldgear, prices
        stock = areas.Stock(SL, "sl")
        sling = dataitems.placed(worldgear.weapon(*worldgear.STAFF_SLING_1))
        lamp = dataitems.placed(worldgear.LANTERN_ITEM)
        circlet = dataitems.placed(worldgear.ARROWBANE_ITEM)
        amulet = dataitems.placed(worldgear.MR_AMULET_ITEM)
        sword = dataitems.placed(worldgear.weapon(*worldgear.TWOHAND_SWORD_2))
        lotulis = dataitems.placed(worldgear.weapon(*worldgear.LOTULIS_1))
        with tempfile.TemporaryDirectory() as tmp, patch.object(launch, "DOS_DIR", tmp), \
                patch.object(areas, "LAYOUTS", STAGED.parent), patch.object(areas, "LEFT_OUT", []):
            dos = Path(tmp)
            for p in (MOD / "dos").iterdir():
                if p.suffix.upper() in (".EXE", ".COM") and p.name.upper() != launch.PATCHED_EXE:
                    (dos / p.name).write_bytes(p.read_bytes())

            def build(enabled):
                problem = launch.prepare_patched_game(SL, dict(launch.SWITCH_DEFAULTS, new_items=enabled))
                self.assertFalse(problem or launch.left_out_line(), problem or launch.left_out_line())
                return gff.read_gff((dos / icons.OBJECTS_FILE).read_bytes())

            for enabled in (True, False, True):
                obj = build(enabled)
                gifts = dataitems.items_of(obj["RDFF", 283])
                self.assertNotIn(sling, gifts)
                self.assertEqual(lamp in gifts, enabled)
                self.assertEqual(("RDFF", 2498) in obj, enabled)
                if enabled:
                    self.assertEqual(dataitems.placed(areastory.item(obj, 2498)), sling)
                saved = json.loads((dos / "sl-area-items.json").read_bytes())
                key, = (int(i) for i, spec in saved["active"].items() if spec["name"] == "Skimmer Key")
                self.assertEqual(int.from_bytes(areastory.item(obj, key)[6:8], "little"), prices.NOT_FOR_SALE)
                kel = dataitems.items_of(obj["RDFF", 107])
                self.assertNotIn(circlet, kel)
                self.assertEqual(("RDFF", 2514) in obj, enabled)
                if enabled:
                    self.assertEqual(dataitems.placed(areastory.item(obj, 2514)), circlet)
                    # The merchants' isle sells Kel's Veiled Robe once the later acts ship (areastory.GIFTS).
                    self.assertNotIn(dataitems.placed(worldgear.VEILED_ROBE), kel)
                    # Act 1 takes the amulet, the Upper Castle body's sword and a Hot Springs Guard's lotulis.
                    self.assertNotIn(amulet, kel)
                    self.assertNotIn(sword, dataitems.items_of(obj["RDFF", worldgear.UPPER_CASTLE_BODY]))
                    self.assertNotIn(lotulis, dataitems.items_of(obj["RDFF", 2624]))
                    carriers = [n for (k, n), data in obj.items() if k == "RDFF" and 20000 <= n < 30000
                                and dataitems.records(data)[0][0].kind == 2 and amulet in dataitems.items_of(data)]
                    self.assertEqual(len(carriers), 1)
                    loose = {dataitems.placed(areastory.item(obj, n)): n for (k, n) in obj
                             if k == "RDFF" and (k, n) not in stock.objects
                             and dataitems.records(obj[k, n])[0][0].kind == dataitems.ITEM}
                    self.assertIn(sword, loose)
                    self.assertIn(lotulis, loose)
                scripts, fields = gpl.load_scripts((dos / "GPLDATA.GFF").read_bytes())
                rewards = [-op.args[1][1] for (k, n), data in scripts.items() if k == "GPL " and (k, n) not in stock.scripts
                           for op in gpl.decode(data, fields) if op.code == 0x39 and op.args[1][0] == "n"
                           and -op.args[1][1] in (key, 2514, 2274, 1233, 2752, 2754, 1018, 2498, 1016)]
                # With new items off the sword, the lotulis and Draj's great sword give Arrows +2 too, and the lamp keeper's
                # box what the other lights' places give.
                self.assertCountEqual(rewards, [key, 2514 if enabled else 2274, 1233, 2752 if enabled else 1233,
                                                 2754 if enabled else 1233,
                                                 2498 if enabled else 1016] + ([] if enabled else [2274, 2274, 2274, 1233]))
            with patch.object(areas, "LAYOUTS", dos / "removed"):
                restored = build(True)
                self.assertIn(sling, dataitems.items_of(restored["RDFF", 283]))
                self.assertIn(amulet, dataitems.items_of(restored["RDFF", 107]))
                self.assertIn(sword, dataitems.items_of(restored["RDFF", worldgear.UPPER_CASTLE_BODY]))
                self.assertIn(lotulis, dataitems.items_of(restored["RDFF", 2624]))
                self.assertNotIn(("RDFF", 2498), restored)
                self.assertIn(circlet, dataitems.items_of(restored["RDFF", 107]))
                self.assertNotIn(("RDFF", 2514), restored)

    def test_editor_round_trips_the_searches_and_story(self):
        from dsloader import areaeditstory
        for path in STAGED.glob("*.json"):
            for actor in json.loads(path.read_bytes()).get("actors", []):
                if "talk" in actor:
                    text = areaeditstory.conversation(actor["talk"])
                    self.assertEqual(areaeditstory.parse(text, True), actor["talk"])
                if "use" in actor:
                    node = actor["use"]
                    text = "\n".join(areaeditstory.instructions(node))
                    parsed = areaeditstory.parse(text, False)
                    self.assertEqual(parsed["actions"], node["actions"])
                    self.assertEqual(parsed.get("if"), node.get("if"))

    def test_broken_link_omits_the_route_and_both_talks(self):
        stock = areas.Stock(SL, "sl")
        with tempfile.TemporaryDirectory() as tmp, patch.object(areas, "LAYOUTS", Path(tmp)):
            dos = Path(tmp)
            scripts = dos / kalzith.SCRIPTS_FILE
            scripts.write_bytes(stock.files["GPLDATA.GFF"].read_bytes())
            (dos / icons.OBJECTS_FILE).write_bytes(stock.files["SEGOBJEX.GFF"].read_bytes())
            active = dos / "sl"
            active.mkdir()
            for path in STAGED.glob("*.json"):
                (active / path.name).write_bytes(path.read_bytes())
            (active / "cliff.json").write_text("{}")
            other = dict(version=1, game="sl", source=38, area=17)  # (an area the Isles leave free)
            (active / "other.json").write_text(json.dumps(other))
            with patch.object(areas, "LEFT_OUT", []):
                self.assertIsNone(areas.install(SL, dos, "sl"))
                for path in STAGED.glob("*.json"):
                    self.assertIn(path.name, str(areas.LEFT_OUT))
            self.assertEqual(json.loads((dos / "sl-areas.json").read_bytes()), [17])
            final = gff.read_gff(scripts.read_bytes())
            for key in (("MAS ", 20), ("GPL ", 78), ("GPL ", 211), ("GPL ", 212)):
                self.assertTrue(final[key] == stock.scripts[key], key)

    def test_disposable_install_leaves_stock_unchanged(self):
        def files():
            return {p.name: hashlib.sha256(p.read_bytes()).digest() for p in Path(SL).iterdir() if p.is_file()}

        before = files()
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(STAGED / "trial.py"), SL],
                                    env=dict(os.environ, TMPDIR=tmp, TEMP=tmp, TMP=tmp),
                                    capture_output=True, text=True, timeout=180)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(list(Path(tmp).iterdir()))
        self.assertEqual(files(), before)
        flags = {**json.loads((STAGED / "cliff.json").read_bytes())["flags"], **layout["flags"]}  # (the mastyrial's is a bit of the Cliff's word)
