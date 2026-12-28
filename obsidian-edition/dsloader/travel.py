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

from . import game, gpl, kalzith, npclights, quicksave

PARTY, GONE, NARRATOR = 0x7FFE, 255, 98
LEADER, IN_FIGHT = kalzith.ACTOR, ("var", 0x89, 32)
MINUTES = ("var", 0x89, 41)
MOVE, CALL, HERE, END, SET, RETURN, TITLE = 0x5E, 0x14, 0x13, 0x31, 0x16, 0x19, 0x54
DISTANCE = 128  # (the operator: how far one creature is from another, 999 when it isn't there)
EDGES = 80  # Shattered Lands' script of most areas' edges
NOT_NOW, STAY = "This is no time to travel.", "You can't leave yet. You still have business here."
WAYLAID = "YOU HAVE BEEN WAYLAID!"  # (in the games' own notice, as SAVING GAME)
OPEN_GROUND = "Find your way to open ground first."
WHERE, COL, ROW = 0x09, ("var", 0x89, 33), ("var", 0x89, 34)  # (the order that puts someone's square in the two)


class Road(NamedTuple):
    square: Tuple[int, int]  # where it comes in
    hours: int  # (the helper's ROADS, which puts them on the clock)


class Fence(NamedTuple):
    """The bones across the east end of the fields, till the party breaks through at SQUARE."""
    area: int
    square: Tuple[int, int]
    beyond: int  # the area the road behind it goes to ...
    before: int  # ... and the one on the party's own side, come from Draj


GRID = 0x556  # (Shattered Lands' DS: a far pointer to the squares, a byte each, 0 open)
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
CARAVAN = 240  # hours between Tyr and the Jann: a mekillot caravan's best, 30 miles a day (The Wanderer's Journal, p. 48), and Daaki's pick
WAKE_ROADS = {
    (1, 50): Road((3, 27), 2), (1, 54): Road((52, 57), 0), (1, 55): Road((51, 96), 0), (1, 56): Road((125, 75), 0),
    (50, 1): Road((124, 87), 2), (50, 59): Road((43, 82), CARAVAN), (55, 1): Road((51, 18), 0), (59, 50): Road((75, 92), CARAVAN),
}
ROADS = {False: SL_ROADS, True: WAKE_ROADS}
FIRST = {False: 300, True: 3910}  # the roads' scripts, one each in the table's order (Wake's 3900-3904: carried.SCRIPTS)

# The areas a click on a place can mean, the first with a way taken; a place not here has no road
GOALS = {False: {
    "Fields": (38,), "Wagon Train": (8,), "White Sands": (10,), "Red Sands": (7,), "Salt Flats": (34,), "Cedrilte": (31,),
    "Lava Fields": (27, 6), "Salt Oasis": (33,), "Hot Springs": (35,), "Teaquetzl": (11,), "Messenger Route": (9,),
    "Sand Oasis": (18,), "Elven Pens": (20,), "Elven Caravan": (26,), "Gedron": (3,), "Prison Camp": (4,), "Silt Sea": (2,),
    "Ssurran Camp": (5,), "Ssurran Ruins": (15,)},
    True: {"Tyr": (50,), "Humbleton": (1,), "El's Temple": (55, 54), "Mines": (56,), "Jann Oasis": (59,)}}
TAPESTRY = {False: (), True: ("Volcano", "Giants' Isles")}  # (reached from the Veiled Alliance's rooms alone)


def number(road, sequel=False) -> int:
    return FIRST[sequel] + list(ROADS[sequel]).index(road)


FENCE = Fence(38, (123, 83), 8, 10)
SQUARES = 60 * FENCE.area + 9  # (SAVE, that number: a bit for each square of an area left, column by column, 0 where a way was opened)


