"""The Loader's window (tkinter), in the colours of the game's own screens.

Left: the Characters tab, a card for each character (partyview.py), and All fields,
every field the layout maps in a table (a developer tab). For Shattered Lands the
party is found automatically; other layouts locate a character by name (linked
records such as the character sheet are then found automatically).
Right: the Dice log (when the game was started with DSCLOG), the Journal, the
Memory tools (a developer tab: name search, the layout's buttons, and a live hex
view of a record that highlights bytes as they change; click a byte to see it
decoded as each value type) and the Options tab (named saves under its Saves).
"""

import contextlib
import os
import re
import struct
import subprocess
import sys
import time
import tkinter as tk
import webbrowser
from collections import deque
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk
from tkinter import font as tkfont
from typing import Callable, Dict, Iterator, List, Optional, Set, Tuple

from . import __version__, art, bothgames, combatlog, deathrules, dicelog, dosboxx, earlystart, enemyspells, folderlock, following, gamereports, journal, ledger, freeze, game, gff, kits, launch, manual, midiout, namedsaves, newrelease, oldrecompiled, ownsaves, partyview, proficiencies, quests, rings, speakers, speciesenemy, startpanel, theme, values
from .dicelog import DiceLog
from .guestmem import GuestMemory, GuestMemoryError, text_bytes
from .layout import Layout
from .process import ProcessError

REFRESH_MS = 500
DICE_MS = 50
RETRY_SECONDS = 2.0
MAX_LOG_LINES = 3000


def _rows(text: "tk.Text") -> int:
    """TEXT's written lines: every one ends with a newline, so the empty row after the last isn't one
    (counting it trimmed the log one line before Save's deque did, #818)."""
    last = int(text.index("end-1c").split(".")[0])
    return last - 1 if text.get("end-2c") == "\n" else last


# (the Music device's hint: the device is for Shattered Lands; launch.write_conf_wotr leaves the sequel's music, its
# CD's audio tracks, as it is)
# the Options tab's Engine choice for Dark Sun Recompiled: never in settings.json, where it is no engine chosen
RECOMPILED_ENGINE = "recompiled"
# the Options tab's engine, in a window Dark Sun Recompiled's picker opened (launch.RECOMPILED_NOW)
RECOMPILED_ENGINE_NOTE = ("You opened this window from Dark Sun Recompiled, so both Shattered Lands and Wake of "
                          "the Ravager start on Dark Sun Recompiled here. To play in DOSBox-X or GOG's DOSBox, "
                          "start the Loader by itself.")
RAVAGER_MUSIC = " This is for Shattered Lands only. Wake of the Ravager plays its music from the CD."
# settings.json's key for the Options tab's developer switch (All fields and Memory tools shown)
DEVELOPER_TABS = "developer_tabs"
# the Options tab's sections merged into another (2026-12-19): {old key: the key of the one it went into}
MERGED_SECTIONS = {"speed": "engine", "picture": "engine", "custom": "rules"}
AOO_COUNT = launch.AOO_COUNT  # (the attacks of opportunity a walk draws, a box of its own since 2026-12-19)
# the Journal tab with the journal switched off: this session's talk only
JOURNAL_NOT_KEPT = ("Keep a journal, above, is off, so you see only what was said since the Loader started.")
# the Journal tab's Show box: its choices and the kinds of entry each shows (None: all)
JOURNAL_SHOWS = (("Everything", None), ("Talk", (journal.TALK,)),
                 ("Rewards", (journal.REWARD,)), ("Rewards and messages", (journal.REWARD, journal.MESSAGE)))
JOURNAL_QUESTS = "Quests"  # the Show box's last choice: the game's quests in place of the entries (quests.py)
QUESTS_KEPT_EVERY = 5.0  # seconds between writings of the quests' last reading (quests.save_snapshot)
QUESTS_AS_READ = "The Loader can't read the game just now. These are the quests as it last read them."
QUESTS_AS_READ_OLD = (QUESTS_AS_READ + " An older Loader saved them without noting which game they are from. They "
                                       "are shown with the quests of the game the Loader is set up for now. If "
                                       "they look wrong, start that game from the Loader once, and it saves them "
                                       "correctly.")
QUESTS_UNREAD = ("The Loader hasn't read this game's quests for this journal yet. You see only the quests whose "
                 "rewards are in the journal.")
PREPARING = ("Getting the game's files ready. The first start, and the first one after an update or a changed option, "
             "can take up to a minute.")
STARTING = "The game is starting."
MAYBE_BUILD = " If a box asks to build it, press Build it."
STARTING_SECONDS = 60  # (DOSBox is up long before; Dark Sun Recompiled may wait for the player's answer)
CLOSED = "Disconnected: the game has closed. Press its Play button to start it again."
HIGHLIGHT_SECONDS = 3.0
HEX_PREFIX = 17  # width of "+0040  0012a3f0  "
MAX_HITS = 500
# what Help opens: the manual's start page, manual/index.html beside the Loader (dsloader.manual)
HELP_PAGE = manual.START
# when an option counts, before its text on the Options tab (LOADER.md's "Takes effect")
NOW, NEXT_START = "Now", "Next start"


def marked(when: str, text: str) -> str:
    return f"[{when}] {text}"
# Dark Sun Recompiled's section of the Options tab: the lists' lines and the settings' values
# (launch.ZOOM_SETTING, launch.RIM_SETTING; "": nothing passed, the program's own choice)
ZOOM_CHOICES = {"The last one used (the default)": "", "2x": "2", "3x": "3", "4x": "4", "5x": "5"}
RIM_CHOICES = {"Every frame (the default)": "", "20 times a second": "20", "15 times a second": "15"}


def _printable(data: bytes) -> str:
    return "".join(chr(b) if 32 <= b < 127 else "." for b in data)


def _query_bytes(text: str) -> bytes:
    """Search text as bytes: plain text, or "hex:" followed by hex byte values."""
    if text.lower().startswith("hex:"):
        try:
            data = bytes.fromhex(text[4:])
        except ValueError:
            raise ValueError("After hex: give byte values like 14 16 12") from None
        if not data:  # (no bytes: no search, or every address would match, #765)
            raise ValueError("After hex: give byte values like 14 16 12")
        return data
    return text_bytes(text)  # (a letter the game lacks: no search, not one for "?", #771)


# the game window's sizes (DOSBox scales the game's 320x200, with the aspect corrected)
WINDOW_CHOICES = {"Single (320x240)": 1, "Double (640x480)": 2, "Triple (960x720)": 3, "Quadruple (1280x960)": 4, "Full screen": None}
_NO_SUCH = object()  # (a Game window line in neither list, #805)


def tabs_width(tabs: "ttk.Notebook") -> int:
    """The width TABS needs to show every tab's name whole, in the tabs' own font: each name with
    its padding and border (theme.TAB_PADDING, TAB_EDGES), and the row's margins."""
    style = ttk.Style(tabs)
    font = tkfont.Font(root=tabs, font=style.lookup("TNotebook.Tab", "font") or "TkDefaultFont")
    each = 2 * theme.TAB_PADDING[0] + theme.TAB_EDGES
    return sum(font.measure(tabs.tab(tab, "text")) + each for tab in tabs.tabs()) + 24


SCREEN_EDGES = 88  # (the desktop's taskbar and the window's own title bar)


def first_size(across: int, down: int) -> str:
    """The window's geometry as it opens on a screen ACROSS by DOWN: 1320x780, placed by the desktop, where that
    fits; else as much as there is room for, in the corner. A 7-inch handheld's 1920x1080 at Windows' 150% is
    1280x720 to the Loader, whose lower and right-hand edges were then off the screen."""
    room = down - SCREEN_EDGES
    if across >= 1320 + 16 and room >= 780:
        return "1320x780"
    return f"{min(1320, across)}x{min(780, room)}+0+0"


