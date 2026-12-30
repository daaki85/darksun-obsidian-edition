"""Uses for four items of Shattered Lands that no script of the game knows (Daaki's, 2026-12-23).

- The Sword Blank (object 1334, on the floor of the Subterranean Temple): Elliam, the smith of Korbnor's palace, who
  has no idea that his city is dead and that he is a shadow, works it into Shadowseeker (arms.py) and makes it a
  short sword +2. The blank is used up. With no Shadowseeker in the party he asks for a sword and leaves them the blank.
  His script takes the blank and sets FORGED; the dice log's pass (forge) then makes the sword +2 where it is. A script
  can't: its TAKE (5Ch) reads the sword's +2, the spell its box shows, as a count (one of 14 goes, the sword stays),
  and with all 14 taken out of a hand, the wielder kept Detect Invisibility for good.
- A skull (2050, in the slave pens; 2634, in Undermountain, Dagolar's tunnels and the sewers' drains): the Guardian of
  the Tari's Skull Temple puts it beside the Elders, once.
- Degula's Tear (1603, sold by Kel): dropped down Cedrilte's well, which the bandits spoiled with a carcass, it makes
  the water clean. The villagers' talk about the bad water changes with it.
- Kel's Dreaming Eye (1601) is the Old Watcher's, in areas/sl/collapsed-tunnel.json.

The scripts know an item by its picture (its +0), so the two Shadowseekers, which look the same, are told apart by
their price. As pensasks.py does, nothing of the game's scripts moves. What is done once is kept in bits of the
messengers' saved long number that they leave free (messengers.LONG), all 808 flags being taken
(bit 12 there is semyon.PAID).
"""

import struct
from typing import Dict, Sequence, Tuple

from . import areastory, arms, game, gpl, icons, itemgate, messengers, quests, worldgear
from .kalzith import _Script
from .pensasks import FILLER, GIVE_XP, GOTO, LONGEST, NARRATES, PARTY, PORTRAIT, QUEST_SOUND, SOUND, TAKE, Ask, with_asks

BLANK, SKULLS, TEAR = 1334, (2634, 2050), 1603
SWORD_2_VALUE = arms.SWORD_VALUE + worldgear.PLUS_VALUE
SKULL_GIVEN, WELL_CLEAN, WELL_THANKED, FORGED = ((messengers.WORD + 1, bit) for bit in (8, 9, 10, 11))
SKULL_XP, WELL_XP = 500, 1000

ELLIAM_SCRIPT, ELLIAM_FACE = 101, 120  # (object 245)
GUARDIAN_SCRIPT, GUARDIAN_FACE = 121, 10  # (object 61)
WELL_SCRIPT, VILLAGER_SCRIPT = 38, 42
GOODBYE = ("var", 134, 5)
SAY, YES_NO, QUERY, CALL = 0x4F, 0x38, 0x33, 0x13
KIND, VALUE = 72, 7  # an item's fields: its +0; its price

ASK_BLANK = "  Can you use this sword blank?"
GOOD_METAL = "That's good metal! I could work it into a short sword."
NO_SWORD = "I won't waste it on a plain blade, though. Bring me one that shows you hidden things."
GIVE_SWORD = "Give Elliam Shadowseeker and the Sword Blank?"
AT_WORK = "Elliam hammers the blank into Shadowseeker's blade. He lifts the sword to check the edge, sees himself in it and stops."
DONE = "H-here's your sword. I've got work to do."
SUIT_YOURSELF = "Suit yourself. I've got erdlu to feed."

ASK_SKULL = "  We brought you a skull."
GIVE_IT = "Give it to me. Do not drop it!"
SKULL_TURNED = "The Guardian turns the skull over in both hands."
SKULL_TAKEN = "This was never a Tari. It is too big. But we have misjudged the worthy before. It may sit beside the Elders."
ASK_AGAIN = "  Has our skull said anything?"
NOT_A_WORD = "Not one word. The Elders say it is a good listener."

BAD_WATER = "Something dead is rotting at the bottom of the well."
DROP_TEAR = "Drop Degula's Tear into the water?"
CLEANED = "The gem flashes as it falls. Water roars up out of the rock and washes the carcass away!"
GOOD_WATER = "You drink your fill from the well. The water is cold and clean."
HANDHOLDS = "There are handholds carved in the walls of the well shaft. "  # the game's
VILLAGER_BAD = "Don't drink from the well. The water's bad."  # the game's
VILLAGER_THANKS = "The stink's gone from our well! Was that you? I'm going to drink until my belly hurts!"
VILLAGER_GOOD = "The well's running clean. Help yourself."
VILLAGER_GREETING, VILLAGER_LOCALS = 529, (1, 5)  # where the script greets the party; what its menu needs of it


