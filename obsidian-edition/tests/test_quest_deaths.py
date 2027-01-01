"""Anyone a quest needs can be killed, and any quest item lost, at any time (issues 1483 to 1487, 1492, 1493).

The Grey Isles and Draj let the party attack everybody. These checks read the area layouts and find the whole kind
of fault, so that a new person or a new line can't bring one back:

- someone whose talk sets a fact that others read dies with no outcome: their death sets nothing;
- the dead come back: an encounter that places them every visit doesn't test their death;
- someone speaks of a dead person's present as if they lived: a line that reads a fact only the dead one's talk set,
  and doesn't test their death, is one of the facts below that stay true after it;
- the main quest can't be finished: a fact it needs is set only in someone's talk;
- a quest can't end: its done fact is set only in someone's talk, and their death doesn't end it another way;
- a gift that a full pack refused counts as given, because the party already had one like it.

A person or fact left out is named below with the reason, so that each new one is a choice someone made.
"""
import json
import unittest
from pathlib import Path
from unittest import mock

from dsloader import areastory, quests

LAYOUTS = Path(__file__).resolve().parents[1] / "areas/sl"

# Being fixed on other branches. Remove an entry when its branch merges, and the checks run on it.
ELSEWHERE = {
}
# Who speaks of somebody dead as alive because nobody has told them: every other line of theirs goes by what they heard.
HAS_NOT_HEARD = {("far-sands.json", "Hadra", None): "she waits for Toma until the party brings her word (tests/test_isles_quest_order.py)",
                 ("cliff.json", "Toma", None): "he sent her his cord, and she never came"}

# People whose talk sets something others read, and who need no death of their own.
NO_DEATH = {
    ("tribe-village.json", "Ssurran", "Lane watch"): "a shapechanger: killing him only ends a clue the shaman follows",
    ("tribe-village.json", "Ssurran", "Fire mask"): "a shapechanger: killing him only ends a clue the shaman follows",
    ("tribe-village.json", "Kivssan", "Spirit"): "his ghost: the tribe still sees Dirssa's true face when Dirssa dies",
    ("merchants-isle.json", "House Guard", "Gate watch"): "his word only lets a dock mask be caught out",
    ("merchants-isle.json", "House Guard", "Dock masks"): "a shapechanger: killed, the two guards' trick is over",
    ("fear-maze.json", "Prisoner", "Prisoner"): "a shapechanger: dead, the ruler meets the party the usual way",
    ("draj-market.json", "Hungry Woman", "Folk"): "her death clears what she remembers, and another waits in line",
    ("draj-arena.json", "Braxat", "Braxat"): "the two fight together, and the arena sees them both gone (a trigger's gone test)",
    ("draj-arena.json", "grey-isles/papan-box", "Papan"): "she is out of reach in the box, behind the old Announcer's ward",
    ("draj-villa.json", "Temple Guard", "Store watch"): "his bribe opens the door he guards, and so does his death",
}

# People whose killed action isn't a death: beaten, they give up and live.
GIVES_UP = {("draj-hemp.json", "Ohtli", "Test clerk"): "the priests made him fight, and he drops flat on his face"}

# Groups placed every visit whose dead come back, and why that is right.
RETURNS = {
    ("merchants-isle.json", "Sent guard"): "a house guard: the lady sends another until the party has heard her plea",
    ("merchants-isle.json", "Gate watch"): "a house guard: another takes his post at the gate",
    ("merchants-isle.json", "Dock masks"): "shapechangers in guards' faces: another wears the face until they are caught",
    ("tsalaxa-outpost.json", "Barracks"): "the house's captain: the house puts another in charge of the docks",
    ("merchants-isle.json", "Agent"): "the house's agent on the isle: another takes his stall",
    ("tsalaxa-outpost.json", "Pens guard"): "a house guard: another takes his post by the cellar",
    ("tribe-village.json", "Fire mask"): "a shapechanger in a hunter's face: another wears it until the shaman calls it out",
    ("tribe-village.json", "Lane watch"): "a hunter of the tribe: another watches the lane at night",
    ("tribe-village.json", "Spirit"): "Kivssan's ghost: it rises again each night until the tribe sees Dirssa's true face",
    ("cliff.json", "Sister"): "Hadra: the dialogue-trees thread's (branch claude/hadra-talk-shape, issue 1491)",
}

