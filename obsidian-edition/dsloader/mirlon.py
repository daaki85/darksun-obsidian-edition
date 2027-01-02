"""Mirlon, once Pehtucl is dead or Semyon is free (Daaki's, 2026-12-30).

Mirlon, a slave of the pens, promises an escape for a gem and leads the party to his "patron": Pehtucl, the head
templar, who pays him for it. The game has him do and say it all with Pehtucl long dead, or Semyon long out of the
arena:

- He walks to the templar's room (script 143), and there his walk's last case falls through to the square (0, 0): he
  leaves the room and ends up against a wall somewhere. Now he stays in the room (STAY).
- The game has a scene for his finding Pehtucl gone ("The templar.... He's gone!"), but plays it only for a party that
  never heard Pehtucl's offer (its flag 551). Now it is played for the others too, without the alarm the game's
  raises; he then leads them nowhere and stays where he is.
- From then on he has nothing to talk about; a party that gave him the gem can have it back.
- Whose the gem was: a slave "chained up in the arena" only while Semyon is.

He knows only what he has seen or been told (the writing guide's check 13; Daaki's, 2026-12-30): he learns of the death
in the room, or from the party, whose menus with him have a reply for it, and till then he talks as the game has him.
Of Semyon he has heard what Dinos and the Trustee have (pensasks.py): that he is back in the pens, or died after it;
otherwise he says where he last saw him. The others in the pens have no way to know of Pehtucl, and keep the
game's words.

The party's reply for it waits until they can have worked it out (Daaki's, 2027-01-01): Mirlon never names his patron, so
they must have heard his directions and seen that they lead to Pehtucl's room, by one Intelligence check of whoever is
talking, kept in the save. A party that has gone that way by Kurzak's door knows it without a roll. One that fails can
still have him lead them there.

The talk's own menu hands the gem to Merzol (object 180) instead of Mirlon (88); a slip, mended here.

As leftovers.py does, nothing of the game's scripts moves: each changed command becomes a jump to code after the
script's end. What is done once is kept in bits of the messengers' long number (leftovers.py and semyon.py have the
bits before them).
"""

from typing import Callable, Dict, Optional, Tuple

from . import areastory, gpl, messengers, scriptfixes
from .gifts import MEMBERS, NEW, _give
from .kalzith import SPEAKS, _Script
from .pensasks import FILLER, GOTO, LONGEST, NARRATES, NARRATION, PARTY, PORTRAIT, SEMYON_ALIVE, SEMYON_DEAD, TAKE
from . import semyon

SCRIPT, OFFER_SCRIPT, KURZAK_SCRIPT = 143, 145, 141
MIRLON, MERZOL, PEHTUCL, FACE = 88, 180, 37, 3  # (objects; Mirlon's portrait)
HIM = ("n", -MIRLON)
GEMS = (1081, 1504)  # Semyon's gem, as the game's scripts ask for it
MOURNED, GEM_BACK = (messengers.WORD + 1, 13), (messengers.WORD + 1, 14)
# His directions heard; the check rolled; the party knows where they lead; Kurzak let them in that way; and there, or
# led by Mirlon, they had Pehtucl's offer (for the Journal: quests.py)
HEARD, ROLLED, KNOWS, LET_IN = ((messengers.WORD + 1, bit) for bit in (4, 5, 6, 7))
MET = (messengers.WORD, 13)
INT, AS_IT_IS = 3, 1  # (the check's ability, and the game's modifier number for none)

SAY, SET, TEST, LOOP, END, RETURN, NEAR, STOP, LOCATE, MENU = \
    0x4F, 0x16, 0x18, 0x63, 0x31, 0x15, 0x1B, 0x62, 0x09, 0x48
DISTANCE, GONE_AWAY = 0x80, 999  # (the distance to someone who isn't on the map)
ACTOR, WHO, IN_FIGHT = ("var", 137, 37), ("var", 137, 38), ("var", 137, 32)  # (WHO: whose trigger or drop it is)
X, Y = ("var", 137, 33), ("var", 137, 34)
# The game's flags: the gem dropped on him early, or given for the escape; escape talked of; he leads the party; his
# next remark on the way is due; Pehtucl made his offer
GEM_EARLY, GEM_GIVEN, ESCAPE_TALK, LEADS, REMARK, OFFERED = 547, 512, 548, 498, 316, 551
HAD_IT, NO_ROOM = 21, 22  # (two locals of the gem's reply)
LEADING = ("var", 7, 3)  # (how far he has led them, as his talk has it)
STEP, LAST_STEP = ("var", 135, 13), 7  # (which square of the way he is on; Pehtucl's room)
SCENE_AT, SCENE_NEAR = 0x1602, 5  # the scene at the templar's, and how near the party must be

SCENE = ("The templar.... He's gone! This is awful! What am I going to do now? ",  # (all the game's)
         "That son-of-a-kank owed me 500 ceramic for setting you up... unh, I mean, ",
         "that is, saving his life when we were both kids. Yeah, that's it. Saving his life. ")