def _has(obj: int, value: int = 0) -> tuple:
    """Whether the party carries an item with the picture of OBJ (and this price)."""
    tests = [(KIND, 4, ("n", -obj))] + ([(VALUE, 4, ("n", value))] if value else [])
    return ("op", gpl.Op(0, QUERY, [("n", PARTY), 77, 80, tests]))


def _is(bit: Tuple[int, int], on: bool = True) -> list:
    return ["(", *areastory.bit_is(*bit, on=on), ")"]


def _yes() -> tuple:
    return ("expr", ["(", ("op", gpl.Op(0, YES_NO, [])), ")", "==", ("n", 1)])


def _take(s: _Script, obj: int) -> None:
    s.op(TAKE, ("n", 1), ("n", -obj), ("n", PARTY), ("n", 9999))


def reward(s: _Script, xp: int) -> None:
    s.say(f"Each party member receives {xp:,} experience points!", NARRATES)
    s.op(SOUND, ("n", QUEST_SOUND))
    s.page()
    s.op(GIVE_XP, ("n", PARTY), ("n", xp))


# (a query's last value runs on to the next bracket: nothing may follow it inside the bracket)
SHADOWSEEKER = 0x10000 - icons.PICTURES["Shadowseeker"]
SWORD_1 = ("expr", ["(", _has(SHADOWSEEKER, arms.SWORD_VALUE), ")"])
ANY_SKULL = ["(", "(", _has(SKULLS[0]), ")", "or", "(", _has(SKULLS[1]), ")", ")"]


def _forge(s: _Script) -> None:
    def work():
        _take(s, BLANK)
        areastory.set_bit(s, *FORGED, True)
        s.page()
        s.say(AT_WORK, NARRATES)
        s.page()
        s.op(PORTRAIT, ("n", ELLIAM_FACE))
        s.say(DONE)

    def offer():
        s.page()
        s.say(GIVE_SWORD, NARRATES)
        s.when(_yes(), work, lambda: (s.op(PORTRAIT, ("n", ELLIAM_FACE)), s.say(SUIT_YOURSELF)))
    s.when(SWORD_1, offer, lambda: s.say(NO_SWORD))


def _shelve(s: _Script) -> None:
    s.when(("expr", ["(", _has(SKULLS[0]), ")"]), lambda: _take(s, SKULLS[0]), lambda: _take(s, SKULLS[1]))
    areastory.set_bit(s, *SKULL_GIVEN, True)
    s.page()
    s.say(SKULL_TURNED, NARRATES)
    s.page()
    reward(s, SKULL_XP)
    s.op(PORTRAIT, ("n", GUARDIAN_FACE))
    s.say(SKULL_TAKEN)


ELLIAM_ASKS = (Ask(ASK_BLANK, None, (("expr", ["(", _has(BLANK), ")"]),), GOOD_METAL, then=_forge),)
GUARDIAN_ASKS = (
    Ask(ASK_SKULL, None, (("expr", [*_is(SKULL_GIVEN, False), "and", *ANY_SKULL]),), GIVE_IT, then=_shelve),
    Ask(ASK_AGAIN, None, (("expr", _is(SKULL_GIVEN)),), NOT_A_WORD),
)


def _before(script: bytes, field_types: bytes, original: bytes, found, body, count: int = 1) -> bytes:
    """SCRIPT with COUNT of the game's commands, from the first that FOUND knows, put after its end, and BODY (given
    the script being made, and what does the game's commands) in their place; unchanged if they aren't the game's."""
    ops = gpl.decode(original, field_types)
    i = next((i for i, o in enumerate(ops) if found(o)), None)
    if i is None or i + count >= len(ops):  # (none after them: not the game's script)
        return script
    start, end = ops[i].at, ops[i + count].at
    if script[start:end] != original[start:end]:
        return script
    s = _Script()
    s.label("ours")
    body(s, lambda: [s.op(o.code, *o.args) for o in ops[i:i + count]])
    s.op(GOTO, ("n", end))
    out = bytearray(script) + s.bytes(base=len(script), end=False)
    if len(out) > LONGEST:
        return script
    jump = gpl.encode_op((GOTO, [("n", s.at["ours"])]))
    out[start:end] = jump + bytes([FILLER]) * (end - start - len(jump))
    return bytes(out)


def _says(line: str):
    return lambda op: op.code == SAY and op.args[1:] == [("str", line)]


