"""The journal: what was said and done in a game, kept on disk and following the game's saves.

The dice log hands it every dialogue (who spoke, what, the replies and the one chosen) and every
message box, each with the game's clock and region as it came (DiceLog._journal_note). Each is an
entry in JOURNAL (a line of JSON each, only ever added to): its id, its PARENT (the entry before it
in that game) and what it holds. A game's journal is the chain from its newest entry (the HEAD)
back through the parents, so the file holds every game played and every branch of each (a save
loaded and played on another way) without one's lines showing in another's.

Which chain is the game's own, the game's saves say: the head's id is kept in two of the game's
global numbers (NUMBERS: words 198 and 199 of the 200 a save keeps, SAVE chunk 30; the game's
scripts use 0-136, tests/test_journal.py), written whenever an entry is added. A save made then
holds it; when the id in memory is not the one last written, a game was loaded (or begun: 0), and
the journal shows that id's chain (sync). The numbers have no place in memory at times (their
pointer is null: game.number), so an entry can be added before its id is written: when a load is
seen and the loaded id is an entry of the chain shown till then, entries after it that had to wait so,
with a strictly earlier clock, can be kept. A save and a later entry can have the same game second.
What is said while a game loads (loading) waits for the number of the game loaded, and joins that one.

Each Loader's new entries have ids from a place of its own (first_id), so that no two Loaders, computers or
Loader folders give one id twice, and no id a save holds without its Journal is given to another game's entry.
"""

import collections
import contextlib
import json
import os
import random
import re
import struct
import time
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from . import game, ownfiles, quests, speakers, textlog

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(HERE, "Journal")
JOURNAL = os.path.join(FOLDER, "journal.jsonl")
NUMBERS = (198, 199)  # the game's global numbers the head's id is kept in (low word, high word)
NUMBER_COUNT = 200  # the numbers a save keeps (SAVE chunk 30, 400 bytes)
TALK, CHOSEN, MESSAGE, REWARD = "talk", "chosen", "message", "reward"
KINDS = (TALK, CHOSEN, MESSAGE, REWARD)
# a reward's message: the game's routine's ("... receives 200 experience points!") and the ones
# some scripts word themselves ("The party gains 4,000 exp!", "you earn 6,000 EXP!")
_REWARD = re.compile(r"\b(receives?|gains?|earns?)\b[^.!?]*?\b\d[\d,]*\s*(experience|exp)\b", re.I)
# message boxes that say nothing of the story (the game's own notices)
_NOTICES = re.compile(r"^(saving game|game saved|loading game|can't save during combat|disk space low)", re.I)
# the regions with a name (the rest: "Area 1Fh"); playtest/PLAYTESTING.md's route
SL_REGIONS = {0x29: "The slave pens", 0x2A: "The arena", 0x2D: "The buried temple"}  # (2Dh: as its quests name it)
REGIONS = SL_REGIONS  # (the game the Loader has the layout of: ravlog swaps in the sequel's)
STEADY = 2  # looks in a row that must read the same id before it is believed (a game being loaded)
TALK_GAP = 120  # game seconds: a line that comes later than this after another isn't the same talk's
UNNAMED = "Portrait "  # (how DiceLog.speaker's word for a face without a name begins)
LOCK_WAIT = 0.5  # seconds a write waits for another Loader's, at most
TOLD_AFTER = 5.0  # seconds the file refuses what is new before the player is told
LOOK_EVERY = 5.0  # seconds between the looks at whether the file is still as this Loader left it
READ_AGAIN = 2.0  # seconds till a file that couldn't be read is tried again
CLOSE_TRIES, CLOSE_WAIT = 5, 0.1  # the last write's tries, and the seconds between them
END_KEPT = 4096  # bytes of the file's end remembered, to see at a look that nothing took their place


def region_name(region: Optional[int], game: Optional[str] = None) -> str:
    """REGION's name in GAME (quests.SL or quests.WOTR; None: an entry an older Loader wrote, which didn't say,
    named from the table of the game the Loader has the layout of now). An entry keeps its own game's
    names when the Journal is read with the other game's layout, or with none (#742)."""
    if region is None:
        return ""
    if game == quests.SL:
        table = SL_REGIONS
    elif game == quests.WOTR:
        from . import ravlog  # (here: ravlog imports this module)
        table = ravlog.REGIONS
    else:
        table = REGIONS
    from . import areaquests  # (here: it imports quests)
    return (table.get(region) or areaquests.place(region, game or quests.GAME) or _map_place(region, game)
            or f"Area {region:02X}h")


