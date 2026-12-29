"""The journal (journal.py): entries kept in a file, a game's own chain followed through the id in
the game's numbers (a save loaded, a new game, the Loader started again), the entries added
before an id could be written kept with the save that held them, and what the tab shows."""

import os
import struct
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gpl, journal, ownfiles, quests, ravlog
from dsloader.journal import CHOSEN, MESSAGE, REWARD, TALK, Journal

GPLDATA = os.environ.get("DSUN_GPLDATA")


class Numbers:
    """The game's two numbers: None while they have no place in memory."""

    def __init__(self, value=0):
        self.value, self.there = value, True

    def read(self):
        return self.value if self.there else None

    def write(self, head):
        if self.there:
            self.value = head
        return self.there


def look(j, numbers, clock=0, times=journal.STEADY):
    for _ in range(times):
        j.sync(numbers.read, numbers.write, clock)


class JournalTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, "Journal", "journal.jsonl")
        self.enterContext(mock.patch.object(journal, "first_id", lambda: 1))  # (so that the numbers below can be told)
        self.enterContext(mock.patch.object(journal, "READ_AGAIN", 0.0))
        self.enterContext(mock.patch.object(ownfiles, "WAIT", 0.0))

    def texts(self, j):
        return [e.text for e in j.shown()]

    def test_entries_kept_and_read_again(self):
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "Welcome to the pens.", 100, 0x29, 5, "Kurzak", ["Yes", "No"], "Answer Yes or No")
        j.add(CHOSEN, "Yes", 100, 0x29)
        j.add(REWARD, "Cilla receives 200 experience points!", 160, 0x29)
        look(j, n, 160, 1)
        self.assertEqual(n.value, 3)
        again = Journal(self.path)
        self.assertEqual(self.texts(again), ["Welcome to the pens.", "Yes", "Cilla receives 200 experience points!"])
        first = again.shown()[0]
        self.assertEqual((first.portrait, first.speaker, first.replies, first.title, first.region, first.clock),
                         (5, "Kurzak", ["Yes", "No"], "Answer Yes or No", 0x29, 100))

    def test_a_save_loaded_shows_its_own_journal(self):
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "one", 10)
        j.add(TALK, "two", 20)
        look(j, n, 20, 1)
        saved = n.value  # (a save made here holds this id)
        j.add(TALK, "three", 30)
        look(j, n, 30, 1)
        changed = j.changed
        n.value = saved  # (the save loaded)
        look(j, n, 20)
        self.assertEqual(self.texts(j), ["one", "two"])
        self.assertEqual(j.changed, changed + 1)
        j.add(TALK, "another way", 25)
        look(j, n, 25, 1)
        self.assertEqual(self.texts(j), ["one", "two", "another way"])
        self.assertGreater(n.value, 3)  # (a new id: never one a save may hold)
        n.value = 3  # (and the later save loaded: its own branch again)
        look(j, n, 30)
        self.assertEqual(self.texts(j), ["one", "two", "three"])

    def test_window_opened_earlier_refreshes_entry_ids_before_recording(self):
        first, second = Journal(self.path), Journal(self.path)
        first_game, second_game = Numbers(), Numbers()
        look(first, first_game)
        first.add(TALK, "first campaign", 10)
        look(first, first_game, 10, 1)
        first.close()

        look(second, second_game)
        second.add(TALK, "second campaign", 10)
        look(second, second_game, 10, 1)
        again = Journal(self.path)
        self.assertEqual([e.text for e in again.chain(first_game.value)], ["first campaign"])
        self.assertEqual([e.text for e in again.chain(second_game.value)], ["second campaign"])

    def test_load_does_not_adopt_later_entry_with_the_same_clock(self):
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "before the save", 10)
        look(j, n, 10, 1)
        saved = n.value
        j.add(TALK, "after the save", 10)
        look(j, n, 10, 1)
        n.value = saved
        look(j, n, 10)
        self.assertEqual(self.texts(j), ["before the save"])
        self.assertEqual(n.value, saved)

    def test_one_odd_read_is_not_a_load(self):
        """A game being loaded may show another id for a look: only one read twice running counts."""
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "one", 10)
        look(j, n, 10, 1)
        n.value = 0
        look(j, n, 10, 1)
        self.assertEqual(self.texts(j), ["one"])
        n.value = 1
        look(j, n, 10)
        self.assertEqual((self.texts(j), j.changed), (["one"], 0))

    def test_said_while_a_game_loads_joins_that_game(self):
        """Talk within seconds of a load, while the dice log doesn't look at the numbers yet (LOAD_SETTLE): it joined the
        game played before, and no save showed it."""
        for same in False, True:  # (the save loaded holds the id last written, or an earlier one)
            j, n = Journal(self.path), Numbers()
            look(j, n)
            j.add(TALK, "opening", 10)
            look(j, n, 10, 1)
            saved = n.value
            if not same:
                j.add(TALK, "undone", 20)
                look(j, n, 20, 1)
            n.value = saved
            j.loading(10, back=True)
            j.add(TALK, "said at once", 11)
            self.assertEqual([e.text for e in j.own()][-1], "said at once")
            look(j, n, 12)
            self.assertEqual(self.texts(j), ["opening", "said at once"])
            self.assertEqual(n.value, j.head)
            self.assertEqual([e.text for e in Journal(self.path).chain(n.value)], ["opening", "said at once"])
            os.unlink(self.path)

    def test_a_member_who_joins_leaves_the_journal_as_it_is(self):
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "may I join you?", 10)
        j.loading(10)  # (the party changed, before the entry's id was in the game's numbers)
        j.add(CHOSEN, "Yes", 10)
        look(j, n, 10)
        self.assertEqual(self.texts(j), ["may I join you?", "Yes"])

    def refuse(self):
        """The file can't be read or written till the function given back is called."""
        if os.path.exists(self.path):
            os.rename(self.path, self.path + "x")
        os.makedirs(self.path)

        def again():
            os.rmdir(self.path)
            if os.path.exists(self.path + "x"):
                os.rename(self.path + "x", self.path)
        return again

    def test_a_talk_undone_while_the_file_was_refused(self):
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "before", 1)
        look(j, n, 1)
        again = self.refuse()
        j.add(TALK, "undone", 10)
        look(j, n, 10)
        look(j, n, 5)  # (the save before it loaded: its id is the one still in the numbers)
        j.add(TALK, "said instead", 9)
        look(j, n, 9)
        again()
        look(j, n, 9)
        self.assertEqual([e.text for e in Journal(self.path).chain(n.value)], ["before", "said instead"])

    def test_a_file_that_cannot_be_read_from_the_start_loses_nothing(self):
        again = self.refuse()
        j, n = Journal(self.path), Numbers()
        look(j, n)
        for i in range(700):
            j.add(TALK, str(i), i)
            look(j, n, i, 1)
        again()
        look(j, n, 700)
        self.assertEqual(len(Journal(self.path).chain(n.value)), 700)

    def test_a_game_loaded_while_the_file_cannot_be_read(self):
        for number, clock in (0, 5), (40, 90):  # (a save made before the talk; another game's)
            again = self.refuse()
            j, n = Journal(self.path), Numbers()
            look(j, n)
            j.add(TALK, "undone", 10)
            look(j, n, 10)
            n.value = number
            j.loading(clock, back=clock < 10)
            j.add(TALK, "the loaded game's", clock + 1)
            look(j, n, clock + 2)
            again()
            look(j, n, clock + 2)
            self.assertEqual(self.texts(j), ["the loaded game's"])
            os.unlink(self.path)

    def test_the_player_is_told_once_and_again_when_it_is_written(self):
        j, n = Journal(self.path), Numbers()
        look(j, n)
        again = self.refuse()
        j.add(TALK, "new", 1)
        with mock.patch.object(journal, "TOLD_AFTER", 0.0):
            look(j, n, 1)
            first, second = j.tell(), j.tell()
        again()
        look(j, n, 1)
        self.assertEqual((len(first), second), (1, []))
        self.assertIn("written again", j.tell()[0])
        self.assertEqual(j.tell(), [])

    def test_damaged_lines_and_characters(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w") as f:
            f.write("[" * 200000 + "\n")
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "x", 1, speaker="\ud83d")
        look(j, n, 1)
        self.assertTrue(j.close())
        self.assertEqual([e.text for e in Journal(self.path).chain(n.value)], ["x"])

    def test_another_line_of_the_same_length_in_place_of_ours(self):
        """A drive without locks: two Loaders' lines can meet at one place."""
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "ours", 1)
        look(j, n, 1)
        with open(self.path, "rb") as f:
            data = f.read()
        with open(self.path, "wb") as f:
            f.write(data.replace(b'"ours"', b'"them"').replace(b'"id":', b'"ie":'))
        self.assertTrue(j.close())
        self.assertEqual([e.text for e in Journal(self.path).chain(n.value)], ["ours"])

    def test_another_loaders_lines_are_added_without_reading_all(self):
        a, b, n, m = Journal(self.path), Journal(self.path), Numbers(), Numbers()
        b._next = 1000
        look(a, n), look(b, m)
        a.add(TALK, "a0", 0)
        look(a, n, 0), look(b, m, 0)
        b.add(TALK, "b0", 0)
        look(b, m, 0)
        with mock.patch.object(Journal, "_take", side_effect=AssertionError("read whole")):
            for i in range(1, 4):
                a.add(TALK, f"a{i}", i)
                look(a, n, i, 1)
                b.add(TALK, f"b{i}", i)
                look(b, m, i, 1)
        last = Journal(self.path)
        self.assertEqual([e.text for e in last.chain(n.value)], ["a0", "a1", "a2", "a3"])
        self.assertEqual([e.text for e in last.chain(m.value)], ["b0", "b1", "b2", "b3"])

    def test_a_number_that_is_the_other_games_here(self):
        """Two Loader folders and 2.21.7's small numbers: the save's own entries are in the other folder's Journal, and
        what is said here goes on from there."""
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w") as f:
            f.write('{"id":1,"parent":0,"kind":"talk","text":"the sequel\'s","game":"wotr"}\n')
        j, n = Journal(self.path), Numbers(1)
        look(j, n)
        self.assertEqual(self.texts(j), [])
        self.assertEqual(j.add(TALK, "here", 5).parent, 1)
        self.assertEqual(self.texts(j), ["here"])

    def test_a_new_game_begins_empty_and_the_old_one_comes_back(self):
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "the first game", 500)
        look(j, n, 500, 1)
        n.value = 0  # (START GAME)
        look(j, n, 0)
        self.assertEqual(self.texts(j), [])
        j.add(TALK, "the second game", 5)
        look(j, n, 5, 1)
        self.assertEqual(self.texts(j), ["the second game"])
        n.value = 1
        look(j, n, 500)
        self.assertEqual(self.texts(j), ["the first game"])

    def test_entries_added_while_the_numbers_were_away_stay_with_the_save(self):
        """An entry added while the id couldn't be written is in a save made then all the same:
        loading that save (the old id, a clock past the entry's) keeps it; a later one is dropped."""
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "written", 10)
        look(j, n, 10, 1)
        n.there = False
        j.add(TALK, "before the save", 20)
        look(j, n, 20, 1)
        n.there = True  # (the save was made at clock 25 with the old id; then, played on)
        j.add(TALK, "after the save", 30)
        look(j, n, 30, 1)
        n.value = 1
        look(j, n, 25)
        self.assertEqual(self.texts(j), ["written", "before the save"])
        self.assertEqual(n.value, 2)  # (and its id written now)

    def test_said_before_the_game_is_known_joins_it(self):
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "earlier", 10)
        look(j, n, 10, 1)
        again, n.there = Journal(self.path), False
        again.add(TALK, "at once", 11)
        look(again, n, 11)
        self.assertEqual(self.texts(again), ["earlier"])  # (shown: the chain last added to)
        n.there = True
        look(again, n, 11)
        self.assertEqual(self.texts(again), ["earlier", "at once"])
        self.assertEqual(n.value, 2)

    def test_the_game_started_again_is_not_a_load(self):
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "one", 10)
        look(j, n, 10, 1)
        j.reset()
        n.value = 0  # (the game at its title: nothing loaded yet)
        look(j, n, 0)
        self.assertEqual(self.texts(j), [])
        n.value = 1
        look(j, n, 10)
        self.assertEqual(self.texts(j), ["one"])

    def test_a_save_from_a_lost_journal(self):
        """The file gone, a save's id names no entry: an empty journal, that goes on from there if the file comes back."""
        j, n = Journal(self.path), Numbers(40)
        look(j, n)
        self.assertEqual(self.texts(j), [])
        entry = j.add(TALK, "new", 10)
        self.assertEqual(entry.parent, 40)

    def test_a_save_of_another_way_through_the_story(self):
        """Save 1; a walk without a talk; save 2; save 1 loaded and a talk; then save 2, whose clock is later than the talk's:
        it showed that talk and kept it, also in a Loader started since."""
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "before", 10)
        look(j, n, 10, 1)
        saved = n.value
        for restart in False, True:
            n.value = saved
            look(j, n, 11)
            j.add(TALK, "asked", 20)
            j.add(TALK, "answered", 20)
            look(j, n, 20, 1)
            if restart:
                j = Journal(self.path)
                look(j, n, 20)
            n.value = saved
            look(j, n, 900)
            self.assertEqual(self.texts(j), ["before"])
            self.assertEqual(n.value, saved)

    def test_the_other_games_entry_is_not_this_saves(self):
        """A Shattered Lands save in a Loader folder whose Journal has another game's entry of that number."""
        j, n = Journal(self.path), Numbers()
        with mock.patch.object(quests, "GAME", quests.WOTR):
            look(j, n)
            j.add(TALK, "Tyr", 10)
            look(j, n, 10, 1)
            j.close()
        with mock.patch.object(quests, "GAME", quests.SL):
            j = Journal(self.path)
            look(j, n, 500)
            self.assertEqual(self.texts(j), [])
            j.add(TALK, "the pens", 510)
            look(j, n, 510, 1)
            self.assertEqual(self.texts(j), ["the pens"])

    def test_a_refused_file_is_tried_again(self):
        j, n = Journal(os.path.join(self.dir.name, "nowhere", "journal.jsonl")), Numbers()
        os.mkdir(os.path.join(self.dir.name, "blocked"))
        j.path = os.path.join(self.dir.name, "blocked")  # (a folder: can't be opened as a file)
        look(j, n)
        j.add(TALK, "kept", 10)
        look(j, n, 10, 1)
        self.assertTrue(j.failed)
        self.assertEqual(n.value, 0)
        j.path = self.path
        look(j, n, 10, 1)
        self.assertFalse(j.failed)
        self.assertEqual(n.value, 1)
        self.assertEqual(self.texts(Journal(self.path)), ["kept"])

    def test_failed_append_does_not_publish_head(self):
        from unittest.mock import patch

        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "first", 10)
        look(j, n, 10, 1)
        j.add(TALK, "second", 11)
        with patch("builtins.open", side_effect=PermissionError("file held")):
            look(j, n, 11, 1)
        self.assertTrue(j.failed)
        self.assertEqual(n.value, 1)
        look(j, n, 11, 1)
        self.assertEqual(n.value, 2)
        self.assertEqual(self.texts(Journal(self.path)), ["first", "second"])

    def test_append_after_partial_record(self):
        j, n = Journal(self.path), Numbers()
        look(j, n)
        j.add(TALK, "first", 10)
        look(j, n, 10, 1)
        with open(self.path, "ab") as f:
            f.write(b'{"id":')
        j.add(TALK, "second", 11)
        look(j, n, 11, 1)
        self.assertEqual(self.texts(Journal(self.path)), ["first", "second"])

    def test_broken_lines_are_passed_over(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w", encoding="utf-8") as f:
            f.write('{"id":1,"parent":0,"kind":"talk","text":"good"}\nnot json\n{"id":2,"parent":5,"kind":"talk"}\n'
                    '{"id":3,"parent":1,"kind":"other"}\n{"id":4,"parent":1,"kind":"message","text":"also good"}\n{"id":')
        self.assertEqual(self.texts(Journal(self.path)), ["good", "also good"])

    def test_close_keeps_what_never_had_a_game(self):
        j = Journal(self.path)
        j.add(MESSAGE, "said with no game known", 5)
        j.close()
        self.assertEqual(self.texts(Journal(self.path)), ["said with no game known"])


class ShowTests(unittest.TestCase):
    def entries(self):
        E = journal.Entry
        return [E(1, 0, TALK, 100, 0x29, 5, "Kurzak", "Follow me.", ["Yes", "No"], "Answer Yes or No"),
                E(2, 1, CHOSEN, 100, 0x29, text="Yes"),
                E(3, 2, MESSAGE, 90000, 0x29, text="The door is locked."),
                E(4, 3, REWARD, 90060, 0x2A, text="Cilla receives 200 experience points!"),
                E(5, 4, TALK, 90100, 0x1F, 0, "", "The wind howls.")]

    def test_text(self):
        self.assertEqual(journal.text_of(self.entries()), "\n".join([
            "15 Macro, Priest's Defiance - The slave pens", "", "Kurzak", "Follow me.", "  (Answer Yes or No)", "  1. Yes", "  2. No",
            "  You chose: Yes", "", "16 Macro, Priest's Defiance - The slave pens", "", "The door is locked.", "",
            "16 Macro, Priest's Defiance - The arena", "", "Cilla receives 200 experience points!", "",
            "16 Macro, Priest's Defiance - Cedrilte", "", "Narration", "The wind howls."]) + "\n")

    def test_a_letter_is_a_written_page(self):
        """Its words without the game's mark, its lines kept, no portrait's: an older Loader's entry too."""
        old = journal.Entry(1, 0, TALK, 100, 0x29, 0, "Narration", "BOOKBakula,\nMeet him.")
        for entry in (old, journal.Entry.parse(old.line())):
            self.assertTrue(entry.written)
            self.assertEqual((entry.portrait, entry.speaker, entry.text), (None, "A written page", "Bakula,\nMeet him."))
            self.assertIn("A written page\nBakula,\nMeet him.", journal.text_of([entry]))
        self.assertFalse(journal.Entry(2, 1, MESSAGE, 100, 0x29, text="BOOK of spells").written)

    def test_rows_go_on_from_a_place(self):
        entries = self.entries()
        rows = journal.rows(entries[1:3], where=journal.place(entries[0]))
        self.assertEqual([kind for kind, _ in rows], ["chosen", "gap", "day", "gap", "message", "gap"])

    def test_kinds_and_words(self):
        entries = self.entries()
        ids = lambda got: [e.id for e in got]
        self.assertEqual(ids(journal.chosen(entries)), [1, 2, 3, 4, 5])
        self.assertEqual(ids(journal.chosen(entries, (TALK,))), [1, 2, 5])  # (the answer with its talk)
        self.assertEqual(ids(journal.chosen(entries, (REWARD,))), [4])
        self.assertEqual(ids(journal.chosen(entries, None, "kurzak")), [1, 2])
        self.assertEqual(ids(journal.chosen(entries, None, "CILLA")), [4])
        self.assertEqual(ids(journal.chosen(entries, None, "yes")), [1, 2])
        self.assertEqual(ids(journal.chosen(entries, (MESSAGE,), "kurzak")), [])

    def test_message_kinds(self):
        self.assertEqual(journal.kind_of_message("Cilla receives 200 experience points!"), REWARD)
        self.assertEqual(journal.kind_of_message("Each party member receives 1 experience point!"), REWARD)
        for own in ("Congratulations! The party gains 12,000 experience!", "For destroying it, you earn 6,000 EXP!",
                    "Congratulations! The Party earns 2000 Exp!", "Each party member receives 5,000 experience points."):
            self.assertEqual(journal.kind_of_message(own), REWARD, own)  # (the awards some scripts word themselves)
        self.assertEqual(journal.kind_of_message("The door is locked."), MESSAGE)
        self.assertEqual(journal.kind_of_message("Dinos earns his keep. He has 20 years of experience."), MESSAGE)
        for notice in ("GAME SAVED", "SAVING GAME", "CAN'T SAVE DURING COMBAT", "  "):
            self.assertIsNone(journal.kind_of_message(notice))

    def test_times(self):
        self.assertEqual(journal.time_of(86400 * 46 + 6 * 3600 + 20 * 60), "26 Fifthover, 14:20")  # (the clock's 0 is 08:00 of 15 Macro)
        self.assertEqual(journal.time_of(0), "15 Macro, 08:00")
        self.assertEqual(journal.time_of(0, True), "15 Octavus, 08:00")  # (Wake of the Ravager's opening day)
        self.assertEqual(journal.time_of(16 * 3600), "16 Macro, 00:00")
        self.assertEqual(journal.time_of((376 - 105) * 86400 - 8 * 3600 + 60), "Highest Sun, 00:01")  # (a festival's name)
        self.assertEqual(journal.day_of(16 * 3600 - 1), 1)
        self.assertEqual(journal.time_of(None), "")


class HeadTests(unittest.TestCase):
    """The id in the game's memory: two words at the numbers' far pointer."""

    class Guest:
        def __init__(self):
            self.mem = bytearray(0x20000)

        def read(self, addr, size):
            return bytes(self.mem[addr:addr + size])

        def write(self, addr, data):
            self.mem[addr:addr + len(data)] = data

    class Game:
        ds = 0x1000
        load_seg = 0x100 - journal.game.MONEY_SEG  # (the live numbers' pointer at 1000h + LIVE_NUMBERS)

    def test_read_and_write(self):
        gd = self.Game()
        gd.guest = self.Guest()
        self.assertIsNone(journal.read_head(gd))
        self.assertFalse(journal.write_head(gd, 7))
        struct.pack_into("<HH", gd.guest.mem, 0x1000 + journal.game.LIVE_NUMBERS, 0x0040, 0x1800)
        numbers = 0x1800 * 16 + 0x40
        self.assertEqual(journal.read_head(gd), 0)
        self.assertTrue(journal.write_head(gd, 0x00012345))
        self.assertEqual(gd.guest.mem[numbers + 198 * 2:numbers + 200 * 2], struct.pack("<HH", 0x2345, 1))
        self.assertEqual(journal.read_head(gd), 0x12345)
        self.assertEqual(sum(gd.guest.mem[numbers:numbers + 198 * 2]), 0)  # (no other number touched)

    def test_the_numbers_are_the_saves_last_two(self):
        self.assertEqual(journal.NUMBERS, (journal.NUMBER_COUNT - 2, journal.NUMBER_COUNT - 1))


@unittest.skipUnless(GPLDATA and os.path.isfile(GPLDATA), "needs the game's GPLDATA.GFF (DSUN_GPLDATA)")
class ScriptNumbersTests(unittest.TestCase):
    def test_no_script_uses_the_journals_numbers(self):
        """The game's scripts read and set global numbers (variable 87h, destination 7) well below
        the journal's two."""
        from dsloader.gff import read_gff
        with open(GPLDATA, "rb") as f:
            chunks = read_gff(f.read())
        field_types = next((v for k, v in chunks.items() if k[0] == "GPLX"), b"")[gpl.FIELD_TYPES_AT:]
        used = set()

        def walk(arg):
            if isinstance(arg, tuple):
                if len(arg) == 3 and arg[0] == "var" and arg[1] in (7, 0x87) and isinstance(arg[2], int):
                    used.add(arg[2])
                for part in arg:
                    walk(part)
            elif isinstance(arg, list):
                for part in arg:
                    walk(part)

        for (kind, _number), data in chunks.items():
            if kind in ("GPL ", "MAS "):
                for op in gpl.decode(data, field_types):
                    walk(list(op.args))
        self.assertTrue(used)
        self.assertLess(max(used), min(journal.NUMBERS), sorted(used)[-5:])


WOTR = os.environ.get("DSUN_WOTR")


@unittest.skipUnless(WOTR and os.path.isfile(os.path.join(WOTR, "GPLDATA.GFF")), "needs the sequel's folder (DSUN_WOTR)")
class RavScriptNumbersTests(unittest.TestCase):
    def test_the_sequels_scripts_leave_the_journals_numbers(self):
        """Wake of the Ravager's scripts (all 350 decode) use global numbers well below the journal's two, and
        a save keeps the 200 as SAVE 31 (ravlog.RAV_NUMBERS_CHUNK)."""
        from dsloader import ravlog
        from dsloader.gff import read_gff
        with open(os.path.join(WOTR, "GPLDATA.GFF"), "rb") as f:
            chunks = read_gff(f.read())
        field_types = next((v for k, v in chunks.items() if k[0] == "GPLX"), b"")[gpl.FIELD_TYPES_AT:]
        used, undecoded = set(), 0

        def walk(arg):
            if isinstance(arg, tuple):
                if len(arg) == 3 and arg[0] == "var" and arg[1] in (7, 0x87) and isinstance(arg[2], int):
                    used.add(arg[2])
                for part in arg:
                    walk(part)
            elif isinstance(arg, list):
                for part in arg:
                    walk(part)

        for (kind, _number), data in chunks.items():
            if kind in ("GPL ", "MAS "):
                try:
                    for op in gpl.decode(data, field_types):
                        walk(list(op.args))
                except Exception:
                    undecoded += 1
        self.assertTrue(used)
        self.assertLess(max(used), min(journal.NUMBERS), sorted(used)[-5:])
        self.assertEqual(undecoded, 0)
        for name in sorted(os.listdir(WOTR)):
            if name.upper().startswith("SAVE") and name.upper().endswith(".SAV"):
                with open(os.path.join(WOTR, name), "rb") as f:
                    save = read_gff(f.read())
                self.assertEqual(len(save[ravlog.RAV_NUMBERS_CHUNK]), journal.NUMBER_COUNT * 2, name)


try:
    import tkinter as tk
    from dsloader import launch, viewer
    from dsloader.layout import Layout
except ImportError:  # no tkinter in this Python
    viewer = None

LAYOUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layouts", "shattered_lands.json")


@unittest.skipIf(viewer is None, "needs tkinter")
class TabTests(unittest.TestCase):
    """The Journal tab on a real Loader window (needs a display, else skipped)."""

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

    def shown(self):
        self.viewer._journal_tick()
        return self.viewer.journal_text.get("1.0", "end-1c")

    def test_entries_shown_as_they_come_and_after_a_load(self):
        v, j, n = self.viewer, self.viewer.journal, self.numbers
        self.assertEqual((self.shown(), v.journal_count.get()), ("", "Nothing yet"))
        look(j, n)
        j.add(TALK, "Follow me.", 100, 0x29, 5, "Kurzak", ["Yes", "No"], "Answer Yes or No")
        self.assertEqual(self.shown(), "15 Macro, Priest's Defiance - The slave pens\n\nKurzak\nFollow me.\n  (Answer Yes or No)\n"
                                       "  1. Yes\n  2. No\n\n")
        j.add(CHOSEN, "Yes", 100, 0x29)
        look(j, n, 100, 1)
        saved = n.value
        j.add(REWARD, "Cilla receives 200 experience points!", 160, 0x29)
        text = self.shown()
        self.assertTrue(text.endswith("  2. No\n  You chose: Yes\n\nCilla receives 200 experience points!\n\n"), text)
        self.assertEqual(text.count("15 Macro"), 1)
        self.assertEqual(v.journal_count.get(), "2 entries")
        look(j, n, 160, 1)
        n.value = saved  # (the save from before the reward, loaded)
        look(j, n, 100)
        self.assertNotIn("Cilla", self.shown())
        self.assertEqual(v.journal_count.get(), "1 entry")

    def check_greeting(self, game, area, face, name):
        """Everything should give the same names as a fresh drawing of the same talk."""
        from dsloader import dicelog, speakers

        class Log:
            attached = False
            speaker_names = {}
            learned_speakers = {}
            speaker = dicelog.DiceLog.speaker

        view = self.viewer
        view.dice = Log()

        def identify(portrait, text, replies, area=None):
            return name if text == "It's me." else None

        with mock.patch.object(quests, "GAME", game), mock.patch.object(speakers, "told", identify):
            look(view.journal, self.numbers)
            view.journal_kind.set("Everything")
            view.journal.add(TALK, "Hail!", 100, area, face)
            self.assertIn(speakers.shared(face) + "\nHail!", self.shown())
            view.journal.add(TALK, "It's me.", 101, area, face)
            live = self.shown()
            view.journal_kind.set("Talk")
            redrawn = self.shown()
            self.assertIn(name + "\nHail!\n\n" + name + "\nIt's me.", redrawn)
            self.assertEqual(live, redrawn)

    def test_live_greeting_in_shattered_lands(self):
        self.check_greeting(quests.SL, 0x29, 57, "Azami")

    def test_live_greeting_in_wake(self):
        from dsloader import speakers
        self.check_greeting(quests.WOTR, 0x32, speakers.RAV_PORTRAITS + 73, "Nortemus")

    def test_show_and_words(self):
        v, j = self.viewer, self.viewer.journal
        look(j, self.numbers)
        j.add(TALK, "Follow me.", 100, 0x29, 5, "Kurzak")
        j.add(REWARD, "Cilla receives 200 experience points!", 160, 0x29)
        v.journal_kind.set("Rewards")
        self.assertEqual(self.shown(), "15 Macro, Priest's Defiance - The slave pens\n\nCilla receives 200 experience points!\n\n")
        self.assertEqual(v.journal_count.get(), "1 of 2")
        v.journal_kind.set("Everything")
        v.journal_wanted.set("kurz")
        self.assertEqual(self.shown(), "15 Macro, Priest's Defiance - The slave pens\n\nKurzak\nFollow me.\n\n")
        j.add(TALK, "Kurzak is waiting.", 200, 0x29, 0, "")
        self.assertIn("Kurzak is waiting.", self.shown())

    def test_switched_off_and_on(self):
        v = self.viewer
        v.keep_journal.set(False)
        v._journal_switched()
        self.assertIs(launch.load_settings()["journal"], False)
        v.keep_journal.set(True)
        v._journal_switched()
        self.assertIs(launch.load_settings()["journal"], True)


class JournalAreaTests(unittest.TestCase):
    def heading(self, folder):
        kept = journal.Journal(os.path.join(folder, "journal.jsonl"))  # (read from the file afresh)
        return [line for kind, line in journal.rows(kept.shown()) if kind == "day"]

    def write(self, folder, region):
        made = journal.Journal(os.path.join(folder, "journal.jsonl"))
        made.written = made.head = 0  # (the game's numbers known: an empty journal)
        made.add(journal.TALK, "Welcome to Tyr.", 0, region, speaker="A guard")
        made.flush()

    def test_an_entry_keeps_its_games_area_names(self):  # #742
        cases = ((True, 0x32, "Tyr"), (True, 0x29, "Area 29h"), (False, 0x29, "The slave pens"),
                 (False, 0x0A, "White Sands"), (False, 0x63, "Area 63h"))  # (the world map names the rest)
        year = {True: "Wind's Reverence", False: "Priest's Defiance"}  # (the entry's own game's year)
        day = {True: "15 Octavus", False: "15 Macro"}  # (and its own opening day)
        for sequel, region, name in cases:
            with self.subTest(sequel=sequel, region=hex(region)), tempfile.TemporaryDirectory() as folder:
                if sequel:
                    ravlog.apply_layout()
                try:
                    self.write(folder, region)
                    self.assertEqual(self.heading(folder), [f"{day[sequel]}, {year[sequel]} - {name}"])
                finally:
                    if sequel:
                        ravlog.restore_layout()
                self.assertEqual(self.heading(folder), [f"{day[sequel]}, {year[sequel]} - {name}"])  # read with SL's layout, or none
                ravlog.apply_layout()
                try:
                    self.assertEqual(self.heading(folder), [f"{day[sequel]}, {year[sequel]} - {name}"])  # and with the sequel's
                finally:
                    ravlog.restore_layout()

    def test_an_older_entry_is_named_from_the_layout_shown(self):
        entry = journal.Entry.parse('{"id":1,"parent":0,"kind":"talk","clock":0,"region":41}')
        self.assertIsNone(entry.game)
        self.assertEqual(journal.region_name(entry.region, entry.game), "The slave pens")


if __name__ == "__main__":
    unittest.main()
