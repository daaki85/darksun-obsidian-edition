"""The stolen silk story in Draj, on every road: Citlali, Ydris, Izel, the crates, the night fight and the bodies, in any order.
The layouts' own talks, triggers and switches are run on a small model of the game, and every state that can come up is walked."""
import json
import unittest

from dsloader import areastory
from tests.test_draj_people import MAPS, listed, people

MARKET, VILLA = MAPS["draj-market.json"], MAPS["draj-villa.json"]
KILLERS = [f"Silk killer {n}" for n in range(1, 8)]
ENDINGS = {"Bodies taken", "Bodies refused", "Back door opened", "Silk warned", "Silk seized", "Citlali dead"}


def thing(layout, words):
    """What a click on the first thing of LAYOUT that says WORDS does."""
    return next(a["switch"]["actions"] for a in layout["actors"] if "switch" in a and words in json.dumps(a["switch"]))


def step(layout, words):
    return next(t for t in layout["triggers"] if words in json.dumps(t))


class Story:
    """What is so at one moment: flags, the hour, what the party has been given."""

    def __init__(self, flags=(), night=False, room=True, silver=0, xp=0, robes=0, here=()):
        self.flags, self.night, self.room, self.silver, self.xp, self.robes, self.here = set(flags), night, room, silver, xp, robes, set(here)
        self.heard, self.fight, self.came = [], False, []

    @property
    def key(self):
        return frozenset(self.flags), self.night, self.room, self.silver, self.xp, self.robes, frozenset(self.here)

    def holds(self, test):
        if isinstance(test, str):
            return test in self.flags
        if "hour" in test:
            return (test["hour"] == [18, 6]) == self.night
        if "gone" in test:
            return test["gone"] in KILLERS and test["gone"] not in self.here
        return False  # (letters, races, items of other stories)

    def shows(self, node):
        return all(map(self.holds, listed(node))) and not any(map(self.holds, listed(node, "unless")))

    def run(self, actions):
        for action in actions or ():
            if "set" in action:
                self.flags.add(action["set"])
            elif "clear" in action:
                self.flags.discard(action["clear"])
            elif "money" in action:
                self.silver += action["money"]
            elif "xp" in action:
                self.xp += action["xp"]
            elif "offer" in action:
                if self.room:
                    self.robes += 1
                self.run(action["offer"]["actions" if self.room else "else"])
            elif "when" in action:
                node = action["when"]  # (a question is always answered yes: no does what the way before it did)
                self.run(node.get("actions" if self.shows(node) else "else"))
            elif "spawn" in action:
                self.came.append(action["spawn"]["group"])
                self.here |= {action["spawn"]["group"]} & set(KILLERS)
            elif "fight" in action:
                self.fight = True
            for words in ("message", "say"):
                if words in action:
                    self.heard.append(action[words])
        return self


def after(key, actions=(), **changed):
    story = Story(*key)
    for name, value in changed.items():
        setattr(story, name, value)
    return story.run(actions)


CITLALI = people("Citlali")
YDRIS = people("Ydris")[0]
IZEL = people("Izel")[0]
# What happens as each of the killers dies, in turn.
FALLEN = [a["killed"]["actions"] for name in KILLERS for a in MARKET["actors"] if a.get("group") == name]


def talks(key, actor):
    """Every (state, line, replies) of a talk with ACTOR that starts in KEY."""
    lines, names = actor["talk"], {line["id"]: line for line in actor["talk"] if "id" in line}
    todo, seen = [(key, None)], set()
    while todo:
        key, name = todo.pop()
        if (key, name) in seen:
            continue
        seen.add((key, name))
        story = Story(*key)
        line = names[name] if name else next(x for x in lines if story.shows(x))
        story.run(line.get("actions"))
        replies = [a for a in line.get("answers", []) if story.shows(a)]
        yield story, line, replies
        for reply in replies:
            then = after(story.key, reply.get("actions"))
            if "next" in reply:
                todo.append((then.key, reply["next"]))
            else:
                yield then, None, []


def fallen(key, *killers, acid=()):
    """The state once KILLERS (by number) are dead. ACID: those of them who died of something other than a blow."""
    story = Story(*key)
    for n in killers:
        story.here.discard(KILLERS[n])
        if n not in acid:
            story.run(FALLEN[n])
    return story


