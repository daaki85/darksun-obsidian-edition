"""Tests for addlist.py: the ADD list's card of the chosen character, in both games."""

import os
import re
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import addlist, art, gamepatch, gff, inventoryart, ravager

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAMES = ((os.environ.get("DSUN_SL", "/tmp/playtest/inst"), addlist.SHATTERED),
         (os.environ.get("DSUN_WOTR", "/tmp/playtest/rav"), addlist.RAVAGER))


def source(name):
    with open(os.path.join(HERE, "dos", name), encoding="latin-1") as f:
        return f.read()


def fake_window(look, strip=True):
    """A window as the game's: ten rows, the strip, the five buttons."""
    ids = [look.first_row + k for k in range(10)] + ([look.strip] if strip else []) + list(look.moved)
    out = bytearray(addlist.ITEMS_AT)
    out[:4] = b"WIND"
    struct.pack_into("<H", out, addlist.WIND_COUNT, len(ids))
    for number in ids:
        out += bytes(4) + (b"EBOX" if number == look.strip else b"BUTN") + struct.pack("<IHH", number, 1, 2) + bytes(14)
    out += b"tail"
    struct.pack_into("<I", out, 4, len(out))
    return bytes(out)


def items(wind):
    count, = struct.unpack_from("<H", wind, addlist.WIND_COUNT)
    return {struct.unpack_from("<I", wind, at + 8)[0]: struct.unpack_from("<HH", wind, at + 12)
            for at in range(addlist.ITEMS_AT, addlist.ITEMS_AT + count * addlist.ITEM_SIZE, addlist.ITEM_SIZE)}


class WindowTests(unittest.TestCase):
    def test_rows_renumbered_buttons_moved_strip_gone(self):
        for look in (addlist.SHATTERED, addlist.RAVAGER):
            out = addlist.window(fake_window(look), look)
            has = items(out)
            self.assertEqual(struct.unpack_from("<I", out, 4)[0], len(out))
            self.assertEqual(out[-4:], b"tail")
            self.assertEqual(set(has), {addlist.ROWS + k for k in range(10)} | set(look.moved))
            self.assertEqual({k: has[k] for k in look.moved}, look.moved)
            self.assertEqual(has[addlist.ROWS], (1, 2))  # (a row stays where it is)

    def test_another_window_is_refused(self):
        with self.assertRaises(ValueError):
            addlist.window(fake_window(addlist.SHATTERED, strip=False), addlist.SHATTERED)


class PictureTests(unittest.TestCase):
    def test_a_wide_picture_reads_back(self):
        """Runs past 128 pixels and past column 255, clear stretches between them."""
        rows = [[(x + y) % 200 + 1 for x in range(320)] for y in range(4)]
        rows[1][100:140] = [None] * 40
        rows[2] = [None] * 250 + [9] * 70
        rows[3] = [None] * 320
        self.assertEqual(art.decode_frame(addlist._picture([rows]), 0), (320, 4, rows))

    def test_panels_are_side_by_side_in_the_card(self):
        x, y, w, h = addlist.CARD
        self.assertEqual(addlist.PAINTING[:2], (x, y))
        for px, py, pw, ph in (addlist.PAINTING, addlist.WHO, addlist.SCORES):
            self.assertTrue(x <= px and px + pw <= x + w and y <= py and py + ph <= y + h)

    def test_the_parchment_keeps_its_edges(self):
        """A sheet bigger than the panel: its four edges whole, its plain middle shorter; a clear pixel leaves the stone."""
        x0, y0, w, h = addlist.PAINTING
        sheet = [[x + y for x in range(90)] for y in range(125)]
        sheet[0][0] = None
        out = [[-1] * 320 for _ in range(addlist.HEIGHT)]
        addlist._parchment(out, sheet, addlist.PAINTING)
        panel = [r[x0:x0 + w] for r in out[y0 - addlist.WINDOW_Y:y0 - addlist.WINDOW_Y + h]]
        self.assertEqual((panel[0][0], panel[0][1], panel[1][0]), (-1, 1, 1))
        self.assertEqual((panel[0][-1], panel[-1][0], panel[-1][-1]), (89, 124, 89 + 124))
        self.assertEqual(sum(c != -1 for r in out for c in r), w * h - 1)

    def test_a_painting_is_cut_out_of_its_paper(self):
        """The paper joined to the edges goes; a bit of it inside the figure stays."""
        p, f = 192, 7
        rows = [[p, p, p, p, p], [p, f, f, f, 193], [None, f, p, f, p], [p, f, f, f, p], [p, p, 204, p, f]]
        n = None
        self.assertEqual(addlist.cut_out(rows), [[n] * 5, [n, f, f, f, n], [n, f, p, f, n], [n, f, f, f, n], [n, n, n, n, f]])

    def test_picture_numbers_are_no_painting(self):
        self.assertGreaterEqual(addlist.CARD_PICTURE & 0xFF, 0x7F)  # (a bit a class: seven of them)
        self.assertGreater(addlist.CARD_PICTURE, inventoryart.FIRST)


