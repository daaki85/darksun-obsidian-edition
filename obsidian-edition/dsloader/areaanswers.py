"""Append optional questions to an existing SL dialogue without shifting stock addresses."""
from . import gpl, kalzith, pensasks

# With any of these a question is built with its layout's story (areahooks.ask), which knows the flags.
STORY = {"if", "unless", "actions", "ends", "all"}


def extend(chunks, question):
    from . import areastory, areas
    if STORY & question.keys():
        return
    areastory.keys(question, "menu beside question answer script")
    key = ("GPL ", areas.number(question["menu"], 1, 32767))
    dest = ("GPL ", areas.number(question.get("script", key[1]), 1, 32767))
    original = chunks[key]
    fields = next(v for (k, _), v in chunks.items() if k == "GPLX")[gpl.FIELD_TYPES_AT:]
    ops = gpl.decode(original, fields)
    matches = [(op, nxt.at, i) for op, nxt in zip(ops, ops[1:]) if op.code == 0x48
               for i, reply in enumerate(op.args[0]["replies"])
               if reply["text"][0] == "str" and reply["text"][1].strip() == question["beside"]]
    if len(matches) != 1:
        raise ValueError(f"Expected one matching question in GPL {key[1]}")
    op, resume, index = matches[0]
    replies = op.args[0]["replies"]
    if len(replies) >= 24:
        raise ValueError("Stock answer menu is full")
    response = kalzith._Script()
    response.clear()
    response.say(areastory.words(question["answer"]))
    response.page()
    out = bytearray(original)
    target = len(out)
    if key == dest:
        out += response.bytes(end=False)
    else:
        # A reply is a local subroutine (15h return). A cross-script call
        # must enter a part after 19h and return at the next 19h.
        data = chunks[dest]
        out += areas._command(0x14, len(data)+1, dest[1])
        chunks[dest] = data + b"\x19" + response.bytes(end=False) + b"\x19"
    out.append(0x15)
    replies.insert(index, dict(text=("str", "  " + areastory.words(question["question"], 65)),
                               goto=("n", target), before=[], after=[], **{"if": kalzith.ALWAYS}))
    menu = len(out)
    out += gpl.encode_op(op) + areas._command(0x64, resume)
    gpl.put_jumps(out, original, fields, [(op.at, menu)])
    chunks[key] = bytes(out)
    for script in {key, dest}:
        if len(chunks[script]) > pensasks.LONGEST:
            raise ValueError(f"Stock conversation GPL {script[1]} exceeds {pensasks.LONGEST} bytes")
        gpl.decode(chunks[script], fields)
