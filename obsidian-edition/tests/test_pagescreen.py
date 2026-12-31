"""The pages shown over the paused game: the packet Recompiled reads, the calendar's buttons and the asks."""
from pathlib import Path
import ctypes
import struct
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock, patch

from dsloader import buttonlook, calendarscreen, pagescreen

PAGE = 320 * 200 * 3


class Book(pagescreen.Pages):
    """Two pages; a click on the first asks for number 7."""
    count = 2

    def __init__(self, colour):
        self.colour = colour

    def page(self, index):
        return bytes([self.colour + index]) * PAGE

    def buttons(self, index):
        return [pagescreen.Button(1, 2, 3, 40, pagescreen.ASK + 7, "Down")] if index == 0 else []

    def looks(self, button, pixels):
        return bytes([pixels[0] + 100]) * len(pixels), bytes([pixels[0] + 200]) * len(pixels)

    def ask(self, number):
        return Book(number)


def in_turn(use, *args):
    """USE (a read or write of the mailbox) again while Windows has the other side's file open: "Permission denied"."""
    until = time.monotonic() + 5
    while True:
        try:
            return use(*args)
        except PermissionError:
            if time.monotonic() > until:
                raise
            time.sleep(.005)


class PagesTests(unittest.TestCase):
    def test_packet(self):
        data = pagescreen.packet(Book(40))
        self.assertEqual(data, b"PAG1" + bytes([0, 0, 0, 2]) + b"\1" + struct.pack("<5HB", 1, 2, 3, 40, 0x8007, 5)
                         + b"\0" + bytes([40]) * PAGE + bytes([41]) * PAGE
                         + bytes([140]) * (3 * 39 * 3) + bytes([240]) * (3 * 39 * 3))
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

    def test_the_key_that_opened_it_shuts_it(self):
        """OwnKey. Each step: a press (P), a let go (R) or a wait (seconds; Tk's timers run); the shuts after them."""
        for steps, shuts in ((("R", .1, "P", .1, "R", .1), 1),                      # a tap opened it, the next shuts it
                             ((*("R", .02, "P", .02) * 20, "R", .1), 0),            # held since: X11's repeats
                             ((*("P", .03) * 20, "R", .1), 0),                      # ... and Windows'
                             ((*("P", .03) * 20, "R", .1, "P", .1, "R", .1), 1),    # held, let go, then pressed
                             ((1, "P", .1, "R", .1), 1),                            # let go before the window was up
                             (("R", .1, "P", *(.03, "P") * 5), 0),                  # not before it is up again
                             ((), 0)):
            clock, timers, shut = [0.0], {}, Mock()
            key = pagescreen.OwnKey(shut, lambda ms, call: timers.setdefault(object(), (clock[0] + ms / 1000, call)) and next(reversed(timers)),
                                    timers.pop, now=lambda: clock[0])
            for step in steps:
                if step == "P":
                    key.pressed()
                elif step == "R":
                    key.released()
                else:
                    clock[0] += step
                    for timer, (at, call) in list(timers.items()):
                        if at <= clock[0]:
                            del timers[timer]
                            call()
            self.assertEqual(shut.call_count, shuts, steps)

    def test_a_quick_second_tap_shuts_it(self):
        """The key let go before the window had the keyboard: the next press is a new one, however soon."""
        for up, let_go, press, shuts in ((True, 0, .01, 1), (False, .1, .3, 1), (False, 9, .25, 0), (False, None, .25, 0)):  # (None: it can't be told)
            clock, timers, shut = [0.0], [], Mock()
            key = pagescreen.OwnKey(shut, lambda ms, call: timers.append((clock[0] + ms / 1000, call)), lambda timer: None, up,
                                    lambda: None if let_go is None else clock[0] < let_go, lambda: clock[0])

            def wait(until):
                while clock[0] < until:
                    clock[0] = round(clock[0] + .01, 2)
                    for timer in [t for t in timers if t[0] <= clock[0]]:
                        timers.remove(timer)
                        timer[1]()
            wait(press)
            key.pressed()
            wait(press + .1)
            key.released()
            wait(press + .3)
            self.assertEqual(shut.call_count, shuts, (up, let_go, press))
            self.assertFalse(timers)  # (no look is left once the window has heard of the key)

    def test_a_key_counts_by_its_letter_or_its_place(self):
        """A Dvorak keyboard has the letter h at J's place. Nobody holds a key as this runs."""
        try:  # (one connection left open, as the page's window is: a test's X server with no client left starts anew, and refuses the next)
            x = ctypes.CDLL("libX11.so.6")
            x.XOpenDisplay.restype, x.XCloseDisplay.argtypes = ctypes.c_void_p, [ctypes.c_void_p]
            if display := x.XOpenDisplay(None):
                self.addCleanup(x.XCloseDisplay, display)
        except (AttributeError, OSError):
            pass
        for name in pagescreen.SCANS:
            ours, down, up = pagescreen.key_state(name)
            self.assertTrue(ours(Mock(keysym=name, keycode=0)) and ours(Mock(keysym=name.upper(), keycode=0)))
            self.assertFalse(ours(Mock(keysym="Escape", keycode=9)))
            self.assertIn((down(), up), ((False, True), (None, False)))
        with patch.object(pagescreen.os, "name", "nt"), patch("ctypes.windll", create=True) as windll:
            windll.user32.MapVirtualKeyW.side_effect = lambda scan, way: {0x24: ord("H")}[scan]  # (Dvorak)
            windll.user32.GetAsyncKeyState.side_effect = lambda code: -0x8000 if code == ord("H") else 0
            ours, down, up = pagescreen.key_state("j")
            self.assertTrue(ours(Mock(keysym="h", keycode=ord("H"))) and down() and not up)
            self.assertFalse(ours(Mock(keysym="k", keycode=ord("K"))))

    def test_asks_are_answered_until_the_pages_close(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "calendar"
            path.write_bytes(pagescreen.packet(Book(40)))
            thread = threading.Thread(target=pagescreen._answer, args=(path, Book(40), Mock(), pagescreen._opening, .001))
            thread.start()
            in_turn(path.write_bytes, b"R\7\0")
            until = time.monotonic() + 5
            while in_turn(path.read_bytes) == b"R\7\0" and time.monotonic() < until:
                time.sleep(.005)
            self.assertEqual(in_turn(path.read_bytes), pagescreen.packet(Book(7), True))
            in_turn(path.write_bytes, b"WP")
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

    def test_the_game_stands_still(self):
        """In DOSBox DSCLOG holds the game, its music playing on; where it can't, all of DOSBox stands still."""
        for can in (True, False):
            log, proc = Mock(), Mock()
            log.quicksave.hold.return_value = can
            with self.assertRaises(KeyError), pagescreen.held(log, proc):
                self.assertEqual(proc.suspend.called, not can)
                self.assertFalse(log.quicksave.let_go.called or proc.resume.called)
                raise KeyError
            self.assertEqual((log.quicksave.let_go.called, proc.resume.called), (can, not can))

    def test_no_pages_close_them(self):
        """An ask may end in the pages closing (a journey begun on the map)."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "calendar"
            path.write_bytes(b"R\0\0")
            book = Book(40)
            book.ask = lambda number: None
            pagescreen._answer(path, book, Mock(), pagescreen._opening, 0)
            self.assertEqual(path.read_bytes(), b"PAG1\0\1\0\0")

    def mouse(self, *events):
        """What each of EVENTS (its name, x, y) lays on the page at twice its size ("rest", "lit" or "pressed", and the
        button's x), and what the clicks ask for."""
        bound, asked, laid, shown = {}, [], [], []
        book = Book(40)
        book.buttons = lambda i: [pagescreen.Button(10, 10, 19, 19, pagescreen.ASK + 7), pagescreen.Button(30, 10, 39, 19, 1)]
        book.ask = lambda number: asked.append(number) or book
        tkinter, view = Mock(), Mock(bind=bound.__setitem__)
        tkinter.PhotoImage.side_effect = lambda **k: Mock(colour=k["data"][-1], zoom=lambda scale: Mock(tk=Mock(call=lay)))

        def lay(picture, copy, part, zoom, scale, to, x, y):
            laid.append((("rest", "lit", "pressed")[(part.colour - 40) // 100], x // 2))
        window = Mock()

        def moves():
            for name, x, y in events:
                before = len(laid)
                bound[name](Mock(x=x * 2, y=y * 2))
                shown.append(laid[before:])
        window.wait_window = moves
        with patch.dict("sys.modules", tkinter=tkinter):
            pagescreen.interact(window, view, 2, book)
        return shown, asked

    def test_buttons_light_up_and_sink(self):
        move, press, release = "<Motion>", "<ButtonPress-1>", "<ButtonRelease-1>"
        shown, asked = self.mouse((move, 5, 5), (move, 12, 12), (move, 13, 12), (move, 30, 12), ("<Leave>", 0, 0))
        self.assertEqual(shown, [[], [("lit", 10)], [], [("rest", 10), ("lit", 30)], [("rest", 30)]])
        shown, asked = self.mouse((move, 12, 12), (press, 12, 12), (release, 12, 12))
        self.assertEqual((shown, asked), ([[("lit", 10)], [("pressed", 10)], [("lit", 10)]], [7]))

    def test_a_press_moved_off_does_nothing(self):
        """As in the games: the mouse is let go on the button it was pressed on, or nothing happens."""
        move, press, release = "<Motion>", "<ButtonPress-1>", "<ButtonRelease-1>"
        shown, asked = self.mouse((move, 12, 12), (press, 12, 12), (move, 32, 12), (move, 12, 12), (move, 32, 12), (release, 32, 12))
        self.assertEqual(shown, [[("lit", 10)], [("pressed", 10)], [("rest", 10)], [("pressed", 10)], [("rest", 10)], [("lit", 30)]])
        self.assertEqual(asked, [])

    def test_looks(self):
        face, edge, dark, letter = (82, 82, 107), buttonlook.EDGE, (16, 16, 32), buttonlook.LETTERS
        rows = [[edge] * 7] + [[edge] + [face] * 5 + [dark] for _ in range(5)] + [[dark] * 7]
        rows[3][3] = letter

        def of(rows):
            return bytes(c for row in rows for pixel in row for c in pixel)

        def at(look, x, y):
            return tuple(look[(y * 7 + x) * 3:][:3])
        lit, pressed = buttonlook.looks(of(rows), 7)
        self.assertEqual((at(lit, 3, 3), at(lit, 2, 2), at(lit, 6, 6)), (buttonlook.YELLOW, (113, 113, 138), dark))
        self.assertEqual((at(pressed, 4, 4), at(pressed, 0, 0), at(pressed, 6, 6)), (buttonlook.YELLOW, dark, at(lit, 0, 0)))
        parchment, ink = (255, 190, 140), (120, 40, 20)
        lit, pressed = buttonlook.looks(of([[parchment, ink]]), 2)
        self.assertEqual((at(lit, 1, 0), at(pressed, 1, 0)), (ink, ink))
        self.assertGreater(lit[2], 140)
        self.assertLess(pressed[2], 140)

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
