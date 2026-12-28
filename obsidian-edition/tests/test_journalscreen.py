"""The game menu's Journal page (journalscreen.py, journalboard.py): the talks put together from the journal's
entries, the quests listed, and every picture that can be reached laid out inside its sheets, in both sizes and
both games. With the games' files (DSUN_SL, DSUN_WOTR) the pages are drawn from them too."""

import os
import sys
import tempfile
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import calendarboard, dicelog, journal, journalboard as board, journalscreen as screen, pagescreen, quests, speakers
from dsloader.journal import CHOSEN, REWARD, TALK

DAY = 86400
PENS, ARENA = 0x29, 0x2A
LONG = "The guards took everything we had, and then they came back for the water. " * 12
WORD = "Kr" * 90  # (one word wider than either sheet)
FACE = [[(9, 9, 9)] * 32 for _ in range(32)]


def entry(text, clock=0, portrait=None, kind=TALK, region=PENS, speaker="", title="", game=quests.SL):
    return journal.Entry(0, 0, kind, clock, region, portrait, speaker, text, (), title, game)


class Log:
    """What the page takes from the dice log."""
    speaker = dicelog.DiceLog.speaker

    def __init__(self, entries=(), sequel=False, state=None, kept=True, names=None):
        self.game, self.quest_state = SimpleNamespace(sequel=sequel), state
        self.speaker_names, self.learned_speakers = names or {}, {}
        self.journal = SimpleNamespace(own=lambda: list(entries)) if kept else None


