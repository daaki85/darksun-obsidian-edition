"""What a party brings into Wake of the Ravager beside its people, items and money (Daaki, 2026-12-24): its story, the
words of its letters, and the tests with which Wake's own maps ask for either.

The story. A transfer keeps Shattered Lands' flags and numbers (SAVE 29, 30 and 31) in the roster beside each member's
money (ravtransfer: STORY_CHUNK). The dice log sets the FACTS that hold in Wake's saved words WORDS as a new game
starts (ravlog's _ceramics_pass), and a save keeps them. A fact's place never changes once it has shipped, and a new
one goes at the end. Wake has no room for all of Shattered Lands' story, whose flags alone are more than Wake has free.

The letters. A transferred paper has an object for which Wake shows its USE button (ravitems.PAPERS), and each map's
script names a script of ours that shows its words, as the game's own papers do. The words are the player's own copy of
Shattered Lands'.
"""

import functools
import struct
from typing import Dict, List, Optional

from . import dataitems, gff, gpl, kalzith, quests, ravitems
from .quests import B, F

SAVED = (quests.SAVE_FLAGS, quests.SAVE_NUMBERS, quests.SAVE_LONGS)
SAVED_SIZES = (quests.FLAG_BYTES, quests.NUMBER_COUNT * 2, quests.LONG_COUNT * 4)
STORY_SIZE = sum(SAVED_SIZES)
# Wake's saved words for it: the last of those that neither its scripts nor the Loader use (areastory.LOADER_WORDS)
WORDS = range(188, 196)
CAME = 0  # the first bit: the party came with a story, so a clear fact means that it didn't happen

# Each fact, by the words a map maker asks for it with, and what makes it true in Shattered Lands (any of them).
# In the order of their bits, from 1. Only add at the end: a saved game holds the bits.
FACTS = {
    "escaped the slave pens": (F(503),),
    "won the last battle": (F(138),),
    "led Teaquetzl": (F(648),),
    "killed the Wyvern Master": (F(64),),
    "destroyed Tara": (F(77),),
    "destroyed Balkazar": (F(34),),
    "saved the chief's daughter": (F(464),),
    "Semyon joined the Alliance": (F(29),),
    "Kalinin joined the villages": (F(268),),
    "freed the hot springs": (F(485),),
    "freed the buried temple": (F(597),),
    "made peace in Darkhold": (F(695),),
    "stopped Pehtucl's first letter": (B(239, 0),),
    "stopped Kalkin's first letter": (B(239, 1),),
    "stopped Kalkin's second letter": (B(239, 2),),
    "stopped Pehtucl's last letter": (B(239, 3),),
    "met Kalkin": (B(222, 13),),
    "helped Kalkin": (B(222, 15),),
    "killed Kalkin": (B(223, 0),),
    "gave Izel Kalkin's letter": (B(223, 3),),
    "gave Pehtucl Kalkin's letter": (B(223, 4),),
    "spared Kurzak": (B(223, 6),),
    "stopped the basin": (B(179, 10),),
    "freed the pyramid's captives": (B(179, 2),),
    "freed the pen by the gate": (B(214, 11),),
    "freed the last slaves in the pens": (B(215, 7),),
    "fed the hungry in Draj": (B(214, 9), B(221, 4)),
    "met the queen of Draj": (B(179, 6),),
    "betrayed the queen of Draj": (B(179, 8),),
    "Tectuktitlay spoke": (B(179, 9),),
    "fought House Tsalaxa in Draj": (B(221, 7),),
    "met Ylakez": (B(214, 6),),
    "Ylakez died": (B(215, 12),),
    "heard news of Raam": (B(179, 4),),
    "found Toma": (B(175, 1),),
    "Toma died": (B(175, 4),),
    "Toma was cured": (B(232, 7),),
    "worked for House Tsalaxa": (B(189, 1),),
    "fought House Tsalaxa on the Isles": (B(189, 10),),
    "freed the young ssurrans": (B(189, 7),),
    "drove off the raiders": (B(229, 1),),
    "unmasked the patriarch": (B(229, 7),),
    "unmasked Dirssa": (B(229, 8),),
    "killed the shapechangers' ruler": (B(183, 6),),
    "cured the heir": (B(232, 5),),
    "the Druid died": (B(233, 10),),
    "made the pact": (B(232, 12),),
}


