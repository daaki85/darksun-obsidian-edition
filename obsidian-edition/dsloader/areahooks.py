"""Additions to the game's own scripts that read and change a layout's flags.

A question joins a stock menu, and a hook runs before a stock command. Each leaves the script's
old offsets alone: the command becomes a jump to a copy after the script's end, beside the new part.
The new part is never a script of its own: the game clears every local (kinds 1, 2 and 14) when it
loads another script and again when it comes back (DSUN.EXE 0D0BEh, called from 09BC8h), and with them what
a talk has said or how a scene stands.
"""
from . import areas, areastory, gpl, kalzith, pensasks

# These read the character acting or a script object. No one is acting in the middle of a stock scene.
PERSONAL = ("class", "race", "check", "skill")
LOCALS = (1, 2, 14)  # words of text, numbers and yes or no


def build(story):
    for question in story.layout.get("questions", []):
        from . import areaanswers
        if areaanswers.STORY & question.keys():
            ask(story, question)
    for spec in story.layout.get("hooks", []):
        hook(story, spec)


def nodes(layout):
    """Every question and hook with tests or actions, each with its label, for Check area."""
    for question in layout.get("questions", []):
        yield question, f"Question {question.get('question', '')}"
    for spec in layout.get("hooks", []):
        yield spec, f"Script {spec.get('script')}"


def fields(chunks):
    # (the sequel's scripts have no table of field types)
    return next((v for (kind, _), v in chunks.items() if kind == "GPLX"), b"")[gpl.FIELD_TYPES_AT:]


def script_key(chunks, n):
    key = ("GPL ", areas.number(n, 1, 32767))
    if key not in chunks:
        raise ValueError(f"No script {n} in this game")
    return key


def store(chunks, key, data):
    if len(data) > pensasks.LONGEST:
        raise ValueError(f"Stock script GPL {key[1]} exceeds {pensasks.LONGEST} bytes")
    gpl.decode(data, fields(chunks))
    chunks[key] = data


def refuse_locals(ops, script, n):
    """Refuse the new commands of SCRIPT beside script N's OPS if they change the numbers N keeps."""
    def used(tree):
        return {(kind, i) for kind, i in areastory.variables(tree) if kind in LOCALS}
    if used(ops) & used(script.items):
        raise ValueError(f"Script {n} keeps its own numbers where a member test or an item gift would. "
                         "Put those in a trigger and test its flag here.")


def speaker(ops, at):
    """The face showing at place AT (54h), so a message clears it and gives it back. None when the
    part AT is in doesn't set one, or sets it on another branch."""
    faces = [None]  # one for each open branch
    for op in ops:
        if op.at >= at:
            break
        if op.code == 0x3E:
            faces.append(None)
        elif op.code == 0x3F:
            faces[-1] = None
        elif op.code == 0x67 and len(faces) > 1:
            faces.pop()
        elif op.code in (0x15, 0x19, 0x31) and len(faces) == 1:
            faces = [None]
        elif op.code == 0x54:
            faces[-1] = op.args[0][1] if op.args[0][0] == "n" else None
    return next((face for face in reversed(faces) if face is not None), None) or None


