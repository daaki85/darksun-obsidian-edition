"""Try the talk: a conversation run away from the game goes the way the compiled script does."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areastory, areatry  # noqa: E402
from dsloader.areaeditstory import parse  # noqa: E402

AREAS = Path(__file__).resolve().parents[1] / "areas"


def trial(text, **world):
    return areatry.Trial(parse(text, True), areatry.World("sl", **world))


def words(run):
    return [text for _, text in run.heard]


def pick(run, start):
    run.choose(next(reply for reply in run.replies if reply.words.startswith(start)))


def tick(run, words, value=True):
    run.change(next(c for c in areatry.controls(run.lines, run.world) if c.words == words), value)


class Talk(unittest.TestCase):
    def test_no_time_passes_where_the_map_forbids_resting(self):
        text = "Line Sleep here.\nrest\nAnswer end Morning.\nif hour 6 12\nAnswer end Afternoon.\nif hour 12 18\n"
        for allowed, hour, reply in ((True, 16, "Afternoon."), (False, 8, "Morning.")):
            run = trial(text, hour=8, rest=allowed)
            self.assertEqual((run.world.hour, run.replies[0].words), (hour, reply))
            self.assertEqual("You cannot rest here." in words(run), not allowed)

    def test_greeting_replies_and_flags(self):
        run = trial("Line Back again?\nif Met\n\nLine Who are you?\nset Met\nAnswer 3   A friend.\nAnswer 3   A thief.\nif Caught\n\n"
                    "Line Good.\nAnswer end Goodbye.")
        self.assertEqual((run.line, words(run)), (2, ["Who are you?", "set Met"]))
        self.assertEqual([r.words for r in run.replies], ["A friend."])
        tick(run, "Caught")
        self.assertEqual([r.words for r in run.replies], ["A friend.", "A thief."])
        pick(run, "A thief")
        self.assertEqual(words(run), ["Good."])
        run.back()
        self.assertEqual((run.line, len(run.replies)), (2, 2))
        pick(run, "A friend")
        pick(run, "Goodbye")
        self.assertEqual((run.ended, run.replies), ("The talk ends.", []))
        run.again()
        self.assertEqual((run.line, run.ended), (1, "The talk ends."))
        run.over()
        self.assertEqual(run.line, 1)  # (from how it stood as this one began)

    def test_a_thing_the_page_itself_changed_can_be_changed_back(self):
        run = trial("Line Hello.\nset Met\nAnswer end   Old friend.\nif Met\nAnswer end Bye.")
        self.assertEqual(len(run.replies), 2)
        tick(run, "Met", False)
        self.assertEqual([r.words for r in run.replies], ["Bye."])
        self.assertEqual(run.line, 1)

    def test_no_greeting_and_a_line_whose_own_test_fails(self):
        run = trial("Line Only at night.\nif hour 18 6\nAnswer 2   Go on.\n\nLine Rich!\nif purse 500")
        self.assertIn("no greeting", run.ended)
        run.change(areatry.Control("hour", None, "", 8), 20)
        self.assertEqual(run.line, 1)
        pick(run, "Go on")
        self.assertIn("line 2's own tests", run.ended)

    def test_the_games_goodbye_where_every_answer_has_a_test(self):
        run = trial("Line Hm.\nAnswer 1   Psst.\nif Told")
        self.assertEqual([r.words for r in run.replies], ["Goodbye."])
        run.choose(run.replies[0])
        self.assertEqual(run.ended, "The talk ends.")

    def test_questions_offers_and_the_purse(self):
        run = trial("Line A room?\nwhen ask Pay 30?\npay 30\nset Room\nelse\nmessage Suit yourself.\nend\n"
                    "offer 1500\ntake 7\nset Traded\nelse\nsay Make room.\nend\nAnswer end Bye.", money=40)
        self.assertEqual((run.heard[-1], [r.words for r in run.replies]), (("asked", "Pay 30?"), ["Yes", "No"]))
        pick(run, "Yes")
        self.assertEqual((run.world.money, run.world.flags), (10, {"Room", "Traded"}))
        self.assertEqual(run.world.items["1500"], 1)
        run.back()
        self.assertEqual((run.world.money, len(run.replies)), (40, 2))
        run.change(areatry.Control("full", None, "", False), True)
        pick(run, "No")
        self.assertEqual(run.world.flags, set())
        self.assertIn(("told", "Suit yourself."), run.heard)
        self.assertIn(("said", "Make room."), run.heard)

    def test_a_change_made_at_a_question_outlasts_the_answer(self):
        """A yes or no runs the page again, and what was changed by hand on it stays (#1634)."""
        run = trial("Line Hides?\nadd Hides 1\nwhen ask Continue?\nadd Hides 1\nend\nwhen ask Sure?\nset Sure\nend\n"
                    "Answer end Three.\nif count Hides >= 3\nAnswer end Night.\nif hour 18 6\nAnswer end Bye.")

        def stands():
            return run.world.value("count", "Hides"), [reply.words for reply in run.replies]
        tick(run, "Hides", 3)
        self.assertEqual(stands(), (3, ["Yes", "No"]))
        run.change(areatry.Control("hour", None, "", 8), 20)  # (something else, which runs the page again)
        self.assertEqual(stands(), (3, ["Yes", "No"]))
        pick(run, "Yes")
        self.assertEqual(stands(), (4, ["Yes", "No"]))
        tick(run, "Hides", 0)  # (as it was before the page: still a change of the page's own)
        tick(run, "Hides", 2)
        pick(run, "No")
        self.assertEqual(stands(), (2, ["Night.", "Bye."]))
        tick(run, "Hides", 5)
        run.change(areatry.Control("hour", None, "", 20), 8)
        self.assertEqual(stands(), (5, ["Three.", "Bye."]))
        run.back()
        self.assertEqual(stands(), (2, ["Yes", "No"]))
        run.back()
        self.assertEqual(stands(), (3, ["Yes", "No"]))
        pick(run, "No")
        self.assertEqual(stands()[0], 3)
        run.over()  # (and a new talk has none of it)
        self.assertEqual(stands()[0], 1)

    def test_an_answer_is_for_its_own_question(self):
        """Another greeting comes up and asks for itself (#1635)."""
        for first in ("Yes", "No"):
            with self.subTest(first):
                run = trial("Line Shop.\nif Shop\nwhen ask Pay 50?\npay 50\nend\nAnswer end Bye.\n\n"
                            "Line Welcome.\nadd Visits 1\nwhen ask Look around?\nsay Here.\nend\nwhen ask More?\nsay There.\nend\nAnswer end Bye.")
                tick(run, "Visits", 7)
                pick(run, first)
                self.assertEqual(run.heard[-1], ("asked", "More?"))
                tick(run, "Shop")
                self.assertEqual((run.heard, run.world.money, run.world.value("count", "Visits")),
                                 ([("said", "Shop."), ("asked", "Pay 50?")], 100, 0))
                self.assertEqual([reply.words for reply in run.replies], ["Yes", "No"])
                tick(run, "Shop", False)  # (and the first greeting starts anew)
                self.assertEqual((run.heard[-1], run.world.value("count", "Visits")), (("asked", "Look around?"), 1))
                tick(run, "Shop")
                pick(run, "Yes")
                self.assertEqual((run.world.money, [reply.words for reply in run.replies]), (50, ["Bye."]))
                run.back()
                self.assertEqual((run.world.money, [reply.words for reply in run.replies]), (100, ["Yes", "No"]))

    def test_too_poor_and_too_full(self):
        run = trial("Line Here.\npay 30\ngive 5\nAnswer end Bye.", money=0)
        self.assertIn(("told", areatry.POOR), run.heard)
        self.assertEqual(run.world.items["5"], 1)
        run = trial("Line Here.\ngive 5\nAnswer end Bye.")
        run.over()
        tick(run, "The pack is full")
        self.assertIn(("told", areatry.FULL), run.heard)

    def test_counts_items_and_one_race_at_a_time(self):
        run = trial("Line Hides?\nAnswer 2   Three.\nif count Hides >= 3\nAnswer 2   Elf.\nif race Elf\nAnswer 2   Dwarf.\nif race Dwarf\n"
                    "Answer end Bye.\n\nLine Ta.\nsub Hides 5")
        for name in ("Elf", "Dwarf"):
            tick(run, f"The one talking is of race: {name}")
        self.assertEqual([r.words for r in run.replies], ["Dwarf.", "Bye."])
        tick(run, "Hides", 4)
        pick(run, "Three")
        self.assertEqual(run.world.counts["Hides"], 0)

    def test_a_merchants_line_may_only_open_the_shop(self):
        run = areatry.Trial(parse("Line @goods\nshop", True), areatry.World("sl"), merchant=True)
        self.assertEqual(run.heard, [("done", "The shop opens.")])

    def test_a_reply_to_a_line_that_is_not_there(self):
        with self.assertRaisesRegex(ValueError, "line 9, which isn't there"):
            trial("Line Hi.\nAnswer 9   What?")

    def test_every_shipped_talk_runs(self):
        """Each reply of every talk the mod ships can be clicked, with nothing so and with everything so."""
        import json
        for path in sorted(AREAS.glob("*/*.json")):
            layout = json.loads(path.read_bytes())
            for actor in layout.get("actors", []):
                if not actor.get("talk"):
                    continue
                for every in (False, True):
                    world = areatry.World(layout["game"])
                    lines = areastory.numbered(actor["talk"])
                    for control in areatry.controls(lines, world) if every else ():
                        if control.kind in ("flag", "tick"):
                            world.change(control.kind, control.key, True)
                    run = areatry.Trial(actor["talk"], world, actor.get("mood") == "merchant")
                    seen, todo = set(), [()]
                    while todo and len(seen) < 60:
                        road = todo.pop()
                        run.over()
                        for i in road:
                            if i < len(run.replies):
                                run.choose(run.replies[i])
                        self.assertTrue(run.ended or run.replies, (path.name, road))
                        key = run.line, run.ended, run.answers
                        if key not in seen and not run.ended:
                            seen.add(key)
                            todo.extend((*road, i) for i in range(len(run.replies)))


if __name__ == "__main__":
    unittest.main()
