"""The second half of House Gazit's quest (Wake of the Ravager; Daaki's three choices, 2026-12-29).

SSI wrote Garzak, ambassador of the psurlons (GPL 112 and 111), the Old Jann in Red in his cage (GPL 110), Acar's last
reward (GPL 128 at 876h) and drew their dark place among the stars (region 60 from column 55), and left no way to any of
it. Once the party has beaten the psurlons in Acar's west wing (ravscripts' _house_gazit):

- Garzak waits in Ikibod's room behind Acar's tapestry and asks for "a magic tapestry", as SSI wrote him.
- Once met, the tapestry in the north wall leads to the psurlons' place too, and the starry one there leads back. Garzak
  goes home that way ahead of the party, and fights there.
- Given the tapestry (object 4412) he betrays the party: he leads psurlons into Acar's house. His body has it.
- With Garzak dead Oredon tells what the ritual is and shuts the psurlons' way for good (flag SHUT), and Acar pays.
- Oredon takes the jann home (flag 178) only once their camp's own quests are done, and the camp is empty then.

The saved flags STEPS are his place in it. One script of ours, SCRIPT, holds the new parts; the Loader's copies of the
game's scripts call it (DETOURS, MASTER). Garzak has a sheet of his own: the psurlon adept's (Terrors Beyond Tyr, p. 82).
"""

import struct
from typing import Dict, Iterator, List, Tuple

from . import dataitems, gff, gpl, kalzith, scriptfixes

SKIP = "gazit_second_half"  # (left out whole)
SCRIPT = 349
SHUT, JANN_GONE = 330, 178  # SSI's flags: the psurlons stopped (Acar pays), the jann gone home
# Ours (the game's own flags end at 762, and 806 is the last one saved): Acar's last reward given; and Garzak's place in
# the quest, a flag for each step, set as he takes it or passes it and never cleared. (A saved number would have been
# simpler, but the area editor gave out every one the game leaves free: a player's own map may count in it.)
PAID = 790
DUE, MET, HOME, GONE, IN_TYR, DEAD = STEPS = tuple(range(791, 797))
ROOM_OPEN, SEEN_THEM = 278, 288  # SSI's: Ikibod's puzzle solved; "I've seen psurlons there already."
STEP, GUARDS, ROOM, SULTAN, MENDED = 78, 72, 26, 46, 85  # SSI's numbers: the quest's step, his guards, the tapestry
#   world's room, the Sultan's story (6 Magnolia taken, 7 back), and the mended tapestry hung again (its bit 64)
OREDON, GARZAK_OBJ, PSURLON, TAPESTRY, STARRY = -228, -229, -441, -4412, -1909
NOTE = -6441  # an artist's note ("Mosaic pbpsur") left lying in the psurlons' place at (81, 23), for all to read
REGION, TYR, NOWHERE = 60, 50, 255
IKIBOD_ROOM, VOID = 2, 6
WAITS_AT, GUARDS_AT, HOME_AT = (12, 33), (10, 32), (99, 44)
WAY_IN, WAY_BACK = (76, 64), (20, 31)  # by the starry tapestry; below the north wall's
WING, WING_HIS = (28, 13), (31, 14)  # Acar's west wing
VOID_VIEW = (55, 0, 127, 97)  # the camera's squares there
LEADER, WHO = ("var", 137, 37), ("var", 137, 38)
ALL, AWAY = 32766, 999
PSURLON_FACE, OREDON_FACE, ACAR_FACE = 178, 142, 131
DIFFICULTY = ("op", gpl.Op(0, 0x22, [("n", 21), ("var", 137, 40), ("n", 0), ("n", 0)]))

