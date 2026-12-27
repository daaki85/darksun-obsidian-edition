"""Kurzak sells a bribed party another weapon for one that broke (Daaki's, 2026-12-22).

His talk (script 141) sells an empty flask at 40 ceramic pieces to whoever asks for water, or at 20
to one who haggles (a d20 under their CHA). Once he has taken a bribe (the game's flag BRIBED) and
while anyone in the party carries a broken weapon, his menu also has "My weapon broke. I need a new
one.": he asks which kind, and what it should be made of where there is a choice, names his price,
and is paid or haggled with as for the flask. A haggle lost ends the matter for that talk.

The game keeps nothing of what a broken weapon was: its routine (DSUN.EXE 59E96h) makes the item
record type 6Bh, "Broken Weapon", with no value and the picture of object 1210. So the party says what
it wants. His list is the kinds that can break in a fight (Game.item_breaks: wood, bone, stone or
obsidian, not marked 80h; so no club, quarterstaff, bow or sling), plain, in each breakable
material the game or the Loader has.

He takes the broken one away. The scripts know an item only by its object (its +0). Up to 2.21.7 the
Loader's plain stone pick had the broken weapon's; it has its own now, and a saved game's is given it
as the game runs (icons.repaint). Should one still have the old number (the game without the Loader's
copy of the objects open), the value tells the two apart, 0 for a broken one; TAKE (5Ch) can't ask
that, so he then leaves the broken one rather than risk the pick.

As pensasks.py does, nothing of the game's script moves: the menu goes to a copy after its end.
"""

import struct
from typing import Dict, List, NamedTuple, Tuple

from . import dataitems, game, gpl, icons, specialize, weaponchoice
from .kalzith import ACTOR, MONEY, MORE, SPEAKS, TITLE, _Script
from .pensasks import GIVE, MENU, NARRATES, PARTY, PORTRAIT, TAKE, Ask, with_asks

SCRIPT, FIRST = 141, "  Help me escape, or I'll kill you!"  # (his talk; its menu's first reply)
GOODBYE = ("var", 134, 5)  # (its last)
KURZAK, HIS_FACE = 29, 5
BRIBED = 535  # the game's flag: he has taken the party's money, or thanks it for Mirlon's death
REFUSED = 13  # a local of the talk (the game's there use 0 to 12): a haggle lost
BROKEN = icons.BROKEN_WEAPON  # the broken weapon's object
FLASK_PRICE = 40  # his least, as for the flask

PRICE, WANTED = ("var", 133, 0), ("var", 133, 1)  # (the talk's own two for a bribe and the flask)
SET_PRICE, SET_WANTED = ("var", 5, 0), ("var", 5, 1)
SAY, NUMBER, NEW_LINE, NARRATE, SET = 0x4F, 0x50, 0x51, 0x2A, 0x16
YES_NO, PAY, ROLL, HERE, DROP, QUERY = 0x38, 0x0C, 0x52, 0x09, 0x25, 0x33
KIND, VALUE = 72, 7  # (an item's fields: its +0; its price)
ACTOR_CHA = ("field", 0x8025, [28])

# (his menu's words, as the item is named in the game; specialize.KINDS' name)
KINDS = (("A long sword.", "long sword"), ("A short sword.", "short sword"), ("A great sword.", "two-handed sword"),
         ("A dagger.", "dagger"), ("An axe.", "axe"), ("A great axe.", "great axe"), ("A mace.", "mace"),
         ("A pick.", "pick"))
# (the rest, behind SOMETHING_ELSE: a talk's menu shows its first ten replies and no more)
OTHER_KINDS = (("A polearm.", "polearm"), ("A gythka.", "gythka"), ("Cahulaks.", "cahulaks"), ("A lotulis.", "lotulis"))
# (the materials that break, by their type's +8, and the weapon types of each kind made of them)
MATERIALS = {0: "Wood", 1: "Bone", 2: "Stone", 3: "Obsidian"}
MATERIAL_OF = {81: 1, 45: 3, 17: 3, 33: 2, game.BONE_DAGGER_TYPE: 1, game.BONE_SHORT_SWORD_TYPE: 1,
               game.OBSIDIAN_SHORT_SWORD_TYPE: 3, 20: 1, 46: 3, game.BONE_AXE_TYPE: 1, game.OBSIDIAN_AXE_TYPE: 3,
               game.BONE_GREAT_AXE_TYPE: 1, game.OBSIDIAN_GREAT_AXE_TYPE: 3, 112: 2, 19: 1, 44: 1, 21: 1,
               game.OBSIDIAN_CAHULAKS_TYPE: 3, game.TWOHAND_SWORD_TYPE: 3, game.BONE_GREAT_SWORD_TYPE: 1,
               game.LOTULIS_TYPE: 2, game.OBSIDIAN_LOTULIS_TYPE: 3}

