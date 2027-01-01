"""Elven evenings (Daaki's pick, 2026-12-22): Shattered Lands' Elven Caravan and Tyr's Shadow Square after dark.

By night an elven market has liquor, gambling, music, dancing and the deals nobody makes by day (Dune Trader, pages
91-92), elves dance under Athas's twin moons (Elves of Athas, page 5), and Shadow Square is busiest between sunset and
the hours before dawn (City-State of Tyr, page 40). In both games these places are the same at every hour. With Day
and night on, from 18:00 to 06:00:

- a fire burns (the caravan's own fire ring, lit; a new one in the square) and elves dance round it, six or four;
- a gambler throws bones with the party: two dice each, the higher total wins, a tie is the elf's (5, 20 or 50);
- in the caravan, Madame Larissa reads the moons for 50: the first of READINGS the party has yet to see to;
- in the square, an elf sells what no shop of the sequel's does (GOODS).

The day's people and shops all stay. The Loader's copy of each area's master script runs ARRIVE as the party comes,
and CROSS as it crosses a strip out of sight of the fire (Place.strip), so an evening that falls or ends while the
party is about is seen to as well; a dancer who finds it is day ends it too. Nothing is saved: the fire on the map is
the sign that the evening is on. An attack ends it: the elves run, and stay away till the party has been by in daylight.

The scripts stay with Day and night off, and only end an evening a saved game has.
"""

import struct
from typing import Callable, Dict, NamedTuple, Optional, Tuple

from . import areahooks, areasheet, areastory, art, dataitems, game, gff, gpl, icons, kalzith, nighthunters, ravgear, wotrart

STILL = "elven_evenings_still"  # (Wake's copy with Day and night off)
SKIP = "elven_evenings"  # (left out whole)

FIRE, DANCERS, GAMBLER, TRADER = 7010, (7011, 7012, 7013), 7014, 7015  # our objects, in both games
FIRE_PICTURE = FIRE  # (worldlights: it shines)


class Place(NamedTuple):
    area: int
    fire: Tuple[int, int]  # its square, which the dance goes round
    gambler: Tuple[int, int]
    trader: Optional[Tuple[int, int]]
    strip: Tuple[int, int, int, int]  # column, row, columns, rows
    scripts: int  # the first of our scripts' numbers (ARRIVE on, one each)
    before: int  # the master script's command ours goes before
    ring: Tuple[int, int]  # the fire ring's object and its picture's lit frame's bank
    scenery: int  # what the fire is to a click: the caravan's is its ring's (the party may rest there)
    people: Tuple[int, Tuple[int, ...]]  # whose sheet they have, and whose looks (the dancers', the gambler's, the trader's)
    face: int  # the gambler's
    hostile: Tuple[int, ...]  # flags with which there is no evening
    dancers: Tuple[int, int, int]  # how many of each of the three (Tyr's people leave 8 of the sequel's 42 places)


SL = Place(26, (76, 10), (71, 14), None, (8, 27, 104, 1), 226, 434, (1307, 158), 1307,
           (105, (305, 304, 307, 203)), 50, (123,), (2, 2, 2))
WAKE = Place(50, (30, 50), (35, 47), (31, 61), (48, 26, 1, 70), 341, 0x5A9, (1317, 648), 3533,
             (123, (305, 171, 196, 75, 12)), 114, (), (2, 1, 1))
RING_AT = (1212, 163)  # the caravan's fire ring on its map (its picture's corner)
TRADER_FACE = 38  # (neither game's scripts show it: a hooded elf)
ARRIVE, CROSS, DANCE, NEAR, TOUCH, BONES, FLEE, TRADE = range(8)  # our scripts, from Place.scripts on