# WRITING-STYLE.md's checklist run on each (2026-12-30). What the psurlons did to their world and their
# hunger: Terrors Beyond Tyr, p. 82-83. SSI's own words are Garzak's in the deal and Oredon's in his talk
SEEN = "A psurlon stands at the edge of the rock. It doesn't attack. It is waiting for you!"
WAYS = "Two ways open in the tapestry: House Gazit, and a dark place full of stars."
TO_GAZIT, TO_DARK, STAY = "Go to House Gazit.", "Go into the dark.", "Stay here."
USE = "Use the tapestry?"
STARS = "Stars burn above you and below you. You can walk on the dark between them."
KNOWS = "You know too much! You must die!"  # (SSI's)
WARNING = "This tapestry is your only road to Magnolia's kidnappers. Give it to Garzak?"
THANKS, REWARD, RITUAL = "Thank you. I'll go", "and get your reward.", "and start the ritual to save Athas."  # (SSI's)
COMING, BACK, DIE = "I'm coming with you.", "Give me that tapestry back!", "Die, Psurlon scum!"  # (SSI's)
AS_YOU_WISH = "As you wish."  # (SSI's)
NO_CHANGE = "After all the work you've gone through to obtain it for me, I couldn't let you change your mind."  # (SSI's)
PROTECT = "Guards! I've got the tapestry, protect me!"  # (SSI's)
LEAVES = "Garzak tucks your tapestry under his arm and walks through the big one. The cloth goes still behind him."
FLEES = "Psurlons pour out of the tapestry! Garzak pushes past them with yours under his arm, and is gone."
IN_THE_HOUSE = "Thank you for the tapestry! It was a long road, and my people are hungry. Kill them!"
FREE = "So Garzak is dead! He came by every day to tell me how he'd save Athas."
ASK_RITUAL, ASK_STOP = "What was his ritual?", "Can you stop the rest of them?"
TOLD_RITUAL = ("The psurlons once joined all their minds into one. It tore their world apart. They wanted to try it again "
               "on Athas.")
STOPS = "They use the tapestries. I can shut that road for good, now that Garzak isn't holding it open."
SNAPS = "Oredon shuts his eyes. Threads of light snap all around the cage, and a cold wind blows past you."
IS_SHUT = "There! No psurlon will cross into Athas that way again. I've left it open for you."
WHERE_IS_HE = "Where has Garzak gone? If he found his tapestry, he's in Athas by now. Kill him, or the rest will follow!"
NOT_YET = "Good! But no jann leaves with his camp in disorder. Let them settle their troubles first."
WAITING = "Go well. I'll wait here for my people."
THEY_GO = "The jann are leaving. One after another, their tents ripple like a mirage and are gone!"
GOING = "Then I'll go to them now. Farewell!"


def _is(n: int, value: int, how: str = "==") -> tuple:
    return ("expr", [("var", 135, n), how, ("n", value)])


def _flag(n: int, value: int = 1) -> tuple:
    return ("expr", [("var", 141, n), "==", ("n", value)])


def _both(*tests) -> tuple:
    out: list = []
    for test in tests:
        out += (["and"] if out else []) + ["(", *test[1], ")"]
    return ("expr", out)


def _his(step: int) -> tuple:
    """Garzak is at STEP: there, and not past it."""
    return _flag(step) if step == DEAD else _both(_flag(step), _flag(step + 1, 0))


def _past(step: int) -> tuple:
    return _flag(step + 1)


def _not_at(step: int) -> tuple:
    return ("expr", ["(", *_flag(step, 0)[1], ")", "or", "(", *_flag(step + 1)[1], ")"])


def _far(who: int, how: str, squares: int = AWAY) -> tuple:
    return ("expr", ["(", ("op", gpl.Op(0, 0x80, [LEADER, ("n", who)])), ")", how, ("n", squares)])


def here(who: int) -> tuple:
    """WHO (by object number) is alive on this map."""
    return _far(who, "<")


