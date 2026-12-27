"""Festivals of the Merchants' Calendar in the game (Daaki's, 2026-12-16): the day's festival in a game number
the scripts read, and Shattered Lands' arena on a festival day.

- The day (tyrcalendar.festival): the three five-day festivals and highest and lowest sun. The dice log
  tells each (tyrcalendar.festival_line) and keeps the game's number NUMBER at the day's KINDS value
  (mark): 1-5 in the game's first year from its opening day, 11-15 after it (LATER added), 0 on an
  everyday day. A save keeps it; the Loader puts it right at the next look.
- The arena (Shattered Lands' script 2, arena_script): on a festival day the Announcer opens the visit
  with the festival (OPENING) before his own speech; after a won wave the crowd throws twice the purses
  (at least two) with a word of the festival (CROWD; the awed crowd, once a second wave was sent, has its own, AWED_AT); the 1,000th visit's speech no longer gives King
  Tectuktitlay's gifts (El's Drinker and the Bone Gythka +3) but promises them, and the first festival
  visit from the 1,000th on gives them (KING_GIFTS; GIVEN_KING set).
- The prizes (Daaki's list, 2026-12-16): on each festival of the game's first year the first arena visit
  gives the gladiators two items (PRIZES, told by PRIZE_WORDS), once a game (GIVEN, a number a festival).
  In Teaquetzl (script 184, village_script) Chahl names a festival day, and its prizes, when an arena visit
  hasn't given them, are left in the party's hut (Daaki's, 2026-12-16; the sequel has no prizes, his choice).
  Each is the game's or the Loader's own item, made as its own object (object_chunks: the Loader's copy
  of SEGOBJEX gets a record for those that had none, and the Leather Helm +1 an object of its own,
  HELM_OBJECT, the game's leather helm's picture).
- The shops (prices.py): 10% more off on a festival day, 40% the most (DSCLOG's FESTIVAL_DAY, a bit of its
  header's FIRE_SUNS; DSCLOG2's header word FESTIVAL_DAY), the dice log setting it (_festival_shops).
- The greetings (GREETINGS): three merchants in each game (at each of their welcomes) wish the party a happy festival before their own
  welcome (greeting_chunks: a jump at the welcome to code after the script's end, scriptfixes.repaired).
"""

import struct
from typing import Dict, List, Optional, Tuple

from . import game, gpl, tyrcalendar

# The game's numbers (DEVELOPMENT-INTERNALS.md's "The game's numbers": Shattered Lands' scripts use 0-136,
# the sequel's 0-150)
NUMBER = {False: 140, True: 165}  # (the day's festival: KINDS' value, LATER more after the first year)
GIVEN_KING = 146  # (Shattered Lands: 1 once King Tectuktitlay's festival gifts are given)
KINDS = {"Highest Sun": 1, "Dessalia": 2, "Lowest Sun": 3, "Assalia": 4, "Zenalia": 5}
GIVEN = {kind: 140 + kind for kind in KINDS.values()}  # (Shattered Lands: 1 once that festival's prizes are given)
LATER = 10  # (added after the game's first year: the first year's festivals alone give prizes)


def value(clock: Optional[int], sequel: bool = False) -> int:
    """NUMBER's value at game clock CLOCK: the day's festival (KINDS), LATER more past the game's first
    year from its opening day; 0 on an everyday day or with no clock."""
    if clock is None:
        return 0
    kind = KINDS.get(tyrcalendar.festival(tyrcalendar.date_of(clock, sequel)[1]) or "", 0)
    return kind + (LATER if kind and max(0, clock) >= tyrcalendar.YEAR else 0)


