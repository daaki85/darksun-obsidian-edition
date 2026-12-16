"""The look of the Loader: widgets styled like Shattered Lands' own screens.

The borders and hand-lettered title are drawn at startup without game data.

Accessibility (AODA, whose standard is WCAG 2.0 level AA): text colours meet
4.5:1 contrast (see palette.py), keyboard focus is drawn in bright yellow, and
all text can be enlarged (Ctrl + / Ctrl -).
"""

from pathlib import Path
import random
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import Tuple

from .palette import (LEDGER_COLOURS, AMBER, BUTTON, BUTTON_LIT, DARK, DEEP, EDGE_LIT, FOCUS, GREEN, LOG_COLOURS,  # noqa: F401
                      MONSTER_COLOUR, NAME, PALE, PARTY_COLOURS, PANEL, PSI_BLUE, ROCK, SAND, SHADOW, STONE,
                      SUBTITLE, YELLOW, EMBER, LINTEL)  # (GREEN and the colours for the logs: the viewer's, from here)

# Named fonts, so Ctrl + / Ctrl - can enlarge all text at once
BASE_SIZES = {"TkDefaultFont": 10, "TkTextFont": 10, "TkFixedFont": 10, "TkHeadingFont": 10,
              "TkMenuFont": 10, "LedgerHeading": 11, "LedgerTitle": 20, "LedgerSmall": 9, "LedgerFixedBold": 10,
              "LedgerFixedSmall": 9}
_scale = 1.0
_fonts = {}  # tkinter deletes a named font when its Font object goes, so keep them


# A tab's padding (left and right, top and bottom), and what its border adds to its width: the
# Loader's window keeps its right-hand pane wide enough for all its tabs' names (viewer.tabs_width)
TAB_PADDING = (8, 4)
TAB_EDGES = 12

def _family(*preferred: str) -> str:
    available = set(tkfont.families())
    return next((f for f in preferred if f in available), preferred[-1])


def make_fonts(root: tk.Misc) -> None:
    serif = _family("Georgia", "Times New Roman", "DejaVu Serif", "Liberation Serif", "Times")
    for name, family, weight, slant in (("LedgerHeading", serif, "bold", "roman"),
                                        ("LedgerTitle", serif, "bold", "roman"),
                                        ("LedgerSmall", "TkDefaultFont", "normal", "italic"),
                                        ("LedgerFixedBold", "TkFixedFont", "bold", "roman"),  # the log's names
                                        ("LedgerFixedSmall", "TkFixedFont", "normal", "roman")):  # its working
        if name not in _fonts:
            if family in ("TkDefaultFont", "TkFixedFont"):
                family = tkfont.nametofont(family).actual("family")
            _fonts[name] = tkfont.Font(root, name=name, family=family, weight=weight, slant=slant,
                                       size=BASE_SIZES[name])
    set_scale(root, _scale)


def set_scale(root: tk.Misc, scale: float) -> float:
    """Make all text `scale` times its usual size (0.8 to 2.5)."""
    global _scale
    _scale = min(max(scale, 0.8), 2.5)
    for name, size in BASE_SIZES.items():
        try:
            tkfont.nametofont(name).configure(size=round(size * _scale))
        except tk.TclError:
            pass
    style = ttk.Style(root)
    style.configure("Treeview", rowheight=round(20 * _scale))
    return _scale


def scale() -> float:
    return _scale


def fonts() -> Tuple[str, str, str]:
    """(title, heading, text) fonts: a heavy serif like the game's screen titles."""
    return "LedgerTitle", "LedgerHeading", "TkFixedFont"


