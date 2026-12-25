"""The game menu's Keys page: what each key does, on two parchments (pagescreen.py shows it).

Each line holds with the mod in both games: read from the programs' own key tables (HOW-THE-GAME-WORKS.md, "The
game's keys") and from the keys DSCLOG and DSCLOG2 take (OUR_KEY, MAP_KEY). Q opens the END MOVE menu in both (it
doesn't end the turn by itself, as their manuals have it), and the arrow keys walk. The one switch that takes keys
away is quick save's: with it off F5 and F9 are the game's own, and the page leaves them out.
"""
from . import art, calendarboard as board
from .smallfont import SmallFont

CLOSE, NO_KEY = 0xFFFF, 0  # (a button's target and key: pagescreen.py's)
QUICK = (("F5", "quick save"), ("F9", "quick load"))
COLUMNS = (
    (("SCREENS", (("Tab", "this menu"), ("I", "inventory"), ("V", "view character"), ("U", "spells and psionics"),
                  ("E", "effects"), ("M", "area map"), ("L", "combat log on or off"), ("T", "loot a body or chest"),
                  ("S", "sell plain gear"))),
     ("SAVING", (*QUICK, ("F1, F2", "save, load")))),
    (("PARTY", (("Arrows", "walk"), ("1-4", "choose the leader"), ("5, 6", "show all or just one"),
                ("H", "center on the leader"), ("Alt", "find things to click"))),
     ("IN A FIGHT", (("Tab", "choose an enemy"), ("Enter", "attack that enemy"), ("G, W", "guard, wait"),
                     ("Q", "menu to end the turn"), ("R", "squares in reach"), ("F10", "take back a move"),
                     ("Space", "end computer control")))),
)
# (for each of calendarboard.SIZES: the sheets; the text's left edges, its width and first line; the meanings' place
# after the keys; a line's height; the DONE button)
SHEETS = (((2, 3, 157, 170), (161, 3, 157, 170)), ((6, 8, 233, 228), (241, 8, 233, 228)))
LEFT, WIDTH, TOP = ((12, 171), (20, 255)), (137, 205), (12, 18)
MEANING, LINE = (36, 54), (9, 12)
DONE = ((128, 176, 192, 191), (195, 240, 285, 255))


class _Small(SmallFont):
    render = art.Font.render


class Keys(board.Board):
    pages = 1

    def __init__(self, folder, wide, quick_save=True):
        wide = int(bool(wide))
        rows, self.font = board.background(folder, wide, SHEETS[wide])
        self.rows = [r[:] for r in rows]
        self.wide = wide
        letters = self.font if wide else _Small()  # (the game's own are too wide at 320)
        for left, sections in zip(LEFT[wide], COLUMNS):
            y = TOP[wide]
            for heading, lines in sections:
                self.text(left + WIDTH[wide] // 2, y, heading)
                self.rule(left, left + WIDTH[wide], y + 11)
                y += 17
                for key, meaning in lines:
                    if quick_save or (key, meaning) not in QUICK:
                        self.write(left + 2, y, key, board.SHADE, letters)
                        self.write(left + MEANING[wide], y, meaning, board.INK, letters)
                        y += LINE[wide]
                y += 5
        self.button(*DONE[wide], "DONE")

    def write(self, x, y, text, color, font):
        """TEXT from X on (text() centres it)."""
        for j, row in enumerate(font.render(text, color, board.SHADOW)):
            for i, pixel in enumerate(row):
                if pixel:
                    self.rows[y + j][x + i] = pixel

    def page(self, index):
        return bytes(channel for row in self.rows for pixel in row for channel in pixel)

    def buttons(self, index):
        return [(*DONE[self.wide], CLOSE, NO_KEY)]


def make(log, folder, wide):
    """The page for the game LOG reads, drawn from its FOLDER; LOG's quick save switch says if F5 and F9 are ours."""
    return Keys(folder, wide, log.quicksave.keys)
