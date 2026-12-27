"""Which of the game's scripts a line of talk comes from, found by its own words.

The dialogue window gives a face and a line, and a face can be several people's (speakers.py). What tells them
apart is the script: Alhena's talk is GPL 36, Azami's GPL 40. The journal keeps no script, but it keeps the words,
and the words stand in the scripts the game runs (the Loader's copy, or the game's own). So an entry is looked up
by what it says and by the replies it offered: that works for a Journal kept before this was here too. Nothing of
the game's text is kept anywhere: the scripts are read when the first name or talk is asked for, and again
when the file changes. With no scripts to read, nothing is found and a face keeps its role."""

import os
import struct
from collections import defaultdict
from functools import lru_cache
from typing import Dict, FrozenSet, Iterable, Iterator, List, Optional, Set, Tuple

from . import gff, gpl
from .files import find_file

SHORTEST = 12  # a shorter piece of a line ("Goodbye. ", "I'm leaving.") is anyone's
KEY = 8  # (how much of a piece finds it)
CALL, TRIGGERS = 0x14, (0x1B, 0x6D, 0x6E, 0x6F)  # the commands that name another script: a call, and who runs what
# The commands that go on elsewhere in their own script (the place is their last value: a part done and come back from,
# an IF, its ELSE, a WHILE, a case, a jump), and those after which the next command isn't run
GOES, STOPS = (0x13, 0x27, 0x29, 0x3E, 0x3F, 0x63, 0x64), (0x15, 0x31, 0x64)
MENU = 0x48
FACE, PRINT, STORY = 0x54, 0x4F, ("n", 98)  # (whose portrait the window shows; a text, in the story's own window)
SQUARES, USED_WITH = (0x6A, 0x6B), 0x70  # (triggers too, with the place and the script further on)

Place = Tuple[int, int]  # (script, where in it)
Pieces = Dict[str, FrozenSet[int]]


def plain(text: str) -> str:
    return " ".join(text.split())


def _leads(op: gpl.Op, number: int) -> Iterator[Place]:
    """Where the command OP of script NUMBER leads besides the next one: a jump, a call, a menu's replies, or a
    handler it gives someone."""
    def place(script, at) -> Iterator[Place]:
        if isinstance(at, tuple) and isinstance(script, tuple) and at[0] == script[0] == "n":
            yield script[1], at[1]

    ours = ("n", number)
    if op.code in GOES:
        yield from place(ours, op.args[-1])
    elif op.code == MENU:
        for reply in op.args[0]["replies"]:
            yield from place(ours, reply["goto"])
    elif op.code == CALL or op.code in TRIGGERS:
        yield from place(op.args[1], op.args[0])
    elif op.code in SQUARES:
        yield from place(op.args[5], op.args[4])
    elif op.code == USED_WITH:
        yield from place(op.args[3], op.args[2])


