"""The party as the game's own View Character screen shows it: a card for each character.

Each card has the character's figure (the inventory's picture for their race,
sex and classes: the mod's own, over the installed game's figure), name, HP and PSP as "54/54" (PSP in
blue, as in the game), their condition, and then the character sheet: scores,
race, sex and alignment, classes and levels, experience, AC, THAC0, movement
and attacks. The name uses the local bitmap font when it fits. Statistics remain
ordinary text and follow the text size.
"""

import random
import re
import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Optional

from . import art, game, inventoryart, kits, speciesenemy, theme

SCORES = ("STR", "DEX", "CON", "INT", "WIS", "CHA")
_NUMBER = re.compile(r"\s*\((-?\d+)\)$")


def plain(display: str) -> str:
    """ "Half-giant (5)" -> "Half-giant"."""
    return _NUMBER.sub("", display)


def number(display: str) -> Optional[int]:
    """ "Half-giant (5)" -> 5; "12" -> 12."""
    m = _NUMBER.search(display)
    if m:
        return int(m.group(1))
    try:
        return int(display)
    except ValueError:
        return None


def classes_text(fields: Dict[str, str]) -> str:
    """ "Fighter 2 / Druid 2 / Psionicist 2", from the Class and Level fields."""
    parts = []
    for i in (1, 2, 3):
        cls, level = fields.get(f"Class {i}", ""), fields.get(f"Level {i}", "")
        if cls and number(cls) not in (None, 0):
            parts.append(f"{plain(cls)} {level}".strip())
    return " / ".join(parts)


