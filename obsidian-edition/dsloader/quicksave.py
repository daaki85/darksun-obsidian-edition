"""Quick save, quick load and autosave: a fifth page of the save window, QUICK, that fills itself.

The page is SAVQ01.SAV to SAVQ10.SAV (savepages.py's QUICK button; DSCLOG's fifth letter). Slots
1 to 5 are the quick saves, 6 to 10 the autosaves: each kind writes to its first empty slot, then
over its oldest save, so five of each are kept and neither pushes the other out.

- **The quick save key** (F5) on the map saves at once, with no window: "Quick - 16 Fortuary, 14:20".
- **The quick load key** (F9) opens the game's own LOAD window on the QUICK page with the newest
  save there chosen: Enter loads it, Escape or EXIT goes back to the game.
- **Autosave**: a few seconds after the party comes into another area ("Auto - 16 Fortuary, 14:20 -
  The slave pens"), and after a fight ends ("Auto - 16 Fortuary, 14:20 - after a fight").

How: DSCLOG counts the two keys (QS_SEQ, header +1882; its keys are the Loader's to set, QS_KEYS
+1878, FFFFh for none: the switch off leaves them the game's) when the map's main loop is running,
which it does only with no window, talk, screen or menu up. For a save the Loader writes the file
(the game's save path, DS:4B81h, then SAVQnn.SAV) and the name into SAVE_TEXT (the tail's, +1888)
and sets SAVE_REQ (+1886) to 1; DSCLOG, from the top of the game's main loop (PROBE_SCROLL: the
one place the game's own save can be reached from too), calls the routine the SAVE window calls
(an overlay's entry, 4242h:0089h) unless a fight is on, and leaves 3 (saved), 4 (the game's save
failed) or 5 (a fight). For a load the Loader writes the row into SAVE_TEXT's first word and sets 2: DSCLOG
makes Q the page (the letter in the game's two file names, as its page buttons do), chooses the row and
opens the LOAD window (428Ah:0020h).

Wake of the Ravager has it too (ravlog.QUICK_LAYOUT: DSCLOG2's QUICK SAVES, its header's fields past
DSCLOG's, the sequel's addresses), on the same QUICK page (DSCLOG2's MORE SAVES: its button, PgDn, F9).
Its save window also keeps the map's limits as a GREQ chunk in the roster file, numbered by the slot; a
quick save's is numbered GREQ_QUICK and the slot (Layout.greq), and DSCLOG2 reads that one back.

The save window never opens on the QUICK page by itself: its slots are written over in turn, so a save made by
hand belongs on pages 1 to 4. Both helpers put the page of 1 to 4 shown last back, with its row, once F9's window
has shut (SAVE_TICK).

An autosave is asked for out of a fight, on the map, with the main loop running. A quick-save or
quick-load keypress and an outstanding request take priority. Loading a game resets eligibility,
and fight autosaves have an AUTO_GAP cooldown. The Loader checks free space before saving because
DOSBox reports a fixed amount and the game's "Disk Space Low !!!" box waits for a click.
"""

import os
import shutil
import struct
import time
from typing import Callable, Collection, Dict, List, NamedTuple, Optional, Sequence, Set, Tuple

from . import gff, journal, namedsaves, ownsaves
from .files import find_file

