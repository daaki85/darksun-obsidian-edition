"""Dinos and the Trustee asked about Celgor and Semyon.

Both of the game's people answer questions about the others in the pens from a menu ("What do you
know about Gilal?", "What can you tell me about Dinos?"); with the Loader, the same menus also ask
about Celgor once the Loader has found him in the pens (kalzith.py, celgor.py), and about Semyon while he
is in his pen (semyon.py). As the game's own, a question isn't shown again once answered in that
talk.

Nothing of the game's scripts moves (their jumps go to fixed offsets): two of their commands
become jumps (64h) to code put after the script's end. The one starting the menu's part, which
clears the menu's local, goes to a piece doing that, then setting the questions' flags, and
jumping back; the menu itself goes to a copy of it (the game's own bytes) with the new questions
after its last about someone, followed by a jump on to what comes after the game's menu. The
answers are subroutines, as the game's are.

The Trustee's script is then longer than the game's buffer for scripts allows (10000 bytes,
less some): the Loader's copy of the game has a bigger one (gamepatch.SCRIPT_BUFFER).
"""

import random
import struct
from typing import Callable, Dict, List, NamedTuple, Optional, Sequence, Tuple, Union

from . import celgor, fasttalk, game, gamepatch, gpl, kalzith, pickpocket, semyon, vulture
from .kalzith import _Script

GOTO, MENU, SET, TEST, SKIP_UNLESS, CALL = 0x64, 0x48, 0x16, 0x18, 0x63, 0x14
WHERE = 0x80  # (the person talking, an object): 999 when the object isn't on the map (only for
# the game's objects, below 520: the pens' defiler's, 1000, is never found, so his question waits on the
# flag the Loader sets once it has found him in the pens and given him his scrolls)
GONE = 999
LOCAL, SET_LOCAL, FLAG = 0x8E, 14, 0x8D
# The longest script the buffer runs: in the game's, of 10000 bytes, one of 9800 ran and one of
# 10000 didn't; so as much less again, to be safe
LONGEST = gamepatch.SCRIPT_BUFFER - 400


def _is(flag: int, value: int = 1) -> list:
    return ["(", ("var", FLAG, flag), "==", ("n", value), ")"]


def _here(obj: int) -> list:
    return ["(", "(", ("op", (WHERE, [kalzith.ACTOR, ("n", -obj)])), ")", "<", ("n", GONE), ")"]


def _all(*parts: list) -> tuple:
    out = list(parts[0])
    for part in parts[1:]:
        out += ["and"] + part
    return ("expr", out)


# Who is known, alive or dead. The pens' defiler, Celgor: once he won the arena's opening show
# (celgor.py: the game's number RESULT at GONE) and the Loader has found him in the pens (STOCKED),
# dead by its flag (kalzith.DIED: the game's 80h can't see him). Semyon: once he has been in his
# pen (PLACED), alive while there and not marked dead, dead by the Loader's flag (semyon.DIED).
# (Kalzith, the pens' defiler before Celgor, is asked about no more: Daaki's, 2026-12-15. Celgor's
# questions have the flags Kalzith's had, 766, 768 and 773: each shown only until it's answered in that
# talk, as the game's own questions and Semyon's are, #950.)
# Dead in the show itself (RESULT at LOST_GONE once the pens' master script has run), he is asked about as well:
# the Announcer names him to the party before the fight (Daaki's, 2026-12-27). Not at OLD_GONE, a show no Loader
# watched: he may have won it.
def _show(result: int) -> list:
    return ["(", ("var", 0x87, celgor.RESULT), "==", ("n", result), ")"]


_WON = _show(celgor.GONE)
CELGOR_LOST = _all(_show(celgor.LOST_GONE))
CELGOR_KNOWN = _all(_is(kalzith.STOCKED), _WON)
CELGOR_ALIVE = _all(_is(kalzith.STOCKED), _is(kalzith.DIED, 0), _WON)
CELGOR_DEAD = _all(_is(kalzith.STOCKED), _is(kalzith.DIED), _WON)
SEMYON_ALIVE = _all(_is(semyon.PLACED), _is(semyon.DIED, 0), _here(semyon.SEMYON))
SEMYON_DEAD = _all(_is(semyon.PLACED), _is(semyon.DIED))


class Ask(NamedTuple):
    text: str  # the question (as the game's: two spaces first)
    flag: Optional[int]  # the Loader's flag showing it (set as the menu's part starts); None:
    shown: tuple  # (values) shown when any of them is true (with no flag: the one, tested as
    # the menu is shown)
    answer: str
    instead: Tuple[Tuple[tuple, str], ...] = ()  # (a value, the answer when it is true) in ANSWER's place, the
    # first true one's (as Dinos does for the dead)
    then: Optional[Callable[[_Script], None]] = None  # what comes of it, after the answer


