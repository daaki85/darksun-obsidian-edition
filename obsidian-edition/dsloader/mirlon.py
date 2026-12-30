"""Mirlon, once Pehtucl is dead or Semyon is free (Daaki's, 2026-12-30).

Mirlon, a slave of the pens, promises an escape for a gem and leads the party to his "patron": Pehtucl, the head
templar, who pays him for it. The game has him do and say it all with Pehtucl long dead, or Semyon long out of the
arena:

- He walks to the templar's room (script 143), and there his walk's last case falls through to the square (0, 0): he
  leaves the room and ends up against a wall somewhere. Now he stays in the room (STAY).
- The game has a scene for his finding Pehtucl gone ("The templar.... He's gone!"), but plays it only for a party that
  never heard Pehtucl's offer (its flag 551). Now it is played for the others too, there or as soon as they talk to
  him, without the alarm the game's raises; he then leads them nowhere and stays where he is.
- From then on he has nothing to talk about; a party that gave him the gem can have it back.
- A party that never spoke of escape with him gets no plan from him, and the gem dropped on him is not taken.
- Whose the gem was: a slave "chained up in the arena" only while Semyon is.
- Merzol, the Trustee and Semyon no longer speak of the head templar as alive; Dinos, locked in his kitchen, only
  notices that he hasn't sent for his supper.

The talk's own menu hands the gem to Merzol (object 180) instead of Mirlon (88); a slip, mended here.

As leftovers.py does, nothing of the game's scripts moves: each changed command becomes a jump to code after the
script's end. What is done once is kept in bits of the messengers' long number (leftovers.py and semyon.py have the
bits before them).
"""

from typing import Callable, Dict, Optional, Tuple

from . import areastory, gpl, messengers
from .kalzith import SPEAKS, _Script
from .pensasks import FILLER, GIVE, GOTO, LONGEST, PARTY, PORTRAIT, TAKE
from . import semyon

SCRIPT = 143
MIRLON, MERZOL, PEHTUCL, FACE = 88, 180, 37, 3  # (objects; Mirlon's portrait)
HIM = ("n", -MIRLON)
GEMS = (1081, 1504)  # Semyon's gem, as the game's scripts ask for it
MOURNED, GEM_BACK = (messengers.WORD + 1, 13), (messengers.WORD + 1, 14)

SAY, SET, TEST, IF, ENDIF, LOOP, END, RETURN, NEAR, STOP, LOCATE, MENU = \
    0x4F, 0x16, 0x18, 0x3E, 0x67, 0x63, 0x31, 0x15, 0x1B, 0x62, 0x09, 0x48
DISTANCE, GONE_AWAY = 0x80, 999  # (the distance to someone who isn't on the map)
ACTOR, WHO, IN_FIGHT = ("var", 137, 37), ("var", 137, 38), ("var", 137, 32)  # (WHO: whose trigger or drop it is)
X, Y = ("var", 137, 33), ("var", 137, 34)
# The game's flags: the gem dropped on him early, or given for the escape; escape talked of; he leads the party; his
# next remark on the way is due; Pehtucl made his offer
GEM_EARLY, GEM_GIVEN, ESCAPE_TALK, LEADS, REMARK, OFFERED = 547, 512, 548, 498, 316, 551
LEADING = ("var", 7, 3)  # (how far he has led them, as his talk has it)
STEP, LAST_STEP = ("var", 135, 13), 7  # (which square of the way he is on; Pehtucl's room)
SCENE_AT, SCENE_NEAR = 0x1602, 5  # the scene at the templar's, and how near the party must be

SCENE = ("The templar.... He's gone! This is awful! What am I going to do now? ",  # (all the game's)
         "That son-of-a-kank owed me 500 ceramic for setting you up... unh, I mean, ",
         "that is, saving his life when we were both kids. Yeah, that's it. Saving his life. ")
AFTER = "Don't look at me like that! I never even got my 500 ceramic."
ASK_GEM, LEAVE = "  You set us up! Give the gem back.", "Goodbye."
GIVES_IT = "Take it! Take it! Just don't hurt me, please!"
HASNT_IT = "I don't have it any more! I swear!"
NO_PLAN = "Escape? I had a friend who could have helped us, but he's dead now."
NO_BRIBE = "Keep it. There's nobody left to bribe."

