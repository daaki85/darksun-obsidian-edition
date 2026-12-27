"""Merchants' Calendar pages for the paused DOSBox overlay and Recompiled's SDL window.

Both displays take RGB rows. Read the character board, parchment, palette and
type from the player's installation. No image library or shipped bitmaps.
"""
import math
import random
from functools import lru_cache
from itertools import chain
from pathlib import Path

from . import art, game, pagescreen, seamless, tyrcalendar as cal, wotrart

INK, DARK, GOLD, PAPER = (166, 60, 28), (105, 34, 15), (255, 218, 128), (255, 203, 166)
WAX, SHADE, LIGHT = (223, 0, 0), (182, 4, 0), (255, 32, 12)
EDGE, SHADOW = (203, 125, 89), (235, 170, 130)
STONE_SHADOW, DIM = (24, 24, 41), (128, 128, 153)
MONTHS = tuple(m for m in cal.MONTHS if m[0] not in cal.FESTIVALS)
FEASTS = tuple(m for m in cal.MONTHS if m[0] in cal.FESTIVALS)
SUN_DAYS = tuple((cal.today_name(day), day, 1) for day in (cal.HIGHEST_SUN, cal.LOWEST_SUN))
FESTIVAL_LIST = tuple(sorted(FEASTS + SUN_DAYS, key=lambda f: f[1]))
SIZES = pagescreen.SIZES


def buttons(wide):
    """Inclusive rectangles, in the same order in the SDL and Tk displays."""
    for i in range(4):
        x, y, radius = (76 + 109*i, 240, 45) if wide else (48 + 75*i, 176, 32)
        yield x - radius, y, x + radius, y + 15


def month_of(day):
    """The five festival days stay on the preceding month's page."""
    return max(i for i, (_, start, _) in enumerate(MONTHS) if start <= day)


def _drawn_out(picture, height):
    """The stone made HEIGHT high: its light falls from top to bottom, so it is drawn out, not repeated, its grain
    mixed a little to hide the doubled rows. The rough edges top and bottom keep their size."""
    have, edge, rng = len(picture), 24, random.Random(height)
    if height == have:
        return picture
    rows, inner = [], range(edge, len(picture[0]) - edge)
    for y in range(height):
        if y < edge or y >= height - edge:
            rows.append(picture[y if y < edge else y - height + have][:])
            continue
        at = edge + (y - edge) * (have - 2*edge) // (height - 2*edge)
        row = picture[at][:]
        for x in inner:
            row[x] = picture[min(have - edge, max(edge, at + rng.randint(-2, 2)))][x + rng.randint(-4, 4)]
        rows.append(row)
    return rows


def _paper(picture):
    """The parchment without the bits of stone round its burnt edge: those are of another shade than the stone it is
    laid on, and would show its corners as a straight cut. (Stone is blue, burnt parchment is red.)"""
    return [[p if p and p[2] <= p[0] else None for p in row] for row in picture]


def _burn(sheet):
    """The sheet with its burnt edge all round: where plain parchment runs up to the picture's border, which would be a
    straight cut, the border wanders a little and its last pixels are burnt."""
    height, width, rng, done = len(sheet), len(sheet[0]), random.Random(len(sheet)), set()
    burnt = [p for row in sheet for p in row if p and 60 < sum(p) < 260]
    sheet = [row[:] for row in sheet]
    for length, place in ((width, lambda i, d: (i, d)), (width, lambda i, d: (i, height - 1 - d)),
                          (height, lambda i, d: (d, i)), (height, lambda i, d: (width - 1 - d, i))):
        depth, left = 0, 0
        for i in range(length):
            if not left:
                depth, left = min(2, max(0, depth + rng.choice((-1, 1)))), rng.randint(2, 5)
            left -= 1
            for d in range(depth):
                x, y = place(i, d)
                sheet[y][x] = None
    singed = [p for row in sheet for p in row if p and 260 <= sum(p) < 420]
    for shades, least, share in ((burnt, 260, 1), (singed, 420, 0.6)):  # (the rim itself, then the pixels behind it)
        rim = {(x, y) for y in range(height) for x in range(width) if sheet[y][x] and
               any(not (0 <= u < width and 0 <= v < height) or sheet[v][u] is None or (u, v) in done
                   for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))} - done
        for x, y in sorted(rim):
            if shades and sum(sheet[y][x]) >= least and rng.random() < share:
                sheet[y][x] = rng.choice(shades)
        done |= rim
    return sheet


def _resource(folder):
    """A reader of the game's pictures as rows of colours (None: nothing there), and the font."""
    resource = art.find_file(folder, "RESOURCE.GFF")
    if not resource:
        raise FileNotFoundError("The board needs RESOURCE.GFF")
    chunks = art.read_gff(Path(resource).read_bytes())
    palette = art.palette_colours(chunks["PAL ", 1000])

    def picture(number):
        chunk = chunks["BMP ", number]
        planar = chunk.startswith(b"\xffPLNR", int.from_bytes(chunk[6:10], "little") + 4)
        rows = wotrart.decode_plnr(chunk) if planar else art.decode_frame(chunk)[2]
        return [[palette[p] if p else None for p in row] for row in rows]
    return picture, art.Font(chunks["FONT", art.FONT_ID])