AFTER = "The templar owed me for saving his life. That's all it was!"
TELL = "  Pehtucl is dead."  # (his name as he gives it with the offer)
ASK_GEM, LEAVE = "  You set us up! Give the gem back.", "Goodbye."
GIVES_IT = "Take it! Take it! Just don't hurt me, please!"
TOO_FULL = "You can't carry any more!"  # (as the Isles' talks say it)
HASNT_IT = "I don't have it any more! I swear!"
NO_BRIBE = "Keep it. There's nobody left to bribe."
SEMYON_BACK = "It was owned by a slave named Semyon. They threw him back in the pens, so go ask him."
SEMYON_GONE = "It was owned by a slave named Semyon. He's dead, from what I hear. Maybe he hid it somewhere."
SEMYON_WAS = ("It was owned by a slave named Semyon. Last I saw him, he was chained up in the arena. "
              "He may still have it on him.")
# (Semyon out of his chains: gone to the pens, in the party, off on his own, put in his pen; or dead)
SEMYON_LOOSE = (7, 6, 29, semyon.LEFT, semyon.PLACED, semyon.DIED)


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
    def takes(gem, owner):
        return ("expr", ["(", ("op", gpl.Op(0, TAKE, [("n", 1), ("n", -gem), owner, NEW])), ")", ">", ("n", 0)])

    def is_set(local):  # (a local of the kind _Script.set writes keeps one bit: a 2, or an object's number, reads as 1)
        return ("expr", ["(", ("var", 142, local), "==", ("n", 1), ")"])

    def give(packs):
        s.when(("expr", ["(", _give(("n", -GEMS[0]), packs[0], NEW), ")", "==", ("n", 0)]),
               lambda: give(packs[1:]) if packs[1:] else s.set(NO_ROOM, 1))

    def given():
        areastory.set_bit(s, *GEM_BACK, True)
        for owner in (MIRLON, MERZOL):  # (Merzol: where the game's talk put it, in a save from before)
            for gem in GEMS:
                s.when(takes(gem, ("n", -owner)), lambda: s.set(HAD_IT, 1))

        def hasnt():  # (stolen from him: the new one goes)
            s.when(takes(GEMS[0], ("n", PARTY)), lambda: None)
            s.say(HASNT_IT)
        s.when(is_set(HAD_IT), lambda: s.say(GIVES_IT), hasnt)

    def full():  # (nothing of whether he has it: the query, 33h, asked of Merzol, didn't find the gem he had, seen in play)
        s.op(NARRATION)
        s.say(TOO_FULL, NARRATES)

    def back():
        """A new gem to the first pack with room, and only then his taken away: one taken first is lost when every pack
        is full (#1951)."""
        s.set(HAD_IT, 0)
        s.set(NO_ROOM, 0)
        give([ACTOR, *(("n", n) for n in range(MEMBERS))])
        s.when(is_set(NO_ROOM), full, given)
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


def _ends(s: _Script) -> None:
    """The gem's menu, or the talk's end, after his words."""
    _branch(s, GEM_HELD, lambda: _gem_menu(s))
    _done(s)


def _works_out(s: _Script) -> None:
    """With Pehtucl dead and his name known, whether the party sees that Mirlon's directions lead to him."""
    def knows():
        areastory.set_bit(s, *KNOWS, True)

    def rolls():
        areastory.set_bit(s, *ROLLED, True)
        s.when(("op", gpl.Op(0, gpl.ABILITY_CHECK, [ACTOR, ("n", AS_IT_IS), ("n", INT)])), knows)

    s.when(("expr", [*gone(), "and", *_flag(OFFERED), "and", *_is(HEARD), "and", *_is(KNOWS, False)]),
           lambda: s.when(("expr", _is(LET_IN)), knows, lambda: s.when(("expr", _is(ROLLED, False)), rolls)))


def _directions(s: _Script, stock) -> None:
    """The last words of his directions."""
    stock()
    areastory.set_bit(s, *HEARD, True)
    _works_out(s)


def _talk(s: _Script, stock) -> None:
    def ours():
        s.say(AFTER)
        _ends(s)
    _branch(s, _is(MOURNED), ours)
    _works_out(s)  # (heard while Pehtucl lived)
    stock()


CAN_TELL = [*gone(), "and", *_is(KNOWS)]


def _news(script: bytes) -> bytes:
    """What the party's news of Pehtucl does, put after SCRIPT's end once for every menu that has the reply."""
    s = _Script()
    _finds_out(s)
    _ends(s)
    return script + s.bytes(base=len(script), end=False)


