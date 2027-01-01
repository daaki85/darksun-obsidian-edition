"""Compile editor descriptions, without depending on Tk or Pillow at game start."""
import json
import collections
import itertools
import re
import struct
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

from . import (areacasts, arealights, areanumbers, areas, carried, game, celgor, dataitems, festivals, gpl, haysneak, isles, islesart,
               journal, kalzith, pensasks, pickpocket, quests, ravgear, ravlog, ravscripts, scriptfixes, shapeshift, tyrfeyrs)

# All SL bit flags are in use. Keep quest booleans in saved global words.
# Stock GPLDATA cannot tell us about words used by the Loader (including
# haysneak's four skill checks and rolls). Reserve them from their owners.
LOADER_WORDS = {
    "sl": {scriptfixes.MIRLON_SENT, celgor.RESULT, celgor.WAITED, festivals.NUMBER[False],
           *festivals.GIVEN.values(), festivals.GIVEN_KING, haysneak.HIDE_NEED, haysneak.QUIET_NEED,
           haysneak.HIDE_ROLL, haysneak.QUIET_ROLL, pickpocket.CAUGHT_NUMBER, *journal.NUMBERS},
    "wotr": {ravscripts.POTION_CLOCK_NUMBER, *(n for n, _ in ravscripts.CRAFT_CLOCKS.values()),
             ravscripts.SHELF_READ, ravscripts.TOME_READS, ravscripts.TOME_HOUR, ravscripts.ASQUIR_CALMED, ravscripts.TEMPLE_PAID,
             ravlog.CERAMICS_PAID, *carried.WORDS, festivals.NUMBER[True], tyrfeyrs.NUMBER, pickpocket.CAUGHT_NUMBER, *journal.NUMBERS},
}
POOLS = {game: set(range(first, journal.NUMBER_COUNT)) - LOADER_WORDS[game]
         for game, first in (("sl", 137), ("wotr", 151))}
# The scripts' long numbers past the game's own and the Loader's (`place`)
MESSENGERS_LONG = 19  # (messengers.py)
LOADER_LONGS = {"sl": {MESSENGERS_LONG, pensasks.TALK, shapeshift.LONG},
                "wotr": {ravscripts.VOLCANO_LAST, ravscripts.TEMPLE_HOUR, shapeshift.LONG}}
LONGS = {game: set(range(first, quests.LONG_COUNT)) - LOADER_LONGS[game] for game, first in (("sl", 7), ("wotr", 16))}


# The numbers the Loader keeps the hour in for the maps ("night flag" and "starlight flag"): one for all of them, a
# player's own too, as it is the same hour on each. With one a map, those that ship had ten of the numbers a save has.
CLOCK_WORDS = {"sl": {"night flag": 197, "starlight flag": 195}, "wotr": {}}


NUMBER, LONG = 0x07, 0x0A  # the scripts' variables that a save keeps: 200 numbers of 16 bits and 20 long ones of 32


def variables(tree):
    if isinstance(tree, dict):
        tree = tree.values()
    elif isinstance(tree, (list, tuple)):
        if len(tree) == 3 and tree[0] == "var":
            yield tree[1] & 0x7f, tree[2]
    else:
        return
    for part in tree:
        yield from variables(part)


@lru_cache(maxsize=2)
def _pools(path, modified, size, game):
    scripts, fields = gpl.load_scripts(path.read_bytes())
    used = {found for script in scripts.values() for found in variables(gpl.decode(script, fields))}
    return (sorted(n for n in POOLS[game] - set(CLOCK_WORDS[game].values()) if (NUMBER, n) not in used),
            [quests.NUMBER_COUNT + 2 * n + half for n in sorted(LONGS[game]) if (LONG, n) not in used for half in (0, 1)])


def _free(stock):
    path = stock.files["GPLDATA.GFF"]
    info = path.stat()
    return _pools(path, info.st_mtime_ns, info.st_size, stock.game)


def pool(stock):
    """The whole numbers no script of the game uses, for counters and flags."""
    return _free(stock)[0]


def places(stock):
    """The numbers whose 16 bits can each be a flag: the halves of the free long numbers, then the whole ones."""
    whole, halves = _free(stock)
    return halves + whole


def wholes(stock):
    """The numbers that can count, or be one flag: the whole ones, then the long ones (each by its low half) from
    the last, as the flags fill them from the first."""
    whole, halves = _free(stock)
    return whole + halves[-2::-2]


# The scripts' field of a creature's record that holds its hit points now (the sheet, whole, is four further on).
HIT_POINTS = {"sl": 67, "wotr": 11}


def place(word, bit):
    """Where the scripts find a flag's BIT of WORD: the variable's kind, its number and the bit there. From
    quests.NUMBER_COUNT up a WORD is half of a long number, the low half first."""
    if word < quests.NUMBER_COUNT:
        return NUMBER, word, bit
    n, half = divmod(word - quests.NUMBER_COUNT, 2)
    return LONG, n, bit + 16 * half


def variable(word, read=True):
    """The scripts' variable of a WORD that is one flag or a counter, to READ or to write."""
    kind, n, _ = place(word, 0)
    return "var", kind | 0x80 if read else kind, n


def location(value):
    """Old layouts own the whole word. Keep those writes and comparisons unchanged."""
    if type(value) is int:
        return value, None
    if (isinstance(value, dict) and value.keys() == {"number", "bit"} and
            type(value["number"]) is int and type(value["bit"]) is int and 0 <= value["bit"] < 16):
        return value["number"], value["bit"]
    raise ValueError(f"Expected a saved number or a word and bit (0 to 15), got {value}")


# A long talk's place, counted only while it is open: one pair of saved numbers does for every map's talks. What a layout
# says of them (2.21.7's have a pair each) is not used: the build gives every map the pair (Story.automatic).
TALK_WORDS = ("Talk: next line", "Talk: current line")
LONG_TALKS = "the long talks of every map"

OFF_MAP = 255  # 5Eh's area for someone taken off the map
REVEALS = ("reveal", "reveal-ruler", "reveal-bound")
# A later act's layouts are staged beside the live ones until they ship (grey-isles/areas/<game>).
STAGED = tuple(areas.LAYOUTS.parent / stage / "areas" for stage in areas.STAGES)


def shared_flags(game, layout):
    """Flags another layout owns, read and set here by its numbers (`"shared": {"Hired": "outpost.json"}`).
    The owner must be one this layout requires, so the pair is built, or left out, together. Its file
    is the live one, or else the staged one (a staged pair is built and checked before it ships)."""
    shared = layout.get("shared", {})
    if not isinstance(shared, dict):
        raise ValueError("Expected shared flags as a name and the layout that owns it")
    found = {}
    for name, owner in shared.items():
        if not isinstance(owner, str) or owner not in layout.get("requires", []):
            raise ValueError(f"Shared flag {name} needs its owner among the required layouts")
        if name in layout.get("flags", {}) or name in layout.get("counters", {}):
            raise ValueError(f"Shared flag {name} is also one of this layout's own")
        path = next((folder / game / owner for folder in (areas.LAYOUTS, *STAGED)
                     if (folder / game / owner).exists()), areas.LAYOUTS / game / owner)
        try:
            flags = areas.read_numbers(path).get("flags", {})
        except (OSError, ValueError, AttributeError):
            raise ValueError(f"Shared flag {name}: cannot read {owner}") from None
        if name not in flags:
            raise ValueError(f"Shared flag {name} is not one of {owner}'s flags")
        location(flags[name])
        found[name] = flags[name]
    return found


def finds(name):
    """Whether a counter is one of the words whose bits remember what was searched."""
    return name.startswith("Finds ")


def spans(value, name=""):
    """The numbers that a flag or the counter NAME takes up: both halves of a long number it has to itself."""
    word, bit = location(value)
    return (word, word + 1) if bit is None and word >= quests.NUMBER_COUNT and not finds(name) else (word,)


def slots(value, name=""):
    bit = location(value)[1]
    return [(word, i) for word in spans(value, name) for i in (range(16) if bit is None else (bit,))]


def reservations(game, exclude=None, *, staged=True, recorded=True):
    """{number: the layout and the flag or counter that has it}, but for EXCLUDE's. With RECORDED, those that the
    shipped maps took for themselves too."""
    result, pairs = {}, []
    if recorded:
        result = {word: f"{file} ({part})" if file else LONG_TALKS
                  for word, (file, part) in areanumbers.shipped_words(game).items()
                  if exclude is None or file != Path(exclude).name}
    for path, data in areas.saved_layouts(game, exclude, staged=staged, read=areas.read_numbers):
        for table in ("flags", "counters"):
            values = data.get(table)
            if isinstance(values, dict):
                for name, value in values.items():
                    try:
                        words = spans(value, name)
                    except ValueError:
                        continue  # The Loader reports malformed layouts separately.
                    if words[0] in CLOCK_WORDS[game].values():
                        continue
                    if name in TALK_WORDS:
                        pairs.append(words)
                        continue
                    result.update(dict.fromkeys(words, f"{path.name} ({name})"))
    # (one pair is kept free for them all: the first that no flag has)
    talks = [word for words in pairs for word in words if word not in result]
    if LONG_TALKS not in result.values():
        result.update(dict.fromkeys(list(dict.fromkeys(talks))[:2], LONG_TALKS))
    return result


def outside(stock, layout):
    """The flags and counters in a word that no map can have in this version: an earlier one's editor gave some that the
    Loader has a use for by now."""
    clocks, whole, bits = CLOCK_WORDS[stock.game].values(), wholes(stock), places(stock)
    return [name for table in ("flags", "counters") for name, value in layout.get(table, {}).items()
            for word, bit in [location(value)] if name not in TALK_WORDS
            and not (table == "flags" and bit is None and word in clocks)
            and word not in (whole if bit is None and not finds(name) else bits)]


def owner(name, file):
    """Who has the word of the flag or counter NAME: every map's long talks, or FILE."""
    return LONG_TALKS if name in TALK_WORDS else file


def misplaced(layout):
    """The flags in a word of the hour's (CLOCK_WORDS) that aren't the hour: every map's night would set them."""
    words = CLOCK_WORDS[layout["game"]]
    hours = {layout.get(key): word for key, word in words.items()}
    return [name for name, value in layout.get("flags", {}).items()
            if location(value)[0] in words.values() and hours.get(name) != location(value)[0]]


def validate_flags(stock, flags, taken, counters=None):
    """Other layouts own entire words. Only flags of this layout can share."""
    counters = {} if counters is None else counters
    if not isinstance(flags, dict) or not isinstance(counters, dict):
        raise ValueError("Expected named flags and counters")
    if flags.keys() & counters.keys():
        raise ValueError("Use different names for flags and counters")
    claims = {}
    whole, bits = (wholes(stock), places(stock)) if flags or counters else ((), ())
    clocks = set(CLOCK_WORDS[stock.game].values())
    for name, value in {**flags, **counters}.items():
        if name in TALK_WORDS and name in counters:
            continue  # (the build's to give, Story.automatic)
        word, bit = location(value)
        if word in clocks and bit is None and name in flags and isinstance(name, str) and name.strip():
            claims[word, 0] = name
            continue
        if (not isinstance(name, str) or not name.strip() or (name in counters and bit is not None)
                or word not in (whole if bit is None and not finds(name) else bits)):
            raise ValueError(f"Invalid quest number {word} for {name}")
        for slot in slots(value, name):
            conflict = claims.get(slot) or taken.get(slot[0])
            if conflict:
                raise ValueError(f"Quest number {slot[0]}, bit {slot[1]} for {name} is already used by {conflict}")
            claims[slot] = name
    for name in counters.keys() & set(TALK_WORDS):  # (last: a flag may have a number that an older version gave them)
        for slot in slots(counters[name], name):
            if taken.get(slot[0], LONG_TALKS) == LONG_TALKS:
                claims.setdefault(slot, name)
    return claims


def free_flags(stock, used):
    """Fill partial words of this layout before claiming another number."""
    partial = {key[0] for key in used if isinstance(key, tuple)}
    available = sorted(places(stock), key=lambda n: n not in partial)
    return [(word, bit) for word in available for bit in range(16)
            if (word, bit) not in used and word not in used]


class Memory(NamedTuple):
    """The saved numbers the original scripts leave free, and who has them."""
    here: int  # this layout's
    others: int
    total: int
    spare: int  # flags that still fit in the numbers this layout has

    @property
    def free(self):
        return self.total - self.here - self.others

    def __str__(self):
        return (f"Numbers for 16 flags each   This map {self.here}   Other maps {self.others}   Free {self.free} of {self.total}"
                f"   Room for {self.spare} more flags in this map's")


def memory(stock, layout, taken):
    """How full the story memory is, with TAKEN the other layouts' numbers (reservations)."""
    words, mine, used = set(places(stock)), set(), set()
    for table in ("flags", "counters"):
        for name, value in layout.get(table, {}).items():
            if location(value)[0] in words - set(taken):
                mine.update(spans(value, name))
                used.update(slots(value, name))
    return Memory(len(mine), len(words & set(taken)), len(words), 16*len(mine) - len(used))


def _mask(kind, bit, on):
    """The number that sets BIT with | (ON) or clears it with &."""
    top = 1 << (31 if kind == LONG else 15)
    mask = ((1 << bit if on else ~(1 << bit)) + top) % (2 * top) - top
    return gpl.dword(mask) if kind == LONG else number(mask)


def bit_is(word, bit, on=True):
    """The terms that test a flag's bit."""
    kind, n, bit = place(word, bit)
    return ["(", ("var", kind | 0x80, n), "&", _mask(kind, bit, True), ")", "!=" if on else "==", number(0)]


def flag_write(value, on):
    """The arguments of the set (16h) that turns the saved flag VALUE, a whole number or a bit of one, on or off."""
    word, bit = location(value)
    if bit is None:
        return [number(int(on)), variable(word, False)]
    kind, n, bit = place(word, bit)
    return [("expr", [("var", kind | 0x80, n), "|" if on else "&", _mask(kind, bit, on)]), ("var", kind, n)]


def set_bit(script, word, bit, on):
    command(script, 0x16, *flag_write({"number": word, "bit": bit}, on))


def item(objects, n):
    areas.number(n, 1, 32767)
    record = dataitems.records(objects["RDFF", n])[0][0]
    if record.kind != dataitems.ITEM:
        raise ValueError(f"Object {n} is not an item")
    return record.data


# The engines recognise only these numbers as doors and find the other leaf by parity.
# SL DSUN.EXE 62D85h, Wake 69450h and 69698h.
DOOR_NUMBERS = {"sl": ((2051, 2200), (1131, 1180)), "wotr": ((2401, 2949),)}


def door_pairs(objects, rav):
    """Free pairs of door numbers. Never replace a stock picture or record."""
    for first, last in DOOR_NUMBERS["wotr" if rav else "sl"]:
        for odd in range(first, last, 2):
            if all((key, n) not in objects for n in (odd, odd+1) for key in ("OJFF", "RDFF")):
                yield odd


def door_numbers(actors, objects, rav, fittings=(), book=None, kind_of=str):
    """Match leaves by their stock displacement, independent of placement order. A pair stays with its door from
    start to start: BOOK (areanumbers.Numbers) keeps its odd number, KIND_OF names what stands there."""
    book = book or areanumbers.Numbers()
    pairs = list(door_pairs(objects, rav))
    if book.parted and not book.ships:
        pairs.reverse()  # (areanumbers.OWN_OBJECTS)
    leaves = {}
    for actor in actors:
        if "door" in actor:
            x, y, n = actor["at"]
            if type(n) is not int or ("OJFF", n) not in objects:
                raise ValueError("Choose a stock door or gate")
            leaves[x, y, n] = actor["door"]
    numbers = {}
    doors = [leaf for leaf in leaves if leaf[2] % 2 or leaf[2] in fittings]
    parts = book.moved(areanumbers.OBJECT, [(f"door {kind_of(n)}", f"{x},{y}") for x, y, n in doors])
    for (x, y, n), part in zip(doors, parts):
        rule = leaves[x, y, n]
        pair = book.take(areanumbers.OBJECT, part, pairs, pairs.__contains__)
        if pair is None:
            raise ValueError("No free door pairs left")
        numbers[x, y, n] = pair
        if n not in fittings and ("OJFF", n+1) in objects:
            (u, v), (r, t) = (struct.unpack_from(">HH" if rav else "<HH", objects["OJFF", i], 6)
                               for i in (n, n+1))
            other = (x+r-u, y+t-v, n+1)
            if other in leaves:
                if leaves[other] != rule:
                    raise ValueError("Use the same lock and actions on both door leaves")
                numbers[other] = pair+1
    if leaves.keys() - numbers.keys():
        raise ValueError("Place the odd-numbered door first and match the stock spacing")
    return numbers


def renamed(records, name, rav):
    """An item's RECORDS under the game's name number NAME."""
    body = bytearray(records[0].data)
    struct.pack_into("<H", body, 20 if rav else game.ITEM_NAME, name)
    records = [records[0]._replace(data=bytes(body)), *records[1:]]
    if rav:
        return records
    return [r._replace(number=name) if r.level == dataitems.ATTRIBUTE and r.of == 0 and r.kind == dataitems.NAME
            else r for r in records]


def container(stock, objects, n, look, ref):
    """The object whose record makes the scenery N, placed as REF, hold loot, and the name number it keeps (None: that
    object's own). Most furniture that looks like it opens doesn't: the game's crates, cupboards and bones on the
    ground are pictures alone (islesart.HOLDS), and a wardrobe's type only plays its doors. Those take a chest's
    record under their own name, LOOK for a picture (islesart.LOOKS)."""
    from . import areaart, areacheck
    rav = stock.game == "wotr"
    chest = 2201 if rav else 1330  # (chests that stay where they are: most of the game's own can be lifted into a pack)
    if ("RDFF", n) not in objects:
        if not islesart.holds(ref, stock.game):
            raise ValueError("Choose an openable chest or a hostile creature")
        return chest, None if rav else look
    record = dataitems.records(objects["RDFF", n])[0][0]
    if record.kind != dataitems.ITEM or stock.names.get(n, "").lower() == "chest":
        return n, None
    if areacheck.item_flags(stock, n, areacheck.USES, objects) & areaart.OPENS:
        return n, None
    name, = struct.unpack_from("<H", record.data, 20 if rav else game.ITEM_NAME)
    return chest, look if look is not None and not rav else None if name == 9999 else name