SEMYON_DEAD = "It was owned by a slave named Semyon, but he's dead. He must have hidden it somewhere in the pens."
SEMYON_HERE = "It was owned by a slave named Semyon -- he's back in the pens now. Go and ask him where it is."
SEMYON_FREE = ("It was owned by a slave named Semyon. He was chained up in the arena, but somebody let him go. "
               "Ask him where it is.")
# (Semyon out of his chains: gone to the pens, in the party, off on his own)
SEMYON_LOOSE = (7, 6, 29, semyon.LEFT)

# (script, the game's first line, how many lines, what is said for them: the words and when, ALWAYS, with Pehtucl
# ALIVE or with him DEAD)
ALWAYS, ALIVE, DEAD = None, "<", "=="
OTHERS: Tuple[Tuple[int, str, int, Tuple[Tuple[Optional[str], str], ...]], ...] = (
    (139, "I cook for the head templar, so he makes sure that I'm not ", 2, (
        (ALWAYS, "I cook for the head templar, so he makes sure that I'm not "), (ALWAYS, "killed by the others. "),
        (ALIVE, "It may be a nice room, but I am locked in here. "),
        (DEAD, "He hasn't sent for his supper, though, and I'm still locked in here. "))),
    (142, "That's as bad as the north! There's the templar, lots of guards, and not ", 2, (
        (ALWAYS, "That's as bad as the north! There's "), (ALIVE, "the templar, "),
        (ALWAYS, "lots of guards, and not much else! "))),
    (146, "A templar makes all the major decisions, like who fights in the ", 3, (
        (ALIVE, "A templar makes all the major decisions, like who fights in the arena. "),
        (ALWAYS, "Kurzak is the head guard. Other than that, there're just other serfs doing "),
        (ALWAYS, "various jobs. "))),
)


def _flag(flag: int, on: int = 1) -> list:
    return ["(", ("var", 141, flag), "==", ("n", on), ")"]


def _any(*tests: list) -> list:
    out = ["("]
    for i, t in enumerate(tests):
        out += (["or"] if i else []) + t
    return out + [")"]


def gone(asker: tuple = ACTOR) -> list:
    """Whether Pehtucl is dead: nowhere on the pens' map, as the game's own scripts ask it (how far from ASKER: a
    variable holding someone. An object's number there finds nobody, and the answer is always 999)."""
    return ["(", "(", ("op", gpl.Op(0, DISTANCE, [asker, ("n", -PEHTUCL)])), ")", "==", ("n", GONE_AWAY), ")"]


def _is(bit, on: bool = True) -> list:
    return ["(", *areastory.bit_is(*bit, on=on), ")"]


def _branch(s: _Script, test: list, body: Callable[[], None]) -> None:
    """BODY if TEST, and BODY ends the script or the reply itself. (The test of a loop, 63h: a 3Eh wants its 67h on
    every way out.)"""
    past = s._new("past")
    s.op(TEST, ("expr", test))
    s.op(LOOP, ("label", past))
    s.shown = 0
    body()
    s.label(past)
    s.shown = 0


def _replaced(script: bytes, ops, original: bytes, at: int, count: int, body) -> bytes:
    """SCRIPT with COUNT of the game's commands from AT run after its end, BODY (the script made, and what does the
    game's commands) in their place; unchanged where they aren't the game's any more."""
    i = next((i for i, o in enumerate(ops) if o.at == at), None)
    if i is None or i + count >= len(ops):
        return script
    end = ops[i + count].at
    if script[at:end] != original[at:end]:
        return script
    s = _Script()
    s.label("ours")
    body(s, lambda: [s.op(o.code, *o.args) for o in ops[i:i + count]])
    s.op(GOTO, ("n", end))
    out = bytearray(script) + s.bytes(base=len(script), end=False)
    jump = gpl.encode_op((GOTO, [("n", s.at["ours"])]))
    if len(out) > LONGEST or end - at < len(jump):
        return script
    out[at:end] = jump + bytes([FILLER]) * (end - at - len(jump))
    return bytes(out)


def _done(s: _Script) -> None:
    s.page()
    s.op(END)


def _finds_out(s: _Script) -> None:
    """His words as he learns that Pehtucl is dead, and he leads them no more."""
    for i, line in enumerate(SCENE):
        if i == 1:  # (all of it is more than the window's four lines)
            s.page()
        s.op(SAY, ("n", SPEAKS), ("str", line))
    areastory.set_bit(s, *MOURNED, True)
    # (LEADS stays, as when they change their minds: the guards let pass whoever follows him, and would raise the alarm)
    s.flag(REMARK, 0)
    s.op(SET, ("n", 0), LEADING)
    # He stays. (No walk home, which the game's 3Ch has him lose his way on: he wandered the south-west rooms; and
    # none after this, whose end would run his walk's script again.)
    s.op(STOP, HIM)


