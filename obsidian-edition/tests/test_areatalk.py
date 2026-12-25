"""Check area's words on the shape of a talk (dsloader/areatalk.py). Needs no game."""
import json
import unittest
from pathlib import Path

from dsloader import areatalk
from dsloader.areaeditstory import parse

BACK = "\n".join(f"Answer {n + 2} What about {name}?" for n, name in enumerate(("the well", "the gate", "the king")))
LIST = f"""
Line Ask me.
{BACK}
Answer end Goodbye.
"""


def said(text):
    return [(line, words) for line, words in areatalk.warnings(parse(text, True))]


def replies(count, last="Answer end Goodbye."):
    return "Line Ask me.\n" + "\n".join(f"Answer 1 Question {n}?" for n in range(count)) + f"\n{last}"


class Crowded(unittest.TestCase):
    def test_a_list_past_the_box(self):
        self.assertFalse(said(replies(4)))
        self.assertFalse(said(replies(5)), "only the way out waits under MORE")
        (line, words), = said(replies(5, "Answer 1 Question 6?"))
        self.assertEqual(line, 1)
        self.assertIn("up to 6 replies show", words)
        self.assertIn("up to 7 replies show", said(replies(6))[0][1])

    def test_only_what_can_show_together_counts(self):
        """A reply for before and one for after never show at once."""
        def talk(first, second):
            return replies(3) + "".join(f"\nAnswer 1 Reply {n}\n{test}" for n, test in enumerate((first, second)))
        for pair in (("if Told", "unless Told"), ("if count Hides < 3", "if count Hides >= 3"), ("if race Elf", "if race Dwarf"),
                     ("if hour 6 18", "if hour 18 6"), ("if purse 100", "unless purse 50"), ("if has 1011", "unless quantity 1011 >= 1")):
            with self.subTest(pair):
                self.assertFalse(said(talk(*pair)))
        for pair in (("if Told", "if Asked"), ("if count Hides >= 1", "if count Hides < 3"), ("if chance 50", "unless chance 50"),
                     ("if hour 6 18", "if hour 17 20"), ("if purse 50", "unless purse 100")):
            with self.subTest(pair):
                self.assertIn("up to 6 replies show", said(talk(*pair))[0][1])

    def test_a_question_under_more_is_told_wherever_the_way_out_stands(self):
        """With Met clear six questions show, whatever the order of the answers (issue #1596)."""
        plain = [{"text": f"Question {n}?", "next": 1} for n in range(5)]
        pair = {"text": "Goodbye.", "if": "Met"}, {"text": "Who are you?", "unless": "Met", "next": 1}
        for first, second in (pair, pair[::-1]):
            for i in range(6):
                for j in range(i, 6):
                    answers = [*plain[:i], first, *plain[i:j], second, *plain[j:]]
                    with self.subTest([answer["text"] for answer in answers]):
                        self.assertEqual(areatalk.Shape([{"text": "Hello.", "answers": answers}]).crowded(), {1: 6})

    def test_what_the_road_has_settled(self):
        """Told is set on every road to the list, so what asks for the opposite never shows there."""
        talk = "Line Hello.\nset Told\nAnswer 2 Go on.\nAnswer 2 Well?\n" + replies(3).replace("Answer 1", "Answer 2") + (
            "\nAnswer 2 Reply\nAnswer 2 Another reply\nunless Told")
        self.assertFalse(said(talk))
        self.assertTrue(said(talk.replace("set Told", "sound 72")))

    def test_the_games_own_goodbye_counts(self):
        """The game adds a Goodbye where every reply has a test."""
        rows = "".join(f"\nAnswer 1 Question {n}?\nif Flag {n}" for n in range(6))
        self.assertIn("up to 7 replies show", said("Line Ask me." + rows)[0][1])


class Single(unittest.TestCase):
    def test_one_finding_for_the_talk(self):
        talk = "Line One.\nAnswer 2 Go on.\nLine Two.\nAnswer 3 Go on.\nLine Three.\nAnswer end Goodbye."
        (line, words), = said(talk)
        self.assertEqual(line, 1)
        self.assertIn("only one reply to choose. Offer another, or let one line say it all (line 2 too)", words)

    def test_a_last_line_may_have_one(self):
        self.assertFalse(said("Line One.\nAnswer end Goodbye."))
        self.assertFalse(said("Line One.\nAnswer 2 Go on.\nif Told\n\nLine Two."), "the game adds Goodbye")


class Closing(unittest.TestCase):
    def test_an_answer_that_leads_nowhere(self):
        (line, words), = said(LIST + "Line Dry.\nLine Shut.\nLine Dead.")
        self.assertEqual(line, 1)
        self.assertIn('"What about the well?" closes 2 other questions. Lead back to them, such as "What about the gate?"', words)

    def test_an_answer_with_the_list_again(self):
        whole = LIST + "".join(f"Line It is {n}.\n{BACK}\nAnswer end Goodbye.\n" for n in ("dry", "shut", "dead"))
        self.assertFalse(said(whole))
        self.assertFalse(said(LIST + "".join(f"Line It is {n}.\nAnswer 1 Back.\nAnswer end Goodbye.\n" for n in ("dry", "shut", "dead"))))

    def test_one_flag_that_shuts_them_all(self):
        talk = LIST.replace("Answer 2 What about the well?", "Answer 2 What about the well?\nset Angry").replace(
            "gate?", "gate?\nunless Angry").replace("king?", "king?\nunless Angry")
        back = "".join(f"Line It is {n}.\nAnswer 1 Back.\nAnswer end Goodbye.\n" for n in ("dry", "shut", "dead"))
        # (the same words are offered again, but never to a party that asked this)
        self.assertFalse(said(LIST + back))
        self.assertIn("the well", said(talk + back)[0][1])
        # (but for a reply that calms them again before the way back, issue #1614)
        self.assertFalse(said(talk + back.replace("Line It is dry.", "Line It is dry.\nclear Angry")))
        self.assertFalse(said(talk + back.replace("Answer 1 Back.", "Answer 1 Back.\nclear Angry", 1)))
        self.assertIn("the well", said(talk + back.replace("Line It is shut.", "Line It is shut.\nclear Angry"))[0][1])

    def test_a_question_and_the_next_one_on(self):
        """With one question left behind, the talk has moved on."""
        self.assertFalse(said("Line Ask me.\nAnswer 2 Who are you?\nAnswer 3 Why?\nAnswer end Goodbye.\nLine Nobody.\nLine Because."))


class Shipped(unittest.TestCase):
    def test_the_mods_own_talks_are_not_flooded(self):
        """The checks were set by the talks the mod ships: most have none of these faults, and each says a thing once."""
        talks = [actor["talk"] for path in sorted(Path(__file__).parents[1].glob("areas/*/*.json"))
                 for actor in json.loads(path.read_text(encoding="utf-8")).get("actors", []) if "talk" in actor]
        found = [list(areatalk.warnings(talk)) for talk in talks]
        self.assertGreater(len(talks), 80)
        self.assertLess(sum(map(bool, found)), len(talks) // 4)
        self.assertLessEqual(max(map(len, found)), 3)


if __name__ == "__main__":
    unittest.main()