def speaking(actor):
    """Whether ACTOR is a picture that talks: somebody painted in a place nobody walks (Papan in the arena's box)."""
    return "talk" in actor and "mood" not in actor


def pictured(actor):
    """Whether ACTOR is only a picture in a group, for `show` and `hide`: a strip of the arena's crowd."""
    return actor.keys() == {"at", "group"}


def clone(stock, objects, actor, original, number, custom=False, foe=False, look=None):
    """A private object for this placement, even if the same picture occurs elsewhere. LOOK: the
    name number SL's Look box shows for searched or switched scenery (islesart.LOOKS), or either
    game's for a container (container)."""
    rav = stock.game == "wotr"
    if speaking(actor):
        if rav or actor.keys() - {"at", "group", "face", "talk", "attacked"} or ("RDFF", original) in objects:
            raise ValueError("Only a plain picture in Shattered Lands can talk without a mood")
        look_at = objects["OJFF", original]
        return {("OJFF", number): struct.pack("<H", struct.unpack_from("<H", look_at)[0] | 0x10) + look_at[2:],
                ("RDFF", number): dataitems.renumbered(objects["RDFF", ANNOUNCER], number)}
    if pictured(actor):
        if rav or ("RDFF", original) in objects:
            raise ValueError("Only a plain picture in Shattered Lands can be grouped without a mood")
        # (without 10h in its picture's first word the eye passes over it)
        return {("OJFF", number): objects["OJFF", original], ("RDFF", number): dataitems.renumbered(objects["RDFF", 2029], number)}
    mode = next((k for k in ("use", "switch", "water", "door", "rest") if k in actor), None)
    if mode:
        if actor.keys() - {"at", mode}:
            raise ValueError("Choose one use for each scenery placement")
        if ("RDFF", original) in objects and dataitems.records(objects["RDFF", original])[0][0].kind == 2:
            raise ValueError("A creature cannot be searched as scenery")
        if mode == "door":
            if stock.names.get(original, "").lower() not in ("door", "gate"):
                raise ValueError("Choose a stock door or gate")
            donor = original
        elif mode in ("switch", "rest"):
            donor = 1337 if rav else 2243
        elif mode == "water":
            donor = 2951 if rav else 1332
        else:
            donor = 1319 if rav else 2029
        rdff = dataitems.renumbered(objects["RDFF", donor], number)
        if mode == "door":
            records, end = dataitems.records(rdff)
            body = bytearray(records[0].data)
            body[16 if rav else 15] |= 5  # closed and locked so both leaves dispatch Use
            records[0] = records[0]._replace(data=bytes(body))
            rdff = dataitems.chunk(records, end)
        # The donor provides the use behaviour. Keep the original Look name
        # on named scenery, including chests with a lock or trap.
        named = look is not None and mode in ("use", "switch", "water") and not rav
        if mode == "rest" or named or (donor != original and ("RDFF", original) in objects):
            at = 20 if rav else game.ITEM_NAME
            if mode == "rest":
                # A switch supplies Use, but Look should describe the fire.
                if rav:
                    name, = struct.unpack_from("<H", item(objects, 1317), at)
                else:
                    name = 161  # NAME 1, Fire equipment
            elif named:
                name = look
            else:
                name, = struct.unpack_from("<H", item(objects, original), at)
            if name != 9999:
                records, end = dataitems.records(rdff)
                rdff = dataitems.chunk(renamed(records, name, rav), end)
        look_at = objects["OJFF", original]
        if not rav:
            # Plain scenery has no record, and its first word is 0: the eye never found it
            # (played, 2026-12-22). Everything with a record has 10h there.
            look_at = struct.pack("<H", struct.unpack_from("<H", look_at)[0] | 0x10) + look_at[2:]
        return {("OJFF", number): look_at, ("RDFF", number): rdff}
    source = original
    if "loot" in actor and ("RDFF", source) not in objects:
        raise ValueError("Choose an openable chest or a hostile creature")
    records, end = dataitems.records(objects["RDFF", source])
    first = records[0]
    data = bytearray(first.data)
    creature = first.kind == 2
    struct.pack_into("<h", data, 6 if creature else 0, -number)
    if creature:
        mood = actor.get("mood", "peaceful")
        # A waiting guardian is peaceful, and a guard who can be talked to talks, until a fight or an
        # ambush names its group or the talk turns on the party ("fight": "self").
        if actor.get("loot") and mood != "hostile" and not (foe and mood in ("peaceful", "talk")):
            raise ValueError("Friendly creatures cannot carry loot. Choose a hostile foe or a chest.")
        if ("shop" in actor) != (mood == "merchant"):
            raise ValueError("Only merchants can have shop stock")
        if mood not in ("peaceful", "talk", "hostile", "merchant"):
            raise ValueError("Choose peaceful, talk or hostile for a creature")
        if mood == "talk" and not actor.get("talk") or actor.get("talk") and mood not in ("talk", "merchant"):
            raise ValueError("Only a talking creature or a merchant has a conversation")
        if not custom:
            data[0x15 if rav else 0x1d] = 1 if rav else 4
    elif first.kind != dataitems.ITEM or "loot" not in actor or "talk" in actor or "mood" in actor:
        raise ValueError("Choose a container for loot or a creature for conversation")
    records[0] = first._replace(data=bytes(data))
    if "sheet" in actor:
        from . import areasheet
        if not creature or len(records) < 2:
            raise ValueError("Select a creature with a sheet")
        areasheet.apply(records, rav, areacasts.changed(actor), stock)
        if areasheet.has_own(actor["sheet"]):
            sheet = bytearray(records[1].data)
            struct.pack_into("<h", sheet, 14 if rav else 16, -number)
            records[1] = records[1]._replace(data=bytes(sheet))
    if "prices" in actor and "shop" not in actor:
        raise ValueError("Only a shop can set prices")
    if "shop" in actor or creature and "gear" in actor and actor.get("mood") != "hostile":
        # Discard the donor's pack too. Friendly costumes are pixels only, and an empty gear is empty hands.
        records = records[:2]
        data = bytearray(records[0].data)
        for offset in game.CREATURE_ITEM_LISTS:
            struct.pack_into("<H", data, offset, 9999 if rav else 0)
        records[0] = records[0]._replace(data=bytes(data))
    if not creature:
        if "shop" in actor:
            raise ValueError("Only a creature can open a shop")
        records = [r for r in records if r.level == 1 or r.level == dataitems.ATTRIBUTE and r.of == 0]
        # Wake 2201 and 5508 look like chests, but are type 50 scenery.
        # Use the openable crate (5164) list format, keeping the chest name and art.
        if rav and stock.names.get(original, "").lower() == "chest":
            body = bytearray(dataitems.records(objects["RDFF", 5164])[0][0].data)
            body[:2], body[20:22] = data[:2], data[20:22]
            records = [records[0]._replace(data=bytes(body))]
        if look is not None:
            records = renamed(records, look, rav)
    result = dataitems.chunk(records, end)
    if "loot" in actor or "shop" in actor:
        loot = actor.get("shop", actor.get("loot"))
        if not isinstance(loot, list) or len(loot) > 40:
            raise ValueError("Choose up to 40 items")
        add = ravgear.with_pack_items if rav else dataitems.with_items
        items = [item(objects, n) for n in loot]
        if "shop" in actor and any(struct.unpack_from("<H", it, 6)[0] in (0, 9999) for it in items):
            # (9999 marks what isn't for sale. Dearer things sell: Kel's Veiled Robe is 40,000.)
            raise ValueError("Shop items need a sale price: not 0, and not 9999, which is not for sale")
        if "prices" in actor:
            prices = actor["prices"]
            if not isinstance(prices, list) or len(prices) != len(items):
                raise ValueError("Each shop entry needs a price or a blank")
            for i, price in enumerate(prices):
                if price is not None:
                    copy = bytearray(items[i])
                    struct.pack_into("<H", copy, 6, areas.number(price, 1, 9998))
                    items[i] = bytes(copy)
        result = add(result, items)
    return {("OJFF", number): objects["OJFF", original], ("RDFF", number): result}


# SL's old Announcer in his box over the arena (area 42): the one talker of the game's that is a picture, not a creature.
ANNOUNCER = 1203
# A message of an award, which sounds the fanfare: "The party gains 3,000 experience points!"
AWARD = re.compile(r"\bgains? [\d,]+ experience")


def number(n):
    return ("n", n)


def command(script, code, *args):
    script.op(code, *(number(v) if type(v) is int else v for v in args))


def words(text, limit=240):
    if not isinstance(text, str) or not text.strip() or not text.isascii() or not text.isprintable() or len(text) > limit:
        raise ValueError(f"Use 1 to {limit} printable English keyboard characters")
    return text


def keys(data, allowed):
    if not isinstance(data, dict) or data.keys() - set(allowed.split()):
        raise ValueError(f"Expected only {allowed}")


def compile_story(borrowed, region, chunks, taken=None):
    """Resolve actor anchors, items and ETAB against the same private object numbers."""
    if borrowed.item_ids:
        from . import areaitems
        areaitems.finish(borrowed, chunks)
    from . import itemtables
    if borrowed.stock.game == "sl" and itemtables.NAMES_CHUNK in chunks:
        # The scenery names the game lacks (islesart.NAMES), for the Look box.
        names = bytearray(chunks[itemtables.NAMES_CHUNK])
        for index, name in islesart.NAMES.items():
            names.extend(bytes(max(0, (index + 1) * itemtables.NAME_SIZE - len(names))))
            names[index * itemtables.NAME_SIZE:(index + 1) * itemtables.NAME_SIZE] = name.ljust(itemtables.NAME_SIZE, b"\0")
        chunks[itemtables.NAMES_CHUNK] = bytes(names)
    if borrowed.objects is None:  # (a map with no art of its own to allocate for: world_gift reads them too)
        borrowed.objects = borrowed.stock.objects
    # (always a copy: a moved gift is added to it, and must not stay behind when the layout is refused)
    objects = {**borrowed.objects, **borrowed.chunks}
    return Story(borrowed.stock, borrowed.layout, chunks, borrowed, taken).build(region, objects)


# Optional SL world gifts, each the stock stand-in used with new items off: a torch, a staff sling, Arrows +2 or a plain
# one of its kind.
GIFTS = {"Hooded Lantern": 1233, "Eternal Light Coin": 1233, "Lantern of Continual Light": 1233,
         "Lantern of Continual Darkness": 1233, "Windlash": 1016, "Arrowbane": 2274,
         "Amulet of Magic Resistance": 2274, "Great Sword +2": 2274, "Lotulis +1": 2274,
         "Linebreaker": 1186, "Ironbulwark": 1189, "Boots of Speed": 1051, "Greenbright": 1014,
         "Headsman": 1183, "Ring of Protection +1": 2274, "Inixhide": 1022,
         # The market trader's (the merchants' isle): sold at Kel's, Melkor's and Jark's without the isles.
         "Veiled Robe": 1500, "Metal Great Sword": 1014, "Metal Lotulis": 1013,
         "Double Spear": 1186, "Trikal": 1012,
         "Great Sword +3": 2274}
# (worn where a figure doesn't show it: whoever gives one up is drawn as before)
UNSEEN = ("Ring of Protection +1", "Boots of Speed", "Amulet of Magic Resistance")


def reworded(node, old, new):
    """NODE with OLD said as NEW in every line and message in it."""
    if isinstance(node, list):
        return [reworded(part, old, new) for part in node]
    if isinstance(node, dict):
        return {key: part.replace(old, new) if key in ("text", "say", "message") and isinstance(part, str)
                else part if key == "without gifts" else reworded(part, old, new) for key, part in node.items()}
    return node


def gift_owner(name):
    """(object, item record) of a moved world gift: the merchant, foe or body that loses it."""
    from . import npcitems, worldgear
    return {"Arrowbane": (107, worldgear.ARROWBANE_ITEM),  # Kel
            "Windlash": (283, worldgear.weapon(*worldgear.STAFF_SLING_1)),  # the Bowyer
            "Amulet of Magic Resistance": (107, worldgear.MR_AMULET_ITEM),  # Kel
            "Great Sword +2": (worldgear.UPPER_CASTLE_BODY, worldgear.weapon(*worldgear.TWOHAND_SWORD_2)),
            "Lotulis +1": (2624, worldgear.weapon(*worldgear.LOTULIS_1)),  # a Hot Springs Guard's clone
            "Linebreaker": (worldgear.TROOP_LEADER, worldgear.weapon(*worldgear.POLEARM_2)),
            "Ironbulwark": (worldgear.GUARDIAN, worldgear.METAL_SHIELD_3),
            "Boots of Speed": (worldgear.DAGGER, worldgear.SPEED_BOOTS),
            "Greenbright": (22, worldgear.weapon(*worldgear.SHORT_SWORD_2)),  # Arant
            "Headsman": (91, worldgear.weapon(*worldgear.GREAT_AXE_2)),  # the arena's Announcer
            "Ring of Protection +1": (npcitems.PEHTUCL, npcitems.RING_ITEM),
            "Veiled Robe": (107, worldgear.VEILED_ROBE),  # Kel
            "Metal Great Sword": (233, worldgear.weapon(worldgear.METAL_TWOHAND_SWORD)),  # Melkor
            "Metal Lotulis": (233, worldgear.weapon(worldgear.METAL_LOTULIS)),
            "Double Spear": (106, worldgear.weapon(worldgear.DOUBLE_SPEAR)),  # Jark
            "Trikal": (106, worldgear.weapon(worldgear.TRIKAL)),
            "Great Sword +3": (2629, worldgear.weapon(*worldgear.TWOHAND_SWORD_3)),  # Balkazar's treasure chest's clone
            }[name]


TYPE_PLACE, IN_HAND = 9, 5  # (where in an item type its worn place is, and a hand's)


def _item_kind(record):
    return struct.unpack_from("<H", record, game.ITEM_TYPE)[0]


def _carries(rdff, kind):
    return any(_item_kind(r) == kind for r in dataitems.items_of(rdff))


def world_gift(imports, name):
    from . import npcgear, worldgear
    if imports.stock.game != "sl" or name not in GIFTS:
        raise ValueError(f"Unknown world gift {name}")
    objects = imports.objects
    # A light has no owner to leave: one more is made of the Loader's own object.
    light = {"Hooded Lantern": worldgear.LANTERN_ITEM, "Eternal Light Coin": worldgear.LIGHT_COIN_ITEM,
             "Lantern of Continual Light": worldgear.LIGHT_LANTERN_ITEM,
             "Lantern of Continual Darkness": worldgear.DARK_LANTERN_ITEM}.get(name)
    if light is not None:
        lamp = -struct.unpack_from("<h", light)[0]
        if worldgear.game_object_item(objects, lamp) == dataitems.placed(light):
            return lamp
        return GIFTS[name]
    if name == "Inixhide":  # (the captain's, one more as well: Legcrusher keeps his)
        return second_inixhide(imports)
    # Promote the owner's exact inline item, preserving unrelated stock.
    owner_object, record = gift_owner(name)
    reward = dataitems.placed(record)
    owner = ("RDFF", owner_object)
    base = imports.chunks.get(owner, objects.get(owner))
    picture = -struct.unpack_from("<h", reward)[0]
    if base is None or reward not in dataitems.items_of(base):
        return GIFTS[name]

    def taken(n):
        return any((kind, n) in objects or (kind, n) in imports.chunks for kind in ("OJFF", "RDFF"))
    obj = picture
    if ("RDFF", picture) in objects or ("RDFF", picture) in imports.chunks:
        if name in ("Arrowbane", "Windlash"):
            raise ValueError(f"{name} object number already in use")
        # A weapon shares its picture's object with its kind. Give the gift an object of its
        # own, counted down from the top of the scripted actors' range, showing that picture.
        obj = imports.numbers.take(areanumbers.OBJECT, f"gift {name}", range(29999, 20000, -1), lambda n: not taken(n))
        if obj is None or ("OJFF", picture) not in objects:
            raise ValueError(f"No object number left for {name}")
        imports.chunks["OJFF", obj] = objects["OJFF", picture]
    left = dataitems.with_items_removed(base, lambda r: r == reward)
    if name == "Greenbright" and _carries(left, game.CAHULAKS_TYPE):
        # Arant fights with his Cahulaks +1 now, a head in each hand: no shield (Daaki's, 2026-12-22).
        left = dataitems.with_items_removed(left, lambda r: _item_kind(r) == worldgear.WOODEN_SHIELD_TYPE)
    elif name == "Headsman":
        # The Announcer's own figure holds a small blade: a dagger, so that he has what he is drawn with (Daaki's, the same day).
        left = dataitems.with_items(left, [worldgear.weapon(worldgear.BONE_DAGGER)], worldgear.header_numbers(objects))
    imports.chunks[owner] = left
    figure = ("OJFF", owner_object)  # (drawn with it in hand: the game's own figure again)
    record = imports.chunks.get(figure, objects.get(figure))
    if record is not None and name not in UNSEEN:
        plain = npcgear.stock_figure(owner_object, record, imports.chunks[owner])
        if plain != record:
            imports.chunks[figure] = plain
            # What it has left may have a figure of its own (Arant's long sword and shield).
            imports.chunks.update(npcgear.object_chunks({**objects, **imports.chunks}, only=owner_object))
    kind = struct.unpack_from("<H", reward, game.ITEM_TYPE)[0]
    imports.chunks["RDFF", obj] = dataitems.item_object(reward, worldgear.header_numbers(objects)[kind])
    return obj


def second_inixhide(imports):
    """An object holding one more Inixhide, with its own picture, by which Alagorn knows it; the game's plain
    leather where the Loader's copy of the objects has no such picture (the pens' gear switched off)."""
    from . import icons, npcitems, worldgear
    objects, chunks = imports.objects, imports.chunks
    picture = 0x10000 - icons.PICTURES["Inixhide"]
    if ("OJFF", picture) not in objects:
        return GIFTS["Inixhide"]
    obj = next((n for n in range(29999, 20000, -1)
                if not any((kind, n) in place for kind in ("OJFF", "RDFF") for place in (objects, chunks))), None)
    if obj is None:
        raise ValueError("No object number left for Inixhide")
    item = struct.pack("<h", -picture) + dataitems.placed(npcitems.CHEST_ARMOR)[2:]
    kind = struct.unpack_from("<H", item, game.ITEM_TYPE)[0]
    chunks["OJFF", obj] = objects["OJFF", picture]
    chunks["RDFF", obj] = dataitems.item_object(item, worldgear.header_numbers(objects)[kind])
    return obj


