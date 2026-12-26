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
from dsloader import dicelog, game, journal, launch  # noqa: E402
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