def _tells(s: _Script, menu: dict, news: int) -> None:
    """MENU with the party's news of Pehtucl first (done at NEWS), once he is dead: for a party that knows that he is
    Mirlon's patron (_works_out)."""
    s.op(MENU, dict(menu, replies=[{"text": ("str", TELL), "goto": ("n", news), "if": ("expr", CAN_TELL),
                                    "before": [], "after": []}, *menu["replies"]]))


def _told(script: bytes, ops, original: bytes, at: int, news: int) -> bytes:
    """His menu AT with that reply."""
    menu = next((o.args[0] for o in ops if o.at == at and o.code == MENU), None)
    return script if menu is None else _replaced(script, ops, original, at, 1, lambda s, stock: _tells(s, menu, news))


def _leading(s: _Script, stock, news: int) -> None:
    """Asked on the way, he says one line and the talk is over: with that news to give, a menu first."""
    def ours():
        s.op(SAY, ("n", SPEAKS), ("var", 134, 2))
        s.sub("reply bye", lambda: None)
        _tells(s, {"before": [], "title": ("var", 134, 1), "replies": [
            {"text": ("str", LEAVE), "goto": ("label", "reply bye"), "if": ("n", 1), "before": [], "after": []}]}, news)
        s.clear()
        s.op(END)
    _branch(s, CAN_TELL, ours)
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
    _branch(s, _is(MOURNED), ours)
    stock()


def _whose_gem(s: _Script, stock) -> None:
    def loose():
        s.when(("expr", _any(*(_flag(f) for f in SEMYON_LOOSE))), lambda: s.say(SEMYON_WAS), stock)

    s.when(SEMYON_ALIVE, lambda: s.say(SEMYON_BACK), lambda: s.when(SEMYON_DEAD, lambda: s.say(SEMYON_GONE), loose))


def _to_mirlon(gem: int) -> Callable:
    """The test of a TAKE that hands GEM to Merzol: to Mirlon."""
    def body(s: _Script, stock) -> None:
        given = ("op", gpl.Op(0, TAKE, [("n", 1), ("n", -gem), ("n", PARTY), HIM]))
        s.op(TEST, ("expr", ["(", given, ")", ">", ("n", 0)]))
    return body


def _let_in(s: _Script, stock) -> None:
    """Kurzak opens the door to "Mirlon sent me": without him, they go by his directions."""
    stock()
    s.when(("expr", _flag(LEADS, 0)), lambda: areastory.set_bit(s, *LET_IN, True))


def _offered(s: _Script, stock) -> None:
    """Pehtucl's offer, and whether it was Mirlon's way that led to it."""
    stock()
    sent = ["(", ("var", 135, scriptfixes.MIRLON_SENT), "==", ("n", 1), ")"]
    s.when(("expr", _any(sent, _flag(LEADS))), lambda: areastory.set_bit(s, *MET, True))


MENUS = (0x0571, 0x0797)  # his menus: before Kurzak's door, and in his cell
LEADING_ENDS = (0x04EB, 0x051B)  # where his one line on the way ends the talk
CHANGES = (  # (where in script 143, how many commands, what does them)
    (0x0001, 1, _gem_dropped), (0x04A8, 1, _talk),
    (0x102E, 1, _to_mirlon(GEMS[0])), (0x105D, 1, _to_mirlon(GEMS[1])), (0x121E, 2, _whose_gem), (0x1488, 1, _directions),
    (0x1525, 1, _leads_on), (0x1599, 1, _stays), (0x1602, 1, _arrives), (0x1717, 1, _alarm))

ELSEWHERE = {OFFER_SCRIPT: ((0x0302, 1, _offered),), KURZAK_SCRIPT: ((0x0829, 1, _let_in),)}


def with_mirlon(script: bytes, field_types: bytes, original: bytes) -> bytes:
    try:
        ops = gpl.decode(original, field_types)
    except gpl.ScriptError:
        return script
    for at, count, body in CHANGES:
        script = _replaced(script, ops, original, at, count, body)
    if script == original:  # (not the game's script)
        return script
    news = len(script)
    script = _news(script)
    for at in LEADING_ENDS:
        script = _replaced(script, ops, original, at, 1, lambda s, stock: _leading(s, stock, news))
    for at in MENUS:
        script = _told(script, ops, original, at, news)
    return script


def script_chunks(chunks, field_types: bytes, out: Dict[Tuple[str, int], bytes]) -> Dict[Tuple[str, int], bytes]:
    his = ("GPL ", SCRIPT)
    if his not in chunks:
        return {}
    home = out.get(his, chunks[his])
    changed = with_mirlon(home, field_types, chunks[his])
    if changed == home:  # (not the game's script)
        return {}
    found = {his: changed}
    for number, changes in ELSEWHERE.items():
        chunk = ("GPL ", number)
        if chunk in chunks:
            ops = gpl.decode(chunks[chunk], field_types)
            found[chunk] = out.get(chunk, chunks[chunk])
            for at, count, body in changes:
                found[chunk] = _replaced(found[chunk], ops, chunks[chunk], at, count, body)
    return found