def shut_roads(chunks, gd=None, area=None) -> frozenset:
    """The roads the fence at the fields closes, from the running file's CHUNKS, or with the party there from the game (GD)."""
    (col, row), beyond, before = FENCE.square, FENCE.beyond, FENCE.before
    if area != FENCE.area:
        bit, squares = col * 98 + row, chunks.get(("SAVE", SQUARES), b"")
        shut = len(squares) <= bit // 8 or squares[bit // 8] >> bit % 8 & 1
        return frozenset({(FENCE.area, beyond), (FENCE.area, before)} if shut else ())
    grid, segment = struct.unpack("<HH", gd.guest.read(gd.ds * 16 + GRID, 4))
    if gd.guest.read(segment * 16 + grid + row * 128 + col, 1)[0] not in (0, 96):  # (96: somebody stands there)
        x, y = (at // 16 for at in gd.party_position())
        inside = x >= col and row - 3 <= y <= row + 3
        return frozenset({(FENCE.area, before if inside else beyond)})
    return frozenset()


def route(start: int, goals, visited, sequel=False, shut=frozenset()) -> Optional[Tuple[List[int], int]]:
    """The areas from START to the first of GOALS there is a way to, through VISITED ones and by no road in SHUT, and
    the hours; None without."""
    return next((way for goal in goals if (way := _way(start, goal, visited, sequel, shut))), None)


def _way(start, goal, visited, sequel, shut):
    queue, done = [(0, [start])], set()
    while queue:
        hours, areas = heapq.heappop(queue)
        here = areas[-1]
        if here == goal:
            return areas, hours
        if here in done:
            continue
        done.add(here)
        for (a, b), road in ROADS[sequel].items():
            if a == here and b in visited and b not in done and (a, b) not in shut:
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


HERE_AT_ALL = 900  # (_near: anywhere in the area; the operator gives 999 for one who isn't)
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
    8: _all(_is(720), _is(721, 0), _near(-314, HERE_AT_ALL)),  # (the warriors on their way back to the train)
    15: _all(_is(490, 0), _any(_all(_is(487), _near(-77, 25)),  # (the ssurran leader on his way to the ruins,
                               _all(_is(488), _near(-77, HERE_AT_ALL)))),  # (or waiting for the party to come out)
    20: _any(_all(_is(384), _is(380, 0), _is(138, 0)),  # (a captive without gear, and no fight with the elves yet)
             _all([_number(31), "==", ("n", 2)], _is(622, 0), _is(618, 0), _near(-213, 20))),
    35: _all(_is(486), _is(485, 0), _is(5, 0), _near(-98, 24)),  # (at work for the slavers: GPL 153's alarm)
}
# ... or by the ground itself: the area, the test and what is said
LEDGE = _all(_is(575), [ROW, "<", ("n", 22)], [COL, ">", ("n", 46)], [COL, "<", ("n", 66)])  # (up the cliff at the ssurran camp)
_GROUND = {(5, 2): (LEDGE, OPEN_GROUND), (5, 3): (LEDGE, OPEN_GROUND), (5, 9): (LEDGE, OPEN_GROUND)}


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
FOES_HERE = 189  # (random foes were put in the area as the party came in)
OWN_EDGE = {7: 2112, 18: 1543}  # (the places in EDGES run as they are: no other script has them)


def _refusal(s, words):
    s.op(TITLE, ("n", 0))
    s.say(words, NARRATOR)
    s.page()
    s.op(END)


def _begun(*refusals, ground=None):
    """A road's script begun: nothing in a fight, and the party stays while one of REFUSALS holds (a test, and what is
    said), or where GROUND, one that asks where it stands, does."""
    s = kalzith._Script()  # (no kalzith.BEGIN: run from its first byte, as camp.script)
    s.when(("expr", [IN_FIGHT, "!=", ("n", 0)]), lambda: s.op(END))
    if ground:
        s.op(WHERE, LEADER)
    for test, words in ((ground,) if ground else ()) + refusals:
        s.when(("expr", test), lambda: _refusal(s, words))
    return s


def _move(s, goal, square):
    s.op(MOVE, ("n", PARTY), ("n", goal), ("n", square[0]), ("n", square[1]), ("n", 0))