def _map_place(region: int, game: Optional[str]) -> Optional[str]:
    """The world map's name of the place REGION is part of in GAME (White Sands for area 0Ah), or None."""
    from . import worldmap  # (here: it imports what imports this module)
    places = worldmap.RAVAGER if (game or quests.GAME) == quests.WOTR else worldmap.SL
    return next((name for name, areas in places.items() if region in areas), None)


def day_of(clock: Optional[int]) -> Optional[int]:
    """The day of the game's clock, counted from the opening day (1), whose 0 is 08:00 (game.CLOCK_START)."""
    return None if clock is None else (max(0, clock) + game.CLOCK_START) // game.DAY + 1


def time_of(clock: Optional[int], sequel: bool = False) -> str:
    """ "3 Dominary, 14:20": the day on the Merchants' Calendar (tyrcalendar.today_name, the year left out; SEQUEL
    for Wake of the Ravager's, which opens on another day) and the time of day the light shows
    (game.CLOCK_START: the clock's 0 is 08:00 of the opening day), as the combat log's header
    (combatlog.clock_line) and the save names, or "" with no clock."""
    if clock is None:
        return ""
    from . import tyrcalendar
    rest = (max(0, clock) + game.CLOCK_START) % game.DAY
    day = tyrcalendar.date_of(clock, sequel)[1]
    return f"{tyrcalendar.today_name(day)}, {rest // 3600:02d}:{rest % 3600 // 60:02d}"


def date_heading(clock: Optional[int], game_name: Optional[str] = None) -> str:
    """ "3 Dominary, Priest's Defiance": a Journal heading's day on the Merchants' Calendar, the year the game's
    (quests.WOTR a year on from Shattered Lands), or "" with no clock."""
    from . import tyrcalendar
    return tyrcalendar.date_text(clock, game_name == quests.WOTR)


def kind_of_message(text: str) -> Optional[str]:
    """A message box's kind: a reward, a message, or None for the game's own notices."""
    said = " ".join(text.split())
    if not said or _NOTICES.match(said):
        return None
    return REWARD if _REWARD.search(said) else MESSAGE


class Entry:
    """One thing said or done. Its fields are the JSON line's, but for a letter's or a book's words (WRITTEN): the line
    keeps the game's mark before them (textlog.writing), and here they are without it, no one's to say."""

    __slots__ = ("id", "parent", "kind", "clock", "region", "portrait", "speaker", "text", "replies", "title",
                 "game", "written")

    def __init__(self, id: int = 0, parent: int = 0, kind: str = TALK, clock: Optional[int] = None,
                 region: Optional[int] = None, portrait: Optional[int] = None, speaker: str = "",
                 text: str = "", replies: Sequence[str] = (), title: str = "", game: Optional[str] = None):
        self.id, self.parent, self.kind, self.clock, self.region = id, parent, kind, clock, region
        self.portrait, self.speaker, self.text, self.replies, self.title = portrait, speaker, text, list(replies), title
        self.game = game  # the game it was written in, for its area's name (None: an older Loader's entry)
        page = textlog.writing(text) if kind == TALK else None
        self.written = page is not None
        if page is not None:
            self.portrait, self.speaker, self.text = None, speakers.WRITTEN, page

    def line(self) -> str:
        out = {"id": self.id, "parent": self.parent, "kind": self.kind}
        for name in ("clock", "region", "portrait"):
            if getattr(self, name) is not None:
                out[name] = getattr(self, name)
        for name in ("speaker", "text", "replies", "title", "game"):
            if getattr(self, name):
                out[name] = getattr(self, name)
        if self.written:
            out["text"] = textlog.WRITING + self.text
        return json.dumps(out, ensure_ascii=False, separators=(",", ":"))

    @classmethod
    def parse(cls, line: str) -> Optional["Entry"]:
        """The entry a line holds, or None for one that isn't an entry (cut short, or not ours)."""
        try:
            d = json.loads(line)
            if not isinstance(d, dict) or d.get("kind") not in KINDS:
                return None
            ident, parent = d["id"], d.get("parent", 0)
            if not (isinstance(ident, int) and isinstance(parent, int) and 0 < ident <= MAX_ID
                    and 0 <= parent <= MAX_ID and parent != ident):  # (a parent can have the higher id: Journal._take)
                return None
            whole = lambda v: v if isinstance(v, int) and not isinstance(v, bool) else None
            return cls(ident, parent, d["kind"], whole(d.get("clock")), whole(d.get("region")),
                       whole(d.get("portrait")), str(d.get("speaker", "")), str(d.get("text", "")),
                       [str(r) for r in d.get("replies", []) if isinstance(r, str)], str(d.get("title", "")),
                       d.get("game") if d.get("game") in (quests.SL, quests.WOTR) else None)
        except (ValueError, KeyError, TypeError, RecursionError):  # (a damaged line of brackets alone)
            return None

    def same(self, other: "Entry") -> bool:
        return all(getattr(self, name) == getattr(other, name) for name in self.__slots__)

    def matches(self, wanted: str) -> bool:
        """WANTED (any case) is in what the entry says or who says it."""
        wanted = wanted.casefold()
        return any(wanted in part.casefold() for part in (self.speaker, self.text, self.title, *self.replies))


