"""Searching Merzol's hay unseen: a thief (or a ranger) may sneak past Merzol, the named gladiator in the slave pens, to it.

The hay's script (137, the game's) asks "Search the haystack?" and, with Merzol (object GUARD) within
NEAR squares of the searcher, has him warn the party off ("Hey -- stay away from that or I'll have to kill
you!") and asks whether to look anyway, which starts a fight; with him further away, the sack of ceramic
pieces is found. In the Loader's copy, the test of Merzol's distance becomes a jump to code after the
script's end (as haystash.py's change): out of a fight, with a sneak in the party (HIDE_NEED above 0), it
rolls hiding in shadows and then moving silently against the game's numbers HIDE_NEED and QUIET_NEED,
keeping each roll in HIDE_ROLL and QUIET_ROLL (0-99: under the need succeeds), and, both succeeding, says
so (WORDS) and sets a local (UNSEEN). Then the game's test again, Merzol near counting only when the
party wasn't unseen, its IF (to the sack's part when not) and back.

The Loader (watch, each pass in the slave pens) writes the needs: the party's best at sneaking (hiding
times moving silently) among those up and about, by the fight rule's chances (stealth.hide_chance,
quiet_chance: a worn cloak and boots, the Elvenkind pair, the kits, a ranger's, the sun on them by the
hour: stealth.sunlit). Seeing a roll in HIDE_ROLL or QUIET_ROLL, it tells it in the dice log and puts
NONE back. Without the Loader running the needs stay 0 (a new game's) and Merzol warns as he did.
"""

import struct
from typing import List, Optional, Tuple

from . import game, gpl, stealth
from .kalzith import _Script, _lines
from .pensasks import LONGEST

SCRIPT = 137
REGION = 0x29  # the slave pens
GUARD, NEAR = 180, 6  # (Merzol's object; the script's own distance test: within 6)
DISTANCE, TEST, IF, GOTO, SET = 0x80, 0x18, 0x3E, 0x64, 0x16
# The game's global numbers the Loader and the script share (none of the game's scripts uses one
# past 136, and the journal keeps 198 and 199: journal.NUMBERS)
HIDE_NEED, QUIET_NEED, HIDE_ROLL, QUIET_ROLL = 190, 191, 192, 193
NONE = -1  # (no roll waiting to be told)
UNSEEN = 9  # the script's local: the party got to the hay unseen (the hay's script uses 0-3)
FIGHTING = ("var", 137, 32)  # 1 in a fight (the script's own test before its "in the middle of a fight")
NARRATION = 98
WORDS = "Keeping to the shadows, you creep to the hay unseen and unheard while Merzol looks away."


def _number(n: int) -> tuple:
    return ("var", 0x87, n)


def _guard_test(ops) -> int:
    """The index of the test of Merzol's distance (followed by its IF), or -1."""
    for i in range(len(ops) - 1):
        op = ops[i]
        if op.code == TEST and ops[i + 1].code == IF and op.args and op.args[0][0] == "expr":
            terms = op.args[0][1]
            near = [t for t in terms if isinstance(t, tuple) and t[0] == "op" and t[1].code == DISTANCE
                    and ("n", -GUARD) in t[1].args]
            if near and ("n", NEAR) in terms and "<" in terms:
                return i
    return -1


def with_sneak(script: bytes, field_types: bytes) -> bytes:
    """The hay's script (the game's, or with haystash's change) with the sneak before Merzol's warning
    (unchanged if it isn't as expected, or done already)."""
    if gpl.encode_expr(("str", _lines(WORDS)[0])) in script:
        return script
    ops = gpl.decode(script, field_types)
    at = _guard_test(ops)
    if at < 0 or at + 2 >= len(ops):
        return script
    test, branch, after = ops[at], ops[at + 1], ops[at + 2]
    near = test.args[0][1]
    s = _Script()
    s.label("sneak")
    s.op(SET, ("n", 0), ("var", 14, UNSEEN))
    roll = ("op", gpl.Op(0, 0x52, [("n", 99)]))

    def unheard():
        s.op(SET, ("n", 1), ("var", 14, UNSEEN))
        for line in _lines(WORDS):
            s.op(0x4F, ("n", NARRATION), ("str", line))

    def hidden():
        s.op(SET, roll, ("var", 7, QUIET_ROLL))
        s.when(("expr", [_number(QUIET_ROLL), "<", _number(QUIET_NEED)]), unheard)

    def sneak():
        s.op(SET, roll, ("var", 7, HIDE_ROLL))
        s.when(("expr", [_number(HIDE_ROLL), "<", _number(HIDE_NEED)]), hidden)
    s.when(("expr", ["(", *near, ")", "and", "(", FIGHTING, "!=", ("n", 1), ")", "and",
                     "(", _number(HIDE_NEED), ">", ("n", 0), ")"]), sneak)
    s.op(TEST, ("expr", ["(", *near, ")", "and", "(", ("var", 0x8E, UNSEEN), "==", ("n", 0), ")"]))
    s.op(branch.code, *branch.args)
    s.op(GOTO, ("n", after.at))
    added = s.bytes(base=len(script), end=False)
    out = bytearray(script) + added
    if len(out) > LONGEST:
        return script
    try:
        gpl.put_jumps(out, script, field_types, [(test.at, s.at["sneak"])])
    except gpl.ScriptError:
        return script
    return bytes(out)