class _Parts(kalzith._Script):
    """The script: each part starts at a label, so the game's scripts and triggers name its place."""

    def menu(self, replies, written=False, title=("var", 0x86, 4)) -> None:  # (the sequel's "WHAT DO YOU SAY?")
        super().menu(replies, written, title)

    def put(self, code: int, *args) -> None:
        self.op(code, *[("n", a) if isinstance(a, int) else a for a in args])

    def number(self, n: int, value) -> None:
        self.put(0x16, value, ("var", 7, n))

    def his(self, step: int) -> None:
        for flag in STEPS:
            if flag <= step:
                self.flag(flag, 1)

    def face(self, face: int) -> None:
        self.put(0x54, face)

    def tell(self, text: str) -> None:
        """TEXT as the narrator's, on a page of its own."""
        self.face(0)
        for line in kalzith._lines(text):
            self.put(0x4F, 98, ("str", line))
        self.put(0x4F, 98, kalzith.MORE)
        self.put(0x4F, 98, kalzith.CLEAR)
        self.shown = 0

    def speech(self, text: str, face: int) -> None:
        self.face(face)
        self.say(text)
        self.page()

    def ask(self, text: str) -> None:
        """The narrator's yes or no, the answer in local 1."""
        self.face(0)
        self.put(0x2A)
        for line in kalzith._lines(text):
            self.put(0x4F, 98, ("str", line))
        self.put(0x16, ("expr", ["(", ("op", gpl.Op(0, 0x38, [])), ")"]), ("var", 14, 1))
        self.put(0x4F, 98, kalzith.CLEAR)
        self.shown = 0

    def move(self, who: int, region: int, x: int, y: int) -> None:
        self.put(0x5E, who, region, x, y, 0)

    def send_off(self, who: int) -> None:
        self.move(who, NOWHERE, 99, 99)

    def side(self, who: int, side: int) -> None:
        self.put(0x22, 18, who, side, 1)

    def turn(self, *who) -> None:
        """WHO turn on the party (GPL 97's way)."""
        for one in who:
            self.side(one, 7)
            self.put(0x08, one)

    def fight(self, *who) -> None:
        self.turn(*who)
        self.put(0x35)

    def fade(self, up: bool) -> None:
        self.put(0x22, 37, ("var", 137, 39), 0, int(up))

    def watch(self) -> None:
        """The psurlons and Garzak turn on a party that comes near, and his death is marked."""
        self.put(0x1B, ("label", "near"), SCRIPT, PSURLON, 8)
        self.put(0x1B, ("label", "near"), SCRIPT, GARZAK_OBJ, 10)
        self.mark()

    def dark_watch(self) -> None:
        """The same in their own place, where they, he and Oredon wait on side 1, which fights nobody. (Theirs and his
        have side 7 for a foe, so the first one to turn on the party had all the others on it.)"""
        for one in (PSURLON, GARZAK_OBJ, OREDON):
            self.side(one, 1)
        self.watch()

    def mark(self) -> None:
        self.put(0x65, ("label", "struck"), SCRIPT, GARZAK_OBJ)

    def step(self, x: int, y: int) -> None:
        """The party to another room of the tapestries' world, as its master script does on arriving (GPL 100)."""
        self.fade(False)
        self.move(ALL, REGION, x, y)
        self.put(0x14, 1065, 100)
        self.put(0x14, 1164, 100)
        # (The view was brought to the party while the room it came from still held it.)
        self.put(0x09, LEADER)
        self.put(0x22, 38, ("var", 137, 39), ("var", 137, 33), ("var", 137, 34))
        self.fade(True)


def _out(s: _Parts):
    """A menu's way out."""
    return kalzith.leaves(lambda: s.leave())


def _arrival(s: _Parts) -> None:
    """The tapestries' world, entered (MAS 60, its room known)."""
    s.label("arrival")
    s.put(0x6D, ("label", "starry"), SCRIPT, STARRY)
    s.when(here(NOTE), lambda: s.send_off(NOTE))
    s.when(_both(_past(MET), _flag(SHUT, 0)), s.dark_watch)
    s.when(_both(_is(ROOM, IKIBOD_ROOM), _flag(ROOM_OPEN), _his(DUE), here(GARZAK_OBJ)), lambda: s.call("waits"))
    s.when(_his(MET), s.mark)
    s.put(0x19)

    def waits():
        # (A new one: a save that has been here holds SSI's, with his guards' sheet.)
        s.send_off(GARZAK_OBJ)
        s.put(0x25, GARZAK_OBJ, 1, *WAITS_AT, 6, 0)
        s.side(GARZAK_OBJ, 3)
        s.flag(SEEN_THEM, 1)
        s.number(GUARDS, ("expr", ["(", DIFFICULTY, ")", "+", ("n", 2)]))
        s.put(0x1B, ("label", "seen"), SCRIPT, GARZAK_OBJ, 12)
        s.mark()
    s.sub("waits", waits)


def _seen(s: _Parts) -> None:
    s.label("seen")
    s.put(0x1D, GARZAK_OBJ)
    s.when(_his(DUE), lambda: s.tell(SEEN))
    s.put(0x31)


def _met(s: _Parts) -> None:
    """His talk's start (GPL 112)."""
    s.label("met")
    s.when(_his(DUE), lambda: s.his(MET))
    s.put(0x19)


