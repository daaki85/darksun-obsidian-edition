"""The story window's pages on the game's own scripts: reading them, and adding to them.

A question joins one of the game's conversations and a hook runs before one of its steps
(areahooks). Both start from the step picked on the Read scripts page.
"""
import tkinter as tk
from tkinter import ttk

from . import areahooks
from .editormenu import GOLD, INK, NIGHT, WELL


def read(dialog, at=None):
    from . import areaeditstory as story
    decoded, speakers = story.stock_steps(dialog.stock)
    choices = {f"Area {n}": ("MAS ", n, 0) for k, n in sorted(decoded) if k == "MAS "}
    for n, links in sorted(speakers.items()):
        for script, start, code in sorted(links):
            choices[f"{dialog.item(n)}  {story.STEPS[code]} ({script}, {start})"] = ("GPL ", script, start)
    choices.update({f"Script {n}": (k, n, 0) for k, n in sorted(decoded) if k == "GPL "})
    if at:
        choices[f"Script {at[0]} at {at[1]}"] = ("GPL ", *at)
    row = dialog.row()
    box = dialog.listing(row, choices, 32, 19)
    text = tk.Text(row, width=60, height=22, bg=WELL, fg=INK, wrap="word")
    scroll = ttk.Scrollbar(row, command=text.yview)
    text.configure(yscrollcommand=scroll.set)
    text.pack(side="left")
    scroll.pack(side="left", fill="y")
    shown = {}  # the step at each row of the text

    def show(event=None):
        if not box.curselection():
            return
        kind, n, start = choices[box.get(box.curselection()[0])]
        text.configure(state="normal")
        text.delete("1.0", "end")
        shown.clear()
        entry = None
        for op in decoded[kind, n]:
            first = int(text.index("end-1c").split(".")[0])
            text.insert("end", f"{op.at:5}   {story.step(op)}\n")
            for line in range(first, int(text.index("end-1c").split(".")[0])):
                shown[line] = (kind, n, op, line - first)
            if op.at == start:
                entry = f"{first}.0"
        if entry:
            text.mark_set("insert", entry)
            text.yview(entry)
        text.configure(state="disabled")

    def picked():
        step = shown.get(int(text.index("insert").split(".")[0]))
        if not step or step[0] != "GPL ":
            raise ValueError("Click a step in a script or a person's conversation first.")
        return step

    def add_hook():
        _, n, op, _ = picked()
        hooks = dialog.data.setdefault("hooks", [])
        hooks.append({"script": n, "before": areahooks.named(decoded["GPL ", n], op),
                      "actions": [{"message": "Something new happens."}]})
        last = len(dialog.data.get("questions", [])) + len(hooks) - 1
        dialog.switch(lambda: page(dialog, last))

    def add_question():
        _, n, op, line = picked()
        if op.code != 0x48 or not line:
            raise ValueError("Click one of the answers offered to the player first.")
        words = op.args[0]["replies"][line-1]["text"]
        if words[0] != "str":
            raise ValueError("Click an answer with fixed words.")
        questions = dialog.data.setdefault("questions", [])
        questions.append({"menu": n, "beside": words[1].strip(), "question": "New question?",
                          "answer": "New reply."})
        last = len(questions) - 1
        dialog.switch(lambda: page(dialog, last))

    bar = dialog.row()
    dialog.menu.label(bar, "Click a step, then").pack(side="left")
    dialog.button(bar, "Add before this step", lambda: dialog.attempt(add_hook))
    dialog.button(bar, "Add a question here", lambda: dialog.attempt(add_question))
    box.bind("<<ListboxSelect>>", show)
    first = len(choices) - 1 if at else 0
    box.selection_set(first)
    box.see(first)
    show()