MAX_ID = 0xFFFFFFFF  # the last id the game's two words (NUMBERS) hold, and Entry.parse takes


def first_id() -> int:
    """Where a Loader's own ids begin: past all that older Loaders gave (1 and on), and anywhere in the rest."""
    return random.SystemRandom().randrange(1 << 24, MAX_ID - (1 << 24))


def read_head(gd) -> Optional[int]:
    """The id in the game's numbers now, or None while they have no place in memory."""
    numbers = game.numbers_pointer(gd)
    if not numbers:
        return None
    return struct.unpack("<I", gd.guest.read(numbers + NUMBERS[0] * 2, 4))[0]


def write_head(gd, head: int) -> bool:
    """HEAD put in the game's numbers; False while they have no place in memory."""
    numbers = game.numbers_pointer(gd)
    if not numbers:
        return False
    gd.guest.write(numbers + NUMBERS[0] * 2, struct.pack("<I", head))
    return True


@contextlib.contextmanager
def _alone(lock: str):
    """No other Loader (with the other game, say) writes the journal meanwhile, by a system's lock on the file LOCK. Waited for
    up to LOCK_WAIT, then gone on without, as where the system can't lock: the ids of two Loaders never meet (first_id), a
    write only adds to the file, and what another's took the place of all the same is seen missing at the next look."""
    from . import launch
    try:
        fd = os.open(lock, os.O_RDWR | os.O_CREAT, 0o644)
    except OSError:
        yield
        return
    try:
        end = time.monotonic() + LOCK_WAIT
        while launch._lock_file(fd) is False and time.monotonic() < end:
            time.sleep(0.01)
        yield
    finally:
        os.close(fd)  # (and the lock goes with it)


