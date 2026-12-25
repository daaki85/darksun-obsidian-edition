"""The Journal page's drawing: the calendar's stone board with a parchment list beside a parchment page.

What is drawn is a list of marks, each the name of one of Board's methods and what it takes, so a page's layout
(journalscreen.py) can be made and measured before a pixel is drawn. The text is in the game's own font and, for
the lists and the narrower view's talk, in the combat log's small one.
"""
import unicodedata
from typing import List, NamedTuple, Tuple

from . import art, calendarboard as calendar
from .calendarboard import DARK, GOLD, INK, SHADE, SHADOW, SIZES
from .smallfont import SmallFont, TYPOGRAPHY

CHOSEN = (70, 96, 24)  # the replies the player chose, and a finished quest's tick
STONE_SHADOW, DIM = (24, 24, 41), (128, 128, 153)
FACE_EDGE = (60, 20, 8)
Rect = Tuple[int, int, int, int]  # left, top, right, bottom, all inside


class Column(NamedTuple):
    """Where a sheet's text goes: its left, its width, its first line and the row its last must end above."""
    x: int
    width: int
    top: int
    bottom: int


class Layout(NamedTuple):
    sheets: Tuple[Tuple[int, int, int, int], ...]  # (left, top, width, height) of the list's and the page's
    list: Column
    page: Column
    tabs: Tuple[Rect, Rect]
    foot: Tuple[Rect, Rect, Rect]
    counter: Tuple[int, int]  # "Page 1/2": its right end and its top


def _foot(width: int, top: int, button: int) -> Tuple[Rect, Rect, Rect]:
    middles = [width * (2 * i + 1) // 6 for i in range(3)]
    return tuple((x - button // 2, top, x + button // 2, top + 15) for x in middles)


LAYOUTS = (Layout(((3, 18, 124, 155), (128, 18, 189, 155)), Column(12, 107, 27, 163), Column(138, 170, 27, 163),
                  ((12, 2, 72, 15), (80, 2, 140, 15)), _foot(320, 176, 64), (292, 6)),
           Layout(((8, 24, 168, 210), (180, 24, 292, 210)), Column(20, 144, 34, 222), Column(194, 264, 34, 222),
                  ((20, 6, 90, 19), (98, 6, 168, 19)), _foot(480, 240, 90), (440, 10)))


class Small(SmallFont):
    render = art.Font.render


SMALL = Small()


def plain(text: str) -> str:
    """TEXT on one line in the letters both fonts have (a name the player typed can hold others)."""
    text = "".join(TYPOGRAPHY.get(c, c) for c in " ".join(text.split()))
    if text.isascii():
        return text
    return "".join(c if c.isascii() else "?" for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def width_of(text: str, font) -> int:
    return sum(font.glyph(c)[0] for c in text)


def wrap(text: str, width: int, font, most: int = 0) -> List[str]:
    """TEXT in lines of WIDTH pixels at most, a word wider than a line broken; past MOST lines (0: any number)
    it ends in dots."""
    lines, line, used = [], "", 0
    space = width_of(" ", font)
    for word in plain(text).split():
        size = width_of(word, font)
        if line and used + space + size <= width:
            line, used = f"{line} {word}", used + space + size
            continue
        if line:
            lines.append(line)
        while size > width:
            n = 1
            while n < len(word) and width_of(word[:n + 1], font) <= width:
                n += 1
            lines.append(word[:n])
            word = word[n:]
            size = width_of(word, font)
        line, used = word, size
    if line or not lines:
        lines.append(line)
    if most and len(lines) > most:
        last = lines[most - 1]
        while last and width_of(last + "...", font) > width:
            last = last[:-1]
        lines = lines[:most - 1] + [last.rstrip() + "..."]
    return lines


def halved(pixels: art.Pixels) -> art.Pixels:
    """A picture at half its size (the sequel's faces beside the narrower view's text), each four pixels' mean."""
    out = []
    for y in range(0, len(pixels) - 1, 2):
        row = []
        for x in range(0, len(pixels[y]) - 1, 2):
            four = [p or FACE_EDGE for p in (*pixels[y][x:x + 2], *pixels[y + 1][x:x + 2])]
            row.append(tuple(sum(p[k] for p in four) // 4 for k in range(3)))
        out.append(row)
    return out


class Board(calendar.Board):
    """A page of the Journal. Its marks: left, rule, strip, tick, spot, face, tab, stone (draw)."""

    def __init__(self, folder, wide):
        rows, self.font = calendar.background(folder, wide, LAYOUTS[wide].sheets)
        self.rows = [row[:] for row in rows]
        self.wide = wide

    def draw(self, marks) -> None:
        for name, *what in marks:
            getattr(self, name)(*what)

    def left(self, x, y, text, color=DARK, font=None, shadow=SHADOW):
        for j, row in enumerate((font or self.font).render(text, color, shadow)):
            for i, pixel in enumerate(row):
                if pixel:
                    self.rows[y + j][x + i] = pixel

    def strip(self, left, top, right, bottom):
        """The line picked in a list: a burnt band, its corners off."""
        for y in range(top, bottom + 1):
            corner = y in (top, bottom)
            self.span(left + corner, right - corner, y, INK)

    def tick(self, x, y):
        for i, j in ((0, 3), (1, 4), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1)):
            self.rows[y + j][x + i] = self.rows[y + j + 1][x + i] = CHOSEN

    def spot(self, x, y):
        self.disc(x + 3, y + 3, 2, SHADE)

    def face(self, x, y, pixels):
        """A portrait, its frame a pixel round it."""
        for j in range(-1, len(pixels) + 1):
            self.span(x - 1, x + len(pixels[0]), y + j, FACE_EDGE)
        for j, row in enumerate(pixels):
            for i, pixel in enumerate(row):
                if pixel:
                    self.rows[y + j][x + i] = pixel

    def tab(self, rect, label, on):
        """A tab: a stone button, or the wax red one of the list shown."""
        left, top, right, bottom = rect
        if not on:
            self.button(*rect, label)
            return
        for y in range(top - 1, bottom + 2):
            self.span(left - 1, right + 1, y, (19, 18, 34))
        for y in range(top, bottom + 1):
            self.span(left, right, y, calendar.LIGHT if y < top + 2 else calendar.WAX if y < bottom else (120, 10, 4))
        self.text((left + right) // 2, top + 3, label, GOLD, DARK)

    def stone(self, rect, label, on=True):
        """A button below; one that does nothing now (ON false) has its word dimmed."""
        if on:
            self.button(*rect, label)
        else:
            self.button(*rect, "")
            self.text((rect[0] + rect[2]) // 2, rect[1] + 4, label, DIM, STONE_SHADOW)

    def rgb(self) -> bytes:
        return bytes(channel for row in self.rows for pixel in row for channel in pixel)