# Wake's one-use goods, none sold by its shops: six scrolls (Web, Dispel Magic, Haste, Stone Skin, Wall of Fire, Cone
# of Cold), three potions (Invisible to Undead, Protection from Fire, Cure Serious Wounds) and three fruits (Barkskin,
# Free Action, Neutralize Poison). A pack holds twelve. Made anew each night, at the game's prices.
GOODS = (31314, 31321, 31322, 31333, 31334, 31340, 31901, 31911, 31921, 31951, 31971, 31972)

BETS = (5, 20, 50)
MOONS = 50  # Larissa's price by night (35 for her usual one)
NEAR_BY = 9  # squares
AWAY = 999
LEADER, SELF = ("var", 137, 37), ("var", 137, 38)
FOUND_X, FOUND_Y = ("var", 137, 33), ("var", 137, 34)
NARRATOR = 98
MINE, THEIRS = 5, 6  # the script's numbers for the two throws
NUMBERS = ("two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")

# WRITING-STYLE.md's checklist run on every line below, 2026-12-22
LINES = {
    "sl near": "Elves whirl around the fire in the moonlight. A drum beats time, faster and faster!",
    "wotr near": "Shadow Square is wide awake. Elves dance around a fire, and a drum beats time!",
    "dawn": "The sky pales. The elves put out their fire and slip away.",
    "touch": "The elf laughs, spins away and is back in the dance.",
    "flee": "The drum stops. The elves grab what they own and scatter into the dark!",
}
HELLO = "Sit, sit! I have two bones for you and two for me. What will you bet?"
POOR = "You need five ceramic to play. Watch the dancers! That's free."
RULES = "We throw two bones each. High throw wins. If we tie, I win."
HONEST = "Honest? They're elven dice! Throw and find out."
WON, LOST, TIED = "Ha! The bones like you. Again?", "Mine! Your luck will turn. Again?", "A tie! That's mine. Again?"
BYE = "Come back when your purse is heavy!"

TRADER_HELLO = "Keep your voice down. I sell what the day shops won't."
TRADER_SHOP = "Look, but be quick."
TRADER_SOLD = "Don't bring any templars next time."
WHY_NIGHT = "Templars. They search the stalls by day. At night they're drinking."
WHERE_FROM = "I run fast, and I don't ask who dropped it. Don't ask me, either."

ASK_MOONS = "Will you read the moons for us?"
BESIDE = "Will you tell me my fortune?"  # the reply in Larissa's menu (GPL 26) that ours goes above
MOONS_PRICE = "Ral and Guthay are up. They see all the land at once. For 50 ceramic pieces I will ask them what waits for you. Will you pay?"
MOONS_POOR = "The moons are patient. Come back when you have the money."
MOONS_LOOK = "Madame Larissa turns her face up to the two moons. She does not blink."
# (the flag that says it is done, what she sees). True, all of it, from the game's own talk: the oasis's druid (GPL
# 90), the caravan's visitor on the hot springs (32, 128), Tara's druid (12), the caravan's guard and the ghost on
# Balkazar (22, 161), Teaquetzl (183).
READINGS = (
    (370, "I see an oasis with a sickness in it. A defiler has camped at its southwest side. He drinks the life out of the ground."),
    (485, "Steam! I see hot springs, southwest of here. A templar works his slaves day and night, digging for copper."),
    (77, "I see a woman in the east tower of a castle. Steel cannot end her. A druid is held there who knows what can."),
    (34, "I see the bones of a great Wyrm, to the west. The defiler Balkazar sits deep inside. He is proud. Use his pride against him."),
    (138, "I see Draj, and an army under its walls. One village cannot stand against it. All of them might."),
)
MOONS_QUIET = "The moons show me nothing more tonight. Keep your money."

_n = areastory.number
_op = areastory.command


def _objects(place: Place) -> Tuple[int, ...]:
    return (FIRE, *DANCERS, GAMBLER) + ((TRADER,) if place.trader else ())


def _distance(obj: int) -> tuple:
    return ("op", gpl.Op(0, 0x80, [LEADER, ("n", -obj)]))


