"""A creature's sheet in the area editor: one box for each thing a player knows, the rest under More.

The layout keeps every field of areasheet.FIELDS. Where the game has one thing in several of them (a score now and the
usual one), typing in the plain box writes the others along (FOLLOWS), until somebody changes one of those under More."""
import struct
import tkinter as tk
from tkinter import messagebox, ttk

from . import areacasts, areaeditnames, areanames, areapowers, areasheet, dataitems, game
from .areasheet import FIELDS, KITS, classes, maximum
from .editormenu import GOLD, INK, NIGHT

# What a field is called on the pages. The fields themselves are the layout's (areasheet.fields).
WORDS = {
    "name": "Name", "race": "Race", "sex": "Sex", "alignment": "Alignment", "side": "Side",
    **dict(zip(game.ABILITY_NAMES, ("Strength", "Dexterity", "Constitution", "Intelligence", "Wisdom", "Charisma"))),
    "hp": "Hit points", "ac": "Armor class", "move": "Movement", "thac0": "THAC0", "award": "Experience for beating it",
    "save death": "Save: poison, death", "save wand": "Save: wands", "save petrify": "Save: petrification",
    "save breath": "Save: breath", "save spell": "Save: spells", "attacks x2": "Attacks with a weapon, in two rounds",
    "psp": "Psionic points", "resistance": "Magic resistance, percent", "spell set": "Spells", "psionic set": "Psionic powers",
    "monster kind": "Protected from", "damage resistance class": "Protected from",
    "class flags": "Counts as class", "xp": "Experience it has", "footprint": "Footprint",
    "max hp": "Most hit points", "rolled hp": "Rolled hit points", "max psp": "Most psionic points",
    "base ac": "Usual armor class", "base move": "Usual movement",
    **{f"base {name}": f"Usual {name}" for name in game.ABILITY_NAMES},
    **{f"prior {i}": f"Highest level, class {i}" for i in range(1, 4)}}
PLACES = ("First", "Second", "Third")
WORDS.update({f"{key} {i}": f"{place} {word}" for i, place in enumerate(PLACES, 1) for key, word in (
    ("class", "class"), ("level", "level"), ("halves", "attack: times"), ("dice", "attack: dice"), ("sides", "attack: sides"),
    ("bonus", "attack: bonus"))})
WORDS.update(zip(KITS, ("First kit", "Second kit", "Third kit")))
# Typing in the first writes the others: the same number, and for armor class as many better or worse.
FOLLOWS = {**{name: ("base " + name,) for name in game.ABILITY_NAMES}, "hp": ("max hp", "rolled hp"), "psp": ("max psp",),
           "move": ("base move",), "ac": ("base ac",), **{f"level {i}": (f"prior {i}",) for i in range(1, 4)}}
GEAR_WORDS = {3: "right hand", 4: "finger, first", 11: "finger, second"}


def first_names(names):
    """A spell or power list as one row: its first names and how many more there are."""
    names = list(names)
    if not names:
        return "None"
    return ", ".join(names[:2]) + (f" and {len(names) - 2} more" if len(names) > 2 else "")