def _rim(root: tk.Misc, gold: bool, face: str = DEEP, raised: bool = False) -> tk.PhotoImage:
    """Keep the face flat. The fixed corners hold the plate's paired rivets."""
    size = 33
    image = tk.PhotoImage(master=root, width=size, height=size)
    if gold:
        light, mid, dark = "#FFF2A6", "#DB963B", "#763A1D"
    else:
        light, mid, dark = "#C0BBD7", "#797699", "#403C5A"
    # The lower lip of a recessed panel catches the light from above.
    bright = ("#100E21", light, mid, dark, SHADOW)
    dim = ("#100E21", dark, mid, light, SHADOW)
    rnd = random.Random(17 if gold else 23)
    rows = []
    for y in range(size):
        row = []
        for x in range(size):
            near, far = min(x, y), size - 1 - max(x, y)
            depth = min(near, far)
            edge = bright if (near < far) == (raised or gold) else dim
            colour = face
            if depth < 5:
                colour = edge[depth]
                if depth in (1, 2, 3) and rnd.randrange(16) == 0:
                    colour = edge[depth + rnd.choice((-1, 1))]
            if gold:
                side = min(x, size - 1 - x)
                if side < 15 and depth >= 3:
                    colour = (dark, mid, mid, light)[min(3, side - 3)]
                    if side > 6:
                        colour = mid if side < 13 else dark if side == 13 else SHADOW
                # Each end cap gets a top and bottom stud, even when the label wraps.
                dx, dy = side - 8, min(y, size - 1 - y) - 8
                d = abs(dx) + abs(dy)
                if d <= 4:
                    colour = (light, "#62EBD4", "#19747B", SHADOW, dark)[d]
            row.append(colour)
        rows.append("{" + " ".join(row) + "}")
    image.put(" ".join(rows))
    return image


def _card_styles(root: tk.Tk, style: ttk.Style) -> None:
    # The Tcl elements outlive any one card. Keep one set per interpreter.
    if "Party.stone" not in style.element_names():
        stone, gold = _rim(root, False), _rim(root, True)
        raised, hover = _rim(root, False, DARK, True), _rim(root, False, PANEL, True)
        root.party_rims = (stone, gold)
        root.control_rims = (raised, hover)
        style.element_create("Party.stone", "image", stone, border=5, sticky="nsew")
        style.element_create("Party.gold", "image", gold, border=(15, 13), padding=(15, 5), sticky="nsew")
        style.element_create("Carved.button", "image", raised, ("pressed", stone),
                             ("active", hover), border=5, sticky="nsew")
        style.element_create("Carved.tab", "image", raised, ("selected", stone),
                             ("active", hover), border=5, sticky="nsew")
        # Retain clam's nested focus, padding and label elements for keyboard traversal.
        for widget, element in (("TButton", "Carved.button"), ("TNotebook.Tab", "Carved.tab")):
            layout = style.layout(widget)[0][1]
            # clam's border is drawn last. Paint the opaque stone before its label.
            layout.pop("border", None)
            style.layout(widget, [(element, layout)])
    style.layout("Card.TFrame", [("Party.stone", {"sticky": "nsew", "children": [
        ("Frame.padding", {"sticky": "nsew"})]})])
    style.layout("CardName.TLabel", [("Party.gold", {"sticky": "nsew", "children": [
        ("Label.padding", {"sticky": "nsew", "children": [
            ("Label.label", {"sticky": "nsew"})]})]})])


class ConnectionLight(tk.Canvas):
    """A hollow socket when offline, amber during a build, green when attached."""

    def __init__(self, parent):
        super().__init__(parent, width=16, height=16, background=DARK, highlightthickness=0,
                         borderwidth=0, takefocus=False)
        self.create_oval(0, 0, 15, 15, fill=SHADOW, outline=EDGE_LIT)
        self.lens = self.create_oval(3, 3, 12, 12, fill=DEEP, outline=SHADOW)
        self.glint = self.create_rectangle(5, 5, 6, 6, outline="", fill=PALE, state="hidden")

    def set(self, connected: bool, building: bool = False) -> None:
        self.itemconfigure(self.lens, fill=GREEN if connected else AMBER if building else DEEP)
        self.itemconfigure(self.glint, state="normal" if connected or building else "hidden")