def state(flags=()):
    made = bytearray(quests.FLAG_BYTES)
    for n in flags:
        made[n // 8] |= 1 << n % 8
    return quests.State(bytes(made), bytes(quests.READ_COUNT * 2))


MANY = state([26, 783, 528, 517, 518, 522, 758, 781, 807, 503, 464, 466, 30, 581, 135])  # (Shattered Lands': 15 or so)


def every(game):
    """A game with each quest of its table that has flags, open and finished ones in turn."""
    return state([c[1] for i, q in enumerate(quests.table(game)) for c in (q.given if i % 2 and q.given else q.done)[:1]
                  if c[0] == "flag"])


def held(tab):
    """A long journal, or many talks, for a list that scrolls."""
    return [entry(LONG if i % 3 == 0 else f"Talk {i}.", i * 7000, 1000 + i % 9, region=PENS + i % 5 // 4) for i in range(tab)]


class PageTests(unittest.TestCase):
    def setUp(self):
        size = {wide: [[calendarboard.PAPER] * w for _ in range(h)] for wide, (w, h) in enumerate(calendarboard.SIZES)}
        for mock in (patch.object(calendarboard, "background", side_effect=lambda f, wide, s=None: (size[wide], board.SMALL)),
                     patch.object(quests, "read_state", return_value=None),
                     patch.object(screen.Book, "_portrait", side_effect=lambda n: None if n == 1003 else FACE)):
            mock.start()
            self.addCleanup(mock.stop)

    def views(self, log, tab=screen.QUESTS):
        for wide in (False, True):
            view = screen.make(log, "game", wide)
            yield view if tab == screen.QUESTS else self.click(view, view.book.layout.tabs[tab])

    def click(self, view, rect):
        return view.ask(next(b[4] for b in view.buttons(0) if b[:4] == rect) - screen.ASK)

    def press(self, view, key):
        found = [b for b in view.buttons(0) if b[5] == key]
        self.assertLessEqual(len(found), 1)
        return view.ask(found[0][4] - screen.ASK) if found else None

    def texts(self, view):
        return [m[3] for m in view.marks() if m[0] == "left"]

    def body(self, view):
        x = view.book.layout.page.x
        return " ".join(m[3] for m in view.marks() if m[0] == "left" and m[1] >= x and m[2] >= view.book.layout.page.top)

    def check(self, view):
        """The picture's every mark is inside the sheet it stands on, and its buttons are as a receiver takes them."""
        layout = view.book.layout
        ends = {screen.QUESTS: layout.list, screen.TALKS: layout.page}
        lowest = {}
        for mark in view.marks():
            if mark[0] == "left":
                _, x, y, text, _, font, *_ = (*mark, None)
                font = font or view.book.font
                right, bottom = x + board.width_of(text, font), y + font.height
                if y < layout.list.top:
                    self.assertGreater(x, layout.tabs[1][2] + 4)
                    self.assertLess(right, calendarboard.SIZES[view.wide][0] - 8)
                    continue
                column = ends[x >= layout.page.x]
                self.assertGreaterEqual(x, column.x)
                self.assertLessEqual(right, column.x + column.width, text)
                self.assertLessEqual(bottom, column.bottom + 3, text)
                key = column, x
                self.assertGreaterEqual(y, lowest.get(key, 0), text)  # (no line over another)
                lowest[key] = bottom
        w, h = calendarboard.SIZES[view.wide]
        buttons = view.buttons(0)
        self.assertLessEqual(len(buttons), 64)
        for i, (left, top, right, bottom, target, key) in enumerate(buttons):
            self.assertTrue(0 <= left <= right < w and 0 <= top <= bottom < h)
            self.assertTrue(target == screen.CLOSE or target >= screen.ASK)
            self.assertIn(key, pagescreen.KEYS)
            for l, t, r, b, *_ in buttons[:i]:
                self.assertTrue(right < l or r < left or bottom < t or b < top, "two buttons on one spot")
        self.assertEqual(sum(b[4] == screen.CLOSE for b in buttons), 1)
        keys = [b[5] for b in buttons if b[5]]
        self.assertEqual(len(keys), len(set(keys)))

    def test_every_picture_fits(self):
        entries = held(40) + [entry(LONG, 40 * 7000, 5, speaker=WORD), entry(WORD, 40 * 7000, 5),
                              entry("  " + LONG, 40 * 7000, kind=CHOSEN), entry(LONG, 41 * 7000, 0),
                              entry("", 42 * 7000, 5, title="Give him the money?"), entry("", 42 * 7000, 5),
                              entry("x", None, 5, region=None), entry("Jos\u00e9\n\u2014 \u4e00", 43 * 7000, 5)]
        for sequel in (False, True):
            log = Log(entries, sequel, every(quests.WOTR if sequel else quests.SL), names={1001: WORD, 1002: LONG})
            for tab in (screen.QUESTS, screen.TALKS):
                for view in self.views(log, tab):
                    seen = 0
                    for back in (screen.LEFT, screen.UP, screen.RIGHT, screen.DOWN):
                        at = view
                        while at is not None and seen < 2000:
                            self.check(at)
                            seen, view, at = seen + 1, at, self.press(at, back)
                    self.assertGreater(seen, 10)
                    self.assertLess(seen, 2000)

    def test_a_long_talk_turns_its_pages_and_goes_on(self):
        for view in self.views(Log([entry(LONG, 0, 1), entry("Go.", 9000, 2)]), screen.TALKS):
            self.assertIn("Go.", self.texts(view))
            view = self.press(view, screen.LEFT)
            self.assertEqual(view.page_shown, view.length - 1)  # (back to the end of the talk before)
            self.assertGreater(view.length, 1)
            while view.page_shown:
                view = self.press(view, screen.LEFT)
            self.assertIsNone(self.press(view, screen.LEFT))
            words = []
            for n in range(view.length):
                self.assertIn(f"Page {n + 1}/{view.length}", self.texts(view))
                words += self.body(view).split()
                view = self.press(view, screen.RIGHT)
            self.assertIn("Go.", self.texts(view))
            self.assertIsNone(self.press(view, screen.RIGHT))
            self.assertEqual(words.count("water."), 12)  # (nothing lost between the pages)

    def test_every_page_has_the_speaker_s_name_over_the_words(self):
        """A name goes to the next page with its words, and stands again over words that go on there (#1641)."""
        names = {117: "Ada", 118: "Ben", 119: "Cor the " + "Very " * 30 + "Old"}
        said = {117: "aaa ", 118: "bbb ", 119: "ccc "}
        for before in range(24):
            for length in (1, 8, 400):
                who = [117] * before + [118, 118, 119, None, 119, "me", 118, 117]
                log = Log([entry("nnn" if n is None else "rrr" if n == "me" else said[n] * (length if n != 117 else 1),
                                 0, n if n in said else None, CHOSEN if n == "me" else TALK) for n in who], names=names)
                for view in self.views(log, screen.TALKS):
                    with self.subTest(before=before, length=length, wide=view.wide):
                        item = view.book.items[screen.TALKS][0]
                        for number, page in enumerate(view.book.pages(screen.TALKS, 0)):
                            over, under = item.name, True
                            for mark in page[next(i for i, m in enumerate(page) if m[0] in ("face", "rule")) + 1:]:
                                if mark[0] != "left" or mark[3][:3] not in ("aaa", "bbb", "ccc", "Ada", "Ben", "Cor"):
                                    continue
                                if mark[3][0].isupper():
                                    over, under = mark[3], False
                                else:
                                    self.assertEqual(mark[3][0], over[0].lower(), (number, page))
                                    under = True
                            self.assertTrue(under, "a name at the foot of a page")

    def test_a_long_list_scrolls_both_ways(self):
        for view in self.views(Log(held(60)), screen.TALKS):
            seen, first = set(), view
            while True:
                rows = [r.item for r in view.rows if r.item >= 0]
                self.assertEqual(rows, list(range(rows[0], rows[-1] + 1)))
                seen.update(rows)
                self.assertEqual(rows[-1], view.end - 1)
                if not rows[0]:
                    break
                more = view.rows[0]
                self.assertEqual(more.lines, (f"({rows[0]} more)",))
                view = view.ask(next(b[4] for b in view.buttons() if b[1] == more.y - 1 and b[0] < 100) - screen.ASK)
                self.assertGreaterEqual(view.end, rows[0])  # (none passed over)
            self.assertEqual(seen, set(range(60)))
            self.assertEqual(first.end, 60)
            more = view.rows[-1]
            self.assertEqual(more.lines, (f"({60 - view.end} more)",))
            self.assertEqual(view.spots[screen.TALKS].item, 59)  # (the list moves, the page stays)
            while view.end < 60:
                before = view.end
                more = view.rows[-1]
                view = view.ask(next(b[4] for b in view.buttons() if b[1] == more.y - 1 and b[0] < 100) - screen.ASK)
                self.assertGreater(view.end, before)
            self.assertEqual(self.press(view, screen.HOME).spots, first.spots)

    def test_views_never_change_and_tabs_keep_their_place(self):
        for view in self.views(Log(held(30), state=MANY), screen.TALKS):
            view = self.press(self.press(view, screen.UP), screen.UP)
            marks, buttons = view.marks(), view.buttons()
            other = self.click(view, view.book.layout.tabs[0])
            self.press(view, screen.UP)
            self.assertEqual((view.marks(), view.buttons()), (marks, buttons))
            self.assertEqual(other.tab, screen.QUESTS)
            again = self.click(other, view.book.layout.tabs[1])
            self.assertEqual(again.marks(), marks)
            self.assertIs(view.ask(999), view)

    def test_quests(self):
        for view in self.views(Log(state=MANY)):
            open_, finished = quests.listing(MANY, (), quests.SL)
            texts = self.texts(view)
            self.assertIn(f"OPEN ({len(open_)})", texts)
            self.assertIn(f"FINISHED ({len(finished)})", texts)
            self.assertIn(open_[0].area, texts)
            self.assertEqual([i.name for i in view.book.items[0]], [q.name for q in open_ + finished])
            for quest in open_ + finished:
                self.assertIn((quest.ended if quest in finished else quest.told), self.body(view))
                kinds = {m[0] for m in view.marks()}
                self.assertTrue(kinds & {"tick", "spot"})
                view = self.press(view, screen.DOWN) or view

    def test_empty(self):
        for log, words in ((Log(state=state()), (screen.NO_QUESTS, screen.NO_TALKS)),
                           (Log(kept=False), (screen.QUESTS_UNREAD, screen.NOT_KEPT))):
            for tab in (screen.QUESTS, screen.TALKS):
                for view in self.views(log, tab):
                    self.check(view)
                    self.assertEqual(self.body(view), words[tab])
                    self.assertEqual([b[5] for b in view.buttons() if b[5]], [screen.HOME])

    def test_faces(self):
        for view in self.views(Log([entry("Hey.", 0, 1003), entry("You wake.", 9000, 0)]), screen.TALKS):
            self.assertEqual(view.book.items[1][0].name, screen.UNKNOWN)
            self.assertNotIn("face", {m[0] for m in view.marks()})
            self.assertNotIn(screen.NO_PORTRAIT, self.body(view))  # (narration never has one)
            self.assertIn(screen.NARRATION, self.body(view))
            self.assertIn(screen.NO_PORTRAIT, self.body(self.press(view, screen.UP)))

    def test_a_picture_has_every_pixel(self):
        for view in self.views(Log(held(9), state=MANY), screen.TALKS):
            w, h = calendarboard.SIZES[view.wide]
            self.assertEqual(len(view.page(0)), w * h * 3)
            self.assertEqual(view.count, 1)
            self.assertEqual(view.page(0), view.page(0))

    def test_thousands_of_entries(self):
        log = Log([entry("Come closer.", i * 300, 1 + i % 80) for i in range(8000)])
        start = time.monotonic()
        view = screen.make(log, "game", True)
        self.click(view, view.book.layout.tabs[1]).page(0)
        self.assertLess(time.monotonic() - start, 2)  # (a tenth of that on a desk computer)


class TalkTests(unittest.TestCase):
    def talks(self, *entries):
        return [(who, [e.text for e, _ in lines]) for who, lines in screen.talks(entries, lambda e: e.speaker)]

    def say(self, who, text, clock, **more):
        return entry(text, clock, 7 if who else 0, speaker=who, **more)

    def test_a_talk_is_one_person_s(self):
        self.assertEqual(self.talks(
            self.say("", "He waves.", 10), self.say("Dinos", "Hello.", 10), entry("Bye.", 500, kind=CHOSEN),
            self.say("Gilal", "I feel great!", 540), self.say("Gilal", "Better.", 2000)),
            [("Dinos", ["He waves.", "Hello.", "Bye."]), ("Gilal", ["I feel great!"]), ("Gilal", ["Better."])])

    def test_a_letter_is_listed_as_a_written_page_line_by_line(self):
        letter = entry("BOOKBakula,\n\nMeet him.", 10, 0)
        ((who, _),) = screen.talks([letter], lambda e: e.speaker)
        self.assertEqual(who, "A written page")
        self.assertEqual([w.text for w in screen._words(letter, who)], ["Bakula,", "Meet him."])

    def test_a_scene_is_one_talk(self):
        self.assertEqual(self.talks(self.say("A", "1", 10), self.say("B", "2", 10), self.say("A", "3", 11)),
                         [("A", ["1", "2", "3"])])
        self.assertEqual(len(self.talks(self.say("A", "1", 10), self.say("B", "2", 40), self.say("A", "3", 70))), 3)

    def test_another_place_or_an_older_clock_is_another_talk(self):
        self.assertEqual(len(self.talks(self.say("A", "1", 10), self.say("A", "2", 11, region=ARENA),
                                        self.say("A", "3", 5, region=ARENA), self.say("A", "4", None))), 4)

    def test_rewards_are_left_out_and_no_reply_is_lost(self):
        self.assertEqual(self.talks(self.say("A", "1", 10), entry("Cilla receives 50 experience points!", 10, kind=REWARD),
                                    entry("Yes.", 10, kind=CHOSEN)), [("A", ["1", "Yes."])])


class JournalTests(unittest.TestCase):
    def test_own_never_shows_another_game_s(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "journal.jsonl")
            old = journal.Journal(path)
            old.add(TALK, "another game")
            old.close()
            new = journal.Journal(path)
            self.assertEqual([e.text for e in new.shown()], ["another game"])
            new.add(TALK, "this one")
            self.assertEqual([e.text for e in new.own()], ["this one"])
            numbers = [0]
            for _ in range(journal.STEADY):
                new.sync(lambda: numbers[0], lambda head: not numbers.__setitem__(0, head), 0)
            self.assertEqual([e.text for e in new.own()], ["this one"])


class InstalledTests(unittest.TestCase):
    def test_drawn_from_the_games(self):
        for sequel, var in enumerate(("DSUN_SL", "DSUN_WOTR")):
            if not os.environ.get(var):
                continue
            game = quests.WOTR if sequel else quests.SL
            face = speakers.RAV_PORTRAITS + 132 if sequel else 117
            for wide, (w, h) in enumerate(calendarboard.SIZES):
                with patch.object(quests, "read_state", return_value=MANY):
                    view = screen.make(Log([entry(LONG, 0, face, game=game)], bool(sequel)), os.environ[var], bool(wide))
                view = view.ask(1)
                size = 72 if sequel and wide else 36 if sequel else 32
                self.assertEqual([len(m[3]) for m in view.marks() if m[0] == "face"], [size])
                self.assertEqual(len(view.page(0)), w * h * 3)


if __name__ == "__main__":
    unittest.main()
