"""The wide creation panel (Recompiled's runtime/wide_creation.c) shows a race's paragraph, scores,
classes and notes before a class is chosen. When they don't fit at the board's own size it drops the
notes' last parts, then draws everything in a smaller font: both look wrong next to the other panels
(Daaki, 2026-12-08). This lays every race out as wide_creation.c's blocks() and conversation_art.c's
wrapped_text() do, in the game's own font (RESOURCE.GFF's FONT 100), and checks it all fits whole.
Needs DSUN_SL or DSUN_WOTR (the font is the same in both)."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import creationinfo, gff  # noqa: E402

FOLDER = os.environ.get("DSUN_SL") or os.environ.get("DSUN_WOTR")

# wide_creation.h's CREATION_SCALE and CREATION_PATCH_*, and draw_board()'s margins
SCALE, PATCH_Y, PATCH_W, PATCH_H = 4, 36, 144, 196
WIDTH = (PATCH_W - 16) * SCALE
TOP, BOTTOM = (PATCH_Y + 10) * SCALE, (PATCH_Y + PATCH_H - 6) * SCALE


def glyph_widths(folder):
    font = gff.read_gff(open(os.path.join(folder, "RESOURCE.GFF"), "rb").read())[("FONT", 100)]
    u16 = lambda at: struct.unpack_from("<H", font, at)[0]  # noqa: E731
    return [u16(u16(264 + 2 * j)) for j in range(256)]


def text_height(widths, text):
    """wrapped_text()'s height for TEXT at SCALE in WIDTH (whole words to the next line)."""
    s = text.encode("latin1")
    x = y = 0
    wrapped = False
    pitch = 8 * SCALE
    for i, c in enumerate(s):
        if c == 32 and wrapped and not x:
            continue
        if c != 32 and x and s[i - 1] == 32:
            word = 0
            for t in s[i:]:
                if t <= 32:
                    break
                word += SCALE * widths[t]
            if x + word > WIDTH:
                x, y, wrapped = 0, y + pitch, True
        if x + widths[c] * SCALE > WIDTH:
            x, y, wrapped = 0, y + pitch, True
            if c == 32:
                continue
        x += SCALE * widths[c]
        if x:
            wrapped = False
    return y + pitch


def race_bottom(widths, e):
    """Where draw_board()'s race blocks end (labels one line of the carved capitals each)."""
    texts = [e["text"], e["scores"], e["classes"]]
    labels = 3
    if e["notes"] and e["notes"] != e["text"]:
        texts.append(e["notes"])
        labels += 1
    y = TOP + labels * 7 * SCALE + (3 + 4 + 2 + 4 + 2) * SCALE + (6 * SCALE if labels == 4 else 0)
    return y + sum(text_height(widths, t) for t in texts)


def class_bottom(widths, e):
    """Where draw_board()'s blocks of one class end: its name and text, "Needs" and what it needs."""
    return (TOP + 2 * 7 * SCALE + (3 + 4 + 2) * SCALE
            + text_height(widths, e["text"]) + text_height(widths, e["need"]))


@unittest.skipUnless(FOLDER, "needs DSUN_SL or DSUN_WOTR (the game's font)")
class RacePanelFitsTests(unittest.TestCase):
    def test_every_race_fits_whole_at_the_boards_size(self):
        widths = glyph_widths(FOLDER)
        for key, e in creationinfo.races():
            with self.subTest(e["title"]):
                self.assertLessEqual(race_bottom(widths, e), BOTTOM,
                                     "%s's panel would lose its notes' last part or shrink its font: "
                                     "shorten its Races paragraph or notes" % e["title"])

    def test_every_class_fits_whole_at_the_boards_size(self):
        widths = glyph_widths(FOLDER)
        for key, e in creationinfo.entries():
            if key.startswith("class "):
                with self.subTest(e["title"]):
                    self.assertLessEqual(class_bottom(widths, e), BOTTOM,
                                         "%s's panel would lose its text's last sentences" % e["title"])


if __name__ == "__main__":
    unittest.main()
