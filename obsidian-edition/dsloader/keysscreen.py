"""The game menu's Keys page: what each key does, on two parchments (pagescreen.py shows it).

Each line holds with the mod in both games: read from the programs' own key tables (HOW-THE-GAME-WORKS.md, "The
game's keys") and from the keys DSCLOG and DSCLOG2 take (OUR_KEY, MAP_KEY). Q opens the END MOVE menu in both (it
doesn't end the turn by itself, as their manuals have it), and the arrow keys walk, as W, A, S and D do. The one switch that takes keys
away is quick save's: with it off F5 and F9 are the game's own, and the page leaves them out.

With a game controller connected to Dark Sun Recompiled (pagescreen.controller) two pages of its buttons come first.
They hold what Recompiled's runtime/pad.c sends for each button, in the words of its docs/PLAYING.md ("With a
controller"): its tests/unit/test_pad_words.py reads CONTROLLER here and fails when the three differ.
"""
from . import art, calendarboard as board, pagescreen
from .journalboard import LAYOUTS
from .smallfont import SmallFont

TITLE = "The Keys"
QUICK = ("F5, F9", "quick save, load")
COLUMNS = (
    (("SCREENS", (("Esc", "the game menu"), ("I", "inventory"), ("V", "view character"), ("U", "spells and psionics"),
                  ("E", "effects"), ("M", "area map"), ("O", "world map"), ("J", "journal"), ("C", "calendar"),
                  ("K", "this page"), ("L", "combat log on or off"))),
     ("SAVING", (QUICK, ("F1, F2", "save, load")))),
    (("PARTY", (("WASD", "walk (arrows too)"), ("1-4", "choose the leader"), ("5, 6", "show all or just one"),
                ("H", "center on the leader"), ("Alt", "find things to click"),
                ("T, S", "loot, sell plain gear"))),
     ("IN A FIGHT", (("Tab", "choose an enemy"), ("Enter", "attack that enemy"), ("G, W", "guard, wait"),
                     ("Q", "menu to end the turn"), ("R", "squares in reach"), ("F10", "take back a move"),
                     ("Space", "end computer control")))),
)
# The controller's pages, two sheets each, by an Xbox controller's names. (LS and RS are the sticks pressed in.)
PRESSED = ("LS, RS", "press: zoom out, in")  # (the wide view's alone)
SAVE = ("LB", "quick save")
FRAMES = ("LS", "press: FPS on or off")
CONTROLLER = (
    ((("ON THE MAP", (("L stick", "move the pointer"), ("A", "click: walk, talk"), ("X", "right click"),
                      ("B", "close a screen"), ("Y", "inventory"), ("D-pad", "walk"), ("LB, RB", "choose the leader"),
                      ("LT", "find what to click"), ("R stick", "scroll the map"), PRESSED,
                      ("Start", "the game menu"), ("Back", "area map"))),),
     (("HOLD RT AND PRESS", (("A, B", "yes, no"), ("X", "loot a body or chest"), ("Y", "sell plain gear"), SAVE,
                             ("RB", "load a save"), ("Up", "spells and psionics"), ("Right", "journal"), ("Left", "view character"),
                             ("Down", "combat log on or off"), FRAMES, ("Start", "Enter"))),)),
    ((("IN A FIGHT", (("LB, RB", "choose an enemy"), ("Y", "attack that enemy"), ("A", "click: move, attack"),
                      ("D-pad", "nudge the pointer"), ("Others", "as on the map"))),
      ("IN A WINDOW", (("A", "click"), ("X", "right click"), ("B", "close it")))),
     (("HOLD RT IN A FIGHT", (("A, B", "yes, no"), ("X, Y", "guard, wait"), ("LB", "take back a move"),
                              ("RB", "menu to end the turn"), ("D-pad", "as on the map"), ("Start", "Enter"), ("Back", "end computer control"))),
      ("ON THESE PAGES", (("D-pad", "turn the page"), ("R stick", "turn the page"), ("B", "close"))))),
)
SWAPPED = {"A": "B", "B": "A", "A, B": "B, A"}  # (Recompiled's controllerswap=1)
# (for each of calendarboard.SIZES: the sheets; the text's left edges, its width and first line; the meanings' place
# after the keys; a line's height; the DONE button)
SHEETS = (((2, 3, 157, 170), (161, 3, 157, 170)), ((6, 8, 233, 228), (241, 8, 233, 228)))
LEFT, WIDTH, TOP = ((12, 171), (20, 255)), (137, 205), (12, 18)
MEANING, LINE = (36, 54), (8, 12)
DONE = ((128, 176, 192, 191), (195, 240, 285, 255))


