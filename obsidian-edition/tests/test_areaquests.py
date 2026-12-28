"""A map's own quests: from its layout to the Journal."""
import json
import struct
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from dsloader import areaeditpages, areaquests, areas, areaset, journal, quests, ravlog

RING = {"name": "The lost ring", "told": "Find the ring.", "ended": "The ring is back.",
        "given": ["Asked"], "done": ["Back"], "steps": ["Found", ["Hides", 3]]}
LAYOUT = {"version": 1, "area": 17, "name": "Far Shore", "counters": {"Hides": 149},
          "flags": {"Asked": {"number": 148, "bit": 0}, "Found": {"number": 148, "bit": 1}, "Back": 150}}


def state(**words):
    numbers = [0] * quests.READ_COUNT
    for word, value in words.items():
        numbers[int(word[1:])] = value
    return quests.State(b"", struct.pack(f"<{len(numbers)}h", *numbers))


class Folder(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        for game in ("sl", "wotr"):
            (self.folder / game).mkdir()
        for change in (patch.object(areas, "LAYOUTS", self.folder), patch.object(areaquests, "LOOK", 0),
                       patch.dict(areaquests._read, clear=True), patch.dict(areaquests._maps, clear=True)):
            change.start()
            self.addCleanup(change.stop)

    def write(self, game, rows, **more):
        (self.folder / game / "shore.json").write_text(json.dumps({**LAYOUT, "game": game, "quests": rows, **more}))

    def listed(self, game, reading):
        open_, finished = quests.listing(reading, game=game)
        return ([(q.name, quests.progress(q, reading)) for q in open_ if q.key.startswith("shore/")],
                [q.ended for q in finished if q.key.startswith("shore/")])

    def test_the_journal_follows_it(self):
        for game in ("sl", "wotr"):
            with self.subTest(game):
                self.write(game, [RING])
                self.assertEqual(self.listed(game, state()), ([], []))
                self.assertEqual(self.listed(game, state(_148=1)), ([("The lost ring", "0 of 2")], []))
                self.assertEqual(self.listed(game, state(_148=3, _149=3)), ([("The lost ring", "2 of 2")], []))
                self.assertEqual(self.listed(game, state(_148=3, _150=1)), ([], ["The ring is back."]))
                self.assertEqual(quests.table(game)[-1].area, "Far Shore")

    def test_it_follows_flags_in_the_long_numbers(self):
        flags = {name: {"number": n, "bit": bit} for name, n, bit in (("Asked", 214, 15), ("Found", 215, 0), ("Back", 215, 15))}
        for game in ("sl", "wotr"):
            with self.subTest(game):
                self.write(game, [RING], flags=flags)
                self.assertEqual(self.listed(game, state(_214=1)), ([], []))
                self.assertEqual(self.listed(game, state(_214=-32768, _215=1)), ([("The lost ring", "1 of 2")], []))
                self.assertEqual(self.listed(game, state(_214=-32768, _215=-32768)), ([], ["The ring is back."]))

    def test_the_maps_name_heads_its_entries(self):
        self.write("sl", [])
        self.assertEqual(journal.region_name(17, "sl"), "Far Shore")
        self.assertEqual(journal.region_name(17, "wotr"), "Area 11h")
        self.assertEqual(journal.region_name(0x29, "sl"), "The slave pens")

    def test_a_new_maps_autosave_in_the_sequel_says_its_name(self):
        """It said "Area 47h" (2026-12-23), in the sequel's short names too: cut where its row ends."""
        self.assertEqual(ravlog.region_short(17), "Area 11h")
        areaquests._maps.clear()
        self.write("wotr", [])
        self.assertEqual(ravlog.region_short(17), "Far Shore")
        self.assertEqual(ravlog.region_short(0x38), "Mines 1")

    def test_a_changed_or_broken_map(self):
        own = len(quests.SL_QUESTS)
        self.write("sl", [RING])
        self.assertEqual(len(quests.table("sl")), own + 1)
        self.write("sl", [RING, {**RING, "done": ["Nothing"]}])
        self.assertEqual(len(quests.table("sl")), own)
        (self.folder / "sl" / "shore.json").write_text("{")
        self.assertEqual(len(quests.table("sl")), own)

    def test_a_shared_flag_moved_by_its_owner(self):
        """The Journal kept the old number until the Loader was started again (#1816)."""
        for game in ("sl", "wotr"):
            with self.subTest(game):
                owner = self.folder / game / "outpost.json"

                def hired(bit):
                    owner.write_text(json.dumps({"game": game, "area": 18, "flags": {"Hired": {"number": 151, "bit": bit}}}))

                hired(1)
                self.write(game, [{**RING, "done": ["Hired"]}], shared={"Hired": "outpost.json"}, requires=["outpost.json"])
                self.assertEqual(self.listed(game, state(_148=1, _151=2)), ([], ["The ring is back."]))
                hired(12)
                self.assertEqual(self.listed(game, state(_148=1, _151=2)), ([("The lost ring", "0 of 2")], []))
                self.assertEqual(self.listed(game, state(_148=1, _151=1 << 12)), ([], ["The ring is back."]))
                with patch.object(Path, "read_text", side_effect=AssertionError):  # (nothing changed: nothing is read again)
                    self.assertEqual(len(areaquests.maps(game)), 2)
                owner.unlink()
                self.assertEqual(self.listed(game, state(_148=1)), ([], []))
                hired(3)
                self.assertEqual(self.listed(game, state(_148=1, _151=8)), ([], ["The ring is back."]))

    def test_looked_at_now_and_then(self):
        self.write("sl", [])
        with patch.object(areaquests, "LOOK", 60):
            areaquests.maps("sl")
            with patch.object(Path, "glob", side_effect=AssertionError):
                areaquests.maps("sl")
            with patch.object(time, "monotonic", return_value=time.monotonic() + 61):
                self.write("sl", [RING])
                self.assertEqual(len(areaquests.table("sl")), 1)

    def test_what_is_wrong_is_said(self):
        for change, words in (({"name": " "}, "a name"), ({"done": []}, "finishes"), ({"told": ""}, "while the quest"),
                              ({"steps": ["Hides"]}, "no flag"), ({"steps": [["Found", 2]]}, "no counter"),
                              ({"wrong": 1}, "A quest has")):
            with self.subTest(change), self.assertRaisesRegex(ValueError, words):
                areaquests.compiled({**LAYOUT, "game": "sl", "quests": [{**RING, **change}]})

    def test_its_flags_count_as_tested(self):
        found = areaset.uses({**LAYOUT, "game": "sl", "quests": [RING]})
        self.assertLessEqual({"Asked", "Found", "Back", "Hides"}, set(found.tested))


class Words(unittest.TestCase):
    def test_there_and_back(self):
        data = {"flags": {"Night 2": 1}, "counters": {"Hides": 2}}
        for tests in ([], ["Night 2"], ["Night 2", ["Hides", 3]]):
            self.assertEqual(areaeditpages.quest_tests(data, areaeditpages.quest_words(data, tests)), tests)

    def test_a_flag_called_as_a_counter_reads(self):
        """Issue 1436: "Hides 3" is a flag here, and the counter Hides at 3 has words of its own."""
        for kept in ({"flags": {"Hides 3": 194}}, {"shared": {"Hides 3": "other.json"}}):
            data = {**kept, "counters": {"Hides": 196}}
            for tests in (["Hides 3"], [["Hides", 3]], ["Hides 3", ["Hides", 3], ["Hides", 4]]):
                with self.subTest(kept=kept, tests=tests):
                    self.assertEqual(areaeditpages.quest_tests(data, areaeditpages.quest_words(data, tests)), tests)
        self.assertEqual(areaeditpages.quest_words(data, ["Hides 3", ["Hides", 3], ["Hides", 4]]),
                         "Hides 3, Hides >= 3, Hides 4")
        self.assertEqual(areaeditpages.quest_tests({"counters": {"Hides": 196}}, "Hides >= 3"), [["Hides", 3]])


if __name__ == "__main__":
    unittest.main()
