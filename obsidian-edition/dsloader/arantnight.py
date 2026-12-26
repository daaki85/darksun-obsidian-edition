"""Arant's guards by night: ten of the twelve in their tents, two on watch (Daaki's, 2026-12-22).

In the game all twelve of Commander Arant's guards (one object, 82) stand at their posts at every hour. With Day
and night on, his camp's master script (area 4) looks at the clock as the party arrives: from 18:00 to 06:00 it takes
the twelve off the map and makes two of them again, on watch near the gladiators with torches (npclights.py); by day
it makes all twelve again where the game has them. They keep their number, so the camp's talk, Arant's call for his
guards and the gladiators' rising work as they are, with whoever is there.

Nobody changes places once the camp has fought (flags 351 and 393, which the game's scripts set), is on the move, or
has lost Arant: so no guard the party killed comes back, and none stands friendly beside an angry commander.
That they are away is one bit of the camp's own quest number, one that neither the game nor scriptfixes.py uses, so
no saved number is spent.
"""
from typing import Dict, Optional, Tuple

from . import areahooks, areastory, gpl, kalzith, nighthunters, worldgear

AREA = 4
GUARD, ARANT = 82, 22  # their objects
SPEARMAN = (74, 68)  # the post of the one the Loader arms, of an object of his own till worldgear.mend_kin sees him
QUEST = 51  # the camp's number, read by its bits alone
AWAY = 4096  # ... and the bit of it that is ours (2048 is a payment due: scriptfixes.SOLD)
BUSY = 32 | 64 | 256 | 512  # its bits for a rising, the lazy guard's scene, Arant leaving and Arant gone
FOUGHT = (351, 393)  # the guards attacked; the gladiators attacked the camp
WON = 138  # the last battle won: the camp is empty
POSTS = ((90, 29), (100, 38), (73, 39), (95, 48), (73, 52), (77, 62), (91, 63), (74, 68), (65, 76), (98, 84),
         (74, 85), (85, 90))  # the twelve's squares, as the game's map has them
WATCH = ((90, 29), (73, 39))  # the two by the gladiators


def _bits(mask: int) -> list:
    return ["(", ("var", 135, QUEST), "&", ("n", mask), ")"]


def _quiet() -> list:
    """The camp as the party first finds it: Arant here, nobody fighting or leaving."""
    test = ["(", *areastory.absent([ARANT]), ")", "==", ("n", 0)]
    out = ["(", *test, ")"]
    for flag in (*FOUGHT, WON):
        out += ["and", "(", ("var", 141, flag), "==", ("n", 0), ")"]
    return [*out, "and", "(", *_bits(BUSY), "==", ("n", 0), ")"]


def _change(script, posts, sign: str, spear: bool) -> None:
    """The guards off the map (all of them: they share the number), made again at POSTS; AWAY set (|) or cleared (^)."""
    for obj in (GUARD, worldgear.ARANT_SPEARMAN) if spear else (GUARD,):
        areastory.command(script, 0x5E, -obj, areastory.OFF_MAP, 99, 99, 0)
    for x, y in posts:
        obj = worldgear.ARANT_SPEARMAN if spear and (x, y) == SPEARMAN else GUARD
        areastory.command(script, 0x25, -obj, 1, x, y, 6, 0)
    areastory.command(script, 0x16, ("expr", ["(", ("var", 135, QUEST), sign, ("n", AWAY), ")"]), ("var", 7, QUEST))


def script_chunks(chunks, out: Optional[Dict[Tuple[str, int], bytes]] = None,
                  night: bool = True, spear: bool = False) -> Dict[Tuple[str, int], bytes]:
    """The camp's master script with the guards kept to their hours, from OUT (the Loader's changes so far) or else
    CHUNKS. With Day and night off (NIGHT) it only brings back the ones a night has sent to their tents. SPEAR: one of
    them has the Double Spear +2, by an object of his own (worldgear.py)."""
    key = ("MAS ", AREA)
    code = (out or {}).get(key, chunks.get(key))
    if code is None:
        return {}
    work = {**{k: v for k, v in chunks.items() if k[0] == "GPLX"}, key: code}
    script = kalzith._Script()
    dark = ["(", *nighthunters.night_test(), ")"]
    day = ["(", *nighthunters.night_test(), "==", ("n", 0), ")"]
    away = ["(", *_bits(AWAY), ">", ("n", 0), ")"]
    here = ["(", *_bits(AWAY), "==", ("n", 0), ")"]
    if night:
        script.when(("expr", [*_quiet(), "and", *here, "and", *dark]), lambda: _change(script, WATCH, "|", spear),
                    lambda: script.when(("expr", [*_quiet(), "and", *away, "and", *day]),
                                        lambda: _change(script, POSTS, "^", spear)))
    else:
        script.when(("expr", [*_quiet(), "and", *away]), lambda: _change(script, POSTS, "^", spear))
    try:
        ops = gpl.decode(code, areahooks.fields(work))
        # First, so that the script then gives those it makes their talk and orders.
        areahooks.insert(work, key, ops, 0, script)
    except (gpl.ScriptError, ValueError):
        return {}
    return {key: work[key]}