@lru_cache(maxsize=4)
def stone(folder, wide):
    """The stone board with nothing on it, one surface from edge to edge, and the font."""
    picture, font = _resource(folder)
    width, height = SIZES[wide]
    return [[p or DARK for p in row] for row in seamless.widen(_drawn_out(picture(13001), height), width)], font


@lru_cache(maxsize=8)  # (both games' calendar, Journal and Keys)
def background(folder, wide, sheets=None):
    """The stone board with its parchment SHEETS ((left, top, width, height) each; None: the calendar's), and the
    game's font. Read once: draw on a copy of the rows."""
    sheets = sheets or ([(8, 8, 308, 224), (321, 8, 151, 224)] if wide else [(5, 3, 310, 167)])
    board, font = stone(folder, wide)
    rows, paper = [row[:] for row in board], _paper(_resource(folder)[0](13005))
    for left, top, width, height in sheets:
        for y, row in enumerate(_burn(seamless.deepen(seamless.widen(paper, width), height))):
            for x, pixel in enumerate(row):
                if pixel:
                    rows[top + y][left + x] = pixel
    return rows, font


class Sheet:
    """Rows of colours to draw on, with the game's font."""

    def __init__(self, rows, font):
        self.rows, self.font = [r[:] for r in rows], font

    def data(self):
        """The rows as RGB24 bytes."""
        return bytes(chain.from_iterable(chain.from_iterable(self.rows)))

    def span(self, left, right, y, color):
        self.rows[y][left:right+1] = [color] * (right - left + 1)

    def disc(self, x, y, radius, color):
        for i in range(-radius, radius + 1):
            dx = round(math.sqrt(radius**2 - i**2))
            self.span(x - dx, x + dx, y + i, color)

    def text(self, x, y, s, color=DARK, shadow=SHADOW):
        for j, row in enumerate(self.font.render(s, color, shadow)):
            for i, pixel in enumerate(row):
                if pixel:
                    self.rows[y + j][x - len(row)//2 + i] = pixel

    def rule(self, left, right, y):
        self.span(left, right, y, INK)
        for x in (left, right):
            for i in range(-2, 3):
                self.span(x - 2 + abs(i), x + 2 - abs(i), y + i, INK)

    def button(self, l, y, r, b, label, color=(206, 206, 231)):
        for j in range(y - 1, b + 2):
            self.span(l - 1, r + 1, j, (19, 18, 34))
            if y <= j <= b:
                self.span(l, r, j, (82, 82, 107))
        for k, hi, lo in [(0, (166, 166, 190), (36, 36, 57)), (1, (117, 117, 146), (57, 57, 82))]:
            self.span(l + k, r - k, y + k, hi)
            self.span(l + k, r - k, b - k, lo)
            for j in range(y + k, b - k):
                self.rows[j][l + k], self.rows[j][r - k] = hi, lo
        self.text((l + r)//2, y + 4, label, color, STONE_SHADOW)

    def stone(self, rect, label, on=True):
        """A button below; one that does nothing now (ON false) has its word dimmed."""
        if on:
            self.button(*rect, label)
        else:
            self.button(*rect, "")
            self.text((rect[0] + rect[2]) // 2, rect[1] + 4, label, DIM, STONE_SHADOW)


class Board(Sheet):
    def __init__(self, folder, wide, clock, sequel):
        super().__init__(*background(folder, wide))
        self.wide = wide
        year, self.day = cal.date_of(clock, sequel)
        self.today = month_of(self.day)
        self.sky(162 if wide else 160, 49 if wide else 39, cal.year_name(year))
        x, y = (396, 74) if wide else (248, 90)
        self.seal(x, y - (29 if wide else 24))
        self.text(x, y, "TODAY")
        self.text(x, y + 12, cal.today_name(self.day), SHADE)
        self.text(x, y + 25, f"Day {self.day} of {cal.YEAR_DAYS}", INK)
        seconds = (clock + game.CLOCK_START) % game.DAY
        self.text(x, y + 37, f"{seconds // 3600:02d}:{seconds // 60 % 60:02d}")
        if wide:
            self.rule(341, 451, 131)
            self.text(x, 139, "FESTIVALS")
            for k, (name, first, count) in enumerate(FESTIVAL_LIST):
                color = SHADE if first <= self.day < first + count else DARK
                self.text(368, 152 + k*15, name, color)
                self.text(427, 152 + k*15, f"{first}-{first + count - 1}" if count > 1 else str(first), INK)
        else:
            for y in range(45, 134):
                self.rows[y][191] = EDGE
        for rect, name in zip(buttons(wide), ("< PREV", "TODAY", "NEXT >", "DONE")):
            self.button(*rect, name)
        self.base = self.rows

    def sky(self, x, y, year):
        self.disc(x - 108, y - 12, 11, INK)
        for i in (10, 7, 4):
            self.span(x - 120, x - 96, y - i, PAPER)
        self.disc(x + 96, y - 16, 6, INK)
        self.disc(x + 99, y - 17, 6, PAPER)
        self.disc(x + 112, y - 20, 3, DARK)
        for offset, height, width, color in (
                (-128, 14, 5, EDGE), (-90, 9, 8, EDGE), (121, 15, 6, EDGE), (85, 6, 9, EDGE),
                (-133, 9, 4, DARK), (-82, 7, 4, DARK), (130, 13, 4, DARK), (109, 9, 3, DARK)):
            u = x + offset
            for i in range(height):
                r = width + i//6 + max(0, i - height*2//3)**2//6
                self.span(u - r, u + r, y - height + i, color)
                if i in (2, 5, 6, 11):
                    self.span(u - r - 1, u + r//2, y - height + i, SHADOW)
        self.rule(x - 140, x + 140, y)
        self.text(x, y - 24, "THE MERCHANTS' CALENDAR")
        self.text(x, y - 12, "Year of " + year, INK)

    def seal(self, x, y):
        rng = random.Random(15)
        for i in range(40):
            a, r = i * math.pi / 20, rng.uniform(12, 15)
            u, v = x + round(math.cos(a)*r), y + round(math.sin(a)*r)
            self.disc(u + 1, v + 2, 4, DARK)
            self.disc(u, v, 4, SHADE if i < 20 else LIGHT)
        for r, color, dy in [(16, DARK, 1), (16, WAX, 0), (14, LIGHT, -1), (14, DARK, 0),
                             (13, SHADE, 1), (12, WAX, 1)]:
            self.disc(x, y + dy, r, color)
        for dy, color in [(1, DARK), (-1, (255, 99, 52)), (0, LIGHT)]:
            for i in range(12):
                a = i * math.pi / 6
                for r in range(5, 11 if i % 3 else 13):
                    self.disc(x + round(math.cos(a)*r), y + dy + round(math.sin(a)*r), int(r < 9), color)
        self.disc(x, y, 6, LIGHT)
        self.disc(x, y, 5, DARK)
        self.disc(x, y + 1, 4, SHADE)

    def number(self, x, y, n, day, normal):
        if any(first == day for _, first, _ in SUN_DAYS):
            normal = GOLD, DARK  # (highest and lowest sun: a festival's day on its month's page)
        if day == self.day:
            for i in range(-3, 12):
                r = 10 - max(0, abs(i - 4) - 4)
                self.span(x - r, x + r - 1, y + i, DARK)
                if -3 < i < 11:
                    self.span(x - r + 1, x + r - 2, y + i, LIGHT if i == -2 else WAX)
            normal = GOLD, DARK
        self.text(x, y, str(n), *normal)

    def page(self, index):
        self.rows = [r[:] for r in self.base]
        mid = 162 if self.wide else 102
        name, start, count = MONTHS[index]
        self.text(mid, 59 if self.wide else 44, name.upper())
        radius = 115 if self.wide else 77
        self.rule(mid - radius, mid + radius, 73 if self.wide else 55)
        for i in range(count):
            x = mid + (2*(i % 6) - 5)*(21 if self.wide else 13)
            y = 84 + i//6*22 if self.wide else 60 + i//6*15
            self.number(x, y, i + 1, start + i, (INK, SHADOW))
        # Sun days belong to their month. On the day itself give them the
        # festival strip too, without replacing the month's numbered day.
        feast = next(f for f in FEASTS if f[1] > start)
        name, first, count = next((f for f in SUN_DAYS if index == self.today and f[1] == self.day), feast)
        y = 202 if self.wide else 149
        rng = random.Random(2)
        for i in range(-9, 10):
            for x in range(16 + rng.randrange(8), 304 - rng.randrange(8)):
                b = abs(i) + rng.randrange(3)
                if b < 11:
                    self.rows[y+i][x] = rng.choice((INK, (150, 49, 18), (163, 57, 22))) if b < 9 else EDGE
        self.text(75, y - 4, name.upper(), GOLD, DARK)
        for i in range(count):
            self.number(160 + (i - count//2)*20, y - 4, i + 1, first + i, (PAPER, DARK))
        if first <= self.day < first + count:
            label = "Today"
        elif index == self.today:
            label = f"In {first - self.day} days" if first - self.day != 1 else "Tomorrow"
        else:
            label = f"Days {first}-{first + count - 1}"
        self.text(245, y - 4, label, GOLD, DARK)
        return self.data()