def _here(obj: int) -> list:
    return ["(", "(", _distance(obj), ")", "<", _n(AWAY), ")"]


def _gone(obj: int) -> list:
    return ["(", "(", _distance(obj), ")", "==", _n(AWAY), ")"]


def _tell(script, text: str) -> None:
    """TEXT as the narrator's, on a page of its own."""
    _op(script, 0x54, 0)
    script.shown = 0
    script.say(text, NARRATOR)
    script.op(0x4F, _n(NARRATOR), kalzith.MORE)
    script.op(0x4F, _n(NARRATOR), kalzith.CLEAR)
    script.shown = 0


def _off(script, objects) -> None:
    for obj in objects:
        script.when(("expr", _here(obj)), lambda obj=obj: _op(script, 0x5E, -obj, 255, 99, 99, 0))


def _evening(place: Place, night: bool) -> list:
    """The test for the hours of an evening, with nobody up in arms."""
    if not night:
        return ["(", _n(0), "==", _n(1), ")"]
    out = ["(", *nighthunters.night_test(), ")"]
    for flag in place.hostile:
        out += ["and", "(", ("var", 141, flag), "==", _n(0), ")"]
    return out


def _script(body: Callable, called: bool = False) -> bytes:
    """BODY as a script. One that another CALLED (14h) goes back to it (19h): 31h ends the caller too, as 15h does."""
    script = kalzith._Script()
    script.op(kalzith.BEGIN)
    body(script)
    if called:
        script.op(kalzith.BEGIN)
    return script.bytes()


def _arrive(place: Place, night: bool) -> bytes:
    """As the party comes: the evening's people put out if they aren't yet, and given their parts; by day, taken in."""
    first = place.scripts

    def on(s):
        def out():
            for obj, count, (x, y) in _posts(place):
                _op(s, 0x25, -obj, count, x, y, 6, 0)
        s.when(("expr", _gone(FIRE)), out)
        s.when(("expr", _here(DANCERS[0])), lambda: parts(s))  # (not once they have fled: FLEE leaves only the fire)

    def parts(s):
        for obj in DANCERS:
            _op(s, 0x6F, 1, first + DANCE, -obj)
            _op(s, 0x6E, 1, first + TOUCH, -obj)
        _op(s, 0x6E, 1, first + BONES, -GAMBLER)
        if place.trader:
            _op(s, 0x6E, 1, first + TRADE, -TRADER)
        for obj in _objects(place)[1:]:
            _op(s, 0x65, 1, first + FLEE, -obj)
        # (on the gambler, who is one: a dancer of whom there are two told it twice, 2026-12-27)
        _op(s, 0x1B, 1, first + NEAR, -GAMBLER, NEAR_BY)
    return _script(lambda s: s.when(("expr", _evening(place, night)), lambda: on(s), lambda: _off(s, _objects(place))),
                   called=True)  # (the sequel's master scripts end by lighting the screen again)


def _posts(place: Place):
    """(object, how many, square) for everyone, the fire first (it is the sign of an evening)."""
    x, y = place.fire
    yield FIRE, 1, (x, y)
    yield GAMBLER, 1, place.gambler
    if place.trader:
        yield TRADER, 1, place.trader
    for obj, count, at in zip(DANCERS, place.dancers, ((x, y - 2), (x + 4, y + 2), (x - 4, y + 2))):
        yield obj, count, at


def _cross(place: Place, night: bool) -> bytes:
    """Over the strip: ARRIVE's part when the hour has turned since."""
    def turn(s, test):
        s.when(("expr", test), lambda: _op(s, 0x14, 1, place.scripts + ARRIVE))
    return _script(lambda s: s.when(("expr", _evening(place, night)), lambda: turn(s, _gone(FIRE)),
                                    lambda: turn(s, _here(FIRE))))


