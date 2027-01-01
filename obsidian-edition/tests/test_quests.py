"""The Journal tab's quests (quests.py): the table's shape, what is open and what is finished, the
reading of the game's flags and numbers (from memory and from the test saves), the last reading
kept for when the game isn't running, the tab on a real window, and, with the game's GPLDATA.GFF
(DSUN_GPLDATA), the table held to the scripts: each "done" flag set beside a reward in the script
named, each "given" flag set by the game, every reward of the game's routine in a quest or in the
list of those left out, and each reward told by its message alone unlike any other."""

import glob
import io
import json
import os
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from types import SimpleNamespace

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from dsloader import champions, dicelog, game, gff, gpl, journal, mirlon, questdraft, messengers, quests, ring, semyon, tyrcalendar, vulture
from dsloader.quests import FINISHED, HIGH, MEDIUM, OPEN, All, B, F, N, State

GPLDATA = os.environ.get("DSUN_GPLDATA")
SAVES = os.path.join(os.path.dirname(HERE), "playtest", "saves")
FIRST_OURS = 756  # (the game's flags run to 755: DEVELOPMENT.md's The Loader's game flags)
OF_BOTH = ("mirlon",)  # (ours, over a talk of the game's: its flags and our bits)
EACH, ONE = "Each party member receives {} experience points!", "Cilla receives {} experience points!"


def state(*flags, numbers=None):
    """A reading with FLAGS set and NUMBERS ({number: value}; None: the numbers not read)."""
    bits = bytearray(quests.FLAG_BYTES)
    for n in flags:
        bits[n // 8] |= 1 << (n % 8)
    if numbers is None:
        return State(bytes(bits))
    words = [0] * quests.READ_COUNT
    for n, value in numbers.items():
        words[n] = value
    return State(bytes(bits), struct.pack(f"<{quests.READ_COUNT}h", *words))


def with_flags(*names):
    """A reading with these flags of the maps that ship set, wherever the maps keep them."""
    numbers = {}
    for file in glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "areas", "sl", "*.json")):
        with open(file, encoding="utf-8") as f:
            for name, at in json.load(f).get("flags", {}).items():
                if name in names and isinstance(at, dict):
                    numbers.setdefault(at["number"], set()).add(at["bit"])
    assert sum(map(len, numbers.values())) == len(set(names)), names
    return state(numbers={n: struct.unpack("<h", struct.pack("<H", sum(1 << bit for bit in bits)))[0]
                          for n, bits in numbers.items()})


def conds(quest):
    return quest.given + quest.done + quest.steps


