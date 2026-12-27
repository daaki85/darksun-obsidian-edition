"""After walking out of Draj's arena: the market's mockery and dearer goods (areas/sl/draj-market.json), and the two
braxat met once more by the stone well in the fields (areas/sl/draj-fields.json)."""
import copy
import json
import struct
import unittest
from pathlib import Path

from dsloader import areaart, areacheck, areaitems, areanumbers, areas, areastory, quests, itemprices, stealth
from tests.test_areahooks import GAMES
from tests.test_draj_arena import screens, words

AREAS = Path(__file__).resolve().parents[1] / "areas/sl"
MARKET, FIELDS, ARENA = (json.loads((AREAS / f"draj-{name}.json").read_text(encoding="utf-8")) for name in ("market", "fields", "arena"))
OUT, GONE, TOLD, BEATEN = "Walked out", "Braxat gone", "Dear told", "Road beaten"
SELLERS = ("Smith", "Fruit seller", "Cloak seller")
STATES = {"ran": (OUT,), "let go": (OUT, GONE)}
BEARER, MATE = FIELDS["actors"]


def seller(group):
    return next(a for a in MARKET["actors"] if a.get("group") == group)


def here(group, flags):
    """Whether GROUP is out in the market by day with FLAGS set."""
    place = next(e for e in MARKET["encounter"] if group in areastory.group_names(e["group"]))
    needs, bars = ([x for x in (v if isinstance(v, list) else [v]) if isinstance(x, str)] for v in (place.get("if", []), place.get("unless", [])))
    return set(needs) <= set(flags) and not set(bars) & set(flags)


