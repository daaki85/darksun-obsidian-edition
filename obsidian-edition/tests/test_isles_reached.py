"""The experience for reaching a place in the Grey Isles: no way there goes past it, and it is paid once."""
import unittest

from dsloader import areaart, areacheck, areas, areaways
from tests.test_areahooks import GAMES
from tests.test_isles_quest_order import layout
from tests.test_isles_way_on import trigger

FALL, GROVE = "Reached the fall", "Reached the grove"
CRAWLWAY = [108, 24, 1, 1]


def paid(name, flag):
    """The squares whose trigger pays for FLAG as the party steps on them."""
    return set().union(*(areacheck.squares(t["rect"]) for t in layout(name)["triggers"] if t.get("unless") == flag))


@unittest.skipUnless(GAMES["sl"], "Needs Shattered Lands")
class Ways(unittest.TestCase):
    def reached(self, name, flag, start):
        """Where the party can walk from START without being paid for FLAG."""
        made, stock = layout(name), areas.Stock(GAMES["sl"], "sl", GAMES["wotr"])
        region, _ = stock.build(made, borrowed=areaart.Imports(stock))
        ground = areaways.plan(made, region["GMAP", made["area"]])[0]
        self.assertIn(start, ground)
        return areaways.spread(ground - paid(name, flag), [start])

    def test_the_fall(self):
        seen = self.reached("collapsed-tunnel.json", FALL, (14, 94))
        self.assertIn((97, 33), seen)
        self.assertFalse(seen.keys() & {(108, 24), (109, 32), (112, 32)})
        # A party that came by the isle's stair is paid at its first step.
        self.assertIn((108, 27), paid("collapsed-tunnel.json", FALL))

    def test_the_grove(self):
        seen = self.reached("druids-isle.json", GROVE, (61, 79))
        self.assertIn((43, 34), seen)  # (the way round by the west)
        self.assertFalse([(x, y) for x, y in seen if abs(x - 57) < 9 and abs(y - 23) < 9])


class Once(unittest.TestCase):
    def test_every_reward_sets_what_stops_it(self):
        for name, flag, count in (("collapsed-tunnel.json", FALL, 2), ("druids-isle.json", GROVE, 3)):
            rows = [t for t in layout(name)["triggers"] if t.get("unless") == flag]
            self.assertEqual(len(rows), count)
            for row in rows:
                self.assertEqual(row["actions"][0], {"set": flag})
                self.assertEqual([a["xp"] for a in row["actions"] if "xp" in a], [3000])

    def test_the_crawlway_pays_a_save_that_has_the_old_triggers(self):
        """Its rectangle is the one such a save knows, so it stays."""
        first = trigger("collapsed-tunnel.json", CRAWLWAY)["actions"][0]["when"]
        self.assertEqual(first["unless"], FALL)
        self.assertEqual(first["actions"][0], {"set": FALL})
        self.assertEqual(first["actions"][-1], {"xp": 3000})

    def test_who_knows_the_druid_isnt_shown_him_again(self):
        for row in (t for t in layout("druids-isle.json")["triggers"] if t.get("unless") == GROVE and "when" in t["actions"][1]):
            self.assertEqual(row["actions"][1]["when"]["unless"], ["Met the Druid", "Druid dead"])


if __name__ == "__main__":
    unittest.main()
