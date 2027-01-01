"""Prints the game text of Dark Sun Obsidian Edition so that it can be read whole. It changes nothing.

Run it from the repository's folder obsidian-edition/, with any Python 3.8 or newer:

    python3 read_text.py map far-sands cliff     every talk, box and note of these maps (areas/sl/NAME.json)
    python3 read_text.py module alagorn camp     every string of four words or more in these modules (dsloader/NAME.py),
                                                 with its line number (add "all" as the first name for the shorter ones too)

How to read a map: each thing on it is headed by its number in the file, its name and its square. In a talk, [3] is the
third line, and the first line whose condition holds is the one that opens the talk. {if ...; not ...} is a condition.
"-> 5" is the line a reply leads to, "-> end" closes the talk, and "=>" is what happens with it. Lines marked "*" can open
the talk. Squares are columns and rows.
"""
import ast
import json
import sys
from pathlib import Path

LISTS = ("actions", "else")
SKIP = {"tiles", "grid", "grounds", "walls", "recast", "recolour", "shadows", "remap tiles", "objects", "fill", "arrivals",
        "version", "game", "source", "area", "flags", "shared", "external", "requires", "drawn shade",
        "drafted", "shifts", "music", "sky", "counters", "speakers", "night flag", "starlight flag", "obelisk"}


def short(value):
    """A condition's part or an action's value in a few words."""
    if isinstance(value, dict):
        return ", ".join(f"{k} {short(v)}" if not isinstance(v, bool) else str(k) for k, v in value.items())
    if isinstance(value, list):
        return " ".join(short(v) for v in value)
    return str(value)


def many(value):
    return value if isinstance(value, list) else [value]


def condition(thing):
    parts = []
    if thing.get("if"):
        parts.append("if " + " and ".join(short(t) for t in many(thing["if"])))
    if thing.get("unless"):
        parts.append("not " + " and not ".join(short(t) for t in many(thing["unless"])))
    return " {" + "; ".join(parts) + "}" if parts else ""


def actions(steps, pad):
    for step in many(steps):
        if not isinstance(step, dict):
            print(f"{pad}{short(step)}")
        elif "when" in step:
            when = step["when"]
            rest = {k: v for k, v in when.items() if k not in ("if", "unless", "actions", "else")}
            print(f"{pad}WHEN{condition(when)}" + (f" {short(rest)}" if rest else ""))
            actions(when.get("actions", []), pad + "    ")
            if when.get("else"):
                print(f"{pad}ELSE")
                actions(when["else"], pad + "    ")
        else:
            inner = {k: v for k, v in step.items()}
            held = [(k, v) for k, v in inner.items() if has_steps(v)]
            plain = {k: v for k, v in inner.items() if not has_steps(v)}
            if plain:
                print(f"{pad}{short(plain)}")
            for key, value in held:
                print(f"{pad}{key}:")
                block(value, pad + "    ")


def has_steps(value):
    if isinstance(value, dict):
        return any(k in ("actions", "else", "answers", "when") or has_steps(v) for k, v in value.items())
    return isinstance(value, list) and any(has_steps(v) for v in value)


def block(value, pad):
    """Anything that holds actions: a switch, a trap, an event, an offer."""
    if isinstance(value, list):
        if all(isinstance(v, dict) and ("text" in v or "answers" in v) for v in value):
            return talk(value, pad)
        return actions(value, pad)
    plain = {k: v for k, v in value.items() if not has_steps(v) and k not in ("if", "unless") and k not in LISTS}
    if plain or condition(value):
        print(f"{pad}{short(plain)}{condition(value)}")
    for key, inner in value.items():
        if key == "actions":
            actions(inner, pad + "  => ")
        elif key == "else":
            print(f"{pad}ELSE")
            actions(inner, pad + "  => ")
        elif key == "answers":
            replies(inner, pad, {})
        elif has_steps(inner):
            print(f"{pad}{key}:")
            block(inner, pad + "    ")


def replies(answers, pad, ids):
    for reply in answers:
        where = reply.get("next")
        where = ids.get(where, where)
        rest = {k: v for k, v in reply.items() if k not in ("text", "next", "if", "unless", "actions")}
        print(f"{pad}   - {reply.get('text', 'Goodbye.')}{condition(reply)} -> {where if where else 'end'}"
              + (f"  ({short(rest)})" if rest else ""))
        if reply.get("actions"):
            actions(reply["actions"], pad + "        => ")