class TableTests(unittest.TestCase):
    def test_shape(self):
        keys = [q.key for q in quests.QUESTS]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len({q.name for q in quests.QUESTS}), len(keys))
        for q in quests.QUESTS:
            with self.subTest(q.key):
                self.assertTrue(q.name and q.area and q.ended)
                self.assertTrue(q.done or q.reward, "nothing ends it")
                self.assertEqual(bool(q.told), bool(q.given), "an open quest's words go with what gives it")
                self.assertIn(q.confidence, (HIGH, MEDIUM))
                self.assertTrue(q.ours or q.sites, "the game's quests name the rewards they were read from")
                self.assertTrue(set(q.steps) <= set(q.given) | set(q.done) or not q.steps)
                for text in (q.name, q.area, q.ended, q.told):
                    self.assertEqual(text, " ".join(text.split()))
                if q.reward and not q.done:
                    self.assertEqual(q.confidence, MEDIUM, "a message alone is never sure")

    def test_no_flag_means_two_things(self):
        """A flag belongs to one quest; a number's stage may end one errand and begin the next."""
        seen = {}
        for q in quests.QUESTS:
            for cond in set(conds(q)):
                if cond[0] == "flag":
                    self.assertNotIn(cond[1], seen, f"{q.key} and {seen.get(cond[1])} share flag {cond[1]}")
                    seen[cond[1]] = q.key
        for q in quests.QUESTS:  # (and within a quest, what gives it never ends it)
            self.assertFalse(set(q.given) & set(q.done), q.key)

    def test_whose_flags(self):
        for q in quests.QUESTS:
            for cond in conds(q):
                if cond[0] == "flag":
                    self.assertTrue(0 <= cond[1] < game.FLAG_COUNT)
                    self.assertEqual(cond[1] >= FIRST_OURS, q.ours and q.key not in OF_BOTH, f"{q.key}: flag {cond[1]}")
                elif cond[0] == "bit":  # (an area layout's packed flag: test_layout_bits)
                    # (or the messengers', whose letters end one of the game's errands: test_messengers)
                    self.assertTrue((q.ours or cond[1] == messengers.WORD) and 0 <= cond[2] < 16)
                else:
                    self.assertTrue(0 <= cond[1] < journal.NUMBERS[0], "one of the game's own numbers")
                    self.assertFalse(q.ours)

    def test_layout_bits(self):
        """A quest's packed flag is the one its area layout names (areas/sl), so a layout edit that moves it
        can't leave the Journal reading another flag."""
        folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "areas", "sl")
        named = {}
        for path in glob.glob(os.path.join(folder, "*.json")):
            with open(path, encoding="utf-8") as f:
                for name, at in json.load(f).get("flags", {}).items():
                    if isinstance(at, dict):
                        named[at["number"], at["bit"]] = name
        by = quests.BY_KEY
        self.assertEqual([named[c[1:]] for c in by["isles-road"].given + by["isles-road"].done],
                         ["Asked about Toma", "At the lamps", "Reached the fall"])
        self.assertEqual([named[c[1:]] for c in by["isles-toma"].given + by["isles-toma"].done],
                         ["Asked about Toma", "Found Toma", "Told Hadra", "Knows he's dead", "Won't believe it"])
        self.assertEqual([named[c[1:]] for c, _text in by["isles-toma"].turns], ["Knows he's dead", "Won't believe it", "Toma dead", "Hadra dead"])
        self.assertEqual([named[c[1:]] for c, _text in by["isles-toma"].ends], ["Hadra dead"])
        seen = with_flags("Asked about Toma", "Found Toma")
        self.assertEqual(quests.status(by["isles-toma"], seen), OPEN)
        self.assertEqual(quests.status(by["isles-toma"], with_flags("Asked about Toma", "Told Hadra")), FINISHED)
        self.assertIsNone(quests.status(by["isles-road"], with_flags("At the stones")))
        # Killed, he isn't told of as alive, whatever his sister has heard (issue 1491).
        for told, words in ((("Told Hadra", "Hadra dead"), "she was killed there"), (("Hadra dead", "Found Toma"), "never learned"),
                            (("Told Hadra",), "Toma is alive"), (("Told Hadra", "Toma dead"), "he was killed there"),
                            (("Knows he's dead", "Toma dead"), "You brought Hadra"),
                            (("Won't believe it", "Toma dead"), "won't believe it")):
            open_, finished = quests.listing(with_flags("Asked about Toma", *told))
            ended, = [q.ended for q in finished if q.key == "isles-toma"]
            self.assertIn(words, ended)

    def named_bits(self, files="*.json"):
        """{(number, bit): the name the layouts FILES give it}."""
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        named = {}
        for path in glob.glob(os.path.join(root, "areas", "sl", files)):
            with open(path, encoding="utf-8") as f:
                for name, at in json.load(f).get("flags", {}).items():
                    if isinstance(at, dict):
                        named[at["number"], at["bit"]] = name
        return named

    def check_bits(self, area, named, want):
        ours = {q.key: q for q in quests.SL_QUESTS if q.area == area}
        self.assertEqual(ours.keys(), want.keys())
        for key, conds in want.items():
            self.assertEqual(tuple([named[c[1:]] for c in part]
                                   for part in (ours[key].given, ours[key].steps, ours[key].done)), conds, key)

    def test_staged_isles_bits(self):
        """The later acts' quests read the flags their layouts name (areas/sl)."""
        self.check_bits(quests.ISLES, self.named_bits(), {
            "isles-raiders": (["Hired"], [], ["Raid fought"]),
            "isles-pens": (["Heard the raider", "Know the word", "Saw the pens"], [], ["Pens freed"]),
            "isles-heir": (["Plea heard", "Flower wanted", "Flower cut", "Cure brewed"],
                           ["Flower wanted", "Flower cut", "Cure brewed"], ["Heir cured"]),
            "isles-chief": (["Kivssan spoke", "Tribe gathered"], [], ["Dirssa unmasked"]),
            "isles-patriarch": (["Hall called"], [], ["Patriarch unmasked"]),
            "isles-faces": (["Signet given", "Relic given"], ["Signet given", "Relic given"], ["Door opened"]),
            "isles-flower": (["Flower wanted"], [], ["Flower cut"]),
            "isles-cove": (["Cove asked"], [], ["Chief paid", "Cove cleared"]),
            "isles-helm": (["Helm asked", "Earth taken", "Water taken", "Wind taken", "Fire taken"],
                           ["Earth taken", "Water taken", "Wind taken", "Fire taken"], ["Helm enchanted"]),
            "isles-judge": (["Judge seen"], [], ["Judge dead"]),
            "isles-toma-cure": ([], [], ["Toma cured"]),
            "isles-hunter": ([], [], ["Third measure"]),
            "isles-peace": ([], [], ["Pact"]),
            "isles-ruler": (["Door opened", "Mirror passed", "Device taken"], ["Mirror passed", "Device taken"], ["Ruler fallen"]),
        })
        # The other endings: a quest whose giver or subject was killed (issues 1485, 1492, 1493).
        named = self.named_bits()
        ends = {q.key: [named[c[1:]] for c, _ in q.ends] for q in quests.SL_QUESTS if q.area == quests.ISLES and q.ends}
        self.assertEqual(ends, {"isles-raiders": ["Pens freed"], "isles-pens": ["Young dead"], "isles-heir": ["Heir dead", "Druid dead"],
                                "isles-flower": ["Bloom taken", "Druid dead"], "isles-cove": ["Giants fought"],
                                "isles-helm": ["Druid dead", "Boy dead"], "isles-judge": ["Judge spared"]})

    def test_the_boy_can_be_cured_after_his_mother_dies(self):
        """He drinks the cure at his bed, from the party's hand: her death ends nothing (issue 1528)."""
        heir = next(q for q in quests.SL_QUESTS if q.key == "isles-heir")
        self.assertEqual(quests.status(heir, with_flags("Plea heard", "Matriarch dead")), OPEN)
        self.assertNotIn("other", heir.told)
        self.assertEqual(quests.ended(heir, with_flags("Plea heard", "Matriarch dead", "Heir cured")), heir.ended)

    def test_other_endings(self):
        """A killed giver finishes the quest with its own words; a done condition still wins (issue 1492)."""
        by = {q.key: q for q in quests.SL_QUESTS}
        flower = by["isles-flower"]
        taken = with_flags("Bloom taken", "Flower wanted")
        self.assertEqual(quests.status(flower, taken), FINISHED)
        self.assertEqual(quests.ended(flower, taken), "The old gardener died, so you cut the healers' flower yourselves.")
        cut = with_flags("Flower cut", "Druid dead", "Flower wanted")  # cut by the gardener, then the Druid killed
        self.assertEqual(quests.ended(flower, cut), flower.ended)
        rows, _, finished = quests.rows(taken, wanted="gardener died")
        self.assertEqual(finished, 1)
        self.assertIn(("reward", quests.ended(flower, taken)), rows)

    def test_the_judge_given_the_staff_back_or_killed(self):
        """Open once the party has read the lid. The staff given back finishes it with words of its own, and the judge
        killed after that has the last word."""
        judge = next(q for q in quests.SL_QUESTS if q.key == "isles-judge")
        seen, spared, dead, fought, woken = ("Judge " + word for word in ("seen", "spared", "dead", "fought", "woken"))
        words = lambda *flags: (quests.status(judge, with_flags(*flags)), quests.ended(judge, with_flags(*flags)))
        self.assertIsNone(quests.status(judge, with_flags()))
        for flags in ((seen,), (seen, woken), (seen, woken, fought)):  # (woken, and fought but not beaten)
            self.assertEqual(quests.status(judge, with_flags(*flags)), OPEN)
        self.assertEqual(words(seen, spared), (FINISHED, judge.ends[0][1]))
        for flags in ((seen, woken, fought, dead), (seen, spared, woken, fought, dead)):
            self.assertEqual(words(*flags), (FINISHED, judge.ended))

    def test_the_cove_once_the_giants_are_fought(self):
        """Nobody pays for the cove, or asks for it, once the party fights the giants (the chief killed first,
        2026-12-24: the quest stayed open for ever); a cove cleared before or after still counts."""
        cove = next(q for q in quests.SL_QUESTS if q.key == "isles-cove")
        fought = with_flags("Cove asked", "Giants fought")
        self.assertEqual(quests.status(cove, with_flags("Cove asked")), OPEN)
        self.assertEqual((quests.status(cove, fought), quests.ended(cove, fought)), (FINISHED, cove.ends[0][1]))
        self.assertEqual(quests.ended(cove, with_flags("Cove asked", "Giants fought", "Cove cleared")), cove.ended)

    def test_draj_bits(self):
        """Draj's quests read the flags its layouts name (areas/sl/draj-*.json)."""
        self.check_bits(quests.DRAJ, self.named_bits("draj-*.json"), {
            "draj-ylakez": (["News"], [], ["Met Ylakez"]),
            "draj-basin": (["Sickness known", "Passage shown", "Met Chimali"], ["Passage shown", "Met Chimali"], ["Basin done"]),
            "draj-golem": (["Golem broken"], [], ["Heart forged"]),
            "draj-home": (["Basin done"], [], ["Serf home"]),
            "draj-grain": (["Grain asked", "Tally"], ["Tally"], ["Grain opened", "Balint paid"]),
            "draj-pen": (["Met Xicotencatl"], [], ["Pen freed"]),
            "draj-old-pens": (["Pens passed", "Pens key"], ["Pens key"], ["Old pens freed"]),
            "draj-captives": ([], [], ["Captives freed"]),
            "draj-tsalaxa": (["Met Ydris"], [], ["Tunnel", "House hostile", "Ydris dead", "Ydris refused"]),
            "draj-count": (["Met Kalkin"], [], ["Izel has letter", "Pehtucl has letter", "Count dead"]),
            "draj-braxat": (["Heard of braxat"], [], ["Braxat beaten", "Braxat gone"]),
            "draj-well": (["Caravan told", "Road met"], [], ["Road beaten"]),
            "draj-jaguar": (["Jaguar told"], [], ["Hunt over"]),
            "draj-silk": (["Knots known", "Knots found", "Silk shown"], [],
                          ["Bodies left", "Bodies refused", "Back door opened", "Silk warned", "Silk seized"]),
            "draj-green-test": (["Test asked"], [], ["Test over"]),
            "draj-chimali": (["Test over"], [], ["Secret kept"]),
        })
        # The other endings: whoever the quest hangs on was killed (issue 1489).
        named = self.named_bits("draj-*.json")
        ends = {q.key: ["+".join(named[c[1:]] for c in (part[1:] if part[0] == "all" else (part,))) for part, _ in q.ends] for q in quests.SL_QUESTS if q.area == quests.DRAJ and q.ends}
        self.assertEqual(ends, {"draj-ylakez": ["Ylakez dead"], "draj-golem": ["Smith dead"], "draj-home": ["Serf dead"],
                                "draj-pen": ["Pen hurt"], "draj-old-pens": ["Cell hurt"],
                                "draj-green-test": ["Field burnt+Alliance gone", "Alliance gone"],
                                "draj-chimali": ["Test over+Alliance gone"],
                                 "draj-silk": ["Citlali dead"],
                                "draj-jaguar": ["Ular gone"]})

    def shown(self, *flags):
        """({quest: what it says} of the open quests, the same of the finished ones) with these flags of the maps' set."""
        open_, finished = quests.listing(with_flags(*flags))
        return {q.key: q.told for q in open_}, {q.key: q.ended for q in finished}

    def test_notakus_errands_are_named_once_he_has_told_them(self):
        """Before the talk the page only says that he has one."""
        for key, stage, taken, wanted in (("notaku-bloom", 2, 199, "a terror bloom"),
                                          ("notaku-stinger", 4, 579, "a mastyrial's stinger")):
            with self.subTest(quest=key):
                told = lambda *flags: {q.key: q.told for q in quests.listing(state(*flags, numbers={96: stage}))[0]}[key]
                self.assertNotIn(wanted, told())
                self.assertIn(wanted, told(taken))

    def test_the_alliance_gone_at_each_stage_of_the_green_test(self):
        """Gone before the test, nobody held it; after Ohtli's spell nobody judged him. The spell quest comes only after the verdict."""
        stages = "Test asked", "Field burnt", "Fight won", "Test over"
        for stage, green, spell in ((0, "Nobody's left to hold", None), (1, "Nobody's left to hold", None),
                                    (2, "nobody ever judged him", None), (3, "nobody ever judged him", None),
                                    (4, "Cocoton killed him", "Chimali is gone with it")):
            with self.subTest(stage=stage):
                _, found = self.shown("Alliance gone", *stages[:stage])
                self.assertIn(green, found["draj-green-test"])
                if spell:
                    self.assertIn(spell, found["draj-chimali"])
                else:
                    self.assertNotIn("draj-chimali", found)

    def test_who_left_the_jaguars_cage(self):
        """Ular's flight says nothing of the cage: only the jaguar's own does."""
        for flags, let_out, ran in ((("Ular gone",), False, True), (("Cage empty",), True, False),
                                    (("Ular gone", "Cage empty"), True, True)):
            with self.subTest(flags=flags):
                said = self.shown("Jaguar told", "Jaguar caged", "Hunt over", *flags)[1]["draj-jaguar"]
                self.assertEqual(("You let the white jaguar out" in said, "ran from you" in said), (let_out, ran))
                self.assertNotIn("empty", said)

    def test_the_silk_quest_says_what_is_left_to_do(self):
        """The hem, sold or shown, the killers, the bodies: it is open until they lie at the door (issues 1787, 1788)."""
        heard = "Met Citlali", "Knots known"
        night = *heard, "Knots found", "Silk shown", "Killers come", "Silk night won"
        carried = *night, "Robe given", "Bodies taken"
        for flags, words in ((heard, "She thinks House Tsalaxa robbed her"), ((*heard, "Knots found", "Hem"), "You cut a hem"),
                             ((*heard, "Knots found", "Silence sold"), "paid you to keep quiet"),
                             ((*heard, "Knots found", "Silence sold", "Back door agreed"), "crates moved"),
                             (night[:4], "alone in her store"), (night[:5], "come to her store at night"),
                             (night, "Talk to Citlali"), ((*carried, "Silk settled"), "bodies left at its door")):
            with self.subTest(flags=flags):
                open_, finished = self.shown(*flags)
                self.assertIn(words, open_["draj-silk"])
                self.assertNotIn("draj-silk", finished)
        self.assertIn("you laid their bodies", self.shown(*carried[1:], "Bodies left", "Silk settled")[1]["draj-silk"])
        self.assertIn("draj-silk", self.shown(*carried[1:7], "Silk settled", "Bodies refused")[1])
        self.assertEqual(quests.BY_KEY["draj-silk"].steps, ())
        # Nobody comes for the crates once the house is an enemy or Ydris is dead: no pay is promised (Codex's 4.1).
        for lost in ("House hostile", "Ydris dead"):
            said = self.shown(*heard, "Knots found", "Silence sold", "Back door agreed", lost)[0]["draj-silk"]
            self.assertIn("won't pay you any more", said)
            self.assertNotIn("4,000", said)

    def test_our_quests_use_the_modules_flags(self):
        by = quests.BY_KEY
        self.assertEqual((by["shipment"].given, by["shipment"].done), ((F(semyon.TOLD),), (B(*semyon.PAID),)))
        self.assertEqual([cond for cond, _ in by["shipment"].stages], [F(semyon.FOUND)])
        self.assertEqual([cond for cond, _ in by["shipment"].ends],
                         [All(F(semyon.TOLD), F(semyon.DIED)), All(F(semyon.TOLD), F(semyon.ESCAPED))])
        self.assertEqual((by["champions"].given, by["champions"].done), ((F(champions.KING),), (F(champions.FOUGHT),)))
        self.assertEqual(by["proper-meal"].done, (F(vulture.EATEN),))
        self.assertEqual(by["arena-ring"].done, (F(ring.XP_GIVEN),))

    def test_left_out_is_not_in(self):
        used = {site for q in quests.QUESTS for site in q.sites}
        self.assertFalse(used & set(quests.LEFT_OUT))
        for site in used | set(quests.LEFT_OUT):
            self.assertIn(site[0], set(quests.SCRIPT_REGIONS) | {6, 62, 91, 92, 125}, site)


