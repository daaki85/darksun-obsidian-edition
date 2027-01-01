"""The Start here panel: over the Characters tab's empty cards until a game runs, what to press, whether
both games are found, what runs them, what the tabs are for and the keys a new player needs."""
from __future__ import annotations

from tkinter import ttk
from typing import Optional, Sequence, Tuple

from . import bothgames, dosboxx, launch, theme

FIRST = "Press Play Shattered Lands or Play Wake of the Ravager, top left. The game opens in another window."
SLOW_FIRST = "The first start can take up to a minute, while the game's files are made ready."
BUILDS_FIRST = ("The first time you start each game, Dark Sun Recompiled builds it from your copy of the game. Press Build it "
                "and wait a few minutes. The line at the top right says how far it is.")
WHILE_YOU_PLAY = (
    "Characters, here: your party, with hit points, spells and effects as they change.",
    "Dice log: every roll in a fight, and the sums behind it.",
    "Journal: your quests, and what people told you.",
    "Options: the fights, the rules, the new content, the picture and the music.")
KEYS = ("Esc: the game's menu. Its Keys page shows the main keys.",
        "F5: a quick save. F9: choose a quick save or autosave to load.",
        "Tab: choose an enemy in a fight. Enter: attack.",
        "L: show or hide the combat log.")
QUICK_KEYS = 1  # (the row of KEYS on quick saves)


def ready_lines(engine: str) -> Sequence[str]:
    """Both games, found or not, and ENGINE, what the next start runs on."""
    sl = launch.sl_files_dir()
    lines = []
    for game, folder in (("Shattered Lands", sl), ("Wake of the Ravager", bothgames.find(bothgames.WOTR, sl))):
        lines.append(f"{game}: found in {folder}" if folder else
                     f"{game}: not found. The mod needs both games: press a Play button, and the Loader asks for its folder.")
    return (*lines, f"What runs them: {engine}. The Options tab has the choice.")


class StartPanel(theme.ScrollArea):
    """Placed over PARENT (the cards), shown and hidden as a game comes and goes (show)."""

    def __init__(self, parent):
        super().__init__(parent, padding=16)
        self._labels = []
        self.first = self._part("Start here", 2)
        self.ready = self._part("Your games", 3, "Status.TLabel")
        for label, text in zip(self._part("While you play", len(WHILE_YOU_PLAY)), WHILE_YOU_PLAY):
            label.configure(text=text)
        self.keys = self._part("Keys to know", len(KEYS))
        for label, text in zip(self.keys, KEYS):
            label.configure(text=text)
        self.inner.bind("<Configure>", lambda e: [label.configure(wraplength=max(120, e.width - 50))
                                                  for label in self._labels], add="+")
        self.shown: Optional[bool] = None

    def _part(self, heading: str, lines: int, style: str = "TLabel") -> Tuple[ttk.Label, ...]:
        ttk.Label(self.inner, text=heading, style="StartHead.TLabel").pack(anchor="w", pady=(12 if self._labels else 0, 2))
        made = tuple(ttk.Label(self.inner, style=style, justify="left", wraplength=460) for _ in range(lines))
        for label in made:
            label.pack(anchor="w", pady=1)
        self._labels += made
        return made

    def refresh(self, engine: str) -> None:
        """What is found and what runs it, looked at again. ENGINE: viewer's name for the engine's choice."""
        name = {dosboxx.DOSBOX_X: "DOSBox-X", dosboxx.GOG: "DOSBox 0.74"}.get(engine)
        self.first[0].configure(text=FIRST)
        self.first[1].configure(text=SLOW_FIRST if name else BUILDS_FIRST)
        for label, text in zip(self.ready, ready_lines(name or "Dark Sun Recompiled")):
            label.configure(text=text)
        # (F5 and F9 are the game's own keys with quick saves off: the Keys page leaves the row out too)
        quick = self.keys[QUICK_KEYS]
        if launch.load_settings().get("quick_save", True) is False:
            quick.pack_forget()
        elif not quick.winfo_manager():
            quick.pack(anchor="w", pady=1, after=self.keys[QUICK_KEYS - 1])

    def show(self, wanted: bool) -> None:
        if wanted == self.shown:
            return
        self.shown = wanted
        if wanted:
            self.place(x=0, y=0, relwidth=1, relheight=1)
            self.lift()
        else:
            self.place_forget()