class Journal:
    """The journal's file and the chain shown. `changed` counts the times the chain shown became
    another (a game loaded): whoever shows it draws it again then; `added` are the entries added to
    the chain since take_added."""

    def __init__(self, path: Optional[str] = None):
        self.path = JOURNAL if path is None else path
        self.entries: Dict[int, Entry] = {}
        self.head: Optional[int] = None  # the chain shown: its newest entry's id (0: none yet); None: not known yet
        self._whose: Optional[str] = None  # the game whose numbers said so (quests.SL or quests.WOTR)
        self.written: Optional[int] = None  # the id last seen or put in the game's numbers
        self.changed = 0
        self.failed = False  # the file couldn't be written the last time it was tried
        self._failing: Optional[float] = None  # since when it hasn't been written
        self._why = ""
        self._told = False  # the player knows that the file can't be written
        self._added: List[Entry] = []
        self._unsynced: List[Entry] = []  # entries whose game's head isn't known yet (ids and parents not given)
        self._under: Dict[int, int] = {}  # ... {id() of one: the game's id as it was heard}
        self._loading = False  # a game was loaded (or may have been), and its head isn't followed yet
        self._behind = False  # ... nor could it be, since the file can't be read now
        self._back = False  # ... and the clock went back: surely one, and not a member who joined
        self._loaded_at: Optional[int] = None  # ... its clock then
        self._before = 0  # how many of _unsynced were said before that
        self._base: Optional[int] = None  # the id the game had when they were, if the file couldn't be read then
        self.clock: Optional[int] = None  # the game's clock at the last look
        self._unwritten: List[Entry] = []  # entries the file refused, for the next try
        self._seen: Tuple[Optional[int], int] = (None, 0)  # the id read last, and the looks in a row it was read
        self._next = first_id()
        self._away: Set[int] = set()  # entries a save can have been made after with an id from before them (_hold)
        self._moved: Dict[int, int] = {}  # the new ids of entries whose own another file had for others
        self._file: Tuple[int, int] = (0, 0)  # the file last read or written (its number, its size; none: (0, 0))
        self._read_at = 0.0  # when it may be tried again, once it couldn't be read
        self._end = b""  # ... and its last bytes then
        self._looked = 0.0  # when the file was last looked at
        self._refresh_needed = True
        self._refresh()  # for display before attaching; refresh again under the game lock
        self._refresh_needed = True

    # ---- the file ---------------------------------------------------------------

    def _refresh(self) -> bool:
        """Refresh the ID allocation before the session writes, even for a window opened earlier."""
        try:
            there = self._there()  # (before it is read: what another adds meanwhile is seen at the next look)
            data = ownfiles.read(self.path)
        except OSError as e:
            return self._refused(e)
        self._take(data or b"")
        self._file, self._end = (there, data[-END_KEPT:]) if data is not None else ((0, 0), b"")
        self._refresh_needed, self.failed = False, False
        return True

    def _take(self, data: bytes) -> None:
        """DATA, all that the file holds, joined with all that is known. The file can be another than the one read
        before (its drive was off, a sync tool put another computer's there, another Loader wrote while this one
        couldn't). An entry it lacks waits to be written again. One whose id it has for another entry, or for one
        that follows another, gets a new id, and what follows it says so: no save shows another game's lines."""
        entries = self._parsed(data)
        known, moved = self.entries, {}
        clash = collections.deque(ident for ident, entry in known.items()
                                  if ident in entries and not entry.same(entries[ident]))
        after: Dict[int, List[int]] = {}
        for ident, entry in known.items():
            after.setdefault(entry.parent, []).append(ident)
        while clash:
            ident = clash.popleft()
            if ident in moved:
                continue
            moved[ident] = self._new_id(entries)
            clash += [child for child in after.get(ident, ()) if child in entries]
        self._unwritten = []
        for ident, entry in known.items():
            if ident in moved or ident not in entries:
                self._unwritten.append(entry)
            entry.id, entry.parent = moved.get(ident, ident), moved.get(entry.parent, entry.parent)
            entries[entry.id] = entry
        self.entries = entries
        if self.head in moved:
            self.head = moved[self.head]
        self._moved = {**moved, **{old: moved.get(new, new) for old, new in self._moved.items()}}
        self._away = {moved.get(ident, ident) for ident in self._away}

    @staticmethod
    def _parsed(data: bytes) -> Dict[int, Entry]:
        found = (Entry.parse(line) for line in data.decode("utf-8", "replace").split("\n"))
        return {entry.id: entry for entry in found if entry is not None}

    def _new_id(self, others=()) -> int:
        """An id that no entry known has, nor any of OTHERS."""
        while True:
            if self._next > MAX_ID:
                self._next = first_id()
            ident, self._next = self._next, self._next + 1
            if ident not in self.entries and ident not in others:
                return ident

    def _there(self) -> Tuple[int, int]:
        """The file as it is now, (0, 0) if there is none."""
        try:
            return self._stamp(os.stat(self.path))
        except FileNotFoundError:
            return 0, 0

    def _as_left(self) -> bool:
        """The file is as this Loader left it: its place, its size and its end (where a drive has no locks, another
        Loader's line of the same length can have taken the place of this one's)."""
        there = self._there()
        if there != self._file or there == (0, 0):
            return there == self._file
        with open(self.path, "rb") as f:
            f.seek(max(0, there[1] - len(self._end)))
            return f.read(len(self._end)) == self._end

    def _catch_up(self, f) -> None:
        """What F, the file open to be written, holds that this Loader doesn't know: only what came after the end it left,
        where that still stands (all of a long Journal read at each of two Loaders' lines took a third of a second)."""
        ino, size = self._stamp(os.fstat(f.fileno()))
        start = max(0, self._file[1] - len(self._end))
        if ino == self._file[0] and self._file[1] <= size:
            f.seek(start)
            data = f.read()
            new = data[len(self._end):]
            if data.startswith(self._end) and self._end.endswith(b"\n") and (not new or new.endswith(b"\n")):
                entries = self._parsed(new)
                if not any(ident in self.entries for ident in entries):
                    self.entries.update(entries)
                    return
        f.seek(0)
        self._take(f.read())

    def flush(self) -> None:
        """What the file doesn't hold yet, written now."""
        self._write()

    def _write(self, look: bool = False) -> bool:
        """The entries not yet in the file, added to it; kept for the next try if it can't be. LOOK: the file looked at
        first, also with nothing to add (it can have been deleted, or another put in its place, since)."""
        if look or self._refresh_needed:
            self._looked = time.monotonic()
            try:
                if self.entries and not self._as_left():
                    self._refresh_needed = True
            except OSError as e:
                return self._refused(e)
            if self._refresh_needed and not self._refresh():
                return False
        if not self._unwritten:
            self._failing = None
            return True
        try:
            os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
            with _alone(os.path.splitext(self.path)[0] + ".lock"), open(self.path, "a+b") as f:
                self._catch_up(f)
                f.seek(0, os.SEEK_END)
                lines = [entry.line() for entry in self._unwritten]
                if f.tell():
                    f.seek(-1, os.SEEK_END)
                    if f.read(1) != b"\n":
                        f.write(b"\n")  # separate a partial previous record from the retry
                f.write("".join(line + "\n" for line in lines).encode("utf-8"))
                f.flush()
                os.fsync(f.fileno())
                self._file = self._stamp(os.fstat(f.fileno()))
                f.seek(max(0, self._file[1] - END_KEPT))
                self._end = f.read(END_KEPT)
            self._unwritten, self.failed, self._failing = [], False, None
            return True
        except OSError as e:
            self._file, self._end = (0, 0), b""  # (a part of it can be there)
            return self._refused(e)

    def _refused(self, why: OSError) -> bool:
        self.failed, self._why = True, why.strerror or str(why)
        if self._failing is None:
            self._failing = time.monotonic()
        return False

    @staticmethod
    def _stamp(info: os.stat_result) -> Tuple[int, int]:
        return info.st_ino, info.st_size

    # ---- entries ----------------------------------------------------------------

    def add(self, kind: str, text: str = "", clock: Optional[int] = None, region: Optional[int] = None,
            portrait: Optional[int] = None, speaker: str = "", replies: Sequence[str] = (), title: str = "",
            under: Optional[int] = None, wait: bool = False) -> Entry:
        """An entry added after the chain's newest. Before the game's id is known (sync), while a game loads and with
        another id than the one last written UNDER it (the game's as it was heard, None: not known), it waits, and
        joins that game's chain then. WAIT: the game reads a map, a saved game's perhaps: its id isn't sure."""
        plain = lambda said: said.encode("utf-8", "replace").decode("utf-8")  # (half a character stopped every write)
        entry = Entry(0, 0, kind, clock, region, portrait, plain(speaker), plain(text), [plain(r) for r in replies],
                      plain(title), quests.GAME)
        if clock is not None:
            if self.clock is not None and clock < self.clock:
                self.loading(clock, True)
            self.clock = clock
        if wait or self._unknown() or under not in (None, self.written):
            self._unsynced.append(entry)
            if under is not None and not wait:
                self._under[id(entry)] = under
        else:
            self._append(entry)
        return entry

    def _unknown(self) -> bool:
        """The game's chain isn't known now: the game just started, or loads."""
        return self.written is None or self.head is None or self._loading or self._behind

    def _append(self, entry: Entry) -> None:
        entry.id, entry.parent = self._new_id(), self.head or 0
        self.entries[entry.id] = entry
        self.head = entry.id
        self._added.append(entry)
        self._unwritten.append(entry)

    def chain(self, head: Optional[int] = None) -> List[Entry]:
        """The entries of the chain ending at HEAD (by default the one shown), oldest first. An entry of the other game
        ends it: a number of 2.21.7's, whose own entry is in another Loader's Journal."""
        whose = self._whose if head is None else None
        out, at, seen = [], self.head if head is None else head, set()
        while at in self.entries and at not in seen:  # (a damaged file's can go round)
            its = self.entries[at].game
            whose = whose or its
            if its not in (None, whose):
                break
            seen.add(at)
            out.append(self.entries[at])
            at = self.entries[at].parent
        out.reverse()
        return out

    def shown(self) -> List[Entry]:
        """The chain to show: the game's, or until it is known the one last added to."""
        return self.chain(next(reversed(self.entries), 0) if self.head is None else None)

    def own(self) -> List[Entry]:
        """The running game's entries, oldest first, those that wait for its id (add) last. Until the id is known no
        other game's chain stands in for it, as in shown."""
        return self.chain() + self._unsynced

    def take_added(self) -> List[Entry]:
        out, self._added = self._added, []
        return out

    # ---- following the game's saves ---------------------------------------------

    def reset(self) -> None:
        """The game was started again (or the Loader attached anew): the id in its numbers is
        looked at afresh, and isn't a load."""
        self.written, self._seen = None, (None, 0)
        self._before = len(self._unsynced)
        self._refresh_needed = True

    def loading(self, clock: Optional[int], back: bool = False) -> None:
        """A game was loaded or begun, perhaps. What is said from now waits until the numbers are looked at again (sync):
        it joined the game played before, where no save showed it. BACK: the
        clock went back too, so it is a game loaded, also when its id is the one last written."""
        if back or not self._loading:
            self._loading, self._before, self._loaded_at = True, len(self._unsynced), clock
        self._back = self._back or back
        self._seen, self.clock = (None, 0), clock

    def sync(self, read: Callable[[], Optional[int]], write: Callable[[int], bool], clock: Optional[int]) -> None:
        """One look at the game's numbers (READ: the id there, None while they can't be read; WRITE
        puts one there). An id other than the one last written, read STEADY times running, is a
        game loaded or begun: its chain is shown from then. Then the chain's head is written, if
        it isn't there."""
        seen = read()
        if seen is None:
            self._seen = (None, 0)
            if self.head is not None and not self._loading:
                self._write(self._due())
                self._hold()
            return
        if clock is not None:
            if self.clock is not None and clock < self.clock:
                self.loading(clock, True)
            self.clock = clock
        self._whose = quests.GAME
        self._seen = (seen, self._seen[1] + 1 if self._seen[0] == seen else 1)
        if seen != self.written or self._unknown() or self._unsynced:
            if self._seen[1] < STEADY:
                return
            self._undone(seen)
            if self._refresh_needed and not self._readable():
                self._base, self._loading, self._behind = seen, False, True
                return
            if seen != self.written or self.head is None or self._back:
                self._follow(seen, self._loaded_at if self._loading or self._back else clock)
            self.written, self._base = seen, None
            self._loading = self._behind = self._back = False
            waiting, self._unsynced = self._unsynced, []
            for entry in waiting:  # (said before the game's id was known: this game's)
                self._append(entry)
        if self._write(self._due()) and self.head != seen and write(self.head):
            self.written, self._seen = self.head, (self.head, STEADY)
        self._hold()

    def _readable(self) -> bool:
        """The file read, or tried again READ_AGAIN seconds after it refused (a try takes a fifth of a second)."""
        if time.monotonic() < self._read_at:
            return False
        if self._refresh():
            return True
        self._read_at = time.monotonic() + READ_AGAIN
        return False

    def _undone(self, seen: int) -> None:
        """What waited from before the game loaded is no part of it: of another game (its id isn't SEEN), or said after
        the save was made. No save has its id."""
        before = self._before if self._loading else 0 if self._behind and seen == self._base else len(self._unsynced)
        if self._base is not None and seen != self._base:
            del self._unsynced[:before]
        elif self._back and self._loaded_at is not None:
            self._unsynced[:before] = [e for e in self._unsynced[:before]
                                       if e.clock is not None and e.clock < self._loaded_at]
        self._before = 0
        # (a save loaded and left again for another within a second or two)
        self._unsynced = [e for e in self._unsynced if self._under.get(id(e), seen) == seen]
        self._under = {}

    def _hold(self) -> None:
        """The newest entries noted while their id can't be put in the game: a save made now lacks it (_follow)."""
        at = self.head if self.written is not None else None
        while at in self.entries and at != self.written and at not in self._away:
            self._away.add(at)
            at = self.entries[at].parent

    def _due(self) -> bool:
        return time.monotonic() - self._looked >= LOOK_EVERY

    def _follow(self, seen: int, clock: Optional[int]) -> None:
        """The chain shown becomes SEEN's (see the module's words for the entries kept past it)."""
        before = self.head
        head = seen = self._moved.get(seen, seen)
        if seen and before and seen != before and clock is not None:
            later = self.chain(before)
            ids = [entry.id for entry in later]
            if seen in ids:  # (the save is of the game played till now)
                for entry in later[ids.index(seen) + 1:]:
                    if entry.clock is None or entry.clock >= clock or entry.id not in self._away:
                        break
                    head = entry.id
        if head != before:
            if before is not None:
                self.changed += 1
                self._added = []
            self.head = head

    def close(self) -> bool:
        """The Loader is done: what waits is written (entries whose game was never known as their
        own chain, so they are not lost), tried again for a moment. False: it couldn't be."""
        for _ in range(CLOSE_TRIES):
            if self._close():
                return True
            time.sleep(CLOSE_WAIT)
        return False

    def trouble(self) -> str:
        """What to tell the player once the file has refused what is new for TOLD_AFTER seconds, else ""."""
        if self._failing is None or time.monotonic() - self._failing < TOLD_AFTER:
            return ""
        return (f"The Loader can't write the Journal ({self._why}). If the Loader closes before that is fixed, what "
                "is new in the Journal is lost. A save made before then may not have it either, so save again "
                "afterwards.")

    def tell(self) -> List[str]:
        """The lines for the player now: that the file can't be written, once, and that it is written again."""
        said = self.trouble()
        if said and not self._told:
            self._told = True
            return [said]
        if self._told and self._failing is None:
            self._told = False
            return ["The Journal can be saved again. Save your game now to keep its new entries."]
        return []

    def _close(self) -> bool:
        if self._unsynced:
            if self._refresh_needed and not self._refresh():
                return False
            if self.written is None or self.head is None:
                self.head = 0
            waiting, self._unsynced = self._unsynced, []
            for entry in waiting:
                self._append(entry)
        return self._write(look=True)


