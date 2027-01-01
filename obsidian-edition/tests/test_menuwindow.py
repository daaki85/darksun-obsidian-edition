"""Tests for the bigger game menu: menuwindow.py's window and pictures, gamepatch's patches and the Loader's side."""

import os
import struct
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import art, dicelog, gamepatch, icons, menuwindow as menu, ravager, savepages
from test_savepages import fake_font

GAMES = {"sl": (gamepatch.PATCHES, gamepatch.MENU_WORD), "wotr": (ravager.PATCHES, ravager.MENU_WORD)}


def button(cid):
    return b"BUTN" + struct.pack("<III", 0x40, cid, 0) + bytes(0x18) + struct.pack("<HH", 16, 16) + struct.pack("<I", 10100)


def resource():
    """What menuwindow.chunks reads of the games' RESOURCE.GFF."""
    window = bytearray(menu.ITEMS_AT)
    window[:4] = b"WIND"
    frame = [[7] * menu.STOCK_SIZE[0] for _ in range(menu.STOCK_SIZE[1])]
    for row in frame[:24]:
        row[:30] = row[-30:] = [None] * 30
    small = [[k % 5 + 20] * 16 for k in range(16)]
    out = {("PAL ", 1000): bytes(768), ("FONT", 100): fake_font(), ("WIND", menu.WINDOW): bytes(window), ("BMP ", menu.FRAME): icons.encode(frame)}
    out.update({("ICON", i): savepages.encode_frames([small] * 4) for i in menu.STONE_FROM})
    out.update({("BUTN", i): button(i) for i in gamepatch.MENU_BUTTONS})
    return out


def items(window):
    count = struct.unpack_from("<H", window, menu.WIND_COUNT)[0]
    for k in range(count):
        at = menu.ITEMS_AT + menu.ITEM_SIZE * k
        yield (window[at + 4:at + 8].strip(), *struct.unpack_from("<IHH", window, at + 8))


class WindowTests(unittest.TestCase):
    def setUp(self):
        self.added = menu.chunks(resource())
        self.items = [i for i in items(self.added["WIND", menu.WINDOW]) if i[0] == b"BUTN"]

    def test_every_button_is_there_once_and_apart(self):
        told = [menu.COPIES.get(b, b) for b in gamepatch.MENU_BUTTONS] + list(menu.CLICKED)
        self.assertEqual(sorted(i[1] for i in self.items), sorted(told))
        boxes = []
        for _, cid, x, y in self.items:
            width, height = struct.unpack_from("<HH", self.added["BUTN", cid], menu.SIZE_AT)
            self.assertTrue(x + width < menu.WIDTH and y + height < menu.HEIGHT - menu.BAR_UP)
            for l, t, r, b in boxes:
                self.assertTrue(x >= r or x + width <= l or y >= b or y + height <= t, "two buttons on one spot")
            boxes.append((x, y, x + width, y + height))

    def test_the_new_buttons_have_pictures(self):
        for cid in menu.NEW:
            self.assertEqual(struct.unpack_from("<H", self.added["ICON", cid], 4)[0], menu.FRAMES)

    def test_a_wide_picture_comes_back(self):
        rows = [[x % 200 + 1 if x not in (3, 250, 299) else None for x in range(304)], [None] * 303 + [9]]
        back = art.decode_frame(icons.encode(rows))[2]
        self.assertEqual([[p or None for p in row] for row in back], rows)


class PatchTests(unittest.TestCase):
    def named(self, patches):
        return {p.name: p for p in patches if p.name.startswith("menu_")}

    def test_the_search_ends_on_its_highest_number(self):
        """A number above the table's last is a new button's: no other of the menu's may be."""
        last = menu.COPIES[gamepatch.MENU_BUTTONS[-1]]
        others = [menu.COPIES.get(b, b) for b in gamepatch.MENU_BUTTONS[:-1]] + [menu.BAR, menu.WINDOW, menu.OUR_FRAME]
        self.assertGreater(last, max(others))
        self.assertGreater(min(menu.CLICKED), last)

    def test_same_length_in_both_games(self):
        for patches, word in GAMES.values():
            named = self.named(patches)
            for p in named.values():
                self.assertEqual(len(p.original), len(p.replacement), p.name)
            self.assertIn(b"\xa3" + struct.pack("<H", word), named["menu_click"].replacement)

    def test_escape_opens_the_menu_and_tab_does_not(self):
        """Escape alone goes to the menu, and with nothing open; the other three keys of its routine go to the question."""
        for patches, menu_at, ask, end in ((gamepatch.PATCHES, 0x712D5, 0x716DF, 0x1DD0), (ravager.PATCHES, 0x798ED, 0x79D0A, 0x1EC9)):
            named = self.named(patches)
            esc = named["menu_key_esc"]
            self.assertEqual(esc.replacement[:5], bytes.fromhex("807e121b75"))  # cmp byte [bp+12h],1Bh / jnz
            self.assertEqual(esc.offset + 6 + esc.replacement[5], ask)
            self.assertEqual(esc.replacement[6:12], bytes.fromhex("837e20000f84"))  # cmp word [bp+20h],0 / jz
            self.assertEqual(esc.offset + 14 + struct.unpack_from("<h", esc.replacement, 12)[0], menu_at)
            self.assertEqual(esc.replacement[14:], bytes.fromhex("ff5e1e"))  # the screen that is up, closed
            self.assertEqual(struct.unpack("<H", named["menu_key_tab"].replacement)[0], end)

    def test_the_area_map_goes_by_the_redraw(self):
        for patches, _ in GAMES.values():
            named = self.named(patches)
            test, drawn = named["menu_map_test"], named["menu_map_drawn"]
            self.assertEqual(test.offset + 2, drawn.offset + 3 + struct.unpack_from("<h", drawn.replacement, 1)[0])
            self.assertEqual(test.replacement[5], 10305 & 0xFF)
            answer = named["menu_map_answer"]
            moved = struct.unpack("<H", answer.replacement)[0] - struct.unpack("<H", answer.original)[0]
            self.assertEqual(test.offset + 3 + moved, drawn.offset - 0x17)  # (the end's "nop / push cs / call": the menu closed)


