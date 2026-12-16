# calendarpic.py [OUT]: the manual's picture of the Calendar of Tyr (obsidian-edition/docs/calendar-of-tyr.png),
# drawn from dsloader.tyrcalendar's months and festivals, so a change there is redrawn by running this again
import os, sys
from PIL import Image, ImageDraw, ImageFont

PT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(PT)
sys.path.insert(0, os.path.join(REPO, "obsidian-edition"))
from dsloader import tyrcalendar as cal  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "obsidian-edition", "docs", "calendar-of-tyr.png")
FONTS = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(FONTS + name, size)
TITLE, HEAD, BODY, SMALL = font("DejaVuSerif-Bold.ttf", 34), font("DejaVuSerif-Bold.ttf", 21), font("DejaVuSans.ttf", 15), font("DejaVuSerif.ttf", 15)
PAPER, INK, FAINT, RUST, CELL, LINE = "#ead7ad", "#3b2714", "#7a5d3a", "#9b3415", "#f3e6c6", "#b89868"

COLS, ROWS, CW, CH = 6, 5, 34, 26           # a month: 30 days in 6 columns
MW = COLS * CW                              # a month's width
FW = 5 * CW                                 # a festival: 5 days in a row
GAP, MARGIN, TOP = 22, 36, 112
ROW_H = 40 + ROWS * CH + 30                 # a season's row: the names, the days, the day numbers line
W = MARGIN * 2 + 4 * MW + FW + 4 * GAP
H = TOP + 3 * ROW_H + 92

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
d.rectangle([8, 8, W - 9, H - 9], outline=LINE, width=3)
d.text((W // 2, 30), "The Calendar of Tyr", font=TITLE, fill=INK, anchor="mt")
d.text((W // 2, 74), "A year of 375 days: twelve months of 30 days, and a festival of 5 days after every fourth month",
       font=SMALL, fill=FAINT, anchor="mt")

def block(x, y, name, first, days, festival):
    cols = 5 if festival else COLS
    rows = 1 if festival else ROWS
    d.text((x, y), name, font=HEAD, fill=RUST if festival else INK)
    gy = y + 34
    for i in range(days):
        cx, cy = x + (i % cols) * CW, gy + (i // cols) * CH
        day = first + i
        fill = "#f0c9a8" if festival else CELL
        if day == 1:
            fill = "#f2b95a"                 # the year's first day: highest sun, the day both games start
        d.rectangle([cx, cy, cx + CW - 3, cy + CH - 3], fill=fill, outline=LINE)
        d.text((cx + CW // 2 - 1, cy + CH // 2 - 1), str(i + 1), font=BODY, fill=INK, anchor="mm")
    note = f"days {first}-{first + days - 1} of the year"
    d.text((x, gy + rows * CH + 4), note, font=SMALL, fill=FAINT)
    if festival:
        d.text((x, gy + CH + 26), "festival", font=SMALL, fill=RUST)

seasons = [cal.MONTHS[i:i + 5] for i in (0, 5, 10)]
for r, season in enumerate(seasons):
    y = TOP + r * ROW_H
    x = MARGIN
    for name, first, days in season:
        fest = name in cal.FESTIVALS
        block(x, y, name, first, days, fest)
        x += (FW if fest else MW) + GAP

fy = TOP + 3 * ROW_H + 8
d.rectangle([MARGIN, fy + 2, MARGIN + 20, fy + 20], fill="#f2b95a", outline=LINE)
d.text((MARGIN + 30, fy), "1 Dominary, highest sun: the year's first day, and where a new game starts at 08:00",
       font=SMALL, fill=INK)
d.text((MARGIN, fy + 30), f"Shattered Lands: the Year of {cal.year_name(cal.START_YEAR[False])} (the year Kalak died).   "
       f"Wake of the Ravager: a year later, {cal.year_name(cal.START_YEAR[True])}.", font=SMALL, fill=INK)
d.text((MARGIN, fy + 54), "Months and festivals: The Ivory Triangle (TSR, 1993). Year names: the Dark Sun boxed set (TSR, 1991).",
       font=SMALL, fill=FAINT)
img.save(OUT, optimize=True)
print(OUT, img.size)
