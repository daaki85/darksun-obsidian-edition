"""The area editor's lists of names. What a list answers (`get`) is the number a layout keeps, as a plain box would."""
import tkinter as tk
from tkinter import ttk

from .editormenu import GOLD, NIGHT, WELL

TYPING = 1000  # milliseconds between two letters of one word


def told_apart(names):
    """NAMES with the number beside each that several have."""
    several = list(names.values())
    return {n: f"{name} ({n})" if several.count(name) > 1 else name for n, name in names.items()}


class Pick(ttk.Combobox):
    """A list of NAMES, {number: name}. BLANK: the first row, for no number. A number without a name shows as it is."""

    def __init__(self, parent, names, value="", width=16, blank=None):
        super().__init__(parent, width=width, state="readonly", height=16)
        self.blank, self.sought, self.due, self.rows = blank, "", None, {}
        self.offer(names, value)
        popdown = self.tk.call("ttk::combobox::PopdownWindow", self)
        typed = self.register(self.seek)
        self.tk.call("bind", f"{popdown}.f.l", "<KeyPress>", f"+{typed} %A %K")
        self.bind("<KeyPress>", lambda event: self.seek(event.char, event.keysym, True))

    def offer(self, names, value=None):
        """Put NAMES in the list. The number chosen stays, unless VALUE is another."""
        value = self.get() if value is None else value
        self.names = told_apart(names)
        self.rows = {} if self.blank is None else {"": self.blank}
        self.rows.update((str(n), name) for n, name in self.names.items())
        self.set(value)

    def caption_of(self, number):
        return self.names.get(number, f"number {number}")

    def get(self):
        shown = super().get()
        return next((key for key, name in self.rows.items() if name == shown), "")

    def set(self, value):
        key = str(value)
        key = next((k for k, name in self.rows.items() if name == key), key)
        if key not in self.rows:
            self.rows = {**self.rows, key: f"Number {key}" if key else ""}
        self.configure(values=list(self.rows.values()))
        super().set(self.rows[key])

    def seek(self, char, keysym, closed=False):
        """Go to the first name that starts with what was just typed."""
        if not char or not char.isprintable() or closed and self.instate(["disabled"]):
            return
        self.sought += char.casefold()
        if self.due:
            self.after_cancel(self.due)
        self.due = self.after(TYPING, self.forget)
        at = next((i for i, name in enumerate(self.rows.values()) if name.casefold().startswith(self.sought)), None)
        if at is None:
            return
        if closed:
            super().set(list(self.rows.values())[at])
            self.event_generate("<<ComboboxSelected>>")
            return
        box = f"{self.tk.call('ttk::combobox::PopdownWindow', self)}.f.l"
        self.tk.call(box, "selection", "clear", 0, "end")
        for words in (("selection", "set"), ("activate",), ("see",)):
            self.tk.call(box, *words, at)

    def forget(self):
        self.sought, self.due = "", None

    def destroy(self):
        if self.due:
            self.after_cancel(self.due)
        super().destroy()