def mark(gd, clock: Optional[int]) -> bool:
    """NUMBER put at its value for CLOCK, if it isn't; False while the numbers have no place in memory."""
    numbers = game.numbers_pointer(gd)
    if not numbers or clock is None:
        return False
    at = numbers + NUMBER[getattr(gd, "sequel", False)] * 2
    want = value(clock, getattr(gd, "sequel", False))
    now, = struct.unpack("<h", gd.guest.read(at, 2))
    if game.numbers_pointer(gd) != numbers:
        return False  # (the table moved or went as it was read: tried again next pass)
    if now != want:
        gd.guest.write(at, struct.pack("<h", want))
    return True


# --- The arena (Shattered Lands' script 2) ---------------------------------------------------------------

ARENA_SCRIPT = 2
GOTO, SAY, SET, TEST, IF_NOT, END_IF, HERE, DROP = 0x64, 0x4F, 0x16, 0x18, 0x3E, 0x67, 0x09, 0x25
DO_PART, RETURN = 0x13, 0x15  # (a part of the same script, and its end)
ANNOUNCER, NARRATE = 115, 98  # (the windows the Announcer's words and the narration are in)
OPENING_AT, OPENING_NEXT = 0x411, 0x414  # (a visit's start: the command before the switch on its count)
PURSES_AT, PURSES_SECOND, PURSES_NEXT = 0x192, 0x199, 0x1AD  # (the crowd's purses counted: local 1 = random(3), then COUNT_REST)
CROWD_AT, CROWD_NEXT = 0x1BC, 0x1E2  # ("The crowd throws money down to you. ")
AWED_AT, AWED_NEXT = 0x1386, 0x138F  # (after "The crowd is awed...": local 8 = random(2), the number of the music; its purses
# are the ones counted at PURSES_AT, as script 2 goes on there)
THOUSAND_AT, THOUSAND_END = 0x98E, 0xA55  # (the 1,000th visit's speech and gifts, to its last command)
CROWD = "The crowd throws money down to you. "
GIFTS_LINE = "King Tectuktitlay himself has sent gifts for these brave souls. "
VISITS = ("var", 0x87, 12)  # (the game's number 12: the arena's visits)
FESTIVAL = ("var", 0x87, NUMBER[False])
PURSES = ("var", 0x82, 1)  # (local 1, read)
PURSES_SET = ("var", 2, 1)  # (local 1, set)
COUNT_REST = [(0x06, [PURSES]), (TEST, [("expr", ["(", ("var", 0x8D, 13), "==", ("n", 1), ")"])]), (IF_NOT, [("n", 0x1AC)]),
              (0x7A, [PURSES, ("n", 2)]), (END_IF, [])]  # (one more purse, and two more once a second wave was sent, flag 13)
AWED_SET = ("var", 2, 8)  # (local 8, set)
LEADER, AT_X, AT_Y = ("var", 137, 37), ("var", 137, 33), ("var", 137, 34)
GIFTS = (-30001, -2271)  # (the game's own: El's Drinker +2 and the Bone Gythka +3, as its 1,000th visit makes them)

OPENING = {  # (what the Announcer says first on a festival day, by KINDS' value; Draj's own customs, as the
    # books give them: the Flowery Wars twice a year outside the Golden Moon Gate, winners gaining feathers and
    # losers losing them (Veiled Alliance pp.40-41); captives in wooden pens along the red-brick road on fight
    # days, the Jaguar Warriors the arena's champions, war chants on drums (Gladiator's Handbook pp.57-58); the
    # Moon Priests' yearly fertility rites (Veiled Alliance p.40), the king tearing out captives' hearts at
    # rites (Earth, Air, Fire and Water p.54); his titles Father of Life, Master of the Two Moons (1991 set p.68))
    1: "Citizens of Draj! Today is Highest Sun, and this morning the Flowery Wars were fought outside the "
       "Golden Moon Gate. Let our new-feathered warriors see how gladiators fight!",
    2: "Citizens of Draj! Today is Dessalia, and the captives wait in their pens along the red-brick road. "
       "Judge them well, and feast your eyes on our gladiators!",
    3: "Citizens of Draj! Today is Lowest Sun, and the Flowery Wars were fought again at the Golden Moon Gate. "
       "Those who lost their feathers, watch our gladiators and learn!",
    4: "Citizens of Draj! Today is Assalia! Beat the war drums, for our gladiators fight before the Jaguar "
       "Warriors, the champions of this arena!",
    5: "Citizens of Draj! Today is Zenalia, and the Moon Priests keep the rite for the fields. Hearts for the "
       "Father of Life, and blood on the sand for us!",
}
FESTIVAL_CROWD = "It is a festival day, and the crowd throws down twice the money it would. "
THOUSAND = ("This day is very special. Let's have a round of applause for the one thousandth fight of our "
            "gladiators. King Tectuktitlay himself will honour these brave souls at the city's next festival!")
