"""A human's old class rests after a change of class (DUAL), in both games.

The games ask one routine for a member's level in a class (SL 5D504h, the sequel's 61CACh: the first of the sheet's three
places with that class, its level; 0 without it, a psionicist's 1). Their class flags, attacks, saves and spells leave out
a human's old class until the new one's level passes it, but this routine gave its level all the same: a former thief
opened locks and found traps as well as ever, a former psionicist's powers worked at the old level, a former druid had
+2 on saves against fire and lightning, a former priest healed the party at a rest, and so on. Both manuals: the old
class's abilities are lost until then. So the routine now gives a resting class as one the member hasn't got
(game.class_level is the same rule; Daaki's choice, 2026-12-30)."""

from . import game

START = {False: 0x5D504, True: 0x61CAC}  # (the routine, by game: True the sequel)

# From the sheet in ES:BX, instead of the loop's class test. The two words the overlay loader writes (+44h) and
# the sheet's size the sequel's sheets need (+5Bh) stay where they are, jumped over.
_FIND = "8a4608 31f6 263840{classes} 740b 46 83fe03 72f4 eb2f"  # the class [bp+8] looked for in places 0-2 (SI), else the way out
_AWAKE = ("268a40{levels}"              # mov al,es:[bx+si+LEVELS]
          "26807f{race}01 752d"         # not a human: that level
          "09f6 7429 eb06")             # the class it has now (place 0): that level
_PASSED = "263a47{levels} 721b eb0d"    # below the new class's level: that level; else as without the class
_WAS_FIND = "03d8 268a47{classes} 3a4608 7530 8ac1 98 8bde 6bdb03"
_WAS_AWAKE = "8ec2 268b97{number}0c 6bd2{creature} c41e{creatures} 03da 26"
_WAS_PASSED = "c41e{sheets} 03da 03d8"
_BYTES = {False: dict(classes="21", levels="24", race="18", number="37", creature="3a", creatures="6516", sheets="6116"),
          True: dict(classes="1b", levels="1e", race="12", number="34", creature="31", creatures="c919", sheets="c519")}


def patches(wake: bool) -> tuple:
    """The two games' patches (WAKE: the sequel's)."""
    from .gamepatch import Patch
    start, words = START[wake], _BYTES[wake]
    code = lambda text: bytes.fromhex(text.format(**words))
    return tuple(Patch(name, start + at, code(was), code(new)) for name, at, was, new in (
        ("old_class_find", 0x31, _WAS_FIND, _FIND),
        ("old_class_awake", 0x47, _WAS_AWAKE, _AWAKE),
        ("old_class_passed", 0x5E, _WAS_PASSED, _PASSED)))


def level(sheet: bytes, cls: int) -> int:
    """The level a character has in class CLS now: 0 without it, or while a human's old class rests."""
    if len(sheet) < game.SHEET_SIZE:
        return 0
    from . import specialize
    return next((n for c, n in specialize.active_classes(sheet) if c == cls), 0)