class Market(unittest.TestCase):
    def test_one_of_the_two_is_there(self):
        for group in SELLERS:
            for flags, dearer in (((), False), ((OUT,), True), ((OUT, GONE), True), ((GONE, BEATEN), False)):
                self.assertEqual((here(group, flags), here(group + ", dearer", flags)), (not dearer, dearer), (group, flags))
            dead = group.capitalize() + " dead"
            self.assertEqual(seller(group + ", dearer")["killed"], {"actions": [{"set": dead}]})
            for flags in ((dead,), (dead, OUT)):
                self.assertFalse(here(group, flags) or here(group + ", dearer", flags))

    def test_a_fifth_dearer_and_nothing_of_the_best(self):
        """What can be had once, the makers' magic, is kept back: no second one can be bought."""
        for group in SELLERS:
            plain, dear = seller(group), seller(group + ", dearer")
            self.assertEqual(dear["shop"], [n for n in plain["shop"] if isinstance(n, int)])
            self.assertEqual({k: v for k, v in dear.items() if k in ("sheet", "face", "mood", "caught")},
                             {k: v for k, v in plain.items() if k in ("sheet", "face", "mood", "caught")})

    @unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
    def test_the_prices(self):
        stock = areas.Stock(GAMES["sl"], "sl")
        for group in SELLERS:
            dear = seller(group + ", dearer")
            for n, price in zip(dear["shop"], dear["prices"]):
                item = areastory.item(stock.objects, n)
                usual, = struct.unpack_from("<H", item, stealth.ITEM_VALUE)
                usual = itemprices.sl_price(item) or usual  # (the game's own, set right as its files are copied)
                if group == "Cloak seller":  # (plain cloaks, boots and belts all cost the same in play)
                    usual = stealth.GEAR_VALUE
                    self.assertEqual(price, stealth.DEARER)
                self.assertLessEqual(abs(price - usual * 1.2), 0.5, n)

    def test_why_it_is_dearer_and_that_it_is_over(self):
        for group in SELLERS:
            for state in STATES.values():
                greeting = next(line["text"] for _, line, _ in screens(seller(group + ", dearer"), state))
                self.assertRegex(greeting, "a fifth dearer|pay more|pay extra|prices? (just went|are) up")
            (_, line, _), *_ = screens(seller(group), (GONE, BEATEN, TOLD))
            self.assertIn({"clear": TOLD}, line["actions"])
            after = next(line["text"] for _, line, _ in screens(seller(group), (GONE, BEATEN)))
            self.assertNotEqual(line["text"], after)

    def test_the_smith_still_forges_the_heart(self):
        """The dearer smith has every line of the Golem's Heart."""
        def lines(actor):
            return [line for line in actor["talk"] if "Heart forged" in json.dumps(line.get("actions", "")) or "golem" in json.dumps(line).lower()]
        want = [line for line in lines(seller("Smith")) if line.get("id") or isinstance(line.get("if"), dict)]
        have = lines(seller("Smith, dearer"))
        self.assertTrue(want and all(line in have for line in want))

    def test_every_menu_shows_its_way_out(self):
        people = [seller(g + more) for g in SELLERS for more in ("", ", dearer")]
        people += [a for a in MARKET["actors"] if "mocked" in json.dumps(a.get("talk", ""))]
        self.assertEqual(len(people), 8)
        for actor in people:
            for state in ((), (GONE, BEATEN), (GONE, BEATEN, TOLD), *STATES.values()):
                for _, line, replies in screens(actor, state):
                    if "answers" in line:
                        self.assertLessEqual(len(replies), 5, replies)
                        self.assertEqual(len(replies), len(set(replies)))
                        self.assertTrue(replies[-1].endswith("Goodbye."), replies)

    def test_two_neighbors_mock_the_party_once(self):
        for name in ("Dyer", "Potter"):
            actor = next(a for a in MARKET["actors"] if "talk" in a and a["sheet"].get("name") == name)
            said = {state: next(line["text"] for _, line, _ in screens(actor, flags)) for state, flags in STATES.items()}
            plain = next(line["text"] for _, line, _ in screens(actor, ()))
            again = next(line["text"] for _, line, _ in screens(actor, (OUT, GONE, f"{name} mocked")))
            self.assertEqual(len({*said.values(), plain}), 3)
            self.assertEqual(again, plain)

    def test_word_of_the_caravan_only_once_they_are_out(self):
        bartender = next(a for a in MARKET["actors"] if any(line.get("id") == "arena-gone" for line in a.get("talk", [])))
        for actor in (seller("Cloak seller, dearer"), seller("Cloak seller"), bartender):
            told = [line for line in actor["talk"] if {"set": "Caravan told"} in line.get("actions", [])]
            self.assertEqual(len(told), 1)
            self.assertIn("stone well in the fields", told[0]["text"])
            for state, there in (((OUT,), False), ((OUT, GONE), True)):
                heard = [line.get("text") for _, line, _ in screens(actor, state)]
                self.assertEqual(told[0]["text"] in heard, there, state)


