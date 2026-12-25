"""Travel by the world map: the roads a trip can take, and the trip itself.

A trip runs the game's own roads one after another. Each has a script of ours (SCRIPT on), which does what the
game's does at the area's edge (its clean-up, its story checks) without the question, and moves the party to
the square that road leads to. So every area on the way comes up as it does on foot: its hours (the helper's
ROADS), its master script, its foes and its scenes. DSCLOG runs the script asked for in SAVE_REQ
(quicksave.py), and Trip goes on once the next area is up and nothing has met the party there.
"""
import heapq
import struct
from typing import Dict, List, NamedTuple, Optional, Tuple

from . import gpl, kalzith, quicksave

PARTY, GONE, NARRATOR = 0x7FFE, 255, 98
LEADER, IN_FIGHT = kalzith.ACTOR, ("var", 0x89, 32)
MINUTES = ("var", 0x89, 41)
MOVE, CALL, HERE, END, SET, RETURN, TITLE = 0x5E, 0x14, 0x13, 0x31, 0x16, 0x19, 0x54
DISTANCE = 128  # (the operator: how far one creature is from another, 999 when it isn't there)
EDGES = 80  # Shattered Lands' script of most areas' edges
NOT_NOW = "This is no time to travel."


class Road(NamedTuple):
    square: Tuple[int, int]  # where it comes in
    hours: int  # (the helper's ROADS, which puts them on the clock)


SL_ROADS = {
    (2, 4): Road((122, 96), 4), (2, 5): Road((92, 4), 4),
    (3, 4): Road((109, 93), 4), (3, 5): Road((7, 56), 4), (3, 35): Road((61, 2), 4),
    (4, 2): Road((4, 90), 4), (4, 3): Road((48, 4), 4),
    (5, 2): Road((62, 94), 4), (5, 3): Road((122, 84), 4), (5, 9): Road((69, 4), 4),
    (6, 27): Road((5, 70), 6),
    (7, 8): Road((92, 4), 6), (7, 10): Road((119, 66), 6), (7, 15): Road((3, 39), 6), (7, 18): Road((115, 97), 6),
    (8, 7): Road((32, 96), 6), (8, 38): Road((125, 83), 2),
    (9, 5): Road((97, 88), 4), (9, 20): Road((5, 67), 4), (9, 35): Road((125, 65), 4),
    (10, 7): Road((6, 36), 6), (10, 11): Road((53, 96), 4), (10, 34): Road((124, 84), 4), (10, 38): Road((66, 2), 2),
    (11, 10): Road((38, 3), 4),
    (15, 7): Road((125, 76), 6),
    (18, 7): Road((75, 2), 6), (18, 20): Road((37, 94), 4),
    (20, 9): Road((124, 70), 4), (20, 18): Road((30, 3), 4), (20, 26): Road((75, 92), 4),
    (26, 20): Road((79, 4), 4),
    (27, 6): Road((124, 52), 6), (27, 34): Road((28, 96), 6),
    (31, 34): Road((3, 51), 4),
    (33, 34): Road((68, 2), 4), (33, 35): Road((84, 96), 4),
    (34, 10): Road((4, 73), 4), (34, 27): Road((61, 3), 6), (34, 31): Road((110, 50), 4), (34, 33): Road((112, 92), 4),
    (35, 3): Road((64, 92), 4), (35, 9): Road((3, 44), 4), (35, 33): Road((65, 4), 4),
    (38, 8): Road((2, 71), 2), (38, 10): Road((34, 94), 2),
}
ROADS = {False: SL_ROADS}
FIRST = {False: 300}  # the roads' scripts, one each in the table's order

# The areas a click on a place can mean, the nearest taken; a place not here has no road
GOALS = {False: {
    "Fields": (38,), "Wagon Train": (8,), "White Sands": (10,), "Red Sands": (7,), "Salt Flats": (34,), "Cedrilte": (31,),
    "Lava Fields": (27, 6), "Salt Oasis": (33,), "Hot Springs": (35,), "Teaquetzl": (11,), "Messenger Route": (9,),
    "Sand Oasis": (18,), "Elven Pens": (20,), "Elven Caravan": (26,), "Gedron": (3,), "Prison Camp": (4,), "Silt Sea": (2,),
    "Ssurran Camp": (5,), "Ssurran Ruins": (15,)}}


def number(road, sequel=False) -> int:
    return FIRST[sequel] + list(ROADS[sequel]).index(road)