def _portrait(pixels):
    """Set the local figure on a worn inset with a raised stone lip."""
    w = max(94, max(map(len, pixels)) + 8)
    h = max(104, len(pixels) + 8)
    rng = random.Random(12)
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            a, b = min(x, y), min(w-1-x, h-1-y)
            edge = min(a, b)
            if edge < 4:
                v = ((15, 39, 67, 23) if a < b else (15, 153, 114, 23))[edge]
                colour = (v, v, v+21)
            else:
                # Irregular dark perimeter, warm sand in the centre.
                d = edge - rng.randrange(4)
                shade = min(0, d-11)*8 + rng.randint(-15, 15)
                colour = (235+shade, 176+shade, 117+shade)
            row.append(colour)
        rows.append(row)
    for y, line in enumerate(pixels):
        for x, colour in enumerate(line):
            if colour is not None:
                rows[y+(h-len(pixels))//2][x+(w-len(line))//2] = colour
    return rows


class Card(ttk.Frame):
    """One character, laid out like the game's View Character screen."""

    def __init__(self, parent, index: int):
        super().__init__(parent, style="Card.TFrame", padding=12)
        self.index = index
        self.figure_key: Optional[tuple] = None
        self.image: Optional[tk.PhotoImage] = None
        self.vars: Dict[str, tk.StringVar] = {}

        self._pixels = self._font = None
        self._layout = None
        self._marks = {}
        self._score_labels = {}
        self._zoom = 0
        self.figure = ttk.Label(self, style="Card.TLabel", anchor="center")
        self.figure.grid(row=1, column=0, rowspan=4, sticky="nsew", padx=(0, 10))
        self.vars["name"] = tk.StringVar()
        self.name = name = ttk.Label(self, textvariable=self.vars["name"], style="CardName.TLabel", anchor="center")
        name.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 5))
        self.bind("<Configure>", lambda e: self._arrange(e.width))
        self._label("hp", 1, 1, "CardStat.TLabel")
        self._label("psp", 2, 1, "CardPsp.TLabel")
        self._label("status", 3, 1, "CardStatus.TLabel", wrap=True)

        self._label("defence", 4, 1, "CardStat.TLabel")
        self.identity = ttk.Frame(self, style="CardBody.TFrame")
        self.identity.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(4, 0))
        summary = ttk.Frame(self, style="CardBody.TFrame")
        summary.grid(row=7, column=0, columnspan=2, sticky="ew")
        self.detail_button = ttk.Button(self, text="Show details", style="Sheet.TButton", command=self.toggle_details)
        self.detail_button.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        self.sheet = ttk.Frame(self, style="CardBody.TFrame")
        self.sheet.grid(row=9, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        self.sheet.grid_remove()
        self.scores = ttk.Frame(self, style="CardBody.TFrame")
        for i, score in enumerate(SCORES):
            cell = ttk.Frame(self.scores, style="CardBody.TFrame")
            cell.grid(row=i//3, column=i%3, sticky="w")
            caption = ttk.Label(cell, text=score, style="CardStat.TLabel")
            caption.pack(side="left")
            self._score_labels[score] = caption
            var = self.vars[score] = tk.StringVar()
            ttk.Label(cell, textvariable=var, style="Card.TLabel").pack(side="left", padx=(4, 0))
        self.scores.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(5, 0))
        self.rows: Dict[str, ttk.Label] = {}
        self._fields(self.identity, ("who", "alignment"))
        self._fields(summary, ("age", "classes", "move", "armour"))
        self._fields(self.sheet, ("kit", "xp", "ac", "thac0", "saves", "attacks",
                                     "weapons", "equipment", "slots", "thief"))
        self.columnconfigure(1, weight=1)

    def _arrange(self, width):
        scale = theme.scale()
        # Widescreen puts the identity and scores next to a double-size
        # portrait. A medium card has room for just the scores at its side.
        wide = width >= 450 * max(1, scale)
        beside = wide or (scale < 1.6 and width >= 335 * max(1, scale))
        zoom = 2 if wide or (scale >= 1.6 and width >= 380) else 1
        score_space = width - (94*zoom+10 if beside else 0) - 30
        columns = max(1, min(3, int(score_space / (67 * scale))))
        layout = (wide, beside, columns)
        if layout != self._layout:
            self._layout = layout
            self.figure.grid_configure(rowspan=4 + int(beside) + int(wide))
            for group, side in ((self.scores, beside), (self.identity, wide)):
                group.grid_configure(column=int(side), columnspan=1 if side else 2)
            for i, label in enumerate(self._score_labels.values()):
                label.master.grid_configure(row=i//columns, column=i%columns)
            for i in range(3):
                self.scores.columnconfigure(i, weight=int(i<columns), uniform="score" if i<columns else "")
        if zoom != self._zoom:
            self._zoom = zoom
            self.columnconfigure(0, minsize=94*zoom+10 if self._pixels else 0)
            self.image = art.photo(self, self._pixels, zoom) if self._pixels else None
            self.figure.configure(image=self.image or "")
        # Use the installed glyphs for the short readings. Keep a wrapping text
        # label for longer values, non-Latin names and installs without a font.
        room = width - 26 - (94*zoom+10 if self._pixels else 0)
        for field, label in self._marks.items():
            self._inscribe(label, self.vars[field].get(), room,
                           theme.CARD_PSI if field == "psp" else theme.SUNLIGHT)
        score_width = score_space//columns - round(28*scale)
        for score, label in self._score_labels.items():
            self._inscribe(label, score, score_width, theme.SUNLIGHT)
        self._inscribe(self.name, self.vars["name"].get(), width-62, theme.SUNLIGHT)

    def _inscribe(self, label, name, room, colour):
        available = max(24, room)
        scale = theme.scale()
        key = (name, self._font, scale, available)
        if getattr(label, "inscription", None) != key:
            label.inscription = key
            label.lettering = None
            if name and self._font and all(ord(c) < 256 for c in name):
                ink = self._font.render(name.upper(), theme._rgb(colour), theme._rgb(theme.SHADOW))
                factor = max(1, round(2*scale))
                if ink and ink[0] and len(ink[0])*factor <= available:
                    label.lettering = art.photo(self, ink, factor)
            label.configure(image=label.lettering or "", wraplength=available)

    def _fields(self, panel, keys):
        labels = []
        for row, key in enumerate(keys):
            var = self.vars[key] = tk.StringVar()
            label = ttk.Label(panel, textvariable=var, style="Card.TLabel", width=1, anchor="w", wraplength=140)
            label.grid(row=row, column=0, sticky="new")
            labels.append(label)
            self.rows[key] = label
        panel.columnconfigure(0, weight=1)

        def wrap(event):
            for label in labels:
                label.configure(wraplength=max(48, event.width - 4))
        panel.bind("<Configure>", wrap)

    def toggle_details(self) -> None:
        # Keep the sheet alive so a live refresh never resets the disclosure.
        if self.sheet.winfo_manager():
            self.sheet.grid_remove()
            self.detail_button.configure(text="Show details")
        else:
            self.sheet.grid()
            self.detail_button.configure(text="Hide details")

    def _label(self, key: str, row: int, column: int, style: str, wrap: bool = False) -> None:
        var = self.vars[key] = tk.StringVar()
        label = ttk.Label(self, textvariable=var, style=style)
        label.grid(row=row, column=column, sticky="new")
        if wrap:
            label.configure(width=1)
            label.bind("<Configure>", lambda e: label.configure(wraplength=max(e.width-3, 48)))
        else:
            self._marks[key] = label

    def show(self, name: str, fields: Dict[str, str], status: str, current_ac: Optional[int],
             game_art: Optional["art.GameArt"], slots=(), thief=(), equipment=(), hits=(), saves=(), skills_label: str = "Thief skills now",
             weapons=(), no_spells: bool = False, kit: Optional[str] = None, kit_move: int = 0,
             move_why: str = "", age: Optional[str] = None, armour=None) -> None:
        """`slots`: [(kind, [(spell level, left, most), ...]), ...], as GameData.spell_slots gives;
        `thief`: [(skill, percent), ...], as GameData.thief_skills gives; `hits` and `saves`,
        THAC0 with each weapon and the saves as they stand now (GameData.weapon_hits, saves_now);
        `weapons`, the kinds chosen with weapon specialization (GameData.specializations);
        `no_spells`, a multiclass preserver in armour (GameData.no_spells); `kit`, the kit taken
        (GameData.kit), and what it adds to Move in a fight (kits.move); `age`, aging.describe's."""
        get = fields.get
        self.vars["name"].set(name.upper() if name else f"SLOT {self.index + 1}")
        pair = lambda cur, top: f"{get(cur, '')}/{get(top, '')}" if get(cur) else ""
        self.vars["hp"].set(f"HP: {pair('HP', 'Max HP')}")
        self.vars["psp"].set(f"PSP: {pair('PSP', 'Max PSP')}")
        self.vars["status"].set(status)
        for score in SCORES:
            self.vars[score].set(get(score, ""))
        sex, race = plain(get("Gender", "")), plain(get("Race", ""))
        self.vars["who"].set(f"{sex} {race}".strip())
        self.vars["alignment"].set(plain(get("Alignment", "")))
        self.vars["age"].set(f"Age: {age}" if age else "")
        self.vars["classes"].set(classes_text(fields))
        self.vars["kit"].set(f"{kit_label(kit)}: {kit}" if kit else "")
        self.vars["xp"].set(f"EXP: {get('XP', '')}")
        base = get("Base AC", "")
        self.vars["defence"].set(f"AC: {current_ac}" if current_ac is not None else f"Base AC: {base}")
        self.vars["ac"].set(f"AC: {current_ac}" + (f" (base {base})" if base else "")
                            if current_ac is not None else f"AC: {base} (base; no fight yet)")
        base = get("THAC0", "")
        if hits:
            each = ", ".join(f"{h.thac0} with {h.name}" for h in hits)
            self.vars["thac0"].set(f"THAC0: {each}" + (f" (base {base})" if base else ""))
        else:
            self.vars["thac0"].set(f"THAC0: {base}")
        self.vars["saves"].set(("Saves (d20 needed now): " + ", ".join(
            f"{short} {s.needs}" for short, s in zip(game.SAVE_SHORT, saves))) if len(saves) == 5 else "")
        move = get("Move", "")
        why = move_why or kit
        fight = number(move) + kit_move if kit_move and why and number(move) is not None else None
        self.vars["move"].set(f"Move: {move}" + (f" ({fight} in a fight: {why})" if fight else ""))
        self.vars["attacks"].set(attacks_text(get("Attacks/round (base)", ""), hits))
        self.vars["weapons"].set(("Weapon skills: " + ", ".join(f"{kind} ({skill})" for kind, skill in weapons))
                                 if weapons else "")
        self.vars["armour"].set("Armour: " + (", ".join(armour) or "None") if armour is not None else "")
        self.vars["equipment"].set("\n".join(f"{slot.capitalize() if slot else 'Carried'}: {item}"
                                              for slot, item in equipment))
        self.vars["thief"].set((f"{skills_label}: " + ", ".join(f"{name} {n}%" for name, n in thief))
                               if thief else "")
        self.vars["slots"].set("\n".join(f"{kind} spells left: {game.slots_text(levels)}"
                                         + (" (no wizard spells in armour)" if no_spells and kind == "Wizard" else "") for kind, levels in slots))
        for row, label in self.rows.items():
            label.grid() if self.vars[row].get() else label.grid_remove()
        race = number(get("Race", "")) or 0
        codes = [number(get(f"Class {i}", "")) or 0 for i in (1, 2, 3)]
        key = (race, number(get("Gender", "")) or 0, inventoryart.sheet_classes(codes, race == 1))
        self._font = getattr(game_art, "font", None)
        if (game_art, key) != self.figure_key:
            self.figure_key = (game_art, key)
            pixels = game_art.figure(*key) if game_art else None
            self._pixels = _portrait(pixels) if pixels else None
            self._zoom = 0
        self._arrange(self.winfo_width())


def halves_text(halves: int) -> str:
    return str(halves // 2) if halves % 2 == 0 else f"{halves}/2"


def kit_label(kit: str) -> str:
    """"Features" when the line is only features of the game's own party (kits.OWN_FEATURES), else
    "Kit"."""
    own = {name for names in (*kits.OWN_FEATURES.values(), kits.OWN_WARDEN, kits.OWN_LIGHT_CAST) for name in names}
    return "Features" if all(part in own or part.startswith(speciesenemy.LABEL) for part in kit.split("; ")) else "Kit"


def attacks_text(shown: str, hits) -> str:
    """The attacks line: the game's attacks a round, or, with weapon specialization, each ready
    weapon's where they differ (specialize.attacks; a weapon of no skill at the sheet's rate, so a
    sword's 3/2 is not lost beside a bow's own 1, #1167)."""
    from . import specialize
    whole, _, half = shown.partition("/")
    try:
        halves = int(whole) if half else int(whole) * 2
    except ValueError:
        return f"Attacks: {shown} a round"
    each = [(h.name, h.halves if h.halves is not None else specialize.attacks(halves, h.skill)) for h in hits
            if h.item >= 0]
    if not each or all(n == halves for _, n in each):
        return f"Attacks: {shown} a round"
    return "Attacks: " + ", ".join(f"{halves_text(n)} a round with {name}" if i == 0 else f"{halves_text(n)} with {name}"
                                   for i, (name, n) in enumerate(each))


class PartyCards(theme.ScrollArea):
    """Four cards, two by two like the game's party screen, scrolling when the text is large; one under another where
    the pane is too narrow for two at the text's size (#1972)."""

    def __init__(self, parent, count: int):
        super().__init__(parent)
        self.cards: List[Card] = []
        for i in range(count):
            self.cards.append(Card(self.inner, i))
        self._across = 0
        self._place(2)
        self.canvas.bind("<Configure>", lambda e: self._place(1 if e.width < 260 * theme.scale() else 2), add="+")

    def _place(self, across: int) -> None:
        if across == self._across:
            return
        self._across = across
        for i, card in enumerate(self.cards):
            card.grid(row=i // across, column=i % across, sticky="new", padx=4, pady=4)
        self.inner.columnconfigure(0, weight=1, uniform="card")
        self.inner.columnconfigure(1, weight=across - 1, uniform="card" if across == 2 else "")