def script(road, own=None) -> bytes:
    """The script of ROAD in Shattered Lands; OWN: where in EDGES the area's own part is called (edge_calls)."""
    start, goal = road
    held = ((_HELD[start], STAY),) if start in _HELD else ()
    s = _begun((_WAR, NOT_NOW), *held, ground=_GROUND.get(road))
    BEFORE.get(start, lambda s: None)(s)
    s.flag(93, 0)  # (come by magic)

    def well():  # (Teaquetzl's well)
        s.flag(336, 0)
        _call(s, 2061, 177)
    s.when(_flag(336), well)
    s.when(_flag(FOES_HERE), lambda: _call(s, 1, 99))  # (the random foes, by the area the party is in)
    LEAVE.get(start, lambda s: None)(s)
    if start in OWN_EDGE:
        _call(s, own[start], EDGES)
    if road == (38, 8):
        s.flag(260, 0)
    _move(s, goal, SL_ROADS[road].square)
    return s.bytes()


# ---- Wake of the Ravager's ----

NO_CARAVAN = "No caravan is ready to leave Tyr. The caravan master at the main gate arranges them."
CARAVANS, WAY_IN, CARAVAN_MASTER = 84, 22, -52  # (numbers: the caravan's bits, where the party comes from)
SCREEN = (0x22, ("n", 37), ("var", 0x89, 39), ("n", 0), ("n", 0))  # (the map put away, as the game's roads do first)
# An area's own clean-up as the party leaves it, routines inside the game's scripts (13h), each called from a stub of ours
# at that script's end: the script, and the routine's place
WAKE_LEAVE = {1: (30, 4309), 50: (137, 3526), 55: (245, 567)}


def _local(n, value):
    return SET, ("n", value), ("var", 2, n)


def _tyr_stub(place, road):
    """Tyr's routine does the whole move, from its locals: music (0: a street's), area, column and row."""
    col, row = WAKE_ROADS[road].square
    return [_local(4, 0), _local(5, road[1]), _local(6, col), _local(7, row), (HERE, ("n", place)), (END,)]


def _stubs(chunks):
    """The game's scripts with our stubs at their ends, and each road's stub: script and place."""
    code, places = {}, {}
    for road in WAKE_ROADS:
        if road[0] not in WAKE_LEAVE:
            continue
        script, place = WAKE_LEAVE[road[0]]
        key = ("GPL ", script)
        if road[0] != 50 and key in code:
            places[road] = next(at for other, at in places.items() if other[0] == road[0])
            continue
        body = code.get(key, chunks[key])
        places[road] = len(body), script
        stub = _tyr_stub(place, road) if road[0] == 50 else [(HERE, ("n", place)), (RETURN,)]
        code[key] = body + b"".join(gpl.encode_op((op, list(args))) for op, *args in stub)
    return code, places


# Where the party isn't outside: Humbleton's tree houses and tunnels, with the lookout over the road; the tents of the Jann;
# the walled grounds of El's Temple (the ways out are the tunnel and the paths through the jungle)
INSIDE = {1: _any([COL, "<", ("n", 26)], [ROW, "<", ("n", 16)],
                  _all([COL, ">", ("n", 54)], [COL, "<", ("n", 57)], [ROW, ">", ("n", 38)], [ROW, "<", ("n", 42)])),
          55: _all([ROW, "<", ("n", 84)], _any([COL, ">", ("n", 17)], [ROW, "<", ("n", 68)])),
          59: [COL, "<", ("n", 41)]}


def _caravan(s):
    """The gate's own test (GPL 137, 3085): without the caravan's master there one is always ready."""
    s.when(("expr", _all([_number(WAY_IN), "!=", ("n", 1)],
                         ["(", ("op", gpl.Op(0, DISTANCE, [LEADER, ("n", CARAVAN_MASTER)])), ")", "==", ("n", 999)])),
           lambda: s.op(SET, ("expr", [_number(CARAVANS), "|", ("n", 1)]), ("var", 7, CARAVANS)))
    s.when(("expr", _bits(CARAVANS, 1, False)), lambda: _refusal(s, NO_CARAVAN))
    s.op(SET, ("expr", [_number(CARAVANS), "^", ("n", 1)]), ("var", 7, CARAVANS))
    s.op(SET, ("expr", [_number(CARAVANS), "|", ("n", 2)]), ("var", 7, CARAVANS))