def _north_wall(s: _Parts) -> None:
    """The tapestry in Ikibod's north wall, once Garzak was met (GPL 100 at E6h)."""
    s.label("north")
    s.tell(WAYS)
    s.set(2, 0)  # (a script's own flags are bits: one each)
    s.set(5, 0)

    def gazit():
        s.set(2, 1)
        s.leave()

    def dark():
        s.set(5, 1)
        s.leave()
    s.menu([(TO_GAZIT, kalzith.leaves(gazit), kalzith.ALWAYS), (TO_DARK, kalzith.leaves(dark), kalzith.ALWAYS),
            (STAY, _out(s), kalzith.ALWAYS)], title=("str", "WHAT DO YOU DO?"))
    s.when(kalzith._is(("var", 142, 2), 1), lambda: s.call("to gazit"))
    s.when(kalzith._is(("var", 142, 5), 1), lambda: s.call("to the dark"))
    s.put(0x31)

    def to_gazit():  # (as SSI's: 100 at 125h)
        s.number(22, ("expr", ["(", ("var", 135, 22), "|", ("n", 128), ")"]))
        s.fade(False)
        s.move(ALL, TYR, 29, 5)

    def to_dark():
        s.step(*WAY_IN)

        def home():
            s.his(HOME)
            s.when(here(GARZAK_OBJ), lambda: s.move(GARZAK_OBJ, REGION, *HOME_AT))

        def guarded():
            s.dark_watch()
            s.when(_not_at(HOME), lambda: s.tell(STARS))
            s.when(_his(MET), home)
        s.when(_flag(SHUT, 0), guarded)
    s.sub("to gazit", to_gazit)
    s.sub("to the dark", to_dark)


def _starry(s: _Parts) -> None:
    s.label("starry")
    s.ask(USE)
    s.when(kalzith._is(("var", 142, 1), 1), lambda: s.step(*WAY_BACK))
    s.put(0x31)


def _near(s: _Parts) -> None:
    """One of them near, in their own place or in Acar's house. In their own place each turns on the party alone, as it
    comes near (eight and Garzak at once are no fight anybody wins); in Acar's house they came together."""
    s.label("near")
    s.put(0x1D, WHO)

    def house():
        s.put(0x1D, PSURLON)
        s.put(0x1D, GARZAK_OBJ)
        s.speech(IN_THE_HOUSE, PSURLON_FACE)
        s.fight(PSURLON, GARZAK_OBJ)
        s.put(0x31)
    s.when(_his(IN_TYR), house)
    s.turn(WHO)

    def calm():  # (a page that opens in the middle of a fight would stop it)
        def speaks():
            s.put(0x1D, GARZAK_OBJ)
            s.speech(KNOWS, PSURLON_FACE)
            s.turn(GARZAK_OBJ)
        s.when(_far(GARZAK_OBJ, "<", 20), speaks)
        s.put(0x35)
    s.when(("expr", [("var", 137, 32), "==", ("n", 0)]), calm)
    s.put(0x31)


def _struck(s: _Parts) -> None:
    """Garzak struck: dead (his status past 2) is written down, wherever it is."""
    s.label("struck")
    s.when(("expr", [("field", 0x8027, [22]), ">", ("n", 2)]), lambda: s.his(DEAD))
    s.when(("expr", [("field", 0x8027, [77]), "!=", ("n", 7)]), lambda: s.turn(GARZAK_OBJ))
    s.put(0x31)


def _given(s: _Parts) -> None:
    """The tapestry in Garzak's hands (GPL 111 at 4CAh)."""
    s.label("given")
    s.set(1, 1)
    s.when(_is(SULTAN, 6), lambda: s.ask(WARNING))
    s.when(kalzith._is(("var", 142, 1), 1), lambda: s.call("hand over"))
    s.put(0x31)

    def hand_over():
        s.put(0x5C, 1, TAPESTRY, ALL, 9999)
        s.face(PSURLON_FACE)
        power = ("expr", ["(", ("field", 0x8027, [25]), "&", ("n", 32), ")", ">", ("n", 0)])
        s.when(power, lambda: s.say(f"{THANKS} {REWARD}"), lambda: s.say(f"{THANKS} {RITUAL}"))
        s.page()
        s.set(4, 0)

        def reply(text):
            def body():
                s.say(text)
                s.page()
                s.leave()
            return kalzith.leaves(body)

        def attack():
            s.set(4, 1)
            s.say(PROTECT)
            s.page()
            s.leave()
        s.menu([(COMING, reply(AS_YOU_WISH), kalzith.ALWAYS), (BACK, reply(NO_CHANGE), kalzith.ALWAYS),
                (DIE, kalzith.leaves(attack), kalzith.ALWAYS)])
        s.his(GONE)
        s.when(kalzith._is(("var", 142, 4), 1), lambda: s.call("guards"), lambda: s.call("leaves"))

    def leaves():
        s.tell(LEAVES)
        s.send_off(GARZAK_OBJ)

    def guards():
        s.tell(FLEES)
        s.send_off(GARZAK_OBJ)
        s.put(0x25, PSURLON, ("expr", ["(", DIFFICULTY, ")", "+", ("n", 2)]), *GUARDS_AT, 6, 0)
        s.number(GUARDS, 0)
        s.fight(PSURLON)
    s.sub("hand over", hand_over)
    s.sub("leaves", leaves)
    s.sub("guards", guards)