TSR_QS_KEYS, TSR_QS_SEQ, TSR_SAVE_REQ, TSR_SAVE_OFF = 1878, 1882, 1886, 1888  # DSCLOG's header
TSR_TAIL_SEG, TSR_MAIN_TICKS = 1834, 260
WAY_SIZE, WAY_AREA = 32, 30  # WAY_TEXT, right before SAVE_TEXT: the banner's words, none once it has been up; the area it is for
SAVE_FILE, SAVE_NAME = 64, 48  # SAVE_TEXT: the file's bytes, then the name's (each with its NUL)
NAME_MOST = 42  # the save window keeps 43 bytes of a name
REQ_SAVE, REQ_LOAD, DONE, FAILED, IN_FIGHT = 1, 2, 3, 4, 5
REQ_NOTICE = 0x8000  # (the numbers between are scripts: travel.py)
KEY_SAVE, KEY_LOAD, NO_KEY = 0x3F00, 0x4300, 0xFFFF  # F5 and F9, as INT 16h gives them
KEY_NAMES = ("F5", "F9")
PREFIX, LETTER, PAGE = "SAVQ", "Q", 5
QUICK_SLOTS, AUTO_SLOTS = (1, 2, 3, 4, 5), (6, 7, 8, 9, 10)
SAVE_PATH = 0x4B81  # DS: the folder the game writes saves to, as it puts it before a file's name
SCREEN_IS, ON_MAP = 0x0BC9, 1  # DS word: 1 on the map
WINDOW_UP, MAP_LOADS = 2, 4  # (2 a window, a talk, a screen or a menu; 4 a map being read, for a way out or a saved game)
CAMP_BYTE, CAMPING = 0x1D, 4  # a creature's record: 4 while the party is in the camp the game's rest
                              # routine at DSUN.EXE 80Fxxh makes (F9 is the game's key that breaks it)
AREA_WAIT = 4.0  # seconds in a new area, the main loop running, before its autosave
FIGHT_WAIT = 4.0  # ... and out of a fight (the arena's waves follow each other sooner)
AUTO_GAP = 60.0  # seconds between two autosaves
SAVING_WAIT = 60.0  # seconds a save DSCLOG has taken may last (a slow drive) before the player is told of it
SAVING_PASSES = 100  # ... and passes of the map's main loop with no answer that say that none will come (a game started again)
ANSWER_WAIT = 6.0  # seconds DSCLOG has to take a request (a window opened meanwhile: given up)
LOG_PASSES = 2  # passes of the map's main loop for DSCLOG to take the combat log off (PANEL_TICK) before F9's window
DISK_LEAST = 4 * 1024 * 1024  # bytes free in the saves' folder, or nothing is saved
QUICK, AUTO = "Quick", "Auto"
LIMITS_SIZE = 8
GREQ_QUICK = 100  # (a quick save's GREQ chunk: this and its slot, Layout.greq: DSCLOG2's GREQ_PAGE)


class Layout(NamedTuple):
    """Where the quick saves' words are: the helper's header fields and the game's addresses (Shattered
    Lands' by default; the sequel's in ravlog.QUICK_LAYOUT)."""
    keys: int = TSR_QS_KEYS  # the helper's header: the two keys, their counts, the request, SAVE_TEXT's offset
    seq: int = TSR_QS_SEQ
    req: int = TSR_SAVE_REQ
    save_off: int = TSR_SAVE_OFF
    tail_seg: int = TSR_TAIL_SEG  # (SAVE_TEXT's segment)
    main_ticks: int = TSR_MAIN_TICKS
    greq: Optional[int] = None  # the header's word for a save's GREQ number (None: the game keeps none)
    greq_saves: int = 0  # ... its count of those written
    limits: int = 0  # the game's DS: the map's limits, a GREQ chunk's first LIMITS_SIZE bytes
    screen_is: int = SCREEN_IS  # the game's DS: 1 on the map
    save_path: int = SAVE_PATH
    camp: Optional[Tuple[int, int]] = (CAMP_BYTE, CAMPING)  # (a creature's byte, its value while camping)
    region_name: Callable[[Optional[int]], str] = journal.region_name
    name_most: int = NAME_MOST  # an autosave's name at most this long (the sequel's rows are narrower)
    name_join: str = " - "  # between an autosave name's parts
    after_fight: str = "after a fight"  # an autosave's after a fight, in its name
    passing: Tuple[int, ...] = ()  # areas the party only passes through: no autosave there, but in the next one
    hide_log: bool = True  # SCREEN_IS stays 1 under the LOAD window F9 opens: the combat log taken off first (LOAD_UP)


SL_LAYOUT = Layout(passing=(49,))  # (the skimmer under way: areas/sl/skimmer-crossing.json)