# The cooked vulture (vulture.py): the party asks Dinos about it while one of them carries it (the
# game's 33h test, as the campfire's script asks about the plucked one). He takes it (5Ch, as the
# campfire takes the plucked one), and they eat together: the Loader's flag MEAL, on which it
# gives each a full rest, and the XP as the game's quests give theirs in the middle of a talk (the
# Tari's, script 125: the words, the quest's sound, then 21h). Not the game's routine for it
# (script 74 at 135): that one ends in its narration window (2Ah), and Dinos's menu
# came back after it with only "Goodbye." and a stray "Goodbye." with no portrait.
PARTY, TAKE, GIVE_XP, SOUND, QUEST_SOUND = 32766, 0x5C, 0x21, 0x5D, 53
NARRATION = 0x2A  # (the narration's box, with no portrait)
NARRATES = 98  # (the window's narration lines, as the game's XP words)
PORTRAIT, DINOS_PORTRAIT = 0x54, 117  # (the talk's portrait: Dinos's, as script 139 sets it)
AFTER_MEAL = "Now that's a meal. Anything else on your mind?"
CARRIED = ("op", (0x33, [("n", PARTY), 77, 80, [(72, 4, ("n", -vulture.COOKED))]]))


def reward(s: _Script, xp: int) -> None:
    """XP to each of the party in the middle of a talk, as the game's quests give theirs (the Tari's, script 125): in
    the narration's own box, with nobody's portrait (Daaki, 2026-12-30: the words aren't the speaker's), the quest's
    sound, then the experience. The speaker's portrait is set again before he goes on."""
    s.op(NARRATION)
    s.say(f"Each party member receives {xp:,} experience points!", NARRATES)
    s.op(SOUND, ("n", QUEST_SOUND))
    s.page()
    s.op(GIVE_XP, ("n", PARTY), ("n", xp))


def _meal(s: _Script) -> None:
    s.op(TAKE, ("n", 1), ("n", -vulture.COOKED), ("n", PARTY), ("n", 9999))
    s.flag(vulture.MEAL, 1)
    s.page()
    reward(s, vulture.XP_REWARD)
    # (the XP's narration takes the talk's upper box, his portrait and words, away, and his menu
    # came back without it: his portrait again, as his script sets it as a talk starts, and a word)
    s.op(PORTRAIT, ("n", DINOS_PORTRAIT))
    s.say(AFTER_MEAL)


# As the game's people do for the dead: the Trustee asks "What was X like?" instead, Dinos keeps
# the question and answers otherwise.
DINOS_SCRIPT, TRUSTEE_SCRIPT = 139, 146
DINOS_ASKS = (
    Ask("  What do you know about Celgor?", 766, (CELGOR_KNOWN, CELGOR_LOST),
        "The defiler who killed the rampager? The whole arena's still talking about it. They put "
        "him back in the middle pens. He's polite enough to me, and grateful for the scraps I "
        "save him. Don't let the guards hear you asking about him.",
        ((CELGOR_LOST,
          "The guards came back laughing, so I knew he was dead. He'd asked me for something hot the "
          "night before. I saved him a bowl of the templar's stew, and it came back licked clean."),
         (CELGOR_DEAD,
          "You know what happened to him better than I do. He beat a rampager, and it still came to "
          "that. He was polite enough to me, defiler or not."))),
    Ask("  What do you know about Semyon?", 767, (SEMYON_ALIVE, SEMYON_DEAD),
        "Semyon? The templars had him tied out in the arena for a while. Word is he was asking too "
        "many questions about the Veiled Alliance. He's back in his pen now and keeps his head "
        "down. Smart man.",
        ((SEMYON_DEAD,
          "Semyon? Dead, from what I hear. Asking too many questions about the Veiled Alliance will "
          "do that."),)),
)
VULTURE = Ask("  We cooked the vulture from the arena.", None, (CARRIED,), vulture.MEAL_TEXT, then=_meal)
TRUSTEE_ASKS = (
    Ask("  What can you tell me about Celgor?", 768, (CELGOR_ALIVE,),
        "Keep clear of that one. A defiler, and he killed a rampager. Mind you, he never gave me "
        "any trouble."),
    Ask("  What was Celgor like?", 773, (CELGOR_DEAD, CELGOR_LOST),
        "He beat a rampager and died anyway.",
        ((CELGOR_LOST,
          "He was a gladiator once, same as me, before he took up defiling. A quiet one. Yes, a quiet "
          "one. I'd swept his cell before the crowd was done cheering."),)),
    Ask("  What can you tell me about Semyon?", 769, (SEMYON_ALIVE,),
        "Semyon? The templars tied him out in the arena for asking after the Veiled Alliance. "
        "He's back in his pen now. Mouthy. If he talks to you about rebels, you didn't hear it "
        "from me."),
    Ask("  What was Semyon like?", 774, (SEMYON_DEAD,),
        "Mouthy. Always asking after the Veiled Alliance. That kind of talk gets a man killed in "
        "here."),
)
QUESTION = "  What"  # (the new questions go after the menu's last asking about someone: before
# Dinos's "Let's change the subject.", the Trustee's "How can I get to Dinos?", and "Goodbye.")
# (the script, its menu's first question, the questions added)
MENUS = ((DINOS_SCRIPT, "  What do you know about Gilal?", DINOS_ASKS, None),
         (TRUSTEE_SCRIPT, "  What can you tell me about Dinos?", TRUSTEE_ASKS, None),
         # Dinos's first menu ("I'm <name>", "Why are you in here?", ... "Goodbye."): the vulture,
         # just before "Goodbye."
         (DINOS_SCRIPT, "<name>", (VULTURE,), "Goodbye."))


