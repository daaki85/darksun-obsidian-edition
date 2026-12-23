"""Draj's old slave pens, the villa of House Tsalaxa and the king's pyramid: who stands where, and what their talk keeps."""
import json
import os
import struct
import unittest

from dsloader import areasheet, areastory, dataitems, game, gff, itemtables, pickpocket
from tests.test_draj_way_in import MAPS

VILLA, PYRAMID, PENS = (MAPS[f"draj-{name}.json"] for name in ("villa", "pyramid", "pens"))
NIGHT, GUAVA = {"hour": [18, 6]}, 31031
QUEST_THINGS = {*range(1347, 1353), 1107}  # (the six gems of Llod's obelisks, and Dinos's necklace)


def people(name=None, group=None):
    return [actor for layout in MAPS.values() for actor in layout.get("actors", [])
            if name in (None, actor.get("sheet", {}).get("name")) and group in (None, actor.get("group"))]


def listed(node, key="if"):
    value = node.get(key, [])
    return value if isinstance(value, list) else [value]


def nodes(node):
    if isinstance(node, dict):
        yield node
        node = list(node.values())
    if isinstance(node, list):
        for value in node:
            yield from nodes(value)


class People(unittest.TestCase):
    def test_no_two_flags_share_a_saved_bit(self):
        bits = [(flag["number"], flag["bit"]) for layout in MAPS.values() for flag in layout.get("flags", {}).values()]
        self.assertEqual(len(bits), len(set(bits)))
        for name, layout in MAPS.items():
            for flag, owner in layout.get("shared", {}).items():
                if owner in MAPS:
                    self.assertIn(flag, MAPS[owner]["flags"], f"{name}: {flag}")

    def test_nobody_carries_or_sells_the_poison_fruit(self):
        """The guava poisons whoever eats it (spell 98 in its item record): a mistake found by the vendors' question."""
        for actor in people():
            self.assertNotIn(GUAVA, [*actor.get("loot", []), *actor.get("shop", [])])

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "needs DSUN_SL (the game's folder)")
    def test_nobody_wears_two_of_a_piece(self):
        """Without "gear" a borrowed body keeps its own things. Kalkin had Dagolar's: Dag's Dagger and the Living Cloak, which
        can be had once in the game. The last patrol wore scale under leather (played, 2026-12-23)."""
        def read(name):
            with open(os.path.join(os.environ["DSUN_SL"], name), "rb") as f:
                return gff.read_gff(f.read())
        objects, types = read("SEGOBJEX.GFF"), itemtables.types_chunk(read("GPLDATA.GFF")[itemtables.TYPES_CHUNK])

        def items(number):
            return [r.data for r in dataitems.records(objects["RDFF", number])[0] if r.kind == dataitems.ITEM]

        def place(item):
            kind = struct.unpack_from("<H", item, game.ITEM_TYPE)[0]
            return types[kind * game.ITEM_TYPE_SIZE + pickpocket.TYPE_WORN]
        for actor in people():
            if "loot" not in actor or "mood" not in actor:
                continue
            own = [] if "gear" in actor else items(actor["at"][2])
            has = own + [items(n)[0] for n in actor["loot"] if isinstance(n, int) and ("RDFF", n) in objects]
            worn = [place(item) for item in has if place(item) in pickpocket.ON_THE_BODY]
            self.assertEqual(len(worn), len(set(worn)), (actor["sheet"]["name"], actor["at"]))
            once = {30005, 30022, 31006} & {-struct.unpack_from("<h", item)[0] for item in own}  # (Dagolar's)
            self.assertFalse(once, actor["sheet"]["name"])

    def test_no_chest_holds_a_thing_the_game_asks_for(self):
        """A second gem would open an obelisk far from here: two vaults held all six, one of each."""
        for actor in people():
            self.assertFalse(QUEST_THINGS.intersection(n for n in actor.get("loot", []) if isinstance(n, int)), actor["at"])

    def test_a_level_up_never_hides_an_answer(self):
        """Its windows wipe the talk box, so experience comes with an answer or with last words, not beside a menu."""
        for actor in people():
            for line in actor.get("talk", []):
                if line.get("answers"):
                    self.assertFalse([node for node in nodes(line.get("actions", [])) if "xp" in node], line["text"])

    def test_those_who_move_after_dark_say_the_same_by_day(self):
        """Ydris by the pool and in his study, Balint in the stores and at his desk: one person, placed twice."""
        for name, groups in (("Ydris", ("Court", "Study")), ("Balint", ("Stores", "Night office"))):
            day, night = (next(actor for actor in people(name) if actor["group"] == group) for group in groups)
            said = [json.dumps(actor["talk"]).replace(actor["group"], "") for actor in (day, night)]
            self.assertEqual(said[0], said[1])
            self.assertEqual((day["sheet"], day["killed"]), (night["sheet"], night["killed"]))
            places = {e["group"]: e for e in VILLA["encounter"]}
            self.assertEqual([listed(places[group])[0] for group in groups], [{"hour": [6, 18]}, NIGHT])
            # Once he is dead or gone neither of the two is put back.
            self.assertEqual(places[groups[0]]["unless"], places[groups[1]]["unless"])
            self.assertTrue(set(listed(places[groups[0]], "unless")) & {node.get("set") for node in nodes(day["killed"])})

    def test_the_house_turns_on_whoever_robs_or_kills(self):
        hostile = {"set": "House hostile"}
        for actor in VILLA["actors"]:
            if actor.get("group") in ("Door guards", "Court", "Study"):
                self.assertIn("killed" in actor and hostile in actor["killed"]["actions"], (True, "Giant" in actor["sheet"]["name"]))
        chest = next(a for a in VILLA["actors"] if a.get("use", {}).get("flag") == "Sword taken")
        self.assertIn(hostile, chest["use"]["actions"])
        self.assertEqual(next(n["give"] for n in nodes(chest) if "give" in n), {"gift": "Great Sword +3"})
        self.assertIn("Great Sword +3", areastory.GIFTS)

    def test_everybody_answers_a_caught_thief_in_their_own_words(self):
        """Whoever has a line to say has one for a thief too, before the fight their `attacked` starts (the owner,
        2026-12-23), and no two people say the same one."""
        said = {}
        for actor in people():
            if "caught" not in actor:
                # (The knives are only ever met in a fight; a jaguar has nothing to say.)
                self.assertTrue(not actor.get("talk") or actor["group"] == "Knives", actor.get("sheet"))
                continue
            words = [action["say"] for action in actor["caught"]["actions"] if "say" in action]
            self.assertEqual(len(words), 1, actor)
            said.setdefault(words[0], set()).add(actor.get("sheet", {}).get("name"))
            blow = actor.get("attacked", {})
            self.assertEqual([action for action in actor["caught"]["actions"] if "say" not in action], blow.get("actions", []))
            self.assertEqual(actor["caught"].get("unless"), blow.get("unless"))
        self.assertGreater(len(said), 80)
        self.assertEqual({words: names for words, names in said.items() if len(names) > 1}, {})

    def test_the_warriors_gone_never_fight(self):
        """The queen sends them away, so nothing the high templar shouts may count on their still being there."""
        gone = {"Stair guards", "Garden guards", "Basin guards"}
        fights = [node["fight"] for node in nodes(PYRAMID) if isinstance(node.get("fight"), list)]
        self.assertTrue(fights)
        for first, *more in fights:
            self.assertNotIn(first, gone)
            self.assertLessEqual(gone & set(more), gone)

    def test_the_old_pens_are_half_empty_after_the_war(self):
        shift, = PENS["shifts"]
        self.assertEqual(shift["if"], {"fact": 138})
        # Those who guard them now are placed anew, under numbers of their own, by encounters that wait for it too.
        groups = {name for place in PENS["encounter"] for name in areastory.group_names(place["group"])}
        self.assertEqual({actor["group"] for actor in PENS["actors"]}, groups)

    def test_there_are_character_sheets_for_everybody(self):
        """The game keeps 16 at once, four of them the party's: past them it makes nobody. The market wanted 13, so
        Ydris's men never came to the grate and a captive was missing from the pen (played, 2026-12-23)."""
        def sheet(actor):
            changes = actor.get("sheet", {})
            return (json.dumps(changes.get("like", actor["at"][2])),
                    frozenset((k, v) for k, v in changes.items() if k in areasheet.FIELDS and areasheet.FIELDS[k].sheet))
        for name, layout in MAPS.items():
            for hour in (12, 0):
                there = {None}
                timed = set()
                for place in nodes(layout.get("encounter", [])):
                    if "group" in place:
                        groups = set(areastory.group_names(place["group"]))
                        timed |= groups
                        spans = [test["hour"] for test in listed(place) if isinstance(test, dict) and "hour" in test]
                        if all((a <= hour < b) if a < b else (hour >= a or hour < b) for a, b in spans):
                            there |= groups
                there |= {actor.get("group") for actor in layout.get("actors", [])} - timed  # (an ambush, at any hour)
                sheets = {sheet(actor) for actor in layout.get("actors", []) if actor.get("group") in there and "mood" in actor}
                self.assertLessEqual(len(sheets), 12, (name, hour, sheets))

    def test_a_death_counts_once(self):
        """The game can kill one body twice over (a blow, then the venom): Pehtucl's purse paid twice (played, 2026-12-23)."""
        for actor in people():
            for node in nodes(actor.get("killed", {})):
                if {"money", "message", "xp"} & set(node):
                    guards = [k for k in nodes(actor["killed"]) if "unless" in k]
                    self.assertTrue(any({"set": flag} in listed(k, "actions") for k in guards for flag in listed(k, "unless")),
                                    actor["sheet"]["name"])

    def test_the_end_is_a_real_fight(self):
        """The first play through found every fight too easy (playtest/logs/2026-12-23-draj-side-by-side.md)."""
        for actor in people("Moon Priest"):
            self.assertEqual(actor["sheet"]["spell set"], 7)
        for actor in people("Maxtlixoco"):  # (a high priest's own: Flame Strike and Blade Barrier among them)
            self.assertTrue({131, 204} <= set(actor["spells"]))
            self.assertEqual([item["item"] for item in actor["loot"][:2]], ["moonlight", "jaguar-helm"])
        golems = people("Obsidian Golem")
        self.assertEqual({actor["group"] for actor in golems}, {"Golem", "Golem behind"})
        for golem in golems:
            # Only +1 weapons hurt it, and no poison, charm or hold does (Terrors Beyond Tyr, on all golems).
            self.assertEqual(golem["sheet"]["monster kind"], 23)
            self.assertEqual(len(people("Elite Guard", golem["group"])), 2)

    def test_every_award_is_told(self):
        """Its message is what plays the fanfare, and the Journal keeps it."""
        for name, layout in MAPS.items():
            for node in nodes(layout):
                for actions in node.values():
                    if isinstance(actions, list):
                        for i, action in enumerate(actions):
                            if isinstance(action, dict) and "xp" in action:
                                self.assertEqual(actions[i-1], {"message": f"The party gains {action['xp']:,} experience points!"},
                                                 name)


if __name__ == "__main__":
    unittest.main()