class HelperTests(unittest.TestCase):
    def test_numbers_agree_with_the_helpers(self):
        text = source("shared_routines.inc")

        def equ(name):
            return int(re.search(rf"^{name}\s+equ\s+(\w+)", text, re.M).group(1), 0)
        self.assertEqual(equ("LC_ROWS"), addlist.ROWS)
        self.assertEqual(equ("LC_WINDOW"), addlist.WINDOW_PICTURE)
        self.assertEqual(equ("LC_CARD"), addlist.CARD_PICTURE)
        self.assertEqual(equ("LC_KEYS"), inventoryart.FIRST)
        self.assertEqual(equ("LC_TOP"), addlist.WINDOW_Y)
        self.assertLess(equ("LC_ROW_WIDE"), addlist.ROW_WIDTH)
        for helper in "dsclog.asm", "dsclog2.asm":
            most = int(re.search(r"^LC_MOST\s+equ\s+(\d+)", source(helper), re.M).group(1))
            self.assertGreater(most, gamepatch.CHARACTERS, helper)
        x, _, w, _ = addlist.WHO
        self.assertEqual(equ("LC_WHO_X"), x + w // 2)
        self.assertLess(equ("LC_WHO_WIDE"), w)

    def test_both_games_have_the_four_patches(self):
        names = {"list_card_draw", "list_card_open", "list_card_read", "list_card_row"}
        for patches in (gamepatch.PATCHES, ravager.PATCHES):
            mine = {p.name: p for p in patches if p.name.startswith("list_card")}
            self.assertEqual(set(mine), names)
            for p in mine.values():
                self.assertEqual(len(p.original), len(p.replacement), p.name)


class GameFileTests(unittest.TestCase):
    def test_letter_widths_are_the_fonts(self):
        """The helpers' widths, space to z, by which a line is centred, are both games' text font's."""
        lines = source("shared_routines.inc").split("lc_widths", 1)[1].split("lc_keys", 1)[0]
        widths = [int(n) for n in re.findall(r"\d+", lines)]
        self.assertEqual(len(widths), ord("z") - 31)
        for folder, _ in GAMES:
            path = os.path.join(folder, "RESOURCE.GFF")
            if os.path.exists(path):
                with open(path, "rb") as f:
                    font = gff.read_gff(f.read())[("FONT", 100)]
                self.assertEqual([font[struct.unpack_from("<H", font, 0x108 + 2 * c)[0]] for c in range(32, 123)], widths)

    def test_chunks_of_each_game(self):
        """The window, its ten rows and its pictures, from the game's own files."""
        ran = 0
        for folder, look in GAMES:
            path = os.path.join(folder, "RESOURCE.GFF")
            if not os.path.exists(path):
                continue
            ran += 1
            with open(path, "rb") as f:
                game = gff.read_gff(f.read())
            made = addlist.chunks(game, look)
            self.assertEqual({k for k in made if k in game}, {("WIND", look.window)})  # (no number of the game's taken)
            self.assertEqual(len(made), 14)
            width, height, whole = art.decode_frame(made[("BMP ", addlist.WINDOW_PICTURE)], 0)
            self.assertEqual((width, height), (320, addlist.HEIGHT))
            x, y, w, h = addlist.CARD
            self.assertEqual(art.decode_frame(made[("BMP ", addlist.CARD_PICTURE)], 0),
                             (w, h, [r[x:x + w] for r in whole[y - addlist.WINDOW_Y:y - addlist.WINDOW_Y + h]]))
            self.assertEqual(art.decode_frame(made[("ICON", addlist.ROWS)], 0)[0], addlist.ROW_WIDTH)
            self.assertEqual(struct.unpack_from("<I", made[("BUTN", addlist.ROWS + 9)], 8)[0], addlist.ROWS + 9)
            sheet = addlist._decode(game[("BMP ", addlist.PARCHMENT)])
            self.assertEqual((len(sheet[0]), len(sheet)), (90, 125))
            if look is addlist.RAVAGER:
                every = addlist.rav_chunks(game)
                for number in range(art.FIGURE_FIRST, art.FIGURE_FIRST + len(inventoryart.FIGURES)):
                    old, new = addlist._decode(game[("BMP ", number)]), addlist._decode(every[("BMP ", number)])
                    self.assertEqual((len(new), len(new[0])), (len(old), len(old[0])))
                    edge = new[0] + new[-1] + [r[0] for r in new] + [r[-1] for r in new]
                    self.assertFalse(addlist.PAPER & set(edge), number)
        if not ran:
            self.skipTest("needs a game's files")


if __name__ == "__main__":
    unittest.main()