def _tyr(s: _Parts) -> None:
    """Tyr, entered (MAS 50): the betrayal in Acar's west wing."""
    s.label("tyr")

    def come():
        s.his(IN_TYR)
        # (One fewer than came for Acar: this time he is with them himself.)
        s.put(0x25, PSURLON, ("expr", ["(", DIFFICULTY, ")", "+", ("n", 1)]), *WING, 6, 0)
        s.put(0x25, GARZAK_OBJ, 1, *WING_HIS, 6, 0)
        s.put(0x39, 1, TAPESTRY, GARZAK_OBJ, 9999)
        s.side(PSURLON, 8)
        s.side(GARZAK_OBJ, 8)
    s.when(_his(GONE), come)
    s.when(_his(IN_TYR), s.watch)
    s.put(0x19)


def _oredon(s: _Parts) -> None:
    """Oredon's talk's start (GPL 110 at 30h, no psurlon near)."""
    s.label("oredon")
    s.when(_both(_flag(SHUT, 0), ("expr", [("var", 137, 32), "==", ("n", 0)])), lambda: s.call("before"))
    s.put(0x19)

    def before():
        s.when(_both(_flag(MET), _flag(GONE, 0),
                     _far(GARZAK_OBJ, "==")), lambda: s.his(DEAD))
        s.when(_both(_flag(GONE), _flag(DEAD, 0)),
               lambda: s.speech(WHERE_IS_HE, OREDON_FACE))
        s.when(_his(DEAD), lambda: s.call("dead"))

    def dead():
        s.face(OREDON_FACE)
        s.say(FREE)

        def ritual():
            s.say(TOLD_RITUAL)

        def stop():
            s.speech(STOPS, OREDON_FACE)
            s.tell(SNAPS)
            s.speech(IS_SHUT, OREDON_FACE)
            s.flag(SHUT, 1)
            s.leave()
        s.menu([(ASK_RITUAL, ritual, kalzith.ALWAYS), (ASK_STOP, kalzith.leaves(stop), kalzith.ALWAYS),
                ("  Goodbye.", _out(s), kalzith.ALWAYS)])
        s.put(0x4F, kalzith.SPEAKS, kalzith.CLEAR)
        s.put(0x31)
    s.sub("before", before)
    s.sub("dead", dead)


PARTS = ("arrival", "seen", "met", "north", "starry", "near", "struck", "given", "tyr", "oredon")
TRIGGERS = ("seen", "starry", "near", "struck")  # (a save keeps these by their entries)


def script() -> Tuple[bytes, Dict[str, int]]:
    """SCRIPT, and where each of its PARTS starts."""
    s = _Parts()
    s.put(0x19)
    for part in (_arrival, _seen, _met, _north_wall, _starry, _near, _struck, _given, _tyr, _oredon):
        part(s)
    code = s.bytes(end=False)
    return code, {name: s.at[name] for name in PARTS}


CODE, AT = script()


def _call(part: str) -> bytes:
    return _op(0x14, AT[part], SCRIPT)


def _op(code: int, *args) -> bytes:
    return gpl.encode_op((code, [("n", a) if isinstance(a, int) else a for a in args]))


def _test(test: tuple) -> bytes:
    return gpl.encode_op((scriptfixes.TEST, [test]))


def _if(test: tuple, *then) -> list:
    """(scriptfixes.flow's parts.)"""
    end = ("label", object())
    return [_test(test), (scriptfixes.IF, end[1]), *then, end, bytes((scriptfixes.ENDIF,))]


def _at(script_: int, at: int, was: str, what: str, *parts) -> scriptfixes.Repair:
    now, places = scriptfixes.flow(*parts)
    return scriptfixes.Repair(script_, at, bytes.fromhex(was), now, f"gazit_{what}", places)


# The camp's people who go home with Oredon and whom SSI's emptying (GPL 74 at 1058h) leaves standing: the Sultaness's
# court and the tent guards. Zorani stays: "The entire camp -- it just disappeared!" is his (GPL 73)
CAMP = (-4, -106, -147, -235, -471, -372, -373, -374, -375)