def ask(story, question):
    if story.stock.game != "sl":
        raise ValueError("Stock questions require Shattered Lands")
    areastory.keys(question, "menu beside question answer if unless actions ends all")
    chunks = story.chunks
    key = script_key(chunks, question["menu"])
    ops = gpl.decode(chunks[key], fields(chunks))
    places = [(op, following.at, i) for op, following in zip(ops, ops[1:]) if op.code == 0x48
              for i, reply in enumerate(op.args[0]["replies"])
              if reply["text"][0] == "str" and reply["text"][1].strip() == question["beside"]]
    if not places or len(places) > 1 and question.get("all") is not True:
        raise ValueError(f"Expected one menu with {question['beside']} in GPL {key[1]}, found {len(places)}")
    ends = question.get("ends") is True
    # (a menu is a part of its own, called with the speaker's face up)
    faces = {op.args[0][1] for op in ops if op.code == 0x54 and op.args[0][0] == "n"} - {0}
    shown = story.condition(question)
    text = "  " + areastory.words(question["question"], 65)

    def reply(way_out=None):
        script = kalzith._Script()
        script.say(areastory.words(question["answer"]))
        if any("message" in action for node in [question, *areastory.branches(question)]
               for action in node.get("actions", [])):
            script.page()  # (a message clears the window for itself)
        story.actions(script, {"actions": question.get("actions", [])})
        if way_out is None:
            script.op(0x15)
        else:
            areastory.command(script, 0x64, way_out)
        return script
    for op, resume, i in places:
        # (the offsets hold from one menu to the next: a script only ever grows at its end)
        replies = op.args[0]["replies"]
        if len(replies) >= 24:
            raise ValueError("Stock answer menu is full")
        out = bytearray(chunks[key])
        start = len(out)
        story.talk_face = speaker(ops, op.at) or (faces.copy().pop() if len(faces) == 1 else None)
        script = reply(way_out(ops, replies[-1]["goto"][1]) if ends else None)
        out += script.bytes(base=start, end=False)
        if not ends:
            refuse_locals(ops, script, key[1])
        replies.insert(i, {"text": ("str", text), "goto": ("n", start), "before": [], "after": [], "if": shown})
        menu = len(out)
        out += gpl.encode_op(op) + areas._command(0x64, resume)
        gpl.put_jumps(out, chunks[key], fields(chunks), [(op.at, menu)])
        store(chunks, key, bytes(out))
    story.talk_face = None


def way_out(ops, goodbye):
    """Where a menu's last reply closes it, past its farewell (Laussa's: GPL 78 at 1C12h)."""
    return next(op.at for op in ops if op.at >= goodbye and op.code != 0x4F)


def place(ops, before, n):
    """The index in OPS of the command a hook goes before: its offset, or the words it says."""
    if isinstance(before, str):
        found = [i for i, op in enumerate(ops) if op.code == 0x4F and op.args[1][0] == "str"
                 and op.args[1][1].strip() == before.strip()]
        if len(found) != 1:
            raise ValueError(f"Expected one line {before!r} in script {n}, found {len(found)}")
        return found[0]
    found = [i for i, op in enumerate(ops) if op.at == before]
    if not found:
        raise ValueError(f"No command at {before} in script {n}")
    return found[0]


def hook(story, spec):
    areastory.keys(spec, "script before if unless actions instead")
    if "script" not in spec or "before" not in spec:
        raise ValueError("Give a hook its script and the line or offset it goes before")
    if not spec.get("actions"):
        raise ValueError("Give a hook an action")
    for node in [spec, *areastory.branches(spec)]:
        for _, test in areastory.conditions(node):
            if isinstance(test, dict) and next(iter(test)) in PERSONAL:
                raise ValueError(f"Nobody is acting in a stock scene. Use member, not {next(iter(test))}.")
    chunks = story.chunks
    key = script_key(chunks, spec["script"])
    data = chunks[key]
    ops = gpl.decode(data, fields(chunks))
    first = place(ops, spec["before"], key[1])
    last = first
    if ops[first].code in (0x3E, 0x3F, 0x63):
        raise ValueError("A hook can't go between a test and its branch")
    if ops[first].code == 0x18:
        last += 1  # A test and the branch reading it move together.
    end = ops[last+1].at if last + 1 < len(ops) else len(data)
    moved = len(data)
    out = bytearray(data)
    # The moved commands byte for byte: every jump in a script names a place in it, not a distance.
    out += data[ops[first].at:end] + areas._command(0x64, end)
    start = len(out)
    tests = {k: spec[k] for k in ("if", "unless") if k in spec}

    script = kalzith._Script()

    def body():
        if spec.get("instead") is True:
            refuse_locals(ops, script, key[1])  # (only the tests come before the scene again)
        story.actions(script, {"actions": spec["actions"]})
        if spec.get("instead") is True:
            script.op(0x31)
    story.talk_face = speaker(ops, ops[first].at)
    story.guarded(script, tests, body)
    areastory.command(script, 0x64, moved)
    out += script.bytes(base=start, end=False)
    story.talk_face = None
    if spec.get("instead") is not True:
        refuse_locals(ops, script, key[1])
    gpl.put_jumps(out, data, fields(chunks), [(ops[first].at, start)])
    store(chunks, key, bytes(out))