class Ticks(Pick):
    """Several of NAMES at once, ticked in a window of their own. It looks like the other lists, and a click opens the window."""

    def __init__(self, menu, parent, title, names, value="", width=16, blank=None, every=None):
        """EVERY: the words for all of them. `start`: what the window ticks when nothing is chosen yet."""
        self.menu, self.title, self.names, self.every, self.start = menu, title, told_apart(names), every, ""
        super().__init__(parent, {}, value, width, blank)
        for press in ("<Button-1>", "<Down>", "<space>", "<Return>"):
            self.bind(press, self.open)
        for turn in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind(turn, lambda event: "break")

    def seek(self, *_, **__):
        pass

    def split(self, key):
        """The numbers in KEY that have a name, and the others."""
        found = [int(n) for n in key.split()]
        return [n for n in found if n in self.names], [n for n in found if n not in self.names]

    def join(self, chosen, rest):
        return " ".join(map(str, [*chosen, *rest]))

    def caption_of(self, number):
        return self.caption(str(number))

    def caption(self, key):
        if not key:
            return self.blank or ""
        chosen, rest = self.split(key)
        words = [self.names[n] for n in chosen] + [f"Number {n}" for n in rest]
        if self.every and not rest and len(chosen) == len(self.names):
            return self.every
        if len(words) > 2:
            return f"{len(words)} chosen"
        return ", ".join(words) or "None"

    def set(self, value):
        key = str(value)
        self.rows = {key: self.caption(key)}
        super().set(key)

    def offer(self, names, value=None):
        if names:
            self.names = told_apart(names)
        self.set(self.get() if value is None else value)

    def open(self, event=None):
        if self.instate(["disabled"]):
            return "break"
        under = self.winfo_toplevel()
        window, body = self.menu.dialog(under, self.title)
        chosen, rest = self.split(self.get() or self.start)
        frame = tk.Frame(body, bg=NIGHT)
        frame.pack()
        ticks, deep = {}, 12
        for i, (n, name) in enumerate(self.names.items()):
            ticks[n] = tk.BooleanVar(window, value=n in chosen)
            tk.Checkbutton(frame, text=name, variable=ticks[n], bg=NIGHT, fg=GOLD, selectcolor=WELL, anchor="w", highlightthickness=0,
                           activebackground=WELL, activeforeground=GOLD, font=("Helvetica", -15)).grid(
                row=i % deep, column=i // deep, sticky="w", padx=8)

        def done(value):
            window.destroy()
            self.set(value)
            self.event_generate("<<ComboboxSelected>>")
        bar = tk.Frame(body, bg=NIGHT)
        bar.pack(pady=(8, 0))
        if self.blank is not None:
            self.menu.button(bar, self.blank, lambda: done("")).pack(side="left", padx=3)
        else:
            self.menu.button(bar, "Cancel", window.destroy).pack(side="left", padx=3)
        self.menu.button(bar, "All", lambda: [tick.set(True) for tick in ticks.values()]).pack(side="left", padx=3)
        self.menu.button(bar, "Clear", lambda: [tick.set(False) for tick in ticks.values()]).pack(side="left", padx=3)
        self.menu.button(bar, "Done", lambda: done(self.join([n for n, tick in ticks.items() if tick.get()], rest))).pack(
            side="left", padx=3)
        self.menu.show(window)
        return "break"


class Flags(Ticks):
    """Ticks kept as one number, a bit for each of NAMES, a list. Bits past the list stay as they were."""

    def __init__(self, menu, parent, title, names, value="", **more):
        super().__init__(menu, parent, title, dict(enumerate(names)), value, **more)

    def split(self, key):
        number = int(key or 0)
        return [n for n in self.names if number >> n & 1], [n for n in range(16) if n not in self.names and number >> n & 1]

    def join(self, chosen, rest):
        return str(sum(1 << n for n in (*chosen, *rest)))


class Item(ttk.Frame):
    """One item by name, with Find to choose it from PAGE's list of items (areaeditpicker) and Clear to take it off.
    SLOT: only what goes in that slot."""

    def __init__(self, page, parent, window, title, value, slot=None, width=20):
        super().__init__(parent)
        self.page, self.window, self.title, self.slot = page, window, title, slot
        self.shown = ttk.Entry(self, width=width, state="readonly")
        self.shown.pack(side="left", padx=(0, 3))
        page.menu.button(self, "Find", self.find).pack(side="left")
        page.menu.button(self, "Clear", lambda: self.set("")).pack(side="left", padx=3)
        self.set(value)

    def get(self):
        return self.value

    def set(self, value):
        from . import areaeditstory as story
        self.value = str(value)
        words = ""
        if self.value:
            try:
                words = self.page.item(story.parse_item(self.value))
                number, _, name = words.partition("   ")
                words = f"{name}  ({number})"
            except (ValueError, KeyError, OSError):
                words = self.value
        self.shown.configure(state="normal")
        self.shown.delete(0, "end")
        self.shown.insert(0, words)
        self.shown.configure(state="readonly")

    def find(self):
        from . import areaeditpicker, areaeditstory as story
        window, body = self.page.menu.dialog(self.window, self.title)
        lists = tk.Frame(body, bg=NIGHT)
        lists.pack()
        source = areaeditpicker.Items(self.page, lists, False, False, slot=self.slot)

        def choose(event=None):
            if source.curselection():
                self.set(story.item_id(source.shown[source.curselection()[0]]))
                window.destroy()
        source.bind("<Double-Button-1>", choose)
        window.bind("<Return>", choose)
        self.page.menu.button(body, "Choose", choose).pack(pady=(6, 0))
        self.page.menu.show(window)
        source.search.focus_set()
