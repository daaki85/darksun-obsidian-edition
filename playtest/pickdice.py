#!/usr/bin/env python3
"""pickdice.py PID: the dice log (`dsloader dicelog --pid PID`) with a pocket's rolls taken from $WORK/pick.txt, read at each try:
"PICK TALK EXCUSE" (the d100, the caught thief's d20 and which of fasttalk.EXCUSES, 0 on), as "100 1 0" for a thief
caught who talks the way out. No file: as rolled. The Trustee's pick and fast talk are his script's own rolls."""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "obsidian-edition"))
os.chdir(sys.path[0])
from dsloader import fasttalk, pickpocket  # noqa: E402

FILE = os.path.join(os.environ.get("PLAYTEST_WORK", "/tmp/playtest"), "pick.txt")
real, talk = pickpocket.attempt, fasttalk.talk


def attempt(gd, tried, **kw):
    try:
        with open(FILE) as f:
            pick, d20, excuse = map(int, f.read().split())
    except (OSError, ValueError):
        return real(gd, tried, **kw)
    return real(gd, tried, roll=lambda: pick, talk=lambda *who: talk(*who, lambda: d20, lambda all_: all_[excuse]), **kw)


pickpocket.attempt = attempt
sys.argv = ["dsloader", "dicelog", "--pid", sys.argv[1]]
runpy.run_module("dsloader", run_name="__main__")
