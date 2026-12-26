"""The game menu's Keys page: its lines on their parchments, its button and the quick save switch."""
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import calendarboard as b, keysscreen as k, smallfont

GAMES = [os.environ[var] for var in ("DSUN_SL", "DSUN_WOTR") if os.environ.get(var)]
PALE = 480  # (red, green and blue together: the parchment's plain part is above it, its burnt edge and the stone below)


def log(quick_save=True):
    return Mock(quicksave=Mock(keys=quick_save))


def blank(wide, quick_save=True):
    """The page without a game's files: plain paper, the small letters for the game's."""
    width, height = b.SIZES[wide]
    font = smallfont.SmallFont()
    font.render = lambda *args: k._Small.render(font, *args)
    rows = [[b.PAPER] * width for _ in range(height)]
    with patch.object(b, "background", return_value=(rows, font)):
        return drawn(log(quick_save), "", wide)


def drawn(told, folder, wide):
    """The page and every text on it: (left, top, right, bottom, text), the edges inclusive."""
    texts = []
    write, text = k.Keys.write, k.Keys.text

    def boxed(font, x, y, words):
        texts.append((x, y, x + sum(font.glyph(c)[0] for c in words) - 1, y + font.height - 1, words))

    def written(page, x, y, words, color, font):
        boxed(font, x, y, words)
        write(page, x, y, words, color, font)

    def centred(page, x, y, words, *colors):
        boxed(page.font, x - sum(page.font.glyph(c)[0] for c in words) // 2, y, words)
        text(page, x, y, words, *colors)

    with patch.object(k.Keys, "write", written), patch.object(k.Keys, "text", centred):
        return k.make(told, folder, wide), texts


class KeysScreenTests(unittest.TestCase):
    def on_sheets(self, texts, wide):
        """Each text whole on one sheet, and none over another; DONE on its button."""
        for i, (left, top, right, bottom, words) in enumerate(texts):
            if words == "DONE":
                x, y, x2, y2 = k.DONE[wide]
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

    def test_calendar_keeps_its_own_sheets(self):
        for folder in GAMES:
            for wide in (False, True):
                self.assertNotEqual(b.background(folder, wide)[0], b.background(folder, wide, k.SHEETS[wide])[0])


if __name__ == "__main__":
    unittest.main()
