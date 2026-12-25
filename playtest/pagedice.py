# pagedice.py PIDFILE [MAILBOX]: the Loader's dice log on the game whose pid is in PIDFILE, which also opens the
# pages over the paused game when asked, with no click on the panel: `echo map > $WORK/page` opens the world map
# (`calendar`, the calendar). In DOSBox the pages need Tk: run it with /usr/bin/python3.12 and DISPLAY exported.
# Wake of the Ravager: its folder is $RAV, by default $WORK/rav.
# In Dark Sun Recompiled MAILBOX is the file the program was started with (DS_CALENDAR), holding "?" at its start.
import os
import sys
import types

PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, "..", "obsidian-edition"))
from dsloader import __main__, calendarscreen, dicelog, pagescreen, worldmapscreen

ASKED = os.path.join(os.environ.get("PLAYTEST_WORK", "/tmp/playtest"), "page")
SCREENS = {"map": worldmapscreen, "calendar": calendarscreen}
with open(sys.argv[1]) as f:
    pid = int(f.read())
if len(sys.argv) > 2:
    pagescreen._session, pagescreen._pid = types.SimpleNamespace(name=os.path.dirname(sys.argv[2])), pid
_lines = dicelog.DiceLog.lines


def lines(self, *args, **kwargs):
    out = _lines(self, *args, **kwargs)
    if os.path.exists(ASKED):
        with open(ASKED) as f:
            name = f.read().strip()
        os.remove(ASKED)
        if self.game.sequel:  # (the window's own setting names it for a player)
            self.game_dir = os.environ.get("RAV", os.path.join(os.path.dirname(ASKED), "rav"))
        print("page:", name, SCREENS[name].show(self), flush=True)
    return out


dicelog.DiceLog.lines = lines
__main__.main(["dicelog", "--pid", str(pid)])