def apply(root: tk.Tk) -> None:
    """Style the ttk widgets like the game's stone panels and buttons."""
    root.configure(background=DARK)
    make_fonts(root)
    style = ttk.Style(root)
    style.theme_use("clam")  # the theme whose bevels can be coloured
    _, heading, _ = fonts()
    # the game's stone buttons, a shade darker behind the text so it stays readable;
    # the lighter stone is kept for the bevel
    bevel = dict(background=DARK, foreground=PALE, lightcolor=EDGE_LIT, darkcolor=SHADOW,
                 bordercolor=SHADOW, focuscolor=FOCUS)
    style.configure(".", background=STONE, foreground=PALE, fieldbackground=DEEP, troughcolor=SHADOW,
                    selectbackground=PANEL, selectforeground=YELLOW, insertcolor=PALE, focuscolor=FOCUS,
                    lightcolor=STONE, darkcolor=STONE, bordercolor=SHADOW, arrowcolor=PALE)
    style.configure("TFrame", background=DARK)
    style.configure("Panel.TFrame", background=PANEL)
    style.configure("TLabel", background=DARK, foreground=PALE)
    style.configure("Status.TLabel", background=DARK, foreground=YELLOW)
    style.configure("TButton", padding=(7, 2), font=heading, **bevel)
    style.configure("Play.TButton", font=heading, padding=(10, 4), foreground="#FFF2CD")
    style.map("TButton", background=[("pressed", DEEP), ("active", STONE)],
              foreground=[("pressed", YELLOW), ("active", YELLOW)],
              lightcolor=[("pressed", SHADOW)], darkcolor=[("pressed", EDGE_LIT)])
    for kind in ("TCheckbutton", "TRadiobutton"):
        style.configure(kind, background=DARK, foreground=PALE, indicatorbackground=DEEP,
                        indicatorforeground=YELLOW, focuscolor=FOCUS)
        style.map(kind, background=[("active", STONE)], foreground=[("active", YELLOW)],
                  indicatorbackground=[("active", DARK)])
    style.configure("TEntry", fieldbackground=DEEP, foreground=YELLOW, insertcolor=PALE)
    style.configure("TCombobox", fieldbackground=DEEP, foreground=YELLOW, background=BUTTON,
                    arrowcolor=PALE)
    style.map("TCombobox", fieldbackground=[("readonly", DEEP)], foreground=[("readonly", YELLOW)],
              selectbackground=[("readonly", DEEP)], selectforeground=[("readonly", YELLOW)])
    root.option_add("*TCombobox*Listbox.background", DEEP)
    root.option_add("*TCombobox*Listbox.foreground", YELLOW)
    root.option_add("*TCombobox*Listbox.selectBackground", PANEL)
    root.option_add("*TCombobox*Listbox.selectForeground", YELLOW)
    style.configure("TLabelframe", background=STONE, bordercolor=SHADOW, lightcolor=EDGE_LIT, darkcolor=DARK)
    style.configure("TLabelframe.Label", background=STONE, foreground=YELLOW, font=heading)
    # the Options tab's sections: a full-width stone button that opens and closes each one
    style.configure("Section.TButton", anchor="w", padding=(8, 4), font=heading, **dict(bevel, foreground=YELLOW))
    style.map("Section.TButton", background=[("pressed", DEEP), ("active", STONE)],
              lightcolor=[("pressed", SHADOW)], darkcolor=[("pressed", EDGE_LIT)])
    style.configure("SectionBody.TFrame", background=STONE, relief="groove", borderwidth=2)
    style.configure("TNotebook", background=SHADOW, bordercolor=SHADOW, tabmargins=(2, 4, 2, 0))
    style.configure("TNotebook.Tab", padding=TAB_PADDING, font=heading, **bevel)
    # the open tab sinks into the dark panel below it, its name in the game's amber
    style.map("TNotebook.Tab", background=[("selected", DEEP), ("active", STONE)],
              foreground=[("selected", AMBER), ("active", YELLOW)],
              lightcolor=[("selected", EDGE_LIT)])
    # the character cards: the character screen's dark stats panel
    _card_styles(root, style)
    style.configure("Card.TFrame", background=DEEP)
    style.configure("CardBody.TFrame", background=DEEP)
    style.configure("Card.TLabel", background=DEEP, foreground=PALE)
    style.configure("CardName.TLabel", background=DEEP, padding=(6, 2), foreground="#FFD268", font=heading)
    style.configure("CardStat.TLabel", font=heading, background=DEEP, foreground=YELLOW)
    style.configure("CardPsp.TLabel", font=heading, background=DEEP, foreground=PSI_BLUE)  # PSP in blue, as in the game
    style.configure("CardStatus.TLabel", background=DEEP, foreground=AMBER)
    style.configure("TPanedwindow", background=SHADOW)
    style.configure("Sash", sashthickness=6, background=DARK, lightcolor=EDGE_LIT, bordercolor=SHADOW)
    style.configure("TScrollbar", background=BUTTON, troughcolor=SHADOW, lightcolor=EDGE_LIT,
                    darkcolor=DARK, bordercolor=SHADOW, arrowcolor=PALE, gripcount=0)
    style.map("TScrollbar", background=[("active", BUTTON_LIT)])
    # the party table: yellow numbers on the dark stats panel, like the character screen
    style.configure("Treeview", background=DEEP, fieldbackground=DEEP, foreground=YELLOW,
                    bordercolor=SHADOW, lightcolor=DEEP, darkcolor=DEEP, rowheight=round(20 * _scale))
    style.map("Treeview", background=[("selected", DARK)], foreground=[("selected", AMBER)])
    style.configure("Treeview.Heading", font=heading, **bevel)
    style.map("Treeview.Heading", background=[("active", STONE)], foreground=[("active", YELLOW)])