def slot_file(slot: int) -> str:
    return f"{PREFIX}{slot:02d}.SAV"


def slot_path(game_dir: str, slot: int, wotr: bool = False, overlay: bool = True) -> Optional[str]:
    return namedsaves.visible_save(game_dir, slot_file(slot), wotr, overlay)


def _time(path: Optional[str]) -> Optional[float]:
    try:
        return os.path.getmtime(path) if path else None
    except OSError:
        return None


UNKNOWN_AGE = -1  # (next_slot: a slot's save there, its date unread)
UNREAD_DATE = "{}: not made (a save's date in its slots couldn't be read, so the oldest isn't known; none written over)"


def _age(slot: int, date: float, written: Sequence[int]) -> Tuple[int, bool, float]:
    """What the saves of the QUICK page are put in order by, oldest first: the slots WRITTEN by this Loader last, as they
    were written, whatever their dates; before them the others by date, and first those with a date yet to come (the
    clock was wrong when they were made, or another system's is): they would be the newest for as long as it takes."""
    return (written.index(slot) + 1 if slot in written else 0), date <= time.time(), date


def _whole(path: str) -> Optional[bool]:
    """Whether the save at PATH can be loaded: not one cut off as it was written (its index comes last). None: unread."""
    try:
        with open(path, "rb") as f:
            return bool(gff.read_gff(f.read()))
    except OSError:
        return None
    except (gff.GffError, struct.error):
        return False


def next_slot(game_dir: str, slots: Tuple[int, ...], wotr: bool = False, overlay: bool = True,
              written: Sequence[int] = (), failed: Collection[int] = ()) -> int:
    """The slot of SLOTS to write: the first with no save, or whose last save FAILED or isn't whole, so that one failure
    after another takes no good save; else the one saved longest ago (_age); UNKNOWN_AGE when no such slot is
    there and a save's date couldn't be read (the oldest unknown: nothing written, Codex's #962).
    A save whose date couldn't be read is never taken for an empty slot."""
    try:
        paths = [(slot, namedsaves.visible_save(game_dir, slot_file(slot), wotr, overlay, sure=True)) for slot in slots]
    except OSError:
        return UNKNOWN_AGE
    free = [slot for slot, path in paths if path is None or slot in failed or _whole(path) is False]
    if free:
        return free[0]
    times = [(slot, _time(path)) for slot, path in paths]
    if any(t is None for _, t in times):
        return UNKNOWN_AGE
    return min(times, key=lambda st: _age(*st, written))[0]


def newest_slot(game_dir: str, wotr: bool = False, overlay: bool = True, written: Sequence[int] = (),
                failed: Collection[int] = ()) -> Optional[int]:
    """The slot of the page saved last (quick or auto; _age), or None with none. One that isn't whole is left out, and
    one whose last save FAILED comes after all the others."""
    times = [((slot not in failed, *_age(slot, t, written)), slot) for slot in QUICK_SLOTS + AUTO_SLOTS
             for path in (slot_path(game_dir, slot, wotr, overlay),)
             for t in (_time(path),) if t is not None and _whole(path) is not False]
    return max(times)[1] if times else None


def quick_name(clock: Optional[int], sequel: bool = False) -> str:
    """ "Quick - 16 Fortuary, 14:20" (SEQUEL: Wake of the Ravager's calendar day, journal.time_of)"""
    return " - ".join(part for part in (QUICK, journal.time_of(clock, sequel)) if part)[:NAME_MOST]


ROOM_LEAST = 8  # (auto_name: an area cut to fewer letters than this drops the time of day instead)


