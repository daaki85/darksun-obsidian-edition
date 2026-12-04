"""buildcheck_syms.py: read NASM symbol maps for the two DOS helpers (the tests' build_map, one reader
for the tests and the playtest tools; the tests never import from playtest/, which doesn't ship)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "obsidian-edition", "tests"))
from test_dsclog_room import build_map  # noqa: E402


def symbols():
    sections, equs = build_map("dsclog.asm")
    return sections["image"], equs


def rav_helper(guest):
    """Get the installed DSCLOG2 segment from its interrupt vector and its image symbols."""
    segment = int.from_bytes(guest.read(0xF5 * 4 + 2, 2), "little")
    sections, _ = build_map("dsclog2.asm")
    return segment * 16, sections["image"]