class _Small(SmallFont):
    render = art.Font.render


class Keys(board.Sheet, pagescreen.Pages):
    """The keys on one page; with a controller (PAD: pagescreen.controller's word) its own two before it."""

    def __init__(self, folder, wide, quick_save=True, pad=""):
        self.wide = wide = int(bool(wide))
        super().__init__(*board.background(folder, wide, SHEETS[wide]))
        self.letters = self.font if wide else _Small()  # (the game's own are too wide at 320)
        left_out = (() if quick_save else (QUICK, SAVE)) + (() if wide else (PRESSED,))
        self.sheets = (*CONTROLLER, COLUMNS) if pad else (COLUMNS,)
        self.count = len(self.sheets)
        self.pictures = []
        blank = self.rows
        for index, columns in enumerate(self.sheets):
            self.rows = [row[:] for row in blank]
            swapped = SWAPPED if pad == pagescreen.SWAPPED and columns is not COLUMNS else {}
            for left, sections in zip(LEFT[wide], columns):
                self.column(left, sections, left_out, swapped)
            for rect, label, there in self.foot(index):
                self.stone(rect, label, there)
            self.pictures.append(self.data())

    def column(self, left, sections, left_out, swapped):
        y = TOP[self.wide]
        for heading, lines in sections:
            self.text(left + WIDTH[self.wide] // 2, y, heading)
            self.rule(left, left + WIDTH[self.wide], y + 11)
            y += 17
            # (further right where a key's name is long: the sticks', at 320)
            meanings = left + max(MEANING[self.wide], *(self.across(key) + 6 for key, _ in lines))
            for line in lines:
                if line not in left_out:
                    key, meaning = line
                    self.write(left + 2, y, swapped.get(key, key), board.SHADE, self.letters)
                    self.write(meanings, y, meaning, board.INK, self.letters)
                    y += LINE[self.wide]
            y += 5

    def across(self, text):
        return sum(self.letters.glyph(c)[0] for c in text)

    def foot(self, index):
        """The buttons under page INDEX: (rectangle, label, whether it does something)."""
        if self.count == 1:
            return ((DONE[self.wide], "DONE", True),)
        before, after, done = LAYOUTS[self.wide].foot  # (the Journal's places)
        return (before, "< PREV", index > 0), (after, "NEXT >", index + 1 < self.count), (done, "DONE", True)

    def write(self, x, y, text, color, font):
        """TEXT from X on (text() centres it)."""
        for j, row in enumerate(font.render(text, color, board.SHADOW)):
            for i, pixel in enumerate(row):
                if pixel:
                    self.rows[y + j][x + i] = pixel

    def page(self, index):
        return self.pictures[index]

    def buttons(self, index):
        out = []
        for rect, label, there in self.foot(index):
            if label == "DONE":
                out.append(pagescreen.Button(*rect, pagescreen.CLOSE))
            elif there:
                # (twice in one place, for two keys each: the arrows, and the wheel, which the right stick turns)
                target, keys = (index - 1, ("Left", "Up")) if label == "< PREV" else (index + 1, ("Right", "Down"))
                out += [pagescreen.Button(*rect, target, key) for key in keys]
        return out


def make(log, folder, wide, pad=""):
    """The page for the game LOG reads, drawn from its FOLDER; LOG's quick save switch says if F5 and F9 are ours."""
    return Keys(folder, wide, log.quicksave.keys, pad)


def show(log):
    pad = pagescreen.controller()
    return pagescreen.show(log, TITLE, lambda folder, wide: make(log, folder, wide, pad), key="k")