def route(start: int, goals, visited, sequel=False) -> Optional[Tuple[List[int], int]]:
    """The areas from START to the nearest of GOALS, through VISITED ones, and the hours; None without a way."""
    queue, done = [(0, [start])], set()
    while queue:
        hours, areas = heapq.heappop(queue)
        here = areas[-1]
        if here in goals:
            return areas, hours
        if here in done:
            continue
        done.add(here)
        for (a, b), road in ROADS[sequel].items():
            if a == here and b in visited and b not in done:
                heapq.heappush(queue, (hours + road.hours, areas + [b]))
    return None


# ---- the scripts ----

def _flag(n):
    return ("var", 0x8D, n)


def _number(n):
    return ("var", 0x87, n)


def _all(*tests):
    out = []
    for test in tests:
        out += ["and"] * bool(out) + ["(", *test, ")"]
    return out


def _any(*tests):
    out = []
    for test in tests:
        out += ["or"] * bool(out) + ["(", *test, ")"]
    return out


def _is(n, value=1):
    return [_flag(n), "==", ("n", value)]


def _bits(n, mask, on=True):
    return ["(", _number(n), "&", ("n", mask), ")", "!=" if on else "==", ("n", 0)]


def _near(kind, squares):
    return ["(", ("op", gpl.Op(0, DISTANCE, [LEADER, ("n", kind)])), ")", "<", ("n", squares)]


# The end of the game: the village lost or the council held, the ruins' battle on or to come (GPL 82's magic refuses
# there too), and Teaquetzl's battle (177:1434: troops block the gate)
_WAR = _any(_is(264), _all(_any(_is(278), _is(269), _is(265), _is(270)), _is(138, 0)),
            _all([_number(107), ">", ("n", 0)], [_number(107), "<", ("n", 6)]))
# ... and what holds the party in one area
_HELD = {
    3: _any(_is(298), _all(_bits(52, 192, False), _bits(52, 32))),  # (Wyrmias's challenge stands, or the statue's creature is loose)
    4: _any(_all(_bits(51, 32), _bits(51, 138, False), _near(-23, 25)),  # (Karas's men led out)
            _all(_bits(51, 64), _near(-22, 25))),  # (a guard on his way to Arant)
    9: _any(_all(_is(337), _is(339, 0), _any(_near(-199, 20), _near(-200, 20))),  # (Hototo's band walking up)
            _all(_is(9), _is(318, 0), _is(494, 0), _near(-198, 20))),  # (the freed slave has something to say)
    15: _all(_is(487), _is(490, 0), _near(-77, 25)),  # (the ssurran leader on his way to the ruins)
    20: _any(_all(_is(384), _is(138, 0)),  # (a captive without gear)
             _all([_number(31), "==", ("n", 2)], _is(622, 0), _is(618, 0), _near(-213, 20))),
}


def _away(s, *kinds):
    for kind in kinds:
        s.op(MOVE, ("n", kind), ("n", GONE), ("n", 99), ("n", 99), ("n", 0))


def _call(s, place, script):
    s.op(CALL, ("n", place), ("n", script))


def _before_9(s):
    """Dagger's band comes for a party that has met Hototo's: it never gets out before (80:409)."""
    def band():
        s.flag(11, 1)
        s.flag(335, 1)
        s.op(SET, ("expr", [MINUTES, "-", ("n", 60)]), ("var", 10, 4))
        _call(s, 454, 133)
        s.op(END)
    s.when(("expr", _all(_is(338, 0), _is(339))), band)
    s.when(_flag(338), lambda: _away(s, -202, -201, -1297))


def _before_3(s):
    """Wyrmias wants the statue's piece the party holds (73:1817)."""
    def piece(item):
        return [("op", gpl.Op(0, 51, [("n", PARTY), 77, 80, [(72, 4, ("n", item))]])), "==", ("n", 1)]
    s.when(("expr", _all(_bits(52, 192, False), _is(312), _any(piece(-2011), piece(-2010)))), lambda: _call(s, 2121, 73))


BEFORE = {3: _before_3, 9: _before_9}  # (these may end the script: ahead of the common part)


def _leave_5(s):
    def pack():
        s.op(MOVE, ("expr", ["(", ("op", gpl.Op(0, 31, [_number(68)])), ")"]), ("n", GONE), ("n", 99), ("n", 99), ("n", 0))
        s.op(SET, ("n", 0), ("var", 7, 68))
    s.when(("expr", [_number(68), "!=", ("n", 0)]), pack)


def _leave_26(s):
    for flag in (139, 159, 126):
        s.flag(flag, 0)
    s.op(SET, ("n", 0), ("var", 7, 34))


