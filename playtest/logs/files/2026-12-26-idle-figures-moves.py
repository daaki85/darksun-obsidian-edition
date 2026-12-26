"""moves.py [--rav] SECONDS: how many of the map's things changed their frame, and how often. PTDIR: the playtest folder beside the running build."""
import os
import sys
import time

sys.path.insert(0, os.environ["PTDIR"])
import figfilm

rav = "--rav" in sys.argv
kind = figfilm.RAV if rav else figfilm.SL
g, ds, gd = figfilm.attach(kind)
THINGS, FRAME = 320, 0x12 if rav else 0x11
last, changes, end = None, {}, time.monotonic() + float(sys.argv[-1])
while time.monotonic() < end:
    now = g.read(ds + kind.things, THINGS * kind.size)
    for at in range(0, len(now), kind.size) if last else ():
        if now[at] != 0xFF and now[at + FRAME] != last[at + FRAME]:
            changes[at] = changes.get(at, 0) + 1
    last = now
    time.sleep(0.03)
print("things that changed their frame:", len(changes), "changes:", sum(changes.values()))