def arrived(key, night):
    """The market at the party's next visit: the living killers aren't there by day."""
    return after(key, [{"set": "Killers roll"}], night=night, here=set() if not night or "Silk settled" in key[0] else set(key[-1]))


def moves(key):
    """Every state that the party's next step can bring."""
    flags, night, *_ = key
    if "House hostile" not in flags:
        for story, _, _ in talks(key, YDRIS):
            yield story
    for story, _, _ in talks(key, IZEL):
        yield story
    if "Citlali dead" not in flags and "Back door opened" not in flags and (not night or ("Killers come" in flags and "Silk settled" not in flags)):
        if not night or not key[-1]:
            for story, _, _ in talks(key, CITLALI[night]):
                yield story
        if not night:  # (a thief caught with a hand in her purse, and a fight to the death)
            yield after(key, CITLALI[0]["killed"]["actions"])
    yield arrived(key, not night)
    yield arrived(key, night)
    yield after(key, room=not key[2])
    yield after(key, thing(VILLA, "Bolts of silk"))
    if {"Knots known", "Silk settled", "Knots found"} & flags == {"Knots known"}:
        yield after(key, [{"set": "Knots seen"}])  # (the party leaves the hem uncut)
    yield after(key, thing(MARKET, "Do you move them away?"))
    yield after(key, step(MARKET, "Do you lay the killers' bodies")["actions"][:1])
    fight = step(MARKET, "Killers come")
    story = Story(*key)
    if story.shows(fight):
        came = story.run(fight["actions"])
        assert came.fight or "Silk night won" in came.flags
        living = sorted(map(KILLERS.index, came.here))
        yield after(came.key)  # (the party runs)
        yield fallen(came.key, *living[:3])  # (and runs with three of them dead)
        yield fallen(came.key, *living)
        yield fallen(came.key, *living, acid=living[2:3])
        yield fallen(after(came.key, CITLALI[1]["killed"]["actions"]).key, *living)
    box = next(a["use"] for a in MARKET["actors"] if "use" in a and "Killers come" in listed(a["use"]))
    if story.shows(box) and box["flag"] not in flags:
        dead = after(key, [{"set": box["flag"]}])
        dead.robes += 1
        yield dead


def walked():
    """Every state that can be reached, and from which others: {state: the next ones}."""
    ways, todo = {}, [Story({"Killers roll"}).key, Story({"Killers roll", "House hostile"}).key]
    while todo:
        key = todo.pop()
        if key not in ways:
            ways[key] = {story.key for story in moves(key)} - {key}
            todo.extend(ways[key])
    return ways