def _leave_38(s):
    s.when(_flag(260), lambda: _away(s, -259))


LEAVE = {3: lambda s: _call(s, 2258, 73), 4: lambda s: _call(s, 3970, 95), 5: _leave_5, 11: lambda s: _call(s, 2061, 177),
         20: lambda s: _call(s, 1665, 130), 26: _leave_26, 31: lambda s: _call(s, 867, 38), 38: _leave_38}
OWN_EDGE = {7: 2112, 18: 1543}  # (the places in EDGES run as they are: no other script has them)


def script(road, own=None) -> bytes:
    """The script of ROAD in Shattered Lands; OWN: where in EDGES the area's own part is called (edge_calls)."""
    start, goal = road
    s = kalzith._Script()  # (no kalzith.BEGIN: run from its first byte, as camp.script)
    s.when(("expr", [IN_FIGHT, "!=", ("n", 0)]), lambda: s.op(END))

    def refuse():
        s.op(TITLE, ("n", 0))
        s.say(NOT_NOW, NARRATOR)
        s.page()
        s.op(END)
    held = _HELD.get(start)
    s.when(("expr", _any(_WAR, held) if held else _WAR), refuse)
    BEFORE.get(start, lambda s: None)(s)
    s.flag(93, 0)  # (come by magic)

    def well():  # (Teaquetzl's well)
        s.flag(336, 0)
        _call(s, 2061, 177)
    s.when(_flag(336), well)
    s.when(_flag(189), lambda: _call(s, 1, 99))  # (the random foes, by the area the party is in)
    LEAVE.get(start, lambda s: None)(s)
    if start in OWN_EDGE:
        _call(s, own[start], EDGES)
    if road == (38, 8):
        s.flag(260, 0)
    col, row = SL_ROADS[road].square
    s.op(MOVE, ("n", PARTY), ("n", goal), ("n", col), ("n", row), ("n", 0))
    return s.bytes()


def edge_calls(code: bytes) -> Tuple[bytes, Dict[int, int]]:
    """EDGES with ways in for another script (14h) to its parts that end in 15h (OWN_EDGE), and their places."""
    places = {}
    for area, place in OWN_EDGE.items():
        places[area] = len(code)
        code += gpl.encode_op((HERE, [("n", place)])) + gpl.encode_op((RETURN, []))
    return code, places


def script_chunks(chunks, out) -> Dict[Tuple[str, int], bytes]:
    edges = ("GPL ", EDGES)
    if edges not in chunks:
        return {}
    code, places = edge_calls(out.get(edges, chunks[edges]))
    return {edges: code, **{("GPL ", number(road)): script(road, places) for road in SL_ROADS}}


# ---- the trip ----

FOES_HERE = 189  # (random foes were put in the area as the party came in)
SETTLE = 1.5  # seconds the next area is up before the party goes on: the area's scenes start in the first
STUCK = 20.0  # ... and for the way out to do something at all
SERF, SERF_STOPS = 260, 10


class Trip:
    """A trip under way: AREAS, the one the party is in first."""

    def __init__(self, areas, sequel=False):
        self.areas, self.sequel = list(areas), sequel
        self.asked: Optional[float] = None  # (when the road under way was asked for)
        self.since: Optional[float] = None  # (when the map came up)
        self.last = False  # (the road under way ends the trip: someone comes along who has something to say there)

    def tick(self, log, now) -> bool:
        """One look; False once the trip is over."""
        gd = log.game
        area = gd.region()
        ready = log._map_up() and log.quicksave._running and not gd.fight_on()
        if gd.fight_on():
            return False
        if self.asked is not None:
            if area == self.areas[1]:
                self.asked, self.since = None, None
                self.areas.pop(0)
                if self.last or len(self.areas) == 1:
                    return False
            elif area != self.areas[0]:
                return False  # (somewhere else: the story took the party)
            else:
                return now - self.asked < STUCK or not ready and now - self.asked < 10 * STUCK
        if area != self.areas[0]:
            return False
        if not ready:
            self.since = None
            return True
        if self.since is None:
            self.since = now
        if now - self.since < SETTLE:
            return True
        hdr = log.tsr_hdr
        at = hdr + log.quicksave.layout.req
        busy, = struct.unpack("<H", gd.guest.read(at, 2))
        if busy and busy < quicksave.DONE:
            return True
        self.last = self.areas[1] == SERF_STOPS and gd.flag(SERF)
        gd.guest.write(at, struct.pack("<H", number((self.areas[0], self.areas[1]), self.sequel)))
        self.asked = now
        return True