ASK = "  My weapon broke. I need a new one."
WHICH = "You can't give us a good show with your bare hands! I could sell you a weapon. What do you want?"
SOMETHING_ELSE, LIKE_WHAT = "  Something else.", "Like what?"
NEVER_MIND, STOP_WASTING = "Never mind.", "Then quit wasting my time!"
COST = "That'll cost you"
BUY, HALF, NO = "  I'll buy it.", "  I'll pay you half that.", "I'm not interested."
HAGGLED, NOT_HAGGLED = " ceramic it is! You drive a hard bargain. ", "I see you don't want it badly enough."
FINE = "Fine. Have it your way."  # (the game's, for the flask)
PAY_HIM, TOO_POOR = "Give him the money?", "Hey! You don't have that much!"  # (the game's)
SOLD, SOLD_TOOK = "Here. Try not to break this one.", "Here. Hand over the broken one."
NO_ROOM = "You can't carry any more! I'll leave it on the ground."


class Weapon(NamedTuple):
    material: int
    price: int  # what he asks
    object: int  # what the script makes it from
    record: bytes


def weapons(kind: str) -> List[Weapon]:
    """The plain weapons of KIND that can break, by material."""
    from . import worldgear
    k = specialize.KINDS.index(kind)
    out = []
    for spec in (weaponchoice.PLAIN[k],) + tuple(weaponchoice.OTHERS.get(k, ())):
        if spec[0] in MATERIAL_OF:
            out.append(Weapon(MATERIAL_OF[spec[0]], max(FLASK_PRICE, 2 * spec[3]), 0x10000 - spec[2],
                              worldgear.weapon(spec)))
    return sorted(out)


def _carried(value: int) -> tuple:
    """Whether the party carries an item of the broken weapon's object with this VALUE (the query
    answers yes or no, not how many)."""
    return ("op", gpl.Op(0, QUERY, [("n", PARTY), 77, 80, [(KIND, 4, ("n", -BROKEN)), (VALUE, 4, ("n", value))]]))


# (a query's last value runs on to the next bracket: nothing may follow it inside the bracket)
PICK_VALUE = 8  # (the mod's stone pick of before 2.21.7, on the broken weapon's object: itemprices.sl_price leaves its price)
SHOWN = ("expr", ["(", ("var", 0x8D, BRIBED), "==", ("n", 1), ")", "and", "(", ("var", 0x8E, REFUSED), "==", ("n", 0), ")",
                  "and", "(", _carried(0), ")"])
NO_PICK = ("expr", ["(", _carried(PICK_VALUE), ")", "==", ("n", 0)])


def _menu(s: _Script, replies) -> None:
    """A menu shown once, as his flask's: each reply (its words, what it does) a subroutine."""
    rows = []
    for text, body in replies:
        name = s._new("reply")
        s.sub(name, body)
        rows.append({"text": ("str", text), "goto": ("label", name), "if": ("n", 1), "before": [], "after": []})
    s.op(MENU, {"before": [], "title": TITLE, "replies": rows})


def _deal(s: _Script) -> None:
    """The money asked for, paid, and the weapon (WANTED) handed over, as he does the flask."""
    s.op(NEW_LINE)
    s.op(NEW_LINE)
    s.op(NARRATE)
    s.op(SAY, ("n", NARRATES), ("str", PAY_HIM + " "))

    def paid():
        s.op(PAY, ("expr", [("n", 0), "-", PRICE]))
        s.op(PORTRAIT, ("n", HIS_FACE))
        s.when(NO_PICK, lambda: (s.op(TAKE, ("n", 1), ("n", -BROKEN), ("n", PARTY), ("n", 9999)), s.say(SOLD_TOOK)),
               lambda: s.say(SOLD))
        given = ("op", gpl.Op(0, GIVE, [("n", 1), WANTED, ACTOR, ("n", 9999)]))
        s.when(("expr", ["(", given, ")", "==", ("n", 0)]), lambda: (
            s.say(NO_ROOM), s.op(HERE, ("n", -KURZAK)),
            s.op(DROP, WANTED, ("n", 1), ("var", 137, 33), ("var", 137, 34), ("n", 6), ("n", 0))))

    def agreed():
        s.when(("expr", ["(", MONEY, ">=", PRICE, ")"]), paid, lambda: s.op(SAY, ("n", NARRATES), ("str", TOO_POOR + " ")))
        s.op(SAY, ("n", SPEAKS), MORE)
    s.when(("expr", ["(", ("op", gpl.Op(0, YES_NO, [])), ")", "==", ("n", 1)]), agreed)


