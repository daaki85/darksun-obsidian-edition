"""Hunters after dark: Shattered Lands' wandering foes by the hour (script 98, which every
wilderness map's master script calls as the party arrives).

The script, as the game has it: the map's master script puts the chance in number 77, and script
98 rolls 0-99 under it. A hit draws one or two groups (0-999 each, 0-666 for the first after the
last battle) from the map's list of nine creatures; under 50 is the rarest, one creature alone,
which in regions 2, 4, 5, 7 and 8 is the Rampager. It never looks at the hour.

With Day and night on, the Loader's copy reads the game's clock there (18:00 to 06:00 is night):

- At night the chance is doubled. The game's own number 77 is doubled, which the script clears
  once it has rolled, so nothing is kept in a save.
- The Rampager (AD&D's so-ut, which "only attacks at night": Terrors of the Desert, So-ut) comes
  only at night. By day its draw is made again among the other creatures of the list; at night
  another draw turns into one TURNED in 1,000 times, so that it is 15% of the draws, not 5%
  (after the last battle, whose first draw is 0-666: about 17% of that draw, not 7%).

The Rampagers a story places are not this script's, and stay. Wake of the Ravager has no such
script: its foes are each map's own.
"""

from typing import Dict, Optional, Tuple

from . import game, gpl, stealth

SCRIPT = 98
RAMPAGER = 171  # its object
CHANCE = 77  # the game number each map's master script puts the chance in
RARE_CREATURE = 62  # ... and the one the map's rarest creature is in
RARE = 50  # a draw under this is the rarest creature
TURNED = 105  # in 1,000 of the other draws at night
REDRAW = 616  # by day the Rampager's draw is RARE + 0-616: inside both of the script's ranges

ROLL, ROLLED = 0x1, 0xE  # the roll under the chance, and what follows a hit
PICK, PICKED = 0x359, 0x362  # the draw's nine creatures: the test for the rarest, and what follows it

ROLL_CODE = bytes.fromhex("18e28c528f63e1da874d")  # if (random 0-99) < number 77
PICK_CODE = bytes.fromhex("188200da8f32")  # if the draw < 50

SET, IF, ELSE_TO, ENDIF, GOTO, RANDOM, CREATURE = 0x16, 0x18, 0x3E, 0x67, 0x64, 0x52, 0x1E
CLOCK = ("var", 137, 41)  # the game's clock: seconds, 0 at game.CLOCK_START on day 1
DRAW = ("var", 130, 0)


def _random(most: int) -> tuple:
    return ("op", gpl.Op(0, RANDOM, [("n", most)]))


def _hour_past_dusk() -> list:
    """The hours since the last 18:00, 0-23, in the scripts' own arithmetic (it has no remainder)."""
    since = ["(", "(", CLOCK, "/", ("n", 3600), ")", "+",
             ("n", 24 + game.CLOCK_START // 3600 - stealth.NIGHT_FROM), ")"]
    return ["(", *since, "-", "(", "(", *since, "/", ("n", 24), ")", "*", ("n", 24), ")", ")"]


def night_test() -> list:
    """The scripts' test for the hours of night (18:00 to 06:00)."""
    return [*_hour_past_dusk(), "<", ("n", (stealth.NIGHT_UNTIL - stealth.NIGHT_FROM) % 24)]


def _when(at: int, test: list, body: bytes) -> bytes:
    """BODY run only if TEST, for code that starts at AT."""
    head = gpl.encode_op((IF, [("expr", test)]))
    skip = len(gpl.encode_op((ELSE_TO, [("n", at)])))
    end = at + len(head) + skip + len(body)
    return head + gpl.encode_op((ELSE_TO, [("n", end)])) + body + bytes((ENDIF,))


def _set(value, destination) -> bytes:
    return gpl.encode_op((SET, [value, destination]))


def with_night(script: bytes, field_types: bytes = b"") -> bytes:
    """Script 98 (the game's) with the hour read; unchanged if it isn't as expected, or done already."""
    from .pensasks import LONGEST  # (the longest script the Loader writes)
    try:
        ops = {op.at: op for op in gpl.decode(script, field_types)}
    except gpl.ScriptError:
        return script
    for at, code, after in ((ROLL, ROLL_CODE, ROLLED), (PICK, PICK_CODE, PICKED)):
        if script[at:at + len(code)] != code or at + len(code) not in ops \
                or ops[at + len(code)].code != ELSE_TO or after not in ops:
            return script
    out = bytearray(script)

    def detour(at: int, first: bytes) -> None:
        out.extend(first + script[at:back[at]] + gpl.encode_op((GOTO, [("n", back[at])])))

    back = {ROLL: ROLLED, PICK: PICKED}
    starts = {ROLL: len(out)}
    detour(ROLL, _when(len(out), night_test(), _set(("expr", [("var", 135, CHANCE), "*", ("n", 2)]), ("var", 7, CHANCE))))
    starts[PICK] = len(out)
    code = bytearray()
    rampager = ["(", ("var", 135, RARE_CREATURE), "==", "(", ("op", gpl.Op(0, CREATURE, [("n", -RAMPAGER)])), ")", ")"]
    rare = ["(", DRAW, "<", ("n", RARE), ")"]
    here = len(out)
    code += _when(here, [*rampager, "and", *rare, "and", "(", *_hour_past_dusk(), ">=",
                         ("n", (stealth.NIGHT_UNTIL - stealth.NIGHT_FROM) % 24), ")"],
                  _set(("expr", ["(", _random(REDRAW), ")", "+", ("n", RARE)]), ("var", 2, 0)))
    code += _when(here + len(code), [*rampager, "and", "(", "(", _random(999), ")", "<", ("n", TURNED), ")", "and", "(",
                                     *night_test(), ")"], _set(("n", 0), ("var", 2, 0)))
    detour(PICK, bytes(code))
    if len(out) > LONGEST:
        return script
    # (each jump goes over the test, and the test's own "else go to" after it is never run)
    gpl.put_jumps(out, script, field_types, tuple(starts.items()))
    return bytes(out)


def script_chunks(chunks, field_types: bytes = b"",
                  out: Optional[Dict[Tuple[str, int], bytes]] = None) -> Dict[Tuple[str, int], bytes]:
    """Script 98 with the hour read, from OUT (the Loader's changes so far) or else CHUNKS."""
    key = ("GPL ", SCRIPT)
    code = (out or {}).get(key, chunks.get(key))
    if code is None:
        return {}
    changed = with_night(code, field_types)
    return {key: changed} if changed != code else {}