RETURNS.update({("draj-market.json", group): "Draj's guards: others are sent to the same post" for group in (
    "Avenue guards", "Gate guards", "Post guards", "Pen guards", "Night watch", "Pen watch")})
RETURNS.update({
    ("draj-market.json", "Folk"): "people of the street, nobody by name",
    ("draj-market.json", "Drinkers"): "people of the tavern, nobody by name",
    ("draj-villa.json", "Store watch"): "guards of the stores: others are sent to the same post",
    ("draj-pyramid.json", "Hall priests"): "the pyramid's priests: others stand in the hall",
    ("draj-pyramid.json", "Hall watch"): "the pyramid's warriors: others stand in the hall",
})

# Facts that stay true after the person whose talk set them dies, and why.
LASTING = {
    "Silk seized": "the templars did take the silk, whatever became of Izel since",
    "Braxat gone": "the two did walk out of the arena; what became of them by the well is Road beaten",
    "Walked out": "the party did leave the crowd without its fight; the death of both braxat clears it",
    "Told Hadra": "she did set out: Toma speaks of her death first, and Garr hasn't heard of it",
    "Found Toma": "the party saw a bite, his or the boy's, and the Watcher is asked about bites",
    "Toma cured": "one of the three drinks is drunk: the Druid and the matriarch count what is left",
    "Garr paid": "he has his wages, whatever became of Hadra",
    "Knows he's dead": "the party told her, and Garr saw it: he speaks of her death first",
    "Pilot insulted": "only the pilot himself speaks of it, on the next isle",
    "Third measure": "the hunter drank the cure: it counts the doses left",
    "Tribe gathered": "the tribe stays gathered when the shaman dies",
    "Heard of the egg": "she did tell the story, and Dirssa doesn't know it either way",
    "Saw the lane watch": "the party saw him", "Saw the fire hunter": "the party saw him",
    "Kivssan spoke": "the ghost did speak",
    "Asked for the Druid": "she did send the party, whatever became of her since",
    "Hired": "the captain knows the house hired the party",
    "Kept the secret": "the party took the money",
    "Told of the ruler": "the pilot heard it for himself; whoever sent the party there is not in it",
    "Refused his money": "the party did turn it down",
    "Heir cured": "the boy drank the cure; who he is with is tested by Heir home, Boy dead and Druid dead",
    "Pact": "the house's word stands when the matriarch dies",
    "Gate guard spoke": "the guard did speak",
    "Caught out": "the party caught the false prisoner",
    "Flower wanted": "the pilot still knows the way to the giants",
    "Heir home": "the boy's sister knows only that he went to the Druid",
    "Sickness known": "people do fall asleep, whoever told the party",
    "Brother known": "the party knows who he is",
    "Izel has tally": "she has had Balint taken away; what is said of her as she is now asks whether she is dead first",
    "Paid for the raid": "the raiders are dead and the pier is quiet, whatever became of the patriarch",
    "Robes": "the party wears them", "Raam news": "the party knows the name", "Bowl known": "the party knows the trick",
    "Queen trusted": "her death clears it", "Fed the hungry": "her death clears it",
    "Tlotipec vouches": "he did speak for the party",
}

# What the main quest needs: the reveals, the two keys to the black door and the fight beneath it.
# Names that are ordinary words (a title, a trade): a line with one of them may speak of anybody.
COMMON_NAMES = {"braxat", "druid", "matriarch", "patriarch", "shaman", "heir", "boy", "daughter", "weaver", "potter",
                "bartender", "dyer", "captain", "prisoner", "envoy", "cook"}