def fought_groups(node):
    """Every group a fight or an ambush anywhere in NODE turns on the party."""
    if isinstance(node, dict):
        found = {name for k in ("fight", "ambush") for name in
                 (node[k] if isinstance(node.get(k), list) else [node.get(k)]) if isinstance(name, str)}
        for value in node.values():
            found |= fought_groups(value)
        return found
    if isinstance(node, list):
        # (a grid's numbers hold no story: a big map has tens of thousands, and every actor asks)
        return set().union(*(fought_groups(value) for value in node if isinstance(value, (dict, list))))
    return set()


def fought(layout, actor, groups=None):
    """Whether ACTOR, peaceful or talking for now, is fought: a fight or an ambush names its group, or
    its own talk or reactions turn it on the party ("fight": "self"). GROUPS: LAYOUT's fought_groups, for
    a caller asking about all of a map's people (each search of the layout walks the whole of it)."""
    return (actor.get("group") in (fought_groups(layout) if groups is None else groups)
            or "self" in fought_groups({k: actor.get(k) for k in ("talk", *EVENTS)}))


# Script locals for a search's item counts (talks use locals 2 and 3).
SEARCH_COUNTS = (4, 5, 6, 7)
ANSWER = 12  # the local a yes-or-no question's answer waits in
LEADER = ("var", 0x89, 37)
SCATTERED = 5  # squares each way that scattered things may land from the leader
HURT_LOCAL = ANSWER  # (the member a script is hurting: a question's answer is read before its actions run)
MEMBER_LOCALS = (8, 10)  # (each with the next: the member walked to)
FULL_PACK = " can't carry any more!"  # (after the name of the one whose pack is full)
PUT_BACK = FULL_PACK + " You put everything back."


STOCK_FACTS = range(1, 756)  # the game's own yes/no numbers, which a layout may read (the Loader's follow them)
CLOCK = ("var", 0x89, 41)  # the game's clock in seconds, 0 at 08:00 of the first day
EVENTS = ("sight", "attacked", "caught", "killed")
IN_FIGHT = 32  # (the engine's own number: not 0 while a fight runs)
COMPARISONS = ("==", "!=", ">=", "<=", ">", "<")


def roll(maximum):
    return ("op", gpl.Op(0, 0x52, [number(maximum)]))


def conditions(node):
    for key in ("if", "unless"):
        if key not in node:
            continue
        value = node[key]
        if not value:
            raise ValueError(f"Empty {key} condition")
        for test in value if isinstance(value, list) else [value]:
            yield key == "unless", test


def stops_party(node):
    """Whether NODE's actions ask the player something or rest, at any depth, or start a fight only once.
    A once-only fight asked for in a fight (the dock raid's ambush, crossed while the masks fought: Codex's
    1515) spent its flag and placed its foes mid-fight, so a walk trigger like that waits till the fight is
    over. One that brings people already there, tested by `gone` (the villa's door guards), still joins in:
    it spends nothing, so it comes again at the next step if the game didn't take it. A flag that stops only
    a line beside the fight (the pyramid's Jaguar Warriors, whose line comes once) doesn't make it once-only."""
    nodes = [node, *branches(node)]
    acts = [a for n in nodes for a in n.get("actions", []) if isinstance(a, dict)]
    once = any("ambush" in a or any(k in a for k in REVEALS) for a in acts) or spends_fight(node)
    return once or any("ask" in n or any("rest" in a for a in n.get("actions", []) if isinstance(a, dict)) for n in nodes)


def asks_again(node):
    """Whether NODE, a walk trigger, puts a question on more than one square, a No to which changes nothing: it would
    come again at the next step (Story.walked)."""
    w, h = node["rect"][2:]
    return w * h > 1 and any("ask" in n and not n.get("else") for n in branches(node))


def spends_fight(node):
    """Whether NODE starts a fight on a way through it that sets a flag, or one that a flag set anywhere in it stops the next time."""
    acts = [a for n in (node, *branches(node)) for a in n.get("actions", []) if isinstance(a, dict)]
    flags = {a["set"] for a in acts if isinstance(a.get("set"), str)}

    def spends(node, spent, stops=()):
        acts = [a for a in node.get("actions", []) if isinstance(a, dict)]
        stops = {*stops, *(test for blocks, test in conditions(node) if blocks and isinstance(test, str))}
        spent = spent or any("set" in a for a in acts)
        if any("fight" in a for a in acts) and (spent or stops & flags):
            return True
        for part in map(branched, acts):
            if part is None:
                continue
            otherwise = {test for blocks, test in conditions(part) if not blocks and isinstance(test, str)}
            if spends(part, spent, stops) or part.get("else") and spends({"actions": part["else"]}, spent, stops | otherwise):
                return True
        return False

    return spends(node, False)


def opens_talk(node):
    """Whether NODE, a search, ends in the talk of somebody else: {"talk": their group}."""
    return any(isinstance(a, dict) and isinstance(a.get("talk"), str)
               for part in (node, *branches(node)) for a in part.get("actions", []))


def branched(action):
    """The two-way part of ACTION, a when or an offer: "actions" one way, "else" the other. None for any other action."""
    part = (action.get("when") or action.get("offer")) if isinstance(action, dict) else None
    return part if isinstance(part, dict) else None


def branches(node):
    """The when and offer actions nested in NODE's actions, each as a node (its else as one more), and what a
    search does the next time ("again") or says while it is shut."""
    if isinstance(node, dict) and isinstance(node.get("shut"), dict):
        yield node["shut"]
    if isinstance(node, dict) and isinstance(node.get("again"), dict):
        yield node["again"]
        yield from branches(node["again"])
    for action in node.get("actions", []) if isinstance(node, dict) else []:
        branch = branched(action)
        if branch is not None:
            yield branch
            yield from branches(branch)
            if branch.get("else"):
                otherwise = {"actions": branch["else"]}
                yield otherwise
                yield from branches(otherwise)


def death_counter(group):
    return "Deaths: " + group


def entry_number(numbers, chunks, part):
    """PART's row number in the table of script entries."""
    taken = {n for n, _, _ in kalzith.ENTRY.iter_unpack(chunks[kalzith.ENTRIES])}
    number = numbers.take(areanumbers.ENTRY, part, numbers.entries(), lambda n: n not in taken)
    if number is None:
        raise ValueError("No script entries left")
    return number


def retire_entries(numbers, chunks):
    """A row for each talk or trigger the map no longer has, to a script that does nothing: loading a save that
    names a row not in the table would leave the number itself as a place in another script."""
    gone = numbers.retired(areanumbers.ENTRY)
    if not gone:
        return
    index = 1 + max(n for kind, n in chunks if kind == "GPL ")
    chunks["GPL ", index] = b"\x19\x31"
    chunks[kalzith.ENTRIES] += b"".join(kalzith.ENTRY.pack(n, kalzith.START, index) for n in gone)


NO_FLAGS = ("No free quest flags remain. A saved game has room for some hundreds of them on all your maps together, 16 flags or "
            "one counter in each number. Take out flags and counters that no script uses, or a map that you no longer play.")
NO_COUNTER = ("No whole number left for a counter. A saved game has room for few: use flags where a yes or no will do, or take "
              "out counters that no script uses, or a map that you no longer play.")


def free_counters(stock, taken, claims):
    occupied = set(taken) | {word for word, bit in claims}
    return [word for word in wholes(stock) if occupied.isdisjoint(spans(word))]


def free_counter(stock, taken, claims):
    for word in free_counters(stock, taken, claims):
        return word
    raise ValueError(NO_COUNTER)


def numbered(lines):
    """A talk's lines with every name as its number: `"id": "news"` on a line, `"next": "news"` on an answer."""
    names = {line["id"]: n for n, line in enumerate(lines, 1) if "id" in line}
    if len(names) != sum("id" in line for line in lines):
        raise ValueError("Two lines of the talk have one name")
    for name in names:
        if not isinstance(name, str) or not name or " " in name:
            raise ValueError("A line's name is one word")

    def answer(node):
        if not isinstance(node.get("next"), str):
            return node
        if node["next"] not in names:
            raise ValueError(f"No line named {node['next']}")
        return {**node, "next": names[node["next"]]}
    return [{key: [answer(a) for a in value] if key == "answers" else value
             for key, value in line.items() if key != "id"} for line in lines]


def most_shown(answers):
    """The most of a line's ANSWERS that can show at once: each flag or fact they test is either so or not."""
    tested = [[(negate, json.dumps(test, sort_keys=True)) for negate, test in conditions(answer)] for answer in answers]
    return _most_shown(tuple(map(tuple, tested)))


@lru_cache(maxsize=1024)  # (a story asks the same of its lines more than once)
def _most_shown(tested):
    names = sorted({name for tests in tested for _, name in tests})
    if len(names) > 12:  # (4,096 cases, a tenth of a second)
        return len(tested)
    return max(sum(all((name in true) != negate for negate, name in tests) for tests in tested)
               for n in range(len(names) + 1) for true in map(set, itertools.combinations(names, n)))


def greetings(lines):
    for i, node in enumerate(lines, 1):
        yield i
        if not list(conditions(node)):
            break


def reachable(lines):
    pending = list(greetings(lines))
    seen = set()
    while pending:
        i = pending.pop()
        if i not in seen and 1 <= i <= len(lines):
            seen.add(i)
            pending.extend(a["next"] for a in lines[i-1].get("answers", []) if "next" in a)
    return seen


def absent(objects):
    """The tests that every private figure in OBJECTS is dead or not here: SSI's distance is then 999."""
    tests = []
    for obj in objects:
        if tests:
            tests.append("and")
        distance = ("op", gpl.Op(0, 0x80, [kalzith.ACTOR, number(-obj)]))
        tests.extend(["(", "(", distance, ")", "==", number(999), ")"])
    return tests


def group_names(value):
    """The groups an encounter brings in, one name or a list of them."""
    return value if isinstance(value, list) else [value]


def brought(encounter):
    """Every group an encounter may bring in: its own, and any that may come with it."""
    return [*group_names(encounter["group"]), *encounter.get("more", {})]


# A pack out hunting (an encounter's "pack") is the game's own wandering foes' (SL GPL 98): when one of them sees the
# party from 18 squares away, script 74 at 22 sets it running at the party, and the fight begins at 5 squares.
PACK_SIGHT = (0x1B, 22, 74, 18)
PACK_LOCALS = (12, 13, 14)  # (the scripts' own variables for the place chosen: its number, column and row)


def encounters(layout):
    """The layout's encounters: one object, or a list of them (each with its own visit flag)."""
    found = layout.get("encounter")
    if found is None:
        return []
    found = found if isinstance(found, list) else [found]
    visits = [e.get("visit") for e in found]
    if len(set(visits)) != len(visits):
        raise ValueError("Give each encounter its own visit flag")
    return found


# Tests open at once in a script: at 32, those of the scripts that call it among them, both games stop with
# BAD GPL EXIT.
DEEPEST = 28


