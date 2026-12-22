"""Draj's market: who is out by day and by night, the guards and their alarm, and the builder parts they needed."""
import json
import os
import struct
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areastory, dataitems, game  # noqa: E402
from tests.test_areahooks import GAMES, build, ops  # noqa: E402
from tests.test_draj_way_in import MAPS  # noqa: E402

MARKET = MAPS["draj-market.json"]
GUARD, DAY = 213, {"hour": [6, 18]}


def named(name):
    return [actor for actor in MARKET["actors"] if actor.get("sheet", {}).get("name") == name]


class Market(unittest.TestCase):
    def test_everyone_with_hours_is_put_there_by_them(self):
        hours = {place["group"]: place["if"]["hour"] for place in MARKET["encounter"]}
        self.assertTrue(all(place["every"] for place in MARKET["encounter"]))
        self.assertEqual({actor["group"] for actor in MARKET["actors"] if "group" in actor}, set(hours))
        self.assertEqual({group for group, (start, _) in hours.items() if start == 18}, {"Night watch", "Drinkers"})

    def test_only_the_guards_can_be_fought_or_looted(self):
        for actor in MARKET["actors"]:
            guard = actor in named("Drajian Guard")
            self.assertEqual("loot" in actor, guard)
            self.assertEqual(areastory.fought(MARKET, actor), guard)

    def test_a_guard_killed_or_provoked_raises_the_alarm_and_ends_the_pass(self):
        for guard in named("Drajian Guard"):
            done = guard["killed"]["actions"]
            self.assertIn({"set": "Alarm"}, done)
            self.assertIn({"clear": "Guard passed"}, done)
            for line in guard.get("talk", []):
                if areastory.fought_groups(line) and line.get("if") != "Alarm":
                    self.assertIn({"set": "Alarm"}, line["actions"])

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

    def test_last_words_wait_for_a_click_before_the_fight(self):
        def order(answers):
            talk = [{"text": "Take them!", "actions": [{"fight": "self"}], **answers}]
            scripts = self.scripts(self.actor(10, mood="talk", talk=talk))
            return [op.code for op in ops(scripts, max(n for kind, n in scripts if kind == "GPL "))]
        with_fight = order({})
        self.assertLess(with_fight.index(0x4F), len(with_fight) - 1 - with_fight[::-1].index(0x08))
        page = [i for i, code in enumerate(with_fight) if code == 0x4F]
        fight = next(i for i, code in enumerate(with_fight) if code == 0x08)
        self.assertGreaterEqual(sum(i < fight for i in page), 3)  # (the words, the wait and the clearing)

    def test_a_shop_shows_its_sellers_face(self):
        scripts = self.scripts(self.actor(10, 107, mood="merchant", shop=[31031], face=54))
        code = ops(scripts, max(n for kind, n in scripts if kind == "GPL "))
        opens = next(i for i, op in enumerate(code) if op.code == 0x24)
        self.assertEqual((code[opens - 1].code, code[opens - 1].args[0][-1]), (0x54, 54))


if __name__ == "__main__":
    unittest.main()