def _speaks(text: str) -> bytes:
    """TEXT in the speaker's window (a reply's answer: the menu waits for its own click)."""
    return b"".join(_op(0x4F, kalzith.SPEAKS, ("str", line)) for line in kalzith._lines(text))


def _number(n: int, value: int) -> bytes:
    return _op(0x16, value, ("var", 7, n))


def _takes(step: int) -> bytes:
    """Garzak's place is STEP now, with those before it passed."""
    return b"".join(_op(0x16, 1, ("var", 13, flag)) for flag in STEPS if flag <= step)


def _local(n: int, value: int) -> bytes:
    return _op(0x16, value, ("var", 14, n))


_ACAR = ("field", 0x802C, [33])  # what he has done: 1 his thanks, 4 (ours) his hint


def _acar(bit: int) -> bytes:
    return _op(0x16, ("expr", [_ACAR, "|", ("n", bit)]), _ACAR)


def _tells(text: str) -> bytes:
    """TEXT in the narrator's window, till a click."""
    return b"".join(_op(0x4F, 98, line) for line in (*(("str", line) for line in kalzith._lines(text)), kalzith.MORE,
                                                    kalzith.CLEAR))


def detours() -> Iterator[scriptfixes.Repair]:
    """What the game's own scripts say otherwise."""
    face = _op(0x54, PSURLON_FACE)
    yield _at(112, 0x1, "5400b2", "garzak_met", _call("met"), face)
    # Guards made once: while their number stands, GPL 97 sends more. And he fights beside them: SSI turned "whoever is
    # spoken to" on the party, and after his second talk (GPL 111) that was no longer him.
    guards = "259101b987488f0a8f208f068f00"
    for script_, at in ((112, 0xF4), (111, 0x28F)):
        yield _at(script_, at, guards, f"guards_{script_}", bytes.fromhex(guards), _number(GUARDS, 0),
                  _op(0x22, 18, GARZAK_OBJ, 7, 1), _op(0x08, GARZAK_OBJ))
    # A psurlon struck turns the others on the party: in their own place only itself (see _near).
    calm = ("(", ("field", 0x8027, [77]), "!=", ("n", 7), ")", "and", "(", ("var", 135, ROOM))
    struck = ("var", 137, 39)
    yield _at(97, 0x1, "18b18027014dd88f07", "struck_alone", *_if(
        ("expr", [*calm, "==", ("n", VOID), ")"]), _op(0x22, 18, struck, 7, 1), _op(0x08, struck)),
        _test(("expr", [*calm, "!=", ("n", VOID), ")"])))
    # (SSI gave the tapestry to an object 440 the game hasn't got, and Garzak stood there for ever.)
    yield _at(111, 0x4CA, "188e00d78f01", "tapestry_given", _call("given"))
    open_wall = "18e2cd0116d78f01e1d5e28920d78f00e1"
    yield _at(100, 0xE6, open_wall, "north_wall", *_if(
        _both(_flag(ROOM_OPEN), _past(DUE), ("expr", [("var", 137, 32), "==", ("n", 0)])),
        _call("north")), bytes.fromhex(open_wall))
    # The camera's squares in the dark place, which SSI's rooms (1 to 5) leave out.
    sets = "61" "16e2e28203d303e8e1d18204e18500"
    yield _at(100, 0x7BB, sets, "void_view", b"\x61", *_if(
        _is(ROOM, VOID), *[_op(0x16, value, ("var", 2, 3 + i)) for i, value in enumerate(VOID_VIEW)]), bytes.fromhex(sets[2:]))
    # Acar's tapestry used (20,30 behind it): the psurlons beaten there, Garzak is due; his own death there is written
    # down should his handler have missed it. (No call: it would clear the place the party goes to.)
    behind = ("expr", ["(", ("var", 130, 0), "==", ("n", REGION), ")", "and", "(", ("var", 130, 1), "==", ("n", 20), ")"])
    yield _at(163, 0x207, "1311f3", "garzak_due", *_if(
        behind, *_if(_both(_is(STEP, 2), _flag(DUE, 0), _far(PSURLON, "==")), _takes(DUE)),
        *_if(_both(_his(IN_TYR), _far(GARZAK_OBJ, "==")), _takes(DEAD))), bytes.fromhex("1311f3"))
    # The psurlons of the betrayal stay till they are fought (the first ones went if the party left Tyr).
    yield _at(137, 0xFC4, "18874ed78f02", "betrayal_stays", _test(_both(_is(STEP, 2), _not_at(IN_TYR))))
    # Oredon. He won't speak with a psurlon beside his cage, SSI's way: within 20 squares was most of the place, and
    # its "Kill the Athans!" set nobody on the party. Any that near has turned on it by now (_near).
    yield _at(110, 0x1, "18e28c8089279101b9e1da8f14", "oredon_guarded", bytes.fromhex("18e28c8089279101b9e1da8f06"))
    # His greeting and name, for a party he knows; the jann's part once the road is shut.
    yield _at(110, 0x30, "54008e", "oredon", _call("oredon"), _op(0x54, OREDON_FACE))
    met = ("expr", ["(", ("var", 130, 0), "&", ("n", 1), ")", "==", ("n", 0)])
    yield _at(110, 0x10E, "18e28200dd8f01e1d78f00", "oredon_knows", _test(_both(met, _flag(SHUT, 0))))
    yield _at(110, 0x15C, "18e28200dd8f04e1d78f00", "oredon_name", *_if(_flag(SHUT), _local(1, 1)),
              bytes.fromhex("18e28200dd8f04e1d78f00"))
    # (SSI's "The jann want to leave Athas." and its answer were never shown: the reply after them stood there at once.)
    yield _at(110, 0x17D, "168f018e05", "jann_ask", *_if(_both(_flag(SHUT), _flag(JANN_GONE, 0)), _local(16, 1)))
    unsettled = ("expr", ["(", "(", ("var", 135, MENDED), "&", ("n", 64), ")", "==", ("n", 0), ")", "or",
                          "(", ("var", 135, SULTAN), "!=", ("n", 7), ")"])
    yield _at(110, 0x8A7, "168f008e10", "jann_wait", _local(16, 0), *_if(unsettled, _speaks(NOT_YET), b"\x15"))
    # (Once he has said that he goes, the two replies that made him are done with.)
    yield _at(110, 0xA19, "168f018e12", "jann_going", _local(18, 1), _local(5, 0), _local(17, 0))
    free = "4f00739205a1b32e1e795066e5972a0db9572006"
    yield _at(110, 0x88D, free, "oredon_goodbye", _test(_flag(SHUT)), (scriptfixes.IF, "his"),
              _test(("expr", [("var", 142, 18), "==", ("n", 1)])), (scriptfixes.IF, "waits"), _speaks(GOING), ("label", "waits"),
              (scriptfixes.ELSE, "said"), _speaks(WAITING), ("label", "said"), bytes((scriptfixes.ENDIF,)), ("label", "his"), (scriptfixes.ELSE, "end"), bytes.fromhex(free), ("label", "end"), bytes((scriptfixes.ENDIF,)))
    # Acar's thanks end on his hint again, once the chest stands there, and he gives it later to a party that never heard
    # it; his last reward comes once.
    waits = b"".join(_op(0x4F, kalzith.SPEAKS, page) for page in (kalzith.MORE, kalzith.CLEAR))
    yield scriptfixes.Repair(128, 0xE6, bytes.fromhex("16b1802c0121de8f01b1802c0121"), _acar(5), "gazit_acar_hinted")
    small, coins = "188200da8f03", "098925259103888f01892189228f068f00"
    yield _at(128, 0x1CF, small + "3e01e9" + coins, "acar_hint", bytes.fromhex(small), (scriptfixes.IF, "end"),
              bytes.fromhex(coins), ("label", "end"), bytes((scriptfixes.ENDIF,)), waits, (scriptfixes.JUMP, 0x1EA))
    untold = _both(("expr", ["(", _ACAR, "&", ("n", 4), ")", "==", ("n", 0)]), _flag(SHUT, 0))
    yield _at(128, 0x7C, "130261", "acar_hint_later", bytes.fromhex("130261"),
              *_if(untold, _acar(4), waits, bytes.fromhex("1301ea")))
    yield _at(128, 0x8B5, "4f00738602", "acar_pays_once", _op(0x16, 1, ("var", 13, PAID)), _local(7, 0), bytes.fromhex("4f00738602"))
    # (SSI's own test reads a mark in his record, but by then the script's "this person" isn't him.)
    unpaid = "18e2b1802c0121dd8f02e1d78f00"
    yield _at(128, 0x54F, unpaid, "acar_paid", _test(_flag(PAID, 0)))
    # (Full packs: the line that says so left its own face on his words.)
    yield _at(128, 0x8D7, "228f1e89288f008f00", "acar_face", bytes.fromhex("228f1e89288f008f00"), _op(0x54, ACAR_FACE))
    # The jann gone, their camp empties (SSI's emptying ran only when the party had attacked them). It takes DOSBox some
    # 14 seconds, so the picture comes up first (SSI's fade, FACh) and the line says what is going on.
    shown = _op(0x09, LEADER) + _op(0x22, 38, ("var", 137, 39), ("var", 137, 33), ("var", 137, 34)) + bytes.fromhex(
        "228f2589278f008f01")
    anyone = ("expr", [x for who in (-478, -147, -235) for x in ("(", *here(who)[1], ")", "or")][:-1])
    # (The court goes before the line: Recompiled's wide view draws a map from the game's first redraw of it, and the
    # line stood on black till it was clicked away.)
    going = [part for who in CAMP for part in _if(here(who), _op(0x5E, who, NOWHERE, 20, 20, 0))]
    camp = "188d9cd78f01"
    yield _at(74, 0xF8F, camp, "camp_empties", *_if(_flag(JANN_GONE), *_if(
        anyone, shown, *going, _tells(THEY_GO), bytes.fromhex("131058"))),
        bytes.fromhex(camp))


