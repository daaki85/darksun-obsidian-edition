"""Additions to the game's own scripts that read and change a layout's flags.

A question joins a stock menu, a hook runs before a stock command, and an obelisk joins the stops of
Llod's Rod. Each leaves the script's old offsets alone: the command becomes a jump to a copy after the
script's end, beside the new part.
The new part is no script of its own: the game clears every local (kinds 1, 2 and 14) when it
loads another script and again when it comes back (DSUN.EXE 0D0BEh, called from 09BC8h), and with them what
a talk has said or how a scene stands. Only a scene played instead of the game's, after which nothing of the
script runs, may be one, and is when the game's script has no room for it (the arena's announcer, GPL 2).
"""
from . import areas, areastory, gpl, kalzith, pensasks

# These read the character acting or a script object. No one is acting in the middle of a stock scene.
PERSONAL = ("class", "race", "check", "skill")
THIS_AREA = ("var", 0x89, 40)
LOCALS = (1, 2, 14)  # words of text, numbers and yes or no
# Both games' answer windows cut an answer of more than 50 characters, our two spaces among them (DSUN.EXE 7CF1Bh,
# the sequel's 87C4Ch). Shattered Lands' layouts may already have longer ones.
LONGEST_QUESTION = {"sl": 65, "wotr": 48}
ROD = 82  # Llod's Rod's script (SL)
ROD_STAYS = "Never mind, I'll stay here."  # its last reply when it lists the lit obelisks
ROD_STOP = ("var", 7, 71)  # the map it goes to
ROD_LIT = [("expr", [("var", 0x82, 0), "+", ("var", 0x82, 1)]), ("var", 2, 2)]  # it adds the lit ones up in two halves
SCENE_ROOM = 80  # bytes a hook's tests, jumps and moved command take beside its scene (Draj's arena: 38)


def build(story):
    for question in story.layout.get("questions", []):
        from . import areaanswers
        if story.stock.game != "sl" or areaanswers.STORY & question.keys():
            ask(story, question)
    for spec in story.layout.get("hooks", []):
        hook(story, spec)
    for spec in story.layout.get("shifts", []):
        shift(story, spec)
    if "obelisk" in story.layout:
        obelisk(story, story.layout["obelisk"])


def nodes(layout):
    """Every question and hook with tests or actions, each with its label, for Check area."""
    for question in layout.get("questions", []):
        yield question, f"Question {question.get('question', '')}"
    for spec in layout.get("hooks", []):
        yield spec, f"Script {spec.get('script')}"
    for spec in layout.get("shifts", []):
        flag = spec.get("flag")
        yield ({"if": flag, "actions": [{"set": flag}]} if flag else spec), f"Shift of {spec.get('object')}"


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
        raise ValueError(f"Stock script {key[0].strip()} {key[1]} exceeds {pensasks.LONGEST} bytes")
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
    areastory.keys(question, "menu beside question answer if unless actions ends all")
    chunks = story.chunks
    key = script_key(chunks, question["menu"])
    ops = gpl.decode(chunks[key], fields(chunks))
    ends = question.get("ends") is True
    text = areastory.words(question["question"], LONGEST_QUESTION[story.stock.game])
    # (a menu is a part of its own, called with the speaker's face up)
    faces = {op.args[0][1] for op in ops if op.code == 0x54 and op.args[0][0] == "n"} - {0}

    def reply(op):
        story.talk_face = speaker(ops, op.at) or (faces.copy().pop() if len(faces) == 1 else None)
        script = kalzith._Script()
        script.say(areastory.words(question["answer"]))
        if any("message" in action for node in [question, *areastory.branches(question)]
               for action in node.get("actions", [])):
            script.page()  # (a message clears the window for itself)
        story.actions(script, {"actions": question.get("actions", [])})
        if ends:
            areastory.command(script, 0x64, way_out(ops, op.args[0]["replies"][-1]["goto"][1]))
        else:
            script.op(0x15)
        return script
    put_reply(chunks, key, question["beside"], text, story.condition(question),
              reply, every=question.get("all") is True, returns=not ends)
    story.talk_face = None


