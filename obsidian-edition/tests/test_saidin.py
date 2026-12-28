"""Who said a line of the Journal, where the game gives one face to several people, by the line's own words
(dsloader/saidin.py, speakers.told, journal.names): the arena has two bound prisoners with one face, and the Journal
called the one with the ring in his loincloth Semyon, who is the other (Daaki, 2026-12-27). And narration from another
place in the game stays out of the last talk (journalscreen.talks). The scripts here are made up."""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import dicelog, gpl, journal, journalscreen, quests, saidin, speakers  # noqa: E402

PRISONER, ARENA = 118, 42
END = gpl.Op(0, 0x31, [])
SAID = {5: ["Uunh... help.... Water...", "Yes, I'm the one you want.", "Are you the one?", "He lies there, quite dead.",
            "I'll untie you!"],
        36: ["The bandits left us nothing.", "I sell fruit and cloth."], 40: ["The roof needs mending.", "I sell fruit and cloth."],
        3: [" hits it so hard he", " knocks its feathers off!"], 74: ["The crowd throws stones."],
        221: ["a Ring of Protection"],
        137: ["Go back to your cell!", END, " hears a secret door shut and lock."], 141: ["Let's get you back to the pens."]}
CALLS = {5: [74], 74: [41], 3: [98], 141: [137]}  # (each to its first command)
STORY = {" hears a secret door shut and lock.", "He lies there, quite dead."}  # (in the story's own window)


def made() -> saidin.Scripts:
    scripts = {("GPL ", n): n for n in SAID} | {("MAS ", 36): 3}
    ops = {n: [gpl.Op(0, 0x54, [("n", 9)])] * (n in (5, 141))
           + [said if said is END else gpl.Op(0, 0x4F, [("n", 98 if said in STORY else 115), ("str", said)]) for said in SAID[n]]
           for n in SAID}
    for n, to in ((n, to) for n in CALLS for to in CALLS[n]):
        ops[n].insert(-1, gpl.Op(0, saidin.CALL, [("n", 1), ("n", to)]))
    ops = {n: [op._replace(at=at) for at, op in enumerate(code, 1)] for n, code in ops.items()}
    with mock.patch.object(gpl, "load_scripts", lambda data: (scripts, b"")), \
            mock.patch.object(gpl, "decode", lambda number, types: ops[number]):
        return saidin.Scripts(b"")


def entry(portrait, text, replies=(), clock=10, kind=journal.TALK, region=ARENA, speaker=""):
    return journal.Entry(0, 0, kind, clock, region, portrait, speaker, text, replies, "", quests.SL)


class Log:
    speaker = dicelog.DiceLog.speaker

    def __init__(self, given=None, learned=None):
        self.speaker_names, self.learned_speakers = given or {}, learned or {}