def _well(s: _Script, stock) -> None:
    def drop():
        s.say(BAD_WATER)
        s.say(DROP_TEAR)

        def cleaned():
            _take(s, TEAR)
            areastory.set_bit(s, *WELL_CLEAN, True)
            s.clear()
            s.say(CLEANED)
            s.page()
            reward(s, WELL_XP)
        s.when(_yes(), cleaned)
        s.clear()
    s.when(("expr", [*_is(WELL_CLEAN, False), "and", "(", _has(TEAR), ")"]), drop)
    s.when(("expr", _is(WELL_CLEAN)), lambda: s.say(GOOD_WATER))
    stock()


def _villager(s: _Script, stock) -> None:
    """One of a villager's greetings, and the local that lets the party ask what is wrong with the water."""
    s.when(("expr", _is(WELL_CLEAN)), lambda: s.say(VILLAGER_GOOD), stock)


def _thanks(s: _Script, stock) -> None:
    """The first villager the party talks to after the well is clean, whatever else has happened there."""
    def thanked():
        areastory.set_bit(s, *WELL_THANKED, True)
        s.say(VILLAGER_THANKS)
        for local in VILLAGER_LOCALS:
            s.set(local, 1)
    s.when(("expr", [*_is(WELL_CLEAN), "and", *_is(WELL_THANKED, False)]), thanked, stock)


def with_villagers(script: bytes, field_types: bytes, original: bytes) -> bytes:
    script = _before(script, field_types, original, _says(VILLAGER_BAD), _villager, 2)
    return _before(script, field_types, original,
                   lambda op: op.code == CALL and op.args == [("n", VILLAGER_GREETING)], _thanks)


def with_menu(script: bytes, field_types: bytes, original: bytes, first: str, asks: Sequence[Ask],
              holding: str = "") -> bytes:
    try:
        return with_asks(script, field_types, first, asks, GOODBYE, original, holding)
    except gpl.ScriptError:
        return script


def script_chunks(chunks, field_types: bytes, out: Dict[Tuple[str, int], bytes], arms_on: bool) -> Dict[Tuple[str, int], bytes]:
    parts = [(GUARDIAN_SCRIPT, lambda new, old: with_menu(new, field_types, old, "  What is this Skull Temple for?", GUARDIAN_ASKS)),
             (WELL_SCRIPT, lambda new, old: _before(new, field_types, old, _says(HANDHOLDS), _well)),
             (VILLAGER_SCRIPT, lambda new, old: with_villagers(new, field_types, old))]
    if arms_on:  # (no Shadowseeker otherwise)
        parts.append((ELLIAM_SCRIPT, lambda new, old: with_menu(new, field_types, old, "<name>", ELLIAM_ASKS, "  What do you do?")))
    made = {}
    for number, change in parts:
        key = ("GPL ", number)
        if key in chunks:
            script = out.get(key, chunks[key])
            changed = change(script, chunks[key])
            if changed != script:
                made[key] = changed
    return made


def forged(gd) -> bool:
    """Whether Elliam has worked on the sword, in the game GD (its scripts' numbers read live)."""
    longs = game.longs_pointer(gd)
    if not longs:
        return False
    word, bit = FORGED
    return bool(struct.unpack("<H", gd.guest.read(longs + 2 * (word - quests.NUMBER_COUNT), 2))[0] >> bit & 1)


def is_first_sword(item: bytes) -> bool:
    """Whether item record ITEM is Shadowseeker as Kurzak had it, +1."""
    return (len(item) >= game.ITEM_SIZE and struct.unpack_from("<H", item, game.ITEM_TYPE)[0] == game.SHORT_SWORD_TYPE
            and struct.unpack_from("<H", item, game.ITEM_NAME)[0] == arms.SWORD_NAME and item[game.ITEM_PLUS] == 1)


def forge(gd) -> None:
    """The party's Shadowseeker made +2 and priced so once Elliam has worked on it, in its owner's hand or pack."""
    if not forged(gd):
        return
    swords = lambda: [i.index for i in gd.party_items() if is_first_sword(i.record)]
    if not swords():
        return
    itemgate.hold(gd)  # (no record changes hands between the read and the write; the pass's step lets go)
    items = game.table_pointer(gd.guest, gd.ds, game.ITEMS_PTR)
    for index in swords():
        at = items + index * game.ITEM_SIZE
        gd.guest.write(at + arms.ITEM_VALUE, struct.pack("<H", SWORD_2_VALUE))
        gd.guest.write(at + game.ITEM_PLUS, b"\x02")
