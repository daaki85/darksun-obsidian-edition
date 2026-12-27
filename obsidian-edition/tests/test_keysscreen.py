"""The game menu's Keys page: its lines on their parchments, its button and the quick save switch."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import calendarboard as b, keysscreen as k, pagescreen, smallfont

GAMES = [os.environ[var] for var in ("DSUN_SL", "DSUN_WOTR") if os.environ.get(var)]
PALE = 480  # (red, green and blue together: the parchment's plain part is above it, its burnt edge and the stone below)


def log(quick_save=True):
    return Mock(quicksave=Mock(keys=quick_save))


def blank(wide, quick_save=True, pad=""):
    """The page without a game's files: plain paper, the small letters for the game's."""
    width, height = b.SIZES[wide]
    font = smallfont.SmallFont()
    font.render = lambda *args: k._Small.render(font, *args)
    rows = [[b.PAPER] * width for _ in range(height)]
    with patch.object(b, "background", return_value=(rows, font)):
        return drawn(log(quick_save), "", wide, pad)


def drawn(told, folder, wide, pad=""):
    """The pages and every text on them: (left, top, right, bottom, text), the edges inclusive. With a controller, a
    list of texts a page."""
    pages = [[]]
    write, text, data = k.Keys.write, k.Keys.text, k.Keys.data

    def done(page):
        pages.append([])
        return data(page)

    def boxed(font, x, y, words):
        if words:  # (a dimmed button is drawn with none, then its word)
            pages[-1].append((x, y, x + sum(font.glyph(c)[0] for c in words) - 1, y + font.height - 1, words))

    def written(page, x, y, words, color, font):
        boxed(font, x, y, words)
        write(page, x, y, words, color, font)

    def centred(page, x, y, words, *colors):
        boxed(page.font, x - sum(page.font.glyph(c)[0] for c in words) // 2, y, words)
        text(page, x, y, words, *colors)

    with patch.object(k.Keys, "write", written), patch.object(k.Keys, "text", centred), \
            patch.object(k.Keys, "data", done):
        page = k.make(told, folder, wide, pad)
    return page, pages[:-1] if pad else pages[0]


class KeysScreenTests(unittest.TestCase):
    def on_sheets(self, texts, wide, page=None):
        """Each text whole on one sheet, and none over another; those of the buttons below (PAGE's) on theirs."""
        below = {label: rect for rect, label, there in page.foot(0)} if page else {"DONE": k.DONE[wide]}
        for i, (left, top, right, bottom, words) in enumerate(texts):
            if words in below:
                x, y, x2, y2 = below[words]
                self.assertTrue(x < left and right < x2 and y < top and bottom < y2)
                continue
            self.assertTrue(any(x <= left and right < x + w and y <= top and bottom < y + h
                                for x, y, w, h in k.SHEETS[wide]), words)
            for l2, t2, r2, b2, other in texts[:i]:
                self.assertFalse(left <= r2 and l2 <= right and top <= b2 and t2 <= bottom, (words, other))

    def test_lines_without_a_game(self):
        for wide in (0, 1):
            page, texts = blank(wide)
            self.on_sheets(texts, wide)
            words = [t[4] for t in texts]
            for sections in k.COLUMNS:
                for heading, lines in sections:
                    self.assertIn(heading, words)
                    for key, meaning in lines:
                        self.assertIn(key, words)
                        self.assertIn(meaning, words)

    def test_done_closes(self):
        for wide, (width, height) in enumerate(b.SIZES):
            page, _ = blank(wide)
            self.assertEqual(page.count, 1)
            self.assertEqual(len(page.page(0)), width * height * 3)
            (left, top, right, bottom, target, key), = page.buttons(0)
            self.assertEqual((target, key), (0xFFFF, None))
            self.assertTrue(0 <= left < right < width and 0 <= top < bottom < height)
            self.assertFalse(any(left < x + w and x <= right and top < y + h and y <= bottom
                                 for x, y, w, h in k.SHEETS[wide]))

    def test_quick_save_off(self):
        """F5 and F9 are the game's own keys then (HOW-THE-GAME-WORKS.md)."""
        for wide in (0, 1):
            words = [t[4] for t in blank(wide, False)[1]]
            for line in k.QUICK:
                for word in line:
                    self.assertNotIn(word, words)
            self.assertIn("F1, F2", words)

    def test_installed_pages(self):
        """In both games' own letters, over the plain part of the parchment, clear of its burnt edge."""
        for folder in GAMES:
            for wide in (0, 1):
                _, texts = drawn(log(), folder, bool(wide))
                self.on_sheets(texts, wide)
                rows, _ = b.background(folder, wide, k.SHEETS[wide])
                for left, top, right, bottom, words in texts:
                    if words != "DONE":
                        self.assertTrue(all(sum(p) > PALE for row in rows[top:bottom+1] for p in row[left:right+1]),
                                        (folder, wide, words))

    def test_controller_pages(self):
        """Its two pages before the keyboard's, each line there; without one, the one page as ever."""
        for wide in (0, 1):
            page, pages = blank(wide, pad=pagescreen.CONTROLLER)
            self.assertEqual((page.first, page.count, len(pages)), (0, 3, 3))
            for texts, columns in zip(pages, (*k.CONTROLLER, k.COLUMNS)):
                self.on_sheets(texts, wide, page)
                words = [t[4] for t in texts]
                for sections in columns:
                    for heading, lines in sections:
                        self.assertIn(heading, words)
                        for line in lines:
                            for word in line:
                                if line == k.PRESSED and not wide:  # (no zoom there)
                                    self.assertNotIn(word, words)
                                else:
                                    self.assertIn(word, words)
            keyboard = [t for t in pages[2] if t[4] not in ("< PREV", "NEXT >", "DONE")]
            self.assertEqual(keyboard, [t for t in blank(wide)[1] if t[4] != "DONE"])

    def test_controller_pages_turn(self):
        """The arrows turn them, and Up and Down, which the wheel and the right stick are; the ends stop."""
        for wide in (0, 1):
            page, _ = blank(wide, pad=pagescreen.CONTROLLER)
            keys = [{key: target for *_, target, key in page.buttons(i)} for i in range(3)]
            back, on = ({"Left": i, "Up": i} for i in (0, 0)), ({"Right": i, "Down": i} for i in (1, 2))
            self.assertEqual(keys[0], {**next(on), None: 0xFFFF})
            self.assertEqual(keys[1], {**next(back), **next(on), None: 0xFFFF})
            self.assertEqual(keys[2], {"Left": 1, "Up": 1, None: 0xFFFF})
            self.assertLess(len(pagescreen.packet(page)), 480 * 270 * 3 * 4)

    def test_controller_swapped(self):
        """Recompiled's controllerswap: A closes and B clicks, on the controller's pages alone."""
        plain, swapped = (blank(1, pad=pad)[1] for pad in (pagescreen.CONTROLLER, pagescreen.SWAPPED))

        def key(texts, meaning):
            x, y, *_ = next(t for t in texts if t[4] == meaning)
            return max(t for t in texts if t[1] == y and t[0] < x)[4]
        for i, meaning, wanted in ((0, "click: walk, talk", "AB"), (0, "close a screen", "BA"), (1, "close it", "BA")):
            self.assertEqual(key(plain[i], meaning) + key(swapped[i], meaning), wanted)
        self.assertEqual(key(swapped[0], "yes, no"), "B, A")
        self.assertEqual(plain[2], swapped[2])

    def test_controller_quick_save_off(self):
        words = [t[4] for t in blank(1, False, pagescreen.CONTROLLER)[1][0]]
        self.assertNotIn("quick save", words)
        self.assertIn("load a save", words)

    def test_controller_in_the_games_letters(self):
        for folder in GAMES:
            for wide in (0, 1):
                page, pages = drawn(log(), folder, bool(wide), pagescreen.CONTROLLER)
                rows, _ = b.background(folder, wide, k.SHEETS[wide])
                for texts in pages:
                    self.on_sheets(texts, wide, page)
                    for left, top, right, bottom, words in texts:
                        if words not in ("< PREV", "NEXT >", "DONE"):
                            self.assertTrue(all(sum(p) > PALE for row in rows[top:bottom+1] for p in row[left:right+1]),
                                            (folder, wide, words))

    def test_controller_told_by_the_mailbox(self):
        """The third letter of Recompiled's word; nothing from an older one, DOSBox or a page that is up."""
        with tempfile.TemporaryDirectory() as folder:
            mailbox = Path(folder) / "calendar"
            with patch.object(pagescreen, "_session", Mock()) as session:
                session.name = folder
                self.assertEqual(pagescreen.controller(), "")
                for word, told in ((b"?", ""), (b"WP", ""), (b"CP", ""), (b"WPG", "G"), (b"CPS", "S"), (b"PAG1", ""),
                                   (b"R\5\0", "")):
                    mailbox.write_bytes(word)
                    self.assertEqual(pagescreen.controller(), told, word)
            with patch.object(pagescreen, "_session", None):
                self.assertEqual(pagescreen.controller(), "")

    def test_calendar_keeps_its_own_sheets(self):
        for folder in GAMES:
            for wide in (False, True):
                self.assertNotEqual(b.background(folder, wide)[0], b.background(folder, wide, k.SHEETS[wide])[0])


if __name__ == "__main__":
    unittest.main()