def style_text(widget: tk.Text) -> None:
    """A log or list on the dark stone of the game's recessed panels. The border turns
    yellow while it has the keyboard focus."""
    widget.configure(background=DEEP, foreground=PALE, selectbackground=PANEL,
                     selectforeground=YELLOW, relief="flat", borderwidth=0, highlightthickness=2,
                     highlightbackground=SHADOW, highlightcolor=FOCUS)
    if isinstance(widget, tk.Text):  # a list has no insertion cursor or padding
        widget.configure(insertbackground=PALE, padx=8, pady=6)


def _rgb(colour: str) -> Tuple[int, int, int]:
    return int(colour[1:3], 16), int(colour[3:5], 16), int(colour[5:7], 16)


class ScrollArea(ttk.Frame):
    """A frame (INNER) that scrolls up and down when it's taller than the window: with the
    scrollbar, the wheel over it, and the arrow, page, Home and End keys once the area has the
    keyboard focus (outlined in yellow, like the other controls)."""

    def __init__(self, parent, padding=4):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, background=STONE, takefocus=1, highlightthickness=2,
                                highlightbackground=STONE, highlightcolor=FOCUS)
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = ttk.Frame(self.canvas, padding=padding)
        window = self.canvas.create_window(0, 0, window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda _e: self._fit())
        # a frame that shrinks wholly above the view is unmapped by the canvas, with no <Configure>: fit
        # again once Tk is idle, or the view stays scrolled past an empty end (issue #979)
        self.inner.bind("<Unmap>", lambda _e: self.after_idle(self._fit))
        self.canvas.bind("<Configure>", lambda e: (self.canvas.itemconfigure(window, width=e.width), self._fit()))
        for key, amount, what in (("<Up>", -1, "units"), ("<Down>", 1, "units"), ("<Prior>", -1, "pages"),
                                  ("<Next>", 1, "pages")):
            self.canvas.bind(key, lambda _e, a=amount, w=what: self.scroll(a, w))
        self.canvas.bind("<Home>", lambda _e: self.canvas.yview_moveto(0))
        self.canvas.bind("<End>", lambda _e: self.canvas.yview_moveto(1))
        self.bind_all("<MouseWheel>", self._wheel, add="+")
        self.bind_all("<Button-4>", self._wheel, add="+")
        self.bind_all("<Button-5>", self._wheel, add="+")

    def _fit(self) -> None:
        """The scrolled region: the inner frame, and no less than the window (so a frame that
        fits stays put at the top)."""
        height = max(self.inner.winfo_reqheight(), self.canvas.winfo_height())
        self.canvas.configure(scrollregion=(0, 0, self.canvas.winfo_width(), height))

    def scroll(self, amount: int, what: str = "units") -> None:
        self.canvas.yview_scroll(amount, what)

    def _wheel(self, event) -> None:
        """Scroll when the pointer is over the area."""
        try:
            widget = self.winfo_containing(event.x_root, event.y_root)
        except (KeyError, tk.TclError):  # (over a pop-up menu or another window)
            return
        while widget is not None and widget is not self:
            widget = widget.master
        if widget is None:
            return
        self.scroll(-1 if getattr(event, "num", 0) == 4 or getattr(event, "delta", 0) > 0 else 1)