def speaker_of(entry: Entry, dice) -> str:
    """Who said ENTRY: the portrait's name as the dice log DICE knows it now, by the entry's words where several
    people share the face (None: no dice log), else as it was when said."""
    if entry.portrait and dice is not None:
        name = dice.speaker(entry.portrait, entry.region, entry)
        if not name.startswith(UNNAMED):
            return name
    return entry.speaker


def near(before: Entry, entry: Entry, gap: int) -> bool:
    """ENTRY comes no more than GAP game seconds after BEFORE, in the same place."""
    if place(before) != place(entry):
        return False
    return before.clock is None or entry.clock is None or 0 <= entry.clock - before.clock <= gap


def names(entries: Sequence[Entry], dice) -> Callable[[Entry], str]:
    """Who said each of ENTRIES, a journal's, oldest first: speaker_of's word, and, for a line whose words don't tell
    which of a face's people it is ("Hail!"), the one who speaks under that face nearest to it in the same talk."""
    said: Dict[int, str] = {}
    if dice is not None:
        given = getattr(dice, "speaker_names", {})
        told: Dict[int, str] = {}  # {place in ENTRIES: the name}
        unsure: Set[int] = set()
        for at, entry in enumerate(entries):
            if entry.portrait and speakers.told_apart(entry.portrait) and entry.portrait not in given \
                    and not speakers.on_new_map(entry.portrait, entry.region) \
                    and not speakers.narrated(entry.portrait, entry.text, entry.replies):
                name = speakers.told(entry.portrait, entry.text, entry.replies, entry.region)
                if name:
                    told[at] = name
                else:
                    unsure.add(at)
        for step in (1, -1):  # (from the lines before it first, then from those after)
            last: Dict[int, str] = {}
            before = None
            for at in range(len(entries))[::step] if unsure else ():
                entry = entries[at]
                if before is not None and not near(*((before, entry) if step > 0 else (entry, before)), TALK_GAP):
                    last.clear()
                before = entry
                if at in told:
                    last[entry.portrait] = told[at]
                elif at in unsure and entry.portrait in last:
                    told[at] = last[entry.portrait]
        said = {id(entries[at]): name for at, name in told.items()}
    return lambda entry: said.get(id(entry)) or speaker_of(entry, dice)