def _dance(place: Place, night: bool) -> bytes:
    """A dancer with nowhere to go: on to the next of six squares round the fire. By day the evening is over."""
    x, y = place.fire

    def walk(s, dx: int, dy: int):
        return lambda: _op(s, 0x3C, x + dx, y + dy, SELF)

    def step(s):
        _op(s, 0x09, SELF)

        def right():
            s.when(("expr", [FOUND_Y, "<", _n(y + 1)]), walk(s, 4, 2), walk(s, 0, 4))

        def left():
            s.when(("expr", [FOUND_Y, ">", _n(y)]), walk(s, -4, -1), walk(s, 0, -2))

        def middle():
            s.when(("expr", [FOUND_Y, "<", _n(y + 1)]), walk(s, 4, -1), walk(s, -4, 2))
        s.when(("expr", [FOUND_X, ">", _n(x + 2)]), right,
               lambda: s.when(("expr", [FOUND_X, "<", _n(x - 2)]), left, middle))

    def why(s):
        """The morning's line, or at night (the caravan attacked, Day and night switched off) the other."""
        s.when(("expr", nighthunters.night_test()), lambda: _tell(s, LINES["flee"]), lambda: _tell(s, LINES["dawn"]))

    def over(s):
        s.when(("expr", ["(", _distance(FIRE), ")", "<", _n(2 * NEAR_BY)]), lambda: why(s))
        _off(s, _objects(place))
    return _script(lambda s: s.when(("expr", _evening(place, night)), lambda: step(s), lambda: over(s)))


def _near(place: Place) -> bytes:
    def body(s):
        _op(s, 0x1D, SELF)  # (told once a visit)
        _tell(s, LINES["wotr near" if place.trader else "sl near"])
    return _script(body)


def _flee(place: Place) -> bytes:
    """Somebody struck: they are gone for the night. Their fire burns on, the sign that this evening has been."""
    def body(s):
        _off(s, _objects(place)[1:])
        _tell(s, LINES["flee"])
    return _script(body)


def _bones(place: Place) -> bytes:
    """The gambler's talk. The house wins the ties: the party comes out behind in the long run."""
    s = kalzith._Script()

    def pair() -> list:
        return ["(", ("op", gpl.Op(0, 0x52, [_n(5)])), ")", "+", "(", ("op", gpl.Op(0, 0x52, [_n(5)])), ")", "+", _n(2)]

    def named(number: int, text: int) -> None:
        for i, word in enumerate(NUMBERS):
            s.when(("expr", [("var", 130, number), "==", _n(i + 2)]),
                   lambda word=word: s.op(0x0A, ("var", 129, text), ("str", word)))

    def throw(bet: int) -> Callable[[], None]:
        def body():
            s.op(0x16, ("expr", pair()), ("var", 2, MINE))
            s.op(0x16, ("expr", pair()), ("var", 2, THEIRS))
            named(MINE, 0)
            named(THEIRS, 1)
            _op(s, 0x54, 0)
            for part in (("str", "You throw "), ("var", 129, 0), ("str", ". The elf throws "), ("var", 129, 1),
                         ("str", ". ")):
                s.op(0x4F, _n(NARRATOR), part)
            mine, theirs = ("var", 130, MINE), ("var", 130, THEIRS)

            def won():
                _op(s, 0x0C, bet)
                s.op(0x4F, _n(NARRATOR), ("str", f"You win {bet} ceramic pieces!"))
                s.page()
                _op(s, 0x54, place.face)
                s.say(WON)

            def lost():
                _op(s, 0x0C, -bet)
                s.op(0x4F, _n(NARRATOR), ("str", f"You lose {bet} ceramic pieces."))
                s.page()
                _op(s, 0x54, place.face)
                s.when(("expr", [mine, "==", theirs]), lambda: s.say(TIED), lambda: s.say(LOST))
            s.when(("expr", [mine, ">", theirs]), won, lost)
        body.again = True
        return body

    def leave():
        s.say(BYE)
        s.page()
        s.leave()
    leave.leaves = True

    def play():
        s.say(HELLO)
        s.menu([(f"I'll bet {bet} ceramic.", throw(bet), ("expr", [kalzith.MONEY, ">=", _n(bet)])) for bet in BETS]
               + [("How do we play?", lambda: s.say(RULES), kalzith.ALWAYS),
                  ("Are those dice honest?", lambda: s.say(HONEST), kalzith.ALWAYS),
                  ("Goodbye.", leave, kalzith.ALWAYS)])

    def poor():
        s.say(POOR)
        s.page()
    s.op(kalzith.BEGIN)
    _op(s, 0x54, place.face)
    s.sub("play", play)
    s.when(("expr", [kalzith.MONEY, "<", _n(BETS[0])]), poor, lambda: s.call("play"))
    return s.bytes()