def _leave_jann(s):  # (GPL 74, 2374)
    s.when(("expr", _is(172, 0)), lambda: s.op(MOVE, ("n", -478), ("n", 59), ("n", 60), ("n", 60), ("n", 0)))
    s.op(SET, ("expr", [_number(WAY_IN), "|", ("n", 32)]), ("var", 7, WAY_IN))


def wake_script(road, stub=None) -> bytes:
    """The script of ROAD in Wake of the Ravager; STUB: its area's clean-up (_stubs)."""
    start, goal = road
    s = _begun(ground=(INSIDE[start], OPEN_GROUND) if start in INSIDE else None)
    if road == (50, 59):
        _caravan(s)
    if stub:
        _call(s, *stub)
    if start == 50:  # (gone already)
        return s.bytes()
    s.op(*SCREEN)
    if start == 59:
        _leave_jann(s)
    elif road == (1, 50):
        s.op(SET, ("expr", [_number(WAY_IN), "|", ("n", 256)]), ("var", 7, WAY_IN))
        s.flag(83, 1)
    elif road == (1, 55):
        s.flag(84, 1)
    _move(s, goal, WAKE_ROADS[road].square)
    return s.bytes()


def edge_calls(code: bytes) -> Tuple[bytes, Dict[int, int]]:
    """EDGES with ways in for another script (14h) to its parts that end in 15h (OWN_EDGE), and their places."""
    places = {}
    for area, place in OWN_EDGE.items():
        places[area] = len(code)
        code += gpl.encode_op((HERE, [("n", place)])) + gpl.encode_op((RETURN, []))
    return code, places


def script_chunks(chunks, out, sequel=False) -> Dict[Tuple[str, int], bytes]:
    """The roads' scripts and the game's scripts they call into, from CHUNKS as changed so far in OUT."""
    if sequel:
        code, places = _stubs({**chunks, **out})
        return {**code, **{("GPL ", number(road, True)): wake_script(road, places.get(road)) for road in WAKE_ROADS}}
    edges = ("GPL ", EDGES)
    if edges not in chunks:
        return {}
    code, places = edge_calls(out.get(edges, chunks[edges]))
    return {edges: code, **{("GPL ", number(road)): script(road, places) for road in SL_ROADS}}


# ---- the trip ----

SEEN = 18  # squares: a pack this near sees the party and hunts it (GPL 98)
WANDERERS = {False: {area: kinds for areas, kinds in (  # who they can be (the ones GPL 99 takes off)
    ((2, 4, 5), (171, 70, 150, 176, 158, 151, 265, 293, 291, 296)),
    ((6, 27), (172, 70, 215, 152, 173, 278, 292, 289, 296, 269)),
    ((7, 8), (290, 296, 292, 167, 166, 149, 178, 179, 164, 171)),
    ((9, 10, 18, 20), (169, 166, 296, 290, 293, 168, 149, 158, 278, 162)),
    ((15, 31), (291, 296, 289, 150, 265, 178, 179, 167, 71, 170)),
    ((33, 34, 35), (296, 290, 292, 167, 151, 278, 179, 170, 162, 175, 164, 176))) for area in areas},
    True: {50: (200, 204, 60, 299)}}  # (Tyr's ambushes: GPL 142)
SETTLE = 1.5  # seconds the next area is up before the party goes on: the area's scenes start in the first
TALKED = 3.0  # ... and after a talk with foes on the way: they start the fight in the first, or let the party be
STUCK = 20.0  # ... and for the way out to do something at all
SERF, SERF_STOPS = 260, 10


def foes_near(gd, area, sequel=False) -> bool:
    """Whether random foes are near enough to see the party."""
    kinds = WANDERERS[sequel].get(area, ())
    if not kinds or not sequel and not gd.flag(FOES_HERE):
        return False
    thing = npclights.RAV_THING if sequel else npclights.SL_THING
    table = gd.guest.read(gd.ds * 16 + thing.things, game.MAP_THING_COUNT * thing.size)
    x, y = struct.unpack_from("<HH", table, thing.feet)
    for at in range(game.PARTY_SIZE * thing.size, len(table), thing.size):
        if abs(struct.unpack_from("<h", table, at + thing.obj)[0]) in kinds:
            foe_x, foe_y = struct.unpack_from("<HH", table, at + thing.feet)
            if max(abs(foe_x - x), abs(foe_y - y)) <= SEEN * 16:
                return True
    return False