class Silk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ways = walked()

    def test_nobody_is_paid_twice(self):
        for flags, *_, silver, xp, robes, _ in self.ways:
            self.assertIn(xp, (0, 5000))
            self.assertEqual(xp == 5000, bool(flags & (ENDINGS - {"Citlali dead"})), sorted(flags))
            self.assertEqual(silver, 4000 * (("Silence sold" in flags) + ("Back door opened" in flags)) + 900 * ("Silk warned" in flags))
            self.assertEqual(robes, int("Robe given" in flags))

    def test_every_ending_is_reached_and_settles_it(self):
        self.assertEqual(ENDINGS - {name for flags, *_ in self.ways for name in flags}, set())
        for flags, *_ in self.ways:
            self.assertEqual("Silk settled" in flags, bool(flags & ENDINGS), sorted(flags))
            self.assertFalse("Hem" in flags and "Silk settled" in flags, sorted(flags))
            self.assertFalse("Bodies left" in flags and "Tunnel" in flags)
            self.assertFalse({"Bodies taken", "Robe given"} <= flags and "Silk warned" in flags)

    def test_the_story_is_never_stuck(self):
        """From every state an ending with its reward can still be reached, but for a Citlali killed too soon."""
        back = {}
        for key, ways in self.ways.items():
            for to in ways:
                back.setdefault(to, set()).add(key)
        good, todo = set(), [key for key in self.ways if key[4]]
        while todo:
            key = todo.pop()
            if key not in good:
                good.add(key)
                todo.extend(back.get(key, ()))
        for key in self.ways:
            self.assertTrue(key in good or "Citlali dead" in key[0], sorted(key[0]))

    def test_every_line_is_said_and_every_menu_has_a_way_out(self):
        ours = [*CITLALI[0]["talk"], *(line for actor in (YDRIS, IZEL) for line in actor["talk"] if "silk" in str(line.get("id"))
                                       and not line["id"].endswith(("met", "dead", "missing", "free", "sell")))]
        said, asked = set(), set()
        for key in self.ways:
            for actor in (CITLALI[0], YDRIS, IZEL):
                if actor is CITLALI[0] and ("Citlali dead" in key[0] or "Back door opened" in key[0]):
                    continue
                for story, line, replies in talks(key, actor):
                    if line is None or line not in ours or (line["text"], story.key) in asked:
                        continue
                    said.add(line["text"])
                    asked.add((line["text"], story.key))
                    if "answers" in line:
                        words = [a["text"].strip() for a in replies]
                        self.assertTrue(1 <= len(words) <= 6, (line["text"], words))
                        self.assertEqual(len(words), len(set(words)))
                        if "id" not in line:  # (whoever greets the party can always be asked something)
                            self.assertNotEqual(words, ["Goodbye."], (line["text"], sorted(story.flags)))
        self.assertEqual({line["text"] for line in ours} - said, set())

    def test_the_living_killers_come_back_and_the_dead_do_not(self):
        fight = step(MARKET, "Killers come")["actions"]
        story = Story({"Silk shown", "Killers roll"}, night=True).run(fight)
        self.assertEqual(story.came, ["Citlali, by night", *KILLERS])
        back = arrived(arrived(fallen(story.key, 0, 1, 2).key, False).key, True).run(fight)
        self.assertEqual(back.came, ["Citlali, by night", *KILLERS[3:]])
        self.assertNotIn("Silk night won", back.flags)
        self.assertIn("Silk night won", fallen(back.key, 6, 5, 4, 3).flags)
        # One dies of acid (played, 2026-12-26): the next step in the store sees that nobody is left.
        story = fallen(back.key, 3, 4, 5, 6, acid=[4])
        self.assertNotIn("Silk night won", story.flags)
        story.run(fight)
        self.assertEqual((story.came, "Silk night won" in story.flags), ([], True))
        away = next(e for e in MARKET["encounter"] if e["group"] == KILLERS)
        self.assertEqual((away["chance"], away["if"]), (0, ["Killers come", {"hour": [18, 6]}]))

    def test_the_talks_by_day_and_by_night_are_one(self):
        self.assertEqual(CITLALI[0]["talk"], CITLALI[1]["talk"])

    def test_the_bodies_brick_up_the_tunnel(self):
        for flags in ({"Bodies taken", "Tunnel"}, {"Bodies taken"}):
            then = after(Story(flags).key, step(MARKET, "Do you lay the killers' bodies")["actions"][:1])
            self.assertTrue({"Bodies left", "Ydris refused"} <= then.flags and "Tunnel" not in then.flags)
        hole = step(VILLA, "filled it with bricks")
        self.assertIn("bricks", " ".join(Story({"Bodies left"}).run(hole["actions"]).heard))

    def test_the_killers_carry_what_they_wear(self):
        killers = [a for a in MARKET["actors"] if a.get("group") in KILLERS]
        self.assertEqual(sorted(a["sheet"]["name"] for a in killers), ["Hired Defiler", *["Hired Knife"] * 4, *["House Giant"] * 2])
        self.assertTrue(all(areastory.fought(MARKET, a) for a in killers))
        self.assertTrue({"type": "robe", "bonus": 2, "name": "Wyrm Silk Robe", "power": 88}.items() <= MARKET["items"]["silk-robe"].items())  # (87, Resist Fire)

    def test_the_tunnel_pays_once(self):
        """The tally bought the tunnel, the bodies bricked it up, the news of the brother opens it: no second award (issue 1786)."""
        for paid, xp in ((False, 5000), (True, 0)):
            for name, money in (("silk-free", 0), ("silk-sell", 3000)):
                line = next(line for line in YDRIS["talk"] if line.get("id") == name)
                story = Story({"Tunnel paid"} if paid else ()).run(line["actions"])
                self.assertEqual((story.xp, story.silver, "Tunnel" in story.flags), (xp, money, True))
        give = next(line for line in YDRIS["talk"] if line.get("id") == "give")
        self.assertIn("Tunnel paid", Story().run(give["actions"]).flags)


if __name__ == "__main__":
    unittest.main()