def _answer(s: _Script, ask: Ask) -> None:
    def answer(instead) -> None:
        if instead:
            (shown, text), *rest = instead
            s.when(shown, lambda: s.say(text), lambda: answer(rest))
        else:
            s.say(ask.answer)
    answer(ask.instead)
    if ask.then:
        ask.then(s)


def _answer_sub(s: _Script, name: str, ask: Ask) -> None:
    """In S, the subroutine NAME: ASK's answer, its question then gone from the menu."""
    s.sub(name, lambda: (_answer(s, ask), ask.flag is not None and s.flag(ask.flag, 0)))


def _in_old_menu(asks: Sequence[Ask], at: int, end: int) -> Tuple[Dict[str, int], bytes]:
    """Those of ASKS' answers that fit between AT and END: (each question's place, their bytes)."""
    places: Dict[str, int] = {}
    out = b""
    for ask in asks:
        s = _Script()
        _answer_sub(s, "reply", ask)
        code = s.bytes(base=at + len(out), end=False)
        if at + len(out) + len(code) <= end:
            places[ask.text] = at + len(out)
            out += code
    return places, out


def with_asks(script: bytes, field_types: bytes, first: str, asks: Sequence[Ask],
              before: Union[str, tuple, None] = None, original: Optional[bytes] = None, holding: str = "",
              reuse: bool = False) -> bytes:
    """SCRIPT with ASKS in its menu whose first question is FIRST (and which has the reply HOLDING, where the script
    has two that start alike), once; unchanged without it:
    after its last question about someone, or just before the reply BEFORE (its words, or the
    variable holding them). ORIGINAL: the game's
    script SCRIPT was made from by an earlier call (its commands are where they were, but the
    jumps put over two of them don't decode as a whole), to find the menu in. REUSE: the answers that fit
    go where the game's menu was, after the jump put over it, for a script with little room left."""
    if gpl.encode_expr(("str", asks[0].text)) in script:
        return script
    original = original or script
    ops = gpl.decode(original, field_types)
    m = next((i for i, o in enumerate(ops) if o.code == MENU and o.args[0]["replies"]
              and o.args[0]["replies"][0]["text"] == ("str", first)
              and (not holding or any(r["text"] == ("str", holding) for r in o.args[0]["replies"]))), None)
    if m is None or m < 2 or ops[m - 1].code != SKIP_UNLESS or ops[m - 2].code != TEST:
        return script
    test = ops[m - 2].args[0]  # (the menu's loop: while its local is 0)
    if not (test[0] == "expr" and len(test[1]) == 3 and test[1][0][:2] == ("var", LOCAL)):
        return script
    loop = test[1][0][2]
    flagged = [ask for ask in asks if ask.flag is not None]
    start = next((i for i in range(m - 1, -1, -1) if ops[i].code == SET
                  and ops[i].args == [("n", 0), ("var", SET_LOCAL, loop)]), None)
    if (flagged and start is None) or m + 1 >= len(ops):
        return script  # (the questions' flags need the menu's part's start to be set at)
    menu_op = ops[m]
    menu = menu_op.args[0]
    if script[menu_op.at:ops[m + 1].at] != gpl.encode_op(menu_op):
        return script  # (the copy must be the game's bytes, not an earlier call's jump)
    s = _Script()
    jumps = []
    if flagged:
        start_op = ops[start]
        if script[start_op.at:ops[start + 1].at] != original[start_op.at:ops[start + 1].at]:
            return script
        s.label("start")
        s.op(SET, *start_op.args)
        for ask in flagged:
            s.flag(ask.flag, 0)
            for shown in ask.shown:
                s.when(shown, lambda ask=ask: s.flag(ask.flag, 1))
        s.op(GOTO, ("n", ops[start + 1].at))
        jumps.append((start_op.at, "start"))
    replies = list(menu["replies"])
    if before is None:
        at = 1 + max(i for i, r in enumerate(replies)
                     if r["text"][0] == "str" and str(r["text"][1]).startswith(QUESTION))
    else:
        last = ("str", before) if isinstance(before, str) else before
        at = next((i for i, r in enumerate(replies) if r["text"] == last), None)
        if at is None:
            return script
    room = menu_op.at + len(gpl.encode_op((GOTO, [("n", 0)])))  # (what the jump leaves of the game's menu)
    places, moved = _in_old_menu(asks, room, ops[m + 1].at) if reuse else ({}, b"")
    for ask in asks:
        if ask.text in places:
            goto = ("n", places[ask.text])
        else:
            name = s._new("reply")
            _answer_sub(s, name, ask)
            goto = ("label", name)
        shown = ("var", FLAG, ask.flag) if ask.flag is not None else ask.shown[0]
        replies.insert(at, {"text": ("str", ask.text), "goto": goto,
                            "if": shown, "before": [], "after": []})
        at += 1
    s.label("menu")
    s.op(MENU, dict(menu, replies=replies))
    s.op(GOTO, ("n", ops[m + 1].at))
    added = s.bytes(base=len(script), end=False)

    out = bytearray(script) + added
    if len(out) > LONGEST:
        return script
    gpl.put_jumps(out, script, field_types,
                  [(where, s.at[label]) for where, label in jumps] + [(menu_op.at, s.at["menu"])])
    out[room:room + len(moved)] = moved
    return bytes(out)


