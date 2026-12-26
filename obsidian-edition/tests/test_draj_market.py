"""Draj's market: who is out by day and by night, the guards and their alarm, and the builder parts they needed."""
import json
import os
import struct
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areahooks, areastory, dataitems, game, gpl, kalzith  # noqa: E402
from tests.test_areahooks import GAMES, build, ops  # noqa: E402
from tests.test_draj_way_in import MAPS  # noqa: E402
from tests.test_draj_people import listed  # noqa: E402

MARKET = MAPS["draj-market.json"]
GUARD, DAY = 213, {"hour": [6, 18]}
AT_THE_GRATE = ("Ydris's men", "Last patrol")  # (one of them, on the way home, or the crowd)


def named(name):
    return [actor for actor in MARKET["actors"] if actor.get("sheet", {}).get("name") == name]


class Market(unittest.TestCase):
    def test_everyone_with_hours_is_put_there_by_them(self):
        hours = {}
        for place in MARKET["encounter"]:
            tests = place["if"] if isinstance(place["if"], list) else [place["if"]]
            kept = next(test["hour"] for test in tests if "hour" in test)
            hours.update(dict.fromkeys(areastory.group_names(place["group"]), kept))
        self.assertTrue(all(place["every"] for place in MARKET["encounter"]))
        # The captives in the pen never leave but by the party's hand, and two bands and the crowd wait for it at the grate.
        self.assertEqual({actor["group"] for actor in MARKET["actors"] if "group" in actor}, {*hours, "Pen captives", "Crowd", *AT_THE_GRATE})
        self.assertEqual({group for group, (start, _) in hours.items() if start == 18},
                         {"Night watch", "Pen watch", "Drinkers", "Tavern", "Knives", "Keeper", "Citlali, by night",
                          *(f"Silk killer {n}" for n in range(1, 8))})

    def test_the_crowd_at_the_grate_goes_home_once_the_party_climbs_down(self):
        # (Left standing, they were second copies of the market's people, and joined every later fight there: 2026-12-24.)
        def climbs(value):
            if isinstance(value, dict):
                if {"move": [40, 121, 41]} in value.get("actions", []):
                    yield value["actions"]
                for part in value.values():
                    yield from climbs(part)
            elif isinstance(value, list):
                for part in value:
                    yield from climbs(part)
        ways = list(climbs(MARKET["triggers"]))
        self.assertEqual(len(ways), 2)
        for actions in ways:
            self.assertIn('{"leave": "Crowd"}', json.dumps(actions))

    def test_only_the_guards_and_the_hired_knives_can_be_fought_or_looted(self):
        armed = named("Drajian Guard") + named("Hired Knife") + [
            actor for actor in MARKET["actors"] if actor.get("group") in AT_THE_GRATE or str(actor.get("group")).startswith("Silk killer")]
        for actor in MARKET["actors"]:
            self.assertEqual(areastory.fought(MARKET, actor) or actor.get("mood") == "hostile", actor in armed)
            self.assertFalse("loot" in actor and "mood" in actor and actor not in armed)  # (a chest has loot and no mood)
        self.assertTrue(all("loot" in guard for guard in named("Drajian Guard")))

    def test_a_band_no_one_could_see_at_the_grate_still_fights(self):
        """The game starts no fight while clouds hide every foe, and an ambush comes once: the next step on the grate
        calls the fight again, and asks to climb down only once the band is gone (played, 2026-12-24)."""
        grate = next(t for t in MARKET["triggers"] if '"ambush": "Last patrol"' in json.dumps(t))
        again, = grate["actions"][0]["when"]["else"]
        for band in ("Ydris's men", "Last patrol"):
            self.assertEqual(again["when"]["unless"], {"gone": band})
            self.assertEqual(again["when"]["actions"], [{"fight": band}])
            again, = again["when"]["else"]
        self.assertIn("ask", again["when"])

    def test_a_guard_killed_or_provoked_raises_the_alarm_and_ends_the_pass(self):
        for guard in (guard for guard in named("Drajian Guard") if guard["group"] not in AT_THE_GRATE):
            done = guard["killed"]["actions"]
            self.assertIn({"set": "Alarm"}, done)
            self.assertIn({"clear": "Guard passed"}, done)
            for line in guard.get("talk", []):
                if areastory.fought_groups(line) and "Alarm" not in listed(line):
                    done = line["actions"][-1]["when"]["else"] if line.get("id") == "bluff" else line["actions"]  # (a mul believed fights nobody)
                    self.assertIn({"set": "Alarm"}, done)

    def test_the_alarm_dies_down_by_the_next_night_or_morning(self):
        text = json.dumps(MAPS["draj-sewers.json"])
        self.assertIn('{"clear": "Alarm"}', text)
        self.assertEqual(MAPS["draj-sewers.json"]["shared"]["Raised by day"], "draj-market.json")


@unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
class Builder(unittest.TestCase):
    def scripts(self, *actors):
        rows = [[*actor["at"][:2], 0, 14, -actor["at"][2]] for actor in actors]
        return build("sl", objects=rows, actors=actors)[1]

    def people(self, *actors):
        """The records of each of ACTORS, as the story puts them in the objects file."""
        with mock.patch.object(areastory, "clone", side_effect=areastory.clone) as clone, \
                mock.patch.object(areastory.Story, "share_sheet", autospec=True,
                                  side_effect=areastory.Story.share_sheet) as share:
            self.scripts(*actors)
        self.assertEqual(clone.call_count, len(actors))
        return [dataitems.records(call.args[1]["RDFF", call.args[4]])[0] for call in share.call_args_list]

    @staticmethod
    def actor(x, number=GUARD, **more):
        return {"at": [x * 16, 160, number], "mood": "peaceful", **more}

    def test_placements_with_the_same_changes_share_a_sheet(self):
        same = {"name": "Drajian Guard", "hp": 30, "max hp": 30, "rolled hp": 30}
        people = self.people(self.actor(10, sheet=same), self.actor(12, sheet=same),
                             self.actor(14, sheet={**same, "hp": 20, "max hp": 20, "rolled hp": 20}))
        owners = [struct.unpack_from("<h", records[1].data, 16)[0] for records in people]
        self.assertEqual(len(owners), 3)
        self.assertEqual(len(set(owners)), 2)

    def test_empty_gear_is_empty_hands(self):
        armed, bare = self.people(self.actor(10, 209, sheet={"name": "Armed"}),
                                  self.actor(12, 209, sheet={"name": "Bare"}, gear={}))
        self.assertGreater(len(armed), 2)
        self.assertEqual(len(bare), 2)
        self.assertFalse(any(struct.unpack_from("<H", bare[0].data, offset)[0] for offset in game.CREATURE_ITEM_LISTS))

    def test_last_words_wait_for_a_click_before_what_they_do(self):
        """A fight's start and an award's level-up wipe the box."""
        for action, does in (({"fight": "self"}, 0x08), ({"xp": 1000}, 0x21), ({"leave": True}, 0x5E)):
            with self.subTest(action):
                talk = [{"text": "Take them!", "actions": [action]}]
                scripts = self.scripts(self.actor(10, mood="talk", talk=talk))
                code = [op.code for op in ops(scripts, max(n for kind, n in scripts if kind == "GPL "))]
                # (the words, the wait and the clearing)
                self.assertGreaterEqual(code[:code.index(does)].count(0x4F), 3)

    def test_a_crowd_comes_and_goes_by_one_flag(self):
        """An encounter may bring several groups. On the game's own maps, whose ways out clear no visit flag,
        it is tried on every arrival (a party that knew the old pens never met the people of after the war)."""
        actors = [self.actor(10, group="Smiths"), self.actor(12, group="Folk")]
        place = {"visit": "Pact", "every": True, "if": "Told", "chance": 100, "group": ["Smiths", "Folk"]}
        rows = [[*actor["at"][:2], 0, 14, -actor["at"][2]] for actor in actors]
        for area, spends in ((12, True), (4, False)):
            stock, scripts = build("sl", objects=rows, actors=actors, encounter=place, area=area, source=area if area == 4 else 2)
            code = [ops(scripts, n) for kind, n in scripts if kind == "GPL " and (kind, n) not in stock.scripts]
            arrival = next(part for part in code if any(op.code == 0x25 for op in part))
            self.assertEqual(sum(op.code == 0x25 for op in arrival), 2)
            self.assertEqual(sum(op.code == 0x5E for op in arrival), 2)
            self.assertEqual(any(op.code == 0x16 for op in arrival), spends)
        with self.assertRaises(ValueError):
            build("sl", objects=rows, actors=actors, encounter={**place, "group": ["Smiths", "Nobody"]})

    def test_a_fight_calls_the_others_who_are_left(self):
        """Its first group fights; the living of the rest join in the one 35h, for a second calls nobody."""
        talk = [{"text": "Guards!", "actions": [{"fight": ["Priest", "Guards"]}]}]
        actors = [self.actor(10, mood="talk", talk=talk, group="Priest"), self.actor(12, group="Guards")]
        rows = [[*actor["at"][:2], 0, 14, -actor["at"][2]] for actor in actors]
        stock, scripts = build("sl", objects=rows, actors=actors)
        added = [ops(scripts, n) for kind, n in scripts if kind == "GPL " and (kind, n) not in stock.scripts]
        code = next(code for code in added if any(op.code == 0x35 for op in code))
        fight = [op.code for op in code if op.code in (0x08, 0x18, 0x35)]
        self.assertEqual(fight[-4:], [0x08, 0x18, 0x08, 0x35])
        self.assertTrue(areastory.fought({"actors": actors}, actors[1]))

    def test_a_shop_shows_its_sellers_face(self):
        scripts = self.scripts(self.actor(10, 107, mood="merchant", shop=[31031], face=54))
        code = ops(scripts, max(n for kind, n in scripts if kind == "GPL "))
        opens = next(i for i, op in enumerate(code) if op.code == 0x24)
        self.assertEqual((code[opens - 1].code, code[opens - 1].args[0][-1]), (0x54, 54))

    def seller(self, talk, mood="merchant", **more):
        """The scripts of a map with one seller whose talk is TALK, and that talk's code."""
        scripts = self.scripts(self.actor(10, 107, mood=mood, talk=talk, face=54, **more))
        return scripts, ops(scripts, max(n for kind, n in scripts if kind == "GPL "))

    def test_a_merchant_who_talks_opens_the_shop_from_an_answer(self):
        talk = [{"text": "What do you need?", "answers": [
            {"text": "Show me your goods.", "actions": [{"shop": True}]}, {"text": "Goodbye."}]}]
        scripts, code = self.seller(talk, shop=[31031])
        opens, = [op for op in code if op.code == 0x24]
        self.assertEqual(opens.args, [kalzith.SPEAKER])
        # (only in the reply: the menu is asked first, and speaking to them runs the talk alone)
        self.assertLess(next(i for i, op in enumerate(code) if op.code == 0x48), code.index(opens))
        master = gpl.decode(scripts["MAS ", 12], areahooks.fields(scripts))
        self.assertEqual(len([op for op in master if op.code == 0x6E]), 1)

    def test_a_merchants_line_may_only_open_the_shop(self):
        """Its text can be left out, and nothing is said then. (The Obsidian Smith's "goods".)"""
        talk = [{"text": "What do you need?", "answers": [{"text": "  Show me.", "next": "goods"}, {"text": "Goodbye."}]},
                {"id": "goods", "actions": [{"shop": True}]}]
        code = self.seller(talk, shop=[31031])[1]
        opens = next(i for i, op in enumerate(code) if op.code == 0x24)
        self.assertNotIn(0x4F, [op.code for op in code[opens - 3:opens]])
        with self.assertRaises(ValueError):  # (anyone else's line needs its words)
            self.seller([talk[0], {"id": "goods", "actions": [{"set": "Told"}]}], mood="talk")

    def test_only_a_merchant_opens_a_shop(self):
        talk = [{"text": "I have nothing to sell.", "actions": [{"shop": True}]}]
        with self.assertRaisesRegex(ValueError, "shop"):
            self.seller(talk, mood="talk")
        with self.assertRaisesRegex(ValueError, "shop"):
            build("sl", triggers=[{"rect": [5, 5, 2, 2], "actions": [{"shop": True}]}])
        with self.assertRaisesRegex(ValueError, "merchants"):
            self.seller(talk)


if __name__ == "__main__":
    unittest.main()