def put_reply(chunks, key, beside, text, shown, build, every=False, returns=True):
    """The reply TEXT, shown on the test SHOWN, above BESIDE in the stock script KEY's menu (EVERY: in each menu
    that has it). BUILD(the menu's command) gives its script, with its own way back: 15h if it RETURNS to the menu."""
    ops = gpl.decode(chunks[key], fields(chunks))
    places = [(op, following.at, i) for op, following in zip(ops, ops[1:]) if op.code == 0x48
              for i, reply in enumerate(op.args[0]["replies"])
              if reply["text"][0] == "str" and reply["text"][1].strip() == beside]
    if not places or len(places) > 1 and not every:
        raise ValueError(f"Expected one menu with {beside} in GPL {key[1]}, found {len(places)}")
    for op, resume, i in places:
        # (the offsets hold from one menu to the next: a script only ever grows at its end)
        replies = op.args[0]["replies"]
        if len(replies) >= 24:
            raise ValueError("Stock answer menu is full")
        out = bytearray(chunks[key])
        start = len(out)
        script = build(op)
        out += script.bytes(base=start, end=False)
        if returns:
            refuse_locals(ops, script, key[1])
        replies.insert(i, {"text": ("str", "  " + text), "goto": ("n", start), "before": [], "after": [], "if": shown})
        menu = len(out)
        out += gpl.encode_op(op) + areas._command(0x64, resume)
        gpl.put_jumps(out, chunks[key], fields(chunks), [(op.at, menu)])
        store(chunks, key, bytes(out))


def obelisk(story, spec):
    """Another stop for Llod's Rod: this map's obelisk, once the flag SPEC names is set. The game's six have a reply
    each in the Rod's menu, a place in the count of the lit ones and one in the list that moves the party."""
    if story.stock.game != "sl":
        raise ValueError("Llod's Rod is in Shattered Lands")
    areastory.keys(spec, "flag reply name at")
    x, y = spec["at"]
    areas.square(x, y)
    area, lit = story.layout["area"], {"if": spec["flag"]}
    chunks, key = story.chunks, script_key(story.chunks, ROD)

    def chosen(_):
        script = kalzith._Script()
        areastory.command(script, 0x16, area, ROD_STOP)
        script.op(0x0a, ("var", 0x81, 2), ("str", areastory.words(spec["name"])))
        script.op(0x15)
        return script
    # (it sets the script's own words as the game's replies do, so put_reply isn't asked to refuse that)
    put_reply(chunks, key, ROD_STAYS, areastory.words(spec["reply"], 65), story.condition(lit), chosen, returns=False)

    def before(found, actions):
        ops = gpl.decode(chunks[key], fields(chunks))
        script = kalzith._Script()
        actions(script)
        insert(chunks, key, ops, next(i for i in range(len(ops)) if found(ops, i)), script)
    half = ("expr", [("var", 0x82, 1), "+", ("n", 1)])
    before(lambda ops, i: ops[i].code == 0x16 and ops[i].args == ROD_LIT,
           lambda script: story.guarded(script, lit, lambda: areastory.command(script, 0x16, half, ("var", 2, 1))))
    # (before the command ahead of the list: 17h holds the number its 27h cases read, and a jump may not keep it)
    there = ("expr", [("var", 0x87, ROD_STOP[2]), "==", ("n", area)])
    before(lambda ops, i: ops[i+1].code == 0x17 and ops[i+1].args == [("var", 0x87, ROD_STOP[2])],
           lambda script: script.when(there, lambda: areastory.command(script, 0x5e, gpl.PARTY, area, x, y, 0)))


def way_out(ops, goodbye):
    """Where a menu's last reply closes it, past its farewell (Laussa's: GPL 78 at 1C12h)."""
    return next(op.at for op in ops if op.at >= goodbye and op.code != 0x4F)