def place(fact: str):
    """The saved word and the bit of FACT in Wake."""
    if fact not in FACTS:
        raise ValueError(f'There is no story fact "{fact}" to bring from Shattered Lands. Choose one of: ' + ", ".join(FACTS))
    n = list(FACTS).index(fact) + 1
    return WORDS[n // 16], n % 16


def story(save) -> bytes:
    """What a save (its chunks) holds of the story, as the roster keeps it."""
    return b"".join(save.get(key, b"")[:size].ljust(size, b"\0") for key, size in zip(SAVED, SAVED_SIZES))


def words(kept: bytes) -> bytes:
    """Wake's WORDS for a story as `story` kept it."""
    state = quests.State(kept[:quests.FLAG_BYTES], kept[quests.FLAG_BYTES:])
    bits = 1 << CAME
    for n, conditions in enumerate(FACTS.values(), 1):
        bits |= any(state.holds(c) for c in conditions) << n
    return bits.to_bytes(len(WORDS) * 2, "little")


# ---- the letters ----

SCRIPT, ENTRY = 3900, 19900  # the first of our scripts, and its row of the entry table: a save keeps the row's number
SCRIPTS = {obj: SCRIPT + i for i, obj in enumerate(ravitems.PAPERS.values())}


def letters(sl_scripts: gff.Chunks) -> Dict[int, bytes]:
    """{Wake's object: its script}, with the words of Shattered Lands' scripts SL_SCRIPTS (the game's own file)."""
    from . import areahooks, messengers
    stock = gpl.decode(sl_scripts["GPL ", messengers.STOCK_SCRIPT], areahooks.fields(sl_scripts))
    named = {op.args[0][2]: op.args[1] for op in messengers._lines(stock, messengers.NAMES_AT) if op.code == 0x0A}
    texts = {messengers.STOCK_LETTER: (0x3D3, 0x4FD), **{m.letter: m.text for m in messengers.PEOPLE}}
    out = {}
    for sl, obj in ravitems.PAPERS.items():
        def shown(s, sl=sl):
            if sl == messengers.UNSENT:
                return messengers._unsent(s)
            for op in messengers._lines(stock, texts[sl]):
                s.op(op.code, *(named[a[2]] if a[0] == "var" and a[1] == 0x81 else a for a in op.args))
            s.op(0x4F, ("n", messengers.NARRATOR), kalzith.MORE)
            s.op(0x4F, ("n", messengers.NARRATOR), kalzith.CLEAR)
        out[obj] = messengers._script(shown)
    return out


def script_chunks(chunks: gff.Chunks, sl_scripts: gff.Chunks) -> gff.Chunks:
    """Wake's scripts CHUNKS with the letters' and, in every map's, what opens them. None if a number is taken or
    Shattered Lands' words aren't where they are in the game: the letters then stay shut."""
    work = dict(chunks)
    try:
        if any(("GPL ", n) in work for n in SCRIPTS.values()):
            return {}
        for obj, code in letters(sl_scripts).items():
            n = SCRIPTS[obj]
            work["GPL ", n] = code
            work[kalzith.ENTRIES] = kalzith.with_entry(work[kalzith.ENTRIES], n, number=ENTRY + n - SCRIPT)
        for key in sorted(k for k in work if k[0] == "MAS " and k[1] != 99):
            readable(work, key)
    except (gpl.ScriptError, KeyError, ValueError, IndexError, StopIteration, struct.error):
        return {}
    return {k: v for k, v in work.items() if chunks.get(k) != v}


def readable(chunks: gff.Chunks, key) -> None:
    """The letters read from the pack on the map whose script is KEY."""
    from . import areahooks
    if ("GPL ", SCRIPT) not in chunks:
        return
    papers = [(obj, SCRIPTS[own]) for sl, own in ravitems.PAPERS.items() for obj in (own, ravitems.KNOWN.get(sl)) if obj]
    commands = b"".join(gpl.encode_op((0x6D, [("n", kalzith.START), ("n", n), ("n", -obj)])) for obj, n in papers)
    if commands not in chunks[key]:
        areahooks.register(chunks, key, commands)


# ---- an item of Shattered Lands' in Wake's maps: {"brought": 30063}, {"brought": {"area": 60, "item": "letter"}} ----

NOBODYS = ravitems.OWN_HIGH  # (Shattered Lands' 30000, which is no item: a test for it is never true)


def slot(dos: Optional[str], area: int, item: str) -> Optional[int]:
    """The object that map AREA's ITEM has in Shattered Lands, None if this Loader hasn't given it one. One of the game's
    own that the map changed has it in a transfer alone (changed)."""
    from . import areaitems, areanumbers, launch
    dos = dos or launch.DOS_DIR
    maps = areanumbers.load(dos, "sl").maps
    for a in (area, areanumbers.SHARED, areanumbers.OWN_SHARED):
        n = maps.get(str(a), {}).get(areanumbers.ITEM, {}).get(item)
        if n is not None:
            built = areaitems.read(dos, "sl").get("active", {})
            known = (number for obj, number in ravitems.EDITED.items()
                     if isinstance(built.get(str(obj)), dict) and built[str(obj)].get("slot") == n)
            return next(known, areaitems.OBJECT_FIRST + n)
    return None


def brought(ref, stock=None, dos: Optional[str] = None) -> int:
    """The object an item of Shattered Lands' has in Wake after the crossing (REF: what "brought" names): the Loader's,
    or the game's own that a transfer gives for it."""
    if isinstance(ref, dict):
        if set(ref) != {"area", "item"} or type(ref["area"]) is not int or not isinstance(ref["item"], str):
            raise ValueError('Name an item brought from Shattered Lands by its object, or by its map and its name there, '
                             'as in {"area": 60, "item": "letter"}')
        obj = slot(dos, ref["area"], ref["item"])
        return NOBODYS if obj is None else ravitems.own_object(obj)
    own = ravitems.own_object(ref) if type(ref) is int else None
    if own is None:
        raise ValueError(f"{ref} is no object of Shattered Lands")
    if stock is None or ref in ravitems.PAPERS:
        return own
    try:
        sl = stock.other
    except ValueError:  # (no Shattered Lands here, so nobody crosses either)
        return own
    record = _item(sl.objects, ref)
    if record is None:
        raise ValueError(f"Object {ref} of Shattered Lands is not an item")
    from . import ravtransfer
    if ravtransfer.is_scroll(record):
        raise ValueError(f"Object {ref} is a scroll: it becomes the scroll that Wake has of its spell")
    return _pairs(stock).get(ref, own)


def edited(obj: int, dos: Optional[str] = None) -> List[str]:
    """The maps' items that are Shattered Lands' own OBJ changed ("edit"), as a test names them: "60/blade"."""
    from . import areaitems, areanumbers, launch
    dos = dos or launch.DOS_DIR
    item = areaitems.read(dos, "sl").get("active", {}).get(str(obj))
    slot = item.get("slot") if isinstance(item, dict) else None
    if slot is None or obj == areaitems.OBJECT_FIRST + slot:  # (a new item: the game has some past it, the Light of Dawn 30008)
        return []
    return [f"{area}/{key}" for area, kinds in areanumbers.load(dos, "sl").maps.items()
            for key, n in kinds.get(areanumbers.ITEM, {}).items() if n == slot]


def _item(objects, n) -> Optional[bytes]:
    from . import ravtransfer
    try:
        first = dataitems.records(objects["RDFF", n])[0][0]
    except (KeyError, IndexError, gff.GffError, struct.error):
        return None
    return first.data if first.kind == dataitems.ITEM and len(first.data) == ravtransfer.SL_ITEM else None


@functools.lru_cache(maxsize=2)
def _pairs(stock) -> Dict[int, int]:
    """The items of Shattered Lands' that cross as one of Wake's own, and which (ravtransfer.loader_pairs)."""
    from . import itemtables, ravager, ravtransfer
    sequel = ravtransfer.Sequel(ravtransfer.counterparts(stock.files["ITEMS.BIN"].read_bytes()), stock.objects)
    table = ravager.mod_types_table(ravager.materialled_table(stock.objects[ravager.TYPES_CHUNK]))
    types = itemtables.types_chunk(stock.other.scripts[itemtables.TYPES_CHUNK])
    return ravtransfer.loader_pairs(sequel, stock.other.objects, types, table)[0]


# ---- an item that isn't what its object says ----

CHANGED = ravitems.CHANGED  # (their numbers, as if they were objects of Shattered Lands)


def changed(items: bytes, party: set, objects: gff.Chunks, names: "ravitems.Names", book: List[bytes],
            lost: Optional[List[int]] = None) -> bytes:
    """A save's ITEMS with a number of its own for each of the PARTY's (their places) that a map maker (its slot's), or
    another mod (CHANGED), gave another name or spell than its object has in Shattered Lands. By the object's number
    alone it would cross as the plain item. OBJECTS gets the new numbers' (the plain object's, whose picture it has), BOOK
    their identities, which the Loader keeps: the same item has the same number in every transfer. The first of an item that
    goes by its number in Wake (ravitems.KNOWN) has the number that Wake or the mod knows it by. LOST gets the object of
    each that crosses as the plain one, with no number left for it (#1591)."""
    from . import areaitems, names as own_names, ravtransfer
    out = bytearray(items)
    size = ravtransfer.SL_ITEM
    known: Dict[int, object] = {}  # (each number of ravitems.EDITED's, whose it is in this transfer)

    def numbered(obj, identity, other):
        number = ravitems.EDITED.get(obj)
        return other if number is None or known.setdefault(number, identity) != identity else number
    for n in sorted(party):
        record = items[n * size:(n + 1) * size]
        obj = ravtransfer.sl_object(record)
        stock = _item(objects, obj)
        if stock is None or ravtransfer.is_scroll(record) or ravtransfer.book_spell(record):
            continue
        entry, plain = (struct.unpack_from("<H", r, ravitems.SL_ITEM_NAME)[0] for r in (record, stock))
        power = record[ravitems.SL_ITEM_POWER]
        if entry in names.area:
            # (a map's item: a new one's object is no other item's. The game's own changed for good, with "edit", gets
            # the object that a new one of its slot would have, by which Wake's maps ask for it: slot)
            own = areaitems.OBJECT_FIRST + entry - areaitems.SL_NAME_FIRST
            if obj != own:
                own = numbered(obj, entry, own)
                objects["OJFF", own] = objects["OJFF", obj]
                struct.pack_into("<h", out, n * size, -own)
            continue
        if entry >= own_names.OWN or entry == plain and power in (0, stock[ravitems.SL_ITEM_POWER]):
            continue
        identity = b"%d %d %s" % (obj, power, names.sl_name(entry))
        if identity not in book:
            if len(book) >= len(CHANGED):
                if lost is not None:
                    lost.append(obj)
                continue
            book.append(identity)
        number = numbered(obj, identity, CHANGED[book.index(identity)])
        objects["OJFF", number] = objects["OJFF", obj]
        struct.pack_into("<h", out, n * size, -number)
    return bytes(out)