class Section(ttk.Frame):
    """A part of a long panel that opens and closes (an accordion's): a heading button, ▸ when
    closed and ▾ when open, and under it BODY, shown only when open. The heading takes the
    keyboard focus like any button: Space or Enter opens or closes it. ON_TOGGLE(open) is
    called after each change (to remember it)."""

    CLOSED, OPEN = "\u25b8", "\u25be"

    def __init__(self, parent, title: str, open_: bool = False, on_toggle=None, padding=6):
        super().__init__(parent)
        self.title, self.on_toggle = title, on_toggle
        self.header = ttk.Button(self, style="Section.TButton", command=self.toggle)
        self.header.pack(fill="x")
        self.header.bind("<Return>", lambda _e: self.toggle())
        self.body = ttk.Frame(self, style="SectionBody.TFrame", padding=padding)
        self.is_open = False
        self.set_open(open_)

    def set_open(self, open_: bool) -> None:
        self.is_open = bool(open_)
        self.header.configure(text=f"{self.OPEN if self.is_open else self.CLOSED}  {self.title}")
        if self.is_open:
            self.body.pack(fill="x")
        else:
            self.body.pack_forget()

    def toggle(self) -> None:
        self.set_open(not self.is_open)
        if self.on_toggle is not None:
            self.on_toggle(self.is_open)


# Seven-column pixel capitals, shared design with the Recompiled start-up windows.
_CAPITALS = {
    "A": (28, 28, 54, 54, 54, 62, 99, 99, 119),
    "B": (126, 51, 51, 51, 62, 51, 51, 51, 126),
    "C": (31, 51, 99, 96, 96, 96, 99, 51, 30),
    "D": (124, 54, 51, 51, 51, 51, 51, 54, 124),
    "E": (127, 51, 48, 52, 60, 52, 48, 51, 127),
    "F": (127, 51, 48, 52, 60, 52, 48, 48, 120),
    "G": (31, 51, 99, 96, 111, 99, 99, 51, 31),
    "H": (119, 99, 99, 99, 127, 99, 99, 99, 119),
    "I": (62, 12, 12, 12, 12, 12, 12, 12, 62),
    "J": (31, 6, 6, 6, 6, 6, 102, 102, 60),
    "K": (119, 99, 102, 108, 120, 108, 102, 99, 119),
    "L": (120, 48, 48, 48, 48, 48, 49, 51, 127),
    "M": (99, 119, 127, 107, 107, 99, 99, 99, 119),
    "N": (119, 115, 115, 123, 107, 111, 103, 103, 115),
    "O": (62, 99, 99, 99, 99, 99, 99, 99, 62),
    "P": (126, 51, 51, 51, 62, 48, 48, 48, 120),
    "Q": (62, 99, 99, 99, 99, 107, 103, 62, 7),
    "R": (126, 51, 51, 51, 62, 54, 51, 51, 115),
    "S": (63, 99, 99, 112, 62, 7, 99, 99, 126),
    "T": (127, 107, 73, 8, 28, 28, 28, 28, 62),
    "U": (119, 99, 99, 99, 99, 99, 99, 99, 62),
    "V": (119, 99, 99, 99, 54, 54, 54, 28, 8),
    "W": (119, 99, 99, 99, 107, 107, 127, 119, 99),
    "X": (119, 99, 54, 28, 8, 28, 54, 99, 119),
    "Y": (119, 99, 99, 54, 28, 12, 12, 12, 30),
    "Z": (127, 99, 6, 12, 24, 48, 96, 99, 127),
}