# The Trustee is busy (the game's flag BUSY: "I'd love to talk more, but I have to get back to
# work") from a talk until his rounds of the pens (script 8, his walk from corner to corner) come
# back to their first corner, which clears it. Rounds that stop (he can't reach his next corner)
# leave him busy for good, his talk and his key with it. With the Loader he says it once and is
# free to talk the next time: the line jumps to a piece clearing BUSY, starting his rounds again
# (as the game's script 147 does when he opens a door: stopped rounds walk on), then saying it.
BUSY = 51


def busy_once(script: bytes, field_types: bytes, original: Optional[bytes] = None) -> bytes:
    """SCRIPT (the Trustee's) with his busy line clearing BUSY; unchanged if it isn't there as
    the game has it (or already done). ORIGINAL: the game's script, as for with_asks."""
    original = original or script
    ops = gpl.decode(original, field_types)
    busy = ("expr", [("var", FLAG, BUSY), "==", ("n", 1)])
    i = next((i for i, o in enumerate(ops[:-3]) if o.code == TEST and o.args[0] == busy
              and ops[i + 1].code == 0x3E and ops[i + 2].code == 0x4F), None)
    if i is None:
        return script
    line, after = ops[i + 2], ops[i + 3]
    if script[line.at:after.at] != original[line.at:after.at]:
        return script  # (done, or something else put over it)
    s = _Script()
    s.label("busy")
    s.flag(BUSY, 0)
    s.op(CALL, ("n", ROUNDS_AT), ("n", ROUNDS_SCRIPT))  # (his rounds going again: rounds_pauses)
    s.op(GOTO, ("n", after.at))
    added = bytearray(s.bytes(base=len(script), end=False))
    at = len(script) + len(added) - len(gpl.encode_op((GOTO, [("n", after.at)])))
    added[at - len(script):at - len(script)] = original[line.at:after.at]  # (the line, then on)
    out = bytearray(script) + added
    if len(out) > LONGEST:
        return script
    gpl.put_jumps(out, original, field_types, [(line.at, len(script))])
    return bytes(out)


