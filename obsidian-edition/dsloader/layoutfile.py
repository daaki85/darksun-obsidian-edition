"""How a map layout's JSON is laid out: one format, whoever saves it, so a change shows as a few lines.

From obsidian-edition/: python -m dsloader.layoutfile FILE... writes layouts again in it.
"""
import json
import sys
from pathlib import Path

WIDTH = 110
PACKED = ("tiles", "grid", "objects", "shadows")  # long tables of small records, several on a line


def packed(records, indent):
    row = indent
    for n, record in enumerate(records, 1):
        text = json.dumps(record, separators=(",", ":")) + ("," if n < len(records) else "")
        if row.strip() and len(row) + len(text) > WIDTH:
            yield row.rstrip()
            row = indent
        row += text + " "
    yield row.rstrip()


def value(node, indent):
    """NODE as JSON: on one line if it fits, else a line for each of its parts."""
    line = json.dumps(node)
    if len(indent) + len(line) <= WIDTH or not isinstance(node, (dict, list)) or not node:
        return line
    inner = indent + "  "
    parts = ([f"{json.dumps(key)}: {value(part, inner)}" for key, part in node.items()] if isinstance(node, dict)
             else [value(part, inner) for part in node])
    left, right = "{}" if isinstance(node, dict) else "[]"
    return left + "\n" + ",\n".join(inner + part for part in parts) + "\n" + indent + right


def text(layout):
    rows = []
    for key, part in layout.items():
        if key in PACKED and isinstance(part, list) and part:
            body = "[\n" + "\n".join(packed(part, "    ")) + "\n  ]"
        else:
            body = value(part, "  ")
        rows.append(f"  {json.dumps(key)}: {body}")
    return "{\n" + ",\n".join(rows) + "\n}\n"


def main(files):
    for name in files:
        path = Path(name)
        path.write_text(text(json.loads(path.read_text(encoding="utf-8"))), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