def talk(lines, pad=""):
    ids = {line["id"]: i for i, line in enumerate(lines, 1) if "id" in line}
    opens = True
    for i, line in enumerate(lines, 1):
        rest = {k: v for k, v in line.items() if k not in ("text", "if", "unless", "actions", "answers", "id")}
        print(f"{pad}[{i}{'*' if opens else ''}]{condition(line)} {line.get('text', '(no words)')}"
              + (f"  ({short(rest)})" if rest else ""))
        if not condition(line):
            opens = False
        if line.get("actions"):
            actions(line["actions"], pad + "     => ")
        replies(line.get("answers", []), pad, ids)


def name_of(thing):
    at = thing.get("at") or []
    base = at[2] if len(at) > 2 and isinstance(at[2], dict) else {}
    stats = base.get("stats")
    name = stats.get("name") if isinstance(stats, dict) else stats
    return thing.get("name") or name or base.get("art") or short(at[2] if len(at) > 2 else "")


def show_map(name):
    layout = json.loads(Path(f"areas/sl/{name}.json").read_text(encoding="utf-8"))
    print(f"\n{'#' * 100}\n# {layout.get('name')} ({name}.json, area {layout.get('area')})\n{'#' * 100}")
    seen = {}
    for kind, things in layout.items():
        if kind in SKIP or not things:
            continue
        print(f"\n==== {kind}")
        if isinstance(things, dict):
            for key, value in things.items():
                print(f"{key}: ", end="")
                if has_steps(value):
                    print()
                    block(value, "    ")
                else:
                    print(short(value))
            continue
        for number, thing in enumerate(many(things)):
            if not isinstance(thing, dict):
                print(short(thing))
                continue
            at = thing.get("at")
            place = f" at {at[0] // 16},{at[1] // 16}" if at else ""
            body = {k: v for k, v in thing.items() if k not in ("at", "talk")}
            words = json.dumps({k: v for k, v in thing.items() if k != "at"}, sort_keys=True)
            head = f"\n## {kind} {number}: {name_of(thing)}{place}{condition(thing)}"
            if words in seen and len(words) > 200:
                print(f"{head}\n   the same as {kind} {seen[words]}")
                continue
            seen[words] = number
            print(head)
            if at and len(at) > 2 and isinstance(at[2], dict):
                print(f"   ({short(at[2])})")
            plain = {k: v for k, v in body.items() if not has_steps(v) and k not in ("if", "unless")}
            if plain:
                print(f"   {short(plain)}")
            for key, value in body.items():
                if has_steps({key: value}):
                    print(f"  {key}:")
                    actions(value, "     => ") if key in LISTS else block(value, "     ")
            if isinstance(thing.get("talk"), list):
                print("  talk:")
                talk(thing["talk"], "  ")


def text_of(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)):
        return node.value if isinstance(node.value, str) else node.value.decode("latin-1")
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{" + ast.unparse(v.value) + "}" for v in node.values)
    return None


def show_module(name, least):
    print(f"\n{'#' * 100}\n# dsloader/{name}.py\n{'#' * 100}")
    tree = ast.parse(Path(f"dsloader/{name}.py").read_text(encoding="utf-8"))
    left_out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Expr) and text_of(node.value) is not None:
            left_out.add(id(node.value))  # (a docstring)
        if isinstance(node, ast.JoinedStr):
            left_out.update(id(v) for v in node.values)
    found = [(node.lineno, text_of(node)) for node in ast.walk(tree)
             if id(node) not in left_out and text_of(node) is not None]
    for line, text in sorted(found):
        if len(text.split()) >= least:
            print(f"{line:5}: {text!r}")


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("map", "module"):
        raise SystemExit(__doc__)
    names = sys.argv[2:]
    if sys.argv[1] == "map":
        for name in names:
            show_map(name)
        return
    least = 4
    if names[0] == "all":
        least, names = 1, names[1:]
    for name in names:
        show_module(name, least)


if __name__ == "__main__":
    main()