def named(ops, op):
    """What a hook before OP is given as, for `place`: the words it says, which tell a reader more than its offset, or
    the offset where another line says the same or the words are a number."""
    if op.code == 0x4F and op.args[1][0] == "str":
        said = op.args[1][1].strip()
        same = [o for o in ops if o.code == 0x4F and o.args[1][0] == "str" and o.args[1][1].strip() == said]
        if said and not said.isdigit() and len(same) == 1:
            return said
    return op.at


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


def ending(ops, first):
    """How the part of a script that OPS[FIRST] is in ends: 31h, or 19h or 15h back to what called it. A scene
    played instead of it ends the same way (31h in a part the map's own script calls ends the arrival with it)."""
    open_tests = 0
    for op in ops[first:]:
        if op.code == 0x3E:
            open_tests += 1
        elif op.code == 0x67:
            open_tests -= 1
        elif op.code in (0x15, 0x19, 0x31) and open_tests <= 0 and op.at > ops[first].at:
            return op.code
    return 0x31


def part(script, start):
    """What SCRIPT does from its item START on, as a script to lay out by itself."""
    alone = kalzith._Script()
    alone.items, alone.subs, alone._n = script.items[start:], dict(script.subs), script._n
    return alone


def apart(story, script, start, name):
    """What SCRIPT does from its item START on, moved to a script of its own that it calls."""
    scene = part(script, start)
    scene.op(0x19)  # (back to the caller: 31h would end the area's arrival with it)
    script.items[start:], script.subs = [], {}
    areastory.command(script, 0x14, 1, story.routine(scene, name, end=False))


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
    tests = {k: spec[k] for k in ("if", "unless") if k in spec}
    script = kalzith._Script()

    def body():
        start = len(script.items)
        if spec.get("instead") is True:
            refuse_locals(ops, script, key[1])  # (only the tests come before the scene again)
            if story.talk_face is None and any("message" in a for node in [spec, *areastory.branches(spec)]
                                               for a in node.get("actions", ()) if isinstance(a, dict)):
                # Narration is nobody's line: "The pens are quiet" came under the face of the last person spoken
                # to on another map (played, 2026-12-23).
                areastory.command(script, 0x54, 0)
        story.actions(script, {"actions": spec["actions"]})
        if spec.get("instead") is True:
            if len(data) + len(part(script, start).bytes(end=False)) + SCENE_ROOM > pensasks.LONGEST:
                apart(story, script, start, f"scene {key[1]} {spec['before']}")
            script.op(ending(ops, first))
    story.talk_face = speaker(ops, ops[first].at)
    story.guarded(script, tests, body)
    story.talk_face = None
    if spec.get("instead") is not True:
        refuse_locals(ops, script, key[1])
    insert(chunks, key, ops, first, script)


def stops(chunks, key, offset, seen=None):
    """Whether what a script calls at OFFSET of the script KEY can come to a 31h, which ends the caller too."""
    seen = set() if seen is None else seen
    ops = gpl.decode(chunks[key], fields(chunks)) if key in chunks else []
    index, ways = {op.at: i for i, op in enumerate(ops)}, [offset]
    while ways:
        at = ways.pop()
        if (key, at) in seen or at not in index:
            continue
        seen.add((key, at))
        op = ops[index[at]]
        if op.code == 0x31:
            return True
        if op.code == 0x14 and call(op) and stops(chunks, *call(op), seen):
            return True
        # (a test's branches both, so a 31h no visit comes to may count: that only puts a command earlier)
        ways += jumps(op)
        if op.code not in (0x15, 0x19, 0x64) and index[at] + 1 < len(ops):
            ways.append(ops[index[at] + 1].at)
    return False


def jumps(op):
    """Where a command may go on, besides the next one: a test's or a case's other way, a part, a menu's replies."""
    if op.code == 0x48:
        return [reply["goto"][1] for reply in op.args[0]["replies"] if reply["goto"][0] == "n"]
    return [op.args[-1][1]] if op.code in (0x13, 0x27, 0x3E, 0x3F, 0x63, 0x64) and op.args[-1][0] == "n" else []