def page(dialog, index=0):
    """What the layout adds to the game's own conversations and scenes, one at a time."""
    from . import areaeditstory as story
    rows = [("questions", i) for i in range(len(dialog.data.get("questions", [])))]
    rows += [("hooks", i) for i in range(len(dialog.data.get("hooks", [])))]
    dialog.menu.label(dialog.body, "Additions to the game's own conversations and scenes", GOLD).pack()
    if not rows:
        dialog.menu.label(dialog.body, "None yet. On Read scripts, click a step and choose what to add.").pack(pady=20)
        return
    kind, i = rows[index]
    node = dialog.data[kind][i]

    def caption(kind, i):
        spec = dialog.data[kind][i]
        return (f"Question {spec.get('question', '')}" if kind == "questions" else
                f"Scene {spec['script']} before {spec['before']}")[:60]

    bar = dialog.row()
    choice = ttk.Combobox(bar, values=[f"{n}  {caption(*row)}" for n, row in enumerate(rows, 1)],
                          state="readonly", width=54)
    choice.current(index)
    choice.pack(side="left")

    def select(event):
        chosen = choice.current()
        choice.current(index)
        dialog.switch(lambda: page(dialog, chosen))
    choice.bind("<<ComboboxSelected>>", select)

    def remove():
        if not dialog.lets_go():
            return
        del dialog.data[kind][i]
        if not dialog.data[kind]:
            del dialog.data[kind]
        dialog.flush = None
        dialog.switch(lambda: page(dialog))
    dialog.button(bar, "Remove", remove)

    labels = ({"menu": "Conversation script", "beside": "Placed before the answer", "question": "The party asks",
               "answer": "The reply"} if kind == "questions" else
              {"script": "Script", "before": "Before the step or line"})
    form = tk.Frame(dialog.body, bg=NIGHT)
    form.pack()
    fields = {}
    for row, (key, label) in enumerate(labels.items()):
        dialog.menu.label(form, label).grid(row=row, column=0, sticky="w", padx=5)
        fields[key] = dialog.menu.entry(form, 60)
        fields[key].insert(0, str(node.get(key, "")))
        fields[key].grid(row=row, column=1, pady=2)
    switches = ({"ends": "Ends the talk", "all": "In every menu with that answer"} if kind == "questions" else
                {"instead": "The original scene stops here"})
    bar = dialog.row()
    ticks = {}
    for key, label in switches.items():
        ticks[key] = tk.BooleanVar(bar, value=node.get(key, False))
        tk.Checkbutton(bar, text=label, variable=ticks[key], bg=NIGHT, fg=GOLD, selectcolor=WELL).pack(side="left")

    if kind == "hooks" and isinstance(node["before"], int):
        def read_it():
            dialog.kept()  # (what the fields say now, not what the page opened with)
            n, at = (dialog.data[kind][i][key] for key in ("script", "before"))
            ops = story.stock_steps(dialog.stock)[0].get(("GPL ", n))
            if ops is None:
                raise ValueError(f"No script {n}")
            if isinstance(at, str):
                at = ops[areahooks.place(ops, at, n)].at
            dialog.switch(lambda: dialog.read((n, at)))
        dialog.button(bar, "Read it", lambda: dialog.attempt(read_it))
    dialog.menu.label(dialog.body, "Bring a group in: spawn Name at X Y, X Y   "
                      "Move it on: send Name to AREA X Y").pack()
    text = dialog.writer("\n".join(story.instructions(node)), False, acting=kind == "questions")

    def store():
        values = {key: field.get().strip() for key, field in fields.items()}
        number = "menu" if kind == "questions" else "script"
        values[number] = int(values[number])
        if kind == "hooks" and values["before"].isdigit() and values["before"] != node["before"]:
            values["before"] = int(values["before"])
        kept = {key: node[key] for key in node.keys() - labels.keys() - switches.keys() - {"if", "unless", "actions"}}
        dialog.data[kind][i] = {**values, **kept, **story.parse(text.get("1.0", "end"), False),
                                **{key: True for key, tick in ticks.items() if tick.get()}}
    dialog.flush = store