class LogicTests(unittest.TestCase):
    def test_the_crate_waits_for_semyon(self):
        """Open until he has heard of the weapon, and over if there is nobody left to tell."""
        crate = quests.BY_KEY["shipment"]
        self.assertEqual(quests.status(crate, state(semyon.TOLD)), OPEN)
        self.assertEqual(quests.status(crate, state(semyon.TOLD, semyon.FOUND)), OPEN)
        self.assertIn("Semyon doesn't know", quests.listing(state(semyon.TOLD, semyon.FOUND))[0][0].told)
        for gone, words in ((semyon.DIED, "Semyon died"), (semyon.ESCAPED, "left the pens")):
            self.assertIsNone(quests.status(crate, state(gone)))  # (his tip never heard)
            for found in ((), (semyon.FOUND,)):
                self.assertEqual(quests.status(crate, state(semyon.TOLD, gone, *found)), FINISHED)
                self.assertIn(words, quests.ended(crate, state(semyon.TOLD, gone, *found)))
        word, bit = semyon.PAID
        paid = state(semyon.TOLD, semyon.FOUND, semyon.DIED, numbers={word: 1 << bit})  # (told, and dead after)
        self.assertIn("Semyon was told", quests.ended(crate, paid))

    def test_mirlons_escape(self):
        """Its words by what he has been told and what the party has seen; each bit is mirlon.py's."""
        q = quests.BY_KEY["mirlon"]

        def says(*flags, bits=()):
            numbers = {}
            for word, bit in bits:
                numbers[word] = numbers.get(word, 0) | 1 << bit
            s = state(*flags, numbers=numbers)
            open_, finished = quests.listing(s)
            if q.key in [x.key for x in finished]:
                return quests.ended(q, s)
            return next((x.told for x in open_ if x.key == q.key), None)

        self.assertIsNone(says(503, mirlon.OFFERED))  # (never talked of escape)
        self.assertIn("needs money", says(mirlon.ESCAPE_TALK))
        gem = mirlon.ESCAPE_TALK, mirlon.GEM_GIVEN, mirlon.OFFERED
        # (a check not made yet, or failed, gives nothing away)
        for bits in ((), (mirlon.HEARD,), (mirlon.HEARD, mirlon.ROLLED), (mirlon.HEARD, mirlon.LET_IN)):
            self.assertEqual(says(*gem, bits=bits), "Mirlon has the gem. His patron in the city bribed the guard captain.")
        self.assertIn("doesn't know it yet", says(*gem, bits=(mirlon.HEARD, mirlon.ROLLED, mirlon.KNOWS)))
        self.assertIn("learned that Pehtucl", says(*gem, 503, bits=(mirlon.KNOWS, mirlon.MOURNED, mirlon.MET)))
        self.assertNotIn("Pehtucl", says(*gem[:2], bits=(mirlon.MOURNED,)))  # (his name never heard)
        self.assertIn("patron was Pehtucl", says(*gem, 503, bits=(mirlon.MET,)))
        for given in gem[:2]:
            self.assertIn("without Mirlon", says(given, 503))

    def test_given_then_done(self):
        gilal = quests.BY_KEY["gilal"]
        self.assertIsNone(quests.status(gilal, state()))
        self.assertEqual(quests.status(gilal, state(527)), OPEN)
        self.assertEqual(quests.status(gilal, state(528)), FINISHED)  # (the game clears 527 then)
        self.assertEqual(quests.status(gilal, state(527, 528)), FINISHED)
        self.assertIsNone(quests.status(gilal, None))

    def test_done_only_is_not_listed_before(self):
        self.assertEqual(quests.listing(state()), ([], []))
        open_, finished = quests.listing(state(26, 503))
        self.assertEqual(([q.key for q in open_], [q.key for q in finished]), ([], ["bound-prisoner", "escape"]))

    def test_numbers(self):
        keys = lambda s: tuple([q.key for q in part] for part in quests.listing(s))
        self.assertEqual(keys(state(581, numbers={96: 1})), (["notaku-delivery"], []))
        self.assertEqual(keys(state(numbers={96: 2})), (["notaku-bloom"], ["notaku-delivery"]))
        self.assertEqual(keys(state(numbers={96: 4})), (["notaku-stinger"], ["notaku-delivery", "notaku-bloom"]))
        self.assertEqual(keys(state(numbers={96: 6})), ([], ["notaku-delivery", "notaku-bloom", "notaku-stinger"]))
        self.assertEqual(keys(state(581)), (["notaku-delivery"], []))  # (the numbers not read: the flag still tells)
        self.assertEqual(keys(state(numbers={37: 3})), ([], ["katti"]))
        self.assertEqual(keys(state(numbers={37: 2})), ([], []))

    def test_steps(self):
        temple = quests.BY_KEY["temple"]
        self.assertEqual((quests.status(temple, state(616)), quests.progress(temple, state(616))), (OPEN, "1 of 3"))
        self.assertEqual(quests.progress(temple, state(616, 596)), "2 of 3")
        self.assertEqual(quests.status(temple, state(616, 595, 596, 597)), FINISHED)
        self.assertEqual(quests.progress(quests.BY_KEY["gilal"], state(527)), "")
        # one step: "0 of 1" said no more than that the quest is open
        one = quests.BY_KEY["temple"]._replace(steps=temple.steps[:1])
        self.assertEqual((quests.progress(one, state(616)), quests.progress_line(one, state(616))), ("", ""))

    def test_rewards(self):
        self.assertEqual(quests.reward_of(EACH.format(3000), 8), (8, 3000, True))
        self.assertEqual(quests.reward_of(ONE.format(500), 40), (40, 500, False))
        self.assertEqual(quests.reward_of("Each party member  receives 5,000 experience points.", None), (None, 5000, True))
        self.assertIsNone(quests.reward_of("The door is locked.", 8))
        self.assertIsNone(quests.reward_of("Congratulations! The party gains 4,000 exp!", 8))  # (not the routine's)
        captives, lever = quests.BY_KEY["captives"], quests.BY_KEY["drain-lever"]
        self.assertEqual(quests.status(captives, state(), [(8, 3000, True)]), FINISHED)
        self.assertEqual(quests.status(captives, None, [(8, 3000, True)]), FINISHED)
        for other in ((9, 3000, True), (8, 3000, False), (8, 1000, True), (None, 3000, True)):
            self.assertIsNone(quests.status(captives, state(), [other]), other)
        self.assertEqual(quests.status(lever, state(), [(40, 500, False)]), FINISHED)
        self.assertIsNone(quests.status(lever, state(), [(40, 500, True)]))
        kalinin = quests.BY_KEY["kalinin"]  # (its flag is cleared at the last battle: the reward still tells)
        self.assertEqual(quests.status(kalinin, state(268)), FINISHED)
        self.assertEqual(quests.status(kalinin, state(), [(8, 1000, True)]), FINISHED)

    def test_rewards_of_entries(self):
        entries = [journal.Entry(1, 0, journal.TALK, 10, 8, text=EACH.format(3000)),
                   journal.Entry(2, 1, journal.REWARD, 20, 8, text=EACH.format(3000)),
                   journal.Entry(3, 2, journal.REWARD, 30, 40, text="Congratulations! The party gains 4,000 exp!"),
                   journal.Entry(4, 3, journal.REWARD, 40, None, text=ONE.format(50))]
        self.assertEqual(quests.rewards_of(entries), [(8, 3000, True), (None, 50, False)])

    def test_rows_keep_spoilers_out(self):
        made, open_, finished = quests.rows(state(527, 26, 616))
        text = "\n".join(line for _kind, line in made)
        self.assertEqual((open_, finished), (2, 1))
        self.assertEqual(made[0], ("day", "Open (2)"))
        self.assertIn(("day", "Finished (1)"), made)
        self.assertIn(("speaker", "Gilal's pain - The slave pens"), made)
        self.assertIn(("text", quests.BY_KEY["gilal"].told), made)
        self.assertIn(("reply", "  Done so far: 1 of 3"), made)
        self.assertIn(("reward", quests.BY_KEY["bound-prisoner"].ended), made)
        for q in quests.QUESTS:  # (nothing of how an open quest ends, nothing of a quest not met)
            if q.key != "bound-prisoner":
                self.assertNotIn(q.ended, text, q.key)
            if q.key not in ("gilal", "temple", "bound-prisoner"):
                self.assertNotIn(q.name, text)
        self.assertEqual(quests.rows(state()), ([], 0, 0))
        self.assertEqual(quests.rows(None, note="Not read.")[0], [("note", "Not read."), ("gap", "")])

    def test_words_wanted(self):
        made, open_, finished = quests.rows(state(527, 26, 616), wanted="GILAL")
        self.assertEqual((open_, finished), (1, 0))
        self.assertNotIn("Finished", "\n".join(line for _k, line in made))
        self.assertEqual(quests.rows(state(527, 26), wanted="dinos")[1:], (0, 0))  # (how it ends isn't searched while open)
        self.assertEqual(quests.rows(state(528), wanted="dinos")[1:], (0, 1))
        self.assertEqual(quests.rows(state(527, 26), wanted="arena")[1:], (0, 1))

    def test_count_text(self):
        self.assertEqual(quests.count_text(0, 0), "No quests yet")
        self.assertEqual(quests.count_text(2, 5), "2 open, 5 finished")