class Trip:
    """A trip under way: AREAS, the one the party is in first."""

    def __init__(self, areas, sequel=False):
        self.areas, self.sequel = list(areas), sequel
        self.start = areas[0]
        self.seconds = 0  # (the log's one line for them all)
        self.asked: Optional[float] = None  # (when the road under way was asked for)
        self.since: Optional[float] = None  # (when the map came up)
        self.over: Optional[float] = None  # (when it ended)
        self.up = False  # (the map has been up: a window after that is the player's or somebody's)
        self.settling: Optional[bool] = None  # (chosen in the seconds after a load, which it waits out)
        self.way = 0  # (the area the banner waits in)
        self.talk: Optional[float] = None  # (when foes on the way were last seen talking)
        self.last = False  # (the road under way ends the trip: someone comes along who has something to say there)

    def loads(self, loading) -> bool:
        """Whether a load ends the trip: any but the one it was chosen just after."""
        self.settling = loading and self.settling is not False
        return loading and not self.settling

    def take_back(self, log, loaded=False) -> None:
        """The road asked for and not yet taken, asked for no more; and the banner, unless foes ended the trip (as a fight
        starts the helper puts it up itself: it may still be about to) and no other game has been LOADED since."""
        gd, at = log.game, log.tsr_hdr + log.quicksave.layout.req
        request, = struct.unpack("<H", gd.guest.read(at, 2))
        if loaded or request != quicksave.REQ_NOTICE and not (gd.fight_on() and gd.region() == self.way):
            log.quicksave.banner(gd, "")
        if self.asked is not None and len(self.areas) > 1 and request == self.road:
            log.quicksave.take_back(gd)

    @property
    def road(self) -> int:
        return number((self.areas[0], self.areas[1]), self.sequel)

    def tick(self, log, now) -> bool:
        """One look; False once the trip is over."""
        gd = log.game
        area = gd.region()
        screen = gd._word(log.quicksave.layout.screen_is)
        if gd.fight_on():
            return False
        foes = area != self.start and foes_near(gd, area, self.sequel)
        if screen == quicksave.WINDOW_UP and self.up:
            if not foes:
                return False  # (someone with something to say; or the road's script did, and kept the party there)
            self.talk = now  # (Tyr's robbers: they talk before the map's first pass, and fight after)
            return True
        if self.talk is not None:
            return now - self.talk < TALKED
        ready = log._map_up() and log.quicksave._running
        if self.asked is not None:
            if area == self.areas[1]:
                self.asked, self.since = None, None
                self.areas.pop(0)
                if self.last or len(self.areas) == 1:
                    return False
            elif area == self.areas[0]:
                return now - self.asked < STUCK
        if area != self.areas[0]:
            return False  # (somewhere else: the story took the party)
        if not ready:
            self.since = None
            return True
        self.up = True
        if self.since is None:
            self.since = now
        at = log.tsr_hdr + log.quicksave.layout.req
        busy, = struct.unpack("<H", gd.guest.read(at, 2))
        if foes:
            if busy and busy < quicksave.DONE or log.quicksave._asked is not None:
                return True  # (a save, or its answer not read yet: the banner after it, or as they start the fight)
            log.quicksave.notice(gd)
            return False
        if now - self.since < SETTLE:
            return True
        if busy and busy < quicksave.DONE or log.quicksave._asked is not None:  # (a save, or its answer not read yet)
            return True
        self.last = not self.sequel and self.areas[1] == SERF_STOPS and gd.flag(SERF)
        # the banner, for the next area on the way alone: a pack there can start its fight before the next look here
        self.way = 0 if self.last or len(self.areas) == 2 else self.areas[1]
        log.quicksave.banner(gd, WAYLAID if self.way else "", self.way)
        log.quicksave.run(gd, self.road)
        self.asked = now
        return True