def masters() -> Iterator[scriptfixes.Repair]:
    arrives, shows = "14048c0064", "228f3489288f018f00"
    yield _at(REGION, 0xBB, arrives, "arrival", _call("arrival"), bytes.fromhex(arrives))
    yield _at(TYR, 0x5D3, shows, "betrayal", _call("tyr"), bytes.fromhex(shows))


DETOURS: Tuple[scriptfixes.Repair, ...] = tuple(detours())
MASTERS: Tuple[scriptfixes.Repair, ...] = tuple(masters())


def script_chunks(chunks: gff.Chunks, longest: int) -> gff.Chunks:
    """GPLDATA.GFF's chunks (the copy's so far) with the quest's second half; none if any script isn't as expected."""
    if ("GPL ", SCRIPT) in chunks or kalzith.ENTRIES not in chunks:
        return {}
    out: gff.Chunks = {("GPL ", SCRIPT): CODE}
    for kind, repairs in (("GPL ", DETOURS), ("MAS ", MASTERS)):
        for repair in repairs:
            key = (kind, repair.script)
            code = out.get(key, chunks.get(key, b""))
            fixed = scriptfixes.repaired(repair.script, code, [repair], longest)
            if fixed == code:
                return {}
            out[key] = fixed
    entries = chunks[kalzith.ENTRIES]
    for part in TRIGGERS:  # (a save keeps a trigger by its entry: without one it is lost at the load)
        entries = kalzith.with_entry(entries, SCRIPT, AT[part])
    out[kalzith.ENTRIES] = entries
    return out


