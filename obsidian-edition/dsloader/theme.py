"""The look of the Loader: widgets styled like Shattered Lands' own screens.

The trim is drawn locally. Titles use the installed bitmap font when available.

Accessibility (AODA, whose standard is WCAG 2.0 level AA): text colours meet
4.5:1 contrast (see palette.py), keyboard focus is drawn in bright yellow, and
all text can be enlarged (Ctrl + / Ctrl -).
"""

import random
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import List, Sequence, Tuple

from .palette import (LEDGER_COLOURS, AMBER, GREYED, BUTTON, BUTTON_LIT, DARK, DEEP, EDGE_LIT, FOCUS, GREEN, LOG_COLOURS,  # noqa: F401
                      MONSTER_COLOUR, NAME, PALE, PARTY_COLOURS, PANEL, PSI_BLUE, ROCK, SAND, SHADOW, STONE,
                      SLATE, SILVER_INSET, SUNLIGHT, CARD_PSI, CARD_STATUS, YELLOW, EMBER)  # (GREEN and the colours for the logs: the viewer's, from here)

# Named fonts, so Ctrl + / Ctrl - can enlarge all text at once
BASE_SIZES = {"TkDefaultFont": 10, "TkTextFont": 10, "TkFixedFont": 10, "TkHeadingFont": 10,
              "TkMenuFont": 10, "LedgerHeading": 10, "LedgerTitle": 20, "LedgerSmall": 9, "LedgerFixedBold": 10,
              "LedgerFixedSmall": 9}
_scale = 1.0


# A tab's padding (left and right, top and bottom), and what its border adds to its width: the
# Loader's window keeps its right-hand pane wide enough for all its tabs' names (viewer.tabs_width)
TAB_PADDING = (6, 3)
TAB_EDGES = 12

def _family(*preferred: str) -> str:
    available = set(tkfont.families())
    return next((f for f in preferred if f in available), preferred[-1])


def make_fonts(root: tk.Misc) -> None:
    # Named fonts belong to a Tcl interpreter. All its Toplevels share them.
    if not hasattr(root, "ledger_fonts"):
        root.ledger_fonts = {}
    serif = _family("Georgia", "Times New Roman", "DejaVu Serif", "Liberation Serif", "Times")
    for name, family, weight, slant in (("LedgerHeading", serif, "bold", "roman"),
                                        ("LedgerTitle", serif, "bold", "roman"),
                                        ("LedgerSmall", "TkDefaultFont", "normal", "italic"),
                                        ("LedgerFixedBold", "TkFixedFont", "bold", "roman"),  # the log's names
                                        ("LedgerFixedSmall", "TkFixedFont", "normal", "roman")):  # its working
        if name not in root.ledger_fonts:
            if family in ("TkDefaultFont", "TkFixedFont"):
                family = tkfont.nametofont(family, root=root).actual("family")
            root.ledger_fonts[name] = tkfont.Font(root, name=name, family=family, weight=weight, slant=slant,
                                       size=BASE_SIZES[name])
    set_scale(root, _scale)


def set_scale(root: tk.Misc, scale: float) -> float:
    """Make all text `scale` times its usual size (0.8 to 2.5)."""
    global _scale
    _scale = min(max(scale, 0.8), 2.5)
    for name, size in BASE_SIZES.items():
        try:
            tkfont.nametofont(name, root=root).configure(size=round(size * _scale))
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