def text_of(entries: Iterable[Entry], speaker: Callable[[Entry], str] = lambda e: e.speaker) -> str:
    """The entries as plain text (the Journal tab's Save, and the tests)."""
    out: List[str] = []
    for kind, text in rows(entries, speaker):
        out.append(text if kind != "gap" else "")
    return "\n".join(out).strip() + "\n"


def place(entry: Entry) -> Tuple[Optional[int], Optional[int]]:
    """An entry's day and region: a heading is shown where they change."""
    return day_of(entry.clock), entry.region


def rows(entries: Iterable[Entry], speaker: Callable[[Entry], str] = lambda e: e.speaker,
         where: Tuple[Optional[int], Optional[int]] = (None, None)) -> List[Tuple[str, str]]:
    """The entries as rows to show, each (what it is, its text): "day" a new day or area's heading
    (WHERE: the place of the entry shown before these), "speaker", "text", "reply" (a reply
    offered), "chosen", "reward", "message" and "gap" (a blank line)."""
    out: List[Tuple[str, str]] = []
    for entry in entries:
        here = place(entry)
        if here != where and here != (None, None):
            where = here
            parts = [date_heading(entry.clock, entry.game) if here[0] is not None else "",
                     region_name(here[1], entry.game)]
            out.append(("day", " - ".join(p for p in parts if p)))
            out.append(("gap", ""))
        if entry.kind == CHOSEN:
            if out and out[-1][0] == "gap":
                out.pop()  # (under the replies it answers)
            out.append(("chosen", f"  You chose: {entry.text}"))
        elif entry.kind in (MESSAGE, REWARD):
            out.append((entry.kind, entry.text))
        else:
            out.append(("speaker", speaker(entry) or speakers.NARRATION))
            if entry.text:
                out.append(("text", entry.text))
            if entry.title:
                out.append(("reply", f"  ({entry.title})"))
            out += [("reply", f"  {n}. {reply}") for n, reply in enumerate(entry.replies, 1)]
        out.append(("gap", ""))
    return out


def chosen(entries: Sequence[Entry], kinds: Optional[Sequence[str]] = None, wanted: str = "",
           speaker: Optional[Callable[[Entry], str]] = None) -> List[Entry]:
    """The entries of KINDS (None: all) that hold WANTED. A reply chosen goes with the talk it
    answers: shown when that talk is, and a talk is shown when its answer holds WANTED too.
    SPEAKER, given, names who says an entry as it is shown now (a portrait named after the talk
    was kept), and WANTED is looked for in that name (#718) and no longer in the one it was kept with."""
    folded = wanted.casefold()

    def holds(entry: Entry) -> bool:
        return any(folded in part.casefold() for part in (speaker(entry) if speaker is not None else entry.speaker,
                                                          entry.text, entry.title, *entry.replies))

    out: List[Entry] = []
    for i, entry in enumerate(entries):
        if entry.kind == CHOSEN:
            if out and i and out[-1] is entries[i - 1]:
                out.append(entry)
            continue
        if kinds is not None and entry.kind not in kinds:
            continue
        answer = entries[i + 1] if i + 1 < len(entries) and entries[i + 1].kind == CHOSEN else None
        if not wanted or holds(entry) or (answer is not None and holds(answer)):
            out.append(entry)
    return out
