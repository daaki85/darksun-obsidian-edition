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
from typing import Dict, FrozenSet, Iterable, List, Optional, Set, Tuple

from . import gff, gpl
from .files import find_file

SHORTEST = 12  # a shorter piece of a line ("Goodbye. ", "I'm leaving.") is anyone's
KEY = 8  # (how much of a piece finds it)
CALL, TRIGGERS = 0x14, (0x1B, 0x6D, 0x6E, 0x6F)  # the commands that name another script: a call, and who runs what

Pieces = Dict[str, FrozenSet[int]]


def plain(text: str) -> str:
    return " ".join(text.split())


class Scripts:
    """A game's scripts, by the pieces of text in them."""

    def __init__(self, gpldata: bytes):
        scripts, field_types = gpl.load_scripts(gpldata)
        found: Dict[str, Set[int]] = defaultdict(set)
        self._next: Dict[int, Set[int]] = defaultdict(set)
        for (kind, number), data in scripts.items():
            if kind != "GPL ":  # (the maps' own, "MAS ", are numbered apart and hold no talk)
                continue
            try:
                ops = gpl.decode(data, field_types)
            except (gpl.ScriptError, ValueError, IndexError, KeyError):
                continue
            for op in gpl.walk(ops):
                for said in gpl.strings(op.args):
                    said = plain(said)
                    if len(said) >= SHORTEST:
                        found[said].add(number)
                if op.code == CALL or op.code in TRIGGERS:
                    other = op.args[1]
                    if isinstance(other, tuple) and other[0] == "n":
                        self._next[number].add(other[1])
        self._pieces: Dict[str, List[Tuple[str, FrozenSet[int]]]] = defaultdict(list)
        for said, numbers in found.items():
            self._pieces[said[:KEY]].append((said, frozenset(numbers)))
        self.find = lru_cache(maxsize=4096)(self._find)
        self.reach = lru_cache(maxsize=None)(self._reach)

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

    def apart(self, texts: Iterable[str], others: Iterable[str]) -> bool:
        """TEXTS surely come from another place in the game than OTHERS: both were found, and neither's scripts
        lead to the other's (the prisoner's talk calls the script that gives the experience, not the vulture's)."""
        ours, theirs = self.of(texts), self.of(others)
        return bool(ours and theirs) and not any(theirs & self.reach(n) for n in ours) \
            and not any(ours & self.reach(n) for n in theirs)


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