# What else a person is called, and where (a file, or None for every file).
CALLED = {
    ("merchants-isle.json", "Old Pilot"): [("tsalaxa-outpost.json", r"pilot")],
    ("draj-market.json", "Ylakez"): [("draj-market.json", r"(?:my|your) (?:sister|daughter)")],
    ("draj-market.json", "Cuetzal"): [("draj-market.json", r"(?:my|your) (?:brother|son)"),
                                      ("draj-villa.json", r"(?:my|your) son")],
    ("draj-market.json", "Izel"): [(None, r"new templar")],
    ("draj-market.json", "Obsidian Smith"): [(None, r"smith")],
    ("draj-villa.json", "Balint"): [("draj-market.json", r"(?:my|your|her) father")],
    ("draj-villa.json", "Ydris"): [("draj-villa.json", r"the master")],
    ("draj-villa.json", "Kalkin"): [("draj-market.json", r"(?:the|that|this|his) count"), ("draj-pens.json", r"(?:the|that|this|his) count")],
    ("draj-pens.json", "Kalkin"): [("draj-market.json", r"(?:the|that|this|his) count"), ("draj-pens.json", r"(?:the|that|this|his) count")],
    ("draj-pyramid.json", "Tionaca"): [("draj-market.json", r"queen"), ("draj-pyramid.json", r"queen"),
                                       ("draj-teaquetzl.json", r"queen")],
    ("draj-pyramid.json", "Maxtlixoco"): [("draj-pyramid.json", r"high templar"), ("draj-pens.json", r"high templar")],
    ("collapsed-tunnel.json", "Old Watcher"): [(None, r"Watcher|lamp keeper")],
    ("giants-isle.json", "Old Gardener"): [(None, r"gardener")],
}
# Lines that name somebody who may be dead and stay true.
STILL_TRUE = {
    "Kivssan. I was chief of this tribe, until Dirssa gutted me.": "Kivssan's ghost tells the past",
    "Every hatchling knows them.": "Kivssan's ghost tells the past",
    "Good. She always said that Dirssa": "Kivssan's ghost tells the past",
    "What happened to Dirssa?": "asked of Kivssan's ghost, about the hunter who went to the ruins",
    "What happened to the real Dirssa?": "the shaman knows by then that the hunter died there",
    "We told Laussa about Dirssa.": "the party did",
    "Then she knows that it was not Dirssa": "the shaman tells the past",
    "Hadra's gone after her brother": "Garr stayed with the salt, and nobody has told him she was killed at the cliff",
    "Balint wants his 2,000 ceramic back!": "his hired knives don't come once he is dead (their encounter)",
    "Here is Balint's tally.": "the tally is his, dead or alive",
    "They say Izel took my father": "she did, whatever came of her since",
    "We gave the tally to Izel.": "the party did",
    "Read this letter. Count Kalkin wrote it.": "he did",
    "Chimali talks. I listen.": "an Alliance attacked is gone from its rooms, all of it",
    "You'd shame me in front of Chimali?": "an Alliance attacked is gone from its rooms, all of it",
    "What do you know about the queen?": "the party can ask who she was, and her parents' story is the same",
    "So the queen's been plotting?": "the high templar has just been told what she did",
    "The queen sends for all the captives.": "only with her trust, which her death clears",
    "My sister's awake, and talking!": "the dyer's own sister, not Ylakez",
    "What did your sister say?": "the dyer's own sister, not Ylakez",
    "She opened one eye and said": "the dyer's own sister, not Ylakez",
    "I do now. My sister lives up by the temple wall.": "the dyer's own sister, not Ylakez",
    "The man next door won't wake up, and neither will his wife.": "the potter's own brother, not Cuetzal",
    "Why go to your brother's?": "the potter's own brother, not Cuetzal",
    "Izel the templar took them over": "she did, whatever came of her since",
}
MAIN = ("Dirssa unmasked", "Patriarch unmasked", "Signet given", "Relic given", "Ruler fight")


def as_list(value):
    return value if isinstance(value, list) else [] if value is None else [value]


def flags_set(node):
    out = set()
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "set" and isinstance(value, str):
                out.add(value)
            else:
                out |= flags_set(value)
    elif isinstance(node, list):
        for value in node:
            out |= flags_set(value)
    return out


def named_in(node):
    """The flags NODE's own if and unless name."""
    return {t for t in as_list(node.get("if")) + as_list(node.get("unless")) if isinstance(t, str)}


def named_within(node):
    out = set()
    if isinstance(node, dict):
        out |= named_in(node) if ("if" in node or "unless" in node) else set()
        for value in node.values():
            out |= named_within(value)
    elif isinstance(node, list):
        for value in node:
            out |= named_within(value)
    return out


def flags_and_actions(node):
    """Every action within NODE, a branch's too."""
    out = []
    for action in node.get("actions", []):
        out.append(action)
        if isinstance(action.get("when"), dict):
            out.extend(flags_and_actions(action["when"]))
    return out


