"""Have every foe of a fight draw one psionic power, to see where the computer aims it.

    foepower.py sl|wotr POWER [ROW]     (POWER 0-33 as the game numbers them: 23 Superior Invisibility, 22 Psychic Crush)

Writes the creatures' psionic list ROW (8 in Shattered Lands, the psurlon's; 6 in Wake of the Ravager), gives it to each
living foe's sheet and gives them 200 power points. Reload after: never save on it. Works in both games, on DOSBox and on
the recompiled program ($PLAYTEST_WORK/dsun.pid).
"""
import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "obsidian-edition"))
from dsloader import game, ravager  # noqa: E402
from dsloader.__main__ import connect  # noqa: E402

WORK = os.environ.get("PLAYTEST_WORK", "/tmp/playtest")


LISTS_WAKE = 0x4284  # (the sequel's lists' far pointers, less 3: a paragraph from the program's start, selector 410h)


def main(which, power, row=None):
    with open(os.path.join(WORK, "dsun.pid")) as f:
        mem = connect(argparse.Namespace(pid=int(f.read()), host_base=None))
    power, row = int(power), row and int(row)
    ds = game.find_data_segment(mem) * 16

    def far(at):
        off, seg = struct.unpack("<2H", mem.read(at, 4))
        return seg * 16 + off

    if which == "wotr":
        row = row or 6
        creatures, size, side, foes = ravager.CREATURES_PTR, ravager.CREATURE_SIZE, 0x15, range(7, 12)
        sheets, sheet_size, field, load = ravager.SHEETS_PTR, ravager.SHEET_SIZE, 0x40, ds - ravager.DGROUP * 16
        at = load + LISTS_WAKE * 16 + 3 + 4 * (row - 1)
        off, seg = struct.unpack("<2H", mem.read(at, 4))
        at = seg * 16 + off
        count = mem.read(at, 32).index(0xFF)
    else:
        row = row or 8
        creatures, size, side, foes = game.CREATURES_PTR, game.CREATURE_SIZE, 0x1D, (2,)
        sheets, sheet_size, field = game.SHEETS_PTR, game.SHEET_SIZE, 0x46
        at, count = ds - (0x4356 - 0x37F0) * 16 + 0x1C + 10 * (row - 1), 10
    print("list", row, "was", list(mem.read(at, count)))
    mem.write(at, bytes([power]) * count)
    creatures, sheets = far(ds + creatures), far(ds + sheets)
    for i in range(4, 0x2A):
        where = creatures + i * size
        hp, points, sheet = struct.unpack("<hhH", mem.read(where, 6))
        if hp > 0 and mem.read(where + side, 1)[0] in foes:
            mem.write(where + 2, struct.pack("<h", 200))
            mem.write(sheets + sheet * sheet_size + field, bytes([row]))
            print("creature", i, "hit points", hp, "points were", points)


if __name__ == "__main__":
    main(*sys.argv[1:])