def call(op):
    """The script and offset a 14h names, None when it works them out."""
    offset, n = op.args
    return (("GPL ", n[1]), offset[1]) if offset[0] == n[0] == "n" else None


def arrival_end(chunks, key, ops):
    """The index in OPS, the map script KEY's, of the first command no test holds back that may be its last:
    its 31h, a jump (what follows it was put there by a hook), or one that calls a part ending in 31h."""
    start = branch = 0  # (BRANCH: the offset the branches open here end at)
    for i, op in enumerate(ops):
        if op.at >= branch and op.code not in (0x0E, 0x3E, 0x3F, 0x63, 0x67):
            start = i
        if op.code == 0x31 or op.code == 0x64 and start == i or op.code == 0x14 and call(op) and stops(
                chunks, *call(op)) or op.code == 0x13 and stops(chunks, key, op.args[0][1]):
            return start
        branch = max([branch, *jumps(op)]) if op.code != 0x13 else branch
    return 0


def register(chunks, key, commands):
    """COMMANDS (bytes, no jumps) for the map script KEY, before anything that may end it: its last command, or
    a call to a part that ends in 31h (the sequel's Under Tyr, the Upper castle with the Wyvern Master: a door
    or person added after it was never set). In a script the Loader or a shift has added to, before its jump there."""
    data = chunks[key]
    ops = gpl.decode(data, fields(chunks))
    first = arrival_end(chunks, key, ops)
    if first == len(ops) - 1 and ops[-1].code == 0x31:  # (not the last byte: a jump back to 131h ends with 31h too)
        chunks[key] = data[:-1] + commands + data[-1:]
    elif commands:
        if ops[first].code == 0x31:  # (too short for a jump)
            first = 0
        script = kalzith._Script()
        for op in gpl.decode(commands, b""):
            script.op(op.code, *op.args)
        insert(chunks, key, ops, first, script)


def insert(chunks, key, ops, first, script):
    """Run SCRIPT before the command OPS[FIRST] of the stock script KEY."""
    data, last = chunks[key], first
    if ops[first].code in (0x0E, 0x3E, 0x3F, 0x63):  # (0Eh turns the test before it around)
        raise ValueError("A hook can't go between a test and its branch")
    if ops[first].code == 0x18:
        last += 1  # A test and the branch reading it move together.
    end = ops[last+1].at if last + 1 < len(ops) else len(data)
    moved = len(data)
    # The moved commands byte for byte: every jump in a script names a place in it, not a distance.
    out = bytearray(data) + data[ops[first].at:end] + areas._command(0x64, end)
    start = len(out)
    areastory.command(script, 0x64, moved)
    out += script.bytes(base=start, end=False)
    gpl.put_jumps(out, data, fields(chunks), [(ops[first].at, start)])
    store(chunks, key, bytes(out))


def own_map(story, spec):
    """The game's own map SPEC is about, and its script."""
    area = spec.get("area", story.layout["area"])
    key = "MAS ", areas.number(area, 1, 255)
    if area in areas.FREE[story.stock.game] or key not in story.chunks:
        raise ValueError(f"Area {area} is not one of the game's own maps")
    return area, key


def standing(story, area, obj):
    rows = [row for row in areas.OBJECT.iter_unpack(story.stock.region(area)["ETAB", area]) if abs(row[4]) == obj]
    if not rows:
        raise ValueError(f"No object {obj} stands on area {area}")
    return rows