KING_GIFTS = ("And on this festival day, as he promised for their thousandth fight, King Tectuktitlay, Father "
              "of Life and Master of the Two Moons, has sent gifts for these brave souls.")


def _is(kind: int) -> Tuple:
    """The day is festival KIND (KINDS' value), in the first year or after it."""
    return ("expr", ["(", FESTIVAL, "==", ("n", kind), ")", "or", "(", FESTIVAL, "==", ("n", kind + LATER), ")"])


def _festival_day() -> Tuple:
    return ("expr", [FESTIVAL, "!=", ("n", 0)])


def _king_due() -> Tuple:
    return ("expr", ["(", FESTIVAL, "!=", ("n", 0), ")", "and", "(", VISITS, ">=", ("n", 1000), ")", "and",
                     "(", ("var", 0x87, GIVEN_KING), "==", ("n", 0), ")"])


def _gifts(s) -> None:
    """King Tectuktitlay's gifts at the leader's feet, as the game's 1,000th visit makes them."""
    s.op(HERE, LEADER)
    for obj in GIFTS:
        s.op(DROP, ("n", obj), ("n", 1), AT_X, AT_Y, ("n", 6), ("n", 0))


# The prizes: two objects a festival (the first year's), each made at the leader's feet as the king's gifts are.
DUNESONG, CLOAK_OF_PROTECTION, DOUBLE_SPEAR_1, ELVEN_CLOAK, ELVEN_BOOTS = 2594, 2429, 2702, 2546, 2548
MACE_2, ELS_SHIELD, GREAT_SWORD_2, BRACERS_AC5 = 2642, 30015, 2714, 2730
HELM_OBJECT = 2756  # (the Leather Helm +1's own object: the game's leather helm, 1021, its picture)
LEATHER_HELM = 1021
PRIZES = {2: (DUNESONG, HELM_OBJECT), 3: (DOUBLE_SPEAR_1, CLOAK_OF_PROTECTION), 4: (ELVEN_CLOAK, ELVEN_BOOTS),
          5: (MACE_2, ELS_SHIELD), 1: (GREAT_SWORD_2, BRACERS_AC5)}
PRIZE_WORDS = {  # (the prizes unnamed: the party finds them at its feet; Daaki, 2026-12-18)
    2: "In honour of Dessalia, House Tsalaxa has sent our gladiators prizes!",
    3: "In honour of Lowest Sun, the Moon Priests have sent our gladiators prizes!",
    4: "In honour of Assalia, a band of elves has paid for our gladiators' prizes!",
    5: "In honour of Zenalia, the noble clans have sent our gladiators prizes!",
    1: "In honour of Highest Sun, the Master of the Two Moons has sent our gladiators prizes!",
}


def _prizes_due(kind: int) -> Tuple:
    """Festival KIND in the game's first year (KINDS' value, not LATER's), its prizes not given yet."""
    return ("expr", ["(", FESTIVAL, "==", ("n", kind), ")", "and", "(", ("var", 0x87, GIVEN[kind]), "==", ("n", 0), ")"])


def _drop(s, objects) -> None:
    s.op(HERE, LEADER)
    for obj in objects:
        s.op(DROP, ("n", -obj), ("n", 1), AT_X, AT_Y, ("n", 6), ("n", 0))