def script_chunks(chunks, field_types: bytes, out=None):
    """The hay's script with the sneak (OUT: the Loader's other changes so far, haystash's among them)."""
    key = ("GPL ", SCRIPT)
    script = (out or {}).get(key, chunks.get(key))
    if script is None:
        return {}
    changed = with_sneak(script, field_types)
    return {key: changed} if changed != script else {}


def best_sneak(gd) -> Optional[Tuple[int, int, str, int, str]]:
    """The party member best at sneaking (hiding times moving silently), up and about: (member, the hiding
    need, why, the moving silently need, its note); None with no thief or ranger."""
    best = None
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if len(rec) <= game.CREATURE_STATUS or struct.unpack_from("<h", rec, 0)[0] <= 0 \
                or rec[game.CREATURE_STATUS] not in game.STATUS_ABLE:
            continue
        try:
            hide = stealth.hide_chance(gd, member, member)
            if hide is None:
                continue
            quiet, note = stealth.quiet_chance(gd, member, hide[2])
            if stealth.night(gd) and quiet < stealth.MOST:  # (Merzol drowsy at night: the user's pick, 2026-12-06)
                quiet, note = min(stealth.MOST, quiet + stealth.DROWSY), f"{note} (+{stealth.DROWSY}, Merzol drowsy at night)"
        except (struct.error, IndexError, ValueError):
            continue
        if best is None or hide[0] * quiet > best[1] * best[3]:
            best = (member, hide[0], hide[1], quiet, note)
    return best


class HaySneak:
    """The Loader's side: the needs written, the rolls told."""

    def __init__(self):
        self.told: Optional[Tuple[int, int, str, int, str]] = None  # (the sneak the needs were last written for)

    def watch(self, gd) -> List[str]:
        if gd.region() != REGION:
            return []
        numbers = game.numbers_pointer(gd)
        if not numbers:
            return []

        def read(n):
            return struct.unpack("<h", gd.guest.read(numbers + 2 * n, 2))[0]

        def write(n, value):
            gd.guest.write(numbers + 2 * n, struct.pack("<h", value))
        out = []
        hide_roll, quiet_roll = read(HIDE_ROLL), read(QUIET_ROLL)
        armed = read(HIDE_NEED) > 0  # (the script rolls only on a positive need: a loaded save's zeros are no rolls, #1124)
        if armed and self.told is not None and (0 <= hide_roll <= 99 or 0 <= quiet_roll <= 99):
            member, hide, why, quiet, note = self.told
            who = gd.creature_name(member)
            if 0 <= hide_roll <= 99:
                out.append(f"{who} sneaks past Merzol to his hay, hiding in shadows: d100 = {hide_roll + 1}, "
                           f"needs {hide} or less ({why}) -> " + ("hidden" if hide_roll < hide else "seen"))
            if 0 <= quiet_roll <= 99:
                out.append(f"  {who} moves silently: d100 = {quiet_roll + 1}, needs {quiet}{note} or less -> "
                           + ("unheard, and searches the hay unseen" if quiet_roll < quiet else "heard"))
        if hide_roll != NONE:
            write(HIDE_ROLL, NONE)
        if quiet_roll != NONE:
            write(QUIET_ROLL, NONE)
        best = best_sneak(gd)
        self.told = best
        write(HIDE_NEED, best[1] if best else 0)
        write(QUIET_NEED, best[3] if best else 0)
        return out
