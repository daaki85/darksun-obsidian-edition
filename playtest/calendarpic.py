"""Draw the manual's Calendar of Tyr. Run with DS_GAME pointing to Shattered Lands.

    DS_GAME=/tmp/playtest/inst python3 playtest/calendarpic.py [OUT]

Until START_DAY lands, supply the festival branch's calendar module:
    git show origin/claude/tyrian-festivals:obsidian-edition/dsloader/tyrcalendar.py > /tmp/tyrcalendar.py
    python3 playtest/calendarpic.py --calendar /tmp/tyrcalendar.py
"""
import argparse
import importlib.util
import math
import os
from pathlib import Path
import random
import sys

from PIL import Image, ImageDraw

MOD = Path(__file__).resolve().parents[1] / "obsidian-edition"
sys.path.insert(0, str(MOD))
from dsloader import art, tyrcalendar as cal  # noqa: E402

W, H = 520, 424
PAPER = "#ffcba6"
EDGE = ("#cb7d59", "#d78a65", "#df9a71", "#ebaa82", "#f3ba92", "#f7c39e")
INK, DARK, GOLD = "#a63c1c", "#69220f", "#ffda80"
WAX, SHADE, LIGHT = "#df0000", "#b60400", "#ff200c"


def parchment(draw):
    rng = random.Random(375)

    def torn(n):
        # Short cuts into the hide, tapering back to the rim.
        cuts = [(rng.randrange(n), rng.randrange(3, 10)) for _ in range(n // 28)]
        return [max(3, max(depth - abs(i - x) for x, depth in cuts)) + rng.randrange(3)
                for i in range(n)]

    top, bottom, left, right = torn(W), torn(W), torn(H), torn(H)
    for y in range(H):
        for x in range(W):
            d = min(x - left[y], W - 1 - x - right[y], y - top[x], H - 1 - y - bottom[x])
            if d >= 0:
                tone = d // 2 + rng.randrange(2)
                draw.point((x, y), EDGE[tone] if tone < len(EDGE) else
                           rng.choice(EDGE[-2:]) if rng.random() < .09 else PAPER)


def mesa(draw, x, base, height, width, color):
    # Stepped sandstone cliffs with wind-cut ledges.
    y = base - height
    for i in range(height):
        foot = max(0, i - height * 2 // 3)
        span = width + i // 6 + foot * foot // 6
        draw.line((x - span, y + i, x + span, y + i), color)
        if i in (2, 5, 6, 11):
            draw.line((x - span - 1, y + i, x + span // 2, y + i), EDGE[1])


def horizon(draw):
    draw.ellipse((74, 17, 104, 47), INK)
    for y in (34, 37, 41):
        draw.line((73, y, 105, y), PAPER)
    draw.ellipse((412, 21, 426, 35), INK)
    draw.ellipse((416, 19, 427, 31), PAPER)
    draw.ellipse((436, 16, 442, 22), DARK)
    for x, height, width in [(53, 22, 10), (111, 12, 11), (466, 25, 8), (401, 9, 13)]:
        mesa(draw, x, 47, height, width, EDGE[1])
    for x, height, width in [(37, 16, 5), (51, 10, 2), (124, 8, 4),
                             (450, 13, 5), (480, 20, 7), (489, 14, 3)]:
        mesa(draw, x, 48, height, width, DARK)
    draw.line((20, 48, W - 21, 48), DARK, 2)


def seal(draw, x, y):
    # A sunburst stamped into a pool of red wax.
    rng = random.Random(19)
    for i in range(28):
        a = i * math.tau / 28
        r = rng.randrange(12, 15)
        u, v = x + round(r * math.cos(a)), y + round(r * math.sin(a))
        draw.ellipse((u - 4, v - 3, u + 4, v + 5), DARK)
        draw.ellipse((u - 4, v - 4, u + 4, v + 3), WAX)
    for r, color in [(15, LIGHT), (13, SHADE), (11, WAX)]:
        draw.ellipse((x - r, y - r, x + r, y + r), color)
    for i in range(12):
        a = i * math.tau / 12
        draw.line((x, y, x + round(10 * math.cos(a)), y + round(10 * math.sin(a))), LIGHT, 2)
    draw.ellipse((x - 6, y - 6, x + 6, y + 6), SHADE, LIGHT)
    draw.arc((x - 6, y - 6, x + 6, y + 6), 30, 150, DARK)


def calendar(font, cal):
    page = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(page)
    parchment(draw)
    horizon(draw)

    def label(x, y, s, color=INK, shadow=EDGE[3], scale=1):
        rows = font.render(s, color, shadow)
        left = x - len(rows[0]) * scale // 2
        for j, row in enumerate(rows):
            for i, pixel in enumerate(row):
                if pixel:
                    u, v = left + i * scale, y + j * scale
                    draw.rectangle((u, v, u + scale - 1, v + scale - 1), pixel)

    def diamond(x, y, r, color):
        draw.polygon([(x - r, y), (x, y - r), (x + r, y), (x, y + r)], color)

    label(260, 15, "The Calendar of Tyr", DARK, EDGE[1], 2)
    label(260, 36, f"{cal.YEAR_DAYS} days", DARK)
    for x in (222, 298):
        diamond(x, 40, 3, INK)

    starts = cal.START_DAY
    col, y = 0, 54
    for name, first, count in cal.MONTHS:
        festival = name in cal.FESTIVALS
        if festival:
            y += 79
            draw.polygon([(19, y), (500, y), (492, y + 9), (500, y + 18),
                          (19, y + 18), (27, y + 9)], INK, DARK)
            for x in (39, 480):
                diamond(x, y + 9, 5, GOLD)
                diamond(x, y + 9, 2, DARK)
            label(128, y + 5, name.upper(), GOLD, DARK)
            label(391, y + 5, f"Days {first}-{first + count - 1}", PAPER, DARK)
        else:
            cx = 80 + col * 120
            if col:
                draw.line((cx - 60, y + 2, cx - 60, y + 73), EDGE[1])
            label(cx, y, name.upper(), DARK)
            draw.line((cx - 50, y + 11, cx + 50, y + 11), EDGE[1])
            for x in (cx - 50, cx + 50):
                diamond(x, y + 11, 2, INK)

        for i in range(count):
            if festival:
                x, v = 260 + (i - count // 2) * 22, y + 5
                color, shadow = PAPER, DARK
            else:
                x, v = cx - 45 + i % 6 * 18, y + 16 + i // 6 * 12
                color, shadow = INK, EDGE[4]
            if first + i in starts.values():
                draw.rounded_rectangle((x - 9, v - 2, x + 8, v + 10), 4, WAX, SHADE)
                color, shadow = GOLD, DARK
            label(x, v, str(i + 1), color, shadow)

        if festival:
            col, y = 0, y + 25
        else:
            col += 1

    seal(draw, 260, 386)
    for sequel, title, x in [(False, "Shattered Lands", 130), (True, "Wake of the Ravager", 390)]:
        label(x, 370, title.upper(), DARK)
        day = starts[sequel]
        label(x, 382, f"{cal.day_name(day)}  (day {day})", SHADE)
        label(x, 394, "Year of " + cal.year_name(cal.START_YEAR[sequel]))
    return page.resize((2 * W, 2 * H), Image.Resampling.NEAREST)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", nargs="?", default=MOD / "docs/calendar-of-tyr.png")
    parser.add_argument("--calendar", help="path to another version of dsloader/tyrcalendar.py")
    args = parser.parse_args()
    if args.calendar:
        spec = importlib.util.spec_from_file_location("dsloader.tyrcalendar", args.calendar)
        cal = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cal)
    game = os.environ.get("DS_GAME", str(MOD / "dos"))
    font = art.GameArt.of(game).font
    if font is None:
        sys.exit("Set DS_GAME to a Shattered Lands installation with RESOURCE.GFF")
    if not hasattr(cal, "START_DAY"):
        sys.exit("Pass --calendar with the festivals version of tyrcalendar.py (requires START_DAY)")
    calendar(font, cal).save(args.out)
