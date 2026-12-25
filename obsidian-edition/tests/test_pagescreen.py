"""The pages shown over the paused game: the packet Recompiled reads, the calendar's buttons and the asks."""
from pathlib import Path
import struct
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock, patch

from dsloader import calendarscreen, pagescreen


class Book(pagescreen.Pages):
    """Two pages; a click on the first asks for number 7."""
    count = 2

    def __init__(self, colour):
        self.colour = colour

    def page(self, index):
        return bytes([self.colour + index])

    def buttons(self, index):
        return [pagescreen.Button(1, 2, 3, 400, pagescreen.ASK + 7, "Down")] if index == 0 else []

    def ask(self, number):
        return Book(number)


class PagesTests(unittest.TestCase):
    def test_packet(self):
        data = pagescreen.packet(Book(40))
        self.assertEqual(data, b"PAG1" + bytes([0, 0, 0, 2]) + b"\1" + struct.pack("<5HB", 1, 2, 3, 400, 0x8007, 5)
                         + b"\0" + bytes([40, 41]))
        self.assertEqual(pagescreen.packet(Book(40), True)[5], 1)

    def test_packet_limits(self):
        for name, value in (("count", 65), ("first", 2), ("count", 0)):
            book = Book(1)
            setattr(book, name, value)
            with self.assertRaises(ValueError):
                pagescreen.packet(book)
        book = Book(1)
        book.buttons = lambda i: [pagescreen.Button(0, 0, 0, 0, 0)] * 65
        with self.assertRaises(ValueError):
            pagescreen.packet(book)

    def test_calendar_buttons(self):
        for wide in (False, True):
            year = calendarscreen.Calendar(Mock(wide=wide, today=3))
            for page, prev, following in ((0, 11, 1), (11, 10, 0)):
                self.assertEqual([(b.target, b.key) for b in year.buttons(page)],
                                 [(prev, "Left"), (3, "Home"), (following, "Right"), (pagescreen.CLOSE, None)])

    def test_the_wheel_is_up_and_down(self):
        """Windows' wheel event, and X11's buttons 4 and 5; nothing on a page without that key."""
        bound, asked = {}, []
        window = Mock(bind=bound.__setitem__)
        book = Book(40)
        book.ask = lambda number: asked.append(number) or book

        def turns():
            for name, event in (("<MouseWheel>", Mock(delta=-120)), ("<Button-5>", None), ("<MouseWheel>", Mock(delta=120)), ("<Button-4>", None)):
                bound[name](event)
        window.wait_window = turns
        with patch.dict("sys.modules", tkinter=Mock()):
            pagescreen.interact(window, Mock(), 1, book)
        self.assertEqual(asked, [7, 7])

    def test_asks_are_answered_until_the_pages_close(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "calendar"
            path.write_bytes(pagescreen.packet(Book(40)))
            thread = threading.Thread(target=pagescreen._answer, args=(path, Book(40), Mock(), pagescreen._opening, .001))
            thread.start()
            path.write_bytes(b"R\7\0")
            until = time.monotonic() + 5
            while path.read_bytes() == b"R\7\0" and time.monotonic() < until:
                time.sleep(.005)
            self.assertEqual(path.read_bytes(), pagescreen.packet(Book(7), True))
            path.write_bytes(b"WP")
            thread.join(5)
            self.assertFalse(thread.is_alive())

    def test_the_moment_the_program_writes_ends_nothing(self):
        """Its ask empties the mailbox first: an empty one is neither closed nor gone."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "calendar"
            path.write_bytes(b"")
            looks = iter((b"", b"R\7\0", None))  # what the program has there at each look; None: it is gone

            def alive():
                there = next(looks)
                if there is not None:
                    path.write_bytes(there)
                return there is not None
            pagescreen._answer(path, Book(40), Mock(is_alive=alive), pagescreen._opening, 0)
            self.assertEqual(path.read_bytes(), pagescreen.packet(Book(7), True))

    def late(self, meanwhile):
        """An ask whose pages are closed and followed by others (MEANWHILE) as its answer is drawn; the mailbox after."""
        class Slow(Book):
            def ask(self, number):
                meanwhile(path)
                return Book(number)

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "calendar"
            path.write_bytes(b"R\0\0")
            alive = Mock(side_effect=[True, False])
            pagescreen._answer(path, Slow(40), Mock(is_alive=alive), pagescreen._opening, 0)
            return path.read_bytes()

    def test_a_late_answer_leaves_the_next_opening(self):
        after = pagescreen.packet(Book(3))
        self.assertEqual(self.late(lambda path: path.write_bytes(after)), after)
        self.assertEqual(self.late(lambda path: path.write_bytes(b"WP")), b"WP")

    def test_a_late_answer_isnt_the_next_pages_answer(self):
        """The next pages ask the same number: only their own thread may answer it."""
        def opened(path):
            pagescreen._opening += 1
            path.write_bytes(b"R\0\0")
        self.assertEqual(self.late(opened), b"R\0\0")


if __name__ == "__main__":
    unittest.main()
