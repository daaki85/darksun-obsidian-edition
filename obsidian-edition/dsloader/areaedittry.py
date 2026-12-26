"""The area editor's Try the talk: a conversation clicked through as the game shows it, without starting the game."""
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk

from . import areaeditmedia, areas, areatalk, areatry, isles
from .areaeditstory import item_id, parse
from .editormenu import AMBER, GOLD, INK, NIGHT, WELL

WIDE, HIGH = 620, 250  # the talk's box
SIDE = 330
MORE = "MORE"
COLOURS = {"said": INK, "voice": "#c9e6ff", "told": GOLD, "asked": INK, "done": "#9188ac"}
BEFORE = {"voice": "Someone else: ", "told": "Message box: "}


def wrapped(font, text, width):
    """TEXT in rows of at most WIDTH pixels of the game's FONT at double size."""
    rows, row, wide = [], "", 0
    for word in text.split():
        size = sum(2 * font.glyph(ch)[0] for ch in word + " ")
        if row and wide + size > width:
            rows.append(row)
            row, wide = "", 0
        row, wide = f"{row} {word}".strip(), wide + size
    return [*rows, row]


def paragraph(menu, text, colour, width):
    lines = [menu.text(row or " ", colour) for row in wrapped(menu.font, text, width)]
    step = lines[0].height + 2
    image = Image.new("RGBA", (max(line.width for line in lines), step * len(lines)))
    for i, line in enumerate(lines):
        image.paste(line, (0, i * step))
    return ImageTk.PhotoImage(image)


def shown(replies, more):
    """The replies that the game's box shows at once: five, and after a click on MORE the last five."""
    return replies[-areatalk.SHOWN:] if more else replies[:areatalk.SHOWN]


def portrait(dialog, actor, face):
    """Whose picture stands beside the words, or None when the game picks it."""
    stock, number = dialog.stock, dialog.editor.placed[dialog.editor.selected][4]
    ref = dialog.editor.borrowed.refs.get(abs(number))
    if face == "Automatic" and isinstance(ref, dict) and ref.get("art", "").split("/")[-1] in isles.FIGURES:
        face = isles.key(ref)
    chunks = dict(stock.scripts)
    try:
        number = int(face) if face.isdigit() else isles.portrait(stock, chunks, face)
        return ImageTk.PhotoImage(areaeditmedia.face_picture(stock, chunks["PORT", number]))
    except areaeditmedia.ERRORS:
        return None