# What keeps his rounds from coming back: a key picked from his pocket by a thief with no room
# for it is dropped at his feet (his talk, script 146), and after each step of his rounds he looks
# for it lying within 9 squares (the key stolen: KEY_STOLEN), says "There it is!" and makes for it
# (8 at 4299), but doesn't pick it up: drawn back to it after every step, he never gets round. The
# Loader's copy has him leave it there (the party can pick it up): the test asks for a value the
# flag never has.
ROUNDS_SCRIPT, KEY_STOLEN, KEY, NEVER = 8, 55, -30032, 2
ROUNDS_AT = 3767  # (where his rounds start: the pens' master script, 41, has him walk on from it)


def no_key_chase(script: bytes, field_types: bytes) -> bytes:
    """The Trustee's rounds (script 8) without his walk to his dropped key; unchanged if the test
    isn't there as the game has it."""
    ops = gpl.decode(script, field_types)
    stolen = ("expr", ["(", ("var", FLAG, KEY_STOLEN), "==", ("n", 1), ")"])
    for i, o in enumerate(ops[:-2]):
        if o.code == TEST and o.args[0] == stolen and ops[i + 1].code == 0x3E and ops[i + 2].code == TEST \
                and ("n", KEY) in ops[i + 2].args[0][1].args:
            never = gpl.encode_op((TEST, [("expr", ["(", ("var", FLAG, KEY_STOLEN), "==", ("n", NEVER), ")"])]))
            if len(never) != ops[i + 1].at - o.at:
                return script
            return script[:o.at] + never + script[ops[i + 1].at:]
    return script


# His rounds pick their corner by their step (word variable 20, 0 to 5): steps 0, 2, 3 and 4 name a
# corner, but 1 and 5 none (a pause: he stays at the corner he has, its x and y still in the
# script's word variables 2 and 3). Those are every script's: one run between (the door's, 147;
# Kurzak's, 141; the escape's, 137) leaves other numbers there, and he walks for a square that
# isn't there (one save: x -4943). He never gets there, so his rounds, which go on only when he
# arrives, stop: he stands, busy for good. The game's steps never reach 6 and 7 (past 5 is 0), so
# in the Loader's copy their cases are 1's and 5's: the corner before each (0's, and 4's).
STEP, CASE, CORNER = ("var", 0x87, 20), 0x27, (("var", 2, 2), ("var", 2, 3))
PAUSES = ((1, 6, 0), (5, 7, 4))  # (step, the case it takes over, the step whose corner it keeps)
FILLER = 0x67  # (what is left of the case's first command, never reached)


def rounds_pauses(script: bytes, field_types: bytes, original: Optional[bytes] = None) -> bytes:
    """SCRIPT (the Trustee's rounds) with steps 1 and 5 going to a corner of their own; unchanged
    if they aren't as the game has them (or done already). ORIGINAL: the game's script."""
    original = original or script
    ops = gpl.decode(original, field_types)
    at = {o.at: i for i, o in enumerate(ops)}
    switch = next((i for i, o in enumerate(ops) if o.code == 0x17 and o.args == [STEP]), None)
    if switch is None:
        return script
    cases, i = {}, switch + 1
    while i < len(ops) and ops[i].code == CASE and ops[i].args[1][1] in at:
        cases[ops[i].args[0][1]] = i
        i = at[ops[i].args[1][1]]

    def corner(step):
        body = ops[cases[step] + 1:at[ops[cases[step]].args[1][1]]]
        sets = {o.args[1]: o.args[0] for o in body if o.code == 0x16 and len(o.args) == 2}
        return [sets.get(v) for v in CORNER]
    if any(n not in cases for _, n, k in PAUSES for n in (n, k)) or any(s in cases for s, _, _ in PAUSES) \
            or any(None in corner(k) for _, _, k in PAUSES):
        return script
    out, s, jumps = bytearray(script), _Script(), []
    for step, old, keep in PAUSES:
        case, first = ops[cases[old]], ops[cases[old] + 1]
        end = ops[cases[old] + 2].at
        if script[case.at:end] != original[case.at:end]:
            return script  # (done already)
        new = gpl.encode_op((CASE, [("n", step), case.args[1]]))
        jump = gpl.encode_op((GOTO, [("n", 0)]))
        if len(new) != first.at - case.at or end - first.at < len(jump):
            return script
        out[case.at:first.at] = new
        jumps.append((first.at, end, f"pause {step}"))
        s.label(f"pause {step}")
        for value, var in zip(corner(keep), CORNER):
            s.op(0x16, value, var)
        s.op(GOTO, case.args[1])  # (on to the next case, as a case's body does)
    added = s.bytes(base=len(script), end=False)
    out += added
    if len(out) > LONGEST:
        return script
    for where, end, label in jumps:
        jump = gpl.encode_op((GOTO, [("n", s.at[label])]))
        out[where:end] = jump + bytes([FILLER]) * (end - where - len(jump))
    return bytes(out)