def _gem_menu(s: _Script) -> None:
    """After his words: the gem back, for a party that gave it to him."""
    def back():
        areastory.set_bit(s, *GEM_BACK, True)
        s.op(SET, ("n", 0), ("var", 14, 21))
        for owner in (MIRLON, MERZOL):  # (Merzol: where the game's talk put it, in a save from before)
            for gem in GEMS:
                taken = ("op", gpl.Op(0, TAKE, [("n", 1), ("n", -gem), ("n", -owner), ("n", 9999)]))
                s.when(("expr", ["(", taken, ")", ">", ("n", 0)]), lambda: s.set(21, 1))

        def gives():
            s.say(GIVES_IT)
            s.op(GIVE, ("n", 1), ("n", -GEMS[0]), ACTOR, ("n", 9999))
        s.when(("expr", ["(", ("var", 142, 21), "==", ("n", 1), ")"]), gives, lambda: s.say(HASNT_IT))
        s.page()

    s.op(SAY, ("n", SPEAKS), ("var", 134, 2))
    s.sub("reply gem", back)
    s.sub("reply bye", lambda: None)
    s.op(MENU, {"before": [], "title": ("var", 134, 1), "replies": [
        {"text": ("str", text), "goto": ("label", name), "if": ("n", 1), "before": [], "after": []}
        for text, name in ((ASK_GEM, "reply gem"), (LEAVE, "reply bye"))]})
    s.clear()
    s.op(END)


GEM_HELD = [*_any(_flag(GEM_GIVEN), _flag(GEM_EARLY)), "and", *_is(GEM_BACK, False)]


def _talk(s: _Script, stock) -> None:
    def ours():
        s.when(("expr", _is(MOURNED, False)), lambda: _finds_out(s), lambda: s.say(AFTER))
        _branch(s, GEM_HELD, lambda: _gem_menu(s))
        _done(s)
    dealt = _any(_flag(GEM_GIVEN), _flag(GEM_EARLY), _flag(ESCAPE_TALK), _flag(LEADS), _is(MOURNED))
    _branch(s, [*gone(), "and", *dealt], ours)
    stock()


def _arrives(s: _Script, stock) -> None:
    """The scene's trigger at the templar's: the game's own for a party that never had Pehtucl's offer."""
    def again():
        s.op(NEAR, ("n", SCENE_AT), ("n", SCRIPT), HIM, ("n", SCENE_NEAR))
        s.op(END)

    def ours():
        s.op(PORTRAIT, ("n", FACE))
        _finds_out(s)
        _done(s)
    ready = [*gone(WHO), "and", *_is(MOURNED, False)]
    _branch(s, [*ready, "and", "(", IN_FIGHT, "==", ("n", 1), ")"], again)
    _branch(s, [*ready, "and", *_flag(OFFERED)], ours)
    stock()


def _leads_on(s: _Script, stock) -> None:
    """His walk's script, run whenever he has no order: past its last square, or once he knows, he stays. (The
    game's has no case for either and walks him to (0, 0): so in a save from after his walk.)"""
    def ours():
        s.op(STOP, HIM)
        s.op(END)
    _branch(s, _any(["(", STEP, ">", ("n", LAST_STEP), ")"], _is(MOURNED)), ours)
    stock()


def _stays(s: _Script, stock) -> None:
    """(The last case of his walk: where he is, for the square the rest of it sends him to.)"""
    stock()
    s.op(LOCATE, HIM)
    s.op(SET, X, ("var", 2, 0))
    s.op(SET, Y, ("var", 2, 1))


def _alarm(s: _Script, stock) -> None:
    areastory.set_bit(s, *MOURNED, True)
    stock()


def _gem_dropped(s: _Script, stock) -> None:
    def ours():
        s.op(PORTRAIT, ("n", FACE))
        s.say(NO_BRIBE)
        _done(s)
    _branch(s, gone(WHO), ours)
    stock()


def _escape_talk(s: _Script, stock) -> None:
    def ours():
        s.say(NO_PLAN)
        s.set(4, 0)
        s.op(RETURN)
    _branch(s, gone(), ours)
    stock()