def _haggle(s: _Script) -> None:
    """Half the price for a d20 under CHA, as the flask's 20 for 40."""
    def half():
        s.op(SET, ("expr", [PRICE, "/", ("n", 2)]), SET_PRICE)
        s.op(PORTRAIT, ("n", HIS_FACE))
        s.op(NUMBER, ("n", SPEAKS), PRICE)
        s.op(SAY, ("n", SPEAKS), ("str", HAGGLED))
        s.call("deal")
    s.when(("expr", [ACTOR_CHA, ">", ("op", gpl.Op(0, ROLL, [("n", 20)]))]), half, lambda: (
        s.op(PORTRAIT, ("n", HIS_FACE)), s.set(REFUSED, 1), s.say(NOT_HAGGLED)))


def _offer(s: _Script) -> None:
    """His price, and what the party says to it."""
    s.say(COST)
    s.op(NUMBER, ("n", SPEAKS), PRICE)
    s.op(SAY, ("n", SPEAKS), ("str", " ceramic pieces. "))
    _menu(s, ((BUY, lambda: s.call("deal")), (HALF, lambda: _haggle(s)), (NO, lambda: s.say(FINE))))


def _sell(s: _Script) -> None:
    """The kinds, then the materials, then the price."""
    s.sub("deal", lambda: _deal(s))
    s.sub("offer", lambda: _offer(s))

    def chosen(w: Weapon):
        def body():
            s.op(SET, ("n", w.price), SET_PRICE)
            s.op(SET, ("n", -w.object), SET_WANTED)
            s.call("offer")
        return body

    def kind(name: str):
        choice = weapons(name)
        if len(choice) == 1:
            return chosen(choice[0])

        def body():
            words = [MATERIALS[w.material] for w in choice]
            s.say(", ".join([words[0]] + [w.lower() for w in words[1:-1]]) + f" or {words[-1].lower()}?")
            _menu(s, [(f"  {word}.", chosen(w)) for word, w in zip(words, choice)] + [never_mind])
        return body
    never_mind = (NEVER_MIND, lambda: s.say(STOP_WASTING))

    def others():
        s.say(LIKE_WHAT)
        _menu(s, [("  " + text, kind(name)) for text, name in OTHER_KINDS] + [never_mind])
    _menu(s, [("  " + text, kind(name)) for text, name in KINDS] + [(SOMETHING_ELSE, others), never_mind])


ASKS = (Ask(ASK, None, (SHOWN,), WHICH, then=_sell),)


def with_sale(script: bytes, field_types: bytes, original: bytes) -> bytes:
    """SCRIPT (his talk, or the Loader's copy of it so far) with the reply just before his menu's
    last; unchanged if the menu isn't as the game has it. ORIGINAL: the game's script."""
    try:
        return with_asks(script, field_types, FIRST, ASKS, GOODBYE, original)
    except gpl.ScriptError:
        return script


def script_chunks(chunks, field_types: bytes, out: Dict[Tuple[str, int], bytes]) -> Dict[Tuple[str, int], bytes]:
    key = ("GPL ", SCRIPT)
    if key not in chunks:
        return {}
    script = out.get(key, chunks[key])
    changed = with_sale(script, field_types, chunks[key])
    return {key: changed} if changed != script else {}


def object_chunks(chunks, numbers: Dict[int, int]) -> Dict[Tuple[str, int], bytes]:
    """The item objects his script makes the weapons from, where the game has none (NUMBERS: the
    header number by item type)."""
    out = {}
    for _, name in KINDS + OTHER_KINDS:
        for w in weapons(name):
            if ("RDFF", w.object) not in chunks:
                kind, = struct.unpack_from("<H", w.record, game.ITEM_TYPE)
                out["RDFF", w.object] = dataitems.item_object(w.record, numbers.get(kind, 0))
    return out