class Story:
    def __init__(self, stock, layout, chunks, imports=None, taken=None):
        self.imports = imports
        self.numbers = imports.numbers if imports else areanumbers.Numbers()
        self.taken = taken or {}
        self.editing = not getattr(imports, "installing", False)
        self.figures = {}
        self.things = set()  # (the pictures that talk)
        self.squares = {}  # where each creature stands, the game's own kinds as well as the figures
        self.sheets = {}  # {a finished sheet, its own word 0: the placement whose character sheet the rest share}
        self.toggles = set()  # objects with a picture script (islesart.TOGGLES)
        self.pictures = set()  # the ones a script shows and hides (pictured)
        self.shown = {}  # {(show or hide, a group of them): its routine} (showing)
        self.packs = set()  # creatures of an encounter that hunts as a pack
        self.ambushes = set()
        self.wounds = {}  # the hit points of whoever stands wounded, for the scripts to set (wounded)
        self.sights = {}  # {figure: its sight orders, 1Bh}, for "dusk"
        self.rerolls = []  # (each every encounter's roll with a night or day test, for "dusk")
        self.stock = stock
        self.layout = layout
        # (another layout's flags, by its numbers: the isle's raid reads the outpost's Hired)
        self.flags = {**shared_flags(stock.game, layout), **layout.get("flags", {})}
        self.groups = {}
        self.worn = {}
        self.watched = set()
        self.talks = {}  # each talker's routine, for a talk opened on sight
        self.shops = set()  # the merchants, whose talk can open their shop
        # A disguise's true form when revealed: stats for the doppelganger made in its place
        # (the greater doppelgangers who play the patriarch and Dirssa).
        self.unmasked = {}
        self.casters = {}  # ... and that form's own spells
        self.spoils = {}  # (what a disguise's true form carries)
        self.unarmed = {}  # (a picture: its copy with empty hands, or None)
        self.bound = {}  # ... and the stats laid over those when the face-binder holds it (reveal-bound)
        self.forms = {}  # (figure or form, disguise) -> the object made for it, shared by every reveal
        self.talk_face = None  # the speaker's portrait while a talk is built (messages restore it)
        self.asked = None  # ... the boxes that a walk trigger's question lays out, and their script (walked)
        self.dying = None  # whose "killed" is being built: a fight it starts is the others'
        self.under_attack = None  # whose "attacked" or "killed" is being built: a reveal there changes at once
        self.members = []  # member tests waiting for condition() to walk the party
        self.search_gives = []
        self.gifts = {}
        self.counters = layout.get("counters", {})
        if not self.counters.keys().isdisjoint(TALK_WORDS):
            self.counters = layout["counters"] = {name: word for name, word in self.counters.items() if name not in TALK_WORDS}
        self.chunks = chunks
        self.master = ("MAS ", layout["area"])
        self.hooks = []
        self.foe = 7 if stock.game == "wotr" else 2

    def automatic(self, name):
        if name in self.flags and name not in self.counters:
            # A flag named like a counter crashed the village on entry (slice C).
            raise ValueError(f"Put {name} under counters, not flags")
        if name not in self.counters:
            # Hand-written layouts may omit generated counters. Avoid the
            # declared words of later files as well as earlier installations.
            used = {**reservations(self.stock.game, staged=self.editing, recorded=False), **self.taken}
            talk = name in TALK_WORDS
            whose = used
            used = {word for word, who in used.items() if not (talk and who == LONG_TALKS)}
            used |= {word for word, bit in validate_flags(self.stock, self.flags, {}, self.counters)}
            upper = f"{name} (upper half)"
            numbers = self.numbers.common(areanumbers.WORD, name) if talk else self.numbers
            others = numbers.held(areanumbers.WORD, name, upper)
            if talk:
                others |= set(self.numbers.parts[areanumbers.WORD].values())
            candidates = (places if finds(name) else wholes)(self.stock)
            if talk:  # (first the pair that the others' talks have)
                candidates = sorted(candidates, key=lambda n: whose.get(n) != LONG_TALKS)
            # (one it had before is asked too: the Loader may keep that number for itself by now)
            word = numbers.take(areanumbers.WORD, name, candidates, lambda n: n in candidates and used.isdisjoint(spans(n, name))
                                and others.isdisjoint(spans(n, name)))
            if word is None:
                raise ValueError(NO_COUNTER)
            if len(spans(word, name)) > 1:  # (so that no other map is given it)
                numbers.take(areanumbers.WORD, upper, [word + 1])
            if talk:
                for part in (name, upper)[:len(spans(word, name))]:
                    self.numbers.share(numbers, areanumbers.WORD, part, numbers.parts[areanumbers.WORD][part])
            self.counters[name] = word
            self.layout["counters"] = self.counters
        return self.counters[name]

    def routine(self, script, part, end=True, variables=None):
        """SCRIPT as one of the game's, with an entry for a save to name it by: PART's."""
        # Each routine starts just after 19h. Appending a chunk leaves all old
        # branch offsets alone. A saved talk or trigger refers to the GPLI row.
        # Emitting a talk answer can itself register a reveal callback.
        data = b"\x19" + script.bytes(base=1, end=end, variables=variables)
        index = 1 + max(i for k, i in self.chunks if k == "GPL ")
        if self.imports:
            self.imports.largest_routine = max(self.imports.largest_routine, len(data))
        if len(data) > 8192:
            raise ValueError(f"Area script too large ({len(data)} / 8192 bytes)")
        if index > 32767:
            raise ValueError("Area script too large")
        depth = 0
        for op in gpl.decode(data, b""):
            depth += (op.code == 0x3E) - (op.code == 0x67)
            if depth > DEEPEST:
                raise ValueError(f"Too many tests inside one another (more than {DEEPEST}). An else with another "
                                 "test in it counts as one. Use a counter or several triggers")
        self.chunks["GPL ", index] = data
        self.chunks[kalzith.ENTRIES] = kalzith.with_entry(self.chunks[kalzith.ENTRIES], index, number=entry_number(
            self.numbers, self.chunks, part))
        return index

    def showing(self, key, group):
        """The routine that sets each of GROUP's pictures down at its own square, or takes them off the map: the arena's
        crowd. 25h takes the nearest open square, so a shut one is opened for as long as that takes. A picture that is
        in already stays as it is: the arena's script runs again a few hundred times a second while it waits for the
        party, and each new setting down began the picture's motion again and left it out of the drawing meanwhile."""
        if (key, group) not in self.shown:
            script = kalzith._Script()

            def leave(obj):
                command(script, 0x5E, -obj, OFF_MAP, 99, 99, 0)

            def come(obj):
                leave(obj)
                x, y = self.squares[obj]
                shut = self.grid[areas.square(x, y)] & 0x40
                if shut:
                    command(script, 0x22, 11, self.layout["area"], x, y)
                command(script, 0x25, -obj, 1, x, y, 6, 0)
                if shut:
                    command(script, 0x22, 10, self.layout["area"], x, y)
            for obj in self.members_of(group):
                if obj not in self.pictures:
                    raise ValueError(f"Only a group of pictures can be shown and hidden: {group}")
                if key == "show":
                    script.when(("expr", absent([obj])), lambda obj=obj: come(obj))
                else:
                    leave(obj)
            script.op(0x19)
            self.shown[key, group] = self.routine(script, f"{key} {group}", end=False)
        return self.shown[key, group]

    def register(self, script, kind, *args):
        index = self.routine(script, " ".join(f"{n:x}" if n is kind else str(n) for n in (kind, *args)))
        if kind == 0x6a:
            hook = areas._command(kind, *args, 1, index, 0)
        else:
            hook = areas._command(kind, 1, index, *args)
        if kind == 0x1b:
            obj, reach = args
            self.sights.setdefault(-obj, []).append((kind, 1, index, obj, reach))
        self.append(hook)
        return index

    def walked(self, trigger):
        """A trigger's box and its script. The game runs a box at every square of it that the leader steps on, so a
        question on more than one square came again at the next step after a No (Draj's market grate, issue 2007; the
        sequel's Alliance stairs did it too). Now it is asked once a visit: the script that asks lays the box out empty
        (0 by 0 squares), and sets boxes on the squares round it that lay it out whole again. A box laid at another's
        corner takes its place in the game's list (SL CEC0h), so nothing piles up, the state is in the game's saves,
        and a save made here before has it too, from the first question on."""
        x, y, w, h = rect = trigger["rect"]
        script, self.asked = kalzith._Script(), None
        if asks_again(trigger):
            whole = kalzith._Script()
            command(whole, 0x6a, *rect, 1, 0, 0)  # (the number of the script that asks is put in below)
            again = self.routine(whole, f"6a {x} {y} {w} {h} again")
            self.asked = [(x, y, 0, 0), *self.round(rect)], again
        try:
            self.walk(script, trigger)
        finally:
            asked, self.asked = self.asked, None
        index = self.register(script, 0x6a, *rect)
        if asked:
            whole = kalzith._Script()
            command(whole, 0x6a, *rect, 1, index, 0)
            self.chunks["GPL ", again] = b"\x19" + whole.bytes(base=1)

    def round(self, rect):
        """The squares round RECT, as boxes one square wide, but for those of the map's other boxes: the game runs the
        first box it finds on a square, so one of these must not hide another trigger or a way out."""
        x, y, w, h = rect
        others = [t["rect"] for t in self.layout.get("triggers", []) if t["rect"] != rect]
        others += [door["outside" if door["from"] == self.layout["area"] else "inside"] for door in areas.doors(self.layout)]
        ops = gpl.decode(self.chunks[self.master], b"") if self.master in self.chunks else []
        others += [[a[1] for a in op.args[:4]] for op in gpl.walk(ops) if op.code == 0x6a and all(a[0] == "n" for a in op.args[:4])]
        taken = lambda c, r: any(a <= c < a + m and b <= r < b + n for a, b, m, n in others)
        boxes = []
        for line in ([(c, y - 1) for c in range(x - 1, x + w + 1)], [(c, y + h) for c in range(x - 1, x + w + 1)],
                     [(x - 1, r) for r in range(y, y + h)], [(x + w, r) for r in range(y, y + h)]):
            run = None
            for c, r in line:
                if not (0 <= c < areas.COLS and 0 <= r < areas.ROWS) or taken(c, r):
                    run = None
                elif run is None:
                    run = [c, r, 1, 1]
                    boxes.append(run)
                else:
                    run[2], run[3] = c - run[0] + 1, r - run[1] + 1
        return boxes

    def append(self, hook):
        """A command for the area's own script, put there once the whole story is built."""
        self.hooks.append(hook)

    def condition(self, node, trigger=False, script=None):
        self.members = []
        tests = self.tests(node, trigger)
        if self.members:
            if script is None:
                raise ValueError("A member test can't show or hide a reply")
            for name, local in self.members:
                self.walk_party(script, name, local)
        return tests

    def reply_shown(self, answer):
        """The test that shows ANSWER. One that takes the party to another map shows only out of a fight: the pilot sailed
        off in the middle of one, and it went on aboard with nobody to fight (played, 2026-12-29)."""
        test = self.condition(answer)
        if not any(isinstance(a, dict) and "move" in a and a["move"][0] != self.layout["area"] for a in answer.get("actions", [])):
            return test
        calm = [("var", 0x89, IN_FIGHT), "==", number(0)]
        return ("expr", calm if test == kalzith.ALWAYS else ["(", *calm, ")", "and", "(", *test[1], ")"])

    def walk_party(self, script, name, local):
        """LOCAL = 1 when anyone in the party is a NAME, 2 when nobody is: 34h gives each member
        in turn (from 9999, 9999 after the last), and 8028h is the one it gave."""
        found, member = ("var", 0x82, local), ("var", 0x82, local + 1)
        top, end = script._new("party"), script._new("party done")
        command(script, 0x16, 0, ("var", 2, local))
        command(script, 0x16, 9999, ("var", 2, local + 1))
        script.label(top)
        command(script, 0x18, ("expr", [found, "==", number(0)]))
        command(script, 0x63, ("label", end))
        command(script, 0x16, ("op", gpl.Op(0, 0x34, [member])), ("var", 2, local + 1))
        script.when(("expr", [member, "!=", number(9999)]),
                    lambda: script.when(("expr", self.sheet_class(name, 0x8028)),
                                        lambda: command(script, 0x16, 1, ("var", 2, local))),
                    lambda: command(script, 0x16, 2, ("var", 2, local)))
        command(script, 0x64, ("label", top))
        script.label(end)

    def flag(self, name):
        """The saved number and the bit of the flag called NAME."""
        if name not in self.flags:
            raise ValueError(f'There is no flag called "{name}". Add it on the Quest flags page, or check the spelling')
        return location(self.flags[name])

    def counter(self, name):
        """The saved number of the counter called NAME."""
        if name not in self.counters:
            raise ValueError(f'There is no counter called "{name}". Add it on the Quest flags page, or check the spelling')
        return self.counters[name]

    def tests(self, node, trigger=False):
        tests = []
        for negate, test in conditions(node):
            if isinstance(test, str):
                word, bit = self.flag(test)
                if bit is None:
                    parts = [variable(word), "==", number(int(not negate))]
                else:
                    parts = bit_is(word, bit, not negate)
            else:
                parts = self.predicate(test, trigger)
                if negate:
                    parts = ["(", *parts, ")", "==", number(0)]
            tests.append(parts)
        if not tests:
            return kalzith.ALWAYS
        if len(tests) == 1:
            return ("expr", tests[0])
        parts = []
        for test in tests:
            if parts:
                parts.append("and")
            parts.extend(["(", *test, ")"])
        return ("expr", parts)

    def predicate(self, test, trigger):
        if not isinstance(test, dict) or len(test) != 1:
            raise ValueError("Expected one test")
        key, value = next(iter(test.items()))
        rav = self.stock.game == "wotr"
        actor = 0 if trigger else 0x8025
        if key in ("has", "quantity"):
            if key == "quantity":
                value, op, limit = value
                if op not in COMPARISONS:
                    raise ValueError(f"Unknown comparison {op}")
            if isinstance(value, dict) and set(value) == {"gift"}:
                # Under its own picture, which a moved gift keeps.
                owned = self.carried(self.gift_object(value))
                return [*owned, op, number(areas.number(limit, 0, 32767))] if key == "quantity" else owned
            known = self.party_item(value)
            items, all_items, field = (16, 18, 0) if rav else (77, 80, 72)
            tests = [(field, 4, number(known)), *([(field, 3, None)] if key == "quantity" else [])]  # (as carried())
            query = [number(gpl.PARTY), items, all_items, tests]
            result = ["(", ("op", gpl.Op(0, 0x33, query)), ")"]
            if key == "quantity":
                result.extend([op, number(areas.number(limit, 0, 32767))])
            return result
        if key in ("count", "dead"):
            if key == "dead":
                if value not in self.groups:
                    raise ValueError(f"Unknown group {value}")
                name, op, target = death_counter(value), ">=", len(self.groups[value])
                self.automatic(name)
                self.watched.add(value)
            else:
                name, op, target = value
            if op not in COMPARISONS:
                raise ValueError(f"Unknown comparison {op}")
            return [variable(self.counter(name)), op, number(areas.number(target, 0, 32767))]
        if key == "skill":
            if trigger:
                raise ValueError("Skill checks need a character using or talking to a thing")
            if value not in gpl.SKILLS:
                raise ValueError("Choose a skill from " + ", ".join(gpl.SKILLS))
            from . import pehtuclchest
            return ["(", pehtuclchest._skill(gpl.SKILLS.index(value), 0), ")"]
        if key == "chance":
            return ["(", roll(99), ")", "<", number(areas.number(value, 0, 100))]
        if key == "hour":
            # True from the first hour up to the second, past midnight if it is the smaller: 18 to 6
            # is the night. The hours since the first one, less whole days, against how many it lasts.
            first, last = value
            lasts = (areas.number(last, 0, 23) - areas.number(first, 0, 23)) % 24
            if not lasts:
                raise ValueError("Give two different hours")
            since = ["(", "(", CLOCK, "/", number(3600), ")", "+", number(24 + game.CLOCK_START//3600 - first), ")"]
            return ["(", *since, "-", "(", "(", *since, "/", number(24), ")", "*", number(24), ")", ")",
                    "<", number(lasts)]
        if key == "festival":
            # The day's festival of the Merchants' Calendar, as the Loader keeps it for the games' own scripts.
            day = ("var", 0x87, festivals.NUMBER[rav])
            if value == "any":
                return [day, "!=", number(0)]
            kind = next((n for name, n in festivals.KINDS.items() if name.casefold() == str(value).casefold()), None)
            if kind is None:
                raise ValueError("Choose any or " + ", ".join(festivals.KINDS))
            return ["(", "(", day, "==", number(kind), ")", "or",
                    "(", day, "==", number(kind + festivals.LATER), ")", ")"]
        if key == "fact":
            # One of the game's own yes/no numbers, which its scripts set: SL's 138 once the war is won.
            return [("var", 0x8D, areas.number(value, STOCK_FACTS[0], STOCK_FACTS[-1])), "==", number(1)]
        if key == "letter":
            # One of the messengers' four letters, 1 to 4, which the party stopped (messengers.py). Not so in
            # Draj: it was delivered.
            if rav:
                raise ValueError("The messengers' letters are Shattered Lands'")
            from . import messengers  # (it imports this module)
            return bit_is(*messengers.intercepted(areas.number(value, 1, messengers.LETTERS)))
        if key == "past":
            # Something the party did in Shattered Lands (carried.FACTS). False too for one that didn't come from there.
            if not rav:
                raise ValueError("Only Wake of the Ravager's maps can ask for the party's past in Shattered Lands")
            return bit_is(*carried.place(value))
        if key == "here":
            # One of the game's own people or creatures, by object: alive and on this map. For the layout's own, "gone".
            return ["(", *absent([areas.number(value, 1, 32767)]), ")", "==", number(0)]
        if key == "purse":
            # The party's ceramic, as a heal's price test (SL GPL 75), for a bribe or a fee.
            return [kalzith.MONEY, ">=", number(areas.number(value, 1, 32767))]
        if key == "check":
            ability, limit, bonus = value
            field = (26 if rav else 23) + gpl.ABILITIES.index(ability.upper())
            score = ("field", actor, [field])
            areas.number(bonus, -20, 20)
            areas.number(limit, 0, 25)
            target = ["(", score, "+", number(bonus), ")"] if bonus else [score]
            return ["(", score, ">=", number(limit), ")", "and", "(",
                    "(", "(", roll(19), ")", "+", number(1), ")", "<=", *target, ")"]
        if key == "gone":
            # Nobody in the group is left on the map, in either form. The "dead" count knows only
            # deaths by a blow, so this asks SSI's distance sentinel instead: 999 is absent. It also holds
            # before an ambush or an encounter brings the group in, so test a flag beside it. Put the
            # reveal in a talk: talks are built before triggers, and so before this looks for forms.
            if value not in self.groups:
                raise ValueError(f"Unknown group {value}")
            members = self.groups[value]
            forms = [obj for (_, owner), obj in self.forms.items() if owner in members]
            return absent([*members, *forms])
        if key == "member":
            # Anyone in the party, not only the character acting (or the leader, in a trigger).
            # A field of object 1 to 3 is an object's template, not a party member, and 34h (the
            # next member) does nothing inside a test (played, 2026-12-21). So condition() walks
            # the party first, as the game's own scripts do (GPL 74 at 588h), into a local: 1 found.
            local = MEMBER_LOCALS[len(self.members)] if len(self.members) < len(MEMBER_LOCALS) else None
            if local is None:
                raise ValueError("Too many member tests in one test")
            self.sheet_class(value, 0x8028)  # (an unknown class fails here)
            self.members.append((value, local))
            return [("var", 0x82, local), "==", number(1)]
        if key in ("class", "race"):
            names = game.CREATION_CLASS_NAMES if key == "class" else game.RACE_NAMES
            match = next((i for i, label in names.items() if label.casefold() == value.casefold()), None)
            if not match:
                raise ValueError(f"Unknown {key} {value}")
            sheet = 15 if rav else 71
            if key == "race":
                return [("field", actor, [sheet, 41 if rav else 20]), "==", number(match)]
            return self.sheet_class(value, actor)
        raise ValueError(f"Unknown test {key}")

    def sheet_class(self, name, who):
        match = next((i for i, label in game.CREATION_CLASS_NAMES.items()
                      if label.casefold() == name.casefold()), None)
        if not match:
            raise ValueError(f"Unknown class {name}")
        # Clerics have a bit for each element. Other classes have one each.
        mask = 15 if match == 1 else 1 << (match + 2)
        field = [15, 40] if self.stock.game == "wotr" else [71, 17]
        return ["(", ("field", who, field), "&", number(mask), ")", ">", number(0)]

    def change_count(self, script, key, name, amount):
        areas.number(amount, 0, 32767)
        word = self.counter(name)
        dest = variable(word, False)
        if key == "setcount":
            command(script, 0x16, amount, dest)
            return
        read = variable(word)
        op, comparison, limit, cap = ("+", "<=", 32767-amount, 32767) if key == "add" else ("-", ">=", amount, 0)
        script.when(("expr", [read, comparison, number(limit)]),
                    lambda: command(script, 0x16, ("expr", [read, op, number(amount)]), dest),
                    lambda: command(script, 0x16, cap, dest))

    def fight(self, script, group, called=()):
        """Everyone of GROUP turns on the party, and whoever of CALLED is still here with them. All of
        them in one go: 35h starts the fight, and a second one after it calls nobody (played, 2026-12-22).
        Without a GROUP the fight starts only if somebody CALLED is here."""
        def turn(obj):
            command(script, 0x22, 18, -obj, self.foe, 0)
            command(script, 0x08, -obj)

        for obj in group:
            turn(obj)
        def here(objects):
            return "expr", ["(", *absent(objects), ")", "==", number(0)]

        for obj in called:
            script.when(here([obj]), lambda obj=obj: turn(obj))
        if group:
            command(script, 0x35)
        else:
            script.when(here(called), lambda: command(script, 0x35))

    def members_of(self, name):
        if name not in self.groups:
            raise ValueError(f"Unknown group {name}")
        return self.groups[name]

    def offer(self, script, value, actor, node):
        """A bargain in a talk: everything it gives, and then its actions (what the party hands over, the flags),
        or, when the speaker's pack can't hold it all, none of it, and its else. Kalkin took his letter from a full pack
        and set his thanks down as given (#1455)."""
        keys(value, "give actions else")
        gives, otherwise = value.get("give"), value.get("else")
        if actor is None or "rect" in node:
            raise ValueError("Make an offer in a talk")
        if not isinstance(gives, list) or not 1 <= len(gives) <= len(SEARCH_COUNTS):
            raise ValueError(f"Offer a list of 1 to {len(SEARCH_COUNTS)} items")
        if not otherwise:
            raise ValueError("Give an offer an else, for a pack with no room")
        self.search_gives = []
        self.actions(script, {"actions": [{"give": thing} for thing in gives]}, actor, search=True)
        self.keep_or_return(script, lambda: self.actions(script, {"actions": otherwise}, actor),
                            lambda: self.actions(script, {"actions": value.get("actions", [])}, actor))

    def spawn(self, script, value):
        """Bring a group in on the map the party is on now, a stock one too, at the squares given."""
        keys(value, "group at side")
        group, places = self.members_of(value["group"]), value["at"]
        if len(places) != len(group) or any(obj not in self.squares for obj in group):
            raise ValueError("Give each creature of the group its own square")
        side = {"ally": 1, "foe": self.foe}.get(value.get("side", "ally"))
        if side is None:
            raise ValueError("Choose ally or foe for the group's side")
        for obj, (x, y) in zip(group, places):
            areas.square(x, y)
            # As the last battle brings its allies (SL GPL 62 at 576h).
            command(script, 0x25, -obj, 1, x, y, 6, 0)
            self.wounded(script, obj)
            command(script, 0x22, 18, -obj, side, 0)
        self.ambushes.update(group)

    def wounded(self, script, obj):
        """OBJ, just put on the map, left with the hit points of its sheet: the engine gives everyone it puts there
        their most (SL 6836Ch, Wake 22996h), so the scripts set fewer afterwards, as SL GPL 41 does at 29Dh."""
        if obj in self.wounds:
            command(script, 0x40, ("field", obj, [HIT_POINTS[self.stock.game]]), self.wounds[obj])

    def wounded_here(self):
        """The same for those who stand there from the start, as the party arrives. Nobody is healed by it."""
        here = sorted(self.wounds.keys() - self.ambushes)
        if not here:
            return
        script = kalzith._Script()
        for obj in here:
            whole = ("expr", [("field", obj, [HIT_POINTS[self.stock.game]]), ">", number(self.wounds[obj])])
            present = ("expr", ["(", ("op", gpl.Op(0, 0x80, [kalzith.ACTOR, number(-obj)])), ")", "!=", number(999)])
            script.when(present, lambda obj=obj, whole=whole: script.when(whole, lambda: self.wounded(script, obj)))
        script.op(0x19)
        self.append(areas._command(0x14, 1, self.routine(script, "wounded", end=False)))

    def form(self, kind, obj, make):
        """The picture or true form made for disguise OBJ, once however many reveals name it."""
        if (kind, obj) not in self.forms:
            self.forms[kind, obj] = make()
        return self.forms[kind, obj]

    def true_form(self, obj, ref):
        """The foe disguise OBJ turns into, carrying what the actor's loot names."""
        foe = isles.build(self.imports, ref)
        if obj in self.casters:
            self.own_spells(self.imports.chunks, foe, *self.casters[obj])
        if self.spoils.get(obj):
            add = ravgear.with_pack_items if self.stock.game == "wotr" else dataitems.with_items
            self.imports.chunks["RDFF", foe] = add(self.imports.chunks["RDFF", foe],
                                                   [item(self.objects, n) for n in self.spoils[obj]])
        return foe

    def foe_under(self, obj, form, first, bound):
        """The foe disguise OBJ turns into: FORM for the FIRST of a list, the ruler, and a doppelganger for his court."""
        if obj not in self.figures:
            raise ValueError("Reveal needs a Grey Isles disguise")
        shown = form if first else "doppelganger"
        true = isles.reference(self.stock, shown)
        if obj in self.unmasked:
            true["stats"] = self.unmasked[obj]
        held = bound and obj in self.bound
        if held:
            true["stats"] = {**true.get("stats", {}), **self.bound[obj]}
        return self.form((shown, held), obj, lambda: self.true_form(obj, true))

    def reveal_struck(self, script, group, form, *, many=False, bound=False):
        """A reveal in a fight, at a blow or a death: no walk to change on, so each true form takes its disguise's
        place at once and fights. The false patriarch and the ruler died there as old men of 15 hit points, their
        treasure with them (played, 2026-12-28). Those of the group already dead stay dead."""
        if self.stock.game == "sl":
            command(script, 0x5d, 72)
        for obj in group:
            foe = self.foe_under(obj, form, obj == group[0] or not many, bound)

            def change(obj=obj, foe=foe):
                _, x, y = self.figures[obj]
                if obj != self.dying:
                    command(script, 0x5e, -obj, 255, 99, 99, 0)
                # (one just killed is left: the game clears it away after the script, by its place in the fight, and
                # a true form given that place, before or after, died with the disguise)
                command(script, 0x25, -foe, 1, x, y, 6, 0)
                command(script, 0x22, 18, -foe, self.foe, 0)
                command(script, 0x08, -foe)
            if obj == self.under_attack:
                change()
            else:
                script.when(("expr", ["(", *absent([obj]), ")", "==", number(0)]), change)
        command(script, 0x35)

    def reveal(self, script, group, form, *, many=False, bound=False):
        # The air wavers as the shape does (SL GPL 43's body that isn't there).
        if self.stock.game == "sl":
            command(script, 0x5d, 72)
        # Use a short walk for the transformation. The arrival routine replaces
        # the intermediate figures together before the first combat round.
        finish = kalzith._Script()
        foes = []
        for obj in group:
            if obj not in self.figures:
                raise ValueError("Reveal needs a Grey Isles disguise")
            ref, x, y = self.figures[obj]
            if "change" not in isles.bank(isles.key(ref)):
                raise ValueError(f"No change sequence for {ref['art']}")
            shape = self.form("change", obj, lambda: isles.build(self.imports, ref, change=True))
            foe = self.foe_under(obj, form, obj == group[0] or not many, bound)
            foes.append(foe)
            command(script, 0x5e, -obj, 255, 99, 99, 0)
            command(script, 0x25, -shape, 1, x, y, 6, 0)
            if self.stock.game == "sl":
                command(script, 0x40, ("field", shape, [75]), 8)
            command(script, 0x3c, x, y+1 if y < areas.ROWS-1 else y-1, -shape)
            command(finish, 0x6f, 0, 0, -shape)
            command(finish, 0x5e, -shape, 255, 99, 99, 0)
            command(finish, 0x25, -foe, 1, x, y, 6, 0)
        self.fight(finish, foes)
        command(script, 0x6f, 1, self.routine(finish, f"revealed {shape}"), -shape)

    def actions(self, script, node, actor=None, *, search=False):
        actions = node.get("actions", [])
        if not isinstance(actions, list) or len(actions) > 64:
            raise ValueError("Use a list of up to 64 actions")
        if any("talk" in a for branch in [{"actions": actions[:-1]}, *branches({"actions": actions[:-1]})]
               for a in branch.get("actions", []) if isinstance(a, dict)):
            raise ValueError("Put talk last. The script ends with the talk, so nothing after it would run")
        for index, action in enumerate(actions):
            if not isinstance(action, dict) or len(action) != 1:
                raise ValueError("Each action needs one command")
            key, value = next(iter(action.items()))
            if key in ("set", "clear"):
                word, bit = self.flag(value)
                if bit is None:
                    command(script, 0x16, int(key == "set"), variable(word, False))
                else:
                    set_bit(script, word, bit, key == "set")
            elif key in ("add", "sub", "setcount"):
                name, amount = value
                if name.startswith(("Deaths: ", "Finds ")) or name in TALK_WORDS:
                    raise ValueError("This counter is automatic")
                self.change_count(script, key, name, amount)
            elif key in ("give", "take"):
                if key == "give" and isinstance(value, dict) and set(value) == {"gift"}:
                    if not search and (actor is None or "rect" in node):
                        raise ValueError("Put world gifts in a searchable object or a talk")
                    value = self.gift_object(value)
                elif key == "give":
                    item(self.objects, value)
                if key == "give":
                    if value in self.worn.get(actor, ()):
                        raise ValueError("Friendly creatures cannot give away their worn gear")
                    if search:
                        # A full pack refuses the item without a word. Count the copies
                        # the party has (a local each), so found() can tell what arrived.
                        if len(self.search_gives) >= len(SEARCH_COUNTS):
                            raise ValueError(f"Give at most {len(SEARCH_COUNTS)} items in one search")
                        local = SEARCH_COUNTS[len(self.search_gives)]
                        self.search_gives.append((value, local))
                        command(script, 0x16, ("expr", self.carried(value)), ("var", 2, local))
                    command(script, 0x39, 1, -value, kalzith.ACTOR, 9999)
                    if not search:
                        # A full pack refuses a talk's item without a word too. Say so, so the
                        # player knows to make room (a quest giver offers it again while it is missing).
                        script.when(("expr", self.carried(value) + ["==", number(0)]),
                                    lambda: self.by_name(script, FULL_PACK))
                else:
                    command(script, 0x5c, self.taken_count(value), self.party_item(value), gpl.PARTY, 9999)
            elif key == "heal" and actor:
                price = areas.number(value, 1, 32767)

                def paid():
                    command(script, 0x0c, -price)
                    # Healing chamber (SL 44, GPL 75), healer (Wake 69, GPL 329).
                    command(script, 0x22, 1, gpl.PARTY, 0, 0)

                script.when(("expr", [kalzith.MONEY, ">=", number(price)]), paid,
                            lambda: self.notice(script, "You do not have enough money."))
            elif key == "money":
                command(script, 0x0c, areas.number(value, 1, 32767))
            elif key == "pay":
                # Take ceramic for a bribe or a fee; test {"purse": N} first to offer it only
                # when the party has it. Short, it takes nothing.
                price = areas.number(value, 1, 32767)
                script.when(("expr", [kalzith.MONEY, ">=", number(price)]),
                            lambda: command(script, 0x0c, -price),
                            lambda: self.notice(script, "You do not have enough money."))
            elif key == "sound":
                command(script, 0x5d, areas.number(value, 1, 255))
            elif key == "xp":
                command(script, 0x21, gpl.PARTY, areas.number(value, 1, 1000000))
            elif key == "rest":
                # True is the usual eight hours; a number waits that long (for the stars).
                self.rest(script, hours=8 if value is True else areas.number(value, 1, 8))
            elif key == "walk" and actor:
                x, y = value
                areas.square(x, y)
                if self.stock.game == "sl":
                    command(script, 0x40, ("field", actor, [75]), 8)
                command(script, 0x3c, x, y, -actor)
            elif key == "leave" and actor and value is True:
                command(script, 0x5e, -actor, 255, 99, 99, 0)
            elif key == "leave" and isinstance(value, str):
                # Everyone in a group leaves the map (the ssurran young freed from the pens).
                if value not in self.groups:
                    raise ValueError(f"Unknown group {value}")
                for member in self.groups[value]:
                    command(script, 0x5e, -member, OFF_MAP, 99, 99, 0)
            elif key in ("show", "hide"):
                command(script, 0x14, 1, self.showing(key, value))
            elif key == "spawn":
                self.spawn(script, value)
            elif key == "send":
                keys(value, "group to")
                area, x, y = value["to"]
                areas.square(x, y)
                if areas.number(area, 1, 255) not in areas.SLOTS[self.stock.game]:
                    raise ValueError("Unknown destination")
                for obj in self.members_of(value["group"]):
                    command(script, 0x5e, -obj, area, x, y, 0)
            elif key == "ambush":
                group = self.groups.get(value, [])
                if not group or self.ambushes.intersection(group) or "rect" not in node:
                    raise ValueError("Choose a unique ambush group on a walk-in trigger")
                if not any({"set": test} in actions[:index] for neg, test in conditions(node)
                           if neg and isinstance(test, str)):
                    raise ValueError("Guard the ambush with an unless flag and set it before the fight")
                for obj in group:
                    x, y = self.squares[obj]
                    command(script, 0x25, -obj, 1, x, y, 6, 0)
                    self.wounded(script, obj)
                self.ambushes.update(group)
                self.fight(script, group)
            elif key in ("fight", *REVEALS):
                # A list names several at once: one reveal must change the speaker and
                # their guards together, since the game keeps one arrival routine (a
                # second reveal left Dirssa half changed, 2026-12-21). A second fight in one script brings
                # nobody (the giants' chief fought alone, 2026-12-22), so a fight's first name fights, and
                # those after it come if they are still alive and on the map.
                sides = []
                for name in value if isinstance(value, list) else [value]:
                    if name == "self" and actor:
                        sides.append([actor])
                    elif name in self.groups:
                        sides.append(self.groups[name])
                    else:
                        raise ValueError(f"Unknown group {name}")
                group = [obj for side in sides for obj in side]
                if key != "fight":
                    if not group:   # (an empty list built no figure, so no arrival routine to call: #1267)
                        raise ValueError("A reveal needs at least one figure")
                    reveal = self.reveal if self.under_attack is None else self.reveal_struck
                    reveal(script, group, "doppelganger" if key == "reveal" else "ruler",
                           many=isinstance(value, list), bound=key == "reveal-bound")
                else:
                    if not group:
                        raise ValueError("Name who fights")
                    if self.dying:  # (the one just killed doesn't fight, nor do those who died before)
                        others = [obj for obj in group if obj != self.dying]
                        if not others:
                            raise ValueError("Name others to fight once this one is killed")
                        self.fight(script, [], others)
                    else:
                        self.fight(script, sides[0], [obj for side in sides[1:] for obj in side])
            elif key in ("unblock", "block"):
                # Open or shut a square for walking and sight, as the Sewers' secret door
                # (SL GPL 137: 11 and 13 open, 10 and 12 shut). The save keeps the change.
                x, y = value
                areas.square(x, y)
                walk, sight = (11, 13) if key == "unblock" else (10, 12)
                for sub in (walk, sight):
                    command(script, 0x22, sub, self.layout["area"], x, y)
            elif key in ("open", "close", "remove", "toggle"):
                x, y = value
                areas.square(x, y)
                candidates = self.scenery.get((x, y), [])
                if len(candidates) != 1:
                    raise ValueError(f"Choose one usable scenery placement at {x}, {y}")
                target, mode = candidates[0]
                if key == "toggle":
                    # Show the placement's other frame, as the Sewers' secret door and the
                    # plank bridge (SL GPL 137 and 96). A second toggle shows the first again.
                    if mode == "door":
                        raise ValueError("Open or close a Door instead")
                    command(script, 0x22, 5, -target, 0, 0)
                elif key == "remove":
                    command(script, 0x5e, -target, 255, 99, 99, 0)
                elif mode == "door":
                    command(script, 0x22, 2, -target, int(key == "close"), 1)
                else:
                    raise ValueError("Choose a Door as the target")
            elif key == "move":
                area, x, y = value
                areas.square(x, y)
                if areas.number(area, 1, 255) not in areas.SLOTS[self.stock.game]:
                    raise ValueError("Unknown destination")
                if area != self.layout["area"]:
                    for encounter in encounters(self.layout):
                        self.leave_encounter(script, encounter)
                command(script, 0x5e, gpl.PARTY, area, x, y, 0)
            elif key == "when":
                # A branch inside a list of actions: its own tests, then "actions" when they
                # hold and "else" when they don't (a lamp lit in the count, or the count lost).
                if not isinstance(value, dict):
                    raise ValueError("Give when an object with its tests and actions")
                keys(value, "if unless ask actions else")
                if ("ask" in value) == bool(list(conditions(value))):
                    raise ValueError("Give when an if or unless test, or a question to ask")
                if any("give" in a or "take" in a for branch in [value, *branches({"actions": [action]})]
                       for a in branch.get("actions", []) if isinstance(a, dict)):
                    # A search counts what it gives, and a talk offers a missing item again.
                    raise ValueError("Give and take items outside a when")
                test = (self.question(script, value["ask"], "rect" in node) if "ask" in value else
                        self.condition(value, "rect" in node, script))
                otherwise = value.get("else")
                if "ask" in value and not otherwise and self.asked:
                    boxes, again = self.asked
                    for box in boxes:
                        command(script, 0x6a, *box, 1, again, 0)
                # A branch of a walk trigger is still a walk trigger: its message clears the face too.
                walk = {"rect": node["rect"]} if "rect" in node else {}
                script.when(test, lambda: self.actions(script, {**value, **walk}, actor, search=search),
                            (lambda: self.actions(script, {"actions": otherwise, **walk}, actor, search=search))
                            if otherwise else None)
            elif key == "offer":
                self.offer(script, value, actor, node)
            elif key == "say" and actor and "rect" not in node:
                # The creature's own words outside its talk: a call, a cry, a last line.
                if self.talk_face is not None:
                    command(script, 0x54, self.talk_face)
                script.say(words(value))
                script.page()
            elif key == "talk" and value is True and actor in self.talks:
                command(script, 0x14, 1, self.talks[actor])
            elif key == "talk" and isinstance(value, str):
                # Somebody else's talk (a search, a trigger or a stock line that ends in it): the first of the group who has one.
                speaker = next((obj for obj in self.members_of(value) if obj in self.talks), None)
                if speaker is None:
                    raise ValueError(f"Nobody in {value} has a talk yet. Place them before whoever begins it.")
                command(script, 0x14, 1, self.talks[speaker])
            elif key == "anew":
                # One of the game's own things on this map stands as the map first had it, whatever was done to it
                # since: the save keeps the frame 22h 5 left it in, and nothing tells which that is.
                from . import areahooks
                (x, y, *_), = areahooks.standing(self, self.layout["area"], areas.number(value, 1, 32767))
                command(script, 0x5E, -value, OFF_MAP, 99, 99, 0)
                command(script, 0x25, -value, 1, x//areas.SQ, y//areas.SQ, 6, 0)
            elif key == "shop" and value is True and actor in self.shops:
                command(script, 0x24, kalzith.SPEAKER)
            elif key == "voice":
                # Someone who isn't on the map speaks under their own portrait (the king, from his crystals).
                keys(value, "face text")
                command(script, 0x54, self.speaker_face({"face": value["face"]}, None))
                script.say(words(value["text"]))
                script.page()
                if "rect" not in node:
                    # (With no talk on, narration comes next, or a stock scene. "The gallery fills again" came under Papan's face.)
                    command(script, 0x54, self.talk_face or 0)
            elif key in ("hurt", "graze"):
                self.hurt(script, areas.number(value, 1, 100), spare=key == "graze")
            elif key == "scatter":
                self.scatter(script, value)
            elif key == "message":
                face = self.talk_face if "rect" not in node else None
                if "rect" in node or face is not None or actor is not None:
                    # Emblem: narration is nobody's line. In a talk, the speaker's face
                    # comes back for the next line (a hall scene showed the matriarch's
                    # words under the patriarch's face, 2026-12-21). What somebody seen or a thing used
                    # does is told so too (a jaguar walked off under a priest's face, 2026-12-22).
                    command(script, 0x54, 0)
                self.notice(script, value)
                if face is not None:
                    command(script, 0x54, face)
            else:
                raise ValueError(f"Unknown or misplaced action {key}")

    def hurt(self, script, most, spare=False):
        """1 to MOST points of damage to each member of the party, a roll each: 34h gives the members in
        turn, as walk_party does, and 2Dh hurts one (the flames of SL GPL 47 at 0B2Ch). SPARE: whoever has
        no more than MOST left is missed, so nobody falls (field 67 of 8028h, the member 34h gave, as SL GPL 74 at 5ABh)."""
        if self.stock.game != "sl":
            raise ValueError("Only Shattered Lands can hurt the party by script")
        member = ("var", 0x82, HURT_LOCAL)
        top, end = script._new("hurt"), script._new("hurt done")
        command(script, 0x5d, 62)
        command(script, 0x16, 9999, ("var", 2, HURT_LOCAL))
        script.label(top)
        command(script, 0x16, ("op", gpl.Op(0, 0x34, [member])), ("var", 2, HURT_LOCAL))
        command(script, 0x18, ("expr", [member, "!=", number(9999)]))
        command(script, 0x63, ("label", end))

        def struck():
            command(script, 0x2d, member, ("expr", ["(", ("op", gpl.Op(0, 0x52, [("n", most - 1)])), ")", "+", number(1)]))
        if spare:
            script.when(("expr", [("field", 0x8028, [67]), ">", number(most)]), struck)
        else:
            struck()
        command(script, 0x64, ("label", top))
        script.label(end)

    def scatter(self, script, things):
        """Set each of THINGS down within five squares of the party's leader, for anyone to pick up, as the arena's crowd
        throws its money (SL GPL 2 at 1EDh): 9 finds the leader's square, 25h the nearest open one to the roll."""
        if self.stock.game != "sl":
            raise ValueError("Only Shattered Lands can scatter things about the party")
        if not isinstance(things, list) or not 1 <= len(things) <= 20:
            raise ValueError("Scatter a list of 1 to 20 items")
        command(script, 0x09, LEADER)
        for thing in things:
            item(self.objects, thing)
            across, down = (("expr", [("var", 0x89, n), "+", ("op", gpl.Op(0, 0x52, [("n", 2 * SCATTERED)])), "-", number(SCATTERED)])
                            for n in (33, 34))
            command(script, 0x25, -thing, 1, across, down, 6, 0)

    def fanfare(self, script):
        """The game's own sound with an award (SL GPL 74, 53; most of Wake's awards, 221)."""
        command(script, 0x5d, 53 if self.stock.game == "sl" else 221)

    def notice(self, script, text):
        script.say(words(text), 98)
        if AWARD.search(text):
            self.fanfare(script)
        command(script, 0x4f, 98, kalzith.MORE)
        command(script, 0x4f, 98, kalzith.CLEAR)
        script.shown = 0

    def by_name(self, script, text):
        """A notice that opens with the name of the one who searches or talks, as the game names a finder:
        "<name> gains 200 experience points!", "<name> can't carry any more!"."""
        from . import pehtuclchest
        command(script, 0x4f, 98, pehtuclchest.NAME if self.stock.game == "sl" else ("field", 0x8025, [0x22]))
        command(script, 0x4f, 98, ("str", text))
        if AWARD.search(text):
            self.fanfare(script)
        command(script, 0x4f, 98, kalzith.MORE)
        command(script, 0x4f, 98, kalzith.CLEAR)
        script.shown = 0

    def empty_hands(self, made, objects, source, obj):
        """Whoever has nothing to fight with isn't drawn with it: a prisoner, a townsman. A figure the Loader armed is
        the game's own again, and one the game drew armed a copy without the blade."""
        from . import npcgear
        types = self.stock.scripts["IT1R", 1]
        if any(types[_item_kind(r)*game.ITEM_TYPE_SIZE + TYPE_PLACE:][:1] == bytes([IN_HAND])
               for r in dataitems.items_of(made["RDFF", obj])):
            return
        record = npcgear.stock_figure(source, made["OJFF", obj])
        picture, = struct.unpack_from("<H", record, 12)
        if picture not in self.unarmed:
            copy = npcgear.unarmed(objects, picture, lambda: self.imports.allocate(f"empty hands {picture}", creature=True))
            self.unarmed[picture] = copy and copy[1]
            if copy:
                self.imports.chunks.update(copy[0])
        if self.unarmed[picture]:
            record = record[:12] + struct.pack("<HH", *[self.unarmed[picture]]*2)
        made["OJFF", obj] = record

    def own_spells(self, made, obj, spells, n):
        """Give a creature SPELLS of its own under spell set N, which only the helpers know (areacasts)."""
        from . import areasheet
        variant = self.stock.game
        self.imports.casts[n] = areacasts.rows(self.stock, spells)
        records, end = dataitems.records(made["RDFF", obj])
        sheet = bytearray(records[1].data)
        sheet[areasheet.FIELDS["spell set"].address(variant == "wotr")] = n
        struct.pack_into("<h", sheet, 14 if variant == "wotr" else 16, -obj)  # (a character sheet of its own)
        records[1] = records[1]._replace(data=bytes(sheet))
        made["RDFF", obj] = dataitems.chunk(records, end)

    def share_sheet(self, made, actor, source, obj):
        """Give people whose finished sheets are the same one character sheet, as the game's own guards
        have, though their pictures differ (its slaves 125 to 127 do): the engine keeps one for each own
        word, and once they run out makes nobody."""
        from . import areasheet
        if not actor.get("spells") and not areasheet.has_own(actor["sheet"]):
            return  # (the creature's own sheet, unchanged: shared already)
        records, end = dataitems.records(made["RDFF", obj])
        sheet, word = bytearray(records[1].data), 14 if self.stock.game == "wotr" else 16
        struct.pack_into("<h", sheet, word, 0)
        struct.pack_into("<h", sheet, word, -self.sheets.setdefault(bytes(sheet), obj))
        records[1] = records[1]._replace(data=bytes(sheet))
        made["RDFF", obj] = dataitems.chunk(records, end)

    def question(self, script, text, walk):
        """Ask the player yes or no, as the game does at a way out (SL GPL 60 at 0A0Eh): the test for yes."""
        if self.stock.game == "sl" and walk:
            command(script, 0x54, 0)  # (narration, as for a message)
        command(script, 0x2a)
        script.say(words(text), 98)
        command(script, 0x16, ("op", gpl.Op(0, 0x38, [])), ("var", 2, ANSWER))
        command(script, 0x4f, 98, kalzith.CLEAR)
        script.shown = 0
        return ("expr", [("var", 0x82, ANSWER), "==", number(1)])

    def guarded(self, script, node, body, failure=None):
        condition = self.condition(node, "rect" in node, script)
        if condition == kalzith.ALWAYS:
            body()
        else:
            script.when(condition, body, failure)

    def walk(self, script, trigger):
        """A walk trigger's script. The game runs one at a step in a fight too, so one that stops the party
        (a question, a rest, a fight that comes only once) does nothing till the fight is over, as the games' own do (Wake GPL 4 at 109h)."""
        def run():
            self.guarded(script, trigger, lambda: self.actions(script, trigger))
        if stops_party(trigger):
            self.out_of_fight(script, run)
        else:
            run()

    def out_of_fight(self, script, body):
        """BODY, unless a fight is on."""
        script.when(("expr", [("var", 0x89, IN_FIGHT), "==", number(0)]), body)

    def rest(self, script, safe=False, hours=8):
        if not safe and not self.rest_allowed:
            self.notice(script, "You cannot rest here.")
            return

        def sleep():
            command(script, 0x22, 4, gpl.PARTY, hours, 0)

        if safe or not self.rest_chance:
            sleep()
        else:
            self.guarded(script, {"if": {"chance": self.rest_chance},
                                  "unless": {"dead": self.rest_group}},
                         lambda: self.fight(script, self.groups[self.rest_group]), sleep)

    def known_by(self, value):
        """What the games' queries know object VALUE's item by. One of the mod's own goes by its picture's object."""
        return (self.imports.shown if self.imports else {}).get(value, -value)

    def taken_count(self, value):
        """How much of an item the game's TAKE must ask for to get one. It reads the word at +2 as the item's count,
        where a spell scroll keeps its spell: 1 taken from Enlarge's 5 left the scroll, of another spell (played, 2026-12-26)."""
        if self.stock.game != "sl" or not isinstance(value, int):
            return 1
        from . import worldgear
        record = worldgear.game_object_item(self.objects, value)
        if not record or struct.unpack_from("<H", record, game.ITEM_TYPE)[0] != kalzith.SCROLL_TYPE:
            return 1
        return struct.unpack_from("<H", record, kalzith.ITEM_SPELL)[0]

    def given_count(self, value):
        """How much of an item TAKE must ask for to take back all of what one GIVE gave: the record's own word at +2,
        a bundle's count or the spell a fruit holds. 1 taken from the maze's fruit (70) left it in the pack, holding
        another spell, after "You put everything back", to be found again each time (played, 2026-12-28)."""
        if self.stock.game != "sl" or not isinstance(value, int):
            return 1
        from . import worldgear
        record = worldgear.game_object_item(self.objects, value)
        return max(1, struct.unpack_from("<H", record, 2)[0]) if record else 1

    def party_item(self, value):
        """What the queries know an item by that a test asks for or a talk takes: object VALUE's, or one the party brought
        from Shattered Lands ({"brought": its object there, or its map and name})."""
        if isinstance(value, dict) and set(value) == {"brought"}:
            if self.stock.game != "wotr":
                raise ValueError("Only Wake of the Ravager's maps can ask for an item brought from Shattered Lands")
            return -carried.brought(value["brought"], self.stock, self.imports.dos if self.imports else None)
        item(self.objects, value)
        return self.known_by(value)

    def carried(self, value):
        """How many of object VALUE's items the party carries: the query the "has" test uses (33h).
        It matches the item's picture, which a moved gift keeps from its stock weapon object."""
        items, all_items, field = (16, 18, 0) if self.stock.game == "wotr" else (77, 80, 72)
        from . import worldgear
        record = None if self.stock.game == "wotr" else worldgear.game_object_item(self.objects, value)
        picture = struct.unpack_from("<h", record)[0] if record else self.known_by(value)
        # The second test makes it a count, as the vase buyer's (SL GPL 71): the first alone answers
        # only 1 or 0, so a second copy looked as if it never came (played, 2026-12-22).
        query = [number(gpl.PARTY), items, all_items, [(field, 4, number(picture)), (field, 3, None)]]
        return ["(", ("op", gpl.Op(0, 0x33, query)), ")"]

    def keep_or_return(self, script, refused, rest=None):
        """After a search's items, or an offer's: if any stayed behind (a full pack), take back the others and do
        what REFUSED does, so nothing is lost and nothing comes twice. REST, the other actions (money, XP,
        flags...), runs only once every item fits, so a retry pays them once."""
        gives, self.search_gives = self.search_gives, []
        if not gives:
            if rest:
                rest()
            return
        missed = []
        for value, local in gives:
            if missed:
                missed.append("or")
            missed.extend(["(", *self.carried(value), "<=", ("var", 0x82, local), ")"])

        def put_back():
            # Last given first: with one item given twice, each copy is checked against its own count.
            for value, local in reversed(gives):
                script.when(("expr", [*self.carried(value), ">", ("var", 0x82, local)]),
                            lambda value=value: command(script, 0x5c, self.given_count(value), self.known_by(value),
                                                        kalzith.ACTOR, 9999))
            refused()
        script.when(("expr", missed), put_back, rest)

    def use(self, node, obj, x, y, mode="use", shared=None):
        if mode != "use":
            keys(node, "if unless actions")
            script = kalzith._Script()
            # A thing used is no talk: clear the last talker's portrait, as a walk trigger
            # does, or its narration shows under that face (the bell after the patriarch).
            command(script, 0x54, 0)
            if mode == "water":
                # SL 11, GPL 177. Drinking is narration. The plot-specific
                # event at well 1332 is deliberately local to that well.
                script.say("You slake your thirst with a draft of cool water.", 98)
                command(script, 0x4f, 98, kalzith.MORE)
                command(script, 0x4f, 98, kalzith.CLEAR)
            elif mode == "door":
                primary = obj if obj % 2 else obj-1
                def toggle():
                    # Use the clicked object's state, as in Wake GPL 91 and SL GPL 10.
                    if self.stock.game == "wotr":
                        shut = ["(", ("field", 0x8027, [8]), "&", number(1), ")", ">", number(0)]
                    else:
                        test = ("op", gpl.Op(0, 0x20, [("field", 0x8027, [0]), number(1)]))
                        shut = ["(", test, ")"]
                    script.when(("expr", shut),
                                lambda: command(script, 0x22, 2, -primary, 0, 1),
                                lambda: command(script, 0x22, 2, -primary, 1, 1))
                    self.actions(script, node, obj)
                self.guarded(script, node, toggle, lambda: self.notice(script, "The door is locked."))
            else:
                if not node.get("actions") or any("give" in a for branch in [node, *branches(node)]
                                                  for a in branch.get("actions", [])):
                    raise ValueError("Give a switch a repeatable action without loot")
                if obj in self.toggles:
                    # The lever donor plays the object's own picture script on every Use, so
                    # a door or bars would flip at each look. Play it once more to cancel that:
                    # only a toggle action changes the picture (played, 2026-12-21).
                    command(script, 0x22, 5, -obj, 0, 0)
                self.guarded(script, node, lambda: self.actions(script, node, obj))
            self.register(script, 0x6d, -obj)
            return
        keys(node, "if unless actions trap pick skill_xp key_xp flag closed shut empty again")
        if not node.get("actions"):
            raise ValueError("A searchable object needs a message or loot")
        # XP for a thief's skill goes to the thief alone, never the party (Daaki, 2026-12-21).
        skill_xp = node.get("skill_xp")
        if skill_xp is not None:
            skill_xp = areas.number(skill_xp, 1, 1000000)
            if not node.get("trap") and not node.get("pick"):
                raise ValueError("Skill XP needs a trap or a lock a thief can pick")

        key_xp = node.get("key_xp")
        if key_xp is not None:
            key_xp = areas.number(key_xp, 1, 1000000)
            if not node.get("pick"):
                raise ValueError("Key XP needs a lock with a key and a thief's way in")

        def earn():
            from . import pehtuclchest
            command(script, 0x21, kalzith.ACTOR, skill_xp)
            self.by_name(script, f" gains {skill_xp:,} experience points!")

        def party_share():
            command(script, 0x21, gpl.PARTY, key_xp)
            self.notice(script, f"The party gains {key_xp:,} experience points!")
        script = kalzith._Script()
        command(script, 0x54, 0)  # (no talker's face on a search, as above)
        # A named flag (a bit will do) marks the find, or a whole number of its own.
        mark = node.get("flag")
        if mark is None:
            mark = f"Used {x} {y}" + (f" {shared}" if shared is not None else "")
            if mark in self.counters:
                # A layout that already names the find's word keeps it (and its saves).
                word = self.counters[mark]
                used = ("expr", [variable(word), "==", number(1)])
                unused = ("expr", [variable(word), "==", number(0)])

                def record(on):
                    command(script, 0x16, int(on), variable(word, False))
            else:
                # Otherwise a bit of a word shared by the layout's finds, sixteen to a word:
                # SL has 47 free words, and a word for each find ran out (2026-12-22).
                find = self.numbers.take(areanumbers.FIND, mark, range(32767))
                word, bit = self.automatic(f"Finds {find // 16}"), find % 16
                used, unused = ("expr", bit_is(word, bit)), ("expr", bit_is(word, bit, False))

                def record(on):
                    set_bit(script, word, bit, on)
        else:
            used, unused = self.condition({"if": mark}, script=script), self.condition({"unless": mark}, script=script)

            def record(on):
                self.actions(script, {"actions": [{"set" if on else "clear": mark}]})

        def found():
            record(True)
            if not node.get("trap"):
                take()
            else:
                from . import pehtuclchest
                def spring():
                    command(script, 0x09, kalzith.ACTOR)
                    if self.stock.game == "sl":
                        command(script, gpl.DO_ACTION, gpl.ACTION_TRAP, -2039, *pehtuclchest.WHERE)
                    else:
                        # Sorrows, GPL 325. Action 46 takes the packed map position.
                        x_at, y_at = pehtuclchest.WHERE
                        at = ("expr", ["(", x_at, "*", number(1000), ")", "+", y_at])
                        command(script, gpl.DO_ACTION, 46, kalzith.ACTOR, at, 1120236)
                # The party's best at find/remove traps rolls (a member who can't has 0), not the
                # character who clicked: a fighter at the front failed every time.
                best = ("op", gpl.Op(0, gpl.DO_ACTION, [("n", gpl.ACTION_SKILL), number(gpl.PARTY),
                                                         ("n", 2), ("n", 0)]))

                def party():
                    script.when(("expr", ["(", best, ")"]),
                                lambda: self.notice(script, "You disarm the trap."), spring)
                if skill_xp is None:
                    party()
                    take()
                else:
                    # A thief who opens it rolls their own skill and earns the XP, once the find is
                    # kept (a full pack leaves the trap to try again); anyone else leaves it to the
                    # party's best, with no XP.
                    script.sub("take", take)

                    def thief():
                        def disarmed():
                            self.notice(script, "You disarm the trap.")
                            script.call("take")
                            script.when(used, earn)

                        def sprung():
                            spring()
                            script.call("take")
                        script.when(("expr", ["(", pehtuclchest._skill(2, 0), ")"]), disarmed, sprung)

                    def others():
                        party()
                        script.call("take")
                    self.guarded(script, {"if": {"class": "Thief"}}, thief, others)

        def take():
            # Messages and items first, in their order; the rest only once the items fit.
            actions = node["actions"]
            if not isinstance(actions, list) or len(actions) > 64:
                raise ValueError("Use a list of up to 64 actions")
            # Messages up to the last item come with the items; any message after it (an XP notice)
            # waits with the rest, so a full pack never announces what it didn't give.
            shown = lambda a: isinstance(a, dict) and a.keys() & {"give", "message"}
            last = max((i for i, a in enumerate(actions) if isinstance(a, dict) and "give" in a), default=-1)
            first = [a for a in actions[:last + 1] if shown(a)]
            later = [a for a in actions[:last + 1] if not shown(a)] + actions[last + 1:]
            self.search_gives = []
            self.actions(script, {**node, "actions": first}, obj, search=True)
            def refused():
                record(False)
                self.by_name(script, PUT_BACK)
            self.keep_or_return(script, refused, later and (lambda: self.actions(script, {**node, "actions": later}, obj, search=True)))

        # Another line in place of the closed one, once its condition holds.
        shut = node.get("shut")
        if shut is not None:
            keys(shut, "if unless message")
            if "closed" not in node or node.get("pick") or not shut.get("message") or not ("if" in shut or "unless" in shut):
                raise ValueError("Give a shut line its message and condition, beside a closed line and with no lock to pick")

        def refuse():
            self.notice(script, node.get("closed", "You cannot open it."))

        def locked():
            if node.get("pick"):
                def picked():
                    script.call("found")
                    if node.get("skill_xp") is not None:
                        # Only once the find is kept: a full pack leaves it to pick again.
                        script.when(used, earn)
                self.guarded(script, {"if": [{"class": "Thief"}, {"skill": "open locks"}]},
                             picked, lambda: self.notice(script, node["pick"]))
            elif shut is not None:
                self.guarded(script, shut, lambda: self.notice(script, shut["message"]), refuse)
            else:
                refuse()

        success = found
        if node.get("pick"):
            if not isinstance(node.get("if"), dict) or set(node["if"]) != {"has"} or "unless" in node:
                raise ValueError("Use pick only with a single key condition")
            # Both the key and the skill lead to the same one-shot reward.
            script.sub("found", found)

            def success():
                script.call("found")
                if key_xp is not None:
                    # The key opens it for everyone: the party shares the XP once the find is kept.
                    script.when(used, party_share)
        # Its closed line shows whenever there is nothing to do here, before the find and after it
        # (a spent find can have a line of its own).
        spent, again = node.get("empty", node.get("closed")), node.get("again")
        after = (lambda: self.notice(script, spent)) if spent is not None else None
        if again is not None:
            # Something more to do here once the find is made, at every later search.
            keys(again, "actions")
            if "empty" in node or not again.get("actions") or any("give" in a for branch in [again, *branches(again)]
                                                                  for a in branch.get("actions", [])):
                raise ValueError("Give a later search repeatable actions without loot, in place of an empty line")

            def after():
                self.out_of_fight(script, lambda: self.actions(script, again, obj))
        script.when(unused, lambda: self.guarded(script, node, success, locked), after)
        self.register(script, 0x6d, -obj)

    def speaker_face(self, actor, obj):
        """The portrait ACTOR speaks under, or None for the game's own."""
        if "face" in actor:
            face = actor["face"]
            if face in isles.FACES:
                return isles.portrait(self.stock, self.chunks, face)
            # (any the game has: a serf of ours speaks under the serfs' own, SL GPL 60)
            if type(face) is not int or ("PORT", face) not in self.chunks:
                raise ValueError("Unknown talk face")
            return face
        if obj in self.figures:
            ref, _, _ = self.figures[obj]
            return isles.portrait(self.stock, self.chunks, isles.key(ref))
        return None

    def sight(self, actor, obj):
        """ACTOR speaks or acts first, once a visit, as the party comes near (the caravan's
        guards, SL MAS 26: 1Bh, then nothing in the middle of a fight)."""
        node = actor["sight"]
        keys(node, "range if unless actions missable")
        if not node.get("actions"):
            raise ValueError("Give sight an action")
        script = kalzith._Script()
        command(script, 0x1d, ("var", 0x89, 38))
        self.talk_face = self.speaker_face(actor, obj)
        self.out_of_fight(script, lambda: self.guarded(script, node, lambda: self.actions(script, node, obj)))
        self.talk_face = None
        self.register(script, 0x1b, -obj, areas.number(node.get("range", 5), 1, 20))

    def arrive(self, node, obj):
        """A creature walks from square to square once the party is here, then does the rest. Each part waits until it
        has nothing to do: a walk that is shut off ends at once, so the next part always comes."""
        keys(node, "walk actions")
        if not node.get("walk"):
            raise ValueError("Give the creature at least one square to walk to")
        script = kalzith._Script()
        command(script, 0x6f, 0, 0, -obj)
        self.actions(script, {"actions": node["actions"]}, obj)
        # Built from the last part to the first, each naming the one after it.
        for step in range(len(node["walk"]), 0, -1):
            index = self.routine(script, f"arrive {obj} part {step + 1}")
            script = kalzith._Script()
            self.actions(script, {"actions": [{"walk": node["walk"][step - 1]}]}, obj)
            command(script, 0x6f, 1, index, -obj)
        # The first walk waits too: an order given while the map loads is lost.
        self.append(areas._command(0x6f, 1, self.routine(script, f"arrive {obj}"), -obj))

    def fallen(self, operator=">"):
        """The test in a 65h script that the one struck is out of the fight, or with "<=" still in it. 65h
        runs at every blow, a miss too, and the status tells them apart (above 2 is out of the fight: SL
        GPL 154 at 201, Wake GPL 29 at 1438)."""
        return ("expr", [("field", 0x8027, [22 if self.stock.game == "wotr" else 73]), operator, number(2)])

    def count_death(self, script, group):
        """Only the blow that kills, as the game's own counts (SL GPL 154 at 148)."""
        script.when(self.fallen(), lambda: self.change_count(script, "add", death_counter(group), 1))

    def struck(self, script, actor, obj):
        """What ACTOR does when attacked, on catching a thief, and when killed: 65h runs for all three. The Loader's
        CAUGHT_NUMBER tells a caught thief from a blow; without `caught`, a thief is answered as a blow is."""

        def react(name):
            node = actor.get(name)
            if node is None:
                return None
            keys(node, "if unless actions")
            if not node.get("actions"):
                raise ValueError(f"Give {name} an action")

            def run():
                self.dying = obj if name == "killed" else None
                self.under_attack = obj if name != "caught" else None
                self.guarded(script, node, lambda: self.actions(script, node, obj))
                self.dying = self.under_attack = None
            return run

        attacked, caught, killed = react("attacked"), react("caught"), react("killed")
        if caught:
            struck = attacked

            def attacked():
                def thief():
                    command(script, 0x16, 0, ("var", NUMBER, pickpocket.CAUGHT_NUMBER))
                    caught()
                script.when(("expr", [("var", 0x80 | NUMBER, pickpocket.CAUGHT_NUMBER), "==", number(1)]), thief, struck)
        self.talk_face = self.speaker_face(actor, obj)
        if killed:
            script.when(self.fallen(), killed, attacked)
        elif attacked and speaking(actor):  # (a picture has no health)
            attacked()
        elif attacked:
            script.when(self.fallen("<="), attacked)
        self.talk_face = None

    def talk(self, actor, obj):
        lines = actor["talk"]
        if not isinstance(lines, list) or not 1 <= len(lines) <= 128:
            raise ValueError("Use 1 to 128 lines")
        lines = numbered(lines)
        for i, node in enumerate(lines, 1):
            keys(node, "text answers if unless actions")
            answers = node.get("answers", [])
            if not isinstance(answers, list) or len(answers) > 20:
                raise ValueError(f"Line {i} needs a list of up to 20 answers")
            for answer in answers:
                keys(answer, "text next if unless actions")
                if "next" in answer:
                    areas.number(answer["next"], 1, len(lines))
            # (the "Goodbye." a line gets when all its answers have a test is one of the eight, #1496)
            if most_shown(answers) + (answers != [] and all(list(conditions(a)) for a in answers)) > 8:
                raise ValueError(f"Line {i} can show more than eight answers at once")
        missing = set(range(1, len(lines)+1)) - reachable(lines)
        if missing:
            raise ValueError(f"No route to line {min(missing)} from the greetings")

        # DONE (flag 1) ends a single menu. Numeric local 2 drives the outer
        # 63h/64h loop. Every reply returns before we dispatch the next line.
        current = ("var", 0x82, 2)
        script = kalzith._Script()
        self.talk_face = face = self.speaker_face(actor, obj)
        if face is not None:
            command(script, 0x54, face)
        starts = set(greetings(lines))
        command(script, 0x16, 129, ("var", 2, 2))
        script.label("dispatch")
        command(script, 0x18, ("expr", [current, "!=", number(0)]))
        command(script, 0x63, ("label", "finished"))

        dispatch = ("var", 0x82, 3)
        command(script, 0x16, current, ("var", 2, 3))
        command(script, 0x16, 0, ("var", 2, 2))

        def write_line(part, i, node):
            def reply(answer):
                def body():
                    self.actions(part, answer, obj)
                    command(part, 0x16, answer.get("next", 0), ("var", 2, 2))
                    part.leave()
                body.leaves = True
                return body

            def say():
                command(part, 0x16, 0, ("var", 2, 3))
                if node.get("text") or actor.get("mood") != "merchant":  # (a merchant's line may only open the shop)
                    part.say(words(node.get("text", "")))
                if node.get("text") and not node.get("answers"):
                    # Last words wait for a click before anything is done: a fight, someone going,
                    # narration and an award's level-up each wipe the box (played, 2026-12-22).
                    part.page()
                self.actions(part, node, obj)
                # (a layout's replies are written with their two spaces, and its ways out without: four in, seen in Draj,
                # when the menu put in two more, 2026-12-23)
                replies = [(kalzith.indented(words(a["text"], 52)) if "next" in a else words(a["text"], 52), reply(a),
                            self.reply_shown(a)) for a in node.get("answers", [])]
                if replies:
                    if not any(test == kalzith.ALWAYS for _, _, test in replies):
                        replies.append(("Goodbye.", reply({}), kalzith.ALWAYS))
                    part.menu(replies, written=True)

            test = [dispatch, "==", number(i)]
            if i in starts:
                test = ["(", *test, ")", "or", "(", dispatch, "==", number(129), ")"]
            part.when(("expr", test), lambda: self.guarded(part, node, say))

        # Assemble each line once, including its replies. Keep a short talk
        # together. Longer ones use 14h calls to bounded groups of lines.
        parts = []
        label_count = 0
        for i, node in enumerate(lines, 1):
            part = kalzith._Script()
            # Label names must stay unique after concatenating the lines.
            part._n = label_count
            try:
                write_line(part, i, node)
                body = len(part.items)
                size = len(part.bytes(end=False))
                label_count = part._n
            except (ValueError, KeyError, OverflowError, gpl.ScriptError) as e:
                raise ValueError(f"Line {i}: {e}") from e
            if size > 8189:
                raise ValueError(f"Line {i} is too large. Move some actions to another line.")
            parts.append((part.items[:body], part.items[body:], size))

        def finish():
            command(script, 0x64, ("label", "dispatch"))
            script.label("finished")
            script.op(0x31)

        variables = {}
        if sum(size for _, _, size in parts) < 8100:
            for body, _, _ in parts:
                script.items.extend(body)
            finish()
            for _, replies, _ in parts:
                script.items.extend(replies)
        else:
            # Each 14h call has fresh locals. Use two checked global
            # words for this layout only, reused across all its long talks.
            try:
                for local, name in enumerate(TALK_WORDS, 2):
                    word = self.automatic(name)
                    for read in (0, 0x80):
                        variables["var", read | 2, local] = variable(word, bool(read))
            except ValueError as error:
                raise ValueError(f"Line {len(lines)}: long talks need two free saved numbers") from error
            start = 0
            while start < len(parts):
                group = kalzith._Script()
                replies = []
                size = 0
                end = start
                while end < len(parts) and size + parts[end][2] <= 8189:
                    body, subs, length = parts[end]
                    group.items.extend(body)
                    replies.extend(subs)
                    end += 1
                    size += length
                group.op(0x19)
                group.items.extend(replies)
                index = self.routine(group, f"talk {obj} from {start}", variables=variables)
                script.when(("expr", [dispatch, ">", number(0)]),
                            lambda: command(script, 0x14, 1, index))
                start = end
            finish()
        self.talks[obj] = self.routine(script, f"talk {obj}", end=False, variables=variables)
        self.append(areas._command(0x6e, 1, self.talks[obj], -obj))

    def leave_encounter(self, script, encounter):
        """Only rearm a repeat roll when neither group has a survivor."""
        def reset():
            self.actions(script, {"actions": [{"clear": encounter["visit"]}]})

        if "repeat_after" not in encounter:
            reset()
            return
        # 65h also fires on resisted hits. On the way out, use SSI's
        # distance sentinel (999 = absent) for each private actor instead.
        tests = absent([*self.groups[encounter["repeat_after"]], *self.groups[encounter["group"]]])

        def rearm():
            self.actions(script, {"actions": [{"set": encounter["ready"]}]})
            reset()

        script.when(("expr", tests), rearm)

    def encounter(self, encounter, actors):
        """Spend the visit on entry, even before a prerequisite fight."""
        repeat = "repeat_after" in encounter
        every = encounter.get("every") is True
        if repeat:
            keys(encounter, "visit ready chance group repeat_after")
        elif every:
            keys(encounter, "visit chance group every if unless pack more")
        else:
            keys(encounter, "visit appeared chance group")
        visit = encounter["visit"]
        # An "every" encounter rolls on each visit: no permanent flag (the visit flag stands in).
        # Its group may be friendly too: someone who turns up once a flag is set (Hadra by Toma).
        state = visit if every else encounter["ready" if repeat else "appeared"]
        if repeat and (encounter["repeat_after"] not in self.groups
                       or encounter["repeat_after"] == encounter["group"] or "door" in self.layout):
            raise ValueError("Repeat encounters need a separate guard group and scripted exits")
        # (an "every" encounter may bring several groups, which share its flag, test and roll)
        names = brought(encounter)
        group = [obj for name in names for obj in self.groups.get(name, [])]
        if (not all(self.groups.get(name) for name in names) or (len(names) != 1 and not every)
                or (visit == state and not every) or len(set(names)) != len(names)
                or any(obj not in (self.squares if every else self.figures) for obj in group)
                or any(a.get("mood") != "hostile" for a in actors
                       if a.get("group") in names and not every)):
            raise ValueError("Use a separate visit flag and a hostile group of new figures")
        self.ambushes.update(group)
        things = self.things.intersection(group)
        pack, more = encounter.get("pack"), encounter.get("more", {})
        if more and not pack:
            raise ValueError("Only a pack brings more with it")
        if pack is not None:
            if self.stock.game != "sl" or not pack or any(a.get("mood") != "hostile" for a in actors if a.get("group") in names):
                raise ValueError("A pack is a hostile group in Shattered Lands, with a list of squares where it may be")
            for x, y in pack:
                areas.square(x, y)
            self.packs.update(group)
        chosen, col, row = PACK_LOCALS
        script = kalzith._Script()

        def place(script, obj, orders):
            # The whole pack at one square: the game puts each on the nearest free one, as it does its own.
            x, y = (("var", 0x82, col), ("var", 0x82, row)) if pack else self.squares[obj]
            command(script, 0x25, -obj, 1, x, y, 6, 0)
            self.wounded(script, obj)
            if pack:
                command(script, 0x22, 18, -obj, self.foe, 0)
            for order in orders.get(obj, ()):
                command(script, *order)

        def hunt(script, orders):
            command(script, 0x16, roll(len(pack) - 1), ("var", 2, chosen))
            for n, (x, y) in enumerate(pack):
                def here(x=x, y=y):
                    command(script, 0x16, x, ("var", 2, col))
                    command(script, 0x16, y, ("var", 2, row))
                script.when(("expr", [("var", 0x82, chosen), "==", number(n)]), here)

            def come(name):
                for obj in self.groups[name]:
                    place(script, obj, orders)
            for name in group_names(encounter["group"]):
                come(name)
            for name, chance in more.items():
                self.guarded(script, {"if": {"chance": areas.number(chance, 0, 100)}}, lambda name=name: come(name))

        def spawn(script, orders):
            if pack:
                hunt(script, orders)
                return
            if not repeat and not every:
                self.actions(script, {"actions": [{"set": state}]})
            for obj in group:
                if obj in things:
                    # The distance test sees creatures alone, so a thing is taken off and set down again each visit.
                    command(script, 0x5e, -obj, OFF_MAP, 99, 99, 0)
                    place(script, obj, orders)
                elif every:
                    # One left alive on the last visit still stands here (played, 2026-12-22: a
                    # second trader each visit), so only those gone are placed again.
                    script.when(("expr", absent([obj])), lambda obj=obj: place(script, obj, orders))
                else:
                    place(script, obj, orders)

        def away(script=script):
            for obj in group:
                command(script, 0x5e, -obj, OFF_MAP, 99, 99, 0)

        # (on arrival nobody needs ORDERS: the area script gives them after the rolls)
        def try_group(script=script, orders={}):
            gate = {k: encounter[k] for k in ("if", "unless") if k in encounter}
            if pack:
                # The living of the last visit go first, as script 99 sends the game's own wandering foes off.
                away(script)
            if gate:
                # Its own condition (night or day, a quest flag) is tested before the roll,
                # so a visit that fails it spends no random number. The living of an earlier visit
                # still stand there then, and go (the day's people met the night's, 2026-12-22).
                self.guarded(script, gate,
                             lambda: self.guarded(script, {"if": {"chance": encounter["chance"]}},
                                                  lambda: spawn(script, orders)),
                             None if pack else lambda: away(script))
            else:
                self.guarded(script, {"if": {"chance": encounter["chance"]}}, lambda: spawn(script, orders))

        if every and any(k in encounter for k in ("if", "unless")):
            # Rolled again when night falls or day breaks with the party on the map ("dusk").
            self.rerolls.append(try_group)

        def attempt():
            self.actions(script, {"actions": [{"set": visit}]})
            # Keep the random instruction behind the gate. A combined
            # GPL expression would still consume a roll on the first visit.
            if repeat:
                self.guarded(script, {"if": state}, try_group)
            else:
                try_group()

        if every and self.layout["area"] not in areas.FREE[self.stock.game]:
            # The game's own maps have the game's own ways out, which don't clear the flag. A load doesn't
            # run the map's script, so each run of it is a visit (the old pens, 2026-12-22: a party that had
            # been there before the war never met the people who come after it).
            try_group()
        else:
            self.guarded(script, {"unless": visit if repeat or every else [visit, state]}, attempt)
        script.op(0x19)  # Return to MAS to register sight orders and walk-in triggers.
        self.append(areas._command(0x14, 1, self.routine(script, "arrival", end=False)))

    def dusk(self, dusk):
        """Night falls or day breaks while the party is on the map: at its next step on one of the lanes, out of a
        fight, the every encounters with a test are rolled again, so the night's people come and the day's go
        (Codex's 1512: waiting in the tribe's village till night brought nobody, since the game places people
        only on arrival). FLAG keeps which half of the day the map was last rolled for; arrival sets it. The lanes
        lie out of sight of the people they bring or send away. The area script gave its sight orders on arrival, and
        one given to somebody who isn't there is lost (the village's silt runners, come at dawn, stood by and never
        attacked: 2026-12-24), so whoever is placed here gets theirs again: call this after every order is made."""
        keys(dusk, "flag night lanes")
        if not self.rerolls or not dusk.get("lanes") or not {"flag", "night"} <= dusk.keys():
            raise ValueError("Nightfall needs a flag, a night test, lanes, and a group on Visits that comes on every visit and has a test")
        flag, night = dusk["flag"], dusk["night"]
        arrive = kalzith._Script()
        self.guarded(arrive, {"if": night}, lambda: self.actions(arrive, {"actions": [{"set": flag}]}),
                     lambda: self.actions(arrive, {"actions": [{"clear": flag}]}))
        arrive.op(0x19)
        self.append(areas._command(0x14, 1, self.routine(arrive, "dusk arrival", end=False)))
        turn = kalzith._Script()
        for roll in self.rerolls:
            roll(turn, self.sights)
        index = self.routine(turn, "dusk")

        def step(script):
            def again(change):
                self.actions(script, {"actions": [change]})
                command(script, 0x14, 1, index)
            self.guarded(script, {"if": night, "unless": flag}, lambda: again({"set": flag}))
            self.guarded(script, {"if": flag, "unless": night}, lambda: again({"clear": flag}))

        for lane in dusk["lanes"]:
            x, y, w, h = lane
            areas.square(x, y)
            areas.number(w, 1, areas.COLS-x)
            areas.number(h, 1, areas.ROWS-y)
            script = kalzith._Script()
            # Nobody goes in the middle of a fight, nor turns up in one.
            self.out_of_fight(script, lambda script=script: step(script))
            self.register(script, 0x6a, x, y, w, h)

    def gift_object(self, ref):
        """A world gift in a foe's pack or a chest: its owner loses it as for a search."""
        keys(ref, "gift")
        # (once: after the first, its owner has nothing left to lose)
        if ref["gift"] not in self.gifts:
            self.gifts[ref["gift"]] = self.move_gift(ref)
        return self.gifts[ref["gift"]]

    def move_gift(self, ref):
        if not self.imports:
            raise ValueError("World gifts need an area build")
        n = world_gift(self.imports, ref["gift"])
        for kind in ("OJFF", "RDFF"):
            if (kind, n) in self.imports.chunks:
                self.objects[kind, n] = self.imports.chunks[kind, n]
        return n

    def found_words(self):
        """The layout, its words telling of the plain item where a world gift is off ("without gifts": {gift: {words: words}})."""
        layout = self.layout
        for name, changes in layout.get("without gifts", {}).items():
            if name not in GIFTS:
                raise ValueError(f"Unknown world gift {name}")
            plain = self.stock.game != "sl" or self.gift_object({"gift": name}) == GIFTS[name]
            for old, new in changes.items():
                changed = reworded(layout, old, new)
                if changed == layout:
                    raise ValueError(f"No line says {old!r} for {name}")
                if plain:
                    layout = changed
        return layout

    def kind_of(self, n):
        """What stands somewhere, in words that stay the same from start to start: its art, or its stock number."""
        ref = self.imports.refs.get(n) if self.imports else None
        if isinstance(ref, dict) and "art" in ref:  # (not its stats, which can change)
            return " ".join(filter(None, (ref["art"], ref.get("stats", {}).get("name"))))
        return str(n) if ref is None else json.dumps(ref, sort_keys=True)

    def build(self, region, objects):
        if objects is None:
            objects = self.stock.objects
        self.objects = objects
        self.layout = self.found_words()
        placements = ("ETAB", self.layout["area"])
        entries = list(areas.OBJECT.iter_unpack(region[placements]))
        self.grid = region["GMAP", self.layout["area"]]  # (showing)
        made, routines, uses, events, arrivals = {}, [], [], [], []
        self.scenery = {}
        policy = self.layout.get("rest", {})
        keys(policy, "allowed chance group")
        self.rest_allowed = policy.get("allowed", True)
        self.rest_chance = areas.number(policy.get("chance", 0), 0, 100)
        self.rest_group = policy.get("group", "")
        if type(self.rest_allowed) is not bool or not isinstance(self.rest_group, str):
            raise ValueError("Choose whether resting is allowed and name a wandering group")
        if self.rest_chance and not self.rest_allowed:
            raise ValueError("Allow rest before adding a rest encounter")
        if not all(isinstance(self.layout.get(key, []), list) for key in ("actors", "triggers")):
            raise ValueError("Expected a list of placements and a list of triggers")
        rav = self.stock.game == "wotr"
        camps = []
        # Action 2 requires native IDs and can also change the adjoining leaf.
        fittings = {n: islesart.scenery(ref) for n, ref in self.imports.refs.items()
                    if islesart.scenery(ref) in islesart.DOORS} if self.imports else {}
        doors = door_numbers(self.layout.get("actors", []), objects, rav, fittings, self.numbers, self.kind_of)
        shifted = False
        actors = list(self.layout.get("actors", []))
        if not self.rest_allowed:
            # A native ring opens rest in Look before a Use hook can run.
            # Replace even rings inherited from the template in a no-rest area.
            ring = 1317 if self.stock.game == "wotr" else 1310
            for x, y, _, _, n in entries:
                if abs(n) == ring and not any(a.get("at") == [x, y, ring] for a in actors):
                    actors.append({"at": [x, y, ring], "rest": "exposed"})
        places = [(self.kind_of(a["at"][2]), "{},{}".format(*a["at"])) for a in actors]
        parts = self.numbers.moved(areanumbers.OBJECT, places)
        self.numbers.moved(areanumbers.LIST, [place for actor, place in zip(actors, places) if actor.get("spells")])
        sets = areacasts.spell_sets(self.stock.game, self.numbers, zip(actors, parts))
        fights = fought_groups(self.layout)
        for actor, part in zip(actors, parts):
            keys(actor, "at mood group loot talk face sheet gear shop prices use switch door water rest lock trap unmasked bound "
                        "sight attacked caught killed light spells arrive")
            light = arealights.check(actor)
            spells = areacasts.check(actor)
            if actor.keys() & set(EVENTS) - ({"attacked"} if speaking(actor) else set()) and "mood" not in actor:
                raise ValueError("Only a creature sees the party or is attacked")
            if "arrive" in actor and (rav or actor.get("mood") in (None, "hostile")):
                raise ValueError("Only a peaceful creature in Shattered Lands walks as the party arrives")
            if "sight" in actor and actor["mood"] == "hostile":
                raise ValueError("A creature that attacks on sight cannot speak first")
            x, y, stock_id = actor["at"]
            matches = [i for i, r in enumerate(entries) if (r[0], r[1], abs(r[4])) == (x, y, stock_id)]
            if len(matches) != 1:
                raise ValueError(f"Expected one placement for object {stock_id} at {x}, {y}")
            i, = matches
            entry = entries[i]
            if "rest" in actor:
                if set(actor) != {"at", "rest"} or not (actor["rest"] is True or actor["rest"] == "exposed"):
                    raise ValueError("Keep a rest spot separate from other actions")
                if ("RDFF", stock_id) in objects and dataitems.records(objects["RDFF", stock_id])[0][0].kind == 2:
                    raise ValueError("Choose scenery for a camp")
                # Legacy layouts used this setting to place a native ring.
                ref = self.imports.refs.get(stock_id) if self.imports else None
                if actor["rest"] is True and not (isinstance(ref, dict) and
                        ref.get("art") in ("ssi/cold-campfire", "ssi/lit-campfire", "grey-isles/fire-pit")):
                    entries[i] = (x, y, entry[2], 6, 1317) if self.stock.game == "wotr" else (x, y, entry[2], 14, -1310)
                    continue
                camps.append((i, actor["rest"] is True))
            obj = self.numbers.take(areanumbers.OBJECT, part, range(20000, 30000), lambda n:
                                    ("OJFF", n) not in objects and ("RDFF", n) not in objects)
            if obj is None:
                raise ValueError("No object numbers left")
            if "door" in actor:
                obj = doors[x, y, stock_id]
            ref = self.imports.refs.get(stock_id, {}) if self.imports else {}
            if islesart.scenery(ref) in islesart.TOGGLES:
                self.toggles.add(obj)
            if isinstance(ref, dict) and ref.get("art", "").split("/")[-1] in isles.FIGURES:
                self.figures[obj] = (ref, x//areas.SQ, y//areas.SQ)
            if "mood" in actor or speaking(actor):
                self.squares[obj] = x//areas.SQ, y//areas.SQ
            if speaking(actor):
                self.things.add(obj)
            if pictured(actor):
                self.squares[obj] = x//areas.SQ, y//areas.SQ
                self.pictures.add(obj)
                self.ambushes.add(obj)
            if light and self.imports:
                self.imports.lights[obj] = light
            if "unmasked" in actor:
                if obj not in self.figures or not isinstance(actor["unmasked"], dict):
                    raise ValueError("Give a Grey Isles disguise its unmasked stats")
                self.unmasked[obj] = actor["unmasked"]
            if "bound" in actor:
                if "unmasked" not in actor or not isinstance(actor["bound"], dict):
                    raise ValueError("Give bound stats beside the unmasked ones they change")
                self.bound[obj] = actor["bound"]
            gear = actor.get("gear", {})
            if gear:
                from . import areasheet
                if not self.imports or "mood" not in actor:
                    raise ValueError("Choose a creature for gear")
                areasheet.equipment(gear, objects, self.chunks, self.stock.game == "wotr")
                if actor["mood"] != "hostile":
                    self.worn[obj] = set(gear.values())
                    if self.worn[obj].intersection(actor.get("shop", [])):
                        raise ValueError("Merchants cannot sell their own worn gear")
                if actor["mood"] == "hostile":
                    actor = dict(actor, loot=actor.get("loot", []) + list(gear.values()))
            for stock_list in ("loot", "shop"):
                if any(isinstance(n, dict) and "gift" in n for n in actor.get(stock_list, [])):
                    actor = {**actor, stock_list: [self.gift_object(n) if isinstance(n, dict) and "gift" in n else n
                                                   for n in actor[stock_list]]}
            if "unmasked" in actor and "loot" in actor:  # (the disguise carries nothing: its true form does)
                self.spoils[obj] = actor["loot"]
                actor = {k: v for k, v in actor.items() if k != "loot"}
            source = stock_id
            fitting = fittings.get(stock_id) if "door" in actor else None
            if fitting:
                # Single leaf, shut on frame zero. Leave stock doors alone.
                source = 2421 if rav else 1131
            # (a piece redrawn for this map's colours is known by the game's own object it is a copy of)
            scenery = islesart.scenery(ref) or (ref if isinstance(ref, int) else stock_id)
            # Draj's switch crates and the Watcher's drinking water share art with loot containers.
            if "water" in actor:
                look = islesart.WATER_JARS if scenery == "jars" else None
            elif "switch" in actor and scenery == "crate":
                look = islesart.CRATE
            else:
                look = islesart.LOOKS.get(scenery)
            if "loot" in actor and "mood" not in actor:
                source, look = container(self.stock, objects, stock_id, look, ref or stock_id)
            if "lock" in actor or "trap" in actor:
                if actor.keys() - {"at", "loot", "lock", "trap"} or not actor.get("loot"):
                    raise ValueError("Locks and traps need a chest with contents")
                if self.stock.names.get(source, "").lower() != "chest":
                    raise ValueError("Only put chest locks on a chest")
                # The items go straight into the pack, with no list of them on screen: say what was inside. (A moved gift
                # and the other game's item have no name here. The chest then opens without a word about them.)
                kept = self.imports.inventory if self.imports else {}
                names = [kept.get(str(n), {}).get("name") or self.stock.names.get(n) for n in actor["loot"]]
                inside = f" Inside: {', '.join(names)}." if all(names) else ""
                node = {"actions": [{"message": "You open the chest." + inside}] +
                                   [{"give": n} for n in actor["loot"]]}
                if "lock" in actor:
                    node["if"] = actor["lock"]
                if "trap" in actor:
                    if type(actor["trap"]) is not bool:
                        raise ValueError("Trapped must be true or false")
                    node["trap"] = actor["trap"]
                # A normal contents list opens even if USE rejected the character.
                actor = {"at": actor["at"], "use": node}
            made.update(clone(self.stock, objects, actor, source, obj, obj in self.figures,
                              fought(self.layout, actor, fights), look))
            if self.imports and not rav and "mood" in actor and actor.get("gear") == {} and actor["mood"] != "hostile":
                self.empty_hands(made, objects, source, obj)
            if spells and self.imports:
                self.own_spells(made, obj, spells, sets[part])
                if "unmasked" in actor:
                    self.casters[obj] = spells, sets[part]
            if (spells or "sheet" in actor) and "mood" in actor:
                self.share_sheet(made, actor, source, obj)
            if "hp" in actor.get("sheet", {}):
                from . import areasheet
                values = areasheet.read(dataitems.records(made["RDFF", obj])[0], rav)
                if values["hp"] < values["max hp"]:
                    self.wounds[obj] = values["hp"]
            if rav and "door" in actor and stock_id in (2485, 2486) and self.imports:
                # The Tyr double gate uses colours missing from regional palettes.
                from . import areaart
                oj = bytearray(made["OJFF", obj])
                pic, = struct.unpack_from("<H", oj, 12)
                palette = self.stock.region(50)["PAL ", 50]
                if palette != self.imports.palette:
                    target = self.imports.allocate(f"gate {part}")
                    mapping = areaart.colours(palette, self.imports.palette, False, same_game=True)
                    self.imports.chunks["BMP ", target] = areaart.picture(objects["BMP ", pic], mapping)
                    if ("SCMD", pic) in objects:
                        self.imports.chunks["SCMD", target] = objects["SCMD", pic]
                    struct.pack_into("<H", oj, 12, target)
                    made["OJFF", obj] = bytes(oj)
            if fitting:
                # The engine leaves the hinge blocked and clears its eastern
                # neighbour. The editor and switches target the visible anchor.
                entry = islesart.door(self.imports, made, objects, obj, source, entry, fitting)
                shifted |= entry[1] != y
            if "door" in actor and obj % 2:
                data = item(made, obj)
                span = struct.unpack_from("<H", data, 14)[0] if rav else data[14]
                grid = bytearray(region["GMAP", self.layout["area"]])
                for step in range(span % 10 + 1):
                    col, row = entry[0]//areas.SQ, entry[1]//areas.SQ
                    grid[areas.square(col if span >= 10 else col+step,
                                      row+step if span >= 10 else row)] = 192
                region["GMAP", self.layout["area"]] = bytes(grid)
            if gear:
                areasheet.costume(self.imports, made, objects, obj, gear)
            if source != stock_id and not fitting:
                picture = objects["OJFF", stock_id]
                if not rav:  # (the eye passes over plain scenery: clone)
                    picture = struct.pack("<H", struct.unpack_from("<H", picture)[0] | 0x10) + picture[2:]
                made["OJFF", obj] = picture
            if entry[2] and "switch" in actor:
                # The games draw everything at its own y and take no notice of its height (played, 2026-12-22),
                # so a switch's own picture is lifted instead: a bowl on its stone foot.
                picture = bytearray(made["OJFF", obj])
                struct.pack_into("<h", picture, 4, struct.unpack_from("<h", picture, 4)[0] + entry[2])
                made["OJFF", obj], entry = bytes(picture), (*entry[:2], 0, *entry[3:])
            signed = -obj if self.stock.game == "sl" else obj
            # A new editor placement starts with no draw flags.
            draw = (4 if self.stock.game == "wotr" else 12) | (0 if "loot" in actor and "mood" not in actor else 2)
            flags = entry[3] if entry[3] & 0x77 else entry[3] | draw
            if fitting:
                flags |= draw
            entries[i] = (*entry[:3], flags, signed)
            if "group" in actor:
                if "mood" not in actor and not speaking(actor) and not pictured(actor) or actor["group"] == "self":
                    raise ValueError("Use a group name for creatures only")
                self.groups.setdefault(words(actor["group"], 40), []).append(obj)
            for mode in ("use", "door", "switch", "water"):
                if mode in actor:
                    target = obj-1 if mode == "door" and not obj % 2 else obj
                    self.scenery.setdefault((x//areas.SQ, y//areas.SQ), []).append((target, mode))
                    uses.append((actor[mode], obj, x, y, mode, stock_id))
            if actor.get("mood") in ("talk", "hostile", "merchant") or speaking(actor):
                routines.append((actor, obj))
            if actor.keys() & set(EVENTS):
                events.append((actor, obj))
            if "arrive" in actor:
                arrivals.append((actor, obj))
        if self.rest_chance and self.rest_group not in self.groups:
            raise ValueError("Choose a placed group for wandering foes")
        for index, safe in camps:
            script = kalzith._Script()
            self.rest(script, safe)
            self.register(script, 0x6d, -abs(entries[index][-1]))
        # A search's counter is named by its anchor. Searches sharing an anchor
        # each add their object number, the placement's own key (issue #1176).
        anchors = collections.Counter((x, y) for _, _, x, y, mode, _ in uses if mode == "use")
        def search(node, obj, x, y, mode, stock_id):
            self.use(node, obj, x, y, mode, stock_id if anchors[x, y] > 1 else None)

        # A search that opens somebody's talk is built after the talks.
        openers = [use for use in uses if opens_talk(use[0])]
        for use in uses:
            if use not in openers:
                search(*use)
        for encounter in encounters(self.layout):
            self.encounter(encounter, actors)
        for actor, obj in routines:
            if "shop" in actor:
                self.shops.add(obj)
            if actor.get("mood") == "merchant" and "talk" not in actor:
                script = kalzith._Script()
                face = self.speaker_face(actor, obj)
                if face is not None:
                    command(script, 0x54, face)  # (the shop shows the last face that spoke, whoever's it was)
                command(script, 0x24, kalzith.SPEAKER)
                self.register(script, 0x6e, -obj)
            elif "talk" in actor:
                self.talk(actor, obj)
                self.talk_face = None
            elif obj in self.packs:
                self.append(areas._command(*PACK_SIGHT[:3], -obj, PACK_SIGHT[3]))
                self.sights.setdefault(obj, []).append((*PACK_SIGHT[:3], -obj, PACK_SIGHT[3]))
            else:
                # Hunt orders at map load bring guards across the whole map.
                # Give those orders only when the creature spots the party.
                script = kalzith._Script()
                self.actions(script, {"actions": [{"fight": actor.get("group", "self")}]}, obj)
                self.register(script, 0x1b, -obj, 5)
        for use in openers:
            search(*use)
        for trigger in self.layout.get("triggers", []):
            keys(trigger, "rect if unless actions missable")  # (missable: for Check area alone)
            if not trigger.get("actions"):
                raise ValueError("Give each trigger an action")
            x, y, w, h = trigger["rect"]
            areas.square(x, y)
            areas.number(w, 1, areas.COLS-x)
            areas.number(h, 1, areas.ROWS-y)
            self.walked(trigger)
        for actor, obj in events:
            if "sight" in actor:
                self.sight(actor, obj)
        if "dusk" in self.layout:
            self.dusk(self.layout["dusk"])
        for actor, obj in arrivals:
            self.arrive(actor["arrive"], obj)
        # One 65h script a creature: a later one would replace it, so one with its own
        # script for being struck counts its death there too.
        strikes = {}
        for actor, obj in events:
            if actor.keys() & {"attacked", "caught", "killed"}:
                strikes[obj] = script = kalzith._Script()
                self.struck(script, actor, obj)
        from . import areahooks
        areahooks.build(self)
        for group in sorted(self.watched):
            script = kalzith._Script()
            self.count_death(script, group)
            index = self.routine(script, f"deaths {group}")
            for obj in self.groups[group]:
                if obj in strikes:
                    # Counted first, so its own script's dead test takes it in.
                    own, count = strikes[obj], kalzith._Script()
                    count._n = own._n
                    self.count_death(count, group)
                    count.items.extend(own.items)
                    strikes[obj] = count
                else:
                    self.append(areas._command(0x65, 1, index, -obj))
        for obj, script in strikes.items():
            self.register(script, 0x65, -obj)
        self.wounded_here()
        areahooks.register(self.chunks, self.master, b"".join(self.hooks))
        if self.ambushes:
            self.imports.ambush_rows = [e for e in entries if abs(e[-1]) in self.ambushes]
            entries = [e for e in entries if abs(e[-1]) not in self.ambushes]
        if shifted and self.layout["area"] != self.layout["source"]:
            entries.sort(key=lambda row: row[1])
        region[placements] = b"".join(areas.OBJECT.pack(*e) for e in entries)
        return made