# These faces stay flat under live text. Only the stone rails and metal get grain.
def _rim(root: tk.Misc, plate: bool = False, face: str = SLATE, raised: bool = False, frame: bool = False) -> tk.PhotoImage:
    """Nine-slice silver name rail or chipped blue stone, lit from the upper left."""
    size = 53 if frame else 33
    image = tk.PhotoImage(master=root, width=size, height=size)
    rng = random.Random(83 if plate else 17)
    rows = []
    for y in range(size):
        row = []
        for x in range(size):
            dx, dy = min(x, size-1-x), min(y, size-1-y)
            if frame:
                # Pale quartz seam and pitted basalt, with a reversed inner bevel.
                d = min(dx, dy, (dx + dy + 5)//2)
                bright = (13, 184, 145, 114, 90, 98, 100, 83, 48, 22)
                dim = (13, 30, 54, 71, 85, 81, 87, 102, 138, 29)
            elif plate:
                # Stepped shoulders lead into the dark recess behind the name.
                d = min(dx, dy, (dx+dy-6)//2)
                bright = (22, 153, 208, 140, 89, 32)
                dim = (14, 53, 82, 139, 181, 39)
            else:
                d = min(dx, dy)
                bright = (15, 170, 127, 112, 72)
                dim = (13, 36, 61, 82, 46)
            if d < 0:
                colour = SLATE
            elif d >= len(bright):
                colour = face
            else:
                top = min(x, y) < min(size-1-x, size-1-y)
                band = bright if top == (raised or plate) else dim
                vein = (x + 2*y) % 17
                grain = rng.randint(-13, 13) + (-26 if vein == 0 else 15 if vein == 1 else 0)
                if frame and 2 <= d <= 7:
                    grain += rng.randint(-19, 19)
                    seam = (x + 2*y + (x//4)%3) % 29
                    grain += -50 if seam == 0 else 33 if seam == 1 else 0
                v = max(8, band[d] + (grain if d else 0))
                colour = "#%02x%02x%02x" % (v, v, v + (14 if plate else 24))
            row.append(colour)
        rows.append("{" + " ".join(row) + "}")
    image.put(" ".join(rows))
    return image


def _card_styles(root: tk.Tk, style: ttk.Style) -> None:
    # The Tcl elements outlive any one card. Keep one set per interpreter.
    if "Party.stone" not in style.element_names():
        stone, silver = _rim(root, frame=True), _rim(root, True, SILVER_INSET)
        pressed = _rim(root, face=DEEP)
        raised, hover = _rim(root, False, DARK, True), _rim(root, False, PANEL, True)
        root.party_rims = (stone, silver)
        root.control_rims = (raised, hover, pressed)
        style.element_create("Party.stone", "image", stone, border=10, sticky="nsew")
        style.element_create("Party.silver", "image", silver, border=(12, 10), padding=(12, 6), sticky="nsew")
        style.element_create("Carved.button", "image", raised, ("pressed", pressed),
                             ("active", hover), border=5, sticky="nsew")
        style.element_create("Carved.tab", "image", raised, ("selected", pressed),
                             ("active", hover), border=5, sticky="nsew")
        # Retain clam's nested focus, padding and label elements for keyboard traversal.
        for widget, element in (("TButton", "Carved.button"), ("TNotebook.Tab", "Carved.tab")):
            layout = style.layout(widget)[0][1]
            # clam's border is drawn last. Paint the opaque stone before its label.
            layout.pop("border", None)
            style.layout(widget, [(element, layout)])
    style.layout("Card.TFrame", [("Party.stone", {"sticky": "nsew", "children": [
        ("Frame.padding", {"sticky": "nsew"})]})])
    style.layout("CardName.TLabel", [("Party.silver", {"sticky": "nsew", "children": [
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
    make_fonts(root._root())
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
    style.configure("StartHead.TLabel", background=DARK, foreground=AMBER, font=heading)
    style.configure("TButton", padding=(5, 2), width=-1, font="TkDefaultFont", **bevel)
    style.configure("Play.TButton", font=heading, padding=(10, 4), foreground="#FFF2CD")
    style.map("TButton", background=[("pressed", DEEP), ("active", STONE)],
              foreground=[("disabled", GREYED), ("pressed", YELLOW), ("active", YELLOW)],
              lightcolor=[("pressed", SHADOW)], darkcolor=[("pressed", EDGE_LIT)])
    for kind in ("TCheckbutton", "TRadiobutton"):
        style.configure(kind, background=DARK, foreground=PALE, indicatorbackground=DEEP,
                        indicatorforeground=YELLOW, focuscolor=FOCUS)
        style.map(kind, background=[("active", STONE)], foreground=[("disabled", GREYED), ("active", YELLOW)],
                  indicatorbackground=[("active", DARK)], indicatorforeground=[("disabled", GREYED)])
    style.configure("TEntry", fieldbackground=DEEP, foreground=YELLOW, insertcolor=PALE)
    style.configure("TCombobox", fieldbackground=DEEP, foreground=YELLOW, background=BUTTON,
                    arrowcolor=PALE)
    style.map("TCombobox", fieldbackground=[("readonly", DEEP)], foreground=[("disabled", GREYED), ("readonly", YELLOW)],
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
    style.configure("SectionBody.TFrame", background=DARK, relief="groove", borderwidth=2)
    style.configure("TNotebook", background=SHADOW, bordercolor=SHADOW, tabmargins=(2, 4, 2, 0))
    style.configure("TNotebook.Tab", padding=TAB_PADDING, font=heading, **bevel)
    # the open tab sinks into the dark panel below it, its name in the game's amber
    style.map("TNotebook.Tab", background=[("selected", DEEP), ("active", STONE)],
              foreground=[("selected", AMBER), ("active", YELLOW)],
              lightcolor=[("selected", EDGE_LIT)])
    # the character cards: the character screen's dark stats panel
    _card_styles(root._root(), style)
    style.configure("Card.TFrame", background=SLATE)
    style.configure("CardBody.TFrame", background=SLATE)
    style.configure("Card.TLabel", background=SLATE, foreground=PALE)
    style.configure("CardName.TLabel", background=SILVER_INSET, padding=(3, 1),
                    foreground=SUNLIGHT, font=heading)
    style.configure("CardStat.TLabel", font=heading, background=SLATE, foreground=SUNLIGHT)
    style.configure("CardPsp.TLabel", font=heading, background=SLATE, foreground=CARD_PSI)
    style.configure("CardStatus.TLabel", background=SLATE, foreground=CARD_STATUS)
    style.configure("Sheet.TButton", foreground=SUNLIGHT, font=heading)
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
    keyboard focus (outlined in yellow, like the other controls). A control in it reached with Tab or
    Shift+Tab is scrolled into view, and the page keys scroll from there too (#1971)."""

    def __init__(self, parent, padding=4):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, background=DARK, takefocus=1, highlightthickness=2,
                                highlightbackground=DARK, highlightcolor=FOCUS)
        self.bar = scroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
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
        # (<<TraverseIn>>: the keyboard's moves alone. On a click the area stays still under the pointer)
        self.bind_all("<<TraverseIn>>", self._reached, add="+")
        for key, amount in (("<Prior>", -1), ("<Next>", 1)):
            self.bind_all(key, lambda e, a=amount: self.scroll(a, "pages") if self._holds(e.widget) else None, add="+")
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

    def _holds(self, widget) -> bool:
        """Whether WIDGET is one of the area's controls (an open list's own window comes as a name: not one)."""
        while isinstance(widget, tk.Misc) and widget is not self.inner:
            widget = widget.master
        return widget is self.inner

    def _reached(self, event) -> None:
        if self._holds(event.widget):
            self.see(event.widget)

    def see(self, widget: tk.Misc) -> None:
        """Scroll no further than it takes to show WIDGET whole, or its top if it is taller than the view."""
        self.update_idletasks()
        margin = 4
        top = widget.winfo_rooty() - self.inner.winfo_rooty() - margin
        bottom = top + widget.winfo_height() + 2 * margin
        view, shown = self.canvas.winfo_height(), self.canvas.canvasy(0)
        if top < shown or bottom - top > view:
            wanted = top
        elif bottom > shown + view:
            wanted = bottom - view
        else:
            return
        self.canvas.yview_moveto(max(0, wanted) / max(1, self.inner.winfo_reqheight(), view))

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


class Flow(ttk.Frame):
    """A row of controls that goes on in a second line, and a third, where it is too narrow for them all, so that
    none is cut off (#1972). It asks for the width of one line. ALIGN "right": each line ends at the right edge."""

    BETWEEN = 4  # (pixels between two lines)

    def __init__(self, parent, align: str = "left"):
        super().__init__(parent)
        self.align = align
        self._items: List[Tuple[tk.Widget, int, bool, bool]] = []
        self.bind("<Configure>", lambda _e: self._lay())

    def add(self, widget: tk.Widget, gap: int = 4, right: bool = False, fill: bool = False) -> tk.Widget:
        """WIDGET, GAP pixels after the one before it. RIGHT: it and those after it go to the right edge while all fit
        in one line. FILL: it takes the room its line has left."""
        self._items.append((widget, gap, right, fill))
        widget.bind("<Configure>", lambda _e: self._lay(), add="+")  # (larger text, or another text)
        self._lay()
        return widget

    def _lines(self, width: int) -> List[List[Tuple[tk.Widget, int, bool, bool]]]:
        lines: List[List[Tuple[tk.Widget, int, bool, bool]]] = []
        used = 0
        for item in self._items:
            wide = item[0].winfo_reqwidth()
            if lines and used + item[1] + wide <= width:
                lines[-1].append(item)
                used += item[1] + wide
            else:
                lines.append([item])
                used = wide
        return lines

    @staticmethod
    def _wide(line) -> int:
        return sum(item[0].winfo_reqwidth() + (item[1] if i else 0) for i, item in enumerate(line))

    def height_for(self, width: int) -> int:
        """How tall it is at WIDTH."""
        lines = self._lines(width)
        return (sum(max(item[0].winfo_reqheight() for item in line) for line in lines)
                + self.BETWEEN * max(0, len(lines) - 1))

    def _lay(self) -> None:
        if not self._items:
            return
        natural = self._wide(self._items)
        width = self.winfo_width() if self.winfo_width() > 1 else natural  # (1: not laid out yet)
        size = (natural, self.height_for(width))
        if (self.winfo_reqwidth(), self.winfo_reqheight()) != size:
            self.configure(width=size[0], height=size[1])
        y, lines = 0, self._lines(width)
        for line in lines:
            tall, left = max(item[0].winfo_reqheight() for item in line), max(0, width - self._wide(line))
            x = left if self.align == "right" else 0
            for i, (widget, gap, right, fill) in enumerate(line):
                if right and len(lines) == 1 and not any(item[2] for item in line[:i]):
                    x += left
                wide = min(widget.winfo_reqwidth() + (left if fill else 0), width)
                x += gap if i else 0
                widget.place(x=x, y=y + (tall - widget.winfo_reqheight()) // 2, width=wide)
                x += wide
            y += tall + self.BETWEEN


class LogHead(ttk.Frame):
    """The rows of controls over a log. Where the page is too short for them and LINES lines of the log (large text
    in a low window, #1972), they fold behind one button that shows and hides them, and scroll if they need more
    than the page. The rows are made in INNER and given to add."""

    LINES = 6

    def __init__(self, page, title: str):
        super().__init__(page)
        self.page, self.title = page, title
        self.rows: List[tk.Widget] = []
        self.short = False
        self.shown: Sequence[tk.Widget] = ()  # (of the rows, while the page is short)
        self.button = ttk.Button(self, style="Section.TButton", command=self.toggle)
        self.button.bind("<Return>", lambda _e: self.toggle())
        self.area = ScrollArea(self, padding=0)
        self.area.canvas.configure(highlightthickness=0, takefocus=0, height=1)
        self.inner = self.area.inner
        self.inner.bind("<Configure>", lambda _e: self._size(), add="+")
        page.bind("<Configure>", lambda _e: self.fit(), add="+")

    def add(self, row: tk.Widget) -> tk.Widget:
        self.rows.append(row)
        self._show()
        return row

    def fit(self) -> None:
        """Folded or not, for the page's size and the text's as they are now."""
        width, height = self.page.winfo_width() - 12, self.page.winfo_height() - 12  # (the page's padding)
        if height < 50:  # (not laid out yet)
            return
        # (a row that is no Flow is the round's order: one line of it, or a longer order would fold them in a fight)
        line = tkfont.nametofont("TkDefaultFont", root=self).metrics("linespace")
        rows = sum(4 + (row.height_for(width) if isinstance(row, Flow) else line) for row in self.rows)
        log = self.LINES * tkfont.nametofont("TkFixedFont", root=self).metrics("linespace") + 22
        short = rows + log > height
        if short != self.short:
            self.short, self.shown = short, ()
            self._show()
        self._size()

    def _size(self) -> None:
        """The rows' own height; no more than the page has under the button, with a scrollbar then."""
        wanted = self.inner.winfo_reqheight()
        room = self.page.winfo_height() - 12 - self.button.winfo_reqheight() - 8
        over = self.short and wanted > room
        if over != bool(self.area.bar.winfo_manager()):
            if over:
                self.area.bar.pack(side="right", fill="y", before=self.area.canvas)
            else:
                self.area.bar.pack_forget()
        self.area.canvas.configure(height=max(1, room if over else wanted))

    def toggle(self) -> None:
        self.shown = () if self.shown else tuple(self.rows)
        self._show()

    def reveal(self, row: tk.Widget) -> None:
        """ROW on the screen, alone if they are folded: the rest of the room is the log's."""
        if self.short and row not in self.shown:
            self.shown = (row,)
            self._show()

    def _show(self) -> None:
        for widget in (self.button, self.area, *self.rows):
            widget.pack_forget()
        if self.short:
            self.button.configure(text=f"{Section.OPEN if self.shown else Section.CLOSED}  {self.title}")
            self.button.pack(fill="x")
        rows = self.shown if self.short else self.rows
        for i, row in enumerate(rows):
            row.pack(fill="x", pady=(4 if i else 0, 0))
        if rows:
            self.area.pack(fill="x", pady=(4 if self.short else 0, 0))
            self.area.canvas.yview_moveto(0)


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


class Banner(tk.Canvas):
    """A narrow stone rail. Only the local installation supplies game glyphs."""

    def __init__(self, parent):
        super().__init__(parent, height=50, highlightthickness=0, background=DARK)
        self.game_font = None
        self._title_image = None
        self.status = tk.StringVar(value="Not connected")
        self.light = ConnectionLight(self)
        self.status.trace_add("write", lambda *_: self.redraw())
        self.bind("<Configure>", lambda _e: self.redraw())

    def use_game_font(self, font) -> None:
        self.game_font = font
        self.redraw()

    def redraw(self) -> None:
        from . import art
        width = max(160, self.winfo_width())
        height = round(50 * _scale)
        self.delete("all")
        # Leave room for the connection and wrap lengthy build reports.
        limit = max(1, int(width * .66) - 46)
        title = NAME.upper()
        if self.game_font is not None:
            ink = _rgb(AMBER)
            pixels = self.game_font.render(title, ink, _rgb("#070511"))
            rows = [i for i, row in enumerate(pixels) if ink in row]
            if rows:
                for i in rows:
                    tone = _rgb(EMBER[(i-rows[0])*(len(EMBER)-1)//max(1, rows[-1]-rows[0])])
                    pixels[i] = [tone if pixel == ink else pixel for pixel in pixels[i]]
            zoom = max(1, min(round(3*_scale), limit // max(1, len(pixels[0])),
                              (height-12) // max(1, len(pixels))))
            self._title_image = art.photo(self, pixels, zoom)
            item = self.create_image(40, 0, image=self._title_image, anchor="w")
        else:
            self._title_image = None
            font = "LedgerTitle" if tkfont.nametofont("LedgerTitle", root=self).measure(title) <= limit else "LedgerHeading"
            item = self.create_text(40, 0, text=title, anchor="w", font=font, fill=AMBER, width=limit)
        box = self.bbox(item)
        report = self.create_text(width-18, 0, text=self.status.get(), anchor="e", justify="right",
                                  width=max(80, width-box[2]-64), fill=YELLOW, font="TkDefaultFont")
        bounds = self.bbox(report)
        height = max(height, box[3]-box[1]+14, bounds[3]-bounds[1]+16)
        if int(self.cget("height")) != height:
            self.configure(height=height)
        mid = height // 2
        self.move(item, 0, mid)
        self.move(report, 0, mid)
        self.create_window(bounds[0]-13, mid, window=self.light)
        for y, step in ((0, 1), (height-1, -1)):
            for i, colour in enumerate((SHADOW, EDGE_LIT, BUTTON, STONE, SHADOW)):
                self.create_line(0, y+i*step, width, y+i*step, fill=colour)
        for r, colour in ((14, SHADOW), (12, EDGE_LIT), (10, STONE), (8, "#103A52"), (6, "#22BDB3")):
            self.create_polygon(21-r, mid, 21, mid-r, 21+r, mid, 21, mid+r, fill=colour)
        self.create_rectangle(18, mid-4, 21, mid-1, fill="#C0FFFF", outline="")