def _prize_items(chunks) -> Dict[int, bytes]:
    """{object: its item record} of PRIZES' objects that are the Loader's (no record of their own yet)."""
    from . import npcitems, worldgear
    cloak = bytearray(npcitems.CLOAK_ITEM)
    struct.pack_into("<h", cloak, 0, -CLOAK_OF_PROTECTION)
    helm = bytearray(worldgear.LEATHER_HELM_ITEM)
    struct.pack_into("<h", helm, 0, -HELM_OBJECT)
    helm[game.ITEM_PLUS] = 1
    struct.pack_into("<H", helm, 6, worldgear.PLUS_VALUE // 4)  # (its value: a quarter of a weapon's plus)
    return {DUNESONG: worldgear.weapon(*worldgear.BOW_1), HELM_OBJECT: bytes(helm),
            DOUBLE_SPEAR_1: worldgear.weapon(*worldgear.DOUBLE_SPEAR_1), CLOAK_OF_PROTECTION: bytes(cloak),
            ELVEN_BOOTS: worldgear.ELVEN_BOOTS, GREAT_SWORD_2: worldgear.weapon(*worldgear.TWOHAND_SWORD_2),
            BRACERS_AC5: worldgear.bracers(5)}


def object_chunks(chunks) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of SEGOBJEX (CHUNKS: the game's with the Loader's other parts): a record for
    each prize object that has none (its icon's object the Loader's: icons.ICONS), the helm's object and
    picture (the game's leather helm's). Nothing for one whose number is taken, or whose object is missing."""
    from . import dataitems, worldgear
    out: Dict[Tuple[str, int], bytes] = {}
    numbers = worldgear.header_numbers(chunks)
    if ("OJFF", LEATHER_HELM) in chunks and not any(key[1] == HELM_OBJECT for key in chunks):
        out[("OJFF", HELM_OBJECT)] = chunks[("OJFF", LEATHER_HELM)]
        if ("BMP ", LEATHER_HELM) in chunks:
            out[("BMP ", HELM_OBJECT)] = chunks[("BMP ", LEATHER_HELM)]
    for obj, item in _prize_items(chunks).items():
        if ("OJFF", obj) not in {**chunks, **out} or ("RDFF", obj) in chunks:
            continue
        if obj == HELM_OBJECT and ("OJFF", obj) not in out:  # (its number some other object's: not made
            continue                                           # the helm, its look kept, #1169)
        kind, = struct.unpack_from("<H", item, game.ITEM_TYPE)
        out[("RDFF", obj)] = dataitems.item_object(item, numbers.get(kind, 0))
    return out


WORDS_SCRIPT = 225  # (the Loader's own: the arena's festival words, called from script 2; kalzith.LOADER_SCRIPTS)
CALL, START, EXIT = 0x14, 0x19, 0x31  # (a call into another script's part: place, script; a part's start and end)


def words_script() -> Tuple[bytes, Dict[str, int]]:
    """Script WORDS_SCRIPT, and where each of its parts starts: a 19h, then each part and a 19h ending it
    (a call's return, as alagorn.own_parts's), an exit after the last. Its parts: "opening" (the festival told,
    its prizes given in the first year, the king's gifts when due), "crowd" (the crowd's money, a festival's or the game's line),
    "thousand" (the 1,000th visit's speech, the gifts promised), "awed" (a festival's line after the game's
    own "The crowd is awed..." words), "village" (Chahl's words in Teaquetzl on a festival
    day, and of the prizes left in the party's hut when they are due)."""
    from .kalzith import _Script
    out, places = bytearray(gpl.encode_op((START, []))), {}

    def part(name: str, body) -> None:
        nonlocal out
        places[name] = len(out)
        s = _Script()
        body(s)
        out += s.bytes(base=len(out), end=False) + gpl.encode_op((START, []))

    def opening(s) -> None:
        for kind, words in OPENING.items():
            s.when(_is(kind), lambda words=words: (s.say(words, ANNOUNCER), s.page()))
        for kind, objects in PRIZES.items():
            s.when(_prizes_due(kind), lambda kind=kind, objects=objects: (
                s.say(PRIZE_WORDS[kind], ANNOUNCER), _drop(s, objects),
                s.op(SET, ("n", 1), ("var", 7, GIVEN[kind])), s.page()))
        s.when(_king_due(), lambda: (s.say(KING_GIFTS, ANNOUNCER), _gifts(s),
                                     s.op(SET, ("n", 1), ("var", 7, GIVEN_KING)), s.page()))

    part("opening", opening)
    part("crowd", lambda s: s.when(_festival_day(), lambda: s.say(FESTIVAL_CROWD, NARRATE),
                                   lambda: s.op(SAY, ("n", NARRATE), ("str", CROWD))))
    part("thousand", lambda s: s.say(THOUSAND, ANNOUNCER))
    part("awed", lambda s: s.when(_festival_day(), lambda: s.say(FESTIVAL_CROWD, NARRATE)))

    def village(s) -> None:
        for kind, words in VILLAGE_WORDS.items():
            s.when(_is(kind), lambda words=words: s.say(words, CHAHL))
        for kind, words in VILLAGE_GIFTS.items():
            s.when(_prizes_due(kind), lambda words=words: s.say(words, CHAHL))
        s.when(_festival_day(), s.page)

    part("village", village)
    return bytes(out + gpl.encode_op((EXIT, []))), places


def arena_script(script: bytes, field_types: bytes = b"", places: Optional[Dict[str, int]] = None) -> bytes:
    """The arena's script 2 with its festival days (the module's notes), its words in WORDS_SCRIPT (at
    PLACES, words_script's): a visit's start calls "opening", the crowd's line "crowd", the 1,000th
    visit's speech "thousand" (its gifts left out); the purses doubled here (they are the script's
    locals). The game clears a script's locals when it calls another script (0D0BEh), so what the script counts
    is counted after the words: before them, the crowd's money was announced and none fell (2026-12-27).
    Unchanged if any place isn't what it should be, or the script would be too long for the game's buffer."""
    from .champions import _longest, _op_at, _put
    from .kalzith import _Script
    places = places if places is not None else words_script()[1]
    try:
        ops = gpl.decode(script, field_types)
    except gpl.ScriptError:
        return script
    opening, after_opening = _op_at(ops, OPENING_AT, 0x5D)
    purses, after_purses = _op_at(ops, PURSES_AT, SET)
    crowd, after_crowd = _op_at(ops, CROWD_AT, SAY)
    thousand, _ = _op_at(ops, THOUSAND_AT, SAY)
    awed, after_awed = _op_at(ops, AWED_AT, SET)
    rest = [(o.code, o.args) for o in ops if PURSES_SECOND <= o.at < PURSES_NEXT]
    last = next((o for o in ops if o.at == THOUSAND_END), None)
    if (opening is None or after_opening is None or after_opening.at != OPENING_NEXT
            or purses is None or after_purses is None or after_purses.at != PURSES_SECOND
            or purses.args[1:] != [PURSES_SET] or rest != COUNT_REST
            or crowd is None or after_crowd is None or after_crowd.at != CROWD_NEXT
            or crowd.args != [("n", NARRATE), ("str", CROWD)]
            or thousand is None or last is None
            or awed is None or after_awed is None or after_awed.at != AWED_NEXT
            or awed.args[1:] != [AWED_SET]):
        return script
    words = lambda name: (CALL, [("n", places[name]), ("n", WORDS_SCRIPT)])
    s = _Script()
    s.label("opening")  # (a visit's start: the festival told, the king's gifts when due)
    s.op(opening.code, *opening.args)
    s.op(CALL, *words("opening")[1])
    s.op(GOTO, ("n", OPENING_NEXT))
    s.label("count")  # (a part: the crowd's purses counted, twice as many on a festival day, at least two)
    s.op(purses.code, *purses.args)
    s.when(_festival_day(), lambda: (
        s.op(SET, ("expr", [PURSES, "*", ("n", 2)]), PURSES_SET),
        s.when(("expr", [PURSES, "<", ("n", 2)]), lambda: s.op(SET, ("n", 2), PURSES_SET))))
    more, second, _, two, _ = COUNT_REST
    s.op(more[0], *more[1])
    s.when(*second[1], lambda: s.op(two[0], *two[1]))
    s.op(RETURN)
    s.label("awed")  # (a festival's line after the awed crowd's, then the game's music)
    s.op(CALL, *words("awed")[1])
    s.op(awed.code, *awed.args)
    s.op(GOTO, ("n", AWED_NEXT))
    added = s.bytes(base=len(script), end=False)
    out = bytearray(script) + added
    _put(out, OPENING_AT, OPENING_NEXT - OPENING_AT, (GOTO, [("n", s.at["opening"])]))
    count = (DO_PART, [("n", s.at["count"])])
    _put(out, AWED_AT, AWED_NEXT - AWED_AT, (GOTO, [("n", s.at["awed"])]))
    for at, end, does in ((PURSES_AT, PURSES_NEXT, [count]), (CROWD_AT, CROWD_NEXT, [words("crowd"), count]),
                          (THOUSAND_AT, THOUSAND_END, [words("thousand")])):
        # (the jump goes over the filler: run, a 61h with no switch open stops the script, "BAD GPL EXIT")
        code = b"".join(gpl.encode_op(op) for op in (*does, (GOTO, [("n", end)])))
        out[at:end] = code + bytes((gpl.FILL,)) * (end - at - len(code))
    return bytes(out) if len(out) <= _longest() else script


def script_chunks(chunks, field_types: bytes, out) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of GPLDATA: the arena's script with its festival days (on OUT's changes), and
    WORDS_SCRIPT with their words (only with the arena's changed)."""
    key = ("GPL ", ARENA_SCRIPT)
    if key not in chunks or ("GPL ", WORDS_SCRIPT) in chunks:
        return {}
    words, places = words_script()
    was = out.get(key, chunks[key])
    changed = arena_script(was, field_types, places)
    made = greeting_chunks(chunks, out, False, field_types)
    if changed == was:
        return made
    made.update({key: changed, ("GPL ", WORDS_SCRIPT): words})
    village = ("GPL ", VILLAGE_SCRIPT)
    if village in chunks:
        was = out.get(village, chunks[village])
        hut = village_script(was, field_types, places)
        if hut != was:
            made[village] = hut
    return made


# --- Teaquetzl (Shattered Lands' script 184, Chahl's talk once the party has taken up the alliance) ----------
# Daaki's (2026-12-16): talking to Chahl on a festival day, the party hears of the festival, and in the game's
# first year the festival's prizes (PRIZES), if no arena visit gave them yet, are left in the party's hut where
# the council's alliance rewards go (25h on the tiles of the chest where Swiftbite lay, HUT_TILES, as the
# script's routine at HUT_PLACE puts them). Not through that routine: when the tiles are full it moves things
# off the map (the walkthrough's lost chest contents) and skips an object the party already has; a prize finding
# no free tile is left at the leader's feet. GIVEN is set as the arena sets it: once a game.

VILLAGE_SCRIPT = 184
CHAHL = ANNOUNCER  # (the talk's window, as Chahl's own lines use)
WELCOME_AT, WELCOME_NEXT = 0x109, 0x12B  # ("Welcome back, honorable heroes. ")
WELCOME = "Welcome back, honorable heroes. "
HUT_PLACE = 0x32A  # (the script's routine placing an alliance reward in the party's hut: checked, not used)
HUT_TILES = ((107, 61), (108, 61), (109, 61))  # (the chest's tiles the routine tries; 25h gives 0 when it can't)
VILLAGE_WORDS = {  # (Chahl's words on a festival day, by KINDS' value)
    1: "Today is Highest Sun, the first day of the year, and all Teaquetzl keeps the festival. ",
    2: "Today is Dessalia, and all Teaquetzl keeps the festival. ",
    3: "Today is Lowest Sun, the middle of the year, and all Teaquetzl keeps the festival. ",
    4: "Today is Assalia, and all Teaquetzl keeps the festival. ",
    5: "Today is Zenalia, the year's last festival, and all Teaquetzl keeps it. ",
}
VILLAGE_GIFTS = {  # (and when the festival's prizes are due; unnamed, as the arena's)
    kind: "The village has left you gifts for it in your hut." for kind in (1, 2, 3, 4, 5)
}


def village_script(script: bytes, field_types: bytes = b"", places: Optional[Dict[str, int]] = None) -> bytes:
    """Script 184 with the festival in Chahl's welcome (the module's notes): after "Welcome back, honorable
    heroes." a call to WORDS_SCRIPT's "village" part, then each festival's prizes, when due, placed on the
    hut's chest (HUT_TILES) and GIVEN set. Unchanged if the welcome or the routine isn't what it should
    be, or the script would be too long for the game's buffer."""
    from .champions import _longest, _op_at, _put
    from .kalzith import _Script
    places = places if places is not None else words_script()[1]
    try:
        ops = gpl.decode(script, field_types)
    except gpl.ScriptError:
        return script
    welcome, after = _op_at(ops, WELCOME_AT, SAY)
    routine = next((o for o in ops if o.at == HUT_PLACE), None)
    if (welcome is None or after is None or after.at != WELCOME_NEXT
            or welcome.args != [("n", CHAHL), ("str", WELCOME)] or routine is None or routine.code != TEST):
        return script
    s = _Script()
    s.op(welcome.code, *welcome.args)
    s.op(CALL, ("n", places["village"]), ("n", WORDS_SCRIPT))
    def place(obj: int, tiles) -> None:  # (the first free tile of TILES, else at the leader's feet)
        if not tiles:
            s.op(HERE, LEADER)
            s.op(DROP, ("n", -obj), ("n", 1), AT_X, AT_Y, ("n", 6), ("n", 0))
            return
        x, y = tiles[0]
        put = ("op", gpl.Op(0, DROP, [("n", -obj), ("n", 1), ("n", x), ("n", y), ("n", 6), ("n", 0)]))
        s.when(("expr", ["(", put, ")", "==", ("n", 0)]), lambda: place(obj, tiles[1:]))

    for kind, objects in PRIZES.items():
        def give(objects=objects, kind=kind):
            for obj in objects:
                place(obj, HUT_TILES)
            s.op(SET, ("n", 1), ("var", 7, GIVEN[kind]))
        s.when(_prizes_due(kind), give)
    s.op(GOTO, ("n", WELCOME_NEXT))
    added = s.bytes(base=len(script), end=False)
    out = bytearray(script) + added
    _put(out, WELCOME_AT, WELCOME_NEXT - WELCOME_AT, (GOTO, [("n", len(script))]))
    return bytes(out) if len(out) <= _longest() else script


# --- The greetings: three merchants in each game, before their welcome (the scripts' own words kept) --------

SHOP_WORDS = "A happy festival to you! All my prices are a tenth lower today! "
CITY_WORDS = "A happy festival to you! The whole city keeps it, and the shops sell a tenth cheaper today. "
TAVERN_WORDS = "A happy festival to you! Drink to it with us. "
# {sequel: ((script, the welcome's place, its words: the command checked before the jump), the greeting)}; a
# script with more than one welcome (a first talk's and a later one's) has an entry for each
GREETINGS = {
    False: (((23, 0x2D, "Welcome! I am Jark, owner of this fine wagon. May I interest you "), SHOP_WORDS),  # (Jark)
            ((25, 0x22, "Welcome to my wagon"), SHOP_WORDS),  # (Kel, of the same caravan)
            ((71, 0x17B, "Welcome! Welcome! It is so nice to see so many people interested in my wares "),
             SHOP_WORDS)),  # (Melkor, merchant of Gedron)
    True: (((157, 0x77, "Welcome to my shop, "), SHOP_WORDS),  # (a shop in Tyr)
           ((157, 0x13E, "Hello. How can I help you?"), SHOP_WORDS),  # (... its other welcome)
           ((140, 0x2BC, "Welcome! Welcome to the Harbinger's Roost. "), CITY_WORDS),  # (Reyhan's inn in Tyr: the first talk)
           ((140, 0x126, "Hello, "), CITY_WORDS),  # (... a later talk: a guest of his,
           ((140, 0x1B3, "Gracious, look at you! You'd think the templars could at least make the "), CITY_WORDS),  # hurt,
           ((140, 0x281, "Good day, "), CITY_WORDS),  # or neither)
           ((159, 0x64F, "Hello, "), TAVERN_WORDS),  # (Zhur's Tavern)
           ((159, 0x98, "Good day, friends. Good day. How can I serve you?"), TAVERN_WORDS)),  # (... its other welcome)
}


def greeting_repair(script: int, code: bytes, at: int, welcome: str, words: str, sequel: bool,
                    field_types: bytes = b""):
    """The scriptfixes.Repair putting WORDS (the speaker's window) before the welcome at AT, on a festival day
    alone (NUMBER not 0); None if the command at AT isn't that welcome."""
    from . import scriptfixes
    try:
        ops = gpl.decode(code, field_types)
    except gpl.ScriptError:
        return None
    i = next((i for i, o in enumerate(ops) if o.at == at), None)
    if i is None or i + 1 >= len(ops) or ops[i].code != SAY or len(ops[i].args) != 2 \
            or ops[i].args[1] != ("str", welcome):
        return None
    was = code[at:ops[i + 1].at]
    test = gpl.encode_op((TEST, [("expr", [("var", 0x87, NUMBER[sequel]), "!=", ("n", 0)])]))
    say = gpl.encode_op((SAY, [ops[i].args[0], ("str", words)]))
    now = bytearray(test) + bytes((IF_NOT, 0, 0)) + say
    end = len(now)
    now[len(test) + 1:len(test) + 3] = end.to_bytes(2, "big")  # (the IF's address its ENDIF's: relocated)
    now += bytes((END_IF,)) + was
    return scriptfixes.Repair(script, at, was, bytes(now), greeting_name(script), relocate=(len(test) + 1,))


def greeting_name(script: int) -> str:
    """A greeting's name, as a copy's SKIP takes it (Wake of the Ravager's script fixes: ravscripts.script_fix_names)."""
    return f"festival_greeting_{script}"


def greeting_names(sequel: bool):
    return list(dict.fromkeys(greeting_name(script) for (script, _, _), _ in GREETINGS[sequel]))


def greeting_chunks(chunks, out, sequel: bool, field_types: bytes = b"", longest: int = 0,
                    skip=frozenset()) -> Dict[Tuple[str, int], bytes]:
    """The greeting scripts (GREETINGS) with their festival words, on OUT's changes; one whose welcome isn't as
    expected, that would grow too long, or whose name (greeting_name) is in SKIP left out."""
    from . import scriptfixes
    made: Dict[Tuple[str, int], bytes] = {}
    for script in dict.fromkeys(script for (script, _, _), _ in GREETINGS[sequel]):
        key = ("GPL ", script)
        if key not in chunks or greeting_name(script) in skip:
            continue
        code = out.get(key, chunks[key])
        repairs = [greeting_repair(script, code, at, welcome, words, sequel, field_types)
                   for (number, at, welcome), words in GREETINGS[sequel] if number == script]
        fixed = scriptfixes.repaired(script, code, [r for r in repairs if r is not None], longest)
        if fixed != code:
            made[key] = fixed
    return made
