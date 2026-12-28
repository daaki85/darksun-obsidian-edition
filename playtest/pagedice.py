# pagedice.py PIDFILE [MAILBOX]: the Loader's dice log on the game whose pid is in PIDFILE, which also opens the
# pages over the paused game when asked, with no click on the panel: `echo map > $WORK/page` opens the world map
# (`calendar`, `journal` and `keys` the others), and `trip Red Sands` starts the trip there (travel.py) as the map's TRAVEL does;
# `head 109` gives the game the Journal that ends with entry 109 (never save after);
# `waylaid` leaves "You have been waylaid!" for the next fight in this area. In DOSBox the pages need Tk: run it with /usr/bin/python3.12 and DISPLAY exported.
# Wake of the Ravager: its folder is $RAV, by default $WORK/rav.
# In Dark Sun Recompiled MAILBOX is the file the program was started with (DS_CALENDAR), named `calendar`, holding "?" at its start.
import os
import sys
import types

PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, "..", "obsidian-edition"))
from dsloader import __main__, calendarscreen, dicelog, journalscreen, keysscreen, pagescreen, travel, worldmap, worldmapscreen

ASKED = os.path.join(os.environ.get("PLAYTEST_WORK", "/tmp/playtest"), "page")
SCREENS = {"map": worldmapscreen, "calendar": calendarscreen, "journal": journalscreen, "keys": keysscreen}
with open(sys.argv[1]) as f:
    pid = int(f.read())
if len(sys.argv) > 2:
    pagescreen._session, pagescreen._pid = types.SimpleNamespace(name=os.path.dirname(sys.argv[2])), pid
_lines = dicelog.DiceLog.lines


def trip(log, place):
    seen = worldmap.of_game(str(log.game_dir), log.area(), log.game.sequel, log.quicksave.overlay, log.game)
    way = worldmapscreen.WorldMap("", False, log.game.sequel, seen, log.start_trip, log.game.fight_on())._way(place)
    if way and way.areas:
        log.start_trip(way.areas)
    return way


def lines(self, *args, **kwargs):
    if self.game.sequel:  # (the window's own setting names it for a player; with none the combat log had no font)
        self.game_dir = os.environ.get("RAV", os.path.join(os.path.dirname(ASKED), "rav"))
    out = _lines(self, *args, **kwargs)
    if os.path.exists(ASKED):
        with open(ASKED) as f:
            name = f.read().strip()
        os.remove(ASKED)
        if name.startswith("trip "):  # ("trip Red Sands": the trip a click on that place would start, no window)
            print(name, trip(self, name[5:]), flush=True)
        elif name.startswith("notice "):
            self.quicksave._hdr = self.tsr_hdr
            self.quicksave.banner(self.game, name[7:])
            self.quicksave.notice(self.game)
        elif name.startswith("head "):  # (the Journal's place in the game's numbers: the entry of that id is the last)
            print("journal's head:", name[5:], self._journal_write(int(name[5:])), flush=True)
        elif name == "waylaid":  # (as a trip leaves it: up as the next fight in this area starts, before its first round)
            self.quicksave._hdr = self.tsr_hdr
            self.quicksave.banner(self.game, travel.WAYLAID, self.area())
            print("waylaid: ready in area", self.area(), flush=True)
        else:
            print("page:", name, SCREENS[name].show(self), flush=True)
    return out


dicelog.DiceLog.lines = lines
__main__.main(["dicelog", "--pid", str(pid)])