def guarded_sets(node, ifs=frozenset(), unlesses=frozenset()):
    """Each fact NODE sets, with the flags that must hold (if) and must not (unless) on the way to that action:
    a talk line's, a reply's and a when's own tests, and a when's else with its tests turned round."""
    out = []
    if isinstance(node, list):
        for value in node:
            out += guarded_sets(value, ifs, unlesses)
        return out
    if not isinstance(node, dict):
        return out
    here_if = frozenset(t for t in as_list(node.get("if")) if isinstance(t, str))
    here_unless = frozenset(t for t in as_list(node.get("unless")) if isinstance(t, str))
    ifs, unlesses = ifs | here_if, unlesses | here_unless
    for key, value in node.items():
        if key == "set" and isinstance(value, str):
            out.append((value, ifs, unlesses))
        elif key == "else":
            out += guarded_sets(value, ifs - here_if | here_unless, unlesses - here_unless | here_if)
        elif key not in ("if", "unless"):
            out += guarded_sets(value, ifs, unlesses)
    return out


def ending_after(endings, dead, deaths, units):
    """Whether a fact in ENDINGS can still be set once the DEAD (units) are dead, their deaths (DEATHS) set: by a
    death itself, by an action whose own way needs a death, or by somebody or something else's action (a trigger, a
    use, another speaker, a death of someone still alive) that no death shuts off."""
    # what a death sets for certain: the killed handler's own unguarded sets, not one in a when or behind its if
    sure = set()
    for unit in dead:
        for fact, ifs, unlesses in guarded_sets(unit.node.get("killed") or {}):
            if not ifs and unlesses <= {fact}:  # ("unless X: set X" leaves X set either way)
                sure.add(fact)
    if endings & sure:
        return True
    # facts that only the dead could set, in talk, are never set again
    by = {}
    for unit in units:
        for fact, _ifs, _unlesses in guarded_sets(unit.talk or []):
            by.setdefault(fact, set()).add(id(unit))
        for fact, _ifs, _unlesses in guarded_sets({k: v for k, v in unit.node.items() if k != "talk"}):
            by.setdefault(fact, set()).add((id(unit), "other"))
    lost = {fact for fact, who in by.items() if who <= {id(u) for u in dead}}
    for unit in units:
        alive = unit not in dead
        for fact, ifs, unlesses in guarded_sets(unit.node):
            if fact not in endings or unlesses & sure:
                continue
            if ifs & lost:
                continue
            if ifs & sure or (alive and not unit.deaths & ifs):
                return True
    return False


class Unit:
    """A part of a layout that can set or read a fact: a creature, a trigger or an encounter."""

    def __init__(self, file, kind, node):
        self.file, self.kind, self.node = file, kind, node
        at = node.get("at", [0, 0, {}])[2] if kind == "actor" else {}
        stats = at.get("stats", {}) if isinstance(at, dict) else {}
        self.name = (stats.get("name") or node.get("sheet", {}).get("name")
                     or (at.get("art") if isinstance(at, dict) else str(at)))
        self.groups = as_list(node.get("group"))  # (an encounter may bring in several)
        self.key = (file, self.name, self.groups[0] if self.groups else None)
        self.talk = node.get("talk") if kind == "actor" else None
        self.deaths = flags_set(node.get("killed", {})) if kind == "actor" else set()

    def __repr__(self):
        return f"{self.file}: {self.name} ({self.node.get('group')})"


def load():
    units = []
    for path in sorted(LAYOUTS.glob("*.json")):
        data = json.loads(path.read_bytes())
        if not data.get("flags"):
            continue
        for kind, nodes in (("actor", data.get("actors")), ("trigger", data.get("triggers")),
                            ("encounter", data.get("encounter"))):
            if isinstance(nodes, list):
                units.extend(Unit(path.name, kind, node) for node in nodes if isinstance(node, dict))
    return units


UNITS = load()
SETTERS = {}
for _unit in UNITS:
    for _flag in flags_set(_unit.node):
        SETTERS.setdefault(_flag, []).append(_unit)


def own_facts(person):
    """The facts only PERSON's talk sets."""
    return {f for f in flags_set(person.talk) if all(u is person for u in SETTERS[f])} if person.talk else set()


