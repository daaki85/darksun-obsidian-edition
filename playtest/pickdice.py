#!/usr/bin/env python3
"""pickdice.py PID: the dice log (`dsloader dicelog --pid PID`) with a pocket's rolls taken from $WORK/pick.txt, read at each try:
"PICK QUIET TALK EXCUSE" (the d100s to pick and to slip away, the caught thief's d20 and which of fasttalk.EXCUSES, 0 on), as
"100 1 20 0" for a thief who slips away and "100 100 1 0" for one caught who talks the way out. No file: as rolled. The
Trustee's pick is the game's own roll, but QUIET and TALK are used for him too."""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "obsidian-edition"))
os.chdir(sys.path[0])
from dsloader import fasttalk, pensasks, pickpocket  # noqa: E402

FILE = os.path.join(os.environ.get("PLAYTEST_WORK", "/tmp/playtest"), "pick.txt")
real, talk, comes_to = pickpocket.attempt, fasttalk.talk, pensasks.TrusteeTalk._comes_to


def forced():
    """(pick, quiet, d20, excuse), or None."""
    try:
        with open(FILE) as f:
            pick, quiet, d20, excuse = map(int, f.read().split())
    except (OSError, ValueError):
        return None
    return pick, quiet, d20, excuse


def attempt(gd, tried, **kw):
    dice = forced()
    if dice is None:
        return real(gd, tried, **kw)
    pick, quiet, d20, excuse = dice
    slips = pickpocket.slips_away
    pickpocket.slips_away = lambda g, member, roll: slips(g, member, lambda: quiet)
    try:
        return real(gd, tried, roll=lambda: pick, talk=lambda *who: talk(*who, lambda: d20, lambda all_: all_[excuse]), **kw)
    finally:
        pickpocket.slips_away = slips


def trustee(self, gd, tried):
    dice = forced()
    if dice is not None:
        self.dice = dice[1:3]
    return comes_to(self, gd, tried)


pickpocket.attempt = attempt
pensasks.TrusteeTalk._comes_to = trustee
sys.argv = ["dsloader", "dicelog", "--pid", sys.argv[1]]
runpy.run_module("dsloader", run_name="__main__")