class Viewer:
    def __init__(self, root: tk.Tk, layout: Layout, connect: Callable[[], GuestMemory],
                 connect_pid: Optional[Callable[[int], GuestMemory]] = None, dosbox=None, opening: bool = False):
        self.root = root
        self.layout = layout
        self.connect = connect
        # (the DOSBox this window, or the launch before it, started: found by its pid, so that another
        # DOSBox running beside it doesn't stop the attach)
        self.connect_pid = connect_pid
        self.guest: Optional[GuestMemory] = None
        self._opening = opening  # (a game is to be started as the window opens, _start_first: until then none is
        self.hits: List[int] = []  #  looked for, or another DOSBox running beside it would be followed)
        self.hex_start = 0  # guest address of the first byte in the hex view
        self.hex_data = b""
        self.hex_shown_base: Optional[int] = None  # the record base hex_data was read for (#825)
        self.hex_picked: Optional[int] = None  # index in hex_data of the byte clicked, decoded below
        self.prev_hex: Dict[int, int] = {}  # guest address -> last byte value
        self.changed_at: Dict[int, float] = {}  # guest address -> time it last changed
        self.ds: Optional[int] = None  # the game's data segment, once found
        self.dice: Optional[DiceLog] = None
        self.next_try = 0.0  # when to retry connecting / attaching
        self.dosbox = dosbox  # the game, when started from here (Play Shattered Lands, or `launch`)
        self._game_dir, self._started, self._refused = None, 0.0, []  # (for a crash report)
        self._building_other = False  # (a Build both's second build runs: build_other)
        self._freeze_watch = freeze.Watch()  # (Dark Sun Recompiled stopping: a freeze report by itself)
        self._named_saves = following.NamedSaves()
        self._learned_unsaved = False  # (names or pockets the settings file refused, last pass)
        # the game's portraits and font, from the player's own install (if it can be found)
        self.art = art.GameArt.of(launch.find_game_dir())
        # (Tk shows an image only while it's referenced: one for each portrait at each size, shared
        # by every line it is shown on)
        self._images: Dict[Tuple[int, int], tk.PhotoImage] = {}
        self._widest: Tuple[str, str] = ("", "")  # the All fields table's longest label and value

        self._name_game()
        # (smaller than 1080x640, the right-hand tabs and rows of buttons lose their ends)
        root.geometry(first_size(root.winfo_screenwidth(), root.winfo_screenheight()))
        root.minsize(min(1080, root.winfo_screenwidth()), min(640, root.winfo_screenheight() - SCREEN_EDGES))
        self._told_faults: set = set()  # (_failed: where from)
        root.report_callback_exception = self._failed
        theme.apply(root)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self._build()
        self._start_here()
        self.reconnect()
        if self._options_unread:
            self.status.set(f"The Options tab shows the defaults, because {self._options_unread}. If you change a "
                            "switch, only that one is saved, and the rest of your settings stay as they are. Open "
                            "the Loader again to see them.")
        self._tick()
        self._dice_tick()

    def _failed(self, kind, error, trace) -> None:
        """A button's or a menu's fault the Loader didn't foresee: said in a box, with where it came from for a
        report, once for each place (a fault as the window is resized comes again and again). Tk only prints it,
        behind the window or nowhere, and the button seems to do nothing. With the window closed, under a box or a
        wait of the call's own, there is no fault to tell: the call only found its window gone."""
        gone = not self._window_up()
        if gone and issubclass(kind, tk.TclError):
            return
        import traceback
        traceback.print_exception(kind, error, trace)
        at = traceback.extract_tb(trace)[-1]
        if gone or (at.filename, at.lineno) in self._told_faults:
            return
        self._told_faults.add((at.filename, at.lineno))
        try:
            messagebox.showerror("The Loader", f"That didn't work ({kind.__name__}: {error}; "
                                 f"{os.path.basename(at.filename)}:{at.lineno}). Please send this message with a "
                                 "description of what you did.", parent=self.root)
        except tk.TclError:  # (the window closed under this very box)
            if self._window_up():
                raise

    def _window_up(self) -> bool:
        try:
            return bool(self.root.winfo_exists())
        except tk.TclError:
            return False

    def _still_open(self) -> bool:
        """What was pressed meanwhile seen to, the window's close button among it, and whether the window is still up."""
        try:
            self.root.update()
        except tk.TclError:
            return False
        return self._window_up()

    def _going(self) -> bool:
        """_still_open for a start: asked over and over while Dark Sun Recompiled's build question is up. Nothing here but the
        close button takes a click then, as while the files were made."""
        if earlystart.asking and self.banner.grab_current() is None:
            self.status.set(STARTING + MAYBE_BUILD)
            self.root.focus_set()
            self.banner.grab_set()
        return self._still_open()

    # ---- layout of the window -------------------------------------------------

    def _build(self) -> None:
        self.banner = theme.Banner(self.root)
        self.banner.pack(fill="x")
        row = ttk.Frame(self.root, padding=(6, 6, 6, 0))
        row.pack(fill="x")
        # the start buttons on the left, the rest on the right; in a window too narrow for both, the
        # right-hand group goes on a line of its own under them (_wrap_top), so nothing is cut off
        starts = ttk.Frame(row)
        top = theme.Flow(row, align="right")
        row.columnconfigure(1, weight=1)
        starts.grid(row=0, column=0, sticky="w")
        top.grid(row=0, column=1, sticky="e")
        self.top_row = (row, starts, top)
        self.new_release = newrelease.Notice(row, self._stop_new_release, lambda text: self.status.set(text))
        row.bind("<Configure>", lambda _e: self._wrap_top(), add="+")
        self.status = self.banner.status
        self.connection_light = self.banner.light
        self.banner.use_game_font(dicelog._game_font(None))
        # for when the Loader was opened on its own: start the game (with the dice log) from here
        self.start_button = ttk.Button(starts, style="Play.TButton", text="Play Shattered Lands", command=self.start_game)
        self.start_button.pack(side="left")
        # the sequel, from its folder (found, or chosen on Options' Wake of the Ravager section)
        self.ravager_button = ttk.Button(starts, style="Play.TButton", text="Play Wake of the Ravager", command=self.start_ravager)
        self.ravager_button.pack(side="left", padx=(4, 0))
        # the size of DOSBox's window, for the next time the game is started from here
        # (with Dark Sun Recompiled as the engine, its wide view's 16:9 sizes: _window_choices, made
        #  again each time the list opens, as the engine may have changed)
        self.window_choice = tk.StringVar(value=self._window_label(launch.load_settings()))
        sizes = top.add(ttk.Frame(top))  # (a name and its control in one frame: a new line never parts them)
        ttk.Label(sizes, text="Game window").pack(side="left", padx=4)
        self.window_box = box = ttk.Combobox(sizes, textvariable=self.window_choice,
                                             values=list(self._window_choices()), state="readonly", width=24,
                                             postcommand=self._refresh_window_choices)
        box.pack(side="left", padx=4)
        box.bind("<<ComboboxSelected>>", self._window_chosen)
        # text size, also Ctrl + / Ctrl - / Ctrl 0
        size = top.add(ttk.Frame(top), 12)
        ttk.Label(size, text="Text size").pack(side="left", padx=4)
        ttk.Button(size, text="A-", width=3, command=lambda: self.zoom(1 / 1.15)).pack(side="left")
        ttk.Button(size, text="A+", width=3, command=lambda: self.zoom(1.15)).pack(side="left", padx=(4, 0))
        # the game stopped but DOSBox runs on: where it was, its memory and the logs, in a zip
        top.add(ttk.Button(top, text="Freeze report", command=self.freeze_report), 12)
        top.add(ttk.Button(top, text="Reconnect", command=self.reconnect))
        # the manual (manual/index.html, beside the Loader) in the browser
        top.add(ttk.Button(top, text="Help", command=self.open_guide))
        for key, factor in (("<Control-plus>", 1.15), ("<Control-equal>", 1.15), ("<Control-KP_Add>", 1.15),
                            ("<Control-minus>", 1 / 1.15), ("<Control-KP_Subtract>", 1 / 1.15),
                            ("<Control-0>", None)):
            self.root.bind_all(key, lambda _e, f=factor: self.zoom(f))

        self.panes = panes = ttk.PanedWindow(self.root, orient="horizontal")
        panes.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        # room for all four characters' columns before the logs take the rest
        self.root.after(200, self._fit_party)
        # Tk redistributes pane widths on resize. Recheck the tool minimum once
        # that layout has settled, without resetting a wider user-set divider.
        panes.bind("<Configure>", lambda _: panes.after_idle(self._keep_tools_visible))

        self.party_tabs = party_tabs = ttk.Notebook(panes)
        party_tabs.enable_traversal()
        panes.add(party_tabs, weight=1)
        # the party as the game's View Character screen shows it
        self.cards = partyview.PartyCards(party_tabs, self.layout.count)
        party_tabs.add(self.cards, text="Characters", underline=0)
        # (what to do first, over the empty cards until a game runs: _start_here)
        self.start_panel = startpanel.StartPanel(self.cards)
        self._party_seen = False
        # every field the layout maps, in a table (for mapping the game's memory: shown with the Options
        # tab's developer switch, _show_developer_tabs)
        self.fields_tab = party = ttk.Frame(party_tabs)
        party_tabs.add(party, text="All fields", underline=0)
        self.table = ttk.Treeview(party, show="headings")
        across = ttk.Scrollbar(party, orient="horizontal", command=self.table.xview)
        self.table.configure(xscrollcommand=across.set)
        across.pack(side="bottom", fill="x")
        self.table.pack(fill="both", expand=True)

        self.tabs = tabs = ttk.Notebook(panes)
        panes.add(tabs, weight=1)
        tabs.enable_traversal()  # Ctrl+Tab between tabs, Alt + the underlined letter

        dice = ttk.Frame(tabs, padding=6)
        tabs.add(dice, text="Dice log", underline=5)
        self.dice_head = head = theme.LogHead(dice, "Find, filters and the round's order")
        head.pack(fill="x")
        row = head.add(theme.Flow(head.inner))
        self.dice_status = tk.StringVar(value="Waiting for the game...")
        row.add(ttk.Label(row, textvariable=self.dice_status))
        row.add(ttk.Button(row, text="Save...", command=self.save_dice), right=True)
        row.add(ttk.Button(row, text="Clear", command=self.clear_dice))
        dice_find = head.add(theme.Flow(head.inner))
        # what the log shows (the game's switches are on the Options tab)
        row = head.add(theme.Flow(head.inner))
        # the indented lines under a roll (what a THAC0 or save was made of); hiding them leaves
        # the rolls, results, turns and HP
        self.show_details = tk.BooleanVar(value=True)
        row.add(ttk.Checkbutton(row, text="Show details (the sums behind each roll)", variable=self.show_details,
                                command=lambda: self.dice_text.tag_configure("detail", elide=not self.show_details.get())))
        self.show_all = tk.BooleanVar(value=False)
        row.add(ttk.Checkbutton(row, text="Show unlabeled rolls", variable=self.show_all), 12)
        # the readable layout (ledger.py): the outcome first, the roll and HP in columns, the working
        # under it; off, the log's own lines as they are written
        self.readable = tk.BooleanVar(value=launch.load_settings().get("dice_layout", "readable") == "readable")
        row.add(ttk.Checkbutton(row, text="Readable layout", variable=self.readable, command=self._layout_changed), 12)
        self.dice_boxes = row  # (kept in one line by the divider where there is room: _fit_party)
        # the round's order stays here while the log scrolls on: who acts now, who is still to come
        self.round_line = tk.StringVar(value="")
        self.round_label = head.add(ttk.Label(head.inner, textvariable=self.round_line, style="Status.TLabel", wraplength=900,
                                              justify="left"))
        self.round_label.bind("<Configure>", lambda e: self.round_label.configure(wraplength=max(200, e.width - 8)))
        box = ttk.Frame(dice)
        box.pack(fill="both", expand=True, pady=(6, 0))
        self.dice_text = tk.Text(box, font="TkFixedFont", wrap="word", height=20)
        theme.style_text(self.dice_text)
        scroll = ttk.Scrollbar(box, command=self.dice_text.yview)
        self.dice_text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.dice_text.pack(side="left", fill="both", expand=True)
        self._following: Dict[tk.Text, bool] = {}
        self._follow_end(self.dice_text, scroll)
        for tag, colour in theme.LOG_COLOURS.items():
            self.dice_text.tag_configure(tag, foreground=colour)
        self.dice_text.tag_configure("round", underline=True, spacing1=8)  # a gap before each round
        # names: each party member's in a colour of their own, monsters' in one (configured last,
        # so they show over the line's own colour)
        for n, colour in enumerate(theme.PARTY_COLOURS):
            self.dice_text.tag_configure(f"member{n}", foreground=colour, font="LedgerFixedBold")
        # the readable layout's: its roles' colours, the working smaller, the turn's marker, the
        # event rows' columns (tabs set to the widget's width: _set_columns)
        for role, colour in theme.LEDGER_COLOURS.items():
            self.dice_text.tag_configure(f"lg_{role}", foreground=colour)
        self.dice_text.tag_configure("lg_detail", font="LedgerFixedSmall", lmargin1=0, lmargin2=0)
        self.dice_text.tag_configure("lg_turn", font="LedgerFixedSmall", spacing1=4)
        self.dice_text.tag_configure("lg_round", spacing1=8, spacing3=2)
        self.dice_text.tag_configure("lg_event", spacing1=2)
        self.dice_text.tag_configure("lg_summary", spacing1=2, spacing3=6)
        self.dice_text.bind("<Configure>", lambda e: self._set_columns(e.width), add="+")
        self.dice_text.tag_configure("monster", foreground=theme.MONSTER_COLOUR, font="LedgerFixedBold")
        self._raw_dice: "deque[str]" = deque(maxlen=MAX_LOG_LINES)  # (the log's own lines, as written)
        self._ledger = ledger.Ledger(lambda name: False)
        self._slots: Set[str] = set()  # (the readable layout's slots waiting for their fills)
        self._monster_names: Set[str] = set()  # every monster seen in a fight this session
        self._finds: Dict[ttk.Frame, ttk.Entry] = {}  # each tab's find box, for Ctrl+F
        self._find_bar(dice_find, self.dice_text, dice)

        # what was said since the Loader started (DialogueEntry, as journal.Entry), for the freeze and crash
        # reports and for the Journal tab while the journal isn't kept
        self._session_talk: "deque[journal.Entry]" = deque(maxlen=MAX_LOG_LINES)
        self._session_said = 0  # (entries ever added to it: the deque's length stops growing at its end)
        self._last_portrait: Optional[int] = None
        self._build_journal(tabs, launch.load_settings())
        # Ctrl+F: the find box of the log tab shown
        self.root.bind_all("<Control-f>", lambda _e: self._focus_find(tabs))
        self.root.bind_all("<Control-F>", lambda _e: self._focus_find(tabs))

        # (for mapping the game's memory: shown with the Options tab's developer switch, _show_developer_tabs)
        self.tools_tab = tools = ttk.Frame(tabs, padding=6)
        tabs.add(tools, text="Memory tools", underline=0)

        locate = ttk.LabelFrame(tools, text="Locate by name (or hex:14 16 12 for bytes)", padding=6)
        locate.pack(fill="x")
        row = ttk.Frame(locate)
        row.pack(fill="x")
        self.search_text = tk.StringVar()
        entry = ttk.Entry(row, textvariable=self.search_text, width=24)
        entry.pack(side="left")
        entry.bind("<Return>", lambda _e: self.search_name())
        ttk.Button(row, text="Search", command=self.search_name).pack(side="left", padx=4)
        # the field addresses found (layouts/), for mapping fields or other layouts
        ttk.Button(row, text="Save layout", command=self.save_layout).pack(side="right")
        ttk.Button(row, text="Reload layout", command=self.reload_layout).pack(side="right", padx=4)
        row = ttk.Frame(locate)
        row.pack(fill="x", pady=(6, 0))
        ttk.Label(row, text="Assign selected name hit to slot").pack(side="left", padx=(0, 2))
        self.assign_slot = self._slot_box(row)
        ttk.Button(row, text="Assign", command=self.assign_hit).pack(side="left", padx=4)
        ttk.Label(row, text="Stride").pack(side="left", padx=(12, 2))
        self.stride_text = tk.StringVar()
        ttk.Entry(row, textvariable=self.stride_text, width=8).pack(side="left")
        ttk.Button(row, text="Apply", command=self.apply_stride).pack(side="left", padx=4)
        self.hit_list = tk.Listbox(locate, height=6, font="TkFixedFont", foreground=theme.YELLOW)
        theme.style_text(self.hit_list)
        self.hit_list.configure(foreground=theme.YELLOW)
        self.hit_list.pack(fill="x", pady=(6, 0))

        hexframe = ttk.LabelFrame(tools, text="Record bytes (changed bytes light up)", padding=6)
        hexframe.pack(fill="both", expand=True, pady=(6, 0))
        row = ttk.Frame(hexframe)
        row.pack(fill="x")
        self.hex_record = ttk.Combobox(row, width=10, state="readonly")
        self.hex_record.pack(side="left")
        ttk.Label(row, text="slot").pack(side="left", padx=(6, 2))
        self.hex_slot = self._slot_box(row)
        self.show_addresses = tk.BooleanVar(value=False)
        ttk.Checkbutton(row, text="Record addresses in the party table",
                        variable=self.show_addresses).pack(side="right")
        # (a line of its own: the decoded values are long)
        self.inspect = tk.StringVar(value="Click a byte to decode it.")
        ttk.Label(hexframe, textvariable=self.inspect, font="TkFixedFont").pack(anchor="w", pady=(4, 0))
        self.hex = tk.Text(hexframe, font="TkFixedFont", height=20, width=60, wrap="none")
        theme.style_text(self.hex)
        # (a line is 76 characters: in a narrow pane it scrolls sideways rather than losing its end; its
        # width asked for is less, so the divider is placed by the rows of buttons above)
        across = ttk.Scrollbar(hexframe, orient="horizontal", command=self.hex.xview)
        self.hex.configure(xscrollcommand=across.set)
        across.pack(side="bottom", fill="x")
        self.hex.pack(fill="both", expand=True, pady=(6, 0))
        # underlined as well as coloured, so a change doesn't depend on seeing the colour
        self.hex.tag_configure("changed", background=theme.AMBER, foreground=theme.SHADOW, underline=True)
        self.hex.tag_configure("selected", background=theme.PSI_BLUE, foreground=theme.SHADOW)
        self.hex.bind("<Button-1>", self.on_hex_click)

        self._build_options(tabs)
        self._show_developer_tabs(self.developer_tabs.get())
        self._apply_layout()

    def _build_options(self, tabs: ttk.Notebook) -> None:
        """The Options tab: what the Loader shows, changes and adds in the game."""
        # it scrolls, for a window too small (or text too large) to show it all, and its rows of buttons are
        # theme.Flow's, which go on in another line
        area = theme.ScrollArea(tabs, padding=6)
        tabs.add(area, text="Options", underline=0)
        options = area.inner
        # the player's settings, read strictly: one held a moment by an antivirus or a backup is tried
        # again for a second, and if it still can't be read the tab shows the defaults and says so
        # (_options_unread); only a switch then changed is saved, never the defaults over the file
        try:
            settings = launch.load_settings(strict=True, tries=20)
            self._options_unread: Optional[str] = None
        except launch.SettingsUnreadable as e:
            settings, self._options_unread = {}, e.strerror
        self.sections: Dict[str, theme.Section] = {}
        self.options_area, self._last_section = area, ""  # (_where: the section opened last)
        opened = settings.get("options_open", [])
        opened = opened if isinstance(opened, list) else []
        # (sections merged 2026-12-19: one remembered open opens the one it went into)
        opened = [MERGED_SECTIONS.get(key, key) if isinstance(key, str) else key for key in opened]

        def section(key: str, title: str) -> ttk.Frame:
            """A section that opens and closes (closed until opened; remembered)."""
            part = theme.Section(options, title, open_=key in opened,
                                 on_toggle=lambda is_open: self._section_toggled(key, is_open))
            part.pack(fill="x", pady=(8 if self.sections else 0, 0))
            self.sections[key] = part
            return part.body

        note = ttk.Label(options, text="Everything here applies in games started from the Loader or its .bat files. An option marked "
                         "[Now] changes the game you are playing. One marked [Next start] waits until you start the "
                         "game again.", wraplength=460)
        note.pack(anchor="w", pady=(0, 8))
        options.bind("<Configure>", lambda e: note.configure(wraplength=max(200, e.width - 60)), add="+")
        # what the next start runs on, first: the one choice here that everything else waits for (its
        # place under DOSBox hid it from a player of Dark Sun Recompiled)
        motor = section("runs", "What runs the game")
        in_game = section("in_game", "In fights")
        # long lines wrap to the window (as with larger text) instead of running out of it
        # (only once the tab is on the screen: before that its width is what the wrapped lines ask for, and each
        # wrapping would make the next one narrower, for the dice log's boxes too, which have the same style)
        options.bind("<Configure>", lambda e: [ttk.Style().configure(
            kind, wraplength=max(200, e.width - room)) for kind, room in (
                ("TCheckbutton", 60), ("TRadiobutton", 84), ("Section.TButton", 60))]  # (some choices stand 20 further in)
            if area.canvas.winfo_width() > 1 else None, add="+")
        # the combat log's panel over the map, shown and hidden with L (combatlog.py), at a level of its own
        # (always there: its switch gone, game.ALWAYS_ON)
        about_log = ttk.Label(in_game, text=marked(NOW, "The combat log in the game (L on the map shows and hides it):"), justify="left")
        about_log.pack(anchor="w")
        in_game.bind("<Configure>", lambda e: about_log.configure(wraplength=max(200, e.width - 20)), add="+")
        self.combat_log_level = tk.StringVar(value=dicelog.combat_log_level(settings))
        for value, text in ((combatlog.MINIMAL, "... results only: what came of each attack and spell"),
                            (combatlog.SHORT, "... in short: each roll, what it needed and the damage"),
                            (combatlog.DETAIL, "... in detail, as in the dice log")):
            ttk.Radiobutton(in_game, text=text, value=value, variable=self.combat_log_level,
                            command=self._options_changed).pack(anchor="w", padx=(20, 0))
        # the game's Look box, on a monster in a fight: what hurts it, then all of it in a window
        self.monster_info = tk.BooleanVar(value=bool(settings.get("monster_info", True)))
        ttk.Checkbutton(in_game, text="What hurts a monster (the Look box): in a fight, Look at a monster to see "
                                      "its hit points, AC, THAC0 and defenses. Close the box, and a window shows "
                                      "the rest.",
                        variable=self.monster_info, command=self._options_changed).pack(anchor="w", pady=(4, 0))
        # names floating over figures on the map for a moment (labels.py)
        ttk.Label(in_game, text=marked(NOW, "Names and numbers over figures:")).pack(anchor="w", pady=(4, 0))
        self.floating_text = tk.StringVar(value=dicelog.floating_text(settings))
        for value, text in ((dicelog.FLOATING_OFF, "... none"),
                            (dicelog.FLOATING_SHORT, "... in short: a spell's name, \"Miss\", and the charges and arrows left. On Dark Sun "
                                                     "Recompiled, damage too"),
                            (dicelog.FLOATING_ALL, "... all: also saving throws (\"Slow: saved\"), magic resistance, healing, and effects such as "
                                                   "\"Paralyzed\"")):
            ttk.Radiobutton(in_game, text=text, value=value, variable=self.floating_text,
                            command=self._options_changed).pack(anchor="w", padx=(20, 0))
        # the red ring under the enemy chosen with Tab (rings.py; choosing one is always on: targeting.py)
        self.ring_mode = tk.StringVar(value=rings.mode(settings))
        # (one box: its "every enemy" choice is gone, rings.mode)
        ttk.Checkbutton(in_game, text="A red ring on the ground under the enemy chosen with Tab",
                        variable=self.ring_mode, onvalue=rings.ONLY_CHOSEN, offvalue=rings.OFF,
                        command=self._options_changed).pack(anchor="w", pady=(4, 0))
        # what the d20 must show to hit the chosen enemy (hitchance.py)
        self.hit_chance = tk.BooleanVar(value=settings.get("hit_chance", True) is not False)
        ttk.Checkbutton(in_game, text="The chance to hit: choose an enemy with Tab, and you see what the d20 must "
                                      "show to hit it and your chance. It is in the dice log and at the top of the "
                                      "combat log.",
                        variable=self.hit_chance, command=self._options_changed).pack(anchor="w", pady=(4, 0))
        # ... and over the enemy the game's pointer is on (hover.py)
        self.hit_hover = tk.BooleanVar(value=settings.get("hit_hover", True) is not False)
        ttk.Checkbutton(in_game, text="The chance to hit under the pointer: in a fight, point at an enemy, and "
                                      "what the d20 must show and your chance to hit float over it.",
                        variable=self.hit_hover, command=self._options_changed).pack(anchor="w", pady=(4, 0))
        # ... and the attacks of opportunity a walk draws, over the walker (aoo.Count)
        self.aoo_count = tk.BooleanVar(value=settings.get(AOO_COUNT, True) is not False)
        ttk.Checkbutton(in_game, text="Attacks of opportunity before a walk: in a fight, point the walk arrow at a "
                                      "square to see how many attacks of opportunity you would face if you walked "
                                      "there. "
                                      "The number floats over the party member whose turn it is.",
                        variable=self.aoo_count, command=self._options_changed).pack(anchor="w", pady=(4, 0))
        # F10 after the last step: the move taken back can be walked again (moveback.py)
        self.move_back = tk.BooleanVar(value=settings.get("move_back", True) is not False)
        ttk.Checkbutton(in_game, text="F10 takes a whole move back: the party member can walk again, even after "
                                      "the last step. In the original game, F10 then puts them back but they can't "
                                      "walk any more.",
                        variable=self.move_back, command=self._options_changed).pack(anchor="w", pady=(4, 0))
        # (the squares in reach and Alt's marks of what can be used have no box: each waits on its own
        # key, R or Alt, so they are always on: game.ALWAYS_ON)
        # the map itself: its colours by the hour, and its pace (from the next start: launch.CONTENT)
        on_map = section("map", "On the map")
        # the map's colours following the hour under the open sky (nighttint.py)
        self.night_tint = tk.BooleanVar(value=settings.get("night_tint", True) is not False)
        ttk.Checkbutton(on_map, text="Day and night: outdoor colors follow the clock, rooms dim at night, "
                        "and carried lights and fires light the map",
                        variable=self.night_tint, command=self._options_changed).pack(anchor="w")
        self.steady_pace = tk.BooleanVar(value=settings.get("steady_pace", True) is not False)
        ttk.Checkbutton(on_map, text="Steady pace: the party walks at full speed on a busy map, because the game "
                                     "leaves out some pictures instead of slowing down", variable=self.steady_pace,
                        command=self._options_changed).pack(anchor="w", pady=(4, 0))
        # the rule changes that keep a switch (game.RULE_SETTINGS; the rest are always on: game.ALWAYS_ON),
        # with the character creation's kits and starting gear
        rules = section("rules", "Rules and characters")
        # the Loader's own content: people, a quest and items in the game, and the new spells. Some
        # are written into the game's files when it is started; what a save already has stays
        new = section("new_content", "New content")
        # (the sequel's new spells are in its copies, made at its start: ravager.skipped, ravspells.SKIP
        # and SWITCHED_PATCHES. DSCLOG2's rule follows the box at once only over a copy that has them: ticked
        # in a game started without them it waits for the next start, ravlog.rules_over_copy, or the USE
        # screen lists slots the game has no record, icon or name for; unticked, it is off at once)
        ttk.Label(new, text="The new people, quest, arena bout and items come from the next start, in places your "
                            "party hasn't visited yet. A saved game keeps the people you have met and the items "
                            "you were given. The new spells and defilers' scrolls change at once, with one "
                            "exception: if Wake of the Ravager was started with the new spells off, they come "
                            "with its next start.",
                  wraplength=460).pack(anchor="w")
        options.bind("<Configure>", lambda e, label=new.winfo_children()[-1]: label.configure(
            wraplength=max(200, e.width - 60)), add="+")
        where = {"new_spells": new}
        # one switch for each of game.RULE_SETTINGS
        self.rule_vars: Dict[str, tk.BooleanVar] = {}
        # (in the order FEATURES.md has them, each opening with its name there; "New spells" stands for
        # two headings, New wizard spells and 6th-level priest spells)
        for key, text in (
                ("best_hit_die", "Hit dice: the better of two. Every character rolls each hit die twice and keeps "
                                 "the better one, at creation and at every level that brings one."),
                ("half_giant_hands", "Half-giants' two-handed weapons: a half-giant can hold one in one hand, and "
                                     "a shield or a light weapon in the other. Cahulaks still take both hands."),
                ("helm_ac", "Helms make AC 1 better (in the original game they do nothing)"),
                ("kits", "Kits: each class has three, and some multiclass characters have kits too. A character "
                         "can have one. Each kit gives something and costs something. Choose it on the KIT page "
                         "when you create a character. A human without a kit can choose one after DUAL."),
                ("travel_time", "Travel time: going from one region to another takes hours of the game's day. It "
                                "is two to six hours across the desert, and ten days with the caravan to the Jann."),
                ("new_spells", "New spells: six for wizards (Cat's Grace, Erdlu Claw, Fogbolt, Reflected Image, "
                               "Spook and Friends) and ten 6th-level priest spells (Heal, Harm, Blade Barrier...). "
                               "Wake of the Ravager also gets Mislead (6th level), nine wizard spells of 8th and 9th level, and four "
                               "cleric spells of 9th and 10th level.")):
            var = self.rule_vars[key] = tk.BooleanVar(value=game.setting_on(settings, key))
            parent = where.get(key, rules)
            ttk.Checkbutton(parent, text=text, variable=var,
                            command=self._options_changed).pack(anchor="w", pady=(4 if parent.winfo_children()[:-1] else 0, 0))

        self.starting_gear = tk.BooleanVar(value=bool(settings.get("starting_gear", True)))
        ttk.Checkbutton(rules, text="Fuller starting gear: new characters, and the ready-made party, also get "
                                    "the melee weapon, missile weapon and leather armor that they lack, if their "
                                    "class may use them. Thri-kreen get nothing more.",
                        variable=self.starting_gear, command=self._options_changed).pack(anchor="w", pady=(4, 0))

        self.strong_spells = tk.BooleanVar(value=enemyspells.chosen(settings))
        ttk.Checkbutton(rules, text="Enemies cast their strongest spells. The original games never let them. In "
                                    "Shattered Lands, druids cast Flame Strike. In Wake of the Ravager, strong "
                                    "wizards cast Chain Lightning, high templars cast Blade Barrier and Firestorm, "
                                    "and the Lord Warrior casts spells up to Meteor Swarm.",
                        variable=self.strong_spells, command=self._options_changed).pack(anchor="w", pady=(4, 0))

        self.death_rules = tk.BooleanVar(value=deathrules.chosen(settings))
        ttk.Checkbutton(rules, text="Falling, dying and Raise Dead by the book: a party member at 0 hit points or "
                                    "below bleeds, and loses one more each round. At -10 they die, unless they are "
                                    "healed or a companion tends them first. Raise Dead can fail, and the chance "
                                    "depends on CON.",
                        variable=self.death_rules, command=self._options_changed).pack(anchor="w", pady=(4, 0))

        self.species_enemy = tk.BooleanVar(value=speciesenemy.on(settings))
        ttk.Checkbutton(rules, text="Species enemies: each ranger picks one kind of foe for life and has +4 to hit it. "
                                    "If the choice opens after you load a game, click EXIT twice to put it off until "
                                    "the next load.",
                        variable=self.species_enemy, command=self._options_changed).pack(anchor="w", pady=(4, 0))

        self.proficiencies = tk.BooleanVar(value=proficiencies.on(settings))
        ttk.Checkbutton(rules, text="Proficiencies: gladiators, rangers, psionicists, thieves and fighters gain them as they "
                                    "level up. The dice for them are rolled in fights and after a rest.",
                        variable=self.proficiencies, command=self._options_changed).pack(anchor="w", pady=(4, 0))

        self.content_vars: Dict[str, tk.BooleanVar] = {}
        for key, text in (
                ("kalzith", "Celgor, the defiler of the arena's opening show, is a fairer match for the rampager. "
                            "If he wins, he sells scrolls in the slave pens."),
                ("semyon", "Semyon moves to the slave pens after he leaves the arena, and he can join you when you "
                           "break out with Scar"),
                ("vulture", "The cooked vulture: Dinos cooks it for the party, which gives XP and a full rest"),
                ("defiler_scrolls", "Defilers' scrolls: each defiler in a fight has a 1 in 20 chance to carry a "
                                    "random preserver spell. In Shattered Lands it is on a scroll, and in Wake in "
                                    "a spellbook. It drops where the defiler dies."),
                (launch.NEW_ITEMS, "New items, magical and mundane: the game's people, shops and chests have new "
                                   "weapons, armor and other gear. The champions' arena bout after Scar's death "
                                   "comes with them.")):
            self.content_vars[key] = tk.BooleanVar(value=settings.get(key, True) is not False)
            ttk.Checkbutton(new, text=text, variable=self.content_vars[key],
                            command=self._options_changed).pack(anchor="w", pady=(4, 0))

        # what runs the game: DOSBox-X (dosboxx.py: the mod's own copy on Windows, or the player's),
        # or GOG's DOSBox 0.74
        # (the engine, then one section for all DOSBox reads: its speed, its picture and its music; Dark Sun
        # Recompiled reads none of them, so they are greyed out in a window opened from it)
        self.engine = tk.StringVar(value=self._engine_shown(settings))
        engine_controls = []
        engines = [(RECOMPILED_ENGINE, "Dark Sun Recompiled (the default when it is found)")] if (
            launch.recompiled_program(settings) is not None) else []
        for value, text in (*engines, (dosboxx.DOSBOX_X, "DOSBox-X (the default when Dark Sun Recompiled isn't "
                                                         "found). It comes with the mod on Windows. On Linux "
                                                         "and macOS, install it and choose its program below."),
                            (dosboxx.GOG, "DOSBox 0.74, which comes with the game")):
            radio = ttk.Radiobutton(motor, text=text, value=value, variable=self.engine,
                                    command=self._engine_chosen)
            radio.pack(anchor="w")
            engine_controls.append(radio)
        self.dosbox_x_path = settings.get(dosboxx.PATH_SETTING) if isinstance(
            settings.get(dosboxx.PATH_SETTING), str) else ""
        self.dosbox_x_status = tk.StringVar(value=self._dosbox_x_line())
        found_x = ttk.Label(motor, textvariable=self.dosbox_x_status, style="Status.TLabel", wraplength=460,
                            justify="left")
        found_x.pack(anchor="w", pady=(4, 0))
        choose_x = ttk.Button(motor, text="Choose the DOSBox-X program...", command=self.choose_dosbox_x)
        choose_x.pack(anchor="w", pady=(4, 0))
        engine_controls.append(choose_x)
        wrapped = [found_x]
        if launch.RECOMPILED_NOW is not None:  # (opened from Dark Sun Recompiled's picker: its program starts every
            on_recompiled = ttk.Label(motor, text=RECOMPILED_ENGINE_NOTE, style="Status.TLabel", wraplength=460,
                                      justify="left")  # (game here, Shattered Lands and the sequel alike: launch.recompiled_now)
            on_recompiled.pack(anchor="w", pady=(4, 0))
            wrapped.append(on_recompiled)
        about_x = ttk.Label(motor, text="DOSBox-X gives the mod more memory to work with than GOG's DOSBox. On "
                                        "Windows it comes with the mod, in the dosbox-x folder, with its license. "
                                        "On Linux and macOS, install version 2025.01.01 or later yourself and "
                                        "choose its program here. The Loader starts it with a separate configuration "
                                        "and follows the game through DOSBox-X's memory file. So on Linux it needs "
                                        "neither root nor a ptrace setting. Your saves work on both engines.", style="Status.TLabel",
                            wraplength=460, justify="left")
        about_x.pack(anchor="w", pady=(4, 0))
        # (newrelease: the line over the window. Here, as the choice above says which of the two downloads it is about)
        self.tell_new_release = tk.BooleanVar(value=settings.get(newrelease.SETTING, True) is not False)
        ttk.Checkbutton(motor, text="Tell me when a new version is out. The Loader asks GitHub for the newest "
                                    "version number each time this window opens, unless Dark Sun Recompiled or its "
                                    "launcher has already told you. It sends nothing about you or your games.", variable=self.tell_new_release,
                        command=self._new_release_switched).pack(anchor="w", pady=(8, 0))
        motor.bind("<Configure>", lambda e: [label.configure(wraplength=max(200, e.width - 20))
                                             for label in (*wrapped, about_x)], add="+")
        # the game's speed (DOSBox's CPU)
        pace = section("engine", "DOSBox: speed, picture and music")
        if launch.RECOMPILED_NOW is not None:
            ttk.Label(pace, text="The games you start here run on Dark Sun Recompiled, which uses none of these.",
                      style="Status.TLabel").pack(anchor="w", pady=(0, 6))
        ttk.Label(pace, text=marked(NEXT_START, "Game speed"), font="LedgerHeading").pack(anchor="w")
        speed = settings.get("cycles", launch.DEFAULT_SPEED)
        speed = launch.SPEEDS[-1] if speed == launch.FASTEST_BEFORE else speed
        self.game_speed = tk.StringVar(value=str(speed if speed in launch.SPEEDS or speed == launch.GOG_SPEED
                                                 else launch.DEFAULT_SPEED))
        for value, text in ((launch.GOG_SPEED, "As the game ships (walking can be choppy with shadows and dust)"),
                            ("20000", "Faster: for an older PC (fewer pictures a second with the whole party in view)"),
                            ("35000", "Fastest: the whole party walks at full speed, nearly every picture "
                                      "shown (the default)")):
            radio = ttk.Radiobutton(pace, text=text, value=value, variable=self.game_speed,
                                    command=self._speed_chosen)
            radio.pack(anchor="w")
            engine_controls.append(radio)
        # how DOSBox draws the game larger, and where it sends the music (launch.display_lines, midiout.py)
        look = pace
        ttk.Label(look, text=marked(NEXT_START, "Picture"), font="LedgerHeading").pack(anchor="w", pady=(10, 0))
        chosen = settings.get("picture", launch.DEFAULT_PICTURE)
        self.picture = tk.StringVar(value=chosen if chosen in launch.PICTURES else launch.DEFAULT_PICTURE)
        for value, text in ((launch.PLAIN, "Plain: every pixel of the game as a block (the default)"),
                            (launch.SCANLINES, "Scanlines: a black line under each row of the picture, as on an "
                                               "old monitor"),
                            (launch.TV, "TV: a dimmed line under each row of the picture, softer than scanlines"),
                            (launch.SHARP, "Sharp: the pixels keep hard edges at any size (this uses DOSBox's "
                                           "OpenGL)")):
            radio = ttk.Radiobutton(look, text=text, value=value, variable=self.picture,
                                    command=self._picture_chosen)
            radio.pack(anchor="w")
            engine_controls.append(radio)
        about_plain = ttk.Label(look, text="The picture is always plain in a Single game window, because it isn't made "
                                           "larger.", style="Status.TLabel", justify="left")
        about_plain.pack(anchor="w", pady=(2, 0))
        ttk.Label(look, text="Music", font="LedgerHeading").pack(anchor="w", pady=(10, 0))
        music = theme.Flow(look)
        music.pack(anchor="w", fill="x", pady=(2, 0))
        music.add(ttk.Label(music, text=marked(NEXT_START, "Music device")))
        device = midiout.setting(settings)
        self.midi_names = midiout.devices()  # (Windows' MIDI outputs by name; None where they can't be read)
        if self.midi_names is None:
            self.midi_device = tk.StringVar(value="" if device == midiout.DEFAULT else str(device))
            self.midi_box: tk.Widget = ttk.Entry(music, textvariable=self.midi_device, width=8)
            hint = ("Leave this empty for the default, or write the device's number. The first is 0, as Windows "
                    "counts them. (The Loader can't read their names here.) For a Linux DOSBox, write an ALSA port "
                    "such as 128:0." + RAVAGER_MUSIC)
        else:
            self.midi_device = tk.StringVar(value=midiout.label(device, self.midi_names))
            self.midi_box = ttk.Combobox(music, textvariable=self.midi_device, state="readonly", width=44,
                                         values=midiout.labels(self.midi_names, device))
            self.midi_box.bind("<<ComboboxSelected>>", lambda _e: self._midi_chosen())
            hint = ("Choose Windows' default or a MIDI device you have installed, such as a software synthesizer "
                    "with a soundfont or an MT-32 driver." + RAVAGER_MUSIC)
        music.add(self.midi_box, 6)
        engine_controls.append(self.midi_box)
        self.midi_box.bind("<Return>", lambda _e: self._midi_chosen())
        self.midi_box.bind("<FocusOut>", lambda _e: self._midi_chosen())
        about_midi = ttk.Label(look, text=hint, style="Status.TLabel", wraplength=460, justify="left")
        about_midi.pack(anchor="w", pady=(2, 0))
        # DOSBox-X's own synthesizer plays through a soundfont the player names (dosboxx.midi_lines)
        self.soundfont = settings.get(dosboxx.SOUNDFONT_SETTING) if isinstance(
            settings.get(dosboxx.SOUNDFONT_SETTING), str) else ""
        font = theme.Flow(look)
        font.pack(anchor="w", fill="x", pady=(8, 0))
        font.add(ttk.Label(font, text=marked(NEXT_START, "Soundfont file (DOSBox-X only)")))
        for text, command in (("Choose a soundfont file...", self.choose_soundfont), ("No soundfont", self.no_soundfont)):
            button = font.add(ttk.Button(font, text=text, command=command), 6)
            engine_controls.append(button)
        self.soundfont_status = tk.StringVar(value=self._soundfont_line())
        about_font = ttk.Label(look, textvariable=self.soundfont_status, style="Status.TLabel", wraplength=460,
                               justify="left")
        about_font.pack(anchor="w", pady=(2, 0))
        look.bind("<Configure>", lambda e: [label.configure(wraplength=max(200, e.width - 20))
                                            for label in (about_plain, about_midi, about_font)], add="+")
        if launch.RECOMPILED_NOW is not None:  # (none of these reach Dark Sun Recompiled: RECOMPILED_ENGINE_NOTE)
            for control in engine_controls:
                control.state(["disabled"])
        # the switches only Dark Sun Recompiled reads, either game (launch.recompiled_switches_env): its
        # wide view, the wide map's glide, light and zoom, Ravager's rim rate, the frames a second, the MT-32's ROMs, the GUS patches
        # and the full log
        part = section("recompiled", "Dark Sun Recompiled: wide view and music")
        self.recompiled_status = tk.StringVar(value=self._recompiled_line(settings))
        on_found = ttk.Label(part, textvariable=self.recompiled_status, style="Status.TLabel", wraplength=460,
                          justify="left")
        on_found.pack(anchor="w")
        self.recompiled_wide = tk.BooleanVar(value=settings.get(launch.WIDE_VIEW_SETTING) is not False)
        ttk.Checkbutton(part, text="Wide view: shows more of the map, in a 16:9 window. When it is off, you see "
                                   "only the original 4:3 picture.", variable=self.recompiled_wide,
                        command=self._recompiled_wide_chosen).pack(anchor="w", pady=(6, 0))
        self.recompiled_glide = tk.BooleanVar(value=settings.get(launch.GLIDE_SETTING) is not False)
        glide = ttk.Checkbutton(part, text="Smooth scrolling: the wide map glides between the game's scroll steps",
                                variable=self.recompiled_glide, command=self._options_changed)
        glide.pack(anchor="w", pady=(4, 0))
        self.recompiled_light = tk.BooleanVar(value=settings.get(launch.LIGHT_SETTING) is not False)
        light = ttk.Checkbutton(part, text="Full color light: night, rooms, torches and lanterns in more than the game's "
                                "256 colors. At night lights also reach farther than in DOSBox, and whoever stands in one is "
                                "easier to hit, friend or foe.", variable=self.recompiled_light, command=self._recompiled_light_chosen)
        light.pack(anchor="w", pady=(4, 0))
        self.recompiled_lift = tk.BooleanVar(value=settings.get(launch.LIFT_SETTING) is not False)
        lift = ttk.Checkbutton(part, text="Lighter map in Wake of the Ravager: ground, walls and objects closer to "
                               "Shattered Lands (needs Full color light)", variable=self.recompiled_lift, command=self._options_changed)
        lift.pack(anchor="w", pady=(4, 0))
        self.recompiled_rich = tk.BooleanVar(value=settings.get(launch.RICH_SETTING) is not False)
        rich = ttk.Checkbutton(part, text="Richer map colors: glowing lava and fires, deeper water, taller cliffs, "
                                          "varied sand and stone (needs Full color light)", variable=self.recompiled_rich, command=self._options_changed)
        rich.pack(anchor="w", pady=(4, 0))
        self.recompiled_sun = tk.BooleanVar(value=settings.get(launch.SUN_SETTING) is not False)
        sun = ttk.Checkbutton(part, text="Moving shadows: outdoors, they follow the sun by day and a moon by night "
                                         "(needs Full color light, and Day and night)", variable=self.recompiled_sun, command=self._options_changed)
        sun.pack(anchor="w", pady=(4, 0))
        self.recompiled_relief = tk.BooleanVar(value=settings.get(launch.RELIEF_SETTING) is not False)
        relief = ttk.Checkbutton(part, text="Lifelike light: walls, people and objects stop it, uneven ground catches it, and lava glows. "
                                            "At night, a wall keeps whoever stands behind it in the dark (needs Full color light, and "
                                            "Richer map colors)", variable=self.recompiled_relief, command=self._options_changed)
        relief.pack(anchor="w", pady=(4, 0))
        self.recompiled_hd2d = tk.BooleanVar(value=settings.get(launch.HD2D_SETTING) is True)
        hd2d = ttk.Checkbutton(part, text="HD-2D view, by ElWardoLoco: walls and trees stand up in 3D, and you see the map from an angle. "
                                          "F7 changes the angle. The first start with it takes up to two minutes longer.",
                               variable=self.recompiled_hd2d, command=self._options_changed)
        hd2d.pack(anchor="w", pady=(4, 0))
        self.wide_controls: List[tk.Widget] = [glide, light, lift, rich, sun, relief, hd2d]  # (greyed out with the wide view off: _wide_controls_state)
        self.light_controls: List[tk.Widget] = [lift, rich, sun, relief]  # (and with the full color light off)
        self.recompiled_zoom = self._choice_row(part, "Map zoom at the start", ZOOM_CHOICES,
                                                settings.get(launch.ZOOM_SETTING))
        about_zoom = ttk.Label(part, text="The mouse wheel still zooms the wide map from 2x to 5x while playing.",
                               style="Status.TLabel", wraplength=460, justify="left")
        about_zoom.pack(anchor="w", pady=(2, 0))
        self.recompiled_rim = self._choice_row(part, "Wake of the Ravager's map edge", RIM_CHOICES,
                                               settings.get(launch.RIM_SETTING))
        about_rim = ttk.Label(part, text="This is how often the outer part of the wide map is drawn again in Wake "
                                         "of the Ravager. Choose fewer times a second if the wide map runs slowly "
                                         "on your PC.",
                              style="Status.TLabel", wraplength=460, justify="left")
        about_rim.pack(anchor="w", pady=(2, 0))
        self.recompiled_fps = tk.BooleanVar(value=settings.get(launch.FPS_SETTING) is True)
        ttk.Checkbutton(part, text="Show FPS: shows the frames per second in the corner of the picture. F12 turns "
                                   "it on or off while you play.",
                        variable=self.recompiled_fps, command=self._options_changed).pack(anchor="w", pady=(6, 0))
        self.recompiled_stereo = tk.BooleanVar(value=settings.get(launch.STEREO_SETTING) is not False)
        ttk.Checkbutton(part, text="Stereo sound: you hear attacks and spells from their side of the picture. Those "
                                   "farther away are quieter.", variable=self.recompiled_stereo,
                        command=self._options_changed).pack(anchor="w", pady=(6, 0))
        self.recompiled_echo = tk.BooleanVar(value=settings.get(launch.ECHO_SETTING) is not False)
        ttk.Checkbutton(part, text="Underground echo: sounds echo a little in caves, tunnels and sewers",
                        variable=self.recompiled_echo, command=self._options_changed).pack(anchor="w", pady=(4, 0))
        # the MT-32's ROMs (launch.MT32_SETTING) and the GUS patches (launch.GUS_SETTING): either
        # music, from the player's own files
        self.mt32_roms = settings.get(launch.MT32_SETTING) if isinstance(
            settings.get(launch.MT32_SETTING), str) else ""
        ttk.Label(part, text=marked(NEXT_START, "MT-32 ROMs")).pack(anchor="w", pady=(8, 0))
        mt32 = theme.Flow(part)
        mt32.pack(anchor="w", fill="x", pady=(2, 0))
        mt32.add(ttk.Button(mt32, text="Choose a folder...", command=self.choose_mt32))
        mt32.add(ttk.Button(mt32, text="No ROMs", command=self.no_mt32), 6)
        self.mt32_status = tk.StringVar(value=launch.mt32_line({launch.MT32_SETTING: self.mt32_roms}))
        about_mt32 = ttk.Label(part, textvariable=self.mt32_status, style="Status.TLabel", wraplength=460,
                               justify="left")
        about_mt32.pack(anchor="w", pady=(2, 0))
        self.gus_patches = settings.get(launch.GUS_SETTING) if isinstance(
            settings.get(launch.GUS_SETTING), str) else ""
        # (its name on a line of its own: beside three buttons it pushed No patches off the pane's edge)
        ttk.Label(part, text=marked(NEXT_START, "GUS patches")).pack(anchor="w", pady=(8, 0))
        gus = theme.Flow(part)
        gus.pack(anchor="w", fill="x", pady=(2, 0))
        gus.add(ttk.Button(gus, text="Choose a folder...", command=self.choose_gus_folder))
        gus.add(ttk.Button(gus, text="Choose a .cfg file...", command=self.choose_gus_cfg), 6)
        gus.add(ttk.Button(gus, text="No patches", command=self.no_gus), 6)
        self.gus_status = tk.StringVar(value=launch.gus_line({launch.GUS_SETTING: self.gus_patches}))
        about_gus = ttk.Label(part, textvariable=self.gus_status, style="Status.TLabel", wraplength=460,
                              justify="left")
        about_gus.pack(anchor="w", pady=(2, 0))
        self.recompiled_full_log = tk.BooleanVar(value=settings.get(launch.FULL_LOG_SETTING) is True)
        ttk.Checkbutton(part, text="Full log: writes every line to dsun.log, for a bug report. The file grows "
                                   "large.", variable=self.recompiled_full_log,
                        command=self._options_changed).pack(anchor="w", pady=(8, 0))
        part.bind("<Configure>", lambda e: [label.configure(wraplength=max(200, e.width - 20)) for label in
                                            (on_found, about_zoom, about_rim, about_mt32, about_gus)], add="+")
        self._wide_controls_state()
        # Wake of the Ravager, which the mod needs whichever game is played (bothgames.py)
        ravager = section("ravager", "Wake of the Ravager")
        self.wotr_status = tk.StringVar(value=self._wotr_status())
        found = ttk.Label(ravager, textvariable=self.wotr_status, style="Status.TLabel", wraplength=460,
                          justify="left")
        found.pack(anchor="w")
        ravager.bind("<Configure>", lambda e: found.configure(wraplength=max(200, e.width - 20)), add="+")
        ttk.Button(ravager, text="Choose its folder...", command=self.choose_wotr).pack(anchor="w", pady=(4, 0))
        # Shattered Lands' screens and icons in the sequel (ravui: RESOURC2.GFF, from the sequel's next start)
        self.sl_interface = tk.BooleanVar(value=settings.get("sl_interface", True) is not False)
        ttk.Checkbutton(ravager, text="Shattered Lands' screens and icons in Wake of the Ravager: the USE screen, "
                                      "the inventory, the menus, and the spell and psionic icons",
                        variable=self.sl_interface, command=self._options_changed).pack(anchor="w", pady=(4, 0))
        # the party into the sequel (ravtransfer.transfer): every item, the ages and the months between
        about_party = ttk.Label(ravager, text="This adds a saved party to Wake of the Ravager's list of "
                                              "characters. Its items go along, and the Loader makes those that "
                                              "Wake lacks. Weapons made by a spell stay behind, and quest "
                                              "items become keepsakes. The months between the games pass, so your characters "
                                              "may be a year older. Then start Wake of the Ravager from the Loader "
                                              "and add them with ADD under CREATE CHARACTERS.", style="Status.TLabel", wraplength=460, justify="left")
        about_party.pack(anchor="w", pady=(8, 0))
        ravager.bind("<Configure>", lambda e: about_party.configure(wraplength=max(200, e.width - 20)), add="+")
        ttk.Button(ravager, text="Take the party to Wake of the Ravager...",
                   command=self.take_party_to_wotr).pack(anchor="w", pady=(4, 0))
        # the saves, a second time under their names in the game (namedsaves.py)
        kept = section("saves", "Saves")
        # F5, F9 and the saves the game makes by itself, on the save window's QUICK page (quicksave.py)
        self.quick_save = tk.BooleanVar(value=settings.get("quick_save", True) is not False)
        ttk.Checkbutton(kept, text="Quick save and quick load: on the map, F5 saves at once and F9 opens the load "
                                   "window. Both use the QUICK page. They work in Wake of the Ravager too, where "
                                   "F5 is otherwise the key for sound effects.", variable=self.quick_save,
                        command=self._options_changed).pack(anchor="w")
        self.autosave = tk.BooleanVar(value=settings.get("autosave", True) is not False)
        ttk.Checkbutton(kept, text="Autosave: the game saves by itself on the QUICK page when you enter another area "
                                   "and after a fight. A fight that ends within a minute of the last autosave isn't "
                                   "saved.", variable=self.autosave,
                        command=self._options_changed).pack(anchor="w", pady=(4, 8))
        about = ttk.Label(kept, text="While this window is open, the Loader copies the saves you make on pages 1 "
                                     "to 4 into its \"Named saves\" folder, under the names you gave them (\"Page 2 "
                                     "slot 05 - Before Scar's battle.SAV\"). Wake of the Ravager's go into \"Named "
                                     "saves (Wake of the Ravager)\".",
                          style="Status.TLabel", wraplength=460, justify="left")
        about.pack(anchor="w")
        kept.bind("<Configure>", lambda e: about.configure(wraplength=max(200, e.width - 20)), add="+")
        buttons = theme.Flow(kept)
        buttons.pack(anchor="w", fill="x", pady=(4, 0))
        buttons.add(ttk.Button(buttons, text="Open Shattered Lands' saves", command=self.open_named_saves))
        buttons.add(ttk.Button(buttons, text="Open Wake of the Ravager's saves",
                               command=lambda: self.open_named_saves(wotr=True)), 8)
        buttons.add(ttk.Button(buttons, text="Put a save in a slot...", command=self.restore_save), 8)
        # the tabs for mapping the game's memory, which players don't need (DEVELOPMENT-INTERNALS.md#mapping-memory);
        # not an option of the game's, so Restore defaults leaves it
        dev = section("developer", "For developers")
        self.developer_tabs = tk.BooleanVar(value=settings.get(DEVELOPER_TABS) is True)
        ttk.Checkbutton(dev, text="Show the tabs for mapping the game's memory (All fields and Memory tools)",
                        variable=self.developer_tabs, command=self._developer_switched).pack(anchor="w")
        self._mark_options()
        ttk.Button(options, text="Restore defaults", command=self.restore_defaults).pack(anchor="w", pady=(12, 0))
        self._options_shown = self._option_values()  # (as read: only what changes from it is saved)

    def _wotr_status(self) -> str:
        """Where the Loader finds Wake of the Ravager, for Play Wake of the Ravager and its art."""
        from . import ravager, wotrart
        sl_dir = launch.find_game_dir()
        found = wotrart.find_resources(sl_dir)
        if found and ravager.find_dir(sl_dir):
            return (f"Found in {os.path.dirname(found)}. Play Wake of the Ravager starts it. In Shattered Lands, "
                    "the 6th-level priest spells and the weapons that come from Wake use its icons and pictures.")
        if found:  # (its pictures, but no DSUN.EXE of GOG's release beside them: ravager.is_wotr_dir, #808)
            return (f"Only its pictures were found in {os.path.dirname(found)}. In Shattered Lands, the 6th-level "
                    "priest spells and the weapons that come from Wake use them. Play Wake of the Ravager can't "
                    f"start the game, because the DSUN.EXE of GOG's release ({ravager.WOTR_SIZE:,} bytes) isn't "
                    "there.")
        return ("Not found. The Loader looked beside the game's folder and in GOG's and Steam's usual folders. "
                "Obsidian Edition needs both games, whichever you play. If you have Wake of the Ravager installed, "
                "choose its folder.")

    @staticmethod
    def _engine_shown(settings: dict) -> str:
        """The engine the next start of the game uses, for the Engine choice: with none chosen, Dark Sun
        Recompiled when it is found (launch.recompiled_now's order), else DOSBox-X or GOG's DOSBox."""
        if dosboxx.chosen(settings) is None and launch.recompiled_program(settings) is not None:
            return RECOMPILED_ENGINE
        return dosboxx.engine(settings)

    def _engine_chosen(self) -> None:
        """Remember the engine; it applies the next time the game is started. DOSBox-X chosen with
        no program named, or one too old: said, and the choice kept (the start says it again). A click
        on the one already shown is a choice too, saved as one: shown only as the default until then,
        it would give way to a Recompiled found later."""
        self._options_shown.pop(dosboxx.SETTING, None)  # (so it is written, changed or not)
        self._options_changed()
        if self._options_shown.get(dosboxx.SETTING) != self.engine.get():
            return  # (not saved: the status line says why)
        if self.engine.get() == RECOMPILED_ENGINE:
            self.status.set("Engine: Dark Sun Recompiled, from the next start.")
        elif self.engine.get() == dosboxx.DOSBOX_X:
            line = self._dosbox_x_line()
            self.dosbox_x_status.set(line)
            wrong = dosboxx.problem({dosboxx.PATH_SETTING: self.dosbox_x_path})
            self.status.set("Engine: DOSBox-X, from the next start." if wrong is None else
                            "Engine: DOSBox-X, but it can't start yet: " + line)
        else:
            self.status.set("Engine: DOSBox 0.74, from the next start.")
        self._refresh_window_choices()  # (the Game window list: 4:3 for DOSBox, 16:9 for Recompiled's wide view)
        self.recompiled_status.set(self._recompiled_line(launch.load_settings()))
        self._start_here()

    def _dosbox_x_line(self) -> str:
        """The DOSBox-X that would run the game: the one chosen, else the one that comes with the mod."""
        path = dosboxx.program({dosboxx.PATH_SETTING: self.dosbox_x_path})
        if path is None or (self.dosbox_x_path and not os.path.isfile(dosboxx.app_program(self.dosbox_x_path))):
            return dosboxx.found_line(self.dosbox_x_path or None)
        line = dosboxx.found_line(path)
        return line + (" (the one that comes with the mod)" if path == dosboxx.bundled() and not
                       self.dosbox_x_path else "")

    def choose_dosbox_x(self) -> None:
        """The player's DOSBox-X program: asked for, its version read, and remembered unless it
        is too old for the memory file or an OS-free build (then said, and not kept)."""
        path = filedialog.askopenfilename(parent=self.root, title="Where is the DOSBox-X program (dosbox-x)?")
        if not path:
            return
        found = dosboxx.version(path)
        line = dosboxx.found_line(path, found, asked=True)
        if (found is not None and not dosboxx.new_enough(found)) or dosboxx.os_free(path):  # (OS-free: no DOS to run
            messagebox.showerror("DOSBox-X", line, parent=self.root)                     #   the game in)
            return
        if self._save_settings({dosboxx.PATH_SETTING: path}):
            self.dosbox_x_path = path
            self.dosbox_x_status.set(line)
            self.status.set("DOSBox-X: remembered. Choose it as the engine above to play in it, from the "
                            "next start." if self.engine.get() != dosboxx.DOSBOX_X else
                            "DOSBox-X: remembered, from the next start.")

    def _soundfont_line(self) -> str:
        return dosboxx.music_line({dosboxx.SOUNDFONT_SETTING: self.soundfont,
                                   midiout.SETTING: getattr(self, "_options_shown", {}).get(midiout.SETTING)})

    def _mark_options(self) -> None:
        """[Now] or [Next start] before the text of each box, and of the choices that have no heading to carry it (the
        rest have theirs above). The game's copies, made at its start, hold what waits (launch.CONTENT, ravui), and a
        program reads its own switches as it starts."""
        waits = {str(var) for var in (self.engine, self.steady_pace, self.sl_interface, self.recompiled_wide,
                                      self.recompiled_glide, self.recompiled_light, self.recompiled_lift,
                                      self.recompiled_rich, self.recompiled_sun, self.recompiled_relief, self.recompiled_hd2d, self.recompiled_stereo, self.recompiled_echo,
                                      self.recompiled_fps, self.recompiled_full_log,
                                      *(var for key, var in self.content_vars.items() if key in launch.WAITING))}
        under_a_heading = {str(var) for var in (self.combat_log_level, self.floating_text, self.game_speed, self.picture)}
        for part in self.sections.values():
            for control in part.body.winfo_children():
                if control.winfo_class() in ("TCheckbutton", "TRadiobutton"):
                    var = str(control.cget("variable"))
                    if var not in under_a_heading:
                        control.configure(text=marked(NEXT_START if var in waits else NOW, control.cget("text")))

    @staticmethod
    def _labelled(choices: Dict[str, str], value: str) -> str:
        """The line of CHOICES ({line: value}) for VALUE."""
        return next(label for label, v in choices.items() if v == value)

    def _choice_row(self, part, text: str, choices: Dict[str, str], chosen: object) -> tk.StringVar:
        """A row of PART: TEXT and a list of CHOICES' lines ({line: value}), CHOSEN's line shown (the
        default's, "", if CHOSEN is none of the values); a choice saves the options. Its variable."""
        row = theme.Flow(part)
        row.pack(anchor="w", fill="x", pady=(6, 0))
        row.add(ttk.Label(row, text=marked(NEXT_START, text)))
        var = tk.StringVar(value=self._labelled(choices, chosen if chosen in choices.values() else ""))
        box = ttk.Combobox(row, textvariable=var, state="readonly", width=26, values=list(choices))
        row.add(box, 6)
        box.bind("<<ComboboxSelected>>", lambda _e: self._options_changed())
        if hasattr(self, "wide_controls"):  # (the zoom and the rim: the wide view's own, _wide_controls_state)
            self.wide_controls.append(box)
        return var

    def _recompiled_line(self, settings: dict) -> str:
        """Whether the next start is on Dark Sun Recompiled, for the head of its section."""
        if launch.recompiled_now(settings) is not None:
            return ("The next start is on Dark Sun Recompiled. These switches are for it alone, in both games; "
                    "DOSBox and DOSBox-X don't read them.")
        if launch.recompiled_program(settings) is not None:
            return ("Dark Sun Recompiled was found, but the games start in DOSBox. You can change that under What "
                    "runs the game, above. These switches do nothing until a game starts on Dark Sun Recompiled.")
        return ("Dark Sun Recompiled wasn't found beside the mod. To use these switches, open Dark Sun Recompiled "
                "and start a game there with one of its Obsidian Edition buttons.")

    def _recompiled_wide_chosen(self) -> None:
        """The wide view on or off: saved, and the Game window list made again (16:9 or 4:3 sizes)."""
        self._options_changed()
        self._wide_controls_state()
        self._refresh_window_choices()

    def _wide_controls_state(self) -> None:
        """The wide view's own controls (smooth scrolling, the zoom, the sequel's map edge) greyed out
        while the wide view is off, and the two map colors while the full color light is: they do nothing
        then (Recompiled's wide.c, #1973). What was chosen in them stays."""
        for control in self.wide_controls:
            on = self.recompiled_wide.get() and (control not in self.light_controls or self.recompiled_light.get())
            if isinstance(control, ttk.Combobox):
                control.state(["!disabled", "readonly"] if on else ["disabled"])
            else:
                control.state(["!disabled"] if on else ["disabled"])

    def _recompiled_light_chosen(self) -> None:
        self._options_changed()
        self._wide_controls_state()

    def _mt32_chosen(self, path: str, what: str) -> None:
        if self._save_settings({launch.MT32_SETTING: path}):
            self.mt32_roms = path
            self.mt32_status.set(launch.mt32_line({launch.MT32_SETTING: path}))
            self.status.set(f"MT-32 ROMs: {what}, from the next start of Dark Sun Recompiled.")

    def choose_mt32(self) -> None:
        folder = filedialog.askdirectory(parent=self.root, title="Which folder holds the MT-32's ROMs?")
        if folder:
            self._mt32_chosen(folder, "this folder")

    def no_mt32(self) -> None:
        self._mt32_chosen("", "none")

    def choose_soundfont(self) -> None:
        path = filedialog.askopenfilename(parent=self.root, title="Which soundfont file?",
                                          filetypes=[("Soundfonts", "*.sf2 *.SF2 *.sf3 *.SF3"), ("All files", "*")])
        if path and self._save_settings({dosboxx.SOUNDFONT_SETTING: path}):
            self.soundfont = path
            self.soundfont_status.set(self._soundfont_line())
            self.status.set("Soundfont file: from the next start, in DOSBox-X.")

    def no_soundfont(self) -> None:
        if self._save_settings({dosboxx.SOUNDFONT_SETTING: ""}):
            self.soundfont = ""
            self.soundfont_status.set(self._soundfont_line())
            self.status.set("Soundfont file: none, from the next start.")

    def _gus_chosen(self, path: str, what: str) -> None:
        if self._save_settings({launch.GUS_SETTING: path}):
            self.gus_patches = path
            self.gus_status.set(launch.gus_line({launch.GUS_SETTING: path}))
            self.status.set(f"GUS patches: {what}, from the next start of Dark Sun Recompiled.")

    def choose_gus_folder(self) -> None:
        folder = filedialog.askdirectory(parent=self.root, title="Which folder holds the GUS patches (.pat)?")
        if folder:
            self._gus_chosen(folder, "this folder")

    def choose_gus_cfg(self) -> None:
        path = filedialog.askopenfilename(parent=self.root, title="Which TiMidity configuration for the GUS patches?",
                                          filetypes=[("TiMidity configurations", "*.cfg *.CFG"), ("All files", "*")])
        if path:
            self._gus_chosen(path, "this configuration")

    def no_gus(self) -> None:
        self._gus_chosen("", "none")

    def choose_wotr(self) -> None:
        from . import wotrart
        folder = filedialog.askdirectory(parent=self.root, title="Where is Dark Sun: Wake of the Ravager installed?")
        if not folder:
            return
        if not wotrart.resources_in(folder):  # (this folder alone, not another installation, #808)
            messagebox.showerror("Wake of the Ravager", f"{folder} has no Wake of the Ravager RESOURCE.GFF.",
                                 parent=self.root)
            return
        self._save_settings({wotrart.SETTING: folder})
        self.wotr_status.set(self._wotr_status() + " From the next start.")
        self._start_here()

    def take_party_to_wotr(self) -> None:
        """A Shattered Lands save's party into Wake of the Ravager's roster (take_party_window)."""
        from . import wotrart
        sl_dir = self._saves_game_dir()
        if sl_dir is None:
            return
        found = wotrart.find_resources(sl_dir)
        if take_party_window(self.root, sl_dir, os.path.dirname(found) if found else None):
            self.status.set("The party is in Wake of the Ravager's roster.")

    def _saves_game_dir(self) -> Optional[str]:
        """Shattered Lands' folder, for its saves (not Wake of the Ravager's: _wotr_saves_dir)."""
        from . import ravager
        game_dir = launch.running_dir(False) or self._game_dir
        if not game_dir or ravager.is_wotr_dir(game_dir):
            game_dir = launch.find_game_dir()
        if game_dir is None:
            messagebox.showinfo("Saves", "The Loader hasn't found the game yet: start it once from the Loader.",
                                parent=self.root)
        return game_dir

    def _where(self) -> str:
        """The part of the window the player is in, as manual.HELP names it: the tab on the right, and on the Options tab
        its open section in view (the one opened last, else the topmost). "" for the manual's start page: before a
        game runs the Dice log is empty, and Start here is what the window shows."""
        tab = self.tabs.nametowidget(self.tabs.select())
        if tab is self.options_area:
            view = self.options_area.canvas
            top, bottom = view.winfo_rooty(), view.winfo_rooty() + view.winfo_height()
            seen = [key for key, part in self.sections.items() if part.is_open
                    and part.winfo_rooty() < bottom and part.winfo_rooty() + part.winfo_height() > top]
            return self._last_section if self._last_section in seen else seen[0] if seen else "options"
        name = self.tabs.tab(tab, "text")
        return "journal" if name == "Journal" else "dice" if name == "Dice log" and self.guest is not None else ""

    def open_guide(self) -> None:
        """The manual, made from the player's pages (README.md, PLAYER-GUIDE.md, CHARACTERS.md, ...) and shipped beside
        the Loader in manual/, in the browser: at the section on the part of the window the player is in (_where), else
        at its start page."""
        page = manual.help_page(self._where())
        if not os.path.exists(page):
            page = HELP_PAGE
        if not os.path.exists(page):
            self.status.set(f"The manual isn't there: {HELP_PAGE}")
            return
        try:
            opened = webbrowser.open(Path(page).as_uri())
        except webbrowser.Error:
            opened = False
        # (said either way: an opener can report success and still find no browser, as gio did)
        self.status.set(f"The manual, opening in your browser: {HELP_PAGE}" if opened
                        else f"The manual is {HELP_PAGE}")

    def _wotr_saves_dir(self) -> Optional[str]:
        """Wake of the Ravager's folder for its saves (ravlog.wotr_folder), None if the Loader hasn't found it."""
        from . import ravlog
        return ravlog.wotr_folder(self._game_dir)

    def open_named_saves(self, wotr: bool = False) -> None:
        """The named saves' folder (WOTR: Wake of the Ravager's), brought up to date first."""
        game_dir = self._wotr_saves_dir() if wotr else self._saves_game_dir()
        if game_dir is None and not wotr:
            return
        folder = namedsaves.NAMED_WOTR if wotr else namedsaves.NAMED
        failed: List[str] = []
        try:
            if game_dir is not None:
                namedsaves.sync(game_dir, folder, wotr, launch.saves_overlay(), failed)
            gff.make_folder(folder)
        except OSError as err:
            self.status.set(f"Couldn't open the named saves: {err}")
            return
        try:
            if sys.platform == "win32":
                os.startfile(folder)  # type: ignore[attr-defined]
            else:
                subprocess.Popen(["xdg-open", folder])
        except OSError:
            self.status.set(f"The named saves are in {folder}")
            return
        if failed:
            self.status.set(following.not_copied(failed))

    def restore_save(self) -> None:
        """A save file (a named copy) put in a page and slot of the game's list, to be loaded from there:
        Shattered Lands' or, for one of its saves, Wake of the Ravager's (four pages of ten in both)."""
        try:
            os.makedirs(namedsaves.NAMED, exist_ok=True)
        except OSError:
            pass  # (no Named saves folder: the dialog starts elsewhere)
        copy = filedialog.askopenfilename(parent=self.root, title="Which save?", initialdir=namedsaves.NAMED,
                                          filetypes=[("Saves", "*.SAV *.sav"), ("All files", "*")])
        if not copy:
            return
        wotr = namedsaves.is_wotr_save(copy)
        game_dir = self._wotr_saves_dir() if wotr else self._saves_game_dir()
        if game_dir is None:
            if wotr:
                messagebox.showinfo("Put a save in a slot", "That is a Wake of the Ravager save, and the Loader "
                                    "hasn't found Wake of the Ravager: choose its folder above first.", parent=self.root)
            return
        m = namedsaves.COPY.match(os.path.basename(copy))
        pages = namedsaves.WOTR_PAGES if wotr else len(namedsaves.PAGES)
        where = simpledialog.askstring("Put a save in a slot", "Which page and slot of the game's list? Pages go "
                                                               f"from 1 to {pages}, and slots from 1 to 10. For "
                                                               "page 2, slot 5, write 2-5.", parent=self.root,
                                       initialvalue=f"{m.group(1)}-{int(m.group(2))}" if m else "1-1")
        if not where:
            return
        if wotr and where.strip().isdigit():  # earlier Loaders took a slot number on page one
            where = "1-" + where.strip()
        try:
            page, slot = (int(n) for n in where.replace(" ", "").split("-"))
            if not (1 <= page <= pages and 1 <= slot <= 10):
                raise ValueError
        except ValueError:
            messagebox.showerror("Put a save in a slot", "That isn't a page and slot (such as 2-5).", parent=self.root)
            return
        overlay = launch.saves_overlay()
        there = namedsaves.slot_name(game_dir, page, slot, wotr, overlay)
        place = f"Page {page} slot {slot}"
        folder = namedsaves.NAMED_WOTR if wotr else namedsaves.NAMED
        if there is not None and not messagebox.askyesno(
                "Put a save in a slot", f"{place} has \"{there}\". Put this save there instead? (The Loader keeps the "
                                        f"old one in the {os.path.basename(folder)} folder, under "
                                        f"{namedsaves.EARLIER}.)", parent=self.root):
            return
        try:
            name = namedsaves.restore(copy, game_dir, page, slot, folder, wotr, overlay)
        except (OSError, ValueError) as e:
            messagebox.showerror("Put a save in a slot", str(e), parent=self.root)
            return
        self.status.set(f"\"{name}\" is now in {place[0].lower() + place[1:]}. "
                        + ("If Wake of the Ravager is running, start it again. Then load" if wotr else "Load")
                        + " the save from the game's list.")

    def restore_defaults(self) -> None:
        """Every switch on the Options tab back as it comes (after asking)."""
        if not messagebox.askyesno("Restore defaults", "Set the options back to their defaults? The programs, folders and "
                                                       "sound files you chose are kept, and so are the developer tabs.\n\n"
                                                       "Your choice under What runs the game is cleared. The next start uses the "
                                                       "first of these the Loader finds: Dark Sun Recompiled, DOSBox-X, GOG's "
                                                       "DOSBox.",
                                   parent=self.root):
            return
        for var in list(self.rule_vars.values()) + list(self.content_vars.values()):
            var.set(True)
        for var in (self.monster_info, self.starting_gear, self.strong_spells, self.death_rules, self.species_enemy, self.proficiencies, self.steady_pace,
                    self.hit_chance, self.hit_hover, self.aoo_count, self.night_tint, self.move_back, self.quick_save, self.autosave,
                    self.sl_interface, self.recompiled_wide, self.recompiled_glide, self.recompiled_light, self.recompiled_lift, self.recompiled_rich, self.recompiled_sun,
                    self.recompiled_relief, self.recompiled_stereo, self.recompiled_echo,
                    self.tell_new_release):
            var.set(True)
        self.recompiled_fps.set(False)
        self.recompiled_hd2d.set(False)
        self.recompiled_full_log.set(False)
        self._wide_controls_state()  # (the wide view on again: its controls with it; a variable set here runs no command)
        self.recompiled_zoom.set(self._labelled(ZOOM_CHOICES, ""))
        self.recompiled_rim.set(self._labelled(RIM_CHOICES, ""))
        self.combat_log_level.set(dicelog.combat_log_level({}))
        self.floating_text.set(dicelog.floating_text({}))
        self.ring_mode.set(rings.mode({}))
        self.game_speed.set(str(launch.DEFAULT_SPEED))
        self.picture.set(launch.DEFAULT_PICTURE)
        # (no engine chosen: the one the next start finds, _engine_shown; the DOSBox-X program and the
        # soundfont file stay remembered)
        kept = {key: value for key, value in launch.load_settings().items() if key != dosboxx.SETTING}
        self.engine.set(self._engine_shown({**kept, dosboxx.PATH_SETTING: self.dosbox_x_path}))
        self._show_midi(midiout.DEFAULT)
        # (the game's speed in the same write as the switches, and success said only once it went in, #806)
        if not self._options_changed(every=True, retry="press Restore defaults again"):
            return
        self._refresh_window_choices()  # (no engine chosen: Recompiled's 16:9 list when it is found)
        self.recompiled_status.set(self._recompiled_line(launch.load_settings()))
        self._start_here()
        self.status.set("The options are set back to their defaults. Those marked [Next start] change when you "
                        "start the game again.")

    def _section_toggled(self, key: str, is_open: bool) -> None:
        self._last_section = key if is_open else ""
        self._sections_changed()

    def _sections_changed(self) -> None:
        """Remember which of the Options tab's sections are open."""
        self._save_settings({"options_open": [key for key, part in self.sections.items() if part.is_open]})

    def _slot_box(self, parent) -> ttk.Combobox:
        box = ttk.Combobox(parent, width=3, state="readonly")
        box.pack(side="left")
        return box

    def _game_data(self) -> game.GameData:
        """The game's records for the window's tabs: Wake of the Ravager's (ravlog.RavGameData, with the
        rules ported to it: ravager.RULES_PORTED, as DSCLOG2 applies them, #527; the new spells' not while
        the dice log holds it back, over a copy of the game's files without them: its rules_held) while its
        dice log is attached, else Shattered Lands'."""
        from . import ravlog
        if isinstance(self.dice, ravlog.RavDiceLog):
            if not self.dice.attached and self.ds is not None and self.dice.guest.ds != self.ds:
                self.dice.know_game(self.ds)  # (another Loader follows the game: its records read right all the same, #2100)
            return ravlog.RavGameData(self.dice.guest, self.ds, self._rules() & ~self.dice.rules_held)
        return game.GameData(self.guest, self.ds, self._rules())

    def _layout_for_game(self) -> None:
        """The party tabs' layout for the game the dice log follows: the sequel's made from Shattered
        Lands' (ravlog.window_layout) while its dice log is in use, Shattered Lands' back after. Only
        the auto-locating layout is changed (a layout of the player's own is left as it is)."""
        from . import ravlog
        sequel = isinstance(self.dice, ravlog.RavDiceLog)
        held = self.__dict__.get("_sl_layout")
        if sequel and held is None and self.layout.raw.get("auto_locate"):
            self._sl_layout = self.layout
            self.layout = Layout(ravlog.window_layout(self.layout.raw), self.layout.path)
            self.layout.sequel = True  # (not saved over Shattered Lands' file: save_layout)
            self.ds = None
            self._apply_layout()
        elif not sequel and held is not None:
            self.layout, self._sl_layout, self.ds = held, None, None
            self._apply_layout()

    def _apply_layout(self) -> None:
        """Refresh everything that depends on the layout (after loading or reloading it)."""
        slots = [str(i + 1) for i in range(self.layout.count)]
        for box in (self.assign_slot, self.hex_slot):
            box.configure(values=slots)
            box.current(0)
        self.hex_record.configure(values=list(self.layout.records))
        self.hex_record.set(self.layout.name.record)
        stride = self.layout.name_record.stride
        self.stride_text.set("" if stride is None else f"{stride:#x}")

        cols = ["field"] + [f"slot{i}" for i in range(self.layout.count)]
        self.table.delete(*self.table.get_children())
        self.table.configure(columns=cols)
        self.table.heading("field", text="")
        self.table.column("field", width=150, anchor="w", stretch=False)
        for i in range(self.layout.count):
            self.table.heading(f"slot{i}", text=f"Slot {i + 1}")
            self.table.column(f"slot{i}", width=118, anchor="center")

    # ---- actions ----------------------------------------------------------------

    def zoom(self, factor: Optional[float]) -> None:
        """Enlarge or shrink all text (None: back to the usual size)."""
        theme.set_scale(self.root, 1.0 if factor is None else theme.scale() * factor)
        self.banner.redraw()
        # (the widgets' sizes in the new fonts first: measured before Tk's pending geometry work, the
        # divider was placed for the old sizes and a second Ctrl+0 moved it again, Codex's #989)
        self.root.update_idletasks()
        for head in (self.dice_head, self.journal_head):
            head.fit()
        self._fit_party()

    def _wrap_top(self) -> None:
        """The top row's right-hand group beside the start buttons when the window is wide enough
        for both, else under them, on as many lines as it takes (theme.Flow)."""
        row, starts, top = self.top_row
        room = row.winfo_width() - 12  # (the row's padding)
        wrapped = starts.winfo_reqwidth() + top.winfo_reqwidth() > room
        place = dict(row=1, column=0, columnspan=2, sticky="ew", pady=(4, 0)) if wrapped else \
            dict(row=0, column=1, columnspan=1, sticky="e", pady=0)
        if int(top.grid_info().get("row", 0)) != place["row"]:
            top.grid(**place)

    def _keep_tools_visible(self) -> None:
        width = self.panes.winfo_width()
        logs = self.tabs.winfo_width()
        # Keep the two cards readable when the window grows or shrinks. Only
        # the panes' outer resize triggers this, so dragging the sash stays free.
        if logs > width * .60 or logs < max(self._tools_width(), tabs_width(self.tabs)):
            self._fit_party()

    def _tools_width(self) -> int:
        """The Memory tools' rows of buttons' width, which the logs side keeps room for while the tab is shown
        (the developer switch); 0 while it is hidden."""
        return 0 if self.tabs.tab(self.tools_tab, "state") == "hidden" else self.tools_tab.winfo_reqwidth()

    def _show_developer_tabs(self, on: bool) -> None:
        """All fields and Memory tools, for mapping the game's memory, shown or hidden (Options, For
        developers). A hidden tab keeps working (the table is still filled), it just isn't in the row."""
        for book, tab in ((self.party_tabs, self.fields_tab), (self.tabs, self.tools_tab)):
            if on:
                book.add(tab)  # (a hidden tab shown again where it was)
            else:
                if book.select() == str(tab):
                    book.select(0)
                book.hide(tab)
        if self.panes.winfo_width() >= 200:
            self._fit_party()

    def _developer_switched(self) -> None:
        on = self.developer_tabs.get()
        self._show_developer_tabs(on)
        self._save_settings({DEVELOPER_TABS: on})

    def _fit_party(self, divider: bool = True) -> None:
        """Columns wide enough for the text size and the longest label and value, and (DIVIDER)
        the divider moved to fit them, short of squeezing the right-hand tabs' buttons."""
        font = tkfont.nametofont("TkDefaultFont")
        field = max(round(150 * theme.scale()), font.measure(self._widest[0]) + 16)
        slot = max(round(110 * theme.scale()), font.measure(self._widest[1]) + 16)
        self.table.column("field", width=field, minwidth=field, stretch=False)
        for i in range(self.layout.count):
            self.table.column(f"slot{i}", width=slot, minwidth=slot)
        if not divider:  # (the columns widened as the table fills: the divider left where it is)
            return
        # at large text sizes the table scrolls sideways rather than squeezing the logs
        wanted = field + slot * self.layout.count + 24
        width = self.panes.winfo_width()
        if width < 200:  # not laid out yet (a slow start): placing the divider now would hide the party
            self.root.after(200, self._fit_party)
            return
        # (the widest rows of buttons, the memory tools', and every tab's name whole: a notebook
        # narrower than its tabs cuts each name short, "Dice lo", "Journa")
        # (the dice log's three boxes too: with a long name in the party "Readable layout" was cut)
        # (at large text the boxes go on in a second line, theme.Flow, and leave the party its least width)
        right = max(self._tools_width() + 16, self.dice_boxes.winfo_reqwidth() + 24, tabs_width(self.tabs))
        least = max(240, round(120 * theme.scale()))
        # Reserve the measured tool width even when it exceeds two thirds.
        if width >= 1600 * theme.scale():
            wanted = max(wanted, int(width * .54))
        place = min(wanted, int(width * 0.55), max(width - right, least))
        if self.panes.sashpos(0, place) < place // 2:  # the panes weren't ready after all: again soon
            self.root.after(200, self._fit_party)

    def save_text(self, widget: tk.Text, what: str) -> None:
        """Save a log as a text file (to read with other tools, such as a screen reader)."""
        path = filedialog.asksaveasfilename(title=f"Save the {what}", defaultextension=".txt",
                                            initialfile=f"{what.replace(' ', '-')}.txt",
                                            filetypes=[("Text", "*.txt"), ("All files", "*.*")], parent=self.root)
        if path:
            try:
                with open(path, "w", encoding="utf-8", errors="backslashreplace") as f:
                    f.write(widget.get("1.0", "end-1c"))
            except OSError as e:
                messagebox.showerror(f"Save the {what}", f"It could not be saved there:\n{e}", parent=self.root)

    def freeze_report(self) -> None:
        """Save a freeze report (freeze.py) in crash-logs/ and say where; for when the game has
        stopped but DOSBox (or Dark Sun Recompiled's window) hasn't closed."""
        if not self.guest:
            messagebox.showinfo("Freeze report", "The Loader isn't connected to the game, so there is nothing "
                                "to report. Start the game from the Loader, or press Reconnect.", parent=self.root)
            return
        path = self._write_freeze_report()
        if path:
            messagebox.showinfo("Freeze report", f"Saved in\n{path}\n\nIt holds the report, the game's memory, "
                                "your newest saves, your settings and the logs. Send it along with what you were "
                                "doing when the game stopped.", parent=self.root)

    def _write_freeze_report(self, why: str = "") -> Optional[str]:
        """The freeze report written (WHY: what the Loader saw, when it writes one by itself); its
        path, or None (said on the status line)."""
        self.status.set("Writing a freeze report...")
        self.root.update_idletasks()
        try:
            path = freeze.loader_report(self.guest.read, self.dice, "\n".join(self._raw_dice),
                                        self._dialogue_text(),
                                        self._started or time.time() - 86400, why)
        except Exception as e:  # (DOSBox gone, say): said, not raised
            self.status.set(f"No freeze report: {e}")
            return None
        self.status.set(f"Freeze report saved: {path}")
        return path

    def _watch_freeze(self) -> None:
        """Dark Sun Recompiled stopped (freeze.Watch): a freeze report written at once, before
        Windows closes the game, and the dice log says where."""
        if not self.guest:
            return
        try:
            why = self._freeze_watch.look(self.guest.read, time.monotonic())
        except ProcessError:  # (the game closing: _dosbox_closed tells it)
            return
        if why:
            path = self._write_freeze_report(f"Written by the Loader itself: {why}.")
            self._append_dice([f"{why}. " + (f"A freeze report is saved in {path}. Please send it with a "
                                             "description of what you were doing." if path else
                                             "The freeze report could not be saved.")])

    def _drop_dice(self) -> None:
        """Let go of the dice log, the game's last quest reading written first from what it last read
        (no new read: the game may be gone), so a game that closes or a reconnect keeps it (#734)."""
        if self.dice is not None:
            self._quests_keep_last()
            self.dice.close()
        self.dice = None

    def _drop_guest(self) -> None:
        """Let go of DOSBox's memory: its process handle closed, and the memory search's hits, which
        were its addresses, forgotten, so Assign can't map a slot from them in the next game (#738)."""
        if self.guest is not None:
            try:
                self.guest.proc.close()
            except Exception:
                pass
        self.guest = None
        self._light()
        self.hits = []
        hit_list = getattr(self, "hit_list", None)
        if hit_list is not None:
            hit_list.delete(0, "end")

    def _start_here(self, look: bool = True) -> None:
        """The Start here panel in place of the cards while no game is attached and no party has been seen
        (after a game the cards keep the party's last look). LOOK: what is found and what runs it, again."""
        panel = getattr(self, "start_panel", None)
        if panel is None:
            return
        wanted = self.guest is None and not self._party_seen
        if wanted and look:
            panel.refresh(self._engine_shown(launch.load_settings()) if launch.RECOMPILED_NOW is None else RECOMPILED_ENGINE)
        panel.show(wanted)

    def _light(self, building: bool = False) -> None:
        self._start_here(look=False)
        light = getattr(self, "connection_light", None)
        if light is not None:
            light.set(self.guest is not None, building)

    def reconnect(self, quiet: bool = False) -> None:
        if self._opening:
            self.status.set(STARTING + MAYBE_BUILD if earlystart.asking else PREPARING)
            return
        self.ds = None
        self._drop_dice()
        self._drop_guest()
        started = self.dosbox if self.dosbox is not None and self.dosbox.poll() is None else None
        try:
            if started is not None and self.connect_pid is not None:
                self.guest = self.connect_pid(started.pid)
            else:
                self.guest = self.connect()
        except Exception as e:  # shown to the user, who can fix it and retry
            self.guest = None
            # (only while its program runs: "has built it; the game is starting" stayed up a minute after a game closed)
            building = gamereports.recompiled_build_line(launch.STARTED, self._started) if started is not None else None
            if building:  # (Dark Sun Recompiled building the game first: how far, not "Not connected")
                self._light(building=True)
                self.status.set(building)
                self.next_try = time.monotonic() + RETRY_SECONDS
                return
            if started is not None and isinstance(e, GuestMemoryError) and (
                    launch.STARTED or time.time() - self._started < STARTING_SECONDS):
                # (its program is up, its PC not yet: "no BIOS signature" stood there all through the build question)
                self.status.set(STARTING + (MAYBE_BUILD if launch.STARTED else ""))
                self.next_try = time.monotonic() + RETRY_SECONDS
                return
            if not quiet or not self.status.get().startswith(("Not connected", "Disconnected")):
                # (a quiet try after the game was lost: "Disconnected (why)" stays up)
                self.status.set(f"Not connected: {e}")
            self.next_try = time.monotonic() + RETRY_SECONDS
            return
        self._light()
        self.status.set(f"Connected to the game (DOSBox-X, process {self.guest.proc.pid}, through its memory "
                        f"file {self.guest.proc.path})" if getattr(self.guest.proc, "by_file", False)
                        else f"Connected to the game (process {self.guest.proc.pid})")

    def start_game(self) -> None:
        """Start Shattered Lands with the dice log, as `launch` does; the
        Loader attaches to it once DOSBox is up. The game folder is the remembered one, or asked
        for (and then remembered)."""
        if self.guest or (self.dosbox and self.dosbox.poll() is None):
            return
        game_dir = launch.find_game_dir()
        if game_dir is None:
            game_dir = filedialog.askdirectory(parent=self.root, title="Where is Dark Sun: Shattered Lands installed?")
            if not game_dir:
                return
            if not launch.is_sl_dir(game_dir):
                messagebox.showerror("Play Shattered Lands", launch.why_not_sl(game_dir) + ".",
                                     parent=self.root)
                return
            self._save_settings({"game_dir": game_dir})
            self.art = art.GameArt.of(game_dir)
            self.banner.use_game_font(self.art.font)
        self._start(game_dir, "Play Shattered Lands")

    def start_ravager(self) -> None:
        """Start Wake of the Ravager, as `launch --ravager` does: its folder the one chosen on the
        Options tab or found (ravager.find_dir); not found, the player is asked for it."""
        if self.guest or (self.dosbox and self.dosbox.poll() is None):
            return
        from . import ravager
        sl_dir = launch.sl_files_dir()
        folder = ravager.find_dir(sl_dir)
        if folder is None and bothgames.find(bothgames.WOTR, sl_dir) is None:
            if not bothgames.ask(bothgames.WOTR, self.root):
                return
            self.wotr_status.set(self._wotr_status())
            folder = ravager.find_dir(sl_dir)
        if folder is None:  # (its files, but another version's program)
            messagebox.showinfo(
                "Play Wake of the Ravager",
                f"The Loader can start only GOG's version of Wake of the Ravager (DSUN.EXE {ravager.WOTR_SIZE:,} "
                "bytes), and it found a different version. If you have GOG's too, choose its folder on the Options "
                "tab: under Wake of the Ravager, press Choose its folder...", parent=self.root)
            return
        self._start(folder, "Play Wake of the Ravager")
        self._tell_ravager()

    def _start(self, game_dir: str, title: str) -> None:
        """Start the game in GAME_DIR (Shattered Lands, or the sequel: launch._launch tells them apart);
        a failure in a message box headed TITLE. The other game missing is asked for first (bothgames), and too
        old a Dark Sun Recompiled told (oldrecompiled)."""
        if not (bothgames.go_on(game_dir, self.root) and oldrecompiled.go_on(game_dir, self.root)):
            return
        if not self._window_up():  # (closed under one of the questions)
            return
        self.wotr_status.set(self._wotr_status())  # (its folder may have been chosen just now)
        self._start_here()
        self._begin(game_dir, title)

    def _launch(self, game_dir: str, build_only: bool = False) -> Optional[str]:
        """launch.launch for this window; Cancelled if it is closed before the game's program runs."""
        # (said first, and drawn whole: the window stands still while the files are made, from a few seconds to a
        # minute with the new maps; after that they are kept until something changes, prepcache. update(), not
        # update_idletasks(): Windows paints by events, and the window stood there half drawn, its Play buttons
        # missing. The events may be a click too: _opening keeps the buttons off and looks for no game. A close
        # waits its turn while the files are made, and is seen just before the program runs: no game comes up
        # without its window.)
        from . import ravager
        self._opening = True
        self._start_state()
        self.status.set(PREPARING)
        self._name_game(bothgames.WOTR if ravager.is_wotr_dir(game_dir) else bothgames.SL)
        try:
            if not self._still_open():
                raise launch.Cancelled()
            self._game_dir, self._started = game_dir, time.time()
            launch.say(f"{time.strftime('%H:%M:%S')} The window is up; the game's files are next.")  # (loader.log: where a slow
            self.dosbox, problem = launch.launch(game_dir, "the Loader's window", build_only, self._going)  # start's time went)
            launch.say(f"{time.strftime('%H:%M:%S')} The game's files are ready and its program runs.")
        except (launch.LaunchError, OSError):
            if not self._still_open():  # (a box about it would stand there with no window)
                raise launch.Cancelled() from None
            raise
        finally:
            self._opening = False
            with contextlib.suppress(tk.TclError):  # (the window may be gone)
                self.banner.grab_release()
        return problem

    def _begin(self, game_dir: str, title: str) -> None:
        """_start, its questions answered: the game's files made and the game started."""
        try:
            problem = self._launch(game_dir)
        except launch.Cancelled:
            return
        except (launch.LaunchError, OSError) as e:  # (GameBusy among them: another Loader has the game)
            self._not_started()
            messagebox.showerror(title, str(e), parent=self.root)
            return
        except Exception:  # (a fault of the Loader's own: _failed's box)
            self._not_started()
            raise
        if problem:
            self.status.set("Starting the game without the dice log, because the log can't run with this copy of "
                            f"the game ({problem}).")
        else:
            self.status.set(gamereports.started_line(game_dir))
        self._append_dice([gamereports.started_line(game_dir)])
        self._tell_recovered(list(launch.RECOVERED))
        left_out = launch.left_out_line()
        if left_out:  # (a copy that couldn't be made: told, not silent)
            self._append_dice([left_out])
            messagebox.showwarning(title, left_out, parent=self.root)  # (DOSBox or Dark Sun Recompiled: which runs)
        self.next_try = time.monotonic() + RETRY_SECONDS
        self._start_state()
        # (last, and no fault of the start's: a font that can't be read said that the running game wasn't started, #1699)
        try:
            self.banner.use_game_font(art.GameArt.of(game_dir).font or self.art.font)
        except (OSError, ValueError) as e:
            self._append_dice([f"The title keeps its plain letters, because the Loader couldn't read the game's lettering ({e})."])

    def _not_started(self) -> None:
        self.status.set("Not connected: the game wasn't started.")
        self._release_game()  # (`launch` took the lock before the window: cmd_launch)
        self._start_state()

    def _start_first(self, game_dir: str) -> None:
        """The game `launch` opened this window for, started now that the window shows what is going on."""
        from . import ravager
        sequel = ravager.is_wotr_dir(game_dir)
        self._begin(game_dir, "Play Wake of the Ravager" if sequel else "Play Shattered Lands")
        if sequel:
            self._tell_ravager()

    def _tell_ravager(self) -> None:
        if self.dosbox is not None:
            self._append_dice([launch.RAVAGER_NO_LOG[0].upper() + launch.RAVAGER_NO_LOG[1:] + "."])

    def _tell_recovered(self, lines: List[str]) -> None:
        """What became of the saves of an area test that ended early (areatest.recover), and what else
        launch.RECOVERED has to say."""
        if lines:
            self._append_dice(lines)
            messagebox.showinfo("Dark Sun Obsidian Edition", "\n".join(lines), parent=self.root)

    def _dosbox_closed(self) -> None:
        """DOSBox started from here has closed: say how, in the log (an exit code a crash of
        DOSBox's own gives, such as C0000005h on Windows, is told apart from the game ending)."""
        if self.dosbox is None or self.dosbox.poll() is None:
            return
        pid, code, self.dosbox = self.dosbox.pid, self.dosbox.returncode, None
        building, self._building_other = self._building_other, False
        self._release_game()
        # (first of all, as its memory went with it: a line added to the log looks up the party's names there, and
        # that read's failure lost the closing's line and its crash report. DOSBox-X's memory file reads on: below)
        if self.guest is not None and self.guest.proc.pid == pid and not getattr(self.guest.proc, "by_file", False):
            self._disconnected(ProcessError("closed"))
        if following.ending(code, None, building) == following.BUILD_OTHER:
            self._build_other()  # (Build both: this game built, the other's turn; neither started)
            if self._window_up():  # (else closed as the other one's files were made)
                self._start_state()
            return
        if following.ending(code, None, building) == following.BUILT:
            self._append_dice([launch.built_line(self._game_dir)])
            self._start_state()
            self.root.deiconify()  # (Daaki: the Loader's window up, its Play buttons ready; no question)
            self.root.lift()
            self.root.focus_force()
            return
        self._append_dice([gamereports.closed_line(code)])
        note = gamereports.game_end_note()
        if following.ending(code, note, building) == following.CRASHED:
            self._crash_report(code, note)
        if self.guest is not None and getattr(self.guest.proc, "by_file", False):
            # (a game in DOSBox-X: its memory file reads on after it, unchanged, where a closed
            # process's memory can't be read at all: let go of it now, so nothing more is read
            # from what the game left behind, and the file goes at once)
            self._disconnected(ProcessError(f"{gamereports.engine_name()} has closed"))
        if self.guest is None:
            self.status.set(CLOSED)
        self._start_state()

    def _build_other(self) -> None:
        """Build both, chosen in Dark Sun Recompiled's build question: the game just started is built,
        and the other game's files are made and the program started on it to build only."""
        built = self._game_dir or launch.STARTED_DIR  # (`launch`'s game: started before this window)
        other = launch.other_game_dir(built) if built else None
        if other is None:
            self._append_dice(["Dark Sun Recompiled built one game. The other game's folder wasn't found. "
                               "Press that game's Play button and choose its folder."])
            return
        try:
            self._launch(other, build_only=True)
        except launch.Cancelled:
            return
        except (launch.LaunchError, OSError) as e:
            self._append_dice([f"The other game couldn't be built: {e}"])
            return
        self._building_other = True
        from . import ravager
        done, now = ("Wake of the Ravager", "Shattered Lands") if ravager.is_wotr_dir(built) else (
            "Shattered Lands", "Wake of the Ravager")
        self._append_dice([f"{done} is built. Dark Sun Recompiled is now building {now}, and its window shows how far "
                           "it is."])

    def _crash_report(self, code: int, note) -> None:
        """DOSBox crashed, or the game stopped with an error: save what is known of it in
        crash-logs (gamereports.crash_report), and say where in the log."""
        refused = list(self.guest.refused) if self.guest is not None else self._refused
        try:
            path = following.save_crash_report(code, note, launch.load_settings(), self._raw_dice, self._dialogue_text(),
                                               refused, self._game_dir, self._started)
        except OSError as e:
            self._append_dice([f"Couldn't save a crash report: {e}"])
            return
        lines = ["The game stopped with an error: " + note.splitlines()[-1]] if note and "\n" in note else []
        self._append_dice(lines + [f"A crash report is saved in {path}. Please send it with a description "
                                   "of what happened just before."])

    def _start_state(self) -> None:
        """"Play Shattered Lands" and "Play Wake of the Ravager" only while there's no game to attach to."""
        running = self._opening or self.guest is not None or (self.dosbox is not None and self.dosbox.poll() is None)
        for button in (self.start_button, self.ravager_button):
            button.state(["disabled"] if running else ["!disabled"])
        if not running:
            self._name_game()

    def _name_game(self, which: Optional[str] = None) -> None:
        """The window's title: with the game WHICH (bothgames.SL or WOTR) once it is known, being started or
        followed, else the Loader's own name alone. A layout of the player's own names its game."""
        if self.layout.raw.get("auto_locate"):
            name = f"Dark Sun: {bothgames.NAMES[which]}" if which else ""
        else:
            name = self.layout.game or "party viewer"
        title = f"{theme.NAME} {__version__}" + (f" - {name}" if name else "")
        if self.root.title() != title:  # (_tick comes here several times a second)
            self.root.title(title)

    def reload_layout(self) -> None:
        """The layout file again; while the sequel runs, made the sequel's before it replaces the one in use,
        so a file that can't be made the sequel's leaves the working layout as it was (#835)."""
        from . import ravlog
        try:
            loaded = Layout.load(self.layout.path)
            sequel = None
            if isinstance(self.dice, ravlog.RavDiceLog) and loaded.raw.get("auto_locate"):
                sequel = Layout(ravlog.window_layout(loaded.raw), loaded.path)
                sequel.sequel = True  # (not saved over Shattered Lands' file: save_layout)
        except (OSError, ValueError, KeyError, TypeError) as e:
            messagebox.showerror("Layout", f"Could not load {self.layout.path}:\n{e}", parent=self.root)
            return
        if sequel is not None:
            self.layout, self._sl_layout, self.ds = sequel, loaded, None
        else:  # (Shattered Lands', or a layout of the player's own: _layout_for_game leaves those alone)
            self.layout, self._sl_layout = loaded, None
            self._layout_for_game()
        self._apply_layout()

    def save_layout(self) -> None:
        if getattr(self.layout, "sequel", False):
            messagebox.showinfo("Layout", "The Loader made this layout from Shattered Lands' while Wake of the "
                                          "Ravager runs, so there is nothing to save.", parent=self.root)
            return
        try:
            self.layout.save()
        except OSError as e:  # (a folder that can't be written, or the file held elsewhere: said)
            messagebox.showerror("Layout", f"Could not save {self.layout.path}:\n{e}", parent=self.root)
            return
        messagebox.showinfo("Layout", f"Saved slots to {self.layout.path}", parent=self.root)

    def search_name(self) -> None:
        text = self.search_text.get().strip()
        if not text or not self.guest:
            return
        try:
            pattern = _query_bytes(text)
        except ValueError as e:
            messagebox.showerror("Search", str(e), parent=self.root)
            return
        try:
            data = self.guest.snapshot()
        except ProcessError as e:
            self._disconnected(e)
            return
        exact = text.lower().startswith("hex:")  # (bytes given: those bytes only, not their other case, #759)
        self.hits = self.guest.find(pattern, ignore_case=not exact, data=data)
        self.hit_list.delete(0, "end")
        for addr in self.hits[:MAX_HITS]:
            self.hit_list.insert("end", f"{addr:#010x}  {_printable(data[addr:addr + 40])}")
        if not self.hits:
            self.hit_list.insert("end", "No matches.")
        elif len(self.hits) > MAX_HITS:
            self.hit_list.insert("end", f"... {len(self.hits) - MAX_HITS} more")

    def assign_hit(self) -> None:
        sel = self.hit_list.curselection()
        if not sel or sel[0] >= min(len(self.hits), MAX_HITS):  # (past the list: its "... more" line)
            messagebox.showinfo("Assign", "Select a search hit first.", parent=self.root)
            return
        slot = int(self.assign_slot.get()) - 1
        base = self.hits[sel[0]] - (self.layout.name.offset or 0)
        if base < 0:  # (a hit before the name's offset: no record can start there; the slot kept, #736)
            messagebox.showinfo("Assign", "That hit can't be a name: its record would start before the "
                                "start of the game's memory. Pick another.", parent=self.root)
            return
        self.layout.clear_slot(slot)
        self.layout.name_record.slots[slot] = base
        if slot == 0:  # (the slots that follow slot 1 by the stride move with it: their links found again, #822)
            self.layout.clear_derived_links()
        self.link_records()
        self.hex_slot.current(slot)
        self.prev_hex.clear()
        self.changed_at.clear()

    def link_records(self) -> None:
        """Find linked records (e.g. character sheets) for every located slot."""
        if not self.guest:
            return
        try:
            data = self.guest.snapshot()
        except ProcessError as e:
            self._disconnected(e)
            return
        name = self.layout.name
        for slot, addr in enumerate(self.layout.name_record.addresses()):
            if addr is not None and name.display(data[addr:addr + (name.offset or 0) + name.length], 0):
                self.layout.link_slot(slot, data)

    def apply_stride(self) -> None:
        text = self.stride_text.get().strip()
        try:
            self.layout.name_record.stride = values.parse_int(text) if text else None
        except ValueError:
            messagebox.showerror("Stride", f"Not a number: {text}", parent=self.root)
            return
        self.layout.clear_derived_links()  # (the slots it places are other creatures now, #822)
        self.link_records()

    def on_hex_click(self, event) -> str:
        line, col = (int(x) for x in self.hex.index(f"@{event.x},{event.y}").split("."))
        column = (col - HEX_PREFIX) // 3
        i = (line - 1) * 16 + column
        if col < HEX_PREFIX or column >= 16 or i >= len(self.hex_data):
            return "break"
        if self.hex_shown_base is None:
            return "break"
        self.hex_picked = i
        self._decode_picked()
        self.hex.tag_remove("selected", "1.0", "end")
        self.hex.tag_add("selected", f"{line}.{HEX_PREFIX + column * 3}",
                         f"{line}.{HEX_PREFIX + column * 3 + 2}")
        return "break"

    def _decode_picked(self) -> None:
        """The clicked byte decoded against the base its row was read for (the slot or record just
        switched to is only read at the next refresh, Codex's #825), from the bytes now shown."""
        i, base = self.hex_picked, self.hex_shown_base
        if i is None or base is None or i >= len(self.hex_data):
            return
        offset = self.hex_start + i - base
        parts = [f"{t}={v}" for t in ("u8", "s8", "u16", "s16", "u32")
                 if (v := values.decode(self.hex_data, i, t)) is not None]
        self.inspect.set(f"offset {'-' if offset < 0 else '+'}{abs(offset):#x}: " + "  ".join(parts))

    def _forget_pick(self) -> None:
        self.hex_picked = None
        self.hex.tag_remove("selected", "1.0", "end")
        self.inspect.set("Click a byte to decode it.")

    # ---- refresh loop --------------------------------------------------------------

    def _disconnected(self, err: Exception) -> None:
        if self.guest is not None:
            self._refused = list(self.guest.refused)  # (for a crash report)
        self._drop_dice()
        self._drop_guest()
        self.ds = None
        self._release_game()
        self.status.set(f"Disconnected ({err}). Waiting for the game...")
        self.dice_status.set("Waiting for the game...")
        self.next_try = time.monotonic() + RETRY_SECONDS

    def _release_game(self) -> None:
        """The game's lock let go (launch.release_game) once this window neither runs a game nor
        follows one, so another Loader, or `play`, may have it."""
        running = self.dosbox is not None and self.dosbox.poll() is None
        if not running and not (self.dice is not None and self.dice.attached):
            launch.release_game()

    def _save_settings(self, changes: dict) -> bool:
        """CHANGES saved in settings.json; when it is held elsewhere (an antivirus, a backup), the
        status line says so rather than the choice being lost unseen. True if saved."""
        try:
            launch.update_settings(changes)
            return True
        except OSError as e:
            self.status.set(f"The Loader's settings could not be saved just now ({e}); choose again to retry.")
            return False

    def close(self) -> None:
        """Done with the dice log before closing: the game's last quest reading kept while the dice log
        still holds it (detach forgets it, #730), then the dice log lets go of the game (detach) and
        stops its thread, and the game's lock goes."""
        self._quests_keep_last()
        try:
            if self.dice:
                self.dice.detach()
                self.dice.close()
        except Exception:
            pass
        try:
            if not self.journal.close():
                messagebox.showwarning("The journal", "What is new in the Journal couldn't be written, and is lost.\n\n"
                                       "Look at the disk: is it full, or is the Journal folder read-only?", parent=self.root)
        except Exception:
            pass
        launch.release_game()
        self.root.destroy()
        # (the timed calls still waiting: a box or a start that was up when the window closed runs them yet, each an
        # "invalid command name" in the log)
        self.root.tk.eval("foreach call [after info] {after cancel $call}")

    def _again(self, wait: int, step: Callable[[], None]) -> None:
        """STEP once more in WAIT ms, unless the window closed in this one."""
        if self._window_up():
            self.root.after(wait, step)

    def _tick(self) -> None:
        if not self.guest and time.monotonic() >= self.next_try:
            self.reconnect(quiet=True)
        self._start_state()
        try:
            if self.guest:
                try:
                    self._auto_locate()
                    self._refresh_table()
                    self._refresh_hex()
                except ProcessError as e:
                    self._disconnected(e)
            self._sync_saves()
        except Exception as e:  # (anything else: said once, and the loop goes on)
            self._loop_error("the party table", e)
        finally:
            self._again(REFRESH_MS, self._tick)

    def _sync_saves(self) -> None:
        """Every few seconds, the game's saves copied under their names (namedsaves.py)."""
        made, not_copied = self._named_saves.look(
            lambda: launch.running_dir(False) or self._game_dir or launch.load_settings().get("game_dir"),
            self._wotr_saves_dir)
        if not_copied:
            self.status.set(not_copied)
        elif made:
            self.status.set("Save copied to Named saves: " + ", ".join(made))

    def _auto_locate(self) -> None:
        """For Shattered Lands, point the party slots at the game's own tables."""
        if not self.layout.raw.get("auto_locate"):
            return
        if self.ds is None:
            self.ds = game.find_data_segment(self.guest)
            if self.ds is None:
                return
        creature, sheet = self.layout.records.get("creature"), self.layout.records.get("sheet")
        records = game.party_records(self.guest, self.ds)
        if not any(c for c, _ in records):  # the game restarted or quit: find DS again
            self.ds = None
            for slot in range(self.layout.count):  # (and the party it had forgotten: empty slots shown, #740)
                if creature:
                    creature.slots[slot] = None
                if sheet:
                    sheet.slots[slot] = None
            return
        for slot, (c, s) in enumerate(records[:self.layout.count]):
            if creature:
                creature.slots[slot] = c
            if sheet:
                sheet.slots[slot] = s

    # ---- dice log ---------------------------------------------------------------

    def _dice_tick(self) -> None:
        try:
            self._dosbox_closed()
            lost = launch.keep_locks()
            if lost:
                self._append_dice([lost])
            self._watch_freeze()
            try:
                self._dice_step()
            except ProcessError as e:
                self._disconnected(e)
        except Exception as e:  # (anything else: said once, and the loop goes on)
            self._loop_error("the dice log", e)
        finally:
            self._again(DICE_MS, self._dice_tick)

    def _loop_error(self, what: str, err: Exception) -> None:
        """An error a refresh loop didn't expect: written to the dice log once for each kind (with
        where it came from, for a report), and the loop goes on."""
        import traceback
        from .dicelog import error_key
        key = (what,) + error_key(err)  # (by where, not its text: dicelog.error_key)
        seen = self.__dict__.setdefault("_loop_errors", set())
        if key in seen:
            return
        seen.add(key)
        where = traceback.extract_tb(err.__traceback__)[-1]
        try:
            self._append_dice([f"Loader error in {what}: {type(err).__name__}: {err} "
                               f"({os.path.basename(where.filename)}:{where.lineno}); it carries on"])
        except Exception:
            pass

    _unguarded = 0  # (the game that it was said of that no folder's lock guards its saves)

    def _dice_step(self) -> None:
        if not self.guest:
            return
        from . import ravlog
        now = time.monotonic()
        if self.dice is None or not self.dice.attached:
            if now < self.next_try:
                return
            self.next_try = now + RETRY_SECONDS
            if self.dice is None:
                try:  # (strictly: the pockets tried, as saved; one held elsewhere read again later)
                    saved, known = launch.load_settings(strict=True), True
                except launch.SettingsUnreadable:
                    saved, known = {}, False
                self.dice = ravlog.make(self.guest)  # (Wake of the Ravager's when its helper is loaded)
                self._layout_for_game()
                following.prepare(self.dice, saved, known)  # (the panel's size and state as saved; then the tab's own)
                self.dice.monster_info = self.monster_info.get()
                self.dice.arena_ring = self.content_vars[launch.NEW_ITEMS].get()
                self.dice.starting_gear = self.starting_gear.get()
                self.dice.combat_log_level = self.combat_log_level.get()
                self.dice.set_floating_text(self.floating_text.get())
                self.dice.journal = self.journal if self.keep_journal.get() else None
                self.dice.game_dir = launch.find_game_dir()
                self.dice.ring_mode = self.ring_mode.get()
                self.dice.hit_chance = self.hit_chance.get()
                self.dice.hit_hover = self.hit_hover.get()
                self.dice.aoo_count = self.aoo_count.get()
                self.dice.night_tint = self.night_tint.get()
                self.dice.move_back = self.move_back.get()
                self.dice.strong_spells = self.strong_spells.get()
                self.dice.deaths.on = self.death_rules.get()
                self.dice.species.on = self.species_enemy.get()
                self.dice.proficient.on = self.proficiencies.get()
                self.dice.quicksave.keys = self.quick_save.get()
                self.dice.quicksave.auto = self.autosave.get()
                self.dice.vulture_on = self.content_vars["vulture"].get()
                self.dice.defiler_scrolls = self.content_vars["defiler_scrolls"].get()
                self.dice.set_rules(self._rules())
            try:  # (one Loader at a time follows the game: two would both make its changes)
                launch.hold_game("the Loader's window")
                lost = folderlock.follow(self.guest.proc.pid, "the Loader's window")
            except launch.GameBusy as e:
                self.dice_status.set(str(e))
                self._release_game()
                return
            if lost and self._unguarded != self.guest.proc.pid:  # (once for each game: asked again until it attaches)
                self._unguarded = self.guest.proc.pid
                self._append_dice([lost])
            attached, said = following.try_attach(self.dice)
            self.dice_status.set(said)
            if attached and self.dice.attached:  # (a game this window didn't start is known only now)
                self._name_game(bothgames.WOTR if isinstance(self.dice, ravlog.RavDiceLog) else bothgames.SL)
            if not attached:
                if following.other_games(self.guest, self.dice):
                    self.dice.close()
                    self.dice = None  # (the other game's helper: made afresh for it at the next try)
                self._release_game()  # (nothing followed: the lock not kept from `play` meanwhile; taken again next try)
            return
        if now >= self.next_try:  # every couple of seconds: has the game restarted?
            self.next_try = now + RETRY_SECONDS
            if following.restarted(self.dice, self._quests_keep_last):  # (its last quest reading kept too)
                self.dice_status.set("The game restarted; attaching again...")
                return
        lines = self.dice.lines(self.show_all.get())
        if lines:
            self._append_dice(lines)
        if self.dice.combat_log_level != self.combat_log_level.get():  # (the panel's level chip)
            self.combat_log_level.set(self.dice.combat_log_level)
        self.round_line.set(self._round_text())
        # (names worked out from conversations kept, and shown on earlier lines; the pockets tried
        # kept; a save the file refused tried again next pass)
        learned, failed = self.dice.save_learned(launch.add_learned_speakers, launch.set_pickpocketed,
                                                 lambda: launch.pickpocketed(tries=1))
        for portrait in learned:
            self._rename_portrait(portrait)
        if failed and not self._learned_unsaved:
            self.status.set("The Loader's settings could not be saved just now; it will try again.")
        self._learned_unsaved = failed
        talk = self.dice.take_dialogue()
        if talk:
            self._append_dialogue(talk)
        self._journal_tick()

    def _round_text(self) -> str:
        """The round in progress, in initiative order: who acts now, who is still to come."""
        try:
            status = self.dice.round_status()
        except (struct.error, IndexError, ValueError, OSError):
            return ""
        if not status:
            return ""
        def names(rows):
            return ", ".join(f"{name} {score}" for name, score in rows)
        parts = [f"Round {status['round']}." if status["round"] else "This round."]
        if status["now"]:
            parts.append(f"Now: {status['now'][0]} ({status['now'][1]}).")
        parts.append(f"Still to act: {names(status['next'])}." if status["next"] else "No one else to act.")
        if status["done"]:
            parts.append(f"Done: {names(status['done'])}.")
        if status["down"]:
            parts.append(f"Down: {names(status['down'])}.")
        return " ".join(parts)

    def _wide_engine(self) -> bool:
        """Whether the next start is on Dark Sun Recompiled with its wide view (16:9 windows)."""
        settings = launch.load_settings()
        return launch.recompiled_now(settings) is not None and launch.recompiled_wide(settings=settings)

    def _window_choices(self) -> Dict[str, object]:
        """The Game window list: DOSBox's 4:3 sizes (a `window_scale`), or, on Dark Sun Recompiled
        with its wide view, the 16:9 ones (WxH) that fit on this screen; and Full screen (None)."""
        if not self._wide_engine():
            return dict(WINDOW_CHOICES)
        width, height = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        sizes = [s for s in launch.WIDE_SIZES if s[0] <= width and s[1] <= height] or list(launch.WIDE_SIZES[:1])
        choices: Dict[str, object] = {f"Wide ({w}x{h})": (w, h) for w, h in sizes}
        choices["Full screen"] = None
        return choices

    def _window_label(self, settings: dict) -> str:
        """The list's line for the window the settings ask of the next start's engine."""
        choices = self._window_choices()
        if settings.get("fullscreen"):
            return "Full screen"
        if self._wide_engine():  # (a size larger than this screen: the default, else the largest that fits)
            wanted = launch.wide_size(settings)
            fallback = next((label for label, v in choices.items() if v == launch.DEFAULT_WIDE), list(choices)[-2])
        else:
            wanted, fallback = settings.get("window_scale", launch.DEFAULT_SCALE), "Triple (960x720)"
        return next((label for label, v in choices.items() if v == wanted), fallback)

    def _every_window_choice(self) -> Dict[str, object]:
        """Every line the Game window list can show, for either engine."""
        choices: Dict[str, object] = dict(WINDOW_CHOICES)
        choices.update({f"Wide ({w}x{h})": (w, h) for w, h in launch.WIDE_SIZES})
        return choices

    def _refresh_window_choices(self) -> None:
        """The list made again for the next start's engine (DOSBox's 4:3 sizes or Recompiled's 16:9)."""
        self.window_box.configure(values=list(self._window_choices()))
        self.window_choice.set(self._window_label(launch.load_settings()))

    def _window_chosen(self, _event=None) -> None:
        """Remember the game window's size; it applies the next time the game is started. The line
        is read as the list shows it (DOSBox's 4:3 lines and Recompiled's 16:9 ones never share a
        label): the list made again as the click came may be the other engine's, if settings.json
        was held for a moment, and its missing line must not read as Full screen (#805)."""
        label = self.window_choice.get()
        size = self._window_choices().get(label, _NO_SUCH)
        if size is _NO_SUCH:
            size = self._every_window_choice().get(label, _NO_SUCH)
        if size is _NO_SUCH:
            self.status.set("Game window: not saved, because that line isn't in the list. Choose again.")
            return
        if size is None:
            changes = {"fullscreen": True}
        elif isinstance(size, tuple):
            changes = {"fullscreen": False, launch.WIDE_SETTING: f"{size[0]}x{size[1]}"}
        else:
            changes = {"fullscreen": False, "window_scale": size}
        if self._save_settings(changes):
            plain = (" The picture is plain in a Single window."
                     if size == 1 and self.picture.get() != launch.PLAIN else "")
            if isinstance(size, tuple) or (size is None and self._wide_engine()):
                keys = "on Dark Sun Recompiled, F11 or Alt+Enter switches"
            elif self.engine.get() == dosboxx.DOSBOX_X:
                keys = "in DOSBox-X, F12 with F, or F11 with F on Windows, switches"
            else:
                keys = "Alt+Enter switches"
            self.status.set(f"Game window: {self.window_choice.get()}, from the next start "
                            f"({keys} full screen while playing).{plain}")

    def _speed_value(self):
        """The game's speed as settings.json keeps it."""
        value = self.game_speed.get()
        return value if value == launch.GOG_SPEED else int(value)

    def _speed_chosen(self) -> None:
        """Remember the game's speed; it applies the next time the game is started."""
        if self._save_settings({"cycles": self._speed_value()}):
            self.status.set("Game speed: from the next start.")

    def _picture_chosen(self) -> None:
        """Remember the picture; it applies the next time the game is started. In a Single window
        there is only the plain one, and the status line says so."""
        self._options_changed()
        if self._options_shown.get("picture") != self.picture.get():
            return  # (not saved: the status line says why)
        if self.picture.get() != launch.PLAIN and WINDOW_CHOICES.get(self.window_choice.get()) == 1:
            self.status.set("Picture: remembered, but you won't see it in a Single game window, which is always "
                            "plain. Pick a larger Game window or Full screen.")
        else:
            self.status.set("Picture: from the next start.")

    def _midi_value(self) -> Optional[midiout.Device]:
        """The music device the box shows; None when what was typed is no device."""
        text = self.midi_device.get()  # (a field elsewhere: what was typed, read whole, #1143)
        return midiout.parse(text) if self.midi_names is None else midiout.from_label(text)

    def _show_midi(self, device: midiout.Device) -> None:
        """DEVICE in the music device's box (a list of names on Windows, a field elsewhere)."""
        if self.midi_names is None:
            self.midi_device.set("" if device == midiout.DEFAULT else str(device))
        else:
            self.midi_box.configure(values=midiout.labels(self.midi_names, device))
            self.midi_device.set(midiout.label(device, self.midi_names))

    def _midi_chosen(self) -> None:
        """Remember the music device; it applies the next time the game is started. Something
        typed that is no device is not kept: the box goes back to the one remembered."""
        device = self._midi_value()
        if device is None:
            self._show_midi(self._options_shown.get(midiout.SETTING, midiout.DEFAULT))
            self.status.set("Music device: a number (0 is Windows' first device), an ALSA port such as 128:0, "
                            "or empty for the default.")
            return
        if device != self._options_shown.get(midiout.SETTING):
            self._options_changed()
            if self._options_shown.get(midiout.SETTING) != device:
                return  # (not saved: the status line says why and how to retry, #801)
            self.soundfont_status.set(self._soundfont_line())
            self.status.set("Music device: from the next start.")

    def _option_values(self) -> dict:
        """Every switch of the Options tab as the tab shows it: {settings key: value}."""
        values = {"monster_info": self.monster_info.get(), "floating_text": self.floating_text.get(),
                  "combat_log_level": self.combat_log_level.get(), "starting_gear": self.starting_gear.get(),
                  "rings": self.ring_mode.get(), "steady_pace": self.steady_pace.get(),
                  "hit_chance": self.hit_chance.get(), "hit_hover": self.hit_hover.get(), AOO_COUNT: self.aoo_count.get(), "night_tint": self.night_tint.get(), "move_back": self.move_back.get(),
                  enemyspells.SETTING: self.strong_spells.get(), deathrules.SETTING: self.death_rules.get(),
                  speciesenemy.SETTING: self.species_enemy.get(),
                  proficiencies.SETTING: self.proficiencies.get(),
                  "quick_save": self.quick_save.get(),
                  "autosave": self.autosave.get(), "picture": self.picture.get(), "sl_interface": self.sl_interface.get(),
                  dosboxx.SETTING: self.engine.get(),
                  launch.WIDE_VIEW_SETTING: self.recompiled_wide.get(), launch.GLIDE_SETTING: self.recompiled_glide.get(),
                  launch.LIGHT_SETTING: self.recompiled_light.get(), launch.LIFT_SETTING: self.recompiled_lift.get(),
                  launch.RICH_SETTING: self.recompiled_rich.get(), launch.SUN_SETTING: self.recompiled_sun.get(),
                  launch.RELIEF_SETTING: self.recompiled_relief.get(), launch.HD2D_SETTING: self.recompiled_hd2d.get(),
                  launch.STEREO_SETTING: self.recompiled_stereo.get(), launch.ECHO_SETTING: self.recompiled_echo.get(),
                  launch.ZOOM_SETTING: ZOOM_CHOICES.get(self.recompiled_zoom.get(), ""),
                  launch.RIM_SETTING: RIM_CHOICES.get(self.recompiled_rim.get(), ""),
                  launch.FPS_SETTING: self.recompiled_fps.get(), launch.FULL_LOG_SETTING: self.recompiled_full_log.get(),
                  newrelease.SETTING: self.tell_new_release.get()}
        device = self._midi_value()  # (something typed that is no device: the one remembered stays)
        values[midiout.SETTING] = getattr(self, "_options_shown", {}).get(
            midiout.SETTING, midiout.DEFAULT) if device is None else device
        values.update({key: var.get() for key, var in self.content_vars.items()})
        values.update({key: var.get() for key, var in self.rule_vars.items()})
        return values

    def _options_changed(self, every: bool = False, retry: str = "change one again") -> bool:
        """A switch on the Options tab changed: saved, and the log told. Only the switches changed
        since the tab was read or last saved are written (EVERY: all of them, for Restore defaults),
        so a tab that had to show the defaults (settings.json held elsewhere as it opened) never
        puts them over the player's other choices. EVERY writes the game's speed too, in the same
        write. False (and the status line says so, and to RETRY) if it couldn't be saved."""
        values = self._option_values()
        shown = getattr(self, "_options_shown", {})
        changes = values if every else {key: value for key, value in values.items()
                                        if key not in shown or shown[key] != value}
        if every:  # (Restore defaults: no engine chosen, so DOSBox-X when one is found, as for a new player)
            changes = {key: value for key, value in changes.items() if key != dosboxx.SETTING}
            changes["cycles"] = self._speed_value()

        def change(settings):
            for old in ("turn_popups", "turn_popups_level", "turn_popups_detail"):  # (the turn pop-up, gone)
                settings.pop(old, None)
            settings.update(changes)
            if launch.FPS_SETTING in changes:
                settings[launch.FPS_SINCE] = int(time.time())
            if every or settings.get(dosboxx.SETTING) == RECOMPILED_ENGINE:  # (Recompiled: no DOSBox chosen)
                settings.pop(dosboxx.SETTING, None)
        try:
            settings = launch.change_settings(change)  # (one step, against another Loader too: #837)
        except OSError as e:  # (settings.json held elsewhere: kept as it was, not saved over)
            self.status.set(f"The options could not be saved just now ({e}); {retry} to retry.")
            return False
        self._options_shown = values
        if self.dice is not None:
            self.dice._settings = settings  # (the item reports' switches, as now)
            self.dice.set_monster_info(self.monster_info.get())
            self.dice.arena_ring = self.content_vars[launch.NEW_ITEMS].get()
            self.dice.starting_gear = self.starting_gear.get()
            self.dice.combat_log_level = self.combat_log_level.get()
            self.dice.set_floating_text(self.floating_text.get())
            self.dice.ring_mode = self.ring_mode.get()
            self.dice.hit_chance = self.hit_chance.get()
            self.dice.hit_hover = self.hit_hover.get()
            self.dice.aoo_count = self.aoo_count.get()
            self.dice.night_tint = self.night_tint.get()
            self.dice.move_back = self.move_back.get()
            self.dice.strong_spells = self.strong_spells.get()
            self.dice.deaths.on = self.death_rules.get()
            self.dice.species.on = self.species_enemy.get()
            self.dice.proficient.on = self.proficiencies.get()
            self.dice.quicksave.keys = self.quick_save.get()
            self.dice.quicksave.auto = self.autosave.get()
            self.dice.vulture_on = self.content_vars["vulture"].get()
            self.dice.defiler_scrolls = self.content_vars["defiler_scrolls"].get()
            self.dice.set_rules(self._rules())
        return True

    def _new_release_switched(self) -> None:
        self._options_changed()
        if self.tell_new_release.get():
            self.new_release.ask({newrelease.SETTING: True, **launch.load_settings()})
        else:
            self.new_release.hide()

    def _stop_new_release(self) -> None:
        """The line's Stop telling me: the switch off, and where to turn it on again."""
        self.tell_new_release.set(False)
        if self._options_changed(retry="choose it again on the Options tab"):
            self.status.set("You won't be told of new versions. The Options tab, under What runs the game, turns it on again.")

    def _rules(self) -> int:
        return game.rules_from_settings({key: var.get() for key, var in self.rule_vars.items()})

    def _speaker_clicked(self, event) -> None:
        tags = self.journal_text.tag_names(f"@{event.x},{event.y}")
        portrait = next((int(t.split()[1]) for t in tags if t.startswith("portrait ")), None)
        self.name_speaker(portrait)

    def name_speaker(self, portrait: Optional[int]) -> None:
        """Ask for a name for a dialogue portrait, remember it, and show it on every line from it."""
        from tkinter import simpledialog
        if portrait is None or self.dice is None:
            messagebox.showinfo("Name speaker", "No one with a portrait has spoken yet.", parent=self.root)
            return
        shown = self.dice.speaker(portrait, self.dice.area())
        name = simpledialog.askstring(
            "Name speaker", f"Name for the speaker shown as \"{shown}\" (portrait {portrait}).\n"
            "Leave it empty to go back to the default.", initialvalue=self.dice.speaker_names.get(portrait, ""),
            parent=self.root)
        if name is None:
            return
        name = " ".join(name.split())
        try:
            launch.set_speaker_name(portrait, name)
        except OSError as e:  # (settings.json held a moment: an antivirus, a backup)
            self.status.set(f"The name could not be saved just now ({e}); name the speaker again to retry.")
            return
        if name:
            self.dice.speaker_names[portrait] = name
        else:
            self.dice.speaker_names.pop(portrait, None)
        self._speaker_renamed(portrait)

    def _speaker_renamed(self, portrait: int) -> None:
        """A speaker named anew: the Dialogue tab's lines take the name, and the Journal (and Quests) are drawn
        again, where they were, so no line there keeps the old name."""
        self._rename_portrait(portrait)
        if getattr(self, "journal_text", None) is not None:
            self._journal_drawn = (-1, None, None)
            quests_shown = self.journal_kind.get() == JOURNAL_QUESTS  # (Quests: always where it was, #726)
            self._journal_tick(keep_place=quests_shown or not self._following.get(self.journal_text, True))

    # ---- the journal (journal.py) ------------------------------------------------

    def _build_journal(self, tabs: ttk.Notebook, settings: dict) -> None:
        """The Journal tab: the game's journal (what was said, the replies chosen, rewards and
        messages, under each day and area), kept on disk and following the game's saves."""
        self.journal = journal.Journal()
        self._journal_drawn = (-1, None, None)  # (journal.changed, the kinds shown, the words wanted) as drawn
        self._journal_place = (None, None)  # the day and region of the last entry drawn
        self._quests_kept = (None, None, 0.0)  # the quests' reading last written: ((its game, the head), the reading, when)
        page = ttk.Frame(tabs, padding=6)
        tabs.add(page, text="Journal", underline=0)
        self.journal_head = head = theme.LogHead(page, "Find and filters")
        head.pack(fill="x")
        row = head.add(theme.Flow(head.inner))
        self.keep_journal = tk.BooleanVar(value=settings.get("journal", True) is not False)
        row.add(ttk.Checkbutton(row, text="Keep a journal", variable=self.keep_journal,
                                command=self._journal_switched))
        # the game shows only a face; the player can name it (right-click a name, or this button
        # for the latest speaker), and the name sticks for every line from that portrait
        row.add(ttk.Button(row, text="Name speaker...", command=lambda: self.name_speaker(self._last_portrait)), right=True)
        row.add(ttk.Button(row, text="Open the folder", command=self._open_journal_folder))
        row.add(ttk.Button(row, text="Save...", command=lambda: self.save_text(self.journal_text, "journal")))
        choose = head.add(theme.Flow(head.inner))
        pick = choose.add(ttk.Frame(choose))
        ttk.Label(pick, text="Show:").pack(side="left")
        self.journal_kind = tk.StringVar(value=JOURNAL_SHOWS[0][0])
        kinds = ttk.Combobox(pick, textvariable=self.journal_kind, state="readonly", width=22,
                             values=[label for label, _ in JOURNAL_SHOWS] + [JOURNAL_QUESTS])
        kinds.pack(side="left", padx=(4, 0))
        kinds.bind("<<ComboboxSelected>>", lambda _e: self._journal_tick())
        pick = choose.add(ttk.Frame(choose), 12, fill=True)
        ttk.Label(pick, text="Only entries with:").pack(side="left")
        self.journal_wanted = tk.StringVar()
        ttk.Entry(pick, textvariable=self.journal_wanted, width=8).pack(side="left", padx=(4, 0), fill="x", expand=True)
        self.journal_wanted.trace_add("write", lambda *_a: self._journal_tick())
        self.journal_count = tk.StringVar()
        choose.add(ttk.Label(choose, textvariable=self.journal_count), 8)
        find = head.add(theme.Flow(head.inner))
        box = ttk.Frame(page)
        box.pack(fill="both", expand=True, pady=(6, 0))
        self.journal_text = tk.Text(box, wrap="word", height=20, font="TkTextFont")
        theme.style_text(self.journal_text)
        self.journal_text.configure(foreground=theme.AMBER)
        scroll = ttk.Scrollbar(box, command=self.journal_text.yview)
        self.journal_text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.journal_text.pack(side="left", fill="both", expand=True)
        self._follow_end(self.journal_text, scroll)
        self.journal_text.tag_configure("day", font=theme.fonts()[1], foreground=theme.SAND)
        self.journal_text.tag_configure("speaker", font=theme.fonts()[1], foreground=theme.YELLOW)
        self.journal_text.tag_configure("reply", foreground=theme.PALE)
        self.journal_text.tag_configure("chosen", foreground=theme.GREEN)
        self.journal_text.tag_configure("reward", foreground=theme.GREEN)
        self.journal_text.tag_configure("message", foreground=theme.PALE)
        self.journal_text.tag_configure("note", foreground=theme.PALE)
        self.journal_text.tag_bind("speaker", "<Button-3>", self._speaker_clicked)
        self._find_bar(find, self.journal_text, page)
        self._journal_tick()

    def _journal_switched(self) -> None:
        on = self.keep_journal.get()
        if self._save_settings({"journal": on}):
            self.status.set("The journal is kept from now on." if on else
                            "The journal is off. The entries it already has stay.")
        if self.dice is not None:
            self.dice.journal = self.journal if on else None
            if on:
                self.journal.reset()

    def _open_journal_folder(self) -> None:
        try:
            os.makedirs(journal.FOLDER, exist_ok=True)
            if sys.platform == "win32":
                os.startfile(journal.FOLDER)  # type: ignore[attr-defined]
            else:
                subprocess.Popen(["xdg-open", journal.FOLDER])
        except OSError as e:
            messagebox.showerror("The journal", f"Its folder could not be opened:\n{e}", parent=self.root)

    def _journal_speaker(self, entry) -> str:
        return self._journal_named(entry)

    def _journal_names(self, entries) -> None:
        """Who says each of ENTRIES, the journal's (a line can need the ones round it to tell)."""
        self._journal_named = journal.names(entries, self.dice)

    def _journal_renamed(self, entries, added) -> bool:
        """The names worked out again with ADDED, the newest of ENTRIES: True when an entry shown before has another
        name now. Only a line under a face its words tell apart can: it takes its name from the next line too."""
        before, new = getattr(self, "_journal_named", None), {id(entry) for entry in added}
        self._journal_names(entries)
        return before is not None and any(before(entry) != self._journal_speaker(entry) for entry in entries
                                          if entry.portrait and id(entry) not in new and speakers.told_apart(entry.portrait))

    def _journal_tick(self, keep_place: bool = False) -> None:
        """The Journal tab kept up: new entries added at its end; drawn again when the game's
        journal became another (a save loaded) or what to show was changed. KEEP_PLACE: drawn
        again only for entries added at the end, so a reader scrolled up stays where they were
        (#717)."""
        kinds = dict(JOURNAL_SHOWS).get(self.journal_kind.get())
        wanted = self.journal_wanted.get().strip()
        text = self.journal_text
        self._quests_keep()
        if self.journal_kind.get() == JOURNAL_QUESTS:
            self.journal.take_added()
            reading, note, game = self._quests_reading()
            made, open_, finished = quests.rows(reading, quests.rewards_of(self.journal.shown()), wanted, note, game)
            state = ("quests", made)
            if state != self._journal_drawn:
                self._journal_drawn = state
                top = text.index("@0,0") if keep_place else None
                text.delete("1.0", "end")
                for kind, line in made:
                    text.insert("end", line + "\n", () if kind in ("gap", "text") else (kind,))
                self.journal_count.set(quests.count_text(open_, finished))
                if top is not None:
                    text.yview(top)
                else:
                    text.see("1.0")
            return
        kept = getattr(self, "keep_journal", None) is None or self.keep_journal.get()  # (no switch: a bare test window)
        state = (self.journal.changed if kept else ("session", self._session_said), self.journal_kind.get(), wanted)
        if state != self._journal_drawn:
            self._journal_drawn = state
            self.journal.take_added()
            # (not kept: what was said since the Loader started, as the Dialogue tab showed it before #1002)
            entries = self.journal.shown() if kept else list(self._session_talk)
            self._journal_names(entries)
            shown = journal.chosen(entries, kinds, wanted, self._journal_speaker)
            top = text.index("@0,0") if keep_place else None
            text.delete("1.0", "end")
            self._journal_place = (None, None)
            if not kept:
                text.insert("end", JOURNAL_NOT_KEPT + "\n\n", "note")
            self._journal_insert(shown)
            total = sum(1 for e in entries if e.kind != journal.CHOSEN)
            some = sum(1 for e in shown if e.kind != journal.CHOSEN)
            self.journal_count.set(f"{some} of {total}" if (kinds is not None or wanted) else
                                   (f"{total} entr{'y' if total == 1 else 'ies'}" if total else "Nothing yet"))
            if top is not None:
                text.yview(top)
            else:
                text.see("end")
            return
        added = self.journal.take_added()
        if not added or not kept:
            return
        if kinds is not None or wanted:  # (a choice of entries: looked at whole, a reply with its talk)
            self._journal_drawn = (-1, None, None)
            self._journal_tick(keep_place=not self._following.get(text, True))
            return
        entries = self.journal.shown()
        if self._journal_renamed(entries, added):  # (a line just told whose talk the ones before it are)
            self._journal_drawn = (-1, None, None)
            self._journal_tick(keep_place=not self._following.get(text, True))
            return
        self._journal_insert(added)
        total = sum(1 for e in self.journal.shown() if e.kind != journal.CHOSEN)
        self.journal_count.set(f"{total} entr{'y' if total == 1 else 'ies'}")
        if self._following.get(text, True):
            text.see("end")

    def _quests_live(self):
        """The game's flags and numbers as the dice log last read them (quests.State), or None
        with no game attached or before its first reading."""
        dice = self.dice
        return dice.quest_state if dice is not None and dice.attached else None

    def _quests_reading(self):
        """(the reading the quests are shown from, a note for the top of the list, whose quests:
        quests.table's game): the game's own while it runs; without it the last one written
        (quests.save_snapshot), if the journal shown is the one it was made in (its head is an
        entry of the chain shown, or both are empty), with its own game's quests whatever layout
        the Loader has now; else none, and only the journal's own rewards tell of quests."""
        live = self._quests_live()
        if live is not None:
            return live, "", None
        kept = quests.load_snapshot(quests.snapshot_path(self.journal.path))
        if kept is not None:
            head, reading, game = kept
            shown = self.journal.shown()
            if head in {entry.id for entry in shown} or (head == 0 and not shown):
                return reading, QUESTS_AS_READ if game else QUESTS_AS_READ_OLD, game
        return None, QUESTS_UNREAD, None

    def _quests_keep_last(self) -> None:
        """The game's last reading written now, before the dice log lets go of it (detach forgets it):
        at a close (#730), a reconnect (#734) and a game that restarts in the same DOSBox. Never
        stops the letting go."""
        try:
            self._quests_keep(now=True)
        except Exception:
            pass

    def _quests_keep(self, now: bool = False) -> None:
        """The game's reading written for the next time the Loader runs without the game (with
        the journal's head it was made at), when it changed, every few seconds at most."""
        live, head = self._quests_live(), self.journal.head
        if live is None or head is None:
            return
        kept_at, kept, at = self._quests_kept  # (kept_at: the game and the head it was written at)
        clock, here = time.monotonic(), (quests.GAME, head)
        if (here, live) == (kept_at, kept) or (not now and kept is not None and clock - at < QUESTS_KEPT_EVERY):
            return
        if quests.save_snapshot(quests.snapshot_path(self.journal.path), head, live):
            self._quests_kept = (here, live, clock)  # (the game too: the same flags mean other quests in the other, #741)

    def _journal_insert(self, entries) -> None:
        """ENTRIES added at the Journal tab's end, each talk with its speaker's portrait as the game's
        dialogue window shows it, and the name tagged with the portrait (right-click to name it)."""
        text = self.journal_text
        for entry in entries:
            made = journal.rows([entry], self._journal_speaker, self._journal_place)
            if journal.place(entry) != (None, None):
                self._journal_place = journal.place(entry)
            if made and made[0][0] == "chosen" and text.get("end-2c", "end-1c") == "\n" and text.index("end-1c") != "1.0":
                text.delete("end-2c")  # (an answer to the replies above: into the gap under them)
            for kind, line in made:
                if kind == "speaker" and entry.portrait and line != speakers.NARRATION:
                    image = self._portrait_image(entry.portrait)
                    if image is not None:
                        text.image_create("end", image=image, padx=2, pady=4, align="center")
                        text.insert("end", " ")
                    text.insert("end", line + "\n", ("speaker", f"portrait {entry.portrait}"))
                    continue
                text.insert("end", line + "\n", () if kind in ("gap", "text") else (kind,))

    def _portrait_image(self, portrait: int) -> Optional[tk.PhotoImage]:
        """The game's portrait, twice its size (more at larger text sizes), or None without the game's art."""
        game_art = getattr(self, "art", None)  # (none in a bare test window)
        if game_art is None:
            return None
        sequel = portrait >= speakers.RAV_PORTRAITS  # (the sequel's faces, 72 by 72 framed: SL's are 32 by 32)
        size = max(1, round(theme.scale())) if sequel else max(2, round(2 * theme.scale()))
        image = self._images.get((portrait, size))
        if image is None:
            if sequel:
                from . import wotrart
                face = art.sequel_portrait(wotrart.find_resources(launch.find_game_dir()),
                                           portrait - speakers.RAV_PORTRAITS)
            else:
                face = game_art.portrait(portrait)
            if not face:
                return None
            image = self._images[(portrait, size)] = art.photo(self.root, face, size, background=theme.DEEP)
        return image

    def _rename_portrait(self, portrait: int) -> None:
        """Show a portrait's current name on every line of the Journal tab already shown from it."""
        text, tag = self.journal_text, f"portrait {portrait}"
        ranges = text.tag_ranges(tag)
        for start, end in reversed(list(zip(ranges[0::2], ranges[1::2]))):
            text.delete(start, end)
            text.insert(start, self.dice.speaker(portrait) + "\n", ("speaker", tag))

    def _append_dialogue(self, entries) -> None:
        """What the game just said (DialogueEntry), kept for this session: the reports' dialogue, Name
        speaker's latest portrait, and the Journal tab while the journal isn't kept."""
        self._session_said += len(entries)
        for entry in entries:
            if entry.chosen:
                self._session_talk.append(journal.Entry(kind=journal.CHOSEN, text=entry.chosen, game=quests.GAME))
                continue
            if entry.portrait:
                self._last_portrait = entry.portrait
            self._session_talk.append(journal.Entry(
                kind=journal.TALK, portrait=entry.portrait, text=entry.text, replies=entry.replies,
                title=entry.title, game=quests.GAME,
                region=self.dice.area(),
                speaker=self.dice.speaker(entry.portrait, self.dice.area(), entry) if entry.portrait is not None else ""))

    def _dialogue_text(self) -> str:
        """What was said since the Loader started, as text, for the freeze and crash reports."""
        return journal.text_of(self._session_talk, journal.names(self._session_talk, self.dice)) if self._session_talk else ""

    def _find_bar(self, row: theme.Flow, text: tk.Text, tab: ttk.Frame) -> None:
        """A find box over a log: every match (any case) marked, Enter or Next to the next one,
        Shift+Enter or Previous back (round the end), Escape to clear; the log stops following
        its newest line while a match is shown, so new lines don't take it away. Hidden lines
        (details turned off) aren't searched."""
        wanted = tk.StringVar()
        where = tk.StringVar()
        name = row.add(ttk.Frame(row))
        ttk.Label(name, text="Find (Ctrl+F):").pack(side="left")
        entry = ttk.Entry(name, textvariable=wanted, width=16)
        entry.pack(side="left", padx=(4, 0))
        self._finds[tab] = entry
        text.tag_configure("found", background=theme.SAND, foreground=theme.SHADOW)
        text.tag_configure("found_now", background=theme.AMBER, foreground=theme.SHADOW)
        shown = {"at": None}  # (a match shown: its place kept by the mark)
        mark = "find_now"  # (a mark moves with its text when the dice log trims lines above it, #722)

        def matches() -> List[Tuple[str, str]]:
            text.tag_remove("found", "1.0", "end")
            text.tag_remove("found_now", "1.0", "end")
            pattern = wanted.get()
            if not pattern:
                return []
            out, start, length = [], "1.0", tk.IntVar()
            while True:
                at = text.search(pattern, start, stopindex="end", nocase=True, count=length)
                if not at or length.get() == 0:
                    return out
                end = f"{at}+{length.get()}c"
                out.append((at, end))
                text.tag_add("found", at, end)
                start = end

        def go(step: int) -> None:
            if shown["at"] and not text.tag_ranges("found_now"):  # (the match shown trimmed away with its
                shown["at"] = None                                # row: start again from the first left, #725)
            found = matches()
            if not found:
                shown["at"] = None
                where.set("no match" if wanted.get() else "")
                return
            starts = [text.index(a) for a, _ in found]
            last = text.index(mark) if shown["at"] else None
            if last is None:  # (a new search: Next from the top, Previous from the bottom)
                k = 0 if step > 0 else len(found) - 1
            else:
                after = [i for i, a in enumerate(starts) if text.compare(a, ">" if step > 0 else "<", last)]
                k = (after[0] if step > 0 else after[-1]) if after else (0 if step > 0 else len(found) - 1)
            at, end = found[k]
            shown["at"] = True
            text.mark_set(mark, starts[k])
            text.mark_gravity(mark, "left")
            text.tag_add("found_now", at, end)
            text.tag_raise("found")
            text.tag_raise("found_now")
            self._following[text] = False
            text.see(at)
            where.set(f"{k + 1} of {len(found)}")

        def clear(_event=None) -> str:
            wanted.set("")
            shown["at"] = None
            matches()
            where.set("")
            return "break"

        entry.bind("<Return>", lambda _e: go(1))
        entry.bind("<KP_Enter>", lambda _e: go(1))
        entry.bind("<Shift-Return>", lambda _e: go(-1))
        entry.bind("<Escape>", clear)
        wanted.trace_add("write", lambda *_a: shown.update(at=None))
        row.add(ttk.Button(row, text="Previous", command=lambda: go(-1)))
        row.add(ttk.Button(row, text="Next", command=lambda: go(1)))
        row.add(ttk.Label(row, textvariable=where), 8)

    def _focus_find(self, tabs: ttk.Notebook) -> str:
        """Ctrl+F: the find box of the log tab shown (none on the others)."""
        entry = self._finds.get(self.root.nametowidget(tabs.select())) if tabs.select() else None
        if entry is not None:
            row = entry.master.master  # (the find bar's Flow, in the tab's LogHead: folded away in a low window)
            next(head for head in (self.dice_head, self.journal_head) if row in head.rows).reveal(row)
            entry.focus_set()
            entry.select_range(0, "end")
        return "break"

    def _follow_end(self, text: tk.Text, scroll: ttk.Scrollbar) -> None:
        """A log keeps its newest line in view unless the reader has scrolled up to read back:
        following stops when they scroll up and starts again when they scroll to the bottom (by
        the wheel, the scrollbar or the keys). New lines that came while its tab was hidden are
        in view when it's shown."""
        self._following[text] = True

        def check(_event=None) -> None:
            first, last = text.yview()
            self._following[text] = last >= 0.999 or text.dlineinfo("end-1c") is not None

        def later(_event=None) -> None:
            text.after_idle(check)

        def scrolled(*args) -> None:
            text.yview(*args)
            later()

        scroll.configure(command=scrolled)
        for event in ("<MouseWheel>", "<Button-4>", "<Button-5>", "<KeyRelease>", "<ButtonRelease-1>"):
            text.bind(event, later, add="+")
        text.bind("<Map>", lambda _e: self._following.get(text, True) and text.after_idle(lambda: text.see("end")),
                  add="+")

    def _log_names(self) -> List[Tuple[str, str]]:
        """(name, tag) for the dice log's names: the party's by place, then the monsters met in
        fights (longest first, so "Mountain Stalker" wins over a "Stalker" inside it)."""
        party: Dict[str, str] = {}
        try:
            g = self.dice.game if self.dice is not None and self.dice.attached else None
            if g is not None:
                for n in range(game.PARTY_SIZE):
                    name = g.creature_name(n)
                    if name and not name.startswith("creature "):  # (an empty place in the party)
                        party.setdefault(name, f"member{n}")
                for index in set(g.combatants().values()):
                    name = g.creature_name(index)
                    if index >= game.PARTY_SIZE and name and name not in party:
                        self._monster_names.add(name)
        except (struct.error, IndexError, ValueError, AttributeError):
            pass
        names = list(party.items()) + [(m, "monster") for m in self._monster_names if m not in party]
        return sorted(names, key=lambda pair: -len(pair[0]))

    def _colour_names(self, line: str, names: List[Tuple[str, str]]) -> None:
        """Tag each name in the line just added (the last line of the log)."""
        row = int(self.dice_text.index("end-1c").split(".")[0]) - 1
        taken: List[Tuple[int, int]] = []
        for name, tag in names:
            for found in re.finditer(r"(?<!\w)" + re.escape(name) + r"(?!\w)", line):
                start, end = found.span()
                if any(start < b and a < end for a, b in taken):
                    continue
                taken.append((start, end))
                self.dice_text.tag_add(tag, f"{row}.{start}", f"{row}.{end}")

    def _append_dice(self, lines: List[str], keep: bool = True) -> None:
        names = self._log_names() if lines else []
        if keep:
            self._raw_dice.extend(lines)
        readable = self.readable.get()
        if readable:
            party = {name for name, tag in names if tag.startswith("member")}
            self._ledger.is_party = party.__contains__
        for line in lines:
            if not readable:
                tag = combatlog.line_kind(line)
                self.dice_text.insert("end", line + "\n", tag)
                self._colour_names(line, names)
                continue
            for op in self._ledger.feed(line):
                if isinstance(op, ledger.Fill):
                    self._fill(op, names)
                else:
                    self._row(op, line, names)
        excess = _rows(self.dice_text) - MAX_LOG_LINES
        if excess > 0:
            self.dice_text.delete("1.0", f"{excess + 1}.0")
            for sid in [sid for sid in self._slots if self.dice_text.index(sid) == "1.0"]:
                self.dice_text.mark_unset(sid)  # (its row gone: never filled)
                self._slots.discard(sid)
        if self._following.get(self.dice_text, True):
            self.dice_text.see("end")

    _KIND_TAGS = {ledger.EVENT: ("lg_event",), ledger.DETAIL: ("detail", "lg_detail"), ledger.TURN: ("lg_turn",),
                  ledger.ROUND: ("lg_round",), ledger.SUMMARY: ("lg_summary",)}

    def _row(self, row: "ledger.Row", line: str, names: List[Tuple[str, str]]) -> None:
        """A row of the readable layout at the log's end, its slots marked for their fills."""
        start = self.dice_text.index("end-1c")
        kind_tags = self._KIND_TAGS.get(row.kind) or (row.plain_kind or combatlog.line_kind(line),)
        for piece in row.pieces:
            if piece.slot:
                self.dice_text.mark_set(piece.slot, "end-1c")
                self.dice_text.mark_gravity(piece.slot, "left")  # (the rows after it come after it)
                self._slots.add(piece.slot)
                continue
            tags = kind_tags if row.kind == ledger.PLAIN else kind_tags + (f"lg_{piece.role}",)
            self.dice_text.insert("end", piece.text, tags)
        self.dice_text.insert("end", "\n", kind_tags)
        if row.kind != ledger.DETAIL:  # (the working stays dim: the names stand out above it)
            self._colour_range(start, self.dice_text.index("end-1c"), names)

    def _fill(self, fill: "ledger.Fill", names: List[Tuple[str, str]]) -> None:
        """A slot an earlier row left, filled (a hit's damage, the HP left)."""
        if fill.slot not in self._slots:
            return
        self._slots.discard(fill.slot)
        at = self.dice_text.index(fill.slot)
        line_tags = tuple(t for t in self.dice_text.tag_names(f"{at} linestart") if t.startswith("lg_event"))
        for piece in reversed(fill.pieces):
            self.dice_text.insert(fill.slot, piece.text, line_tags + (f"lg_{piece.role}",))
        end = self.dice_text.index(f"{at}+{sum(len(p.text) for p in fill.pieces)}c")
        self.dice_text.mark_unset(fill.slot)
        self._colour_range(at, end, names)

    def _colour_range(self, start: str, end: str, names: List[Tuple[str, str]]) -> None:
        """Tag each name between START and END (a row or a fill just added)."""
        text = self.dice_text.get(start, end)
        taken: List[Tuple[int, int]] = []
        for name, tag in names:
            for found in re.finditer(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text):
                a, b = found.span()
                if any(a < y and x < b for x, y in taken):
                    continue
                taken.append((a, b))
                self.dice_text.tag_add(tag, f"{start}+{a}c", f"{start}+{b}c")

    def _set_columns(self, width: int) -> None:
        """The event rows' columns: the HP right-aligned, then the roll, both at the window's right."""
        char = tkfont.nametofont("TkFixedFont").measure("0")
        roll_at = max(char * 40, width - 16 - char * 30)
        self.dice_text.tag_configure("lg_event", tabs=(roll_at - char * 2, "right", roll_at, "left"),
                                     lmargin2=char * 4)
        small = tkfont.nametofont("LedgerFixedSmall").measure("0")
        self.dice_text.tag_configure("lg_detail", lmargin2=small * 8)  # (a long working's next lines, under it)

    def _layout_changed(self) -> None:
        """The readable layout on or off: the log shown again from its own lines."""
        self._save_settings({"dice_layout": "readable" if self.readable.get() else "classic"})
        self.dice_text.delete("1.0", "end")
        for sid in self._slots:
            self.dice_text.mark_unset(sid)
        self._slots.clear()
        self._ledger = ledger.Ledger(lambda name: False)
        self._append_dice(list(self._raw_dice), keep=False)

    def clear_dice(self) -> None:
        self.dice_text.delete("1.0", "end")
        self._raw_dice.clear()
        for sid in self._slots:  # (Tk keeps a mark when its row goes, #728)
            self.dice_text.mark_unset(sid)
        self._slots.clear()
        self._ledger = ledger.Ledger(lambda name: False)

    def save_dice(self) -> None:
        """Save the log's own lines (as written, whichever layout shows them)."""
        path = filedialog.asksaveasfilename(title="Save the dice log", defaultextension=".txt",
                                            filetypes=[("Text", "*.txt"), ("All files", "*.*")], parent=self.root)
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8", errors="backslashreplace") as f:
                f.write("\n".join(self._raw_dice) + "\n")
        except OSError as e:
            messagebox.showerror("Save", f"Couldn't save the dice log: {e}", parent=self.root)

    def _ac_rows(self, slots) -> List[Tuple[str, List[str]]]:
        """The AC the game last worked out for each character in a fight, and what it was made
        of, as the dice log sees them; "-" until then."""
        labels = ("Current AC", "  AC: armor, shield", "  AC: DEX", "  AC: spells, rings, other")
        if not (self.dice and self.dice.attached and self.ds is not None and "creature" in self.layout.records):
            return [(label, ["-"] * len(slots)) for label in labels]
        table = game.far_pointer(self.guest, self.ds, game.CREATURES_PTR)
        columns = []
        for s in slots:
            addr = s[1].get("creature")
            index = (addr - table) // game.CREATURE_SIZE if addr is not None else None
            ac, detail = self.dice.last_ac.get(index), self.dice.ac_detail.get(index)
            if detail is None or detail.total != ac:
                columns.append(["-" if ac is None else str(ac), "-", "-", "-"])
            else:
                columns.append([str(ac)] + [f"{v:+d}" for v in (detail.armour, detail.dex, detail.other)])
        return [(label, [c[i] for c in columns]) for i, label in enumerate(labels)]

    def _now_rows(self, slots) -> List[Tuple[str, List[str]]]:
        """THAC0 with each weapon ready, and the d20 each save needs, as they stand now."""
        labels = ("  THAC0 now, each weapon", "  Saves now " + "/".join(game.SAVE_SHORT))
        if self.ds is None:
            return [(label, [""] * len(slots)) for label in labels]
        gd = self._game_data()
        table = game.far_pointer(self.guest, self.ds, game.CREATURES_PTR)
        hits, saves = [], []
        for s in slots:
            addr = s[1].get("creature")
            index = (addr - table) // game.CREATURE_SIZE if addr is not None else None
            known = index is not None and 0 <= index < game.PARTY_SIZE
            hit = save = ""  # (one cell each a member, whichever read fails: #715)
            try:
                hit = ", ".join(f"{h.thac0} {h.name}" for h in gd.weapon_hits(index)) if known and gd.items_readable(index) else ""
            except (struct.error, IndexError, ValueError):
                pass
            try:
                save = " ".join(str(x.needs) for x in gd.saves_now(index)) if known else ""
            except (struct.error, IndexError, ValueError):
                pass
            hits.append(hit)
            saves.append(save)
        return [(labels[0], hits), (labels[1], saves)]

    def _member_slots(self, slots) -> List[list]:
        """Each slot's spell slots (GameData.spell_slots), or [] when the game isn't running."""
        if self.ds is None:
            return [[] for _ in slots]
        gd = self._game_data()
        table = game.far_pointer(self.guest, self.ds, game.CREATURES_PTR)
        out = []
        for s in slots:
            addr = s[1].get("creature")
            index = (addr - table) // game.CREATURE_SIZE if addr is not None else None
            try:
                out.append(gd.spell_slots(index) if index is not None and 0 <= index < 4 else [])
            except (struct.error, IndexError):
                out.append([])
        return out

    def _slot_rows(self, slots) -> List[Tuple[str, List[str]]]:
        """'Wizard spells left' / 'Priest spells left': '1st 3/5, 2nd 2/3', left of the most."""
        per_member = [dict(m) for m in self._member_slots(slots)]
        rows = [(f"{kind} spells left", [game.slots_text(m.get(kind, [])) for m in per_member])
                for kind, _ in game.MAGIC_KINDS]
        if self.ds is not None:  # each thief's skills as they stand (equipment and effects)
            gd = self._game_data()
            table = game.far_pointer(self.guest, self.ds, game.CREATURES_PTR)
            cells = []
            for s in slots:
                addr = s[1].get("creature")
                skills = gd.thief_skills_now((addr - table) // game.CREATURE_SIZE, game.LEDGER_SKILLS) \
                    if addr is not None else []
                cells.append(" ".join(f"{n}" for _, n in skills))
            rows.append(("Thief skills PP/OL/FT/MS/HS/HN/CW", cells))
            worn = []
            for s in slots:
                addr = s[1].get("creature")
                who = (addr - table) // game.CREATURE_SIZE if addr is not None else None
                items = gd.equipment(who) if who is not None and gd.items_readable(who) else []
                worn.append(", ".join(f"{slot}: {item}" if slot else item for slot, item in items))
            rows.append(("Equipment", worn))
        return rows

    def _refresh_table(self) -> None:
        slots = [self.layout.decode_slot(i, self.guest.read) for i in range(self.layout.count)]
        rows = [(f"{r} @", [f"{s[1][r]:#x}" if s[1][r] is not None else "" for s in slots])
                for r in self.layout.records] if self.show_addresses.get() else []
        for i, s in enumerate(slots):  # the game shows names in capitals
            self.table.heading(f"slot{i}", text=s[0].upper() if s[0] else f"Slot {i + 1}")
        labels = [f.label for f in self.layout.fields]
        for i, f in enumerate(self.layout.fields):
            cells = [s[2][i][1] for s in slots]
            if f"Max {f.label}" in labels:  # "54/54", as the game shows HP and PSP
                top = labels.index(f"Max {f.label}")
                cells = [f"{c}/{s[2][top][1]}" if c != "" else "" for c, s in zip(cells, slots)]
            elif f.label.startswith("Max ") and f.label[4:] in labels:
                continue
            rows.append((f.label, cells))
            if f.label == "Base AC":
                rows += self._ac_rows(slots)
            elif f.label == "THAC0":
                rows += self._now_rows(slots)[:1]
            elif f.label == "Save: Spell":
                rows += self._now_rows(slots)[1:]
        rows += self._slot_rows(slots)

        self._refresh_cards(slots)
        existing = self.table.get_children()
        if len(existing) != len(rows):
            self.table.delete(*existing)
            existing = [self.table.insert("", "end") for _ in rows]
        for item, (label, cells) in zip(existing, rows):
            self.table.item(item, values=[label] + cells)
        # the columns widened to the longest label and value shown (never narrowed while it runs)
        widest = (max([label for label, _ in rows] + [self._widest[0]], key=len),
                  max([c for _, cells in rows for c in cells] + [self._widest[1]], key=len))
        if widest != self._widest:
            self._widest = widest
            self._fit_party(divider=False)

    def _refresh_cards(self, slots) -> None:
        """The Characters tab: each slot's card, with its condition and current AC."""
        gd = self._game_data() if self.ds is not None else None
        effects = gd.effects_left() if gd else []
        combatants = gd.combatants() if gd else {}
        table = game.far_pointer(self.guest, self.ds, game.CREATURES_PTR) if gd else None
        spell_slots = self._member_slots(slots)
        for card, (name, bases, fields), member_slots in zip(self.cards.cards, slots, spell_slots):
            self._party_seen = self._party_seen or bool(name)
            status, ac = "", None
            addr = bases.get("creature")
            if gd and addr is not None and table is not None:
                index = (addr - table) // game.CREATURE_SIZE
                code = self.guest.read(addr + game.CREATURE_STATUS, 1)[0]
                status = game.STATUS_NAMES.get(code, "")
                mine = [c for c, i in combatants.items() if i == index]
                names = sorted({game.effect_text(e, charges, seconds) for e, charges, seconds in effects
                                if e.owner in mine})
                if names:
                    status += (", " if status else "") + ", ".join(names)
                ac = self.dice.last_ac.get(index) if self.dice and self.dice.attached else None
            known = gd and addr is not None and table is not None
            thief = gd.thief_skills_now(index, game.LEDGER_SKILLS) if known else []
            label = "Thief skills now"
            if known and thief and index < game.PARTY_SIZE and gd.thief_heavy(index):
                label = "Thief skills now (they need light armor or none)"
            if known and not thief:  # a ranger's, for the stealth rule (always on)
                thief, label = gd.ranger_skills_now(index), "Ranger skills now"
            # (before the game loads its item tables, at the menu or creating characters, items read
            # as noise: no equipment then, and attacks from the sheet alone)
            items_ok = bool(known and gd.items_readable(index))
            equipment = gd.equipment(index) if items_ok else []
            try:
                hits = gd.weapon_hits(index) if items_ok and index < game.PARTY_SIZE else []
                saves = gd.saves_now(index) if known and index < game.PARTY_SIZE else []
            except (struct.error, IndexError, ValueError):
                hits, saves = [], []
            try:
                weapons = gd.specializations(index) if known and index < game.PARTY_SIZE else []
                no_spells = bool(known and index < game.PARTY_SIZE and gd.no_spells(index))
                kit = gd.kit(index) if known and index < game.PARTY_SIZE else None
                kit_move = sum(kits.move(k) for k in gd.kit_ids(index)) if kit else 0
                move_why = [kit] if kit_move else []
                if known and index < game.PARTY_SIZE:
                    kit = speciesenemy.kit_line(gd, index)
            except (struct.error, IndexError, ValueError):
                weapons, no_spells, kit, kit_move, move_why = [], False, None, 0, []
            age = None
            if known and index < game.PARTY_SIZE:  # (ages: always on)
                from . import aging
                try:
                    age = aging.describe(gd.sheet(index))
                    birth = aging.born(gd, index) if age else None
                    if birth:
                        age += f"; born {birth[0]}, the Year of {birth[1]}"
                except (struct.error, IndexError, ValueError):
                    age = None
            card.show(name, dict(fields), status, ac, self.art, member_slots, thief, equipment, hits, saves,
                      skills_label=label, weapons=weapons, no_spells=no_spells, kit=kit, kit_move=kit_move,
                      move_why=", ".join(move_why), age=age,
                      armour=gd.worn_armour_names(index) if items_ok else None)

    def _hex_base(self) -> Optional[int]:
        record = self.layout.records.get(self.hex_record.get())
        return record.addresses()[int(self.hex_slot.get()) - 1] if record else None

    def _refresh_hex(self) -> None:
        base = self._hex_base()
        if base != self.hex_shown_base:  # (another slot or record: its bytes, not the last one's pick)
            self._forget_pick()
        self.hex_shown_base = base
        if base is None:
            self.hex_data = b""
            self._set_hex_text(f"The {self.hex_record.get()} record of slot {self.hex_slot.get()} "
                               "is not located yet.\n\n"
                               "Search for the character's name above, pick the hit\n"
                               "that looks like their record, and press Assign.", [])
            return
        self.hex_start = max(base - self.layout.hex_before, 0)  # (read clips below 0: rows labelled as read, #714)
        self.hex_data = self.guest.read(self.hex_start, base + self.layout.hex_after - self.hex_start)
        now = time.monotonic()
        for i, b in enumerate(self.hex_data):
            addr = self.hex_start + i
            if addr in self.prev_hex and self.prev_hex[addr] != b:
                self.changed_at[addr] = now
            self.prev_hex[addr] = b

        lines, marks = [], []
        for row in range(0, len(self.hex_data), 16):
            chunk = self.hex_data[row:row + 16]
            rel = self.hex_start + row - base
            lines.append(f"{'-' if rel < 0 else '+'}{abs(rel):04x}  {self.hex_start + row:08x}  "
                         + " ".join(f"{b:02x}" for b in chunk).ljust(48) + " " + _printable(chunk))
            for i in range(len(chunk)):
                if now - self.changed_at.get(self.hex_start + row + i, -1e9) < HIGHLIGHT_SECONDS:
                    marks.append((row // 16 + 1, HEX_PREFIX + i * 3))
        self._set_hex_text("\n".join(lines), marks)
        self._decode_picked()  # (the value under the selection as it is now)

    def _set_hex_text(self, text: str, marks) -> None:
        selected = self.hex.tag_ranges("selected")
        self.hex.delete("1.0", "end")
        self.hex.insert("1.0", text)
        for line, col in marks:
            self.hex.tag_add("changed", f"{line}.{col}", f"{line}.{col + 2}")
        if selected:
            self.hex.tag_add("selected", *selected)



TAKE_PARTY = "Take the party to Wake of the Ravager"


def _saves_start(sl_dir: str) -> str:
    """The folder the transfer's question about the save opens in: Named saves, or the game's own saves where one is newer
    (a quick save or an autosave, which have no named copy)."""
    def newest(folder: str) -> float:
        times = [0.0]
        with contextlib.suppress(OSError), os.scandir(folder) as entries:
            times += [e.stat().st_mtime for e in entries if e.name.upper().endswith(".SAV")]
        return max(times)
    saves = namedsaves.saves_dir(sl_dir)
    return max((namedsaves.NAMED, saves), key=newest) if os.path.isdir(namedsaves.NAMED) else saves


@contextlib.contextmanager
def _at_work(parent, title: str, text: str) -> Iterator[None]:
    """A small window with TEXT while the Loader works, so that it doesn't look closed."""
    window = tk.Toplevel(parent)
    window.title(title)
    ttk.Label(window, text=text, padding=24).pack()
    window.update()
    try:
        yield
    finally:
        window.destroy()


def take_party_window(parent, sl_dir: str, wotr_dir: Optional[str]) -> "Optional[tk.Toplevel]":
    """A Shattered Lands save's party into Wake of the Ravager's roster (ravtransfer.transfer), after
    asking which save and whether to, and the report in a window of its own (returned; None if nothing
    was taken across). The Options tab's button, and `dsloader transfer`: Dark Sun Recompiled's
    picker's party transfer with the Obsidian Edition (SSI's own, CHARTRAN, knows only the original
    game's items, and makes the mod's money bags)."""
    from . import ravager, ravtransfer
    title = TAKE_PARTY
    if not ravager.is_wotr_dir(wotr_dir):
        messagebox.showinfo(title, "The Loader hasn't found Wake of the Ravager (GOG's release): choose its "
                            "folder in the Loader's Options tab first.", parent=parent)
        return None
    save = filedialog.askopenfilename(parent=parent, title="Whose party? (a Shattered Lands save)",
                                      initialdir=_saves_start(sl_dir), filetypes=[("Saves", "*.SAV *.sav"), ("All files", "*")])
    if not save:
        return None
    try:
        with _at_work(parent, title, "Reading the save and Wake of the Ravager's characters..."):
            same = ravtransfer.same_named_in(save, wotr_dir)
            lost = ravtransfer.without_items(wotr_dir, sl_dir, launch.DOS_DIR)
    except (OSError, ravtransfer.GffError, struct.error) as e:
        messagebox.showerror(title, f"The party couldn't be taken across (the roster wasn't changed): {e}",
                             parent=parent)
        return None
    if lost and not messagebox.askyesno(title, "The file with the items from an earlier party transfer is missing: "
                                               f"{ravtransfer.ravitems_file(launch.DOS_DIR)}. These characters and "
                                               f"saves need it: {', '.join(lost)}.\n\nDo you have an older Loader "
                                               "folder? Then choose No, copy the file from its dos folder to this "
                                               "one's, and try again.\n\nTake the party across without the file? "
                                               "The new party has all its items, but the characters and saves above "
                                               "keep money bags in place of theirs.",
                                        default="no", icon="warning", parent=parent):
        return None
    ask = (f"Put the party of {os.path.basename(save)} into Wake of the Ravager's roster "
           f"({ownsaves.folder(wotr_dir) or wotr_dir})? The save itself isn't changed. The Loader first keeps a "
           "copy of the roster as CHARSAVE.GFF.BAK, or .BAK-2 and so on if there is one already. It can take half "
           "a minute.")
    replace = False
    if same:
        listed = "\n".join(f"  {name}" for name, _ in same)
        answer = messagebox.askyesnocancel(title, ask + "\n\nThe roster already has characters of these "
                                           f"names:\n{listed}\n\nAre they this party, from an earlier transfer?\n\n"
                                           "Yes: this transfer replaces them.\nNo: they stay, and the whole party "
                                           "is added beside them.", default="no", parent=parent)
        if answer is None:
            return None
        replace = answer
    elif not messagebox.askyesno(title, ask + " The party takes free places in it.", parent=parent):
        return None
    try:
        with _at_work(parent, title, "Taking the party across. It can take half a minute..."):
            text = ravtransfer.transfer(save, wotr_dir, sl_dir, launch.DOS_DIR, replace=replace, agreed=same,
                                        without=bool(lost))
    except (OSError, ravtransfer.GffError, StopIteration, KeyError, struct.error) as e:
        messagebox.showerror(title, f"The party couldn't be taken across (the roster wasn't changed): {e}",
                             parent=parent)
        return None
    window = tk.Toplevel(parent)
    window.title(title)
    box = tk.Text(window, wrap="word", height=24, width=90, font="TkTextFont")
    bar = ttk.Scrollbar(window, command=box.yview)
    box.configure(yscrollcommand=bar.set)
    bar.pack(side="right", fill="y")
    box.pack(side="left", fill="both", expand=True)
    box.insert("1.0", text)
    box.configure(state="disabled")
    return window


def take_party_alone(sl_dir: Optional[str], wotr_dir: Optional[str]) -> bool:
    """`dsloader transfer`: take_party_window with no Loader window of its own (Dark Sun Recompiled's
    picker hands its party transfer here when the Obsidian Edition is beside it). SL_DIR, WOTR_DIR: the
    games' folders, else the Loader's own (launch.find_game_dir, wotrart.find_resources). True when
    the party was taken across, False when not (a choice not made, or said why)."""
    from . import wotrart
    root = tk.Tk()
    root.withdraw()
    root.title(TAKE_PARTY)
    try:
        recovered = launch.recover_saves()  # (before a save is chosen)
        if recovered:
            messagebox.showinfo("Dark Sun Obsidian Edition", recovered, parent=root)
        sl_dir = sl_dir or launch.find_game_dir()
        if not sl_dir:
            messagebox.showinfo(TAKE_PARTY, "The Loader hasn't found Shattered Lands yet: start it once from the "
                                "Loader.", parent=root)
            return False
        if not wotr_dir:
            found = wotrart.find_resources(sl_dir)
            wotr_dir = os.path.dirname(found) if found else None
        window = take_party_window(root, sl_dir, wotr_dir)
        if window is None:
            return False
        window.wait_window()  # (until the report is closed)
        return True
    finally:
        try:
            root.destroy()
        except tk.TclError:
            pass  # (closed with the report)


def run(layout: Layout, connect: Callable[[], GuestMemory], game_dir: Optional[str] = None,
        connect_pid: Optional[Callable[[int], GuestMemory]] = None) -> None:
    """The Loader's window; the game in GAME_DIR, if given, is started as soon as the window is up;
    CONNECT_PID attaches to a DOSBox by its pid (the one started), CONNECT to whichever runs."""
    if os.name == "nt":  # (the window stands still while a start makes the game's files: Windows would title it
        import ctypes    #  "Not Responding" after five seconds, and offer to end it: PREPARING says what goes on)
        ctypes.windll.user32.DisableProcessWindowsGhosting()
    root = tk.Tk()
    viewer = Viewer(root, layout, connect, connect_pid, opening=game_dir is not None)
    viewer.new_release.ask(launch.load_settings())
    if game_dir is not None:  # (its first lines need the window drawn: a moment after it opens)
        root.after(300, lambda: viewer._start_first(game_dir))
    else:  # (a start does it itself)
        recovered = [line for line in (launch.recover_saves(),) if line]
        root.after(0, viewer._tell_recovered, recovered)
    root.mainloop()