# His key, picked in his talk (script 146: the roll, "You find a key!", flag KEY_STOLEN set and his
# talk's local PICKED), changes hands only as the talk ends: back from its menus, the talk gives it
# to the thief (39h), drops it at the thief's feet if there's no room (25h, 5Ch), and gives the
# 250 XP. "How can I get to Dinos?" ends the talk another way: "Would you like to meet Dinos?", and
# a yes sets him off to open Dinos's door (his rounds' script from ROUNDS_AT) and ends the talk
# there (31h). So a key picked and then the way to Dinos asked in the same talk stayed in his
# pocket, the XP was never given, and KEY_STOLEN set kept his pocket out of reach for good. The
# Loader's copy gives the key (the talk's own end, rebuilt) before he sets off; and in a talk with
# KEY_STOLEN set while he still carries the key (a game the bug already caught), KEY_STOLEN is
# cleared first, so his pocket can be picked again.
PICKED, TO_DINOS, SELF = 14, 52, kalzith.SPEAKER  # (SELF: the one talked to, the Trustee)
GIVE, CALL_SUB, END, IF, ENDIF = 0x39, 0x13, 0x31, 0x3E, 0x67
STILL_CARRIED = ("expr", _is(KEY_STOLEN) + ["and", "(", ("op", (0x33, [SELF, 77, 80, [(72, 4, ("n", KEY))]])), ")"])


def _has_op(arg, code: int) -> bool:
    if isinstance(arg, gpl.Op):
        return arg.code == code or any(_has_op(a, code) for a in arg.args)
    if isinstance(arg, (list, tuple)):
        return any(_has_op(a, code) for a in arg)
    return False


def key_kept(script: bytes, field_types: bytes, original: Optional[bytes] = None) -> bytes:
    """SCRIPT (the Trustee's talk) with a picked key given before he sets off for Dinos's door, and
    KEY_STOLEN cleared in a talk while he still carries it; unchanged if the talk isn't as the
    game has it (or already done). ORIGINAL: the game's script, as for with_asks."""
    original = original or script
    ops = gpl.decode(original, field_types)
    picked = ("expr", [("var", LOCAL, PICKED), "==", ("n", 1)])
    h = next((i for i, o in enumerate(ops[:-11]) if o.code == TEST and o.args[0] == picked
              and ops[i + 1].code == IF and ops[i + 2].code == TEST and _has_op(ops[i + 2].args, GIVE)), None)
    if h is None or h < 4:
        return script
    given = ops[h:h + 11]  # (the test, the give or the drop, the XP, the two ends of "if")
    if [o.code for o in given] != [TEST, IF, TEST, IF, 0x09, 0x25, 0x5C, ENDIF, SET, CALL, ENDIF]:
        return script
    talk = ops[h - 4]  # (the talk's menus, called; back from them, the end of an "if", the window's two lines)
    if talk.code != CALL_SUB or ops[h - 3].code != ENDIF or ops[h - 2].code != 0x4F or ops[h - 1].code != 0x4F:
        return script
    off = ("n", ROUNDS_AT), ("n", ROUNDS_SCRIPT)
    d = next((i for i, o in enumerate(ops[2:-1], 2) if o.code == CALL and tuple(o.args) == off
              and ops[i + 1].code == END and ops[i - 1].code == SET
              and ops[i - 1].args == [("n", 1), ("var", 13, TO_DINOS)] and ops[i - 2].code == 0x4F), None)
    if d is None:
        return script
    line = ops[d - 2]  # (the window's line just before he sets off: the jump goes over it)
    for o in (talk, line):
        end = ops[ops.index(o) + 1].at
        if script[o.at:end] != original[o.at:end]:
            return script  # (done, or something else put over it)

    s = _Script()
    s.label("talk")
    s.when(STILL_CARRIED, lambda: s.flag(KEY_STOLEN, 0))
    s.op(CALL_SUB, *talk.args)
    s.op(GOTO, ("n", ops[h - 3].at))
    s.label("to dinos")
    s.op(line.code, *line.args)
    s.flag(TO_DINOS, 1)
    s.when(given[0].args[0], lambda: (
        s.when(given[2].args[0], lambda: [s.op(o.code, *o.args) for o in given[4:7]]),
        s.op(given[8].code, *given[8].args), s.op(given[9].code, *given[9].args)))
    s.op(CALL, *off)
    s.op(END)
    added = s.bytes(base=len(script), end=False)
    out = bytearray(script) + added
    if len(out) > LONGEST:
        return script
    gpl.put_jumps(out, original, field_types, [(talk.at, s.at["talk"]), (line.at, s.at["to dinos"])])
    return bytes(out)