class SaidTests(unittest.TestCase):
    def setUp(self):
        self.scripts = made()
        patch = mock.patch.object(saidin, "scripts", lambda sequel: None if sequel else self.scripts)
        patch.start()
        self.addCleanup(patch.stop)

    def names(self, *entries, log=None):
        who = journal.names(entries, log or Log())
        return [who(e) for e in entries]

    def test_the_two_bound_prisoners(self):
        dying = entry(PRISONER, "Uunh... help.... Water...", ["I'll untie you!", "You're not worth letting loose."],
                      speaker="Semyon")  # (as an older Loader kept it)
        semyon = entry(PRISONER, "Uunh... help.... Water...", ["  Are you the one? "], clock=900)
        self.assertEqual(self.names(dying, semyon, entry(PRISONER, "Yes, I'm the one you want.", clock=901)),
                         ["The dying prisoner", "Semyon", "Semyon"])
        self.assertEqual(self.names(dying, log=Log({PRISONER: "Old friend"})), ["Old friend"])

    def test_a_line_that_does_not_tell_takes_the_talks_name(self):
        fruit = "I sell fruit and cloth."  # (both say it)
        self.assertEqual(self.names(entry(57, "Hail!"), entry(57, "The roof needs mending."), entry(57, fruit),
                                    entry(57, "The bandits left us nothing.", clock=5000), entry(57, fruit, clock=5001),
                                    entry(57, fruit, clock=9000)),
                         ["Azami", "Azami", "Azami", "Alhena", "Alhena", "Alhena / Azami"])

    def test_a_learned_name_is_not_everyones(self):
        log = Log(learned={57: "Azami", 190: "Heir"})
        self.assertEqual(self.names(entry(57, "Hail!"), entry(57, "The bandits left us nothing.", clock=5000),
                                    entry(190, "Hail!", clock=9000), log=log), ["Alhena / Azami", "Alhena", "Heir"])

    def test_with_no_scripts_to_read_the_role_stands(self):
        self.scripts = None
        dying = entry(PRISONER, "Water...", ["I'll untie you!"])  # (the marks need none)
        self.assertEqual(self.names(entry(57, "The roof needs mending."), dying), ["Alhena / Azami", "The dying prisoner"])
        self.assertEqual(self.names(entry(speakers.RAV_PORTRAITS + 101, "Of course.")), ["Rhone / Talo / Silvan"])

    def test_the_search_goes_by_the_name_shown(self):
        dying = entry(PRISONER, "Water...", ["I'll untie you!"], speaker="Semyon")
        who = journal.names([dying], Log())
        self.assertEqual(journal.chosen([dying], None, "semyon", who), [])
        self.assertEqual(journal.chosen([dying], None, "dying", who), [dying])

    def test_the_vultures_feathers_are_no_part_of_the_talk(self):
        entries = [entry(PRISONER, "Uunh... help.... Water...", ["I'll untie you!"]),
                   entry(None, "I'll untie you!", kind=journal.CHOSEN), entry(0, "He lies there, quite dead."),
                   entry(0, "You find a ring sewn into his loincloth: a Ring of Protection +1."),  # (the Loader's words)
                   entry(0, "The crowd throws stones."),  # (a script his own calls)
                   entry(0, "Gerakis hits it so hard he knocks its feathers off!"),
                   entry(PRISONER, "Yes, I'm the one you want.")]
        found = journalscreen.talks(entries, journal.names(entries, Log()))
        self.assertEqual([(who, len(lines)) for who, lines in found], [("The dying prisoner", 5), (None, 1), ("Semyon", 1)])
        self.scripts = None  # (nothing to go by: as before)
        self.assertEqual([len(lines) for _, lines in journalscreen.talks(entries, lambda e: "He")], [7])

    def test_a_door_that_shuts_as_kurzak_comes(self):
        """Kurzak's script calls the one the door is in, but another part of it (Daaki, 2026-12-27)."""
        door, kurzak = "Gerakis hears a secret door shut and lock.", "Let's get you back to the pens."
        self.assertTrue(self.scripts.apart([door], [kurzak]))
        self.assertFalse(self.scripts.apart(["Go back to your cell!"], [kurzak]))
        who = lambda e: "Kurzak"
        for entries in ([entry(0, door), entry(5, kurzak)], [entry(5, kurzak), entry(0, door)]):
            self.assertEqual(sorted((name or "", len(lines)) for name, lines in journalscreen.talks(entries, who)),
                             [("", 1), ("Kurzak", 1)])

    def test_narration_under_the_last_face_is_no_ones(self):
        """The window keeps a face till another is set: the door shut under the Announcer's."""
        door = entry(119, "Gerakis hears a secret door shut and lock.", speaker="The Announcer")
        hail = entry(119, "Citizens of Draj!")
        self.assertEqual(self.names(hail, door), ["The Announcer", "Narration"])
        self.assertEqual(self.names(door, log=Log({119: "Loudmouth"})), ["Narration"])
        who = journal.names([hail, door], Log())
        self.assertEqual([name for name, _ in journalscreen.talks([hail, door], who)][:1], ["The Announcer"])
        self.assertIsNone(journalscreen.talks([hail, door], who)[-1][1][-1][1])  # (written as narration)
        self.assertFalse(self.scripts.narrated("He lies there, quite dead."))  # (in the prisoner's talk, his face shown)

    def test_the_maps_scripts_are_numbered_apart(self):
        self.assertEqual(self.scripts.of(["She knocks its feathers off!"]), {3})


class FileTests(unittest.TestCase):
    def test_read_again_when_the_file_changes_and_never_stops_the_log(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(saidin._kept, clear=True):
            path = Path(folder) / "GPLDATA.GFF"
            with mock.patch.object(saidin, "_path", lambda sequel: str(path)):
                self.assertIsNone(saidin.scripts(False))
                path.write_bytes(b"not one")
                self.assertIsNone(saidin.scripts(False))
                with mock.patch.object(saidin, "Scripts", SimpleNamespace):
                    self.assertIsNone(saidin.scripts(False))  # (not read again till it changes)
                path.write_bytes(b"another file")
                with mock.patch.object(saidin, "Scripts", lambda data: data):
                    self.assertEqual(saidin.scripts(False), b"another file")


if __name__ == "__main__":
    unittest.main()