def readers(fact, besides):
    return [u for u in UNITS if u is not besides and fact in named_within(u.node)]


def groups_in(node, *keys):
    """The groups NODE's actions name under KEYS (fight, leave, spawn), wherever in it they stand."""
    out = set()
    if isinstance(node, dict):
        for key in keys:
            value = node.get(key)
            value = value.get("group") if isinstance(value, dict) else value
            out |= {g for g in as_list(value) if isinstance(g, str)}
        for value in node.values():
            out |= groups_in(value, *keys)
    elif isinstance(node, list):
        for value in node:
            out |= groups_in(value, *keys)
    return out


def gone_together(speaker, dead):
    """Whether SPEAKER is never there once DEAD is killed, so that no line of theirs can speak of them: the death sets
    a fact that everything which brings SPEAKER in asks for (the map's rolls, and whatever spawns the group), and on
    DEAD's own map the death also fights SPEAKER's group or sends it away there and then."""
    facts = flags_set(dead.node.get("killed", {}))
    ways = [u for u in UNITS if u.file == speaker.file and set(speaker.groups) & (
        set(u.groups) if u.kind == "encounter" else groups_in(u.node, "spawn"))]
    if not facts or not ways or not all(facts & set(as_list(u.node.get("unless"))) for u in ways):
        return False
    return speaker.file != dead.file or bool(set(speaker.groups) & groups_in(dead.node["killed"], "fight", "leave"))


def checked(unit):
    return unit.file not in ELSEWHERE


def quest_people():
    """Those whose talk sets a fact that someone else reads."""
    return [u for u in UNITS if u.talk and checked(u) and any(readers(f, u) for f in own_facts(u))]