class ClickTests(unittest.TestCase):
    def log(self, word, up=True):
        log = Mock()
        log.game.ds = 0x100
        log._menu_word.return_value = 0x2000
        log._map_up.return_value = up
        log._panel.open = False
        log._open_page.return_value = ["opened"]
        log.guest.read.return_value = struct.pack("<H", word)
        return log

    def number(self, button):
        return next(n for n, b in menu.CLICKED.items() if b == button)

    def test_each_button_opens_its_screen_once(self):
        from dsloader import calendarscreen, journalscreen, keysscreen, worldmapscreen
        for button, screen in ((menu.JOURNAL, journalscreen), (menu.CALENDAR, calendarscreen),
                               (menu.WORLD_MAP, worldmapscreen), (menu.KEYS, keysscreen)):
            log = self.log(self.number(button))
            self.assertEqual(dicelog.DiceLog._menu_click(log), ["opened"])
            log._open_page.assert_called_once_with(screen)
            log.guest.write.assert_called_with(0x2000, gamepatch.MENU_FATAL)

    def test_a_key_pressed_twice_opens_once(self):
        """The page's key again before the page was up, while DOSBox's window waits: the word is cleared after it too."""
        log = self.log(self.number(menu.JOURNAL))
        words = [struct.pack("<H", self.number(menu.JOURNAL)), struct.pack("<H", self.number(menu.JOURNAL))]
        log.guest.read.side_effect = lambda *_: words.pop(0)
        dicelog.DiceLog._menu_click(log)
        self.assertEqual(log.guest.write.call_count, 2)
        words[:] = [struct.pack("<H", self.number(menu.JOURNAL)), gamepatch.MENU_FATAL]
        dicelog.DiceLog._menu_click(log)
        self.assertEqual(log.guest.write.call_count, 3)

    def test_the_log_shows_and_hides(self):
        log = self.log(self.number(menu.LOG))
        self.assertEqual(dicelog.DiceLog._menu_click(log), [])
        self.assertTrue(log._panel.open)
        log._open_page.assert_not_called()

    def test_waits_for_the_map_and_leaves_the_word_alone(self):
        for log in (self.log(self.number(menu.KEYS), up=False), self.log(struct.unpack("<H", gamepatch.MENU_FATAL)[0])):
            self.assertEqual(dicelog.DiceLog._menu_click(log), [])
            log.guest.write.assert_not_called()

    def test_the_sequels_word_can_be_written(self):
        from dsloader import ravlog
        log = Mock()
        log.game.ds = 0x100
        at = ravlog.RavDiceLog._menu_word(log)
        self.assertEqual(at, 0x1000 + ravager.MENU_WORD)
        log.guest.allow.assert_called_once_with([(at, 2)])

    def test_a_copy_without_the_window_keeps_the_games_own_menu(self):
        """Every one of the menu's patches goes with its window: alone they would open a menu with no frame."""
        import tempfile
        from pathlib import Path
        from dsloader import gff, launch
        ours = {p.name for p in gamepatch.big_menu(0, 0, 0, 0, 0, 0, 0, 0, 0, 0)}
        self.assertLess(ours, gamepatch.MENU_PATCHES)
        with tempfile.TemporaryDirectory() as folder, patch.object(launch, "DOS_DIR", folder):
            for held, left in (((), gamepatch.MENU_PATCHES), ((("BMP ", menu.OUR_FRAME),), frozenset())):
                (Path(folder) / "RESOURCE.GFF").write_bytes(b"x")
                with patch.object(gff, "read_gff", return_value=dict.fromkeys(held, b"")):
                    self.assertEqual(launch._skip_unmade(frozenset(), True), left)
            (Path(folder) / "RESOURCE.GFF").unlink()
            self.assertEqual(launch._skip_unmade(frozenset(), True), gamepatch.MENU_PATCHES)


if __name__ == "__main__":
    unittest.main()