def dismiss(story, spec):
    """Take some of the game's own people off their map for good once a test holds: its `if` and `unless`
    are tried on each arrival, and nobody is made again (Draj's old slave pens, half empty after the war).
    It comes after the map's own script, for that one can bring more of them. Their rows in the creature table (42)
    come free only once the party is there, so a full map has room for few new people on that arrival."""
    areastory.keys(spec, "object area if unless")
    if not list(areastory.conditions(spec)):
        raise ValueError("Give the hours or a test for the game's own people")
    area, key = own_map(story, spec)
    people = spec["object"] if isinstance(spec["object"], list) else [spec["object"]]
    if not people:
        raise ValueError("Give the object numbers of the people who leave the map")
    script = kalzith._Script()

    def off():
        for obj in people:
            areastory.command(script, 0x5E, -areas.number(obj, 1, 32767), areastory.OFF_MAP, 99, 99, 0)
    for obj in people:
        standing(story, area, obj)
    story.guarded(script, {k: spec[k] for k in ("if", "unless") if k in spec}, off)
    script.op(0x19)
    call = areas._command(0x14, 1, story.routine(script, f"dismiss {area} {people[0]}", end=False))
    if key == story.master:
        story.append(call)
    else:
        register(story.chunks, key, call)


def shift(story, spec):
    """Keep some of the game's own people on their map, or at their usual place, between two hours only.
    The map's own script sees to it as the party arrives. Off the map, it takes everyone with that object
    number, and makes them again where they stood (25h; 5Eh doesn't bring back someone it has taken off,
    and to a square of the same map it only sets them walking straight at it: played 2026-12-22).
    The flag remembers that we took them, so people dead or gone in the story stay so. Of several with one number the counter `left` keeps how many went, so that the ones the party has
    killed don't come back with the rest. Without it they do."""
    if "hours" not in spec:
        dismiss(story, spec)
        return
    areastory.keys(spec, "object area hours flag at away left")
    area, key = own_map(story, spec)
    obj = areas.number(spec["object"], 1, 32767)
    rows = standing(story, area, obj)
    homes = spec.get("at", [[row[0] // areas.SQ, row[1] // areas.SQ] for row in rows])
    away = spec.get("away", [])
    if len(homes) != len(rows) or away and len(away) != len(rows):
        raise ValueError(f"Give object {obj} {len(rows)} square{'s' * (len(rows) > 1)}: one for each person")
    for x, y in [*homes, *away]:
        areas.square(x, y)
    flag, during = spec["flag"], {"hour": spec["hours"]}
    script = kalzith._Script()

    def when_here(body):
        script.when(("expr", ["(", *areastory.absent([obj]), ")", "==", areastory.number(0)]), body)

    left = story.counters.get(spec["left"]) if "left" in spec else None
    if "left" in spec and left is None:
        raise ValueError(f"No counter named {spec['left']}")

    def off():
        # Who is alive on the map, before and after (22h 20, as the arena counts its fighters).
        living = ("op", gpl.Op(0, 0x22, [areastory.number(20), THIS_AREA, areastory.number(0), areastory.number(0)]))
        if left:
            areastory.command(script, 0x16, living, areastory.variable(left, False))
        areastory.command(script, 0x5E, -obj, areastory.OFF_MAP, 99, 99, 0)
        if left:
            areastory.command(script, 0x16, ("expr", [areastory.variable(left), "-", "(", living, ")"]), areastory.variable(left, False))

    def make(squares):
        for n, (x, y) in enumerate(squares):
            def one():
                areastory.command(script, 0x25, -obj, 1, x, y, 6, 0)
            if left:
                script.when(("expr", [areastory.variable(left), ">", areastory.number(n)]), one)
            else:
                one()

    def leave():
        off()
        make(away)
        story.actions(script, {"actions": [{"set": flag}]})

    def back():
        if away:
            off()
        make(homes)
        story.actions(script, {"actions": [{"clear": flag}]})
    story.guarded(script, {"unless": [flag, during]}, lambda: when_here(leave))
    story.guarded(script, {"if": [flag, during]}, (lambda: when_here(back)) if away else back)
    # First, so that the area's script gives the people it makes their talk and orders.
    insert(story.chunks, key, gpl.decode(story.chunks[key], fields(story.chunks)), 0, script)