# His own pickpocket (script 146's roll at 0B37h) only said "You fail to pick the trustee's pocket." and went back
# to his menu, to be tried again at once. The user's rules: a thief who fails is attacked, him too (2026-12-23),
# unless the thief slips away unnoticed (2026-12-27: pickpocket.slips_away; the pick is offered again) or talks the way
# out of it (2026-12-25: fasttalk.py). The Loader (TrusteeTalk) throws those dice ahead, for the script has little room
# left, and keeps what a failed pick comes to in one of the scripts' long numbers, TALK: 0, as in a new game, or FOUGHT a
# fight, UNNOTICED, TALKED, or WARY (not tried again at this thief level, so not offered). The script puts USED there as
# it goes by it, and the Loader tells the dice and throws the next.
FAILED = "You fail to pick the trustee's pocket. "
GRABBED = "He grabs your hand!"
NOT_NOTICED = "He doesn't notice."
EXCUSE = "He grabs your hand! You tell him a beetle was crawling into his pocket."
BELIEVED = "A beetle? Did you get it? Tell me you got it!"
HAND_KEPT = "He keeps a hand on his pocket."
TRUSTEE, SIDE, FOE, HUNT, FIGHT = -89, 18, 2, 0x08, 0x35  # (22h/18: a side given, 2 the foes'; as his own script at 1 when attacked)
LONG, SET_LONG = 0x8A, 0x0A
TALK = 18  # (areastory.LOADER_LONGS)
UNNOTICED, TALKED, FOUGHT, WARY, USED = 1, 2, 3, 50, 100
OFFERED = 13  # (the script's local: the reply to pick his pocket is shown; 0 as it is picked)


def pick_caught(script: bytes, field_types: bytes, original: Optional[bytes] = None) -> bytes:
    """SCRIPT (the Trustee's talk) with a failed pick of his pocket unnoticed or talked away, back to his menu, or ending the talk
    in a fight with him; and the pick offered only while he isn't WARY. Unchanged if the lines aren't there as the
    game has them (or already done). ORIGINAL: the game's script, as for with_asks."""
    original = original or script
    ops = gpl.decode(original, field_types)
    i = next((i for i, o in enumerate(ops[:-1]) if o.code == 0x4F and o.args == [("n", NARRATES), ("str", FAILED)]), None)
    j = next((j for j, o in enumerate(ops[:-1]) if o.code == SET and o.args == [("n", 1), ("var", SET_LOCAL, OFFERED)]), None)
    if i is None or j is None or any(script[ops[k].at:ops[k + 1].at] != original[ops[k].at:ops[k + 1].at] for k in (i, j)):
        return script
    s = _Script()
    s.label("caught")
    s.say(FAILED, NARRATES)
    s.op(TEST, ("expr", [("var", LONG, TALK), "==", ("n", UNNOTICED)]))
    s.op(SKIP_UNLESS, ("label", "noticed"))
    s.op(SET, ("n", USED), ("var", SET_LONG, TALK))
    s.set(OFFERED, 1)
    s.say(NOT_NOTICED, NARRATES)
    s.op(GOTO, ("n", ops[i + 1].at))
    s.label("noticed")
    s.op(TEST, ("expr", [("var", LONG, TALK), "==", ("n", TALKED)]))
    s.op(SKIP_UNLESS, ("label", "fight"))
    s.op(SET, ("n", USED), ("var", SET_LONG, TALK))
    s.say(EXCUSE, NARRATES)
    s.page()
    s.say(BELIEVED)
    s.say(HAND_KEPT, NARRATES)
    s.op(GOTO, ("n", ops[i + 1].at))
    s.label("fight")
    s.op(SET, ("n", USED), ("var", SET_LONG, TALK))
    s.say(GRABBED, NARRATES)
    s.page()  # (without the click the fight waits for good behind his open menu: played, 2026-12-23)
    s.op(0x22, ("n", SIDE), ("n", TRUSTEE), ("n", FOE), ("n", 0))
    s.op(HUNT, ("n", TRUSTEE))
    s.op(FIGHT)
    s.op(END)
    s.label("offered")
    s.when(("expr", [("var", LONG, TALK), "!=", ("n", WARY)]), lambda: s.set(OFFERED, 1))
    s.op(GOTO, ("n", ops[j + 1].at))
    out = bytearray(script) + s.bytes(base=len(script), end=False)
    if len(out) > LONGEST:
        return script
    gpl.put_jumps(out, original, field_types, [(ops[i].at, s.at["caught"]), (ops[j].at, s.at["offered"])])
    return bytes(out)