class Guest:
    def __init__(self):
        self.mem = bytearray(0x30000)

    def read(self, addr, size):
        return bytes(self.mem[addr:addr + size])


class ReadingTests(unittest.TestCase):
    """The flags and numbers in the game's memory, at their live far pointers (game.flags_pointer)."""

    def game(self):
        return SimpleNamespace(guest=Guest(), ds=0x1000, load_seg=0x100 - game.MONEY_SEG)  # (the live pointers at 1000h)

    def test_read(self):
        gd = self.game()
        self.assertIsNone(quests.read_state(gd))  # (the flags' pointer null)
        struct.pack_into("<HH", gd.guest.mem, 0x1000 + game.LIVE_FLAGS, 0x0010, 0x1800)
        flags = 0x1800 * 16 + 0x10
        gd.guest.mem[flags + 528 // 8] |= 1 << (528 % 8)
        gd.guest.mem[flags + 807 // 8] |= 1 << (807 % 8)
        gd.guest.mem[flags + quests.FLAG_BYTES] = 0xFF  # (past the flags: not read)
        read = quests.read_state(gd)
        self.assertTrue(read.flag(528) and read.flag(807))
        self.assertFalse(read.flag(527) or read.flag(808) or read.flag(-1))
        self.assertIsNone(read.number(96))  # (the numbers' pointer null: not read)
        self.assertFalse(read.holds(N(96, 0)))
        struct.pack_into("<HH", gd.guest.mem, 0x1000 + game.LIVE_NUMBERS, 0x0040, 0x2000)
        struct.pack_into("<h", gd.guest.mem, 0x2000 * 16 + 0x40 + 96 * 2, 4)
        read = quests.read_state(gd)
        self.assertEqual((read.number(96), read.number(95), read.number(200)), (4, 0, 0))
        self.assertTrue(read.holds(N(96, 4)) and read.holds(F(528)) and not read.holds(N(96, 5)))
        # The scripts' long numbers follow the 200, a half each, once they have their place.
        struct.pack_into("<HH", gd.guest.mem, 0x1000 + game.LIVE_LONGS, 0x0020, 0x2800)
        struct.pack_into("<I", gd.guest.mem, 0x2800 * 16 + 0x20 + 7 * 4, 0x80010002)
        read = quests.read_state(gd)
        self.assertEqual([read.number(n) for n in (96, 213, 214, 215, 216, 240)], [4, 0, 2, -0x7FFF, 0, None])
        self.assertTrue(read.holds(quests.B(215, 15)) and not read.holds(quests.B(214, 15)))

    def test_the_dice_log_keeps_its_last_reading(self):
        gd = self.game()
        log = SimpleNamespace(game=gd, quest_state=None)
        dicelog.DiceLog._quest_look(log)
        self.assertIsNone(log.quest_state)
        struct.pack_into("<HH", gd.guest.mem, 0x1000 + game.LIVE_FLAGS, 0x0010, 0x1800)
        gd.guest.mem[0x18010 + 26 // 8] |= 1 << (26 % 8)
        dicelog.DiceLog._quest_look(log)
        self.assertTrue(log.quest_state.flag(26))
        struct.pack_into("<HH", gd.guest.mem, 0x1000 + game.LIVE_FLAGS, 0, 0)  # (null again: in the arena)
        dicelog.DiceLog._quest_look(log)
        self.assertTrue(log.quest_state.flag(26))
        log.journal, log.rand_addr = None, 1  # (the game gone: the next one's flags are read afresh)
        dicelog.DiceLog.detach(log)
        self.assertIsNone(log.quest_state)

    def test_readings_compare(self):
        self.assertEqual(state(26), state(26))
        self.assertNotEqual(state(26), state(27))
        self.assertNotEqual(state(26), state(26, numbers={}))
        self.assertEqual(len({state(26), state(26)}), 1)

    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            path = quests.snapshot_path(os.path.join(folder, "Journal", "journal.jsonl"))
            self.assertEqual(path, os.path.join(folder, "Journal", "quests.json"))
            self.assertIsNone(quests.load_snapshot(path))
            reading = state(26, 528, numbers={96: 2})
            self.assertTrue(quests.save_snapshot(path, 17, reading))
            self.assertEqual(quests.load_snapshot(path), (17, reading, quests.SL))
            with patch.object(gff, "replace_retried", side_effect=OSError("disk failure")):
                self.assertFalse(quests.save_snapshot(path, 0, state(26)))
            self.assertEqual(quests.load_snapshot(path), (17, reading, quests.SL))
            self.assertTrue(quests.save_snapshot(path, 0, state(26)))
            head, read, _ = quests.load_snapshot(path)
            self.assertEqual((head, read.flag(26), read.number(96)), (0, True, None))
            for broken in ("", "[]", '{"head": -1, "flags": ""}', '{"head": 1, "flags": "zz"}', '{"head": true, "flags": ""}'):
                with open(path, "w") as f:
                    f.write(broken)
                self.assertIsNone(quests.load_snapshot(path), broken)
            self.assertFalse(quests.save_snapshot(os.path.join(path, "under", "a-file"), 1, reading))


# The test saves made in the sewers, past the slave pens' grate (playtest/saves/README.md).
ESCAPED = {"sewers-entry", "sewers-worshipper", "temple-gate", "warren-gate", "temple-open", "mikquetzl-dead",
           "daughter-freed", "skull-temple-attack", "temple-saved"}


class SaveTests(unittest.TestCase):
    """The test saves (playtest/saves): each gives a reading, and its quests are the pens' and the
    arena's (and the sewers', in a save past the grate), as far as its README tells."""

    def reading(self, name):
        with open(os.path.join(SAVES, name, "SAVE01.SAV"), "rb") as f:
            return quests.save_state(gff.read_gff(f.read()))

    def keys(self, name):
        return tuple([q.key for q in part] for part in quests.listing(self.reading(name)))

    def test_every_save_reads(self):
        names = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(SAVES, "*", "SAVE01.SAV")))
        self.assertGreaterEqual(len(names), 15)
        for name in names:
            with self.subTest(name):
                read = self.reading(name)
                self.assertEqual((len(read.flags), len(read.numbers)), (101, 480))
                self.assertEqual(read.number(96), 0)  # (none has left Draj: Notaku not met)
                if name.startswith("ravager-"):  # (its own game's numbers: SL's table would misread them)
                    continue
                for part in quests.listing(read):
                    for q in part:
                        self.assertIn(q.area, (quests.ARENA, quests.PENS)
                                      + ((quests.SEWERS,) if name in ESCAPED else ()), q.key)
                if name in ESCAPED:  # (down the grate: the escape finished)
                    self.assertIn("escape", self.keys(name)[1])
                else:
                    self.assertNotIn("escape", self.keys(name)[1])

    def test_just_out_of_the_arena(self):
        for name in ("pens-after-arena", "pens-kurzak-door", "pens-fire-count4", "pens-new-chest"):
            self.assertEqual(self.keys(name), ([], []), name)

    def test_after_scar(self):
        read = self.reading("pens-after-scar")
        self.assertTrue(read.flag(19) and read.flag(champions.KING) and not read.flag(champions.FOUGHT))
        self.assertEqual(self.keys("pens-after-scar"), (["champions"], []))

    def test_the_shipment(self):
        self.assertEqual(self.keys("pens-thornwall-rack"), (["shipment"], []))
        open_, finished = self.keys("semyon-rack-user")
        self.assertEqual(open_, ["shipment"])
        self.assertEqual(finished, ["bound-prisoner", "semyon-alliance", "arena-ring", "gilal", "pens-door-east", "pens-door-west", "water-pot"])

    def test_by_the_grate(self):
        open_, finished = self.keys("grate-user")
        self.assertEqual(open_, ["shipment"])
        self.assertTrue({"gilal", "pens-door-west", "champions", "proper-meal"} <= set(finished))

    def test_a_save_without_its_flags(self):
        self.assertIsNone(quests.save_state({}))
        self.assertIsNone(quests.save_state({quests.SAVE_FLAGS: b"\x04"}).number(1))  # (no numbers chunk)
        self.assertTrue(quests.save_state({quests.SAVE_FLAGS: b"\x04"}).flag(2))


@unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
class ScriptTests(unittest.TestCase):
    """The table against the game's scripts."""

    @classmethod
    def setUpClass(cls):
        cls.flags = questdraft.load(GPLDATA)
        cls.routine = {(s.script[1], s.at): s for s in cls.flags.sites()}
        cls.direct = {(s.script[1], s.at): s for s in cls.flags.direct_sites()}
        cls.game_quests = [q for q in quests.QUESTS if not q.ours]

    def site(self, at):
        return self.routine.get(at) or self.direct[at]

    def test_what_the_research_counted(self):
        sites = self.flags.sites()
        self.assertEqual((len(sites), len({s.script for s in sites}), sum(s.xp or 0 for s in sites)), (57, 40, 78510))
        self.assertTrue(all(s.script[0] == "GPL " for s in sites))
        self.assertEqual(len(self.direct), 34)
        self.assertEqual(self.flags.scratch(), [5, 8, 9, 11, 13, 70, 316, 317, 318, 319, 320])

    def test_every_reward_is_in_a_quest_or_left_out(self):
        used = {}
        for q in self.game_quests:
            for at in q.sites:
                self.assertTrue(at in self.routine or at in self.direct, f"{q.key}: no reward at {at}")
                self.assertNotIn(at, used, f"{q.key} and {used.get(at)}")
                used[at] = q.key
        self.assertEqual(set(self.routine) - set(used), set(quests.LEFT_OUT))
        self.assertEqual(len(set(self.routine) & set(used)), 51)

    def near(self, q, cond):
        """COND is made true within questdraft.NEAR commands of one of the quest's rewards."""
        for at in q.sites:
            site = self.site(at)
            if cond[0] == "flag" and any(u.flag == cond[1] and u.value != 0 for u in site.near):
                return True
            if cond[0] == "number" and any(n == cond[1] and value >= cond[2] for n, value, _at in site.numbers):
                return True
        return False

    def in_script(self, q, cond):
        """COND is made true somewhere in a script of one of the quest's rewards."""
        scripts = {("GPL ", at[0]) for at in q.sites}
        if cond[0] == "flag":
            return any(u.script in scripts for u in self.flags.set_in(cond[1]))
        return any(key in scripts and value is not None and value >= cond[2]
                   for key, _at, value in self.flags.number_sets(cond[1]))

    def test_done_is_set_by_the_reward(self):
        for q in self.game_quests:
            for cond in q.done:
                if cond[0] == "bit":  # (set by the Loader's own scripts: test_messengers.test_a_letter_read_ends_the_errand)
                    continue
                with self.subTest(q.key, cond=cond):
                    if q.confidence == HIGH:
                        self.assertTrue(self.near(q, cond), "not beside a reward of its script")
                    else:
                        self.assertTrue(self.in_script(q, cond), "not set in a script of its rewards")
                    if cond[0] == "flag" and not q.reward:
                        self.assertEqual(self.flags.cleared_in(cond[1]), [], "a script clears it")
            if q.confidence == MEDIUM and q.done:  # (what could be HIGH is)
                self.assertFalse(all(self.near(q, cond) for cond in q.done) and not q.reward
                                 and q.key not in ("notaku-bloom", "notaku-stinger"), q.key)

    def test_given_is_set_by_the_game(self):
        for q in self.game_quests:
            for cond in q.given + q.steps:
                with self.subTest(q.key, cond=cond):
                    if cond[0] == "flag":
                        self.assertTrue(self.flags.set_in(cond[1]))
                    else:
                        self.assertTrue(any(value is not None and value >= cond[2]
                                            for _key, _at, value in self.flags.number_sets(cond[1])))

    def test_no_scratch_flag(self):
        scratch = set(self.flags.scratch())
        for q in self.game_quests:
            self.assertFalse(scratch & {c[1] for c in conds(q) if c[0] == "flag"}, q.key)

    def test_our_flags_are_not_the_games(self):
        for q in quests.QUESTS:
            if q.ours and q.key not in OF_BOTH:
                for cond in conds(q):
                    if cond[0] == "flag":
                        self.assertEqual(self.flags.uses.get(cond[1], []), [], f"{q.key}: the game uses flag {cond[1]}")

    def test_a_reward_told_by_its_message_is_like_no_other(self):
        self.assertEqual(set(quests.SCRIPT_REGIONS), {s.script[1] for s in self.flags.sites()})
        for q in self.game_quests:
            if q.reward is None:
                continue
            with self.subTest(q.key):
                own = [self.routine[at] for at in q.sites if at in self.routine]
                self.assertTrue(any(q.reward.xp in s.amounts and s.party == q.reward.party
                                    and set(quests.SCRIPT_REGIONS[s.script[1]]) & set(q.reward.regions) for s in own))
                for at, s in self.routine.items():
                    if at in q.sites or s.party != q.reward.party:
                        continue
                    if not set(quests.SCRIPT_REGIONS[s.script[1]]) & set(q.reward.regions):
                        continue
                    self.assertTrue(s.amounts and s.xp is not None, f"{at}: an amount not known, in its region")
                    self.assertNotIn(q.reward.xp, s.amounts, f"{at} gives the same in the same region")

    def test_the_regions_start_the_scripts(self):
        """Each script of SCRIPT_REGIONS is started by its regions' master scripts, itself or
        through one other script (a call, or a script set on an object or a place)."""
        starts = (0x14, 0x1B, 0x1C, 0x6D, 0x6E, 0x6F)

        def started(key):
            return {op.args[1][1] for op in gpl.walk(self.flags.ops.get(key, []))
                    if op.code in starts and op.args[1][0] == "n"}

        for script, regions in quests.SCRIPT_REGIONS.items():
            for region in regions:
                first = started(("MAS ", region))
                reach = first | {s for g in first for s in started(("GPL ", g))}
                self.assertIn(script, reach, f"region {region} doesn't start script {script}")

    def test_the_draft(self):
        with tempfile.TemporaryDirectory() as folder:
            out = os.path.join(folder, "draft.txt")
            self.assertEqual(questdraft.main([GPLDATA, "-o", out]), 0)
            with open(out, encoding="utf-8") as f:
                text = f.read()
        self.assertTrue(text.startswith("57 reward calls in 40 scripts, 78510 XP in all; 34 awards"))
        self.assertIn("=== GPL 139 at 331: 350 XP, each party member", text)
        self.assertIn("  beside it: flag 528 = 1 at 342", text)
        self.assertIn("=== GPL 12 at 428: 1000 or 500 XP, each party member", text)
        self.assertIn("  beside it: number 96 = 2 at 341", text)
        self.assertIn("=== GPL 62 at 5852: 20000 XP, each party member (the script itself gives it)", text)
        printed = io.StringIO()
        with redirect_stdout(printed):
            questdraft.main([GPLDATA, "--flag", "528", "--flag", "527"])
        self.assertIn("flag 528:\n  GPL 139 at 11: tested", printed.getvalue())
        self.assertIn("  GPL 140 at 2263: set to 1", printed.getvalue())
        printed = io.StringIO()
        with redirect_stdout(printed):
            questdraft.main([GPLDATA, "--script", "139"])
        self.assertEqual(printed.getvalue().count("=== "), 1)


class NoGameTextTests(unittest.TestCase):
    """The table is in the project's own words: with the game's scripts at hand, none of its
    lines is one of theirs."""

    @unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
    def test_no_line_is_the_games(self):
        with open(GPLDATA, "rb") as f:
            scripts, field_types = gpl.load_scripts(f.read())
        theirs = set()
        for data in scripts.values():
            for text in gpl.strings(gpl.decode(data, field_types)):
                said = " ".join(text.split()).casefold()
                if len(said) >= 20:
                    theirs.add(said)
        for q in quests.QUESTS:
            for ours in (q.told, q.ended):
                said = ours.casefold()
                self.assertFalse(any(line in said for line in theirs), f"{q.key}: {ours}")


try:
    import tkinter as tk
    from dsloader import launch, viewer
    from dsloader.layout import Layout
except ImportError:  # no tkinter in this Python
    viewer = None

LAYOUT = os.path.join(HERE, "layouts", "shattered_lands.json")


class Numbers:
    def __init__(self):
        self.value = 0

    def read(self):
        return self.value

    def write(self, head):
        self.value = head
        return True


@unittest.skipIf(viewer is None, "needs tkinter")
class TabTests(unittest.TestCase):
    """The quests on the Journal tab of a real Loader window (needs a display, else skipped)."""

    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("needs a display")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        saved = launch.SETTINGS, launch.find_game_dir, journal.JOURNAL
        self.addCleanup(lambda: (setattr(launch, "SETTINGS", saved[0]), setattr(launch, "find_game_dir", saved[1]),
                                 setattr(journal, "JOURNAL", saved[2])))
        launch.SETTINGS = os.path.join(self.dir.name, "settings.json")
        launch.find_game_dir = lambda *_: None
        journal.JOURNAL = os.path.join(self.dir.name, "Journal", "journal.jsonl")

        def no_game():
            raise OSError("no game in a test")
        self.viewer = viewer.Viewer(self.root, Layout.load(LAYOUT), no_game)
        self.numbers = Numbers()

    def look(self, clock=0):
        for _ in range(journal.STEADY):
            self.viewer.journal.sync(self.numbers.read, self.numbers.write, clock)

    def shown(self):
        self.viewer._journal_tick()
        return self.viewer.journal_text.get("1.0", "end-1c")

    def game(self, reading):
        """A game attached, its flags read as READING."""
        self.viewer.dice = SimpleNamespace(attached=True, quest_state=reading, journal=None,
                                           speaker=lambda portrait, area=None, said=None: f"Portrait {portrait}",
                                           detach=lambda: None, close=lambda: None)

    def test_the_show_box_offers_them(self):
        v = self.viewer
        self.assertEqual(v.journal_kind.get(), "Everything")
        v.journal_kind.set(viewer.JOURNAL_QUESTS)
        self.assertEqual(self.shown(), viewer.QUESTS_UNREAD + "\n\n")
        self.assertEqual(v.journal_count.get(), "No quests yet")

    def test_the_count_is_whole_in_a_narrow_window(self):
        """At 1320 wide it read "3 open, 11 f": the box for the words gives way, not the count."""
        v = self.viewer
        v.journal_count.set("23 open, 118 finished")
        page = v.journal_text.master.master
        self.root.geometry("1320x780")
        self.root.deiconify()
        page.master.select(page)
        self.root.update()

        def every(widget):
            yield widget
            for child in widget.winfo_children():
                yield from every(child)
        count = next(w for w in every(page)
                     if w.winfo_class() == "TLabel" and str(w.cget("textvariable")) == str(v.journal_count))
        self.assertGreaterEqual(count.winfo_width(), count.winfo_reqwidth())
        self.assertLessEqual(count.winfo_x() + count.winfo_width(), count.master.winfo_width())
        self.assertLess(count.winfo_y(), count.master.winfo_children()[0].winfo_height())  # (beside the box, not under it)

    def test_open_and_finished_from_the_game(self):
        v = self.viewer
        self.look()
        v.journal.add(journal.TALK, "Follow me.", 100, 0x29, 5, "Kurzak")
        self.game(state(527, 26))
        v.journal_kind.set(viewer.JOURNAL_QUESTS)
        gilal, prisoner = quests.BY_KEY["gilal"], quests.BY_KEY["bound-prisoner"]
        self.assertEqual(self.shown(), f"Open (1)\n\nGilal's pain - The slave pens\n{gilal.told}\n\n"
                                       f"Finished (1)\n\nWater for the bound prisoner - The arena\n{prisoner.ended}\n\n")
        self.assertEqual(v.journal_count.get(), "1 open, 1 finished")
        self.assertNotIn(gilal.ended, self.shown())
        v.dice.quest_state = state(528, 26)  # (Dinos has been: the tab follows the game)
        text = self.shown()
        self.assertTrue(text.startswith("Finished (2)\n\n"), text)
        self.assertIn(gilal.ended, text)
        self.assertEqual(v.journal_count.get(), "0 open, 2 finished")
        v.journal_wanted.set("gilal")
        self.assertEqual(v.journal_count.get(), "0 open, 1 finished")
        v.journal_wanted.set("")
        v.journal_kind.set("Everything")  # (and back to the entries)
        self.assertEqual(self.shown(), f"{tyrcalendar.date_text(100)} - The slave pens\n\nKurzak\nFollow me.\n\n")
        self.assertEqual(v.journal_count.get(), "1 entry")

    def test_a_reward_in_the_journal_and_a_load(self):
        v, j, n = self.viewer, self.viewer.journal, self.numbers
        self.game(state())
        self.look()
        j.add(journal.TALK, "Hello.", 100, 8, 5, "Kalinin")
        self.look(100)
        saved = n.value
        j.add(journal.REWARD, EACH.format(3000), 160, 8)
        self.look(160)
        v.journal_kind.set(viewer.JOURNAL_QUESTS)
        captives = quests.BY_KEY["captives"]
        self.assertEqual(self.shown(), f"Finished (1)\n\nThe caravan's captives - The wagon train\n{captives.ended}\n\n")
        n.value = saved  # (the save from before the reward, loaded)
        self.look(100)
        self.assertEqual(self.shown(), "")
        self.assertEqual(v.journal_count.get(), "No quests yet")

    def test_without_the_game_the_last_reading(self):
        v, j = self.viewer, self.viewer.journal
        self.game(state(527))
        self.look()
        j.add(journal.TALK, "It hurts to think.", 100, 0x29, 7, "Gilal")
        v.journal_kind.set(viewer.JOURNAL_QUESTS)
        self.assertIn("Open (1)", self.shown())
        self.assertEqual(quests.load_snapshot(quests.snapshot_path(j.path)), (j.head, state(527), quests.SL))
        v.dice.quest_state = state(527, 26)  # (not written again at once)
        self.shown()
        self.assertEqual(quests.load_snapshot(quests.snapshot_path(j.path))[1], state(527))
        v._quests_keep(now=True)
        self.assertEqual(quests.load_snapshot(quests.snapshot_path(j.path))[1], state(527, 26))
        v.dice = None  # (the game gone: the last reading, said to be one)
        text = self.shown()
        self.assertTrue(text.startswith(viewer.QUESTS_AS_READ + "\n\nOpen (1)\n\nGilal's pain"), text)
        self.assertEqual(v.journal_count.get(), "1 open, 1 finished")
        quests.save_snapshot(quests.snapshot_path(j.path), 99, state(527))  # (a reading from another game's journal)
        self.assertEqual(self.shown(), viewer.QUESTS_UNREAD + "\n\n")

    def test_a_sequel_reading_after_the_loader_is_opened_again(self):
        """A reading kept while the sequel ran is shown with the sequel's quests by a Loader opened
        afresh (Shattered Lands' layout), and leaves that layout alone (Codex's follow-up audit, 2)."""
        from dsloader import ravquests
        v, j = self.viewer, self.viewer.journal
        with patch.multiple(quests, QUESTS=ravquests.QUESTS, BY_KEY=ravquests.BY_KEY, GAME=quests.WOTR):
            self.game(state(337))  # (Arslan's errand given)
            self.look()
            j.add(journal.TALK, "Bring me proof.", 100, 0x32, 7, "Arslan")
            v.journal_kind.set(viewer.JOURNAL_QUESTS)
            self.assertIn("Arslan's errand - Tyr", self.shown())
            v._quests_keep(now=True)
        self.assertEqual(quests.load_snapshot(quests.snapshot_path(j.path))[2], quests.WOTR)
        v.dice = None  # (the game gone, the Loader's layout Shattered Lands' again)
        text = self.shown()
        self.assertTrue(text.startswith(viewer.QUESTS_AS_READ + "\n\nOpen (1)\n\nArslan's errand - Tyr"), text)
        self.assertIs(quests.QUESTS, quests.SL_QUESTS)
        path = quests.snapshot_path(j.path)  # (an older Loader's reading: no game said)
        with open(path, encoding="utf-8") as f:
            old = json.load(f)
        del old["game"]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(old, f)
        self.assertTrue(self.shown().startswith(viewer.QUESTS_AS_READ_OLD), self.shown())

    def test_the_tables_by_game(self):
        from dsloader import ravquests
        self.assertIs(quests.table(quests.SL), quests.SL_QUESTS)
        self.assertIs(quests.table(quests.WOTR), ravquests.QUESTS)
        self.assertIs(quests.table(), quests.QUESTS)

    def test_a_game_attached_but_not_read_yet(self):
        self.game(None)
        self.viewer.journal_kind.set(viewer.JOURNAL_QUESTS)
        self.assertEqual(self.shown(), viewer.QUESTS_UNREAD + "\n\n")
        self.assertFalse(os.path.exists(quests.snapshot_path(self.viewer.journal.path)))


if __name__ == "__main__":
    unittest.main()