class Road(unittest.TestCase):
    def test_they_are_the_arenas_two(self):
        for mine, theirs in zip(FIELDS["actors"], ARENA["actors"]):
            self.assertEqual({k: mine[k] for k in ("sheet", "gear", "loot")}, {k: theirs[k] for k in ("sheet", "gear", "loot")})
            self.assertEqual(mine["at"][2], theirs["at"][2])
        self.assertEqual({k: {**v, "of": 42} for k, v in ARENA["items"].items()}, FIELDS["items"])

    def test_there_until_dead_and_only_if_let_go(self):
        for place, dead in zip(FIELDS["encounter"], ("Bearer dead", "Mate dead")):
            self.assertEqual((place["if"], place["unless"], place["chance"], place["every"]), (GONE, [dead, BEATEN], 100, True))

    def test_both_deaths_end_it(self):
        done = [{"set": BEATEN}, {"clear": OUT}]
        for actor, mine, other in ((BEARER, "Bearer dead", "Mate dead"), (MATE, "Mate dead", "Bearer dead")):
            self.assertEqual(actor["killed"]["actions"], [{"set": mine}, {"when": {"if": other, "actions": done}}])
        # A cloud's kill runs no script: the party's next step by the well sees that they are gone.
        walk = next(t for t in FIELDS["triggers"] if t.get("if") == GONE)
        self.assertEqual(walk["actions"][-1], {"when": {"if": ["Bearer dead", "Mate dead"], "actions": done}})
        self.assertEqual([w["when"]["if"] for w in walk["actions"][:2]], [{"gone": "Bearer"}, {"gone": "Mate"}])

    def test_nobody_names_the_caravan_first(self):
        """The party may not have heard of it: what it sees by the well is a wagon spoke."""
        for _, line, replies in screens(BEARER, (GONE, OUT)):
            self.assertNotIn("caravan", json.dumps(replies), line["text"])

    def test_the_talk(self):
        """Every road ends in the fight, or in leaving them there for another day."""
        ends = {}
        for _, line, replies in screens(BEARER, (GONE, OUT)):
            if replies:
                self.assertLessEqual(len(replies), 5)
                self.assertEqual((replies[-1], any("Fight!" in r for r in replies)), ("We'll be back. Goodbye.", True))
            else:
                ends[line["text"].split()[0]] = line.get("actions", [])
        self.assertEqual(ends, {"At": [{"fight": ["self", "Mate"]}], "Go,": []})
        for flags, foes in (((GONE, "Road met"), ["self", "Mate"]), ((GONE, "Road met", "Mate dead"), "self")):
            (_, line, replies), = screens(BEARER, flags)
            self.assertEqual((line["actions"], replies or []), ([{"fight": foes}], []))

    def test_clear_of_the_games_own_boxes(self):
        """The fields' own ways (MAS 38: the drains and the edges) keep every square of theirs."""
        x, y, w, h = next(t["rect"] for t in FIELDS["triggers"] if t.get("if") == GONE)
        for bx, by, bw, bh in ((126, 81, 1, 5), (102, 76, 4, 1), (31, 93, 1, 2), (26, 93, 1, 2), (63, 1, 8, 1), (83, 67, 2, 2)):
            self.assertTrue(x + w <= bx or bx + bw <= x or y + h <= by or by + bh <= y)

    def test_the_words_fit(self):
        for kind, text in words(FIELDS["actors"]):
            self.assertLessEqual(len(text), 170, text)
            self.assertTrue(text.isascii())
            if "'" in text and text not in [a["text"] for line in BEARER["talk"] for a in line.get("answers", [])]:
                self.assertNotRegex(text, r"\w'(t|re|ll|ve|m)\b")  # (a braxat speaks in whole words)

    def test_the_journal(self):
        by = {q.key: q for q in quests.QUESTS}
        number = lambda f, name: (f["flags"][name]["number"], f["flags"][name]["bit"])
        well, arena = by["draj-well"], by["draj-braxat"]
        self.assertEqual([tuple(c) for c in well.given], [tuple(quests.B(*number(MARKET, "Caravan told"))), tuple(quests.B(*number(FIELDS, "Road met")))])
        self.assertEqual([tuple(c) for c in well.done], [tuple(quests.B(*number(FIELDS, BEATEN)))])
        self.assertIn(quests.B(*number(ARENA, GONE)), arena.done)


@unittest.skipUnless(GAMES["sl"], "needs Shattered Lands")
class Game(unittest.TestCase):
    def test_one_shield_for_both_maps(self):
        """The same object number, picture and name, whichever of the two maps is built first."""
        stock = areas.Stock(GAMES["sl"], "sl")
        book = json.loads((AREAS.parent / "sl-numbers.json").read_text(encoding="utf-8"))
        for order in ((ARENA, FIELDS), (FIELDS,)):
            imports = areaart.Imports(stock)
            for layout in order:
                imports.numbers = areanumbers.Book(areanumbers.read(areanumbers.shipped_file("sl"))).of(layout["area"])
                imports.item_ids = {}
                stock.build(copy.deepcopy(layout), borrowed=imports)
                self.assertEqual(imports.item_ids, {k: areaitems.OBJECT_FIRST + book["42"]["item"][k] for k in ARENA["items"]})

    def test_check_area_finds_nothing(self):
        stock = areas.Stock(GAMES["sl"], "sl")
        layout = copy.deepcopy(FIELDS)
        region, _ = stock.build(copy.deepcopy(layout), borrowed=areaart.Imports(stock))
        self.assertEqual([str(f.text) for f in areacheck.check(stock, layout, region)], [])


if __name__ == "__main__":
    unittest.main()
