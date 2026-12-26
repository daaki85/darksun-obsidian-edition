"""The area editor's window for a creature's own spells: opened from the Magic page of its character sheet."""
import tkinter as tk

from . import areacasts
from .areaeditstory import StoryDialog
from .editormenu import GOLD, NIGHT

ROWS = 14


def row(spell):
    return f"{spell.book.title()} {spell.level}   {spell.name}"


def about(spell):
    """What the computer does with SPELL, for the line under the lists."""
    use = {areacasts.ATTACK: "Cast at the party", areacasts.TOUCH: "Cast at someone beside it",
           areacasts.HEAL: "Cast on itself when hurt"}
    often = "rarely" if spell.weight < 30 else "often" if spell.weight >= 60 else "sometimes"
    return f"{use.get(spell.kind, 'Cast on itself')}, picked {often}"


def pick(menu, root, stock, chosen, level):
    """The numbers of the spells picked for a creature that casts up to LEVEL, from those CHOSEN, or None."""
    known, most = areacasts.choices(stock), areacasts.MOST[stock.game]
    numbers = sorted(known, key=lambda n: (known[n].book != "wizard", known[n].level, known[n].name))
    chosen = [n for n in chosen if n in known]
    window, body = menu.dialog(root, "Spells of its own")
    menu.label(body, f"This creature casts up to level {level}" if level else
               "Give it wizard or priest levels first, or it casts nothing", GOLD).grid(row=0, column=0, columnspan=3, pady=(0, 8))
    boxes, result = [], []
    for column in (0, 2):
        side = tk.Frame(body, bg=NIGHT)
        side.grid(row=1, column=column, sticky="n")
        heading = menu.label(side, "Spells")
        heading.pack(pady=(0, 4))
        boxes.append(StoryDialog.listing(side, [row(known[n]) for n in numbers] if not column else [], 34, ROWS))
    every, own = boxes
    line = menu.label(body, " ")
    line.grid(row=2, column=0, columnspan=3, pady=(8, 0))

    def show(box, held):
        if box.curselection():
            menu.caption(line, about(known[held[box.curselection()[0]]]))

    def fill(at=None):
        menu.caption(heading, f"Its own  {len(chosen)} of {most}", GOLD)
        own.delete(0, "end")
        own.insert("end", *(row(known[n]) for n in chosen))
        if chosen and at is not None:
            own.selection_set(min(at, len(chosen) - 1))

    def add(event=None):
        if not every.curselection():
            return
        n = numbers[every.curselection()[0]]
        if n in chosen:
            menu.caption(line, "It has that spell already")
        elif len(chosen) == most:
            menu.caption(line, f"{most} spells are the most it can have")
        else:
            chosen.append(n)
            fill(len(chosen) - 1)

    def remove(event=None):
        if own.curselection():
            at = own.curselection()[0]
            del chosen[at]
            fill(at)

    def accept():
        result.append(chosen)
        window.destroy()
    middle = tk.Frame(body, bg=NIGHT)
    middle.grid(row=1, column=1, padx=10)
    menu.button(middle, "Add", add).pack(pady=4)
    menu.button(middle, "Remove", remove).pack(pady=4)
    foot = tk.Frame(body, bg=NIGHT)
    foot.grid(row=3, column=0, columnspan=3, pady=(10, 0))
    menu.button(foot, "Keep spells", accept, active=True).pack(side="left", padx=8)
    menu.button(foot, "Cancel", window.destroy).pack(side="left", padx=8)
    every.bind("<<ListboxSelect>>", lambda e: show(every, numbers))
    own.bind("<<ListboxSelect>>", lambda e: show(own, chosen))
    every.bind("<Double-Button-1>", add)
    own.bind("<Double-Button-1>", remove)
    fill()
    menu.asks(window, lambda: list(chosen))
    menu.show(window)
    root.wait_window(window)
    return result[0] if result else None
