"""The Loader page's Options tab at a glance (LOADER.md): each row's Loader label is the
Options tab's own text (viewer.py's strings, read without Tk; a radio group's choices in one row,
separated by " / "), every rule change and new content switch has its row, and the New content
section's note is quoted as the tab has it."""

import ast
import os
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # obsidian-edition


def viewer_texts() -> set:
    """Every string of viewer.Viewer._build_options."""
    with open(os.path.join(HERE, "dsloader", "viewer.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    build = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_build_options")
    return {n.value for n in ast.walk(build) if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def switch_texts() -> list:
    """The labels of the switches listed as (key, group, text) or (key, text) in _build_options."""
    with open(os.path.join(HERE, "dsloader", "viewer.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    build = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_build_options")
    out = []
    for loop in (n for n in ast.walk(build) if isinstance(n, ast.For)):
        if not isinstance(loop.iter, ast.Tuple):
            continue
        for item in loop.iter.elts:
            if isinstance(item, ast.Tuple) and isinstance(item.elts[-1], ast.Constant):
                text = item.elts[-1].value
                if isinstance(text, str) and len(text) > 20:
                    out.append(text)
    return out


def table_labels() -> list:
    """The first cell of each table row in the Loader page's Options tab at a glance."""
    with open(os.path.join(HERE, "LOADER.md"), encoding="utf-8") as f:
        text = f.read()
    part = text.split("\n## The Options tab at a glance\n", 1)[1].split("\n## ", 1)[0]
    part = part.split("\n### Settings Restore defaults leaves alone\n", 1)[0]  # (the settings outside the tab)
    rows = [line for line in part.splitlines() if line.startswith("| ")]
    # (a radio group is one row, its choices separated by " / ")
    return [label for row in rows if not row.startswith("| Loader label |")
            for label in cells(row)[0].split(" / ")]


def cells(row: str) -> list:
    """A table row's cells, stripped."""
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def made_of(cell: str, texts: set) -> bool:
    """CELL is one of TEXTS, or several of them one after another (a heading and its choice)."""
    if cell in texts:
        return True
    return any(cell.startswith(t + " ") and made_of(cell[len(t) + 1:], texts) for t in texts if t)


class OptionsTableTests(unittest.TestCase):
    def test_labels_are_the_loaders(self):
        texts = viewer_texts()
        labels = table_labels()
        self.assertGreater(len(labels), 20)
        for label in labels:
            self.assertTrue(made_of(label, texts), label)

    def test_the_attacks_of_opportunity_count_has_its_own_box(self):
        """The count of attacks of opportunity a walk draws has a box of its own (the owner's choice,
        2026-12-19; under the chance to hit under the pointer before): the dice log's pass hands it
        aoo_count, and the guide names the box."""
        label = next(t for t in viewer_texts() if t.startswith("Attacks of opportunity before a walk"))
        self.assertIn(label, table_labels())
        pointer = next(t for t in viewer_texts() if t.startswith("The chance to hit under the pointer"))
        self.assertNotIn("attacks of opportunity", pointer)
        with open(os.path.join(HERE, "dsloader", "dicelog.py"), encoding="utf-8") as f:
            self.assertIn("self._aoo_count.update(self.game, self.tsr_hdr, self.aoo_count,", f.read())
        with open(os.path.join(HERE, "PLAYER-GUIDE.md"), encoding="utf-8") as f:
            guide = " ".join(f.read().split())
        self.assertIn("the Options tab's *Attacks of opportunity before a walk*", guide)

    def test_every_switch_has_its_row(self):
        labels = table_labels()
        for text in switch_texts():  # (a choice under a heading: the heading, then it)
            self.assertTrue(any(label == text or label.endswith(" " + text) for label in labels), text)

    def test_the_new_content_note_is_the_tabs(self):
        """The page quotes the New content section's note (when its switches take effect): the tab's own
        words, so the two can't come to say different things."""
        with open(os.path.join(HERE, "LOADER.md"), encoding="utf-8") as f:
            part = f.read().split("\n## The Options tab at a glance\n", 1)[1]
        quoted = part.split('**New content** (the tab\'s note: "', 1)[1].split('")', 1)[0]
        self.assertIn(" ".join(quoted.split()), viewer_texts())

    def test_takes_effect_given(self):
        with open(os.path.join(HERE, "LOADER.md"), encoding="utf-8") as f:
            part = f.read().split("\n## The Options tab at a glance\n", 1)[1]
        part = part.split("\n### Settings Restore defaults leaves alone\n", 1)[0]
        for row in (line for line in part.splitlines() if line.startswith("| ") and "(a button)" not in line):
            if row.startswith("| Loader label |"):
                continue
            when = cells(row)[2]
            self.assertRegex(when, r"^(at once|next start|new characters|first visit)", row)


if __name__ == "__main__":
    unittest.main()