# The psurlon adept, "a protector and a leader among the psurlons" (Terrors Beyond Tyr, p. 82-83): 12 hit dice, THAC0 9,
# 3d6/3d6/3d8, magic resistance 50%. SSI's Garzak was one of his own guards (10 dice, 50 hit points). His hit points are
# 12d8's average and a warrior's +4 a die for CON 18 (Player's Handbook, table 3); saves a 12th-level warrior's (Dungeon
# Master's Guide, table 60). DEX 16, as the mod's other special foes have it. SSI's armor class (0), power and experience stay
ADEPT = {"level 1": 12, "prior 1": 12, "hp": 102, "max hp": 102, "rolled hp": 102, "thac0": 9, "resistance": 50,
         "CON": 18, "base CON": 18, "DEX": 16, "base DEX": 16, "dice 1": 3, "sides 1": 6, "dice 2": 3, "sides 2": 8,
         "save death": 7, "save wand": 9, "save petrify": 8, "save breath": 8, "save spell": 10}
SHEET_NUMBER, SHEET_ID = 108, -7116  # (past the game's 105 and -7113 and ravscripts.scenery's: his guards share his sheet)
SHEET_ID_AT = 14


def object_chunks(chunks: gff.Chunks) -> gff.Chunks:
    """OBJEX.GFF's chunk of Garzak with a sheet of his own; none where he isn't the game's."""
    from . import areasheet
    key = ("RDFF", -GARZAK_OBJ)
    try:
        records, end = dataitems.records(chunks[key])
        areasheet.apply(records, True, ADEPT)
        sheet = bytearray(records[1].data)
    except (KeyError, ValueError, IndexError, struct.error):
        return {}
    struct.pack_into("<h", sheet, SHEET_ID_AT, SHEET_ID)
    records[1] = records[1]._replace(number=SHEET_NUMBER, data=bytes(sheet))
    return {key: dataitems.chunk(records, end)}