class TryTalk:
    def __init__(self, dialog, actor, raw, face="Automatic"):
        """RAW: the talk as it stands in the writer's box."""
        self.dialog, self.menu = dialog, dialog.menu
        test = dialog.editor.test
        world = areatry.World(dialog.stock.game, test["hour"], test["on"], rest=dialog.data.get("rest", {}).get("allowed", True))
        self.trial = areatry.Trial(parse(raw, True), world, actor.get("mood") == "merchant", self.item_words)
        self.window, body = self.menu.dialog(dialog.window, "Try the talk")
        self.more = False
        bar = tk.Frame(body, bg=NIGHT)
        bar.pack(side="bottom", pady=(8, 0))
        for label, command in (("Back", self.trial.back), ("Talk again", self.trial.again), ("Start over", self.trial.over)):
            self.menu.button(bar, label, lambda c=command: self.do(c)).pack(side="left", padx=3)
        self.menu.button(bar, "Edit this line", self.edit).pack(side="left", padx=3)
        self.menu.button(bar, "Close", self.window.destroy).pack(side="left", padx=3)
        left, right = tk.Frame(body, bg=NIGHT), tk.Frame(body, bg=NIGHT)
        left.pack(side="left", anchor="n")
        right.pack(side="left", anchor="n", padx=(12, 0))
        self.where = tk.Label(left, bg=NIGHT, fg=GOLD, font=("Helvetica", -13), anchor="w")
        self.where.pack(fill="x")
        box = tk.Frame(left, bg=WELL)
        box.pack()
        self.face = portrait(dialog, actor, face)
        if self.face:
            tk.Label(box, image=self.face, bg=WELL).pack(side="left", anchor="n", padx=8, pady=8)
        self.wide = WIDE - (self.face.width() + 16 if self.face else 0)
        self.board, _ = self.scroller(box, self.wide, HIGH)
        verb = "do" if dialog.stock.game == "wotr" else "say"  # (as each game asks)
        self.menu.label(left, f"What do you {verb}?", AMBER).pack(pady=(8, 2))
        self.answers = tk.Frame(left, bg=NIGHT, width=WIDE, height=190)
        self.answers.pack_propagate(False)
        self.answers.pack()
        self.menu.label(right, "Story and party", AMBER).pack()
        tk.Label(right, text="Change anything here to see how the talk answers it.", bg=NIGHT, fg=INK,
                 font=("Helvetica", -13)).pack()
        self.list, self.inside = self.scroller(right, SIDE, HIGH + 190, True)
        self.fields, self.typed = {}, []
        for control in self.controls():
            self.field(control)
        self.draw()
        self.menu.show(self.window)

    def scroller(self, parent, width, height, holds=False):
        """A canvas with its scrollbar, and with HOLDS a frame in it."""
        canvas = tk.Canvas(parent, bg=WELL, width=width, height=height, highlightthickness=0, yscrollincrement=20)
        scroll = ttk.Scrollbar(parent, command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left")
        scroll.pack(side="left", fill="y")
        inside = tk.Frame(canvas, bg=WELL) if holds else None

        def turn(event):
            x, y = canvas.winfo_rootx(), canvas.winfo_rooty()
            if x <= event.x_root < x + canvas.winfo_width() and y <= event.y_root < y + canvas.winfo_height():
                canvas.yview_scroll(-2 if event.num == 4 or event.delta > 0 else 2, "units")
        for event in "<MouseWheel>", "<Button-4>", "<Button-5>":
            self.window.bind(event, turn, add=True)
        if inside:
            canvas.create_window(0, 0, anchor="nw", window=inside)
            inside.bind("<Configure>", lambda e: canvas.configure(
                scrollregion=(0, 0, width, max(height, inside.winfo_reqheight()))))
        return canvas, inside

    def item_words(self, ref):
        if isinstance(ref, dict) and "item" in ref:
            return self.dialog.data.get("items", {}).get(ref["item"], {}).get("name", item_id(ref))
        name = self.dialog.stock.names.get(ref) if isinstance(ref, int) else None
        return name or str(item_id(ref))

    # ---- what is so ----
    def controls(self):
        return areatry.controls(self.trial.lines, self.trial.world, self.item_words, self.dialog.stock.names)

    def field(self, control):
        row = tk.Frame(self.inside, bg=WELL)
        row.pack(anchor="w", fill="x", padx=4)
        if isinstance(control.value, bool):
            value = tk.BooleanVar(row, control.value)
            tk.Checkbutton(row, text=control.words, variable=value, bg=WELL, fg=INK, selectcolor=NIGHT, anchor="w",
                           activebackground=NIGHT, activeforeground=GOLD, highlightthickness=0, wraplength=SIDE - 40,
                           justify="left", font=("Helvetica", -14), command=lambda: self.set(control, value.get())).pack(side="left")
        else:
            value = tk.StringVar(row, str(control.value))
            entry = tk.Entry(row, textvariable=value, width=6, bg=NIGHT, fg=GOLD, insertbackground=INK, relief="flat",
                             font=("Helvetica", -14))
            entry.pack(side="left", padx=(2, 6), pady=2)
            tk.Label(row, text=control.words, bg=WELL, fg=INK, wraplength=SIDE - 90, justify="left",
                     font=("Helvetica", -14)).pack(side="left")
            for event in "<Return>", "<FocusOut>":
                entry.bind(event, lambda e: self.number(control, value))
            entry.bind("<KeyRelease>", lambda e: value.get().isdigit() and self.number(control, value))  # (at once)
            self.typed.append((control, value))
        self.fields[control.kind, control.key] = value

    def number(self, control, value):
        """Take the number typed, or put the old one back."""
        now = self.trial.world.value(control.kind, control.key)
        try:
            wanted = areas.number(int(value.get()), 0, 23 if control.kind == "hour" else areatry.MOST)
        except ValueError:
            self.window.bell()
            value.set(str(now))
            return
        if wanted != now:
            self.more = False
            self.trial.change(control, wanted)
            self.draw()

    def take_typed(self):
        """Take a number that still stands in its box: a click elsewhere doesn't always leave the box first (#1623)."""
        for control, value in self.typed:
            self.number(control, value)

    def set(self, control, value):
        self.take_typed()
        self.more = False
        self.trial.change(control, value)
        self.draw()

    # ---- the talk ----
    def pick(self, reply):
        """Give REPLY, unless a number just typed took it away."""
        self.take_typed()
        if reply in self.trial.replies:
            self.do(self.trial.choose, reply)

    def do(self, command, *args):
        self.take_typed()
        self.more = False
        command(*args)
        self.draw()

    def draw(self):
        trial = self.trial
        for control in self.controls():
            self.fields[control.kind, control.key].set(
                control.value if isinstance(control.value, bool) else str(control.value))
        self.where.configure(text=f"Line {trial.line} of {len(trial.lines)}" if trial.line else "")
        self.board.delete("all")
        self.board.photos, y = [], 8
        for kind, words in [*trial.heard, *([("done", trial.ended)] if trial.ended else [])]:
            photo = paragraph(self.menu, BEFORE.get(kind, "") + words, COLOURS[kind], self.wide - 20)
            self.board.photos.append(photo)
            self.board.create_image(10, y, image=photo, anchor="nw")
            y += photo.height() + 8
        self.board.configure(scrollregion=(0, 0, self.wide, max(y, HIGH)))
        self.board.yview_moveto(0)
        for widget in self.answers.winfo_children():
            widget.destroy()
        for reply in shown(trial.replies, self.more):
            self.answer(reply.words, lambda r=reply: self.pick(r))
        if len(trial.replies) > areatalk.SHOWN:
            self.answer(MORE, self.turn, GOLD)

    def answer(self, words, command, colour=INK):
        """One reply, lit under the pointer as in the game."""
        plain, lit = (paragraph(self.menu, words, each, WIDE - 30) for each in (colour, AMBER))
        label = tk.Label(self.answers, image=plain, bg=NIGHT, bd=0, cursor="hand2")
        label.photos = plain, lit
        label.pack(anchor="w", padx=14, pady=3)
        label.bind("<Enter>", lambda e: label.configure(image=lit))
        label.bind("<Leave>", lambda e: label.configure(image=plain))
        label.bind("<Button-1>", lambda e: command())

    def turn(self):
        self.take_typed()
        self.more = not self.more
        self.draw()

    def edit(self):
        """Back to the writer, at the line that shows."""
        line = self.trial.line
        self.window.destroy()
        if line:
            self.dialog.jump(line)

