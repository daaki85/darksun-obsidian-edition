"""The Journal over the dice log's own passes: a game loaded, and talk within seconds of it or cut off by it.

    cd obsidian-edition && python -m pytest tests/test_journal_loads.py
"""
import os
import struct
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import test_dicelog as fake  # noqa: E402
from dsloader import dicelog, game, journal, launch, quicksave, ravlog  # noqa: E402
from dsloader.textlog import KIND_MESSAGE, KIND_PORTRAIT, KIND_TEXT  # noqa: E402

NUMBERS_AT, CLOCK_AT, TEXT_RING, STEP = 0x7A000, 0x7B000, 0xD0800, 0.05


class Play:
    """A game played: the whole pass every STEP seconds over the tests' game memory, with a Journal file."""

    def __init__(self, path):
        self.path, self.now, self.pos = path, 100.0, 0
        self.log = fake.make_game()
        self.mem = self.log.guest.mem
        self.log.tsr_hdr, self.log.journal = fake.HDR, journal.Journal(path)
        numbers = (fake.LOAD_SEG + game.MONEY_SEG) * 16 + game.LIVE_NUMBERS
        self.mem[numbers:numbers + 4] = fake.far(NUMBERS_AT)
        at = fake.DS * 16 + game.GAME_TIME_PTR
        self.mem[at:at + 4] = fake.far(CLOCK_AT)
        self.mem[fake.DS * 16 + game.GAME_TIME_SCALE] = 1
        self.clock(1000)
        self.run(4)

    def clock(self, seconds):
        self.time = seconds
        struct.pack_into("<i", self.mem, CLOCK_AT, seconds)

    def run(self, seconds):
        for _ in range(round(seconds / STEP)):
            self.now += STEP
            self.log._lines(False, self.now)

    def record(self, kind, text="", value=0):
        for byte in struct.pack("<BBIHH", 0xFE, kind, 0, value, len(text)) + text.encode():
            self.mem[TEXT_RING + self.pos % 256] = byte
            self.pos += 1
        struct.pack_into("<H", self.mem, fake.HDR + 126, self.pos)

    def talk(self, text, end=True):
        self.record(KIND_PORTRAIT, value=5)
        self.record(KIND_TEXT, text)
        if end:
            self.record(KIND_TEXT, "END")

    def save(self):
        return bytes(self.mem[NUMBERS_AT:NUMBERS_AT + 400]), self.time

    def load(self, save):
        self.mem[NUMBERS_AT:NUMBERS_AT + 400] = save[0]
        self.clock(save[1])

    def screen(self, what):
        struct.pack_into("<H", self.mem, fake.DS * 16 + quicksave.SCREEN_IS, what)

    def read_map(self, save, seconds=1.0):
        """SAVE loaded as the game does it: its window, its map read with the numbers put in at once, the map there."""
        self.screen(2)
        self.run(0.5)
        self.screen(quicksave.MAP_LOADS)
        self.run(0.3)
        self.load(save)
        self.run(seconds)
        self.screen(1)

    def party(self, name):
        at = fake.CREATURES + game.CREATURE_NAME
        self.mem[at:at + 16] = name.encode().ljust(16, b"\0")

    def shows(self, save):
        head, = struct.unpack_from("<I", save[0], journal.NUMBERS[0] * 2)
        return [entry.text for entry in journal.Journal(self.path).chain(head)]


class LoadTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, "journal.jsonl")

    def opened(self):
        """A play with one talk, and a save made after it."""
        if os.path.exists(self.path):
            os.unlink(self.path)
        play = Play(self.path)
        play.talk("opening")
        play.run(1)
        play.clock(1100)
        return play, play.save()

    def test_talk_soon_after_a_load(self):
        for wait in 0.1, 1, 2.9, 4:
            with self.subTest(wait=wait):
                play, first = self.opened()
                play.talk("first try")
                play.clock(1130)
                play.run(5)
                play.load(first)
                play.run(wait)
                play.talk("second try")
                play.run(5)
                self.assertEqual(play.shows(play.save()), ["opening", "second try"])
                play.load((bytes(400), 0))  # (a new game)
                play.run(wait)
                play.record(KIND_MESSAGE, "Welcome to the arena")
                play.run(5)
                self.assertEqual(play.shows(play.save()), ["Welcome to the arena"])

    def test_talk_cut_off_by_a_load(self):
        for end in True, False:  # (its window's END seen, or not)
            for wait in 0.1, 0.5, 1.4, 2:
                with self.subTest(end=end, wait=wait):
                    play, first = self.opened()
                    play.clock(1130)
                    play.talk("undone", end)
                    play.run(wait)
                    play.load(first)
                    play.run(6)
                    self.assertEqual(play.shows(play.save()), ["opening"])


    def test_a_second_load_soon_after_the_first(self):
        """What was said in the first went into the second's Journal (round 9, 9J1)."""
        for wait in 0.3, 1, 2.5, 4:
            with self.subTest(wait=wait):
                play, first = self.opened()
                play.run(4)
                play.talk("later deed")
                play.clock(2000)
                play.run(5)
                second = play.save()
                play.read_map(first)
                play.run(1)
                play.talk("undone")
                play.run(wait)
                play.read_map(second)
                play.run(6)
                self.assertEqual(play.shows(play.save()), ["opening", "later deed"])

    def test_a_save_at_once(self):
        """The game's own save right after a line, itself soon after a load, a new game or a member who joined: it lacked
        the line, as the Journal waited for the party to settle (9J2)."""
        for what in "load", "new", "join":
            for wait in 0.2, 1, 2.8:
                with self.subTest(what=what, wait=wait):
                    play, first = self.opened()
                    play.run(4)
                    if what == "load":
                        play.load(first)
                    elif what == "new":
                        play.load((bytes(400), 0))
                    else:
                        play.party("Bo")
                    play.run(wait)
                    play.talk("said at once")
                    play.run(0.3)
                    save = play.save()
                    play.run(5)
                    self.assertEqual(play.shows(save), ["opening"] * (what != "new") + ["said at once"])

    def test_the_loader_closed_soon_after_a_line(self):
        """(9J3)"""
        play, first = self.opened()
        play.load(first)
        play.run(1)
        play.talk("said")
        play.run(0.2)
        play.log.detach()
        self.assertEqual(play.shows(play.save()), ["opening", "said"])

    def test_a_talk_without_its_end_cut_off_by_a_map(self):
        """The same save loaded again in the same second of the game: its clock never goes back (9J4)."""
        for wait in 0.1, 0.5, 1.4:
            with self.subTest(wait=wait):
                play, first = self.opened()
                play.run(4)
                play.talk("undone", False)
                play.run(wait)
                play.read_map(first)
                play.run(6)
                self.assertEqual(play.shows(play.save()), ["opening"])

    def test_a_text_while_the_map_is_read(self):
        for wait in 0, 0.1, 0.3:
            with self.subTest(wait=wait):
                play, first = self.opened()
                play.talk("undone")
                play.clock(1130)
                play.run(5)
                play.screen(2)
                play.run(0.5)
                play.screen(quicksave.MAP_LOADS)
                play.run(0.3)
                play.load(first)
                play.run(wait)
                play.record(KIND_MESSAGE, "You wake")
                play.run(1)
                play.screen(1)
                play.run(4)
                self.assertEqual(play.shows(play.save()), ["opening", "You wake"])

    def test_both_games_look_every_pass_before_a_save_is_asked_for(self):
        for log in dicelog.DiceLog, ravlog.RavDiceLog:
            names = [step.name for step in log.PASS]
            at = names.index("journal_sync")
            self.assertEqual(names[at - 1], "take_text")
            self.assertLess(at, names.index("quick_saves"))
            self.assertEqual(log.PASS[at].phase, log.PASS[at - 1].phase)


class RememberTests(unittest.TestCase):
    def test_a_setting_the_file_refused_is_saved_later(self):
        saved, refuse = {}, [True]

        def update(values):
            if refuse[0]:
                raise PermissionError(13, "held")
            saved.update(values)
        log = fake.make_game()
        with mock.patch.object(launch, "update_settings", update), mock.patch.object(dicelog, "_REFUSED", {}):
            dicelog._remember({"combat_log_open": True, "combat_log_level": 1})
            dicelog._remember({"combat_log_open": False})
            refuse[0] = False
            log.save_learned(lambda names: None, lambda *picked: None)
            self.assertEqual(saved, {"combat_log_open": False, "combat_log_level": 1})
            self.assertEqual(dicelog._REFUSED, {})


if __name__ == "__main__":
    unittest.main()