def _trade() -> bytes:
    s = kalzith._Script()

    def shop():
        s.say(TRADER_SHOP)
        s.page()
        s.op(0x24, kalzith.SPEAKER)
        s.say(TRADER_SOLD)
    shop.again = True

    def leave():
        s.leave()
    leave.leaves = True
    s.op(kalzith.BEGIN)
    _op(s, 0x54, TRADER_FACE)
    s.say(TRADER_HELLO)
    s.sub("talk", lambda: s.menu([("Show me your goods.", shop, kalzith.ALWAYS),
                                  ("Why only at night?", lambda: s.say(WHY_NIGHT), kalzith.ALWAYS),
                                  ("Where do you get it all?", lambda: s.say(WHERE_FROM), kalzith.ALWAYS),
                                  ("Goodbye.", leave, kalzith.ALWAYS)]))
    s.call("talk")
    return s.bytes()


def scripts(place: Place, night: bool = True) -> Dict[int, bytes]:
    """Our scripts by number; each starts at 1."""
    made = [_arrive(place, night), _cross(place, night), _dance(place, night), _near(place),
            _script(lambda s: _tell(s, LINES["touch"])), _bones(place), _flee(place)]
    if place.trader:
        made.append(_trade())
    return {place.scripts + i: code for i, code in enumerate(made)}


def _moons(menu) -> kalzith._Script:
    """Larissa's reading by night: a reply's part, back to her MENU after it."""
    s = kalzith._Script()

    def read(readings):
        if not readings:
            s.say(MOONS_QUIET)
            return
        (flag, text), rest = readings[0], readings[1:]

        def seen():
            _op(s, 0x0C, -MOONS)
            s.say(text)
        s.when(("expr", [("var", 141, flag), "==", _n(0)]), seen, lambda: read(rest))

    def pay():
        s.clear()
        s.say(MOONS_LOOK, NARRATOR)
        s.page()
        read(READINGS)
    s.say(MOONS_PRICE)
    s.when(("expr", ["(", ("op", gpl.Op(0, 0x38, [])), ")"]),
           lambda: s.when(("expr", [kalzith.MONEY, "<", _n(MOONS)]), lambda: s.say(MOONS_POOR), pay))
    s.op(0x15)
    return s


def script_chunks(chunks: gff.Chunks, out: Optional[gff.Chunks] = None, wake: bool = False,
                  night: bool = True) -> gff.Chunks:
    """The scripts' copy with the evenings, from OUT (the Loader's changes so far) or else CHUNKS: our scripts and
    their entry points (a save keeps a part by its entry), the master script's two calls and Larissa's reply. None in a
    copy not as expected."""
    place = WAKE if wake else SL
    work = {**chunks, **(out or {})}
    before = dict(work)
    key = ("MAS ", place.area)
    made = scripts(place, night)
    if key not in work or kalzith.ENTRIES not in work or any(("GPL ", n) in work for n in made):
        return {}
    for n, code in made.items():
        work["GPL ", n] = code
        work[kalzith.ENTRIES] = kalzith.with_entry(work[kalzith.ENTRIES], n)
    try:
        ops = gpl.decode(work[key], areahooks.fields(work))
        first = areahooks.place(ops, place.before, place.area)
        script = kalzith._Script()
        _op(script, 0x6A, *place.strip, 1, place.scripts + CROSS, 0)
        _op(script, 0x14, 1, place.scripts + ARRIVE)
        areahooks.insert(work, key, ops, first, script)
        if not wake and night:
            areahooks.put_reply(work, ("GPL ", 26), BESIDE, ASK_MOONS, ("expr", _evening(place, True)), _moons)
    except (gpl.ScriptError, KeyError, ValueError):
        return {}
    return {k: v for k, v in work.items() if before.get(k) != v}