class Scripts:
    """A game's scripts, by the pieces of text in them."""

    def __init__(self, gpldata: bytes):
        scripts, field_types = gpl.load_scripts(gpldata)
        found: Dict[str, Set[int]] = defaultdict(set)
        self._places: Dict[str, Set[Place]] = defaultdict(set)  # (where each piece is)
        self._aloud: Set[Place] = set()  # (where a face or a menu is shown, or a text isn't the story's)
        self._before: Dict[Place, Set[Place]] = defaultdict(set)  # {a command: those that lead to it}
        self._next: Dict[int, Set[int]] = defaultdict(set)
        for (kind, number), data in scripts.items():
            if kind != "GPL ":  # (the maps' own, "MAS ", are numbered apart and hold no talk)
                continue
            try:
                ops = gpl.decode(data, field_types)
            except (gpl.ScriptError, ValueError, IndexError, KeyError):
                continue
            for op, following in zip(ops, ops[1:] + [None]):
                here = number, op.at
                if following is not None and op.code not in STOPS:
                    self._before[number, following.at].add(here)
                if op.code in (FACE, MENU) or op.code == PRINT and op.args[0] != STORY:
                    self._aloud.add(here)
                for to in _leads(op, number):
                    self._before[to].add(here)
                for said in gpl.strings(op.args):
                    said = plain(said)
                    if len(said) >= SHORTEST:
                        found[said].add(number)
                        self._places[said].add(here)
            for op in gpl.walk(ops):
                if op.code == CALL or op.code in TRIGGERS:
                    other = op.args[1]
                    if isinstance(other, tuple) and other[0] == "n":
                        self._next[number].add(other[1])
        self._pieces: Dict[str, List[Tuple[str, FrozenSet[int]]]] = defaultdict(list)
        for said, numbers in found.items():
            self._pieces[said[:KEY]].append((said, frozenset(numbers)))
        self.find = lru_cache(maxsize=4096)(self._find)
        self.reach = lru_cache(maxsize=None)(self._reach)
        self.narrated = lru_cache(maxsize=4096)(self._narrated)
        self._led_to = lru_cache(maxsize=256)(self._ways)

    def _find(self, text: str) -> Pieces:
        """The scripts' pieces of text that stand in TEXT, each with the scripts it is in, but none that is only a
        part of a longer one there ("can I do for you?" in "What can I do for you?")."""
        text = plain(text)
        out: Pieces = {}
        end = 0  # (of the pieces so far)
        for at in range(len(text) - SHORTEST + 1):
            here = [piece for piece in self._pieces.get(text[at:at + KEY], ()) if text.startswith(piece[0], at)]
            if here:
                said, numbers = max(here, key=lambda piece: len(piece[0]))
                if at + len(said) > end:
                    out[said], end = numbers, at + len(said)
        return out

    def _reach(self, number: int) -> FrozenSet[int]:
        """The scripts that script NUMBER leads to, itself among them."""
        seen, todo = {number}, [number]
        while todo:
            for other in self._next.get(todo.pop(), ()):
                if other not in seen:
                    seen.add(other)
                    todo.append(other)
        return frozenset(seen)

    def of(self, texts: Iterable[str]) -> FrozenSet[int]:
        """The scripts TEXTS come from: those that hold every piece found, else those that hold any. A text whose
        pieces are less than half of it isn't found: the Loader's words for the prisoner's body name a Ring of
        Protection, as the sage's talk does."""
        held: List[FrozenSet[int]] = []
        for text in texts:
            pieces = self.find(text)
            if 2 * sum(map(len, pieces)) >= len(plain(text)):
                held += pieces.values()
        return (frozenset.intersection(*held) or frozenset().union(*held)) if held else frozenset()

    def _ways(self, piece: str) -> FrozenSet[Place]:
        """Every command that can lead to where PIECE is said, those places among them."""
        seen = set(self._places[piece])
        todo = list(seen)
        while todo:
            for before in self._before.get(todo.pop(), ()):
                if before not in seen:
                    seen.add(before)
                    todo.append(before)
        return frozenset(seen)

    def _narrated(self, text: str) -> bool:
        """TEXT is the story's for sure, whatever face is by it: found, and nobody is shown or speaks on any way there.
        The window keeps the last face till another is set, so the pens' secret door shut under the Announcer's."""
        pieces = self.find(text)
        return 2 * sum(map(len, pieces)) >= len(plain(text)) > 0 and all(
            self._aloud.isdisjoint(self._led_to(piece)) for piece in pieces)

    def _together(self, texts: Iterable[str], others: Iterable[str]) -> bool:
        """Something in the game leads to TEXTS and to OTHERS both: a talk, or what happens at one place."""
        ours, theirs = ({way for text in side for piece in self.find(text) for way in self._led_to(piece)}
                        for side in (texts, others))
        return not ours.isdisjoint(theirs)

    def apart(self, texts: Iterable[str], others: Iterable[str]) -> bool:
        """TEXTS surely come from another place in the game than OTHERS: both were found, in different scripts, and
        nothing leads to both. The prisoner's talk calls the script that gives the experience, not the vulture's;
        and the pens' zombie's secret door shuts by itself, though Kurzak's script calls another part of its."""
        texts, others = list(texts), list(others)
        ours, theirs = self.of(texts), self.of(others)
        if not ours or not theirs or ours & theirs:
            return False
        linked = any(theirs & self.reach(n) for n in ours) or any(ours & self.reach(n) for n in theirs)
        return not linked or not self._together(texts, others)


_kept: Dict[bool, Tuple[str, Tuple[int, int], Optional[Scripts]]] = {}  # {the sequel: (its file, its stamp, what was read)}


@lru_cache(maxsize=2)
def _own(sequel: bool) -> str:
    """The game's own scripts, where the Loader has no copy of them ("": not found)."""
    from . import bothgames, launch
    try:
        folder = bothgames.find("wotr") if sequel else launch.sl_files_dir()
        return (find_file(folder, "GPLDATA.GFF") or "") if folder else ""
    except OSError:
        return ""


def _path(sequel: bool) -> str:
    from . import kalzith, launch, ravager
    copy = os.path.join(launch.DOS_DIR, ravager.SCRIPT_COPY if sequel else kalzith.SCRIPTS_FILE)
    return copy if os.path.exists(copy) else _own(sequel)


def scripts(sequel: bool) -> Optional[Scripts]:
    """The SEQUEL's scripts or Shattered Lands', as the game runs them now; None if they can't be read."""
    path = _path(sequel)
    try:
        st = os.stat(path)
        stamp = st.st_mtime_ns, st.st_size
        kept = _kept.get(sequel)
        if kept is not None and kept[:2] == (path, stamp):
            return kept[2]
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return None  # (no file, or held a moment: looked for again at the next line)
    try:
        read: Optional[Scripts] = Scripts(data)
    except (ValueError, KeyError, struct.error, gpl.ScriptError, gff.GffError):
        read = None  # (not what it should be: kept by its stamp, not read at every line)
    _kept[sequel] = path, stamp, read
    return read
