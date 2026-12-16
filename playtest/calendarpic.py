# calendarpic.py [OUT]: the manual's picture of the Calendar of Tyr (obsidian-edition/docs/calendar-of-tyr.png), in
# the look of the game's proclamation: its parchment colours and ink, the game's own font (RESOURCE.GFF FONT 100 of
# the game in $GAME), drawn at the game's pixel size and doubled. The months, festivals and start days come from
# dsloader.tyrcalendar, so running this again redraws it after a change there.
import os, random, sys
from PIL import Image, ImageDraw

PT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(PT)
sys.path.insert(0, os.path.join(REPO, "obsidian-edition"))
from dsloader import art, tyrcalendar as cal  # noqa: E402

GAME = os.environ.get("DS_GAME") or os.path.join(os.environ.get("PLAYTEST_WORK", "/tmp/playtest"), "inst")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, "obsidian-edition", "docs", "calendar-of-tyr.png")
FONT = art.GameArt.of(GAME).font
if FONT is None:
    raise SystemExit(f"no game font in {GAME} (RESOURCE.GFF): set DS_GAME")
SCALE = 2
# the proclamation's colours (its parchment from light to its burnt edge, its ink, its seal)
PAPER = [(255, 203, 166), (247, 195, 158), (243, 186, 146), (239, 178, 138)]
EDGE = [(235, 170, 130), (227, 162, 121), (223, 154, 113), (215, 138, 101), (207, 134, 93), (203, 125, 89)]
INK, INK_SHADOW = (166, 60, 28), (223, 154, 113)
SEAL, SEAL_DARK, SEAL_LIGHT = (223, 0, 0), (182, 4, 0), (255, 32, 12)
BOX, BOX_EDGE, FEST_BOX = (255, 211, 170), (215, 138, 101), (243, 170, 130)

START = getattr(cal, "START_DAY", {False: 1, True: 1})  # (each game's first day; 1 until the festivals thread)
CW, CH = 17, 12                              # a day's box
MW, FW = 6 * CW, 5 * CW                       # a month (6 x 5 days), a festival (5 days)
GAP, MARGIN, TOP = 12, 24, 58
ROW_H = 13 + 5 * CH + 18
W = MARGIN * 2 + 4 * MW + FW + 4 * GAP
H = TOP + 3 * ROW_H + 40

random.seed(375)
img = Image.new("RGB", (W, H), (0, 0, 0))
px = img.load()
# the parchment: a ragged edge, darker towards it, dithered as the game's is
def edge_at(i, n):
    return 3 + int(3 * random.random()) + (2 if (i // 7) % 3 == 0 else 0)
left = [edge_at(y, H) for y in range(H)]; right = [edge_at(y, H) for y in range(H)]
top = [edge_at(x, W) for x in range(W)]; bottom = [edge_at(x, W) for x in range(W)]
for y in range(H):
    for x in range(W):
        if x < left[y] or x >= W - right[y] or y < top[x] or y >= H - bottom[x]:
            continue
        d = min(x - left[y], W - right[y] - 1 - x, y - top[x], H - bottom[x] - 1 - y)
        if d < 6:
            px[x, y] = EDGE[min(len(EDGE) - 1, max(0, 5 - d + random.randint(-1, 1)))]
        else:
            px[x, y] = PAPER[random.choice((1, 2)) if random.random() < 0.12 else 0]

def text(x, y, s, ink=INK, shadow=INK_SHADOW, centre=False):
    rows = FONT.render(s, ink, shadow)
    w = len(rows[0]) if rows and rows[0] else 0
    if centre:
        x -= w // 2
    for dy, row in enumerate(rows):
        for dx, c in enumerate(row):
            if c is not None and 0 <= x + dx < W and 0 <= y + dy < H:
                px[x + dx, y + dy] = c
    return w

def seal(cx, cy, r):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= r * r:
                px[x, y] = SEAL_DARK if d2 > (r - 1) ** 2 else (SEAL_LIGHT if (x - cx) + (y - cy) < -r // 2 else SEAL)

draw = ImageDraw.Draw(img)
def big(cx, y, s, k=2):
    rows = FONT.render(s, INK, INK_SHADOW)
    w = len(rows[0])
    x0 = cx - w * k // 2
    for dy, row in enumerate(rows):
        for dx, c in enumerate(row):
            if c is not None:
                for a in range(k):
                    for b in range(k):
                        px[x0 + dx * k + a, y + dy * k + b] = c
big(W // 2, 10, "The Calendar of Tyr")
text(W // 2, 34, "375 days: twelve months of 30, and a festival of 5 after every fourth", ink=(166, 60, 28),
     shadow=None, centre=True)

starts = {START[False]: "Shattered Lands", START[True]: "Wake of the Ravager"}
def block(x, y, name, first, days, festival):
    cols = 5 if festival else 6
    text(x, y, name, ink=SEAL_DARK if festival else INK)
    gy = y + 13
    for i in range(days):
        cx, cy = x + (i % cols) * CW, gy + (i // cols) * CH
        draw.rectangle([cx, cy, cx + CW - 2, cy + CH - 2], fill=FEST_BOX if festival else BOX, outline=BOX_EDGE)
        if first + i in starts:
            seal(cx + CW // 2 - 1, cy + CH // 2 - 1, 6)
            text(cx + CW // 2 - 1, cy + 1, str(i + 1), ink=(255, 239, 162), shadow=SEAL_DARK, centre=True)
        else:
            text(cx + CW // 2 - 1, cy + 1, str(i + 1), shadow=None, centre=True)
    rows = 1 if festival else 5
    text(x, gy + rows * CH + 2, f"days {first}-{first + days - 1}", ink=(207, 134, 93), shadow=None)

for r in range(3):
    x, y = MARGIN, TOP + r * ROW_H
    for name, first, days in cal.MONTHS[r * 5:r * 5 + 5]:
        fest = name in cal.FESTIVALS
        block(x, y, name, first, days, fest)
        x += (FW if fest else MW) + GAP

fy = TOP + 3 * ROW_H + 2
seal(MARGIN + 5, fy + 4, 5)
sl, rav = START[False], START[True]
same = sl == rav
line = (f"{cal.day_name(sl)}: both games start, 08:00" if same else
        f"{cal.day_name(sl)}: Shattered Lands starts.  {cal.day_name(rav)}: Wake of the Ravager, a year on")
text(MARGIN + 14, fy, line)
text(MARGIN, fy + 13, f"Shattered Lands: the Year of {cal.year_name(cal.START_YEAR[False])}.  "
     f"Wake of the Ravager: {cal.year_name(cal.START_YEAR[True])}.")
img = img.resize((W * SCALE, H * SCALE), Image.NEAREST)
img.save(OUT, optimize=True)
print(OUT, img.size)