class Sheet:
    def __init__(self, page, actor, chunk):
        self.page, self.actor, self.stock, self.menu = page, actor, page.stock, page.menu
        self.rav = self.stock.game == "wotr"
        records, _ = dataitems.records(chunk)
        self.lent = {k: v for k, v in actor.get("sheet", {}).items() if k in ("like", "specs")}
        self.records, _ = areasheet.like(records, self.rav, self.lent, self.stock)
        self.original = areasheet.read(self.records, self.rav)
        self.values = {key: actor.get("sheet", {}).get(key, value) for key, value in self.original.items()}
        self.defence = "damage resistance class" if self.rav else "monster kind"
        self.spells = list(actor.get("spells", []))
        self.boxes, self.details, self.lists = {}, {}, self.read_lists()
        self.window, body = self.menu.dialog(page.window, "Character sheet")
        self.tabs = ttk.Notebook(body)
        self.tabs.pack()
        for title, fill in (("Character", self.character), ("Fighting", self.fighting), ("Magic", self.magic),
                            ("Gear", self.worn), ("More", self.more)):
            pane = tk.Frame(self.tabs, bg=NIGHT)
            self.tabs.add(pane, text=title)
            fill(pane)
        self.group = classes(self.original)
        self.seen = {key: self.boxes[key].get() for key in FOLLOWS}
        for box in self.boxes.values():
            box.bind("<KeyRelease>", self.refresh)
            box.bind("<<ComboboxSelected>>", self.refresh)
        self.refresh()
        self.menu.asks(self.window, lambda: ([box.get() for box in (*self.boxes.values(), *self.gear.values())], list(self.spells)))
        self.menu.button(body, "Keep changes", self.save).pack(pady=5)
        self.menu.show(self.window)

    def read_lists(self):
        try:
            return {self.defence: areapowers.protections(self.stock),
                    **{key: dict(enumerate(rows)) for key, rows in areasheet.power_sets(self.stock).items()}}
        except (OSError, ValueError, IndexError, KeyError, struct.error):
            return {}  # (another executable must not keep the other fields from being changed)

    # ---- the boxes ----
    def box(self, parent, key, width=None):
        """The box of field KEY, not laid out yet."""
        value, menu = self.values[key], self.menu
        names = {"race": areanames.races(self.stock.game), "sex": areanames.SEXES, "alignment": areanames.ALIGNMENTS,
                 "side": areanames.SIDES[self.stock.game], **dict.fromkeys(KITS, {0: "None"}),
                 **{f"class {i}": areanames.CLASSES for i in range(1, 4)}}
        if key in (self.defence, "spell set", "psionic set"):
            box = areaeditnames.Pick(parent, self.rows(key), value, width or 34)
        elif key in names:
            box = areaeditnames.Pick(parent, names[key], value, width or 16)
        elif key == "class flags":
            box = areaeditnames.Flags(menu, parent, WORDS[key], areanames.CLASS_BITS, value)
        else:
            box = menu.entry(parent, width or 6)
            box.insert(0, value)
            menu.explain(box, "1 to 15 letters" if key == "name" else f"{FIELDS[key].low} to {maximum(key, self.rav)}")
        self.boxes[key] = box
        return box

    def rows(self, key, only=None):
        """The lists field KEY chooses from, {number: its first names}. ONLY: those of these numbers."""
        found = {i: first_names(names) for i, names in self.lists.get(key, {}).items()
                 if i <= maximum(key, self.rav) and (not i or names) and (only is None or not i or i in only)}
        return {0: "None", **found} if key != self.defence else found

    def word(self, key):
        """(only Wake of the Ravager keeps its protections apart from the kind of monster)"""
        return "Monster kind" if self.rav and key == "monster kind" else WORDS[key]

    def column(self, pane, keys, col, row=0, width=None):
        for row, key in enumerate(keys, row):
            self.menu.label(pane, self.word(key)).grid(row=row, column=col, sticky="w", padx=(14, 6), pady=3)
            self.box(pane, key, width).grid(row=row, column=col+1, sticky="w", padx=(0, 14))

    def grid(self, pane, heads, rows):
        """A small table: HEADS over the columns, and ROWS of (a name, the fields beside it)."""
        frame = tk.Frame(pane, bg=NIGHT)
        for col, head in enumerate(heads, 1):
            self.menu.label(frame, head).grid(row=0, column=col, padx=6, sticky="w")
        for row, (name, keys) in enumerate(rows, 1):
            self.menu.label(frame, name).grid(row=row, column=0, padx=(0, 10), pady=3, sticky="w")
            for col, key in enumerate(keys, 1):
                self.box(frame, key, None if key.startswith(("class", "kit")) else 5).grid(row=row, column=col, padx=6, sticky="w")
        return frame

    # ---- the pages ----
    def character(self, pane):
        self.column(pane, ("name", "race", "sex", "alignment", "side"), 0, 0, 18)
        self.column(pane, game.ABILITY_NAMES, 2)
        rows = [(place, (f"class {i}", f"level {i}", KITS[i-1])) for i, place in enumerate(PLACES, 1)]
        self.grid(pane, ("Class", "Level", "Kit"), rows).grid(row=7, column=0, columnspan=4, pady=(16, 6))

    def fighting(self, pane):
        self.column(pane, ("hp", "ac", "move", "attacks x2", "award"), 0)
        self.column(pane, ("thac0", *areasheet.SAVES), 2)
        self.by_class = tk.Label(pane, bg=NIGHT, fg=INK, font=("Helvetica", -15))
        self.by_class.grid(row=6, column=0, columnspan=4, pady=(8, 0))
        self.menu.button(pane, "Fill in THAC0 and saves", self.fill).grid(row=7, column=0, columnspan=4, pady=6)
        self.menu.label(pane, "Attacks without a weapon", GOLD).grid(row=8, column=0, columnspan=4, pady=(6, 2))
        rows = [(place, [f"{key} {i}" for key in ("halves", "dice", "sides", "bonus")]) for i, place in enumerate(PLACES, 1)]
        self.grid(pane, ("In two rounds", "Dice", "Sides", "Bonus"), rows).grid(row=9, column=0, columnspan=4)
        self.damage = tk.Label(pane, bg=NIGHT, fg=INK, font=("Helvetica", -15))
        self.damage.grid(row=10, column=0, columnspan=4, pady=(4, 8))

    def magic(self, pane):
        self.column(pane, ("psp", "resistance"), 0)
        for row, key in enumerate(("spell set", "psionic set", self.defence), 1):
            self.column(pane, (key,), 0, row*2)
            self.details[key] = tk.Label(pane, bg=NIGHT, fg=INK, wraplength=640, justify="left", anchor="w", font=("Helvetica", -14))
            self.details[key].grid(row=row*2+1, column=0, columnspan=2, padx=28, pady=(0, 8), sticky="w")
        self.menu.button(pane, "Spells of its own", self.choose).grid(row=2, column=2, padx=8)

    def worn(self, pane):
        from . import areaeditstory as story
        self.gear = {}
        hostile = self.actor.get("mood") == "hostile"
        self.menu.label(pane, "Drops on defeat" if hostile else "Appearance only. No loot or gifts.").grid(
            row=0, column=0, columnspan=4, pady=8)
        for slot, name in enumerate(game.EQUIP_SLOTS):
            col, row = divmod(slot, 7)
            self.menu.label(pane, GEAR_WORDS.get(slot, name)).grid(row=row+2, column=col*2, padx=8, pady=4, sticky="w")
            worn = self.actor.get("gear", {}).get(str(slot))
            box = self.gear[str(slot)] = areaeditnames.Item(self.page, pane, self.window, name.capitalize(), "" if worn is None else
                                                            story.item_id(worn), areasheet.EQUIPMENT[slot])
            box.grid(row=row+2, column=col*2+1, padx=4)

    def more(self, pane):
        self.menu.label(pane, "These follow the other pages. Change one only to set it apart.").grid(
            row=0, column=0, columnspan=6, pady=8)
        rest = [key for key in (*(f"base {name}" for name in game.ABILITY_NAMES), "max hp", "rolled hp", "max psp", "base ac",
                                "base move", "prior 1", "prior 2", "prior 3", "class flags", "xp")]
        rest += [key for key in FIELDS if key in self.original and key not in self.boxes and key not in rest]
        for i in range(0, len(rest), 6):
            self.column(pane, rest[i:i+6], i//6*2, 1)

    # ---- what is typed ----
    def numbers(self):
        """Every field's number. Raises with the field's name on its page."""
        found = {}
        for key, box in self.boxes.items():
            if key == "name":
                continue
            low, high = FIELDS[key].low, maximum(key, self.rav)
            try:
                found[key] = int(box.get())
            except ValueError:
                raise ValueError(f"{self.word(key)}: write a number from {low} to {high}.") from None
            if not low <= found[key] <= high and found[key] != self.values[key]:
                raise ValueError(f"{self.word(key)} goes from {low} to {high}.")
        return found

    def put(self, key, value):
        box = self.boxes[key]
        if isinstance(box, ttk.Combobox):
            box.set(value)
        else:
            box.delete(0, "end")
            box.insert(0, str(value))

    def follow(self):
        """Write along what goes with the plain boxes changed since the last look."""
        for key, others in FOLLOWS.items():
            now, was = self.boxes[key].get(), self.seen[key]
            if now == was:
                continue
            try:
                number, before = int(now), int(was)
            except ValueError:
                continue  # (half typed: the next look has it)
            for other in others:
                try:
                    self.put(other, int(self.boxes[other].get()) + number - before if key == "ac" else number)
                except ValueError:
                    pass
            self.seen[key] = now

    def refresh(self, *_):
        self.follow()
        group = tuple(int(self.boxes[f"class {i}"].get()) for i in range(1, 4))
        # The flags go with the classes, as the game's people have them, until somebody ticks others.
        if group != self.group and int(self.boxes["class flags"].get()) == areanames.class_flags(self.group):
            self.put("class flags", areanames.class_flags(group))
        sets = self.stock.spell_sets.get(group, {})
        if group != self.group and int(self.boxes["spell set"].get()) not in (0, *sets):
            self.put("spell set", 0)  # (another class has lists of its own)
        self.group = group
        values = {**self.original, "race": int(self.boxes["race"].get()), **{f"class {i}": n for i, n in enumerate(group, 1)}}
        for i, key in enumerate(KITS):
            self.boxes[key].offer(areanames.kits(values, i))
        self.boxes["spell set"].offer(self.rows("spell set", sets))
        for key, label in self.details.items():
            names = self.lists.get(key, {}).get(int(self.boxes[key].get()))
            words = "List unavailable" if names is None else ", ".join(names) or "None"
            if key == "spell set":
                self.boxes[key].configure(state="disabled" if self.spells else "readonly")
                if self.spells:
                    words = "Its own in place of a list: " + ", ".join(areacasts.names(self.stock, self.spells))
            label.configure(text=words)
        try:
            numbers = self.numbers()
        except ValueError as error:
            self.by_class.configure(text=str(error))
            return
        found = areasheet.class_numbers(numbers)
        self.by_class.configure(text="By class and level: THAC0 {}, saves {}.   Armor class with its Dexterity: {}".format(
            found["thac0"], " ".join(str(found[key]) for key in areasheet.SAVES), areasheet.armor_class(numbers)) if found else
            "No class: THAC0 and saves are as written here.")
        hits = [(numbers[f"halves {i}"], numbers[f"dice {i}"], numbers[f"sides {i}"], numbers[f"bonus {i}"]) for i in range(1, 4)]
        self.damage.configure(text="   ".join(f"{place} attack: {dice + bonus} to {dice*sides + bonus} damage"
                                              for place, (times, dice, sides, bonus) in zip(PLACES, hits) if times and dice and sides) or
                              "None: it fights only with a weapon.")

    def fill(self):
        """THAC0 and the saves that go with the classes and levels."""
        try:
            found = areasheet.class_numbers(self.numbers())
        except ValueError as error:
            return messagebox.showerror("Check sheet", str(error), parent=self.window)
        if not found:
            return messagebox.showerror("Check sheet", "Choose a class and a level first, on the Character page.", parent=self.window)
        for key, value in found.items():
            self.put(key, value)
        self.refresh()

    def choose(self):
        from . import areaeditspells  # (it imports the scripts window, which imports this)
        try:
            values = {**self.original, **self.numbers()}
        except ValueError:
            values = self.original
        try:
            picked = areaeditspells.pick(self.menu, self.window, self.stock, self.spells, areacasts.caster_level(values, self.rav))
        except (OSError, ValueError, IndexError, KeyError, struct.error) as error:
            return messagebox.showerror("Spells of its own", str(error), parent=self.window)
        if picked is not None:
            self.spells[:] = picked
            self.refresh()

    def save(self):
        from . import areaeditstory as story
        actor, spells = self.actor, self.spells
        try:
            self.follow()
            values = {"name": self.boxes["name"].get(), **self.numbers()}
            changes = {k: v for k, v in values.items() if v != self.original[k] and not (spells and k == "spell set")}
            equipment = {k: story.parse_item(v.get().strip()) for k, v in self.gear.items() if v.get().strip()}
            areasheet.apply(self.records, self.rav, areacasts.changed({"sheet": changes, "spells": spells}), self.stock)
        except ValueError as error:
            return messagebox.showerror("Check sheet", str(error), parent=self.window)
        if equipment or actor.get("gear") == {}:  # (an empty one, as opposed to none, is empty hands)
            actor["gear"] = equipment
        else:
            actor.pop("gear", None)
        actor["sheet"] = {**self.lent, **changes}
        if spells:
            actor["spells"] = spells
        else:
            actor.pop("spells", None)
        self.page.note()
        self.window.destroy()


def dialog(page, actor, chunk):
    """Change the sheet of ACTOR, placed as the creature of CHUNK. PAGE: the scripts window."""
    Sheet(page, actor, chunk)