class Deaths(unittest.TestCase):
    maxDiff = None
    def test_everyone_a_quest_needs_has_a_death(self):
        missing = [p for p in quest_people() if not p.deaths and p.key not in NO_DEATH]
        self.assertEqual(missing, [], "Give each a killed action that sets a fact, or name them in NO_DEATH")
        stale = [key for key in NO_DEATH if not any(p.key == key for p in quest_people())]
        self.assertEqual(stale, [])

    def test_the_dead_stay_dead(self):
        """An encounter that places a group every visit places its absent members again, the dead too (played in
        Draj, 2026-12-23): it tests a fact their death sets, unless they are named in RETURNS."""
        for roll in (u for u in UNITS if u.kind == "encounter" and u.node.get("every") and checked(u)):
            for group in roll.groups:
                members = [u for u in UNITS if u.kind == "actor" and u.file == roll.file and group in u.groups]
                if (roll.file, group) in RETURNS or not any(m.talk for m in members):
                    continue
                deaths = set().union(*(m.deaths for m in members))
                # (or a fact set once the whole group is gone: a trigger that tests it)
                deaths |= {f for u in UNITS if u.file == roll.file and u is not roll
                           and {"gone": group} in as_list(u.node.get("if")) for f in flags_set(u.node)}
                with self.subTest(roll=roll.node.get("visit"), group=group):
                    self.assertTrue(deaths & set(as_list(roll.node.get("unless"))),
                                    f"{roll.file}'s {roll.node.get('visit')} brings back the dead")
        self.assertEqual([(file, group) for file, group in RETURNS if not any(
            u.kind == "encounter" and u.file == file and group in u.groups for u in UNITS)], [])

    def test_nobody_speaks_of_the_dead_as_alive(self):
        wrong = []
        for person in quest_people():
            for fact in sorted(own_facts(person) - set(LASTING)):
                for reader in readers(fact, person):
                    if gone_together(reader, person):
                        continue
                    for line in reader.talk or ():
                        for item, parent in [(line, None)] + [(a, line) for a in line.get("answers", [])]:
                            if fact in as_list(item.get("if")):
                                seen = named_in(item) | (named_in(parent) if parent else set())
                                if not seen & person.deaths:
                                    wrong.append((person.name, fact, reader.name, item["text"].strip()))
        self.assertEqual(wrong, [], "Test the speaker's death, or name the fact in LASTING")

    def test_nobody_names_the_dead_as_alive(self):
        """A line that names someone with a death of their own tests that death, on its own, on the reply or
        node it hangs from, on every reply that leads to it, or behind an earlier greeting that the death
        brings on (Codex's review of PR 1497: the gardener's word for a dead Watcher, the shaman's chief)."""
        import re
        people = [u for u in UNITS if u.kind == "actor" and u.deaths and checked(u) and u.key not in GIVES_UP]
        self.assertEqual([key for key in GIVES_UP if not any(u.key == key for u in UNITS)], [])
        wrong = []
        for person in people:
            calls = [(None, re.escape(person.name))] if (" " not in person.name
                                                          and person.name.lower() not in COMMON_NAMES) else []
            calls += CALLED.get((person.file, person.name), [])
            if not calls:
                continue
            for unit in UNITS:
                if not unit.talk or unit.name == person.name or unit.key in HAS_NOT_HEARD:
                    continue
                if gone_together(unit, person):
                    continue
                words = [w for where, w in calls if where in (None, unit.file)]
                if not words:
                    continue
                said = re.compile(r"\b(" + "|".join(words) + r")\b", re.I)
                talk = areastory.numbered(unit.talk)  # (Draj's talks name their lines)
                into = {}
                for parent in talk:
                    for answer in parent.get("answers", []):
                        if answer.get("next"):
                            into.setdefault(answer["next"] - 1, []).append((answer, parent))
                set_by_death = flags_set(person.node.get("killed", {}))

                def tests(*nodes):
                    return any(named_in(n) & person.deaths for n in nodes if n)

                def node_safe(index, seen=()):
                    node = talk[index]
                    if tests(node):
                        return True
                    if index in into:
                        seen += (index,)  # (a way round to a line already being looked at is no new way in)
                        return all(tests(a, p) or talk.index(p) in seen or node_safe(talk.index(p), seen)
                                   for a, p in into[index])
                    # a greeting: an earlier one that asks only for the death, and what this one asks for, is shown instead
                    asked = [t for t in as_list(node.get("if")) if isinstance(t, str)]
                    return any(set_by_death & named_in({"if": g.get("if")})
                               and all(t in set_by_death or t in asked for t in as_list(g.get("if")) if isinstance(t, str))
                               and all(isinstance(t, str) for t in as_list(g.get("if")))
                               for g in talk[:index] if talk.index(g) not in into)

                for index, node in enumerate(talk):
                    for item, parent in [(node, None)] + [(a, node) for a in node.get("answers", [])]:
                        text = item.get("text", "").strip()
                        if not said.search(text) or any(text.startswith(k) for k in STILL_TRUE):
                            continue
                        if tests(item) or (parent is not None and (tests(parent) or node_safe(index))) \
                                or (parent is None and node_safe(index)):
                            continue
                        wrong.append((person.name, unit.file, unit.name, text))
        self.assertEqual(wrong, [], "Test the death of whoever the line names, or name the line in STILL_TRUE")

    def test_people_who_are_gone_together(self):
        """Chimali's Alliance: kill one, and none of them is left to talk. A roll that doesn't ask, or somebody the
        death leaves standing there, isn't that."""
        def unit(name, group, killed=None):
            return Unit("x.json", "actor", {"at": [0, 0, {"stats": {"name": name}}], "group": group, "talk": [{"text": "x"}],
                                            **({"killed": {"actions": killed}} if killed else {})})
        def roll(*unless):
            return Unit("x.json", "encounter", {"group": "Friends", "unless": list(unless)})
        speaker = unit("A", "Friends")
        dead = unit("B", "Leaders", [{"set": "All gone"}, {"leave": "Friends"}])
        silent = unit("B", "Leaders", [{"set": "All gone"}])
        def together(rolls, who):
            with mock.patch(f"{__name__}.UNITS", [speaker, who, *rolls]):
                return gone_together(speaker, who)
        self.assertTrue(together([roll("All gone")], dead))
        self.assertFalse(together([roll("All gone"), roll("Else")], dead))
        self.assertFalse(together([roll("All gone")], silent))
        self.assertFalse(together([], dead))

    def test_the_main_quest_outlives_anyone(self):
        for fact in MAIN:
            for person in (u for u in SETTERS[fact] if u.talk and fact in flags_set(u.talk)):
                with self.subTest(fact=fact, person=person.name):
                    self.assertTrue(person.deaths, f"{person} must die with an outcome")
                    others = [u for u in SETTERS[fact] if u is not person]
                    # Set by the death itself, or by something that runs once they are dead.
                    after = [u for u in others if (u.kind != "actor" or not u.talk or u.deaths & person.deaths
                                                   or fact in flags_set(u.node.get("killed", {})))
                             and (named_within(u.node) & person.deaths or fact in flags_set(u.node.get("killed", {})))]
                    self.assertTrue(fact in person.deaths or after, f"Nothing sets {fact} once {person} is dead")

    def test_every_quest_can_end(self):
        named = {}
        for path in LAYOUTS.glob("*.json"):
            for name, at in (json.loads(path.read_bytes()).get("flags") or {}).items():
                if isinstance(at, dict) and "bit" in at:
                    named[at["number"], at["bit"]] = name
        for quest in (q for q in quests.SL_QUESTS if q.ours and q.area in (quests.ISLES, quests.DRAJ) and q.given):
            done = {named[c[1:]] for c in quest.done}
            endings = done | {named[c[1:]] for part, _ in quest.ends for c in (part[1:] if part[0] == "all" else (part,))}
            for fact in done:
                talkers = [u for u in SETTERS.get(fact, []) if u.talk and fact in flags_set(u.talk) and checked(u)]
                if not talkers:
                    continue  # (only a trigger or a death sets it)
                with self.subTest(quest=quest.key, fact=fact):
                    # Once all of them are dead, a death sets an ending, or lets something else set one.
                    deaths = set().union(*(p.deaths for p in talkers))
                    self.assertTrue(ending_after(endings, talkers, deaths, UNITS),
                                    f"{quest.key} stays open once {', '.join(map(str, talkers))} are dead")

    def test_an_ending_shut_off_by_the_death_does_not_count(self):
        """Codex's review of PR 1497: a second setter guarded by `unless` the death, or a death named anywhere in a
        node, isn't a way on."""
        speaker = Unit("x.json", "actor", {"at": [0, 0, {"stats": {"name": "A"}}], "mood": "talk",
                                           "talk": [{"text": "x", "actions": [{"set": "Done"}]}],
                                           "killed": {"actions": [{"set": "A dead"}]}})
        other = Unit("x.json", "actor", {"at": [0, 0, {"stats": {"name": "B"}}], "mood": "talk",
                                         "talk": [{"text": "y", "unless": "A dead", "actions": [{"set": "Done"}]},
                                                  {"text": "z", "if": "A dead", "answers": [{"text": "q"}]}]})
        self.assertFalse(ending_after({"Done"}, [speaker], {"A dead"}, [speaker, other]))
        elsewhere = Unit("x.json", "actor", {"at": [0, 0, {"stats": {"name": "C"}}], "mood": "talk",
                                             "talk": [{"text": "y", "if": "A dead", "actions": [{"set": "Done"}]}]})
        self.assertTrue(ending_after({"Done"}, [speaker], {"A dead"}, [speaker, other, elsewhere]))
        shut = Unit("x.json", "trigger", {"rect": [0, 0, 1, 1], "if": "A dead",
                                          "actions": [{"when": {"if": "B here", "actions": [{"set": "Other"}],
                                                                "else": [{"set": "Done"}]}}],
                                          "unless": "A dead"})
        self.assertFalse(ending_after({"Done"}, [speaker], {"A dead"}, [speaker, other, shut]))
        speaker.node["talk"].append({"text": "w", "actions": [{"set": "Told"}]})
        speaker.talk = speaker.node["talk"]
        needs = Unit("x.json", "actor", {"at": [0, 0, {"stats": {"name": "D"}}], "mood": "talk",
                                         "talk": [{"text": "v", "if": "Told", "actions": [{"set": "Done"}]}]})
        self.assertFalse(ending_after({"Done"}, [speaker], {"A dead"}, [speaker, other, needs]))
        # a killed handler whose own first set shuts off its later one (Codex's second review)
        guarded = Unit("x.json", "actor", {"at": [0, 0, {"stats": {"name": "E"}}], "mood": "talk",
                                           "talk": [{"text": "u", "actions": [{"set": "Done"}]}],
                                           "killed": {"actions": [{"set": "E dead"},
                                                                  {"when": {"unless": "E dead",
                                                                            "actions": [{"set": "Done"}]}}]}})
        self.assertFalse(ending_after({"Done"}, [guarded], guarded.deaths, [guarded]))
        plain = Unit("x.json", "actor", {"at": [0, 0, {"stats": {"name": "F"}}], "mood": "talk",
                                         "talk": [{"text": "t", "actions": [{"set": "Done"}]}],
                                         "killed": {"actions": [{"set": "F dead"}, {"set": "Done"}]}})
        self.assertTrue(ending_after({"Done"}, [plain], plain.deaths, [plain]))

    def test_a_gift_counts_only_once_it_arrives(self):
        """Give a gift in an offer: `has` after a give also finds a stock copy the party had (issue 1487)."""
        def lists(node):
            if isinstance(node, dict):
                if isinstance(node.get("actions"), list):
                    yield node["actions"]
                for value in node.values():
                    yield from lists(value)
            elif isinstance(node, list):
                for value in node:
                    yield from lists(value)
        found = []
        for unit in (u for u in UNITS if u.talk):
            for actions in lists(unit.talk):
                gifts = [a["give"]["gift"] for a in actions if isinstance(a.get("give"), dict) and "gift" in a["give"]]
                for gift in gifts:
                    if any({"has": {"gift": gift}} in as_list(a.get("when", {}).get("if")) for a in actions):
                        found.append((unit.name, gift))
        self.assertEqual(found, [])