def auto_name(what: str, clock: Optional[int], most: int = NAME_MOST, join: str = " - ", sequel: bool = False) -> str:
    """ "Auto - 16 Fortuary, 14:20 - The slave pens": the time first (a row of the window shows about 32
    letters, so it is the place that is cut off there), WHAT cut short if the name would be longer
    than MOST (the game's 42; the sequel's row and name field show about 29: Layout.name_most), the
    parts joined by JOIN; SEQUEL: Wake of the Ravager's calendar day (journal.time_of)."""
    when = journal.time_of(clock, sequel)
    room = most - len(AUTO) - len(join) - (len(when) + len(join) if when else 0)
    if when and len(what) > room and room < ROOM_LEAST:  # (the sequel's narrow names: the day alone, so the area fits)
        when = when.split(",")[0]
        room = most - len(AUTO) - len(join) - len(when) - len(join)
    return join.join(part for part in (AUTO, when, what[:max(0, room)].rstrip()) if part)


def disk_free(game_dir: str, wotr: bool = False, overlay: bool = True) -> Optional[int]:
    """Bytes free where the game writes its saves (None: unknown)."""
    try:
        return shutil.disk_usage(namedsaves.saves_dir(game_dir, wotr, overlay)).free
    except OSError:
        return None


class QuickSave:
    """The dice log's part: tick() each pass gives its lines. `keys` and `auto` are the switches."""

    def __init__(self, layout: Layout = SL_LAYOUT, wotr: bool = False):
        self.layout = layout
        self.wotr = wotr
        self.overlay = True  # (cloud_saves mounted: namedsaves.saves_dir; the dice log sets it at its first pass)
        self.keys = True
        self.auto = True
        self.label: Optional[str] = None  # a word to float over the leader (taken by the dice log)
        self._hdr: Optional[int] = None  # (the DSCLOG the rest is about)
        self._seq: Optional[Tuple[int, int]] = None  # QS_SEQ as last acted on
        self._keys_set: Optional[Tuple[int, int]] = None
        self._ticks: Optional[int] = None
        self._running = False  # the map's main loop ran between the last two passes
        self._asked: Optional[Tuple[int, float, str, int, str]] = None  # (request, when, kind, slot, name)
        self._taken: Optional[int] = None  # TSR_MAIN_TICKS as the save asked for was seen taken
        self._failed_before = False  # its slot's save had failed already
        self._said_slow = False  # ... and the player told that it lasts
        self._greq_before = 0  # Layout.greq_saves as it was asked for
        self._written: Dict[str, List[int]] = {}  # {the game's folder: the slots written, the last one last} (_age)
        self._failed: Dict[str, Set[int]] = {}  # {...: the slots whose last save failed, or was never answered}
        self._game_dir = ""
        self.load_up = False  # F9's LOAD window on its way or open: no combat log (Layout.hide_log)
        self._load_due = False  # ... and not asked for yet
        self._load_from: Optional[int] = None  # ... TSR_MAIN_TICKS as DSCLOG was told to take the log off
        self._region: Optional[int] = None  # the area last handled (or seen on the first look)
        self._arrival: Optional[Tuple[int, float]] = None  # (the new area, when its wait began)
        self._fought = False
        self._fight_over_at: Optional[float] = None
        self._auto_at: Optional[float] = None
        self._said_disk = False

    # ---- DSCLOG's side -----------------------------------------------------------------------

    def _word(self, gd, field: int) -> int:
        return struct.unpack("<H", gd.guest.read(self._hdr + field, 2))[0]

    def _tail(self, gd) -> int:
        """SAVE_TEXT's address."""
        return self._word(gd, self.layout.tail_seg) * 16 + self._word(gd, self.layout.save_off)

    def ranges(self, gd, tsr_hdr: int) -> List[Tuple[int, int]]:
        """(address, size) of every byte tick() writes: the helper's header fields, WAY_TEXT and SAVE_TEXT (a read-only
        view's writable list: ravlog)."""
        lay = self.layout
        fields = [lay.keys, lay.req] + ([lay.greq] if lay.greq is not None else [])
        out = [(tsr_hdr + f, 4 if f == lay.keys else 2) for f in fields]
        out.append((struct.unpack("<H", gd.guest.read(tsr_hdr + lay.tail_seg, 2))[0] * 16
                    + struct.unpack("<H", gd.guest.read(tsr_hdr + lay.save_off, 2))[0] - WAY_SIZE, WAY_SIZE + SAVE_FILE + SAVE_NAME))
        return out

    def banner(self, gd, text: str, area: int = 0) -> None:
        """TEXT for the game's own banner, as SAVING GAME, up for two seconds, the game standing still meanwhile (WAY_SAY):
        as a fight starts in AREA, before its first round, or at notice(), and once only. "": none any more."""
        gd.guest.write(self._tail(gd) - WAY_SIZE, text.encode("ascii").ljust(WAY_AREA, b"\0") + struct.pack("<H", area))

    def notice(self, gd) -> None:
        """banner()'s text up now."""
        gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", REQ_NOTICE))

    def _camping(self, gd) -> bool:
        if self.layout.camp is None:
            return False
        at, value = self.layout.camp
        try:
            return any(gd.creature(n)[at] == value for n in range(4))
        except IndexError:
            return False

    def _set_keys(self, gd) -> None:
        """The two keys DSCLOG's with the switch on, but the game's while the party camps (its F9
        breaks the camp, 810DCh)."""
        keys = (KEY_SAVE, KEY_LOAD) if self.keys and not self._camping(gd) else (NO_KEY, NO_KEY)
        if keys != self._keys_set:
            gd.guest.write(self._hdr + self.layout.keys, struct.pack("<HH", *keys))
            self._keys_set = keys

    def _ask_save(self, gd, kind: str, slot: int, name: str, now: float) -> Optional[str]:
        """The request for a save written; a line if it can't be asked."""
        path = gd.guest.read(gd.ds * 16 + self.layout.save_path, SAVE_FILE).split(b"\0", 1)[0]
        file = path + slot_file(slot).encode("ascii")
        if len(file) >= SAVE_FILE:
            return f"{kind} save: not made, the game's save folder has too long a name ({len(path)} letters)"
        text = file.ljust(SAVE_FILE, b"\0") + name.encode("cp437", "replace")[:NAME_MOST].ljust(SAVE_NAME, b"\0")
        gd.guest.write(self._tail(gd), text)
        if self.layout.greq is not None:
            gd.guest.write(self._hdr + self.layout.greq, struct.pack("<H", GREQ_QUICK + slot))
            self._greq_before = self._word(gd, self.layout.greq_saves)
        gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", REQ_SAVE))
        self._failed_before = slot in self._failed.get(self._game_dir, ())
        self._asked, self._taken, self._said_slow = (REQ_SAVE, now, kind, slot, name), None, False
        return None

    def _ask_load(self, gd, game_dir: str, now: float) -> Optional[str]:
        slot = newest_slot(game_dir, self.wotr, self.overlay, self._written.get(game_dir, ()), self._failed.get(game_dir, ()))
        if slot is None:
            return "Quick load: no quick save or autosave yet"
        gd.guest.write(self._tail(gd), struct.pack("<H", slot - 1))
        self._asked = (REQ_LOAD, now, "", slot, "")
        if self.layout.hide_log:  # (the log off first: taken off with the window up, the map is drawn over it)
            gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", 0))
            self.load_up, self._load_due, self._load_from = True, True, None
        else:
            gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", REQ_LOAD))
        return None

    @property
    def log_going(self) -> bool:
        """F9 pressed, and DSCLOG not told yet to take the combat log off."""
        return self._load_due and self._load_from is None

    def log_hidden(self, gd) -> None:
        """The dice log has told DSCLOG to take the combat log off for LOAD_UP: the window is asked for
        LOG_PASSES passes of the map's main loop from here."""
        if self.log_going:
            self._load_from = self._word(gd, self.layout.main_ticks)

    def _look_at_load(self, gd) -> None:
        """The window asked for once the combat log is off the picture; LOAD_UP over once it is shut (DSCLOG has
        answered)."""
        if not self.load_up:
            return
        if self._load_due:
            if self._load_from is not None and (self._ticks - self._load_from) & 0xFFFF >= LOG_PASSES:
                gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", REQ_LOAD))
                self._load_due = False
        elif self._word(gd, self.layout.req) not in (0, REQ_LOAD):
            self.load_up = False

    def _answer(self, gd, now: float) -> List[str]:
        """What came of the request, once DSCLOG says (or the wait is up)."""
        request, when, kind, slot, name = self._asked
        got = self._word(gd, self.layout.req)
        failed = self._failed.setdefault(self._game_dir, set())
        if got == 0 and request == REQ_SAVE:  # (the game is saving: its answer may come late, and is this save's alone)
            failed.add(slot)
            if self._taken is None:
                self._taken = self._ticks
            if now - when < SAVING_WAIT:
                return []
            if (self._ticks - self._taken) & 0xFFFF >= SAVING_PASSES:
                self._asked = None
            said, self._said_slow = self._said_slow, True
            return [] if said else [f"{kind} save: the game hasn't finished it after a minute. Save again, in another slot, "
                                    "before you count on it"]
        if got in (0, request):
            if now - when < ANSWER_WAIT:
                return []
            if got == request:  # (never taken: a window, a screen or an enemy's turn in the way)
                gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", 0))
            if got == request or self._load_due:
                self.load_up = self._load_due = False
            self._asked = None
            return [f"{kind} save: not made, the game was busy"] if request == REQ_SAVE and kind == QUICK else []
        gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", 0))
        self._asked = None
        if request == REQ_LOAD:
            return []
        if got == IN_FIGHT:
            if not self._failed_before:  # (nothing written: as it was)
                failed.discard(slot)
            return ["Quick save: not in a fight (the game saves none there)"] if kind == QUICK else []
        if got == DONE:
            failed.discard(slot)
            written = self._written.setdefault(self._game_dir, [])
            written[:] = [n for n in written if n != slot] + [slot]
            if kind == AUTO:
                self._auto_at = now
            self.label = "Quick save" if kind == QUICK else "Autosave"
            return [f"{self.label}: \"{name}\" (the QUICK page, slot {slot})"] + self._edges_kept(gd, slot)
        failed.add(slot)
        return [f"{kind} save: the game could not write {slot_file(slot)}"]

    def _edges_kept(self, gd, slot: int) -> List[str]:
        """A line where the sequel's roster hasn't got the map's limits that go with the save just made in SLOT."""
        lay = self.layout
        if lay.greq is None:
            return []
        try:
            folder = namedsaves.saves_dir(self._game_dir, self.wotr, self.overlay)
            with open(find_file(folder, ownsaves.CHARACTERS) or "", "rb") as f:
                kept = gff.read_gff(f.read()).get(("GREQ", GREQ_QUICK + slot), b"")[:LIMITS_SIZE]
        except (OSError, gff.GffError, struct.error):
            kept = b""
        if self._word(gd, lay.greq_saves) != self._greq_before and kept == gd.guest.read(gd.ds * 16 + lay.limits, LIMITS_SIZE):
            return []
        return [f"But the map's edges couldn't be saved with it in {ownsaves.CHARACTERS}: loaded, the view may stop "
                "short of them, or run past them, until you go to another area"]

    # ---- the policy --------------------------------------------------------------------------

    def _disk_ok(self, game_dir: str, out: List[str], say: bool) -> bool:
        free = disk_free(game_dir, self.wotr, self.overlay)
        if free is None or free >= DISK_LEAST:
            self._said_disk = False
            return True
        if say or not self._said_disk:
            out.append(f"No quick save or autosave: the disk is nearly full ({free // 1024} KB free)")
        self._said_disk = True
        return False

    def _auto_due(self, gd, loading: bool, now: float, can_request: bool) -> Optional[str]:
        """Observe the game and return the reason for an autosave when the request slot is free."""
        region = gd.region()
        fighting = gd.fight_on()
        if loading or self._region is None:  # (a game loaded, or the first look: where it is, no save)
            self._region, self._arrival = region, None
            self._fought, self._fight_over_at = fighting, None
            return None
        if region in self.layout.passing:
            self._arrival = None
            return None
        if self._arrival is not None and self._arrival[0] != region:
            self._arrival = None
        if fighting:
            self._fought, self._fight_over_at = True, None
            return None
        ready = self._running and gd._word(self.layout.screen_is) == ON_MAP and not self._camping(gd)
        spaced = self._auto_at is None or now - self._auto_at >= AUTO_GAP
        if region != self._region:
            if not ready:
                self._arrival = None  # (counted again from when the map is back)
                return None
            if self._arrival is None:
                self._arrival = (region, now)
            if can_request and now - self._arrival[1] >= AREA_WAIT:
                self._region, self._arrival = region, None
                self._fought, self._fight_over_at = False, None
                return self.layout.region_name(region)  # (always: coming in is worth its save)
            return None
        if self._fought:
            if not ready:
                self._fight_over_at = None
                return None
            if self._fight_over_at is None:
                self._fight_over_at = now
            # A fight that comes due during the cooldown is skipped, even if a request is active.
            if now - self._fight_over_at >= FIGHT_WAIT and (can_request or not spaced):
                self._fought, self._fight_over_at = False, None
                return self.layout.after_fight if spaced else None
        return None

    def tick(self, gd, tsr_hdr: Optional[int], game_dir: Optional[str], loading: bool, now: float) -> List[str]:
        """One pass: the keys counted since the last, an autosave due, a request's answer."""
        if tsr_hdr is None or gd is None or not game_dir:
            return []
        out: List[str] = []
        self._game_dir = game_dir
        if tsr_hdr != self._hdr:  # (a new DSCLOG: nothing asked, nothing pressed yet)
            self._hdr, self._seq, self._keys_set, self._ticks, self._asked = tsr_hdr, None, None, None, None
            self._region, self._auto_at, self.load_up, self._load_due = None, None, False, False
        self._set_keys(gd)
        ticks = self._word(gd, self.layout.main_ticks)
        self._running, self._ticks = self._ticks is not None and ticks != self._ticks, ticks
        seq = struct.unpack("<HH", gd.guest.read(self._hdr + self.layout.seq, 4))
        pressed = (False, False) if self._seq is None else (seq[0] != self._seq[0], seq[1] != self._seq[1])
        self._seq = seq
        self._look_at_load(gd)
        if self._asked is not None:
            out += self._answer(gd, now)
        can_request = self._asked is None and not (self.keys and any(pressed))
        due = self._auto_due(gd, loading, now, can_request) if self.auto else None
        if not self.auto:
            self._region = None  # (switched on later: from where the party is then)
        if self._asked is not None or loading or self._word(gd, self.layout.req) == REQ_NOTICE:
            return out  # (one at a time; a key pressed meanwhile is dropped)
        line = None
        if self.keys and pressed[0]:
            if gd.fight_on():
                line = "Quick save: not in a fight (the game saves none there)"
            elif self._disk_ok(game_dir, out, True):
                slot = next_slot(game_dir, QUICK_SLOTS, self.wotr, self.overlay, self._written.get(game_dir, ()),
                                 self._failed.get(game_dir, ()))
                line = (UNREAD_DATE.format("Quick save") if slot == UNKNOWN_AGE else
                        self._ask_save(gd, QUICK, slot, quick_name(gd.game_time(), self.wotr), now))
        elif self.keys and pressed[1]:
            line = self._ask_load(gd, game_dir, now)
        elif due is not None and self._disk_ok(game_dir, out, False):
            name = auto_name(due, gd.game_time(), self.layout.name_most, self.layout.name_join,
                              self.wotr)
            slot = next_slot(game_dir, AUTO_SLOTS, self.wotr, self.overlay, self._written.get(game_dir, ()),
                             self._failed.get(game_dir, ()))
            line = UNREAD_DATE.format("Autosave") if slot == UNKNOWN_AGE else self._ask_save(gd, AUTO, slot, name, now)
        if line:
            out.append(line)
        return out
