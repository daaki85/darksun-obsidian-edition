# nullguard.py [PIDFILE]: the game's null-pointer guard, DS:0000-0005 (four zero bytes, then "Bo" of Borland's
# copyright, which the C runtime checks as the game quits: "Null pointer assignment"), and the data segment found
# by the copyright's tail, so it is found after the guard is hit; PIDFILE in $WORK, default dsun.pid (rav.pid for
# the sequel). "00 00 00 00 42 6f" is whole; the dice log then also says "The game restarted" (it checks the
# copyright). A check that a screen's code writes nothing through a null pointer: run it before and after.
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import WORK, REPO
sys.path.insert(0, os.path.join(REPO, "obsidian-edition"))
from hostbase import connect

g = connect(int(open(os.path.join(WORK, sys.argv[1] if len(sys.argv) > 1 else "dsun.pid")).read().split()[0]))
low = g.read(0, 0xA0000)
at = low.find(b"and C++ - Copyright 1991 Borland")
if at < 0:
    sys.exit("no Borland copyright in the game's memory")
ds = (at - 6) // 16
guard = low[ds * 16:ds * 16 + 6]
print(f"DS {ds:04X}: {guard.hex(' ')}", "whole" if guard == b"\0\0\0\0Bo" else "HIT: written through a null pointer")