def _whose_gem(s: _Script, stock) -> None:
    def loose():
        s.when(("expr", _any(*(_flag(f) for f in SEMYON_LOOSE))), lambda: s.say(SEMYON_FREE), stock)

    def alive():
        s.when(("expr", _flag(semyon.PLACED)), lambda: s.say(SEMYON_HERE), loose)
    s.when(("expr", _flag(semyon.DIED)), lambda: s.say(SEMYON_DEAD), alive)


def _to_mirlon(gem: int) -> Callable:
    """The test of a TAKE that hands GEM to Merzol: to Mirlon."""
    def body(s: _Script, stock) -> None:
        given = ("op", gpl.Op(0, TAKE, [("n", 1), ("n", -gem), ("n", PARTY), HIM]))
        s.op(TEST, ("expr", ["(", given, ")", ">", ("n", 0)]))
    return body


CHANGES = (  # (where in script 143, how many commands, what does them)
    (0x0001, 1, _gem_dropped), (0x04A8, 1, _talk), (0x0B8B, 1, _escape_talk),
    (0x102E, 1, _to_mirlon(GEMS[0])), (0x105D, 1, _to_mirlon(GEMS[1])), (0x121E, 2, _whose_gem),
    (0x1525, 1, _leads_on), (0x1599, 1, _stays), (0x1602, 1, _arrives), (0x1717, 1, _alarm))


def with_mirlon(script: bytes, field_types: bytes, original: bytes) -> bytes:
    try:
        ops = gpl.decode(original, field_types)
    except gpl.ScriptError:
        return script
    for at, count, body in CHANGES:
        script = _replaced(script, ops, original, at, count, body)
    return script


def _news(script: bytes, field_types: bytes, original: bytes, first: str, count: int, said) -> bytes:
    """SCRIPT with one of the others' lines about the head templar as SAID has it; unchanged where the line isn't the
    game's any more, or there is no room. Dinos's and the Trustee's scripts are nearly as long as a script may be, so
    what fits stands where the game's line was and only the rest goes after the script's end. (A routine in another
    script would need no room, but a 14h loses the talk's locals: his menu came back with nothing but its goodbye.)"""
    try:
        ops = gpl.decode(original, field_types)
    except gpl.ScriptError:
        return script
    i = next((i for i, o in enumerate(ops) if o.code == SAY and o.args[1:] == [("str", first)]), None)
    if i is None or i + count >= len(ops):
        return script
    at, end = ops[i].at, ops[i + count].at
    if script[at:end] != original[at:end]:
        return script
    away = ("op", gpl.Op(0, DISTANCE, [ACTOR, ("n", -PEHTUCL)]))
    goto = lambda to: gpl.encode_op((GOTO, [("n", to)]))
    parts = []  # (a command's bytes, and for an IF how many commands on it goes to)
    for when, words in said:
        line = (gpl.encode_op((SAY, [("n", SPEAKS), ("str", words)])), 0)
        parts += [line] if when is None else [
            (gpl.encode_op((TEST, [("expr", ["(", away, ")", when, ("n", GONE_AWAY)])])), 0),
            (gpl.encode_op((IF, [("n", 0)])), 2), line, (bytes([ENDIF]), 0)]
    kept, room = 0, end - at - len(goto(0))
    while kept < len(parts) and len(parts[kept][0]) <= room:
        room -= len(parts[kept][0])
        kept += 1
    places, here = [], at
    for n, (data, _) in enumerate(parts):
        here = len(script) if n == kept else here
        places.append(here)
        here += len(data)
    done = [gpl.encode_op((IF, [("n", places[n + on])])) if on else data for n, (data, on) in enumerate(parts)]
    inside = b"".join(done[:kept]) + goto(len(script) if kept < len(parts) else end)
    after = b"".join(done[kept:]) + goto(end) if kept < len(parts) else b""
    if len(script) + len(after) > LONGEST:
        return script
    return script[:at] + inside + bytes([FILLER]) * (end - at - len(inside)) + script[end:] + after


def script_chunks(chunks, field_types: bytes, out: Dict[Tuple[str, int], bytes]) -> Dict[Tuple[str, int], bytes]:
    his = ("GPL ", SCRIPT)
    if his not in chunks:
        return {}
    home = out.get(his, chunks[his])
    changed = with_mirlon(home, field_types, chunks[his])
    if changed == home:  # (not the game's script)
        return {}
    made = {his: changed}
    for number, first, count, said in OTHERS:
        key = ("GPL ", number)
        if key in chunks:
            script = out.get(key, chunks[key])
            if (news := _news(script, field_types, chunks[key], first, count, said)) != script:
                made[key] = news
    return made