def _title(parent: tk.Misc) -> tk.PhotoImage:
    image = tk.PhotoImage(master=parent, width=8 * len(NAME), height=10)
    for n, letter in enumerate(NAME.upper()):
        if letter == " ":
            continue
        for y, row in enumerate(_CAPITALS[letter]):
            for x in range(7):
                if row & (64 >> x):
                    image.put("#070511", (8*n+x+1, y+1))
                    image.put(EMBER[y], (8*n+x, y))
    return image


class Banner(tk.Canvas):
    """The Loader's own lettered lintel, independent of installed game resources."""

    def __init__(self, parent):
        super().__init__(parent, height=60, highlightthickness=0, background=LINTEL)
        self.letters = _title(self)
        try:
            self.stone = tk.PhotoImage(master=self, file=str(Path(__file__).with_name("lintel.png")))
        except tk.TclError:
            self.stone = None  # a source-only installation still has the live title
        self._scale = 0
        self.bind("<Configure>", lambda _e: self.redraw())

    def _frame(self, width: int, height: int) -> None:
        """Preserve the corners, horizon and inset when resizing the shared stone art."""
        if not self.stone or width < 160:
            return
        face = self._face = tk.PhotoImage(master=self, width=width, height=height)
        half = min(300, width // 2 - 72)
        mid = width // 2
        strips = ((0, 72, 0, 72), (72, mid-half, 168, 500),
                  (mid-half, mid+half, 800-half, 800+half),
                  (mid+half, width-72, 1100, 1432), (width-72, width, 1528, 1600))
        for x, end, a, b in strips:
            if end <= x:
                continue
            for y, bottom, top, base in ((0, 85, 0, 85), (85, height-40, 85, 146),
                                         (height-40, height, 146, 186)):
                self.tk.call(str(face), "copy", str(self.stone), "-from", a, top, b, base,
                             "-to", x, y, end, bottom)
        self.tag_lower(self.create_image(0, 0, anchor="nw", image=face))

    def redraw(self) -> None:
        width = max(1, self.winfo_width())
        zoom = max(1, min(round(3 * _scale), (width - 100) // self.letters.width()))
        if zoom != self._scale:
            self._title_image = self.letters.zoom(zoom)
            self._scale = zoom
        self.delete("all")
        middle = width // 2
        title_y = 87 if self.stone else 9
        self.create_image(middle, title_y, anchor="n", image=self._title_image)
        caption = self.create_text(middle, self._title_image.height() + title_y + 4, text=SUBTITLE,
                                   anchor="n", fill=SAND, font="LedgerSmall", justify="center",
                                   width=max(80, width - 110))
        bottom = self.bbox(caption)[3]
        height = max(186, bottom + 47) if self.stone else bottom + 9
        if int(self.cget("height")) != height:
            self.configure(height=height)
        self._frame(width, height)