class Outcome(NamedTuple):
    """What the thief's next failed pick at the Trustee's pocket comes to."""
    log: List[str]
    key: Optional[str]  # to remember, once caught and talked away (pickpocket.caught_key)


class TrusteeTalk:
    """The Loader's side of a thief's failed pick at the Trustee's pocket: the dice thrown ahead, and told once used."""

    REGION, NAME = 0x29, "Trustee"  # (the slave pens)

    def __init__(self):
        self.dice = self.throw()
        self.next: Optional[Outcome] = None  # (what TALK was last written for)

    @staticmethod
    def throw() -> Tuple[int, int]:
        """The next failed pick's move silently (d100) and fast talk (d20)."""
        return random.randint(1, 100), random.randint(1, fasttalk.DIE)

    def _comes_to(self, gd, tried) -> Tuple[int, Optional[Outcome]]:
        """What TALK should hold now, for the thief who would pick his pocket (the leader): (0, None) with none."""
        thief = gd.whose_turn()
        if thief is None or not 0 <= thief < game.PARTY_SIZE or not gd.class_level(thief, game.THIEF):
            return 0, None
        him = next((c for c in sorted(set(gd.combatants().values())) if gd.living_npc(c) and gd.creature_name(c) == self.NAME), None)
        if him is None:
            return 0, None
        name = gd.creature_name(thief)
        key = pickpocket.caught_key(f"{gd.creature_name(0)}|{self.REGION}|{self.NAME}", name, pickpocket.thief_level(gd, thief))
        if key in tried:
            return WARY, None
        d100, d20 = self.dice
        unnoticed, line = pickpocket.slips_away(gd, thief, lambda: d100)
        if unnoticed:
            return UNNOTICED, Outcome([line, f"  {self.NAME} doesn't notice ({name} may try again)"], None)
        said = fasttalk.talk(gd, thief, him, lambda: d20, lambda excuses: excuses[0])
        if said.out:
            told = f"  {self.NAME} starts no fight ({name} may try {self.NAME} again once a thief level is gained)"
            return TALKED, Outcome([line, "  " + said.log, told], key)
        return FOUGHT, Outcome([line, "  " + said.log, f"  {self.NAME} attacks the party"], None)

    def watch(self, gd, tried, remember) -> List[str]:
        """Each pass: TRIED the picks remembered, REMEMBER(key) one more."""
        if gd.region() != self.REGION:
            return []
        longs = game.longs_pointer(gd)
        if not longs:
            return []
        now, out = struct.unpack("<i", gd.guest.read(longs + 4 * TALK, 4))[0], []
        if self.next is not None and now == USED:
            out = self.next.log  # (after the game's own pick pockets line)
            if self.next.key:
                remember(self.next.key)
            self.dice = self.throw()
        want, self.next = self._comes_to(gd, tried)
        if want != now:
            gd.guest.write(longs + 4 * TALK, struct.pack("<i", want))
        return out


def script_chunks(chunks, field_types: bytes, vulture: bool = True) -> dict:
    """For the Loader's copy of GPLDATA: Dinos's and the Trustee's talks with the questions (the
    vulture's only with the vulture quest on), the Trustee's busy line said once (his rounds going
    again) and a failed pick of his pocket a fight, and his rounds without his walk to a dropped key, their pauses at a corner of their
    own."""
    out = {}
    for number, first, asks, before in MENUS:
        if VULTURE in asks and not vulture:
            continue
        key = ("GPL ", number)
        if key in chunks:
            script = out.get(key, chunks[key])
            changed = with_asks(script, field_types, first, asks, before, chunks[key],
                                reuse=number == TRUSTEE_SCRIPT)
            if changed != script:
                out[key] = changed
    key = ("GPL ", TRUSTEE_SCRIPT)
    if key in chunks:
        script = out.get(key, chunks[key])
        changed = key_kept(busy_once(script, field_types, chunks[key]), field_types, chunks[key])
        changed = pick_caught(changed, field_types, chunks[key])
        if changed != script:
            out[key] = changed
    key = ("GPL ", ROUNDS_SCRIPT)
    if key in chunks:
        changed = rounds_pauses(no_key_chase(chunks[key], field_types), field_types, chunks[key])
        if changed != chunks[key]:
            out[key] = changed
    return out