def _person(chunks: gff.Chunks, obj: int, sheet: int, look: int, name: str, wake: bool, items=()) -> gff.Chunks:
    """OBJ, a peaceful elf with SHEET's numbers and LOOK's figure, empty-handed but for ITEMS (objects) in the pack."""
    records, end = dataitems.records(chunks["RDFF", sheet])
    records = records[:2]
    creature = bytearray(records[0].data)
    struct.pack_into("<h", creature, 6, -obj)
    for offset in game.CREATURE_ITEM_LISTS:
        struct.pack_into("<H", creature, offset, 9999 if wake else 0)
    records[0] = records[0]._replace(data=bytes(creature))
    areasheet.apply(records, wake, {"name": name, "race": game.ELF_RACE})
    own = bytearray(records[1].data)
    struct.pack_into("<h", own, 14 if wake else 16, -DANCERS[0])  # (the same word, one sheet for all: Tyr has 4 to spare)
    records[1] = records[1]._replace(data=bytes(own))
    rdff = dataitems.chunk(records, end)
    if items:
        rdff = ravgear.with_pack_items(rdff, [areastory.item(chunks, n) for n in items])
    return {("RDFF", obj): rdff, ("OJFF", obj): chunks["OJFF", look]}


def _fire(chunks: gff.Chunks, place: Place) -> gff.Chunks:
    """The fire: the ring's picture lit. In the caravan it stands exactly on the ring (at RING_AT)."""
    _, bank = place.ring
    picture = chunks["BMP ", bank]
    if place is SL:
        _, cold, _ = art.decode_frame(picture, 0)
        _, height, rows = art.decode_frame(picture, 1)
        x, y = (at * 16 + 8 - edge for at, edge in zip(place.fire, (RING_AT[0], RING_AT[1] + cold - height)))
        lit = icons.encode(rows)
    else:
        rows = [[p or None for p in row] for row in wotrart.decode_plnr(picture, 1)]
        x, y = len(rows[0]) // 2, len(rows) - 8
        lit = art.plnr_frames([rows, rows])
    return {("RDFF", FIRE): dataitems.renumbered(chunks["RDFF", place.scenery], FIRE),
            ("OJFF", FIRE): struct.pack("<Hhh6xHH", 16, x, y, FIRE_PICTURE, 0), ("BMP ", FIRE_PICTURE): lit}


def object_chunks(chunks: gff.Chunks, wake: bool = False) -> gff.Chunks:
    """The objects' copy with the evening's fire and elves; none if one's number is taken or a source is missing."""
    place = WAKE if wake else SL
    if any(number in range(FIRE, TRADER + 1) for kind, number in chunks if kind in ("OJFF", "RDFF", "BMP ")):
        return {}
    sheet, looks = place.people
    try:
        made = _fire(chunks, place)
        for obj, look in zip(DANCERS, looks):
            made.update(_person(chunks, obj, sheet, look, "Elven Dancer", wake))
        made.update(_person(chunks, GAMBLER, sheet, looks[3], "Elven Gambler", wake))
        if place.trader:
            made.update(_person(chunks, TRADER, sheet, looks[4], "Night Trader", wake, GOODS))
    except (KeyError, ValueError, IndexError, struct.error):
        return {}
    return made