class Outcomes(unittest.TestCase):
    """What each death does, read from the layouts."""

    def person(self, file, name, group=None):
        return next(u for u in UNITS if u.key == (file, name, group))

    def test_shapechangers_show_their_faces_when_they_die(self):
        for key, fact in ((("tribe-village.json", "Dirssa", None), "Dirssa unmasked"),
                          (("tsalaxa-outpost.json", "Patriarch", "Audience"), "Patriarch unmasked"),
                          (("fear-maze.json", "Patriarch", "Ruler"), "Ruler fight")):
            with self.subTest(fact=fact):
                self.assertIn(fact, self.person(*key).deaths)

    def test_the_ruler_falls_in_disguise_too(self):
        maze = json.loads((LAYOUTS / "fear-maze.json").read_bytes())
        ends = [t for t in maze["triggers"] if {"set": "Ruler fallen"} in t["actions"]]
        self.assertEqual(len(ends), 2)
        for end in ends:  # (set by his death: the fallen ruler is gone)
            self.assertEqual(end["if"], ["Ruler fight", {"gone": "Ruler"}])

    def test_the_keys_of_the_black_door_outlive_their_holders(self):
        village = json.loads((LAYOUTS / "tribe-village.json").read_bytes())
        relic = [t for t in village["triggers"] if t.get("unless") == "Relic given"]
        self.assertEqual([t["if"] for t in relic], [["Dirssa unmasked", "Shaman dead"]])
        house = json.loads((LAYOUTS / "tsalaxa-outpost.json").read_bytes())
        signet = [t for t in house["triggers"] if t.get("unless") == "Signet given"]
        # (its ring waits for the end of the false patriarch's own fight, so its box doesn't come at every step of it)
        self.assertEqual([t["if"] for t in signet], [["Patriarch unmasked", "Matriarch dead", {"gone": "Audience"}]])

    def test_the_bloom_can_be_cut_once_its_keeper_is_dead(self):
        isle = json.loads((LAYOUTS / "giants-isle.json").read_bytes())
        cut = [t for t in isle["triggers"] if {"set": "Bloom taken"} in flags_and_actions(t)]
        self.assertEqual([(t["if"], t["unless"]) for t in cut], [("Gardener dead", ["Flower cut", "Bloom taken"])])
        self.assertIn({"give": {"item": "bloom"}}, cut[0]["actions"])
        self.assertIn("Gardener dead", self.person("giants-isle.json", "Old Gardener").deaths)

    def test_the_cove_closes_without_the_chief(self):
        isle = json.loads((LAYOUTS / "giants-isle.json").read_bytes())
        cleared = [t for t in isle["triggers"] if t.get("unless") == "Cove cleared"]
        self.assertEqual([t["if"] for t in cleared], [["Cove fight", {"gone": "Horror"}]])
        self.assertIn("Cove cleared", self.person("giants-isle.json", "Giant Chief").deaths)


if __name__ == "__main__":
    unittest.main()
